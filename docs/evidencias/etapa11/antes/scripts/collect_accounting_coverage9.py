"""Coleta de documentos selecionados para decisões contábeis da etapa 9.

Não registra revisão, não altera o bundle e não executa cenários.
"""
from pathlib import Path
import concurrent.futures,hashlib,json,sys,zipfile,re
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import collect_annual_capital8 as native
OUT=ROOT/'docs/evidencias/etapa9/coverage'
OUT.mkdir(parents=True,exist_ok=True)
native.OUT=OUT
BASELINE='20261115T012614_c081c348'
PRIORITIES=['00242184000104','02255187000108','02365069000144','04821041000108',
 '06626253000151','07882930000165','08467115000100','09042817000105',
 '11992680000193','33113309000147','53113791000122','56720428000163',
 '10760260000119','61856571000117','84683408000103','88610191000154']
run=json.loads((ROOT/'data/runs'/BASELINE/'results.json').read_text(encoding='utf-8'))
companies={c['cnpj']:c for c in run['companies']}
rows=[companies[n] for n in PRIORITIES]
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    records=list(pool.map(native.collect,rows))
native.save(OUT/'source_collection.json',records)
print(json.dumps({'selected':len(rows),'obtained':sum(r['status']=='package_obtained' for r in records)},ensure_ascii=True))
