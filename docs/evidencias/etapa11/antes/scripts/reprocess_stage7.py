"""Novas execuções com o catálogo oficial atualizado e preços documentados."""
from pathlib import Path
from contextlib import redirect_stdout,redirect_stderr
import sys,json
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from fcf.pipeline import process
from fcf.storage import write_json
OUT=ROOT/'docs/evidencias/etapa7'
runs={}
for scenario in ['current','latest']:
    with (OUT/f'process_{scenario}.txt').open('w',encoding='utf-8') as stream,redirect_stdout(stream),redirect_stderr(stream):
        run=process(refresh=False,scenario=scenario,market_provider='cached',reconcile_capital=False,
                    progress=lambda message:print(message,flush=True))
    runs[scenario]=run['id']
    print(json.dumps({k:run[k] for k in ['id','scenario','as_of','universe','calculated','fcf_available','market_complete','eligibility_summary']},ensure_ascii=True),flush=True)
write_json(OUT/'executed_runs.json',runs)
