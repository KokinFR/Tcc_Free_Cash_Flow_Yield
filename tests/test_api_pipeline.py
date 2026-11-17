"""Integração SINTÉTICA offline: ZIP -> pipeline -> API; não são resultados de mercado."""
import csv
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

import pandas as pd
from fastapi.testclient import TestClient

from fcf.api import app, job_guard
from fcf.pipeline import process
from test_core import cashframe, doc, market_fixture


class PipelineAPITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.root=Path(cls.temp.name)
        raw=cls.root / "data/raw";raw.mkdir(parents=True)
        config=cls.root / "config";config.mkdir()
        capital,evidence=market_fixture()
        (config / "market.json").write_text(json.dumps([evidence]),encoding="utf-8")
        (config / "reviews.json").write_text("[]",encoding="utf-8")
        row=doc();row.pop("archive")
        pd.DataFrame([{'CNPJ_CIA': row['CNPJ_CIA'], 'CD_CVM': row['CD_CVM'],
            'SIT': 'ATIVO', 'DT_INI_SIT': '2000-01-01',
            'SETOR_ATIV': 'Metalurgia e Siderurgia'}]).to_csv(raw/'cad_cia_aberta.csv', sep=';', index=False, encoding='latin-1')
        with zipfile.ZipFile(raw / "dfp_cia_aberta_2025.zip","w") as z:
            z.writestr("dfp_cia_aberta_2025.csv",pd.DataFrame([row]).to_csv(index=False,sep=";").encode("latin-1"))
            z.writestr("dfp_cia_aberta_DFC_MI_con_2025.csv",cashframe().to_csv(index=False,sep=";").encode("latin-1"))
            capital |= {"CNPJ_CIA":row["CNPJ_CIA"],"DT_REFER":row["DT_REFER"],"VERSAO":row["VERSAO"]}
            z.writestr("dfp_cia_aberta_composicao_capital_2025.csv",pd.DataFrame([capital]).to_csv(index=False,sep=";").encode("latin-1"))
        cfg={"market_file":"config/market.json","accounting_file":"config/reviews.json","quote_max_gap_days":7}
        with patch("fcf.pipeline.ROOT",cls.root),patch("fcf.collection.ROOT",cls.root),patch("fcf.pipeline.settings",return_value=cfg):
            cls.result_data=process(as_of="2026-11-13",scenario="historical")
        cls.client=TestClient(app)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def api(self,path):
        with patch("fcf.api.latest_run",return_value=self.result_data):
            return self.client.get(path)

    def test_zip_to_indicator_and_reconciliation(self):
        r=self.result_data
        self.assertEqual(r["universe"],r["calculated"]+r["pending"])
        self.assertEqual(r["calculated"],1)
        self.assertAlmostEqual(r["companies"][0]["yield_percent"],70000/1300*100)
        self.assertTrue((self.root / "data/runs" / r["id"] / "selected_documents.csv").exists())
        self.assertTrue((self.root / "data/latest_historical.json").exists())
        self.assertFalse((self.root / "data/latest_current.json").exists())

    def test_current_cannot_silently_use_fixed_year(self):
        with self.assertRaises(ValueError):process(reference_year=2025)

    def test_search_status_sector_and_sort(self):
        found=self.api('/api/companies?q=SYNPN&status=calculado&sort=name&direction=asc').json()
        self.assertEqual(found["total"],1)
        self.assertEqual(self.api('/api/companies?q=not-found').json()["total"],0)
        self.assertEqual(self.api('/api/companies?status=pendente').json()["total"],0)
        self.assertEqual(self.api('/api/companies?sector=unknown').json()["total"],0)
        self.assertEqual(self.api('/api/companies?limit=0').status_code,422)
        self.assertEqual(self.api('/api/companies?sort=invalid').status_code,422)

    def test_company_detail_and_missing(self):
        data=self.api('/api/company/12345678000190').json()
        self.assertEqual(data["document"]["ID_DOC"],"100")
        self.assertEqual(self.api('/api/company/99999999999999').status_code,404)

    def test_summary_excludes_heavy_company_payload(self):
        summary=self.api('/api/summary').json()
        self.assertNotIn("companies",summary)
        self.assertEqual(summary["universe"],1)

    def test_export_contains_full_universe(self):
        response=self.api('/api/export')
        self.assertEqual(response.status_code,200)
        rows=list(csv.DictReader(io.StringIO(response.text.lstrip('\ufeff')),delimiter=';'))
        self.assertEqual(len(rows),self.result_data["universe"])
        self.assertEqual(rows[0]["document_id"],"100")

    def test_safe_empty_state(self):
        with patch("fcf.api.latest_run",return_value=None):
            self.assertEqual(self.client.get('/api/summary').status_code,404)

    def test_run_rejects_invalid_scope_and_cross_site_write(self):
        self.assertEqual(self.client.post('/api/run',json={}).status_code,403)
        self.assertEqual(self.client.post('/api/run',headers={'X-FCF-Client':'web'},json={'reference_year':2025}).status_code,422)

    def test_concurrent_update_returns_conflict(self):
        job_guard.acquire()
        try:
            response=self.client.post('/api/run',headers={'X-FCF-Client':'web'},json={'refresh':False})
            self.assertEqual(response.status_code,409)
        finally:job_guard.release()

    def test_invalid_evidence_json_rejected_without_write(self):
        for body in ('not json','[]','[{"cnpj": [], "document_id": "100", "reference":"2025-12-31", "classes": []}]','[NaN]'):
            response=self.client.post('/api/market-evidence',headers={'X-FCF-Client':'web','Content-Type':'application/json'},content=body)
            self.assertEqual(response.status_code,422)

