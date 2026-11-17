"""Regressões sintéticas offline: zero declarado não equivale a pendência.

Exercita o caminho público ZIP -> seleção -> cálculo -> ranking -> API/CSV,
incluindo os casos em que zero ou ausência ainda não autorizam o FCF.
"""
import csv
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import pandas as pd
from fastapi.testclient import TestClient

from fcf.api import app
from fcf.accounting import analyze_cashflow
from fcf.pipeline import process
from fcf.statements import select_statement
from test_core import cashframe, doc, flow_row, market_fixture


class ZeroImpactPipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.temp.name)
        raw = cls.root / "data/raw"
        raw.mkdir(parents=True)
        config = cls.root / "config"
        config.mkdir()
        generic_zero = cashframe(flow_row("6.02.02", "Outros investimentos", "0"))
        nonzero_ambiguous = cashframe(flow_row("6.02.02", "Outros investimentos", "5"))
        missing_capex = cashframe(capex=None)
        whole_zero = cashframe()
        whole_zero["VL_CONTA"] = "0"
        net_zero = cashframe(flow_row("6.02.02", "Aquisição e alienação de imobilizado, líquida", "0"))
        compensation = cashframe(
            flow_row("6.02.01.01", "Aquisição de máquinas imobilizado", "-10"),
            flow_row("6.02.01.02", "Aquisição de intangível", "10"),
            capex="0",
        )
        fcf_zero = cashframe(capex="-100")
        all_zero_ambiguous = cashframe(capex="0")
        all_zero_ambiguous.loc[all_zero_ambiguous.CD_CONTA.eq("6.02.01"), "DS_CONTA"] = "Imobilizado e intangível"
        all_zero_ambiguous.loc[all_zero_ambiguous.CD_CONTA.eq("6.02"), "VL_CONTA"] = "0"
        unexplained_nonzero_subtotal = all_zero_ambiguous.copy()
        unexplained_nonzero_subtotal.loc[unexplained_nonzero_subtotal.CD_CONTA.eq("6.02"), "VL_CONTA"] = "-25"
        cases = {
            "generic_zero": generic_zero,
            "nonzero_ambiguous": nonzero_ambiguous,
            "missing_capex": missing_capex,
            "whole_zero": whole_zero,
            "net_zero": net_zero,
            "compensation": compensation,
            "fcf_zero": fcf_zero,
            "all_zero_ambiguous": all_zero_ambiguous,
            "unexplained_nonzero_subtotal": unexplained_nonzero_subtotal,
        }
        cls.expected_fcfs = {"generic_zero": 70000, "fcf_zero": 0, "all_zero_ambiguous": 100000}
        cls.expected_pending = set(cases) - set(cls.expected_fcfs)
        cls.expected_ranking = sorted(cls.expected_fcfs, key=lambda name: -cls.expected_fcfs[name])
        indices, frames, capitals, evidence, bpa_rows = [], [], [], [], []
        cls.cnpjs = {}
        for i, (name, frame) in enumerate(cases.items(), start=1):
            company_cnpj = f"12345678{i:06d}"
            cls.cnpjs[name] = company_cnpj
            document = doc(doc_id=str(100 + i))
            document.update(CNPJ_CIA=company_cnpj, CD_CVM=f"{i:06d}", DENOM_CIA=name)
            document.pop("archive")
            indices.append(document)
            frame = frame.copy()
            frame["CNPJ_CIA"] = company_cnpj
            frame["CD_CVM"] = document["CD_CVM"]
            frames.append(frame)
            capital, market = market_fixture()
            capital.update({k: document[k] for k in ("CNPJ_CIA", "CD_CVM", "DT_REFER", "VERSAO")})
            capitals.append(capital)
            market.update(cnpj=company_cnpj, document_id=document["ID_DOC"])
            evidence.append(market)
            # Conteúdo útil comprova aplicabilidade do consolidado; não comprova
            # que uma DFC integralmente zerada seja uma demonstração preenchida.
            bpa_rows.append(flow_row("1", "Ativo total", "100", CNPJ_CIA=company_cnpj, CD_CVM=document["CD_CVM"]))
        (config / "market.json").write_text(json.dumps(evidence), encoding="utf-8")
        (config / "reviews.json").write_text("[]", encoding="utf-8")
        pd.DataFrame([{'CNPJ_CIA': d['CNPJ_CIA'], 'CD_CVM': d['CD_CVM'],
            'SIT': 'ATIVO', 'DT_INI_SIT': '2000-01-01',
            'SETOR_ATIV': 'Metalurgia e Siderurgia'} for d in indices]).to_csv(
                raw/'cad_cia_aberta.csv', sep=';', index=False, encoding='latin-1')
        tables = {
            "dfp_cia_aberta_2025.csv": pd.DataFrame(indices),
            "dfp_cia_aberta_DFC_MI_con_2025.csv": pd.concat(frames, ignore_index=True),
            "dfp_cia_aberta_composicao_capital_2025.csv": pd.DataFrame(capitals),
            "dfp_cia_aberta_BPA_con_2025.csv": pd.DataFrame(bpa_rows),
        }
        with zipfile.ZipFile(raw / "dfp_cia_aberta_2025.zip", "w") as archive:
            for name, table in tables.items():
                archive.writestr(name, table.to_csv(index=False, sep=";").encode("latin-1"))
        settings = {"market_file": "config/market.json", "accounting_file": "config/reviews.json", "quote_max_gap_days": 7}
        with patch("fcf.pipeline.ROOT", cls.root), patch("fcf.collection.ROOT", cls.root), patch("fcf.pipeline.settings", return_value=settings):
            cls.result_data = process(scenario="historical", as_of="2026-11-13")
        cls.companies = {c["name"]: c for c in cls.result_data["companies"]}
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def api(self, path):
        with patch("fcf.api.ROOT", self.root), patch("fcf.api.latest_run", return_value=self.result_data):
            return self.client.get(path)

    def account(self, case, code):
        return next(a for a in self.companies[case]["flow"]["accounts"] if a["code"] == code)

    def test_ambiguous_declared_zero_is_audited_but_does_not_block_the_indicator(self):
        company = self.companies["generic_zero"]
        account = self.account("generic_zero", "6.02.02")
        self.assertEqual(account["decision"], "ambiguous")
        self.assertEqual(account["raw_value"], "0")
        self.assertTrue(account["declared_zero"])
        self.assertEqual(account["capex_contribution"], 0)
        self.assertEqual(account["classification_status"], "pending")
        self.assertEqual(account["calculation_status"], "zero_no_impact")
        self.assertFalse(account["blocks_fcf"])
        self.assertFalse(account["blocking_issues"])
        self.assertEqual((company["flow"]["fco"], company["flow"]["capex"], company["flow"]["fcf"]), (100000, 30000, 70000))
        self.assertFalse(company["issues"])
        self.assertEqual(company["status"], "calculado")
        self.assertLess(company["rank"], self.companies["fcf_zero"]["rank"])

    def test_zero_details_and_zero_subtotal_validate_zero_capex_without_included_account(self):
        company = self.companies["all_zero_ambiguous"]
        self.assertEqual(company["statement"], "DFC_MI_con")
        account = self.account("all_zero_ambiguous", "6.02.01")
        self.assertEqual(account["description"], "Imobilizado e intangível")
        self.assertEqual(account["decision"], "ambiguous")
        self.assertEqual(account["value_brl"], 0)
        self.assertTrue(account["declared_zero"])
        self.assertEqual(account["capex_contribution"], 0)
        self.assertFalse(any(a["decision"] == "include" for a in company["flow"]["accounts"]))
        self.assertEqual((company["flow"]["fco"], company["flow"]["capex"], company["flow"]["fcf"]), (100000, 0, 100000))
        self.assertFalse(company["issues"])
        self.assertEqual(company["status"], "calculado")

    def test_zero_detail_cannot_explain_a_nonzero_investment_subtotal(self):
        company = self.companies["unexplained_nonzero_subtotal"]
        account = self.account("unexplained_nonzero_subtotal", "6.02.01")
        subtotal = self.account("unexplained_nonzero_subtotal", "6.02")
        self.assertEqual(account["decision"], "ambiguous")
        self.assertEqual(account["value_brl"], 0)
        self.assertEqual(subtotal["value_brl"], -25000)
        self.assertIn("capex_nao_identificado", company["issues"])
        self.assertIsNone(company["flow"]["capex"])
        self.assertIsNone(company["flow"]["fcf"])
        self.assertIsNone(company["yield_percent"])
        self.assertIsNone(company["rank"])

    def test_nonzero_ambiguous_value_still_blocks_in_every_public_result(self):
        company = self.companies["nonzero_ambiguous"]
        self.assertIn("capex_ambiguo:6.02.02", company["issues"])
        self.assertIsNone(company["flow"]["fcf"])
        self.assertIsNone(company["yield_percent"])
        self.assertIsNone(company["rank"])
        response = self.api("/api/companies?issue=capex_ambiguo").json()
        self.assertEqual([r["cnpj"] for r in response["items"]], [self.cnpjs["nonzero_ambiguous"]])

    def test_missing_relevant_value_stays_missing_after_csv_read_and_blocks(self):
        company = self.companies["missing_capex"]
        account = self.account("missing_capex", "6.02.01")
        self.assertIsNone(account["value_brl"])
        self.assertFalse(account["declared_zero"])
        self.assertEqual(account["calculation_status"], "required_data_missing")
        self.assertTrue(account["blocks_fcf"])
        self.assertIsNone(account["capex_contribution"])
        self.assertIsNone(company["flow"]["capex"])
        self.assertIsNone(company["flow"]["fcf"])
        self.assertIn("capex_valor_ausente:6.02.01", company["issues"])

    def test_whole_zero_dfc_requires_documentary_proof_before_the_analyzer(self):
        company = self.companies["whole_zero"]
        self.assertEqual(company["statement_assessment"]["states"]["DFC_MI_con"], "zero_only")
        self.assertIsNone(company["statement"])
        self.assertIn("dfc_integralmente_zerada_exige_comprovacao", company["issues"])
        self.assertIsNone(company["flow"]["fcf"])
        self.assertIsNone(company["yield_percent"])

    def test_invalid_zero_proof_cannot_authorize_an_entirely_zero_statement(self):
        frame = cashframe()
        frame["VL_CONTA"] = "0"
        review = {
            "cnpj": doc()["CNPJ_CIA"], "reference": doc()["DT_REFER"], "version": "1", "document_id": "999",
            "scope": "con", "zero_validated": True, "valid_until": "2099-01-01",
            "source": "https://example.test/wrong-document", "location": "Documento sintético diferente", "reason": "Prova vinculada a outro documento",
        }
        assessment = select_statement({"DFC_MI_con": frame}, cashframe(), doc(), review)
        self.assertIsNone(assessment["chosen"])
        self.assertIn("revisao_demonstracao_invalida_ou_expirada", assessment["issues"])
        self.assertIn("dfc_integralmente_zerada_exige_comprovacao", assessment["issues"])

    def test_net_zero_acquisition_disposal_does_not_prove_zero_gross_capex(self):
        company = self.companies["net_zero"]
        account = self.account("net_zero", "6.02.02")
        self.assertEqual(account["decision"], "ambiguous")
        self.assertTrue(account["declared_zero"])
        self.assertIsNone(account["capex_contribution"])
        self.assertEqual(account["calculation_status"], "reconciliation_required")
        self.assertTrue(account["blocks_fcf"])
        self.assertIn("capex_zero_liquido_sem_abertura:6.02.02", company["issues"])
        self.assertIsNone(company["flow"]["fcf"])
        self.assertIsNone(company["rank"])

    def test_opposite_nonzero_children_cannot_be_hidden_by_zero_parent(self):
        company = self.companies["compensation"]
        self.assertIn("capex_hierarquia_compensacao_de_sinais:6.02.01", company["issues"])
        self.assertIsNone(company["flow"]["capex"])
        self.assertIsNone(company["flow"]["fcf"])
        self.assertIsNone(company["rank"])
        account = self.account("compensation", "6.02.01")
        self.assertTrue(account["blocks_fcf"])
        self.assertEqual(account["calculation_status"], "reconciliation_required")
        self.assertEqual(account["zero_treatment"], "reconciliation_required")

    def test_net_zero_parent_is_not_resolved_by_opaque_zero_child(self):
        frame = cashframe(flow_row("6.02.01.01", "Outros investimentos", "0"), capex="0")
        frame.loc[frame.CD_CONTA.eq("6.02.01"), "DS_CONTA"] = "Aquisição e alienação de imobilizado, líquida"
        frame.loc[frame.CD_CONTA.eq("6.02"), "VL_CONTA"] = "0"
        flow = analyze_cashflow(frame)
        self.assertIsNone(flow["fcf"])
        self.assertIn("capex_zero_liquido_sem_abertura:6.02.01", flow["issues"])
        parent = next(a for a in flow["accounts"] if a["code"] == "6.02.01")
        self.assertEqual(parent["economic_decision"], "ambiguous")
        self.assertTrue(parent["blocks_fcf"])
        self.assertEqual(parent["calculation_status"], "reconciliation_required")

    def test_counts_and_ranking_use_validated_values_including_actual_zero_fcf(self):
        available = len(self.expected_fcfs)
        total = len(self.cnpjs)
        self.assertEqual((self.result_data["universe"], self.result_data["calculated"], self.result_data["pending"], self.result_data["fcf_available"]), (total, available, len(self.expected_pending), available))
        self.assertEqual(total, self.result_data["calculated"] + self.result_data["pending"])
        self.assertEqual(self.result_data["issue_counts"]["capex_ambiguo"], 1)
        company = self.companies["fcf_zero"]
        self.assertEqual(company["flow"]["fcf"], 0)
        self.assertEqual(company["yield_percent"], 0)
        self.assertIsNotNone(company["rank"])
        listing = self.api("/api/companies?status=calculado").json()
        self.assertEqual([c["name"] for c in listing["items"]], self.expected_ranking)
        self.assertEqual(self.api("/api/summary").json()["fcf_available"], available)

    def test_requirements_and_exports_preserve_zero_observation_without_false_issue(self):
        audit = self.api("/api/requirements?format=json").json()
        self.assertEqual(audit["summary"]["cvm"]["counts"]["fcf"], len(self.expected_fcfs))
        zero = next(r for r in audit["rows"] if r["cnpj"] == self.cnpjs["generic_zero"])
        self.assertTrue(zero["fco_valid"])
        self.assertTrue(zero["capex_valid"])
        self.assertTrue(zero["requirements"]["fcf"])
        self.assertFalse(zero["accounting_issues"])
        account = next(a for a in zero["accounts"] if a["code"] == "6.02.02")
        self.assertEqual(account["decision"], "ambiguous")
        self.assertTrue(account["declared_zero"])
        self.assertEqual(account["capex_contribution"], 0)
        self.assertTrue(account["observation"])
        self.assertFalse(account["blocks_fcf"])
        self.assertEqual(account["calculation_status"], "zero_no_impact")
        self.assertEqual(zero["accounting_blocking_item_count"], 0)
        self.assertGreater(zero["accounting_observation_count"], 0)
        rows = {r["name"]: r for r in csv.DictReader(io.StringIO(self.api("/api/export").text.lstrip("\ufeff")), delimiter=";")}
        self.assertEqual(len(rows), len(self.cnpjs))
        for name, expected_fcf in self.expected_fcfs.items():
            with self.subTest(case=name):
                self.assertEqual(float(rows[name]["fcf"]), expected_fcf)
                self.assertFalse(rows[name]["issues"])
        for name in self.expected_pending:
            with self.subTest(case=name):
                self.assertEqual(rows[name]["fcf"], "")
                self.assertTrue(rows[name]["issues"])
        observations = json.loads(rows["generic_zero"]["accounting_observations"])
        self.assertEqual(int(rows["generic_zero"]["accounting_blocking_item_count"]), 0)
        self.assertEqual(int(rows["generic_zero"]["accounting_observation_count"]), len(observations))
        observation = next(a for a in observations if a["code"] == "6.02.02")
        self.assertEqual(observation["economic_decision"], "ambiguous")
        self.assertEqual(observation["calculation_status"], "zero_no_impact")


if __name__ == "__main__":
    unittest.main()
