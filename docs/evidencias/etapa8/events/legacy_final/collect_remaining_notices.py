from pathlib import Path
from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor
import json,re,hashlib,httpx,pypdfium2 as pdfium
OUT=Path(__file__).resolve().parent
seqs={'991573','991578','931165','922753','949626','949627','989399','975146','975026','975542','990333','984374','984407','984391','990165'}
rows=json.loads((OUT/'remaining_ipe_index.json').read_text(encoding='utf8'))
def fetch(r):
    seq=re.search(r'numSequencia=(\d+)',r['Link_Download'])[1]
    path=OUT/f"{r['cnpj']}_ipe_{seq}_v{r['Versao']}.pdf"
    result=dict(ipe=r,file=path.name,url=r['Link_Download'],collected_at=datetime.now(timezone.utc).isoformat())
    try:
        if path.exists() and path.read_bytes().startswith(b'%PDF'):data=path.read_bytes();result['reused']=True
        else:
            # Official Tela99 variant resolves the CVM viewer redirect consistently.
            url=r['Link_Download'].replace('/ENET/','/ENETCONSULTA/').replace('Tela=ext','Tela=99')
            response=httpx.get(url,follow_redirects=True,timeout=80);data=response.content
            result.update(requested_url=url,final_url=str(response.url),status=response.status_code)
            if data.startswith(b'%PDF'):path.write_bytes(data)
            else:path.with_suffix('.response').write_bytes(data);result['error']='source_not_pdf'
        result.update(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
    except Exception as e:result['error']=str(e)
    return result
selected=[r for r in rows if re.search(r'numSequencia=(\d+)',r['Link_Download'])[1] in seqs]
with ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(fetch,selected))
for r in results:
    if 'error' in r:continue
    path=OUT/r['file']
    with pdfium.PdfDocument(path) as doc:pages=[{'page':i+1,'text':doc[i].get_textpage().get_text_range()} for i in range(len(doc))]
    path.with_suffix('.json').write_text(json.dumps(pages,ensure_ascii=False,indent=2),encoding='utf8')
    path.with_suffix('.txt').write_text('\n\n'.join(f"PHYSICAL PAGE {p['page']}\n{p['text']}" for p in pages),encoding='utf8');r['pages']=len(pages)
(OUT/'remaining_notices_manifest.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'requested':len(results),'pdfs':sum('pages' in r for r in results),'errors':[r for r in results if 'error' in r]},ensure_ascii=True))
