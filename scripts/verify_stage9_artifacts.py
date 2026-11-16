"""Integridade e recálculo numérico, separados da revisão econômica documental."""
from pathlib import Path
from decimal import Decimal
import sys,json,gzip,hashlib
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'src'),str(ROOT/'scripts')]
from fcf.storage import read_json,write_json,digest,latest_run,now
from fcf.capital import economic_capital_fact
from fcf.cash_components import component_breakdown
from report_stage8 import signature
OUT=ROOT/'docs/evidencias/etapa9'


def main():
    baseline=read_json(OUT/'baseline.json');runs={s:latest_run(s) for s in ['current','latest']}
    preserved=[];numerators=[];memories=[];changed_yields=[];quote_files={};sources={};original17=[]
    for name,sha in {**baseline['previous_run_files'],**baseline['originals'],**baseline['snapshot_files']}.items():
        assert digest(ROOT/name)==sha,('baseline_file_changed',name);preserved.append(name)
    stage7=read_json(ROOT/'docs/evidencias/etapa8/baseline.json')
    for scenario,run in runs.items():
        old=read_json(ROOT/'data/runs'/baseline['runs'][scenario]/'results.json');before={c['cnpj']:c for c in old['companies']}
        ancestors=read_json(ROOT/'data/runs'/stage7['runs'][scenario]/'results.json')
        after={c['cnpj']:c for c in run['companies']};assert set(before)==set(after)
        for prior in ancestors['companies']:
            if prior['yield_percent'] is not None:
                assert signature(prior)==signature(after[prior['cnpj']]),('original17_changed',scenario,prior['cnpj'])
                original17.append({'scenario':scenario,'cnpj':prior['cnpj'],'unchanged':True})
        assert sum(c['yield_percent'] is not None for c in after.values())==run['calculated']
        assert sum(c['market']['market_cap'] is not None for c in after.values())==run['market_complete']
        for c in run['companies']:
            b=before[c['cnpj']];assert c['document']==b['document'],('document_changed',c['cnpj'])
            f,m=c['flow'],c['market']
            if any(f[k]!=b['flow'][k] for k in ['fco','capex','fcf']):
                numerators.append({'scenario':scenario,'cnpj':c['cnpj'],'before':{k:b['flow'][k] for k in ['fco','capex','fcf']},
                                   'after':{k:f[k] for k in ['fco','capex','fcf']},'issues':f['issues']})
            if b['yield_percent'] is not None and signature(b)!=signature(c):
                assert any(a.get('review') for a in f['accounts']) or f['issues'] or m['issues'],('unexplained_prior_yield_change',c['cnpj'])
                changed_yields.append({'scenario':scenario,'cnpj':c['cnpj'],'before':b['yield_percent'],'after':c['yield_percent']})
            if f['fcf'] is not None:
                assert not f['issues'] and not f['period']['annualized']
                assert f['period']['end']==c['document']['DT_REFER']
                assert Decimal(str(f['fco']))-Decimal(str(f['capex']))==Decimal(str(f['fcf']))
                contributions=[Decimal(str(a['capex_contribution'])) for a in f['accounts'] if a['code'].startswith('6.02.') and a.get('capex_contribution') is not None]
                assert sum(contributions,Decimal(0))==Decimal(str(f['capex'])),('capex_contribution_mismatch',c['cnpj'])
            for a in f['accounts']:
                proof=a.get('component_review')
                if not proof:continue
                original=Decimal(str(a['value_brl']));parts=proof['components']
                assert sum((Decimal(p['value_brl_exact']) for p in parts),Decimal(0))==original
                assert sum((Decimal(p['capex_contribution_exact']) for p in parts),Decimal(0))==Decimal(proof['capex_contribution_exact'])
                source=ROOT/proof['source_file'];assert digest(source)==proof['source_sha256']
                sources[source.relative_to(ROOT).as_posix()]=proof['source_sha256']
            if c['yield_percent'] is None:continue
            assert c['eligibility']['eligible'] and not c['issues'] and all(m['checks'].values())
            value=Decimal(0)
            for share in m['classes']:
                issued,treasury=Decimal(share['issued_exact']),Decimal(share['treasury_exact'])
                assert issued>=treasury>=0 and issued-treasury==Decimal(share['outstanding_exact'])
                if issued==treasury:continue
                assert share['currency']=='BRL' and share['adjusted'] is False and share.get('price_source')
                assert share.get('quantity_source') or (m.get('evidence') or {}).get('capital_scale_source')
                value+=(issued-treasury)*Decimal(str(share['price']))
                q=share.get('price_evidence') or {}
                if q.get('snapshot'):quote_files[q['snapshot']]=q['snapshot_sha256']
            assert value>0 and abs(value-Decimal(m['market_cap_exact']))<=Decimal('.01')
            assert abs(100*Decimal(str(f['fcf']))/value-Decimal(str(c['yield_percent'])))<=Decimal('.00000001')
            memories.append({'scenario':scenario,'cnpj':c['cnpj'],'run_id':run['id'],'numerical_reconciliation':True})
        manifest=read_json(ROOT/'data/runs'/run['id']/'implementation_manifest.json')
        for name,sha in manifest['files'].items():assert digest(ROOT/name)==sha,('code_changed_after_run',name)
    for path in OUT.glob('registered_*.json'):
        for s in read_json(path).get('source_files_verified',[]):sources[s['file']]=s['sha256']
    for name,sha in sources.items():assert digest(ROOT/name)==sha,('primary_source_changed',name)
    price_checks=[]
    for name,sha in quote_files.items():
        path=Path(name);path=path if path.is_absolute() else ROOT/path
        raw=path.read_bytes();payload=gzip.decompress(raw) if path.suffix=='.gz' else raw
        assert hashlib.sha256(payload).hexdigest()==sha
        price_checks.append({'file':str(path),'json_payload_sha256':sha,'physical_file_sha256':hashlib.sha256(raw).hexdigest()})
    tests=read_json(OUT/'tests_after.json');assert tests['passed']
    for name,sha in tests['implementation'].items():assert digest(ROOT/name)==sha,('code_changed_after_tests',name)
    bundle=read_json(ROOT/'data/runs'/runs['current']['id']/'market_bundle.json')
    rejected={economic_capital_fact(r['record']) for r in bundle.get('rejected_capital_evidence',[]) if r.get('status')=='rejected_for_valuation'}
    for point in bundle['capital']:
        try:fact=economic_capital_fact(point)
        except ValueError:continue
        assert fact not in rejected,('rejected_fact_active',point)
    result={'checked_at':now(),'passed':True,'runs':{s:r['id'] for s,r in runs.items()},
            'scope':'Integridade, vínculos e recálculo. Não é certificação econômica independente de todas as rubricas do universo.',
            'baseline_files_and_originals_preserved':len(preserved),'complete_memories_verified':memories,
            'numerator_changes':numerators,'previous_yield_changes':changed_yields,'original17':original17,
            'primary_physical_sources_verified':len(sources),'price_snapshots_verified':price_checks,
            'rejected_facts_active':0,'unit_tests':tests['tests_run']}
    write_json(OUT/'financial_verification.json',result)
    name='financial_verification_'+result['checked_at'].replace(':','-').replace('+','_')+'.json';write_json(OUT/name,result)
    print(json.dumps({k:v for k,v in result.items() if k not in ['complete_memories_verified','numerator_changes','price_snapshots_verified','original17']},ensure_ascii=True))

if __name__=='__main__':main()
