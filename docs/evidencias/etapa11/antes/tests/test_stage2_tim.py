"""Regressão REAL: TIM, identidade documental 154688; não é fixture sintética."""
import unittest
import zipfile

from fcf.accounting import analyze_cashflow, choose_statement
from fcf.collection import read_csv_member
from fcf.selection import select_documents, match_document
from fcf.storage import ROOT,read_json
from fcf.statements import select_statement


class TIMRegression(unittest.TestCase):
    def test_real_tim_does_not_publish_empty_consolidated_zero(self):
        with zipfile.ZipFile(ROOT/'data/raw/dfp_cia_aberta_2025.zip') as z:
            index=read_csv_member(z,'dfp_cia_aberta_2025.csv')
            doc=select_documents(index[index.CNPJ_CIA.eq('02.421.421/0001-11')],'2026-11-13')[0]
            tables={f'DFC_MI_{s}':match_document(read_csv_member(z,f'dfp_cia_aberta_DFC_MI_{s}_2025.csv'),doc) for s in ['con','ind']}
            bpa=match_document(read_csv_member(z,'dfp_cia_aberta_BPA_con_2025.csv'),doc)
        self.assertEqual(doc['ID_DOC'],'154688')
        review=next(r for r in read_json(ROOT/'config/statement_reviews.json') if r['document_id']==doc['ID_DOC'])
        assessment=select_statement(tables,bpa,doc,review)
        self.assertEqual(assessment['chosen'],'DFC_MI_ind')
        flow=analyze_cashflow(tables[assessment['chosen']])
        self.assertEqual(flow['fco'],13_440_069_000)
        self.assertEqual(flow['capex'],4_541_495_000)
        self.assertIsNone(flow['fcf']) # Resíduo Outros e fundo ainda exigem as revisões de contas.

    def test_unproved_empty_consolidated_remains_pending(self):
        import pandas as pd
        from test_core import cashframe,doc
        zero=cashframe();zero['VL_CONTA']='0'
        result=select_statement({'DFC_MI_con':zero,'DFC_MI_ind':cashframe()},pd.DataFrame(),doc())
        self.assertIsNone(result['chosen'])
        self.assertIn('consolidado_sem_conteudo_aplicabilidade_nao_comprovada',result['issues'])

    def test_legitimate_zero_in_populated_statement_preserved(self):
        import pandas as pd
        from test_core import cashframe,doc,flow_row
        frame=cashframe(flow_row('6.03.01','Financiamento','100'),capex='0');frame.loc[0,'VL_CONTA']='0'
        result=select_statement({'DFC_MI_con':frame},pd.DataFrame(),doc())
        self.assertEqual(result['chosen'],'DFC_MI_con')
        self.assertEqual(analyze_cashflow(frame)['fcf'],0)

    def test_real_cobrasma_zero_fco_is_not_an_empty_scaffold(self):
        """Zero real de6.01 no CSV oficial; outros valores da DFC estão preenchidos."""
        import pandas as pd
        with zipfile.ZipFile(ROOT/'data/raw/dfp_cia_aberta_2025.zip') as z:
            index=read_csv_member(z,'dfp_cia_aberta_2025.csv')
            document=select_documents(index[index.CNPJ_CIA.eq('61.080.313/0001-91')],'2026-11-13')[0]
            frame=match_document(read_csv_member(z,'dfp_cia_aberta_DFC_MI_con_2025.csv'),document)
            bpa=match_document(read_csv_member(z,'dfp_cia_aberta_BPA_con_2025.csv'),document)
        selection=select_statement({'DFC_MI_con':frame},bpa,document)
        self.assertEqual(selection['chosen'],'DFC_MI_con')
        self.assertEqual(selection['states']['DFC_MI_con'],'populated')
        self.assertEqual(analyze_cashflow(frame)['fco'],0)
