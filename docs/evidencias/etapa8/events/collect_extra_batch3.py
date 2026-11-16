"""IPE mensal proprio e texto anual de posicoes novas: apenas evidencias."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import csv,io,json,re,zipfile,hashlib
import httpx,pypdfium2 as pdfium

ROOT=Path(__file__).resolve().parents[4]
OUT=Path(__file__).resolve().parent/'extra_batch3';OUT.mkdir(exist_ok=True)
capital=json.loads((ROOT/'docs/evidencias/etapa8/capital/batch3_proposals.json').read_text(encoding='utf-8'))['capital']
selected_targets={'04986320000113','08170849000115','16676520000159','52548435000179','58430828000160','89463822000112'}
capital=[x for x in capital if x['cnpj'] in selected_targets]
targets={x['cnpj'] for x in capital}
archive=ROOT/'docs/evidencias/etapa7/research/ipe_2026_recheck.zip'
with zipfile.ZipFile(archive) as z:
    member=next(n for n in z.namelist() if n.endswith('.csv'))
    rows=[r for r in csv.DictReader(io.TextIOWrapper(z.open(member),encoding='latin1'),delimiter=';')
          if re.sub(r'\D','',r['CNPJ_Companhia']) in targets and r['Data_Referencia'].startswith('2025-12') and 'Mobili' in r['Categoria']]
(OUT/'monthly_index.json').write_text(json.dumps({'archive':str(archive.relative_to(ROOT)),'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'rows':rows},ensure_ascii=False,indent=2),encoding='utf-8')

def fetch(row):
    cnpj=re.sub(r'\D','',row['CNPJ_Companhia']);seq=re.search(r'numSequencia=(\d+)',row['Link_Download'],re.I)
    path=OUT/f"{cnpj}_monthly_{seq.group(1)}_v{row['Versao']}.pdf"
    record={'cnpj':cnpj,'file':path.relative_to(ROOT).as_posix(),'ipe':row,'url':row['Link_Download'],'collected_at':datetime.now(timezone.utc).isoformat()}
    try:
        if path.exists() and path.read_bytes().startswith(b'%PDF'):
            data=path.read_bytes();record['reused_existing_file']=True
        else:
            response=httpx.get(record['url'],follow_redirects=True,timeout=75)
            data=response.content;record.update(status=response.status_code,final_url=str(response.url))
            if not data.startswith(b'%PDF'):
                response=httpx.get(record['url'].replace('/ENET/','/ENETCONSULTA/'),follow_redirects=True,timeout=75)
                data=response.content;record.update(status=response.status_code,final_url=str(response.url))
            if not data.startswith(b'%PDF'):
                path.with_suffix('.response').write_bytes(data);record['error']='source_not_pdf'
            else:path.write_bytes(data)
        record.update(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
    except Exception as exc:record['error']=str(exc)
    return record

with ThreadPoolExecutor(max_workers=3) as pool: results=list(pool.map(fetch,rows))
# PDFium is used sequentially: its library process is not thread safe.
for record in results:
    if 'error' in record:continue
    path=ROOT/record['file']
    with pdfium.PdfDocument(path) as pdf:
        texts=[]
        for page in pdf:
            textpage=page.get_textpage()
            texts.append(textpage.get_text_range());textpage.close()
            page.close()
        record['pages']=len(texts)
    path.with_suffix('.txt').write_text('\n\n'.join(f'PHYSICAL PAGE {i+1}\n{t}' for i,t in enumerate(texts)),encoding='utf-8')
(OUT/'monthly_manifest.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')

annual=[]
for row in capital:
    meta=ROOT/f"docs/evidencias/etapa8/capital/annual_pdf/meta_{row['cnpj']}_{row['document_id']}.json"
    source=json.loads(meta.read_text(encoding='utf-8'))
    files=list((ROOT/'docs/evidencias/etapa8/capital/annual_pdf').glob(f"annual_{row['cnpj']}_{row['document_id']}_*.pdf"))
    assert len(files)==1
    path=files[0]
    if not path.read_bytes().startswith(b'%PDF'):
        package=ROOT/'docs/evidencias/etapa8/capital/annual'/f"dfp_{row['cnpj']}_{row['document_id']}_v{row['version']}.zip"
        with zipfile.ZipFile(package) as z:
            names=[n for n in z.namelist() if n.lower().endswith('.pdf')]
            assert len(names)==1
            path=OUT/f"{row['cnpj']}_annual_{row['document_id']}_native.pdf"
            path.write_bytes(z.read(names[0]))
        source={'native_package':package.relative_to(ROOT).as_posix(),'url':row['source'],
            'sha256':hashlib.sha256(package.read_bytes()).hexdigest(),'pdf_member':names[0],
            'note':'O espelho IPE retornou HTML, sem PDF válido; usado o PDF do pacote nativo DFP selecionado.'}
    with pdfium.PdfDocument(path) as pdf:
        texts=[]
        for page in pdf:
            textpage=page.get_textpage()
            texts.append(textpage.get_text_range());textpage.close()
            page.close()
    outfile=OUT/f"{row['cnpj']}_annual_{row['document_id']}.txt"
    outfile.write_text('\n\n'.join(f'PHYSICAL PAGE {i+1}\n{t}' for i,t in enumerate(texts)),encoding='utf-8')
    annual.append({'cnpj':row['cnpj'],'capital':row,'source':source,'pdf_file':path.relative_to(ROOT).as_posix(),
        'pdf_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'text_file':outfile.relative_to(ROOT).as_posix(),'pages':len(texts)})
(OUT/'annual_manifest.json').write_text(json.dumps(annual,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'monthly_requested':len(rows),'monthly_downloaded':sum('pages' in x for x in results),'errors':sum('error' in x for x in results),'annual_reused':len(annual)},ensure_ascii=True))
