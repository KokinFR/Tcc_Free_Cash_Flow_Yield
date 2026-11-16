"""Última busca documental das lacunas temporais reais, sem alterar mercado."""
from pathlib import Path
from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor
import csv,io,json,re,sys,zipfile,hashlib
import httpx,pypdfium2 as pdf
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import latest_run,read_json,write_json,digest,now
from fcf.market_batch import build_evidence
from fcf.market import validate_market
out=ROOT/'docs/evidencias/etapa8/final_review/remaining_ledgers';out.mkdir(exist_ok=True)
run=latest_run('current');bundle=read_json(ROOT/'data/market/bundle.json');targets={}
for c in run['companies']:
    if c['flow']['fcf'] is None or c['yield_percent'] is not None:continue
    evidence=build_evidence(bundle,c['document'],c['capital_raw'])
    result=validate_market(c['capital_raw'],evidence,c['document'])
    flags=result['checks']
    if not flags['events'] and all(flags[k] for k in ['identity','quantities','prices']):targets[c['cnpj']]=c['document']
archive=ROOT/'docs/evidencias/etapa7/research/ipe_2026_recheck.zip'
with zipfile.ZipFile(archive) as z:
    name=next(n for n in z.namelist() if n.endswith('.csv'))
    rows=[r for r in csv.DictReader(io.TextIOWrapper(z.open(name),encoding='latin-1'),delimiter=';') if
        (company:=re.sub(r'\D','',r['CNPJ_Companhia'])) in targets and
        r['Data_Referencia'][:7]==targets[company]['DT_REFER'][:7] and 'Mobili' in r['Categoria']]
write_json(out/'index.json',{'input_run':run['id'],'targets':targets,'source_archive':str(archive.relative_to(ROOT)),'archive_sha256':digest(archive),'rows':rows})
existing=list((ROOT/'docs/evidencias').rglob('*.pdf'))
def fetch(row):
    company=re.sub(r'\D','',row['CNPJ_Companhia']);seq=re.search(r'numSequencia=(\d+)',row['Link_Download'],re.I).group(1)
    record={'cnpj':company,'ipe':row,'url':row['Link_Download'],'checked_at':now()}
    prior=next((p for p in existing if company in p.name and re.search(r'(?<!\d)'+seq+r'(?!\d)',p.name)),None)
    if prior and prior.read_bytes().startswith(b'%PDF'):
        record.update(file=prior.relative_to(ROOT).as_posix(),sha256=digest(prior),reused_preserved_source=True);return record
    path=out/f'{company}_{seq}_v{row["Versao"]}.pdf';attempts=[]
    for url in [row['Link_Download'].replace('/ENET/','/ENETCONSULTA/').replace('Tela=ext','Tela=99'),row['Link_Download']]:
        try:
            response=httpx.get(url,follow_redirects=True,timeout=35);data=response.content
            attempts.append({'url':url,'http_status':response.status_code,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
            if response.status_code==200 and data.startswith(b'%PDF'):
                path.write_bytes(data);record.update(file=path.relative_to(ROOT).as_posix(),sha256=digest(path),collected_at=now(),attempts=attempts);return record
        except Exception as exc:attempts.append({'url':url,'error':str(exc)})
    record.update(status='source_unavailable',attempts=attempts);return record
with ThreadPoolExecutor(max_workers=3) as pool:records=list(pool.map(fetch,rows))
for r in records:
    if not r.get('file'):continue
    with pdf.PdfDocument(ROOT/r['file']) as document:texts=[{'page':i+1,'text':document[i].get_textpage().get_text_range()} for i in range(len(document))]
    stem=Path(r['file']).stem;target=out/(stem+'_pages.json');write_json(target,texts);r['extracted_pages']=target.relative_to(ROOT).as_posix();r['pages']=len(texts)
write_json(out/'manifest.json',records)
print(json.dumps({'targets':len(targets),'documents':len(rows),'pdfs':sum(bool(r.get('file')) for r in records),'failures':sum(not r.get('file') for r in records)}))
