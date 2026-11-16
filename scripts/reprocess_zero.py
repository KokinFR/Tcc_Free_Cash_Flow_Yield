"""Reprocessa os dois cenários com fontes locais, sem recolher cotações."""
from pathlib import Path
import json
import sys
import shutil
from contextlib import redirect_stdout, redirect_stderr

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from fcf.pipeline import process

OUT = ROOT / 'docs/evidencias/etapa6_zero'
for scenario in ['current', 'latest']:
    with (OUT / f'process_{scenario}.txt').open('w', encoding='utf-8') as log:
        with redirect_stdout(log), redirect_stderr(log):
            result = process(refresh=False, scenario=scenario, market_provider='cached',
                             reconcile_capital=False, progress=lambda message: print(message, flush=True))
    print(json.dumps({k: result[k] for k in ['id', 'scenario', 'as_of', 'universe', 'calculated', 'fcf_available', 'market_complete']}, ensure_ascii=True), flush=True)
    shutil.copy2(OUT / f'process_{scenario}.txt', OUT / f'process_{result["id"]}.txt')
