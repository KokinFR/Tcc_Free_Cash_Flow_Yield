"""Confere memórias, regressões e hashes dos resultados publicados."""
from pathlib import Path
from decimal import Decimal
from datetime import date,datetime
from zoneinfo import ZoneInfo
import json,sys,gzip,hashlib
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'src'),str(ROOT/'scripts')]
from fcf.storage import read_json,write_json,digest,latest_run,now
from fcf.capital import economic_capital_fact
from report_stage8 import signature
from register_stage8_identity_corrections import verify_review_sources
OUT=ROOT/'docs/evidencias/etapa8';baseline=read_json(OUT/'baseline.json')
preserved=[];memories=[];numerators=[];sources={};implementation=[]
for name,sha in {**baseline['previous_run_files'],**baseline['originals']}.items():
    assert digest(ROOT/name)==sha,name;preserved.append(name)
runs={s:latest_run(s) for s in ['current','latest']}
for s,r in runs.items():
    old=read_json(ROOT/'data/runs'/baseline['runs'][s]/'results.json');prior={c['cnpj']:c for c in old['companies']}
    assert set(prior)=={c['cnpj'] for c in r['companies']}
    assert sum(c['yield_percent'] is not None for c in r['companies'])==r['calculated']
    assert sum(c['market']['market_cap'] is not None for c in r['companies'])==r['market_complete']
    for c in r['companies']:
        b=prior[c['cnpj']];assert c['document']==b['document'],('document_selection_changed',s,c['cnpj'])
        if b['flow']['fcf'] is not None:
            assert all(c['flow'][k]==b['flow'][k] for k in ['fco','capex','fcf']),('previous_numerator_changed',s,c['cnpj'])
            numerators.append((s,c['cnpj']))
        if b['yield_percent'] is not None:assert signature(c)==signature(b),('previous_complete_yield_changed',s,c['cnpj'])
        if c['yield_percent'] is None:continue
        f,m=c['flow'],c['market'];assert c['eligibility']['eligible'] and not c['issues'] and all(m['checks'].values())
        assert not f['period']['annualized'] and f['period']['end']==c['document']['DT_REFER']
        assert abs(Decimal(str(f['fco']))-Decimal(str(f['capex']))-Decimal(str(f['fcf'])))<=Decimal('.01')
        value=Decimal(0)
        for cls in m['classes']:
            issued,treasury=Decimal(cls['issued_exact']),Decimal(cls['treasury_exact']);assert issued>=treasury>=0
            assert issued-treasury==Decimal(cls['outstanding_exact'])
            if issued==treasury:continue
            quantity_source=cls.get('quantity_source') or (m.get('evidence') or {}).get('capital_scale_source')
            assert cls['currency']=='BRL' and cls['adjusted'] is False and cls['identity_source'] and quantity_source and cls['price_source']
            q=cls.get('price_evidence') or {};target=r['as_of'] if s=='latest' else c['document']['DT_REFER']
            assert 0<=(date.fromisoformat(target)-date.fromisoformat(cls['price_date'])).days<=7
            if q.get('collected_at'):
                collection=datetime.fromisoformat(q['collected_at']).astimezone(ZoneInfo('America/Sao_Paulo')).date()
                assert date.fromisoformat(cls['price_date'])<=collection
            if q.get('snapshot'):
                sources[str(Path(q['snapshot']))]=q['snapshot_sha256']
            value+=(issued-treasury)*Decimal(str(cls['price']))
        assert value>0 and abs(value-Decimal(m['market_cap_exact']))<=Decimal('.01')
        assert abs(Decimal(str(c['yield_percent']))-100*Decimal(str(f['fcf']))/value)<=Decimal('.00000001')
        memories.append({'scenario':s,'cnpj':c['cnpj'],'run_id':r['id'],'financial_identity_verified':True})
    manifest=read_json(ROOT/'data/runs'/r['id']/'implementation_manifest.json')
    for name,sha in manifest['files'].items():assert digest(ROOT/name)==sha,('implementation_changed_after_run',name)
    implementation.append({'scenario':s,'run_id':r['id'],'files_verified':len(manifest['files'])})
bundle=read_json(ROOT/'data/runs'/runs['current']['id']/'market_bundle.json')
partial_conflicts=[]
for company in ['09346601000125','00000000000191','01545826000107']:
    c=next(c for c in runs['current']['companies'] if c['cnpj']==company)
    assert c['market']['market_cap'] is None and c['yield_percent'] is None
    assert any(s.get('quantity_conflict') for s in c['market']['classes']),('documentary_conflict_not_preserved',company)
    partial_conflicts.append({'cnpj':company,'quantity_conflict':True,'arbitrary_source_selection':False})
rejected={economic_capital_fact(r['record']) for r in bundle.get('rejected_capital_evidence',[]) if r.get('status')=='rejected_for_valuation'}
active=set()
for r in bundle['capital']:
    try:active.add(economic_capital_fact(r))
    except ValueError:pass # Vale legado sem escala/data permanece pendente e preservada.
assert not active&rejected
for r in bundle.get('identity_class_reviews',[]):verify_review_sources(r,OUT/'identity')
for log in OUT.glob('registered_*.json'):
    for s in read_json(log).get('source_files_verified',[]):sources[str(ROOT/s['file'])]=s['sha256']
price_hashes=[]
for name,sha in sources.items():
    source=Path(name)
    if source.suffix=='.gz':
        actual=hashlib.sha256(gzip.decompress(source.read_bytes())).hexdigest()
        price_hashes.append({'file':name,'recorded_json_payload_sha256':sha,'compressed_file_sha256':digest(source)})
    else:actual=digest(source)
    assert actual==sha,name
tests=read_json(OUT/'tests_after.json');assert tests['passed']
for name,sha in tests['implementation'].items():assert digest(ROOT/name)==sha,('implementation_changed_after_tests',name)
result={'checked_at':now(),'passed':True,'runs':{s:r['id'] for s,r in runs.items()},'complete_memories_verified':memories,
    'baseline_numerators_unchanged_per_scenario':{s:sum(a==s for a,c in numerators) for s in runs},
    'baseline_files_and_originals_preserved':len(preserved),'physical_source_and_price_snapshot_hashes_verified':len(sources),
    'implementation_manifests':implementation,'rejected_facts_active':0,'known_rejected_facts':len(rejected),'unit_tests':tests['tests_run'],
    'price_snapshot_hash_basis':'snapshot_sha256 in yfinance is the SHA-256 of uncompressed UTF-8 JSON, as recorded by the provider adapter; compressed file hashes are listed separately.',
    'price_snapshots_verified':price_hashes,'partial_conflict_regressions':partial_conflicts}
write_json(OUT/'financial_verification.json',result)
print(json.dumps({k:v for k,v in result.items() if k not in ['complete_memories_verified','implementation_manifests','price_snapshots_verified']},ensure_ascii=True))
