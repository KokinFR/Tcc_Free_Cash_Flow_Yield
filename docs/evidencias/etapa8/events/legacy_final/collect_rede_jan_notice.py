from pathlib import Path
from datetime import datetime,timezone
import json,httpx,hashlib,pypdfium2 as pdfium
OUT=Path(__file__).resolve().parent
r=next(r for r in json.loads((OUT/'rede_jan_ipe_index.json').read_text(encoding='utf8')) if r['Data_Referencia']=='2026-01-30')
url=r['Link_Download'].replace('/ENET/','/ENETCONSULTA/').replace('Tela=ext','Tela=99');file=OUT/'61584140000149_ipe_996389_v1.pdf'
response=httpx.get(url,follow_redirects=True,timeout=75);data=response.content
result=dict(ipe=r,url=r['Link_Download'],requested_url=url,final_url=str(response.url),status=response.status_code,sha256=hashlib.sha256(data).hexdigest(),bytes=len(data),collected_at=datetime.now(timezone.utc).isoformat())
if data.startswith(b'%PDF'):
    file.write_bytes(data)
    with pdfium.PdfDocument(file) as pdf:pages=[dict(page=i+1,text=pdf[i].get_textpage().get_text_range()) for i in range(len(pdf))]
    file.with_suffix('.json').write_text(json.dumps(pages,ensure_ascii=False,indent=2),encoding='utf8');result.update(file=file.name,pages=len(pages))
else:file.with_suffix('.response').write_bytes(data);result['error']='source_not_pdf'
(OUT/'rede_jan_notice_manifest.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps(result,ensure_ascii=True))
