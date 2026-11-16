"""Registra revisões documentais conferidas, sem alterar quantidades ou preços.

O programa valida identidade, contagens e hashes; a suficiência econômica dos
documentos foi revista e está descrita nas fontes, não é inferida por palavras.
"""
from pathlib import Path
import csv
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import read_json,write_json,digest,now
from fcf.market_batch import import_tables

OUT=ROOT/'docs/evidencias/etapa5'


def main():
    baseline=read_json(OUT/'baseline.json')
    original=read_json(ROOT/'data/runs'/baseline['runs']['current']/'results.json')
    companies={c['cnpj']:c for c in original['companies']}
    target=ROOT/'data/market'
    bundle=read_json(target/'bundle.json')
    events=[e for e in bundle.get('events',[]) if e.get('review_group')!='stage5']
    proposals=read_json(OUT/'historical/proposed_events.json')
    registered=[]
    for proposal in proposals:
        c=companies[proposal['cnpj']];doc=c['document']
        assert c['yield_percent'] is None and c['flow']['fcf'] is not None
        assert proposal['document_id']==doc['ID_DOC'] and proposal['reference']==doc['DT_REFER']
        assert str(proposal['version'])==str(doc['VERSAO'])
        assert proposal['scenario']=='current' and proposal['event_kind']=='capital_invariance'
        assert [proposal['from_date'],proposal['to_date']]==['2025-12-30','2025-12-31']
        assert proposal['supporting_sources']
        for source in proposal['supporting_sources']:
            path=OUT/'historical'/source['file']
            assert digest(path)==source['sha256'],path
            assert source['url'].startswith('https://') and source['pages']
        for q in proposal['expected_quantities']:
            share=next(a for a in c['market']['classes'] if a['class_id']==q['class_id'])
            assert share['kind']==q['kind']
            assert int(share['issued_exact'])==int(q['issued'])
            assert int(share['treasury_exact'])==int(q['treasury'])
            source=proposal['supporting_sources'][0]
            event={'cnpj':c['cnpj'],'document_id':doc['ID_DOC'],'reference':doc['DT_REFER'],'version':doc['VERSAO'],
                'class_id':q['class_id'],'ticker':share.get('ticker') or '',
                'from_date':proposal['from_date'],'to_date':proposal['to_date'],'status':'verified',
                'source':source['url'],'location':'; '.join(f"{s['file']}: páginas {s['pages']}, IPE {s['ipe_protocol']}" for s in proposal['supporting_sources']),
                'reason':proposal['reason'],'evidence_kind':'capital_invariance','quantities':['issued','treasury'],
                'supporting_sources':proposal['supporting_sources'],'observed_events':proposal['observed_events'],
                'expected_issued':q['issued'],'expected_treasury':q['treasury'],'review_group':'stage5'}
            events.append(event);registered.append(event)
    folder=ROOT/'config/market_import_stage5';folder.mkdir(parents=True,exist_ok=True)
    fields=list(dict.fromkeys(k for e in events for k in e))
    with (folder/'events.csv').open('w',encoding='utf-8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader()
        for event in events:
            writer.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v for k,v in event.items()})
    manifest=import_tables(folder,target)
    bundle=read_json(target/'bundle.json');research=[]
    for scenario,subdir in [('current','historical'),('latest','latest')]:
        findings=read_json(OUT/subdir/'findings.json')
        run=read_json(ROOT/'data/runs'/baseline['runs'][scenario]/'results.json')
        by_id={c['cnpj']:c for c in run['companies']}
        for finding in findings:
            doc=by_id[finding['cnpj']]['document']
            gaps=finding.get('missing_information') or []
            if isinstance(gaps,str):
                gaps=[{'requirement':'events','missing':gaps}] if gaps and finding['status']!='sufficient' else []
            research.append({**finding,'missing_information':gaps,'scenario':scenario,'document_id':doc['ID_DOC'],
                             'reference':doc['DT_REFER'],'version':doc['VERSAO']})
    bundle['capital_event_research']=research
    bundle.setdefault('manifest',{})['stage5']={'registered_at':now(),'companies':len(proposals),
        'class_reviews':len(registered),'research_company_scenarios':len(research),
        'research_files':{str(p.relative_to(ROOT)):digest(p) for p in [OUT/'historical/findings.json',OUT/'latest/findings.json',OUT/'historical/proposed_events.json']}}
    write_json(target/'bundle.json',bundle)
    write_json(OUT/'registered_evidence.json',{'registered_at':now(),'reviews':registered,
               'bundle_sha256':digest(target/'bundle.json'),'manifest':manifest})
    print(json.dumps({'companies':len(proposals),'class_reviews':len(registered),'research_company_scenarios':len(research)}))


if __name__=='__main__':main()
