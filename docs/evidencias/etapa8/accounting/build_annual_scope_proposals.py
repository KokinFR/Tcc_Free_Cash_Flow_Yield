"""Julgamentos documentais de completude anual; mensal nao e requisito universal."""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent
reviews=json.loads((ROOT/'docs/evidencias/etapa8/events/independent_baza_gps_scope_review.json').read_text(encoding='utf-8'))
cases={
 '04902979000144':{'ticker':'BAZA3','pages':[2,9,10,51,70,71],
  'reason':'A DFP anual selecionada apresenta56058315ON e0próprias; a nota15 identifica integralmente os titulares pordomicílio eporacionista, além das reservas2253MIL. A DMPL anual completa conserva3654918MIL de capital e2253MIL na coluna combinada de reservas/opções/tesouraria, com0 em todas as transações pertinentes. A DFC anual discrimina o subtotal financeiro inteiro exclusivamente emJCP448643MIL, sem fluxo de compra/venda de ações próprias. As tabelas completas e notas reconciliadas demonstram ausência de movimentos próprios pertinentes no ano que contém30–31/12; o julgamento documental resolve o intervalo sem exigir mensal por rotina. Não se usa zero isolado, ausênciaAPI, posição de administrador nem carteira bancária deTVM como tesouraria de ações.',
  'arithmetic':{'issued':56058315,'treasury':0,'capital_mil_opening':3654918,'capital_mil_closing':3654918,'capital_reserves_mil_opening':2253,'capital_reserves_mil_closing':2253,'financing_mil':-448643,'financing_only_cash_line':'JCP'}},
 '09229201000130':{'ticker':'GGPS3','pages':[2,7,9,19,21,133,134,135,137],
  'reason':'O instrumento anual completo reconcilia674854731+2425971(PROCA)+72729277(bonificação)=750009979ON; o quadro de capital declara0próprias e a nota33 distribui integralmente o capital entre titulares. A DFC individual fecha todo financiamento32.775MIL de emissão−219.276MIL de dividendos=−186.501MIL; a DMPL reconcilia154614MIL iniciais+34201MIL de reservas=188815MIL na coluna combinada, sem recompra ou entrega própria residual. O aviso981161AnexoII separa aprovação11/12,base16/12,ex17/12 e crédito19/12; registros de titulares18/12 e anual comprovam execução anterior ao intervalo, sem fundir as datas. As frações agrupadas/leiloadas não cancelam emitidas. O conjunto completo resolve30–31/12 por julgamento documental; não se impõe mensal próprio universal nem se usa posição do controlador como tesouraria.',
  'arithmetic':{'issued_opening':674854731,'proca_shares':2425971,'bonus_shares':72729277,'issued_closing':750009979,'treasury':0,
    'financing_mil':{'issued_cash':32775,'dividends':-219276,'total':-186501},'combined_reserve_mil':{'opening':154614,'movement':34201,'closing':188815}}}
}
out=[]
for item in reviews:
 a=item['source'];cap=a['capital'];case=cases[cap['cnpj']]
 assert cap['issued']==item['issued'] and cap['treasury']==item['treasury']=='0'
 sources=[{'kind':'complete_annual_capital_dfc_dmpl_scope_judgment','url':a['url'],'file':a['package'],'sha256':a['package_sha256'],
   'pdf_file':a['file'],'pdf_sha256':a['sha256'],'pages':case['pages'],'component':'issued_and_treasury','scope':['2025-01-01','2025-12-31']}]
 if cap['cnpj']=='09229201000130':
  n=json.loads((OUT/'extra_events/batch3/gps_aviso_manifest.json').read_text(encoding='utf-8'))
  sources.append({'kind':'bonus_credit_and_fraction_treatment_notice','url':n['url'],'file':n['file'],'sha256':n['sha256'],'pages':[1,3,4],'component':'issued'})
 for s in sources:assert hashlib.sha256((ROOT/s['file']).read_bytes()).hexdigest()==s['sha256']
 r={k:cap[k] for k in ['cnpj','cvm','document_id','reference','version','class_id']}
 r.update(ticker=case['ticker'],from_date='2025-12-30',to_date='2025-12-31',status='verified',evidence_kind='capital_invariance',
   quantities=['issued','treasury'],source=a['url'],source_sha256=a['package_sha256'],
   location=f"DFP{cap['document_id']}v{cap['version']},PDFfísico{case['pages']};revisãoindependente events/independent_baza_gps_scope_review.json",reason=case['reason'],
   supporting_sources=sources,expected_position={'issued':cap['issued'],'treasury':cap['treasury'],'position_date':'2025-12-31'},
   documentary_judgment='Suficiência da representação anual completa de capital/fluxos/DMPL. Não existe frase literal nenhum movimento30–31/12 nem livro mensal próprio utilizado. A decisão depende do instrumento integral conciliado, sem conflito positivo conhecido, e exige revalidação em outra versão/período.',
   reconciliation_arithmetic=case['arithmetic'],classification='sufficient_complete_annual_scope_judgment',
   financial_components_not_modified=True,automatic_zero_or_missing_api_pass=False,
   independent_review_file='docs/evidencias/etapa8/events/independent_baza_gps_scope_review.json')
 out.append(r)
(OUT/'proposals_annual_scope_extra_events.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
partial=OUT/'partial_extra_event_evidence.json'
if partial.exists():
 records=json.loads(partial.read_text(encoding='utf-8'))
 for r in records:
  if r['cnpj'] in cases:r['subsequent_review']={'status':'resolved_by_complete_annual_scope_judgment','file':'docs/evidencias/etapa8/accounting/proposals_annual_scope_extra_events.json','original_partial_findings_preserved':True}
 partial.write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'explicit_annual_scope_proposals':len(out),'not_a_general_rule':True},ensure_ascii=True))
