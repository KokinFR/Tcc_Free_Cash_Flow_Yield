"""Tenta rotas publicas equivalentes, preservando respostas HTML e metadados."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
import json,hashlib,httpx
ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent/'extra_events'
manifest=json.loads((OUT/'monthly_manifest.json').read_text(encoding='utf-8'))
targets=[r for r in manifest if r.get('error') and 'Individual' in r['ipe']['Tipo']]
def retry(record):
    attempts=[]
    urls=[record['url'].replace('/ENET/','/ENETCONSULTA/').replace('Tela=ext','Tela=99'),
          record['url'].replace('www.rad.cvm.gov.br','rad.cvm.gov.br'),
          record['url'].replace('www.rad.cvm.gov.br','www.rad.cvm.gov.br').replace('Tela=ext&',''),
          record['url'].replace('www.rad.cvm.gov.br/ENET/','www.rad.cvm.gov.br/ENETCONSULTA/').replace('Tela=ext&','')]
    for i,url in enumerate(urls):
        r=httpx.get(url,follow_redirects=True,timeout=50);data=r.content
        a={'cnpj':record['cnpj'],'url':url,'status':r.status_code,'final_url':str(r.url),
           'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data),'collected_at':datetime.now(timezone.utc).isoformat(),'is_pdf':data.startswith(b'%PDF')}
        attempts.append(a)
        if a['is_pdf']:
            (ROOT/record['file']).write_bytes(data)
            record.update({k:a[k] for k in ['status','final_url','sha256','bytes','collected_at']});record['url']=url;record.pop('error',None)
            break
        (OUT/f"{record['cnpj']}_monthly_route{i}.response").write_bytes(data)
    return attempts
with ThreadPoolExecutor(max_workers=2) as pool:attempts=list(pool.map(retry,targets))
(OUT/'monthly_routes.json').write_text(json.dumps(attempts,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'monthly_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'targets':len(targets),'pdfs':sum('error' not in r for r in targets)},ensure_ascii=True))
