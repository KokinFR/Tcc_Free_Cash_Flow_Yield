"""Fluxos reais em Chromium. Não simula respostas da API nem do provedor."""
from pathlib import Path
import csv
import json
import time
import sys
from playwright.sync_api import sync_playwright,expect

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/evidencias/etapa3/telas';OUT.mkdir(parents=True,exist_ok=True)
BASE='http://127.0.0.1:8000'
steps=[];errors=[];requests=[];runs={}
previous_report=OUT.parent/'browser_stage3.json'
previous_requests=json.loads(previous_report.read_text(encoding='utf-8')).get('run_requests',[]) if previous_report.exists() else []

def ok(message):steps.append(message);print('OK:',message,flush=True)

with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    page=browser.new_page(viewport={'width':1440,'height':1000})
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:requests.append(r.post_data_json) if r.method=='POST' and r.url==BASE+'/api/run' else None)
    page.goto(BASE+'/#update',wait_until='networkidle')
    expect(page.locator('#scenario')).to_have_value('current')
    if '--reuse-current-job' in sys.argv or '--reuse-runs' in sys.argv:
        checkpoint=OUT.parent/'browser_yfinance_job.json'
        state=json.loads((checkpoint if checkpoint.exists() else ROOT/'data/state.json').read_text(encoding='utf-8'))
        runs['current']=page.request.get(BASE+'/api/summary').json()
        assert state['status']=='complete' and state['run_id']==runs['current']['id']
        assert state['started_at']<=runs['current']['yfinance']['started_at']<=state['finished_at']
        (OUT.parent/'browser_yfinance_job.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
        ok('Retomada da navegação após processamento yfinance real já concluído pela tela; log e captura da execução preservados')
    else:
        page.locator('#refresh').uncheck();page.locator('#market-provider').select_option('yfinance')
        started=time.monotonic()
        with page.expect_response(lambda r:r.url==BASE+'/api/run' and r.request.method=='POST') as response:
            page.locator('#run-button').click()
        assert response.value.status==202
        expect(page.locator('#job-status')).to_have_text('Em andamento',timeout=10000)
        assert page.request.get(BASE+'/api/summary').status==200
        page.screenshot(path=str(OUT/'01_yfinance_segundo_plano.png'),full_page=True)
        expect(page.locator('#job-status')).to_have_text('Concluída',timeout=240000)
        runs['current']=page.request.get(BASE+'/api/summary').json()
        assert requests[-1]['market_provider']=='yfinance' and requests[-1]['refresh'] is False
        (OUT.parent/'browser_yfinance_job.json').write_text(json.dumps(page.request.get(BASE+'/api/job').json(),ensure_ascii=False,indent=2),encoding='utf-8')
        ok(f'Processamento com yfinance iniciado pela tela e concluído em {time.monotonic()-started:.1f}s; consultas anteriores acessíveis durante o trabalho')

    page.locator('nav [data-view="overview"]').click()
    expect(page.locator('main')).to_contain_text('Coleta yfinance')
    expect(page.locator('main')).to_contain_text('Recuperadas do cache')
    r=runs['current'];assert r['universe']==r['pending']+r['calculated']
    page.screenshot(path=str(OUT/'02_cobertura_retrospectiva.png'),full_page=True)
    ok('Cobertura por requisito, situação de negociação, fontes e estatísticas reais do provedor')

    page.locator('nav [data-view="ranking"]').click()
    expect(page.locator('tbody')).to_contain_text('22,33%')
    expect(page.locator('tbody')).to_contain_text('WEG')
    page.screenshot(path=str(OUT/'03_ranking_retrospectivo.png'),full_page=True)
    page.locator('button[data-company="33000167000101"]').click()
    expect(page.locator('main')).to_contain_text('410,25')
    expect(page.locator('main')).to_contain_text('Estimativas do fornecedor')
    expect(page.locator('main')).to_contain_text('Rastreabilidade das cotações')
    page.screenshot(path=str(OUT/'04_petrobras_classes_fontes.png'),full_page=True)
    ok('Petrobras preserva denominador e yield documentados; estimativas Yahoo aparecem separadas por símbolo')

    for cnpj,label,amount in [('84429695000111','weg','3.759.712.000,00'),('02421421000111','tim','13.440.069.000,00'),('33592510000154','vale','PNE_GOLDEN')]:
        page.goto(BASE+'/#company/'+cnpj,wait_until='networkidle')
        expect(page.locator('main')).to_contain_text(amount)
        company=page.request.get(BASE+'/api/company/'+cnpj).json()
        if label=='tim':
            assert company['statement']=='DFC_MI_ind' and company['flow']['fcf'] is None
            assert company['flow']['provisional_fcf']==8898574000
            expect(page.locator('main')).to_contain_text('provisório')
        if label=='vale':
            assert company['market']['market_cap'] is None and company['market']['checks']['quantities']
            special=next(c for c in company['market']['classes'] if c['class_id']=='PNE_GOLDEN')
            assert special['issued_exact']=='12' and special.get('price') is None
        if label=='weg':
            assert company['flow']['capex']==2691321000 and company['flow']['fcf']==3759712000
        page.screenshot(path=str(OUT/f'05_memoria_{label}.png'),full_page=True)
    ok('WEG, TIM e Vale conferidas contra as memórias: CAPEX, individual, FCF provisório e golden shares')

    page.locator('nav [data-view="universe"]').click()
    expect(page.locator('#trading')).to_be_visible()
    for state in ['equity_identified','no_equity_identified','identity_unresolved','unit_only']:
        with page.expect_response(lambda resp:'api/companies?' in resp.url and 'trading='+state in resp.url) as response:
            page.locator('#trading').select_option(state)
        result=response.value.json()
        assert result['total']==r['trading_counts'].get(state,0),(state,result['total'])
        assert all(c['trading_status']==state for c in result['items'])
        if state=='no_equity_identified':
            expect(page.locator('tbody')).to_contain_text('Sem ação B3')
            page.screenshot(path=str(OUT/'06_universo_sem_acao.png'),full_page=True)
    page.locator('#trading').select_option('all')
    with page.expect_download() as download:page.get_by_role('link',name='↓ Exportar CSV',exact=True).click()
    csv_path=OUT.parent/'universo_retrospectivo.csv';download.value.save_as(str(csv_path))
    with csv_path.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f,delimiter=';'))
    assert len(rows)==r['universe']
    assert {'fcf_exercise','document_id','received','capital_position_date','quote_dates','price_sources','scenario','issues'}<=set(rows[0])
    assert all(c['scenario']=='current' for c in rows)
    ok('Filtros de mercado reconciliam ao universo; CSV contém todas as companhias e as datas do indicador')

    page.locator('#scenario').select_option('latest')
    page.locator('nav [data-view="update"]').click()
    expect(page.locator('#run-scenario')).to_have_value('latest')
    page.locator('#refresh').uncheck()
    expect(page.locator('#market-provider')).to_have_value('cached')
    if '--reuse-runs' not in sys.argv:
        page.locator('#run-button').click()
        expect(page.locator('#job-status')).to_have_text('Em andamento',timeout=10000)
        expect(page.locator('#job-status')).to_have_text('Concluída',timeout=240000)
    latest=page.request.get(BASE+'/api/summary?scenario=latest').json();runs['latest']=latest
    assert latest['id']!=r['id'] and latest['valuation_mode']=='latest'
    assert latest['universe']==r['universe'] and latest['fcf_available']==r['fcf_available']
    page.locator('nav [data-view="overview"]').click()
    expect(page.locator('main')).to_contain_text('Capital válido no pregão')
    page.screenshot(path=str(OUT/'07_cobertura_ultimo_fechamento.png'),full_page=True)
    page.locator('nav [data-view="ranking"]').click()
    if latest['calculated']==0:expect(page.locator('main')).to_contain_text('Nenhum indicador completo neste cenário')
    page.screenshot(path=str(OUT/'08_ranking_ultimo_fechamento.png'),full_page=True)
    page.goto(BASE+'/#company/33000167000101',wait_until='networkidle')
    expect(page.locator('main')).to_contain_text('Posição acionária sem comprovação')
    current_price=page.request.get(BASE+'/api/company/33000167000101?scenario=latest').json()
    assert current_price['flow']['fcf']==91619000000
    assert current_price['market']['market_cap'] is None and not current_price['market']['checks']['capital_date']
    assert all(c['price_provider']=='yfinance' for c in current_price['market']['classes'])
    page.screenshot(path=str(OUT/'09_petrobras_capital_pendente_atual.png'),full_page=True)
    latest_csv=page.request.get(BASE+'/api/export?scenario=latest')
    (OUT.parent/'universo_ultimo_fechamento.csv').write_bytes(latest_csv.body())
    ok('Cenário último fechamento separado: numerador anual preservado e capital sem vigência bloqueia publicação')

    page.locator('nav [data-view="method"]').click()
    expect(page.locator('main')).to_contain_text('Cenário e provedor desta execução')
    page.screenshot(path=str(OUT/'10_metodo_fontes.png'),full_page=True)
    page.locator('#scenario').select_option('current')
    page.locator('nav [data-view="overview"]').click()
    page.set_viewport_size({'width':390,'height':844})
    expect(page.locator('main')).to_contain_text('Coleta yfinance')
    assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth')
    page.screenshot(path=str(OUT/'11_mobile.png'),full_page=True)
    ok('Método atualizado e navegação móvel sem transbordamento da página')
    assert not errors,errors
    browser.close()

(OUT.parent/'browser_stage3.json').write_text(json.dumps({'steps':steps,'errors':errors,'run_requests':previous_requests+requests,
    'runs':{s:{k:v for k,v in r.items() if k not in ['sources','collection','capital_collection','yfinance']} for s,r in runs.items()},
    'screenshots':[f.name for f in sorted(OUT.glob('*.png'))]},ensure_ascii=False,indent=2),encoding='utf-8')
