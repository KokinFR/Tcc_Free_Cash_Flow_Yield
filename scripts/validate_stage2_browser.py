"""Fluxos reais da etapa2 em Chromium, sem respostas simuladas."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidencias/etapa2/telas';OUT.mkdir(parents=True,exist_ok=True)
steps=[];errors=[]
def ok(message):steps.append(message);print('OK:',message,flush=True)
with sync_playwright() as p:
 b=p.chromium.launch(headless=True);page=b.new_page(viewport={'width':1440,'height':1000})
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto('http://127.0.0.1:8000/#update',wait_until='networkidle')
 page.locator('#refresh').uncheck();page.locator('#run-button').click()
 expect(page.locator('#job-status')).to_have_text('Em andamento',timeout=10000)
 page.screenshot(path=str(OUT/'01_processamento.png'),full_page=True)
 expect(page.locator('#job-status')).to_have_text('Concluída',timeout=240000)
 ok('Processamento completo real pelo navegador, usando fontes locais preservadas e lote importado/coletado')
 page.get_by_role('link',name='Visão geral').click();expect(page.locator('main')).to_contain_text('Ativos identificados')
 summary=page.request.get('http://127.0.0.1:8000/api/summary').json()
 assert summary['universe']==summary['pending']+summary['calculated'];assert summary['coverage']['identity']>300
 page.screenshot(path=str(OUT/'02_resumo_cobertura.png'),full_page=True);ok('Cobertura independente por requisito e reconciliação do universo')
 page.get_by_role('link',name='Ranking FCF Yield').click()
 expect(page.locator('tbody')).to_contain_text('22,33%');expect(page.locator('tbody')).to_contain_text('WEG')
 page.screenshot(path=str(OUT/'03_ranking.png'),full_page=True)
 page.locator('#search').fill('WEGE3');expect(page.locator('#result-count')).to_have_text('1 companhia')
 page.locator('button[data-company="84429695000111"]').click();expect(page.locator('main')).to_contain_text('3.759.712.000,00')
 expect(page.locator('main')).to_contain_text('Revisões documentais consumidas');page.screenshot(path=str(OUT/'04_weg_revisoes.png'),full_page=True)
 ok('WEG com CAPEX e yield reais, fontes, localizadores e revalidação visíveis')
 page.goto('http://127.0.0.1:8000/#company/02421421000111',wait_until='networkidle')
 expect(page.locator('main')).to_contain_text('13.440.069.000,00');expect(page.locator('main')).to_contain_text('provisório')
 tim=page.request.get('http://127.0.0.1:8000/api/company/02421421000111').json()
 assert tim['flow']['fcf'] is None and tim['statement']=='DFC_MI_ind' and tim['flow']['fco']==13440069000
 page.screenshot(path=str(OUT/'05_tim_corrigida.png'),full_page=True);ok('TIM: individual pertinente, FCO reconciliado e FCF provisório bloqueado por Outros')
 page.goto('http://127.0.0.1:8000/#company/33592510000154',wait_until='networkidle')
 expect(page.locator('main')).to_contain_text('Reconciliação de precisão');expect(page.locator('main')).to_contain_text('PNE_GOLDEN')
 vale=page.request.get('http://127.0.0.1:8000/api/company/33592510000154').json()
 assert vale['market']['market_cap'] is None and vale['market']['checks']['quantities']
 page.screenshot(path=str(OUT/'06_vale_precisao_pendencias.png'),full_page=True);ok('Vale: precisão exata preservada e total bloqueado por golden shares sem preço')
 page.get_by_role('link',name='Universo e pendências').click();expect(page.locator('#registry')).to_be_visible()
 for value in ['active','cancelled','suspended','unknown','all']:
  page.locator('#registry').select_option(value)
  page.wait_for_timeout(500)
 page.screenshot(path=str(OUT/'07_universo_filtros.png'),full_page=True)
 with page.expect_download() as d:page.get_by_role('link',name='Exportar CSV').click()
 d.value.save_as(str(OUT.parent/'universo_depois.csv'));ok('Filtros cadastrais e exportação do universo completo')
 page.get_by_role('link',name='Método e fontes').click();expect(page.locator('main')).to_contain_text('Quadro consolidado sem')
 page.screenshot(path=str(OUT/'08_metodo.png'),full_page=True)
 page.get_by_role('link',name='Visão geral').click();page.set_viewport_size({'width':390,'height':844})
 expect(page.locator('main')).to_contain_text('Ativos identificados');assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth')
 page.screenshot(path=str(OUT/'09_mobile.png'),full_page=True);ok('Navegação móvel sem transbordamento da página')
 assert not errors,errors;b.close()
(OUT.parent/'browser_stage2.json').write_text(json.dumps({'steps':steps,'errors':errors,'screenshots':[f.name for f in sorted(OUT.glob('*.png'))]},ensure_ascii=False,indent=2),encoding='utf-8')
