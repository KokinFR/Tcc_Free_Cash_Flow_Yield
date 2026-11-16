"""Replay das DFCs anuais imutáveis antes/depois das equivalências explícitas."""
from pathlib import Path
from collections import defaultdict
import csv
import importlib.util
import json
import sys
import zipfile

ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(ROOT/'src'))
from fcf.accounting import analyze_cashflow,classify
from fcf.storage import read_json,write_json,digest
from fcf.selection import match_document
from fcf.collection import read_csv_member
from fcf.reviews import review_matches
from fcf.normalization import cnpj

OUT=Path(__file__).resolve().parent/'independent_review'/'replay_v3'
OUT.mkdir(parents=True,exist_ok=False)
old_path=ROOT/'docs/evidencias/etapa8/antes/src/fcf/accounting.py'
spec=importlib.util.spec_from_file_location('fcf.accounting_before8',old_path)
old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
baseline=read_json(ROOT/'docs/evidencias/etapa8/baseline.json')
rid=baseline['runs']['current'];run=read_json(ROOT/'data/runs'/rid/'results.json')
reviews=read_json(ROOT/'data/runs'/rid/'accounting_reviews.json',[])
sources={s['name']:s for s in run['sources']}
groups=defaultdict(list)
for c in run['companies']:
    if c.get('statement'):groups[c['document']['archive'],c['statement']].append(c)
gains=[];losses=[];changed=[];unchanged_valid=0;replayed=0;source_exports=[]
exports=OUT/'annual_inputs';exports.mkdir(exist_ok=True)
for (archive_name,statement),companies in groups.items():
    source=sources[archive_name];archive=ROOT/source['snapshot']
    assert digest(archive)==source['sha256']
    year=archive_name[-8:-4];member=f'dfp_cia_aberta_{statement}_{year}.csv'
    with zipfile.ZipFile(archive) as z:frame=read_csv_member(z,member)
    # Cada CNPJ é indexado uma vez; match_document não percorre o arquivo
    # inteiro novamente para cada documento selecionado.
    company_frames={key:part for key,part in frame.groupby(frame['CNPJ_CIA'].map(cnpj),sort=False)}
    for c in companies:
        d=c['document'];selected=match_document(company_frames[c['cnpj']],d)
        if selected.empty:continue
        matched=[r for r in reviews if review_matches(r,d,statement)]
        assert len(matched)<=1
        review=matched[0] if matched else None
        before=old.analyze_cashflow(selected,review);after=analyze_cashflow(selected,review);replayed+=1
        financial_before=(before['fco'],before['capex'],before['fcf'])
        financial_after=(after['fco'],after['capex'],after['fcf'])
        if c['flow']['fcf'] is not None:
            if financial_before!=financial_after:
                losses.append({'cnpj':c['cnpj'],'name':c['name'],'document':d,'before':financial_before,'after':financial_after,'issues':after['issues']})
            else:unchanged_valid+=1
        if financial_before==financial_after and before['issues']==after['issues']:continue
        old_accounts={a['code']:a for a in before['accounts']}
        differences=[{'code':a['code'],'description':a['description'],'raw_value':a['raw_value'],'scale':a['scale'],'currency':a['currency'],
                      'value_brl':a['value_brl'],'decision_before':old_accounts[a['code']]['decision'],'decision_after':a['decision'],'reason_after':a['reason']}
                     for a in after['accounts'] if a['decision']!=old_accounts[a['code']]['decision']]
        residual=[i for i in c['issues'] if i not in c['market']['issues'] and i not in before['issues'] and not i.startswith('eligibilidade:')]
        row={'cnpj':c['cnpj'],'name':c['name'],'document':d,'statement':statement,'period':after['period'],
             'before_fco':before['fco'],'before_capex':before['capex'],'before_fcf':before['fcf'],
             'after_fco':after['fco'],'after_capex':after['capex'],'after_fcf':after['fcf'],
             'before_issues':before['issues'],'after_issues':after['issues'],'residual_documentary_issues':residual,
             'account_changes':differences,'market_checks':c['market']['checks'],'market_cap':c['market']['market_cap'],
             'market_issues':c['market']['issues'],'eligibility':c['eligibility'],
             'source':{'url':source.get('url'),'sha256':source['sha256'],'snapshot':source['snapshot'],'member':member}}
        changed.append(row)
        if before['fcf'] is None and after['fcf'] is not None and not residual:
            gains.append(row)
            path=exports/f"{c['cnpj']}_{d['ID_DOC']}_dfc.csv"
            selected.to_csv(path,sep=';',index=False,encoding='utf-8-sig')
            source_exports.append({'cnpj':c['cnpj'],'document':d,'export':path.relative_to(ROOT).as_posix(),'sha256':digest(path),'rows':len(selected),
                                   'source_url':source.get('url'),'source_sha256':source['sha256'],'source_snapshot':source['snapshot'],'csv_member':member})
write_json(OUT/'semantic_changes.json',changed);write_json(OUT/'semantic_fcf_gains.json',gains);write_json(OUT/'semantic_prior_valid_changes.json',losses)
write_json(exports/'manifest.json',source_exports)
for name,rows in [('semantic_fcf_gains.csv',gains),('semantic_changes.csv',changed)]:
    if not rows:continue
    with (OUT/name).open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]),delimiter=';');writer.writeheader()
        for row in rows:writer.writerow({k:json.dumps(v,ensure_ascii=False,allow_nan=False) if isinstance(v,(dict,list)) else v for k,v in row.items()})
summary={'baseline_run':rid,'baseline_code_sha256':digest(old_path),'after_code_sha256':digest(ROOT/'src/fcf/accounting.py'),
         'replayed_documents':replayed,'numeric_or_issue_changes':len(changed),'new_valid_fcfs':len(gains),'prior_valid_numerators_unchanged':unchanged_valid,
         'prior_valid_changes':losses,'new_fcfs_with_identity_quantities_prices':sum(all(r['market_checks'][k] for k in ['identity','quantities','prices']) for r in gains),
         'new_fcfs_with_complete_market':sum(r['market_cap'] is not None for r in gains)}
write_json(OUT/'semantic_replay_summary.json',summary);print(json.dumps(summary,ensure_ascii=True))
