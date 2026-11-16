"""IPE mensal proprio e texto anual de posicoes novas: apenas evidencias."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import csv,io,json,re,zipfile,hashlib
import httpx,pypdfium2 as pdfium

ROOT=Path(__file__).resolve().parents[4]
OUT=Path(__file__).resolve().parent/'capital_notes'/'monthly';OUT.mkdir(exist_ok=True)
targets={'33938119000169','45453214000151','88610126000129','50926955000142','92754738000162','91983056000169','84683374000149','47960950000121','27093558000115','05917486000140'}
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

rows=[r for r in rows if re.sub(r'\D','',r['CNPJ_Companhia']) in {'05917486000140','88610126000129','47960950000121'} and 'Individual' in r['Tipo']]
for r in rows:r['Link_Download']=r['Link_Download'].replace('/ENET/','/ENETCONSULTA/').replace('Tela=ext','Tela=99')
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
(OUT/'retry_manifest.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')

print(json.dumps({'monthly_requested':len(rows),'monthly_downloaded':sum('pages' in x for x in results),'errors':sum('error' in x for x in results)},ensure_ascii=True))
