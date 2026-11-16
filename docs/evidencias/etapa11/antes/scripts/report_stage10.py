"""Publish stage 10 from preserved runs; this command never processes financial data.

The baseline is frozen in etapa10/baseline.json. Final run IDs come from current
pointers or explicit arguments, which must still match those pointers. No expected
number of new FCFs, capitalizations or yields is a calculation input.
"""
from __future__ import annotations
import argparse
from collections import Counter
import copy
import json
from pathlib import Path
import re
import shutil
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'scripts')]
from fcf.storage import read_json,write_json,digest,now,latest_run
from fcf.diagnostics import REQUIREMENTS
from fcf.blockers import LABELS,ORDER
from report_stage7 import table
from coverage_stage10_queue import build as build_queue
import report_stage9 as previous

OUT=ROOT/'docs/evidencias/etapa10'
# Only helpers are reused. previous.main and previous.publish_documents are never called.
previous.OUT=OUT
money=previous.money;percent=previous.percent;csv_file=previous.csv_file
signature=previous.signature;comparison_record=previous.comparison_record
load_run=previous.load_run;validation_status=previous.validation_status
latest_research=previous.latest_research;entry=previous.entry
SMART='07594978000178';TIM='02421421000111';AZTE='52017473000103'
SEVEN={'00864214000106','02255187000108','03342704000130','61351532000168','61584140000149','84683408000103','88610191000154'}
CONFLICTS={'00242184000104','03220438000173','09295063000197','33611500000119','92665611000177','09042817000105','10760260000119'}
PRIORITY=SEVEN|{TIM,AZTE,SMART}|CONFLICTS

def display_text(value):
    """Translate presentation only; preserved research and evidence stay unchanged."""
    translations={
        'Issuer disclosure linking complete gross signed cash components to account 6.02.04, 2025 annual individual REAL/MIL.':
            'Abertura da emissora que vincule todos os componentes brutos de caixa, com seus sinais, à rubrica6.02.04 da DFC individual anual2025, emREAL/MIL.',
        'Complete annual cash and noncash reconciliation, split of mixed investing account by economic nature, and assignment of converted liabilities to original cash-flow lines.':
            'Conciliação anual completa entre caixa e transações sem caixa, abertura da rubrica mista de investimentos por natureza econômica e vínculo dos passivos convertidos às rubricas originais da DFC.'}
    return translations.get(value,value) if isinstance(value,str) else value

def simple_gap(gaps,limit=700):
    display=copy.deepcopy(gaps)
    for gap in display:
        if isinstance(gap,dict):
            for field in ['needed','reason','missing']:
                if field in gap:gap[field]=display_text(gap[field])
    return previous.simple_gap(display,limit)

def wiz_presentation(run):
    """Explain the issuer-stock conflict separately from a financing classification."""
    company=next((c for c in run['companies'] if c['cnpj']=='42278473000103'),None)
    if company is None:return ''
    stock=next((s for s in company['market'].get('classes',[]) if s.get('quantity_conflict')),None)
    if stock is None:return ''
    records=stock.get('position_records') or []
    dfp=next((p for p in records if (p.get('unit_evidence') or {}).get('method')=='exact_cross_source_counts'),None)
    own=next((p for p in records if (p.get('unit_evidence') or {}).get('method')=='field_bound_primary_sources_conflict_preserved'),None)
    if dfp is None or own is None:return ''
    d=company['document'];flow=company['flow']
    text='A Wiz tem FCF anual disponível de '+money(flow.get('fcf'))+', mas sua capitalização permanece bloqueada pela divergência de próprias: **'+str(dfp['treasury'])+' ON na DFP'+d['ID_DOC']+' v'+d['VERSAO']+' contra '+str(own['treasury'])+' ON no formulário próprio'+own['capital_document_id']+' v'+own['capital_document_version']+'**, ambos relativos à posição de '+str(own.get('position_date'))+'. O titular do formulário tem o mesmo CNPJ 42.278.473/0001-03 da emissora; o nome antigo não o transforma em uma investida. [Contraprova e fontes](evidencias/etapa10/capital/RESEARCH_v2.md).\n\n'
    lease=next((a for a in flow.get('accounts',[]) if a['code']=='6.03.14'),None)
    if lease and lease.get('decision')=='exclude' and not lease.get('blocks_fcf'):
        text+='Esse conflito de quantidades é separado dos arrendamentos: a rubrica '+lease['code']+' de '+money(abs(lease['value_brl']))+' foi mantida fora do CAPEX operacional, sem bloquear o FCF. O ponto pendente é conciliar ou retificar as quantidades próprias; a classificação de arrendamento não resolve o denominador. [Memória da Wiz](evidencias/etapa10/memorias/current_42278473000103.md).\n\n'
    return text

def implementation_scope_presentation():
    scope=read_json(OUT/'classifier/scope.json',{})
    monthly=read_json(OUT/'latest/individual_audit.json',{})
    integrity_tests=ROOT/'tests/test_source_integrity10.py'
    regressions=len(re.findall(r'^    def test_',integrity_tests.read_text(encoding='utf-8'),re.M)) if integrity_tests.is_file() else None
    text='## Implementação e alcance\n\n'
    text+='O classificador exige abertura de natureza e caixa para agregados de uma entidade; nomes como “Participações” ou “Investimentos, imobilizados” não bastam para incluir ou excluir o valor inteiro. '
    if scope.get('accounts') is not None:
        text+=f"A comparação dirigida examinou {scope['accounts']} contas, encontrou {scope.get('changed_decisions')} decisões alteradas e {len(scope.get('previous_available_fcf_companies_affected',[]))} companhias com FCF disponível no baseline afetadas. "
    text+='[Escopo da comparação](evidencias/etapa10/classifier/scope.json), [regressões antes](evidencias/etapa10/classifier/red.txt) e [depois](evidencias/etapa10/classifier/green_final.txt).\n\n'
    text+='O extrator de formulários mensais separa titulares e páginas de continuação, preserva conflitos entre saldos e declarações de operações, distingue zero de ausência e usa o mês declarado em vez da data de entrega. '
    if monthly.get('companies_with_own_monthly_point') is not None:
        text+=f"Foram reconhecidas posições próprias em {monthly['companies_with_own_monthly_point']} companhias; "
    text+='esses registros não comprovam ações emitidas nem estendem uma posição de outubro ao pregão de novembro. [Fatos extraídos](evidencias/etapa10/latest/monthly_facts.json), [auditoria por companhia](evidencias/etapa10/latest/individual_audit.json).\n\n'
    text+='O registrador distingue o SHA-256 do JSON descompactado da cotação do hash físico do arquivo gzip, preservando ambos sem alterar a cotação original. '
    if regressions is not None:text+=f"Há {regressions} regressões específicas de integridade da fonte na suíte registrada. "
    text+='[Registro da suíte e hashes de implementação](evidencias/etapa10/tests_after.json).\n\n'
    if (OUT/'verifier_attempt1.json').is_file():
        text+='A primeira tentativa do verificador falhou ao comparar o cabeçalho CSV por causa do BOM. A correção ajustou somente essa leitura; nenhum dado financeiro ou run foi alterado. [Tentativa preservada e diagnóstico](evidencias/etapa10/verifier_attempt1.json).\n\n'
    return text

def save_rows(name,rows):
    write_json(OUT/(name+'.json'),rows);csv_file(OUT/(name+'.csv'),rows)

def bound(note,row):
    doc=row['document'];binding=note.get('binding') or note
    return str(binding.get('cnpj'))==str(row['cnpj']) and all(str(binding.get(k))==str(doc.get(v)) for k,v in [('document_id','ID_DOC'),('reference','DT_REFER'),('version','VERSAO')])

def supplemental_research():
    """Research is report context; it cannot change any run flag or financial value."""
    notes=[]
    for folder in ['capital','coverage','accounting','latest']:
        base=OUT/folder
        paths=set(base.glob('research_updates*.json'))
        paths.update(base/f for f in ['remaining_case_reviews.json','case_dossiers.json','findings.json','individual_audit.json'])
        for path in sorted(paths):
            if not path.exists():continue
            data=read_json(path)
            rows=(data.get('research') or data.get('findings') or data.get('rows') or []) if isinstance(data,dict) else data
            if not isinstance(rows,list):continue
            for row in rows:
                if not isinstance(row,dict):continue
                row=copy.deepcopy(row)
                if path.name=='individual_audit.json':
                    d=row.get('annual_document') or {}
                    row.update(scenario='latest',binding={'cnpj':row.get('cnpj'),'document_id':d.get('ID_DOC'),'reference':d.get('DT_REFER'),'version':d.get('VERSAO')},
                        missing_information=row.get('specific_missing',[]),supporting_sources=row.get('sources',[]),
                        finding=row.get('findings_limit') or row.get('source_limitation'))
                b=row.get('binding') or row
                if not b.get('cnpj'):continue
                notes.append({**row,'cnpj':b['cnpj'],'report_source_file':path.relative_to(ROOT).as_posix(),'report_source_sha256':digest(path),'report_supplementary_context_only':True})
    return notes

def active_gaps(row,notes):
    flags=row['requirements'];gaps=previous.missing_information(row)
    specific=[]
    for n in notes:
        if not bound(n,row) or n.get('scenario',row['scenario'])!=row['scenario']:continue
        raw=n.get('missing_information') or []
        if isinstance(raw,str):raw=[{'requirement':'events','needed':raw}]
        if isinstance(raw,dict):raw=[raw]
        for gap in raw:
            if not isinstance(gap,dict):continue
            gap=copy.deepcopy(gap)
            if gap.get('requirement')=='shares':gap['requirement']='quantities'
            if previous.gap_active(gap,flags):specific.append({**gap,'origin':'stage10_supplementary_research','report_source_file':n['report_source_file']})
        missing=n.get('missing') or n.get('specific_missing_information')
        if missing and not flags['fcf']:
            specific.append({'requirement':'fcf','account':n.get('account'),'needed':missing,'origin':'stage10_supplementary_research','report_source_file':n['report_source_file']})
    # Specific dated research goes first; generic runtime diagnostics remain available.
    return list({json.dumps(g,sort_keys=True,ensure_ascii=False):g for g in specific+gaps}.values())

def write_memory(company,run,row,notes):
    path=previous.memory(company,run,row)
    relevant=[n for n in notes if bound(n,row) and n.get('scenario',run['scenario'])==run['scenario']]
    md=OUT/path;gaps=active_gaps(row,notes)
    text=md.read_text(encoding='utf-8')+'\n## Pesquisa específica da etapa 10\n\n'
    if relevant:
        for n in relevant:
            text+=str(n.get('finding') or n.get('reason') or n.get('conclusion') or 'Dossiê documental vinculado.')+'\n\n'
            text+='Registro: `'+n['report_source_file']+'`, SHA-256 `'+n['report_source_sha256']+'`. Este contexto de pesquisa não altera os valores e flags da execução.\n\n'
            for s in n.get('supporting_sources',[]):
                text+=f"- [Fonte primária]({s.get('url') or s.get('source')}): `{s.get('file')}`, SHA-256 `{s.get('sha256')}`, localizador `{s.get('pages') or s.get('location')}`.\n"
            text+='\n'
    else:text+='As fontes de capital, revisões de contas e intervalos efetivamente registrados constam nas seções anteriores e no JSON integral.\n\n'
    if gaps:text+=table(['Requisito','Informação específica ainda necessária'],[(g.get('requirement'),display_text(g.get('needed') or g.get('reason') or g.get('missing'))) for g in gaps])+'\n'
    else:text+='Nenhum requisito financeiro pendente neste contexto da execução.\n'
    md.write_text(text,encoding='utf-8')
    payload=read_json(md.with_suffix('.json'));payload['stage10_supplementary_research']=relevant;payload['active_information_missing']=gaps
    write_json(md.with_suffix('.json'),payload)
    return path

def scope_rows(audit,scope):
    return [r for r in audit['rows'] if scope=='cvm' or scope=='b3' and r['trading_status']=='equity_identified' or scope=='eligible' and (r.get('eligibility') or {}).get('eligible')]

def coverage_value(audit,scope,measure):
    rows=scope_rows(audit,scope)
    if measure=='market_cap':return sum(r.get('market_cap') is not None for r in rows)
    if measure in REQUIREMENTS:return audit['summary'][scope]['counts'][measure]
    return audit['summary'][scope][measure]

def run_metrics(run,audit):
    m=previous.run_metrics(run,audit)
    m['coverage']={scope:{'denominator':audit['summary'][scope]['denominator'],'yield_complete':audit['summary'][scope]['yield_complete'],
        'yield_coverage_percent':100*audit['summary'][scope]['yield_complete']/audit['summary'][scope]['denominator'] if audit['summary'][scope]['denominator'] else None,
        'quartet_count':audit['summary'][scope]['quartet_count'],'fcf':audit['summary'][scope]['counts']['fcf'],
        'capitalizations':coverage_value(audit,scope,'market_cap')} for scope in ['cvm','b3','eligible']}
    return m

def verify_preserved(manifest):
    checked=[]
    for path,h in {**manifest.get('previous_run_files',{}),**manifest.get('originals',{}),**manifest.get('snapshot_files',{})}.items():
        if not (ROOT/path).is_file() or digest(ROOT/path)!=h:raise ValueError('Arquivo preservado alterado ou ausente: '+path)
        checked.append({'file':path,'sha256':h})
    return checked

def summarize_comparison(before,after):
    """Flat financial fields make CSV inspection possible without parsing nested JSON."""
    row=copy.deepcopy(after)
    for prefix,company in [('before',before.get('before')),('after',before.get('after'))]:
        for key in ['fco','capex','fcf','capital','yield']:
            row[prefix+'_'+key]=company.get(key) if company else None
    return row

def main(argv=None):
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--current-run');ap.add_argument('--latest-run');args=ap.parse_args(argv)
    baseline=read_json(OUT/'baseline.json');preserved=verify_preserved(baseline)
    before={s:load_run(s,rid) for s,rid in baseline['runs'].items()}
    after={s:load_run(s,getattr(args,s+'_run')) for s in before};ids={s:r['id'] for s,r in after.items()}
    if any(before[s]['id']==ids[s] for s in before):raise ValueError('Reprocesse ambos os cenários após o baseline da etapa 10 antes de publicar.')
    if {s:latest_run(s)['id'] for s in after}!=ids:raise ValueError('IDs finais precisam corresponder aos ponteiros atuais antes da publicação.')
    notes=supplemental_research();focus=PRIORITY|{n['cnpj'] for n in notes};audits={};metrics=[]
    complete=[];new=[];new_fcfs=[];withdrawn_fcfs=[];comparisons=[];changes=[];old=[];pending=[];dates=[];cohorts=[];memories=[]
    priority_cases=[];final_candidates=[]
    individual_path=OUT/'latest/individual_audit.json'
    individual=read_json(individual_path,{})
    audited_latest_ids={r['cnpj'] for r in individual.get('rows',[])}
    for scenario in before:
        for phase,run in [('before',before[scenario]),('after',after[scenario])]:
            base=ROOT/'data/runs'/run['id'];audit=read_json(base/'requirements_matrix.json')
            if audit.get('scenario')!=scenario:raise ValueError('Matriz de outro cenário: '+run['id'])
            audits[phase,scenario]=audit
            for ext in ['csv','json']:
                src=base/('requirements_matrix.'+ext);dest=OUT/f'matrix_{phase}_{scenario}.{ext}'
                if dest.exists() and phase=='before' and digest(dest)!=digest(src):raise ValueError('Matriz baseline congelada divergente: '+str(dest))
                shutil.copyfile(src,dest)
        b=audits['before',scenario];a=audits['after',scenario]
        for scope in ['cvm','b3','eligible']:
            den_b=b['summary'][scope]['denominator'];den_a=a['summary'][scope]['denominator']
            for measure in list(REQUIREMENTS)+['denominator','quartet_count','yield_complete','market_cap']:
                vb=coverage_value(b,scope,measure);va=coverage_value(a,scope,measure)
                metrics.append({'scenario':scenario,'scope':scope,'measure':measure,'before':vb,'after':va,'delta':va-vb,
                    'before_percent_of_scope':100*vb/den_b if den_b and measure!='denominator' else None,
                    'after_percent_of_scope':100*va/den_a if den_a and measure!='denominator' else None})
        by_b={c['cnpj']:c for c in before[scenario]['companies']};by_a={c['cnpj']:c for c in after[scenario]['companies']};rows_a={r['cnpj']:r for r in a['rows']}
        initial={r['cnpj'] for r in b['rows'] if r['yield_percent'] is None and all(r['requirements'][k] for k in ['fcf','identity','quantities','prices'])}
        capital=read_json(ROOT/'data/runs'/after[scenario]['id']/'market_bundle.json').get('capital',[])
        for cid in sorted(set(by_b)|set(by_a)):
            prior=by_b.get(cid);company=by_a.get(cid);compared=comparison_record(prior,company,scenario,before[scenario]['id'],after[scenario]['id'])
            comparisons.append(summarize_comparison(compared,compared))
            if not compared['unchanged']:changes.append(compared)
            if prior and prior.get('yield_percent') is not None:old.append(compared)
            if not company:continue
            row=rows_a[cid];flow=company['flow'];previous_flow=(prior or {}).get('flow',{})
            had_fcf=previous_flow.get('fcf') is not None;has_fcf=flow.get('fcf') is not None
            is_new_fcf=has_fcf and not had_fcf;is_complete=company.get('yield_percent') is not None
            is_new_complete=is_complete and (not prior or prior.get('yield_percent') is None)
            need_memory=is_complete or is_new_fcf or cid in focus or any(x.get('documentary_conflict') for x in flow.get('accounts',[])) or bool(prior and prior.get('yield_percent') is not None)
            mem=write_memory(company,after[scenario],row,notes) if need_memory else None
            if mem:memories.append({'scenario':scenario,'run_id':ids[scenario],'cnpj':cid,'name':company['name'],'reference':company['document']['DT_REFER'],
                'yield_complete':is_complete,'fcf_available':has_fcf,'memory':mem})
            e=entry(company,after[scenario],mem)
            if is_complete:
                complete.append(e)
                if is_new_complete:new.append(e)
            if is_new_fcf:new_fcfs.append(e)
            if had_fcf and not has_fcf:withdrawn_fcfs.append({'scenario':scenario,'cnpj':cid,'name':company['name'],'before':signature(prior),'after':signature(company),'issues':flow.get('issues'),'memory':mem})
            gaps=active_gaps(row,notes)
            enriched={'run_id':ids[scenario],**row,'active_information_missing':gaps,'memory':mem}
            if cid in initial:cohorts.append({'cohort_baseline_run':before[scenario]['id'],**enriched})
            if not is_complete and all(row['requirements'][k] for k in ['fcf','identity','quantities','prices']):
                final_candidates.append({'baseline_quartet_member':cid in initial,
                    'individual_latest_audit_member':cid in audited_latest_ids if scenario=='latest' else None,**enriched})
            if cid in SEVEN|{TIM,AZTE}:priority_cases.append({'priority_group':'seven_retrospective' if cid in SEVEN else 'capital_complete_numerator_pending','baseline_requirements':next((r['requirements'] for r in b['rows'] if r['cnpj']==cid),None),**enriched})
            if not is_complete:
                pending.append({**enriched,'cause_category':previous.cause_category(row),'latest_contextual_research':latest_research(row),
                    'stage10_supplementary_research':[n for n in notes if bound(n,row) and n.get('scenario',scenario)==scenario],
                    'available_capital_positions':[p for p in capital if p.get('cnpj')==cid and p.get('document_id')==row['document']['ID_DOC'] and p.get('reference')==row['document']['DT_REFER'] and str(p.get('version'))==str(row['document']['VERSAO'])]})
            for s in company['market'].get('classes',[]):
                q=s.get('price_evidence') or {}
                dates.append({'scenario':scenario,'run_id':ids[scenario],'cnpj':cid,'name':company['name'],'document_id':company['document']['ID_DOC'],'reference':company['document']['DT_REFER'],'version':company['document']['VERSAO'],
                    'class_id':s.get('class_id'),'ticker':s.get('ticker'),'scenario_requested_date':after[scenario]['as_of'] if scenario=='latest' else company['document']['DT_REFER'],
                    'provider_requested_date':q.get('requested_date'),'quote_date':s.get('price_date'),'collected_at':q.get('collected_at'),'position_date':s.get('position_date'),'position_valid_to':s.get('position_valid_to'),
                    'position_basis':s.get('position_basis'),'issued':s.get('issued'),'treasury':s.get('treasury'),'price':s.get('price'),'currency':s.get('currency'),'adjusted':s.get('adjusted'),
                    'adjustment_basis':q.get('adjustment_basis'),'price_source':s.get('price_source'),'quantity_source':s.get('quantity_source'),'snapshot':q.get('snapshot'),'snapshot_sha256':q.get('snapshot_sha256')})
    original_base=read_json(ROOT/'docs/evidencias/etapa8/baseline.json');verify_preserved(original_base);original17=[]
    for scenario,identifier in original_base['runs'].items():
        first=load_run(scenario,identifier);final={c['cnpj']:c for c in after[scenario]['companies']}
        original17.extend(comparison_record(c,final.get(c['cnpj']),scenario,identifier,ids[scenario]) for c in first['companies'] if c.get('yield_percent') is not None)
    old_current=[r for r in old if r['scenario']=='current']
    pending_summary=[{'scenario':r['scenario'],'run_id':r['run_id'],'cnpj':r['cnpj'],'name':r['name'],'document_id':r['document']['ID_DOC'],'reference':r['document']['DT_REFER'],'version':r['document']['VERSAO'],
        'eligible':(r.get('eligibility') or {}).get('eligible'),'fcf_available':r['requirements']['fcf'],'capitalization_complete':r['market_cap'] is not None,
        'cause_category':r['cause_category'],'primary_cause':r['primary_cause'],'missing_requirements':[k for k,v in r['requirements'].items() if not v],
        'information_needed':simple_gap(r['active_information_missing'],1200),'observation_count':r['accounting_observation_count'],'blocking_account_count':r['accounting_blocking_item_count'],'memory':r['memory']} for r in pending]
    for name,rows in [('financial_by_company',comparisons),('coverage_comparison',metrics),('changes',changes),('old81_comparison',old_current),('previous_yield_comparison',old),('original17_comparison',original17),
            ('new_complete_yields',new),('complete_results',complete),('new_fcfs',new_fcfs),('withdrawn_fcfs',withdrawn_fcfs),('pending_by_company',pending),('pending_summary',pending_summary),
            ('original_candidates_after',cohorts),('final_candidates_after',final_candidates),('priority_cases',priority_cases),('market_dates',dates),('memory_index',memories)]:save_rows(name,rows)
    final_bundle=read_json(ROOT/'data/runs'/ids['current']/'market_bundle.json');original_bundle=read_json(ROOT/'data/runs'/before['current']['id']/'market_bundle.json')
    save_rows('capital_positions_after',final_bundle.get('capital',[]))
    record_ids=lambda rows:{r['capital_record_id'] for r in rows if r.get('capital_record_id')}
    bi=record_ids(original_bundle.get('capital',[]));ai=record_ids(final_bundle.get('capital',[]))
    capital_preservation={'before_records':len(original_bundle.get('capital',[])),'after_records':len(final_bundle.get('capital',[])),
        'before_ids':len(bi),'active_ids_preserved':bi<=ai,'missing_active_ids':sorted(bi-ai),'rejected_capital_evidence':len(final_bundle.get('rejected_capital_evidence',[])),
        'baseline_run_files_unchanged':True,'interpretation':'Retiradas explícitas podem ser justificadas por contraprova; o histórico permanece preservado.'}
    write_json(OUT/'capital_fact_preservation.json',capital_preservation)
    queue=build_queue('final')
    if queue['runs']!=ids:raise ValueError('Ponteiros mudaram durante a publicação; refaça a auditoria com um par estável.')
    tests=read_json(OUT/'tests_after.json',{});browser=read_json(OUT/'browser.json',{});financial=read_json(OUT/'financial_verification.json',{})
    validation={k:validation_status(k,r,after) for k,r in [('tests',tests),('browser',browser),('financial',financial)]}
    smart=[r for r in comparisons if r['cnpj']==SMART]
    summary={'stage':'10','checked_at':now(),'before':baseline['runs'],'after':ids,
        'before_metrics':{s:run_metrics(before[s],audits['before',s]) for s in before},'after_metrics':{s:run_metrics(after[s],audits['after',s]) for s in after},'metrics':metrics,
        'batches':[{'label':p.parent.name,'runs':read_json(p)} for p in sorted((OUT/'batches').glob('*/runs.json'))],
        'new_complete_yields':len(new),'new_complete_yields_by_scenario':dict(Counter(r['scenario'] for r in new)),
        'new_fcfs':len(new_fcfs),'new_fcf_unique_companies':len({r['cnpj'] for r in new_fcfs}),'new_fcfs_by_scenario':dict(Counter(r['scenario'] for r in new_fcfs)),
        'withdrawn_fcfs':len(withdrawn_fcfs),'withdrawn_fcfs_by_scenario':dict(Counter(r['scenario'] for r in withdrawn_fcfs)),
        'old81_status_counts':dict(Counter(r['status'] for r in old_current)),'original17_status_counts':dict(Counter(r['status'] for r in original17)),
        'previous_yields':len(old),'previous_yields_unchanged':sum(r['unchanged'] for r in old),'complete_memories':sum(r['yield_complete'] for r in memories),'all_memories':len(memories),
        'baseline_quartet_pending':{s:sum(r['scenario']==s for r in cohorts) for s in after},
        'baseline_quartet_resolved':{s:sum(r['scenario']==s and r['yield_percent'] is not None for r in cohorts) for s in after},
        'final_quartet_pending':{s:sum(r['scenario']==s for r in final_candidates) for s in after},
        'new_quartet_pending_outside_baseline':{s:sum(r['scenario']==s and not r['baseline_quartet_member'] for r in final_candidates) for s in after},
        'latest_individual_audit_dataset':{**{k:v for k,v in individual.items() if k!='rows'},
            'source_file':individual_path.relative_to(ROOT).as_posix(),'source_sha256':digest(individual_path) if individual_path.is_file() else None,
            'final_candidates_outside_dataset':sum(r['scenario']=='latest' and not r['individual_latest_audit_member'] for r in final_candidates),
            'dataset_not_automatically_extended_to_new_fcf_companies':True},
        'capital_preservation':capital_preservation,'queue':queue,'validation':validation,'smart_fit':smart,
        'primary_causes':{s:audits['after',s]['summary']['eligible']['primary_causes'] for s in after},
        'sources':{'capital':'capital/RESEARCH.md','coverage':'coverage/RESEARCH.md','accounting':'accounting/RESEARCH.md','latest':'latest/RESEARCH.md'},
        'report_does_not_process_or_collect':True,'economic_certification_of_all_accounts':False}
    write_json(OUT/'comparison.json',summary)
    write_json(OUT/'artifacts_checked.json',{'checked_at':now(),'passed':True,'scope':'baseline_originals_and_matrix_integrity_only','preserved':preserved,'matrices_match_runs':True,'runs':ids,'financial_values_economically_certified':False})
    publish_documents(before,after,audits,summary,complete,new,new_fcfs,withdrawn_fcfs,old_current,original17,pending_summary,cohorts,priority_cases,dates,validation,tests,memories)
    print(json.dumps({'runs':ids,'new_complete':len(new),'new_fcfs':len(new_fcfs),'old81_status':summary['old81_status_counts'],'validation':validation},ensure_ascii=True))
    return summary

def publish_documents(before,after,audits,summary,complete,new,new_fcfs,withdrawn_fcfs,old_current,original17,pending,cohorts,priority_cases,dates,validation,tests,memories):
    labels={'fcf':'FCF anual disponível','identity':'Identidade','quantities':'Quantidades','prices':'Preços','events':'Eventos','capital_date':'Vigência do capital',
        'denominator':'Companhias no escopo','quartet_count':'FCF + identidade + quantidades + preços','yield_complete':'Yields completos','market_cap':'Capitalizações completas'}
    ids=lambda runs:', '.join(f'`{s}: {r["id"]}`' for s,r in runs.items())
    old_ids=ids(before);new_ids=ids(after);b=summary['before_metrics']['current'];a=summary['after_metrics']['current']
    text='# Ampliação documentada do FCF Yield - etapa 10\n\n'
    text+=f"O retrospectivo passou de **{b['fcf']} FCFs, {b['capitalizations']} capitalizações e {b['yields']} yields** para **{a['fcf']} FCFs, {a['capitalizations']} capitalizações e {a['yields']} yields**. O último fechamento contém **{summary['after_metrics']['latest']['yields']} yields completos**. As contagens vêm dos runs preservados; não são metas.\n\n"
    text+=f'Baseline: {old_ids}. Par final: {new_ids}. [Lotes e comparação estruturada](evidencias/etapa10/comparison.json). O retrospectivo usa a referência anual para preço/capital; não alega que o documento já era conhecido naquela data.\n\n'
    text+=table(['Cenário','Medida no universo CVM consultável','Antes','Depois'],[(r['scenario'],labels[r['measure']],r['before'],r['after']) for r in summary['metrics'] if r['scope']=='cvm'])+'\n'
    text+=table(['Cenário','Universo','Antes: yields / denominador','Antes: cobertura','Depois: yields / denominador','Depois: cobertura'],[
        (s,scope,f"{summary['before_metrics'][s]['coverage'][scope]['yield_complete']} / {summary['before_metrics'][s]['coverage'][scope]['denominator']}",percent(summary['before_metrics'][s]['coverage'][scope]['yield_coverage_percent']),
         f"{summary['after_metrics'][s]['coverage'][scope]['yield_complete']} / {summary['after_metrics'][s]['coverage'][scope]['denominator']}",percent(summary['after_metrics'][s]['coverage'][scope]['yield_coverage_percent'])) for s in after for scope in ['cvm','b3','eligible']])+'\n'
    text+='O universo histórico consultável, ações com identidade e companhias elegíveis têm denominadores próprios. [Contagens e taxas por requisito](evidencias/etapa10/coverage_comparison.csv), [matriz retrospectiva](evidencias/etapa10/matrix_after_current.csv), [matriz do último fechamento](evidencias/etapa10/matrix_after_latest.csv).\n\n'
    text+='## Entradas, correções e preservação\n\n'
    text+=table(['Coorte','Preservadas por assinatura','Corrigidas','Retiradas'],[(label,sum(r['status']=='preserved' for r in rows),sum(r['status']=='corrected' for r in rows),sum(r['status']=='withdrawn' for r in rows)) for label,rows in [('Yields retrospectivos do baseline da etapa 10',old_current),('Coorte original da etapa 8',original17)]])+'\n'
    text+='[Coorte anterior](evidencias/etapa10/old81_comparison.csv), [coorte original](evidencias/etapa10/original17_comparison.csv), [comparação financeira de todos os CNPJs](evidencias/etapa10/financial_by_company.csv), [alterações](evidencias/etapa10/changes.json). Assinaturas incluem documento, demonstração, período, FCO/CAPEX/FCF, classes, quantidades, posições, preços, capitalização e yield; igualdade comprova preservação desses fatos.\n\n'
    text+=table(['Nova entrada / cenário','Ativos / documento anual','FCO BRL','CAPEX BRL','FCF BRL','Capitalização BRL','Yield / memória'],[
        (r['name']+' / '+r['scenario'],', '.join(r['tickers'])+' / '+r['document']['ID_DOC']+' v'+r['document']['VERSAO']+' / '+r['document']['DT_REFER'],money(r['fco']),money(r['capex']),money(r['fcf']),money(r['market_cap']),f"[{percent(r['yield_percent'])}](evidencias/etapa10/{r['memory']})") for r in new])+'\n'
    text+=f"Novas entradas completas: **{len(new)} contextos/cenários**; novos FCFs: **{summary['new_fcf_unique_companies']} companhias / {len(new_fcfs)} contextos**; FCFs retirados: **{len(withdrawn_fcfs)} contextos**. A mesma companhia pode ocorrer nos dois cenários. [Novos FCFs](evidencias/etapa10/new_fcfs.csv), [retiradas e seus impedimentos](evidencias/etapa10/withdrawn_fcfs.csv), [resultados completos](evidencias/etapa10/complete_results.csv). FCF negativo permanece no ranking bruto.\n\n"
    text+='## Smart Fit e política preservada\n\n'
    smart=[]
    for s in after:
        for phase,r in [('antes',before[s]),('depois',after[s])]:
            c=next((c for c in r['companies'] if c['cnpj']==SMART),None)
            if c:smart.append((s,phase,money(c['flow'].get('fco')),money(c['flow'].get('capex')),money(c['flow'].get('fcf')),money(c['market'].get('market_cap')),percent(c.get('yield_percent'))))
    text+=table(['Cenário','Fase','FCO BRL','CAPEX BRL','FCF BRL','Capitalização BRL','Yield'],smart)+'\n'
    text+='A rubrica original da Smart Fit permanece preservada e a abertura documental separa o imobilizado de caixa dos custos diretos iniciais de direito de uso. A política principal inclui o intangível uma vez. [Memória e alternativa de política](evidencias/etapa10/memorias/current_'+SMART+'.md), [metodologia](METODOLOGIA.md). Adição patrimonial, pagamento do passivo de arrendamento e desembolso de CAPEX têm escopos distintos.\n\n'
    text+='## Prioridades documentais\n\n'
    text+=table(['Companhia / CNPJ','Cenário','FCF BRL','Capitalização BRL','Yield','Informação específica ainda necessária'],[
        (r['name']+' / '+r['cnpj'],r['scenario'],money(r['fcf']),money(r['market_cap']),percent(r['yield_percent']),simple_gap(r['active_information_missing'],700) or 'Requisitos completos nesta execução.') for r in priority_cases])+'\n'
    text+='AZEV/CNPJ61.351.532/0001-68 e AZTE/CNPJ52.017.473/0001-03 permanecem contextos distintos. A ponte de capital não resolve uma rubrica mista do numerador. [Sete retrospectivas e capital adicional](evidencias/etapa10/capital/RESEARCH.md), [TIM e AZTE](evidencias/etapa10/accounting/RESEARCH.md), [novas revisões contábeis](evidencias/etapa10/coverage/RESEARCH.md), [casos estruturados](evidencias/etapa10/priority_cases.json).\n\n'
    text+='A classificação de Ferbasa distingue pagamentos de caixa para investimentos operacionais de ciclo longo da simples adição contábil de ativo biológico; a descrição isolada não dispensa abertura de natureza e caixa. Conflitos documentais continuam visíveis até conciliação, inclusive Armac, Equatorial, Bemobi, Technos, CVC, Gerdau e Dimed. A diferença de uma ação ou de uma unidade monetária não recebe tolerância para ampliar contagens.\n\n'
    text+=wiz_presentation(after['current'])
    text+='## Último fechamento e pregões efetivos\n\n'
    last=after['latest'];text+=f"Data solicitada: **{last['as_of']}**; execução de `{last.get('started_at')}` a `{last.get('finished_at')}`.\n\n"
    text+=table(['Cenário','Pregão observado','Classes'],[(s,date,count) for s in after for date,count in sorted(Counter(r['quote_date'] or 'ausente' for r in dates if r['scenario']==s).items())])+'\n'
    text+=table(['Coorte com FCF + identidade + quantidades + preços no baseline','Candidatas','Com yield no par final'],[(s,summary['baseline_quartet_pending'][s],summary['baseline_quartet_resolved'][s]) for s in after])+'\n'
    text+=table(['Candidatas no par final com quatro requisitos','Sem yield','Novas fora da coorte baseline'],[(s,summary['final_quartet_pending'][s],summary['new_quartet_pending_outside_baseline'][s]) for s in after])+'\n'
    observed=summary['latest_individual_audit_dataset']
    if observed.get('companies') is not None:
        text+=f"O dossiê individual do último fechamento examinou **{observed['companies']} companhias** do run `{observed.get('baseline_run')}`, com {observed.get('monthly_sources')} fontes mensais e {observed.get('companies_with_own_monthly_point')} companhias com formulário próprio reconhecido. Esse é o escopo do conjunto documental coletado. O par final tem **{observed['final_candidates_outside_dataset']} candidatas fora desse conjunto**, identificadas na [coorte final](evidencias/etapa10/final_candidates_after.csv); a revisão individual anterior não se estende automaticamente às novas companhias comFCF.\n\n"
    text+='[Datas, pedido, coleta, moeda, ajustes e fontes por classe](evidencias/etapa10/market_dates.csv), [coortes completas](evidencias/etapa10/original_candidates_after.csv), [pesquisa do último fechamento](evidencias/etapa10/latest/RESEARCH.md). Entrega, aprovação, posição, negociação, crédito e vigência são datas diferentes. Resposta vazia, ausência de split ou rótulo cadastral não comprovam invariância.\n\n'
    text+='## Pendências e alcance da validação\n\n'
    text+=table(['Causa principal entre elegíveis','Retrospectivo','Último fechamento'],[(LABELS.get(k,k),audits['after','current']['summary']['eligible']['primary_causes'].get(k,0),audits['after','latest']['summary']['eligible']['primary_causes'].get(k,0)) for k in ORDER if any(audits['after',s]['summary']['eligible']['primary_causes'].get(k,0) for s in after)])+'\n'
    text+='[Pendências específicas](evidencias/etapa10/pending_by_company.md), [resumo CSV](evidencias/etapa10/pending_summary.csv), [diagnóstico integral](evidencias/etapa10/pending_by_company.json), [fila final](evidencias/etapa10/queue_final.csv). Testes, hashes e recálculo aritmético têm alcance diferente da interpretação econômica de cada documento. [Validação e limites](VALIDACAO.md). Nenhuma aprovação desses controles é apresentada como certificação econômica universal do ranking.\n'
    text+='\n'+implementation_scope_presentation()
    (ROOT/'docs/RESULTADOS.md').write_text(text,encoding='utf-8')
    mem='# Memórias de cálculo - etapa 10\n\nAs memórias MD e JSON conservam documento/versão, período, rubricas originais, unidade, natureza, decisão de caixa, componentes, quantidades/preços e intervalos. Também abrangem os casos prioritários pendentes e contraprovas.\n\n'
    mem+=table(['Companhia','Cenário','Ativos','Referência anual','Yield','Memória'],[(r['name'],r['scenario'],', '.join(r['tickers']),r['document']['DT_REFER'],percent(r['yield_percent']),f"[MD + JSON](evidencias/etapa10/{r['memory']})") for r in complete])+'\n'
    mem+='[Índice integral, inclusive pendentes](evidencias/etapa10/memory_index.csv), [novos FCFs](evidencias/etapa10/new_fcfs.csv), [casos prioritários](evidencias/etapa10/priority_cases.json). Referências anuais permanecem próprias de cada companhia.\n'
    (ROOT/'docs/MEMORIAS_REAIS.md').write_text(mem,encoding='utf-8')
    val='# Validação - etapa 10\n\nPar final: '+new_ids+'.\n\n'
    val+=table(['Verificação','Estado para este par'],[(name,validation[k]['label']) for k,name in [('tests','Suíte e análise estática'),('browser','API, exportações e navegador'),('financial','Integridade e recálculo financeiro')]])+'\n'
    val+=table(['Campo do registro da suíte','Valor observado'],[(k,tests.get(k,'ausente')) for k in ['tests_run','failures','errors','skipped','passed','started_at','finished_at']])+'\n'
    val+='`passed` somente é exibido como aprovado com IDs finais compatíveis, ou, para suíte sem IDs, quando seus hashes de implementação correspondem aos manifestos dos dois runs. Artefato ausente, reprovado ou vinculado a outro par permanece pendente. O gerador não executa os testes nem navega.\n\n'
    val+='[Testes estruturados](evidencias/etapa10/tests_after.json), [log](evidencias/etapa10/tests_after.txt), [API/CSV/JSON/ranking/detalhes e telas](evidencias/etapa10/browser.json), [verificação financeira](evidencias/etapa10/financial_verification.json), [integridade do baseline e matrizes](evidencias/etapa10/artifacts_checked.json).\n\n'
    val+='A validação aritmética usa os componentes registrados. Fontes anuais CVM e evidência documental continuam necessárias para natureza e caixa. A preservação de assinaturas dos yields anteriores não certifica todas as suas rubricas. Hash do snapshot yfinance descomprimido é diferente do hash físico do gzip. Zero e nulo, conta-pai e descendente, valores de caixa e adições patrimoniais permanecem distintos.\n\n'
    val+=implementation_scope_presentation()
    val+='Pesquisa dirigida: [capital e verificação isolada](evidencias/etapa10/capital/verification.json), [cobertura contábil](evidencias/etapa10/coverage/RESEARCH.md), [TIM/AZTE](evidencias/etapa10/accounting/RESEARCH.md), [último fechamento](evidencias/etapa10/latest/RESEARCH.md). Cada dossiê delimita as fontes/páginas e o que ainda falta; tentativas sem documento útil são preservadas e não viram prova de invariância.\n\n'
    val+='Reprodução após coleta/registro: `.venv/Scripts/python.exe scripts/run_stage10_batch.py --label NOVO_LOTE`; depois testes e verificações dirigidos, seguidos de `scripts/report_stage10.py --current-run ID --latest-run ID`. Os IDs explicitados precisam corresponder aos ponteiros atuais. O gerador só lê runs preservados e escreve relatórios; não coleta nem modifica capital, preços ou revisões ativas.\n'
    val+='\nOs coletores e renderizadores desta etapa usam as dependências de auditoria registradas em [requirements-audit.txt](../requirements-audit.txt). As versões efetivamente utilizadas, inclusive PyMuPDF, PDFium e Playwright, estão em [runtime_environment.json](evidencias/etapa10/runtime_environment.json). O compacto não embute o ambiente nem o navegador.\n'
    (ROOT/'docs/VALIDACAO.md').write_text(val,encoding='utf-8')
    focus=[r for r in pending if r['cnpj'] in PRIORITY or r['fcf_available'] or r['capitalization_complete']]
    focus.sort(key=lambda r:(0 if r['cnpj'] in SEVEN|{TIM,AZTE} else 1 if r['cnpj'] in CONFLICTS else 2 if r['capitalization_complete'] else 3,r['cnpj'],r['scenario']))
    text='# Pendências por companhia e cenário - etapa 10\n\n'
    text+=f'Há {len(pending)} contextos sem yield no catálogo consultável. Os primeiros {min(70,len(focus))} casos prioritários são mostrados abaixo; elegibilidade e disponibilidade financeira são campos separados. [Resumo completo](pending_summary.csv), [diagnóstico integral](pending_by_company.json).\n\n'
    text+=table(['Cenário / CNPJ','Companhia','Documento / referência','Causa','Informação específica ainda necessária'],[(r['scenario']+' / '+r['cnpj'],r['name'],r['document_id']+' v'+r['version']+' / '+r['reference'],r['cause_category'],r['information_needed']) for r in focus[:70]])
    (OUT/'pending_by_company.md').write_text(text,encoding='utf-8')
    readme='# Auditoria da etapa 10\n\nBaseline: '+old_ids+'. Par final: '+new_ids+'.\n\n'
    readme+='[Comparação](comparison.json), [financeiro por CNPJ](financial_by_company.csv), [novas entradas](new_complete_yields.csv), [novos FCFs](new_fcfs.csv), [alterações](changes.json), [coorte anterior](old81_comparison.csv), [coorte original](original17_comparison.csv), [memórias](memory_index.csv), [pendências](pending_by_company.md), [fila final](queue_final.csv).\n\n'
    readme+='As quatro matrizes `matrix_before/after_current/latest.csv` e suas cópias JSON vêm dos arquivos das execuções identificadas. Nenhuma matriz foi recomposta com o estado ativo posterior. O baseline, originais e intermediários permanecem preservados. As verificações de integridade, transporte e aritmética não certificam economicamente todas as DFCs.\n\n'
    readme+='Fontes: [capital](capital/RESEARCH.md), [cobertura contábil](coverage/RESEARCH.md), [TIM/AZTE](accounting/RESEARCH.md), [último fechamento](latest/RESEARCH.md). As páginas decisivas e seus PNGs possuem localizadores/hashes nos manifestos. Fontes maiores podem ficar inventariadas fora do pacote compacto, que terá seu manifesto próprio.\n'
    (OUT/'README.md').write_text(readme,encoding='utf-8')
    root=(ROOT/'README.md').read_text(encoding='utf-8');start='<!-- ETAPA10:START -->';finish='<!-- ETAPA10:END -->'
    block=start+'\n## Auditoria da etapa 10\n\n'+f"Par final: {new_ids}. Retrospectivo: {a['fcf']} FCFs, {a['capitalizations']} capitalizações e {a['yields']} yields. Último fechamento: {summary['after_metrics']['latest']['yields']} yields.\n\n"
    block+='[Resultados e cobertura entre elegíveis](docs/RESULTADOS.md), [auditoria](docs/evidencias/etapa10/README.md), [comparação por CNPJ](docs/evidencias/etapa10/financial_by_company.csv), [validação](docs/VALIDACAO.md), [pendências](docs/evidencias/etapa10/pending_by_company.md). Os dados e as execuções anteriores são preservados. Testes e aritmética não certificam economicamente todo o ranking.\n\n'
    block+='Reproduzir relatório: `.venv/Scripts/python.exe scripts/report_stage10.py --current-run ID --latest-run ID`. Processar novo lote autorizado: `scripts/run_stage10_batch.py --label NOVO_LOTE`. A seção anterior da etapa 9 permanece como registro histórico.\n'+finish
    root=re.sub(re.escape(start)+r'.*?'+re.escape(finish),lambda _:block,root,flags=re.S) if start in root and finish in root else root.rstrip()+'\n\n'+block+'\n'
    (ROOT/'README.md').write_text(root,encoding='utf-8')

if __name__=='__main__':main()
