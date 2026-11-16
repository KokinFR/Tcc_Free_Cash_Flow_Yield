"""Dossiê de pesquisa por CNPJ, preservando a execução de origem e sem publicar resultados."""
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
import csv
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/evidencias/etapa9/capital'
def load(path): return json.loads(path.read_text(encoding='utf-8-sig'))
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
baseline = load(ROOT / 'data/runs/20261115T012614_c081c348/results.json')
latest = load(ROOT / 'data/runs/20261115T012742_2ccf3310/results.json')
companies = {c['cnpj']: c for c in baseline['companies']}
annual = {r['cnpj']: r for r in load(OUT / 'annual_manifest.json')}
coverage = {r['cnpj']: r for r in load(ROOT / 'docs/evidencias/etapa9/coverage/source_manifest.json')}
replay = {r['cnpj']: r for r in load(ROOT / 'docs/evidencias/etapa9/coverage/review_verification_v2.json')}
original = list(annual)
new = ['00242184000104','04821041000108','06626253000151','08467115000100','09042817000105',
       '10760260000119','11992680000193','33113309000147','61856571000117']
facts = {
 '00864214000106': ('specific_document_missing',
  'Nota27p152 reconcilia bonificação10%:887.231.247+88.723.125=975.954.372ON e1.402.193.416+140.219.342=1.542.412.758PN. Próprias829.922units=829.922ON+3.319.688PN. A nota12p105–107 resolve o risco genéricoILP: programa5 encerrado20/05 sem transferência; os programas6–8 permanecem em vesting2026–28 e não houve opções exercíveis/expiradas2025. Porém nota27.2(1)p152 declara alienação de ações próprias em dezembro associada à reversão tributária42.280MIL, sem quantidade/dia/classe/escopo inequívocos. Crossnotas16p118–119 descrevem diversas transações de investidas, sem ligar de forma inequívoca essa alienação ao estoqueENGI.',
  'Distinguir documentalmente quais ações foram alienadas na nota27.2(1), sua titularidade e data efetiva; se foremENGI, conciliar quantidades por classe até30/12. O individual990232p1–5 é de controladas, não livro de próprias da emissora. Sem isso não se afirma que toda alteração anual foi só bonificação.'),
 '03220438000173': ('conflicting_quantities',
  'Quadro anual156081v2p3 informa895.716ON próprias; o individual990455v1 fecha779.023 em31/12. Diferença116.693. Há versões de JCP com781.216 e895.716;2.193 e114.500 explicam aritmeticamente a diferença mas sem vinculação de data de titularidade/entrega. As duas fontes são posições declaradas de mesma data; não é variação entre anos. A contraprova foi preparada como ponto simultâneo exato, não override.',
  'Conciliação ou retificação que explique a diferença116.693 por titularidade/competência e eventuais transferências, com quantidade e dia efetivo. Não substituir a nota por ledger sem resolver o conflito.'),
 '03342704000130': ('specific_document_missing',
  'Nota15p86 da anual completa reconcilia293.472.126ON e494.198 próprias; compras498.000 e entregas356.738 no exercício não têm dias suficientes para excluir30–31/12. A narrativa administrativa p29 repete293.452.126 do exercício anterior, enquanto a nota15 e o quadro2025 trazem293.472.126: o número administrativo não é usado como posição atual. Pesquisa no índice não encontrou livro próprio mensal que resolva as datas; isso não comprova ausência de operações.',
  'Datas efetivas e escopo das compras/entregas de próprias que determinem o saldo no fechamento30/12, ou livro próprio da emissora para dezembro com evolução completa.'),
 '09295063000197': ('conflicting_quantities',
  'DFP155198v1/quadro e próprio mensal encerram18.588ON próprias; a nota15 da anual complementarIPE1012382v1p53 encerra3.628. Ambas referem31/12/2025, diferença14.960. O matching de14.960 aparece em janeiro, sem evidência suficiente para atribuir propriedade econômica/custódia em31/12. A anualIPE permanece identificada separadamente daDFP selecionada.',
  'Retificação ou reconciliação da propriedade/competência das14.960 ações, com data de transferência e relação com o matching de janeiro. Não é diferença aceitável por materialidade.'),
 '33611500000119': ('conflicting_quantities',
  'Quadro154830v1p2: ON717.782.619/418.800 próprias;PN1.283.097.330/25.317.258. O individual990524v1PN fecha25.317.259, exatamente1ação acima. O ledger também contém entrega41.945PN em31/12, dentro do intervalo. AON tem última compra19/12, mas isso não libera aPN nem toda a companhia.',
  'Conciliar a diferença exata1PN e a titularidade da entrega41.945 em31/12. A posição no fechamento30/12 depende de reverter apenas eventos comprovados, sem escolher arbitrariamente uma das fontes finais.'),
 '52017473000103': ('proposed_temporal_accounting_independent',
  'Ata nova933633v1p2 declara aumento de06/08 já totalmente subscrito/integralizado:197.585.471+141.509.308=339.094.779ON. Nota20p61 confirma esse aumento; nota19 situa conversão de créditos no3ºtrimestre. DMPL anual completa/quadro em unidades sustentam o intervalo30–31/12 com próprias0. Não se cria ponto em agosto nem se usa aprovação como vigência. A DFC capital103.302MIL inclui84.926MIL em créditos, de modo que não se usa aCFF como prova exclusiva de caixa/invariância.',
  'Proposta temporal em temporal_original_proposals.json; aprovação de registro pelo responsável central. A rubrica6.02.01 agrega investimentos, imobilizado e intangível65.768MIL e requer revisão contábil independente; ponte de capital não libera por si só oFCF/yield. Aviso933641 teve duas respostas nãoPDF, preservadas.'),
 '61351532000168': ('specific_document_missing',
  'Anual155955v1:201.978.758ON,390.776.842PN, próprias0. Aviso975146v2 divulgado26/11, sobre aprovação14/11, descreve1ON+2PN eR$10,51 com linguagem conflitante entre passado e futuro (emitidas/serãoemitidas/passará). Não há prova inequívoca de crédito/eficácia no fechamento. O quadro anual sozinho não situa o momento.',
  'Comprovação de subscrição/integralização/registro efetivos das1ON+2PN antes do fechamento30/12, ou posição exata de30/12/retificação. Não substituir pela data de aprovação14/11.'),
 '61584140000149': ('specific_document_missing',
  'Anual155330v1:2.568.204.239ON, próprias0. Aumento457.880.865 aprovado19/12, preferência22/12–21/01. Comunicado de30/01/2026 declara subscrição/pagamento no período, sem quantidade efetivamente integralizada até30/12. O preço jáEX-direitos não demonstra sozinho que todas as novas ações existiam no corte.',
  'Quantidade de novas ações subscritas/integralizadas/creditadas até o pregão30/12 e vigência, ou documento que condicione a existência das ações à homologação posterior e reconcilie recibos/direitos com o preço. Não usar capital pós-aumento inteiro pela aprovação.'),
 '89463822000112': ('proposed_temporal',
  'Ata nova951709v1 e aviso951713v1 comprovam exercício1.446.435 opções e pagamento por créditos já ocorrido em19/09:45.241.259→46.687.694ON. Nota22p75–76 e DMPL integral discriminam os demais aumentos anteriores ao intervalo; planos são atendidos por novas ações, quadro exato declara próprias0. Bônus de subscrição em tesouraria são instrumentos diferentes de açõesON. CFF5.329MIL inclui crédito e não é tratada como caixa exclusivo.',
  'Proposta temporal em temporal_original_proposals.json para registro central; sem pendência documental de capital identificada no intervalo30–31/12 após essa revisão. Não é afirmação de yield antes da reexecução.'),
 '92665611000177': ('conflicting_quantities',
  'Quadro/anual155509v1 informa150.377.481ON e1.692.866 próprias. O próprio retificado999462v2 fecha3.214.734 em31/12, diferença1.521.868. Nota22.2p84 menciona382.596 transferências antecipadas,38.776vesting e compras dezembro360.000; não reconciliam a diferença nem definem titularidade até o preço. Fontes simultâneas, não posição mais recente.',
  'Reconciliação da diferença1.521.868, escopo de ações custodiadas/beneficiários e datas efetivas, ou retificação formal de uma das fontes. Preservar ambas como contraprovas.'),
 '00242184000104': ('conflicting_quantities_and_accounting',
  'Quadro/nota23.4p87 informa346.494.097ON e93.898 próprias; livro1093381v1 fecha7.516.188, diferença7.422.290. A própria nota declara transferência349.960ON em31/12, evento real dentro do intervalo. Não revertida isoladamente como se resolvesse a divergência. A cobertura contábil também identificou conflito deFCO450.644MIL estruturado versus450.645MIL noPDF, mantido em revisão específica.',
  'Retificação/conciliação de escopo e titularidade das quantidades próprias e transferência349.960 em31/12; também resolver formalmente conflito deFCO antes de publicar yield. Não inferir que7,5milhões se referem aoequityswap sem comprovação.'),
 '04821041000108': ('proposed_temporal',
  'Ata nova975329v1p3 contém boletim de19/11:96.084ON todas subscritas naquela data e integralizadas à vista em dinheiro. Anual nota22 confirma6.286.293+96.084=6.382.377 e exercício total do plano. DMPL individual registra somente aumento7.123MIL;1.403MIL é transação em investidaTurquia segundo nota12p72. CFF individual completa fecha−22.416MIL sem residual próprio; quadro exato próprias0. A linha consolidada de2.627MIL pertence a transação em investida/participação de não controladores, não é recompra deFRIO3.',
  'Proposta em temporal_additional_proposals.json; registro e reexecução central. O aviso975413 que diz serãoemitidas não foi tomado como data efetiva; o boletim contemporâneo fornece subscrição/pagamento.'),
 '06626253000151': ('special_price_scope_review',
  'Anual18.1p81 reconcilia662.673.160ON integralizadas. Próprio990146 reconcilia3.968.088+1.700.000−2.610.004−4.162+11.150=3.065.072, último negócio26/12. Aumento privado aprovado16/12 tem direitos/recibosEX desde26/12 e período de preferência até26/01. Aviso985813v2p7 condiciona crédito de ações à homologação; novo1005931v1 comprova homologação24/02/2026, após o corte. Não acrescentadas26.225.046 ações futuras.',
  'Proposta especial pgmn_price_quantity_proposal.json exige decisão metodológica sobre capitalização das ações efetivamente emitidas versus instrumentos condicionais negociáveis. As quantidades/tesouraria de ações comuns estão conciliadas; quantidade e valor de recibos já integralizados no corte não foram obtidos. Não afirmar capital totalmente diluído.'),
 '08467115000100': ('proposed_temporal',
  'Nota20p94 informa68.090.916ON e164.014PN integralizadas e ausência de outras transaçõesON/potenciais entre2025/2024. DMPL completa não tem capital nem próprias:295MIL=241de opções sem exercício+54matching sem entrega. Phantom é passivo liquidável em caixa e ligado a açõesEquatorial. CFF reconcilia2.376.085MIL sem residual próprio. O individual990479 temEletrobras como titular, não é livro da emissoraCEEE-D; não foi usado como prova positiva.',
  'PropostaON/PN em temporal_additional_proposals.json para registro/reexecução central. PN é sustentada pelo conjunto integralDMPL/CFF/quadros/notas dos planos, não extrapolação isolada da frase sobreON.'),
 '09042817000105': ('conflicting_quantities',
  'QuadroDFP155508v1/FRE automático informa próprias0. A própria nota21.1p90 da mesma anual e o individual988690v1 informam1.224.442ON em31/12, emitidas85.608.392. O próprio não tem movimentação emdezembro. Contradição interna e externa da mesma data; duas contraprovas exatas preparadas, sem decisão por maioria de fontes.',
  'Retificação ou conciliação específica do quadrozero com nota auditada e livro próprio1.224.442; preservar versões e vínculo da correção. Não escolher nota/ledger só por concordarem entre si.'),
 '10760260000119': ('conflicting_quantities',
  'Anual155466v1/quadro e nota17.4p77 informam525.591.097ON e4.792.509 próprias. Individual989969v1 encerra4.801.226, sem operações dezembro, diferença8.717. A busca textual integral não identifica uma linha que explique exatamente8.717.',
  'Retificação ou reconciliação das8.717 por titularidade/competência e eventual entrega do plano, com data. Contraprova exata não remove o ponto anual.'),
 '11992680000193': ('proposed_temporal',
  'Nota20p95–96 e DMPL2025p12 sustentam284.014.325ON integralizadas, sem emissão/cancelamento anual. Tesouraria2.690.749−1.798.882=891.867. Próprio989504v1 identifica CNPJ da emissora e891.867 no início/fim, nenhuma operação emtodo dezembro. Autorização350milhões não é emitida; concessão de plano não é transferência.',
  'Proposta em temporal_ready_proposals.json para registro/reexecução central. Documentos suficientes para30–31/12; não exigir histórico irrelevante de2026.'),
 '33113309000147': ('proposed_temporal',
  'DFP155901v3; DMPL2025 e nota16 sustentam81.836.375ON sem emissão2025. Próprio990578v1 reconcilia3.282.920+230.000−136.490=3.376.430 próprias, com compra30.000 em30/12, já incluída no fechamento, e nenhum movimento31/12. Nota anual confirma saldo; sinal de baixas na tabela anual é apresentação deficiente, não alterado silenciosamente.',
  'Proposta em temporal_ready_proposals.json; preço30/12 inclui operações daquele pregão, não exigir que todo negócio anteceda o início do dia. Registro/reexecução central.'),
 '61856571000117': ('proposed_temporal',
  'DFP155069v1 nota23p58 diz explicitamente não houve movimentação dequantidade2025/2024. Quadro em unidades:103.862.768ON,28.657.819PN classeA, próprias0 ambas. DMPL integral apenas resultados/reservas/dividendos; CFF−2.730.560MIL reconcilia integralmente. AjusteFCO197MIL pagamento baseado em ações não é convertido em quantidade; nota28p65 exclui instrumentos conversíveis. Nota usa milhares arredondados, quadro fornece exatos.',
  'PropostasON/PN em temporal_ready_proposals.json; a classePN modelada corresponde ao total da única preferencialA declarada, sem rateio ou preço deUNIT. Registro/reexecução central.'),
}
attempts = []
for path in sorted((OUT / 'sources').glob('*.json')):
    if path.name.endswith('_pages.json'): continue
    row = load(path)
    attempts.append({'metadata_file': path.relative_to(ROOT).as_posix(), **row})
events = []
for name in ['temporal_original_proposals','temporal_ready_proposals','temporal_additional_proposals','pgmn_price_quantity_proposal']:
    for row in load(OUT / (name + '.json'))['events']: events.append({'proposal_file': name + '.json', **row})
counter = [load(OUT / x) for x in ['quantity_counterevidence.json','new_quantity_counterevidence.json']]

records = []
class_rows = []
for cid in original + new:
    c = companies[cid]
    status, finding, needed = facts[cid]
    src = annual.get(cid) or coverage[cid]
    classes = []
    for s in c['market']['classes']:
        price = s.get('price_evidence') or {}
        point = {'class_id': s['class_id'], 'kind': s['kind'], 'ticker': s.get('ticker'), 'issued': str(s.get('issued')),
                 'treasury': str(s.get('treasury')), 'outstanding': str(int(s['issued']) - int(s['treasury'])) if s.get('issued') is not None and s.get('treasury') is not None else None,
                 'position_date': s.get('position_date'), 'quantity_source': s.get('quantity_source'),
                 'quantity_location': s.get('quantity_location'), 'precision': s.get('precision'),
                 'price': s.get('price'), 'currency': s.get('currency'), 'price_date': s.get('price_date'),
                 'adjusted': s.get('adjusted'), 'price_source': s.get('price_source'),
                 'price_collected_at': price.get('collected_at'), 'price_requested_date': price.get('requested_date'),
                 'adjustment_basis': price.get('adjustment_basis'), 'split_factor_after_quote': price.get('split_factor_after_quote'),
                 'price_snapshot': price.get('snapshot'), 'price_snapshot_sha256': price.get('snapshot_sha256'),
                 'reconciliation_interval': sorted({s.get('price_date'), s.get('position_date')} - {None})}
        classes.append(point)
        class_rows.append({'run_id': baseline['id'], 'scenario': baseline['scenario'], 'cnpj': cid, 'name': c['name'],
                           'document_id': c['document']['ID_DOC'], 'reference': c['document']['DT_REFER'],
                           'version': c['document']['VERSAO'], 'research_status': status, **{k: v for k, v in point.items() if k != 'reconciliation_interval'},
                           'interval': ' / '.join(point['reconciliation_interval']), 'finding': finding, 'specific_information_needed': needed})
    proposal = [e for e in events if e['cnpj'] == cid]
    proposed_flow = replay.get(cid, {}).get('after')
    if cid == '00242184000104':
        proposed_flow = load(ROOT / 'docs/evidencias/etapa9/coverage/armac_fco_conflict_verification.json')['after']
    if cid == '52017473000103': proposed_flow = {'fcf': None, 'status': 'mixed_scope_under_independent_accounting_review',
        'dossier': 'docs/evidencias/etapa9/coverage/azte_mixed_scope_dossier.json'}
    records.append({'cnpj': cid, 'name': c['name'], 'group': 'original_ten' if cid in original else 'new_fcf_candidates',
                    'baseline_run': baseline['id'], 'annual_document': c['document'], 'statement': c['statement'],
                    'baseline_flow': {k: c['flow'].get(k) for k in ['fco','capex','fcf','period','status','issues']},
                    'accounting_proposal_replay_not_production': proposed_flow, 'annual_physical_source': src,
                    'classes': classes, 'baseline_market_checks': c['market']['checks'], 'research_status': status,
                    'finding': finding, 'specific_information_needed': needed,
                    'new_source_attempts': [a for a in attempts if a['cnpj'] == cid],
                    'proposal_files': sorted({p['proposal_file'] for p in proposal}),
                    'capital_proposals': [r for file in counter for r in file.get('capital', []) if r['cnpj'] == cid],
                    'not_production_result': True})

latest_review = load(OUT / 'latest_b3/review.json')
latest_companies = {c['cnpj']: c for c in latest['companies']}
latest_classes = []
for r in latest_review['rows']:
    c = latest_companies[r['cnpj']]
    for s in c['market']['classes']:
        p = s.get('price_evidence') or {}
        latest_classes.append({'run_id': latest['id'], 'scenario': latest['scenario'], 'requested_date': latest['as_of'],
            'cnpj': c['cnpj'], 'name': c['name'], 'document_id': c['document']['ID_DOC'], 'reference': c['document']['DT_REFER'],
            'version': c['document']['VERSAO'], 'fcf': c['flow'].get('fcf'), 'class_id': s['class_id'], 'ticker': s.get('ticker'),
            'issued': s.get('issued'), 'treasury': s.get('treasury'), 'outstanding': int(s['issued'])-int(s['treasury']),
            'quantity_source': s.get('quantity_source'), 'quantity_location': s.get('quantity_location'), 'position_date': s.get('position_date'),
            'price': s.get('price'), 'currency': s.get('currency'), 'price_date': s.get('price_date'), 'adjusted': s.get('adjusted'),
            'price_source': s.get('price_source'), 'price_collected_at': p.get('collected_at'), 'adjustment_basis': p.get('adjustment_basis'),
            'interval': ' / '.join(sorted({s.get('position_date'), s.get('price_date')} - {None})),
            'auxiliary_source_status': r['status'], 'capital_stock_label_not_effective_date': r.get('capital_stock_composition'),
            'specific_information_needed': r['missing']})

def write_csv(name, rows):
    with (OUT / name).open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter=';'); writer.writeheader(); writer.writerows(rows)
write_csv('individual_current_classes.csv', class_rows)
write_csv('individual_latest_classes.csv', latest_classes)
statuses = Counter(r['research_status'] for r in records)
result = {'built_at': datetime.now(timezone.utc).isoformat(), 'baseline_current_run': baseline['id'], 'baseline_latest_run': latest['id'],
          'scope': 'research_proposals_only_no_active_registration_no_production_processing',
          'baseline_counts': {'fcf': baseline['fcf_available'], 'capitalizations': baseline['market_complete'], 'yields': baseline['calculated']},
          'companies_reviewed': len(records), 'status_counts': dict(statuses), 'source_status_counts': dict(Counter(a['status'] for a in attempts)),
          'new_source_attempts': attempts, 'findings': records,
          'latest_auxiliary_research': {'companies': len(latest_review['rows']), 'class_rows': len(latest_classes),
              'sources_reused': latest_review['sources_reused'], 'new_network_attempts': latest_review['new_network_attempts'],
              'status_counts': latest_review['status_counts'], 'position_date_counts': dict(Counter(r['position_date'] for r in latest_classes)),
              'price_date_counts': dict(Counter(r['price_date'] for r in latest_classes)), 'new_yields_asserted': 0,
              'detail': 'latest_b3/review.json', 'classes': 'individual_latest_classes.csv'}}
(OUT / 'findings.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')

def number(value):
    return 'ausente/bloqueado' if value is None else f'{value:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
lines = ['# Conciliação de capital e eventos — etapa9', '',
 f'Base retrospectiva preservada: `{baseline["id"]}`; último fechamento preservado: `{latest["id"]}`. Este dossiê é pesquisa e proposta para registro central; não contém processamento de produção nem afirma novos yields.', '',
 f'A base traz {baseline["fcf_available"]} FCFs, {baseline["market_complete"]} capitalizações e {baseline["calculated"]} yields. Dez companhias originais foram relidas em documentos anuais completos; nove candidatas contábeis adicionais foram investigadas. Romi, Dohler e Mundial são tratadas separadamente em `../coverage/`.', '',
 '## Propostas e contraprovas entregues', '',
 '- `temporal_original_proposals.json`: AZTE e Lupatech, cada umaON/30–31/12. A revisão independente do numeradorAZTE continua necessária.',
 '- `temporal_ready_proposals.json`: QualicorpON, ValidON eComgásON/PN.',
 '- `temporal_additional_proposals.json`: MetalfrioON eCEEE-DON/PN. Boletim primárioMetalfrio comprova subscrição e pagamento anteriores ao corte.',
 '- `pgmn_price_quantity_proposal.json`: revisão especialPGMN sobre ações já emitidas versus direitos/recibos; não equivale a aprovação metodológica irrestrita.',
 '- `quantity_counterevidence.json` e `new_quantity_counterevidence.json`: oito pontos exatos para seteCNPJs, conservando fontes simultâneas e conflitos. Nenhum override que apague contraprova.', '',
 'As simulações `temporal_simulation.json` e `additional_simulation.json` validam o formato, os hashes físicos e a aritmética do mercado sem gravar ativos; o responsável central decide a suficiência documental e executa os cenários. Não se trata de teste de produção nem meta de yields.', '',
 '## Regra aplicada', '',
 'Uma representação anual completa pode resolver o intervalo real quando DMPL, notas, quadro em unidades e atos contemporâneos cobrem emitidas e próprias. Zero declarado, saldo monetário igual, aprovação de programa e resposta vazia não bastam isoladamente. O escopo é cada classe e30–31/12/2025, sem exigir eventos de2026 que não alterem esse cálculo. Datas de aprovação, divulgação, pagamento e crédito permanecem distintas. Eventos de31/12 impedem usar automaticamente o estoquefinal com preço30/12.', '',
 'Os preços históricos preservados usam fechamentoBRL de30/12/2025, sem dividendos ajustados, reconstrução à data de negociação e fatores de split individualizados no snapshot. São cotações históricas coletadas posteriormente, nunca cotações atuais. Valores binários do provedor não são arredondados para fabricar compatibilidade.', '',
 '## Revisão individual', '']
for r in records:
    d = r['annual_document']; f = r['baseline_flow']; src = r['annual_physical_source']
    lines += [f'### {r["name"]} — {r["cnpj"]}', '',
      f'DFP selecionada **{d["ID_DOC"]} v{d["VERSAO"]}**, referência **{d["DT_REFER"]}**, exercício **{d.get("exercise")}**, demonstração `{r["statement"]}`. FCO baseR$ {number(f["fco"])}, CAPEX baseR$ {number(f["capex"])}, FCF baseR$ {number(f["fcf"])}. Estes são componentes da execução de origem; revisão contábil/reexecução central pode justificar alteração.', '',
      f'Fonte anual física: [{Path(src["file"]).name}]({src["file"]}); SHA256 `{src["sha256"]}`. [URL primária]({src["url"]}). ' + ('É anualIPE complementar, associada por companhia/exercício, sem fingir ser o arquivo daDFP selecionada.' if src.get('source_type') == 'preserved_complementary_primary_annual_IPE' else 'Arquivo nativo do documento selecionado, com pacote/membro identificados no manifesto.'), '',
      '| Classe/ativo | Emitidas | Próprias | Líquidas | Posição | PreçoBRL | Pregão | Coleta |',
      '|---|---:|---:|---:|---|---:|---|---|']
    for s in r['classes']:
        lines.append(f'| {s["class_id"]}/{s["ticker"]} | {s["issued"]} | {s["treasury"]} | {s["outstanding"]} | {s["position_date"]} | {s["price"]} | {s["price_date"]} | {s["price_collected_at"]} |')
    lines += ['', f'**Achado ({r["research_status"]}):** {r["finding"]}', '', f'**Conclusão/requisito exato:** {r["specific_information_needed"]}', '']
    if r['new_source_attempts']:
        lines += ['Tentativas primárias específicas novas:', '']
        for a in r['new_source_attempts']:
            seq = a['ipe']['Link_Download'].split('numSequencia=')[-1].split('&')[0]
            lines.append(f'- IPE{seq} v{a["ipe"]["Versao"]}: referência{a["ipe"]["Data_Referencia"]}, divulgação{a["ipe"]["Data_Entrega"]}; **{a["status"]}**; [origem]({a["url"]}); registro`{a["metadata_file"]}`. ' + (f'Arquivo`{a["file"]}`, SHA256`{a["sha256"]}`.' if a.get('file') else 'Bytes/respostas e hashes de cada tentativa preservados no registro; falha de entrega não é prova de ausência de evento.'))
        lines += ['']
lines += ['## Último fechamento:84 companhias', '',
 f'Data solicitada da base: **{latest["as_of"]}**. Todas as99 classes do quarteto usam **pregão13/11/2026**. A coleta de cada preço está em `individual_latest_classes.csv`; as novas consultas auxiliaresB3 foram coletadas em15/11, e as74fontes anteriores mantêm suas datas originais de13/11. Consultar uma fonte em15/11 não torna sua composição acionária vigente em15/11.', '',
 'A coletaB3 fez93tentativas novas limitadas, reutilizou74arquivos preservados comhash, e retornou83fontes auxiliares parciais e1divergência cadastral. `latest_b3/review.json` contém URL, bytes, hash, data de coleta e interpretação porCNPJ; `individual_latest_classes.csv` contém as99classes com anual,FCF, quantidades, fonte, preço e intervalo. Não foram afirmados novos yields deste cenário.', '',
 'Posições documentadas:48classes em31/12/2025,45em30/09/2026,2em30/06/2026 e1cada em17/12/2025,31/03/2026,28/02/2026 e30/10/2026. Falta provar emitidas e próprias no intervalo entre esse ponto e13/11. As linhas de tesourariaB3 são percentuais arredondados, não contagens; a data do título de capital costuma ser aprovação, e informationReceived é recebimento, não vigência.', '',
 'TUPY: B3 retorna CVM6343/nome/ISIN compatíveis, mas CNPJ84.683.374/0003-00 versus cadastro84.683.374/0001-49. Pode ser filial do mesmo grupo cadastral; a fonte não foi associada automaticamente sem comprovação. O resultado histórico e identidadeFCA não são removidos por esse retorno.', '',
 'Automob é a oportunidade temporal mais próxima: posição30/10/2026,37.886.057ON/próprias0, preço13/11. Ainda falta ponte documental dos14dias; B3 com rótulo25/04/2025 e percentual0,00% não a fornece. Para as45classes com posição30/09, o ledger mensal deoutubro mais evolução até13/11, ou representação primária equivalente de escopo completo, é informação específica adicional; o ano nominal de umFRE não resolve isso.', '',
 '## Limitações e integridade', '',
 'Conflitos de mesma data são requisitos financeiros/documentais legítimos, não corrigidos por tolerância. Livro de controlada/titularEletrobras associado à emissora é problema de escopo de evidência; as fontes foram retiradas apenas da conclusão positiva, preservando os arquivos. CampoB3 de aprovação/percentual insuficiente é limitação da fonte. Alterar um booleano de revisão seria erro de implementação se não representar a conclusão delimitada por documento/classe/intervalo.', '',
 'A frente documental não alterou config, bundle ativo, pointers, documentos históricos ou relatórios globais; não executou cenários de produção. Todos os registros propostos são novos. Uma correção subsequente, solicitada pelo responsável central, alterou somente o parser `src/fcf/cvm_capital.py` e o novo `tests/test_capital9_xml.py` para reconhecer pacotes DFP antigos com envelope e ZIP interno, preservando identidade, unidade e seis contagens. O diagnóstico e seus21 testes pertinentes estão em `LEGACY_XML.md` e `legacy_xml_verification.json`. `findings.json` preserva a execução de origem e fonte real de cada anual, inclusiveIPE complementar. As imagens em `pages/manifest.json` e `pages/additional_manifest.json` são renderizações ligadas porhash aoPDF integral, sem editarPDF. Fontes grandes podem ser excluídas do pacote compacto desde que suas referências, URLs e hashes sejam preservados; nenhuma exclusão de arquivo do projeto foi feita.', '']
(OUT / 'RESEARCH.md').write_text('\n'.join(lines), encoding='utf-8')
print(json.dumps({'companies': len(records), 'current_class_rows': len(class_rows), 'latest_class_rows': len(latest_classes),
                  'source_status_counts': result['source_status_counts'], 'status_counts': dict(statuses)}, ensure_ascii=True))
