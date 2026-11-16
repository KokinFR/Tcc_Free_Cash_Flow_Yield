"""Distingue a classificação econômica da contribuição e dos bloqueios reais."""
import unittest
from fcf.accounting import analyze_cashflow
from test_core import cashframe, flow_row


class AccountAuditTests(unittest.TestCase):
    def account(self, description, value):
        result = analyze_cashflow(cashframe(flow_row('6.02.02', description, value)))
        return result, next(a for a in result['accounts'] if a['code'] == '6.02.02')

    def test_zero_ambiguity_is_an_observation_without_reclassifying(self):
        result, a = self.account('Variação do imobilizado e intangível', '0')
        self.assertEqual(a['economic_decision'], 'ambiguous')
        self.assertEqual(a['decision'], 'ambiguous')
        self.assertEqual(a['classification_message'], 'Classificação pendente')
        self.assertEqual(a['calculation_message'], 'Zero declarado — sem impacto no cálculo')
        self.assertFalse(a['blocks_fcf'])
        self.assertEqual(a['blocking_issues'], [])
        self.assertEqual(a['capex_contribution'], 0)
        self.assertTrue(result['observations'])
        self.assertEqual(result['fcf'], 70000)

    def test_nonzero_ambiguity_and_missing_necessary_value_are_blockers(self):
        result, a = self.account('Variação do imobilizado e intangível', '7')
        self.assertEqual(a['calculation_status'], 'classification_pending')
        self.assertTrue(a['blocks_fcf'])
        self.assertIsNone(result['fcf'])
        result, a = self.account('Aquisição de imobilizado', None)
        self.assertEqual(a['calculation_message'], 'Dado necessário ausente')
        self.assertTrue(a['blocks_fcf'])
        self.assertIsNone(a['value_brl'])
        self.assertFalse(a['declared_zero'])
        self.assertIsNone(result['fcf'])

    def test_net_zero_and_inconsistent_zero_parent_keep_blocking_priority(self):
        result, a = self.account('Aquisição e alienação de imobilizado', '0')
        self.assertTrue(a['blocks_fcf'])
        self.assertNotEqual(a['calculation_status'], 'zero_no_impact')
        self.assertIsNone(a['capex_contribution'])
        result = analyze_cashflow(cashframe(
            flow_row('6.02.01.01', 'Aquisição de imobilizado', '-10'),
            flow_row('6.02.01.02', 'Aquisição de intangível', '10'), capex='0'))
        a = next(a for a in result['accounts'] if a['code'] == '6.02.01')
        self.assertTrue(a['blocks_fcf'])
        self.assertNotEqual(a['calculation_status'], 'zero_no_impact')
        self.assertIsNone(result['fcf'])

    def test_missing_excluded_value_is_not_a_missing_necessary_value(self):
        result, a = self.account('Aplicações financeiras', None)
        self.assertFalse(a['blocks_fcf'])
        self.assertEqual(a['calculation_status'], 'outside_measure')
        self.assertIsNone(a['raw_value'])
        self.assertIsNone(a['value_brl'])
        self.assertEqual(result['fcf'], 70000)

    def test_net_parent_with_explicit_gross_opening_can_be_reconciled(self):
        frame = cashframe(flow_row('6.02.01.01', 'Aquisição de imobilizado', '-10'),
                          flow_row('6.02.01.02', 'Venda de imobilizado', '10'), capex='0')
        frame.loc[frame.CD_CONTA.eq('6.02.01'), 'DS_CONTA'] = 'Aquisição e alienação de imobilizado'
        result = analyze_cashflow(frame)
        self.assertEqual(result['capex'], 10000)
        self.assertEqual(result['fcf'], 90000)
        self.assertFalse(result['issues'])
        parent = next(a for a in result['accounts'] if a['code'] == '6.02.01')
        self.assertEqual(parent['economic_decision'], 'ambiguous')
        self.assertEqual(parent['decision'], 'subtotal')
        self.assertFalse(parent['blocks_fcf'])

    def test_nested_gross_opening_uses_economic_classification_of_covered_leaf(self):
        frame = cashframe(flow_row('6.02.01.01', 'Aquisição de imobilizado', '-10'),
                          flow_row('6.02.01.01.01', 'Aquisição de máquinas imobilizado', '-10'),
                          flow_row('6.02.01.02', 'Venda de imobilizado', '10'), capex='0')
        frame.loc[frame.CD_CONTA.eq('6.02.01'), 'DS_CONTA'] = 'Aquisição e alienação de imobilizado'
        result = analyze_cashflow(frame)
        self.assertEqual((result['capex'], result['fcf']), (10000, 90000))
        self.assertFalse(result['issues'])
        leaf = next(a for a in result['accounts'] if a['code'] == '6.02.01.01.01')
        self.assertEqual((leaf['decision'], leaf['economic_decision']), ('covered', 'include'))
        self.assertEqual(leaf['capex_contribution'], 0)
