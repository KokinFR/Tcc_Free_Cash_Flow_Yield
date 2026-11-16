"""Integra fatos documentais conferidos e preserva os snapshots anteriores."""
from pathlib import Path
import sys
import json

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import read_json,write_json,digest,now

OUT=ROOT/'docs/evidencias/etapa6'


def check_sources(sources,folder):
    for source in sources:
        if source.get('file') and source.get('sha256'):
            p=(folder/source['file']).resolve()
            assert p.is_relative_to(ROOT) and digest(p)==source['sha256'],p


def main():
    base=read_json(OUT/'baseline.json');target=ROOT/'data/market/bundle.json';bundle=read_json(target)
    before={s:read_json(ROOT/'data/runs'/rid/'results.json') for s,rid in base['runs'].items()}
    companies={s:{c['cnpj']:c for c in r['companies']} for s,r in before.items()}
    records=[];events=[e for e in bundle.get('events',[]) if e.get('review_group')!='stage6']
    positions=[p for p in bundle.get('capital',[]) if p.get('review_group')!='stage6']
    for kind,name in [('position','proposed_positions.json'),('event','proposed_events.json')]:
        for proposal in read_json(OUT/'historical'/name,[]):
            c=companies['current'][proposal['cnpj']];d=c['document']
            assert all(str(proposal[k])==str(d[v]) for k,v in [('document_id','ID_DOC'),('reference','DT_REFER'),('version','VERSAO')])
            check_sources(proposal['supporting_sources'],OUT/'historical')
            for q in proposal['expected_quantities']:
                old=next(a for a in c['market']['classes'] if a['class_id']==q['class_id'])
                assert int(old['issued_exact'])==int(q['issued']) and int(old['treasury_exact'])==int(q['treasury'])
                source=proposal['supporting_sources'][0]
                common={'cnpj':c['cnpj'],'document_id':d['ID_DOC'],'reference':d['DT_REFER'],'version':d['VERSAO'],
                    'class_id':q['class_id'],'kind':q['kind'],'source':source['url'],'location':str(source['pages'])+'; '+source['file'],
                    'supporting_sources':proposal['supporting_sources'],'review_group':'stage6'}
                if kind=='position':
                    record={**common,'issued':q['issued'],'treasury':q['treasury'],'scale':'1','precision':'exact',
                        'position_date':proposal['position_date'],'valid_to':proposal['valid_to'],'reconciliation_reason':proposal['reason']}
                    positions.append(record)
                else:
                    record={**common,'ticker':old.get('ticker'),'from_date':proposal['from_date'],'to_date':proposal['to_date'],
                        'status':'verified','reason':proposal['reason'],'evidence_kind':'capital_invariance','quantities':['issued','treasury']}
                    events.append(record)
                records.append(record)
    # Posições trimestrais independentes: identidade anual continua explícita.
    latest_rows=read_json(OUT/'latest/proposed_capital_rows.json',[])
    for p in latest_rows:
        d=companies['latest'][p['cnpj']]['document']
        assert all(str(p[k])==str(d[v]) for k,v in [('document_id','ID_DOC'),('reference','DT_REFER'),('version','VERSAO')])
        assert p['position_date']>d['DT_REFER'] and p['precision']=='exact_override'
        assert p.get('capital_document_id') and p.get('source_reference')==p['position_date']
        assert p['source'] and p['reconciliation_reason'] and p['scale']=='1'
        positions.append({**p,'review_group':'stage6'})
    research=[];replaced=set()
    cohorts={}
    for scenario,folder in [('current','historical'),('latest','latest')]:
        members=read_json(OUT/f'candidates_before_{scenario}.json')
        cohorts[scenario]={'baseline_run_id':base['runs'][scenario],'members':[{'cnpj':r['cnpj'],'issues':json.loads(r['issues']),
            'requirements':{k:r[k+'_valid']=='True' for k in ['fcf','identity','quantities','prices','events','capital_date']},
            'quote_dates':json.loads(r['quote_dates'])} for r in members]}
        findings=read_json(OUT/folder/'findings.json')
        assert {r['cnpj'] for r in findings}=={r['cnpj'] for r in members}
        for finding in findings:
            d=companies[scenario][finding['cnpj']]['document'];gaps=finding.get('missing_information') or []
            if isinstance(gaps,str):gaps=[{'requirement':'events','missing':gaps}] if finding['status']!='sufficient' else []
            research.append({**finding,'scenario':scenario,'document_id':d['ID_DOC'],'reference':d['DT_REFER'],
                'version':d['VERSAO'],'missing_information':gaps})
            replaced.add((scenario,finding['cnpj']))
    research.extend(r for r in bundle.get('capital_event_research',[]) if (r.get('scenario'),r.get('cnpj')) not in replaced)
    bundle.update(capital=positions,events=events,capital_event_research=research)
    bundle.setdefault('audit_cohorts',{})['stage6']=cohorts
    bundle.setdefault('manifest',{})['stage6']={'registered_at':now(),'capital_rows':len(latest_rows),'new_retrospective_records':len(records),
        'source_files':{str(p.relative_to(ROOT)):digest(p) for p in [OUT/'historical/findings.json',OUT/'latest/findings.json']}}
    reviews=read_json(ROOT/'config/accounting_reviews.json')
    for proposal in read_json(OUT/'historical/proposed_accounting_reviews.json',[]):
        check_sources(proposal['supporting_sources'],OUT/'historical')
        reviews=[r for r in reviews if (r['cnpj'],r['document_id'])!=(proposal['cnpj'],proposal['document_id'])]
        reviews.append(proposal)
    write_json(ROOT/'config/accounting_reviews.json',reviews)
    write_json(target,bundle)
    write_json(OUT/'registered_evidence.json',{'registered_at':now(),'retrospective':records,'latest_capital':latest_rows,
        'accounting_reviews':read_json(OUT/'historical/proposed_accounting_reviews.json',[]),'bundle_sha256':digest(target)})
    print(json.dumps({'retrospective_records':len(records),'latest_capital_rows':len(latest_rows),'audit_cohort_sizes':{s:len(c['members']) for s,c in cohorts.items()}}))


if __name__=='__main__':main()
