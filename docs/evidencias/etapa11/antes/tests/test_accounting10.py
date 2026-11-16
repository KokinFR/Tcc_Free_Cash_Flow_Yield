"""O nome de uma entidade não comprova a natureza de seu caixa agregado."""
from pathlib import Path
import unittest
import pandas as pd
from fcf.accounting import classify,analyze_cashflow
from test_core import cashframe,flow_row
ROOT=Path(__file__).resolve().parents[1]

class EntityCashAggregateTests(unittest.TestCase):
    def test_entity_cash_aggregate_requires_opening_independently_of_legal_name(self):
        for description in ('Caixa proveniente/ (utilizado) da RJ Participações e Dimensa',
                            'Caixa utilizado da ABC Participações',
                            'Caixa utilizado pela Investimentos Imobilizados S.A.',
                            'Caixa proveniente do recebimento da RJ Participações e Dimensa',
                            'Caixa gerado pelas controladas e coligadas'):
            with self.subTest(description=description):
                self.assertEqual(classify(description)[0],'ambiguous')

    def test_real_selected_annual_aggregate_is_an_explicit_blocker(self):
        frame=pd.read_csv(ROOT/'docs/evidencias/etapa10/classifier/totvs_selected_annual_dfc.csv',sep=';',dtype=str)
        result=analyze_cashflow(frame)
        account=next(a for a in result['accounts'] if a['code']=='6.02.17')
        self.assertEqual(account['raw_value'],'-578823.0000000000')
        self.assertEqual(account['decision'],'ambiguous')
        self.assertIn('capex_ambiguo:6.02.17',result['issues'])
        self.assertTrue(account['blocks_fcf'])

    def test_other_resolved_accounts_cannot_hide_unknown_entity_cash(self):
        result=analyze_cashflow(cashframe(flow_row('6.02.02','Caixa utilizado da ABC Participações','-5')))
        self.assertIsNone(result['fcf'])
        self.assertIn('capex_ambiguo:6.02.02',result['issues'])

    def test_explicit_financial_and_operating_natures_remain_distinct(self):
        for description in ('Caixa utilizado na aquisição de empresas',
                            'Caixa proveniente da venda de participações societárias',
                            'Caixa recebido de dividendos de controladas',
                            'Caixa utilizado em aplicações financeiras'):
            self.assertEqual(classify(description)[0],'exclude')
        self.assertEqual(classify('Caixa utilizado na aquisição de imobilizado')[0],'include')

if __name__=='__main__':unittest.main()
