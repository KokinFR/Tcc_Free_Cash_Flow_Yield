"""Relatório offline e imutável da integração, relativo à baseline preservada."""
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
import argparse
import csv
import json
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from fcf.storage import read_json, latest_run, digest, write_json
from fcf.calculations import is_rankable
from fcf.collection import read_csv_member
from fcf.selection import match_document

EVIDENCE = ROOT/'docs/evidencias/integracao_metodologia'
CASES = ['33000167000101', '84429695000111', '02421421000111', '33592510000154',
         '89637490000145', '15141799000103', '08364948000138', '91983056000169']


def csv_file(path, rows):
    if not rows:
        return
    with path.open('x', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter=';')
        writer.writeheader()
        for row in rows:
            writer.writerow({k: json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v for k, v in row.items()})


def counts(run):
    cs = run['companies']
    return {'run': run['id'], 'as_of': run['as_of'], 'universe': len(cs),
            'fcf_validated': sum(c['flow']['fcf'] is not None for c in cs),
            'market_complete': sum(c['market']['market_cap'] is not None for c in cs),
            'yield_complete': sum(c['yield_percent'] is not None for c in cs),
            'public_rankable': sum(is_rankable(c) for c in cs),
            'pending': sum(c['yield_percent'] is None for c in cs),
            'primary_causes': dict(Counter(c['blockers']['primary']['requirement'] for c in cs)),
            'eligibility_reasons': dict(Counter(c['eligibility']['reason'] for c in cs if not c['eligibility']['eligible'])),
            'financially_valid_but_pending': dict(Counter(c['blockers']['primary']['requirement']
                for c in cs if c['flow']['fcf'] is not None and c['yield_percent'] is None)),
            'all_issues_overlap': dict(Counter(i.split(':')[0] for c in cs for i in set(c['issues'])))}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--reprocess', action='store_true', help='Novas execuções somente com cache local, sem rede')
    args = parser.parse_args()
    baseline = read_json(EVIDENCE/'baseline.json')
    if args.reprocess:
        from fcf.pipeline import process
        for scenario in ('current', 'latest'):
            process(scenario=scenario, refresh=False, market_provider='cached', reconcile_capital=False,
                    progress=lambda message: print(message, flush=True))
    out = EVIDENCE/datetime.now(timezone.utc).strftime('report_%Y%m%dT%H%M%S%f')
    out.mkdir(parents=True, exist_ok=False)
    after = {s: latest_run(s) for s in ('current', 'latest')}
    before = {s: read_json(ROOT/'data/runs'/baseline['runs'][s]/'results.json') for s in after}
    report = {'before': {s: counts(r) for s, r in before.items()},
              'after': {s: counts(r) for s, r in after.items()}}
    # Arquivos anteriores, configurações, notebook e dados brutos não podem mudar.
    preserved = {name: digest(ROOT/name) == sha for name, sha in baseline['preserved_files'].items()
                 if not name.startswith(('src/', 'web/'))}
    transitions = []
    for name, unchanged in preserved.items():
        if unchanged:
            continue
        verified = False
        if name.startswith('config/'):
            for path in sorted((ROOT/'docs/evidencias/estabilizacao').glob('configuration_transition_*.json')):
                transition = read_json(path)
                if (transition.get('path') == name and transition.get('before_sha256') == baseline['preserved_files'][name]
                        and transition.get('after_sha256') == digest(ROOT/name)
                        and transition.get('change') == 'append_document_bound_review'):
                    previous = (ROOT/transition['before_copy']).resolve()
                    assert previous.is_relative_to(ROOT.resolve())
                    assert digest(previous) == transition['before_sha256']
                    original, current = read_json(previous), read_json(ROOT/name)
                    assert isinstance(original, list) and current[:len(original)] == original
                    transitions.append({'evidence': path.relative_to(ROOT).as_posix(), **transition})
                    verified = True
        assert verified, 'Alteração de insumo sem preservação/vínculo: '+name
    report['preserved_inputs'] = preserved
    report['documented_configuration_transitions'] = transitions
    report['public_gate_matches_new_runs'] = all(
        is_rankable(c) == (c['yield_percent'] is not None) for r in after.values() for c in r['companies'])
    assert report['public_gate_matches_new_runs']
    report['new_runs_hashes'] = {s: digest(ROOT/'data/runs'/r['id']/'results.json') for s, r in after.items()}
    report['implementation_matches'] = {s: all(digest(ROOT/name) == sha for name, sha in
        read_json(ROOT/'data/runs'/r['id']/'implementation_manifest.json')['files'].items()) for s, r in after.items()}
    assert all(report['implementation_matches'].values())
    differences, pending, sources = [], [], []
    for scenario, run in after.items():
        prev = {c['cnpj']: c for c in before[scenario]['companies']}
        for c in run['companies']:
            o = prev[c['cnpj']]
            differences.append({'scenario': scenario, 'cnpj': c['cnpj'], 'name': c['name'],
                'document_before': o['document']['ID_DOC'], 'document_after': c['document']['ID_DOC'],
                'fcf_before': o['flow']['fcf'], 'fcf_after': c['flow']['fcf'],
                'market_before': o['market']['market_cap'], 'market_after': c['market']['market_cap'],
                'yield_before': o['yield_percent'], 'yield_after': c['yield_percent'],
                'rank_before': o['rank'], 'rank_after': c['rank'],
                'reason': c['eligibility']['reason'], 'issues': c['issues']})
            if c['yield_percent'] is None:
                pending.append({'scenario': scenario, 'cnpj': c['cnpj'], 'name': c['name'],
                    'primary_cause': c['blockers']['primary']['requirement'], 'issues': c['issues'],
                    'eligibility': c['eligibility']['state'], 'reason': c['eligibility']['reason']})
            for check in c['flow'].get('source_checks', []):
                sources.append({'scenario': scenario, 'cnpj': c['cnpj'], **check})
    csv_file(out/'comparison_by_company.csv', differences)
    csv_file(out/'pending_by_company.csv', pending)
    csv_file(out/'physical_accounting_sources.csv', sources)
    r = after['current']
    cases = [c for cid in CASES for c in r['companies'] if c['cnpj'] == cid]
    write_json(out/'cases.json', cases)
    notebook = next(ROOT.glob('*.ipynb'))
    raw_notebook = read_json(notebook)
    report['notebook'] = {'file': notebook.name, 'sha256': digest(notebook), 'cells': len(raw_notebook['cells']),
        'requested_version_4_present': (ROOT/'DRE DFP analise - dados CVM - FCF yield(4).ipynb').exists(),
        'executed': False}
    write_json(out/'notebook_cells_and_outputs.json', raw_notebook['cells'])
    write_json(out/'summary.json', report)
    outliers = sorted([c for c in r['companies'] if is_rankable(c) and abs(c['yield_percent']) > 30],
                      key=lambda c: -abs(c['yield_percent']))
    # 30% é apenas um recorte de inspeção relativo à heurística do notebook.
    # Não modifica, restringe ou reescala o ranking.
    inspections = []
    for c in outliers:
        doc = c['document']
        with zipfile.ZipFile(ROOT/'data/raw'/doc['archive']) as z:
            frame = match_document(read_csv_member(z, f"dfp_cia_aberta_{c['statement']}_{doc['DT_REFER'][:4]}.csv"), doc)
        inspections.append({'cnpj': c['cnpj'], 'name': c['name'], 'yield_percent': c['yield_percent'],
            'fco': c['flow']['fco'], 'capex': c['flow']['capex'], 'fcf': c['flow']['fcf'],
            'market_cap': c['market']['market_cap'], 'classes': c['market']['classes'],
            'checks': c['market']['checks'], 'dfc_rows': frame.to_dict('records'), 'document': doc})
    write_json(out/'extreme_yields_origin_audit.json', inspections)
    lines = ['# Resultados reproduzíveis da integração', '', '| Cenário | Antes: FCF / capital / yield | Depois: FCF / capital / yield | Pendentes depois |',
             '|---|---:|---:|---:|']
    for s in after:
        b, a = report['before'][s], report['after'][s]
        lines.append(f"| {s} | {b['fcf_validated']} / {b['market_complete']} / {b['yield_complete']} | {a['fcf_validated']} / {a['market_complete']} / {a['yield_complete']} | {a['pending']} |")
    lines += ['', '## Pendências por causa principal', '', '| Causa (uma por companhia) | current | latest |', '|---|---:|---:|']
    for cause in ('eligibility', 'annual_document', 'fcf', 'quantities', 'prices', 'events', 'capital_date'):
        lines.append(f"| {cause} | {report['after']['current']['primary_causes'].get(cause,0)} | {report['after']['latest']['primary_causes'].get(cause,0)} |")
    lines += ['', '## Oito casos solicitados', '', '| Companhia / DFP | FCO | CAPEX | FCF | Capital | Yield % |', '|---|---:|---:|---:|---:|---:|']
    for c in cases:
        vals = [c['flow'][k] for k in ('fco', 'capex', 'fcf')] + [c['market']['market_cap'], c['yield_percent']]
        lines.append(f"| {c['name']} / {c['document']['ID_DOC']} | " + ' | '.join('pendente' if v is None else f'{v:.6f}' for v in vals) + ' |')
    lines += ['', '## Fontes e preservação', '',
        'Arquivos brutos, notebook, configurações e resultados iniciais: hashes conferidos sem alteração.',
        'As verificações de implementação dos novos runs correspondem ao código final.',
        'O arquivo cases.json contém os documentos, fórmulas, classes, datas e diagnósticos completos.',
        'comparison_by_company.csv inclui todo o universo antes/depois, sem apagar pendências.',
        'extreme_yields_origin_audit.json conserva a DFC e as classes na origem de cada yield extremo.']
    (out/'RESULTADOS.md').write_text('\n'.join(lines)+'\n', encoding='utf-8')
    print(json.dumps({'report': out.relative_to(ROOT).as_posix(), 'after': report['after']}, ensure_ascii=True), flush=True)


if __name__ == '__main__':
    main()
