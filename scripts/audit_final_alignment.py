"""Reconfere os resultados congelados e, opcionalmente, reprocessa sem rede.

Não altera políticas, documentos ou resultados antigos. Cada chamada cria uma
evidência identificada; --reprocess cria runs novos pelo pipeline existente.
"""
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal
import argparse
import importlib.metadata
import json
import math
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from fcf.storage import read_json, digest, latest_run, write_json
from fcf.calculations import is_rankable

BASE = {'current': '20261117T145319_76eb3201', 'latest': '20261117T145359_7f76ae6e'}
EVIDENCE = ROOT / 'docs/evidencias/estabilizacao'


def financial_signature(run):
    return {c['cnpj']: [c['document'], c['statement'], c['flow'], c['market'],
                        c['eligibility'], c['yield_percent'], c['rank'], c['issues']]
            for c in run['companies']}


def audit(run):
    companies = run['companies']
    assert len({c['cnpj'] for c in companies}) == len(companies)
    complete = [c for c in companies if c['market']['market_cap'] is not None]
    ranked = [c for c in companies if is_rankable(c)]
    assert all(is_rankable(c) == (c['yield_percent'] is not None) for c in companies)
    assert sorted(c['rank'] for c in ranked) == list(range(1, len(ranked) + 1))
    for c in complete:
        market = c['market']
        assert market['valuation_state'] == 'complete'
        assert all(market['checks'].values()) and not market['issues']
        assert len({v['class_id'] for v in market['classes']}) == len(market['classes'])
        total = Decimal(0)
        for v in market['classes']:
            net = Decimal(v['issued_exact']) - Decimal(v['treasury_exact'])
            assert net == Decimal(v['outstanding_exact'])
            amount = Decimal(str(v['price'])) * net
            assert amount == Decimal(v['value_exact'])
            assert v['price_source'] and v['currency'] == 'BRL' and v['adjusted'] is False
            total += amount
        assert total == Decimal(market['market_cap_exact'])
        assert float(total) == market['market_cap'] and total > 0
    for c in companies:
        f = c['flow']
        if f['fcf'] is not None:
            assert f['status'] == 'validated' and not f['issues']
            assert math.isclose(f['fcf'], f['fco'] - f['capex'], rel_tol=1e-12, abs_tol=1e-6)
    for c in ranked:
        assert c['flow']['accounts'] and c['document']['ID_DOC']
        assert math.isclose(c['yield_percent'], 100*c['flow']['fcf']/c['market']['market_cap'], rel_tol=1e-12)
    return {
        'id': run['id'], 'as_of': run['as_of'], 'universe': len(companies),
        'fcf_validated': sum(c['flow']['fcf'] is not None for c in companies),
        'market_complete': len(complete), 'ranked': len(ranked),
        'primary_causes': dict(Counter(c['blockers']['primary']['requirement'] for c in companies)),
        'capital_complete_nonranked': dict(Counter(c['blockers']['primary']['requirement'] for c in complete if not is_rankable(c))),
        'ranked_members': [c['cnpj'] for c in sorted(ranked, key=lambda c: c['rank'])],
        'unique_cnpj': True, 'capital_decimal_reconciled': True,
        'ranked_memories_present': True, 'gate_matches_values': True,
        'requirements_denominators': {k: {'denominator': v['denominator'], 'yield_complete': v['yield_complete']}
                                      for k, v in run['requirements_summary'].items()},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reprocess', action='store_true')
    args = parser.parse_args()
    original = ROOT / 'Francisco Rafael Batista Vieira - 2026.docx.pdf'
    before = {s: read_json(ROOT / 'data/runs' / rid / 'results.json') for s, rid in BASE.items()}
    assert digest(original) == '08a84025448891fabce8d4d8fe99711c6c48014114fe8ebfbec2a47a539dbe65'
    frozen_hashes = {s: digest(ROOT / 'data/runs' / rid / 'results.json') for s, rid in BASE.items()}
    report = {'created_at': datetime.now(timezone.utc).isoformat(), 'original_pdf_sha256': digest(original),
              'baseline_results_sha256': frozen_hashes, 'before': {s: audit(r) for s, r in before.items()}}
    if args.reprocess:
        from fcf.pipeline import process
        for s in BASE:
            process(scenario=s, refresh=False, market_provider='cached', reconcile_capital=False,
                    progress=lambda message: print(message, flush=True))
    after = {s: latest_run(s) for s in BASE}
    report['after'] = {s: audit(r) for s, r in after.items()}
    report['financial_records_unchanged'] = {s: financial_signature(before[s]) == financial_signature(after[s]) for s in BASE}
    assert all(report['financial_records_unchanged'].values())
    report['baseline_files_unchanged'] = {s: digest(ROOT / 'data/runs' / rid / 'results.json') == frozen_hashes[s] for s, rid in BASE.items()}
    assert all(report['baseline_files_unchanged'].values())
    report['implementation_manifests_match'] = {}
    for s, r in after.items():
        manifest = read_json(ROOT / 'data/runs' / r['id'] / 'implementation_manifest.json')
        report['implementation_manifests_match'][s] = all(digest(ROOT / name) == sha for name, sha in manifest['files'].items())
        assert report['implementation_manifests_match'][s]
    report['environment'] = {name: importlib.metadata.version(name) for name in
                              ['pandas', 'fastapi', 'httpx', 'yfinance', 'pytest', 'pypdfium2', 'reportlab', 'pypdf', 'pillow']}
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%f')
    output = EVIDENCE / f'auditoria_final_{stamp}.json'
    write_json(output, report)
    print(json.dumps({'evidence': output.relative_to(ROOT).as_posix(),
                      'runs': {s: {k: report['after'][s][k] for k in ['id', 'fcf_validated', 'market_complete', 'ranked', 'capital_complete_nonranked', 'requirements_denominators']} for s in BASE},
                      'unchanged': report['financial_records_unchanged']}, ensure_ascii=True))


if __name__ == '__main__':
    main()
