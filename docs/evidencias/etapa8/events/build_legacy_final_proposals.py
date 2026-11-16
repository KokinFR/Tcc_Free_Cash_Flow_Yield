"""Propostas isoladas; nenhuma escrita em configuração, bundle ou execuções."""
from pathlib import Path
from copy import deepcopy
import json,hashlib
ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent
run=json.loads((ROOT/'data/runs/20261115T000750_1f41cca5/results.json').read_text(encoding='utf8'))
manifest=json.loads((OUT/'source_excerpt_manifest.json').read_text(encoding='utf8'))
specs={
'03467321000199':dict(pages=[16,18,45,46,62],capital_mil='1680454',cash=[2614880,-983303,-702187,-123431,-78938,-1203874,-3999],total=-480852,
 facts=['Nota25.1 física62 fixa75529774ON e143412165PN, nas mesmas quantidades de2024. O único aumento monetário2025,3341MIL por reservas, ocorreu SEM emissão de novas ações; não se usa28/04, data da aprovação, como data efetiva presumida de emissão.',
 'DMPL completa física16 concilia1677113+3341=1680454MIL. Todos os demais movimentos são reservas, dividendos, resultado e ajustes. A variação de ILP é1722MIL em reserva de capital.',
 'Nota11 físicas45–46 identifica expressamente as ações do ILP como units ENGI11 da CONTROLADORA EnergisaS/A, não ações ENMT3/ENMT4. O5ºprograma encerrou em20/05 sem transferência por performance não atingida; os demais têm vesting2026–2028. Não há fluxo de tesouraria da emissora ENMT nesse plano.',
 'DFC física18 discrimina todos os financiamentos e concilia o subtotal sem Outros. A tesouraria0 por classe do quadro exato CVM é lida junto à DMPL, à DFC e à identidade expressa do plano, não isoladamente.']),
'76484013000145':dict(pages=[71,72,122,123],capital_mil='5996137',cash=[904082,-385468,-524692,-145421,-40179,-5002,-28169,-412743],total=-637592,
 facts=['Nota23a físicas122–123 apresenta503735259ON e1007470260PN, total1511205519ações integralizadas. Os titulares conciliam integralmente as duas classes, sem linha de próprias.',
 'DMPL completa física71:capital líquido de custos5996137MIL permanece durante2025. Todos os movimentos são lucro, reservas, dividendos e ajustes; não existe emissão, cancelamento, aquisição ou entrega de ações próprias no instrumento completo. Não se identificou plano de ações da emissora.',
 'DFC física72 discrimina financiamentos, amortizações, juros, arrendamentos, PPP, custos de captação, depósitos vinculados e proventos e concilia exatamente o subtotal. A tesouraria0 do quadro exato CVM é corroborada pelas mutações e fluxos completos.',
 'A nota informa units de1ON+4PN. As duas classes são avaliadas separadamente emSAPR3/SAPR4; nenhuma unit é somada à capitalização e não se altera a composição do modelo por esta revisão.']),
'04913711000108':dict(pages=[40,42,87],capital_mil='1881601',cash=[-41910],total=-41910,
 facts=['Nota17a física87, conferida visualmente porque o PDF não tem camada textual nessas páginas, fixa9521649ON integralizadas e concilia todos os titulares. Ações de administradores/controlador não são tesouraria.',
 'DMPL completa física40 contém semestre e ano inteiro2025. Capital1881601MIL permanece de01/01 e01/07 a31/12. Movimentos anuais são lucro, ajustes de adoção daRes.CMN4966, reservas, JCP/dividendos e avaliação de ativos; não há operação de próprias ou programa de ações da emissora.',
 'DFC física42 tem somente JCP41910MIL nas atividades de financiamento, integralmente conciliado. Não há recebimento de emissão nem aquisição/entrega de próprias. A tesouraria0 do quadro exato CVM é corroborada por esse conjunto completo.',
 'A DFC publicada tem diferença de1MIL entre a linha de aumento líquido234024 e a repetição final234023. Essa diferença é registrada como limitação de apresentação da própria DFC; não foi alterada e não cria divergência no subtotal específico de financiamento41910, na DMPL ou na quantidade acionária.']),
'45987245000192':dict(pages=[28,29,67,68,69,70],capital_mil='349986',cash=[-8420,27174,-7382],total=11372,
 facts=['Nota22.1 físicas67–68 fixa26633197ON integralizadas. A única emissão2025 é242615ON de matching, que concilia26390582+242615=26633197; o documento relata a subscrição e integralização à vista em créditos, não uma aprovação de emissão futura.',
 'Nota22.5 físicas69–70 vincula essa emissão à homologação de06/08/2025 e declara não existir programa de outorga para2023,2024 ou2025. A expressão AçõesPróprias no regulamento designa ações adquiridas e mantidas pelo PARTICIPANTE, não uma conta de tesouraria da companhia.',
 'DMPL completa física28 mostra somente105MIL da emissão no capital e−105MIL na reserva, com482MIL de custo do matching e demais alterações patrimoniais explicitadas. O aumento total de1055MIL foi integralizado em créditos: não se inventa recebimento de caixa.',
 'DFC física29:fluxos financeiros da controladora−8420+27174−7382=11372MIL. Não há fluxo de ações próprias; no consolidado,−30707−17683=−48390MIL. Tesouraria0 CVM em conjunto com a DMPL, a emissão explicada e o escopo dos programas encerra a ponte30–31/12.']),
}
proposals=[]
for c,s in specs.items():
    assert sum(s['cash'])==s['total'],c
    company=next(r for r in run['companies'] if r['cnpj']==c);doc=company['document'];source=next(r for r in manifest if r['cnpj']==c)
    file=ROOT/source['source_file'];assert hashlib.sha256(file.read_bytes()).hexdigest()==source['sha256']
    primary=source['sources'][0]
    for cl in company['market']['classes']:
        assert cl['treasury_exact']=='0' and cl['position_date']=='2025-12-31' and cl['price_date']=='2025-12-30'
        p=dict(cnpj=c,cvm=doc['CD_CVM'],document_id=doc['ID_DOC'],reference=doc['DT_REFER'],version=doc['VERSAO'],class_id=cl['class_id'],ticker=cl['ticker'],
            from_date=cl['price_date'],to_date=cl['position_date'],status='proposed_documentary_scope_review',evidence_kind='capital_invariance',quantities=['issued','treasury'],
            source=primary['url'],source_sha256=source['sha256'],location='Anual completa; páginas físicas '+','.join(map(str,s['pages']))+'.',facts=s['facts'],reason=' '.join(s['facts'])+' Julgamento de completude documental solicitado explicitamente, restrito ao intervalo30–31/12/2025 e à classe/ticker identificados; não é mera comparação de saldos, nem inferência de ausência a partir de API vazia.',
            scope_limitation='Sem frase literal de nenhuma operação30–31/12 ou livro mensal próprio neste lote. A conclusão usa integralmente notas de capital e programas, DMPL e DFC. Não comprova invariância após31/12, nem acompanha o cenário de último fechamento de2026. Fonte monetáriaMIL não é convertida em quantidade exata; preserva-se o quadro exato CVM já selecionado. Qualquer conflito positivo conhecido impede aplicação.',
            expected_position={'issued':cl['issued_exact'],'treasury':'0','position_date':cl['position_date']},financial_components_not_modified=True,
            supporting_sources=[{'kind':'complete_annual_primary_equity_and_cash_reconciliation','url':primary['url'],'file':source['source_file'],'sha256':source['sha256'],'pages':s['pages'],'financing_cash_mil':s['cash'],'financing_total_mil':s['total'],'residual_mil':0,'capital_mil':s['capital_mil']},
                                {'kind':'preserved_exact_capital_fact','document':deepcopy(doc),'class_id':cl['class_id'],'ticker':cl['ticker'],'issued_exact':cl['issued_exact'],'treasury_exact':cl['treasury_exact'],'position_date':cl['position_date']}])
        proposals.append(p)
(OUT/'proposals_legacy_final_scope.json').write_text(json.dumps(proposals,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'companies':len(specs),'class_scope_proposals':len(proposals),'automatic_positive_reviews':0}))
