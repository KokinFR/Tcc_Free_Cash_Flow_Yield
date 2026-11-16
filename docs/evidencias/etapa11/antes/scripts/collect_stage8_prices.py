"""Coleta limitada por ativo para todos os FCFs anuais válidos da execução."""
from pathlib import Path
from contextlib import redirect_stdout,redirect_stderr
import argparse,json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import latest_run,write_json,read_json
from fcf.pipeline import execution_lock
from fcf.market_service import collect_yfinance


def main():
    p=argparse.ArgumentParser();p.add_argument('--label',required=True);p.add_argument('--include-ready-market',action='store_true');args=p.parse_args()
    out=ROOT/'docs/evidencias/etapa8'/('prices_'+args.label);out.mkdir(exist_ok=False)
    run=latest_run('current');matrix=read_json(ROOT/'data/runs'/run['id']/'requirements_matrix.json')
    valid={r['cnpj'] for r in matrix['rows'] if r['requirements']['fcf'] or args.include_ready_market and r['market_cap'] is not None}
    docs=[c['document'] for c in run['companies'] if c['cnpj'] in valid]
    with execution_lock(),(out/'collection.txt').open('w',encoding='utf-8') as log,redirect_stdout(log),redirect_stderr(log):
        write_json(out/'bundle_before.json',read_json(ROOT/'data/market/bundle.json'))
        report=collect_yfinance(ROOT/'data/market',docs,ensure_identities=False,progress=lambda m:print(m,flush=True))
        report.update(input_run=run['id'],document_count=len(docs),numerator_policy='Selected annual CVM FCO and CAPEX only; no Yahoo numerator.')
        write_json(out/'report.json',report)
    print(json.dumps({k:report[k] for k in ['started_at','finished_at','requested_as_of','requested_symbols','statistics']},ensure_ascii=True))


if __name__=='__main__':main()
