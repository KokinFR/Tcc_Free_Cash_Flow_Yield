"""Revisao documental proposta, sem alterar bundle/config ou calcular yields.

Contagens inteiras das notas prevalecem sobre arredondamentos somente mediante
justificativa especifica. Zero MIL isolado nao fundamenta um ponto exato.
"""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,zipfile,xml.etree.ElementTree as ET,re

ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent
B=OUT/'capital_notes'
manifest=json.loads((B/'manifest.json').read_text(encoding='utf-8'))
native={r['cnpj']:r for r in manifest['companies']}
ipe={r['cnpj']:r for r in json.loads((B/'ipe/manifest.json').read_text(encoding='utf-8')) if 'pages' in r}
monthly={}
for f in ['monthly_manifest.json','retry_manifest.json']:
    for r in json.loads((B/'monthly'/f).read_text(encoding='utf-8')):
        if 'pages' in r and 'Individual' in r['ipe']['Tipo']:monthly[r['cnpj']]=r
for r in json.loads((B/'monthly_scope/monthly_manifest.json').read_text(encoding='utf-8')):
    if 'pages' in r and 'Individual' in r['ipe']['Tipo']:monthly[r['cnpj']]=r
base=json.loads((ROOT/'docs/evidencias/etapa8/baseline.json').read_text(encoding='utf-8'))
run=json.loads((ROOT/'data/runs'/base['runs']['current']/'results.json').read_text(encoding='utf-8'))
companies={c['cnpj']:c for c in run['companies']}

def source(c,kind,pages):
    r=(native if kind=='native' else ipe if kind=='ipe' else monthly)[c]
    if kind=='native':
        assert hashlib.sha256((ROOT/r['package']).read_bytes()).hexdigest()==r['package_sha256']
        return {'kind':'selected_native_annual_notes_dfc_dmpl','url':r['source'],'file':r['package'],'sha256':r['package_sha256'],
            'pdf_member':r['pdf_member'],'pdf_sha256':r['pdf_sha256'],'pages':pages,'source_document':r['expected'],
            'text_file':r['text_file'],'scope':['2025-01-01','2025-12-31']}
    assert hashlib.sha256((ROOT/r['file']).read_bytes()).hexdigest()==r['sha256']
    row=r['ipe'];doc=re.search(r'numSequencia=(\d+)',row['Link_Download'])[1]
    return {'kind':'primary_complete_annual_notes' if kind=='ipe' else 'own_company_december_securities_report',
        'url':r.get('source') or r.get('url'),'file':r['file'],'sha256':r['sha256'],'pages':pages,
        'source_document':{'cnpj':c,'cvm':row['Codigo_CVM'].zfill(6),'document_id':doc,'type':'IPE','reference':row['Data_Referencia'],'version':row['Versao']},
        'text_file':r.get('text_file') or str(Path(r['file']).with_suffix('.txt')).replace('\\','/'),
        'scope':['2025-01-01','2025-12-31'] if kind=='ipe' else ['2025-12-01','2025-12-31']}

cases=[]
def add(c,issued,treasury,pages,proof,bridge=None,kind='native',own=None,arithmetic=None,caution=None):
    cases.append(dict(cnpj=c,issued=str(issued),treasury=str(treasury),pages=pages,proof=proof,
        bridge=bridge,kind=kind,own=own,arithmetic=arithmetic,caution=caution))

add('00194724000113',2804264574,0,[2,11,74],
    'Nota23.1 declara2.804.264.574ON, quantidade em unidades, e atribui integralmente as mesmas2.804.264.574acoes a Auren Participipacoes(100%). O quadro nativo zero e corroborado pela distribuicao integral a terceiro; nao se infere um fator1000.',
    caution='Subsidiaria integral: a quantidade nao comprova que AESO3 ainda fosse negociavel no corte. Aumento de capital2025de1.010.000MIL nao foi datado suficientemente nesta leitura; nenhuma ponte proposta.')
add('01957772000189',83596902573,0,[2,16,17,54,55],
    'Nota8.1 informa83.596.902.573ON e declara mesma quantidade em2024. Nota8.3 usa mesma quantidade de acoes em circulacao; DMPL completa nao apresenta transacao de capital, reserva ou tesouraria e a DFC financeira e integralmente832MIL de mutuo. O zero declarado do quadro e conciliado com o instrumento completo, nao convertido de null.',
    bridge='Nota8.1, DMPL e DFC completas reconciliam ausencia de movimentos de capital e acoes proprias em2025. Nao ha fluxo residual de recompra/entrega nem plano acionista no instrumento completo. O intervalo30-31Dec e subconjunto dessa cobertura; nao depende apenas da igualdade de saldos.',
    arithmetic={'capital_mil_opening':28385,'capital_mil_closing':28385,'all_capital_reserve_treasury_movements':0,'financing_only_mutuo_mil':832},
    caution='Companhia em liquidacao e possivel ausencia de cotacao; ponto documental nao equivale a elegibilidade/negociacao. Nota8.3 traz erro tipografico31/12/2035; nota8.1 e cabecalhos anuais identificam2025, sem alterar documento.')
add('03014553000191',44000000,623350,[2,10,12,92,93,94],
    'Nota22(a) declara44.000.000ON atuais. O NOVO informe proprio990621v1, CNPJ03.014.553/0001-91, identifica623.350ON em tesouraria no inicio/fim deDez2025, com declaracao expressa de ausencia de operacoes. Esta e a ancora ATUAL exata; a referencia historica de compras ate2019 na nota22(b) e apenas corroboracao, nao prova atualisolada. Nao se somam23.143.934acoes ja emitidas nem capitalautorizado ao total44milhoes.',
    bridge='A DMPL2025 completa apresenta capital842.979MIL invariavel, sem emissao/conversao/cancelamento de acoes; nota22 e DFC anuais reconciliam as mutacoes. O informe proprio990621 identifica623.350ON de tesouraria iniciais/finais emDez2025 e assinala sem operacoes no mes. Isso resolve diretamente30-31Dec e supera a lacuna historica2019-2024; nao se exige essa cadeia quando o inteiroatual e comprovado documentalmente.',
    own=[1],arithmetic={'issued':44000000,'treasury':623350,'net':43376650,'capital_mil':842979,'combined_reserve_mil':29553},
    caution='A primeira propostaV1 foi retida emV2 por falta de ancora exata atual, pois a nota apenas narrava compras ate2019. A V3 supera a pendencia com o proprio990621v1; todos os arquivos anteriores foram preservados.')
add('10338320000100',63084700,0,[2,8,10,61,63],
    'Nota13.1 declara63.084.700ON, ambas as datas2025/2024. Todos os titulares estao distribuidos no quadro100%; DMPL completa conserva a coluna de reservas/opcoes/tesouraria emzero e discrimina todas as transacoes de capital como dividendos. O zero do quadro nao e usado isoladamente.',
    bridge='Nota13.1, DMPL individual completa e DFC conciliadas demonstram capital invariavel e ausencia de compra/venda/entrega propria no exercicio. A coluna combinada inteira e zero em todas as linhas. Trata-se de julgamento da abrangencia anual completa, que inclui30-31Dec, sem exigir mensal universal.',
    arithmetic={'issued':63084700,'treasury':0,'capital_mil':33085,'combined_reserve_all_movements':0})
add('12108897000150',50602842,0,[2,18,19,20,90,91],
    'Nota22(a) declara50.602.842ON em2025 e2024. A DMPL consolidada2025 completa mostra zero em todas as transacoes com socios e em todas as linhas da coluna reservas/opcoes/tesouraria. A DFC financeira fecha em emprestimos, mutuos e arrendamentos sem fluxo proprio. Zero declarado no quadro e conciliado com essas divulgacoes completas.',
    bridge='Nao ha movimento de capital, acoes proprias, outorgas ou entregas no instrumento anual completo. DMPL demonstra transacoes com socios inteiramentezero e capital1.004.004MIL invariavel; nota22 e DFC reconciliam ausencia de movimento quantitativo. Julgamento documental suficiente para30-31Dec sem prova por mero saldozero.',
    arithmetic={'issued':50602842,'treasury':0,'capital_mil':1004004,'all_transactions_with_owners':0})
add('16922038000151',205017990,0,[2,23,24,36,87,88,89],
    'Relatorio de administracao p36 declara quantidade de acoes por titular:53.544.630+67.819.767+83.653.593=205.017.990 e tesouraria emtraco. Nota19(a) confirma205.017.990ON. O total exato integralmente atribuido aos titulares comprova0proprias; nao e zeroMIL isolado.',
    bridge='A DFC anual informa aumento de capital0; DMPL registra apenas703MIL de reconhecimento de plano na coluna combinada93.127+703=93.830MIL. A nota19 abre os programas, com exercicios anteriores ao ano e novas outorgas ainda em carencia; a tabela de titulares fecha sem tesouraria. O instrumento completo reconcilia ausencia de emissao, recompra ou entrega em2025 e cobre30-31Dec.',
    arithmetic={'holders':[53544630,67819767,83653593],'issued':205017990,'treasury':0,'combined_reserve_mil':[93127,703,93830]})
add('20247322000147',94930925,0,[2,23,24,58,60,87,88],
    'Nota18(a) reconcilia94.058.972ON iniciais+871.953novas=94.930.925ON, ultima emissao03Dec. A DMPL desagregada p58 separa custos de emissao(30.054MIL) e plano8.377MIL, que fecham a coluna combinada(-21.677MIL), sem componente residual de tesouraria. A DFC anual completa discrimina apenas capital/proventos entre socios; quadroCVM0proprias corroborado por essas aberturas, nao por arredondamento.',
    bridge='Rollforward completo das emitidas data a ultima emissao2025 em03Dec; reducao efetivada14Nov nao cancela acoes. Emissoes subsequentes06/18Jan e26Feb2026 estao separadas e nao contaminam corte anterior. DMPL desagregada e DFC reconciliam toda rubrica de capital/planos sem recompra ou entrega propria. Instrumento integral suficiente para30-31Dec.',
    own=[1],arithmetic={'issued_opening':94058972,'issuances':[355137,93134,30000,197767,93334,102581],'issued_closing':94930925,'treasury':0,'issue_costs_mil':-30054,'option_reserve_mil':8377,'combined_reserve_mil':-21677})
add('96418264021802',206917263,0,[2,24,43,91,93,94,95],
    'Nota25(a) declara206.917.263ON exatas em31Dec2025 e narra aumento ocorrido06Mar2025 por11.844.552ON, desde195.072.711. Proprio990811v1 identifica companhia/CNPJ96.418.264/0218-02 e declara0ON no inicio/fim deDez2025 e nenhuma operacao. O zeroe afirmacao do titular companhia, em unidades, nao arredondamento do quadroMIL.',
    bridge='A anual completa reconcilia195.072.711+11.844.552=206.917.263ON, e a nota25.1/EPS separa o periodo apos a emissao06Mar2025 ate31Dec, sem outra emissao. DFC/DMPL e planos abertos nao indicam nova transacaoquantitativa no intervalo. Proprio990811 identifica ausencia de operacoes duranteDez e0ON de companhia iniciais/finais. O conjunto comprova30-31Dec sem substituir data efetiva pela aprovacao.',
    own=[1],arithmetic={'issued_opening':195072711,'issued_march6':11844552,'issued_closing':206917263,'treasury':0})
add('40337136000106',96226962,19887,[2,22,23,96,97,98],
    'Nota19.1 declara96.226.962ON. Nota19.3 narra182.921recompradas-163.034entregues=19.887mantidas. O valor563MIL reconcilia exatamente a coluna da DMPL, que nao tem movimentos2025; nota19.7 declara nenhuma outorga ate aprovacao das demonstracoes. Inteiro confirmado pelo conjunto atual, nao MIL20multiplicado.',
    bridge='Nota19.1 explicita que a reducao de capital18Dec2025 absorveu prejuizos sem alterar acoes. Nota19.3 fornece o inteiro mantido, nota19.7 confirma nenhuma outorga, DMPL mantem-563MIL sem qualquer transacao e DFC completa nao traz fluxo de acoes proprias. O conjunto integral afasta compensacoes nao identificadas e cobre30-31Dec.',
    arithmetic={'issued':96226962,'bought':182921,'delivered':163034,'treasury':19887,'treasury_book_mil':-563})
add('45453214000151',123812773,1202200,[79],
    'Nota22(a) da anual completa informa123.812.773ON; a quantidade de tesouraria na nota aparece1.202sob contextoMIL. O informe proprio990992, CNPJ45.453.214/0001-51, declara1.202.200ON exatas, iniciais/finais e sem operacoesDez. A segunda pagina e da controlada d1000 e nao se soma ao tesouro de Profarma.',
    bridge='Nota22(a) identifica aumento de capital23Dec2025 por incorporacao de reservas SEM emissao de acoes. A DMPL e nota de capital inteiras nao registram outra variacao quantitativa2025. Proprio990992 declara sem operacoes emDez, com1.202.200ON antes/depois. Emitidas e tesouraria estao conciliadas para30-31Dec sem usar a aprovacao como data de vigencia de uma nova emissao.',
    kind='ipe',own=[1],arithmetic={'issued':123812773,'treasury':1202200,'capitalized_reserves_mil':140000,'new_shares_for_capitalization':0})
add('50926955000142',316502170,3869244,[111,112,116],
    'Nota20(a) declara316.502.170ON; a tabela20(b)(iii) fornece3.107.044+762.200=3.869.244tesouraria. O proprio990489 confirma mesmo inteiro e ausencia de operacoes emDez. As notas fornecem unidades na colunaQuantidade, separada de valoresMIL; nao se aplica1000a todas as celulas.',
    bridge='Nota20(a) reconcilia274.656.244+880.000+40.965.926=316.502.170ON e narra que a emissao privada foi homologada17Dec2025; capitalizacao adicional da reserva legal nao emitiu acoes. Nao se atribui data de credito ausente: a sufiencia para30-31Dec decorre da execucao/homologacao narrada e de toda a mutacao anual reconciliada, complementada pelo proprio990489 sem operacoesDez e mesmo tesouro. Revalidar se surgir aviso divergente sobre emissao efetiva posterior ao corte.',
    kind='ipe',own=[1],arithmetic={'issued_opening':274656244,'option_shares':880000,'private_issue':40965926,'issued_closing':316502170,'treasury_opening':3107044,'treasury_purchases':762200,'treasury_closing':3869244})
add('88610126000129',280335091,3000000,[27,63,111,113,114],
    'Nota5 da anual completa fornece270.016.343ON iniciais+10.318.748emitidas na oferta liquidada15Jul2025=280.335.091ON. Nota25.3 apresenta3.000sob contextoMIL; proprio998783v1, CNPJ88.610.126/0001-29, declara3.000.000ON exatas iniciais/finais e sem operacoes emDez. O quadroDFP277.335MIL coincide com o LIQUIDO(277.335.091), nao com total emitido; a nota25.2 confirma total280.335MIL. Nao transformar liquidas em emitidas nem descontar o tesouro duas vezes.',
    bridge='Nota5 identifica a liquidacao efetiva da oferta15Jul2025 e todo incremento10.318.748; nota25.4 explicita capitalizacao31Dec2025SEM novasacoes. A movimentacao anual completa reconcilia exatamente280.335.091ON e nao contem outra emissao/conversao. Proprio998783 declara sem operacoes emDez e3.000.000ON iniciais/finais. O conjunto resolve30-31Dec preservando data de liquidacao, aprovacao e capitalizacao sem mudanca quantitativa como fatos distintos.',
    kind='ipe',own=[1],arithmetic={'issued_opening':270016343,'ipo_settled_july15':10318748,'issued_closing':280335091,'treasury':3000000,'net':277335091,'year_end_capitalization_new_shares':0})
add('84683374000149',132450415,1372659,[2,82,83,84],
    'Nota26(a) distribui132.450.415acoes entre titulares e tesouraria; apesar do rotulo totalemcirculacao, o total INCLUI1.372.659proprias. Nota26(b) fecha o inteiro da tesouraria, e o proprio988725 confirma o mesmo saldo. Nao se confunde totalemitido com liquido131.077.756.',
    bridge='A anual reconcilia144.177.500-11.727.085canceladas=132.450.415ON e relata que o cancelamento foi realizado aposAGE14Jul; nao se infere execucao apenas de aprovacao. O proprio988725 identifica companhia/tesouraria,1.372.659ON antes/depois e sem operacoesDez. O rollforward integral anual nao contem outra emissao/conversao. Conjunto resolve30-31Dec.',
    own=[1],arithmetic={'issued_opening':144177500,'cancelled':11727085,'issued_closing':132450415,'treasury':1372659},
    caution='Na tabela comparativa2024 ha7.710.679tesouraria vsrollforward6.322.779; a posicao2025 esta corroborada pelo proprio deDez. Nao se usa comparativo2024 conflitante para reconstruir outrocenario.')
add('91983056000169',179720130,6388280,[2,98,99],
    'Nota32.1 declara179.720.130ON por algarismos e por extenso; nota32.2 declara6.388.280tesouraria por algarismos e por extenso. Proprio988754 confirma mesmo saldo, CNPJ91.983.056/0001-69, sem operacoesDez. O quadroMIL nao define a precisao final.',
    bridge='Nota32 e DMPL anuais completas nao registram emissao/cancelamento2025; o capital344.694MIL permanece integralmente conciliado, e as mutacoes de tesouraria estao abertas na nota32.2. Proprio988754 comprova explicitamente ausencia de operacoes duranteDez e mesmo6.388.280ON inicial/final. Conjunto cobre30-31Dec sem usar administradores.',
    own=[1],arithmetic={'issued':179720130,'treasury':6388280,'capital_mil':344694})
add('92754738000162',1006845095,24645839,[110,111],
    'Nota28.2 fornece o inteiro1.006.845.095ON aposcancelamento; a tabela anual de emitidas fecha o mesmo valor arredondadoMIL. Proprio989667 declara77.637.686-52.991.847canceladas=24.645.839tesouraria, com operacao efetiva dia08Dec. Nao se usa o quadroMIL24.646como inteiro.',
    bridge='Proprio989667 identifica expressamente o cancelamento de52.991.847ON em08Dec e fecha24.645.839ON; nao ha outra operacaoDez. O rollforward completo da anual, nota28.1.1 e DMPL, reconcilia todas as emitidas, sendo o ultimo movimento esse cancelamento, anterior30Dec. A nota28.2 exata converge ao total anual1.006.845.095. A discrepancia tipografica da nota de rodape08Agosto nao prevalece sobre o livro proprio datado08Dez e o texto principal08Dez.',
    own=[1],arithmetic={'treasury_opening_dec':77637686,'cancelled_dec8':52991847,'treasury_closing':24645839,'issued_closing':1006845095})
add('27093558000115',234178207,7502546,[21,98,99],
    'Relatorio de administracao da anualIPE1025282v2 p21 informa234.178.207ON exatas em31Dec2025. Proprio988772 declara7.502.546ON emtesouraria, inicial/final, semoperacoesDez. Nota22 arredonda7.503MIL enquanto quadroDFP7502MIL, portanto nenhum fator homogeneo a inferir; ambos inteiros independentes sao documentados.',
    bridge='Nota22.1, DMPL e capital social1.091.560MIL completos mantem emitidas sem emissao/cancelamento2025. Plano restrito usa obrigatoriamente tesouraria, nao emite novasacoes, e suas entregas/recompras estao abertas. Proprio988772 declara expressamente semoperacoesDez e7.502.546ON antes/depois. O conjunto anual+mensal proprio resolve30-31Dec, sem confundir movimentos de diretores no outroformulario.',
    kind='ipe',own=[1],arithmetic={'issued':234178207,'treasury':7502546,'capital_mil':1091560})
add('47960950000121',775945010,1343449,[58,59],
    'Nota25(a) distribui442.591.064controladores+332.010.497circulacao+1.343.449tesouraria=775.945.010, todasON. Nota25(c) e proprio989975 confirmam tesouraria. A anual mencionaMGLU3; o assetbaselinePNA e uma associacao de classe que requer correcao propria, sem promover um precoPN paraON.',
    bridge='O aviso985391v1 distingue aprovacao/divulgacao22Dec2025, baseCUM29Dec, negociacaoEX30Dec e credito05Jan2026. A anual reconhece775.945.010ON emitidas e1.343.449proprias em31Dec; o proprio989975 registra o movimento de bonificacao no dia30 e fecha o mesmo1.343.449, sem outro movimento30-31. A fonte chama a data30 de operacao de bonificacao; NAO se interpreta como credito, que o aviso fixa em05Jan. A compatibilidade e ECONOMICA entre preco bruto observado30Dec na baseEX e quantidades posbonificacao reconhecidas na anual31Dec, com direitos de proventos desde30Dec. Nao e declaracao de invariancia juridica ate2026, nem antecipacao do credito05Jan, nem vigencia inventada a partir da aprovacao22Dec. Fractions agrupadas/leiloadas nao sao cancelamentos das emitidas. O preco precisa permanecer nao ajustado/BRL; nao aplicar segundo fator1,05.',
    kind='ipe',own=[1],arithmetic={'issued_before':738995248,'bonus_shares':36949762,'issued_after':775945010,'treasury_opening_dec':1288114,'treasury_earnout_dec18':-9359,'treasury_bonus_record_dec30':64694,'treasury_closing_dec':1343449},
    caution='Revisao de identidade proposta somente30-31Dec2025: FCA bruto PN/PNA preservado, corrigido documentalmente paraON nesse intervalo e nessa DFP. Evento e compatibilidade economica de baseEX, nao capital_invariance para transporte ateultimo fechamentoNov2026. As quantidades exatas nao sao derivadas aplicando5% ao saldo de tesouraria.')

capital=[];events=[];company_records=[]
for case in cases:
    c=case['cnpj'];company=companies[c];doc=company['document'];main=source(c,case['kind'],case['pages']);sources=[main]
    if case['own']:sources.append(source(c,'monthly',case['own']))
    if c=='47960950000121':
        notices=json.loads((B/'mglu_bonus/manifest.json').read_text(encoding='utf-8'))
        notice=next(s for s in notices if '985391' in s['file'])
        assert hashlib.sha256((ROOT/notice['file']).read_bytes()).hexdigest()==notice['sha256']
        sources.append({'kind':'official_bonus_notice_cum_ex_credit_and_fraction_treatment','url':notice['source'],'file':notice['file'],'sha256':notice['sha256'],
            'pages':[1,2,3],'source_document':{'cnpj':c,'cvm':company['cvm'],'type':'IPE','document_id':'985391','version':'1','reference':'2025-12-22'},
            'scope':['2025-12-22','2026-02-04'],'text_file':notice['text_file']})
    nr=native[c]
    assert nr['xml_company']['CnpjEmpresa']==c
    with zipfile.ZipFile(ROOT/nr['package']) as z:
        xml=ET.fromstring(z.read(nr['xml_member']));node=xml.find('.//ComposicaoCapital')
    raw={f'QT_ACAO_{field}_{ending}':node.find(f'{section}/{tag}').text for section,ending in [('CaptalIntegralizado','CAP_INTEGR'),('Tesouraria','TESOURO')] for tag,field in [('Ordinarias','ORDIN'),('Preferenciais','PREF'),('QtdeTotalAcoes','TOTAL')]}
    sd=main['source_document']
    point={'cnpj':c,'cvm':company['cvm'],'document_id':doc['ID_DOC'],'reference':doc['DT_REFER'],'version':doc['VERSAO'],
        'class_id':'ON','kind':'ON','issued':case['issued'],'treasury':case['treasury'],'scale':'1','precision':'exact_override',
        'position_date':'2025-12-31','valid_from':'2025-12-31','valid_to':'2025-12-31','position_basis':'period_end',
        'capital_document_id':sd['document_id'],'capital_document_type':sd['type'],'capital_document_version':sd['version'],
        'source_reference':'2025-12-31','source':main['url'],'location':f"PDF fisico{case['pages']};nota anual e fontes complementares preservadas",
        'reconciliation_reason':case['proof'],'ingestion_mode':'documented_primary_annual_note',
        'unit_evidence':{'method':'primary_annual_exact_note_and_own_stock_scope_reconciliation','source_document':sd,
            'raw_values':raw,'physical_pages':case['pages'],'proof':case['proof'],'supporting_sources':sources,
            'quantity_unit':'unidades','package_sha256':nr['package_sha256'],'pdf_sha256':main.get('pdf_sha256') or main['sha256'],
            'role':'market_capital_position_only','numerator_changed':False}}
    if case['caution']:point['unit_evidence']['caution']=case['caution']
    assert int(point['issued'])>=int(point['treasury'])>=0
    capital.append(point)
    if case['bridge']:
        e={k:point[k] for k in ['cnpj','cvm','document_id','reference','version','class_id']}
        e.update(ticker=company['tickers'][0],from_date='2025-12-30',to_date='2025-12-31',status='verified',
            evidence_kind='capital_invariance',quantities=['issued','treasury'],source=main['url'],source_sha256=main['sha256'],
            location=point['location'],reason=case['bridge'],supporting_sources=sources,
            expected_position={'issued':point['issued'],'treasury':point['treasury'],'position_date':'2025-12-31'},
            documentary_judgment='Revisao especifica do instrumento anual completo conciliado'+(' com informe mensal proprio identificado.' if case['own'] else '; nao ha frase literal de inexistencia no intervalo nem mensal proprio utilizado.'),
            classification='sufficient_annual_scope_and_own_report' if case['own'] else 'sufficient_complete_annual_scope_judgment',
            reconciliation_arithmetic=case['arithmetic'],financial_components_not_modified=True,automatic_zero_or_missing_api_pass=False)
        if c=='47960950000121':
            e.update(evidence_kind='documented_price_quantity_basis',classification='documented_ex_price_and_post_bonus_annual_position',
                chronology={'approval':'2025-12-22','disclosure':'2025-12-22','record_cum':'2025-12-29','ex_trading':'2025-12-30','credit':'2026-01-05'},
                price_basis={'quote_date':'2025-12-30','adjusted':False,'currency':'BRL','price_base':'ex_bonus','quantity_base':'post_bonus_as_recognized_in_annual_2025_12_31'})
        events.append(e)
    flow=company['flow']
    company_records.append({'cnpj':c,'name':company['name'],'annual_document':doc,'capital':[point],
        'outstanding':str(int(point['issued'])-int(point['treasury'])),'point_status':'exact_documented_position_proposed',
        'event_status':'interval_reconciled_proposed' if case['bridge'] else 'bridge_not_proposed',
        'caution':case['caution'],'fco_brl_preserved':flow['fco'],'capex_brl_preserved':flow['capex'],'fcf_brl_preserved':flow['fcf'],
        'numerator_annual':flow.get('period'),'sources':sources})

diagnostics={
 '16670085000155':{'status':'additional_preferred_class_and_bonus_effectiveness_unresolved','issued_on':'1082620720','issued_pn':'41638625','treasury_on':'28136325','treasury_pn':'1082149',
   'pages':[2,148,149],'reason':'Nota22(a) declara1.082.620.720ON+41.638.625PN; PNnegociadasRENT4. Quadro nativo registra quantidadesinteiras sobEscala2 e as emitidas sao confirmadas na nota. Aprovacao29Dec nao prova a data efetiva de distribuicao/credito e tratamento cum/ex no preco30Dec; nenhuma capitalizacao ONisolada ou ponte e proposta.'},
 '07689002000189':{'status':'exact_quantities_found_special_class_unresolved','issued_total':'740465044','treasury':'17698905','special_ordinary_share':'1',
   'pages':[192],'reason':'Nota27 do PDF nativo tem texto codificado. Leitura visual preservada emembraer_192_full.png:740.465.044ON totais,incluindo1ordinaria de classeespecial(Uniao); tesouraria17.698.905. As classes comuns/especial precisam de tratamento separado, sem aplicar automaticamente precoEMBJ3 aacaoespecial. FonteIPE1016440tem28paginas e nao contem essa nota.'},
 '33041260065290':{'status':'both_quantities_still_rounded','pages':[95],'ipe_pages':[98],
   'reason':'Nota23.1 informa653.878MILON; emissao558.791.401eh exata mas o saldoanterior95.087MIL continuaarredondado, logo nao reconstrui inteiro. Nota23.2 informa15MILtesouraria. Datas06Agostono texto e06Outubronatabela divergem; nao escolher arbitrariamente.'},
 '33938119000169':{'status':'issued_exact_treasury_unit_unresolved','issued':'259637732','pages':[38],'ipe_pages':[78,80],
   'reason':'RelatorioDFPp38 fornece259.637.732ON e afirma nao houvealteracaoquadroacionario2025. IPE anualp78/PDFcabecalhoMIL so informa259.638MIL e0,0047%tesouraria; XMLtraz12206sobEscala2, nao provar12.206nem12.206.000a partirda magnitude. Falta inteirotesouraria com unidade/posicaoefetiva. Naoha informeDez noindiceconsultado, ausencia que nao prova inexistencia.'},
 '43776517000180':{'status':'special_preferred_class_requires_valuation_scope','issued_on':'703773868','treasury_on':'3554431','issued_special_pn':'1',
   'pages':[116,119,120],'reason':'Nota27(a) classifica1PNcomoacaoespecial doEstado;ON703.773.868 e tesouraria3.554.431exatas. CapitalizacaoONisolada nao representa automaticamente todasclasses. Precisa direitos economicos/valor daespecial e vigencia do aumento2025, sem descartar1acaopelamagnitude.'},
 '58119199000151':{'status':'native_identity_name_discrepancy_requires_documented_link','issued':'545825286','treasury':'732100','pages':[89,90],
   'reason':'NotasOdontoprev correspondem a545.825.286ON/732.100tesouraria, mas cabecalhoDFPgerado comoBradsaude e XMLrazaosocial diverge daPDFbody. CNPJCVMnativo corresponde ao selecionado; falta registrar a cadeia de nome temporal explicitamente naidentidade, sem dispensar controleporcomparacao frouxa.'},
 '59418806000147':{'status':'nontraded_ordinary_class_and_different_economic_rights','issued_on':'877251375','issued_pn':'65492864','treasury_on':'0','treasury_pn':'1730117',
   'pages':[80,81],'reason':'Nativeescala1fornece inteiros; nota16tem877.251MILON e65.493MILPN; soTFCO4nafila. PNtemdireito a10xdividendoON. Nao somarquantidadesprecificandoONaTFCO4 nem dividirpreco10como cotacaoobservada.'},
 '76627504000106':{'status':'additional_preferred_class_and_treasury_unresolved','issued_on':'36324303','issued_pn':'12627232','pages':[57,101,102,104],
   'reason':'Nota26(a) fornece36.324.303ON+12.627.232PN, masfilasotinep3. XMLtesouraria0MIL nao resolve:DMPLcomparativa inclui(-8.303MIL) emcolunaTesouraria,reclassificada em prejuizos naaberturareapresentada, semcontagem/declaracao explicita dezerofisico atual. Requer reconciliacao da natureza e classe; nao converter0MILautomaticamente. AnnualIPEv2retornouHTMLnasduasrotas,erroexternopreservado.'},
}
covered={c['cnpj'] for c in company_records}
for c,r in native.items():
    if c in covered:continue
    entry=diagnostics[c];entry.update(cnpj=c,name=r['name'],annual_document=companies[c]['document'],native_source=source(c,'native',entry['pages']),original_parser_issue=r['original_parser_issue'])
    if c in ipe:entry['additional_annual_source']=source(c,'ipe',entry.get('ipe_pages',[]))

# Mantem o historico de retencaoV2, com superacao exclusivamente por nova fonte.
retained=json.loads((OUT/'capital_notes_extra_v2.json').read_text(encoding='utf-8'))['retained_not_applicable']
retained['subsequent_resolution']={'status':'resolved_by_new_exact_current_own_report','source':source('03014553000191','monthly',[1]),
    'reason':'O proprio990621v1 confirma623.350ON atuais emDez2025 e ausencia de operacoes. As propostasV1 sem essa ancora continuam historicamente retidas; a nova propostaV3 possui nova fundamentacao.'}

assets=json.loads((ROOT/'data/runs'/base['runs']['current']/'market_bundle.json').read_text(encoding='utf-8'))['assets']
old_asset=next(a for a in assets if a['cnpj']=='47960950000121' and a['source_document_id']=='149020')
assert old_asset['kind']=='PN' and old_asset['class_id']=='PNA' and old_asset['identity_sha256']=='62877519e3543a568b64f8bd5ea8c956327ae9b21bb0cb0e7af901e94aa1f926'
mglu=next(r for r in company_records if r['cnpj']=='47960950000121');ms=mglu['sources'][0];md=mglu['annual_document']
identity_reviews=[{'review_id':'mglu-common-stock-primary-dec30-dec31-2025','cnpj':'47960950000121','cvm':'022470','ticker':'MGLU3','status':'verified',
    'document_id':md['ID_DOC'],'reference':md['DT_REFER'],'version':md['VERSAO'],
    'original_kind':'PN','original_class_id':'PNA','original_source_document_id':'149020','original_source_sha256':old_asset['identity_sha256'],
    'kind':'ON','class_id':'ON','scope_from':'2025-12-30','scope_to':'2025-12-31','effect_basis':'documented_kind_class','inferred_from_ticker':False,
    'source':ms['url'],'sha256':ms['sha256'],'location':'Annual IPE1014511v1, fisicas58-59; proprio989975v1fisica1; aviso985391v1fisicas1-3',
    'reason':'A nota25(a) da anual2025 declara todas as775.945.010acoes comoordinarias e nota25(c) identifica expressamenteMGLU3; o proprio da companhia CNPJ47.960.950/0001-21 declaraON no mesDez2025 e o aviso de bonus confirma apenas ordinarias. Conflito material do cadastroFCA(PN/PNA) e preservado comoorigem bruta, com correcao documental estritamente30-31Dec2025 e DFP155314v1. Nao se deduz especie pelo sufixo3 nem se extrapola a2026.',
    'supporting_sources':mglu['sources'],'raw_identity_preserved':old_asset}]
result={'generated_at':datetime.now(timezone.utc).isoformat(),'baseline_run':base['runs']['current'],
    'capital':capital,'events':events,'identity_class_reviews':identity_reviews,'companies':company_records,'diagnostics':list(diagnostics.values()),
    'retained_not_applicable':retained,
    'scope':{'capital_positions_proposed':len(capital),'event_reviews_proposed':len(events),'native_annuals_read':len(native),'additional_annual_pdfs':len(ipe),
        'no_production_or_bundle_mutation':True,'financial_numerators_unchanged':True,'target_yield_count':None}}
(OUT/'capital_notes_extra_v3.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
lines=['# Notas anuais adicionais de capital — etapa8','',f"Baseline: `{base['runs']['current']}`. Apenas propostas, sem aplicacao em bundle/config.",'',
    f"Foram lidas {len(native)} anuais nativas; {len(ipe)} PDFs anuais completos auxiliares foram obtidos. Propostas: {len(capital)} pontos e {len(events)} conciliacoes30–31/12/2025. Sem meta de yields.",'',
    '|CNPJ|Companhia|Emitidas ON|Tesouraria ON|Liquidas|Ponte|','|---|---|---:|---:|---:|---|']
for r in company_records:
    if not r['capital']:continue
    p=r['capital'][0];lines.append(f"|{r['cnpj']}|{r['name']}|{p['issued']}|{p['treasury']}|{r['outstanding']}|{r['event_status']}|")
for r in company_records:
    if not r['capital']:continue
    p=r['capital'][0];lines.extend(['',f"## {r['name']} — {r['cnpj']}",'',p['reconciliation_reason'],'',f"FCO/CAPEX/FCF anuais preservados (BRL): {r['fco_brl_preserved']} / {r['capex_brl_preserved']} / {r['fcf_brl_preserved']}."])
    ev=next((e for e in events if e['cnpj']==r['cnpj']),None)
    if ev:lines.extend(['',ev['reason']])
    if r['caution']:lines.extend(['',r['caution']])
    for s in r['sources']:lines.extend(['',f"Fonte: [{s['source_document']['type']}{s['source_document']['document_id']}v{s['source_document']['version']}]({s['url']}); paginas fisicas{s['pages']}; SHA256 `{s['sha256']}`; arquivo `{s['file']}`."])
lines.extend(['','## Pendencias delimitadas',''])
for r in result['diagnostics']:lines.extend([f"- {r['cnpj']} — {r['status']}: {r['reason']}"])
(OUT/'capital_notes_extra_v3.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(json.dumps(result['scope'],ensure_ascii=True))
