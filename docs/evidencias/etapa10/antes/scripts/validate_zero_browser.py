"""Regressão visual em Chromium e conferência das exportações, sem criar execuções."""
from pathlib import Path
import csv
import io
import json
import sys
import traceback
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/evidencias/etapa6_zero'
OUT.mkdir(parents=True, exist_ok=True)
BASE = 'http://127.0.0.1:8000'
errors = []
checks = []
try:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={'width': 1440, 'height': 1000})
        page.on('pageerror', lambda error: errors.append(str(error)))
        for scenario in ['current', 'latest']:
            page.goto(BASE + '/#overview', wait_until='networkidle')
            page.locator('#scenario').select_option(scenario)
            page.goto(BASE + '/#company/10345009000198', wait_until='networkidle')
            row = page.locator('tr').filter(has_text='Variação do imobilizado e intang')
            expect(row).to_contain_text('Zero declarado — sem impacto no cálculo')
            expect(row).to_contain_text('Classificação pendente')
            expect(row).to_contain_text('Observação · não impede o FCF')
            assert 'Dúvida' not in row.inner_text()
            row.screenshot(path=str(OUT / f'zero_detail_{scenario}.png'))
            page.screenshot(path=str(OUT / f'zero_{scenario}.png'), full_page=True)
            company = page.request.get(BASE + '/api/company/10345009000198?scenario=' + scenario).json()
            assert company['flow']['fcf'] == 159000
            assert not company['flow']['issues']
            audit = page.request.get(BASE + '/api/requirements?scenario=' + scenario + '&format=json').json()
            record = next(r for r in audit['rows'] if r['cnpj'] == company['cnpj'])
            account = next(a for a in record['accounts'] if a['code'] == '6.02.05')
            assert account['economic_decision'] == 'ambiguous'
            assert account['calculation_status'] == 'zero_no_impact' and not account['blocks_fcf']
            assert record['accounting_observations']
            raw = page.request.get(BASE + '/api/export?scenario=' + scenario).body().decode('utf-8-sig')
            export = next(r for r in csv.DictReader(io.StringIO(raw), delimiter=';') if r['cnpj'] == company['cnpj'])
            assert int(export['accounting_observation_count']) > 0
            assert json.loads(export['accounting_observations'])
            page.goto(BASE + '/#ranking', wait_until='networkidle')
            run = page.request.get(BASE + '/api/summary?scenario=' + scenario).json()
            if run['calculated']:
                expect(page.locator('tbody')).to_contain_text('PETROBRAS')
            else:
                expect(page.locator('main')).to_contain_text('Nenhum indicador completo')
            checks.append({'scenario': scenario, 'run_id': run['id'], 'yield_count': run['calculated'], 'zero_row': account})
        page.locator('#scenario').select_option('current')
        page.goto(BASE + '/#company/02421421000111', wait_until='networkidle')
        row = page.locator('tr').filter(has_text='6.02.04').filter(has_text='Outros')
        expect(row).to_contain_text('Classificação pendente')
        expect(row).to_contain_text('Impede o FCF')
        page.screenshot(path=str(OUT / 'ambiguous_nonzero.png'), full_page=True)
        page.goto(BASE + '/#method', wait_until='networkidle')
        expect(page.locator('main')).to_contain_text('zero declarado')
        # Execuções antigas não têm blocks_fcf: seu zero líquido continua
        # excluído do contador de observações e aparece como bloqueio.
        assert page.evaluate("""() => accountBlocks({code:'6.02.01',declared_zero:true,decision:'ambiguous'},
            {issues:['capex_zero_liquido_sem_abertura:6.02.01']})""")
        missing_html = page.evaluate("""() => accountDecision({code:'6.02.01',decision:'include',raw_value:null,value_brl:null},
            {issues:['capex_valor_ausente:6.02.01']})""")
        assert 'Dado necessário ausente' in missing_html and 'Impede o FCF' in missing_html
        page.set_viewport_size({'width': 390, 'height': 844})
        page.goto(BASE + '/#company/10345009000198', wait_until='networkidle')
        expect(page.locator('main')).to_contain_text('Zero declarado — sem impacto no cálculo')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.locator('.table-scroll').first.evaluate('(e) => e.scrollLeft=e.scrollWidth')
        page.screenshot(path=str(OUT / 'zero_mobile.png'), full_page=True)
        assert not errors, errors
        browser.close()
except Exception as exc:
    result = {'passed': False, 'error': str(exc), 'traceback': traceback.format_exc(), 'checks': checks, 'javascript_errors': errors}
    (OUT / ('browser_red.json' if '--red' in sys.argv else 'browser.json')).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'passed': False, 'error': str(exc), 'traceback': traceback.format_exc()}, ensure_ascii=True))
    sys.exit(1)
result = {'passed': True, 'checks': checks, 'javascript_errors': errors, 'screenshots': 6,
          'legacy_zero_blocker_checked': True, 'missing_required_value_message_checked': True}
(OUT / 'browser.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({'passed': True, 'scenarios': len(checks), 'javascript_errors': len(errors)}))
