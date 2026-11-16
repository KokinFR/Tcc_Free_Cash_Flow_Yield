"""Validação somente leitura em Chromium, vinculada a IDs finais explícitos.

Não inicia processamento ou coleta. Os cenários/API devem apontar aos IDs dados.
As 17 memórias originais são derivadas da baseline etapa8 e preservadas estritamente.
As 81 entradas da baseline da etapa 10 são derivadas do snapshot preservado:
correções documentadas são auditadas, sem fixar contagens dos resultados finais.
Este script só faz GETs e navegação; não inicia servidor, cenários ou provedores.
"""
from pathlib import Path
from datetime import datetime,timezone
from decimal import Decimal
import argparse,csv,hashlib,io,json,re,sys,traceback
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright,expect

ROOT=Path(__file__).resolve().parents[1]

def load(path):return json.loads(Path(path).read_text(encoding='utf8'))
def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def day(value):return '/'.join(str(value)[:10].split('-')[::-1]) if value else '—'
def count_text(n):return f'{n:,}'.replace(',','.')+(' companhia' if n==1 else ' companhias')

SMART='07594978000178';SMTO='51466860000156';UNIFIQUE='02255187000108';ARMAC='00242184000104'
TIM='02421421000111';AZTE='52017473000103';TOTVS='53113791000122';EVEN='43470988000165';MELNICK='12181987000177'
PENDING_ACCOUNTS={TIM:'6.02.04',AZTE:'6.02.01',ARMAC:'6.01',TOTVS:'6.02.17',EVEN:'6.02.01',MELNICK:'6.02.02'}
KNOWN_PENDING=set(PENDING_ACCOUNTS)
DIRECTED={SMART,SMTO,UNIFIQUE}|KNOWN_PENDING

def brl(value):
    if value is None:return '—'
    amount=Decimal(str(value))
    return ('-R$ ' if amount<0 else 'R$ ')+format(abs(amount),',.2f').replace(',','_').replace('.',',').replace('_','.')

def money_pattern(value):return re.compile(re.escape(brl(value)).replace(r'\ ',r'\s*'))

def fingerprint(c):
    economic_fields=['class_id','kind','ticker','issued_exact','treasury_exact','outstanding_exact',
                     'position_date','capital_document_id','capital_document_type','capital_document_version',
                     'source_reference','price','price_date','currency','adjusted','value_exact']
    return {'document':c['document'],'flow':{k:c['flow'].get(k) for k in ['fco','capex','fcf']},
            'market_classes':[{k:s.get(k) for k in economic_fields} for s in c['market']['classes']],
            'market_cap_exact':c['market'].get('market_cap_exact'),'yield_percent':c['yield_percent']}

def physical_source(file,sha):
    assert file and re.fullmatch('[0-9a-f]{64}',str(sha)),('missing_physical_source',file,sha)
    p=(ROOT/file).resolve();assert p.is_relative_to(ROOT.resolve()) and p.is_file(),('source_not_found',file)
    assert digest(p)==sha,('source_hash_changed',file)
    return {'file':p.relative_to(ROOT).as_posix(),'sha256':sha}

def review_proof(c,a):
    """A changed monetary/accounting decision needs the run's bound physical review."""
    r=a.get('review');assert isinstance(r,dict) and r.get('reason') and r.get('source'),(c['cnpj'],a['code'],'review_missing')
    for k in ['description','raw_value','scale','currency']:assert r[k]==a[k],(c['cnpj'],a['code'],k)
    assert urlsplit(r['source']).scheme in {'http','https'}
    proof={'account':a['code'],'reason':r['reason'],'source':r['source'],'location':r.get('location')}
    assert proof['location'],(c['cnpj'],a['code'],'source_locator_missing')
    if a.get('component_review'):
        o=a['component_review'];assert o['reconciled'] is True
        b=o['binding'];d=c['document']
        for k,v in [('cnpj',c['cnpj']),('document_id',d['ID_DOC']),('reference',d['DT_REFER']),('version',d['VERSAO']),('statement',c['statement'])]:assert str(b[k])==str(v)
        assert b['period_start']==c['flow']['period']['start'] and b['period_end']==c['flow']['period']['end']
        assert o['source_document']['annual'] is True and o['source_document']['scope']==('consolidated' if c['statement'].endswith('_con') else 'individual')
        proof.update(physical_source(o['source_file'],o['source_sha256']))
        components=o['components'];assert len(components)>=2
        assert sum((Decimal(x['value_brl_exact']) for x in components),Decimal(0))==Decimal(o['original_brl_exact'])==Decimal(str(a['value_brl']))
        assert sum((Decimal(x['capex_contribution_exact']) for x in components),Decimal(0))==Decimal(o['capex_contribution_exact'])==Decimal(str(a['capex_contribution']))
        assert all(x.get('reason') and x.get('location') and x.get('cash_effect') and x['scale']==a['scale'] and x['currency']==a['currency'] for x in components)
        proof['components']=components
    elif r.get('source_file'):proof.update(physical_source(r['source_file'],r['source_sha256']))
    else:
        # Earlier document-bound reviews may keep the physical pointer at review scope.
        candidates=[s for s in c.get('_run_review_sources',[]) if s.get('file') and s.get('sha256')]
        assert candidates,(c['cnpj'],a['code'],'physical_review_source_missing')
        proof['physical_sources']=[physical_source(s['file'],s['sha256']) for s in candidates]
    if a.get('documentary_conflict'):
        proof['counterevidence']=[]
        for e in a['documentary_conflict']:
            assert e['cnpj']==c['cnpj'] and e['reference']==c['document']['DT_REFER'] and e['scope']==('consolidated' if c['statement'].endswith('_con') else 'individual')
            assert e['period_start']==c['flow']['period']['start'] and e['period_end']==c['flow']['period']['end']
            assert e['scale']==a['scale'] and e['currency']==a['currency'] and Decimal(e['raw_value'])!=Decimal(a['raw_value'])
            proof['counterevidence'].append({**e,**physical_source(e['file'],e['sha256'])})
    return proof

def comparison_proof(before,after,run_reviews):
    state='unchanged' if fingerprint(before)==fingerprint(after) else 'withdrawn' if after['yield_percent'] is None else 'corrected'
    result={'cnpj':after['cnpj'],'name':after['name'],'classification':state,'before':fingerprint(before),'after':fingerprint(after),'evidence':[]}
    if state=='unchanged':return result
    assert after['document']==before['document'],('baseline_document_changed_without_separate_audit',after['cnpj'])
    old={a['code']:a for a in before['flow']['accounts']}
    changed=[a for a in after['flow']['accounts'] if any(a.get(k)!=old.get(a['code'],{}).get(k) for k in ['decision','capex_contribution','value_brl']) or a.get('documentary_conflict')]
    assert changed,('baseline_changed_without_accounting_evidence',after['cnpj'])
    container=next((r for r in run_reviews if r.get('cnpj')==after['cnpj'] and str(r.get('document_id'))==str(after['document']['ID_DOC']) and str(r.get('version'))==str(after['document']['VERSAO'])),{})
    augmented={**after,'_run_review_sources':container.get('supporting_sources',[])}
    result['evidence']=[review_proof(augmented,a) for a in changed]
    if state=='withdrawn':assert after['issues'] and (after.get('blockers',{}).get('causes') or after['flow']['issues'])
    else:verify_memory(after)
    return result

def verify_memory(c):
    assert c['yield_percent'] is not None
    f,m=c['flow'],c['market']
    assert abs(Decimal(str(f['fco']))-Decimal(str(f['capex']))-Decimal(str(f['fcf'])))<=Decimal('.01')
    total=Decimal(0)
    for s in m['classes']:
        issued=Decimal(s['issued_exact']);treasury=Decimal(s['treasury_exact'])
        assert issued>=treasury>=0
        if issued==treasury:continue
        assert s['currency']=='BRL' and s['adjusted'] is False and s.get('price_source')
        total+=(issued-treasury)*Decimal(str(s['price']))
    assert total>0 and abs(total-Decimal(m['market_cap_exact']))<=Decimal('.01')
    assert abs(100*Decimal(str(f['fcf']))/total-Decimal(str(c['yield_percent'])))<=Decimal('.00000001')

def verify_export_csv(raw,full):
    rows=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig')),delimiter=';'))
    expected={c['cnpj']:c for c in full['companies']}
    assert len(rows)==len(expected) and {r['cnpj'] for r in rows}==set(expected)
    for r in rows:
        c=expected[r['cnpj']];d=c['document']
        for key,value in [('document_id',d['ID_DOC']),('reference',d['DT_REFER']),('version',d['VERSAO']),('status',c['status'])]:assert r[key]==str(value)
        for key,value in [('fco',c['flow']['fco']),('capex',c['flow']['capex']),('fcf',c['flow']['fcf']),('market_cap',c['market']['market_cap']),('yield_percent',c['yield_percent'])]:
            assert (r[key]=='' if value is None else Decimal(r[key])==Decimal(str(value))), (c['cnpj'],key,r[key],value)
        assert json.loads(r['blockers'])['primary']['requirement']==r['primary_cause']
        observations=json.loads(r['accounting_observations'])
        assert int(r['accounting_observation_count'])==len(observations)
        assert int(r['accounting_blocking_item_count'])==sum(bool(a.get('blocks_fcf')) for a in c['flow']['accounts'])
        assert all(not any(a['code']==o['code'] and a.get('blocks_fcf') for a in c['flow']['accounts']) for o in observations)
    return len(rows)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--current-run',required=True);parser.add_argument('--latest-run',required=True)
    parser.add_argument('--base-url',default='http://127.0.0.1:8000');parser.add_argument('--headed',action='store_true')
    args=parser.parse_args()
    run_ids={'current':args.current_run,'latest':args.latest_run}
    for rid in run_ids.values():assert re.fullmatch(r'\d{8}T\d{6}_[0-9a-f]{8}',rid),rid
    session=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    out=ROOT/'docs/evidencias/etapa10';shots=out/'telas'/session;shots.mkdir(parents=True,exist_ok=True)
    base=args.base_url.rstrip('/');checks=[];screenshots=[];page_errors=[];console_errors=[];mutations=[]
    baseline=load(out/'baseline.json')
    original_baseline=load(ROOT/'docs/evidencias/etapa8/baseline.json')
    old={s:load(ROOT/'data/runs'/baseline['runs'][s]/'results.json') for s in run_ids}
    originals={s:load(ROOT/'data/runs'/original_baseline['runs'][s]/'results.json') for s in run_ids}
    files={s:ROOT/'data/runs'/rid for s,rid in run_ids.items()}
    final={s:load(path/'results.json') for s,path in files.items()}
    baseline_calculated={s:{c['cnpj']:c for c in old[s]['companies'] if c['yield_percent'] is not None} for s in run_ids}
    assert len(baseline_calculated['current'])==baseline['metrics']['current']['calculated']==81,('unexpected_stage10_baseline_cohort',baseline['metrics'])
    derived_new={s:sorted(c['cnpj'] for c in final[s]['companies'] if c['yield_percent'] is not None and c['cnpj'] not in baseline_calculated[s]) for s in run_ids}
    original_calculated={s:{c['cnpj']:c for c in originals[s]['companies'] if c['yield_percent'] is not None} for s in run_ids}
    old_by={s:{c['cnpj']:c for c in old[s]['companies']} for s in run_ids}
    capital_conflicts={s:{c['cnpj'] for c in old[s]['companies'] if (c.get('eligibility')or{}).get('eligible') and any('fontes_conflitantes' in issue for issue in c['issues'])} for s in run_ids}
    new_fcf={s:sorted(c['cnpj'] for c in final[s]['companies'] if c['flow']['fcf'] is not None and old_by[s][c['cnpj']]['flow']['fcf'] is None) for s in run_ids}
    changes={}
    exports=[]
    report={'session':session,'runs':run_ids,'baseline_runs':baseline['runs'],'original_baseline_runs':original_baseline['runs'],'derived_new_yields':derived_new,'derived_new_fcf':new_fcf,'baseline10_comparison':changes,'checks':checks,'screenshots':screenshots,'exports':exports,'javascript_errors':page_errors,'console_errors':console_errors,'blocked_mutation_requests':mutations,'production_requests':'GET only; no server start, run, import, refresh or provider collection'}
    report_file=out/f'browser_{args.current_run}_{args.latest_run}_{session}.json'
    def record(name,**data):
        checks.append({'check':name,**data})
        display={k:v for k,v in data.items() if k not in {'proof','proofs','components'}}
        print(json.dumps({'passed':name,**display},ensure_ascii=True),flush=True)
    def request(page,path):
        response=page.request.get(base+path);assert response.status==200,(path,response.status);return response
    def visible_execution(page,rid):expect(page.locator('#execution-context')).to_contain_text(rid)
    def shot(page,label,scenario,company=None):
        rid=run_ids[scenario];visible_execution(page,rid)
        name=f'{label}_{scenario}_{company+"_" if company else ""}{rid}.png'
        target=shots/name;page.screenshot(path=str(target),full_page=True)
        screenshots.append({'file':target.relative_to(ROOT).as_posix(),'run_id':rid,'scenario':scenario,'cnpj':company,'sha256':digest(target)})
    def layout(page,label):
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'),('document_horizontal_overflow',label,page.viewport_size)
    def accounting_row(page,code):
        section=page.locator('section.detail-section').filter(has=page.get_by_role('heading',name='Memória contábil',exact=True))
        return section.locator(':scope > .table-scroll > table > tbody > tr').filter(has=page.locator('td > b',has_text=re.compile('^'+re.escape(code)+'$')))
    def open_components(page,c):
        inspected=[]
        for a in c['flow']['accounts']:
            o=a.get('component_review')
            if not o:continue
            proof=review_proof(c,a);row=accounting_row(page,a['code'])
            expect(row).to_have_count(1);opening=row.locator('details.component-opening')
            expect(opening).to_have_count(1)
            if opening.get_attribute('open') is None:opening.locator('summary').click()
            expect(opening).to_have_attribute('open','')
            expect(opening).to_contain_text(money_pattern(a['capex_contribution']))
            expect(opening).to_contain_text(money_pattern(o['component_sum_brl_exact']))
            # O navegador normaliza espaços/acentos de URLs válidas; preserva
            # o documento e os parâmetros da fonte, sem comparar bytes crus.
            canonical_source=page.evaluate('(source)=>new URL(source).href',o['source'])
            expect(opening.locator('a',has_text='Documento da abertura')).to_have_attribute('href',canonical_source)
            component_rows=opening.locator('tbody > tr');expect(component_rows).to_have_count(len(o['components']))
            for i,x in enumerate(o['components']):
                r=component_rows.nth(i)
                for value in [x['description'],str(x['raw_value']),x['scale'],x['currency'],x['reason'],x['location']]:expect(r).to_contain_text(value)
                expect(r).to_contain_text(money_pattern(x['value_brl']))
                expect(r).to_contain_text(money_pattern(x['capex_contribution']))
                expect(r).to_contain_text({'cash_outflow':'Saída de caixa','cash_inflow':'Entrada de caixa','non_cash':'Sem caixa'}[x['cash_effect']])
                expect(r).to_contain_text('Incluído' if x['decision']=='include' else 'Fora da medida principal')
            inspected.append(proof)
        return inspected
    def check_conflict_ui(page,c):
        for a in c['flow']['accounts']:
            if not a.get('documentary_conflict'):continue
            proof=review_proof(c,a);row=accounting_row(page,a['code']);details=row.locator('details.documentary-conflict')
            expect(row).to_contain_text('Impede o FCF');expect(details).to_have_count(1)
            if details.get_attribute('open') is None:details.locator('summary').click()
            expect(details).to_have_attribute('open','')
            for value in [a['raw_value'],a['scale'],a['currency']]:expect(details).to_contain_text(str(value))
            for e in a['documentary_conflict']:
                for value in ['raw_value','scale','currency','scope','period_start','period_end','location']:expect(details).to_contain_text(str(e[value]))
                assert e['url'] in details.locator('a').evaluate_all('(nodes)=>nodes.map(n=>n.getAttribute("href"))')
            record('documentary_conflict_visible',scenario=c.get('scenario'),cnpj=c['cnpj'],proof=proof)
    def go(page,view,scenario):
        page.goto(base+'/#'+view,wait_until='networkidle')
        if page.locator('#scenario').input_value()!=scenario:
            page.locator('#scenario').select_option(scenario)
        expect(page.locator('main .loading')).to_have_count(0)
        visible_execution(page,run_ids[scenario])
    def download(page,name,target):
        with page.expect_download() as event:page.get_by_role('link',name=name,exact=True).click()
        event.value.save_as(str(target));return event.value
    try:
        for preserved in [baseline,original_baseline]:
            for file,sha in preserved['previous_run_files'].items():assert digest(ROOT/file)==sha,('baseline_snapshot_changed',file)
        for s in run_ids:
            assert final[s]['id']==run_ids[s]
            # Preserve the identified baseline files and the existing financial memories.
            baseline_file=f'data/runs/{baseline["runs"][s]}/results.json'
            assert digest(ROOT/baseline_file)==baseline['previous_run_files'][baseline_file]
            by_cnpj={c['cnpj']:c for c in final[s]['companies']}
            for cn,b in original_calculated[s].items():
                c=by_cnpj[cn]
                assert fingerprint(c)==fingerprint(b),('original_financial_memory_changed',s,cn)
            reviews=load(files[s]/'accounting_reviews.json')
            changes[s]=[comparison_proof(b,by_cnpj[cn],reviews) for cn,b in baseline_calculated[s].items()]
            record('original_financial_memories_strictly_preserved',scenario=s,count=len(original_calculated[s]))
            record('baseline10_results_classified_with_sources',scenario=s,counts={state:sum(x['classification']==state for x in changes[s]) for state in ['unchanged','corrected','withdrawn']})
            for cn in capital_conflicts[s]:
                c=by_cnpj[cn]
                assert c['yield_percent'] is None and any('fontes_conflitantes' in issue for issue in c['issues']),('previous_quantity_conflict_removed_without_directed_audit',s,cn)
            record('baseline_quantity_conflicts_preserved',scenario=s,companies=sorted(capital_conflicts[s]))
            for cn,code in PENDING_ACCOUNTS.items():
                c=by_cnpj[cn];a=next(a for a in c['flow']['accounts'] if a['code']==code)
                assert c['flow']['fcf'] is None and c['yield_percent'] is None and a['blocks_fcf'],('directed_pending_numerator_released',s,cn,code)
                source=next(a for a in old_by[s][cn]['flow']['accounts'] if a['code']==code)
                assert all(a[k]==source[k] for k in ['description','raw_value','scale','currency','value_brl']),('directed_raw_account_changed',s,cn,code)
            for cn,expected in [(SMART,(2092680000,2339120000,-246440000)),(SMTO,(3224879000,2626198000,598681000)),(UNIFIQUE,(553791000,352751000,201040000))]:
                c=by_cnpj[cn];assert tuple(c['flow'][k] for k in ['fco','capex','fcf'])==expected,(s,cn,'directed_components')
                assert any(a.get('component_review') for a in c['flow']['accounts']),(s,cn,'component_opening_missing')
                if cn==SMART:
                    if s=='current':assert c['market'].get('market_cap_exact')==old_by[s][cn]['market'].get('market_cap_exact'),(s,cn,'market_cap_changed')
                    if s=='current':assert c['yield_percent'] is not None and c['yield_percent']<0
                if cn==SMTO and s=='current':assert c['yield_percent'] is not None and c['yield_percent']>0
            armac=by_cnpj[ARMAC];assert armac['flow']['fco']==450644000 and armac['flow']['fcf'] is None and armac['yield_percent'] is None
            fco=next(a for a in armac['flow']['accounts'] if a['code']=='6.01')
            assert fco['blocks_fcf'] and len(fco.get('documentary_conflict',[]))>=2
            assert all(Decimal(e['raw_value'])==Decimal('450645') and e['scale']=='MIL' for e in fco['documentary_conflict'])
            review_proof(armac,fco)
            record('directed_stage10_financial_controls',scenario=s,smart_negative=s=='current',armac_fco_preserved_and_blocked=True)
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=not args.headed)
            page=browser.new_page(viewport={'width':1440,'height':1000},accept_downloads=True)
            page.on('pageerror',lambda error:page_errors.append(str(error)))
            page.on('console',lambda message:console_errors.append(message.text) if message.type=='error' else None)
            def read_only(route):
                if route.request.method!='GET':mutations.append({'method':route.request.method,'url':route.request.url});route.abort()
                else:route.continue_()
            page.context.route('**/*',read_only)
            for scenario,rid in run_ids.items():
                go(page,'overview',scenario)
                summary=request(page,'/api/summary?scenario='+scenario).json();assert summary['id']==rid
                full_response=request(page,f'/api/export?scenario={scenario}&format=json')
                assert full_response.body()==(files[scenario]/'results.json').read_bytes()
                full=full_response.json();assert full==final[scenario]
                assert sum(summary['eligibility_summary']['states'].values())==summary['universe']
                assert sum(summary['eligibility_summary']['primary_causes'].values())==summary['universe']
                expect(page.locator('main')).to_contain_text('Elegibilidade')
                if scenario=='current':expect(page.locator('#execution-context')).to_contain_text('por companhia')
                else:
                    expect(page.locator('main')).to_contain_text('Datas do mercado')
                    expect(page.locator('main')).to_contain_text('Data solicitada')
                    expect(page.locator('main')).to_contain_text('Pregões selecionados')
                    for value in summary.get('market_date_audit',{}).get('effective_quote_dates',[]):expect(page.locator('main')).to_contain_text(day(value))
                    requested=summary.get('market_date_audit',{}).get('requested_date')
                    if requested:expect(page.locator('#execution-context')).to_contain_text(day(requested))
                layout(page,'overview '+scenario)
                shot(page,'01_overview',scenario)
                go(page,'universe',scenario)
                for state in ['eligible','review','ineligible','all']:
                    page.locator('#eligibility').select_option(state)
                    n=summary['universe'] if state=='all' else summary['eligibility_summary']['states'].get(state,0)
                    expect(page.locator('#result-count')).to_have_text(count_text(n))
                    values=request(page,f'/api/companies?scenario={scenario}&eligibility={state}&limit=2000').json()
                    assert values['total']==n and (state=='all' or all(c['eligibility']['state']==state for c in values['items']))
                for state in ['cancelled','suspended','unknown','active','all']:
                    page.locator('#registry').select_option(state)
                    values=request(page,f'/api/companies?scenario={scenario}&registry={state}&limit=2000').json()
                    expect(page.locator('#result-count')).to_have_text(count_text(values['total']))
                for state in ['equity_identified','equity_declared_unresolved','all']:
                    page.locator('#trading').select_option(state)
                    values=request(page,f'/api/companies?scenario={scenario}&trading={state}&limit=2000').json()
                    expect(page.locator('#result-count')).to_have_text(count_text(values['total']))
                for query,cn in [('B3SA3','09346601000125'),('tgma3','02351144000118'),('01.896.779/0001-38','01896779000138')]:
                    page.locator('#search').fill(query)
                    expect(page.locator(f'.company-link[data-company="{cn}"]')).to_be_visible()
                page.locator('#search').fill('');expect(page.locator('#result-count')).to_have_text(count_text(summary['universe']))
                shot(page,'02_filters',scenario)
                go(page,'ranking',scenario)
                expect(page.locator('#eligibility')).to_have_value('eligible');assert page.locator('#eligibility').is_disabled()
                ranked=request(page,f'/api/companies?scenario={scenario}&status=calculado&eligibility=eligible&limit=2000').json()
                expected=[c for c in full['companies'] if c['yield_percent'] is not None]
                assert ranked['total']==summary['calculated']==len(expected)
                assert {c['cnpj'] for c in ranked['items']}=={c['cnpj'] for c in expected}
                assert {c['cnpj'] for c in ranked['items'] if c['yield_percent']<0}=={c['cnpj'] for c in expected if c['yield_percent']<0}
                assert [c['yield_percent'] for c in ranked['items']]==sorted((c['yield_percent'] for c in ranked['items']),reverse=True)
                visible=[]
                if ranked['total']:
                    expect(page.locator('tbody .company-link').first).to_be_visible()
                    while True:
                        chunk=page.locator('tbody .company-link').evaluate_all('(nodes)=>nodes.map(node=>node.dataset.company)')
                        visible.extend(chunk)
                        if not page.locator('#next').count() or page.locator('#next').is_disabled():break
                        with page.expect_response(lambda r:'/api/companies?' in r.url):page.locator('#next').click()
                        expect(page.locator('tbody .company-link').first).not_to_have_attribute('data-company',chunk[0])
                    assert visible==[c['cnpj'] for c in ranked['items']]
                else:expect(page.locator('main')).to_contain_text('Nenhum indicador completo')
                shot(page,'03_ranking',scenario)
                layout(page,'ranking '+scenario)
                screened=request(page,f'/api/companies?scenario={scenario}&status=calculado&eligibility=eligible&profile=nonfinancial&limit=2000').json()
                raw_profile=request(page,f'/api/companies?scenario={scenario}&status=calculado&eligibility=eligible&profile=all&limit=2000').json()
                assert raw_profile==ranked,('explicit_all_profile_differs_from_default',scenario)
                assert page.request.get(base+f'/api/companies?scenario={scenario}&profile=invalid_profile').status==422
                expected_screened=[c for c in expected if 'setor_com_limitacoes_de_comparabilidade_do_fcf' not in c['warnings']]
                assert {c['cnpj'] for c in screened['items']}=={c['cnpj'] for c in expected_screened}
                assert {c['cnpj'] for c in screened['items'] if c['yield_percent']<0}=={c['cnpj'] for c in expected_screened if c['yield_percent']<0}
                if page.locator('#profile').count():
                    page.locator('#profile').select_option('nonfinancial');expect(page.locator('#result-count')).to_have_text(count_text(len(expected_screened)))
                    shot(page,'03_sector_screen',scenario)
                    page.locator('#profile').select_option('all');expect(page.locator('#result-count')).to_have_text(count_text(len(expected)))
                    profile_control='UI and API'
                else:profile_control='API verified; UI has no profile control'
                record('raw_ranking_and_sector_screen_keep_legitimate_negatives',scenario=scenario,raw_count=len(expected),screened_count=len(expected_screened),profile_control=profile_control)
                if expected:
                    sector=next((c['sector'] for c in expected if c['yield_percent']<0),expected[0]['sector'])
                    wanted=[c for c in expected if c['sector']==sector]
                    page.locator('#sector').select_option(label=sector)
                    expect(page.locator('#result-count')).to_have_text(count_text(len(wanted)))
                    page.locator('#sector').select_option('');expect(page.locator('#result-count')).to_have_text(count_text(len(expected)))
                # Real UI downloads plus byte/semantic comparisons with the identified run.
                matrix=out/f'browser_matrix_{scenario}_{rid}.csv'
                dl=download(page,'Matriz de requisitos',matrix);assert rid in dl.suggested_filename
                assert matrix.read_bytes()==(files[scenario]/'requirements_matrix.csv').read_bytes()
                matrix_json=request(page,f'/api/requirements?scenario={scenario}&format=json').body()
                assert matrix_json==(files[scenario]/'requirements_matrix.json').read_bytes()
                (out/f'browser_matrix_{scenario}_{rid}.json').write_bytes(matrix_json)
                audit=json.loads(matrix_json);assert len(audit['rows'])==summary['universe']
                exported=out/f'browser_export_{scenario}_{rid}.csv'
                dl=download(page,'↓ Exportar CSV',exported);assert rid in dl.suggested_filename
                assert exported.read_bytes()==request(page,f'/api/export?scenario={scenario}&format=csv').body()
                assert verify_export_csv(exported.read_bytes(),full)==summary['universe']
                exported_json=out/f'browser_export_{scenario}_{rid}.json'
                dl=download(page,'JSON completo',exported_json);assert rid in dl.suggested_filename
                assert exported_json.read_bytes()==(files[scenario]/'results.json').read_bytes()
                for artifact in [matrix,out/f'browser_matrix_{scenario}_{rid}.json',exported,exported_json]:
                    exports.append({'file':artifact.relative_to(ROOT).as_posix(),'scenario':scenario,'run_id':rid,'sha256':digest(artifact),'bytes':artifact.stat().st_size,'comparison':'byte equality with API; JSON/matrix also equal identified run files; CSV semantic fields checked'})
                record('overview_ranking_filters_and_exports',scenario=scenario,run_id=rid,universe=summary['universe'],yields=summary['calculated'],ranking_rows_seen=len(visible))
                go(page,'audit',scenario)
                expect(page.locator('main h1')).to_have_text('Auditoria de capital e eventos')
                capital_audit=request(page,'/api/audit?scenario='+scenario).json();assert capital_audit['run_id']==rid
                shot(page,'04_audit',scenario)
                # Every new yield/FCF and every previous yield is opened. No target count.
                details=sorted(set(derived_new[scenario])|set(new_fcf[scenario])|KNOWN_PENDING|DIRECTED|set(baseline_calculated[scenario])|set(original_calculated[scenario]))
                data={c['cnpj']:c for c in full['companies']}
                for cn in details:
                    c=data[cn];go(page,'company/'+cn,scenario)
                    expect(page.locator('.detail-head')).to_contain_text(c['document']['ID_DOC'])
                    expect(page.locator('#eligibility-evidence')).to_be_visible()
                    if c.get('blockers',{}).get('causes') or c.get('blockers',{}).get('consequences'):
                        expect(page.locator('#indicator-blockers')).to_be_visible()
                    else:expect(page.locator('#indicator-blockers')).to_have_count(0)
                    expect(page.locator('main')).to_contain_text('Capital, classes e preços')
                    assert request(page,f'/api/company/{cn}?scenario={scenario}').json()==c
                    if c['market']['classes']:
                        expect(page.locator('#quote-dates')).to_be_visible()
                        expect(page.locator('#quote-dates')).to_contain_text(re.compile('coleta do preço',re.I))
                        for label in ['PEDIDO DO CENÁRIO','PEDIDO DO SNAPSHOT','PREGÃO','COLETA DO PREÇO','CLASSE']:expect(page.locator('#quote-dates')).to_contain_text(label)
                        target_date=summary.get('market_date_audit',{}).get('requested_date') or summary['as_of'] if scenario=='latest' else c['document']['DT_REFER']
                        expect(page.locator('#quote-dates')).to_contain_text(day(target_date))
                        for s in c['market']['classes']:
                            expect(page.locator('#quote-dates')).to_contain_text(str(s['class_id']))
                            if s.get('price_date'):expect(page.locator('#quote-dates')).to_contain_text(day(s['price_date']))
                            if s.get('price_source'):assert s['price_source'] in page.locator('#quote-dates a').evaluate_all('(nodes)=>nodes.map(n=>n.getAttribute("href"))')
                            evidence=s.get('price_evidence',{})
                            collected=s.get('quote_collected_at') or evidence.get('collected_at') or evidence.get('retrieved_at')
                            audit_date=next((x for x in c['market'].get('date_audit',[]) if x['class_id']==s['class_id'] and (not x.get('ticker') or x['ticker']==s.get('ticker'))),{})
                            collected=audit_date.get('collected_at') or collected
                            if collected:
                                from zoneinfo import ZoneInfo
                                local=datetime.fromisoformat(collected.replace('Z','+00:00')).astimezone(ZoneInfo('America/Sao_Paulo'))
                                expect(page.locator('#quote-dates')).to_contain_text(local.strftime('%d/%m/%Y'))
                    if cn in KNOWN_PENDING:assert c['yield_percent'] is None,(scenario,cn,'known_conflict_or_pending_result_was_released')
                    if cn in PENDING_ACCOUNTS:
                        expect(accounting_row(page,PENDING_ACCOUNTS[cn])).to_contain_text('Impede o FCF')
                    if c['yield_percent'] is not None:verify_memory(c)
                    components=open_components(page,c)
                    if cn in {SMART,SMTO,UNIFIQUE}:assert components,(scenario,cn,'directed_opening_not_visible')
                    if cn==ARMAC:check_conflict_ui(page,c)
                    for key in ['fco','capex','fcf']:
                        if cn in DIRECTED:expect(page.locator('.formula')).to_contain_text(money_pattern(c['flow'][key]))
                    if scenario=='current' and cn=='33839910000111':
                        relevant=[a for a in c['flow']['accounts'] if a['code']=='6.01' or a.get('decision')=='include']
                        assert relevant and all(a['scale']=='UNIDADE' and Decimal(a['raw_value'])==Decimal(str(a['value_brl'])) for a in relevant)
                        expect(page.locator('main')).to_contain_text('UNIDADE')
                    if c['yield_percent'] is not None and c['yield_percent']<0:expect(page.locator('.kpi.accent strong')).to_contain_text('-')
                    layout(page,'detail '+cn+' '+scenario)
                    # Each baseline/new/control company gets its identified desktop evidence.
                    shot(page,'05_detail',scenario,cn)
                record('all_new_and_previous_company_memories',scenario=scenario,details_opened=len(details),new_yields=len(derived_new[scenario]),new_fcf=len(new_fcf[scenario]),baseline_yields=len(baseline_calculated[scenario]))
                # A valid zero remains an observation, independent from economic classification.
                zero_case=next((c for c in full['companies'] if any(a.get('declared_zero') and not a.get('blocks_fcf') and a.get('economic_decision',a.get('decision'))=='ambiguous' for a in c['flow']['accounts'])),None)
                if zero_case:
                    go(page,'company/'+zero_case['cnpj'],scenario)
                    expect(page.locator('main')).to_contain_text('Zero declarado — sem impacto no cálculo')
                    expect(page.locator('main')).to_contain_text('Observação · não impede o FCF')
                    zero=next(a for a in zero_case['flow']['accounts'] if a.get('declared_zero') and not a.get('blocks_fcf') and a.get('economic_decision',a.get('decision'))=='ambiguous')
                    row=accounting_row(page,zero['code']);expect(row).to_contain_text(zero['description']);expect(row).to_contain_text(str(zero['raw_value']))
                    expect(row).to_contain_text('Classificação econômica: Classificação pendente')
                    assert zero['value_brl']==0 and zero['calculation_status']=='zero_no_impact'
                    shot(page,'05_zero_observation',scenario,zero_case['cnpj'])
                pending_case=next((c for c in full['companies'] if any(a.get('calculation_status')=='classification_pending' and a.get('value_brl') not in {None,0} for a in c['flow']['accounts'])),None)
                if pending_case:
                    go(page,'company/'+pending_case['cnpj'],scenario)
                    a=next(a for a in pending_case['flow']['accounts'] if a.get('calculation_status')=='classification_pending' and a.get('value_brl') not in {None,0})
                    row=accounting_row(page,a['code']);expect(row).to_contain_text('Classificação pendente');expect(row).to_contain_text('Impede o FCF')
                missing_case=next((c for c in full['companies'] if any(a.get('calculation_status')=='required_data_missing' for a in c['flow']['accounts'])),None)
                if missing_case:
                    go(page,'company/'+missing_case['cnpj'],scenario)
                    a=next(a for a in missing_case['flow']['accounts'] if a.get('calculation_status')=='required_data_missing')
                    expect(accounting_row(page,a['code'])).to_contain_text('Dado necessário ausente');assert a['value_brl'] is None
                record('observations_separate_from_financial_blockers',scenario=scenario,zero_case=zero_case['cnpj'] if zero_case else None,classification_pending_case=pending_case['cnpj'] if pending_case else None,missing_data_case=missing_case['cnpj'] if missing_case else None)
                assert request(page,'/api/summary?scenario='+scenario).json()['id']==rid
            page.set_viewport_size({'width':390,'height':844})
            go(page,'overview','current');layout(page,'mobile overview');shot(page,'06_mobile_overview','current')
            go(page,'company/'+SMART,'current')
            smart=next(c for c in final['current']['companies'] if c['cnpj']==SMART)
            assert open_components(page,smart)
            expect(page.locator('#quote-dates')).to_be_visible();layout(page,'mobile Smart Fit expanded')
            shot(page,'07_mobile_smart_expanded','current',SMART)
            record('mobile_390_overview_and_smart_expanded',scenario='current',viewport=page.viewport_size)
            for scenario in run_ids:
                go(page,'overview',scenario);layout(page,'mobile overview '+scenario);shot(page,'08_mobile_overview',scenario)
                go(page,'ranking',scenario);layout(page,'mobile ranking '+scenario);shot(page,'09_mobile_ranking',scenario)
                negative=next((c for c in final[scenario]['companies'] if c['yield_percent'] is not None and c['yield_percent']<0 and c['cnpj'] in derived_new[scenario]),None)
                negative=negative or next((c for c in final[scenario]['companies'] if c['yield_percent'] is not None and c['yield_percent']<0),None)
                if negative:
                    go(page,'company/'+negative['cnpj'],scenario);expect(page.locator('.kpi.accent strong')).to_contain_text('-')
                    layout(page,'mobile negative '+scenario);shot(page,'10_mobile_negative',scenario,negative['cnpj'])
                observation=next((c for c in final[scenario]['companies'] if any(a.get('declared_zero') and not a.get('blocks_fcf') and a.get('economic_decision',a.get('decision'))=='ambiguous' for a in c['flow']['accounts'])),None)
                if observation:
                    go(page,'company/'+observation['cnpj'],scenario)
                    expect(page.locator('main')).to_contain_text('Observação · não impede o FCF')
                    layout(page,'mobile observation '+scenario);shot(page,'11_mobile_observation',scenario,observation['cnpj'])
                go(page,'company/'+TOTVS,scenario)
                expect(accounting_row(page,PENDING_ACCOUNTS[TOTVS])).to_contain_text('Impede o FCF')
                layout(page,'mobile pending '+scenario);shot(page,'12_mobile_pending',scenario,TOTVS)
                record('mobile_390_ranking_negatives_observations_and_pending',scenario=scenario,negative=negative['cnpj'] if negative else None,observation=observation['cnpj'] if observation else None,viewport=page.viewport_size)
            assert not page_errors,page_errors
            assert not mutations,mutations
            browser.close()
        report['passed']=True
    except Exception as exc:
        report.update(passed=False,error=str(exc),traceback=traceback.format_exc())
    finally:
        report.update(finished_at=datetime.now(timezone.utc).isoformat(),report_file=report_file.relative_to(ROOT).as_posix())
        report_file.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
        (out/'browser.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps({'passed':report['passed'],'runs':run_ids,'checks':len(checks),'screenshots':len(screenshots),'error':report.get('error'),'report_file':report['report_file']},ensure_ascii=True),flush=True)
    return 0 if report['passed'] else 1

if __name__=='__main__':raise SystemExit(main())
