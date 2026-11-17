import unittest
from fcf.eligibility import assess_eligibility, trading_assessment
from fcf.blockers import blocker_tree
from fcf.market import validate_market
from test_core import doc, market_fixture


class EligibilityTests(unittest.TestCase):
    def setUp(self):
        self.doc = doc()
        self.capital, self.market = market_fixture()
        self.market['checks'] = {'identity': True}
        self.bundle = {'assets': [{'cnpj': self.doc['CNPJ_CIA'], 'cvm': self.doc['CD_CVM'], 'class_id': 'ON', 'kind':'ON',
            'ticker': 'TEST3', 'source': 'https://official.test/fca', 'valid_from': '2025-01-01', 'valid_to': '2026-12-31'}]}

    def test_current_registry_cancellation_does_not_exclude_prior_trading(self):
        reg = [{'SIT': 'CANCELADA', 'DT_INI_SIT': '2026-05-01', 'DT_CANCEL': '2026-05-01'}]
        result = assess_eligibility(self.bundle, self.doc, reg, self.market, 'current', '2025-12-31')
        self.assertFalse(result['eligible'])
        self.assertEqual(result['state'], 'review')
        self.assertEqual(result['registry']['state'], 'historical_state_unknown')
        result = assess_eligibility(self.bundle, self.doc, reg, {}, 'latest', '2026-11-14')
        self.assertEqual(result['state'], 'ineligible')

    def test_active_registry_alone_does_not_prove_equity(self):
        reg = [{'SIT': 'ATIVO', 'DT_INI_SIT': '2000-01-01'}]
        result = assess_eligibility({}, self.doc, reg, {}, 'latest', '2026-11-14')
        self.assertEqual(result['state'], 'review')
        self.assertEqual(result['trading']['status'], 'coverage_missing')

    def test_stale_quote_does_not_certify_unknown_historical_registry_state(self):
        for share in self.market['classes']:
            share['price_date']='2024-12-30'
        result=assess_eligibility(self.bundle,self.doc,[],self.market,'current','2025-12-31')
        self.assertEqual(result['state'],'review')

    def test_boolean_quote_cannot_prove_historical_trading(self):
        for share in self.market['classes']:share['price']=True
        result=assess_eligibility(self.bundle,self.doc,[],self.market,'current','2025-12-31')
        self.assertEqual(result['state'],'review')

    def test_other_issuer_evidence_cannot_prove_historical_eligibility(self):
        capital,evidence=market_fixture()
        evidence['cnpj']='99999999000199';evidence['document_id']='999'
        market=validate_market([capital],evidence,self.doc)
        result=assess_eligibility({},self.doc,[],market,'current','2025-12-31')
        self.assertEqual(result['state'],'review')

    def test_rejected_ticker_is_declared_equity_not_absence_of_market(self):
        b = {'issuer_coverage': {'2025': [{'cnpj': self.doc['CNPJ_CIA'], 'cvm': self.doc['CD_CVM'],
             'status': 'equity_declared', 'equity_intervals': [{'start': '2020-01-01', 'end': '', 'ticker': 'bad'}],
             'source': 'https://official.test/fca'}]}}
        self.assertEqual(trading_assessment(b, self.doc, '2025-12-31')['status'], 'equity_declared_unresolved')

    def test_explicit_ended_interval_is_distinct_from_missing_coverage(self):
        row = {'cnpj': self.doc['CNPJ_CIA'], 'cvm': self.doc['CD_CVM'], 'status': 'equity_declared',
               'equity_intervals': [{'start': '2020-01-01', 'end': '2025-02-01', 'ticker': 'TEST3'}]}
        self.assertEqual(trading_assessment({'issuer_coverage': {'2025': [row]}}, self.doc, '2025-12-31')['status'], 'trading_ended')

    def test_primary_cause_counts_once_and_preserves_all_diagnostics(self):
        issues = ['quantidade:ON:quantidade_ausente_ou_invalida', 'valor_mercado_incompleto_quantidades',
                  'eventos_societarios_nao_verificados', 'valor_mercado_incompleto_precos', 'classe:ON:preco_ausente']
        tree = blocker_tree(issues)
        self.assertEqual(tree['primary']['requirement'], 'quantities')
        self.assertEqual(len(tree['causes']), 3)
        self.assertEqual(len(tree['consequences']), 2)
        self.assertEqual(set(tree['all_issues']), set(issues))
