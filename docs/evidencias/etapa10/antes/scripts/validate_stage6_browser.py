"""Processa ambos cenários e verifica matrizes/denominadores em Chromium real."""
from pathlib import Path
import csv,io,json,time,sys,re
from decimal import Decimal
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidencias/etapa6';SHOTS=OUT/'telas';SHOTS.mkdir(parents=True,exist_ok=True)
BASE='http://127.0.0.1:8000';steps=[];errors=[];runs={}
baseline=json.loads((OUT/'baseline.json').read_text(encoding='utf-8'))
old={s:json.loads((ROOT/'data/runs'/rid/'results.json').read_text(encoding='utf-8')) for s,rid in baseline['runs'].items()}
def ok(text):steps.append(text);print('OK:',text,flush=True)
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True);page=browser.new_page(viewport={'width':1440,'height':1000})
 page.on('pageerror',lambda error:errors.append(str(error)))
 page.goto(BASE+'/#update',wait_until='networkidle')
 for scenario in ['current','latest']:
  page.locator('#scenario').select_option(scenario)
  page.goto(BASE+'/#update',wait_until='networkidle')
  expect(page.locator('#run-scenario')).to_have_value(scenario)
  page.locator('#refresh').uncheck();page.locator('#market-provider').select_option('cached')
  reuse='--read-only' in sys.argv or ('--resume' in sys.argv and scenario=='current')
  if not reuse:
   with page.expect_response(lambda r:r.url==BASE+'/api/run' and r.request.method=='POST') as response:page.locator('#run-button').click()
   assert response.value.status==202
   expect(page.locator('#job-status')).to_have_text('Em andamento',timeout=10000)
   assert page.request.get(BASE+'/api/summary?scenario='+scenario).status==200
   page.screenshot(path=str(SHOTS/f'01_process_{scenario}.png'),full_page=True)
   expect(page.locator('#job-status')).to_have_text(re.compile('Concluída|Falha'),timeout=600000)
   assert page.locator('#job-status').inner_text()=='Concluída',page.request.get(BASE+'/api/job').json()
  run=page.request.get(BASE+'/api/summary?scenario='+scenario).json();runs[scenario]=run['id']
  job=page.request.get(BASE+'/api/job').json()
  if job.get('run_id')==run['id']:(OUT/f'browser_job_{scenario}.json').write_text(json.dumps(job,ensure_ascii=False,indent=2),encoding='utf-8')
  full=page.request.get(BASE+'/api/export?scenario='+scenario+'&format=json').json()
  previous={c['cnpj']:c for c in old[scenario]['companies']}
  for c in full['companies']:
   b=previous[c['cnpj']]
   if b['yield_percent'] is not None:
    assert c['yield_percent']==b['yield_percent'] and c['document']==b['document']
    assert c['flow']['fcf']==b['flow']['fcf'] and c['market']['market_cap']==b['market']['market_cap']
  ok(f'Processamento real {scenario}: {run["universe"]} companhias, {run["calculated"]} yields, execução anterior consultável durante o job')
  page.locator('nav [data-view="overview"]').click();expect(page.locator('main')).to_contain_text('Interseções e cobertura')
  audit=page.request.get(BASE+'/api/requirements?scenario='+scenario+'&format=json').json()
  assert len(audit['rows'])==run['universe']
  for scope in ['cvm','b3']:
   expected=[c for c in audit['rows'] if scope=='cvm' or c['trading_status']=='equity_identified']
   quartet=[r for r in expected if all(r['requirements'][k] for k in ['fcf','identity','quantities','prices'])]
   assert len(quartet)==run['requirements_summary'][scope]['quartet_count']
  page.screenshot(path=str(SHOTS/f'02_coverage_{scenario}.png'),full_page=True)
  page.locator('nav [data-view="ranking"]').click()
  expect(page.locator('main h1')).to_have_text('Ranking FCF Yield')
  if run['calculated']:expect(page.locator('tbody')).to_contain_text('PETROBRAS')
  else:expect(page.locator('main')).to_contain_text('Nenhum indicador completo neste cenário')
  page.screenshot(path=str(SHOTS/f'03_ranking_{scenario}.png'),full_page=True)
  with page.expect_download() as download:page.get_by_role('link',name='Matriz de requisitos',exact=True).click()
  downloaded=OUT/f'browser_matrix_{scenario}.csv';download.value.save_as(str(downloaded))
  with downloaded.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f,delimiter=';'))
  assert len(rows)==run['universe'];assert all(r['scenario']==scenario for r in rows)
  assert {'issues','classes','capital_position_date','events','assets','fcf_valid','capex_valid','fco_valid','annual_period','source_research','missing_evidence'}<=set(rows[0])
  ok(f'{scenario}: cobertura CVM/B3, interseções recalculadas, ranking e matriz CSV integral conferidos')
  page.locator('nav [data-view="universe"]').click();page.locator('#trading').select_option('equity_identified')
  expect(page.locator('#result-count')).to_have_text(str(run['requirements_summary']['b3']['denominator'])+' companhias')
  # Volta aos filtros gerais para que a navegação do próximo cenário permaneça independente.
  page.locator('#trading').select_option('all')
  page.locator('nav [data-view="audit"]').click()
  expect(page.locator('main h1')).to_have_text('Auditoria de capital e eventos')
  cases=page.request.get(BASE+'/api/audit?scenario='+scenario).json()
  assert cases['run_id']==run['id'] and cases['count']==(21 if scenario=='current' else 37)
  if scenario=='latest':
   expect(page.locator('main')).to_contain_text('Datas do mercado')
   assert cases['date_audit']['requested_date']==run['as_of']
   assert all('quote_date_audit' in row for row in cases['rows'])
  (OUT/f'browser_audit_{scenario}.json').write_text(json.dumps(cases,ensure_ascii=False,indent=2),encoding='utf-8')
  page.screenshot(path=str(SHOTS/f'03_audit_{scenario}.png'),full_page=True)
  ok(f'{scenario}: auditoria consultavel da coorte original e datas separadas conferidas')
  page.locator('nav [data-view="update"]').click()
 page.locator('#scenario').select_option('current')
 for proposal in json.loads((OUT/'historical/proposed_events.json').read_text(encoding='utf-8'))+json.loads((OUT/'historical/proposed_positions.json').read_text(encoding='utf-8')):
  cnpj=proposal['cnpj'];company=page.request.get(BASE+'/api/company/'+cnpj+'?scenario=current').json()
  assert company['yield_percent'] is not None
  total=sum((Decimal(s['issued_exact'])-Decimal(s['treasury_exact']))*Decimal(str(s['price'])) for s in company['market']['classes'] if s.get('price') is not None)
  assert abs(total-Decimal(company['market']['market_cap_exact']))<Decimal('0.01')
  page.goto(BASE+'/#company/'+cnpj,wait_until='networkidle')
  expect(page.locator('main')).to_contain_text('Capital e eventos no intervalo')
  expect(page.locator('main')).to_contain_text('Evidência suficiente')
  page.screenshot(path=str(SHOTS/f'04_new_{cnpj}.png'),full_page=True)
 ok('Novas entradas conferidas por classe, capitalizacao recalculada e fontes documentais visiveis')
 for cnpj in ['09295063000197','92665611000177']:
  page.goto(BASE+'/#company/'+cnpj,wait_until='networkidle')
  expect(page.locator('main')).to_contain_text('Fontes divergentes')
 ok('Technos e Dimed continuam pendentes com divergencias documentais explicitas')
 for cnpj,label,expected in [('02635522000195','jalles','144.866.000,00'),('07628528000159','brasilagro','56.909.000,00'),('08773135000100','2w','4.959.000,00'),('02421421000111','tim','13.440.069.000,00'),('33592510000154','vale','PNE_GOLDEN')]:
  page.goto(BASE+'/#company/'+cnpj,wait_until='networkidle');expect(page.locator('main')).to_contain_text(expected)
  if label in {'jalles','brasilagro'}:expect(page.locator('main')).to_contain_text('Capital e eventos no intervalo')
  if label=='2w':expect(page.locator('main')).to_contain_text('Zero declarado na DFP')
  page.screenshot(path=str(SHOTS/f'04_memory_{label}.png'),full_page=True)
 ok('2W com DFC completa e observações de zero; TIM e Vale preservadas com suas pendências')
 page.goto(BASE+'/#overview',wait_until='networkidle');page.set_viewport_size({'width':390,'height':844})
 expect(page.locator('main')).to_contain_text('Interseções e cobertura')
 assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
 page.screenshot(path=str(SHOTS/'05_mobile.png'),full_page=True)
 assert not errors,errors;browser.close();ok('Móvel sem transbordamento e sem erros JavaScript')
(OUT/'browser.json').write_text(json.dumps({'steps':steps,'errors':errors,'runs':runs,'screenshots':[p.name for p in sorted(SHOTS.glob('*.png'))]},ensure_ascii=False,indent=2),encoding='utf-8')
