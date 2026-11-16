"""Revê provas por registro e completa URL somente de manifesto preservado."""
from pathlib import Path
from copy import deepcopy
import json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'src'),str(ROOT/'scripts')]
from fcf.storage import read_json,write_json,digest,now
from fcf.pipeline import execution_lock
from register_stage8_identity_corrections import verify_review_sources
out=ROOT/'docs/evidencias/etapa8/identity';manifest=read_json(out/'mglu_b3_manifest.json')
assert digest(ROOT/manifest['file'])==manifest['sha256']
with execution_lock():
    path=ROOT/'data/market/bundle.json';bundle=read_json(path);write_json(out/'bundle_before_per_review_source_verification.json',bundle)
    checks=[];replacements=[]
    for original in bundle.get('identity_class_reviews',[]):
        review=deepcopy(original)
        for source in review.get('supporting_sources',[]):
            if source.get('sha256')==review['sha256']==manifest['sha256'] and not source.get('url') and not source.get('source'):
                assert review['source']==manifest['url'] and digest(ROOT/source['file'])==manifest['sha256']
                source['url']=manifest['url']
                source['acquisition_manifest']='docs/evidencias/etapa8/identity/mglu_b3_manifest.json'
                source['acquisition_manifest_sha256']=digest(out/'mglu_b3_manifest.json')
        checked=verify_review_sources(review,out)
        checks.append({'review_id':review['review_id'],'source':review['source'],'sha256':review['sha256'],'verified_files':checked})
        if review!=original:bundle.setdefault('identity_review_metadata_history',[]).append({'previous':original,'replacement':review,'at':now(),'reason':'URL da fonte física ligada ao manifesto de coleta preservado; sem mudar espécie, classe, período, valores ou hash principal.'})
        replacements.append(review)
    bundle['identity_class_reviews']=replacements;write_json(path,bundle)
    write_json(out/'per_review_source_verification.json',{'checked_at':now(),'passed':True,'checks':checks,'financial_facts_changed':False})
print(json.dumps({'reviews_verified':len(checks),'passed':True}))
