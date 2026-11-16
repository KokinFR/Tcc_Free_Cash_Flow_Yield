"""Somente pesquisa: congela rotas públicas oficiais B3 por CNPJ; não aprova capital."""
from pathlib import Path
import base64, concurrent.futures, hashlib, json, re
from datetime import datetime, timezone
import httpx

OUT=Path(__file__).parent
ROOT=OUT.parents[3]
rows=json.loads((OUT.parent/'candidates_before_latest.json').read_text(encoding='utf-8'))
BASE='https://sistemaswebb3-listados.b3.com.br/listedCompaniesProxy/CompanyCall/'

def request(method,payload,filename):
    url=BASE+method+'/'+base64.b64encode(json.dumps(payload,separators=(',',':')).encode()).decode()
    meta={'url':url,'payload':payload,'collected_at':datetime.now(timezone.utc).isoformat(),'file':filename}
    try:
        r=httpx.get(url,timeout=45,follow_redirects=True)
        (OUT/filename).write_bytes(r.content)
        meta.update(status=r.status_code,bytes=len(r.content),sha256=hashlib.sha256(r.content).hexdigest())
        data=r.json() if r.status_code==200 else None
    except Exception as exc:
        meta['error']=type(exc).__name__+': '+str(exc);data=None
    return data,meta

def probe(row):
    code=str(int(row['cvm']));cnpj=row['cnpj'];records=[]
    detail,m=request('GetDetail',{'codeCVM':code,'language':'pt-br'},f'b3_{cnpj}_detail.json');records.append(m)
    result={'cnpj':cnpj,'name':row['name'],'cvm':row['cvm'],'sources':records}
    if not isinstance(detail,dict) or re.sub(r'\D','',detail.get('cnpj',''))!=cnpj:
        result.update(status='unavailable',missing='Resposta B3 não disponível ou identidade incompatível; falta posição integral por classe e eventos até 12/11/2026.')
        return result
    issuer=detail['issuingCompany'];result['b3_issuer']=issuer
    supplement,m=request('GetListedSupplementCompany',{'issuingCompany':issuer,'language':'pt-br'},f'b3_{cnpj}_supplement.json');records.append(m)
    financial,m=request('GetListedFinancial',{'codeCVM':code,'language':'pt-br'},f'b3_{cnpj}_financial.json');records.append(m)
    result['status']='partial'
    if isinstance(supplement,list) and supplement:
        s=supplement[0]
        result['issued_counts_b3']={k:s.get(k) for k in ['numberCommonShares','numberPreferredShares','totalNumberShares']}
        result['capital_events']={k:s.get(k) for k in ['stockDividends','subscriptions']}
        result['capital_effective_date']=None
        result['capital_date_note']='GetListedSupplementCompany não fornece data-base própria das contagens; approvedOn não é vigência.'
    if isinstance(financial,dict):
        result['capital_stock_composition']=financial.get('capitalStockComposition')
        p=financial.get('positionShareholders') or {}
        result['shareholder_information_received']=p.get('informationReceived')
        result['treasury_percentages']=[r for r in p.get('results',[]) if 'TESOUR' in str(r.get('describle','')).upper()]
        result['treasury_exact_count']=None
        result['outstandingShares']=financial.get('outstandingShares')
    result['missing']='Posição integral, exata e datada de emitidas e tesouraria por classe no pregão 12/11/2026, ou ponte documental completa até esse pregão. Percentuais arredondados e data de recebimento não substituem quantidades/data-base.'
    return result

if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results=list(pool.map(probe,rows))
    (OUT/'findings_b3.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'companies':len(results),'status':{k:sum(r['status']==k for r in results) for k in ['proven','partial','unavailable']}},indent=2))
