"""Coleta e leitura documental isoladas da etapa 9, sem alterar dados ativos."""
from pathlib import Path
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
import argparse, hashlib, io, json, re, sys, zipfile

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/evidencias/etapa9/accounting'
OUT.mkdir(parents=True,exist_ok=True)
RUN='20261115T012614_c081c348'
COMPANIES={'02421421000111','51466860000156','28127603000178','62002886000160','67010660000124','08769451000108','11669021000110','01858774000110'}

def load(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def save(path,value):path.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')
def sha(data):return hashlib.sha256(data).hexdigest()
def now():return datetime.now(timezone.utc).isoformat()

def baseline():
    data=load(ROOT/'data/runs'/RUN/'results.json')
    rows=[c for c in data['companies'] if c['cnpj'] in COMPANIES]
    save(OUT/'selected_companies.json',rows)
    return rows

def fetch(spec):
    import httpx
    started=now()
    item={**spec,'collected_at':started}
    try:
        with httpx.Client(timeout=90,follow_redirects=True,headers={'User-Agent':'Mozilla/5.0 FCFYield academic audit'}) as client:
            response=client.get(spec['url'])
        data=response.content
        suffix='.zip' if zipfile.is_zipfile(io.BytesIO(data)) else '.pdf' if data.startswith(b'%PDF') else '.html'
        path=OUT/'sources'/(spec['label']+'_'+sha(data)[:12]+suffix)
        path.parent.mkdir(exist_ok=True)
        if not path.exists():path.write_bytes(data)
        item.update(status=response.status_code,final_url=str(response.url),content_type=response.headers.get('Content-Type'),
                    file=path.relative_to(ROOT).as_posix(),sha256=sha(data),bytes=len(data),finished_at=now())
        if suffix=='.zip':
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                names=[n for n in archive.namelist() if n.lower().endswith('.pdf')]
                names.sort(key=lambda name:(not Path(name).name.startswith(spec.get('document_id','')+'_'),name))
                item['pdf_members']=[]
                for index,name in enumerate(names):
                    pdf=archive.read(name);pdf_path=path.with_name(path.stem+f'_member{index}.pdf')
                    if not pdf_path.exists():pdf_path.write_bytes(pdf)
                    item['pdf_members'].append({'member':name,'file':pdf_path.relative_to(ROOT).as_posix(),'sha256':sha(pdf),'bytes':len(pdf)})
        print(json.dumps({'label':spec['label'],'status':item['status'],'format':suffix,'bytes':len(data)},ensure_ascii=True),flush=True)
    except Exception as exc:item.update(error=type(exc).__name__+': '+str(exc),finished_at=now())
    return item

def collect():
    rows=baseline()
    specs=[{'label':c['cnpj']+'_'+c['document']['ID_DOC']+'_v'+c['document']['VERSAO'],
            'cnpj':c['cnpj'],'document_id':c['document']['ID_DOC'],'reference':c['document']['DT_REFER'],
            'version':c['document']['VERSAO'],'statement':c['statement'],
            'url':c['document']['LINK_DOC'].replace('http://','https://')} for c in rows if c['cnpj'] not in {'02421421000111','51466860000156'}]
    specs += [{'label':'spturis_2025_issuer','cnpj':'62002886000160','document_id':'155795','reference':'2025-12-31','version':'1',
               'url':'https://transparencia.spturis.com/download/balancete-12-2025/?refresh=69d3aeca2b4701775480522&wpdmdl=24139'},
              {'label':'banestes_2025_issuer','cnpj':'28127603000178','document_id':'158790','reference':'2025-12-31','version':'2',
               'url':'https://ri.banestes.com.br/docs/DFP-banestes-2025-12-31-qPmJdPM6.pdf'}]
    with ThreadPoolExecutor(max_workers=3) as executor:results=list(executor.map(fetch,specs))
    save(OUT/('new_sources_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'.json'),results)
    save(OUT/'new_sources.json',results)

def inspect():
    import pypdfium2 as pdfium
    sources=load(OUT/'new_sources.json') if (OUT/'new_sources.json').exists() else []
    sources+=load(OUT/'additional_sources.json') if (OUT/'additional_sources.json').exists() else []
    sources += [{'label':'smto_annual_preserved','file':'docs/evidencias/etapa7/research/saomartinho_financial_4t26.pdf'}]
    terms=['ARREND','LEASE','IMOBILIZ','INTANG','TRATOS','PLANTIO','OUTROS','35.095','35,095','NOVO EGITO','NOVA EGITO']
    reports=[]
    for source in sources:
        files=[source] if source.get('file','').endswith('.pdf') else source.get('pdf_members',[])
        for entry in files:
            path=ROOT/entry['file']
            try:
                doc=pdfium.PdfDocument(path)
                pages=[]
                for index in range(len(doc)):
                    page=doc[index];textpage=page.get_textpage();raw=textpage.get_text_range();textpage.close();page.close()
                    upper=raw.upper();matches=[term for term in terms if term in upper]
                    pages.append({'physical_page':index+1,'matches':matches,'text':raw})
                label=source['label']+'_'+path.stem
                output=OUT/(label+'_pages.json');save(output,pages)
                reports.append({'source_file':entry['file'],'pages_file':output.relative_to(ROOT).as_posix(),'pages':len(pages),'matched_pages':[p['physical_page'] for p in pages if p['matches']]})
                doc.close()
            except Exception as exc:reports.append({'source_file':entry['file'],'error':str(exc)})
    save(OUT/'page_index.json',reports)
    print(json.dumps(reports,ensure_ascii=True))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--collect',action='store_true');parser.add_argument('--inspect',action='store_true');args=parser.parse_args()
    baseline()
    if args.collect:collect()
    if args.inspect:inspect()
