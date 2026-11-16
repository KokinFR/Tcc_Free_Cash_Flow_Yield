import unittest
import json
from fcf.market import validate_market
from test_core import market_fixture, doc


class MarketValueStateTests(unittest.TestCase):
    def test_missing_quantity_is_unavailable_and_not_zero_market_value(self):
        capital, evidence = market_fixture()
        for share in evidence['classes']:
            share['issued'] = None
        result = validate_market([capital], evidence, doc())
        self.assertIsNone(result['market_cap'])
        self.assertIsNone(result['partial_value'])
        self.assertNotIn('valor_mercado_nao_positivo_finito', result['issues'])
        self.assertEqual(result['valuation_state'], 'unavailable')
        self.assertEqual(result['component_coverage']['valued_classes'], 0)

    def test_partial_components_are_not_a_complete_capitalization(self):
        capital, evidence = market_fixture()
        evidence['classes'][1]['issued'] = None
        result = validate_market([capital], evidence, doc())
        self.assertEqual(result['valuation_state'], 'partial')
        self.assertGreater(result['partial_value'], 0)
        self.assertIsNone(result['market_cap'])
        self.assertEqual(result['component_coverage']['valued_classes'], 1)

    def test_complete_zero_is_invalid_for_yield(self):
        capital, evidence = market_fixture()
        for key in capital:
            if key.startswith('QT_ACAO_'):
                capital[key] = '0'
        for share in evidence['classes']:
            share.update(issued=0, treasury=0)
        result = validate_market([capital], evidence, doc())
        self.assertIn('valor_mercado_nao_positivo_finito', result['issues'])
        self.assertEqual(result['valuation_state'], 'invalid')
        self.assertIsNone(result['market_cap'])

    def test_complete_valid_value_is_separate_from_partial(self):
        capital, evidence = market_fixture()
        result = validate_market([capital], evidence, doc())
        self.assertEqual(result['valuation_state'], 'complete')
        self.assertEqual(result['reconstruction_state'], 'complete')
        self.assertIsNotNone(result['market_cap'])

    def test_provided_invalid_quantity_is_distinct_from_missing_quantity(self):
        capital,evidence=market_fixture()
        evidence['classes'][0]['issued']='-1'
        result=validate_market([capital],evidence,doc())
        self.assertEqual(result['valuation_state'],'invalid')
        self.assertIsNone(result['market_cap'])

    def test_overflow_keeps_exact_audit_without_nonfinite_json_values(self):
        capital,evidence=market_fixture()
        evidence['classes'][0]['price']=1e308
        result=validate_market([capital],evidence,doc())
        self.assertEqual(result['valuation_state'],'invalid')
        self.assertIsNone(result['classes'][0]['value'])
        self.assertTrue(result['classes'][0]['value_exact'])
        json.dumps(result,allow_nan=False)

    def test_other_document_cannot_mark_identity_or_quantities_as_proven(self):
        capital,evidence=market_fixture()
        evidence['cnpj']='99999999000199';evidence['document_id']='999'
        result=validate_market([capital],evidence,doc())
        self.assertFalse(result['checks']['identity'])
        self.assertFalse(result['checks']['quantities'])
        self.assertIsNone(result['market_cap'])
