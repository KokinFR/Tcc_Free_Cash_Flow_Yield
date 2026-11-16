"""Livros próprios/administradores do mês; não infere eficácia nem invariância."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
import csv,io,json,re,zipfile,hashlib
import httpx,pypdfium2 as pdf
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/evidencias/etapa9/coverage/monthly';OUT.mkdir(exist_ok=True)
TARGETS={'56720428000163','84683408000103','88610191000154'}
def now():return datetime.now(timezone.utc).isoformat()
def sha(b):return hashlib.sha256(b).hexdigest()
def save(p,o):p.write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf-8')
archive=ROOT/'docs/evidencias/etapa7/research/ipe_2026_recheck.zip'
with zipfile.ZipFile(archive) as z:
    member=next(n for n in z.namelist() if n.endswith('.csv'))
    rows=[r for r in csv.DictReader(io.TextIOWrapper(z.open(member),encoding='latin-1'),delimiter=';') if
          re.sub(r'\D','',r['CNPJ_Companhia']) in TARGETS and r['Data_Referencia'][:7]=='2025-12' and 'Mobili' in r['Categoria']]
save(OUT/'index.json',{'source_archive':archive.relative_to(ROOT).as_posix(),'sha256':sha(archive.read_bytes()),'rows':rows})
def fetch(row):
    cnpj=re.sub(r'\D','',row['CNPJ_Companhia']);seq=re.search(r'numSequencia=(\d+)',row['Link_Download']).group(1)
    path=OUT/f'{cnpj}_{seq}_v{row["Versao"]}.pdf'
    record={'cnpj':cnpj,'ipe':row,'url':row['Link_Download'],'collected_at':now(),'attempts':[]}
    if path.is_file() and path.read_bytes().startswith(b'%PDF'):
        data=path.read_bytes();record['reused_saved_response']=True
    else:
        data=None
        for url in [row['Link_Download'].replace('/ENET/','/ENETCONSULTA/').replace('Tela=ext','Tela=99'),row['Link_Download']]:
            try:
                r=httpx.get(url,follow_redirects=True,timeout=35);raw=r.content
                record['attempts'].append({'url':url,'status':r.status_code,'bytes':len(raw),'sha256':sha(raw)})
                if r.status_code==200 and raw.startswith(b'%PDF'):data=raw;path.write_bytes(data);break
            except Exception as exc:record['attempts'].append({'url':url,'error':str(exc)})
    if data is None:record['status']='source_unavailable';return record
    record.update(status='pdf_obtained',file=path.relative_to(ROOT).as_posix(),sha256=sha(data))
    doc=pdf.PdfDocument(data);pages=[]
    for i,page in enumerate(doc):
        tp=page.get_textpage();pages.append({'page':i+1,'text':tp.get_text_range()});tp.close();page.close()
    doc.close();texts=path.with_suffix('.json');save(texts,pages);record.update(extracted_pages=texts.relative_to(ROOT).as_posix(),pages=len(pages))
    return record
with ThreadPoolExecutor(max_workers=3) as pool:records=list(pool.map(fetch,rows))
save(OUT/'manifest.json',records)
print(json.dumps({'rows':len(rows),'pdfs':sum(r['status']=='pdf_obtained' for r in records)},ensure_ascii=True))
