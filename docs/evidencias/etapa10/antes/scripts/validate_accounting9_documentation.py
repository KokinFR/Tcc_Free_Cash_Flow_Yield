"""Replay contábil isolado de propostas documentais contra CSVs CVM preservados."""
from pathlib import Path
from copy import deepcopy
from datetime import datetime,timezone
import hashlib,json,sys,zipfile
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.collection import read_csv_member
from fcf.selection import match_document
from fcf.accounting import analyze_cashflow
from fcf.reviews import review_matches

OUT=ROOT/'docs/evidencias/etapa9/accounting'
def load(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    selected=load(OUT/'selected_companies.json')
    originals=load(ROOT/'data/runs/20261115T012614_c081c348/accounting_reviews.json')
    proposals=load(OUT/'documented_account_reviews_v2.json')+load(OUT/'lease_scope_account_reviews.json')
    cache={};reports=[];verified={}
    for c in selected:
        d=c['document'];year=d['archive'][-8:-4];member=f'dfp_cia_aberta_{c["statement"]}_{year}.csv'
        key=(d['archive'],member)
        if key not in cache:
            archive_path=ROOT/'data/raw'/d['archive']
            with zipfile.ZipFile(archive_path) as archive:cache[key]=read_csv_member(archive,member)
        frame=match_document(cache[key],d)
        fixture=OUT/'annual_inputs'/f'{c["cnpj"]}_{d["ID_DOC"]}_{c["statement"]}.csv'
        fixture.parent.mkdir(exist_ok=True);frame.to_csv(fixture,index=False,sep=';',encoding='utf-8-sig')
        matching=[r for r in originals if review_matches(r,d,c['statement'])]
        assert len(matching)<=1
        review=deepcopy(matching[0]) if matching else {}
        for p in proposals:
            if not review_matches(p,d,c['statement']):continue
            if not review:review={k:deepcopy(v) for k,v in p.items() if k!='accounts'}|{'accounts':{}}
            review['accounts'].update(deepcopy(p['accounts']))
            for a in p['accounts'].values():
                file=ROOT/a['source_file'];assert sha(file)==a['source_sha256']
                verified[a['source_file']]=a['source_sha256']
        flow=analyze_cashflow(frame,review or None)
        reports.append({'cnpj':c['cnpj'],'name':c['name'],'document':d,'statement':c['statement'],
                        'fixture':fixture.relative_to(ROOT).as_posix(),'fixture_sha256':sha(fixture),
                        'archive':d['archive'],'archive_sha256':sha(ROOT/'data/raw'/d['archive']),
                        'archive_url':'https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/'+d['archive'],
                        'before':{k:c['flow'].get(k) for k in ['fco','capex','fcf','issues']},
                        'proposed_after':{k:flow.get(k) for k in ['fco','capex','fcf','issues']},
                        'accounts':flow['accounts'],'scope':'Camada contábil somente; não reprocessa elegibilidade, capital, preços ou eventos.'})
    result={'checked_at':datetime.now(timezone.utc).isoformat(),'baseline_run':'20261115T012614_c081c348',
            'implementation_sha256':{name:sha(ROOT/name) for name in ['src/fcf/accounting.py','src/fcf/reviews.py','src/fcf/cash_components.py']},
            'source_hashes_verified':verified,'companies':reports}
    (OUT/'documented_replay.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps([{k:r[k] for k in ['cnpj','name','before','proposed_after']} for r in reports],ensure_ascii=True,indent=2))

if __name__=='__main__':main()
