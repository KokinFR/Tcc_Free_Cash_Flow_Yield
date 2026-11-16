"""Propostas documentais isoladas: só grava evidências, nunca configurações ativas."""
from pathlib import Path
from datetime import date,timedelta
import hashlib,json

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/evidencias/etapa9/accounting'
BASE=ROOT/'data/runs/20261115T012614_c081c348/results.json'

def load(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def save(name,value):(OUT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
companies={c['cnpj']:c for c in load(BASE)['companies']}
sources={r['cnpj']:r for r in load(OUT/'new_sources.json') if r.get('pdf_members')}

def primary(cnpj,pages):
    r=sources[cnpj];p=r['pdf_members'][0]
    return {'file':p['file'],'sha256':p['sha256'],'url':r['url'],'pages':pages,
            'package_path':r['file'],'package_sha256':r['sha256']}

def proposal(cnpj):
    c=companies[cnpj];d=c['document']
    return {'cnpj':cnpj,'cvm':c['cvm'],'document_id':d['ID_DOC'],'reference':d['DT_REFER'],
            'version':d['VERSAO'],'statement':c['statement'],'accounts':{}}

def account(cnpj,code,decision,reason,source,location):
    c=companies[cnpj];a=next(a for a in c['flow']['accounts'] if a['code']==code)
    return {'decision':decision,'description':a['description'],'raw_value':a['raw_value'],
            'scale':a['scale'],'currency':a['currency'],'reason':reason,'source':source['url'],
            'location':location,'source_file':source['file'],'source_sha256':source['sha256'],
            'supporting_sources':[source],'reviewed_at':date.today().isoformat(),
            'valid_until':(date.today()+timedelta(days=365)).isoformat(),
            'revalidate_on':'qualquer alteração de companhia, documento, versão, exercício, escopo, descrição, valor, moeda ou unidade'}

def main():
    rows=[]
    smto='51466860000156';c=companies[smto]
    source={'file':'docs/evidencias/etapa7/research/saomartinho_financial_4t26.pdf',
            'sha256':digest(ROOT/'docs/evidencias/etapa7/research/saomartinho_financial_4t26.pdf'),
            'url':'https://ri.saomartinho.com.br/Download.aspx?Arquivo=paPTq6vp7Lk6GQe4qrmPbA==',
            'pages':[9,13,16,17,28,30,39,40,42,44]}
    review=proposal(smto)
    review['accounts']['6.02.03']=account(smto,'6.02.03','include',
        'A DFC anual consolidada declara separadamente o desembolso de plantio e tratos de 1.411.892 MIL. A nota 7 explica que os tratos aumentam produtividade e vida útil da lavoura imobilizada; não são compra de títulos ou apropriação de valor justo. Usa-se o caixa declarado, não adições patrimoniais. A aquisição Nova Egito é outra linha de caixa (6.02.09), mantida separada. Não se presume que rollforward patrimonial e pagamentos coincidam.',
        source,'PDF RI físico 13, DFC consolidada; 28, nota 7; 30 e 40, rollforwards que identificam Nova Egito separadamente')
    opening=account(smto,'6.02.09','components',
        'O caixa declarado em 6.02.09, 175.966 MIL, concilia exatamente com 67.864 de cana em pé (ativo biológico circulante), 94.655 de lavoura/planta portadora (imobilizado) e 13.447 de direitos contratuais (intangível). A política inclui apenas os dois componentes de longo prazo, sem classificar a compra corrente como CAPEX. A nota 1 trata aquisição de ativos, não compra genérica de participações. Os 155.061 MIL de novos direitos de uso e passivo IFRS16 estão fora dessa soma e não entram como caixa.',
        source,'PDF RI físicos 9, 13, 16–17, 28, 30, 40, 42, 44')
    binding={k:review[k] for k in ['cnpj','cvm','document_id','reference','version','statement']}
    binding.update(period_start=c['flow']['period']['start'],period_end=c['flow']['period']['end'])
    opening.update(policy='operating_cash_assets_v1',source_outflow_sign='negative',binding=binding,
                   source_document={'annual':True,'scope':'consolidated','cnpj':smto,'cvm':c['cvm'],
                                    'period_start':binding['period_start'],'period_end':binding['period_end'],
                                    'scale':'MIL','currency':'REAL'},components=[
                       {'id':'nova_egito_cane_crop','description':'Cana em pé adquirida da Nova Egito, produto agrícola para colheita',
                        'raw_value':'-67864','scale':'MIL','currency':'REAL','decision':'exclude',
                        'nature':'inventory_or_consumable_biological_asset','cash_effect':'cash_outflow',
                        'reason':'Ativo biológico circulante, distinto da planta portadora; fora do CAPEX operacional de longo prazo. O desembolso continua explícito na memória.',
                        'location':'PDF RI físicos 9 (balanço circulante), 28 (nota 7: produto agrícola/cana em pé) e 30 (nota 7: 67.864 Nova Egito)'},
                       {'id':'nova_egito_bearer_plants','description':'Lavoura de cana-de-açúcar / plantas portadoras adquiridas da Nova Egito',
                        'raw_value':'-94655','scale':'MIL','currency':'REAL','decision':'include','nature':'property_plant_equipment',
                        'cash_effect':'cash_outflow','reason':'Parcela da contraprestação atribuída à lavoura imobilizada; valor expresso da nota 11, sem rateio ou resíduo.',
                        'location':'PDF RI físico 40, nota 11, coluna lavoura e nota (i) de 94.655 Nova Egito; total de caixa no físico 13'},
                       {'id':'nova_egito_contract_rights','description':'Direitos sobre contratos de parceria agrícola e fornecimento de cana',
                        'raw_value':'-13447','scale':'MIL','currency':'REAL','decision':'include','nature':'intangible',
                        'cash_effect':'cash_outflow','reason':'Direitos contratuais de vida útil definida; valor expresso da aquisição Nova Egito, somando ao preço de caixa sem adicionar o direito de uso não caixa.',
                        'location':'PDF RI físico 42, nota 12 (ii), valor 13.447 Nova Egito; total de caixa no físico 13'}])
    review['accounts']['6.02.09']=opening
    rows.append(review)
    # Um rótulo do CSV pode mencionar arrendamento embora a própria nota abra software.
    spt='62002886000160';source=primary(spt,[8,9,24,36,39]);review=proposal(spt)
    review['accounts']['6.02.02']=account(spt,'6.02.02','include',
        'Apesar do rótulo estruturado Intangível imóvel arrendado, a DFC anual apresenta 15 MIL de aquisição/baixa de intangível e a nota 10 identifica adição de software de 15 MIL, sem baixa de software. As adições do arrendamento são 51 MIL e estão em linha patrimonial distinta; o pagamento do passivo está em financiamento. Inclui-se somente o software comprovado, uma vez.',
        source,'PDF físico 24, DFC; 36, nota 10: software adição 15 e baixas zero; 39, nota 14: arrendamento separado')
    rows.append(review)
    rni='67010660000124';source=primary(rni,[25,61,62,63]);review=proposal(rni)
    review['accounts']['6.02.03']=account(rni,'6.02.03','exclude',
        'A redução de investimentos de 4.248 MIL corresponde à redução/distribuição de lucros da controlada em conjunto Sistema Fácil, Incorporadora Imobiliária Goiânia I SPE, na movimentação dos investimentos do consolidado. É fluxo societário recebido, não aquisição de ativo operacional. A rubrica mista de imobilizado e arrendamento financeiro permanece pendente de abertura própria.',
        source,'PDF físico 25, DFC consolidada; 63, nota 8: controladas em conjunto/coligadas, redução/distribuição de lucros 4.248')
    rows.append(review)
    ban='28127603000178';source=primary(ban,[23,125,138,139,140,174]);review=proposal(ban)
    for code in ['6.02.01','6.02.02','6.02.03','6.02.04','6.02.14']:
        review['accounts'][code]=account(ban,code,'exclude',
            'A DFC consolidada anual em IFRS explicita que estes são aquisições, alienações ou resgates de ativos financeiros (instrumentos de dívida e patrimônio), mensurados por VJR, VJORA ou custo amortizado. Não são compras de bens operacionais; preservam-se sinal e valor da DFP. A descrição ambígua do quadro estruturado é esclarecida pela DFC completa do mesmo pacote.',
            source,'PDF físico 125, DFC IFRS consolidada 2025, linhas de ativos financeiros; físico 23, quadro estruturado correspondente')
    for code in ['6.02.11','6.02.12']:
        review['accounts'][code]=account(ban,code,'exclude',
            'A nota 15 separa o imobilizado de arrendamento dos bens próprios e o identifica como contratos de aluguel. A política 3(h.1), Arrendatário, reconhece direito de uso em contrapartida de passivo, enquanto 3(h.2), Arrendador, contabiliza a carteira em Ativos Financeiros ao Custo Amortizado/Empréstimos e Recebíveis, fora desta coluna de imobilizado. A rubrica não é aquisição mista de bens próprios e leasing nem originação da carteira do arrendador. Mantém-se fora da medida principal conforme política de direito de uso, por prova documental, e não pela ocorrência isolada da palavra.',
            source,'PDF físico 125, DFC; 138–139, nota 3(h.1), arrendatário/ROU; 140, nota 3(h.2), arrendador em ativos financeiros; 174, nota 15, coluna Imobilizado de Arrendamento e nota (*)')
    rows.append(review)
    save('documented_account_reviews_v2.json',rows)
    save('smto_component_reconciliation.json',{'company':smto,'binding':binding,'source':opening['source'],
        'source_file':opening['source_file'],'source_sha256':opening['source_sha256'],
        'cash_account_6.02.09_mil':'-175966','components_mil':['-67864','-94655','-13447'],
        'sum_mil':str(-67864-94655-13447),'long_lived_capex_mil':str(94655+13447),
        'non_cash_rights_of_use_not_added_mil':'155061',
        'cash_account_6.02.03_mil':'-1411892','existing_capex_mil':'1106204',
        'proposed_capex_mil':str(1106204+1411892+94655+13447),
        'proposed_fcf_mil':str(3224879-(1106204+1411892+94655+13447)),
        'notes':'FCF e CAPEX propostos; a aplicação ainda não foi reprocessada por este script. Não se mistura valor patrimonial ao caixa da DFC.'})
    print(json.dumps({'proposals':len(rows),'account_reviews':sum(len(r['accounts']) for r in rows),'file':str(OUT/'documented_account_reviews_v2.json')},ensure_ascii=True))

if __name__=='__main__':main()
