from pathlib import Path
from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor
import csv,io,json,re,zipfile,hashlib,httpx,pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[5];OUT=Path(__file__).resolve().parent
ids={'03847461000192','17161241000115','33467572000134','82640558000104','84683671000194','92693019000189'}
archive=ROOT/'docs/evidencias/etapa7/research/ipe_2026_recheck.zip'
with zipfile.ZipFile(archive) as z:
    member=next(n for n in z.namelist() if n.endswith('.csv'))
    rows=[r for r in csv.DictReader(io.TextIOWrapper(z.open(member),encoding='latin1'),delimiter=';') if re.sub(r'\D','',r['CNPJ_Companhia']) in ids and r['Data_Referencia'].startswith('2025-12') and 'Mobili' in r['Categoria']]
(OUT/'monthly_index.json').write_text(json.dumps(dict(archive=archive.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),rows=rows),ensure_ascii=False,indent=2),encoding='utf8')
def fetch(r):
    c=re.sub(r'\D','',r['CNPJ_Companhia']);seq=re.search(r'numSequencia=(\d+)',r['Link_Download'])[1]
    path=OUT/f"{c}_monthly_{seq}_v{r['Versao']}.pdf";url=r['Link_Download'].replace('/ENET/','/ENETCONSULTA/').replace('Tela=ext','Tela=99')
    result=dict(cnpj=c,ipe=r,file=path.relative_to(ROOT).as_posix(),url=r['Link_Download'],requested_url=url,collected_at=datetime.now(timezone.utc).isoformat())
    try:
        if path.exists() and path.read_bytes().startswith(b'%PDF'):data=path.read_bytes();result['reused']=True
        else:
            response=httpx.get(url,follow_redirects=True,timeout=75);data=response.content;result.update(status=response.status_code,final_url=str(response.url))
            if data.startswith(b'%PDF'):path.write_bytes(data)
            else:path.with_suffix('.response').write_bytes(data);result['error']='source_not_pdf'
        result.update(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
    except Exception as e:result['error']=str(e)
    return result
with ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(fetch,rows))
for r in results:
    if 'error' in r:continue
    path=ROOT/r['file']
    with pdfium.PdfDocument(path) as pdf:pages=[dict(page=i+1,text=pdf[i].get_textpage().get_text_range()) for i in range(len(pdf))]
    path.with_suffix('.json').write_text(json.dumps(pages,ensure_ascii=False,indent=2),encoding='utf8');path.with_suffix('.txt').write_text('\n\n'.join(f"PHYSICAL PAGE {p['page']}\n{p['text']}" for p in pages),encoding='utf8');r['pages']=len(pages)
(OUT/'monthly_manifest.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'requested':len(results),'pdfs':sum('pages' in r for r in results),'errors':sum('error' in r for r in results),'companies':sorted({r['cnpj'] for r in results})}))
