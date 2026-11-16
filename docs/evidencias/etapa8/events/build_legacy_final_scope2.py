from pathlib import Path
from copy import deepcopy
import json,hashlib,pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent;D=OUT/'legacy_final'
run=json.loads((ROOT/'data/runs/20261115T000750_1f41cca5/results.json').read_text(encoding='utf8'))
sources=json.loads((OUT/'source_excerpt_manifest.json').read_text(encoding='utf8'))
notices=json.loads((D/'remaining_notices_manifest.json').read_text(encoding='utf8'))
specs={
'08534605000174':dict(pages=[38,39,40,74,98,99,104,117],cash=[9223,2,-1043,-6343,9032],total=10871,capital_mil='4665122',
 facts=['Nota18 físicas98–99 e DMPL38 encerram todas as mutações2025 com310743613ON e62370987preferenciais, capital bruto4706879MIL menos custos41757MIL. Tesouraria0 do quadro exatoCVM é lida junto a todas as mutações.',
 'A ata primáriaIPE949627, realizada18/09/2025 e divulgada19/09, item6.1.1 física2 comprova792ON subscritas/integralizadas em dinheiro e929898ON subscritas e integralizadas NESTA DATA, total930690. O item6.1.2 fixa exatamente os dois totais finais. A aprovação31/07 não é usada como vigência: a nota anual confunde a cronologia, esclarecida pela ata.',
 'A base anterior da ata e do aviso01/08 já é309812923ON e62370987PN, ambas pós-grupamento2:1; o último930690ON dá310743613. Não é necessário inventar a data efetiva do grupamento de abril: sua conclusão anterior à emissão de setembro é demonstrada pela própria base de ações da ata. O cancelamento de80873ações NÃO subscritas da oferta não é subtraído de ações anteriormente emitidas.',
 'DMPL38 discrimina as emissões e integralização de AFAC; demais movimentos são prejuízo, sem próprias ou plano de ações da emissora. A menção a emissão futura do AFAC1710,72reais na ata não é tratada como ações já emitidas em2025; o fechamento anual não incorpora novo evento.',
 'DFC40 tem9223MIL PartesRelacionadas–açõesresgatáveis, além de AFAC, dívida, arrendamento e mútuo, conciliando10871MIL na controladora. Essas ações são das INVESTIDAS: nota9.3 física74 registra resgates de AltoSertão e ItapuãVII; nota23 física104 identifica as partes. A linha é zero no consolidado e não significa recompra de RNEW3/4. CFF consolidado2−343−13442=−13783MIL. A classificação por emissor foi conferida, não ignorada.']),
'03378521000175':dict(pages=[33,34,119,120,121,122,123],cash=[-256],total=-256,capital_mil='5392197',
 facts=['Nota28.1 física121 fixa372555324ON integralizadas, capital bruto5473247MIL menos custos81050MIL. DMPL completa33 mantém o capital líquido5392197MIL, e não apresenta emissão, compra, entrega ou cancelamento de próprias.',
 'Existe um plano ativo de18627000opções: não foi ignorado. Notas27.2 e28.2 físicas119–122 e DMPL33 conciliam integralmente a reserva de opções21851+2924=24775MIL; a alteração é despesa apropriada, sem entrega ou exercício contabilizado. O restante333908MIL é o componente patrimonial da dívida conversível, inalterado durante2025.',
 'Nota28.4 física123 qualifica expressamente as opções e conversíveis como instrumentos com POTENCIAL dilutivo; não se somam1018739MILações potenciais ao capital emitido. A nota28.2 conserva o componente da conversão em reservas até exercício, sujeito a eventos futuros da concessão/aporte. A autorização estatutária até1648997653ON também não é emissão.',
 'DFC completa34 tem somente arrendamentos256MIL no financiamento da controladora. No consolidado,−99815+9−480252=−580058MIL. Nenhuma operação de ações próprias está misturada no subtotal. O quadroCVM exato de tesouraria0, o capital, a conciliação integral das reservas de opções e a DFC são avaliados em conjunto para30–31/12.',
 'O informe mensalIPE991573 diz sem operações, mas seus três formulários são das CONTROLADAS LightSESA, LightEnergia e LightCom. Não é usado para provar ausência de próprias LIGT; tampouco se confundem494310225787ações da LightSESA com as372555324ON da emissora.']),
}
proposals=[]
for c,s in specs.items():
    assert sum(s['cash'])==s['total'];company=next(r for r in run['companies'] if r['cnpj']==c);doc=company['document'];source=next(r for r in sources if r['cnpj']==c)
    file=ROOT/source['source_file'];assert hashlib.sha256(file.read_bytes()).hexdigest()==source['sha256'];primary=source['sources'][0]
    support=[dict(kind='complete_annual_primary_equity_and_cash_reconciliation',url=primary['url'],file=source['source_file'],sha256=source['sha256'],pages=s['pages'],capital_net_mil=s['capital_mil'],financing_cash_mil=s['cash'],financing_total_mil=s['total'],residual_mil=0)]
    if c=='08534605000174':
        n=next(n for n in notices if '949627' in n['file']);nf=D/n['file'];assert hashlib.sha256(nf.read_bytes()).hexdigest()==n['sha256']
        support.append(dict(kind='completed_primary_subscription_and_payment',url=n['url'],file=nf.relative_to(ROOT).as_posix(),sha256=n['sha256'],pages=[1,2,3],event_date='2025-09-18',disclosed_at='2025-09-19',issued_added='930690',class_id='ON',specific_location='itens6.1,6.1.1 e6.1.2; subscritas e integralizadas nesta data'))
    for cl in company['market']['classes']:
        assert cl['treasury_exact']=='0' and cl['price_date']=='2025-12-30'
        p=dict(cnpj=c,cvm=doc['CD_CVM'],document_id=doc['ID_DOC'],reference=doc['DT_REFER'],version=doc['VERSAO'],class_id=cl['class_id'],ticker=cl['ticker'],from_date='2025-12-30',to_date='2025-12-31',status='proposed_documentary_scope_review',evidence_kind='capital_invariance',quantities=['issued','treasury'],source=primary['url'],source_sha256=source['sha256'],location='Anual completa páginas físicas '+','.join(map(str,s['pages']))+'; fontes complementares localizadas por item.',reason=' '.join(s['facts'])+' Julgamento explícito de alcance do instrumento anual completo para30–31/12; não é uma negativa derivada de API vazia nem apenas de dois saldos iguais.',facts=s['facts'],scope_limitation='Sem livro mensal de operações PRÓPRIAS suficiente neste lote. A proposta se apoia na completude das mutações, fluxos e notas específicas dos instrumentos, sem afirmar frase literal de nenhuma operação. Qualquer conflito numérico positivo conhecido impede aplicação. Não cobre eventos após31/12 nem cenário de último fechamento2026.',expected_position=dict(issued=cl['issued_exact'],treasury=cl['treasury_exact'],position_date=cl['position_date']),financial_components_not_modified=True,supporting_sources=deepcopy(support)+[dict(kind='preserved_exact_capital_fact',document=deepcopy(doc),class_id=cl['class_id'],issued_exact=cl['issued_exact'],treasury_exact=cl['treasury_exact'],position_date=cl['position_date'])])
        proposals.append(p)
    with pdfium.PdfDocument(file) as pdf:
        for page in s['pages'][:2]:pdf[page-1].render(scale=1.15).to_pil().save(D/f'{c}_p{page}.png')
(OUT/'proposals_legacy_final_scope2.json').write_text(json.dumps(proposals,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'companies':len(specs),'class_scope_proposals':len(proposals),'automatic_positive_reviews':0}))
