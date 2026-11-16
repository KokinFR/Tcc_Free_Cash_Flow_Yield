"""Regressões da auditoria contábil: zeros, ausência e compensações hierárquicas."""
import unittest
import zipfile
import json
import pandas as pd

from fcf.accounting import analyze_cashflow,classify
from fcf.collection import read_csv_member
from fcf.selection import match_document
from fcf.reviews import review_matches
from fcf.storage import ROOT,latest_run
from test_core import cashframe,flow_row


class ZeroAndMissingTests(unittest.TestCase):
    def test_user_example_with_zero_individual_lines(self):
        frame=cashframe(flow_row('6.02.02','Outros investimentos','0'),
                        flow_row('6.02.03','Transação de capital','0'),capex='-1038')
        frame.loc[frame.CD_CONTA.eq('6.01'),'VL_CONTA']='5997'
        result=analyze_cashflow(frame)
        self.assertEqual(result['fco'],5997000)
        self.assertEqual(result['capex'],1038000)
        self.assertEqual(result['fcf'],4959000)
        self.assertFalse(result['issues'])

    def test_ambiguous_zero_has_explicit_no_impact_audit(self):
        result=analyze_cashflow(cashframe(flow_row('6.02.02','Outros investimentos','0')))
        self.assertEqual(result['fcf'],70000)
        account=next(a for a in result['accounts'] if a['code']=='6.02.02')
        self.assertEqual(account['raw_value'],'0')
        self.assertEqual(account['decision'],'ambiguous')
        self.assertEqual(account['value_state'],'declared_zero')
        self.assertEqual(account['capex_contribution'],0)
        self.assertEqual(account['zero_treatment'],'no_impact')
        self.assertTrue(account['observation'])

    def test_missing_excluded_flow_does_not_block_capex(self):
        result=analyze_cashflow(cashframe(flow_row('6.02.02','Aplicações financeiras',None)))
        self.assertEqual(result['fcf'],70000)
        account=next(a for a in result['accounts'] if a['code']=='6.02.02')
        self.assertIsNone(account['value_brl'])
        self.assertEqual(account['value_state'],'missing')
        self.assertEqual(account['decision'],'exclude')
        self.assertEqual(account['capex_contribution'],0)

    def test_missing_relevant_operating_flow_never_skipped_by_sum(self):
        for value in [None,'',float('nan'),pd.NA]:
            with self.subTest(value=value):
                result=analyze_cashflow(cashframe(flow_row('6.02.02','Aquisição de intangível',value)))
                self.assertIsNone(result['fcf'])
                self.assertIsNone(result['capex'])
                self.assertTrue(result['issues'])

    def test_pandas_missing_audit_is_json_safe_without_turning_into_zero(self):
        frame=cashframe(flow_row('6.02.02','Aplicações financeiras',None))
        frame['VL_CONTA']=pd.to_numeric(frame['VL_CONTA'])
        result=analyze_cashflow(frame)
        self.assertEqual(result['fcf'],70000)
        json.dumps(result,allow_nan=False)
        account=next(a for a in result['accounts'] if a['code']=='6.02.02')
        self.assertIsNone(account['raw_value'])
        self.assertIsNone(account['value_brl'])
        self.assertEqual(account['value_state'],'missing')
        self.assertTrue(account['raw_representation'])

    def test_nonfinite_and_overflowing_cash_values_block_without_breaking_json(self):
        for value in (float('inf'),float('-inf'),'1e309',10**1000):
            with self.subTest(value_type=type(value).__name__):
                result=analyze_cashflow(cashframe(flow_row('6.02.02','Aquisição de imobilizado',value)))
                self.assertIsNone(result['fcf'])
                self.assertIn('capex_valor_nao_finito:6.02.02',result['issues'])
                json.dumps(result,allow_nan=False)

    def test_sum_overflow_is_json_safe_even_when_another_issue_already_blocks_fcf(self):
        result=analyze_cashflow(cashframe(
            flow_row('6.02.02','Aquisição de intangível','-1e305'),
            flow_row('6.02.03','Outros investimentos','1'),capex='-1e305'))
        self.assertIsNone(result['fcf'])
        self.assertIsNone(result['capex'])
        self.assertIn('fluxo_nao_finito',result['issues'])
        json.dumps(result,allow_nan=False)

    def test_missing_generic_investment_subtotal_does_not_replace_details(self):
        frame=cashframe();frame.loc[frame.CD_CONTA.eq('6.02'),'VL_CONTA']=None
        self.assertEqual(analyze_cashflow(frame)['fcf'],70000)

    def test_zero_net_acquisition_disposal_does_not_prove_gross_zero(self):
        result=analyze_cashflow(cashframe(flow_row('6.02.02','Aquisição e venda de imobilizado, líquida','0')))
        self.assertIsNone(result['fcf'])
        self.assertIn('capex_zero_liquido_sem_abertura:6.02.02',result['issues'])

    def test_zero_net_advance_does_not_infer_unreported_gross_compensation(self):
        result=analyze_cashflow(cashframe(flow_row('6.02.02','Adiantamento para aquisição de imobilizado, líquido','0')))
        self.assertEqual(result['fcf'],70000)
        self.assertFalse(result['issues'])

    def test_disposal_of_investments_is_not_an_acquisition_by_word_investment(self):
        self.assertEqual(classify('Recebimento por Venda de Investimentos / Imobilizado')[0],'exclude')

    def test_zero_parent_cannot_hide_opposite_nonzero_children(self):
        result=analyze_cashflow(cashframe(
            flow_row('6.02.01.01','Aquisição de máquinas imobilizado','-10'),
            flow_row('6.02.01.02','Aquisição de intangível','10'),capex='0'))
        self.assertIsNone(result['fcf'])
        self.assertIn('capex_hierarquia_compensacao_de_sinais:6.02.01',result['issues'])

    def test_nested_parent_is_validated_before_becoming_covered(self):
        result=analyze_cashflow(cashframe(
            flow_row('6.02.01.01','Aquisição de imobilizado','-30'),
            flow_row('6.02.01.01.01','Aquisição de máquinas imobilizado','-40'),
            flow_row('6.02.01.01.02','Aquisição de intangível','10')))
        self.assertIsNone(result['fcf'])
        self.assertIn('capex_hierarquia_compensacao_de_sinais:6.02.01.01',result['issues'])

    def test_net_zero_resolved_by_explicit_operating_and_nonoperating_detail(self):
        frame=cashframe(flow_row('6.02.01.01','Aquisição de imobilizado','-10'),
                        flow_row('6.02.01.02','Resgate de aplicações financeiras','10'),capex='0')
        frame.loc[frame.CD_CONTA.eq('6.02.01'),'DS_CONTA']='Outros investimentos'
        result=analyze_cashflow(frame)
        self.assertEqual(result['capex'],10000)
        self.assertEqual(result['fcf'],90000)

    def test_zero_parent_and_zero_children_are_not_a_sign_compensation(self):
        result=analyze_cashflow(cashframe(flow_row('6.02.01.01','Aquisição de imobilizado','0'),capex='0'))
        self.assertEqual(result['fcf'],100000)
        self.assertFalse(result['issues'])


class Real2WEcobankTests(unittest.TestCase):
    def test_full_selected_dfc_supports_the_user_arithmetic(self):
        company=next(c for c in latest_run()['companies'] if c['cnpj']=='08773135000100')
        doc=company['document']
        self.assertEqual(doc['ID_DOC'],'162083')
        with zipfile.ZipFile(ROOT/'data/raw'/doc['archive']) as archive:
            table=read_csv_member(archive,'dfp_cia_aberta_'+company['statement']+'_2025.csv')
        frame=match_document(table,doc)
        self.assertGreater(len(frame),4)
        result=analyze_cashflow(frame)
        self.assertEqual((result['fco'],result['capex'],result['fcf']),(5997000,1038000,4959000))
        accounts={a['code']:a for a in result['accounts']}
        self.assertEqual(accounts['6.02.14']['value_brl'],2068000)
        self.assertEqual(accounts['6.02.14']['decision'],'exclude')
        self.assertTrue(accounts['6.02.01']['declared_zero'])
        self.assertTrue(accounts['6.02.02']['declared_zero'])


class DocumentedCapitalExpenditureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frames={}
        cls.companies={c['cnpj']:c for c in latest_run()['companies']}
        with zipfile.ZipFile(ROOT/'data/raw/dfp_cia_aberta_2026.zip') as archive:
            table=read_csv_member(archive,'dfp_cia_aberta_DFC_MI_con_2026.csv')
        for cnpj in ('02635522000195','07628528000159'):
            cls.frames[cnpj]=match_document(table,cls.companies[cnpj]['document'])
        cls.reviews=json.loads((ROOT/'config/accounting_reviews.json').read_text(encoding='utf-8'))

    def documented_result(self,cnpj):
        company=self.companies[cnpj]
        review=next((r for r in self.reviews if review_matches(r,company['document'],company['statement'])),None)
        return analyze_cashflow(self.frames[cnpj],review)

    def test_jalles_bearer_crop_cash_is_separate_from_other_ppe_acquisitions(self):
        result=self.documented_result('02635522000195')
        self.assertEqual((result['fco'],result['capex'],result['fcf']),(819334000,674468000,144866000))
        self.assertFalse(result['issues'])
        account=next(a for a in result['accounts'] if a['code']=='6.02.07')
        self.assertTrue(account['review_source'])

    def test_brasilagro_improvements_use_cvm_fco_and_are_subtracted_once(self):
        result=self.documented_result('07628528000159')
        self.assertEqual((result['fco'],result['capex'],result['fcf']),(176219000,119310000,56909000))
        self.assertEqual(result['fcf'],120821000-63912000)
        self.assertFalse(result['issues'])
        account=next(a for a in result['accounts'] if a['code']=='6.02.02')
        self.assertTrue(account['review_source'])


if __name__=='__main__':unittest.main()
