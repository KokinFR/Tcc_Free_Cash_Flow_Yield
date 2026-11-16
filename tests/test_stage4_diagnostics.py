"""Interseções sintéticas independentes; não confundir mínimo com interseção."""
import copy,csv,io,unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from fcf.diagnostics import requirements_audit,matrix_csv
from fcf.api import app
import test_api_pipeline as pipeline_tests


class MatrixTests(unittest.TestCase):
    def test_different_sets_and_b3_denominator(self):
        pipeline_tests.PipelineAPITests.setUpClass()
        self.addCleanup(pipeline_tests.PipelineAPITests.tearDownClass)
        a=copy.deepcopy(pipeline_tests.PipelineAPITests.result_data['companies'][0]);a['trading_status']='equity_identified'
        b=copy.deepcopy(a);b['cnpj']='22345678000190';b['flow']['fcf']=None
        c=copy.deepcopy(a);c['cnpj']='32345678000190';c['market']['checks']['prices']=False;c['trading_status']='no_equity_identified'
        audit=requirements_audit([a,b,c])
        self.assertEqual(audit['summary']['cvm']['quartet_members'],[a['cnpj']])
        self.assertEqual(audit['summary']['cvm']['counts']['fcf'],2)
        self.assertEqual(audit['summary']['cvm']['counts']['prices'],2)
        self.assertEqual(audit['summary']['b3']['denominator'],2)
        rows=list(csv.DictReader(io.StringIO(matrix_csv(audit).lstrip('\ufeff')),delimiter=';'))
        self.assertEqual(len(rows),3);self.assertIn('classes_without_quote',rows[0])
        with patch('fcf.api.latest_run',return_value=pipeline_tests.PipelineAPITests.result_data):
            self.assertEqual(TestClient(app).get('/api/requirements?format=json').status_code,200)

    def test_empty_cohort_is_not_zero_percent_success(self):
        audit=requirements_audit([])
        self.assertEqual(audit['summary']['b3']['quartet_count'],0)
        self.assertIsNone(audit['summary']['b3']['yield_coverage_percent'])

    def test_invalid_or_duplicate_review_does_not_validate_provisional_capex(self):
        pipeline_tests.PipelineAPITests.setUpClass()
        self.addCleanup(pipeline_tests.PipelineAPITests.tearDownClass)
        for issue in ['revisao_contabil_invalida:6.02.01','revisao_contabil_duplicada']:
            c=copy.deepcopy(pipeline_tests.PipelineAPITests.result_data['companies'][0])
            c['flow'].update(fcf=None,status='pending')
            c['issues'].append(issue)
            row=requirements_audit([c])['rows'][0]
            self.assertTrue(row['fco_valid'])
            self.assertFalse(row['capex_valid'])
