"""Propostas documentais limitadas ao intervalo 30-31/12/2025; não importa dados."""
from pathlib import Path
import hashlib
import json
import re

OUT = Path(__file__).parent
BASE = OUT.parent


def read(name):
    return json.loads((OUT / name).read_text(encoding='utf-8'))


def source(item, path, pages, kind):
    return {'kind': kind, 'url': item.get('download_url',item['Link_Download']),
            'requested_url':item['Link_Download'], 'file': path.name,
            'sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'pages': pages,
            'reference': item['Data_Referencia'], 'disclosed_at': item['Data_Entrega'],
            'ipe_protocol': item['Protocolo_Entrega'], 'version': item['Versao']}


DECISIONS = {
 '02193750000152': {
  'annual_pages': [59], 'month_pages': [1],
  'reason': 'Nota 2.4(a)/(c) concilia integralmente a emissão de bonificação do exercício e o capital final por espécie; o informe individual completo de dezembro registra a bonificação em 23/12, não em 31/12, e a última compra em 02/12. Os saldos finais de tesouraria ON/PN coincidem exatamente com a DFP. Não houve outra operação no mês fora das enumeradas. Prova limitada à invariância do número de ações entre fechamento de 30/12 e posição de 31/12; não transporta capital para 2026.',
  'events': [{'kind':'bonus','approval_date':'2025-12-10','credit_date':'2025-12-23','effective_date':None,'effective_date_basis':'Dia 23 é o movimento/crédito de tesouraria no informe individual; não é automaticamente data ex ou eficácia global. O crédito já ocorreu antes de 30/12.'}]},
 '07206816000115': {
  'annual_pages': [105,106], 'month_pages': [1],
  'reason': 'Nota 25(a) documenta capital de 339.000.000 ON em 2025 e 2024, sem alteração da quantidade no quadro anual; a nota de tesouraria e o informe individual de dezembro coincidem em 3.616.747 ON. O informe afirma expressamente que não houve operações no mês inteiro, com saldo inicial igual ao final. Não se usa mera ausência de registros de API.',
  'events': []},
 '08312229000173': {
  'annual_pages': [35,36], 'month_pages': [1],
  'reason': 'Nota 17(a) abre a única alteração anual do capital: bonificação que leva o total a 281.000.000 ON. A aprovação em 04/12 não é usada como eficácia: o informe individual mostra a bonificação efetivamente registrada em 09/12, com saldo de tesouraria 2.863.400 + 777.573 = 3.640.973. A nota 17(g), o informe e a DFP concordam; não há outra operação no mês fora das enumeradas.',
  'events': [{'kind':'bonus','approval_date':'2025-12-04','credit_date':'2025-12-09','effective_date':None,'effective_date_basis':'Dia 09 é movimento/crédito de tesouraria no informe individual, não prova automática de data ex ou eficácia global. O crédito já ocorreu antes de 30/12.'}]},
 '12528708000107': {
  'annual_pages': [93,96], 'month_pages': [1],
  'reason': 'Nota 18 (PDF original em imagem, páginas renderizadas e conferidas) mostra 62.120.196 ON tanto em 2025 como em 2024; identifica o grupamento 20:1 anterior, negociado ex em 14/05/2024. Tesouraria final 732.772 ON em nota anual e DFP. O informe individual de dezembro declara expressamente ausência de operações no mês e saldos inicial/final de 732.772. A transferência anual de 25.000 aos colaboradores não ocorreu no mês de dezembro, conforme a declaração mensal.',
  'events': [{'kind':'reverse_split','approval_date':'2024-04-11','effective_date':'2024-05-14','effective_date_basis':'Nota 18: ações negociadas ex-grupamento a partir de 14/05/2024. Fora do intervalo atual.'}]},
 '26659061000159': {
  'annual_pages': [72], 'month_pages': [1],
  'reason': 'Nota 17(a) declara expressamente que não ocorreram movimentações do capital social e da quantidade de ON no exercício; total 361.423.066. O informe individual lista todas as compras de dezembro, a última em 19/12, e concilia 290.681 + 2.053.000 = 2.343.681 ON em tesouraria, coincidindo com o fechamento anual. Não há operação posterior à última listada no mês.',
  'events': [{'kind':'treasury_purchase','approval_date':None,'trade_date':'2025-12-19','effective_date':None,'effective_date_basis':'Dia da última negociação explicitamente enumerada no informe mensal, sem inferir liquidação a partir da negociação; compras anteriores em 1,12,15,16,17,18/12.'}]},
 '42278291000124': {
  'annual_pages': [40], 'month_pages': [1],
  'reason': 'Nota de capital social mostra 107.306.486 ON em 2025 e 2024 e 1.218.772 ON de tesouraria, adquiridas em 2008. O informe individual de dezembro declara expressamente ausência de operações no mês, com saldos inicial e final de 1.218.772. Os totais e a natureza ON coincidem com a DFP; a autorização estatutária de emitir até 135 milhões não é tratada como emissão efetiva.',
  'events': []},
 '61079117000105': {
  'annual_pages': [72,73], 'month_pages': [1],
  'reason': 'Nota 25.1 mostra a mesma quantidade ON 339.510.689 e PN 343.551.533 em 2025/2024. A redução de capital aprovada em setembro é expressamente sem cancelamento de ações, mantendo quantidades e participações. A nota 25.2 concilia o saldo de tesouraria por transferências, e o informe individual de dezembro declara nenhuma operação no mês para as duas classes: ON 32, PN 5.209.466. Não se atribui data efetiva desconhecida à aprovação de setembro.',
  'events': [{'kind':'capital_reduction_without_quantity_change','approval_date':'2025-09-10','effective_date':None,'quantity_effect':False,'effective_date_basis':'Data efetiva não necessária para a conclusão de invariância, pois a nota afirma que não há cancelamento nem alteração do número de ações.'}]},
 '61585865000151': {
  'annual_pages': [86,87], 'month_pages': [1],
  'reason': 'Nota 21(a)/(c) e o Fato Relevante de 22/12 conciliam a quantidade anual de 1.718.007.200 para 1.752.367.344 ON: emissão de 34.360.144 ON, uma nova por cinquenta, com data ex em 23/12 e crédito na depositária em 26/12 (visualização em 29/12). A tesouraria final é 5.103.450 ON; o informe individual de dezembro registra somente a operação de 100.067 ON no dia 22 sobre 5.003.383 iniciais, fechando em 5.103.450. O dia da operação mensal não substitui as datas próprias do aviso. Todas as etapas relevantes ocorreram antes de 30/12 e os valores finais coincidem com a DFP.',
  'events': [{'kind':'bonus','approval_date':'2025-12-22','record_date':'2025-12-22','monthly_recorded_date':'2025-12-22','credit_date':'2025-12-26','effective_date':'2025-12-23','custody_visible_date':'2025-12-29','new_issued':'34360144','effective_date_basis':'Fato Relevante de 22/12, página 1: data ex, crédito e visualização separados; o dia 22 no informe mensal não é tratado como eficácia global.'}]},
 '35654688000108': {
  'annual_pages': [115], 'month_pages': [1],
  'reason': 'Nota 26.1 concilia a única alteração anual da quantidade: grupamento 50:1 que reduz 1.894.302.852 para 37.886.057 ON. Aviso aos acionistas de 25/04 diferencia a aprovação de 25/04 da consumação em 29/05, quando a negociação passou a ser exclusivamente grupada. O informe individual de dezembro declara expressamente nenhuma operação, saldo inicial e final de tesouraria zero. As contagens exatas coincidem com a DFP. Não são usadas quantidades anteriores ao grupamento nem atuais no histórico.',
  'events': [{'kind':'reverse_split','approval_date':'2025-04-25','effective_date':'2025-05-29','effective_date_basis':'Aviso aos Acionistas, item ii: consumação e negociação exclusivamente grupada em 29/05/2025.'}]},
 '10807374000177': {
  'annual_pages': [186,187], 'month_pages': [1],
  'reason': 'O Aviso aos Acionistas de 15/12, Anexo II páginas 3 e 4, prova a emissão de 6.580.544 ON, que leva o total de 135.322.144 a 141.902.688 ON; data-com 18/12, ex-bonificação 19/12 e crédito 23/12. O informe individual de dezembro, entregue em fevereiro, registra somente o crédito de 38.990 ON em 23/12: 801.800 + 38.990 = 840.790 ON em tesouraria. DFP V2 mantém exatamente 141.902.688/840.790. A nota anual atribui o mesmo aumento de R$65.279 MIL a 31/12 e contém frase genérica sem emissões; não é usada para datar a eficácia nem como declaração geral de ausência de bonificação. Os R$784.699 MIL líquidos de custos + R$49.414 MIL de custos conciliam aproximadamente o capital formal de R$834.113.452,40. Prevalece para as datas e a quantidade do evento a comunicação formal específica, preservando integralmente os dados anuais originais.',
  'events': [{'kind':'bonus','approval_date':'2025-12-15','record_date':'2025-12-18','credit_date':'2025-12-23','effective_date':'2025-12-19','new_issued':'6580544','effective_date_basis':'Aviso aos Acionistas, Anexo II, páginas 3/4; data anual 31/12 não substitui ato de 15/12, ex de 19/12 ou crédito de 23/12.'}]},
 '20512706000140': {
  'annual_pages': [20,61,62,63], 'month_pages': [],
  'reason': 'A demonstração anual completa fornece outra forma suficiente de prova, sem exigir formulário mensal: DMPL (p20) não tem movimentos de capital ou de tesouraria em 2025; nota 19 (p61/62) fornece quantidades exatas de 134.172.428 ON emitidas e 519.900 ON em tesouraria e afirma explicitamente nenhuma recompra no exercício. O quadro completo de opções (p63) fecha 4.008.396 + 679.608 outorgadas - 1.063.020 canceladas = 3.624.984, sem exercícios. Opções outorgadas/canceladas não são ações emitidas. O conjunto das demonstrações e reconciliações cobre o exercício inteiro e, portanto, o intervalo de 30-31/12, sem extrair invariância apenas da igualdade dos dois saldos.',
  'events': []},
}

PARTIALS = {
 '00336701000104':([26,67,68,116,118], 'Nota 28.4 identifica 193 ON remanescentes da cisão de 1998; a nota de capital abre os aumentos de 2025 até setembro. Os saldos anuais e sua origem não são declaração de todos os movimentos em 30-31/12; falta posição ou declaração pertinente ao intervalo da própria emissora.'),
 '00864214000106':([152], 'Nota 27.1 abre bonificação com base em 27/11 e tesouraria em units. O informe individual de dezembro localizado trata de controladas/coligadas com outros CNPJs; falta livro próprio datado ou afirmação de invariância de todas as classes no corte, sem somar posições de terceiros.'),
 '03342704000130':([86,87], 'Nota 15 concilia capital e tesouraria anuais, com recompras de 498.000 ON e entregas/vendas de 356.738 ON em 2025. As datas efetivas dessas movimentações não são abertas para o intervalo 30-31/12; falta relatório próprio diário ou mensal que o cubra.'),
 '03378521000175':([120,121], 'Nota 28.1 mostra 372.555.324 ON nas duas pontas e plano de opções, mas não comprova os movimentos próprios em 30-31/12. O informe individual localizado contém somente controladas, não a tesouraria da Light S.A.; faltam evidências pertinentes à emissora.'),
 '03467321000199':([62], 'Nota 25.1 mantém ON/PN e informa capitalização de abril sem novas ações. Não apresenta livro de tesouraria no corte 30-31/12; posições de EMT presentes no informe da Energisa não substituem declaração própria da emissora.'),
 '04913711000108':([87], 'Nota 17(a), em imagem e conferida visualmente, prova o total de 9.521.649 ON em 31/12 e distingue free float. Não prova sua vigência em 30/12 nem contém declaração de movimentos próprios do intervalo; falta a ponte temporal, não a quantidade final.'),
 '08534605000174':([38,90,91], 'A demonstração anual registra aumento de capital com emissão de ações em 2025. Falta abertura documental das datas efetivas e dos movimentos de tesouraria que cubra 30-31/12; aprovação não será presumida como eficácia.'),
 '14127813000151':([74], 'Nota 23(a) registra aumento de quantidade para 140.991.806 ON e homologação parcial de junho. O fechamento anual não fornece todas as datas de capital/tesouraria no corte; falta reconciliação efetiva até a posição do preço.'),
 '16590234000176':([113,115], 'Nota 23.1 apresenta capital em milhares de ações (206.489 mil nas duas pontas), sem afirmar invariância de quantidade exata no exercício. O informe mensal prova tesouraria e suas últimas transferências, mas o quadro arredondado não exclui pequena emissão/cancelamento; falta confirmação exata de emitidas no intervalo.'),
 '20258278000170':([41,71,72,73], 'As notas e a DMPL conciliam capital e tesouraria anuais, inclusive redução de capital e plano de incentivos. Não há declaração completa de movimentos próprios em 30-31/12; falta data/ausência de transferências, não autorização de plano.'),
 '20512706000140':([20,61,62,63], 'Nota 19 declara nenhuma recompra em 2025 e a DMPL não indica variação de tesouraria. São evidências parciais fortes, mas não afirmam ausência de todas as transferências/devoluções/cancelamentos de ações no corte; faltam movimentos próprios abrangentes ou posição em 30/12.'),
 '45987245000192':([67,68], 'Nota 22.1 registra quantidade de ON diferente em 2025 e 2024. Não oferece posição datada em 30/12 nem prova completa dos movimentos próprios até 31/12; faltam datas efetivas, espécie/classe e tesouraria.'),
 '56992423000190':([15], 'Nota de capital prova 454.750 ON e os saldos anuais; não declara inexistência de movimentos próprios em todo o intervalo 30-31/12. Zero na tesouraria de fechamento não é tratado como prova histórica.'),
 '60476884000187':([116], 'Nota de capital prova 135.539.000 ações em 2025/2024, distinguindo autorização estatutária de emissão. Não contém livro temporal de movimentos próprios em 30-31/12; falta posição ou declaração de invariância específica.'),
 '60851615000153':([81], 'Nota 26(a) prova ON 607.192 e PN 992.808 nas duas pontas. Não há declaração abrangente de movimentos próprios no intervalo; faltam tesouraria e vigência entre o preço e o fechamento.'),
 '61351532000168':([58], 'Nota 25 prova alteração de ON/PN em 2025. A data-base de fechamento e a referência do formulário não identificam todas as datas efetivas do aumento/tesouraria; falta ponte temporal para 30/12.'),
 '61584140000149':([84], 'Nota 27.1 registra emissão de 457.880.865 ON e aprovação em 19/12. A aprovação não é substituída por data efetiva desconhecida; falta demonstrar eficácia e qualquer movimento próprio em 30-31/12.'),
 '62984091000102':([108], 'Nota 23.1 afirma ausência de alteração do capital social no exercício e mostra 364.542.552 ON. Não apresenta declaração equivalente sobre todos os movimentos de tesouraria no corte; falta posição ou livro próprio em 30-31/12.'),
 '76484013000145':([122,123], 'Nota de patrimônio apresenta ON/PN e o capital em 31/12, com eventos do exercício. Não é prova de capital/tesouraria em 30/12; falta identificar datas efetivas e ausência/movimentos pertinentes, preservando classes e units.'),
 '90441460000148':([45], 'Nota 20(a) mostra composição de 66.086.364 ON e tesouraria zero nas duas pontas anuais. Não afirma ausência de movimentos próprios no intervalo; falta declaração pertinente ou posição de 30/12, sem inferir que saldos zero impedem compensações.'),
}

QUANTITY_NEUTRAL_DIMED = {
  'annual_pages': [83], 'month_pages': [1],
  'reason': 'Nota 22.1 concilia capital de 150.377.481 ON e identifica capitalizações de reservas sem emissão. Aviso aos Acionistas e ata RCA de 31/12 confirmam reclassificação patrimonial sem novas ações e eficácia imediata da decisão (ata item 6.3); portanto o evento de 31/12 existe mas não altera quantidade. Informe individual de dezembro declara nenhuma operação e mantém tesouraria de 2.854.734 ON; todas as contagens coincidem com a DFP.',
  'events': [{'kind':'capital_increase_without_new_shares','approval_date':'2025-12-31','effective_date':'2025-12-31','quantity_effect':False,'effective_date_basis':'Ata RCA item 6.3 declara eficácia imediata; item 6.1 e aviso item 2 confirmam ausência de novas ações.'}]
}


def main():
    candidates=json.loads((BASE/'candidates_before_current.json').read_text(encoding='utf-8'))
    annual={x['cnpj']: x for x in read('annual_documents.json')}
    for downloaded in read('annual_downloads.json'):
        if 'source' in downloaded:
            annual[downloaded['cnpj']]=downloaded['source']
    monthly={x['cnpj']: x for x in read('individual_downloads.json')}
    findings=[]; proposals=[]
    for c in candidates:
        cn=c['cnpj']; classes=json.loads(c['classes']); a=annual.get(cn); m=monthly.get(cn)
        item={'cnpj':cn,'name':c['name'],'scenario':'current','document_id':c['document_id'],
              'reference':c['reference'],'version':c['version'],
              'required_interval':['2025-12-30','2025-12-31'],
              'classification':'source_limitation','status':'partial','supporting_sources':[],
              'missing_information':'Posição de emitidas e tesouraria por classe em 30/12/2025, ou conciliação completa dos movimentos efetivos entre fechamento de 30/12 e posição de 31/12; aprovação nominal e API vazia não suprem a prova.'}
        decision=DECISIONS.get(cn)
        if a and (OUT/f'annual_{cn}_202512.pdf').exists():
            item['supporting_sources'].append(source(a,OUT/f'annual_{cn}_202512.pdf',decision['annual_pages'] if decision else [],'annual_capital_note'))
        if m:
            item['supporting_sources'].append(source(m['source'],OUT/m['file'],decision['month_pages'] if decision else list(range(1,m.get('pages',1)+1)),'individual_own_and_subsidiaries_monthly'))
            if cn in {'00864214000106','03378521000175'}:
                item['missing_information']='Informe individual localizado contém somente controladas/coligadas, cujos CNPJs e posições não representam tesouraria da emissora; falta prova própria e capital efetivo no intervalo.'
        if cn=='09295063000197':
            item.update(status='conflict',classification='source_conflict',missing_information='Conciliação do conflito entre tesouraria de 18.588 ON na composição DFP e no informe mensal, versus 3.628 ON no texto da nota anual 15.2, página física 53; não escolher uma quantidade silenciosamente.')
            item['supporting_sources'][0]['pages']=[53,54]
        if cn=='92665611000177':
            item.update(status='conflict',classification='source_conflict',
                        observed_events=QUANTITY_NEUTRAL_DIMED['events'],
                        missing_information='Conciliação de tesouraria: a DFP e a nota anual 22.2, página física 84, mostram 1.692.866 ON, mas o informe individual de dezembro V2, reapresentado em 09/02/2026, mostra 3.214.734 ON e compras inclusive em 30/12. A versão 1, superada, declarava 2.854.734 ON e nenhuma operação. O evento de capital de 31/12 é comprovadamente sem emissão; isso não resolve o conflito de tesouraria.')
            item['supporting_sources'][0]['pages']=[83,84]
            for extra in read('dimed_event_downloads.json'):
                item['supporting_sources'].append(source(extra['source'],OUT/extra['file'],[1],'quantity_neutral_capital_event'))
        if decision:
            item.update(status='sufficient',classification='documented_interval_invariance',missing_information=None,
                        reason=decision['reason'],observed_events=decision['events'])
            if cn=='35654688000108':
                extra=read('automob_grouping_notice_meta.json')
                item['supporting_sources'].append(source(extra['source'],OUT/extra['file'],[1],'reverse_split_effective_notice'))
            if cn=='61585865000151':
                extra=read('raia_bonus_notice_meta.json')
                item['supporting_sources'].append(source(extra['source'],OUT/extra['file'],[1],'bonus_issuance_effective_notice'))
            if cn=='10807374000177':
                for name,pages in [('boasafra_notice_meta.json',[3,4]),('boasafra_bonus_notice_meta.json',[1])]:
                    extra=read(name)
                    item['supporting_sources'].append(source(extra['source'],OUT/extra['file'],pages,'bonus_issuance_effective_notice'))
            proposal={k:item[k] for k in ['cnpj','document_id','reference','version','supporting_sources','reason']}
            proposal.update(event_kind='capital_invariance',from_date='2025-12-30',to_date='2025-12-31',
                            scenario='current',observed_events=decision['events'],
                            expected_quantities=[{'class_id':s['class_id'],'kind':s['kind'],
                                                  'issued':s['issued_exact'],'treasury':s['treasury_exact']} for s in classes])
            proposals.append(proposal)
        elif cn in PARTIALS:
            pages,missing=PARTIALS[cn]
            item['supporting_sources'][0]['pages']=pages
            item['missing_information']=missing
        findings.append(item)
    (OUT/'findings.json').write_text(json.dumps(findings,ensure_ascii=False,indent=2),encoding='utf-8')
    (OUT/'proposed_events.json').write_text(json.dumps(proposals,ensure_ascii=False,indent=2),encoding='utf-8')
    print('findings',len(findings),'proposals',len(proposals))


if __name__=='__main__':main()
