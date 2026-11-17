"""Consolida prova de preexistência, as 131 pendências e o cenário latest.

Somente leitura dos insumos. Cada execução cria um relatório novo.
"""
from pathlib import Path
from collections import Counter, defaultdict
from datetime import datetime, timezone
import difflib
import hashlib
import importlib.metadata
import json
import platform
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from fcf.storage import latest_run, read_json, write_json
from fcf.calculations import is_rankable
from report_methodology_integration import csv_file

OUT = ROOT/'docs/evidencias/estabilizacao'


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024*1024), b''):
            h.update(block)
    return h.hexdigest()


def tests(path):
    tree = ET.parse(path)
    nodes, bad, skipped = {}, {}, []
    for t in tree.iter('testcase'):
        key = t.get('classname')+'::'+t.get('name')
        nodes[key] = t
        f = t.find('failure')
        if f is None:
            f = t.find('error')
        if f is not None:
            bad[key] = {'kind': f.tag, 'message': f.get('message', ''), 'trace': f.text or ''}
        if t.find('skipped') is not None:
            skipped.append({'nodeid': key, 'reason': t.find('skipped').get('message')})
    return nodes, bad, skipped


def fixture_cause(node, message):
    if 'pypdfium2' in message and ('ModuleNotFound' in message or 'No module named' in message):
        return 'Dependência pypdfium2 ausente; instalador padrão e extra documents não a declaravam.', 'requirements.txt; pyproject.toml [documents]'
    if 'No such file or directory:' in message:
        missing = message.split('No such file or directory:', 1)[1].strip().strip("'\"")
        missing = missing.replace('\\\\', '/').replace('\\', '/')
        if '/docs/' in missing:
            missing = 'docs/'+missing.split('/docs/', 1)[1]
        return 'Fixture/evidência original ausente no checkout; rotina de leitura não tinha os bytes esperados.', missing
    fallbacks = {
        'test_capital_positions7': 'docs/evidencias/etapa7/capital/documented_proposals.json',
        'test_stage2_batch': 'docs/evidencias/etapa2/brapi_v2_raw_demo.json',
        'test_stage4_market': 'docs/evidencias/etapa4/market_identity_revee.json',
        'test_stage6_account_review': 'docs/evidencias/etapa6/baseline.json',
        'test_stage6_dates': 'docs/evidencias/etapa6/telebras_same_quote_position_fixture.json',
    }
    return ('read_json retornou None porque a fixture não existia; a indexação seguinte produziu TypeError.',
            next((p for key, p in fallbacks.items() if key in node), 'Ver traceback individual preservado'))


def notebook_report(folder):
    paths = [ROOT/'DRE DFP analise - dados CVM - FCF yield.ipynb',
             ROOT.parent/'Valuation_and_FCF/DRE DFP analise - dados CVM - FCF yield.ipynb']
    books, sources, descriptions = [], [], []
    for label, path in zip(('local_58', 'variant_60'), paths):
        book = json.loads(path.read_text(encoding='utf-8-sig'))
        data = path.read_bytes()
        with (folder/(label+'.ipynb')).open('xb') as f:
            f.write(data)
        text = '\n'.join('# CELL '+str(i)+'\n'+''.join(c.get('source', [])) for i, c in enumerate(book['cells']))
        books.append({'label': label, 'original_path': str(path), 'sha256': sha(path), 'cells': len(book['cells']),
                      'output_cells': sum(bool(c.get('outputs')) for c in book['cells']), 'executed': False})
        sources.append(text)
    diff = ''.join(difflib.unified_diff(sources[0].splitlines(True), sources[1].splitlines(True), fromfile='local_58', tofile='variant_60'))
    (folder/'notebook_source.diff').write_text(diff, encoding='utf-8')
    # A variante possui a conversão por escala adicionada, mas conserva as
    # duas multiplicações posteriores. Esta constatação é de código-fonte.
    assert "'VL_CONTA_REAL'" in sources[1]
    assert "df_pivot['FCO'] = df_pivot['FCO'] * 1000" in sources[1]
    report = {'requested_file_4_available': (ROOT/'DRE DFP analise - dados CVM - FCF yield(4).ipynb').is_file(),
              'books': books, 'variant_is_not_proven_to_be_version_4': True,
              'scale_counterexample': {'cvm_value': 100, 'scale': 'MIL', 'correct_brl': 100000,
                                      'local58_brl': 100000, 'variant60_brl_after_both_conversions': 100000000},
              'author_of_changes_not_proven': True}
    write_json(folder/'notebooks.json', report)
    return report


def main():
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%f')
    folder = OUT/('report_'+stamp)
    folder.mkdir(parents=True, exist_ok=False)
    baseline = read_json(OUT/'baseline.json')
    runs = {s: latest_run(s) for s in ('current', 'latest')}
    before = {s: read_json(ROOT/'data/runs'/baseline['runs'][s]['id']/'results.json') for s in runs}
    previous_nodes, previous_bad, _ = tests(OUT/'preintegration_suite.xml')
    _, initial_bad, _ = tests(OUT/'baseline_suite.xml')
    final_nodes, final_bad, skipped = tests(OUT/'full_final_suite.xml')
    assert set(previous_bad) == set(initial_bad), 'Alegação de preexistência não comprovada'
    failures = []
    for node, problem in sorted(initial_bad.items()):
        reason, fixture = fixture_cause(node, problem['message'])
        failures.append({'nodeid': node, 'kind': problem['kind'], 'preexisting_proven': True,
            'individual_cause': reason, 'required_input': fixture, 'original_message': problem['message'],
            'correction': 'Instalação e declaração de pypdfium2 5.13.0' if 'requirements.txt' in fixture else 'Restauração dos bytes originais com manifest de origem e hash; asserções preservadas',
            'final_status': 'failed' if node in final_bad else 'passed' if node in final_nodes else 'not_executed'})
    assert all(r['final_status'] == 'passed' for r in failures)
    write_json(folder/'individual_test_causes.json', failures)
    csv_file(folder/'individual_test_causes.csv', failures)
    lines = ['# Causa individual dos 30 testes com falha e 14 com erro', '',
             'Todos os 44 IDs também falharam no commit pré-integração isolado; os módulos originais foram conferidos por hash.', '',
             '| Teste | Tipo inicial | Causa / insumo | Situação final |', '|---|---|---|---|']
    for f in failures:
        lines.append(f"| `{f['nodeid']}` | {f['kind']} | {f['individual_cause']} `{f['required_input']}` | {f['final_status']} |")
    (folder/'TESTES_INDIVIDUAIS.md').write_text('\n'.join(lines)+'\n', encoding='utf-8')

    source_index, findings = defaultdict(list), defaultdict(list)
    for stage in ('etapa9', 'etapa10'):
        base = ROOT/'docs/evidencias'/stage/'coverage'
        for source in read_json(base/'source_manifest.json', []):
            source_index[source['cnpj']].append(source)
        for finding in read_json(base/'remaining_case_reviews.json', []):
            findings[finding['cnpj']].append(finding)
    for source in read_json(ROOT/'docs/evidencias/etapa9/capital/annual_manifest.json', []):
        d = source['document']
        source_index[source['cnpj']].append({**source, 'document_id': d['ID_DOC'],
            'reference': d['DT_REFER'], 'version': d['VERSAO']})
    for dossier in read_json(ROOT/'docs/evidencias/etapa10/accounting/case_dossiers.json', []):
        binding = dossier['binding']
        findings[binding['cnpj']].append({'document_id': binding['document_id'],
            'gap': dossier['missing'], 'dossier': dossier,
            'evidence': 'docs/evidencias/etapa10/accounting/case_dossiers.json'})
    after_by_id = {c['cnpj']: c for c in runs['current']['companies']}
    queue, recovered = [], []
    for c in before['current']['companies']:
        if c['blockers']['primary']['requirement'] != 'fcf':
            continue
        now = after_by_id[c['cnpj']]
        sources = []
        for s in source_index[c['cnpj']]:
            if (s.get('document_id'), s.get('reference'), s.get('version')) != (c['document']['ID_DOC'], c['document']['DT_REFER'], c['document']['VERSAO']):
                continue
            path = ROOT/s['file']
            sources.append({'file': s['file'], 'sha256': s['sha256'], 'verified': path.is_file() and sha(path) == s['sha256'],
                            'pages_file': s.get('pages_file'), 'url': s.get('url')})
        known_paths = {s['file'] for s in sources}
        for s in now['flow'].get('source_checks', []):
            if s['file'] not in known_paths:
                path = ROOT/s['file']
                sources.append({'file': s['file'], 'sha256': s['expected_sha256'],
                    'verified': path.is_file() and sha(path) == s['expected_sha256'],
                    'basis': 'Fonte física da revisão vinculada ao documento/conta selecionados'})
        verified = any(s['verified'] for s in sources)
        old_findings = [f for f in findings[c['cnpj']] if f.get('document_id', f.get('document', {}).get('ID_DOC')) == c['document']['ID_DOC']]
        disposition = ('recovered_fcf' if now['flow']['fcf'] is not None else 'verified_documentary_gap' if verified and old_findings
                       else 'primary_source_present_opening_still_required' if verified else 'documented_specific_gap_in_dossier' if old_findings
                       else 'not_covered_by_preserved_primary_manifest')
        accounts = [a for a in now['flow']['accounts'] if a.get('blocks_fcf')]
        needed = [f.get('gap') for f in old_findings if f.get('gap')]
        if not needed:
            needed = [f"{a['code']} {a['description']}: comprovar natureza e pagamentos brutos de {a['raw_value']} {a['scale']}; não inferir de sinal/saldo." for a in accounts]
        if not needed and now['flow']['fcf'] is None:
            needed = ['CAPEX global não identificado: obter aquisição operacional de caixa ou prova explícita de ausência; falta de rubrica não equivale a zero.']
        row = {'cnpj': c['cnpj'], 'name': c['name'], 'document': c['document'], 'statement': c['statement'],
               'disposition': disposition, 'sources': sources, 'documented_findings': old_findings,
               'blocking_accounts': accounts, 'specific_missing_information': needed,
               'before_issues': c['flow']['issues'], 'after_issues': now['flow']['issues'],
               'before_fcf': c['flow']['fcf'], 'after_fcf': now['flow']['fcf'], 'after_yield': now['yield_percent']}
        queue.append(row)
    assert len(queue) == 131
    write_json(folder/'accounting_131.json', queue)
    csv_file(folder/'accounting_131.csv', queue)
    for c in runs['current']['companies']:
        old = baseline['runs']['current']['companies'][c['cnpj']]
        if old['fcf'] is None and c['flow']['fcf'] is not None:
            recovered.append({'cnpj': c['cnpj'], 'name': c['name'], 'fcf': c['flow']['fcf'],
                              'yield': c['yield_percent'], 'source_checks': c['flow'].get('source_checks', [])})
    write_json(folder/'recovered_fcf.json', recovered)
    prior_latest = {c['cnpj']: c for c in read_json(ROOT/'docs/evidencias/etapa10/latest/individual_audit.json')['rows']}
    class_rows, cohort = [], []
    for c in runs['latest']['companies']:
        m = c['market']
        ready = (c['eligibility']['eligible'] and c['flow']['fcf'] is not None
                 and all(m['checks'].get(k) for k in ('identity', 'quantities', 'prices')))
        if not ready:
            continue
        cohort.append(c['cnpj'])
        prior = prior_latest.get(c['cnpj'], {})
        event_proofs = {p['class_id']: p for p in (m.get('evidence') or {}).get('events_class_checks', [])}
        for a in m['classes']:
            old_class = next((v for v in prior.get('class_audit', []) if v['class_id'] == a['class_id']), {})
            class_rows.append({'cnpj': c['cnpj'], 'name': c['name'], 'class': a['class_id'], 'ticker': a.get('ticker'),
                'annual_document': c['document']['ID_DOC'], 'annual_reference': c['document']['DT_REFER'],
                'requested_date': runs['latest']['as_of'], 'position_date': a.get('position_date') or m.get('position_date'),
                'position_valid_to': a.get('position_valid_to'), 'price_date': a.get('price_date'), 'price': a.get('price'),
                'issued': a.get('issued_exact', a.get('issued')), 'treasury': a.get('treasury_exact', a.get('treasury')),
                'events_verified': event_proofs.get(a['class_id'], {}).get('verified', False),
                'company_capital_date_verified': m['checks'].get('capital_date'),
                'events_class_proof': event_proofs.get(a['class_id']),
                'monthly_position': old_class.get('monthly_position_date'), 'monthly_proves_issued': old_class.get('issued_supported_by_monthly', False),
                'monthly_covers_interval': old_class.get('monthly_covers_original_interval', False),
                'required_evidence': old_class.get('needed') or ['Provar emitidas e tesouraria na data do preço, e eventos/invariância no intervalo; não prolongar vigência anual/trimestral.'],
                'issues': m['issues']})
    write_json(folder/'latest_class_audit.json', class_rows)
    csv_file(folder/'latest_class_audit.csv', class_rows)
    preserved = []
    lost = []
    for cid, old in baseline['runs']['current']['companies'].items():
        if old['yield_percent'] is not None:
            new = after_by_id[cid]
            exact = (old['yield_percent'], old['fcf'], old['market_cap']) == (new['yield_percent'], new['flow']['fcf'], new['market']['market_cap'])
            (preserved if exact else lost).append(cid)
    assert len(preserved) == 78 and not lost
    changed = {name: sha(ROOT/name) for name, value in baseline['files'].items() if sha(ROOT/name) != value}
    assert set(changed) == {'config/accounting_reviews.json'}, changed
    transition = read_json(OUT/'configuration_transition_suzano.json')
    original = ROOT/transition['before_copy']
    assert sha(original) == baseline['files'][transition['path']] == transition['before_sha256']
    assert changed[transition['path']] == transition['after_sha256']
    original_records = read_json(original)
    assert read_json(ROOT/transition['path'])[:len(original_records)] == original_records
    state = {s: {'run': r['id'], 'fcf': r['fcf_available'], 'capital': r['market_complete'], 'yields': r['calculated'],
                  'pending': r['pending'], 'primary_causes': dict(Counter(c['blockers']['primary']['requirement'] for c in r['companies']))}
             for s, r in runs.items()}
    assert all(is_rankable(c) == (c['yield_percent'] is not None) for r in runs.values() for c in r['companies'])
    summary = {'after': state, 'original_78_economic_components_unchanged': preserved, 'lost': lost,
        'frozen_input_changes': changed, 'documented_configuration_transition': transition,
        'tests_preexisting': len(failures), 'remaining_test_failures': final_bad, 'skipped_tests': skipped,
        'recovered_fcf_count': len(recovered), 'recovered_from_131': sum(c['disposition'] == 'recovered_fcf' for c in queue),
        'accounting_dispositions': dict(Counter(c['disposition'] for c in queue)),
        'latest_fco_identity_quantities_prices_cohort': len(cohort), 'latest_class_count': len(class_rows),
        'latest_cohort_cnpjs': cohort,
        'original_source_blocked': sum(any(i.startswith('revisao_contabil_fonte_') for i in c['issues']) for c in before['current']['companies']),
        'remaining_source_blocked': sum(any(i.startswith('revisao_contabil_fonte_') for i in c['issues']) for c in runs['current']['companies'])}
    summary['notebooks'] = notebook_report(folder)
    summary['environment'] = {'python': platform.python_version(), 'packages': {
        d.metadata['Name']: d.version for d in importlib.metadata.distributions() if d.metadata['Name']}}
    write_json(folder/'summary.json', summary)
    with (folder/'tested_environment_requirements.txt').open('x', encoding='utf-8') as f:
        f.write('# Ambiente observado; Python '+platform.python_version()+'; pacote do projeto instalado separadamente.\n')
        f.writelines(name+'=='+version+'\n' for name, version in sorted(summary['environment']['packages'].items())
                     if name != 'fcf-observatorio')
    print(json.dumps({'report': folder.relative_to(ROOT).as_posix(), **{k: summary[k] for k in
        ('after', 'recovered_fcf_count', 'recovered_from_131', 'accounting_dispositions', 'latest_fco_identity_quantities_prices_cohort', 'latest_class_count')}}, ensure_ascii=True))


if __name__ == '__main__':
    main()
