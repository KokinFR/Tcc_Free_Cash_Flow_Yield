"""Congela o ponto de partida e extrai a DFC selecionada, sem alterar fontes."""
from pathlib import Path
import json,sys,shutil,zipfile
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import read_json,write_json,digest,latest_run,now
from fcf.collection import read_csv_member
from fcf.selection import match_document
OUT=ROOT/'docs/evidencias/etapa9'

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    if (OUT/'baseline.json').exists():
        print('Baseline preservado; nenhuma sobrescrita.');return
    runs={s:latest_run(s) for s in ['current','latest']}
    hashes={}
    for run in runs.values():
        for p in (ROOT/'data/runs'/run['id']).iterdir():
            if p.is_file():hashes[p.relative_to(ROOT).as_posix()]=digest(p)
    originals=['DRE DFP analise - dados CVM - FCF yield.ipynb','Francisco Rafael Batista Vieira - 2026.docx.pdf',
               'AUDITORIA_ETAPA8_COMPACTA.zip','AUDITORIA_ETAPA8_COMPACTA.zip.sha256']
    old_files={name:digest(ROOT/name) for name in originals}
    before=OUT/'antes';before.mkdir(exist_ok=True)
    for directory in ['src','config','web']:
        shutil.copytree(ROOT/directory,before/directory,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    for name in ['README.md','docs/RESULTADOS.md','docs/VALIDACAO.md','docs/MEMORIAS_REAIS.md','docs/FONTES.md']:
        dest=before/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/name,dest)
    c=next(c for c in runs['current']['companies'] if c['cnpj']=='07594978000178');d=c['document']
    folder=OUT/'smartfit';folder.mkdir(exist_ok=True)
    year=d['archive'][-8:-4];filename=f"dfp_cia_aberta_{c['statement']}_{year}.csv"
    with zipfile.ZipFile(ROOT/'data/raw'/d['archive']) as z:frame=match_document(read_csv_member(z,filename),d)
    frame.to_csv(folder/'selected_annual_dfc.csv',sep=';',index=False,encoding='utf-8')
    write_json(folder/'baseline_company.json',c)
    for s,r in runs.items():
        shutil.copyfile(ROOT/'data/runs'/r['id']/'requirements_matrix.csv',OUT/f'matrix_before_{s}.csv')
    write_json(OUT/'baseline.json',{'created_at':now(),'runs':{s:r['id'] for s,r in runs.items()},
        'metrics':{s:{k:r[k] for k in ['as_of','fcf_available','market_complete','calculated']} for s,r in runs.items()},
        'previous_run_files':hashes,'originals':old_files,
        'snapshot_files':{p.relative_to(ROOT).as_posix():digest(p) for p in before.rglob('*') if p.is_file()}})
    print(json.dumps({'runs':{s:r['id'] for s,r in runs.items()},'smartfit_fixture_rows':len(frame)},ensure_ascii=True))

if __name__=='__main__':main()
