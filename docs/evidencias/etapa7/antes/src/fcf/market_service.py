"""Coleta em lote desacoplada das requisições HTTP da interface."""
from __future__ import annotations
from datetime import date,datetime,timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
import time
from .storage import ROOT,read_json,write_json,now
from .market_batch import collect_identities
from .yahoo import YFinanceProvider


def collect_yfinance(destination:Path,documents,as_of=None,batch_size=5,progress=lambda m:None,provider=None,ensure_identities=True,modes=('retrospective','latest')):
    modes=tuple(dict.fromkeys(modes))
    if not modes or set(modes)-{'retrospective','latest'}:raise ValueError('modos_de_valoracao_invalidos')
    target=as_of or datetime.now(ZoneInfo('America/Sao_Paulo')).date().isoformat()
    today=date.fromisoformat(target)
    bundle=read_json(destination/'bundle.json',{})
    if ensure_identities:
        identity_errors=[]
        # Descoberta relativa à data da execução, sem exercício de teste fixado.
        for year in [today.year-1,today.year]:
            prior=bundle.get('manifest',{}).get('identity_collections',{}).get(str(year),{})
            if str(year) in bundle.get('issuer_coverage',{}) and prior.get('coverage_policy')==2:continue
            try:
                prior=bundle.get('manifest',{}).get('identity_collections',{}).get(str(year)) or bundle.get('manifest',{}).get('identity_collection',{})
                cached=destination/'identity_snapshots'/f"{prior.get('sha256','missing')}.zip"
                progress(f'Coletando identidade FCA {year}');collect_identities(year,destination,cached if prior.get('year')==year and cached.exists() else None)
            except Exception as exc:identity_errors.append({'year':year,'type':type(exc).__name__,'error':str(exc)[:500]})
            bundle=read_json(destination/'bundle.json',{})
        bundle['identity_errors']=identity_errors
    requests={}
    by_cnpj={d['CNPJ_CIA']:d for d in documents}
    for a in bundle.get('assets',[]):
        d=by_cnpj.get(a['cnpj'])
        if not d or str(a['cvm']).zfill(6)!=d['CD_CVM'].zfill(6) or a.get('identity_conflict'):continue
        if 'retrospective' in modes and a['valid_from']<=d['DT_REFER']<=a['valid_to']:
            requests.setdefault(a['ticker'],set()).add(('retrospective',d['DT_REFER']))
        if 'latest' in modes and a['valid_from']<=target<=a['valid_to']:
            requests.setdefault(a['ticker'],set()).add(('latest',target))
    # Uma série por ativo atende ambos os cenários, incluindo splits após o alvo.
    provider=provider or YFinanceProvider()
    symbols=sorted(requests);attempts=[];new_quotes=[];events=[]
    size=max(1,min(int(batch_size),20));started=now()
    for offset in range(0,len(symbols),size):
        chunk=symbols[offset:offset+size]
        network_before=provider.stats['network_queries']
        progress(f'yfinance · lote {offset//size+1}/{(len(symbols)+size-1)//size} · {offset+1}–{offset+len(chunk)} de {len(symbols)} ativos')
        # Grupos moderados; a biblioteca roda sequencialmente com concorrência1.
        for ticker in chunk:
            first=min(ref for _,ref in requests[ticker])
            start=(date.fromisoformat(first)-timedelta(days=14)).isoformat()
            end=(today+timedelta(days=1)).isoformat() # fim exclusivo
            result=provider.fetch([ticker],start,end)
            attempts.extend(result['attempts']);events.extend(result.get('events',[]))
            for mode,requested in requests[ticker]:
                usable=[q for q in result['quotes'] if q['date']<=requested and (date.fromisoformat(requested)-date.fromisoformat(q['date'])).days<=7]
                if usable:
                    chosen=max(usable,key=lambda q:q['date'])
                    new_quotes.append(dict(chosen,requested_date=requested,valuation_mode=mode))
        progress(f'yfinance · atendidas {provider.stats["succeeded"]}, cache {provider.stats["cache_hits"]}, malsucedidas {provider.stats["failed"]}, não tentadas {provider.stats["not_attempted"]}')
        if offset+size<len(symbols) and provider.stats['network_queries']>network_before and not provider.rate_limited:provider.sleep(1)
    prior=bundle.get('yfinance_quotes',[])
    merged={(q['ticker'],q['requested_date'],q['valuation_mode']):q for q in prior}
    merged.update({(q['ticker'],q['requested_date'],q['valuation_mode']):q for q in new_quotes})
    bundle['yfinance_quotes']=list(merged.values())
    bundle['yfinance_events']=list({(e['ticker'],e['date'],e['type'],e['ratio']):e for e in bundle.get('yfinance_events',[])+events}.values())
    report={'started_at':started,'finished_at':now(),'requested_as_of':target,'requested_symbols':len(symbols),'requested_companies':len(by_cnpj),
            'valuation_modes':list(modes),'requested_symbols_list':symbols,'execution_timezone':'America/Sao_Paulo',
            'batch_size':size,'concurrency':1,'statistics':provider.stats,'attempts':attempts,'library_version':provider.version,
            'scope':'consultas lógicas por ativo; não contagem de requisições HTTP internas da biblioteca'}
    # Conserva também o resumo da última ida real à rede quando o lote atual é só cache.
    if provider.stats['network_queries']:
        bundle['yfinance_last_network']={k:v for k,v in report.items() if k!='attempts'}
    elif not bundle.get('yfinance_last_network'):
        for previous in sorted((destination/'collections').glob('yfinance_*.json'),reverse=True):
            saved=read_json(previous)
            if saved.get('statistics',{}).get('network_queries'):
                bundle['yfinance_last_network']={k:v for k,v in saved.items() if k!='attempts'};break
    bundle['yfinance_collection']=report
    write_json(destination/'bundle.json',bundle)
    write_json(destination/'collections'/('yfinance_'+started.replace(':','-')+'.json'),report)
    return report


def supplier_diagnostics(destination,symbols,provider=None):
    provider=provider or YFinanceProvider();today=datetime.now(ZoneInfo('America/Sao_Paulo')).date()
    observations=provider.diagnostics(symbols,(today-timedelta(days=730)).isoformat(),(today+timedelta(days=1)).isoformat())
    bundle=read_json(destination/'bundle.json',{});bundle['supplier_diagnostics']=observations
    write_json(destination/'bundle.json',bundle)
    return observations
