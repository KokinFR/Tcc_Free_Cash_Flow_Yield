"""Conferência independente das entregas congeladas da etapa 4."""
from pathlib import Path
from itertools import combinations
import csv
import hashlib
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/evidencias/etapa4'
sys.path.insert(0, str(ROOT / 'src'))
from fcf.storage import now, read_json, write_json


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    baseline = read_json(OUT / 'baseline.json')
    comparison = read_json(OUT / 'comparison.json')
    browser = read_json(OUT / 'browser.json')
    assert comparison['after'] == browser['runs']
    assert comparison['tests'] == {'tests': 142, 'failures': 0, 'errors': 0, 'skipped': 0}
    assert not browser['errors']
    assert not (ROOT / 'data/execution.lock').exists()
    for name, expected in baseline['originals'].items():
        assert sha(ROOT / name) == expected, name
    checked = []
    for phase, runs in [('before', comparison['before']), ('after', comparison['after'])]:
        for scenario, run_id in runs.items():
            audit = read_json(OUT / f'matrix_{phase}_{scenario}.json')
            with (OUT / f'matrix_{phase}_{scenario}.csv').open(encoding='utf-8-sig', newline='') as stream:
                exported = list(csv.DictReader(stream, delimiter=';'))
            assert len(audit['rows']) == len(exported) == 1219
            assert len({r['cnpj'] for r in exported}) == 1219
            assert {r['cnpj'] for r in exported} == {r['cnpj'] for r in audit['rows']}
            for scope in ['cvm', 'b3']:
                cohort = [r for r in audit['rows'] if scope == 'cvm' or r['trading_status'] == 'equity_identified']
                summary = audit['summary'][scope]
                assert len(cohort) == summary['denominator']
                keys = ('fcf', 'identity', 'quantities', 'prices', 'events', 'capital_date')
                for size in range(1, 7):
                    for subset in combinations(keys, size):
                        members = {r['cnpj'] for r in cohort if all(r['requirements'][k] for k in subset)}
                        saved = summary['intersections']['+'.join(subset)]
                        assert len(members) == saved['count'] and members == set(saved['members'])
                assert sum(r['yield_percent'] is not None for r in cohort) == summary['yield_complete']
            if phase == 'after':
                run_dir = ROOT / 'data/runs' / run_id
                assert (run_dir / 'requirements_matrix.csv').read_bytes() == (OUT / f'matrix_after_{scenario}.csv').read_bytes()
                assert (run_dir / 'requirements_matrix.csv').read_bytes() == (OUT / f'browser_matrix_{scenario}.csv').read_bytes()
                with (OUT / f'results_{scenario}.csv').open(encoding='utf-8-sig', newline='') as stream:
                    results = list(csv.DictReader(stream, delimiter=';'))
                assert len(results) == 1219
            checked.append({'phase': phase, 'scenario': scenario, 'run_id': run_id,
                            'companies': len(exported), 'intersections_per_scope': 63})
    documents = [ROOT / 'README.md'] + [ROOT / 'docs' / name for name in
                  ['RESULTADOS.md', 'VALIDACAO.md', 'MEMORIAS_REAIS.md', 'FONTES.md', 'ALINHAMENTO_TCC.md']]
    local_links = 0
    for doc in documents:
        content = doc.read_text(encoding='utf-8')
        assert '\ufffd' not in content and 'aquisi??' not in content, doc
        for target in re.findall(r'\]\(([^)]+)\)', content):
            target = target.split('#')[0]
            if not target or re.match(r'^[a-z]+://', target):
                continue
            assert (doc.parent / target).exists(), (doc, target)
            local_links += 1
    for name in browser['screenshots']:
        assert (OUT / 'telas' / name).stat().st_size > 1000
    # O manifesto exclui a si mesmo e o registro final, evitando referência circular.
    paths = set(documents)
    paths.update(ROOT / name for name in baseline['originals'])
    for folder in ['src', 'web', 'config', 'tests', 'scripts', 'docs/evidencias/etapa4']:
        paths.update(p for p in (ROOT / folder).rglob('*') if p.is_file()
                     and '__pycache__' not in p.parts and p.suffix != '.pyc')
    for runs in [comparison['before'], comparison['after']]:
        for run_id in runs.values():
            paths.update(p for p in (ROOT / 'data/runs' / run_id).iterdir() if p.is_file())
    paths -= {OUT / 'manifest_sha256.json', OUT / 'artifacts_checked.json'}
    manifest = {'checked_at': now(), 'runs': comparison['after'],
                'files': {p.relative_to(ROOT).as_posix(): sha(p) for p in sorted(paths)}}
    write_json(OUT / 'manifest_sha256.json', manifest)
    result = {'checked_at': now(), 'checks': checked, 'local_links': local_links,
              'screenshots': len(browser['screenshots']), 'javascript_errors': 0,
              'originals_intact': True, 'run_and_browser_csv_identical': True,
              'manifest_files': len(manifest['files']),
              'manifest_sha256': sha(OUT / 'manifest_sha256.json')}
    write_json(OUT / 'artifacts_checked.json', result)
    print(json.dumps(result, ensure_ascii=True, indent=2))


if __name__ == '__main__':
    main()
