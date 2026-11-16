"""Matriz auditável: mede interseções reais sem alterar decisões financeiras."""
from itertools import combinations
from collections import Counter
import csv
import io
import json
from .normalization import cnpj
from .accounting import account_audit, accounting_observations
from .blockers import blocker_tree
from .market_batch import assets_at

REQUIREMENTS=('fcf','identity','quantities','prices','events','capital_date')


def temporal_intervals(classes, evidence, document):
    """Expõe datas observadas, sem convertê-las em prova de invariância."""
    intervals=[]
    for share in classes:
        if share.get('outstanding_exact')=='0' or share.get('outstanding') in {0,'0'}:
            continue
        position=share.get('position_date') or evidence.get('position_date')
        quote=share.get('price_date')
        intervals.append({'class_id':share.get('class_id'),'ticker':share.get('ticker'),
            'position_date':position,'quote_date':quote,
            'required_interval':sorted([position,quote]) if position and quote else None,
            'direction':('same_date' if position==quote else 'forward' if position<quote else 'backward') if position and quote else 'unknown',
            'needs_reconciliation':position!=quote if position and quote else None})
    return intervals


def requirements_audit(companies,bundle=None,scenario='current'):
    bundle=bundle or {};rows=[]
    for c in companies:
        d=c['document'];f=c['flow'];m=c['market'];e=m.get('evidence') or {}
        target=m.get('valuation_date') or d['DT_REFER']
        effective_assets=assets_at(bundle,d,target)
        assets=[dict(a,raw_interval_contains_scenario=bool(a.get('valid_from','9999')<=target<=a.get('valid_to','0000')),
                     active_at_scenario=any(x.get('ticker')==a.get('ticker') and x.get('class_id')==a.get('class_id') for x in effective_assets))
                for a in bundle.get('assets',[]) if cnpj(a.get('cnpj',''))==c['cnpj'] and str(a.get('cvm','')).zfill(6)==str(c['cvm']).zfill(6)]
        classes=[]
        for s in m.get('classes',[]):
            q=s.get('price_evidence') or {}
            classes.append({k:s.get(k) for k in ['class_id','kind','ticker','tradable','identity_source','identity_conflict',
                'issued','issued_exact','treasury','treasury_exact','outstanding','outstanding_exact','precision',
                'quantity_source','quantity_location','position_date','position_valid_to','position_basis','position_time','position_timezone','price','price_date','price_provider','price_source','currency','adjusted','value_exact','identity_valid_from','identity_valid_to','identity_price_compatible','identity_class_reviews']}
                | {'quote_requested_date':q.get('requested_date'),'quote_collected_at':q.get('collected_at'),
                   'adjustment_basis':q.get('adjustment_basis'),'unit_evidence':s.get('unit_evidence'),
                   **{k:s.get(k) for k in ['position_records','quantity_conflict','quantity_conflict_reason','source_reference','capital_document_id','capital_document_type','capital_document_version','position_sources','quantity_sources','conflict_dates']},
                   'provider_status':s.get('yfinance_status',s.get('provider_status'))})
        flags={'fcf':f.get('fcf') is not None,**{k:bool(m.get('checks',{}).get(k)) for k in REQUIREMENTS if k!='fcf'}}
        account_issues=f.get('issues',[])
        document_ok=bool(c.get('statement') and not d.get('selection_issues') and not c.get('statement_assessment',{}).get('issues'))
        common_bad=any(i.startswith(('periodo','conta_duplicada','dfc_')) for i in c.get('issues',[]) if not i.startswith('classe:'))
        fco_valid=document_ok and not common_bad and f.get('fco') is not None and not any(i.startswith('fco_') or i=='revisao_contabil_invalida:6.01' for i in account_issues)
        capex_valid=document_ok and not common_bad and f.get('capex') is not None and not any(i.startswith('capex_') or i.startswith('revisao_contabil_') and not i.endswith(':6.01') for i in set(account_issues+c.get('issues',[])))
        audited_accounts=[account_audit(a,account_issues) for a in f.get('accounts',[])]
        observations=accounting_observations(audited_accounts)
        accounting_rows=[{k:a.get(k) for k in ['code','description','raw_value','raw_representation','scale','currency','value_brl','value_state','declared_zero',
            'economic_decision','decision','classification_status','classification_message','calculation_status','calculation_message','blocks_fcf','blocking_issues',
            'zero_treatment','capex_contribution','component_review','documentary_conflict','observation','reason','normalization_issue','review_source']} for a in audited_accounts]
        research=[r for r in bundle.get('capital_event_research',[]) if r.get('cnpj')==c['cnpj']
                  and r.get('scenario')==scenario and r.get('document_id')==d['ID_DOC']
                  and r.get('reference')==d['DT_REFER'] and str(r.get('version'))==str(d['VERSAO'])]
        intervals=temporal_intervals(m.get('classes',[]),e,d)
        missing=[]
        if not flags['events']:
            missing.append({'requirement':'events','code':'eventos_societarios_nao_verificados',
                'class_intervals':intervals,
                'needed':'Evidência das alterações ou invariância de emitidas e tesouraria, por classe, somente entre a posição e o pregão utilizados; aprovação ou divulgação não substitui vigência efetiva.'})
        if not flags['capital_date'] and scenario=='latest':
            missing.append({'requirement':'capital_date','code':'posicao_acionaria_nao_comprovada_no_fechamento_atual',
                'needed':'Posição total emitida e em tesouraria por classe no pregão, ou posição anterior conciliada até ele com quantidades exatas e fontes próprias.'})
        for finding in research:
            missing.extend({**gap,'origin':'source_research'} for gap in (finding.get('missing_information') or [])
                           if not flags.get(gap.get('requirement'),False))
        rows.append({'cnpj':c['cnpj'],'cvm':c['cvm'],'name':c['name'],'scenario':scenario,'valuation_date':target,
            'trading_status':c.get('trading_status','identity_unresolved'),'document':d,'statement':c.get('statement'),
            'annual_period':f.get('period'),'exercise':d.get('exercise',d['DT_REFER'][:4]),
            'fco':f.get('fco'),'capex':f.get('capex'),'fcf':f.get('fcf'),'provisional_fcf':f.get('provisional_fcf'),
            'fco_valid':fco_valid,'capex_valid':capex_valid,
            'accounting_status':f.get('status'),'accounting_issues':account_issues,'accounts':accounting_rows,
            'eligibility':c.get('eligibility'),'blockers':c.get('blockers') or blocker_tree(c.get('issues',[]),c.get('eligibility')),
            'primary_cause':(c.get('blockers') or blocker_tree(c.get('issues',[]),c.get('eligibility')))['primary']['requirement'],
            'valuation_state':m.get('valuation_state'),'reconstruction_state':m.get('reconstruction_state'),'component_coverage':m.get('component_coverage'),
            'accounting_observations':observations,'accounting_observation_count':len(observations),
            'accounting_blocking_item_count':sum(a['blocks_fcf'] for a in audited_accounts),
            'zero_capex_basis':f.get('zero_capex_basis'),
            'requirements':flags,'scale_valid':bool(m.get('checks',{}).get('scale')),'capital_scale':e.get('capital_scale'),
            'capital_position_date':m.get('position_date'),'capital_valid_to':e.get('position_valid_to'),
            'capital_scale_sources':e.get('capital_scale_sources'),'capital_scale_basis':e.get('capital_scale_basis'),
            'position_dates_by_class':e.get('position_dates_by_class'),'conflict_dates':e.get('conflict_dates'),
            'capital_raw':c.get('capital_raw',[]),'capital_reconciliation':m.get('capital_reconciliation'),
            'assets':assets,'effective_assets':effective_assets,'identity_period_reviews':[r for r in bundle.get('identity_period_reviews',[]) if r.get('cnpj')==c['cnpj']],
            'classes':classes,'quote_dates':m.get('quote_dates',[]),
            'classes_with_quote':[s.get('class_id') for s in classes if s.get('price') is not None],
            'classes_without_quote':[s.get('class_id') for s in classes if s.get('price') is None and s.get('outstanding_exact')!='0' and s.get('outstanding') not in {0,'0'}],
            'events':{'verified':flags['events'],'reason':e.get('events_review'),'source':e.get('events_review_source'),
                      'interval':e.get('events_interval'),'required_interval':e.get('events_required_interval'),
                      'class_intervals':intervals,'class_checks':e.get('events_class_checks'),
                      'location':e.get('events_location'),'reviews':e.get('events_reviews_applicable',[])},
            'missing_evidence':missing,
            'source_research':research,
            'quote_date_audit':m.get('date_audit',[]),
            'market_cap':m.get('market_cap'),'partial_value':m.get('partial_value'),'yield_percent':c.get('yield_percent'),
            'supplier_estimates':[{'symbol':o.get('query',{}).get('symbol'),'collected_at':o.get('collected_at'),
                                   'market_cap':o.get('info',{}).get('marketCap'),'used_in_valuation':False} for o in m.get('supplier_observations',[])],
            'issues':c.get('issues',[]),'warnings':c.get('warnings',[])})
    summary={}
    for scope,cohort in [('cvm',rows),('b3',[r for r in rows if r['trading_status']=='equity_identified']),
                         ('eligible',[r for r in rows if (r.get('eligibility') or {}).get('eligible')])]:
        denominator=len(cohort);sets={k:{r['cnpj'] for r in cohort if r['requirements'][k]} for k in REQUIREMENTS}
        intersections={}
        for size in range(1,len(REQUIREMENTS)+1):
            for keys in combinations(REQUIREMENTS,size):
                members=set.intersection(*(sets[k] for k in keys))
                intersections['+'.join(keys)]={'count':len(members),'members':sorted(members)}
        complete=sum(r['yield_percent'] is not None for r in cohort)
        quartet=sets['fcf']&sets['identity']&sets['quantities']&sets['prices']
        summary[scope]={'denominator':denominator,'counts':{k:len(v) for k,v in sets.items()},
            'primary_causes':dict(Counter(r['primary_cause'] for r in cohort)),
            'accounting_observation_count':sum(r['accounting_observation_count'] for r in cohort),
            'companies_with_accounting_observations':sum(bool(r['accounting_observations']) for r in cohort),
            'accounting_blocking_item_count':sum(r['accounting_blocking_item_count'] for r in cohort),
            'yield_complete':complete,'yield_coverage_percent':100*complete/denominator if denominator else None,
            'quartet_count':len(quartet),'quartet_members':sorted(quartet),'intersections':intersections,
            'quartet_blockers':dict(Counter(i for r in cohort if r['cnpj'] in quartet for i in set(r['issues']))),
            'issue_frequencies':dict(Counter(i for r in cohort for i in set(r['issues'])))}
    return {'scenario':scenario,'rows':rows,'summary':summary}


def matrix_csv(audit):
    stream=io.StringIO(newline='')
    fields=['cnpj','cvm','name','scenario','valuation_date','trading_status','document_id','reference','received','version','statement','exercise','annual_period',
        'fco','capex','fcf','provisional_fcf','accounting_status','fco_valid','capex_valid','fcf_valid','identity_valid','quantities_valid','scale_valid',
        'prices_valid','events_valid','capital_date_valid','capital_position_date','capital_valid_to','capital_scale',
        'quote_dates','classes_with_quote','classes_without_quote','market_cap','partial_value','yield_percent','issues','warnings',
        'assets','effective_assets','identity_period_reviews','classes','events','missing_evidence','source_research','quote_date_audit','accounts','accounting_issues',
        'accounting_observations','accounting_observation_count','accounting_blocking_item_count','zero_capex_basis',
        'capital_raw','capital_reconciliation','supplier_estimates','eligibility','primary_cause','blockers','valuation_state','reconstruction_state','component_coverage',
        'capital_scale_sources','capital_scale_basis','position_dates_by_class','conflict_dates']
    writer=csv.DictWriter(stream,fieldnames=fields,delimiter=';');writer.writeheader()
    for r in audit['rows']:
        row={k:r.get(k) for k in fields}
        row.update(document_id=r['document'].get('ID_DOC'),reference=r['document'].get('DT_REFER'),received=r['document'].get('DT_RECEB'),version=r['document'].get('VERSAO'))
        row.update({k+'_valid':v for k,v in r['requirements'].items()})
        for k,v in row.items():
            if isinstance(v,(dict,list)):row[k]=json.dumps(v,ensure_ascii=False,allow_nan=False)
            if isinstance(row[k],str) and row[k].startswith(('=','+','-','@','\t','\r')):row[k]="'"+row[k]
        writer.writerow(row)
    return '\ufeff'+stream.getvalue()


def capital_events_audit(run,matrix,bundle):
    """Mantém a coorte inicial consultável, inclusive após resolver uma pendência."""
    scenario=run.get('scenario','current')
    cohort=bundle.get('audit_cohorts',{}).get('stage6',{}).get(scenario,{})
    before={r['cnpj']:r for r in cohort.get('members',[])}
    if not cohort:
        before={r['cnpj']:{'cnpj':r['cnpj']} for r in matrix['rows'] if r['yield_percent'] is None
                and all(r['requirements'][k] for k in ('fcf','identity','quantities','prices'))}
    rows=[]
    for row in matrix['rows']:
        if row['cnpj'] not in before:continue
        statuses={f.get('status') for f in row['source_research']}
        state='complete' if row['yield_percent'] is not None else 'documentary_conflict' if 'conflict' in statuses else 'pending_documentation'
        rows.append({**row,'case_status':state,'before':before[row['cnpj']],
                     'remaining_requirements':[k for k,v in row['requirements'].items() if not v]})
    return {'run_id':run['id'],'scenario':scenario,'baseline_run_id':cohort.get('baseline_run_id'),
            'date_audit':run.get('market_date_audit'),'rows':rows,'count':len(rows),
            'status_counts':dict(Counter(r['case_status'] for r in rows))}
