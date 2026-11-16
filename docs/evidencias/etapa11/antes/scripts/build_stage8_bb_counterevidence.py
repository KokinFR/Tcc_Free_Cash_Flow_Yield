"""Preserva a divergência de18ações da posição própria do Banco do Brasil."""
from pathlib import Path
from copy import deepcopy
import sys,json
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import read_json,write_json,latest_run,digest,now
out=ROOT/'docs/evidencias/etapa8/final_review';bundle=read_json(ROOT/'data/market/bundle.json')
company='00000000000191';c=next(c for c in latest_run('current')['companies'] if c['cnpj']==company)
point=next(r for r in bundle['capital'] if r['cnpj']==company and r['document_id']==c['document']['ID_DOC'] and (r.get('position_date') or r['reference'])=='2025-12-31')
source=next(r for r in read_json(out/'remaining_ledgers/manifest.json') if r['cnpj']==company and 'Individual' in r['ipe']['Tipo'])
assert digest(ROOT/source['file'])==source['sha256']
counter=deepcopy(point);counter.pop('capital_record_id',None)
counter.update(treasury='22370417',scale='1',precision='exact',position_date='2025-12-31',valid_from='2025-12-31',valid_to='2025-12-31',position_basis='period_end',
    source=source['url'],location='Informe próprio CVM990546v1, página física2, Banco do Brasil/CNPJ00.000.000/0001-91, tesouraria ON inicial e final.',
    capital_document_id='990546',capital_document_type='IPE',capital_document_version='1',source_reference='2025-12-01',
    reconciliation_reason='Contraprova na mesma data: o informe próprio declara exatamente22.370.417ON, contra22.370.399na posição anual. Diferença18ações permanece sem conciliação de vigência/escopo; preservar ambas sem preferência. A precisão é exact, sem o contrato de substituição exact_override.',
    ingestion_mode='documented_conflicting_primary_position')
counter['unit_evidence']={'method':'field_bound_primary_sources_conflict_preserved','issued_source':deepcopy(point.get('unit_evidence')),
    'raw_values':{k:v for k,v in c['capital_raw'][0].items() if k.startswith('QT_ACAO_')},
    'treasury_source':{'file':source['file'],'sha256':source['sha256'],'url':source['url'],'pages':[2],'quantity':'22370417','position_basis':'monthly_closing_balance'},
    'automatic_conflict_resolution':False}
write_json(out/'bb_counterevidence_v2.json',{'capital':[counter],'difference':'18','annual_treasury':'22370399','own_monthly_treasury':'22370417','generated_at':now(),'supersedes_representation':'bb_counterevidence.json','financial_amounts_changed':False})
print(json.dumps({'conflicting_capital_points':1,'difference':18}))
