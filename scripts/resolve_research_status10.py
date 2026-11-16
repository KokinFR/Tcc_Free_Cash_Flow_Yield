"""Retira pedidos de registro já cumpridos; não altera fatos ou critérios financeiros."""
from pathlib import Path
import copy,re,sys,json
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import read_json,write_json,latest_run,now,digest
from fcf.pipeline import execution_lock
OUT=ROOT/'docs/evidencias/etapa10'

def main():
    run=latest_run('current');audit=read_json(ROOT/'data/runs'/run['id']/'requirements_matrix.json')
    rows={r['cnpj']:r for r in audit['rows']};changes=[]
    with execution_lock():
        path=ROOT/'data/market/bundle.json';bundle=read_json(path);before=copy.deepcopy(bundle)
        snapshot=OUT/'bundle_before_research_resolution.json'
        if snapshot.exists():raise ValueError('Estados já conciliados; preservar o registro anterior')
        for record in bundle.get('capital_event_research',[]):
            row=rows.get(record.get('cnpj'));d=row['document'] if row else {}
            if (not row or record.get('scenario')!='current' or record.get('document_id')!=d.get('ID_DOC')
                or record.get('reference')!=d.get('DT_REFER') or str(record.get('version'))!=str(d.get('VERSAO'))):continue
            flags=row['requirements']
            if not all(flags.get(k) for k in ['quantities','prices','events','capital_date']):continue
            old=copy.deepcopy(record);remaining=[]
            for gap in record.get('missing_information',[]):
                if flags.get(gap.get('requirement')) is True:continue
                gap=copy.deepcopy(gap)
                for field in ['needed','reason','information']:
                    if isinstance(gap.get(field),str):
                        gap[field]=re.sub(r'Proposta temporal em [^;]+; aprovação de registro pelo responsável central\.\s*','',gap[field])
                remaining.append(gap)
            record['missing_information']=remaining
            record['status']='partial' if remaining else 'verified_temporal'
            record['registered_temporal_evidence_status']='applied_and_verified_in_identified_run'
            record['registered_temporal_evidence_run']=run['id']
            record['registration_note']='Capital e eventos deste intervalo já foram conciliados na execução identificada; pendências remanescentes têm seu próprio requisito.'
            if record!=old:changes.append({'previous':old,'replacement':copy.deepcopy(record),'updated_at':now()})
        if not changes:raise ValueError('Nenhum estado pendente de conciliação')
        write_json(snapshot,before)
        bundle.setdefault('capital_event_research_history',[]).extend(changes)
        assert bundle['capital']==before['capital'] and bundle['events']==before['events']
        write_json(path,bundle)
        write_json(OUT/'research_resolution.json',{'updated_at':now(),'verification_run':run['id'],'changes':changes,
            'capital_and_events_unchanged':True,'before_sha256':digest(snapshot),'after_sha256':digest(path)})
    print(json.dumps({'research_records_updated':len(changes),'financial_facts_unchanged':True}))

if __name__=='__main__':main()
