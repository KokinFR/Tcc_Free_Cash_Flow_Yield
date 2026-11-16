"""Tabelas de mercado em lote: nenhuma correspondência por nome/sufixo de ticker.

Assets, posições de capital, preços e revisões de eventos são fatos separados.
Importação é explícita; a coleta brapi somente aceita rawClose.
"""
from __future__ import annotations
import csv
import hashlib
import os
from datetime import date, datetime, timezone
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


def assets_at(bundle,doc,target):
    """Uma classe/ativo vigente pode ter vários registros cadastrais de origem.

    Duplicatas econômicas não são ações adicionais. Não une tickers, espécies ou
    subclasses diferentes e preserva conflitos e todos os registros sobrepostos.
    """
    selected=[dict(a) for a in bundle.get('assets',[]) if cnpj(a['cnpj'])==cnpj(doc['CNPJ_CIA']) and str(a['cvm']).zfill(6)==str(doc['CD_CVM']).zfill(6) and a['valid_from']<=target<=a['valid_to']]
    groups={}
    for a in selected:groups.setdefault((a['class_id'],a['kind'],a['ticker']),[]).append(a)
    result=[]
    for records in groups.values():
        a=dict(records[0])
        if len(records)>1:a['identity_records']=records
        a['identity_conflict']=any(r.get('identity_conflict') for r in records)
        result.append(a)
    return result


def collect_identities(year, destination:Path, archive_path=None):
    """Coleta automática FCA CVM. Usa a identidade completa da versão das seções.

    Vigência limitada ao ano cadastral; não retrocede tickers de 2025 até 2010.
    Units e instrumentos sem classe resolvida são guardados, não somados a ações.
    """
    import io,zipfile
    import pandas as pd
    from .normalization import text
    url=f'https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FCA/DADOS/fca_cia_aberta_{year}.zip'
    if archive_path:raw=Path(archive_path).read_bytes()
    else:
        response=httpx.get(url,timeout=120,follow_redirects=True);response.raise_for_status();raw=response.content
    sha=hashlib.sha256(raw).hexdigest()
    path=destination/'identity_snapshots'/f'{sha}.zip';path.parent.mkdir(parents=True,exist_ok=True)
    if not path.exists():path.write_bytes(raw)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        def load(name):return pd.read_csv(z.open(f'fca_cia_aberta_{name}_{year}.csv'),sep=';',encoding='latin-1',dtype=str,keep_default_na=False)
        assets=load('valor_mobiliario');general=load('geral')
    keys=['CNPJ_Companhia','Data_Referencia','Versao','ID_Documento']
    merged=assets.merge(general[keys+['Codigo_CVM']],on=keys,validate='many_to_one')
    import re
    rows=[];excluded=[]
    for r in merged.to_dict('records'):
        if text(r['Mercado'])!='BOLSA' or r['Sigla_Entidade_Administradora']!='B3' or not r['Codigo_Negociacao']:continue
        kind={'ACOES ORDINARIAS':'ON','ACOES PREFERENCIAIS':'PN'}.get(text(r['Valor_Mobiliario']))
        if not kind or not re.fullmatch(r'[A-Z]{4}\d{1,2}',r['Codigo_Negociacao']):
            excluded.append({'ticker':r['Codigo_Negociacao'],'cnpj':cnpj(r['CNPJ_Companhia']),'instrument':r['Valor_Mobiliario'],'composition':r['Composicao_BDR_Unit']});continue
        cls=r['Sigla_Classe_Acao_Preferencial'] or kind
        start=max(r['Data_Inicio_Negociacao'] or f'{year}-01-01',f'{year}-01-01')
        end=min(r['Data_Fim_Negociacao'] or f'{year}-12-31',f'{year}-12-31')
        if start>end:continue
        rows.append({'cnpj':cnpj(r['CNPJ_Companhia']),'cvm':r['Codigo_CVM'].zfill(6),'class_id':cls,'kind':kind,
                     'ticker':r['Codigo_Negociacao'],'valid_from':start,'valid_to':end,'source':url,
                     'location':f"valor_mobiliario + geral; FCA ID {r['ID_Documento']}, referência {r['Data_Referencia']}, versão {r['Versao']}", 'identity_sha256':sha})
    # Duplicatas exatas de negociação são uma evidência, não ações adicionais.
    rows=list({tuple(r[k] for k in ['cnpj','class_id','ticker','valid_from','valid_to']):r for r in rows}.values())
    for r in rows:
        r['identity_conflict']=len({x['kind'] for x in rows if (x['cnpj'],x['ticker'])==(r['cnpj'],r['ticker'])})>1
    bundle=read_json(destination/'bundle.json',{})
    other=[r for r in bundle.get('assets',[]) if not (r['valid_from']>=f'{year}-01-01' and r['valid_to']<=f'{year}-12-31')]
    bundle['assets']=other+rows
    bundle.setdefault('manifest',{})['identity_collection']={'year':year,'url':url,'sha256':sha,'retrieved_at':now(),'mode':'automatic_cvm_fca','coverage_policy':2,'assets':len(rows),'companies':len({r['cnpj'] for r in rows})}
    bundle['manifest'].setdefault('identity_collections',{})[str(year)]=bundle['manifest']['identity_collection']
    coverage=[]
    by_identity={}
    for item in assets.to_dict('records'):by_identity.setdefault((cnpj(item['CNPJ_Companhia']),item['ID_Documento']),[]).append(item)
    for r in general.to_dict('records'):
        company=cnpj(r['CNPJ_Companhia']);records=by_identity.get((company,r['ID_Documento']),[])
        equity=[x for x in records if text(x['Mercado'])=='BOLSA' and x['Sigla_Entidade_Administradora']=='B3' and text(x['Valor_Mobiliario']) in {'ACOES ORDINARIAS','ACOES PREFERENCIAIS'}]
        units=[x for x in records if text(x['Mercado'])=='BOLSA' and x['Sigla_Entidade_Administradora']=='B3' and text(x['Valor_Mobiliario'])=='UNITS']
        def intervals(items):return [{'start':x['Data_Inicio_Negociacao'],'end':x['Data_Fim_Negociacao'],'ticker':x['Codigo_Negociacao']} for x in items]
        coverage.append({'cnpj':company,'cvm':r['Codigo_CVM'].zfill(6),'year':year,'document_id':r['ID_Documento'],
            'status':'equity_declared' if equity else 'unit_only' if units else 'no_equity_declared',
            'equity_intervals':intervals(equity),'unit_intervals':intervals(units),'source':url})
    bundle.setdefault('issuer_coverage',{})[str(year)]=coverage
    write_json(destination/'bundle.json',bundle);write_json(destination/f'excluded_instruments_{year}.json',excluded)
    return bundle['manifest']['identity_collection']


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
        keycols={'assets':['cnpj','class_id','valid_from'], 'capital':['cnpj','document_id','class_id'], 'quotes':['ticker','date'], 'events':['cnpj','document_id']}[name]
        keys=[tuple(r[k] for k in keycols) for r in rows]
        if len(keys)!=len(set(keys)):raise ValueError(f'{name}: fatos duplicados')
        sha=hashlib.sha256(path.read_bytes()).hexdigest()
        saved=destination/'imports'/sha/path.name;saved.parent.mkdir(parents=True,exist_ok=True)
        if not saved.exists():saved.write_bytes(path.read_bytes())
        manifest['files'][name]={'sha256':sha,'rows':len(rows),'path':str(saved)}
        bundle[name]=rows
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


def build_evidence(bundle,doc,capital,valuation_date=None,latest=False):
    """Gera evidências parciais por identidade: cada lacuna permanece distinguível."""
    ref=doc['DT_REFER'];target=valuation_date or ref;company=doc['CNPJ_CIA']
    assets=assets_at(bundle,doc,target)
    if not assets:return None
    positions=[p for p in bundle.get('capital',[]) if p['cnpj']==company and p['document_id']==doc['ID_DOC'] and p['reference']==ref and str(p['version'])==doc['VERSAO']]
    if latest and positions:
        eligible=[p for p in positions if (p.get('position_date') or ref)<=target]
        chosen_date=max((p.get('position_date') or ref for p in eligible),default=ref)
        positions=[p for p in eligible if (p.get('position_date') or ref)==chosen_date]
    events=[e for e in bundle.get('events',[]) if e['cnpj']==company and e['document_id']==doc['ID_DOC'] and e['reference']==ref]
    evidence={'cnpj':company,'document_id':doc['ID_DOC'],'reference':ref,'classes':[], 'batch_manifest':bundle.get('manifest'), 'classes_source':assets[0]['source'], 'all_classes_verified':bool(positions), 'position_reconciliation':positions}
    evidence.update(valuation_mode='latest' if latest else 'retrospective',valuation_date=target,
                    position_date=(positions[0].get('position_date') or ref) if positions else None,
                    position_valid_to=min(p.get('valid_to') or p.get('position_date') or ref for p in positions) if positions else None)
    scales={p['scale'] for p in positions}
    if len(scales)==1 and next(iter(scales)) in {'1','1000','1000000'}:
        evidence['capital_scale']=float(next(iter(scales)));evidence['capital_scale_source']=positions[0]['source']
    # Contagens exatas documentadas substituem a representação sem precisão;
    # não se inventa fator para recuperar casas perdidas do CSV.
    if positions and all(p['precision']=='exact_override' and p.get('reconciliation_reason') for p in positions) and len(capital)==1:
        evidence['exact_capital_override']={'source':positions[0]['source'],'location':positions[0]['location'],
            'reason':positions[0]['reconciliation_reason'],'raw_values':{k:v for k,v in capital[0].items() if k.startswith('QT_ACAO_')}}
    for p in positions:
        if p['class_id'] not in {a['class_id'] for a in assets}:
            assets.append({'cnpj':company,'cvm':doc['CD_CVM'],'class_id':p['class_id'],'kind':p.get('kind'),
                           'ticker':None,'source':p['source'],'location':p['location'],'tradable':False})
    for a in assets:
        found=[p for p in positions if p['class_id']==a['class_id']]
        share={'class_id':a['class_id'],'kind':a['kind'],'ticker':a['ticker'],'identity_source':a['source'],'identity_location':a['location'],'identity_conflict':a.get('identity_conflict',False)}
        if a.get('identity_records'):share['identity_records']=a['identity_records']
        if a.get('tradable') is False:share['tradable']=False
        if len(found)==1:
            p=found[0];share.update(issued=p['issued'],treasury=p['treasury'],quantity_source=p['source'],quantity_location=p['location'],precision=p['precision'],unit_evidence=p.get('unit_evidence'),position_date=p.get('position_date') or ref)
        quotes=[q for q in bundle.get('quotes',[])+bundle.get('yfinance_quotes',[]) if q['ticker']==a['ticker'] and 0<=(date.fromisoformat(target)-date.fromisoformat(q['date'])).days<=7]
        if quotes:
            def usable(q):
                try:return str(q.get('adjusted')).lower()=='false' and q.get('currency')=='BRL' and bool(q.get('source')) and number(q.get('price'))>0
                except (ValueError,TypeError):return False
            verified=[q for q in quotes if usable(q)]
            def priority(q):return (q['date'],2 if q.get('ingestion_mode')=='file_import' else 0 if q.get('provider')=='yfinance' else 1)
            q=max(verified or quotes,key=priority)
            share.update(price=q['price'],price_date=q['date'],currency=q['currency'],adjusted=str(q['adjusted']).lower()=='true',price_source=q['source'],price_location=q['location'],price_evidence=q,price_provider=q.get('provider') or ('documented_import' if q.get('ingestion_mode')=='file_import' else 'brapi'))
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
    dates=[c['price_date'] for c in needed if c.get('price_date')]
    position_dates=[p.get('position_date') or ref for p in positions]
    # O intervalo pertinente é entre as posições utilizadas e os pregões, não
    # até o dia solicitado (que pode ser posterior ao último fechamento).
    if dates and position_dates:
        boundaries=dates+position_dates
        start,end=min(boundaries),max(boundaries)
        evidence['events_required_interval']=[start,end]
        applicable=[e for e in events if e['status']=='verified' and e.get('source') and e.get('reason') and e['from_date']<=start and e['to_date']>=end]
        if applicable:
            e=min(applicable,key=lambda e:((date.fromisoformat(e['to_date'])-date.fromisoformat(e['from_date'])).days,e['from_date'],e['source']))
            evidence.update(events_review=e['reason'],events_review_source=e['source'],events_location=e['location'],events_interval=[e['from_date'],e['to_date']],events_reviews_applicable=applicable)
        # Uma classe totalmente em tesouraria não exige cotação nem cria um
        # intervalo artificial. Quantidades ausentes não são tratadas como zero.
        if start==end and needed and len(dates)==len(needed):
            evidence.update(events_review='Posição documental e fechamento na mesma data; sem transporte temporal de quantidades.',events_review_source=positions[0]['source'],events_interval=[start,end])
    return evidence
