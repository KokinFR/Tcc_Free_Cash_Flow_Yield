"""Verify immutable inputs, source links and arithmetic, without economic certification.

Run only after final processing, passing the two final IDs explicitly. The IDs
must also match the current scenario pointers. This script never processes data.
"""
from pathlib import Path
from decimal import Decimal
from datetime import date
from urllib.parse import parse_qs, urlparse
import argparse, csv, gzip, hashlib, io, json, re, sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'scripts')]
from fcf.storage import read_json, write_json, digest, latest_run, now
from fcf.capital import economic_capital_fact
from fcf.reviews import review_matches, validate_account_review
from fcf.diagnostics import matrix_csv
from report_stage8 import signature
from register_stage10_evidence import validate_conflict_resolution

OUT = ROOT / 'docs/evidencias/etapa10'

def require(condition, code, context=None):
    if not condition:
        raise AssertionError((code, context))

def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False)

def path_for(value, base=ROOT):
    p = Path(value)
    if p.is_absolute():
        return p
    return next((q for q in (ROOT / p, base / p) if q.is_file()), ROOT / p)

def source_refs(obj, base=ROOT, reports=None):
    """Read local physical references; quote hashes bind decompressed JSON."""
    rows = []
    reports = set() if reports is None else reports
    if isinstance(obj, list):
        for value in obj:
            rows += source_refs(value, base, reports)
    elif isinstance(obj, dict):
        pairs = [('file', 'sha256'), ('path', 'sha256'), ('pdf_file', 'pdf_sha256'),
                 ('pdf_path', 'pdf_sha256'), ('package_path', 'package_sha256'),
                 ('source_file', 'source_sha256'), ('snapshot', 'snapshot_sha256')]
        for key, hash_key in pairs:
            if not (obj.get(key) and obj.get(hash_key)):
                continue
            require(re.fullmatch('[0-9a-f]{64}', str(obj[hash_key])), 'invalid_source_hash', obj[key])
            p = path_for(obj[key], base)
            require(p.is_file(), 'physical_source_missing', str(p))
            raw = p.read_bytes()
            payload = gzip.decompress(raw) if key == 'snapshot' and p.suffix == '.gz' else raw
            actual = hashlib.sha256(payload).hexdigest()
            require(actual == obj[hash_key], 'physical_source_changed', str(p))
            rows.append({'file': p.resolve().relative_to(ROOT.resolve()).as_posix(),
                         'sha256': actual, 'physical_file_sha256': hashlib.sha256(raw).hexdigest(),
                         'hash_basis': 'decompressed_json' if payload != raw else 'physical_bytes'})
        report_name = obj.get('validation_report')
        if isinstance(report_name, str):
            report = path_for(report_name, base).resolve()
            require(report.is_file(), 'validation_report_missing', str(report))
            if report not in reports:
                reports.add(report)
                rows += source_refs(read_json(report), report.parent, reports)
        for value in obj.values():
            if isinstance(value, (dict, list)):
                rows += source_refs(value, base, reports)
    return rows

def conflict_issues(company):
    issues = company.get('issues', []) + company['flow'].get('issues', []) + company['market'].get('issues', [])
    return {s for s in issues if 'conflit' in s.lower()}

def exact_signature(company):
    value = signature(company)
    value['exact_classes'] = sorted([
        {k: s.get(k) for k in ('class_id', 'ticker', 'issued_exact', 'treasury_exact',
                              'outstanding_exact', 'position_date', 'source_reference',
                              'capital_document_id', 'capital_document_type', 'price',
                              'price_date', 'currency', 'adjusted', 'value_exact')}
        for s in company['market'].get('classes', [])], key=lambda s: str(s['class_id']))
    return value

def capital_primary_hash(point, doc, refs):
    """Support a field-bound position with separate issued/treasury sources.

    A redundant top-level hash is optional for this explicit schema. The IPE
    must be the point's own source URL and local file, never a global hash pool.
    """
    if point.get('source_sha256'):
        return point['source_sha256'], 'top_level_primary_hash'
    unit = point.get('unit_evidence') or {}
    require(unit.get('method') == 'field_bound_primary_sources_conflict_preserved',
            'new_capital_missing_primary_hash_schema', point.get('cnpj'))
    issued, treasury = unit.get('issued_source') or {}, unit.get('treasury_source') or {}
    own = {(r['file'], r['sha256']) for r in refs}
    for role, source in [('issued', issued), ('treasury', treasury)]:
        file = path_for(source.get('file', '')).resolve()
        require(file.is_file() and (file.relative_to(ROOT.resolve()).as_posix(), source.get('sha256')) in own,
                'field_bound_capital_source_not_own', (point['cnpj'], role))
        require(source.get('pages') and all(isinstance(p, int) and p > 0 for p in source['pages']),
                'field_bound_capital_pages_missing', (point['cnpj'], role))
    require(treasury.get('url') == point.get('source'), 'field_bound_capital_primary_url_mismatch', point['cnpj'])
    expected_annual = f"{point['cnpj']}_{doc['ID_DOC']}_v{doc['VERSAO']}.pdf"
    require(Path(issued['file']).name == expected_annual and 3 in issued['pages'],
            'field_bound_issued_annual_document_mismatch', point['cnpj'])
    source_doc = treasury.get('source_document') or {}
    source_cnpj = re.sub(r'\D', '', str(source_doc.get('CNPJ_Companhia', '')))
    require(source_cnpj == point['cnpj'] and str(source_doc.get('Versao')) == str(point.get('capital_document_version')),
            'field_bound_treasury_issuer_version_mismatch', point['cnpj'])
    source_date = date.fromisoformat(source_doc['Data_Referencia'])
    position = date.fromisoformat(point.get('position_date') or point['reference'])
    require((source_date.year, source_date.month) == (position.year, position.month)
            and source_doc.get('Link_Download') == point['source'], 'field_bound_treasury_period_url_mismatch', point['cnpj'])
    query = parse_qs(urlparse(point['source']).query)
    require(point.get('capital_document_type') == 'IPE'
            and query.get('numSequencia') == [str(point.get('capital_document_id'))]
            and query.get('numVersao') == [str(point.get('capital_document_version'))],
            'field_bound_treasury_document_mismatch', point['cnpj'])
    audit_path = OUT / 'accounting/primary_temporal_audit10.json'
    audit = read_json(audit_path)
    matches = [c for c in audit['cases'] if c['cnpj'] == point['cnpj']
               and c['document_id'] == point['document_id'] and c['reference'] == point['reference']
               and c['class_id'] == point['class_id'] and str(c['version']) == str(point['version'])
               and c['decision'] == 'accept_conflicting_counterevidence_preserve_block'
               and str(c['issued_units']) == str(point['issued'])
               and str(c['monthly_treasury_units']) == str(point['treasury'])
               and str(c['monthly_document']) == str(point['capital_document_id'])]
    require(len(matches) == 1, 'field_bound_position_not_independently_audited', point['cnpj'])
    audited = {s['source_sha256'] for s in matches[0]['sources']}
    require({issued['sha256'], treasury['sha256']} <= audited,
            'field_bound_position_primary_audit_source_mismatch', point['cnpj'])
    return treasury['sha256'], unit['method']

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--current', required=True, help='Final retrospective run ID')
    parser.add_argument('--latest', required=True, help='Final latest-close run ID')
    parser.add_argument('--tests', type=Path, default=OUT / 'tests_after.json')
    args = parser.parse_args()
    requested = {'current': args.current, 'latest': args.latest}
    for scenario, rid in requested.items():
        require(re.fullmatch(r'\d{8}T\d{6}_[0-9a-f]{8}', rid), 'invalid_run_id', rid)
        require(read_json(ROOT / f'data/latest_{scenario}.json')['id'] == rid,
                'final_pointer_id_mismatch', (scenario, rid))
    baseline = read_json(OUT / 'baseline.json')
    runs = {s: read_json(ROOT / 'data/runs' / rid / 'results.json') for s, rid in requested.items()}
    require(all(r['id'] == requested[s] and r['scenario'] == s for s, r in runs.items()), 'wrong_run_scope')
    require(all(requested[s] != baseline['runs'][s] for s in runs), 'baseline_is_not_new_processing')
    preserved = []
    for name, sha in {**baseline['previous_run_files'], **baseline['originals'], **baseline['snapshot_files']}.items():
        require(digest(ROOT / name) == sha, 'baseline_file_changed', name)
        preserved.append({'file': name, 'sha256': sha})
    require(digest(OUT / 'bundle_baseline.json') == baseline['bundle_baseline_sha256'], 'bundle_baseline_changed')
    old_bundle = read_json(OUT / 'bundle_baseline.json')
    before_reviews = read_json(OUT / 'antes/config/accounting_reviews.json')
    original_ancestor = read_json(ROOT / 'docs/evidencias/etapa8/baseline.json')
    verified_sources = []
    registration_proposals = []
    for path in sorted(OUT.glob('registered_*.json')):
        record = read_json(path)
        for source in record.get('source_files_verified', []):
            require(digest(path_for(source['file'])) == source['sha256'], 'registered_source_changed', source['file'])
            verified_sources.append(source)
        registration_proposals += record.get('proposal_files', [])
    for path in sorted(set(registration_proposals)):
        verified_sources += source_refs(read_json(path_for(path)), path_for(path).parent)
    changes, preserved_fcf, new_fcf, old_yields, original17, memories, conflict_checks = [], [], [], [], [], [], []
    new_review_checks, event_checks, quote_checks, capital_checks = [], [], [], []

    for scenario, run in runs.items():
        directory = ROOT / 'data/runs' / run['id']
        old = read_json(ROOT / 'data/runs' / baseline['runs'][scenario] / 'results.json')
        before, after = ({c['cnpj']: c for c in data['companies']} for data in (old, run))
        require(set(before) == set(after), 'company_universe_changed', scenario)
        require(sum(c['flow']['fcf'] is not None for c in before.values()) == baseline['metrics'][scenario]['fcf_available'],
                'baseline_fcf_count_mismatch', scenario)
        require(sum(c['yield_percent'] is not None for c in before.values()) == baseline['metrics'][scenario]['calculated'],
                'baseline_yield_count_mismatch', scenario)
        require(sum(c['market']['market_cap'] is not None for c in before.values()) == baseline['metrics'][scenario]['market_complete'],
                'baseline_capital_count_mismatch', scenario)
        require(sum(c['flow']['fcf'] is not None for c in after.values()) == run['fcf_available'], 'fcf_count_mismatch', scenario)
        require(sum(c['yield_percent'] is not None for c in after.values()) == run['calculated'], 'yield_count_mismatch', scenario)
        require(sum(c['market']['market_cap'] is not None for c in after.values()) == run['market_complete'], 'capital_count_mismatch', scenario)
        reviews = read_json(directory / 'accounting_reviews.json')
        old_accounts = {(r['cnpj'], r['document_id'], str(r['version']), r['reference'], r['statement'], code): account
                        for r in before_reviews for code, account in r['accounts'].items()}
        changed_review_cnpjs = set()
        for review in reviews:
            company = after.get(review['cnpj'])
            for code, account in review['accounts'].items():
                key = (review['cnpj'], review['document_id'], str(review['version']), review['reference'], review['statement'], code)
                if account == old_accounts.get(key):
                    continue
                require(company is not None and review_matches(review, company['document'], company['statement']),
                        'new_review_selected_scope_mismatch', key)
                original = next((a for a in company['flow']['accounts'] if a['code'] == code), None)
                require(original is not None, 'new_review_account_not_selected', key)
                period = company['flow']['period']
                row = {'CNPJ_CIA': company['cnpj'], 'CD_CVM': company['cvm'],
                       'DT_REFER': company['document']['DT_REFER'], 'VERSAO': company['document']['VERSAO'],
                       'DT_INI_EXERC': period['start'], 'DT_FIM_EXERC': period['end'], 'ORDEM_EXERC': 'ÚLTIMO',
                       'CD_CONTA': code, 'DS_CONTA': original['description'], 'VL_CONTA': original['raw_value'],
                       'ESCALA_MOEDA': original['scale'], 'MOEDA': original['currency']}
                require(validate_account_review(account, row, review), 'new_review_original_facts_mismatch', key)
                own_refs = source_refs(review)
                verified_sources += own_refs
                require(account.get('source_sha256') in {r['sha256'] for r in own_refs},
                        'new_review_without_verified_primary_bytes', key)
                changed_review_cnpjs.add(company['cnpj'])
                new_review_checks.append({'scenario': scenario, 'cnpj': company['cnpj'], 'account': code,
                                          'decision': account['decision'], 'source_sha256': account['source_sha256']})
        bundle = read_json(directory / 'market_bundle.json')
        require(bundle == read_json(ROOT / 'data/market/bundle.json'), 'run_bundle_not_final_bundle', scenario)
        old_events = {canonical(e) for e in old_bundle.get('events', [])}
        for event in bundle.get('events', []):
            if canonical(event) in old_events:
                continue
            company = after[event['cnpj']]
            doc = company['document']
            require((event['document_id'], event['reference'], str(event['version'])) ==
                    (doc['ID_DOC'], doc['DT_REFER'], str(doc['VERSAO'])), 'new_event_annual_binding_mismatch', event['cnpj'])
            require(event.get('status') == 'verified' and event.get('reason') and event.get('location'), 'new_event_unverified', event['cnpj'])
            refs = source_refs(event)
            verified_sources += refs
            require(event.get('source_sha256') in {r['sha256'] for r in refs},
                    'new_event_without_verified_primary_bytes', event['cnpj'])
            if event.get('evidence_kind') == 'capital_invariance':
                require({'issued', 'treasury'} <= set(event.get('quantities', [])), 'partial_invariance_misrepresented', event['cnpj'])
            event_checks.append({'scenario': scenario, 'cnpj': event['cnpj'], 'class_id': event['class_id'],
                                 'from_date': event['from_date'], 'to_date': event['to_date'], 'source_sha256': event['source_sha256']})
        rejected = {economic_capital_fact(r['record']) for r in bundle.get('rejected_capital_evidence', [])
                    if r.get('status') == 'rejected_for_valuation'}
        old_capital_records = {canonical(p) for p in old_bundle.get('capital', [])}
        for point in bundle.get('capital', []):
            try:
                fact = economic_capital_fact(point)
            except ValueError:
                continue
            require(fact not in rejected, 'rejected_capital_fact_active', point.get('cnpj'))
            if canonical(point) not in old_capital_records:
                doc = after[point['cnpj']]['document']
                require((point['document_id'], point['reference'], str(point['version'])) ==
                        (doc['ID_DOC'], doc['DT_REFER'], str(doc['VERSAO'])), 'new_capital_annual_binding_mismatch', point['cnpj'])
                refs = source_refs(point)
                verified_sources += refs
                primary_hash, binding_method = capital_primary_hash(point, doc, refs)
                require(primary_hash in {r['sha256'] for r in refs},
                        'new_capital_without_verified_primary_bytes', point.get('cnpj'))
                capital_checks.append({'scenario': scenario, 'cnpj': point['cnpj'], 'class_id': point['class_id'],
                                       'source_sha256': primary_hash, 'binding_method': binding_method})
        ancestor = read_json(ROOT / 'data/runs' / original_ancestor['runs'][scenario] / 'results.json')
        for prior in ancestor['companies']:
            if prior['yield_percent'] is not None:
                require(signature(prior) == signature(after[prior['cnpj']]), 'original17_changed', (scenario, prior['cnpj']))
                original17.append({'scenario': scenario, 'cnpj': prior['cnpj'], 'unchanged': True})
        for cnpj, company in after.items():
            prior = before[cnpj]
            require(company['document'] == prior['document'], 'selected_annual_document_changed', cnpj)
            flow, market = company['flow'], company['market']
            values = {k: flow[k] for k in ('fco', 'capex', 'fcf')}
            old_values = {k: prior['flow'][k] for k in ('fco', 'capex', 'fcf')}
            if values != old_values:
                require(cnpj in changed_review_cnpjs, 'numerator_change_without_documented_review', (scenario, cnpj))
                changes.append({'scenario': scenario, 'cnpj': cnpj, 'before': old_values, 'after': values, 'issues': flow['issues']})
            elif prior['flow']['fcf'] is not None:
                preserved_fcf.append({'scenario': scenario, 'cnpj': cnpj})
            if flow['fcf'] is not None and prior['flow']['fcf'] is None:
                new_fcf.append({'scenario': scenario, 'cnpj': cnpj, **values})
            if prior['yield_percent'] is not None:
                require(exact_signature(prior) == exact_signature(company), 'baseline81_signature_changed', (scenario, cnpj))
                old_yields.append({'scenario': scenario, 'cnpj': cnpj, 'unchanged': True})
            missing_conflicts = conflict_issues(prior) - conflict_issues(company)
            if missing_conflicts:
                resolutions = [e for e in bundle.get('events', []) if e.get('cnpj') == cnpj and e.get('conflict_resolution')]
                require(resolutions, 'baseline_conflict_silently_removed', (scenario, cnpj, sorted(missing_conflicts)))
                baseline_conflicts = [x for x in old_bundle.get('capital_event_research', [])
                                      if x.get('cnpj') == cnpj and x.get('document_id') == prior['document']['ID_DOC']
                                      and x.get('scenario') == scenario and x.get('status') == 'conflict']
                require(baseline_conflicts, 'removed_conflict_without_fingerprinted_baseline', (scenario, cnpj))
                for event in resolutions:
                    verified_sources += validate_conflict_resolution(event, baseline_conflicts)
            if conflict_issues(prior):
                conflict_checks.append({'scenario': scenario, 'cnpj': cnpj, 'before': sorted(conflict_issues(prior)),
                                        'after': sorted(conflict_issues(company)), 'removed_with_documented_resolution': sorted(missing_conflicts)})
            if flow['fcf'] is not None:
                require(not flow['issues'] and not flow['period']['annualized'], 'nonannual_or_blocked_fcf', cnpj)
                require(flow['period']['end'] == company['document']['DT_REFER'], 'wrong_fcf_period', cnpj)
                require(Decimal(str(flow['fco'])) - Decimal(str(flow['capex'])) == Decimal(str(flow['fcf'])), 'fcf_arithmetic', cnpj)
                parts = [Decimal(str(a['capex_contribution'])) for a in flow['accounts']
                         if a['code'].startswith('6.02.') and a.get('capex_contribution') is not None]
                require(sum(parts, Decimal(0)) == Decimal(str(flow['capex'])), 'capex_contributions', cnpj)
            for account in flow['accounts']:
                proof = account.get('component_review')
                if not proof:
                    continue
                require(sum((Decimal(p['value_brl_exact']) for p in proof['components']), Decimal(0)) == Decimal(str(account['value_brl'])), 'component_original_reconciliation', cnpj)
                require(sum((Decimal(p['capex_contribution_exact']) for p in proof['components']), Decimal(0)) == Decimal(proof['capex_contribution_exact']), 'component_capex_reconciliation', cnpj)
                verified_sources += source_refs(proof)
            if cnpj == '07594978000178':
                require(values == {'fco': 2092680000.0, 'capex': 2339120000.0, 'fcf': -246440000.0}, 'smartfit_documented_correction_lost', scenario)
                require(signature(company) == signature(prior), 'smartfit_baseline_changed', scenario)
            if company['yield_percent'] is None:
                continue
            require(company['eligibility']['eligible'] and not company['issues'] and all(market['checks'].values()), 'incomplete_company_in_ranking', cnpj)
            capital = Decimal(0)
            for share in market['classes']:
                issued, treasury = Decimal(share['issued_exact']), Decimal(share['treasury_exact'])
                require(issued >= treasury >= 0 and issued - treasury == Decimal(share['outstanding_exact']), 'share_count_reconciliation', cnpj)
                if issued == treasury:
                    continue
                require(share['currency'] == 'BRL' and share['adjusted'] is False and share.get('price_source'), 'incompatible_quote', cnpj)
                capital += (issued - treasury) * Decimal(str(share['price']))
                evidence = share.get('price_evidence') or {}
                if evidence.get('snapshot'):
                    refs = source_refs(evidence)
                    quote_checks += refs
                    verified_sources += refs
            require(capital > 0 and abs(capital - Decimal(market['market_cap_exact'])) <= Decimal('.01'), 'capital_arithmetic', cnpj)
            require(abs(100 * Decimal(str(flow['fcf'])) / capital - Decimal(str(company['yield_percent']))) <= Decimal('.00000001'), 'yield_arithmetic', cnpj)
            memories.append({'scenario': scenario, 'run_id': run['id'], 'cnpj': cnpj, 'arithmetic_verified': True})
        ranked = sorted((c for c in run['companies'] if c['yield_percent'] is not None), key=lambda c: c['rank'])
        require([c['rank'] for c in ranked] == list(range(1, len(ranked) + 1)), 'nonconsecutive_ranking', scenario)
        require([c['yield_percent'] for c in ranked] == sorted((c['yield_percent'] for c in ranked), reverse=True), 'ranking_order', scenario)
        matrix = read_json(directory / 'requirements_matrix.json')
        require({r['cnpj'] for r in matrix['rows']} == set(after) and len(matrix['rows']) == len(after), 'matrix_json_universe', scenario)
        with (directory / 'requirements_matrix.csv').open(encoding='utf-8-sig', newline='') as stream:
            csv_rows = list(csv.DictReader(stream, delimiter=';'))
        require({r['cnpj'] for r in csv_rows} == set(after) and len(csv_rows) == len(after), 'matrix_csv_universe', scenario)
        expected_csv_rows = list(csv.DictReader(io.StringIO(matrix_csv(matrix).lstrip('\ufeff')), delimiter=';'))
        require(csv_rows == expected_csv_rows, 'matrix_csv_all_exported_fields_mismatch', scenario)
        csv_by_cnpj = {r['cnpj']: r for r in csv_rows}
        for row in matrix['rows']:
            company = after[row['cnpj']]
            expected = {k: company['flow'][k] for k in ('fco', 'capex', 'fcf')}
            expected.update(market_cap=company['market']['market_cap'], yield_percent=company['yield_percent'])
            for key, value in expected.items():
                require(row[key] == value, 'matrix_json_financial_value_mismatch', (scenario, row['cnpj'], key))
                raw = csv_by_cnpj[row['cnpj']][key]
                require((raw == '') if value is None else (Decimal(raw) == Decimal(str(value))),
                        'matrix_csv_financial_value_mismatch', (scenario, row['cnpj'], key))
        manifest = read_json(directory / 'implementation_manifest.json')
        require(manifest['run_id'] == run['id'], 'wrong_implementation_manifest_id', scenario)
        expected_core = {p.relative_to(ROOT).as_posix() for p in (ROOT / 'src/fcf').glob('*.py')}
        require(set(manifest['files']) == expected_core, 'incomplete_implementation_manifest', scenario)
        for name, sha in manifest['files'].items():
            require(digest(ROOT / name) == sha, 'core_changed_after_run', name)
    tests = read_json(args.tests)
    require(tests.get('passed') is True and tests.get('failures') == 0 and tests.get('errors') == 0
            and isinstance(tests.get('tests_run'), int) and not isinstance(tests['tests_run'], bool)
            and tests['tests_run'] > 0 and tests.get('node_check_exit_code') == 0, 'final_tests_not_passed')
    expected_test_files = {p.relative_to(ROOT).as_posix()
                           for folder in ['src/fcf', 'tests', 'web'] for p in (ROOT / folder).glob('*')
                           if p.is_file() and p.suffix in {'.py', '.js', '.html', '.css'}}
    require(set(tests['implementation']) == expected_test_files, 'incomplete_final_test_implementation')
    for name, sha in tests['implementation'].items():
        require(digest(ROOT / name) == sha, 'implementation_changed_after_tests', name)
    source_map = {(s['file'], s['sha256']): s for s in verified_sources}
    result = {'checked_at': now(), 'passed': True, 'runs': requested, 'strict_final_pointer_ids': True,
              'scope': 'Integridade de snapshots, fontes novas dirigidas, vínculos, matriz CSV/JSON e recálculo. Não certifica economicamente todas as rubricas, o universo ou o ranking.',
              'baseline_files_preserved': len(preserved), 'baseline_fcf_counts': {s: baseline['metrics'][s]['fcf_available'] for s in runs},
              'preserved_baseline_fcf': preserved_fcf, 'numerator_changes': changes, 'new_fcf': new_fcf,
              'preserved_baseline81_signatures': old_yields, 'original17': original17,
              'conflicts': conflict_checks, 'new_account_reviews': new_review_checks, 'new_event_sources': event_checks,
              'new_capital_sources': capital_checks,
              'complete_memories_verified': memories, 'source_refs': list(source_map.values()),
              'price_snapshots_verified': list({(r['file'], r['sha256']): r for r in quote_checks}.values()),
              'unit_tests': tests['tests_run'], 'test_report': str(args.tests), 'rejected_capital_facts_active': 0}
    stamp = result['checked_at'].replace(':', '-').replace('+', '_')
    write_json(OUT / f'financial_verification_{stamp}.json', result)
    write_json(OUT / 'financial_verification.json', result)
    print(json.dumps({'passed': True, 'runs': requested, 'baseline_files_preserved': len(preserved),
                      'complete_memories_verified': len(memories), 'new_fcf_scenario_rows': len(new_fcf),
                      'new_account_review_scenario_rows': len(new_review_checks), 'physical_sources_verified': len(source_map),
                      'conflict_companies_scenario_rows': len(conflict_checks), 'unit_tests': tests['tests_run']}, ensure_ascii=True))

if __name__ == '__main__':
    main()
