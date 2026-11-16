"""Preço diário via yfinance. Nunca fornece FCO/CAPEX nem soma marketCap.

Close sem auto_adjust ainda é ajustado por splits. Reconstruímos a base da
data com os eventos posteriores presentes na mesma série, até a coleta.
Ausência de cobertura dos eventos mantém a cotação como não comprovada.
"""
from __future__ import annotations
import gzip
import hashlib
import json
import math
import re
import threading
import time
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from zoneinfo import ZoneInfo
import pandas as pd
from .storage import ROOT, now, read_json, write_json

_SDK_LOCK=threading.Lock()
POLICY_VERSION='split-reconstruction-v2-session-date'


def session_end(metadata,tz):
    value=metadata.get('currentTradingPeriod',{}).get('regular',{}).get('end')
    if value is None:return None
    try:
        stamp=pd.Timestamp(value,unit='s',tz='UTC') if isinstance(value,(int,float)) else pd.Timestamp(value)
        if pd.isna(stamp):return None
        return stamp.tz_localize(tz) if stamp.tzinfo is None else stamp.tz_convert(tz)
    except (TypeError,ValueError,OverflowError):return None


def split_frames(frame, symbols):
    """Aceita DataFrames simples e MultiIndex (Price,Ticker) ou (Ticker,Price)."""
    if frame is None or frame.empty:return {s:pd.DataFrame() for s in symbols}
    if not isinstance(frame.columns,pd.MultiIndex):
        if len(symbols)!=1:raise ValueError('colunas_sem_identidade_para_varios_tickers')
        return {symbols[0]:frame.copy()}
    result={}
    for symbol in symbols:
        levels=[i for i in range(frame.columns.nlevels) if symbol in frame.columns.get_level_values(i)]
        if len(levels)!=1:result[symbol]=pd.DataFrame();continue
        part=frame.xs(symbol,axis=1,level=levels[0]).copy()
        if isinstance(part.columns,pd.MultiIndex):raise ValueError('multiindex_ambiguo')
        result[symbol]=part
    return result


def normalize_history(frame,symbol,metadata,params,collected_at):
    base=symbol.removesuffix('.SA')
    result={'quotes':[],'events':[],'status':'no_history','unavailable':[]}
    if frame is None or frame.empty or 'Close' not in frame:return result
    currency=metadata.get('currency')
    if currency!='BRL':return dict(result,status='invalid_currency',unavailable=[{'ticker':base,'reason':'moeda_ausente_ou_incompativel','currency':currency}])
    if metadata.get('symbol')!=symbol or metadata.get('instrumentType')!='EQUITY':
        return dict(result,status='identity_conflict')
    if metadata.get('exchangeName') not in {'SAO','BSA'}:return dict(result,status='exchange_unverified')
    tz=ZoneInfo(metadata.get('exchangeTimezoneName','America/Sao_Paulo'))
    collected=datetime.fromisoformat(collected_at).astimezone(tz)
    split_ok='Stock Splits' in frame and not frame['Stock Splits'].isna().any()
    rows=[]
    for stamp,row in frame.sort_index().iterrows():
        dt=pd.Timestamp(stamp)
        if dt.tzinfo is not None:dt=dt.tz_convert(tz)
        day=dt.date().isoformat()
        if not params['start']<=day<params['end'] or day>collected.date().isoformat():continue
        ratio=row.get('Stock Splits',0)
        if pd.notna(ratio) and ratio!=0:
            if not math.isfinite(float(ratio)) or float(ratio)<=0:split_ok=False
            else:result['events'].append({'ticker':base,'date':day,'type':'stock_split','ratio':str(ratio),'source':'Yahoo Finance / yfinance'})
        raw=row.get('Close')
        if pd.isna(raw) or not math.isfinite(float(raw)) or float(raw)<=0:
            result['unavailable'].append({'ticker':base,'date':day,'reason':'close_ausente_ou_invalido'});continue
        rows.append((day,raw,row))
    # A consulta deve alcançar o presente para desfazer splits posteriores ao alvo.
    event_end=min(date.fromisoformat(params['end'])-timedelta(days=1),collected.date())
    covers_present=bool(rows and event_end>=collected.date() and (collected.date()-date.fromisoformat(rows[-1][0])).days<=7)
    split_ok=split_ok and covers_present
    close_time=session_end(metadata,tz)
    for day,close,row in rows:
        # Nunca usa barra diária ainda em formação como último fechamento.
        if day==collected.date().isoformat() and (close_time is None or close_time.date()!=collected.date() or collected<close_time.to_pydatetime()+timedelta(minutes=15)):continue
        if day>collected.date().isoformat():continue
        factor=Decimal(1)
        for event in result['events']:
            if event['date']>day:factor*=Decimal(event['ratio'])
        price=Decimal(str(close))*factor
        result['quotes'].append({'ticker':base,'symbol':symbol,'date':day,'price':float(price),'currency':currency,
            'adjusted':'false' if split_ok else 'true','provider':'yfinance','collected_at':collected_at,
            'source':'https://finance.yahoo.com/quote/'+symbol+'/history/', 'location':'Ticker.history Close; parâmetros e eventos no snapshot',
            'yahoo_close':str(close),'split_factor_after_quote':str(factor),'split_reconciliation_complete':split_ok,
            'adjustment_basis':'reconstructed_trade_date' if split_ok else 'split_adjusted_unverified',
            'events_observed_through':event_end.isoformat(),'params':params,'ingestion_mode':'provider'})
        result['quotes'][-1].update(exchange_timezone=str(tz),collection_local_date=collected.date().isoformat(),
            session_end_at=close_time.isoformat() if close_time is not None and close_time.date().isoformat()==day else None,
            session_completed=True)
    result['status']='ok' if result['quotes'] and split_ok else 'adjustment_unverified' if result['quotes'] else 'no_completed_close'
    return result


class YFinanceProvider:
    def __init__(self,cache_dir=None,sdk=None,clock=None,sleep=time.sleep,max_attempts=2,timeout=15,force=False):
        if sdk is None:
            import yfinance as sdk
        self.sdk=sdk;self.version=sdk.__version__;self.cache_dir=Path(cache_dir or ROOT/'data/yfinance')
        self.clock=clock or (lambda:datetime.now(timezone.utc));self.sleep=sleep
        self.max_attempts=max(1,min(max_attempts,3));self.timeout=timeout;self.force=force;self.rate_limited=False
        self.stats=dict(logical_queries=0,network_queries=0,attempts=0,cache_hits=0,succeeded=0,failed=0,not_attempted=0)
        self.last_attempts=[]
        if hasattr(sdk,'set_tz_cache_location'):sdk.set_tz_cache_location(str(self.cache_dir/'library_cache'))

    def _query(self,symbol,start,end):
        params=dict(start=start,end=end,interval='1d',auto_adjust=False,back_adjust=False,actions=True,
                    repair=False,keepna=True,rounding=False,prepost=False,timeout=self.timeout)
        query={'symbol':symbol,'params':params,'version':self.version,'policy_version':POLICY_VERSION}
        key=hashlib.sha256(json.dumps(query,sort_keys=True).encode()).hexdigest()
        pointer=self.cache_dir/'cache'/f'{key}.json'
        cached=read_json(pointer)
        # Corrige a classificação antiga sem apagar a observação original em disco.
        if cached and cached['status']=='transport_failure' and re.search(r'HTTP (?:Error )?404\b',cached.get('error',{}).get('message','')):
            cached.update(original_status=cached['status'],status='no_history',classification_revision='http404_is_no_history')
        moment=self.clock()
        if moment.tzinfo is None:raise ValueError('relogio_sem_fuso_horario')
        collected=moment.isoformat()
        if not self.force and cached:
            cached_at=datetime.fromisoformat(cached['collected_at'])
            age=(moment-cached_at).total_seconds()
            close=session_end(cached.get('metadata',{}),ZoneInfo('America/Sao_Paulo'))
            completed_since_cache=bool(close is not None and cached_at<close.to_pydatetime()+timedelta(minutes=15)<=moment)
            local_day=moment.astimezone(ZoneInfo('America/Sao_Paulo')).date().isoformat()
            rollover=cached_at.astimezone(ZoneInfo('America/Sao_Paulo')).date().isoformat()!=local_day and params['end']>local_day
            if 0<=age< (21600 if cached['status']=='ok' else 1800) and not completed_since_cache and not rollover:
                self.stats['cache_hits']+=1
                if cached['status']=='rate_limited':self.rate_limited=True
                for quote in cached.get('quotes',[]):
                    quote.setdefault('snapshot_sha256',cached.get('snapshot_sha256'));quote['from_cache']=True
                return dict(cached,from_cache=True)
        if self.rate_limited:
            self.stats['not_attempted']+=1
            return {'symbol':symbol,'status':'not_attempted_rate_limit','quotes':[],'from_cache':False,'collected_at':collected,'params':params}
        self.stats['network_queries']+=1
        error=None;result=None
        for attempt in range(self.max_attempts):
            self.stats['attempts']+=1
            try:
                with _SDK_LOCK:
                    if hasattr(self.sdk,'config'):
                        self.sdk.config.network.retries=0
                        self.sdk.config.debug.hide_exceptions=False
                    ticker=self.sdk.Ticker(symbol)
                    raw=ticker.history(**params)
                    metadata=ticker.get_history_metadata()
                    # Somente chaves documentadas relevantes; não força lazy tradingPeriods.
                    meta={k:metadata.get(k) for k in ['currency','symbol','instrumentType','exchangeName','exchangeTimezoneName','currentTradingPeriod','regularMarketTime','priceHint']}
                part=split_frames(raw,[symbol])[symbol]
                result=normalize_history(part,symbol,meta,params,collected)
                result['metadata']=json.loads(json.dumps(meta,default=str))
                raw_json=part.to_json(orient='table',date_format='iso')
                raw_hash=hashlib.sha256(raw_json.encode()).hexdigest()
                snapshot=self.cache_dir/'snapshots'/f'{key}_{time.time_ns()}.json.gz'
                snapshot.parent.mkdir(parents=True,exist_ok=True)
                with gzip.open(snapshot,'wt',encoding='utf-8') as f:f.write(raw_json)
                result.update(snapshot=str(snapshot),snapshot_sha256=raw_hash)
                break
            except Exception as exc:
                kind=type(exc).__name__;message=str(exc)
                error={'type':kind,'message':message[:700]}
                if 'RateLimit' in kind or '429' in message:
                    self.rate_limited=True;status='rate_limited';break
                status='no_history' if any(t in kind for t in ['PricesMissing','TzMissing']) or re.search(r'HTTP (?:Error )?404\b',message) else 'transport_failure'
                if status=='no_history' or attempt+1==self.max_attempts:break
                self.sleep(min(2**attempt,4))
        if result is None:result={'quotes':[],'events':[],'status':status,'error':error}
        result.update(symbol=symbol,collected_at=collected,params=params,library_version=self.version,query_id=key,from_cache=False)
        for quote in result['quotes']:quote.update(library_version=self.version,query_id=key,snapshot=result.get('snapshot'),snapshot_sha256=result.get('snapshot_sha256'),from_cache=False)
        write_json(pointer,result)
        write_json(self.cache_dir/'responses'/f'{key}_{time.time_ns()}.json',result)
        return result

    def fetch(self,tickers,start,end):
        """Contrato com start inclusivo / end exclusivo, sem inferência de classes."""
        if date.fromisoformat(start)>=date.fromisoformat(end):raise ValueError('intervalo_historico_invalido')
        output={'quotes':[],'events':[],'attempts':[],'status':'no_history'}
        for ticker in dict.fromkeys(tickers):
            symbol=ticker if ticker.endswith('.SA') else ticker+'.SA'
            self.stats['logical_queries']+=1
            r=self._query(symbol,start,end)
            if r['status']=='ok':self.stats['succeeded']+=1
            elif not r['status'].startswith('not_attempted'):self.stats['failed']+=1
            output['quotes'].extend(r.get('quotes',[]));output['events'].extend(r.get('events',[]))
            attempt={k:r.get(k) for k in ['symbol','status','original_status','classification_revision','from_cache','collected_at','params','library_version','query_id','error','snapshot']}
            output['attempts'].append(attempt);self.last_attempts.append(attempt)
            if not r.get('from_cache') and not self.rate_limited:self.sleep(0.25)
        output['status']='ok' if any(a['status']=='ok' for a in output['attempts']) else output['attempts'][-1]['status'] if output['attempts'] else 'no_history'
        output['statistics']=dict(self.stats)
        return output

    def diagnostics(self,tickers,start,end):
        """Observações do fornecedor: não provam classe, tesouraria ou total de mercado."""
        output=[]
        for ticker in tickers:
            symbol=ticker if ticker.endswith('.SA') else ticker+'.SA'
            query={'symbol':symbol,'start':start,'end':end,'library_version':self.version}
            key=hashlib.sha256(json.dumps(query,sort_keys=True).encode()).hexdigest()
            path=self.cache_dir/'diagnostics'/f'{key}.json'
            cached=read_json(path)
            if cached:output.append(dict(cached,from_cache=True));continue
            observation={'query':query,'collected_at':now(),'used_in_valuation':False,'scope':'supplier_estimate_unverified_company_vs_class'}
            if self.rate_limited:
                output.append(dict(observation,status='not_attempted_rate_limit',from_cache=False));continue
            try:
                with _SDK_LOCK:
                    if hasattr(self.sdk,'config'):
                        self.sdk.config.network.retries=0
                        self.sdk.config.debug.hide_exceptions=False
                    obj=self.sdk.Ticker(symbol);info=obj.get_info()
                    observation['info']={k:info.get(k) for k in ['symbol','currency','marketCap','sharesOutstanding','floatShares']}
                    shares=obj.get_shares_full(start=start,end=end)
                    observation['shares_full']=[] if shares is None else [{'date':pd.Timestamp(t).isoformat(),'shares':str(v)} for t,v in shares.items()]
                observation['status']='ok'
            except Exception as exc:
                observation['error']={'type':type(exc).__name__,'message':str(exc)[:700]}
                limited='RateLimit' in type(exc).__name__ or '429' in str(exc)
                if limited:self.rate_limited=True
                observation['status']='rate_limited' if limited else 'transport_failure'
            observation['from_cache']=False
            observation['network_timeout_seconds']=30  # get_info/get_shares_full: timeout padrão explícito no SDK testado, sem parâmetro público
            write_json(path,observation);output.append(observation)
            self.sleep(0.5)
        return output
