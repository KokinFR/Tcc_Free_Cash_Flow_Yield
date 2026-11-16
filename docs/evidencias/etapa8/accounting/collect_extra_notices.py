"""Avisos selecionados a partir do indice oficial IPE2025 preservado."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
import json,hashlib,re,httpx,pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent/'extra_events'
rows=json.loads((OUT/'event_candidates_2025.json').read_text(encoding='utf-8'))
selected=[r for r in rows if any('numSequencia='+seq+'&' in r['Link_Download'] for seq in ['920478','980928','975905','985329','985330'])]
def fetch(row):
    url=row['Link_Download'].replace('/ENET/','/ENETCONSULTA/').replace('Tela=ext','Tela=99')
    seq=re.search(r'numSequencia=(\d+)',url).group(1);p=OUT/f'notice_{seq}_v{row["Versao"]}.pdf'
    record={'ipe':row,'url':url,'file':p.relative_to(ROOT).as_posix(),'collected_at':datetime.now(timezone.utc).isoformat()}
    r=httpx.get(url,follow_redirects=True,timeout=60);data=r.content
    record.update(status=r.status_code,bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
    if data.startswith(b'%PDF'):p.write_bytes(data)
    else:p.with_suffix('.response').write_bytes(data);record['error']='source_not_pdf'
    return record
with ThreadPoolExecutor(max_workers=3) as pool:records=list(pool.map(fetch,selected))
for r in records:
    if 'error' in r:continue
    p=ROOT/r['file'];pdf=pdfium.PdfDocument(p);texts=[]
    for page in pdf:
        tp=page.get_textpage();texts.append(tp.get_text_range());tp.close();page.close()
    pdf.close();r['pages']=len(texts)
    p.with_suffix('.txt').write_text('\n\n'.join(f'PHYSICAL PAGE {i+1}\n{s}' for i,s in enumerate(texts)),encoding='utf-8')
(OUT/'notices_manifest.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'selected':len(records),'pdfs':sum('pages' in r for r in records)},ensure_ascii=True))
