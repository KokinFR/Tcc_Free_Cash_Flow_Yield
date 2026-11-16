"""Fontes anuais primárias para capital das novas candidatas com FCF validado."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
import json,csv,io,re,zipfile,hashlib
import httpx,pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent/'new_annual';OUT.mkdir(exist_ok=True)
gains=json.loads((ROOT/'docs/evidencias/etapa8/accounting/semantic_fcf_gains.json').read_text(encoding='utf8'))
docs={r['cnpj']:r['document'] for r in gains if all(r.get('market_checks',{}).get(k) for k in ['identity','quantities','prices'])}
archive=ROOT/'docs/evidencias/etapa7/research/ipe_2026_recheck.zip'
with zipfile.ZipFile(archive) as z:
    member=next(n for n in z.namelist() if n.endswith('.csv'))
    rows=[r for r in csv.DictReader(io.TextIOWrapper(z.open(member),encoding='latin1'),delimiter=';')
          if re.sub(r'\D','',r['CNPJ_Companhia']) in docs and r['Data_Referencia']=='2025-12-31' and r['Tipo']=='Demonstrações Financeiras Anuais Completas']
selected={}
for r in rows:
    c=re.sub(r'\D','',r['CNPJ_Companhia'])
    if c not in selected or (int(r['Versao']),r['Data_Entrega'])>(int(selected[c]['Versao']),selected[c]['Data_Entrega']):selected[c]=r
(OUT/'index.json').write_text(json.dumps({'source_archive':archive.relative_to(ROOT).as_posix(),'source_sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),
    'candidates':rows,'selected':list(selected.values()),'selected_annual_documents':docs},ensure_ascii=False,indent=2),encoding='utf8')

def fetch(item):
    c,r=item;record={'cnpj':c,'annual_document':docs[c],'ipe':r,'url':r['Link_Download'],'collected_at':datetime.now(timezone.utc).isoformat()}
    try:
        response=httpx.get(r['Link_Download'],follow_redirects=True,timeout=90);data=response.content
        if not data.startswith(b'%PDF'):
            response=httpx.get(r['Link_Download'].replace('/ENET/','/ENETCONSULTA/'),follow_redirects=True,timeout=90);data=response.content
        path=OUT/f"{c}_v{r['Versao']}.pdf";path.write_bytes(data)
        record.update(file=path.name,status=response.status_code,bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),final_url=str(response.url))
        if not data.startswith(b'%PDF'):record['error']='source_not_pdf';return record
    except Exception as exc:record['error']=str(exc)
    return record
with ThreadPoolExecutor(max_workers=2) as pool:result=list(pool.map(fetch,selected.items()))
for record in result:
    if 'error' in record:continue
    try:
        path=OUT/record['file']
        with pdfium.PdfDocument(path) as pdf:
            texts=[pdf[i].get_textpage().get_text_range() for i in range(len(pdf))]
        path.with_suffix('.txt').write_text('\n\n'.join(f'PHYSICAL PAGE {i+1}\n{t}' for i,t in enumerate(texts)),encoding='utf8')
        record['pages']=len(texts)
    except Exception as exc:record['error']=str(exc)
(OUT/'manifest.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'documents':len(selected),'pdfs':sum('pages' in r for r in result),'errors':sum('error' in r for r in result)}))
