"""Replay isolado: mesma DFC/documento, antes/depois do analisador contábil."""
import hashlib
import importlib.util
import json
import sys
import zipfile
from pathlib import Path

import pandas as pd

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'src'))
from fcf.accounting import analyze_cashflow
from fcf.collection import read_csv_member
from fcf.normalization import cnpj
from fcf.reviews import review_matches

EVIDENCE=Path(__file__).resolve().parent
baseline=json.loads((EVIDENCE/'baseline.json').read_text(encoding='utf-8'))
reviews=json.loads((ROOT/'config/accounting_reviews.json').read_text(encoding='utf-8'))
old_reviews=[r for r in reviews if r['cnpj'] not in {'02635522000195','07628528000159'}]
spec=importlib.util.spec_from_loader('fcf._accounting_before',loader=None)
before=importlib.util.module_from_spec(spec)
exec(compile((EVIDENCE/'accounting_before.py.txt').read_text(encoding='utf-8'),'<before>','exec'),before.__dict__)

all_changes=[]
for scenario in ('current','latest'):
    run_id=baseline['reproduction_'+scenario]
    run=json.loads((ROOT/'data/runs'/run_id/'results.json').read_text(encoding='utf-8'))
    buckets={}
    count=0
    for company in run['companies']:
        doc=company.get('document')
        statement=company.get('statement')
        if doc and statement:
            buckets.setdefault((doc['archive'],statement),[]).append(company)
    for (archive_name,statement),companies in buckets.items():
        with zipfile.ZipFile(ROOT/'data/raw'/archive_name) as archive:
            table=read_csv_member(archive,archive_name[:-4].replace('dfp_cia_aberta_','dfp_cia_aberta_'+statement+'_')+'.csv')
        table['_cnpj']=table.CNPJ_CIA.map(cnpj)
        table['_version']=pd.to_numeric(table.VERSAO)
        table['_cvm']=table.CD_CVM.astype(str).str.zfill(6)
        groups={key:group for key,group in table.groupby(['_cnpj','DT_REFER','_version','_cvm'],sort=False)}
        for company in companies:
            doc=company['document']
            key=(doc['CNPJ_CIA'],doc['DT_REFER'],int(doc['VERSAO']),doc['CD_CVM'].zfill(6))
            frame=groups.get(key,table.iloc[:0])
            old_review=next((r for r in old_reviews if review_matches(r,doc,statement)),None)
            new_review=next((r for r in reviews if review_matches(r,doc,statement)),None)
            old=before.analyze_cashflow(frame,old_review)
            new=analyze_cashflow(frame,new_review)
            keys=('fco','capex','fcf','issues')
            if any(old[k]!=new[k] for k in keys):
                all_changes.append({'scenario':scenario,'cnpj':company['cnpj'],'name':company['name'],
                    'document_id':doc['ID_DOC'],'before':{k:old[k] for k in keys},'after':{k:new[k] for k in keys}})
            count+=1
    print(scenario,count,'DFCs replayed',flush=True)

output={'source_sha256':hashlib.sha256((ROOT/'src/fcf/accounting.py').read_bytes()).hexdigest(),
        'changes':all_changes}
(EVIDENCE/'accounting_numeric_changes.json').write_text(json.dumps(output,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
print(json.dumps(output,ensure_ascii=True,indent=2))
