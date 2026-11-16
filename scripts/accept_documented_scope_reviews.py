"""Aceita uma revisão de alcance previamente examinada; não infere invariância.

As decisões são dados documentais vinculados a documento, classe e intervalo.
O processamento financeiro continua usando as mesmas validações gerais.
"""
from pathlib import Path
import argparse,copy,json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import read_json,write_json,digest,now
from register_stage8_evidence import source_files


def accept(proposal,origin,decision):
    if proposal.get('status')!='proposed_documentary_scope_review':raise ValueError('revisao_nao_proposta')
    if not decision.get('accepted') or not decision.get('basis'):raise ValueError('decisao_documental_ausente')
    checked=source_files(proposal,origin.parent)
    if not checked:raise ValueError('fonte_primaria_ausente')
    row=copy.deepcopy(proposal)
    row.update(decision.get('metadata',{}))
    row.update(status='verified',reviewed_at=now(),review_basis=decision['basis'],
        original_proposal=origin.relative_to(ROOT).as_posix(),original_proposal_sha256=digest(origin),
        documentary_judgment=decision['judgment'],automatic_zero_or_missing_api_pass=False,
        source_files_verified=checked)
    return row


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('decisions',type=Path);p.add_argument('output',type=Path);args=p.parse_args()
    assert not args.output.exists(),'Preserve a revisão anterior; escolha outro arquivo de saída.'
    accepted=[]
    for decision in read_json(args.decisions):
        origin=ROOT/decision['proposal_file'];rows=read_json(origin)
        if isinstance(rows,dict):rows=[rows]
        row=next(r for r in rows if r['cnpj']==decision['cnpj'] and r['class_id']==decision['class_id'])
        accepted.append(accept(row,origin,decision))
    write_json(args.output,accepted)
    print(json.dumps({'accepted':len(accepted),'companies':[r['cnpj'] for r in accepted]}))


if __name__=='__main__':main()
