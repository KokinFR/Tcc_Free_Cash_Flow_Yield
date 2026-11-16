"""Retira da seleção propostas refutadas, mantendo a evidência e snapshots."""
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import read_json,write_json,digest,now
from fcf.capital import capital_record_id
from fcf.pipeline import execution_lock
source=ROOT/'docs/evidencias/etapa8/capital/proposal_withdrawals_v2.json'
review=read_json(source);rows=[]
for name in review['affected_reports']:
    item=read_json(source.parent/name)
    rows.extend(item.get('capital',[]) if isinstance(item,dict) else item)
targets={}
for rejection in review['withdrawn']:
    matches=[r for r in rows if all(str(r.get(k,''))==str(rejection[k]) for k in ['cnpj','class_id','issued'])]
    for r in matches:targets[capital_record_id(r)]=rejection
with execution_lock():
    path=ROOT/'data/market/bundle.json';bundle=read_json(path)
    write_json(ROOT/'docs/evidencias/etapa8/bundle_before_withdrawals.json',bundle)
    active=[];removed=[]
    for row in bundle['capital']:
        rejection=targets.get(capital_record_id(row))
        if rejection:
            record={'record':row,'review':rejection,'review_file':source.relative_to(ROOT).as_posix(),
                    'review_sha256':digest(source),'reviewed_at':now(),'status':'rejected_for_valuation'}
            removed.append(record)
        else:active.append(row)
    bundle['capital']=active;bundle.setdefault('rejected_capital_evidence',[]).extend(removed)
    write_json(path,bundle)
    write_json(ROOT/'docs/evidencias/etapa8/withdrawals_applied.json',{'review':str(source),'removed_from_active':len(removed),
        'records':removed,'active_after':len(active),'sources_deleted':False,'snapshots_preserved':True})
print(json.dumps({'removed_from_active':len(removed),'active_capital_after':len(active)}))
