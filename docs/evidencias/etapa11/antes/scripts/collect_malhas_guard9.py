"""Quatro documentos próprios, sem extrapolar a DFC da controladora."""
from pathlib import Path
import sys,json,concurrent.futures
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
import collect_annual_capital8 as collector
OUT=ROOT/'docs/evidencias/etapa9/coverage/malhas';OUT.mkdir(exist_ok=True)
collector.OUT=OUT
run=json.loads((ROOT/'data/runs/20261115T012614_c081c348/results.json').read_text(encoding='utf-8'))
targets={'01258944000126','24962466000136','33572408000197','39115514000128'}
rows=[c for c in run['companies'] if c['cnpj'] in targets]
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:records=list(pool.map(collector.collect,rows))
collector.save(OUT/'collection.json',records)
print(json.dumps({'companies':len(rows),'packages':sum(r['status']=='package_obtained' for r in records)},ensure_ascii=True))
