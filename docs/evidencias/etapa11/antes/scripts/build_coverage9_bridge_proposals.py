"""Julgamento documental delimitado; não registra mercado nem cria execução."""
from pathlib import Path
import json,hashlib,sys
import pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.market_batch import build_evidence
from fcf.market import validate_market
OUT=ROOT/'docs/evidencias/etapa9/coverage'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def save(p,o):p.write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
run=read(ROOT/'data/runs/20261115T012614_c081c348/results.json')
companies={c['cnpj']:c for c in run['companies']};sources={r['cnpj']:r for r in read(OUT/'source_manifest.json')}
cnpj='56720428000163';c=companies[cnpj];d=c['document'];s=sources[cnpj];cls=c['market']['classes'][0]
pages=[2,23,24,25,92,93]
support={'kind':'selected_annual_complete_dmpl_dfc_capital_and_instruments','url':s['url'],'file':s['package_file'],
 'sha256':s['package_sha256'],'pdf_file':s['file'],'pdf_sha256':s['sha256'],'pages':pages,
 'source_document':{'cnpj':cnpj,'cvm':c['cvm'],'document_id':d['ID_DOC'],'type':'DFP','reference':d['DT_REFER'],'version':d['VERSAO']},
 'scope':['2025-01-01','2025-12-31']}
event={'cnpj':cnpj,'cvm':c['cvm'],'document_id':d['ID_DOC'],'reference':d['DT_REFER'],'version':d['VERSAO'],
 'class_id':'ON','ticker':'ROMI3','from_date':cls['price_date'],'to_date':cls['position_date'],'status':'verified',
 'evidence_kind':'capital_invariance','quantities':['issued','treasury'],'source':s['url'],'source_sha256':s['package_sha256'],
 'location':'DFP154585v2; PDF físico2 composição,23–25 DFC/DMPL completas,92–93 notas19 e lucro por ação',
 'reason':'O instrumento anual completo de 2025 reconcilia a composição exata de 93.170.747 ON e nenhuma PN, a DMPL com transações de capital discriminadas exclusivamente em JCP e dividendos de controlada, e a DFC de financiamento com todas as entradas/saídas de empréstimos e proventos. A nota19 identifica a última bonificação em26/03/2024 e sua emissão4.436.702ON, sem transportar esse evento antigo para o intervalo2025. A nota de EPS declara inexistência de contratos ou instrumentos com potencial diluidor. A composição informa tesourariaON0, sem programa/fluxo/plano acionário ou movimento residual em ações próprias no instrumento anual completo. O intervalo30–31/12/2025 é subconjunto da cobertura conciliada do instrumento; não é inferência só por igualdade de saldos ou por ausência de eventos em API.',
 'supporting_sources':[support],
 'expected_position':{'issued':str(cls['issued']),'treasury':str(cls['treasury']),'position_date':cls['position_date']},
 'classification':'sufficient_complete_annual_scope_judgment',
 'documentary_judgment':'Julgamento específico de suficiência do documento anual completo com notas/DFC/DMPL e composição exata; não existe frase literal de inexistência de operação em30–31/12. O informe990248 é de administradores e não é usado como livro de tesouraria da emissora. O registro VLMO com cargo em branco também não recebe semântica automática de ações próprias.',
 'automatic_zero_or_missing_api_pass':False,
 'reconciliation_arithmetic':{'financing_mil_components':[-57029,292575,-120438,-28155,217818,-174014,-23746],
   'financing_mil_total':107011,'issued_on_units':93170747,'treasury_on_units':0,
   'dmpl_issuer_capital_transaction':'JCP67.089MIL; dividendo1.076MIL pertence à não controladora, não emissão de ações da Romi'},
 'financial_components_not_modified':True}
assert sum(event['reconciliation_arithmetic']['financing_mil_components'])==107011
bundle=read(ROOT/'data/runs/20261115T012614_c081c348/market_bundle.json');bundle['events'].append(event)
market=validate_market(c['capital_raw'],build_evidence(bundle,d,c['capital_raw']),d)
assert all(market['checks'].values()) and not market['issues'],market['issues']
assert market['market_cap']==c['market']['partial_value']
save(OUT/'bridge_proposals.json',{'events':[event]})
save(OUT/'bridge_verification.json',{'baseline_run':run['id'],'cnpj':cnpj,'checks_after_local_reconciliation':market['checks'],
 'market_cap_reference_only':market['market_cap'],'original_price_and_position_preserved':True,
 'no_new_official_execution_created':True,'proposal_file':'docs/evidencias/etapa9/coverage/bridge_proposals.json'})
for n in pages:
    pdf=pdfium.PdfDocument(ROOT/s['file']);page=pdf[n-1];image=page.render(scale=1.5).to_pil();p=OUT/'screens'/f'{cnpj}_bridge_p{n}.png';image.save(p);page.close();pdf.close()
remaining=[]
for company,reason in [
 ('84683408000103','A nota19/DMPL comprova emitidasON54.467.820/PN21.177.465. Há recompra efetiva no ano (DFC814MIL) e tesourariaPN443.193. O único informe dezembro990191 é de controladores/conselheiros/diretores/fiscais; negociações do fiscal não são próprias. Falta livro/data efetiva dos movimentosPN que permita transportar a posição31/12 para o pregão30/12; não usar aprovação do programa como compra nem DMPL monetária como calendário.'),
 ('88610191000154','EmitidasON9.921.040, tesouraria3.064 e EPS líquido9.917.976 reconciliam em31/12. A DFC/DMPL anual não fornece data específica de movimentação própria. Os informes992039v1/1033419v2 são da diretoria/conselho; a retificação se refere à posição pessoal e troca de escriturador, não à quantidade emitida/tesouraria. Falta comprovação própria das operações/invariância no intervalo30–31/12; não usar o saldo monetário constante−36MIL isoladamente.')]:
    co=companies[company];remaining.append({'cnpj':company,'name':co['name'],'document':co['document'],
     'classes':[{'class_id':cl['class_id'],'issued':cl['issued'],'treasury':cl['treasury'],'position_date':cl['position_date'],'price_date':cl['price_date']} for cl in co['market']['classes']],
     'status':'partial_documentary_evidence','missing_information':reason,'sources':sources[company]})
save(OUT/'bridge_remaining.json',remaining)
print(json.dumps({'bridge_proposals':1,'locally_complete_market':sum(all(market['checks'].values()) for _ in [0]),'companies_retained_pending':len(remaining)}))
