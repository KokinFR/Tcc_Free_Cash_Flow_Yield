"""Retificacao e livro posterior: datas efetivas nao sao presumidas."""
from pathlib import Path
from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor
import zipfile,io,csv,json,re,hashlib,httpx,pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent/'extra_events'
archive=ROOT/'docs/evidencias/etapa7/research/ipe_2026_recheck.zip'
with zipfile.ZipFile(archive) as z:
 n=next(n for n in z.namelist() if n.endswith('.csv'))
 rows=[r for r in csv.DictReader(io.TextIOWrapper(z.open(n),encoding='latin1'),delimiter=';') if re.sub(r'\D','',r['CNPJ_Companhia'])=='03220438000173' and r['Data_Referencia'].startswith('2026-01') and ('Mobili' in r['Categoria'] or ('05'==r['Data_Referencia'][-2:] and 'Aviso' in r['Categoria']))]
(OUT/'equatorial_followup_index.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
selected=[{'ipe':r,'url':r['Link_Download'].replace('/ENET/','/ENETCONSULTA/').replace('Tela=ext','Tela=99'),
           'file':f"equatorial_{re.search(r'numSequencia=(\d+)',r['Link_Download']).group(1)}_v{r['Versao']}.pdf"} for r in rows]
selected.append({'url':'https://api.mziq.com/mzfilemanager/v2/d/62b21cba-838c-49a4-aaef-e0fb2350c169/c6b4bcbc-d01f-481d-33ed-be0d94186e0c?origin=2','file':'equatorial_20260105_retificacao_issuer.pdf','kind':'issuer_notice'})
def fetch(r):
 r['collected_at']=datetime.now(timezone.utc).isoformat()
 try:
  response=httpx.get(r['url'],follow_redirects=True,timeout=60);data=response.content
  r.update(status=response.status_code,bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),final_url=str(response.url))
  p=OUT/r['file']
  if data.startswith(b'%PDF'):p.write_bytes(data)
  else:p.with_suffix('.response').write_bytes(data);r['error']='source_not_pdf'
 except Exception as exc:r['error']=str(exc)
 return r
with ThreadPoolExecutor(max_workers=3) as pool:records=list(pool.map(fetch,selected))
for r in records:
 if 'error' in r:continue
 p=OUT/r['file'];pdf=pdfium.PdfDocument(p);texts=[]
 for page in pdf:
  tp=page.get_textpage();texts.append(tp.get_text_range());tp.close();page.close()
 pdf.close();r['pages']=len(texts)
 p.with_suffix('.txt').write_text('\n\n'.join(f'PHYSICAL PAGE {i+1}\n{s}' for i,s in enumerate(texts)),encoding='utf-8')
(OUT/'equatorial_followup_manifest.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'selected':len(records),'pdfs':sum('pages' in r for r in records)},ensure_ascii=True))
