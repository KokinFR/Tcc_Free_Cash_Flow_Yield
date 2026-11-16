"""Propostas de alcance anual: um livro mensal não é requisito automático.

Nenhuma proposta abaixo afirma existir frase literal de inexistência de operações.
O orquestrador deve aceitar/rejeitar explicitamente o alcance documental completo.
"""
from pathlib import Path
import json,hashlib,pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent
rows=json.loads((ROOT/'docs/evidencias/etapa7/candidates_after_current.json').read_text(encoding='utf8'))
specs={
 '62984091000102':dict(ticker='CSED3',pages=[50,51,108,109],issued='364542552',capital_mil='1203576',
    facts=['Nota23.1 afirma expressamente não terem ocorrido alterações no capital no exercício2025; total364542552ON e composição integral dos titulares.','DMPL completa física50:nenhuma emissão ou movimento de próprias; todas as mudanças são lucro/reservas/dividendos. Não se encontrou plano de ações da emissora no instrumento anual.','DFC física51 discrimina integralmente os fluxos financeiros; não há linha ambígua Outros no financiamento. Os fluxos de dividendos,debêntures/juros e arrendamentos conciliam o subtotal sem resíduo.'],
    cash_financing_mil=[-177000,846251,-953,-523375,-169207,-227771],cash_financing_total_mil=-252055),
 '56992423000190':dict(ticker='BMKS3',pages=[4,5,15,16],issued='454750',capital_mil='133010',
    facts=['Nota11a física15 fixa454750ON integralizadas; a constituição da reserva legal e dividendos não altera a quantidade.','DMPL completa física4 mantém capital133010MIL; movimentos2025 são reversões de dividendos, dividendos, lucro e ajuste de avaliação patrimonial, sem operação de próprias ou plano de emissão.','DFC física5 apresenta somente arrendamento e dividendos no financiamento, com subtotal exatamente conciliado e sem Outros.'],
    cash_financing_mil=[-1886,-60055],cash_financing_total_mil=-61941),
 '60476884000187':dict(ticker='LEVE3',pages=[40,41,116,117,118],issued='135539000',capital_mil='1399372',
    facts=['Nota23a física116 apresenta135539000ON e capital2025/2024; limite estatutário autorizado não é tratado como emissão.','DMPL completa física40:capital bruto1399372MIL e custos6535MIL permanecem; a integralização de reservas230663MIL pertence a2024, não a2025. Os movimentos2025 são resultado/reservas/dividendos/ajustes; não se encontrou movimento de próprias.','DFC física41 concilia integralmente financiamentos/juros,arrendamentos,dividendos e mútuos; sem Outros que pudesse ocultar requisito próprio.','A ocorrência de texto operaçõespróprias na física111 trata de áreas ambientais/passivos, não de ações da emissora; não foi usada como evidência de tesouraria.'],
    cash_financing_mil=[594369,-17212,-41382,-23523,-366906,348676,-306720],cash_financing_total_mil=187302),
 '90441460000148':dict(ticker='UCAS3',pages=[26,27,45,46],issued='66086364',capital_mil='147000',
    facts=['Nota20a física45 mantém66086364ON e apresenta linha própria de tesouraria zerada para2025/2024;0do quadroCVM confirma a leitura de traços dessa linha.','DMPL completa física26 mantém capital147000MIL; movimentos2025 são prejuízo,retenção e ajustes de conversão, sem aquisição/entrega/cancelamento de próprias ou opção da emissora.','DFC física27 concilia integralmente empréstimos/juros,JCP e arrendamentos com o subtotal; não há Outros no financiamento.'],
    cash_financing_mil=[61682,-2334,-4328,-10546,-2140,-1028],cash_financing_total_mil=41306),
}
proposals=[]
for c,spec in specs.items():
    r=next(r for r in rows if r['cnpj']==c);source=json.loads((OUT/'old_zero'/f'{c}_pages.json').read_text(encoding='utf8'))['source']
    assert sum(spec['cash_financing_mil'])==spec['cash_financing_total_mil']
    assert all(int(cl['treasury_exact'])==0 for cl in r['classes'])
    assert r['classes'][0]['issued_exact']==spec['issued']
    old=source['sources'][0];file=ROOT/source['source_file'];assert hashlib.sha256(file.read_bytes()).hexdigest()==source['sha256']
    p=dict(cnpj=c,cvm=r['cvm'],document_id=r['document']['ID_DOC'],reference=r['document']['DT_REFER'],version=r['document']['VERSAO'],
        class_id='ON',ticker=spec['ticker'],from_date='2025-12-30',to_date='2025-12-31',status='proposed_documentary_scope_review',
        evidence_kind='capital_invariance',quantities=['issued','treasury'],source=old['url'],source_sha256=source['sha256'],
        location='Anual completa, páginas físicas '+','.join(map(str,spec['pages']))+'; quadroCVM exato daDFP selecionada preservado.',
        reason=' '.join(spec['facts'])+' O fechamento próprio zero é lido em conjunto com todas as mutações patrimoniais e fluxos de financiamento, não isoladamente. A proposta pede julgamento explícito de completude do instrumento anual para a ponte30–31/12 e dispensa somente a exigência genérica de um segundo livro quando esse conjunto for aceito como suficiente.',
        scope_limitation='Não há declaração literal de nenhuma operação30–31/12 nem livro mensal próprio neste lote. Não se converte ausência de respostaAPI em negativa. A ausência de linha em uma representação anual completa é um julgamento de alcance documental; dados brutos/escalaMIL permanecem, sem alegar que uma tabela monetária arredondada sozinha comprova cada unidade. Qualquer conflito positivo conhecido ou fluxo próprio ambíguo impede a aplicação.',
        facts=spec['facts'],expected_position={'issued':spec['issued'],'treasury':'0','position_date':'2025-12-31'},
        financial_components_not_modified=True,
        supporting_sources=[{'kind':'complete_annual_primary_equity_and_cash_reconciliation','url':old['url'],'file':source['source_file'],'sha256':source['sha256'],'pages':spec['pages'],
            'financing_cash_mil':spec['cash_financing_mil'],'financing_total_mil':spec['cash_financing_total_mil'],'residual_mil':0,'capital_mil':spec['capital_mil']},
            {'kind':'preserved_exact_capital_fact','document':r['document'],'raw_capital':r['capital_raw'],'unit_evidence':r['classes'][0]['unit_evidence']}])
    proposals.append(p)
    with pdfium.PdfDocument(file) as pdf:
        for page in spec['pages'][:2]:pdf[page-1].render(scale=1.05).to_pil().save(OUT/'old_zero'/f'{c}_p{page}.png')
(OUT/'proposals_old_zero_scope.json').write_text(json.dumps(proposals,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'explicit_scope_proposals':len(proposals),'automatic_positive_reviews':0,'financing_subtotals_reconciled':len(proposals)}))
