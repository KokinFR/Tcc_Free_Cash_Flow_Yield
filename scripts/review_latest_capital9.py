"""Revisão auxiliar B3 das84candidatas, com cache e sem promover percentuais a ações."""
from pathlib import Path
from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor
import base64,csv,hashlib,json,re
import httpx
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidencias/etapa9/capital/latest_b3';OUT.mkdir(parents=True,exist_ok=True)
BASE='https://sistemaswebb3-listados.b3.com.br/listedCompaniesProxy/CompanyCall/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def now():return datetime.now(timezone.utc).isoformat()
run=load(ROOT/'data/runs/20261115T012742_2ccf3310/results.json');bycompany={c['cnpj']:c for c in run['companies']}
matrix=load(ROOT/'data/runs/20261115T012742_2ccf3310/requirements_matrix.json')
targets=[r for r in matrix['rows'] if r['yield_percent'] is None and all(r['requirements'][k] for k in ['fcf','identity','quantities','prices'])]
prior=load(ROOT/'docs/evidencias/etapa5/latest/findings_b3.json');prior_sources={s['file']:s for r in prior for s in r.get('sources',[])}
def request(method,cnpj,cvm):
 name=f'b3_{cnpj}_{"detail" if method=="GetDetail" else "financial"}.json';old=ROOT/'docs/evidencias/etapa5/latest'/name
 if old.is_file() and name in prior_sources and sha(old)==prior_sources[name].get('sha256'):
  return load(old),{**prior_sources[name],'file':old.relative_to(ROOT).as_posix(),'reused_preserved_source':True,'checked_at':now()}
 file=OUT/name;meta=OUT/(name+'.meta.json')
 if file.exists() and meta.exists():
  m=load(meta)
  if sha(file)==m.get('sha256'):
   try:return load(file),{**m,'from_stage9_cache':True}
   except ValueError:return None,{**m,'from_stage9_cache':True}
 payload={'codeCVM':str(int(cvm)),'language':'pt-br'};url=BASE+method+'/'+base64.b64encode(json.dumps(payload,separators=(',',':')).encode()).decode()
 m={'url':url,'payload':payload,'file':file.relative_to(ROOT).as_posix(),'collected_at':now(),'request_policy':'one_attempt_no_retry'}
 try:
  r=httpx.get(url,follow_redirects=True,timeout=25);file.write_bytes(r.content)
  m.update(status=r.status_code,sha256=sha(file),bytes=len(r.content));data=r.json() if r.status_code==200 else None
 except Exception as e:m['error']=str(e);data=None
 meta.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');return data,m
def review(row):
 cid=row['cnpj'];c=bycompany[cid];d=c['document'];record={'cnpj':cid,'name':c['name'],'annual_document':d,'fcf':c['flow']['fcf'],
 'scenario':'latest','run_id':run['id'],'requested_date':run['as_of'],'sources':[],
 'class_intervals':[{k:s.get(k) for k in ['class_id','ticker','issued','treasury','position_date','price_date','currency','adjusted']} for s in c['market']['classes']]}
 detail,dm=request('GetDetail',cid,c['cvm']);record['sources'].append(dm)
 if not isinstance(detail,dict) or re.sub(r'\D','',str(detail.get('cnpj','')))!=cid:
  record.update(status='identity_unavailable_or_mismatch',missing='Resposta atual não vinculada ao CNPJ; nenhum dado aplicado.');return record
 financial,fm=request('GetListedFinancial',cid,c['cvm']);record['sources'].append(fm)
 if not isinstance(financial,dict):record.update(status='source_unavailable',missing='Resposta financeira B3 indisponível ou inválida; conservar pontos primários anteriores.');return record
 cap=financial.get('capitalStockComposition') or {};holders=financial.get('positionShareholders') or {}
 record.update(status='partial_auxiliary_source',capital_stock_composition=cap,shareholder_information_received=holders.get('informationReceived'),
  shareholder_column_labels={k:holders.get(k) for k in ['on','pn','total']},
  treasury_rows=[r for r in holders.get('results',[]) if 'TESOUR' in str(r.get('describle','')).upper()],
  registry_last_date=detail.get('lastDate'),treasury_exact_count=None,
  date_interpretation='capitalStockComposition.title preservado como rótulo documental, sem prova de que seja fechamento; pode coincidir com aprovação. informationReceived é recebimento de composição, não data efetiva. lastDate é cadastral.',
  missing='Falta posição exata de tesouraria por classe e sua vigência até cada pregão, além da conciliação das emitidas quando a data efetiva não estiver comprovada. Percentuais arredondados não são quantidades; freefloat não é total emitido. Uma fonte auxiliar recente não transporta o ponto primário de30/09 automaticamente.',
  active_market_records_modified=False)
 return record
with ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(review,targets))
summary={'baseline_run':run['id'],'requested_date':run['as_of'],'checked_at':now(),'companies':len(results),
 'sources_reused':sum(s.get('reused_preserved_source',False) for r in results for s in r['sources']),
 'new_network_attempts':sum(not s.get('reused_preserved_source') and not s.get('from_stage9_cache') for r in results for s in r['sources']),
 'status_counts':{s:sum(r['status']==s for r in results) for s in sorted({r['status'] for r in results})},'new_yields_asserted':0,'active_records_modified':False,'rows':results}
(OUT/'review.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
with (OUT/'summary.csv').open('w',encoding='utf-8-sig',newline='') as stream:
 fields=['cnpj','name','run_id','requested_date','status','capital_composition_label','shareholder_information_received','treasury_exact_count','missing']
 w=csv.DictWriter(stream,fieldnames=fields,delimiter=';');w.writeheader()
 for r in results:w.writerow({k:(r.get('capital_stock_composition') or {}).get('title') if k=='capital_composition_label' else r.get(k) for k in fields})
print(json.dumps({k:v for k,v in summary.items() if k!='rows'},ensure_ascii=True))
