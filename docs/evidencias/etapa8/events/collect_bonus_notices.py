"""Preserva comunicados primários de bonificação; sem aplicar decisão ao cálculo."""
from pathlib import Path
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
import hashlib, json
import httpx
import pypdfium2 as pdfium

OUT = Path(__file__).resolve().parent
SOURCES = [
    ('cogna_bonus_notice_983825', 'https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1459113&numSequencia=983825&numVersao=1'),
    ('cogna_bonus_fr_983824', 'https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1459112&numSequencia=983824&numVersao=1'),
    ('metalgerdau_bonus_fr_982385', 'https://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&Tela=99&descTipo=IPE&numProtocolo=1457673&numSequencia=982385&numVersao=1'),
]

def fetch(item):
    name, url = item
    row = {'file': name+'.pdf', 'url': url, 'collected_at': datetime.now(timezone.utc).isoformat()}
    try:
        response = httpx.get(url, follow_redirects=True, timeout=90)
        data = response.content
        row.update(status=response.status_code, bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), final_url=str(response.url))
        if not data.startswith(b'%PDF'):
            row['error'] = 'source_not_pdf'
            (OUT/(name+'.response')).write_bytes(data)
        else:
            (OUT/row['file']).write_bytes(data)
    except Exception as exc:
        row['error'] = str(exc)
    return row

with ThreadPoolExecutor(max_workers=3) as pool:
    results = list(pool.map(fetch, SOURCES))
# PDFium is intentionally sequential: its native parser is not thread-safe.
for row in results:
    if 'error' in row:
        continue
    with pdfium.PdfDocument(OUT/row['file']) as pdf:
        pages = []
        for i in range(len(pdf)):
            page = pdf[i]
            pages.append('PHYSICAL PAGE '+str(i+1)+'\n'+page.get_textpage().get_text_range())
        (OUT/Path(row['file']).with_suffix('.txt')).write_text('\n\n'.join(pages), encoding='utf8')
        row['pages'] = len(pdf)
(OUT/'bonus_notices_manifest.json').write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf8')
print(json.dumps({'documents': len(results), 'parsed': sum('pages' in r for r in results)}))
