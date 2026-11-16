"""Coleta DFP nativa da fila FCF+ação, sem substituir documento selecionado."""
from pathlib import Path
from datetime import datetime,timezone
from urllib.parse import urlparse,parse_qs
import base64,concurrent.futures,hashlib,json,sys,zipfile,io,argparse,re
import httpx

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/evidencias/etapa8/capital'
BASE='https://sistemaswebb3-listados.b3.com.br/listedCompaniesProxy/CompanyCall/GetListStructuredReports/'

def now():return datetime.now(timezone.utc).isoformat()
def sha(data):return hashlib.sha256(data).hexdigest()
def save(path,value):path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')

def collect(row):
    d=row['document'];cnpj=row['cnpj'];directory=OUT/'annual';directory.mkdir(exist_ok=True)
    meta=directory/f"meta_{cnpj}_{d['ID_DOC']}.json"
    if meta.exists():
        previous=json.loads(meta.read_text(encoding='utf-8'))
        if previous.get('status')=='package_obtained':return previous
        # O pacote oficial também contém XMLs auxiliares de cadastro/formulário.
        # Recupera respostas já baixadas antes da correção do coletor, sem rede.
        expected_xml=f"{d['CD_CVM'].zfill(6)}DFP{datetime.strptime(d['DT_REFER'],'%Y-%m-%d'):%d-%m-%Y}v{d['VERSAO']}.xml"
        for attempt in previous.get('attempts',[]):
            raw=ROOT/attempt.get('file','')
            if not raw.is_file() or not zipfile.is_zipfile(raw):continue
            with zipfile.ZipFile(raw) as archive:
                pdfs=[n for n in archive.namelist() if re.fullmatch(re.escape(str(d['ID_DOC']))+r'_.*\.pdf',n,re.I)]
                if archive.namelist().count(expected_xml)!=1 or len(pdfs)!=1:continue
                names=archive.namelist()
            path=directory/f"dfp_{cnpj}_{d['ID_DOC']}_v{d['VERSAO']}.zip";data=raw.read_bytes();path.write_bytes(data)
            previous.update(status='package_obtained',path=path.relative_to(ROOT).as_posix(),source=attempt['url'],
                sha256=sha(data),bytes=len(data),members=names,recovery='reprocessed_existing_response_auxiliary_xmls_allowed')
            save(meta,previous);print(cnpj,'package_recovered',len(data),flush=True);return previous
    record={'cnpj':cnpj,'name':row['name'],'annual_document':d,'collected_at':now(),'attempts':[],
            'expected':{'cnpj':cnpj,'cvm':d['CD_CVM'].zfill(6),'document_id':d['ID_DOC'],
                        'type':'DFP','reference':d['DT_REFER'],'version':str(d['VERSAO'])},
            'numerator_changed':False}
    endpoints=[]
    try:
        payload={'codeCVM':str(int(d['CD_CVM'])),'language':'pt-br','status':True,'year':d['DT_RECEB'][:4],'typeReport':'4'}
        url=BASE+base64.b64encode(json.dumps(payload,separators=(',',':')).encode()).decode()
        response=httpx.get(url,follow_redirects=True,timeout=httpx.Timeout(40,connect=10))
        index=directory/f"index_{cnpj}_{d['DT_RECEB'][:4]}.json";index.write_bytes(response.content)
        record['index']={'source':url,'status':response.status_code,'file':index.relative_to(ROOT).as_posix(),'sha256':sha(response.content)}
        response.raise_for_status()
        filings=response.json().get('dfp',[])
        for filing in filings:
            query=parse_qs(urlparse(filing.get('urlDownload','')).query)
            seq=(query.get('numSequencia') or query.get('NumeroSequencialDocumento') or [''])[0]
            if seq==str(d['ID_DOC']) and filing.get('dateTimeReference','')[:10]==d['DT_REFER'] and str(filing['version'])==str(d['VERSAO']):
                assert str(filing['company']['codeCVM']).zfill(6)==str(d['CD_CVM']).zfill(6)
                record['index_filing']=filing;endpoints.append(filing['urlDownload']);break
        canonical=d.get('LINK_DOC','').replace('http://','https://')
        if canonical and canonical not in endpoints:endpoints.append(canonical)
        for number,url in enumerate(endpoints,1):
            attempt={'url':url,'collected_at':now()}
            try:
                response=httpx.get(url,follow_redirects=True,timeout=httpx.Timeout(60,connect=10))
                data=response.content;digest=sha(data);raw=directory/f"raw_{cnpj}_{d['ID_DOC']}_attempt{number}_{digest[:12]}.bin";raw.write_bytes(data)
                attempt.update(status=response.status_code,bytes=len(data),sha256=digest,file=raw.relative_to(ROOT).as_posix())
                response.raise_for_status()
                if not zipfile.is_zipfile(io.BytesIO(data)):
                    attempt['issue']='resposta_nao_e_pacote_nativo_zip';record['attempts'].append(attempt);continue
                with zipfile.ZipFile(io.BytesIO(data)) as archive:
                    xmls=[n for n in archive.namelist() if re.fullmatch(r'\d+DFP\d{2}-\d{2}-\d{4}v\d+\.xml',n,re.I)]
                    pdfs=[n for n in archive.namelist() if re.fullmatch(re.escape(str(d['ID_DOC']))+r'_.*\.pdf',n,re.I)]
                    if len(xmls)!=1 or len(pdfs)!=1:raise ValueError('pacote_sem_xml_pdf_univocos')
                    record['members']=archive.namelist()
                path=directory/f"dfp_{cnpj}_{d['ID_DOC']}_v{d['VERSAO']}.zip";path.write_bytes(data)
                record.update(status='package_obtained',path=path.relative_to(ROOT).as_posix(),source=url,sha256=digest,bytes=len(data))
                record['attempts'].append(attempt);break
            except Exception as exc:
                attempt['error']=str(exc);record['attempts'].append(attempt)
        record.setdefault('status','source_unavailable')
    except Exception as exc:record.update(status='source_unavailable',error=str(exc))
    save(meta,record);print(cnpj,record['status'],record.get('bytes',''),flush=True);return record

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--limit',type=int);parser.add_argument('--offset',type=int,default=0)
    parser.add_argument('--queue',default='quantity_queue_current.json');parser.add_argument('--label');args=parser.parse_args()
    queue=Path(args.queue);queue=queue if queue.is_absolute() else OUT/queue
    rows=json.loads(queue.read_text(encoding='utf-8'))
    rows.sort(key=lambda r:(not r['requirements']['prices'],not(r.get('eligibility')or{}).get('eligible'),r['cnpj']))
    rows=rows[args.offset:args.offset+args.limit if args.limit else None]
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:records=list(pool.map(collect,rows))
    label=args.label or f'{args.offset}_{len(rows)}';save(OUT/f'annual_collection_{label}.json',records)
    inputs=[{k:r[k] for k in ['path','source','sha256','expected']} for r in records if r['status']=='package_obtained'];save(OUT/f'annual_inputs_{label}.json',inputs)
    print(json.dumps({'companies':len(rows),'packages':len(inputs),'source_unavailable':len(rows)-len(inputs)}))

if __name__=='__main__':main()
