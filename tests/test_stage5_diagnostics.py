"""A matriz expõe o intervalo necessário, inclusive quando não comprovado."""
import unittest
from fcf.diagnostics import requirements_audit, matrix_csv
from fcf.market_batch import build_evidence
from fcf.market import validate_market
from test_stage4_market import fixture


class TemporalMatrixTests(unittest.TestCase):
    def test_source_with_no_missing_information_does_not_abort_real_processing(self):
        doc, capital, bundle = fixture()
        evidence = build_evidence(bundle, doc, [capital])
        company = {'cnpj':doc['CNPJ_CIA'],'cvm':doc['CD_CVM'],'name':'Sintética',
                   'document':doc,'statement':'DFC_MI_con','flow':{'fco':100,'capex':30,'fcf':70},
                   'market':validate_market([capital],evidence,doc),'issues':[],'yield_percent':1}
        bundle['capital_event_research']=[{'cnpj':doc['CNPJ_CIA'],'document_id':doc['ID_DOC'],
            'reference':doc['DT_REFER'],'version':doc['VERSAO'],'scenario':'current',
            'status':'sufficient','missing_information':None}]
        row=requirements_audit([company],bundle)['rows'][0]
        self.assertEqual(len(row['source_research']),1)
        self.assertEqual(row['missing_evidence'],[])

    def test_pending_event_interval_and_fiscal_period_are_auditable(self):
        doc, capital, bundle = fixture('2025-12-31', '2025-12-30')
        evidence = build_evidence(bundle, doc, [capital])
        market = validate_market([capital], evidence, doc)
        company = {'cnpj': doc['CNPJ_CIA'], 'cvm': doc['CD_CVM'], 'name': 'Sintética',
                   'document': doc, 'statement': 'DFC_MI_con',
                   'flow': {'fco': 100, 'capex': 30, 'fcf': 70, 'accounts': [],
                            'period': {'start': '2025-01-01', 'end': '2025-12-31'}},
                   'market': market, 'yield_percent': None,
                   'issues': market['issues'], 'trading_status': 'equity_identified'}
        row = requirements_audit([company], bundle)['rows'][0]
        self.assertEqual(row['events']['required_interval'], ['2025-12-30', '2025-12-31'])
        self.assertEqual(row['events']['class_intervals'][0]['direction'], 'backward')
        self.assertFalse(row['events']['verified'])
        self.assertEqual(row['annual_period']['start'], '2025-01-01')
        self.assertTrue(row['missing_evidence'])
        self.assertIn('annual_period', matrix_csv({'rows': [row]}).splitlines()[0])
