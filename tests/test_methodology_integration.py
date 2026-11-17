"""Regressões da integração: o ranking exige provas positivas de completude."""
from copy import deepcopy
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from fcf.api import app
from fcf.calculations import ranking
from fcf.eligibility import assess_eligibility, activity_scope
from fcf.accounting import analyze_cashflow, classify
from fcf.calculations import yield_percent
from fcf.methodology import notebook_comparison
from fcf.reviews import review_source_integrity
from test_core import cashframe, flow_row, doc, market_fixture


def complete_company(value=0):
    return {
        'cnpj': '12345678000190', 'cvm': '000001', 'name': 'Sintética',
        'sector': 'Metalurgia e Siderurgia', 'registry_status': 'ATIVO',
        'status': 'calculado', 'yield_percent': value, 'rank': 1,
        'issues': [], 'warnings': [], 'tickers': ['TEST3'],
        'document': doc(), 'flow': {'status': 'validated', 'fco': 100 + value,
            'capex': 100, 'fcf': value, 'accounts': [], 'issues': []},
        'market': {'market_cap': 100, 'valuation_state': 'complete', 'issues': [],
            'checks': dict.fromkeys(('identity', 'quantities', 'scale', 'prices', 'events', 'capital_date'), True)},
        'eligibility': {'state': 'eligible', 'eligible': True, 'registry': {'state': 'active'}},
    }


@pytest.mark.parametrize('value', [-20, 0, 45, 1000000])
def test_rank_preserves_finite_negative_zero_and_extreme(value):
    c = complete_company(value)
    assert ranking([c]) == [c]


@pytest.mark.parametrize('change', ['legacy', 'flow', 'market', 'eligibility', 'formula', 'sector', 'check'])
def test_rank_rejects_missing_or_conflicting_proof(change):
    c = complete_company(45)
    if change == 'legacy':
        c = {'cnpj': c['cnpj'], 'yield_percent': 45, 'issues': []}
    elif change == 'flow':
        c['flow']['status'] = 'pending'
    elif change == 'market':
        c['market']['market_cap'] = 0
    elif change == 'eligibility':
        c.pop('eligibility')
    elif change == 'formula':
        c['yield_percent'] = 44
    elif change == 'sector':
        c['sector'] = 'Bancos'
    else:
        c['market']['checks']['events'] = False
    assert ranking([c]) == []


def test_public_filter_revalidates_preserved_records_without_mutating_them():
    good = complete_company(-20)
    bad = complete_company(45)
    bad['cnpj'] = '99999999000199'
    bad['flow']['status'] = 'pending'
    run = {'companies': [good, bad]}
    before = deepcopy(run)
    with patch('fcf.api.latest_run', return_value=run):
        response = TestClient(app).get('/api/companies?status=calculado&eligibility=eligible')
        assert response.status_code == 200
        assert [c['cnpj'] for c in response.json()['items']] == [good['cnpj']]
        assert TestClient(app).get('/api/companies').json()['total'] == 2
    assert run == before


def test_financial_activity_is_an_exclusion_even_with_active_registry():
    _, market = market_fixture()
    market['checks'] = {'identity': True}
    result = assess_eligibility({}, doc(), [{'SIT': 'ATIVO', 'DT_INI_SIT': '2000-01-01',
        'SETOR_ATIV': 'Seguradoras e Corretoras'}], market, 'current', '2025-12-31')
    assert result['state'] == 'ineligible'
    assert result['reason'] == 'financial_activity_out_of_scope'


def test_principal_and_comparative_measures_are_algebraically_distinct():
    flow = analyze_cashflow(cashframe(flow_row('6.03.01', 'Pagamento de arrendamentos', '-15')))
    comparison = notebook_comparison(flow)
    assert flow['fcf'] == 70000
    assert comparison['adjusted_proxy'] == 100000 - 999000 - 15000
    assert comparison['difference_from_primary'] == -984000
    assert comparison['ranking_eligible'] is False


def test_missing_lease_does_not_become_zero_and_overlap_does_not_double_count():
    flow = analyze_cashflow(cashframe())
    assert notebook_comparison(flow)['adjusted_proxy'] is None
    flow = analyze_cashflow(cashframe(
        flow_row('6.03.01', 'Pagamento de arrendamentos', '-15'),
        flow_row('6.03.01.01', 'Pagamento de arrendamentos', '-15')))
    comparison = notebook_comparison(flow)
    assert comparison['adjusted_proxy'] is None
    assert 'lease_parent_child_overlap' in comparison['issues']


def test_comparative_overflow_cannot_abort_a_valid_primary_calculation():
    flow = {'fcf': 1, 'accounts': [{'code': '6.01', 'value_brl': 100},
        {'code': '6.02', 'value_brl': -20}, {'code': '6.03.01', 'value_brl': 1e308},
        {'code': '6.03.02', 'value_brl': 1e308}]}
    result = notebook_comparison(flow)
    assert result['adjusted_proxy'] is None
    assert 'nonfinite_lease_sum' in result['issues']


@pytest.mark.parametrize('scale,multiplier', [('UNIDADE', 1), ('MIL', 1000), ('MILHÃO', 1000000)])
def test_comparison_normalizes_each_scale_without_yield_threshold(scale, multiplier):
    frame = cashframe(flow_row('6.03.01', 'Pagamento de arrendamentos', '-15'))
    frame['ESCALA_MOEDA'] = scale
    comparison = notebook_comparison(analyze_cashflow(frame))
    assert comparison['adjusted_proxy'] == -914 * multiplier
    assert yield_percent(1e308, 1e308) == 100


def test_recover_explicit_additions_but_never_net_reductions_or_non_cash():
    frame = cashframe()
    frame.loc[2, 'DS_CONTA'] = 'Acréscimo de imobilizado e intangível'
    assert analyze_cashflow(frame)['fcf'] == 70000
    assert classify('Acréscimo e alienação de imobilizado')[0] == 'ambiguous'
    assert classify('Acréscimo de imobilizado sem caixa')[0] == 'exclude'
    assert classify('Aquisição de subsidiárias')[0] == 'exclude'
    assert classify('Aquisição de subsidiárias e imobilizado')[0] == 'ambiguous'


def test_suspension_and_reactivation_are_effective_only_from_documented_dates():
    _, market = market_fixture()
    market['checks'] = {'identity': True}
    active = {'SIT': 'ATIVO', 'DT_INI_SIT': '2025-01-01', 'SETOR_ATIV': 'Metalurgia'}
    suspended = dict(active, SIT='SUSPENSO', DT_INI_SIT='2026-03-01')
    # A identidade/cotação é histórica; não autoriza reconstituição cadastral.
    assert assess_eligibility({}, doc(), [active], market, 'current', '2025-12-31')['eligible']
    before = assess_eligibility({}, doc(), [suspended], market, 'current', '2025-12-31')
    assert before['state'] == 'review'
    assert before['registry']['state'] == 'historical_state_unknown'
    assert assess_eligibility({}, doc(), [suspended], market, 'current', '2026-03-01')['state'] == 'ineligible'
    bundle = {'assets': [{'cnpj': doc()['CNPJ_CIA'], 'cvm': doc()['CD_CVM'], 'kind': 'ON',
        'class_id': 'ON', 'ticker': 'TEST3', 'source': 'https://official.test/fca',
        'valid_from': '2026-07-01', 'valid_to': '2026-12-31'}]}
    active = [{'SIT': 'ATIVO', 'DT_INI_SIT': '2026-07-01', 'SETOR_ATIV': 'Metalurgia e Siderurgia'}]
    assert assess_eligibility(bundle, doc(), active, {}, 'latest', '2026-07-01')['eligible']
    assert assess_eligibility(bundle, doc(), active, {}, 'current', '2025-12-31')['state'] == 'review'


@pytest.mark.parametrize('sector', ['Bancos', 'Seguradoras e Corretoras', 'Factoring',
    'Emp. Adm. Part. - Intermediação Financeira', 'Securitização de Recebíveis', 'Crédito Imobiliário'])
def test_financial_scope_uses_activity_not_ticker(sector):
    assert activity_scope(sector)['state'] == 'out_of_scope'


def test_operating_holdings_and_unknown_holdings_are_distinct():
    assert activity_scope('Emp. Adm. Part. - Máqs., Equip., Veíc. e Peças')['state'] == 'in_scope'
    assert activity_scope('Emp. Adm. Part. - Sem Setor Principal')['state'] == 'review'


def test_documentary_hash_requires_present_matching_bytes():
    from hashlib import sha256
    from pathlib import Path
    from tempfile import TemporaryDirectory
    with TemporaryDirectory(dir=Path(__file__).resolve().parents[1]) as directory:
        root = Path(directory)
        account = {'code': '6.02.01', 'review': {'source_file': 'annual.pdf',
            'source_sha256': sha256(b'original').hexdigest()}}
        assert review_source_integrity([account], root)[0]['state'] == 'missing'
        (root/'annual.pdf').write_bytes(b'original')
        assert review_source_integrity([account], root)[0]['state'] == 'verified'
        (root/'annual.pdf').write_bytes(b'modified')
        assert review_source_integrity([account], root)[0]['state'] == 'hash_mismatch'


def test_public_summary_sectors_and_pagination_contain_only_rankable_records():
    good = complete_company(-20)
    excluded = complete_company(45)
    excluded['sector'] = 'Bancos'
    run = {'id': 'synthetic', 'companies': [excluded, good]}
    with patch('fcf.api.latest_run', return_value=run):
        client = TestClient(app)
        summary = client.get('/api/summary?scope=ranking').json()
        assert summary['calculated'] == summary['fcf_available'] == summary['market_complete'] == 1
        assert summary['negative'] == 1
        assert 'pending' not in summary and 'universe' not in summary
        assert client.get('/api/sectors?status=calculado&eligibility=eligible').json() == [good['sector']]
        assert client.get('/api/companies?status=calculado&eligibility=eligible&offset=1').json()['items'] == []
