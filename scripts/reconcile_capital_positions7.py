"""Executa coleta real em cópia isolada, retendo posições/fontes anteriores."""
from collections import defaultdict
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from fcf.capital import collect_capital, capital_record_id
from fcf.storage import read_json, write_json, digest


def main():
    out = ROOT / 'docs/evidencias/etapa7/capital'
    destination = out / 'reprocessado'
    current = read_json(ROOT / 'data/market/bundle.json', {})
    write_json(destination / 'bundle.json', current)
    report = collect_capital(destination, progress=lambda m: print(m, flush=True))
    after = read_json(destination / 'bundle.json')
    previous_ids = {capital_record_id(p) for p in current.get('capital', [])}
    after_ids = {capital_record_id(p) for p in after['capital']}
    assert previous_ids <= after_ids, 'A coleta perdeu evidências anteriores.'
    groups = defaultdict(list)
    for p in after['capital']:
        groups[p['cnpj'], p['document_id'], p['class_id']].append(p)
    multidate = [{'cnpj': k[0], 'document_id': k[1], 'class_id': k[2],
                  'dates': sorted({r.get('position_date') or r['reference'] for r in values}),
                  'record_ids': [r['capital_record_id'] for r in values]}
                 for k, values in groups.items() if len({r.get('position_date') or r['reference'] for r in values}) > 1]
    summary = {'bundle_before_sha256': digest(ROOT / 'data/market/bundle.json'),
               'bundle_isolated_sha256': digest(destination / 'bundle.json'),
               'rows_before': len(current.get('capital', [])), 'rows_after': len(after['capital']),
               'previous_facts_preserved': previous_ids <= after_ids,
               'added_evidence_ids': sorted(after_ids - previous_ids),
               'multidate_groups': multidate, 'multidate_group_count': len(multidate),
               'collection': report,
               'newly_recovered_identities': {c: [r for r in after['capital'] if r['cnpj'] == c]
                                            for c in ['09346601000125', '02351144000118', '52270350000171']},
               'applied_to_main_bundle': False}
    write_json(out / 'reconciliation.json', summary)
    print(json.dumps({k: summary[k] for k in ['rows_before', 'rows_after', 'previous_facts_preserved', 'multidate_group_count']}, ensure_ascii=True))


if __name__ == '__main__':main()
