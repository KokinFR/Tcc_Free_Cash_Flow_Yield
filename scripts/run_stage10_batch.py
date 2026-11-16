"""Processa os dois cenários após um lote, conservando logs e identificação."""
from pathlib import Path
from contextlib import redirect_stdout,redirect_stderr
import argparse,json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import write_json
from fcf.pipeline import process
from coverage_stage10_queue import build
parser=argparse.ArgumentParser();parser.add_argument('--label',required=True);args=parser.parse_args()
out=ROOT/'docs/evidencias/etapa10/batches'/args.label;out.mkdir(parents=True,exist_ok=True)
assert not (out/'runs.json').exists(),'Use outro identificador para preservar o lote anterior.'
runs={}
for s in ['current','latest']:
    with (out/f'process_{s}.txt').open('w',encoding='utf-8') as log,redirect_stdout(log),redirect_stderr(log):
        run=process(refresh=False,scenario=s,market_provider='cached',reconcile_capital=False,
                    progress=lambda message:print(message,flush=True))
    runs[s]=run['id']
    print(json.dumps({k:run[k] for k in ['id','scenario','as_of','fcf_available','market_complete','calculated']},ensure_ascii=True),flush=True)
write_json(out/'runs.json',runs)
summary=build(args.label);write_json(out/'queue_summary.json',summary)
print(json.dumps(summary))
