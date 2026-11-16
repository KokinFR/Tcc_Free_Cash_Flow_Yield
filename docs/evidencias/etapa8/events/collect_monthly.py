"""Informes mensais oficiais por CNPJ/período; escopo próprio é conferido no PDF."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
import zipfile,io,csv,json,re,hashlib
import httpx,pypdfium2 as pdfium

ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent/'monthly';OUT.mkdir(exist_ok=True)
targets={'01896779000138','00000000000191','02800026000140','06047087000139','09288252000132','33839910000111','60840055000131','92690783000109'}
archive=ROOT/'docs/evidencias/etapa7/research/ipe_2026_recheck.zip'
with zipfile.ZipFile(archive) as z:
    member=next(n for n in z.namelist() if n.endswith('.csv'))
    rows=[r for r in csv.DictReader(io.TextIOWrapper(z.open(member),encoding='latin1'),delimiter=';')
          if re.sub(r'\D','',r['CNPJ_Companhia']) in targets and r['Data_Referencia'].startswith('2025-12') and 'Mobili' in r['Categoria']]
# Keep all versions, since a superseded ledger can reveal a conflict.
(OUT/'index.json').write_text(json.dumps({'source_archive':archive.relative_to(ROOT).as_posix(),
    'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'rows':rows},ensure_ascii=False,indent=2),encoding='utf8')

def fetch(row):
    cnpj=re.sub(r'\D','',row['CNPJ_Companhia']);seq=re.search(r'numSequencia=(\d+)',row['Link_Download'],re.I)
    name=f"{cnpj}_{seq.group(1) if seq else row['Protocolo_Entrega']}_v{row['Versao']}.pdf"
    record={'cnpj':cnpj,'file':name,'ipe':row,'url':row['Link_Download'],'collected_at':datetime.now(timezone.utc).isoformat()}
    try:
        path=OUT/name
        response=httpx.get(record['url'],follow_redirects=True,timeout=70)
        data=response.content;record['status']=response.status_code
        if not data.startswith(b'%PDF'):
            response=httpx.get(record['url'].replace('/ENET/','/ENETCONSULTA/'),follow_redirects=True,timeout=70)
            data=response.content;record['final_url']=str(response.url);record['status']=response.status_code
        record.update(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
        if not data.startswith(b'%PDF'):record['error']='source_not_pdf';path.with_suffix('.response').write_bytes(data);return record
        path.write_bytes(data)
    except Exception as exc:record['error']=str(exc)
    return record

with ThreadPoolExecutor(max_workers=3) as pool:results=list(pool.map(fetch,rows))
for record in results:
    if 'error' in record:continue
    try:
        path=OUT/record['file']
        with pdfium.PdfDocument(path) as pdf:
            texts=[pdf[i].get_textpage().get_text_range() for i in range(len(pdf))]
        path.with_suffix('.txt').write_text('\n\n'.join(f'PHYSICAL PAGE {i+1}\n{t}' for i,t in enumerate(texts)),encoding='utf8')
        record['pages']=len(texts)
    except Exception as exc:record['error']=str(exc)
(OUT/'manifest.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'records':len(rows),'pdfs':sum('pages' in x for x in results),'errors':sum('error' in x for x in results)},ensure_ascii=True))
