"""Matriz auditável: mede interseções reais sem alterar decisões financeiras."""
from itertools import combinations
from collections import Counter
import csv
import io
import json
from .normalization import cnpj

REQUIREMENTS=('fcf','identity','quantities','prices','events','capital_date')


def requirements_audit(companies,bundle=None,scenario='current'):
    bundle=bundle or {};rows=[]
    for c in companies:
        d=c['document'];f=c['flow'];m=c['market'];e=m.get('evidence') or {}
        target=m.get('valuation_date') or d['DT_REFER']
        assets=[dict(a,active_at_scenario=bool(a.get('valid_from','9999')<=target<=a.get('valid_to','0000')))
                for a in bundle.get('assets',[]) if cnpj(a.get('cnpj',''))==c['cnpj'] and str(a.get('cvm','')).zfill(6)==str(c['cvm']).zfill(6)]
        classes=[]
        for s in m.get('classes',[]):
            q=s.get('price_evidence') or {}
            classes.append({k:s.get(k) for k in ['class_id','kind','ticker','tradable','identity_source','identity_conflict',
                'issued','issued_exact','treasury','treasury_exact','outstanding','outstanding_exact','precision',
                'quantity_source','quantity_location','position_date','price','price_date','price_provider','price_source','currency','adjusted','value_exact']}
                | {'quote_requested_date':q.get('requested_date'),'quote_collected_at':q.get('collected_at'),
                   'adjustment_basis':q.get('adjustment_basis'),'unit_evidence':s.get('unit_evidence'),
                   'provider_status':s.get('yfinance_status',s.get('provider_status'))})
        flags={'fcf':f.get('fcf') is not None,**{k:bool(m.get('checks',{}).get(k)) for k in REQUIREMENTS if k!='fcf'}}
        account_issues=f.get('issues',[])
        document_ok=bool(c.get('statement') and not d.get('selection_issues') and not c.get('statement_assessment',{}).get('issues'))
        common_bad=any(i.startswith(('periodo','conta_duplicada','dfc_')) for i in c.get('issues',[]) if not i.startswith('classe:'))
        fco_valid=document_ok and not common_bad and f.get('fco') is not None and not any(i.startswith('fco_') for i in account_issues)
        capex_valid=document_ok and not common_bad and f.get('capex') is not None and not any(i.startswith(('capex_','revisao_contabil_')) for i in set(account_issues+c.get('issues',[])))
        accounting_rows=[{k:a.get(k) for k in ['code','description','raw_value','raw_representation','scale','currency','value_brl','value_state','declared_zero','decision','capex_contribution','observation','reason','normalization_issue']} for a in f.get('accounts',[])]
        rows.append({'cnpj':c['cnpj'],'cvm':c['cvm'],'name':c['name'],'scenario':scenario,'valuation_date':target,
            'trading_status':c.get('trading_status','identity_unresolved'),'document':d,'statement':c.get('statement'),
            'fco':f.get('fco'),'capex':f.get('capex'),'fcf':f.get('fcf'),'provisional_fcf':f.get('provisional_fcf'),
            'fco_valid':fco_valid,'capex_valid':capex_valid,
            'accounting_status':f.get('status'),'accounting_issues':account_issues,'accounts':accounting_rows,
            'requirements':flags,'scale_valid':bool(m.get('checks',{}).get('scale')),'capital_scale':e.get('capital_scale'),
            'capital_position_date':m.get('position_date'),'capital_valid_to':e.get('position_valid_to'),
            'capital_raw':c.get('capital_raw',[]),'capital_reconciliation':m.get('capital_reconciliation'),
            'assets':assets,'classes':classes,'quote_dates':m.get('quote_dates',[]),
            'classes_with_quote':[s.get('class_id') for s in classes if s.get('price') is not None],
            'classes_without_quote':[s.get('class_id') for s in classes if s.get('price') is None and s.get('outstanding_exact')!='0' and s.get('outstanding') not in {0,'0'}],
            'events':{'verified':flags['events'],'reason':e.get('events_review'),'source':e.get('events_review_source'),
                      'interval':e.get('events_interval'),'location':e.get('events_location')},
            'market_cap':m.get('market_cap'),'partial_value':m.get('partial_value'),'yield_percent':c.get('yield_percent'),
            'supplier_estimates':[{'symbol':o.get('query',{}).get('symbol'),'collected_at':o.get('collected_at'),
                                   'market_cap':o.get('info',{}).get('marketCap'),'used_in_valuation':False} for o in m.get('supplier_observations',[])],
            'issues':c.get('issues',[]),'warnings':c.get('warnings',[])})
    summary={}
    for scope,cohort in [('cvm',rows),('b3',[r for r in rows if r['trading_status']=='equity_identified'])]:
        denominator=len(cohort);sets={k:{r['cnpj'] for r in cohort if r['requirements'][k]} for k in REQUIREMENTS}
        intersections={}
        for size in range(1,len(REQUIREMENTS)+1):
            for keys in combinations(REQUIREMENTS,size):
                members=set.intersection(*(sets[k] for k in keys))
                intersections['+'.join(keys)]={'count':len(members),'members':sorted(members)}
        complete=sum(r['yield_percent'] is not None for r in cohort)
        quartet=sets['fcf']&sets['identity']&sets['quantities']&sets['prices']
        summary[scope]={'denominator':denominator,'counts':{k:len(v) for k,v in sets.items()},
            'yield_complete':complete,'yield_coverage_percent':100*complete/denominator if denominator else None,
            'quartet_count':len(quartet),'quartet_members':sorted(quartet),'intersections':intersections,
            'quartet_blockers':dict(Counter(i for r in cohort if r['cnpj'] in quartet for i in set(r['issues']))),
            'issue_frequencies':dict(Counter(i for r in cohort for i in set(r['issues'])))}
    return {'scenario':scenario,'rows':rows,'summary':summary}


def matrix_csv(audit):
    stream=io.StringIO(newline='')
    fields=['cnpj','cvm','name','scenario','valuation_date','trading_status','document_id','reference','received','version','statement',
        'fco','capex','fcf','provisional_fcf','accounting_status','fco_valid','capex_valid','fcf_valid','identity_valid','quantities_valid','scale_valid',
        'prices_valid','events_valid','capital_date_valid','capital_position_date','capital_valid_to','capital_scale',
        'quote_dates','classes_with_quote','classes_without_quote','market_cap','partial_value','yield_percent','issues','warnings',
        'assets','classes','events','accounts','accounting_issues','capital_raw','capital_reconciliation','supplier_estimates']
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
