"""Official statutory publication, keeping every issue/page distinct."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,httpx,ssl,pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidencias/etapa9/coverage/cosan_historical/gazette';OUT.mkdir(exist_ok=True)
manifest=[]
for n in [51,52,53,60]:
 url=f'https://diariooficial.imprensaoficial.com.br/doflash/prototipo/2020/Fevereiro/20/empresarial/pdf/pg_{n:04d}.pdf'
 # Use the OS trust roots, keeping certificate verification enabled.
 try:r=httpx.get(url,timeout=40,follow_redirects=True,verify=ssl.create_default_context())
 except Exception as e:
  manifest.append({'url':url,'collected_at':datetime.now(timezone.utc).isoformat(),'valid_pdf':False,'error':str(e),'gazette_page':n});continue
 b=r.content;h=hashlib.sha256(b).hexdigest()
 rec={'url':url,'collected_at':datetime.now(timezone.utc).isoformat(),'status':r.status_code,'bytes':len(b),'sha256':h,'gazette_page':n,'publication_date':'2020-02-20'}
 path=OUT/f'gazette_20200220_p{n}_{h[:12]}.pdf';path.write_bytes(b);rec['file']=path.relative_to(ROOT).as_posix()
 try:
  doc=pdfium.PdfDocument(b);texts=[]
  for i,p in enumerate(doc):
   tp=p.get_textpage();texts.append({'page':i+1,'text':tp.get_text_range()});tp.close();p.close()
  doc.close();p=path.with_suffix('.json');p.write_text(json.dumps(texts,ensure_ascii=False,indent=2),encoding='utf-8');rec['extracted_pages']=p.relative_to(ROOT).as_posix();rec['valid_pdf']=True
 except Exception as e:rec.update(valid_pdf=False,error=str(e))
 manifest.append(rec)
(OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'pages':len(manifest),'valid':sum(s['valid_pdf'] for s in manifest)}))
