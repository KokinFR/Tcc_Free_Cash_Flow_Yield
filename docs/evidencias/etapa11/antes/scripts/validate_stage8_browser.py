"""Validação somente leitura em Chromium, vinculada a IDs finais explícitos.

Não inicia processamento ou coleta. Os cenários/API devem apontar aos IDs dados.
Os resultados novos e as entradas preservadas são derivados do baseline etapa8.
"""
from pathlib import Path
from datetime import datetime,timezone
from decimal import Decimal
import argparse,csv,hashlib,io,json,re,sys,traceback
from playwright.sync_api import sync_playwright,expect

ROOT=Path(__file__).resolve().parents[1]

def load(path):return json.loads(Path(path).read_text(encoding='utf8'))
def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def day(value):return '/'.join(str(value)[:10].split('-')[::-1]) if value else '—'
def count_text(n):return f'{n:,}'.replace(',','.')+(' companhia' if n==1 else ' companhias')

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
    return len(rows)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--current-run',required=True);parser.add_argument('--latest-run',required=True)
    parser.add_argument('--base-url',default='http://127.0.0.1:8000');parser.add_argument('--headed',action='store_true')
    args=parser.parse_args()
    run_ids={'current':args.current_run,'latest':args.latest_run}
    for rid in run_ids.values():assert re.fullmatch(r'\d{8}T\d{6}_[0-9a-f]{8}',rid),rid
    session=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    out=ROOT/'docs/evidencias/etapa8';shots=out/'telas'/session;shots.mkdir(parents=True,exist_ok=True)
    base=args.base_url.rstrip('/');checks=[];screenshots=[];page_errors=[];console_errors=[]
    baseline=load(out/'baseline.json')
    old={s:load(ROOT/'data/runs'/baseline['runs'][s]/'results.json') for s in run_ids}
    files={s:ROOT/'data/runs'/rid for s,rid in run_ids.items()}
    final={s:load(path/'results.json') for s,path in files.items()}
    baseline_calculated={s:{c['cnpj']:c for c in old[s]['companies'] if c['yield_percent'] is not None} for s in run_ids}
    derived_new={s:sorted(c['cnpj'] for c in final[s]['companies'] if c['yield_percent'] is not None and c['cnpj'] not in baseline_calculated[s]) for s in run_ids}
    report={'session':session,'runs':run_ids,'baseline_runs':baseline['runs'],'derived_new_yields':derived_new,'checks':checks,'screenshots':screenshots,'javascript_errors':page_errors,'console_errors':console_errors,'production_requests':'GET only; no run, import, refresh or provider collection'}
    report_file=out/f'browser_{args.current_run}_{args.latest_run}_{session}.json'
    def record(name,**data):
        checks.append({'check':name,**data});print(json.dumps({'passed':name,**data},ensure_ascii=True),flush=True)
    def request(page,path):
        response=page.request.get(base+path);assert response.status==200,(path,response.status);return response
    def visible_execution(page,rid):expect(page.locator('#execution-context')).to_contain_text(rid)
    def shot(page,label,scenario,company=None):
        rid=run_ids[scenario];visible_execution(page,rid)
        name=f'{label}_{scenario}_{company+"_" if company else ""}{rid}.png'
        target=shots/name;page.screenshot(path=str(target),full_page=True)
        screenshots.append({'file':target.relative_to(ROOT).as_posix(),'run_id':rid,'scenario':scenario,'cnpj':company,'sha256':digest(target)})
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
        for s in run_ids:
            assert final[s]['id']==run_ids[s]
            # Preserve the identified baseline files and the existing financial memories.
            baseline_file=f'data/runs/{baseline["runs"][s]}/results.json'
            assert digest(ROOT/baseline_file)==baseline['previous_run_files'][baseline_file]
            by_cnpj={c['cnpj']:c for c in final[s]['companies']}
            for cn,b in baseline_calculated[s].items():
                c=by_cnpj[cn]
                assert c['document']==b['document'] and c['yield_percent']==b['yield_percent'],('baseline_result_changed',s,cn)
                assert all(c['flow'][k]==b['flow'][k] for k in ['fco','capex','fcf']) and c['market']['market_cap_exact']==b['market']['market_cap_exact'],('baseline_components_changed',s,cn)
            record('baseline_financial_memories_preserved',scenario=s,count=len(baseline_calculated[s]))
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=not args.headed)
            page=browser.new_page(viewport={'width':1440,'height':1000},accept_downloads=True)
            page.on('pageerror',lambda error:page_errors.append(str(error)))
            page.on('console',lambda message:console_errors.append(message.text) if message.type=='error' else None)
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
                assert verify_export_csv(exported.read_bytes(),full)==summary['universe']
                exported_json=out/f'browser_export_{scenario}_{rid}.json'
                dl=download(page,'JSON completo',exported_json);assert rid in dl.suggested_filename
                assert exported_json.read_bytes()==(files[scenario]/'results.json').read_bytes()
                record('overview_ranking_filters_and_exports',scenario=scenario,run_id=rid,universe=summary['universe'],yields=summary['calculated'],ranking_rows_seen=len(visible))
                go(page,'audit',scenario)
                expect(page.locator('main h1')).to_have_text('Auditoria de capital e eventos')
                capital_audit=request(page,'/api/audit?scenario='+scenario).json();assert capital_audit['run_id']==rid
                shot(page,'04_audit',scenario)
                positive={'01896779000138','05878397000132','02351144000118','02800026000140','60840055000131','33839910000111','06047087000139','33000167000101'}
                negative={'09346601000125','02421421000111','09295063000197','92665611000177','00000000000191','58430828000160','33611500000119','03220438000173',
                          '01545826000107','03847461000192','61584140000149','61351532000168','33592510000154','51466860000156',
                          '16670085000155','07689002000189','59693110000129'}
                # Every new complete result is opened: no fixed coverage/yield target.
                details=sorted(set(derived_new[scenario])|positive|negative|set(baseline_calculated[scenario]))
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
                        for s in c['market']['classes']:
                            if s.get('price_date'):expect(page.locator('#quote-dates')).to_contain_text(day(s['price_date']))
                    if cn in negative:assert c['yield_percent'] is None,(scenario,cn,'known_pending_result_was_released')
                    if scenario=='current' and cn in positive:assert c['yield_percent'] is not None,(cn,'expected_complete_result_missing')
                    if c['yield_percent'] is not None:verify_memory(c)
                    if scenario=='current' and cn=='33839910000111':
                        relevant=[a for a in c['flow']['accounts'] if a['code']=='6.01' or a.get('decision')=='include']
                        assert relevant and all(a['scale']=='UNIDADE' and Decimal(a['raw_value'])==Decimal(str(a['value_brl'])) for a in relevant)
                        expect(page.locator('main')).to_contain_text('UNIDADE')
                    if scenario=='current' and cn=='06047087000139':
                        assert c['yield_percent']<0;expect(page.locator('.kpi.accent strong')).to_contain_text('-')
                    if cn in positive|negative or cn in derived_new[scenario]:shot(page,'05_detail',scenario,cn)
                record('all_new_and_required_company_memories',scenario=scenario,details_opened=len(details),new_yields=len(derived_new[scenario]))
                # A valid zero remains an observation, independent from economic classification.
                zero_case=next((c for c in full['companies'] if any(a.get('declared_zero') and not a.get('blocks_fcf') and a.get('economic_decision',a.get('decision'))=='ambiguous' for a in c['flow']['accounts'])),None)
                if zero_case:
                    go(page,'company/'+zero_case['cnpj'],scenario)
                    expect(page.locator('main')).to_contain_text('Zero declarado — sem impacto no cálculo')
                    expect(page.locator('main')).to_contain_text('Observação · não impede o FCF')
                assert request(page,'/api/summary?scenario='+scenario).json()['id']==rid
            page.set_viewport_size({'width':390,'height':844})
            go(page,'company/02351144000118','current')
            expect(page.locator('#quote-dates')).to_be_visible();assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            shot(page,'06_mobile','current','02351144000118')
            assert not page_errors,page_errors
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
