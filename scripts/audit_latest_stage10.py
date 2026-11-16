"""Auditoria individual das 92 candidatas, com fatos novos sem transportar capital."""
from pathlib import Path
from datetime import date,timedelta
import csv,json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import read_json,write_json,digest,now
from fcf.cvm_monthly import parse_own_monthly,covers_treasury_invariance
OUT=ROOT/'docs/evidencias/etapa10/latest'
baseline=read_json(OUT.parent/'baseline.json');run=read_json(ROOT/'data/runs'/baseline['runs']['latest']/'results.json')
companies={c['cnpj']:c for c in run['companies']};index=read_json(OUT/'index.json')
monthly=read_json(OUT/'monthly_source_manifest.json');recent=read_json(OUT/'recent_event_source_manifest.json',[])
parsed=[]
for record in monthly:
    if record.get('status')!='retrieved':continue
    if digest(ROOT/record['file'])!=record['sha256']:raise ValueError('Fonte mensal alterada')
    company=companies[record['cnpj']]
    proof=parse_own_monthly(read_json(ROOT/record['extracted_pages']),record['cnpj'],
        [company['name'],company['document']['DENOM_CIA'],record['ipe']['Nome_Companhia']],record['ipe']['Data_Referencia'][:7])
    parsed.append({'cnpj':record['cnpj'],'source':record,'parsed':proof})
write_json(OUT/'monthly_facts.json',parsed)
rows=[];research=[]
for case in index['companies']:
    cid=case['cnpj'];company=companies[cid];own=[(p,f) for p in parsed if p['cnpj']==cid for f in p['parsed']['forms'] if f['own_issuer'] and not f['issues']]
    points=[];intervals=[]
    for klass in company['market']['classes']:
        available=[(p,f) for p,f in own if klass['class_id'] in f['closing']]
        best=max(available,key=lambda x:x[1]['period_end']) if available else None
        point={'class_id':klass['class_id'],'ticker':klass['ticker'],'annual_selected':company['document'],
            'baseline_issued':klass.get('issued'),'baseline_treasury':klass.get('treasury'),
            'baseline_position_date':klass.get('position_date'),'price_date':klass.get('price_date'),
            'price':klass.get('price'),'currency':klass.get('currency'),'adjusted':klass.get('adjusted'),
            'monthly_treasury':best[1]['closing'][klass['class_id']] if best else None,
            'monthly_position_date':best[1]['period_end'] if best else None,
            'monthly_source':best[0]['source'] if best else None,'issued_supported_by_monthly':False,
            'monthly_covers_original_interval':bool(best and covers_treasury_invariance(best[1],klass['class_id'],klass['position_date'],klass['price_date'])),
            'active_market_records_modified':False}
        point['needed']=[{'requirement':'capital_date','needed':f"Emitidas exatas de {klass['class_id']} com vigência compatível ao pregão {klass.get('price_date')}; o formulário de próprias não comprova emitidas."}]
        if best:
            end=best[1]['period_end'];price=klass['price_date']
            if price>end:
                gap_start=(date.fromisoformat(end)+timedelta(days=1)).isoformat()
                point['needed'].append({'requirement':'events','needed':f"Evolução completa de próprias {klass['class_id']} entre {gap_start} e {price}, partindo de {point['monthly_treasury']} no fechamento de {end}. O mês anterior não cobre esse intervalo."})
            else:
                point['needed'].append({'requirement':'events','needed':'Conciliar movimentos diários até o pregão dentro do mês; posição final não é posição retroativa automática.'})
        else:
            point['needed'].append({'requirement':'events','needed':f"Formulário/livro da própria emissora e quantidades exatas {klass['class_id']} entre {klass.get('position_date')} e {klass.get('price_date')}; os titulares diferentes e consolidado sem escopo próprio não são tesouraria da emissora."})
        points.append(point);intervals.extend(point['needed'])
    acts=[r for r in recent if r['cnpj']==cid]
    for act in acts:
        if act.get('file') and digest(ROOT/act['file'])!=act['sha256']:raise ValueError('Ato recente alterado')
    sources=[p['source'] for p in parsed if p['cnpj']==cid]+acts
    row={**case,'class_audit':points,'monthly_issuer_forms':len(own),'sources':sources,
        'recent_acts':[{'ipe':a['ipe'],'file':a.get('file'),'sha256':a.get('sha256'),'status':a['status'],
            'interpretation':'Assunto/data do índice localizam o ato; a aprovação não prova subscrição, crédito, cancelamento efetivo nem data da posição.'} for a in acts],
        'specific_missing':intervals,'status':'partial_monthly_treasury' if own else 'holder_scope_or_position_not_proven',
        'findings_limit':'Ausência de ato na seleção limitada não comprova invariância. Nenhum saldo mensal foi promovido para capitalização ou yield.',
        'source_attempts_recorded':len(sources)}
    rows.append(row)
    # Registros de pesquisa informativos, separados das posições/eventos ativos.
    if sources:
        d=company['document'];research.append({'cnpj':cid,'scenario':'latest','document_id':d['ID_DOC'],
            'reference':d['DT_REFER'],'version':d['VERSAO'],'status':'partial','checked_at':now(),
            'findings':f"Revisão mensal individual: {len(own)} formulário(s) próprios com saldos reconhecidos; {len(acts)} ato(s) recente(s) coletado(s). Mês, titular, data de entrega e aprovação foram separados.",
            'missing_information':intervals,'supporting_sources':sources,
            'audit_file':'docs/evidencias/etapa10/latest/individual_audit.json',
            'active_market_records_modified':False})
summary={'created_at':now(),'baseline_run':run['id'],'requested_date':run['as_of'],'companies':len(rows),
    'monthly_sources':len(monthly),'monthly_pdf_retrieved':sum(r.get('status')=='retrieved' for r in monthly),
    'own_issuer_forms_recognized':sum(r['monthly_issuer_forms'] for r in rows),
    'companies_with_own_monthly_point':sum(r['monthly_issuer_forms']>0 for r in rows),
    'recent_documents':len(recent),'recent_retrieved':sum(r.get('status')=='retrieved' for r in recent),
    'new_complete_yields_asserted':0,'active_market_records_modified':False,'rows':rows}
write_json(OUT/'individual_audit.json',summary);write_json(OUT/'research_updates.json',{'research':research})
with (OUT/'individual_audit.csv').open('w',encoding='utf-8-sig',newline='') as stream:
    fields=['cnpj','name','status','monthly_issuer_forms','class_audit','recent_acts','specific_missing','sources']
    writer=csv.DictWriter(stream,fieldnames=fields,delimiter=';');writer.writeheader()
    for row in rows:writer.writerow({k:json.dumps(row[k],ensure_ascii=False) if isinstance(row[k],(list,dict)) else row[k] for k in fields})
print(json.dumps({k:v for k,v in summary.items() if k!='rows'},ensure_ascii=True))
