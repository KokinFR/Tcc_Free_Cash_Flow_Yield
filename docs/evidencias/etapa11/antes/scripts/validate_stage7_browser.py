"""Validação real no Chromium das execuções finais e dos novos filtros."""
from pathlib import Path
import csv,io,json,traceback,sys
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidencias/etapa7';SHOTS=OUT/'telas';SHOTS.mkdir(exist_ok=True)
BASE='http://127.0.0.1:8000';checks=[];errors=[];runs={}
try:
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True);page=browser.new_page(viewport={'width':1440,'height':1000})
        page.on('pageerror',lambda error:errors.append(str(error)))
        for scenario in ['current','latest']:
            page.goto(BASE+'/#overview',wait_until='networkidle');page.locator('#scenario').select_option(scenario)
            run=page.request.get(BASE+'/api/summary?scenario='+scenario).json();runs[scenario]=run['id']
            expect(page.locator('main')).to_contain_text('Elegibilidade')
            assert sum(run['eligibility_summary']['states'].values())==run['universe']
            assert sum(run['eligibility_summary']['primary_causes'].values())==run['universe']
            page.screenshot(path=str(SHOTS/f'01_overview_{scenario}.png'),full_page=True)
            page.goto(BASE+'/#universe',wait_until='networkidle')
            for state in ['eligible','review','ineligible','all']:
                page.locator('#eligibility').select_option(state)
                expected=run['universe'] if state=='all' else run['eligibility_summary']['states'].get(state,0)
                expect(page.locator('#result-count')).to_have_text(f'{expected:,}'.replace(',','.')+(' companhia' if expected==1 else ' companhias'))
                response=page.request.get(BASE+f'/api/companies?scenario={scenario}&eligibility={state}&limit=2000').json()
                assert response['total']==expected
                assert state=='all' or all(c['eligibility']['state']==state for c in response['items'])
            for state in ['cancelled','suspended','unknown','active','all']:
                page.locator('#registry').select_option(state)
                response=page.request.get(BASE+f'/api/companies?scenario={scenario}&registry={state}&limit=2000').json()
                count=response['total'];expect(page.locator('#result-count')).to_have_text(f'{count:,}'.replace(',','.')+(' companhia' if count==1 else ' companhias'))
            page.locator('#trading').select_option('equity_declared_unresolved')
            response=page.request.get(BASE+f'/api/companies?scenario={scenario}&trading=equity_declared_unresolved').json()
            count=response['total'];expect(page.locator('#result-count')).to_have_text(f'{count:,}'.replace(',','.')+(' companhia' if count==1 else ' companhias'))
            page.locator('#trading').select_option('all')
            # Busca por código cadastral e ticker normalizado.
            search=page.locator('#search')
            for query,cnpj in [('B3SA3','09346601000125'),('tgma3','02351144000118')]:
                search.fill(query)
                expect(page.locator(f'.company-link[data-company="{cnpj}"]')).to_be_visible()
            search.fill('');expect(page.locator('#result-count')).to_have_text(f'{run["universe"]:,}'.replace(',','.')+' companhias')
            page.screenshot(path=str(SHOTS/f'02_filters_{scenario}.png'),full_page=True)
            page.goto(BASE+'/#ranking',wait_until='networkidle')
            expect(page.locator('#eligibility')).to_have_value('eligible')
            assert page.locator('#eligibility').is_disabled()
            ranked=page.request.get(BASE+f'/api/companies?scenario={scenario}&status=calculado&eligibility=eligible&limit=2000').json()
            assert ranked['total']==run['calculated']
            if run['calculated']:expect(page.locator('tbody')).to_contain_text('PETROBRAS')
            else:expect(page.locator('main')).to_contain_text('Nenhum indicador completo')
            page.screenshot(path=str(SHOTS/f'03_ranking_{scenario}.png'),full_page=True)
            audit=page.request.get(BASE+f'/api/requirements?scenario={scenario}&format=json').json()
            assert len(audit['rows'])==run['universe']
            raw=page.request.get(BASE+f'/api/requirements?scenario={scenario}').body()
            (OUT/f'browser_matrix_{scenario}.csv').write_bytes(raw)
            saved=(ROOT/'data/runs'/run['id']/'requirements_matrix.csv').read_bytes();assert raw==saved
            rows=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig')),delimiter=';'))
            assert len(rows)==run['universe'] and {'eligibility','primary_cause','blockers','valuation_state','effective_assets'}<=set(rows[0])
            rawexport=page.request.get(BASE+f'/api/export?scenario={scenario}').body().decode('utf-8-sig')
            exports=list(csv.DictReader(io.StringIO(rawexport),delimiter=';'));assert len(exports)==run['universe']
            assert all(json.loads(r['blockers'])['primary']['requirement']==r['primary_cause'] for r in exports)
            for company in ['09346601000125','02351144000118','52270350000171','02421421000111','51466860000156']:
                page.goto(BASE+'/#company/'+company,wait_until='networkidle')
                expect(page.locator('#eligibility-evidence')).to_be_visible()
                expect(page.locator('#indicator-blockers')).to_be_visible()
                detail=page.request.get(BASE+f'/api/company/{company}?scenario={scenario}').json()
                assert detail['eligibility']['policy']=='equity-ranking-temporal-v1'
                assert detail['yield_percent'] is None
                if company=='09346601000125' and scenario=='current':
                    assert any(c.get('quantity_conflict') for c in detail['market']['classes'])
                if company in {'09346601000125','02351144000118'}:
                    page.screenshot(path=str(SHOTS/f'04_detail_{company}_{scenario}.png'),full_page=True)
            page.goto(BASE+'/#company/10345009000198',wait_until='networkidle')
            expect(page.locator('main')).to_contain_text('Zero declarado — sem impacto no cálculo')
            expect(page.locator('main')).to_contain_text('Classificação pendente')
            checks.append({'scenario':scenario,'run_id':run['id'],'universe':run['universe'],'yields':run['calculated'],
                           'eligibility_states':run['eligibility_summary']['states'],'exports_verified':True})
        page.set_viewport_size({'width':390,'height':844})
        page.goto(BASE+'/#company/02351144000118',wait_until='networkidle')
        expect(page.locator('#eligibility-evidence')).to_be_visible()
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.screenshot(path=str(SHOTS/'05_mobile.png'),full_page=True)
        assert not errors,errors
        browser.close()
except Exception as exc:
    result={'passed':False,'error':str(exc),'traceback':traceback.format_exc(),'checks':checks,'javascript_errors':errors}
    (OUT/'browser.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=True)[:4000]);sys.exit(1)
result={'passed':True,'checks':checks,'runs':runs,'javascript_errors':errors,'screenshots':len(list(SHOTS.glob('*.png')))}
(OUT/'browser.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=True))
