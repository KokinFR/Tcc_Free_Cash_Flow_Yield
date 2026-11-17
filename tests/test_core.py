"""Casos SINTÉTICOS. Conferências reais ficam em test_real_sources.py."""
import copy
import math
import unittest

import pandas as pd

from fcf.accounting import analyze_cashflow, choose_statement, classify
from fcf.calculations import ranking, yield_percent
from fcf.market import validate_market
from fcf.normalization import money, number
from fcf.selection import match_document, select_documents


def doc(ref="2025-12-31", received="2026-03-01", version="1", doc_id="100", category="DFP"):
    return dict(CNPJ_CIA="12345678000190", CD_CVM="000001", DENOM_CIA="Companhia sintética", DT_REFER=ref,
                DT_RECEB=received, VERSAO=version, ID_DOC=doc_id, CATEG_DOC=category, archive="synthetic.zip")


def flow_row(code, description, value, **kwargs):
    return dict(CNPJ_CIA="12345678000190", CD_CVM="000001", DT_REFER="2025-12-31", VERSAO="1",
                CD_CONTA=code, DS_CONTA=description, VL_CONTA=value, ESCALA_MOEDA="MIL", MOEDA="REAL",
                ORDEM_EXERC="ÚLTIMO", DT_INI_EXERC="2025-01-01", DT_FIM_EXERC="2025-12-31") | kwargs


def cashframe(*extra, capex="-30"):
    return pd.DataFrame([flow_row("6.01", "Caixa operacional", "100"),
                         flow_row("6.02", "Caixa de investimentos", "-999"),
                         flow_row("6.02.01", "Aquisição de imobilizado", capex), *extra])


def market_fixture():
    capital = {"QT_ACAO_ORDIN_CAP_INTEGR": "100", "QT_ACAO_PREF_CAP_INTEGR": "50", "QT_ACAO_TOTAL_CAP_INTEGR": "150",
               "QT_ACAO_ORDIN_TESOURO": "10", "QT_ACAO_PREF_TESOURO": "0", "QT_ACAO_TOTAL_TESOURO": "10"}
    evidence = {"cnpj": "12345678000190", "document_id": "100", "reference": "2025-12-31", "capital_scale": 1,
                "capital_scale_source": "https://example.test/units", "all_classes_verified": True,
                "classes_source": "https://example.test/classes", "events_review": "Teste sintético sem evento",
                "events_review_source": "https://example.test/events", "classes": []}
    for name, issued, treasury, price in [("ON", 100, 10, 10), ("PN", 50, 0, 8)]:
        evidence["classes"].append({"class_id": name, "kind": name, "ticker": "SYN"+name, "issued": issued, "treasury": treasury,
                                    "identity_source": "https://example.test/identity", "price": price, "price_date": "2025-12-30",
                                    "currency": "BRL", "adjusted": False, "price_source": "https://example.test/price"})
    return capital, evidence


class SelectionTests(unittest.TestCase):
    def test_latest_received_can_be_older_exercise(self):
        records = [doc(), doc("2023-12-31", "2026-04-01", "2", "101")]
        selected = select_documents(pd.DataFrame(records), "2026-11-13")[0]
        self.assertEqual(selected["ID_DOC"], "101")
        self.assertTrue(selected["older_reference_restatement"])

    def test_version_not_compared_across_exercises(self):
        records = [doc(version="10"), doc("2024-12-31", "2026-03-02", "1", "101")]
        self.assertEqual(select_documents(pd.DataFrame(records), "2026-11-13")[0]["ID_DOC"], "101")

    def test_same_cnpj_changed_cvm_code_is_one_company(self):
        older=doc(ref="2020-12-31",received="2021-03-01",doc_id="80")
        newer=doc();newer["CD_CVM"]="000002"
        selected=select_documents(pd.DataFrame([older,newer]),"2026-11-13")
        self.assertEqual(len(selected),1)
        self.assertEqual(selected[0]["ID_DOC"],"100")
        self.assertEqual(selected[0]["CD_CVM"],"000002")
        self.assertEqual(selected[0]["cvm_codes_observed"],["000001","000002"])
        self.assertTrue(match_document(cashframe(),selected[0]).empty)

    def test_excludes_itr_even_if_12_month(self):
        records = [doc(), doc(received="2026-11-01", doc_id="102", category="ITR")]
        self.assertEqual(select_documents(pd.DataFrame(records), "2026-11-13")[0]["ID_DOC"], "100")

    def test_asof_excludes_future_receipt(self):
        records = [doc(), doc(received="2026-04-01", version="2", doc_id="101")]
        self.assertEqual(select_documents(pd.DataFrame(records), "2026-03-15")[0]["ID_DOC"], "100")

    def test_same_reference_same_day_highest_version(self):
        records = [doc(), doc(version="2", doc_id="101")]
        self.assertEqual(select_documents(pd.DataFrame(records), "2026-11-13")[0]["VERSAO"], "2")

    def test_same_day_different_references_remains_ambiguous(self):
        records = [doc(), doc(ref="2024-12-31", doc_id="101")]
        self.assertIn("entregas_mesmo_dia_referencias_distintas", select_documents(pd.DataFrame(records), "2026-11-13")[0]["selection_issues"])

    def test_missing_selected_version_not_replaced(self):
        frame = cashframe()
        self.assertTrue(match_document(frame, doc(version="2")).empty)
        self.assertTrue(match_document(frame, doc(ref="2024-12-31")).empty)

    def test_current_period_is_not_publication_selection(self):
        frame = cashframe()
        frame["ORDEM_EXERC"] = "PENÚLTIMO"
        self.assertIsNone(analyze_cashflow(frame)["fcf"])


class AccountingTests(unittest.TestCase):
    def test_individual_scales_and_numeric_before_sum(self):
        frame = cashframe(flow_row("6.02.02", "Aquisição de intangível", "-20", ESCALA_MOEDA="UNIDADE"))
        result = analyze_cashflow(frame)
        self.assertEqual(result["capex"], 30020)
        self.assertEqual(result["fcf"], 69980)

    def test_positive_and_negative_outflow_equivalent(self):
        self.assertEqual(analyze_cashflow(cashframe(capex="30"))["fcf"], analyze_cashflow(cashframe())["fcf"])

    def test_never_uses_602_total(self):
        self.assertEqual(analyze_cashflow(cashframe())["fcf"], 70000)

    def test_financial_investments_and_sale_excluded(self):
        extra = [flow_row("6.02.02", "Aplicações financeiras", "-900"), flow_row("6.02.03", "Resgate de aplicações", "600"),
                 flow_row("6.02.04", "Aquisição de participações societárias", "-800"), flow_row("6.02.05", "Venda de imobilizado", "100")]
        self.assertEqual(analyze_cashflow(cashframe(*extra))["fcf"], 70000)

    def test_leases_not_added(self):
        result = analyze_cashflow(cashframe(flow_row("6.03.01", "Amortização de arrendamentos", "-15")))
        self.assertEqual(result["fcf"], 70000)

    def test_no_parent_child_double_count(self):
        result = analyze_cashflow(cashframe(flow_row("6.02.01.01", "Aquisição de máquinas imobilizado", "-30")))
        self.assertEqual(result["capex"], 30000)
        self.assertEqual(result["accounts"][-1]["decision"], "covered")

    def test_incompatible_children_block_parent(self):
        result = analyze_cashflow(cashframe(flow_row("6.02.01.01", "Aplicações financeiras", "-30")))
        self.assertIsNone(result["fcf"])
        self.assertIn("capex_hierarquia_inconsistente:6.02.01", result["issues"])

    def test_parent_children_must_reconcile(self):
        result = analyze_cashflow(cashframe(flow_row("6.02.01.01", "Aquisição de imobilizado", "-20")))
        self.assertIsNone(result["fcf"])

    def test_generic_parent_cannot_hide_incomplete_detail(self):
        frame=cashframe(flow_row("6.02.01.01", "Aquisição de imobilizado", "-20"))
        frame.loc[2,"DS_CONTA"]="Outros investimentos"
        result=analyze_cashflow(frame)
        self.assertIsNone(result["fcf"])
        self.assertIn("capex_hierarquia_inconsistente:6.02.01",result["issues"])

    def test_zero_is_distinct_from_missing(self):
        self.assertEqual(analyze_cashflow(cashframe(capex="0"))["capex"], 0)
        self.assertIsNone(analyze_cashflow(cashframe(capex=""))["fcf"])

    def test_unknown_scale_and_currency_not_invented(self):
        for field, value in [("ESCALA_MOEDA", "???"), ("MOEDA", "DOLAR")]:
            frame=cashframe();frame.loc[2,field]=value
            self.assertIsNone(analyze_cashflow(frame)["fcf"])

    def test_ambiguous_and_sign_conflicts_block(self):
        for extra in [flow_row("6.02.02", "Outros investimentos", "-20"), flow_row("6.02.02", "Aquisição de intangível", "20")]:
            self.assertIsNone(analyze_cashflow(cashframe(extra))["fcf"])

    def test_net_acquisitions_and_sales_ambiguous(self):
        self.assertEqual(classify("Aquisição e venda de imobilizado")[0], "ambiguous")
        self.assertEqual(classify("Aquisições líquidas de imobilizado")[0], "ambiguous")
        self.assertEqual(classify("Aquisição de imobilizado e participações societárias")[0], "ambiguous")
        self.assertEqual(classify("Aplicação de recursos na aquisição de imobilizado")[0], "include")

    def test_missing_capex_not_zero(self):
        self.assertIsNone(analyze_cashflow(cashframe().iloc[:2])["fcf"])

    def test_duplicate_account_not_summed(self):
        result=analyze_cashflow(cashframe(flow_row("6.02.01", "Aquisição de imobilizado", "-30")))
        self.assertIn("conta_duplicada_mesmo_documento",result["issues"])

    def test_unusual_duration_flagged_not_annualized(self):
        frame=cashframe();frame["DT_INI_EXERC"]="2025-07-01"
        result=analyze_cashflow(frame)
        self.assertEqual(result["fcf"],70000)
        self.assertIn("exercicio_duracao_incomum_sem_anualizacao",result["warnings"])

    def test_mixed_periods_block(self):
        frame=cashframe();frame.loc[2,"DT_INI_EXERC"]="2025-07-01"
        self.assertIsNone(analyze_cashflow(frame)["fcf"])

    def test_consolidated_required_cannot_fall_back(self):
        chosen, issues=choose_statement({"DFC_MI_ind":cashframe()},True)
        self.assertIsNone(chosen);self.assertIn("dfc_consolidada_ausente",issues)
        self.assertEqual(choose_statement({"DFC_MI_ind":cashframe()},False)[0],"DFC_MI_ind")

    def test_non_numeric_and_non_finite_rejected(self):
        for v in ("1,23", "12abc", "NaN", "Infinity", ""):
            with self.subTest(value=v),self.assertRaises(ValueError):number(v)


class MarketTests(unittest.TestCase):
    def test_all_classes_and_treasury(self):
        capital,evidence=market_fixture()
        self.assertEqual(validate_market([capital],evidence,doc())["market_cap"],1300)

    def test_missing_class_price_never_partial_total(self):
        capital,evidence=market_fixture();evidence["classes"][1].pop("price")
        self.assertIsNone(validate_market([capital],evidence,doc())["market_cap"])

    def test_missing_class_count_detected(self):
        capital,evidence=market_fixture();evidence["classes"].pop()
        result=validate_market([capital],evidence,doc())
        self.assertIsNone(result["market_cap"]);self.assertIn("quantidades_classes_nao_reconciliam:PN",result["issues"])

    def test_pna_pnb_need_separate_prices(self):
        capital,evidence=market_fixture();pn=evidence["classes"].pop();pn.update(class_id="PNA",ticker="SYNPNA",issued=30)
        pnb=copy.deepcopy(pn);pnb.update(class_id="PNB",ticker="SYNPNB",issued=20,price=5)
        evidence["classes"] += [pn,pnb]
        self.assertEqual(validate_market([capital],evidence,doc())["market_cap"],1240)

    def test_units_not_added_to_underlying_shares(self):
        capital,evidence=market_fixture();unit=copy.deepcopy(evidence["classes"][0]);unit.update(class_id="UNIT",kind="UNIT",ticker="SYNUNIT")
        evidence["classes"].append(unit)
        self.assertIsNone(validate_market([capital],evidence,doc())["market_cap"])

    def test_quantity_scale_requires_source(self):
        capital,evidence=market_fixture();evidence.pop("capital_scale_source")
        self.assertIsNone(validate_market([capital],evidence,doc())["market_cap"])

    def test_missing_evidence_reports_multiple_causes(self):
        result=validate_market([],None,doc())
        self.assertIsNone(result["market_cap"]);self.assertGreaterEqual(len(result["issues"]),4)

    def test_bad_quantity_or_treasury_blocks(self):
        for field,value in [("issued",-1),("treasury",101),("treasury",None),("issued",100.5)]:
            capital,evidence=market_fixture();evidence["classes"][0][field]=value
            self.assertIsNone(validate_market([capital],evidence,doc())["market_cap"])

    def test_events_adjustments_currency_and_temporal_coherence(self):
        for changes in ({"price_date":"2026-01-01"},{"price_date":"2025-11-30"},{"adjusted":True},{"currency":"USD"},{"price":0}):
            capital,evidence=market_fixture();evidence["classes"][0].update(changes)
            self.assertIsNone(validate_market([capital],evidence,doc())["market_cap"])
        capital,evidence=market_fixture();evidence.pop("events_review_source")
        self.assertIsNone(validate_market([capital],evidence,doc())["market_cap"])

    def test_prices_all_same_effective_day(self):
        capital,evidence=market_fixture();evidence["classes"][1]["price_date"]="2025-12-29"
        self.assertIsNone(validate_market([capital],evidence,doc())["market_cap"])

    def test_document_identity_enforced(self):
        capital,evidence=market_fixture();evidence["document_id"]="101"
        self.assertIsNone(validate_market([capital],evidence,doc())["market_cap"])

    def test_zero_outstanding_class_does_not_need_price(self):
        capital,evidence=market_fixture();capital.update(QT_ACAO_PREF_TESOURO="50",QT_ACAO_TOTAL_TESOURO="60")
        evidence["classes"][1].update(treasury=50);evidence["classes"][1].pop("price")
        self.assertEqual(validate_market([capital],evidence,doc())["market_cap"],900)


class RankingTests(unittest.TestCase):
    def test_finite_complete_negative_zero_and_large_yields(self):
        from test_methodology_integration import complete_company
        companies=[]
        for i,v in enumerate([-20,0,45,None,float('nan')]):
            c=complete_company(v if v is not None and math.isfinite(v) else 0)
            c.update(cnpj=str(i),yield_percent=v)
            companies.append(c)
        companies.append({"cnpj":"x","yield_percent":200,"issues":["missing"]})
        self.assertEqual([c["yield_percent"] for c in ranking(companies)],[45,0,-20])
        self.assertEqual(yield_percent(900,1000),90)
        self.assertEqual(yield_percent(0,1000),0)

    def test_missing_values_not_zero_yield(self):
        for fcf,cap in [(None,1000),(0,None),(1,0),(1,-1),(math.inf,1000)]:
            self.assertIsNone(yield_percent(fcf,cap))
