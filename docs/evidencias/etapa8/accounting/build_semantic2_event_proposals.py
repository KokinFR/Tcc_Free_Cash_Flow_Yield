"""SmartFit com ponte completa; Gerdau preserva evento real e conflito residual."""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent;E=OUT/'extra_events/semantic2'
annual=json.loads((E/'annual_manifest.json').read_text(encoding='utf-8'));monthly=json.loads((E/'monthly_manifest.json').read_text(encoding='utf-8'))
a=next(r for r in annual if r['cnpj']=='07594978000178');c=a['capital'];m=next(r for r in monthly if '990563' in r['file'])
assert c['issued']=='597250053' and c['treasury']=='2788'
support=[{'kind':'selected_annual_paid_capital_rollforward','url':a['url'],'file':a['package'],'sha256':a['package_sha256'],
  'pdf_file':a['file'],'pdf_sha256':a['sha256'],'pages':[3,12,25,84,111],'component':'issued','scope':['2025-01-01','2025-12-31']},
 {'kind':'individual_own_monthly_treasury_invariance','url':m['url'],'file':m['file'],'sha256':m['sha256'],'pages':[1],
  'component':'treasury','opening':'2788','closing':'2788','explicit_no_movements':True,'scope':['2025-12-01','2025-12-31'],'ipe':m['ipe']}]
for s in support:assert hashlib.sha256((ROOT/s['file']).read_bytes()).hexdigest()==s['sha256']
r={k:c[k] for k in ['cnpj','cvm','document_id','reference','version','class_id']}
r.update(ticker='SMFT3',from_date='2025-12-30',to_date='2025-12-31',status='verified',evidence_kind='capital_invariance',
 quantities=['issued','treasury'],source=a['url'],source_sha256=a['package_sha256'],
 location='DFP155246v1, PDF físico84 e111, DMPL12/25, quadrocapital3; informe próprioIPE990563v1,p1',
 reason='A anual informa subscrição e integralização de11007764ON e a homologação concluída, anunciada em10/03/2025, após encerramento das sobras26/02; o capital passou de586242289 para597250053ON. Não se usa a aprovação10/12/2024 como execução. Nota21 e DMPL completam a composição anual, sem outra emissão/cancelamento residual. Informe próprioSmartFit(CNPJ07594978000178) de12/2025 marca nenhuma operação com2788ON em tesouraria de abertura/fechamento; PN0 não cria classe necessária no capital final, que tem somenteON. As doações entre controladores de30/12 não alteram emitidas nem tesouraria da Companhia. O conjunto resolve o intervalo30–31/12 sem utilizar posições atuais.',
 supporting_sources=support,expected_position={'issued':'597250053','treasury':'2788','position_date':'2025-12-31'},
 events=[{'type':'paid_and_ratified_issued_increase','shares':11007764,'approval_date':'2024-12-10','subscription_closed':'2025-02-26','effective_date':None,
          'known_completed_by':'2025-03-10','basis':'Nota anual declara subscritas/integralizadas e capital passou após homologação, comunicada em10/03; não inventa dia exato do crédito.'}],
 classification='sufficient_primary_documents',financial_components_not_modified=True)
(OUT/'proposals_semantic2_extra_events.json').write_text(json.dumps([r],ensure_ascii=False,indent=2),encoding='utf-8')

a=next(r for r in annual if r['cnpj']=='33611500000119');m=next(r for r in monthly if '990524' in r['file'])
assert 23800561+sum([115000,110000,200000,220000,341400,240000,332243])-41945==25317259
residual={'cnpj':'33611500000119','document_id':'154830','version':'1','reference':'2025-12-31',
 'selected_position':{'ON':{'issued':717782619,'treasury':418800},'PN':{'issued':1283097330,'treasury':25317258}},
 'monthly_position':{'ON':418800,'PN':25317259},'difference_pn':1,
 'event_in_required_interval':{'class_id':'PN','event_date':'2025-12-31','type':'stock_plan_treasury_delivery','shares':-41945,'direction_basis':'Reconciliação do livro:23800561+1558643−41945=25317259'},
 'treasury_at_2025_12_30_by_monthly':25359204,'treasury_at_2025_12_30_by_annual_plus_event':25359203,
 'missing':'Documento que concilie a divergência de1PN e confirme a quantidade efetiva após entrega31/12; não escolher entre25359203 e25359204 para30/12.',
 'source_annual':a,'source_monthly':m,
 'issued_reconciliation':{'ON':{'opening':719956830,'cancellations':2174211,'closing':717782619},'PN':{'opening':1358848730,'cancellations':75751400,'closing':1283097330}},
 'on_treasury_interval':'Saldo418800ON confere, última compra19/12; não elimina pendência dePN da capitalização conjunta.',
 'financial_components_not_modified':True}
(E/'gerdau_event_conflict.json').write_text(json.dumps(residual,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'complete_proposals':1,'gerdau_real_event_and_difference_preserved':True},ensure_ascii=True))
