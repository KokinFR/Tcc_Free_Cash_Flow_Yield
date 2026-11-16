"""Congela o baseline da etapa 10 antes de qualquer registro ativo."""
from pathlib import Path
import json, shutil, sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import latest_run,write_json,digest,now
OUT=ROOT/'docs/evidencias/etapa10'

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    if (OUT/'baseline.json').exists():
        print('Baseline preservado; nenhuma sobrescrita.');return
    runs={s:latest_run(s) for s in ('current','latest')}
    before=OUT/'antes';before.mkdir(exist_ok=True)
    for name in ('src','config','web','tests','scripts'):
        shutil.copytree(ROOT/name,before/name,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    for name in ('README.md','docs/RESULTADOS.md','docs/VALIDACAO.md','docs/MEMORIAS_REAIS.md','docs/METODOLOGIA.md','docs/FONTES.md'):
        dest=before/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/name,dest)
    shutil.copyfile(ROOT/'data/market/bundle.json',OUT/'bundle_baseline.json')
    originals=('DRE DFP analise - dados CVM - FCF yield.ipynb','Francisco Rafael Batista Vieira - 2026.docx.pdf',
               'AUDITORIA_ETAPA9_COMPACTA_20261115T065708437575Z.zip',
               'AUDITORIA_ETAPA9_COMPACTA_20261115T065708437575Z.zip.sha256')
    prior={}
    for s,r in runs.items():
        folder=ROOT/'data/runs'/r['id']
        prior.update({p.relative_to(ROOT).as_posix():digest(p) for p in folder.iterdir() if p.is_file()})
        for ext in ('csv','json'):
            shutil.copyfile(folder/f'requirements_matrix.{ext}',OUT/f'matrix_before_{s}.{ext}')
    write_json(OUT/'baseline.json',{'created_at':now(),'runs':{s:r['id'] for s,r in runs.items()},
        'metrics':{s:{k:r[k] for k in ('as_of','fcf_available','market_complete','calculated')} for s,r in runs.items()},
        'previous_run_files':prior,'originals':{n:digest(ROOT/n) for n in originals},
        'snapshot_files':{p.relative_to(ROOT).as_posix():digest(p) for p in before.rglob('*') if p.is_file()},
        'bundle_baseline_sha256':digest(OUT/'bundle_baseline.json')})
    print(json.dumps({'runs':{s:r['id'] for s,r in runs.items()},'baseline_saved':True}))

if __name__=='__main__':main()
