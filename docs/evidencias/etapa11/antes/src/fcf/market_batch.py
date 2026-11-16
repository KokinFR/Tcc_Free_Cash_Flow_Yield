"""Tabelas de mercado em lote: nenhuma correspondência por nome/sufixo de ticker.

Assets, posições de capital, preços e revisões de eventos são fatos separados.
Importação é explícita; a coleta brapi somente aceita rawClose.
"""
from __future__ import annotations
import csv
import hashlib
import json
import os
from datetime import date, datetime, timezone, timedelta
from pathlib import Path
import httpx
from .normalization import cnpj,number
from .storage import ROOT, now, read_json, write_json

SCHEMAS={
 'assets':{'cnpj','cvm','class_id','kind','ticker','valid_from','valid_to','source','location'},
 'capital':{'cnpj','document_id','reference','version','class_id','issued','treasury','scale','precision','source','location'},
 'quotes':{'ticker','date','price','currency','adjusted','source','location'},
 'events':{'cnpj','document_id','reference','from_date','to_date','status','source','location','reason'},
}

IDENTITY_COVERAGE_POLICY = 3
IDENTITY_PARSER_VERSION = 'fca-identity-v3'


def normalized_fca_ticker(original):
    """Normaliza somente a grafia; espécie e classe vêm das colunas FCA.

    O prefixo documental de quatro posições pode conter dígitos (B3SA3).
    Números avulsos, ADR, N/A e símbolos de outros provedores não são tickers.
    """
    import re
    value = str(original or '').strip().upper()
    return value if re.fullmatch(r'[A-Z0-9]{4}\d{1,2}', value) and any(c.isalpha() for c in value[:4]) else None


def _identity_periods(review):
    """Valida uma revisão documental sem deduzir eficácia da aprovação."""
    import re
    required=('review_id','cnpj','cvm','class_id','kind','new_ticker','scope_from','scope_to',
              'effective_date','source','sha256','location','reason')
    if any(not review.get(k) for k in required):raise ValueError('identity_period_review_invalid')
    if review.get('review_type')!='ticker_change' or review.get('effect_basis')!='explicit_official_effective_date':
        raise ValueError('identity_period_review_invalid')
    if not re.fullmatch(r'[a-fA-F0-9]{64}',review['sha256']) or not str(review['source']).startswith(('https://','http://')):
        raise ValueError('identity_period_review_invalid')
    for key in ['scope_from','scope_to','effective_date','approval_date','disclosure_date']:
        if review.get(key):date.fromisoformat(review[key])
    if review['scope_from']>review['scope_to']:raise ValueError('identity_period_review_invalid')
    new=normalized_fca_ticker(review['new_ticker'])
    if not new:raise ValueError('identity_period_review_invalid')
    periods=review.get('periods') or [{'ticker':new,'valid_from':max(review['scope_from'],review['effective_date']),
                                      'valid_to':review['scope_to']}]
    validated=[]
    for item in periods:
        p=dict(item);ticker=normalized_fca_ticker(p.get('ticker'))
        start,end=p.get('valid_from'),p.get('valid_to')
        if not ticker or not start or not end:raise ValueError('identity_period_review_invalid')
        date.fromisoformat(start);date.fromisoformat(end)
        if not review['scope_from']<=start<=end<=review['scope_to']:raise ValueError('identity_period_review_invalid')
        if ticker==new:
            if start<review['effective_date']:raise ValueError('identity_period_review_invalid')
        else:
            # Um novo ticker documentado não revela, sozinho, o código anterior
            # nem sua vigência. Cada período anterior exige prova delimitada.
            if (end>=review['effective_date'] or p.get('interval_basis')!='explicit_source_period'
                or not all(p.get(k) for k in ['source','sha256','location'])
                or not re.fullmatch(r'[a-fA-F0-9]{64}',p['sha256'])
                or not str(p['source']).startswith(('https://','http://'))):
                raise ValueError('identity_period_review_invalid')
        p.update(ticker=ticker,source=p.get('source') or review['source'],sha256=p.get('sha256') or review['sha256'],
                 location=p.get('location') or review['location'])
        validated.append(p)
    validated.sort(key=lambda p:(p['valid_from'],p['valid_to'],p['ticker']))
    if any(a['valid_to']>=b['valid_from'] for a,b in zip(validated,validated[1:])):
        raise ValueError('identity_period_review_invalid')
    return validated


def _identity_at(asset,bundle,target,document=None):
    """Aplica período ao ativo copiado; FCA bruto e provas permanecem intactos."""
    if document:
        from .official_identity import corrected_asset
        asset=corrected_asset(asset,bundle,target,document)
    applicable=[r for r in bundle.get('identity_period_reviews',[])
        if cnpj(r.get('cnpj',''))==cnpj(asset['cnpj'])
        and str(r.get('cvm','')).zfill(6)==str(asset['cvm']).zfill(6)
        and r.get('class_id')==asset['class_id'] and r.get('kind')==asset['kind']
        and normalized_fca_ticker(r.get('new_ticker'))==asset['ticker']
        and (r.get('scope_from') or asset['valid_from'])<=target<=(r.get('scope_to') or asset['valid_to'])]
    if not applicable:return [dict(asset)]
    normalized=[];invalid=False
    for r in applicable:
        try:normalized.append((r,_identity_periods(r)))
        except (ValueError,TypeError,KeyError):invalid=True
    signatures={(r['effective_date'],tuple((p['ticker'],p['valid_from'],p['valid_to']) for p in rows)) for r,rows in normalized}
    if invalid or len(signatures)!=1:
        return [dict(asset,identity_conflict=True,identity_period_reviews=applicable,
                     identity_review_issues=['identity_period_review_invalid' if invalid else 'identity_period_reviews_conflicting'])]
    periods=normalized[0][1]
    selected=[]
    for p in periods:
        start,end=max(asset['valid_from'],p['valid_from']),min(asset['valid_to'],p['valid_to'])
        if start<=target<=end:
            selected.append(dict(asset,ticker=p['ticker'],valid_from=start,valid_to=end,
                source=p['source'],location=p['location'],identity_sha256=p['sha256'],
                source_reference=p.get('source_reference') or (applicable[0].get('source_reference') if p['ticker']==normalized_fca_ticker(applicable[0]['new_ticker']) else None),
                source_document_id=p.get('source_document_id') or (applicable[0].get('source_document_id') if p['ticker']==normalized_fca_ticker(applicable[0]['new_ticker']) else None),
                source_version=p.get('source_version') or (applicable[0].get('source_version') if p['ticker']==normalized_fca_ticker(applicable[0]['new_ticker']) else None),
                source_trading_from=p['valid_from'],source_trading_to=None,
                original_identity=dict(asset),identity_period_reviews=applicable,
                effective_date=applicable[0]['effective_date'],identity_period_source=p,
                validity_policy='explicit_documented_ticker_period_intersected_with_source_coverage'))
    return selected


def assets_at(bundle,doc,target):
    """Uma classe/ativo vigente pode ter vários registros cadastrais de origem.

    Duplicatas econômicas não são ações adicionais. Não une tickers, espécies ou
    subclasses diferentes e preserva conflitos e todos os registros sobrepostos.
    """
    raw=[a for a in bundle.get('assets',[]) if cnpj(a['cnpj'])==cnpj(doc['CNPJ_CIA']) and str(a['cvm']).zfill(6)==str(doc['CD_CVM']).zfill(6) and a['valid_from']<=target<=a['valid_to']]
    selected=[r for a in raw for r in _identity_at(a,bundle,target,doc)]
    groups={}
    for a in selected:groups.setdefault((a['class_id'],a['kind'],a['ticker']),[]).append(a)
    result=[]
    for records in groups.values():
        a=dict(records[0])
        if len(records)>1:a['identity_records']=records
        a['identity_conflict']=any(r.get('identity_conflict') for r in records)
        result.append(a)
    return result


def collect_identities(year, destination:Path, archive_path=None, *, processed_at=None):
    """Coleta automática FCA CVM. Usa a identidade completa da versão das seções.

    Vigência limitada ao ano cadastral; não retrocede tickers de 2025 até 2010.
    Units e instrumentos sem classe resolvida são guardados, não somados a ações.
    """
    import io,zipfile
    import pandas as pd
    from .normalization import text
    destination=Path(destination)
    parsed_at=processed_at or now()
    url=f'https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FCA/DADOS/fca_cia_aberta_{year}.zip'
    bundle=read_json(destination/'bundle.json',{})
    prior=(bundle.get('manifest',{}).get('identity_collections',{}).get(str(year)) or
           bundle.get('manifest',{}).get('identity_collection',{}))
    if prior.get('year')!=year:prior={}
    remote=archive_path is None;not_modified=False;headers={}
    if archive_path:raw=Path(archive_path).read_bytes()
    else:
        if prior.get('etag'):headers['If-None-Match']=prior['etag']
        if prior.get('last_modified'):headers['If-Modified-Since']=prior['last_modified']
        response=httpx.get(url,timeout=120,follow_redirects=True,headers=headers)
        if response.status_code==304:
            cached=destination/'identity_snapshots'/f"{prior.get('sha256','missing')}.zip"
            if not cached.exists():raise ValueError('fca_304_sem_snapshot_preservado')
            raw=cached.read_bytes();not_modified=True
        else:
            response.raise_for_status();raw=response.content
    sha=hashlib.sha256(raw).hexdigest()
    if not_modified and sha!=prior.get('sha256'):raise ValueError('fca_snapshot_hash_mismatch')
    path=destination/'identity_snapshots'/f'{sha}.zip';path.parent.mkdir(parents=True,exist_ok=True)
    if not path.exists():path.write_bytes(raw)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        def load(name):return pd.read_csv(z.open(f'fca_cia_aberta_{name}_{year}.csv'),sep=';',encoding='latin-1',dtype=str,keep_default_na=False)
        assets=load('valor_mobiliario');general=load('geral')
    keys=['CNPJ_Companhia','Data_Referencia','Versao','ID_Documento']
    merged=assets.merge(general[keys+['Codigo_CVM']],on=keys,validate='many_to_one',how='left',indicator=True)
    rows=[];excluded=[]
    for r in merged.to_dict('records'):
        if text(r['Mercado'])!='BOLSA' or text(r['Sigla_Entidade_Administradora'])!='B3':continue
        kind={'ACOES ORDINARIAS':'ON','ACOES PREFERENCIAIS':'PN'}.get(text(r['Valor_Mobiliario']))
        ticker=normalized_fca_ticker(r['Codigo_Negociacao'])
        reason=('identity_document_unmatched' if r['_merge']!='both' else 'unsupported_instrument' if not kind
                else 'missing_ticker' if not str(r['Codigo_Negociacao']).strip() else 'invalid_ticker_syntax' if not ticker else None)
        if reason:
            excluded.append({'ticker':r['Codigo_Negociacao'],'ticker_original':r['Codigo_Negociacao'],'ticker_normalized':ticker,
                'cnpj':cnpj(r['CNPJ_Companhia']),'instrument':r['Valor_Mobiliario'],'composition':r['Composicao_BDR_Unit'],
                'document_id':r['ID_Documento'],'reference':r['Data_Referencia'],'version':r['Versao'],
                'source':url,'identity_sha256':sha,'reason':reason});continue
        cls=r['Sigla_Classe_Acao_Preferencial'] or kind
        start=max(r['Data_Inicio_Negociacao'] or f'{year}-01-01',f'{year}-01-01')
        end=min(r['Data_Fim_Negociacao'] or f'{year}-12-31',f'{year}-12-31')
        date.fromisoformat(start);date.fromisoformat(end)
        if start>end:continue
        rows.append({'cnpj':cnpj(r['CNPJ_Companhia']),'cvm':r['Codigo_CVM'].zfill(6),'class_id':cls,'kind':kind,
                     'ticker':ticker,'ticker_original':r['Codigo_Negociacao'],'valid_from':start,'valid_to':end,'source':url,
                     'source_instrument':r['Valor_Mobiliario'],'source_document_id':r['ID_Documento'],
                     'source_reference':r['Data_Referencia'],'source_version':r['Versao'],
                     'source_trading_from':r['Data_Inicio_Negociacao'] or None,'source_trading_to':r['Data_Fim_Negociacao'] or None,
                     'identity_source_year':year,'identity_parser_version':IDENTITY_PARSER_VERSION,'ingestion_mode':'automatic_cvm_fca',
                     'validity_policy':'source_year_intersected_with_declared_trading_dates',
                     'location':f"valor_mobiliario + geral; FCA ID {r['ID_Documento']}, referência {r['Data_Referencia']}, versão {r['Versao']}", 'identity_sha256':sha})
    # Duplicatas exatas de negociação são uma evidência, não ações adicionais.
    rows=list({tuple(r[k] for k in ['cnpj','cvm','class_id','kind','ticker','valid_from','valid_to','source_document_id','source_reference','source_version']):r for r in rows}.values())
    for r in rows:
        r['identity_conflict']=len({x['kind'] for x in rows if (x['cnpj'],x['ticker'])==(r['cnpj'],r['ticker'])})>1
    # Coleta FCA não apaga revisões documentais/importações externas do mesmo ano.
    def managed(r):
        return (r.get('ingestion_mode')!='file_import' and
                (r.get('source')==url or (r.get('identity_source_year')==year and r.get('ingestion_mode')=='automatic_cvm_fca')))
    other=[r for r in bundle.get('assets',[]) if not managed(r)]
    bundle['assets']=other+rows
    coverage=[]
    by_identity={}
    signature=lambda r:(cnpj(r['CNPJ_Companhia']),r['Data_Referencia'],str(r['Versao']),r['ID_Documento'])
    for item in assets.to_dict('records'):by_identity.setdefault(signature(item),[]).append(item)
    for r in general.to_dict('records'):
        company=cnpj(r['CNPJ_Companhia']);records=by_identity.get(signature(r),[])
        equity=[x for x in records if text(x['Mercado'])=='BOLSA' and x['Sigla_Entidade_Administradora']=='B3' and text(x['Valor_Mobiliario']) in {'ACOES ORDINARIAS','ACOES PREFERENCIAIS'}]
        units=[x for x in records if text(x['Mercado'])=='BOLSA' and x['Sigla_Entidade_Administradora']=='B3' and text(x['Valor_Mobiliario'])=='UNITS']
        def intervals(items):return [{'start':x['Data_Inicio_Negociacao'],'end':x['Data_Fim_Negociacao'],
            'ticker':normalized_fca_ticker(x['Codigo_Negociacao']),'ticker_original':x['Codigo_Negociacao']} for x in items]
        rejected=[x for x in excluded if (x['cnpj'],x['reference'],str(x['version']),x['document_id'])==signature(r)]
        resolved=[x for x in rows if (x['cnpj'],x['source_reference'],str(x['source_version']),x['source_document_id'])==signature(r)]
        coverage.append({'cnpj':company,'cvm':r['Codigo_CVM'].zfill(6),'year':year,'document_id':r['ID_Documento'],
            'status':'equity_declared' if equity else 'unit_only' if units else 'no_equity_declared',
            'equity_identity_resolved':bool(equity) and len(resolved)==len(equity),'parser_rejections':rejected,
            'reference':r['Data_Referencia'],'version':r['Versao'],'identity_sha256':sha,
            'registry_status':r.get('Situacao_Registro_CVM'),'registry_status_date':r.get('Data_Situacao_Registro_CVM'),
            'issuer_status':r.get('Situacao_Emissor'),'issuer_status_date':r.get('Data_Situacao_Emissor'),
            'equity_intervals':intervals(equity),'unit_intervals':intervals(units),'source':url,
            'validity_policy':'source_year_intersected_with_declared_trading_dates'})
    matching_prior=prior.get('sha256')==sha
    collected_at=parsed_at if remote and not not_modified else prior.get('collected_at') if matching_prior else None
    legacy_time=(prior.get('legacy_retrieved_at') or (prior.get('retrieved_at') if not prior.get('parser_version') else None)) if matching_prior else None
    metadata={'year':year,'url':url,'sha256':sha,'snapshot':str(path),
        'retrieved_at':collected_at or legacy_time,'collected_at':collected_at,
        'collection_timestamp_status':'known' if collected_at else 'unknown_for_preserved_local_input',
        'legacy_retrieved_at':legacy_time,'parsed_at':parsed_at,
        'last_checked_at':parsed_at if remote else prior.get('last_checked_at') if matching_prior else None,
        'mode':'automatic_cvm_fca','input_mode':'http_not_modified' if not_modified else 'remote' if remote else 'preserved_local_snapshot',
        'action':'reused' if not_modified else 'refreshed' if remote else 'reprocessed',
        'coverage_policy':IDENTITY_COVERAGE_POLICY,'parser_version':IDENTITY_PARSER_VERSION,
        'assets':len(rows),'companies':len({r['cnpj'] for r in rows}),'rejected_records':len(excluded),
        'etag':(response.headers.get('etag') or (prior.get('etag') if matching_prior else None)) if remote else prior.get('etag') if matching_prior else None,
        'last_modified':(response.headers.get('last-modified') or (prior.get('last_modified') if matching_prior else None)) if remote else prior.get('last_modified') if matching_prior else None,
        'source_validity':{'references':sorted(set(general['Data_Referencia'])),
            'coverage_from':f'{year}-01-01','coverage_to':f'{year}-12-31',
            'basis':'Calendário do arquivo FCA intersectado com datas de negociação declaradas por linha; não é data de coleta nem data de capital.'}}
    manifest=bundle.setdefault('manifest',{})
    if prior and (prior.get('sha256'),prior.get('parser_version'))!=(sha,IDENTITY_PARSER_VERSION):
        history=manifest.setdefault('identity_collection_history',[])
        if prior not in history:history.append(dict(prior))
    manifest['identity_collection']=metadata
    manifest.setdefault('identity_collections',{})[str(year)]=metadata
    bundle.setdefault('issuer_coverage',{})[str(year)]=coverage
    parse_snapshot=destination/'identity_parses'/f'{sha}_{IDENTITY_PARSER_VERSION}.json'
    if not parse_snapshot.exists():write_json(parse_snapshot,{'metadata':metadata,'assets':rows,'issuer_coverage':coverage,'excluded':excluded})
    write_json(destination/'bundle.json',bundle);write_json(destination/f'excluded_instruments_{year}.json',excluded)
    return metadata


def import_tables(folder: Path, destination: Path):
    """Importa CSV UTF-8 com separador vírgula. Preserva cópia imutável e hashes."""
    bundle=read_json(destination/'bundle.json',{});previous_manifest=bundle.get('manifest',{})
    manifest={**previous_manifest,'imported_at':now(),'mode':'structured_file_import','files':dict(previous_manifest.get('files',{}))}
    for name,required in SCHEMAS.items():
        path=folder/f'{name}.csv'
        if not path.exists():
            bundle.setdefault(name,[]);continue
        with path.open(encoding='utf-8-sig',newline='') as f:
            reader=csv.DictReader(f)
            if not required.issubset(reader.fieldnames or []):raise ValueError(f'{name}: colunas ausentes {sorted(required-set(reader.fieldnames or []))}')
            rows=list(reader)
        for i,row in enumerate(rows,2):
            row['ingestion_mode']='file_import'
            if name=='capital':
                for field in ('review','supersedes'):
                    if row.get(field):
                        try:row[field]=json.loads(row[field])
                        except (TypeError,ValueError):
                            if field=='review':raise ValueError(f'{name}:{i}: review deve ser objeto JSON') from None
                            row[field]=[row[field]]
            if not row.get('source') or not row.get('location'):raise ValueError(f'{name}:{i}: fonte/localização obrigatórias')
            dates_required={'assets':['valid_from','valid_to'],'capital':['reference'],'quotes':['date'],'events':['reference','from_date','to_date']}[name]
            if any(not row.get(k) for k in dates_required):raise ValueError(f'{name}:{i}: datas obrigatórias ausentes')
            if name=='quotes' and row['adjusted'].lower() not in {'true','false'}:raise ValueError('adjusted deve ser true ou false explícito')
            if 'cnpj' in row:
                row['cnpj']=cnpj(row['cnpj'])
                if len(row['cnpj'])!=14 or row['cnpj']=='0'*14:raise ValueError(f'{name}:{i}: CNPJ inválido')
            for field in ('date','reference','position_date','valid_from','valid_to','from_date','to_date'):
                if row.get(field):date.fromisoformat(row[field])
            if name=='capital' and row.get('position_date') and row.get('valid_to') and row['position_date']>row['valid_to']:raise ValueError('Vigência da posição acionária invertida')
            if name=='assets' and row['valid_from']>row['valid_to']:raise ValueError('Vigência do ativo invertida')
            if name=='events' and row['from_date']>row['to_date']:raise ValueError('Intervalo de eventos invertido')
        keycols={'assets':['cnpj','class_id','valid_from'], 'capital':['cnpj','document_id','class_id','position_date'], 'quotes':['ticker','date'], 'events':['cnpj','document_id','reference','class_id','ticker','from_date','to_date']}[name]
        if name=='capital':
            from .capital import capital_record_id,merge_capital_positions
            keys=[capital_record_id(r) for r in rows]
        else:keys=[tuple(r.get(k,'') for k in keycols) for r in rows]
        if len(keys)!=len(set(keys)):raise ValueError(f'{name}: fatos duplicados')
        sha=hashlib.sha256(path.read_bytes()).hexdigest()
        saved=destination/'imports'/sha/path.name;saved.parent.mkdir(parents=True,exist_ok=True)
        if not saved.exists():saved.write_bytes(path.read_bytes())
        manifest['files'][name]={'sha256':sha,'rows':len(rows),'path':str(saved)}
        bundle[name]=merge_capital_positions(bundle.get(name,[]),rows) if name=='capital' else rows
    bundle['manifest']=manifest
    write_json(destination/'bundle.json',bundle)
    return manifest


class BrapiProvider:
    """Token opcional: demos sem chave são tentadas; fornecedor decide acesso.

    rawClose não é substituído por close/adjustedClose. Token nunca é persistido.
    """
    base='https://brapi.dev/api/v2/stocks/historical'
    def __init__(self,token=None,client=None):
        self.token=token or os.environ.get('BRAPI_TOKEN');self.client=client

    def fetch(self,tickers,start,end):
        params={'symbols':','.join(tickers),'startDate':start,'endDate':end,'interval':'1d','includeRaw':'true'}
        headers={'Authorization':'Bearer '+self.token} if self.token else {}
        client=self.client or httpx.Client(timeout=60,follow_redirects=True)
        try:
            response=client.get(self.base,params=params,headers=headers)
            if response.status_code in (401,403):return {'quotes':[],'status':'credential_required','http_status':response.status_code}
            if response.status_code==404:return {'quotes':[],'status':'no_history','http_status':404}
            if response.status_code==429 or response.status_code>=500:return {'quotes':[],'status':'temporary_failure','http_status':response.status_code}
            response.raise_for_status();payload=response.json()
            quotes=[];unavailable=[]
            for item in payload.get('results',[]):
                symbol=item.get('requestedSymbol') or item.get('symbol')
                if item.get('changed') or (item.get('symbol') and symbol!=item['symbol']):
                    unavailable.append({'ticker':symbol,'reason':'historical_symbol_changed'});continue
                points=item.get('data',{}).get('historicalDataPrice',[])
                if not points:unavailable.append({'ticker':symbol,'reason':'no_history'})
                for point in points:
                    raw=point.get('rawClose')
                    if raw is None:
                        unavailable.append({'ticker':symbol,'reason':'raw_price_unavailable'});continue
                    dt=point['date']
                    day=datetime.fromtimestamp(dt,timezone.utc).date().isoformat() if isinstance(dt,(float,int)) else str(dt)[:10]
                    if start<=day<=end:
                        quotes.append({'ticker':symbol,'date':day,'price':raw,'currency':'BRL','adjusted':'false','source':str(response.request.url), 'location':'results[].data.historicalDataPrice[].rawClose'})
            status='ok' if quotes else 'raw_unavailable' if any(u['reason']=='raw_price_unavailable' for u in unavailable) else 'no_history'
            return {'quotes':quotes,'status':status,'unavailable':unavailable,'payload':payload}
        except (httpx.HTTPError,ValueError,KeyError,TypeError):
            return {'quotes':[],'status':'temporary_failure'}
        finally:
            if self.client is None:client.close()


def collect_prices(destination:Path, provider=None, symbols=None, reference=None):
    bundle=read_json(destination/'bundle.json',{})
    assets=bundle.get('assets',[]);positions=bundle.get('capital',[])
    requests={}
    for p in positions:
        for a in assets:
            if a['cnpj']==p['cnpj'] and a['class_id']==p['class_id'] and a['valid_from']<=p['reference']<=a['valid_to']:
                requests.setdefault(p['reference'],set()).add(a['ticker'])
    if symbols:
        if not reference:raise ValueError('Informe --reference com --symbols')
        known={a['ticker'] for a in assets if a['valid_from']<=reference<=a['valid_to']}
        if set(symbols)-known:raise ValueError('Ativo não identificado no FCA da referência')
        requests={reference:set(symbols)}
    provider=provider or BrapiProvider();new=[];attempts=[]
    from datetime import timedelta
    for ref,tickers in sorted(requests.items()):
        start=(date.fromisoformat(ref)-timedelta(days=7)).isoformat()
        # Falha de uma ação/plano não impede as demais, inclusive demos públicas.
        for ticker in sorted(tickers):
            result=provider.fetch([ticker],start,ref)
            attempts.append({'ticker':ticker,'reference':ref,'status':result['status'],'http_status':result.get('http_status'),'unavailable':result.get('unavailable',[])})
            new.extend(result['quotes'])
            if result.get('payload'):
                write_json(destination/'provider_snapshots'/f"{ticker}_{ref}.json",{'retrieved_at':now(),'payload':result['payload']})
    # Arquivos importados possuem precedência explícita sobre preços coletados do mesmo pregão.
    previous=bundle.get('quotes',[])
    merged={(r['ticker'],r['date']):r for r in previous}
    merged.update({(r['ticker'],r['date']):r for r in new})
    merged.update({(r['ticker'],r['date']):r for r in previous if r.get('ingestion_mode')=='file_import'})
    all_attempts={(r['ticker'],r['reference']):r for r in bundle.get('provider_attempts',[])}
    all_attempts.update({(r['ticker'],r['reference']):r for r in attempts})
    bundle['quotes']=list(merged.values());bundle['provider_attempts']=list(all_attempts.values())
    write_json(destination/'bundle.json',bundle)
    return {'quotes':len(new),'attempts':attempts}


def _quotes_at(bundle,ticker,target):
    return [q for q in bundle.get('quotes',[])+bundle.get('yfinance_quotes',[]) if q['ticker']==ticker and 0<=(date.fromisoformat(target)-date.fromisoformat(q['date'])).days<=7]


def _usable_quote(q):
    try:return str(q.get('adjusted')).lower()=='false' and q.get('currency')=='BRL' and bool(q.get('source')) and number(q.get('price'))>0
    except (ValueError,TypeError):return False


def _select_quote(quotes):
    def priority(q):
        try:
            at=datetime.fromisoformat(q.get('collected_at',''))
            collected_order=at.timestamp() if at.tzinfo is not None else float('-inf')
        except (ValueError,TypeError):collected_order=float('-inf')
        return (q['date'],2 if q.get('ingestion_mode')=='file_import' else 0 if q.get('provider')=='yfinance' else 1,collected_order)
    verified=[q for q in quotes if _usable_quote(q)]
    return max(verified or quotes,key=priority) if quotes else None


def build_evidence(bundle,doc,capital,valuation_date=None,latest=False):
    """Gera evidências parciais por identidade: cada lacuna permanece distinguível."""
    ref=doc['DT_REFER'];target=valuation_date or ref;company=doc['CNPJ_CIA']
    assets=assets_at(bundle,doc,target)
    if not assets:return None
    quote_dates={}
    for a in assets:
        q=_select_quote(_quotes_at(bundle,a['ticker'],target))
        if q is not None and _usable_quote(q):quote_dates.setdefault(a['class_id'],set()).add(q['date'])
    from .capital import select_capital_positions
    positions,selection,conflicts=select_capital_positions(bundle.get('capital',[]),doc,target,quote_dates)
    selected_records=[p for item in selection for p in item['records']]
    active_records=[p for item in selection for p in item['records'] if p['capital_record_id'] in item['active_record_ids']]
    def consensus(values):
        values=set(values)
        return next(iter(values)) if len(values)==1 and None not in values else None
    position_dates={}
    date_conflicts=[]
    for item in selection:
        records=[p for p in item['records'] if p['capital_record_id'] in item['active_record_ids']]
        dates={p.get('position_date') or ref for p in records}
        ends={p.get('valid_to') or p.get('position_date') or ref for p in records}
        position_dates[item['class_id']]={'position_date':consensus(dates),'position_valid_to':consensus(ends)}
        if len(dates)>1 or len(ends)>1:
            date_conflicts.append({'class_id':item['class_id'],'position_dates':sorted(dates),
                                   'valid_to_dates':sorted(ends),'record_ids':item['active_record_ids']})
    events=[e for e in bundle.get('events',[]) if e['cnpj']==company and e['document_id']==doc['ID_DOC'] and e['reference']==ref]
    evidence={'cnpj':company,'document_id':doc['ID_DOC'],'reference':ref,'classes':[], 'batch_manifest':bundle.get('manifest'), 'classes_source':assets[0]['source'], 'all_classes_verified':bool(selected_records), 'position_reconciliation':selected_records,'position_selection':selection,'position_conflicts':conflicts,
              'position_dates_by_class':position_dates,'conflict_dates':date_conflicts}
    evidence.update(valuation_mode='latest' if latest else 'retrospective',valuation_date=target,
                    position_date=consensus(p['position_date'] for p in position_dates.values()),
                    position_valid_to=consensus(p['position_valid_to'] for p in position_dates.values()))
    # Discordância de uma quantidade não apaga unidade ou data comprovadas.
    # Revisões substituídas continuam auditáveis, mas não decidem o consenso.
    scales={str(p.get('scale')) for p in active_records}
    scale_sources=[{'source':p.get('source'),'location':p.get('location'),'record_id':p['capital_record_id']}
                   for p in active_records]
    if len(scales)==1 and next(iter(scales)) in {'1','1000','1000000'} and all(s['source'] and s['location'] for s in scale_sources):
        evidence.update(capital_scale=float(next(iter(scales))),capital_scale_source=scale_sources[0]['source'],
                        capital_scale_sources=scale_sources,capital_scale_basis='documented_sources_agree_on_units')
    # Contagens exatas documentadas substituem a representação sem precisão;
    # não se inventa fator para recuperar casas perdidas do CSV.
    if positions and all(p['precision']=='exact_override' and p.get('reconciliation_reason') for p in positions) and len(capital)==1:
        evidence['exact_capital_override']={'source':positions[0]['source'],'location':positions[0]['location'],
            'reason':positions[0]['reconciliation_reason'],'raw_values':{k:v for k,v in capital[0].items() if k.startswith('QT_ACAO_')}}
    for p in selected_records:
        if p['class_id'] not in {a['class_id'] for a in assets}:
            assets.append({'cnpj':company,'cvm':doc['CD_CVM'],'class_id':p['class_id'],'kind':p.get('kind'),
                           'ticker':None,'source':p['source'],'location':p['location'],'tradable':False})
    for a in assets:
        found=[p for p in positions if p['class_id']==a['class_id']]
        share={'class_id':a['class_id'],'kind':a['kind'],'ticker':a['ticker'],'identity_source':a['source'],'identity_location':a['location'],'identity_conflict':a.get('identity_conflict',False)}
        if a.get('identity_records'):share['identity_records']=a['identity_records']
        if a.get('identity_class_reviews'):share['identity_class_reviews']=a['identity_class_reviews']
        if a.get('tradable') is False:share['tradable']=False
        if len(found)==1:
            p=found[0];share.update(issued=p['issued'],treasury=p['treasury'],quantity_source=p['source'],quantity_location=p['location'],precision=p['precision'],unit_evidence=p.get('unit_evidence'),position_date=p.get('position_date') or ref,position_valid_to=p.get('valid_to') or p.get('position_date') or ref)
            share['position_records']=p.get('position_records',[p])
            for key in ['position_basis','position_time','position_timezone','capital_document_id','capital_document_type','capital_document_version','source_reference']:
                if p.get(key):share[key]=p[key]
        conflict=next((item for item in conflicts if item['class_id']==a['class_id']),None)
        if conflict:
            share.update(quantity_conflict=True,position_records=conflict['records'],
                         quantity_conflict_reason='Fontes ou revisões divergem para a mesma classe e data; nenhuma quantidade foi escolhida pela ordem de coleta.')
        date_item=position_dates.get(a['class_id'])
        if date_item:
            share.update(date_item)
            sources=[{'source':p.get('source'),'location':p.get('location'),'record_id':p['capital_record_id'],
                      'capital_document_id':p.get('capital_document_id'),'source_reference':p.get('source_reference')}
                     for p in active_records if p['class_id']==a['class_id']]
            share.update(position_sources=sources,quantity_sources=sources)
            disagreements=[d for d in date_conflicts if d['class_id']==a['class_id']]
            if disagreements:share['conflict_dates']=disagreements
        quotes=_quotes_at(bundle,a['ticker'],target)
        if quotes:
            q=_select_quote(quotes)
            share.update(price=q['price'],price_date=q['date'],currency=q['currency'],adjusted=str(q['adjusted']).lower()=='true',price_source=q['source'],price_location=q['location'],price_evidence=q,price_provider=q.get('provider') or ('documented_import' if q.get('ingestion_mode')=='file_import' else 'brapi'))
            if a.get('identity_period_basis') in {'official_registry_snapshot','explicit_official_effective_date','explicit_effective_period','documented_kind_class_correction'} or a.get('identity_period_reviews'):
                share.update(identity_valid_from=a['valid_from'],identity_valid_to=a['valid_to'],
                             identity_price_compatible=a['valid_from']<=q['date']<=a['valid_to'])
            share['alternative_quotes']=[q for q in quotes if q is not share['price_evidence']]
        attempts=[t for t in bundle.get('provider_attempts',[]) if t['ticker']==a['ticker'] and t['reference']==ref]
        if attempts:share['provider_status']=attempts[-1]['status']
        yf_attempts=[t for t in bundle.get('yfinance_collection',{}).get('attempts',[]) if t['symbol']==str(a['ticker'])+'.SA']
        if yf_attempts:share['yfinance_status']=yf_attempts[-1]['status']
        evidence['classes'].append(share)
    from .capital import quantity
    def requires_price(c):
        try:return quantity(c.get('issued'))!=quantity(c.get('treasury'))
        except (ValueError,TypeError):return True
    needed=[c for c in evidence['classes'] if requires_price(c)]
    # Verifica cada classe no seu intervalo efetivo. Não projeta a posição de
    # outra classe, nem exige que uma única revisão contenha toda a cobertura.
    class_checks=[];required=[]
    quote_days={c['price_date'] for c in needed if c.get('price_date')}
    common_day=next(iter(quote_days)) if len(quote_days)==1 else None
    for c in needed:
        try:
            quote_day=c.get('price_date') or common_day
            begin,finish=sorted([date.fromisoformat(c['position_date']),date.fromisoformat(quote_day)])
        except (ValueError,TypeError,KeyError):
            class_checks.append({'class_id':c['class_id'],'ticker':c.get('ticker'),'verified':False,'mode':'missing','reviews':[]})
            continue
        interval={'class_id':c['class_id'],'ticker':c.get('ticker'),'from_date':begin.isoformat(),'to_date':finish.isoformat(),
                  'quote_date_basis':'class_price' if c.get('price_date') else 'common_valuation_date_without_class_price'}
        required.append(interval)
        reviews=_reviews_covering(events,c,begin,finish)
        invariance=_reviews_covering([e for e in events if e.get('evidence_kind')=='capital_invariance'],c,begin,finish)
        same=begin==finish and bool(c.get('quantity_source')) and c.get('position_basis') not in {'intraday','start_of_day'}
        class_checks.append({**interval,'verified':same or bool(reviews),'mode':'same_position' if same else 'documented_review' if reviews else 'missing','reviews':reviews,
                             'capital_invariance_verified':bool(invariance),'capital_invariance_reviews':invariance})
    evidence['events_required_intervals']=required
    evidence['events_class_checks']=class_checks
    if required:
        start=min(r['from_date'] for r in required);end=max(r['to_date'] for r in required)
        evidence['events_required_interval']=[start,end]
        if class_checks and all(c['verified'] for c in class_checks):
            used=[e for c in class_checks for e in c['reviews']]
            evidence.update(events_review='Posições documentais e fechamentos na mesma data; sem transporte temporal de quantidades.' if all(c['mode']=='same_position' for c in class_checks) else 'Cobertura documental completa dos intervalos efetivos por classe.',
                events_review_source='; '.join(sorted({e['source'] for e in used})) if used else positions[0]['source'],
                events_location='; '.join(sorted({e['location'] for e in used})) if used else positions[0]['location'],
                events_interval=[start,end],events_reviews_applicable=used)
    return evidence


def _reviews_covering(events,share,begin,finish):
    """União contínua de revisões positivas, com fonte e escopo pertinentes."""
    candidates=[]
    for event in events:
        if event.get('status')!='verified' or not all(event.get(k) for k in ('source','location','reason')):continue
        if event.get('class_id') and event['class_id'] not in {'*',share['class_id']}:continue
        if event.get('ticker') and event['ticker']!=share.get('ticker'):continue
        if event.get('evidence_kind')=='capital_invariance':
            quantities=event.get('quantities',[])
            if isinstance(quantities,str):
                import json
                try:quantities=json.loads(quantities)
                except (ValueError,TypeError):quantities=[]
            if not isinstance(quantities,(list,tuple,set)) or not {'issued','treasury'}.issubset(quantities):continue
        try:
            start,end=date.fromisoformat(event['from_date']),date.fromisoformat(event['to_date'])
        except (KeyError,ValueError,TypeError):continue
        if start>end or end<begin or start>finish:continue
        candidates.append((start,end,event))
    cursor=begin;selected=[]
    while cursor<=finish:
        options=[r for r in candidates if r[0]<=cursor<=r[1]]
        if not options:return []
        start,end,event=max(options,key=lambda r:(r[1],r[0],r[2]['source']))
        selected.append(event)
        if end>=finish:return selected
        cursor=end+timedelta(days=1)
    return selected
