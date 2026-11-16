"""Revisões explícitas de espécie/classe, sem substituir o cadastro original."""
from pathlib import Path
import argparse,json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import read_json,write_json,latest_run,now
from fcf.pipeline import execution_lock
from fcf.official_identity import corrected_asset
from register_stage8_evidence import source_files


def verify_review_sources(review,base):
    """A prova de uma revisão não pode ser emprestada de outra do lote."""
    checked=source_files(review,base)
    if not checked:raise ValueError('revisao_identidade_sem_fonte_fisica_propria')
    hashes={r['sha256'] for r in checked};bound=[]
    def visit(obj):
        if isinstance(obj,dict):
            urls={obj.get(k) for k in ['url','source','final_url'] if isinstance(obj.get(k),str)}
            for path_key,hash_key in [('file','sha256'),('path','sha256'),('pdf_file','pdf_sha256'),('pdf_path','pdf_sha256'),('package_path','package_sha256')]:
                if obj.get(path_key) and obj.get(hash_key)==review.get('sha256') and obj[hash_key] in hashes and review.get('source') in urls:
                    bound.append({'file':obj[path_key],'sha256':obj[hash_key],'source':review['source']})
            for value in obj.values():
                if isinstance(value,(dict,list)):visit(value)
        elif isinstance(obj,list):
            for value in obj:visit(value)
    visit(review.get('supporting_sources',[]))
    if not bound:raise ValueError('fonte_principal_identidade_nao_vinculada_ao_arquivo_e_url')
    return checked


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('proposal',type=Path);p.add_argument('--label',required=True);args=p.parse_args()
    out=ROOT/'docs/evidencias/etapa8/identity';report_path=out/f'corrections_registered_{args.label}.json'
    if report_path.exists():raise ValueError('Escolha outro label; preserve o registro anterior.')
    reviews=read_json(args.proposal);checked=[]
    for r in reviews:checked.extend(verify_review_sources(r,args.proposal.parent))
    docs={c['cnpj']:c['document'] for c in latest_run('current')['companies']}
    with execution_lock():
        path=ROOT/'data/market/bundle.json';bundle=read_json(path);candidate={**bundle,'identity_class_reviews':bundle.get('identity_class_reviews',[])+reviews}
        for r in reviews:
            d=docs[r['cnpj']];assert str(r['cvm']).zfill(6)==str(d['CD_CVM']).zfill(6)
            matching=[a for a in bundle['assets'] if a['cnpj']==r['cnpj'] and a['ticker']==r['ticker']
                and a.get('source_document_id')==r['original_source_document_id'] and a.get('identity_sha256')==r['original_source_sha256']]
            assert len(matching)==1,'Registro bruto não unívoco'
            original=matching[0];assert original['valid_from']<=r['scope_from']<=r['scope_to']<=original['valid_to']
            result=corrected_asset(original,candidate,r['scope_from'],d)
            assert not result.get('identity_conflict') and result.get('identity_class_reviews') and (result['kind'],result['class_id'])==(r['kind'],r['class_id'])
        write_json(out/f'bundle_before_corrections_{args.label}.json',bundle)
        bundle['identity_class_reviews']=list({json.dumps(r,sort_keys=True,ensure_ascii=False):r for r in candidate['identity_class_reviews']}.values())
        write_json(path,bundle);write_json(report_path,{'registered_at':now(),'reviews':reviews,'sources_verified':checked})
    print(json.dumps({'accepted':len(reviews)}))


if __name__=='__main__':main()
