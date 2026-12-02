"""Verifica a aplicação real somente com GETs; não dispara coletas."""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import json

from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--url', default='http://127.0.0.1:8765')
    parser.add_argument('--channel', default='chrome', help='Navegador instalado; não baixa executáveis')
    args = parser.parse_args()
    out = ROOT/'docs/evidencias/integracao_metodologia'/datetime.now(timezone.utc).strftime('browser_%Y%m%dT%H%M%S%f')
    out.mkdir(parents=True, exist_ok=False)
    errors, calls, checks = [], [], []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, channel=args.channel)
        page = browser.new_page(viewport={'width': 1440, 'height': 1000})
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('request', lambda r: calls.append({'method': r.method, 'url': r.url}))
        get = lambda path: page.request.get(args.url+path).json()
        ranked = get('/api/companies?scenario=current&status=calculado&eligibility=eligible&limit=2000')
        public = get('/api/summary?scenario=current&scope=ranking')
        assert public['calculated'] == ranked['total'] > 0
        assert all(c['status'] == 'calculado' and c['eligibility']['state'] == 'eligible'
                   and c['accounting_status'] == 'validated' and c['market_cap'] > 0
                   and c['fcf'] is not None and not c['issues'] for c in ranked['items'])
        values = [c['yield_percent'] for c in ranked['items']]
        assert values == sorted(values, reverse=True)
        page.goto(args.url, wait_until='networkidle')
        expect(page.locator('h1')).to_contain_text('fluxo de caixa')
        assert page.locator('nav a[href="#universe"]').count() == 0
        assert page.locator('nav a').count() == 3
        page.screenshot(path=str(out/'overview.png'), full_page=True)
        checks.append('Página inicial e resumo restritos a cálculos validados')
        page.locator('nav a[href="#ranking"]').click()
        expect(page.locator('#result-count')).to_contain_text(str(ranked['total']))
        expect(page.locator('#next')).to_be_enabled()
        first = page.locator('[data-company]').first.inner_text()
        page.locator('#next').click()
        expect(page.locator('.pagination')).to_contain_text('51')
        page.locator('#prev').click()
        expect(page.locator('[data-company]').first).to_have_text(first)
        page.locator('#search').fill('33000167000101')
        expect(page.locator('#result-count')).to_have_text('1 companhia')
        expect(page.locator('tbody')).to_contain_text('PETROBRAS')
        page.locator('[data-company]').click()
        expect(page.locator('h1')).to_contain_text('PETROBRAS')
        expect(page.get_by_role('heading', name='Memória contábil')).to_be_visible()
        expect(page.get_by_role('heading', name='Capital, classes e preços')).to_be_visible()
        expect(page.get_by_text('Comparação com o notebook · fora do ranking', exact=True)).to_be_visible()
        included = page.get_by_text('Valor utilizado no cálculo', exact=True).first
        zero = page.get_by_text('Zero declarado — sem impacto no cálculo', exact=True).first
        expect(included).to_have_css('background-color', 'rgb(233, 245, 238)')
        expect(zero).to_have_css('background-color', 'rgb(229, 231, 235)')
        assert page.locator('.tag.green').get_by_text('Zero declarado — sem impacto no cálculo', exact=True).count() == 0
        assert '/static/app.js?v=' in page.locator('script[src*="/static/app.js"]').get_attribute('src')
        assert '/static/style.css?v=' in page.locator('link[href*="/static/style.css"]').get_attribute('href')
        page.screenshot(path=str(out/'petrobras.png'), full_page=True)
        checks.append('Ranking: busca por CNPJ, paginação, memória por classe e cores dos estados contábeis')
        page.goto(args.url+'/#ranking', wait_until='networkidle')
        page.locator('#sort').select_option('name')
        expect(page.locator('#result-count')).to_contain_text(str(ranked['total']))
        page.locator('#sector').select_option(ranked['items'][0]['sector'])
        expect(page.locator('tbody')).to_contain_text(ranked['items'][0]['sector'])
        page.goto(args.url+'/#ranking', wait_until='networkidle')
        page.screenshot(path=str(out/'ranking.png'), full_page=True)
        for scenario in ('latest', 'historical'):
            page.locator('#scenario').select_option(scenario)
            expect(page.get_by_text('Nenhum indicador completo neste cenário.', exact=True)).to_be_visible()
            assert page.locator('tbody tr').count() == 0
            assert get(f'/api/companies?scenario={scenario}&status=calculado&eligibility=eligible')['total'] == 0
        page.screenshot(path=str(out/'empty_historical.png'), full_page=True)
        page.locator('#scenario').select_option('latest')
        page.locator('nav a[href="#overview"]').click()
        expect(page.get_by_role('heading', name='Nenhum FCF Yield validado neste cenário.')).to_be_visible()
        page.screenshot(path=str(out/'empty_latest.png'), full_page=True)
        checks.append('Cenários vazios sem reutilização de resultados retrospectivos')
        page.locator('#scenario').select_option('current')
        page.set_viewport_size({'width': 390, 'height': 844})
        expect(page.get_by_role('heading', name='Maiores FCF Yields validados')).to_be_visible()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.screenshot(path=str(out/'mobile.png'), full_page=True)
        page.goto(args.url+'/#universe', wait_until='networkidle')
        expect(page).to_have_url(args.url+'/#ranking')
        checks.append('Layout móvel e redirecionamento da antiga listagem pública')
        assert not errors, errors
        assert all(r['method'] == 'GET' for r in calls), calls
        for r in calls:
            if '/api/companies?' in r['url']:
                assert 'status=calculado' in r['url'] and 'eligibility=eligible' in r['url'], r
        assert not any('/api/run' in r['url'] for r in calls)
        checks.append('Todas as consultas da interface filtradas; nenhuma coleta ou POST')
        report = {'status': 'passed', 'checks': checks, 'errors': errors,
                  'public_count': ranked['total'], 'requests': calls}
        (out/'result.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
        browser.close()
    print(json.dumps({'folder': str(out), 'checks': checks, 'count': ranked['total']}, ensure_ascii=True))


if __name__ == '__main__':
    main()
