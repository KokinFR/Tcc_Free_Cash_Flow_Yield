"""Diferencial de classificação em todas as contas do baseline preservado."""
from pathlib import Path
import importlib.util,json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.accounting import classify
from fcf.storage import read_json,write_json,digest,now
OUT=ROOT/'docs/evidencias/etapa10'
before=OUT/'antes/src/fcf/accounting.py'
spec=importlib.util.spec_from_file_location('fcf.accounting_before10',before)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
baseline=read_json(OUT/'baseline.json');run=read_json(ROOT/'data/runs'/baseline['runs']['current']/'results.json')
changes=[];count=0
for company in run['companies']:
    for a in company['flow']['accounts']:
        count+=1
        old=module.classify(a['description']);new=classify(a['description'])
        if old!=new:
            changes.append({'cnpj':company['cnpj'],'name':company['name'],'document':company['document'],
                'previous_fcf':company['flow']['fcf'],'previous_yield':company['yield_percent'],
                'code':a['code'],'description':a['description'],'raw_value':a['raw_value'],'value_brl':a['value_brl'],
                'previous_effective_decision':a['decision'],'old_rule':old,'new_rule':new,
                'decision_changed':old[0]!=new[0]})
result={'checked_at':now(),'baseline_run':run['id'],'companies':len(run['companies']),'accounts':count,
    'before_code_sha256':digest(before),'after_code_sha256':digest(ROOT/'src/fcf/accounting.py'),
    'changed_accounts':len(changes),'changed_decisions':sum(r['decision_changed'] for r in changes),
    'previous_available_fcf_companies_affected':sorted({r['cnpj'] for r in changes if r['decision_changed'] and r['previous_fcf'] is not None and r['value_brl'] not in (0,None)}),
    'changes':changes}
write_json(OUT/'classifier/scope.json',result)
print(json.dumps({k:v for k,v in result.items() if k!='changes'},ensure_ascii=True))
