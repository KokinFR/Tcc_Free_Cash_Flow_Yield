"""Fontes primarias anuais completas para notas que o PDF DFP omitiu/arredondou.

Somente evidencias: nao aplica capital, eventos, numeradores nem alteracoes de bundle.
"""
from pathlib import Path
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
import json, re, hashlib
import httpx
import pypdfium2 as pdfium

ROOT=Path(__file__).resolve().parents[4]
OUT=Path(__file__).resolve().parent/'capital_notes'/'ipe'
OUT.mkdir(exist_ok=True)
rows=json.loads((OUT.parent/'ipe_selected_candidates.json').read_text(encoding='utf-8'))
selected={}
for r in rows:
    c=re.sub(r'\D','',r['CNPJ_Companhia'])
    if c not in selected or (int(r['Versao']),r['Data_Entrega'])>(int(selected[c]['Versao']),selected[c]['Data_Entrega']):
        selected[c]=r

def fetch(item):
    c,r=item
    record={'cnpj':c,'ipe':r,'collected_at':datetime.now(timezone.utc).isoformat(),'attempts':[]}
    for url in [r['Link_Download'].replace('/ENET/','/ENETCONSULTA/').replace('Tela=ext','Tela=99'),r['Link_Download']]:
        try:
            response=httpx.get(url,follow_redirects=True,timeout=90)
            data=response.content
            record['attempts'].append({'url':url,'status':response.status_code,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
            if data.startswith(b'%PDF'):
                path=OUT/f"{c}_ipev{r['Versao']}.pdf"
                path.write_bytes(data)
                record.update(file=path.relative_to(ROOT).as_posix(),source=url,final_url=str(response.url),bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
                return record
        except Exception as exc:
            record['attempts'].append({'url':url,'error':str(exc)})
    record['error']='primary_annual_pdf_unavailable'
    return record

with ThreadPoolExecutor(max_workers=3) as pool:
    records=list(pool.map(fetch,selected.items()))

# PDFium is parsed sequentially; its runtime is not thread safe.
for r in records:
    if 'error' in r:
        print(json.dumps({'cnpj':r['cnpj'],'error':r['error']}),flush=True)
        continue
    path=ROOT/r['file'];pdf=pdfium.PdfDocument(path);texts=[]
    for i in range(len(pdf)):
        page=pdf[i];tp=page.get_textpage();texts.append(tp.get_text_range());tp.close();page.close()
    pdf.close()
    txt=path.with_suffix('.txt');txt.write_text('\n\n'.join(f'PHYSICAL PAGE {i+1}\n{s}' for i,s in enumerate(texts)),encoding='utf-8')
    r.update(pages=len(texts),text_file=txt.relative_to(ROOT).as_posix(),text_sha256=hashlib.sha256(txt.read_bytes()).hexdigest())
    print(json.dumps({'cnpj':r['cnpj'],'pages':len(texts)}),flush=True)
(OUT/'manifest.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'sources':len(records),'valid_pdfs':sum('pages' in r for r in records)}),flush=True)
