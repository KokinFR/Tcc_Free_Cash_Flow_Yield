"""Regressões sintéticas da escolha de DFC antes da análise por necessidade."""
import unittest
import pandas as pd
from fcf.statements import select_statement,content_state
from fcf.accounting import analyze_cashflow
from test_core import cashframe,flow_row,doc


class MissingStatementValueTests(unittest.TestCase):
    def selection(self,frame):
        return select_statement({'DFC_MI_con':frame},cashframe(),doc())

    def test_excluded_financial_missing_value_does_not_discard_useful_dfc(self):
        frame=cashframe(flow_row('6.02.02','Aplicações financeiras',''))
        result=self.selection(frame)
        self.assertEqual(result['chosen'],'DFC_MI_con')
        self.assertEqual(analyze_cashflow(frame)['fcf'],70000)
        self.assertEqual(result['invalid_value_counts']['DFC_MI_con'],1)
        self.assertIn('dfc_valores_invalidos_avaliados_por_conta',result['warnings'])

    def test_operating_missing_value_reaches_analyzer_and_blocks_fcf(self):
        frame=cashframe(capex='')
        result=self.selection(frame)
        self.assertEqual(result['chosen'],'DFC_MI_con')
        flow=analyze_cashflow(frame)
        self.assertIsNone(flow['fcf'])
        self.assertTrue(any(i.startswith('capex_valor_ausente') for i in flow['issues']))

    def test_generic_missing_value_remains_pending(self):
        frame=cashframe(flow_row('6.02.02','Outros',''))
        result=self.selection(frame)
        self.assertEqual(result['chosen'],'DFC_MI_con')
        self.assertIsNone(analyze_cashflow(frame)['fcf'])

    def test_whole_zero_still_requires_applicability_and_explicit_proof(self):
        frame=cashframe();frame['VL_CONTA']='0'
        self.assertEqual(content_state(frame),'zero_only')
        self.assertIsNone(select_statement({'DFC_MI_con':frame},pd.DataFrame(),doc())['chosen'])
        self.assertIsNone(self.selection(frame)['chosen'])

    def test_invalid_or_infinite_only_statement_is_not_useful(self):
        for value in ['',None,'NaN','Infinity','-Infinity']:
            frame=cashframe();frame['VL_CONTA']=value
            with self.subTest(value=value):
                self.assertEqual(content_state(frame),'invalid')
                self.assertIsNone(self.selection(frame)['chosen'])

    def test_explicit_zero_proof_still_delegates_missing_financial_value(self):
        frame=cashframe(flow_row('6.02.02','Aplicações financeiras',''));frame.loc[frame.CD_CONTA.ne('6.02.02'),'VL_CONTA']='0'
        review={'cnpj':doc()['CNPJ_CIA'],'reference':doc()['DT_REFER'],'version':'1','document_id':'100',
                'scope':'con','zero_validated':True,'valid_until':'2099-01-01',
                'source':'https://example.test/zero-proof','location':'Documento sintético completo','reason':'Caixa operacional e CAPEX realmente nulos'}
        result=select_statement({'DFC_MI_con':frame},pd.DataFrame(),doc(),review)
        self.assertEqual(result['chosen'],'DFC_MI_con')
        self.assertEqual(analyze_cashflow(frame)['fcf'],0)


if __name__=='__main__':unittest.main()
