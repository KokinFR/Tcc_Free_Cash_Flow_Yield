"""DFs anuais completas CVM/IPE para a fila dinâmica de capital incompleto."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,concurrent.futures,hashlib,json,re
import httpx
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidencias/etapa8/capital'
def save(path,value):path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')

def collect(item):
    row,ipe=item;d=row['document'];c=row['cnpj'];directory=OUT/'annual_pdf';directory.mkdir(exist_ok=True)
    meta=directory/f"meta_{c}_{d['ID_DOC']}.json"
    if meta.exists():
        previous=json.loads(meta.read_text(encoding='utf8'))
        if previous.get('status')=='primary_pdf_obtained':return previous
    result={'cnpj':c,'name':row['name'],'annual_document':d,'ipe_document':ipe,
            'source':ipe['Link_Download'],'collected_at':datetime.now(timezone.utc).isoformat(),
            'numerator_changed':False,'attempts':[]}
    try:
        response=httpx.get(ipe['Link_Download'],follow_redirects=True,timeout=httpx.Timeout(45,connect=10))
        data=response.content;sha=hashlib.sha256(data).hexdigest();path=directory/f"annual_{c}_{d['ID_DOC']}_ipev{ipe['Versao']}_{sha[:12]}.pdf"
        path.write_bytes(data);result['attempts'].append({'status':response.status_code,'bytes':len(data),'sha256':sha})
        response.raise_for_status()
        result.update(path=path.relative_to(ROOT).as_posix(),sha256=sha,bytes=len(data),
                      status='primary_pdf_obtained' if data.startswith(b'%PDF-') else 'source_unavailable')
        if not data.startswith(b'%PDF-'):result['issue']='resposta_nao_e_pdf'
    except Exception as exc:result.update(status='source_unavailable',issue=str(exc))
    save(meta,result);print(c,result['status'],result.get('bytes',''),flush=True);return result

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--limit',type=int);parser.add_argument('--offset',type=int,default=0)
    parser.add_argument('--queue',default='quantity_queue_current.json');parser.add_argument('--candidates',default='annual_ipe_candidates.json');parser.add_argument('--label');args=parser.parse_args()
    rows=json.loads((OUT/args.queue).read_text(encoding='utf8'))
    candidates=json.loads((OUT/args.candidates).read_text(encoding='utf8'));items=[]
    for r in rows:
        match=[i for i in candidates if re.sub(r'\D','',i['CNPJ_Companhia'])==r['cnpj'] and i['Data_Referencia']==r['document']['DT_REFER']]
        if match:items.append((r,max(match,key=lambda a:(int(a['Versao']),a['Data_Entrega']))))
    items.sort(key=lambda a:(not a[0]['requirements']['prices'],not(a[0].get('eligibility')or{}).get('eligible'),a[0]['cnpj']))
    items=items[args.offset:args.offset+args.limit if args.limit else None]
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:records=list(pool.map(collect,items))
    label=args.label or f'{args.offset}_{len(items)}'
    save(OUT/f'annual_pdf_collection_{label}.json',records)
    print(json.dumps({'companies':len(items),'primary_pdfs':sum(r['status']=='primary_pdf_obtained' for r in records)}))

if __name__=='__main__':main()
