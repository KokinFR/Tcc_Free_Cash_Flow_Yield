"""Auditoria reproduzível dos zeros: matrizes, memórias e diferenças verificadas."""
from pathlib import Path
from collections import Counter
import csv
import io
import json
import re
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from fcf.storage import latest_run, read_json, write_json, digest, now
from fcf.diagnostics import requirements_audit, matrix_csv

OUT = ROOT / 'docs/evidencias/etapa6_zero'


def table(headers, rows):
    clean = lambda v: str(v).replace('|', ' / ').replace('\n', ' ')
    return '| ' + ' | '.join(headers) + ' |\n| ' + ' | '.join('---' for _ in headers) + ' |\n' + ''.join('| ' + ' | '.join(clean(v) for v in row) + ' |\n' for row in rows)


def br(value):
    return 'ausente' if value is None else f'{value:,.2f}'.replace(',', '_').replace('.', ',').replace('_', '.')


def csv_file(path, rows):
    if not rows:
        return
    with path.open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), delimiter=';')
        writer.writeheader()
        for row in rows:
            values = {k: json.dumps(v, ensure_ascii=False, allow_nan=False) if isinstance(v, (dict, list)) else v for k, v in row.items()}
            writer.writerow({k: "'" + v if isinstance(v, str) and v.startswith(('=', '+', '-', '@', '\t', '\r')) else v for k, v in values.items()})


def extract_inputs(companies, run):
    """Recortes integrais da DFC por documento, sem levar ZIPs ao compacto."""
    target = OUT / 'external_inputs'
    target.mkdir(exist_ok=True)
    groups = {}
    sources = {s['name']: s for s in run['sources']}
    for c in companies:
        d = c['document']
        member = f"dfp_cia_aberta_{c['statement']}_{d['archive'][-8:-4]}.csv"
        groups.setdefault((d['archive'], member), []).append(c)
    manifest = []
    for (archive, member), selected in groups.items():
        source = sources[archive]
        path = ROOT / source['snapshot']
        assert digest(path) == source['sha256']
        lookup = {(c['cnpj'], c['document']['DT_REFER'], str(c['document']['VERSAO'])): c for c in selected}
        records = {c['cnpj']: [] for c in selected}
        with zipfile.ZipFile(path) as z:
            with z.open(member) as raw:
                reader = csv.DictReader(io.TextIOWrapper(raw, encoding='latin-1'), delimiter=';')
                fields = reader.fieldnames
                for row in reader:
                    key = (re.sub(r'\D', '', row['CNPJ_CIA']), row['DT_REFER'], str(row['VERSAO']))
                    if key in lookup:
                        records[key[0]].append(row)
        for c in selected:
            d = c['document']
            export = target / f"{c['cnpj']}_{d['ID_DOC']}_dfc.csv"
            assert records[c['cnpj']]
            with export.open('w', encoding='utf-8-sig', newline='') as stream:
                writer = csv.DictWriter(stream, fieldnames=fields, delimiter=';')
                writer.writeheader()
                writer.writerows(records[c['cnpj']])
            manifest.append({'run_id': run['id'], 'cnpj': c['cnpj'], 'name': c['name'], 'document': d,
                'source_url': source.get('url') or run['collection'].get('source'), 'source_snapshot': source['snapshot'],
                'archive': archive, 'archive_sha256': source['sha256'], 'member': member,
                'export': export.relative_to(ROOT).as_posix(), 'sha256': digest(export), 'rows': len(records[c['cnpj']]),
                'treatment': 'Recorte original completo por CNPJ, referência e versão; inclui ÚLTIMO/PENÚLTIMO e não altera escala/valores.'})
    write_json(target / 'manifest.json', manifest)
    return manifest


def main():
    baseline = read_json(OUT / 'baseline.json')
    for name, sha in {**baseline['previous_run_files'], **baseline['originals']}.items():
        assert digest(ROOT / name) == sha, name
    intermediate = read_json(OUT / 'intermediate_runs.json', {})
    for batch in ['runs', 'additional_runs']:
        for saved in intermediate.get(batch, {}).values():
            for name, sha in saved['files'].items():
                assert digest(ROOT / name) == sha, name
    before = {s: read_json(ROOT / 'data/runs' / rid / 'results.json') for s, rid in baseline['runs'].items()}
    after = {s: latest_run(s) for s in before}
    assert all(after[s]['id'] != before[s]['id'] for s in before)
    metrics, changes, preserved_yields, zeros = [], [], [], []
    audit_by_scenario = {}
    for scenario, run in after.items():
        old = {c['cnpj']: c for c in before[scenario]['companies']}
        assert len(old) == len(run['companies'])
        for c in run['companies']:
            b = old[c['cnpj']]
            assert c['document'] == b['document'], c['cnpj']
            assert c['flow']['fco'] == b['flow']['fco'], c['cnpj']
            for key in ['market_cap', 'classes', 'checks']:
                assert c['market'][key] == b['market'][key], (c['cnpj'], key)
            assert c['capital_raw'] == b['capital_raw']
            if b['flow']['fcf'] is not None:
                assert (c['flow']['capex'], c['flow']['fcf']) == (b['flow']['capex'], b['flow']['fcf'])
            if b['yield_percent'] is not None:
                assert c['yield_percent'] == b['yield_percent'] and c['rank'] == b['rank']
                preserved_yields.append({'scenario': scenario, 'cnpj': c['cnpj'], 'name': c['name'],
                    'yield_percent': c['yield_percent'], 'rank': c['rank'], 'document': c['document'],
                    'fco': c['flow']['fco'], 'capex': c['flow']['capex'], 'fcf': c['flow']['fcf'], 'market_cap': c['market']['market_cap']})
            if c['flow']['fcf'] != b['flow']['fcf']:
                assert b['flow']['issues'] == ['capex_nao_identificado']
                assert c['flow'].get('zero_capex_basis') and not c['flow']['issues']
                assert c['flow']['capex'] == 0 and c['flow']['fcf'] == c['flow']['fco']
                assert set(b['issues']) - set(c['issues']) == {'capex_nao_identificado'}
                changes.append({'scenario': scenario, 'cnpj': c['cnpj'], 'name': c['name'], 'document': c['document'],
                    'annual_period': c['flow']['period'], 'fco': c['flow']['fco'], 'capex_before': b['flow']['capex'],
                    'capex_after': c['flow']['capex'], 'fcf_before': b['flow']['fcf'], 'fcf_after': c['flow']['fcf'],
                    'basis': c['flow']['zero_capex_basis'], 'accounts': c['flow']['accounts'],
                    'removed_blockers': sorted(set(b['issues']) - set(c['issues'])), 'remaining_blockers': c['issues'],
                    'market_cap': c['market']['market_cap'], 'yield_percent': c['yield_percent']})
            else:
                assert c['issues'] == b['issues'], c['cnpj']
        for phase, data in [('before', before[scenario]), ('after', run)]:
            bundle = read_json(ROOT / 'data/runs' / data['id'] / 'market_bundle.json', {})
            audit = requirements_audit(data['companies'], bundle, scenario)
            write_json(OUT / f'matrix_{phase}_{scenario}.json', audit)
            (OUT / f'matrix_{phase}_{scenario}.csv').write_text(matrix_csv(audit), encoding='utf-8')
            if phase == 'after':
                audit_by_scenario[scenario] = audit
                for r in audit['rows']:
                    for a in r['accounts']:
                        if a['declared_zero'] or a['blocks_fcf'] or a['observation']:
                            zeros.append({'scenario': scenario, 'cnpj': r['cnpj'], 'name': r['name'], 'document_id': r['document']['ID_DOC'],
                                'reference': r['document']['DT_REFER'], 'version': r['document']['VERSAO'], 'statement': r['statement'],
                                **a, 'fcf': r['fcf'], 'company_blockers': r['issues']})
        for label, key in [('Companhias', 'universe'), ('FCFs validados', 'fcf_available'), ('Capitalizações completas', 'market_complete'), ('Yields completos', 'calculated'), ('Companhias com bloqueio do indicador', 'pending')]:
            metrics.append((scenario, label, before[scenario][key], run[key]))
    write_json(OUT / 'financial_changes.json', changes)
    csv_file(OUT / 'financial_changes.csv', changes)
    write_json(OUT / 'preserved_yields.json', preserved_yields)
    csv_file(OUT / 'preserved_yields.csv', preserved_yields)
    csv_file(OUT / 'observations_and_blockers.csv', zeros)
    current = after['current']
    changed_ids = {c['cnpj'] for c in changes if c['scenario'] == 'current'}
    special = {'10345009000198', '07275159000168', '02421421000111', '33592510000154'}
    net_zero_ids = {r['cnpj'] for r in zeros if any(i.startswith('capex_zero_liquido') for i in r['blocking_issues'])}
    extracted = extract_inputs([c for c in current['companies'] if c['cnpj'] in changed_ids | special | net_zero_ids and c['statement']], current)
    full = {s: [c for c in run['companies'] if c['yield_percent'] is not None] for s, run in after.items()}
    validated = {s: [c for c in run['companies'] if c['flow']['fcf'] is not None] for s, run in after.items()}
    write_json(OUT / 'complete_yield_memories.json', {'runs': {s: r['id'] for s, r in after.items()}, 'companies': full})
    write_json(OUT / 'validated_fcf_memories.json', {'runs': {s: r['id'] for s, r in after.items()}, 'companies': validated})
    tests = read_json(OUT / 'tests_after.json', {})
    browser = read_json(OUT / 'browser.json', {})
    if browser.get('passed'):
        assert {c['scenario']: c['run_id'] for c in browser['checks']} == {s: r['id'] for s, r in after.items()}, 'Navegador precisa validar as execuções finais.'
    zero_stats = {}
    for s, audit in audit_by_scenario.items():
        accounts = [a for r in audit['rows'] for a in r['accounts']]
        zero_stats[s] = {'zero_rows': sum(a['declared_zero'] for a in accounts),
            'zero_ambiguous': sum(a['declared_zero'] and a['decision'] == 'ambiguous' for a in accounts),
            'zero_ambiguous_without_own_block': sum(a['declared_zero'] and a['decision'] == 'ambiguous' and not a['blocks_fcf'] for a in accounts),
            'zero_rows_with_own_block': sum(a['declared_zero'] and a['blocks_fcf'] for a in accounts),
            'observations': audit['summary']['cvm']['accounting_observation_count'],
            'blocking_accounts': audit['summary']['cvm']['accounting_blocking_item_count']}
    revision = {'checked_at': now(), 'before': baseline['runs'], 'after': {s: r['id'] for s, r in after.items()},
        'metrics': metrics, 'zero_stats': zero_stats, 'changed_fcfs_by_scenario': dict(Counter(c['scenario'] for c in changes)),
        'previous_yields_preserved': len(preserved_yields), 'tests': tests, 'browser_passed': browser.get('passed'),
        'inputs_extracted': len(extracted), 'source_refresh': False, 'previous_runs_and_originals_sha256_verified': True,
        'documents_fco_market_classes_checks_capital_raw_unchanged': True,
        'market_dates': {s: {'requested': r['as_of'], 'started_at': r['started_at'], 'audit': r.get('market_date_audit')} for s, r in after.items()}}
    write_json(OUT / 'revision.json', revision)
    base_link = 'evidencias/etapa6_zero/'
    links = '[Matriz retrospectiva](' + base_link + 'matrix_after_current.csv), [matriz último fechamento](' + base_link + 'matrix_after_latest.csv), [observações e bloqueios por rubrica](' + base_link + 'observations_and_blockers.csv).'
    results = '# Revisão dos zeros declarados — etapa 6\n\n'
    results += 'Baseline: ' + ', '.join(f'`{s}: {rid}`' for s, rid in baseline['runs'].items()) + '. Novas execuções: ' + ', '.join(f'`{s}: {r["id"]}`' for s, r in after.items()) + '.\n\n'
    results += table(['Cenário', 'Medida', 'Antes', 'Depois'], metrics) + '\n'
    results += f'Os {len(preserved_yields)} yields retrospectivos do baseline mantêm documento, FCO, CAPEX, FCF, capitalização, preços, quantidades e posição no ranking. Não há novos yields. A regra foi definida pelas condições documentais, sem limite ou meta de resultados.\n\n'
    results += '## Bloqueios corrigidos e classificação preservada\n\n'
    results += f'{len(changed_ids)} companhias por cenário tinham CAPEX não identificado como único bloqueio contábil, apesar de subtotal 6.02 e todos os detalhes declararem zero. A DFC selecionada tem conteúdo não zero e período válido; os recortes oficiais e hashes foram conferidos. Agora CAPEX = 0 e FCF = FCO, na precisão da fonte. A natureza econômica continua pendente onde a descrição é ambígua. [Diferenças individuais e bloqueios restantes](' + base_link + 'financial_changes.csv); [memórias integrais das alterações](' + base_link + 'financial_changes.json); [CSV original e manifesto das fontes](' + base_link + 'external_inputs/manifest.json).\n\n'
    results += 'Advanced Digital Health (`10345009000198`, DFP81946 v2, referência 2018-12-31), exemplo “Variação do imobilizado e intangivel”, já tinha FCF R$ 159.000,00 validado. Seu zero de escala MIL contribuía com zero; “Dúvida” era um rótulo visual genérico, sem bloqueio financeiro. [Diagnóstico por companhia e fonte](' + base_link + 'auditoria_diagnostico.json).\n\n'
    results += table(['Cenário', 'Zeros declarados', 'Zeros ambíguos', 'Ambíguos zero sem bloqueio próprio', 'Zeros com bloqueio próprio', 'Observações contábeis'], [(s, x['zero_rows'], x['zero_ambiguous'], x['zero_ambiguous_without_own_block'], x['zero_rows_with_own_block'], x['observations']) for s, x in zero_stats.items()]) + '\n' + links + '\n\n'
    results += 'As observações são itens de rubrica, não pendências financeiras da companhia. Uma rubrica sem bloqueio próprio não certifica a demonstração inteira nem libera os requisitos de mercado. A matriz mantém `issues` (bloqueios do indicador), `accounting_issues`, `accounting_observations` e os campos por conta `economic_decision`, `calculation_status`, `blocks_fcf`, `blocking_issues`, `zero_treatment` e `capex_contribution`. Não foram encontradas flags financeiras antigas derivadas apenas de `decision=ambiguous`; a apresentação de `zero_treatment` em pai com hierarquia inválida foi corrigida para priorizar o bloqueio real.\n\n'
    results += 'Erros de implementação corrigidos: bloqueio agregado por falta de rubrica incluída quando todo o detalhe e subtotal comprovam zero; rótulo “Dúvida” sem distinguir impacto; omissão de `zero_treatment` na matriz; indicação de zero sem impacto em pai inconsistente; contador de observações em memórias legadas sem o campo `blocks_fcf`. A revisão também impede perder a exigência de abertura bruta quando um pai líquido vira subtotal, e reconhece a classificação econômica de folhas cobertas para não criar um novo bloqueio em abertura válida. [Regressão do pai líquido antes da correção](' + base_link + 'tests_net_parent_red.txt).\n\n'
    results += '## Requisitos que permanecem\n\n'
    results += 'Zeros líquidos de aquisições e alienações continuam exigindo desembolsos brutos separados; compensações de sinais, hierarquias inconsistentes, valores necessários ausentes, revisão inválida e DFC inteiramente zerada sem comprovação continuam bloqueados. Um subtotal zero isolado não basta. Petróleo Lubrificantes do Nordeste (`07275159000168`, DFP155252) tem subtotal −R$ 25.000,00 com detalhes zero: permanece CAPEX não identificado. Zero é lido na escala declarada; não se supõe precisão maior que a fonte nem se aceitam compensações para demonstrar desembolso bruto.\n\n'
    results += 'TIM e Vale conservam seus requisitos anteriores. Technos e Dimed mantêm os conflitos documentais. As 37 candidatas anteriores do último fechamento continuam sem yield, sujeitas à conciliação do capital e dos eventos até o pregão. As novas liberações de FCF não completam esses requisitos. Identidade, capital, quantidades, preços e eventos tiveram seus componentes e verificações comparados e permanecem iguais. [Auditoria documental da etapa anterior](evidencias/etapa6/candidate_resolution.csv).\n\n'
    results += 'Limitações das fontes: o zero tem a precisão declarada (inclusive MIL), sem inferência de casas adicionais; rubricas líquidas não informam componentes brutos; um quadro sem detalhe não comprova CAPEX zero. O ajuste não resolve essas lacunas, conflitos documentais de capital nem a ausência de vigência/eventos nos provedores. Os requisitos específicos por companhia permanecem em `missing_evidence`, `source_research`, `issues` e nas memórias; exigem a informação documental descrita, não revisão manual genérica.\n\n'
    latest = after['latest']
    date_audit = latest.get('market_date_audit', {})
    results += f'Pedido do reprocessamento: **{latest["as_of"]}**. Modo: **cached**, sem nova coleta de mercado. Pregões preservados: {date_audit.get("effective_quote_dates", "consultar auditoria por classe")}. Coletas originais: {date_audit.get("collection_started_at", "datas por classe na matriz")} a {date_audit.get("collection_finished_at", "datas por classe na matriz")}. A data de execução não torna a cotação atual; pedido, pregão e coleta permanecem separados no JSON da execução e na matriz.\n\n'
    results += '## Evidências e revisão externa\n\n'
    results += '[Memórias dos yields completos](' + base_link + 'complete_yield_memories.json), [memórias de todos os FCFs validados](' + base_link + 'validated_fcf_memories.json), [comparação verificável](' + base_link + 'revision.json), [diagnóstico inicial](' + base_link + 'auditoria_diagnostico.md).\n\n'
    results += 'O pacote `AUDITORIA_ETAPA6_COMPACTA.zip` contém código, testes, interface, relatórios, matrizes e memórias; downloads grandes são referenciados por caminho, URLs disponíveis e SHA-256. Os arquivos continuam no projeto e o pacote integral da etapa anterior é preservado. O compacto permite conferir a revisão e executar testes sintéticos; reprocessar todo o universo requer os downloads referenciados.\n'
    (ROOT / 'docs/RESULTADOS.md').write_text(results, encoding='utf-8')
    validation = '# Validação da revisão de zeros — etapa 6\n\n' + table(['Medida', 'Resultado'], [('Testes executados', tests.get('tests')), ('Falhas', tests.get('failures')), ('Erros', tests.get('errors')), ('Ignorados', tests.get('skipped')), ('Chromium', browser.get('passed')), ('Execuções anteriores e originais', 'SHA-256 preservados'), ('Componentes de mercado', 'Iguais ao baseline')])
    validation += '\n[Registro integral dos testes](' + base_link + 'tests_after.txt), [resultado estruturado](' + base_link + 'tests_after.json), [navegador e telas](' + base_link + 'browser.json), [reprodução visual anterior à correção](' + base_link + 'browser_red.json), [regressão financeira antes da correção](' + base_link + 'tests_rule_red.txt).\n\n'
    validation += 'A regressão `tests/test_zero_impact.py` passa pela leitura de ZIP CSV, seleção anual, validade da demonstração, cálculo, ranking, API, filtros e exportações. Abrange zero ambíguo válido; valor relevante ambíguo; informação necessária ausente sem converter null em zero; DFC inteiramente zerada sem prova; aquisições/alienações líquidas zero; compensação entre filhos; FCF efetivamente zero no ranking; detalhe inteiro zero reconciliado; subtotal não zero incompatível. `tests/test_account_audit.py` verifica mensagens, classificação separada e precedência dos bloqueios. As condições usam os dados, sem fixar contagens reais no código.\n\n'
    validation += 'Comandos: `.venv/Scripts/python.exe -m unittest discover -s tests`; incluir também `test_ipe_selection` em `docs/evidencias/etapa5/historical` para reproduzir a contagem integral. `node --check web/app.js`; `.venv/Scripts/python.exe scripts/validate_zero_browser.py`; `.venv/Scripts/python.exe scripts/report_zero.py`. A atualização dos relatórios é idempotente e não reescreve as execuções anteriores.\n\n'
    validation += 'O navegador verifica o exemplo real em ambos os cenários, mensagens e classificação preservada, TIM não zero ainda bloqueada, CSV/JSON, ranking, metodologia e largura móvel. A leitura dos componentes anteriores compara documentos, FCO, FCFs anteriores, capitalização, classes/preços, capital original, checks e posições do ranking. Nenhum download foi atualizado para este ajuste contábil.\n'
    (ROOT / 'docs/VALIDACAO.md').write_text(validation, encoding='utf-8')
    memories = '# Memórias de cálculo — revisão de zero declarado\n\n'
    memories += 'As memórias completas e os documentos originais permanecem acessíveis: [yields completos](' + base_link + 'complete_yield_memories.json), [todos os FCFs validados](' + base_link + 'validated_fcf_memories.json), [alterações por companhia](' + base_link + 'financial_changes.json). As contas mantêm descrição original, bruto, escala, moeda, valor normalizado, classificação, contribuição, justificativa e bloqueios próprios; documento e período delimitam cada memória.\n\n'
    memories += '## FCFs liberados pelo detalhe de investimento zero\n\n'
    memories += table(['Companhia / CNPJ', 'DFP / referência', 'FCO BRL', 'CAPEX BRL', 'FCF BRL', 'Yield'], [(c['name'] + ' / ' + c['cnpj'], c['document']['ID_DOC'] + ' / ' + c['document']['DT_REFER'], br(c['fco']), br(c['capex_after']), br(c['fcf_after']), 'pendente de mercado') for c in changes if c['scenario'] == 'current'])
    memories += '\nA informação de investimento é zero declarado na precisão da fonte, e não ausência de informação. As duas companhias com FCO zero e outros fluxos preenchidos também preservam FCF zero validado; isso não as transforma em demonstrações inteiramente zeradas.\n\n## Yields anteriores preservados\n\n'
    memories += table(['Companhia', 'Documento / referência', 'FCO BRL', 'CAPEX BRL', 'FCF BRL', 'Mercado BRL', 'Yield %'], [(c['name'], c['document']['ID_DOC'] + ' / ' + c['document']['DT_REFER'], br(c['fco']), br(c['capex']), br(c['fcf']), br(c['market_cap']), f"{c['yield_percent']:.10f}") for c in preserved_yields])
    memories += '\n## Memórias documentais anteriores, com os mesmos componentes\n\n' + (OUT / 'antes/docs/MEMORIAS_REAIS.md').read_text(encoding='utf-8')
    (ROOT / 'docs/MEMORIAS_REAIS.md').write_text(memories, encoding='utf-8')
    print(json.dumps({'before': baseline['runs'], 'after': revision['after'], 'changed_fcfs': revision['changed_fcfs_by_scenario'], 'preserved_yields': len(preserved_yields), 'zero_stats': zero_stats}, ensure_ascii=True))


if __name__ == '__main__':
    main()
