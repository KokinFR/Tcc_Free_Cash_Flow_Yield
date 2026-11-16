"""Integra pesquisa delimitada, preservando estados anteriores e provas."""
from pathlib import Path
import sys,json,copy
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'src'),str(ROOT/'scripts')]
from fcf.storage import read_json,write_json,digest,now,latest_run
from fcf.pipeline import execution_lock
from register_stage10_evidence import source_files,unique
OUT=ROOT/'docs/evidencias/etapa10'

def key(r):return tuple(str(r.get(k,'')) for k in ['cnpj','scenario','document_id','reference','version'])

def main():
    path=OUT/'research_updates_combined.json';data=read_json(path)
    checked=source_files(data,path.parent)
    if not checked:raise ValueError('Pesquisa sem fontes físicas')
    docs={c['cnpj']:c['document'] for c in latest_run('current')['companies']}
    for r in data['research']:
        d=docs[r['cnpj']]
        if (r['document_id'],r['reference'],str(r['version']))!=(d['ID_DOC'],d['DT_REFER'],d['VERSAO']):raise ValueError('Pesquisa de outra anual')
    with execution_lock():
        bundle_path=ROOT/'data/market/bundle.json';bundle=read_json(bundle_path);before=copy.deepcopy(bundle)
        target=OUT/'bundle_before_research.json'
        if target.exists():raise ValueError('Pesquisa já integrada; preservar a execução anterior')
        write_json(target,before)
        records=list(bundle.get('capital_event_research',[]));history=[]
        for row in data['research']:
            old=[r for r in records if key(r)==key(row)]
            history.extend({'replaced_at':now(),'previous':r,'replacement_file':str(path.relative_to(ROOT))} for r in old)
            records=[r for r in records if key(r)!=key(row)]
            applied=[e for e in bundle.get('events',[]) if e.get('cnpj')==row['cnpj'] and e.get('document_id')==row['document_id'] and row['scenario']=='current' and e.get('status')=='verified']
            if applied:row={**row,'registered_temporal_evidence_count':len(applied),'registration_note':'As provas registradas são avaliadas por classe/intervalo na execução; o estado do indicador não é inferido deste texto.'}
            records.append(row)
        bundle['capital_event_research']=records
        bundle.setdefault('capital_event_research_history',[]).extend(history)
        write_json(bundle_path,bundle)
        write_json(OUT/'registered_research.json',{'registered_at':now(),'rows':len(data['research']),
            'prior_states_preserved':len(history),'source_files_verified':unique(checked),'proposal_sha256':digest(path),
            'bundle_before_sha256':digest(target),'bundle_after_sha256':digest(bundle_path),
            'capital_and_events_unchanged':bundle['capital']==before['capital'] and bundle['events']==before['events']})
    print(json.dumps({'research_rows':len(data['research']),'prior_states_preserved':len(history),'physical_checks':len(checked)}))

if __name__=='__main__':main()
