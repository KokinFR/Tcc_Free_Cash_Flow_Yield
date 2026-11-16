"""A auditoria conserva a coorte original mesmo quando uma pendência é resolvida."""
import copy
import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
import test_api_pipeline as fixtures
from fcf.api import app
from fcf.diagnostics import requirements_audit


class ConsultableAuditTests(unittest.TestCase):
    def test_resolved_company_is_still_in_the_original_audit_cohort(self):
        fixtures.PipelineAPITests.setUpClass()
        self.addCleanup(fixtures.PipelineAPITests.tearDownClass)
        run=copy.deepcopy(fixtures.PipelineAPITests.result_data)
        c=run['companies'][0]
        bundle={'audit_cohorts':{'stage6':{'current':{'baseline_run_id':'old',
                'members':[{'cnpj':c['cnpj'],'issues':['eventos_societarios_nao_verificados']}]}}}}
        matrix=requirements_audit(run['companies'],bundle)
        from fcf.diagnostics import capital_events_audit
        result=capital_events_audit(dict(run,scenario='current'),matrix,bundle)
        self.assertEqual(len(result['rows']),1)
        self.assertEqual(result['rows'][0]['case_status'],'complete')
        self.assertEqual(result['baseline_run_id'],'old')
        with patch('fcf.api.load_run',return_value=dict(run,scenario='current')),patch('fcf.api.read_json',return_value=bundle):
            response=TestClient(app).get('/api/audit?scenario=current')
        self.assertEqual(response.status_code,200)
        self.assertEqual(len(response.json()['rows']),1)
