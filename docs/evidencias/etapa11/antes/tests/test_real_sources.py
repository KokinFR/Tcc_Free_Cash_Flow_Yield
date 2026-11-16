"""Conferências REAIS do ZIP CVM coletado. Puladas se o arquivo local não existir."""
import unittest
import zipfile

import pandas as pd

from fcf.accounting import analyze_cashflow
from fcf.collection import read_csv_member
from fcf.market import validate_market
from fcf.selection import match_document, select_documents
from fcf.storage import ROOT, read_json

ZIP=ROOT / 'data/raw/dfp_cia_aberta_2025.zip'


@unittest.skipUnless(ZIP.exists(),"Execute a coleta CVM para conferir as fontes reais")
class RealSourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with zipfile.ZipFile(ZIP) as z:
            cls.index=read_csv_member(z,'dfp_cia_aberta_2025.csv')
            cls.dfc=read_csv_member(z,'dfp_cia_aberta_DFC_MI_con_2025.csv')
            cls.cap=read_csv_member(z,'dfp_cia_aberta_composicao_capital_2025.csv')

    def test_petrobras_document_accounts_capital_and_yield(self):
        index=self.index[self.index.CNPJ_CIA.eq('33.000.167/0001-01')]
        doc=select_documents(index,'2026-11-13')[0]
        self.assertEqual((doc['ID_DOC'],doc['VERSAO'],doc['DT_RECEB']),('155122','1','2026-03-05'))
        review=next(r for r in read_json(ROOT/'config/accounting_reviews.json') if r['document_id']=='155122')
        flow=analyze_cashflow(match_document(self.dfc,doc),review)
        self.assertEqual(flow['fco'],200333000000)
        self.assertEqual(flow['capex'],108714000000)
        self.assertEqual(flow['fcf'],91619000000)
        evidence=next(r for r in read_json(ROOT/'config/market_evidence.json') if r['document_id']=='155122')
        market=validate_market(match_document(self.cap,doc).to_dict('records'),evidence,doc)
        self.assertFalse(market['issues'])
        self.assertAlmostEqual(market['market_cap'],410254648612.52,places=2)
        self.assertAlmostEqual(100*flow['fcf']/market['market_cap'],22.3322269,places=5)

    def test_energisa_restatement_old_version_content_unavailable(self):
        index=self.index[self.index.CNPJ_CIA.eq('00.864.214/0001-06')]
        early=select_documents(index,'2026-03-12')[0]
        final=select_documents(index,'2026-11-13')[0]
        self.assertEqual(early['VERSAO'],'1')
        self.assertEqual(final['VERSAO'],'3')
        self.assertTrue(match_document(self.dfc,early).empty)
        self.assertFalse(match_document(self.dfc,final).empty)

    def test_weg_capex_codes_differ_from_petrobras(self):
        index=self.index[self.index.CNPJ_CIA.eq('84.429.695/0001-11')]
        doc=select_documents(index,'2026-11-13')[0]
        frame=match_document(self.dfc,doc)
        current=frame[frame.ORDEM_EXERC.eq('ÚLTIMO')].set_index('CD_CONTA')
        self.assertEqual(float(current.loc['6.02.02','VL_CONTA']),-2563450)
        self.assertEqual(float(current.loc['6.02.03','VL_CONTA']),-127871)
        capital=match_document(self.cap,doc).iloc[0]
        self.assertEqual(int(capital.QT_ACAO_ORDIN_CAP_INTEGR)-int(capital.QT_ACAO_ORDIN_TESOURO),4195695973)

    @unittest.skipUnless((ROOT/'data/raw/dfp_cia_aberta_2024.zip').exists(),'Coleta 2024 necessária')
    def test_biomm_latest_delivery_restates_prior_exercise(self):
        with zipfile.ZipFile(ROOT/'data/raw/dfp_cia_aberta_2024.zip') as z:
            old=read_csv_member(z,'dfp_cia_aberta_2024.csv')
        combined=pd.concat([old,self.index],ignore_index=True)
        company=combined[combined.CNPJ_CIA.eq('04.752.991/0001-10')]
        selected=select_documents(company,'2026-11-13')[0]
        self.assertEqual((selected['DT_REFER'],selected['ID_DOC'],selected['DT_RECEB']),('2024-12-31','156277','2026-04-17'))
        self.assertTrue(selected['older_reference_restatement'])
