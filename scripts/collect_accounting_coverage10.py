"""Fila contábil da etapa 10, coleta nativa sem decisões por palavras."""
from pathlib import Path
from collections import Counter
import json,sys,csv,concurrent.futures
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
import collect_annual_capital8 as native
OUT=ROOT/'docs/evidencias/etapa10/coverage';OUT.mkdir(parents=True,exist_ok=True);native.OUT=OUT
BASELINE='20261115T033937_36481ffc'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def save(p,o):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf-8')
run=read(ROOT/'data/runs'/BASELINE/'results.json');companies={r['cnpj']:r for r in run['companies']}
matrix=read(ROOT/'data/runs'/BASELINE/'requirements_matrix.json')
rows=[r for r in matrix['rows'] if r['primary_cause']=='fcf' and r['eligibility']['eligible']]
rows.sort(key=lambda r:(not bool(r['market_cap']),not r['requirements']['quantities'],not r['requirements']['prices'],r['accounting_blocking_item_count'],r['cnpj']))
queue=[]
for r in rows:
 block=[{k:a.get(k) for k in ['code','description','raw_value','scale','currency','blocking_issues']} for a in r['accounts'] if a['blocks_fcf']]
 queue.append({**{k:r[k] for k in ['cnpj','name','document','statement','requirements','primary_cause','accounting_issues','market_cap']},'blocking_accounts':block,'next_action':'Ler DFC completa e notas da mesma companhia/documento; conciliar caixa, natureza e unidade; manter pendente sem abertura.'})
save(OUT/'queue_prioritization.json',{'baseline':BASELINE,'eligible_accounting_pending':len(rows),'rows':queue})
with (OUT/'queue_prioritization.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,delimiter=';');w.writerow(['cnpj','name','quantities','prices','blocking_accounts','issues'])
 for r in queue:w.writerow([r['cnpj'],r['name'],r['requirements']['quantities'],r['requirements']['prices'],json.dumps(r['blocking_accounts'],ensure_ascii=False),json.dumps(r['accounting_issues'])])
# Seleção de pesquisa, sem mudar regras gerais ou classificar apenas pelo sinal.
selected=['15141799000103','61374161000130','12420164000157','17245234000100','82901000000127','61088894000108','16811931000100','60537263000166','51128999000190','52805925000103','53113791000122','08764621000153','08294224000165','12181987000177','05197443000138','12104241000402','22266175000188','61486650000183','02429144000193','16404287000155','09114805000130','43470988000165','42278473000103','92781335000102','86375425000109']
if __name__=='__main__':
 if '--queue-only' not in sys.argv:
  retry='--retry-failed' in sys.argv
  chosen=selected if not retry else [r['cnpj'] for r in read(OUT/'source_collection.json') if r['status']!='package_obtained']
  with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:records=list(pool.map(native.collect,[companies[n] for n in chosen]))
  save(OUT/('source_collection_retry.json' if retry else 'source_collection.json'),records)
  print(json.dumps({'selected':len(records),'obtained':sum(r['status']=='package_obtained' for r in records)}))
 else: print(json.dumps({'queue':len(queue),'selected':selected}))
