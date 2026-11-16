"""Propostas documentais de pontes curtas; sem tocar bundle ou configuracao."""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent;E=OUT/'extra_events'
annual=json.loads((E/'native_annual_manifest.json').read_text(encoding='utf-8'))
monthly=json.loads((E/'monthly_manifest.json').read_text(encoding='utf-8'))
notices=json.loads((E/'notices_manifest.json').read_text(encoding='utf-8'))
cases=[
 {'cnpj':'02387241000160','ticker':'RAIL3','pages':[12,70,71,133,134,135],
  'monthly_seq':'991147','monthly_pages':[1],
  'reason':'A nota5.17 e a DMPL anual reconciliam1854868949ON iniciais mais3959668ON efetivamente emitidas na reorganização societária de14/08/2025=1858828617ON finais. A nota4.3 confirma que as novas ações foram emitidas e entregues, não somente autorizadas. Opções do plano são transferências da tesouraria, sem emissão adicional. O informe individual próprioRumo(CNPJ02387241000160), de12/2025, registra somente saídas1029ON em05/12,1067ON em09/12,3702ON em10/12, de3048307ON para3042509ON, igual à DFP. Os movimentos necessários estão todos antes de30/12; não há movimento a desfazer30–31/12. Não se usa o informe consolidado de administradores.',
  'arithmetic':{'issued_opening':1854868949,'issued_increase':3959668,'issued_closing':1858828617,'treasury_opening_month':3048307,'treasury_moves':[-1029,-1067,-3702],'treasury_closing':3042509},
  'effective_events':[{'type':'issued_increase','effective_date':'2025-08-14','shares':3959668,'basis':'Nota anual declara aumentou, emissão e entrega realizada; não somente aprovação.'},{'type':'treasury_delivery','effective_date':'2025-12-10','last_relevant_movement':True,'shares':-3702}]},
 {'cnpj':'02932074000191','ticker':'HYPE3','pages':[3,12,96,99],
  'monthly_seq':'990554','monthly_pages':[1],
  'reason':'Nota25a fixa633420823ON emitidas em2024/2025; DMPL anual completo mantém9705886MIL em capital, sem emissão/cancelamento/desdobramento identificado, separando opções e movimentações de tesouraria. Nota25d traz rollforward723554+1282000−1538243=467311ON, sem cancelamento. O informe próprio(CNPJ02932074000191, qualificaçãoCompanhia–Tesouraria), página1, registra somente redução12500ON no dia02/12, de479811 para467311. Os derivativos com liquidação financeira3718000 não são ações em tesouraria; páginas2–7 são outras sociedades. A conciliação nota+DMPL+livro próprio resolve ambos componentes somente no intervalo30–31/12/2025. Não se infere de respostaAPI vazia nem apenas de dois saldos iguais.',
  'arithmetic':{'issued_opening':633420823,'issued_increase':0,'issued_closing':633420823,'treasury_opening_month':479811,'treasury_moves':[-12500],'treasury_closing':467311},
  'effective_events':[{'type':'treasury_delivery','effective_date':'2025-12-02','shares':-12500,'last_relevant_movement':True}],
  'qualification':'A conclusão de emitidas resulta da nota de classes, DMPL integral e rollforward sem cancelamento; não existe frase literal de invariância anual.'},
 {'cnpj':'02351877000152','ticker':'LWSA3','pages':[2,71,72],
  'monthly_seq':'989943','monthly_pages':[1,2,3,4],
  'reason':'Nota18a apresenta a movimentação completa562886478ON+3112728ON+2562144ON=568561350ON. O aviso30/06/2025(IPE920478) diz que3112728ON foram emitidas e o capital passou para565999206ON, comprovando execução já naquele documento, sem inventar data de emissão exata. A segunda emissão aparece no informe mensal próprio comoEMISSÃO DE NOVAS AÇÕES em16/12, seguida por entrega do plano em17/12;08/12 é aprovação, não a data efetiva usada. A nota anual fixa18129533ON em tesouraria. O informe individual identifica os mesmos papéisON daLWSA, abrangendoLWSA8192633+Yapay6752200+Síntese2440500+Vindi744200=18129533. Não são ações emitidas pelas controladas, nem posições de administradores. Última mudança é compra236900ON porVindi em18/12; todas demais transferências/entregas são anteriores. Cada componente e o agregado fecham com a DFP, permitindo invariância30–31/12.',
  'arithmetic':{'issued_opening':562886478,'issued_increases':[3112728,2562144],'issued_closing':568561350,'treasury_holders_closing':{'LWSA':8192633,'Yapay':6752200,'Sintese':2440500,'Vindi':744200},'treasury_closing':18129533},
  'effective_events':[{'type':'issued_increase','effective_date':None,'known_completed_by':'2025-06-30','shares':3112728,'approval_date':'2025-06-26','basis':'Aviso30/06 usa foram emitidas e capital passou; não se equipara aprovação à vigência.'},{'type':'issued_increase','effective_date':'2025-12-16','approval_date':'2025-12-08','shares':2562144,'basis':'Informe próprio declara emissão no dia16/12.'},{'type':'treasury_buyback_by_controlled_company','effective_date':'2025-12-18','shares':236900,'last_relevant_movement':True}],
  'extra_notice':'920478'},
]
proposals=[]
for case in cases:
 a=next(r for r in annual if r['cnpj']==case['cnpj']);cap=a['capital']
 m=next(r for r in monthly if case['monthly_seq'] in r['file'] and 'error' not in r)
 assert int(cap['issued'])==case['arithmetic']['issued_closing'] and int(cap['treasury'])==case['arithmetic']['treasury_closing']
 support=[{'kind':'selected_native_annual_capital_dmpl_rollforward','url':a['url'],'file':a['package'],'sha256':a['package_sha256'],
           'pdf_file':a['file'],'pdf_sha256':a['sha256'],'pdf_member':a['member'],'pages':case['pages'],'component':'issued_and_treasury',
           'scope':['2025-01-01','2025-12-31']},
          {'kind':'individual_issuer_shares_monthly_rollforward','url':m['url'],'file':m['file'],'sha256':m['sha256'],
           'pages':case['monthly_pages'],'component':'treasury','scope':['2025-12-01','2025-12-31'],'ipe':m['ipe']}]
 if case.get('extra_notice'):
  n=next(r for r in notices if case['extra_notice'] in r['file'] and 'error' not in r)
  support.append({'kind':'completed_issued_increase_notice','url':n['url'],'file':n['file'],'sha256':n['sha256'],'pages':[1,2],
       'completed_by':'2025-06-30','approval_date':'2025-06-26','effective_date':None,'ipe':n['ipe']})
 proposal={k:cap[k] for k in ['cnpj','cvm','document_id','reference','version','class_id']}
 proposal.update(ticker=case['ticker'],from_date='2025-12-30',to_date='2025-12-31',status='verified',
       evidence_kind='capital_invariance',quantities=['issued','treasury'],source=a['url'],source_sha256=a['package_sha256'],
       location=f"DFP{cap['document_id']}v{cap['version']},páginas físicas{case['pages']}; IPE{case['monthly_seq']}páginas{case['monthly_pages']}",
       reason=case['reason'],supporting_sources=support,expected_position={'issued':cap['issued'],'treasury':cap['treasury'],'position_date':'2025-12-31'},
       reconciliation_arithmetic=case['arithmetic'],events=case['effective_events'],classification='sufficient_primary_documents',financial_components_not_modified=True)
 if case.get('qualification'):proposal['documentary_judgment']=case['qualification']
 for s in support:
  assert hashlib.sha256((ROOT/s['file']).read_bytes()).hexdigest()==s['sha256']
 proposals.append(proposal)
additional=OUT/'proposals_batch3_extra_events.json'
if additional.exists():proposals.extend(json.loads(additional.read_text(encoding='utf-8')))
additional=OUT/'proposals_semantic2_extra_events.json'
if additional.exists():proposals.extend(json.loads(additional.read_text(encoding='utf-8')))
additional=OUT/'proposals_annual_scope_extra_events.json'
if additional.exists():proposals.extend(json.loads(additional.read_text(encoding='utf-8')))
(OUT/'proposals_extra_events.json').write_text(json.dumps(proposals,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'proposals':len(proposals),'cnpjs':[r['cnpj'] for r in proposals]},ensure_ascii=True))
