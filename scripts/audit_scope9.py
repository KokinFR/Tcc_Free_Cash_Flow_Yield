"""Alcance integral das regras alteradas nos registros do baseline preservado."""
from pathlib import Path
import sys,json,csv
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import read_json,write_json,now
from fcf.normalization import text
from fcf.accounting import classify
OUT=ROOT/'docs/evidencias/etapa9'

def main():
    baseline=read_json(OUT/'baseline.json');run=read_json(ROOT/'data/runs'/baseline['runs']['current']/'results.json')
    leases=[];changed=[];examined=0
    for c in run['companies']:
        for a in c['flow']['accounts']:
            examined+=1
            if not a['code'].startswith('6.02.'):continue
            decision,reason=classify(a['description'])
            item={'cnpj':c['cnpj'],'name':c['name'],'document_id':c['document']['ID_DOC'],'reference':c['document']['DT_REFER'],
                  'version':c['document']['VERSAO'],'statement':c['statement'],'account':a['code'],'description':a['description'],
                  'raw_value':a['raw_value'],'scale':a['scale'],'currency':a['currency'],'value_brl':a['value_brl'],
                  'previous_decision':a.get('economic_decision',a['decision']),'new_automatic_decision':decision,'new_reason':reason,
                  'previous_fcf':c['flow']['fcf'],'previous_yield':c['yield_percent'],'previous_review':a.get('review') is not None}
            if 'ARREND' in text(a['description']):leases.append(item)
            if decision!=item['previous_decision']:changed.append(item)
    for name,rows in [('lease_scope',leases),('classification_scope',changed)]:
        write_json(OUT/(name+'.json'),rows)
        with (OUT/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]) if rows else ['cnpj'],delimiter=';');writer.writeheader();writer.writerows(rows)
    summary={'checked_at':now(),'baseline_run':run['id'],'consultable_companies_scanned':len(run['companies']),
             'previous_fcf_companies_scanned':sum(c['flow']['fcf'] is not None for c in run['companies']),
             'accounts_scanned':examined,'lease_investing_accounts':len(leases),
             'nonzero_lease_investing_accounts':sum(a['value_brl'] not in {0,None} for a in leases),
             'nonzero_lease_companies':len({a['cnpj'] for a in leases if a['value_brl'] not in {0,None}}),
             'description_decision_changes':len(changed),'reviewed_decisions_are_not_overwritten_by_this_scan':True}
    write_json(OUT/'scope_summary.json',summary);print(json.dumps(summary))

if __name__=='__main__':main()
