from pathlib import Path
from datetime import datetime,timezone
import json,re,hashlib,httpx,pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent/'extra_events/batch3'
rows=json.loads((OUT/'remaining_notices_index.json').read_text(encoding='utf-8'))
rows=[r for r in rows if any('numSequencia='+n+'&' in r['Link_Download'] for n in ['981157','965261'])]
records=[]
for row in rows:
 seq=re.search(r'numSequencia=(\d+)',row['Link_Download']).group(1);p=OUT/f'notice_{seq}.pdf'
 record={'ipe':row,'file':p.relative_to(ROOT).as_posix(),'collected_at':datetime.now(timezone.utc).isoformat(),'attempts':[]}
 for url in [row['Link_Download'].replace('/ENET/','/ENETCONSULTA/').replace('Tela=ext','Tela=99'),row['Link_Download']]:
  response=httpx.get(url,follow_redirects=True,timeout=55);data=response.content
  a={'url':url,'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data),'status':response.status_code};record['attempts'].append(a)
  if data.startswith(b'%PDF'):
   p.write_bytes(data);record.update(a);break
  p.with_suffix('.response').write_bytes(data)
 else:record['error']='source_not_pdf'
 if 'error' not in record:
  pdf=pdfium.PdfDocument(p);texts=[]
  for page in pdf:
   tp=page.get_textpage();texts.append(tp.get_text_range());tp.close();page.close()
  pdf.close();record['pages']=len(texts);p.with_suffix('.txt').write_text('\n\n'.join(f'PHYSICAL PAGE {i+1}\n{s}' for i,s in enumerate(texts)),encoding='utf-8')
 records.append(record)
(OUT/'remaining_notices_manifest.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'selected':len(records),'pdfs':sum('pages' in r for r in records)},ensure_ascii=True))
