"""Abertura de pagamentos societários/carteiras/juros, exatamente reconciliada."""
from pathlib import Path
import json,hashlib,sys,zipfile
import pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.collection import read_csv_member
from fcf.selection import match_document
from fcf.accounting import analyze_cashflow
from fcf.cash_components import component_breakdown
from fcf.reviews import review_matches,validate_account_review
OUT=ROOT/'docs/evidencias/etapa9/coverage';CNPJ='02255187000108'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def save(p,o):p.write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
run=read(ROOT/'data/runs/20261115T012614_c081c348/results.json');c=next(c for c in run['companies'] if c['cnpj']==CNPJ);d=c['document']
s=next(s for s in read(OUT/'source_manifest.json') if s['cnpj']==CNPJ)
a=next(a for a in c['flow']['accounts'] if a['code']=='6.02.01')
assert sha(ROOT/s['file'])==s['sha256'] and sha(ROOT/s['package_file'])==s['package_sha256']
binding={'cnpj':CNPJ,'cvm':c['cvm'],'document_id':d['ID_DOC'],'reference':d['DT_REFER'],'version':d['VERSAO'],
 'statement':c['statement'],'period_start':c['flow']['period']['start'],'period_end':c['flow']['period']['end']}
review={k:binding[k] for k in ['cnpj','document_id','reference','version','statement']}
components=[]
for identifier,label,amount,nature,decision,location,reason in [
 ('conexao_serra_portfolio','Conexão Serra — pagamento por carteira de clientes',-133,'intangible','include','PDF127, nota19, linha Conexão Serra*; nota13PDF107–110','A nota19 marca explicitamente a aquisição de carteira; é contraprestação por ativo intangível operacional, não juros nem aquisição de ações. Usar o pagamento133MIL de2025, não o saldo patrimonial ou a contraprestação2024.'),
 ('3snet_operating_assets','3SNET — carteira de clientes e ativos relacionados',-10566,'other_long_lived_operating_asset','include','PDF50 e128 item3; PDF127 linha3SNET*','Os contratos são compra direta de carteira e ativos relacionados usados na prestação de telecomunicações, sem aquisição das quotas da entidade. A nota19 discrimina pagamento10.566MIL, separado do preço12.417MIL e do saldo1.851MIL. A natureza operacional é comum ao conjunto de ativos físicos e direitos/clientes, sem inventar alocação entre imobilizado/intangível.'),
 ('serranet_operating_rights','SerraNet — carteira e direitos de infraestrutura',-2219,'other_long_lived_operating_asset','include','PDF50 e128 item4; PDF127 linhaSerraNet*','O item4 identifica carteira e compartilhamento de rede/infraestrutura e declara expressamente que não há transferência de controle ou participação societária. O pagamento2.219MIL é compra de ativos/direitos operacionais, separado do preço4.260MIL e do saldo2.041MIL.'),
 ('corporate_principal','Principal das demais aquisições societárias',-131011,'financial_or_corporate','exclude','PDF123 e127 nota19, amortização principal demais linhas não marcadas*','A nota19 identifica passivos junto aos sócios/acionistas alienantes de participações societárias; a tabela distingue as três carteiras*. Principal total143.929MIL menos12.918MIL de carteiras/ativos resulta em131.011MIL de transações societárias. Não é compra direta de ativo operacional.'),
 ('acquisition_interest','Juros pagos nas obrigações por aquisição',-34569,'financial_or_corporate','exclude','PDF127 nota19, coluna Juros/TotalPago','Os34.569MIL são juros pagos, discriminados pela nota19, e não aquisição de ativo operacional. A provisão de juros12.660MIL não substitui o caixa pago. O princípio de separar juros de principal independe da palavra investimentos.')]:
    components.append({'id':identifier,'description':label,'raw_value':str(amount),'scale':a['scale'],'currency':a['currency'],
      'cash_effect':'cash_outflow','nature':nature,'decision':decision,'location':location,'reason':reason})
override={'decision':'components','policy':'operating_cash_assets_v1','source_outflow_sign':'negative',
 'description':a['description'],'raw_value':a['raw_value'],'scale':a['scale'],'currency':a['currency'],
 'binding':binding,'source_document':{'annual':True,'scope':'consolidated','cnpj':CNPJ,'cvm':c['cvm'],
   'period_start':binding['period_start'],'period_end':binding['period_end'],'scale':a['scale'],'currency':a['currency']},
 'source':s['url'],'source_file':s['file'],'source_sha256':s['sha256'],
 'location':'DFP155459v1, PDFfísico24DFC,50compraativos,107–110nota13intangíveis,123/127/128nota19obrigações',
 'reason':'A rubrica6.02.01 tem mistura econômica comprovada. A nota19 concilia os178.498MIL de caixa pago em143.929MIL principal e34.569MIL juros. As três linhas* são carteiras/ativos diretamente adquiridos (12.918MIL); os demais131.011MIL do principal são participações societárias. A nota13 classifica carteiras como intangível não circulante, com amortização e vida útil, e os itens3/4 detalham ativos operacionais de telecomunicações; SerraNetnão transfere controle/participação. A medida inclui os pagamentos de ativos operacionais, preserva os juros e negócios societários foraCAPEX e não transforma o agregado em exclusão integral. Os pagamentos antigos por carteira pertencem ao caixa2025, sem usar o saldo ou preço total da transação como despesa.',
 'components':components,'reviewed_at':'2026-11-15','valid_until':'2027-11-15',
 'revalidate_on':'Qualquer mudança de documento, versão, período, conta, descrição, valor, unidade/moeda ou composição; e validade.'}
review['accounts']={'6.02.01':override};pages=[24,50,107,108,109,110,123,127,128]
review['supporting_sources']=[{'kind':'selected_cvm_annual_component_reconciliation','file':s['package_file'],'sha256':s['package_sha256'],
 'url':s['url'],'pdf_file':s['file'],'pdf_sha256':s['sha256'],'pages':pages,'source_document':binding}]
source=next(s for s in run['sources'] if s['name']==d['archive'])
with zipfile.ZipFile(ROOT/source['snapshot']) as z:frame=match_document(read_csv_member(z,'dfp_cia_aberta_'+c['statement']+'_2025.csv'),d)
row=frame[frame.CD_CONTA.eq('6.02.01')&frame.ORDEM_EXERC.eq('ÚLTIMO')].iloc[0].to_dict()
assert review_matches(review,d,c['statement']) and validate_account_review(override,row,review)
breakdown=component_breakdown(override,row,review);after=analyze_cashflow(frame,review)
assert not after['issues'] and after['fcf'] is not None,after['issues']
assert breakdown['capex_contribution']==12918000 and after['capex']==352751000
assert after['fco']==c['flow']['fco']
save(OUT/'unifique_component_review.json',[review])
save(OUT/'unifique_component_verification.json',{'cnpj':CNPJ,'document':d,'source':s,'pages':pages,
 'before':{k:c['flow'][k] for k in ['fco','capex','fcf','issues']},'after':{k:after[k] for k in ['fco','capex','fcf','issues']},
 'breakdown':breakdown,'scope':'Somente replay local, sem nova execução nem registro ativo'})
doc=pdfium.PdfDocument(ROOT/s['file'])
for n in pages:
    page=doc[n-1];img=page.render(scale=1.5).to_pil();img.save(OUT/'screens'/f'{CNPJ}_components_p{n}.png');page.close()
doc.close()
print(json.dumps({'cnpj':CNPJ,'fco':after['fco'],'capex':after['capex'],'fcf':after['fcf'],'component_sum':breakdown['component_sum_brl_exact']},ensure_ascii=True))
