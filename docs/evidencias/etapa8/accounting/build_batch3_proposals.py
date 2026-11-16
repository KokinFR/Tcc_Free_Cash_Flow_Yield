"""Revisoes das classes com dados primarios completos e intervalo demonstrado."""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent;E=OUT/'extra_events/batch3'
annual=json.loads((E/'annual_manifest.json').read_text(encoding='utf-8'))
monthly=json.loads((E/'monthly_manifest.json').read_text(encoding='utf-8'))
notices=json.loads((E/'remaining_notices_manifest.json').read_text(encoding='utf-8'))
extra=json.loads((E/'additional_issuer_manifest.json').read_text(encoding='utf-8'))
capital=json.loads((ROOT/'docs/evidencias/etapa8/capital/batch3_proposals.json').read_text(encoding='utf-8'))['capital']
cases=[
 {'cnpj':'07415333000120','ticker':'SIMH3','pages':[3,13,127,128],'seq':'990167','from_date':'2025-12-30',
  'reason':'Nota26.1 fixa873040533ON em2024/2025 e capital1174362MIL; DMPL anual completa sem movimentos de capital. Transferências de plano e recompras permanecem na tesouraria, não são emissão ou cancelamento. Informe individual próprioSimpar(CNPJ07415333000120) registra expressamente nenhuma operação em12/2025, com19445017ON de abertura/fechamento, igual ao quadro de capital selecionado. O conjunto nota/DMPL/livro próprio demonstra invariância dos componentes30–31/12/2025; não se infere a partir de ausência deAPI nem se inclui capital de controladas.',
  'judgment':'A invariância de emitidas usa nota de composição, DMPL completa e movimentação separada de tesouraria, sem frase literal de ausência de emissões.'},
 {'cnpj':'64904295000103','ticker':'CAML3','pages':[3,7,12,13,84,85],'seq':'1012925','from_date':'2026-02-27',
  'reason':'O exercício anual é01/03/2025–28/02/2026, não2025-calendário. Nota22a discrimina350000000ON em28/02/2025 e2026;8928768ON tesouraria em ambas datas. O balanço físico7 abre a rubrica monetária:950374MIL de capital menos12380MIL de gastos de emissão e68516MIL de ações em tesouraria=869478MIL; não são números de ações nem conflito de quantidade. A DMPL anual corrente completa mantém869478MIL nessa apresentação; DFC informa0aquisições próprias no exercício. Informe próprioCamil de02/2026 declara nenhuma operação e8928768ON início/fim. Assim ambos componentes são invariantes27–28/02/2026, o intervalo efetivo desta posição/pregão; não se força janela30–31/12.',
  'judgment':'Comparativos e DMPL integral comprovam emitidas; informe mensal próprio resolve tesouraria no intervalo27–28/02.'},
 {'cnpj':'14110585000107','ticker':'CASH3','pages':[3,89,90,91],'seq':'991139','from_date':'2025-12-30',
  'reason':'Nota17a daDFP155473v1, lida visualmente nos físicos89–90 devido ao mapa de fontesCIDdefeituoso, apresenta rollforward completo87169265ON iniciais até113222554ON finais, última deliberação04/11/2025. A ataCVM965261 de04/11, página2, comprova239774ON totalmente subscritas e integralizadas na presente data e homologa o aumento ato contínuo: esta é execução documentada, não aprovação tomada como data efetiva sem prova. Não há emissão posterior no rollforward2025. O informe individual próprioMéliuzCNPJ14110585000107 marca0ON em tesouraria, semoperações no mês12/2025. Os dois componentes são invariantes30–31/12/2025. Aumento em05/01/2026 citado por relatórios posteriores não altera o cenário2025.',
  'notice':'965261','events':[{'type':'issued_increase','approval_date':'2025-11-04','effective_date':'2025-11-04','shares':239774,'basis':'Ata item5.2: subscritas e integralizadas na presente data;5.3homologa ato contínuo.'}],
  'judgment':'A leitura visual da nota é evidência primária; o textoCIDnão foi interpretado como documento ausente.'},
 {'cnpj':'60746948000112','tickers':{'ON':'BBDC3','PN':'BBDC4'},'pages':[3,103,227,229],'seq':'990306','from_date':'2025-12-30',
  'reason':'Nota25a da anual reconciliaON5330304681−26433900=5303870781;PN5311865547−23724300=5288141247. O cancelamento aprovado07/02 não tem data efetiva inventada: a fonte oficial do emissor3T25 já apresenta exatamente as quantidades finais por classe em30/09/2025, portanto o evento estava consumado no máximo nessa data. Não se usa seu FCO/CAPEX. A anual discrimina aquisição4970900ON/PN emjaneiro e15000000ON/PN no1ºtrimestre; nota25d e quadrofinal fixam7500000ON+7500000PN de tesouraria, sem outros resíduos. Informe individual próprioBradescoCNPJ60746948000112, página1, marca nenhuma operação em12/2025, com7500000de cada classe no início/fim. A conciliação anual porclasse+estadoanterior30/09+livro próprio resolve30–31/12, sem usar quantidades atuais.',
  'quarter':'bradesco_q3_2025_issuer.pdf','quarter_pages':[126],
  'events':[{'type':'issued_cancellation','approval_date':'2025-02-07','effective_date':None,'known_completed_by':'2025-09-30','shares_by_class':{'ON':-26433900,'PN':-23724300},'basis':'Fonte oficial3T25 já apresenta contagens posteriores ao cancelamento em30/09; não se presume data efetiva igual à aprovação.'}]},
]
proposals=[]
for case in cases:
 a=next(r for r in annual if r['cnpj']==case['cnpj']);m=next(r for r in monthly if case['seq'] in r['file'] and 'error' not in r)
 support=[{'kind':'selected_native_annual_capital_dmpl_rollforward','url':a['url'],'file':a['package'],'sha256':a['package_sha256'],
  'pdf_file':a['file'],'pdf_sha256':a['sha256'],'pdf_member':a['member'],'pages':case['pages'],'component':'issued_and_treasury','reference':a['capital']['reference']},
 {'kind':'individual_own_monthly_treasury_invariance','url':m['url'],'file':m['file'],'sha256':m['sha256'],'pages':[1],
  'component':'treasury','explicit_no_movements':True,'ipe':m['ipe']}]
 if case.get('notice'):
  n=next(r for r in notices if case['notice'] in r['file'])
  support.append({'kind':'subscribed_paid_and_ratified_issued_increase','url':n['url'],'file':n['file'],'sha256':n['sha256'],'pages':[1,2,3],'component':'issued','effective_date':'2025-11-04','ipe':n['ipe']})
 if case.get('quarter'):
  q=next(r for r in extra if r['file'].endswith(case['quarter']))
  support.append({'kind':'earlier_official_issued_position_after_cancellation','url':q['url'],'file':q['file'],'sha256':q['sha256'],'pages':case['quarter_pages'],
    'component':'issued','position_date':'2025-09-30','numerator_used':False})
 for s in support:assert hashlib.sha256((ROOT/s['file']).read_bytes()).hexdigest()==s['sha256']
 for cap in [r for r in capital if r['cnpj']==case['cnpj']]:
  proposal={k:cap[k] for k in ['cnpj','cvm','document_id','reference','version','class_id']}
  proposal.update(ticker=case.get('ticker') or case['tickers'][cap['class_id']],from_date=case['from_date'],to_date=cap['position_date'],
   status='verified',evidence_kind='capital_invariance',quantities=['issued','treasury'],source=a['url'],source_sha256=a['package_sha256'],
   location=f"DFP{cap['document_id']}v{cap['version']},PDFfísico{case['pages']};mensalpróprioIPE{case['seq']}p1",reason=case['reason'],
   supporting_sources=support,expected_position={'issued':cap['issued'],'treasury':cap['treasury'],'position_date':cap['position_date']},
   classification='sufficient_primary_documents',financial_components_not_modified=True)
  if case.get('judgment'):proposal['documentary_judgment']=case['judgment']
  if case.get('events'):proposal['events']=case['events']
  proposals.append(proposal)
(OUT/'proposals_batch3_extra_events.json').write_text(json.dumps(proposals,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'proposals':len(proposals),'companies':len(cases)},ensure_ascii=True))
