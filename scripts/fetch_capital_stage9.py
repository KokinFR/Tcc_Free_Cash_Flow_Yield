"""Coleta limitada de documentos identificados no índice primário da CVM."""
from pathlib import Path
from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor
import argparse,hashlib,json,re
import httpx,pypdfium2 as pdf
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidencias/etapa9/capital/sources';OUT.mkdir(parents=True,exist_ok=True)
ap=argparse.ArgumentParser();ap.add_argument('--seq',nargs='+',required=True);args=ap.parse_args()
index=json.loads((OUT.parent/'ipe_targets_index.json').read_text(encoding='utf-8'))['rows']
rows=[r for r in index if any('numSequencia='+s+'&' in r['Link_Download'] for s in args.seq)]
def now():return datetime.now(timezone.utc).isoformat()
def fetch(r):
 seq=re.search(r'numSequencia=(\d+)',r['Link_Download']).group(1);stem=f'{r["cnpj"]}_{seq}_v{r["Versao"]}';meta=OUT/(stem+'.json')
 if meta.exists():return json.loads(meta.read_text(encoding='utf-8'))
 rec={'ipe':r,'cnpj':r['cnpj'],'url':r['Link_Download'],'started_at':now(),'attempts':[]}
 for u in [r['Link_Download'].replace('/ENET/','/ENETCONSULTA/').replace('Tela=ext','Tela=99'),r['Link_Download']]:
  try:
   response=httpx.get(u,follow_redirects=True,timeout=30);b=response.content;h=hashlib.sha256(b).hexdigest()
   attempt={'url':u,'status':response.status_code,'bytes':len(b),'sha256':h,'collected_at':now()}
   raw=OUT/(stem+'_'+h[:12]+('.pdf' if b.startswith(b'%PDF') else '.response'));raw.write_bytes(b);attempt['file']=raw.relative_to(ROOT).as_posix();rec['attempts'].append(attempt)
   if response.status_code==200 and b.startswith(b'%PDF'):
    with pdf.PdfDocument(raw) as p:pages=[{'page':i+1,'text':p[i].get_textpage().get_text_range()} for i in range(len(p))]
    pf=OUT/(stem+'_pages.json');pf.write_text(json.dumps(pages,ensure_ascii=False,indent=2),encoding='utf-8')
    rec.update(status='retrieved',file=raw.relative_to(ROOT).as_posix(),sha256=h,pages=len(pages),extracted_pages=pf.relative_to(ROOT).as_posix());break
  except Exception as e:rec['attempts'].append({'url':u,'error':str(e),'at':now()})
 rec.setdefault('status','source_unavailable');rec['finished_at']=now();meta.write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding='utf-8');return rec
with ThreadPoolExecutor(max_workers=3) as p:out=list(p.map(fetch,rows))
print(json.dumps([{'cnpj':r['cnpj'],'url':r['url'],'status':r['status'],'pages':r.get('pages'),'file':r.get('file')} for r in out],ensure_ascii=True))
