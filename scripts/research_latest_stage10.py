"""Pesquisa primária limitada das candidatas latest; nunca transporta capital.

Os rótulos e as datas encontrados em PDF são pistas, sem promoção automática
para vigência. A associação documental e a revisão temporal continuam separadas.
"""
from pathlib import Path
from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor
from threading import Lock
import argparse,csv,hashlib,io,json,re,sys,zipfile
import httpx,pypdfium2 as pdf
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import latest_run,write_json,digest,now
OUT=ROOT/'docs/evidencias/etapa10/latest';OUT.mkdir(parents=True,exist_ok=True)
PDF_LOCK=Lock()
URL='https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/IPE/DADOS/ipe_cia_aberta_{year}.zip'

def targets():
    run=latest_run('latest')
    audit=json.loads((ROOT/'data/runs'/run['id']/'requirements_matrix.json').read_text(encoding='utf-8'))
    ids={r['cnpj'] for r in audit['rows'] if r['yield_percent'] is None and all(r['requirements'][k] for k in ('fcf','identity','quantities','prices'))}
    return run,[c for c in run['companies'] if c['cnpj'] in ids]

def index(refresh=False):
    run,companies=targets();cut=run['as_of'];year=cut[:4];path=OUT/f'ipe_{year}.zip';meta=OUT/f'ipe_{year}_source.json'
    if not path.exists() or refresh:
        if path.exists():raise ValueError('Use outro diretório para preservar coleta anterior.')
        response=httpx.get(URL.format(year=year),follow_redirects=True,timeout=60);response.raise_for_status()
        path.write_bytes(response.content);write_json(meta,{'source':URL.format(year=year),'file':path.relative_to(ROOT).as_posix(),
            'sha256':digest(path),'bytes':path.stat().st_size,'collected_at':now(),'http_status':response.status_code})
    source=json.loads(meta.read_text(encoding='utf-8'))
    if source['sha256']!=digest(path):raise ValueError('Índice CVM alterado')
    byid={c['cnpj']:c for c in companies}
    with zipfile.ZipFile(path) as z:
        member=next(n for n in z.namelist() if n.endswith('.csv'))
        rows=[dict(r,cnpj=re.sub(r'\D','',r['CNPJ_Companhia'])) for r in csv.DictReader(io.TextIOWrapper(z.open(member),encoding='latin-1'),delimiter=';')
              if re.sub(r'\D','',r['CNPJ_Companhia']) in byid and r['Data_Entrega'][:10]<=cut and r['Data_Referencia'][:10]<=cut]
    candidates=[];company_cases=[]
    for c in companies:
        cid=c['cnpj'];classes=c['market']['classes'];prices=[s['price_date'] for s in classes if s.get('price_date')]
        points=[s['position_date'] for s in classes if s.get('position_date')]
        start=min(points) if points else c['document']['DT_REFER']
        own=[r for r in rows if r['cnpj']==cid and r['Data_Referencia'][:10]>=start[:7]+'-01']
        monthly=[r for r in own if 'Mobili' in r['Categoria'] and any(x in r.get('Tipo','').lower() for x in ('companhia','consolidada','individual'))]
        # Uma referência mensal só cobre aquele mês; novembro parcial não vira mês completo.
        latest_month=max([r['Data_Referencia'][:7] for r in monthly] or [''])
        newest=[r for r in monthly if r['Data_Referencia'][:7]==latest_month]
        selected={}
        for r in newest:
            key=(r['Tipo'],r['Especie'],r['Data_Referencia'])
            if key not in selected or (int(r['Versao']),r['Data_Entrega'])>(int(selected[key]['Versao']),selected[key]['Data_Entrega']):selected[key]=r
        # Atos recentes são selecionados por assunto + categoria, preservando
        # aprovação e quantidade/data efetivas como requisitos independentes.
        events=[r for r in own if r['Data_Referencia'][:10]>=start and re.search(r'aç[õo]es|capital|recompra|bonifica|grupamento|desdobr|subscri|homologa|convers',r.get('Assunto',''),re.I)
                and 'Mobili' not in r['Categoria']]
        for r in list(selected.values())+events:
            if not any(x['Link_Download']==r['Link_Download'] for x in candidates):candidates.append(r)
        company_cases.append({'cnpj':cid,'name':c['name'],'run_id':run['id'],'annual_document':c['document'],
            'fcf':c['flow']['fcf'],'requested_date':cut,'class_intervals':[{k:s.get(k) for k in ('class_id','ticker','issued','treasury','position_date','price_date','currency','adjusted')} for s in classes],
            'position_earliest':start,'price_latest':max(prices) if prices else None,
            'monthly_reference_latest':latest_month or None,'monthly_documents':list(selected.values()),'event_documents':events,
            'source_limitation':'Mês do formulário, entrega e aprovação não são data da quantidade. Não se afirma invariância por índice vazio; documentos ainda exigem associação, escopo e vigência.',
            'active_records_modified':False})
    write_json(OUT/'index.json',{'created_at':now(),'input_run':run['id'],'requested_date':cut,'source':source,'companies':company_cases,'rows':candidates})
    print(json.dumps({'companies':len(companies),'documents':len(candidates),'monthly':sum(len(c['monthly_documents']) for c in company_cases),'event_candidates':sum(len(c['event_documents']) for c in company_cases)}),flush=True)

def fetch(limit=None,monthly_only=False,recent_events=False):
    data=json.loads((OUT/'index.json').read_text(encoding='utf-8'));rows=data['rows']
    if monthly_only:rows=[r for r in rows if 'Mobili' in r['Categoria']]
    if recent_events:
        from fcf.normalization import text
        strong=r'CANCELAMENTO|AUMENTO (?:DE |DO )?CAPITAL|REDUCAO (?:DE |DO )?CAPITAL|BONIFICAC|DESDOBRAMENTO|GRUPAMENTO|HOMOLOGAC|SUBSCRIC|CONVERSAO|RECOMPRA'
        possible=[r for r in rows if 'Mobili' not in r['Categoria'] and r['Data_Referencia'][:10]>='2026-10-01' and re.search(strong,text(r.get('Assunto','')))]
        newest={}
        for r in sorted(possible,key=lambda r:(r['Data_Referencia'],r['Data_Entrega'],int(r['Versao'])),reverse=True):
            items=newest.setdefault(r['cnpj'],[])
            if len(items)<2:items.append(r)
        rows=[r for values in newest.values() for r in values]
        write_json(OUT/'recent_event_selection.json',{'selection':'Até dois atos recentes por companhia, por natureza de capital; sem afirmar completude do histórico ou vigência pela aprovação.','rows':rows})
    rows=rows[:limit] if limit else rows
    folder=OUT/'sources';folder.mkdir(exist_ok=True)
    old=list((ROOT/'docs/evidencias').rglob('*.pdf'))
    def one(row):
        seq=re.search(r'numSequencia=(\d+)',row['Link_Download']).group(1);stem=f'{row["cnpj"]}_{seq}_v{row["Versao"]}';meta=folder/(stem+'.json')
        if meta.exists():return json.loads(meta.read_text(encoding='utf-8'))
        record={'cnpj':row['cnpj'],'ipe':row,'url':row['Link_Download'],'started_at':now(),'attempts':[]}
        prior=next((p for p in old if re.search(r'(?<!\d)'+seq+r'(?!\d)',p.name) and ('v'+str(row['Versao'])) in p.name),None)
        if prior and prior.read_bytes().startswith(b'%PDF'):
            record.update(file=prior.relative_to(ROOT).as_posix(),sha256=digest(prior),reused_preserved_source=True)
        else:
            for url in (row['Link_Download'].replace('/ENET/','/ENETCONSULTA/').replace('Tela=ext','Tela=99'),row['Link_Download']):
                try:
                    response=httpx.get(url,follow_redirects=True,timeout=25);raw=response.content;h=hashlib.sha256(raw).hexdigest()
                    path=folder/(stem+'_'+h[:12]+('.pdf' if raw.startswith(b'%PDF') else '.response'));path.write_bytes(raw)
                    record['attempts'].append({'url':url,'status':response.status_code,'bytes':len(raw),'file':path.relative_to(ROOT).as_posix(),'sha256':h,'collected_at':now()})
                    if response.status_code==200 and raw.startswith(b'%PDF'):
                        record.update(file=path.relative_to(ROOT).as_posix(),sha256=h);break
                except Exception as exc:record['attempts'].append({'url':url,'error':str(exc),'checked_at':now()})
        if record.get('file'):
            # PDFium proíbe chamadas simultâneas mesmo entre documentos distintos.
            # https://pypdfium2.readthedocs.io/en/stable/python_api.html
            with PDF_LOCK,pdf.PdfDocument(ROOT/record['file']) as doc:
                pages=[{'page':i+1,'text':doc[i].get_textpage().get_text_range()} for i in range(len(doc))]
            pagefile=folder/(stem+'_pages.json');write_json(pagefile,pages)
            record.update(status='retrieved',pages=len(pages),extracted_pages=pagefile.relative_to(ROOT).as_posix())
        else:record['status']='source_unavailable'
        record['finished_at']=now();write_json(meta,record);return record
    with ThreadPoolExecutor(max_workers=4) as pool:
        result=list(pool.map(one,rows))
    write_json(OUT/('monthly_source_manifest.json' if monthly_only else 'recent_event_source_manifest.json' if recent_events else 'source_manifest.json'),result)
    print(json.dumps({'requested':len(rows),'pdfs':sum(r['status']=='retrieved' for r in result),'failed':sum(r['status']!='retrieved' for r in result)}),flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('operation',choices=('index','fetch'));parser.add_argument('--limit',type=int);parser.add_argument('--monthly-only',action='store_true');parser.add_argument('--recent-events',action='store_true');args=parser.parse_args()
    index() if args.operation=='index' else fetch(args.limit,args.monthly_only,args.recent_events)
