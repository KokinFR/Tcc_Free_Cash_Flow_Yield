"""Confere matrizes, fontes, implementação e preservação sem rede/escrita em runs."""
from pathlib import Path
from collections import defaultdict
import json,csv,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import read_json,write_json,digest
from fcf.capital import capital_record_id
OUT=ROOT/'docs/evidencias/etapa7'
baseline=read_json(OUT/'baseline.json');comparison=read_json(OUT/'comparison.json');browser=read_json(OUT/'browser.json')
assert browser['passed'] and browser['runs']==comparison['after']
assert read_json(OUT/'tests_after.json')['passed']
for name,sha in {**baseline['previous_run_files'],**baseline['originals']}.items():assert digest(ROOT/name)==sha,name
for saved in read_json(OUT/'intermediate_runs.json')['runs'].values():
    for name,sha in saved['files'].items():assert digest(ROOT/name)==sha,name
summary={};preserved=0;annual_same=0
for s,rid in comparison['after'].items():
    folder=ROOT/'data/runs'/rid;run=read_json(folder/'results.json');before=read_json(ROOT/'data/runs'/baseline['runs'][s]/'results.json')
    old={c['cnpj']:c for c in before['companies']};audit=read_json(OUT/f'matrix_after_{s}.json')
    assert len(audit['rows'])==run['universe']==len({r['cnpj'] for r in audit['rows']})
    assert (OUT/f'matrix_after_{s}.csv').read_bytes()==(folder/'requirements_matrix.csv').read_bytes()==(OUT/f'browser_matrix_{s}.csv').read_bytes()
    assert sum(audit['summary']['cvm']['primary_causes'].values())==run['universe']
    assert sum(run['eligibility_summary']['states'].values())==run['universe']
    for c in run['companies']:
        b=old[c['cnpj']]
        assert c['document']==b['document']
        assert all(c['flow'][key]==b['flow'][key] for key in ['fco','capex','fcf'])
        annual_same+=1
        if b['yield_percent'] is not None:
            assert (c['yield_percent'],c['rank'],c['market']['market_cap'])==(b['yield_percent'],b['rank'],b['market']['market_cap'])
            oldclasses={x['class_id']:x for x in b['market']['classes']}
            for x in c['market']['classes']:
                previous=oldclasses[x['class_id']]
                for key in ['issued_exact','treasury_exact','price','price_date']:
                    assert x.get(key)==previous.get(key),(c['cnpj'],key)
            preserved+=1
        if c['yield_percent'] is not None:assert c['eligibility']['eligible'] and not c['issues']
        assert 'valor_mercado_nao_positivo_finito' not in c['issues'] or c['market']['valuation_state']=='invalid'
    for name,sha in read_json(folder/'implementation_manifest.json')['files'].items():assert digest(ROOT/name)==sha,name
    for source in run['sources']:assert digest(ROOT/source['snapshot'])==source['sha256']
    summary[s]={'id':rid,'universe':run['universe'],'fcfs':run['fcf_available'],'yields':run['calculated'],
        'eligible':run['eligibility_summary']['states']['eligible'],'quartet':audit['summary']['cvm']['quartet_count'],
        'pending_candidates':len(read_json(OUT/f'candidates_after_{s}.json')),
        'matrix_sha256':digest(OUT/f'matrix_after_{s}.csv')}
before=read_json(OUT/'bundle_before.json');after=read_json(ROOT/'data/market/bundle.json')
assert {capital_record_id(r) for r in before['capital']}<={capital_record_id(r) for r in after['capital']}
def multi(rows):
    groups=defaultdict(set)
    for r in rows:groups[r['cnpj'],r['document_id'],r['class_id']].add(r.get('position_date') or r.get('reference'))
    return sum(len(v)>1 for v in groups.values())
sources=read_json(OUT/'research/new_source_manifest.json')
for source in sources:
    p=OUT/'research'/source['file'];assert digest(p)==source['sha256'],p
result={'passed':True,'scenarios':summary,'annual_documents_and_values_unchanged':annual_same,
        'prior_yields_components_and_ranks_preserved':preserved,'source_hashes_verified':len(sources),
        'capital_facts_before':len(before['capital']),'capital_facts_after':len(after['capital']),
        'multidate_groups_before':multi(before['capital']),'multidate_groups_after':multi(after['capital']),
        'all_previous_capital_facts_retained':True,'old_runs_and_originals_preserved':True,
        'browser_csv_matches_saved_run_and_report':True,'implementation_hashes_match':True}
write_json(OUT/'artifacts_checked.json',result);print(json.dumps(result,ensure_ascii=True))
