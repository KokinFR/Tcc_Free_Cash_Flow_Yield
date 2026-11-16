"""Descrições financeiras/societárias explícitas não são CAPEX operacional."""
import json
import unittest
from copy import deepcopy
from pathlib import Path

import pandas as pd
from fcf.accounting import classify, analyze_cashflow
from fcf.reviews import review_matches, validate_account_review
from test_core import cashframe, flow_row


class ExplicitFinancialDescriptionsTests(unittest.TestCase):
    def test_loans_fund_units_and_own_shares_are_outside_operating_capex(self):
        for description in ['Mútuos (concessões)', 'Mútuo com franquia',
                            'Aquisição de cotas de investimento (FIDC)',
                            'Fundo de investimento e CDB', 'Ações em tesouraria',
                            'Aporte de capital social - Broto S.A.']:
            with self.subTest(description=description):
                self.assertEqual(classify(description)[0], 'exclude')

    def test_business_control_and_acquired_companies_are_separate_from_asset_capex(self):
        for description in ['Pagamento na aquisição de controle de empresa',
                            'Pagamentos de empresas adquiridas, menos caixa e equivalentes de caixa',
                            'Pagamento em aquisição de negócios, líquido do caixa adquirido',
                            'Aquisições de empresas, líquidos dos caixas adquiridos']:
            with self.subTest(description=description):
                self.assertEqual(classify(description)[0], 'exclude')

    def test_mixed_operating_and_financial_components_still_require_opening(self):
        for description in ['Aquisição de imobilizado e mútuos',
                            'Imobilizado e cotas de FIDC',
                            'Aquisição de imobilizado e empresas adquiridas']:
            with self.subTest(description=description):
                self.assertEqual(classify(description)[0], 'ambiguous')

    def test_equipment_and_concession_rights_mixed_with_loans_are_not_excluded(self):
        for description in ['Aquisição de equipamentos e mútuos',
                            'Aquisição de direitos de concessão e mútuos',
                            'Aquisição de concessões e cotas de FIDC']:
            with self.subTest(description=description):
                self.assertEqual(classify(description)[0], 'ambiguous')
        # Conceder um empréstimo não identifica um ativo de concessão.
        self.assertEqual(classify('Mútuos (concessões)')[0], 'exclude')
        self.assertEqual(classify('Concessão de mútuos')[0], 'exclude')

    def test_generic_counterparty_or_investment_is_not_automatically_excluded(self):
        for description in ['Partes relacionadas', 'Outros', 'Aquisição de investimentos',
                            'Adições ao ativo (plantio e tratos)', 'Aquisição de ativos Nova Egito']:
            with self.subTest(description=description):
                self.assertEqual(classify(description)[0], 'ambiguous')

    def test_real_estate_and_unidentified_assets_are_not_erased_by_financial_component(self):
        for description in ['Aquisição de terrenos e mútuos',
                            'Compra de máquinas e cotas de FIDC',
                            'Aquisição de propriedades para investimento e mútuos',
                            'Aquisição de outros ativos e CDB']:
            with self.subTest(description=description):
                self.assertEqual(classify(description)[0], 'ambiguous')
        self.assertEqual(classify('Compra de ativos financeiros e cotas de FIDC')[0], 'exclude')

    def test_loan_exclusion_does_not_change_capex_sum_or_coerce_missing(self):
        result=analyze_cashflow(cashframe(flow_row('6.02.02','Mútuos (concessões)','-7.565')))
        self.assertEqual((result['fco'],result['capex'],result['fcf']), (100000,30000,70000))
        self.assertFalse(result['issues'])
        result=analyze_cashflow(cashframe(flow_row('6.02.02','Mútuos (concessões)',None)))
        account=next(a for a in result['accounts'] if a['code']=='6.02.02')
        self.assertIsNone(account['value_brl'])
        self.assertFalse(account['declared_zero'])
        json.dumps(result,allow_nan=False)


class DocumentedShoppingCenterCashflowTests(unittest.TestCase):
    def test_selected_annual_cash_payment_is_bound_to_document_and_values(self):
        evidence = Path(__file__).resolve().parents[1] / 'docs/evidencias/etapa8/accounting'
        frame = pd.read_csv(evidence / 'allos_annual_dfc.csv', sep=';', dtype=str)
        review = json.loads((evidence / 'documented_account_reviews.json').read_text(encoding='utf-8'))[0]
        # A fixture de fonte permanece original; a validade temporal da revisão
        # não deve fazer este teste de associação envelhecer.
        review = deepcopy(review)
        review['accounts']['6.02.02']['valid_until'] = '9999-12-31'
        doc = {'CNPJ_CIA': '05878397000132', 'DT_REFER': '2025-12-31',
               'ID_DOC': '155236', 'VERSAO': '1'}
        self.assertTrue(review_matches(review, doc, review['statement']))
        self.assertFalse(review_matches(review, {**doc, 'VERSAO': '2'}, review['statement']))
        row = frame[frame.CD_CONTA.eq('6.02.02') & frame.ORDEM_EXERC.eq('ÚLTIMO')].iloc[0].to_dict()
        self.assertTrue(validate_account_review(review['accounts']['6.02.02'], row))
        self.assertFalse(validate_account_review(review['accounts']['6.02.02'], {**row, 'VL_CONTA': '-386082'}))
        self.assertIsNone(analyze_cashflow(frame)['fcf'])
        result = analyze_cashflow(frame, review)
        self.assertEqual((result['fco'], result['capex'], result['fcf']),
                         (1726228000, 514218000, 1212010000))
        self.assertFalse(result['issues'])
