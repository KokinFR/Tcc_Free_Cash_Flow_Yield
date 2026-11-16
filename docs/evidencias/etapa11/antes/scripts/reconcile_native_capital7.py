"""Adaptador genérico de posições nativas: manifesto registrado, sem coorte fixa.

Sem --manifest, descobre todos os pacotes preservados nos diretórios indicados
e associa por SHA-256 às fontes já registradas no bundle. Não cria URLs nem
identidades a partir de nomes de arquivos. A saída é sempre isolada.
"""
import argparse
from pathlib import Path
import sys
import zipfile
import json

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from fcf.capital import collect_document_capital
from fcf.storage import read_json,write_json,digest,latest_run


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest',type=Path)
    parser.add_argument('--source-root',type=Path,action='append')
    parser.add_argument('--annual-run',help='Execução cuja política selecionou as DFPs anuais; padrão ponteiro current')
    args=parser.parse_args()
    out=ROOT/'docs/evidencias/etapa7/capital/native'
    bundle=read_json(ROOT/'data/market/bundle.json')
    annual=read_json(ROOT/'data/runs'/args.annual_run/'results.json') if args.annual_run else latest_run('current')
    documents=[c['document'] for c in annual['companies']]
    discovery=[]
    if args.manifest:
        sources=read_json(args.manifest)
    else:
        known={}
        for record in bundle.get('capital',[]):
            evidence=record.get('unit_evidence') or {}
            provenance=evidence.get('provenance') or {}
            sha=provenance.get('package_sha256');expected=evidence.get('source_document')
            if sha and expected and record.get('source'):
                known.setdefault(sha,{'expected':expected,'source':record['source'],'sha256':sha})
        sources=[];seen=set()
        folders=args.source_root or [ROOT/'docs/evidencias/etapa6/latest/native',ROOT/'data/market/native']
        for folder in folders:
            for path in sorted(folder.rglob('*.zip')) if folder.exists() else []:
                sha=digest(path)
                if sha in seen:continue
                seen.add(sha)
                if not zipfile.is_zipfile(path):
                    discovery.append({'path':str(path),'sha256':sha,'status':'source_unavailable','issue':'resposta_preservada_nao_e_pacote_zip'})
                elif sha not in known:
                    discovery.append({'path':str(path),'sha256':sha,'status':'source_metadata_unregistered',
                                      'issue':'fonte_e_identidade_documental_nao_registradas_para_este_hash'})
                else:sources.append({**known[sha],'path':str(path)})
    write_json(out/'sources.json',sources)
    report=collect_document_capital(out/'reprocessado',sources,documents,bundle)
    report['discovery_diagnostics']=discovery
    report['annual_run_id']=annual['id']
    report['applied_to_main_bundle']=False
    write_json(out/'report.json',report)
    print(json.dumps({k:report[k] for k in ['annual_run_id','sources_received','class_positions_generated','positions_before','positions_after']},ensure_ascii=True))
    print(json.dumps({'discovery_diagnostics':len(discovery),'parser_diagnostics':len(report['diagnostics'])},ensure_ascii=True))


if __name__=='__main__':main()
