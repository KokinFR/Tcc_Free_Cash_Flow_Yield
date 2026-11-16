"""Fontes mensais/anuais das demais candidatas do lote3, sem alterar resultados."""
from pathlib import Path
from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor
import json,csv,io,re,zipfile,hashlib,httpx,pypdfium2 as pdfium,argparse
parser=argparse.ArgumentParser()
parser.add_argument('--batch',default='batch3_proposals.json')
parser.add_argument('--out',default='batch3')
parser.add_argument('--cnpjs',default='07047251000170,07415333000120,09229201000130,14110585000107,60746948000112,61065751000180,64904295000103')
args=parser.parse_args()
ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent/'extra_events'/args.out;OUT.mkdir(exist_ok=True)
targets=set(args.cnpjs.split(','))
capital=json.loads((ROOT/'docs/evidencias/etapa8/capital'/args.batch).read_text(encoding='utf-8'))['capital']
caps={r['cnpj']:r for r in capital if r['cnpj'] in targets}
archive=ROOT/'docs/evidencias/etapa7/research/ipe_2026_recheck.zip'
with zipfile.ZipFile(archive) as z:
 n=next(n for n in z.namelist() if n.endswith('.csv'))
 rows=[r for r in csv.DictReader(io.TextIOWrapper(z.open(n),encoding='latin1'),delimiter=';') if re.sub(r'\D','',r['CNPJ_Companhia']) in caps]
monthly=[r for r in rows if 'Mobili' in r['Categoria'] and r['Data_Referencia'][:7]==caps[re.sub(r'\D','',r['CNPJ_Companhia'])]['reference'][:7]]
(OUT/'index.json').write_text(json.dumps({'archive':archive.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'monthly':monthly,'capital':list(caps.values())},ensure_ascii=False,indent=2),encoding='utf-8')
def fetch(row):
 c=re.sub(r'\D','',row['CNPJ_Companhia']);seq=re.search(r'numSequencia=(\d+)',row['Link_Download']).group(1)
 p=OUT/f"{c}_monthly_{seq}_v{row['Versao']}.pdf"
 r={'cnpj':c,'ipe':row,'file':p.relative_to(ROOT).as_posix(),'url':row['Link_Download'].replace('/ENET/','/ENETCONSULTA/').replace('Tela=ext','Tela=99'),'collected_at':datetime.now(timezone.utc).isoformat()}
 try:
  if p.exists():data=p.read_bytes();r['reused']=True
  else:
   response=httpx.get(r['url'],follow_redirects=True,timeout=60);data=response.content;r.update(status=response.status_code,final_url=str(response.url))
   if not data.startswith(b'%PDF'):
    response=httpx.get(row['Link_Download'],follow_redirects=True,timeout=60);data=response.content;r.update(status=response.status_code,final_url=str(response.url))
   if data.startswith(b'%PDF'):p.write_bytes(data)
   else:p.with_suffix('.response').write_bytes(data);r['error']='source_not_pdf'
  r.update(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
 except Exception as exc:r['error']=str(exc)
 return r
with ThreadPoolExecutor(max_workers=3) as pool:records=list(pool.map(fetch,monthly))
def extract(p):
 pdf=pdfium.PdfDocument(p);texts=[]
 for page in pdf:
  tp=page.get_textpage();texts.append(tp.get_text_range());tp.close();page.close()
 pdf.close();p.with_suffix('.txt').write_text('\n\n'.join(f'PHYSICAL PAGE {i+1}\n{s}' for i,s in enumerate(texts)),encoding='utf-8')
 return len(texts)
for r in records:
 if 'error' not in r:r['pages']=extract(ROOT/r['file'])
(OUT/'monthly_manifest.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
annual=[]
for c,cap in caps.items():
 package=ROOT/'docs/evidencias/etapa8/capital/annual'/f"dfp_{c}_{cap['document_id']}_v{cap['version']}.zip"
 with zipfile.ZipFile(package) as z:
  member=next(n for n in z.namelist() if n.lower().endswith('.pdf'));data=z.read(member)
 p=OUT/f"{c}_native_{cap['document_id']}_v{cap['version']}.pdf";p.write_bytes(data)
 annual.append({'cnpj':c,'capital':cap,'url':cap['source'],'file':p.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(data).hexdigest(),
  'package':package.relative_to(ROOT).as_posix(),'package_sha256':hashlib.sha256(package.read_bytes()).hexdigest(),'member':member,'pages':extract(p)})
(OUT/'annual_manifest.json').write_text(json.dumps(annual,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'companies':len(caps),'monthly_requested':len(monthly),'pdfs':sum('pages' in r for r in records),'annual':len(annual)},ensure_ascii=True))
