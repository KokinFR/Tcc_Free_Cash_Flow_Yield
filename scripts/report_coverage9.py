"""Dossiê e fila da pesquisa contábil adicional; sem registrar/reprocessar."""
from pathlib import Path
from collections import Counter
import json,csv,hashlib
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidencias/etapa9/coverage'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def save(p,o):p.write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf-8')
def table(head,rows):return '| '+' | '.join(head)+' |\n| '+' | '.join('---' for _ in head)+' |\n'+''.join('| '+' | '.join(str(x).replace('|','/').replace('\n',' ') for x in r)+' |\n' for r in rows)
matrix=read(ROOT/'data/runs/20261115T012614_c081c348/requirements_matrix.json')
sources={r['cnpj']:r for r in read(OUT/'source_manifest.json')};verified=read(OUT/'review_verification_v2.json')
if (OUT/'armac_fco_conflict_verification.json').exists():
    next(r for r in verified if r['cnpj']=='00242184000104')['after']=read(OUT/'armac_fco_conflict_verification.json')['after']
if (OUT/'unifique_component_verification.json').exists():
    unifique_verified=read(OUT/'unifique_component_verification.json')
    company=next(r for r in matrix['rows'] if r['cnpj']=='02255187000108')
    verified.append({**unifique_verified,'name':company['name']})
resolved={r['cnpj']:r for r in verified if r['after']['fcf'] is not None}
selected=[]
for r in matrix['rows']:
    if not r['eligibility']['eligible'] or r['requirements']['fcf']:continue
    accounts=[{'code':a['code'],'description':a['description'],'value':a['raw_value'],'scale':a['scale'],'reason':a['reason']} for a in r['accounts'] if a.get('blocks_fcf')]
    selected.append({'cnpj':r['cnpj'],'name':r['name'],'document_id':r['document']['ID_DOC'],'version':r['document']['VERSAO'],
      'reference':r['document']['DT_REFER'],'statement':r['statement'],'primary_cause':r['primary_cause'],
      'market_requirements_satisfied':sum(v for k,v in r['requirements'].items() if k!='fcf'),'requirements':r['requirements'],
      'blocking_accounts':accounts,'source_obtained':r['cnpj'] in sources,
      'documentary_review_resolves_fcf':r['cnpj'] in resolved,
      'action':'Revisão documental proposta, aguarda registro/processamento central' if r['cnpj'] in resolved else 'Conciliar FCO450.644MIL da DFP com450.645MIL das anuaiscompletas, mesma coluna anual2025' if r['cnpj']=='00242184000104' else 'Priorizar documento/notas e identificar natureza/desembolso dos itens bloqueantes, mantendo dados e causas originais'})
selected.sort(key=lambda r:(-r['market_requirements_satisfied'],len(r['blocking_accounts']),r['cnpj']))
save(OUT/'queue_prioritization.json',selected)
with (OUT/'queue_prioritization.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(selected[0]));writer.writeheader()
    for r in selected:writer.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v for k,v in r.items()})
partial=[
 {'cnpj':'02365069000144','name':'Padtec','status':'documentary_unit_conflict','document_id':'154916','version':'1','reference':'2025-12-31',
  'facts':{'structured_scale':'UNIDADE','structured_fco':'28858','structured_6.02.01':'-26416','annual_complete_scale':'MIL','annual_complete_fco':'28858','annual_complete_operating_acquisitions':'-26416'},
  'source_pages':[21,50],
  'reason':'A DFC completa do mesmo documento, físico50, identifica Aquisição de ativo imobilizado e intangível, 26.416, e FCO28.858 em milhares de reais. O CSV e o quadro padronizado dizem Unidade. A decisão de natureza é possível, mas não se deve liberarFCF2.442reais quando o corpo anual corresponderia a2.442.000reais. Nenhuma escala foi corrigida por magnitude.',
  'specific_missing_information':'Conciliação explícita do conflito de unidade entre o cabeçalho padronizado/CSV e a demonstração completa auditada, com revisão de unidade de toda a DFC vinculada ao documento; ou retificação do emissor. Não basta aplicar include à rubrica Investimentos.',
  'source':sources['02365069000144']},
 {'cnpj':'07882930000165','name':'Mitre','status':'documentary_cash_scope_unreconciled','document_id':'155123','version':'1','reference':'2025-12-31',
  'facts':{'6.02.11_cash_acquisition_investment_mil':-94,'note_cash_participation_purchase_mil':-44990,'note_cash_participation_sale_mil':69677,'note_net_cash_investments_sold_mil':-10},
  'source_pages':[24,109],
  'reason':'A nota esclarece compras e vendas de participações em SPEs, mas o agregado da nota (24.677MIL) não é uma abertura direta da linha−94MIL da DFC selecionada. Não escolher automaticamente exclusão por investimento nem usar a igualdade de natureza de outra operação como prova da linha.',
  'specific_missing_information':'Associação dos−94MIL de6.02.11 aos eventos/participações específicas, confirmando se caixa adquirido, contraprestação societária ou aquisição operacional; e conciliação do escopo da nota com a DFC consolidada.',
  'source':sources['07882930000165']},
 {'cnpj':'53113791000122','name':'TOTVS','status':'mixed_discontinued_cashflow_requires_components','document_id':'154722','version':'1','reference':'2025-12-31',
  'facts':{'6.02.09_acquisition_obligations_mil':-97068,'6.02.12_cvc_fund_mil':-60325,'6.02.17_RJ_Dimensa_mil':-578823,'note_discontinued_operating_cash_mil':115764,'note_discontinued_investing_cash_mil':-240844,'note_discontinued_financing_cash_mil':-38848},
  'source_pages':[25,26,57,74,75,76,81],
  'reason':'Obrigações por aquisições societárias e fundoCVC têm natureza separável. Porém o rótulo RJParticipações/Dimensa em6.02.17 não comprova que todo−578.823MIL seja só investimento societário: a nota5 apresenta fluxos operacionais/de investimento/financiamento das operações descontinuadas e reclassificações. Sem conciliar o agregado, não proponho a liberação doFCF pela exclusão das outras duas linhas.',
  'specific_missing_information':'Conciliação de6.02.17 com caixa/desconsolidação/reclassificações e abertura de eventual caixa operacional de aquisição de ativos, preservando o escopo doFCOanual selecionado. A palavra Participações no nome da sociedade não resolve o requisito.',
  'source':sources['53113791000122']}
]
save(OUT/'remaining_case_reviews.json',partial)
supplementary=read(OUT/'supplementary/manifest.json')
azte_source=next(s for s in supplementary if s['cnpj']=='52017473000103' and s.get('status')=='valid_pdf_obtained')
save(OUT/'azte_mixed_scope_dossier.json',{
 'cnpj':'52017473000103','document_id':'155963','reference':'2025-12-31','version':'1','statement':'DFC_MI_con',
 'status':'unresolved_mixed_cash_and_non_cash_scope','source':azte_source,'physical_pages':[22,44,45,46,47,51],
 'facts':{'investing_cash_aggregate_mil':-65768,'ppe_additions_mil':67496,'intangible_additions_mil':251,
  'balance_additions_sum_mil':67747,'cash_balance_additions_gap_mil':1979,'capital_increase_mil_reported_in_cff':103302,
  'capital_increase_cash_mil_note20':18376,'capital_increase_credit_conversion_mil_note20':84926,'drake_debt_converted_to_capital_mil':22417},
 'specific_information_missing':'Abrir os65.768MIL de aquisições de investimentos/PPE/intangível em caixa por natureza. Não usar adiçõespatrimoniais67.747MIL como desembolso. Conciliar também a apresentação não-caixa: a DFC lista103.302MIL de capital e a nota20 discrimina só18.376MIL dinheiro+84.926MIL créditos; dívidaPhoenix/Drake22.417MIL foi convertida emcapital, não paga. A versãoIPE2consultada não foi obtida comoPDFválido; tentativas/hash preservados no manifesto.',
 'source_limitation':'IPE1024867v2 devolveuHTML nas duasrotas. O arquivoantigoetapa8annual_pdf atribuído à versão2 falhou emPDFium. A novaIPE1024146v1 foi carregada/renderizada, com58páginas. Nenhuma versão ou fluxo foi substituído silenciosamente.'})
s=sources['02255187000108']
unifique={'cnpj':'02255187000108','document_id':'155459','reference':'2025-12-31','version':'1','statement':'DFC_MI_con','account':'6.02.01',
 'raw_value':'-178498.0000000000','scale':'MIL','currency':'REAL','description':'Aquisição de investimentos, líquido caixa advindo de aquisição',
 'status':'documentary_component_opening_for_policy_review','source':s,'physical_pages':[24,50,125,127,128],
 'signed_components_source_scale':[
   {'label':'Conexão Serra — aquisição de carteira (* na nota19)','value':'-133','economic_nature':'operating_asset_acquisition','proposed_decision':'include'},
   {'label':'3SNET — aquisição de ativos e carteira (* na nota19, itens3)','value':'-10566','economic_nature':'operating_asset_acquisition','proposed_decision':'include'},
   {'label':'SerraNet — carteira e infraestrutura, sem transferência de controle/participação (item4)','value':'-2219','economic_nature':'operating_asset_acquisition','proposed_decision':'include'},
   {'label':'Demais amortizações de principal em aquisições societárias','value':'-131011','economic_nature':'corporate_acquisition','proposed_decision':'exclude'},
   {'label':'Juros pagos discriminados na nota19','value':'-34569','economic_nature':'finance_interest','proposed_decision':'exclude'}],
 'reconciliation':{'principal_mil':143929,'interest_mil':34569,'all_cash_paid_mil':178498,'direct_asset_portfolio_mil':12918,'corporate_principal_mil':131011,'sum_signed_components_mil':-178498},
 'numerical_reference_not_official_run':{'fco_brl':553791000,'capex_existing_identified_brl':339833000,'capex_if_portfolios_included_brl':352751000,'fcf_if_portfolios_included_brl':201040000},
 'judgment':'A abertura é física e reconciliada. As três linhas marcadas* na nota19 referem-se a aquisições de carteiras, sendo o item4 explicitamente sem participação societária ou transferência de controle. Os itens3/4 descrevem compra direta de ativos/clientes; tratar esses desembolsos como ativos operacionais intangíveis sob a metodologiaCAPEX deve ser explícito. O restante do principal se refere a transações societárias; juros não são aquisição operacional. Não usar o preço total de12.417/4.260MIL ou o saldoa pagar em31/12 como desembolso atual.',
 'no_data_raw_modified':True,'not_registered_or_processed':True}
assert sum(int(r['value']) for r in unifique['signed_components_source_scale'])==-178498
save(OUT/'unifique_component_dossier.json',unifique)
text='# Pesquisa contábil adicional — etapa 9\n\n'
text+='Baseline: `20261115T012614_c081c348`. Foram percorridas as 178 elegíveis sem FCF (176 com causa principal contábil e duas com documento/demonstração). A ordenação considera requisitos efetivamente comprovados e número de rubricas bloqueantes, sem meta de yields. [Fila completa](queue_prioritization.csv).\n\n'
text+='Foram coletadas 16 DFPs nativas selecionadas, com pacote, PDF, URL, data, SHA-256 e páginas preservados; não se substituiu silenciosamente documento ou versão. [Manifesto](source_manifest.json), [tentativas](source_collection.json). A revisão inicial resolveu15rubricas em12companhias, mas a conferênciaposterior identificouconflitoestatútario deFCO naArmac, que passa aficarpendente; a aberturaUnifiqueacrescentououtroFCF. [PropostasV3](documented_account_reviews_v3.json), [replayinicialV2preservado](review_verification_v2.json), [bloqueioArmac](armac_fco_conflict_verification.json), [componentesUnifique](unifique_component_review.json). O replay confere vínculo/aritmética da decisão e não certifica a natureza de todas as rubricas de todas as empresas. V1/V2forampreservadas.\n\n'
text+=table(['CNPJ','Companhia','Documento / versão','FCO BRL bruto','CAPEX BRL após revisão','FCF BRL após revisão'],[(r['cnpj'],r['name'],r['document']['ID_DOC']+' v'+r['document']['VERSAO'],r['after']['fco'],r['after']['capex'],r['after']['fcf'] if r['after']['fcf'] is not None else 'Pendente — conflito documental') for r in verified])
text+='\nOs valores acima são replays documentais locais, não execuções oficiais novas. Os cenários e a entrada no ranking são responsabilidade do processamento central; os requisitos de mercado não foram alterados por uma revisão contábil. Armac já inclui aquisição de frota e venda de ativos no FCO declarado; o mesmo desembolso não foi novamente deduzido em CAPEX. CEEE-D usa o caixa de infraestrutura, separado de adições sem caixa. Pague Menos tem recibo de dividendos da e-Pharma sob descrição genérica Investimentos; a exclusão decorre da nota9.3, não do sinal. A notaCVM/DFC é usada, não o CAPEX gerencial do release.\n\n'
text+='## Aberturas adicionais e limites\n\n[Unifique — componentes reconciliados](unifique_component_dossier.json): 178.498 MIL = 143.929 principal + 34.569 juros. O principal contém 12.918 MIL de carteiras/ativos diretamente adquiridos e 131.011 MIL de transações societárias. A decisão sobre os componentes operacionais é explícita e não equivale a excluir toda linha por Investimentos. [Propostaexecutável](unifique_component_review.json), [verificação](unifique_component_verification.json). [Padtec, Mitre e TOTVS](remaining_case_reviews.json) mantêm informações faltantes específicas. Padtec exige conciliar escala UNIDADE/MIL, mesmo tendo natureza de compra operacional comprovada; Mitre exige conciliar o fluxo−94 MIL; TOTVS exige abrir o agregado de operações descontinuadas sem inferência pela palavra Participações.\n\n'
text+='[Armac — contraprova anual](armac_fco_conflict_dossier.json): a DFP155869v1 declara450.644MIL e as duas versões anuaiscompletasIPE1023259v1/1023264v2declaram450.645MIL, mesmoescopo2025. A justificativaV2haviacopiadovalor450.645dorelease; V3corrigeesseerrotextualeregistraoconflitoreal. A guardagenéricapreservaFCO450.644eCAPEX7MIL,masbloqueiaFCFsemalterarvalorbruto. [Revisão](armac_fco_conflict_review.json), [fontes e tentativas](supplementary/manifest.json).\n\n'
text+='[Rumo — abertura descritiva da linha](rumo_guard_review.json): a anualcompletaCVMfísico29 identifica o desembolsoexato6.096.341MILsomentecomoPPE/intangível e separa15.000MILdeaportes societários. A revisão vinculada àDFP155068v1restauraosmesmoscomponentesporprova,nãoporlistadenomes. [Verificação](rumo_guard_verification.json). [AZTE — mistura e não-caixa](azte_mixed_scope_dossier.json): adiçõespatrimoniais67.747MILnãosãoos65.768MILdecaixaeconversõesdecréditosemcapitalexigemconciliação. A IPEv2 nãofoiobtida comoPDFválido, sem substituirsilenciosamentepelav1.\n\n'
text+='## Capital e vigência dos novos FCFs\n\nA [ponte Romi](bridge_proposals.json) utiliza o instrumento anual completo: composição, DFC/DMPL, capital e instrumentos diluidores, com julgamento de suficiência delimitado ao intervalo30–31/12. [Verificação isolada de mercado](bridge_verification.json). Não se usa a igualdade isolada de saldos monetários, o informe de administradores ou consulta vazia. [Dohler e Mundial continuam com lacunas específicas](bridge_remaining.json); [informes de dezembro e versões](monthly/manifest.json). A retificação da Mundial é da diretoria, não cancelamento de ações emitidas. O conjunto [VLMO2025](vlmo/source.json) foi conferido e suas [linhas](vlmo/target_rows.json) preservadas; Tipo_Empresa=Companhia pode vir acompanhado de cargo pessoal, e cargo em branco não foi automaticamente convertido em ação própria.\n\n'
text+='As novas revisões foram apenas propostas; nenhum arquivo ativo de configuração, capital, identidade, preço ou evento foi modificado por esta pesquisa. As páginas renderizadas para inspeção estão em [screens](screens/), com [manifesto](rendered_pages_v2.json).\n'
(OUT/'RESEARCH.md').write_text(text,encoding='utf-8')
print(json.dumps({'queue_without_fcf':len(selected),'sources':len(sources),'proposed_fcf':len(verified),'partial_reviews':len(partial),'component_dossiers':1},ensure_ascii=True))
