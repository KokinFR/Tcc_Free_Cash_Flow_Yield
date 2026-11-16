"""Índice oficial B3 para localizar ITR recentes; não calcula FCF nem aprova capital."""
from pathlib import Path
import base64,concurrent.futures,hashlib,json
from datetime import datetime,timezone
import httpx

P=Path(__file__).parent
C=json.loads((P.parent/'candidates_before_latest.json').read_text(encoding='utf-8'))
BASE='https://sistemaswebb3-listados.b3.com.br/listedCompaniesProxy/CompanyCall/GetListStructuredReports/'
def work(c):
    payload={'codeCVM':str(int(c['cvm'])),'language':'pt-br','status':True,'year':'2026','typeReport':'3'}
    url=BASE+base64.b64encode(json.dumps(payload,separators=(',',':')).encode()).decode()
    m={'cnpj':c['cnpj'],'name':c['name'],'url':url,'collected_at':datetime.now(timezone.utc).isoformat()}
    try:
        r=httpx.get(url,timeout=30);m.update(status=r.status_code,bytes=len(r.content),sha256=hashlib.sha256(r.content).hexdigest(),file=f"b3_itr_index_{c['cnpj']}.json")
        (P/m['file']).write_bytes(r.content);r.raise_for_status();d=r.json()
        filings=[x for x in d.get('itr',[]) if x.get('dateTimeReference','9999')[:10]<='2026-11-13' and x.get('deliveryDateTime','9999')[:10]<='2026-11-13']
        for f in filings:
            assert str(f['company']['codeCVM']).zfill(6)==str(c['cvm']).zfill(6)
        filings.sort(key=lambda x:(x['dateTimeReference'],x['deliveryDateTime'],int(x['version'])))
        m['latest']=filings[-1] if filings else None
    except Exception as e:m['error']=type(e).__name__+': '+str(e)
    return m
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:items=list(pool.map(work,C))
    (P/'itr_index_sources.json').write_text(json.dumps(items,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'companies':len(items),'available':sum(bool(x.get('latest')) for x in items),'errors':sum('error' in x for x in items)},indent=2))
    for x in items:print(x['cnpj'],x.get('latest',{}).get('dateReference'),x.get('latest',{}).get('deliveryDate'))
