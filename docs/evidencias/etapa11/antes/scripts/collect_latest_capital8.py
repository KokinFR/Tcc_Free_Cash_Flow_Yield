"""Coleta somente a posição acionária ITR mais recente disponível no corte.

O documento anual selecionado para FCO/CAPEX fica intacto. A referência do ITR
não é estendida até a cotação e a data de entrega não vira data da posição.
"""
from pathlib import Path
from datetime import datetime,timezone
from urllib.parse import urlparse,parse_qs
import argparse,base64,concurrent.futures,hashlib,io,json,re,zipfile,httpx

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidencias/etapa8/capital'
BASE='https://sistemaswebb3-listados.b3.com.br/listedCompaniesProxy/CompanyCall/GetListStructuredReports/'

def save(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf8')

def collect(row):
    c=row['cnpj'];cut=row['valuation_date'];directory=OUT/'latest_itr';directory.mkdir(exist_ok=True)
    result={'cnpj':c,'name':row['name'],'annual_document':row['document'],'requested_date':cut,
            'collected_at':datetime.now(timezone.utc).isoformat(),'role':'market_capital_position_only',
            'numerator_changed':False,'temporal_transport_proven':False}
    try:
        payload={'codeCVM':str(int(row['document']['CD_CVM'])),'language':'pt-br','status':True,'year':cut[:4],'typeReport':'3'}
        url=BASE+base64.b64encode(json.dumps(payload,separators=(',',':')).encode()).decode()
        response=httpx.get(url,follow_redirects=True,timeout=httpx.Timeout(40,connect=10));response.raise_for_status()
        path=directory/f'index_{c}_{cut}.json';path.write_bytes(response.content)
        result['index']={'source':url,'file':path.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(response.content).hexdigest()}
        reports=[r for r in response.json().get('itr',[]) if r.get('dateTimeReference','')[:10]<=cut
                 and r.get('deliveryDateTime','')[:10]<=cut and r.get('status')=='Ativo'
                 and str(r['company']['codeCVM']).zfill(6)==str(row['document']['CD_CVM']).zfill(6)]
        if not reports:raise ValueError('itr_elegivel_ao_corte_nao_localizado')
        filing=max(reports,key=lambda r:(r['dateTimeReference'],int(r['version']),r['deliveryDateTime']))
        source=filing['urlDownload'];query=parse_qs(urlparse(source).query)
        seq=(query.get('numSequencia') or query.get('NumeroSequencialDocumento') or [''])[0]
        if not seq.isdigit():raise ValueError('identificador_documental_ausente')
        expected={'cnpj':c,'cvm':str(row['document']['CD_CVM']).zfill(6),'document_id':seq,'type':'ITR',
                  'reference':filing['dateTimeReference'][:10],'version':str(filing['version'])}
        result.update(expected=expected,filing=filing,source=source)
        response=httpx.get(source,follow_redirects=True,timeout=httpx.Timeout(60,connect=10));data=response.content
        digest=hashlib.sha256(data).hexdigest();path=directory/f'itr_{c}_{seq}_v{expected["version"]}_{digest[:12]}.zip'
        path.write_bytes(data);response.raise_for_status()
        result.update(path=path.relative_to(ROOT).as_posix(),sha256=digest,bytes=len(data),http_status=response.status_code)
        if not zipfile.is_zipfile(io.BytesIO(data)):raise ValueError('resposta_nao_e_pacote_nativo_zip')
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            member=f'{expected["cvm"]}ITR{datetime.strptime(expected["reference"],"%Y-%m-%d"):%d-%m-%Y}v{expected["version"]}.xml'
            pdfs=[n for n in z.namelist() if re.fullmatch(re.escape(seq)+r'_.*\.pdf',n,re.I)]
            if z.namelist().count(member)!=1 or len(pdfs)!=1:raise ValueError('membros_documentais_incompativeis')
            result['members']=z.namelist()
        result['status']='package_obtained'
    except Exception as exc:result.update(status='source_unavailable',issue=str(exc))
    save(directory/f'meta_{c}_{cut}.json',result);print(c,result['status'],result.get('expected',{}).get('reference'),flush=True)
    return result

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--queue',default='docs/evidencias/etapa7/candidates_after_latest.json')
    parser.add_argument('--limit',type=int);parser.add_argument('--label',default='latest_itr');args=parser.parse_args()
    rows=json.loads((ROOT/args.queue).read_text(encoding='utf8'));rows=rows[:args.limit] if args.limit else rows
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:records=list(pool.map(collect,rows))
    save(OUT/f'{args.label}_collection.json',records)
    save(OUT/f'{args.label}_inputs.json',[{k:r[k] for k in ['path','source','sha256','expected']} for r in records if r['status']=='package_obtained'])
    print(json.dumps({'companies':len(rows),'packages':sum(r['status']=='package_obtained' for r in records)}))

if __name__=='__main__':main()
