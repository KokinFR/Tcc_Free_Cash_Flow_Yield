"""Primary source collection for stage 10; no production records are changed."""
from pathlib import Path
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
import argparse, csv, hashlib, io, json, re, zipfile
import httpx, pymupdf as fitz

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/evidencias/etapa10/capital'
SOURCE = OUT / 'sources'
SOURCE.mkdir(parents=True, exist_ok=True)
IDS = {'00864214000106', '02255187000108', '03342704000130', '61351532000168', '61584140000149', '84683408000103', '88610191000154', '12420164000157', '15141799000103', '61374161000130'}
IDS.update({'02429144000193','09114805000130','17245234000100','42278473000103','61486650000183','82901000000127'})
def now(): return datetime.now(timezone.utc).isoformat()
def dump(p, obj): p.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding='utf-8')
def sha(b): return hashlib.sha256(b).hexdigest()
index = {}
for name in ['docs/evidencias/etapa5/historical/ipe2025.zip', 'docs/evidencias/etapa7/research/ipe_2026_recheck.zip']:
    path = ROOT / name
    archive_hash = sha(path.read_bytes())
    with zipfile.ZipFile(path) as z:
        for member in z.namelist():
            if not member.endswith('.csv'): continue
            b=z.read(member)
            try: txt=b.decode('utf-8-sig')
            except UnicodeDecodeError: txt=b.decode('latin1')
            for row in csv.DictReader(io.StringIO(txt), delimiter=';'):
                cid=re.sub(r'\D', '', row.get('CNPJ_Companhia',''))
                if cid not in IDS: continue
                row.update(cnpj=cid, index_archive=name, index_archive_sha256=archive_hash)
                index[row['Link_Download']]=row
dump(OUT/'primary_index_v2.json', {'rows':list(index.values())})
ap=argparse.ArgumentParser();ap.add_argument('--seq',nargs='+',default=[]);args=ap.parse_args()
def fetch(row):
    seq=re.search(r'numSequencia=(\d+)', row['Link_Download']).group(1)
    stem=f'{row["cnpj"]}_{seq}_v{row["Versao"]}'
    meta=SOURCE/(stem+'.json')
    if meta.exists(): return json.loads(meta.read_text(encoding='utf-8'))
    record={'cnpj':row['cnpj'],'ipe':row,'url':row['Link_Download'],'started_at':now(),'attempts':[]}
    for url in [row['Link_Download'].replace('/ENET/','/ENETCONSULTA/').replace('Tela=ext','Tela=99'), row['Link_Download']]:
        try:
            res=httpx.get(url,follow_redirects=True,timeout=25);b=res.content;h=sha(b)
            file=SOURCE/(stem+'_'+h[:12]+('.pdf' if b.startswith(b'%PDF') else '.response'))
            file.write_bytes(b)
            attempt={'url':url,'status':res.status_code,'bytes':len(b),'sha256':h,'file':file.relative_to(ROOT).as_posix(),'collected_at':now()}
            record['attempts'].append(attempt)
            if res.status_code==200 and b.startswith(b'%PDF'):
                with fitz.open(file) as doc:
                    pages=[{'page':i+1,'text':p.get_text()} for i,p in enumerate(doc)]
                pf=SOURCE/(stem+'_pages.json');dump(pf,pages)
                record.update(status='retrieved',file=file.relative_to(ROOT).as_posix(),sha256=h,bytes=len(b),pages=len(pages),extracted_pages=pf.relative_to(ROOT).as_posix())
                break
        except Exception as exc: record['attempts'].append({'url':url,'error':str(exc),'at':now()})
    record.setdefault('status','source_unavailable');record['finished_at']=now();dump(meta,record)
    return record
rows=[row for row in index.values() if re.search(r'numSequencia=(\d+)',row['Link_Download']).group(1) in args.seq]
with ThreadPoolExecutor(max_workers=4) as pool: results=list(pool.map(fetch,rows))
print(json.dumps([{'cnpj':r['cnpj'],'status':r['status'],'file':r.get('file'),'pages':r.get('pages')} for r in results]))
