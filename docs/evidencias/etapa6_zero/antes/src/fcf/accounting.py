from __future__ import annotations

from datetime import date
import math

import pandas as pd

from .normalization import money, text
from .reviews import validate_account_review

_NET_CAPEX_REASON = "Aquisições e alienações líquidas não separam desembolso bruto"


def _audit_value(value):
    """Pandas NA/NaN são ausência, não números JSON nem zeros econômicos."""
    if value is None:
        return None, None
    if pd.api.types.is_scalar(value) and pd.isna(value):
        return None, repr(value)
    if isinstance(value, float) and not math.isfinite(value):
        return str(value), repr(value)
    if isinstance(value, (str, int, float, bool)):
        return value, None
    return str(value), repr(value)


def classify(description: str) -> tuple[str, str]:
    d = text(description)
    operating = any(w in d for w in ("IMOBILIZ", "INTANGIV", "ATIVOS OPERACIONAIS", "DIREITO EXPLORATORIO", "SOFTWARE", "ATIVOS FIXOS", "ATIVO FIXO", "INFRAESTRUTURA EM CONSTRUCAO"))
    disposal = any(w in d for w in ("VENDA", "ALIENAC", "BAIXA", "DESINVEST", "RECEBIMENTO"))
    acquisition = any(w in d for w in ("AQUIS", "ADICO", "ADICA", "COMPRA", "PAGAMENTO")) or ("INVESTIMENTO" in d and not disposal) or (operating and 'APLICAC' in d)
    if operating and acquisition and (disposal or "LIQUID" in d):
        return "ambiguous", _NET_CAPEX_REASON
    if "ARREND" in d:
        return "exclude", "Arrendamento exige ajuste próprio; fora da medida principal"
    if any(w in d for w in ('SEM EFEITO DE CAIXA','SEM EFEITO NO CAIXA','NAO CAIXA')):
        return 'exclude','Movimentação explicitamente sem caixa não é CAPEX de desembolso'
    if not operating and any(w in d for w in ('CAIXA RESTRITO','RECOMPRA DE ACOES','AUMENTO DE CAPITAL EM','REDUCAO DE CAPITAL EM','ADIANTAMENTO PARA FUTURO AUMENTO DE CAPITAL')):
        return 'exclude','Descrição identifica transferência de caixa restrito ou movimento de capital societário, não aquisição operacional'
    financial = any(w in d for w in ("RESGATE", "PARTICIPAC", "SOCIETAR", "DIVIDEND", "CONTROLAD", "COLIGAD", "AQUISICAO DE EMPRES", "COMBINACAO DE NEGOC", "EMPRESTIM", "DEPOSIT", "TITULOS", "JUROS", "FINANCEIR")) or ("APLICAC" in d and not operating)
    if financial and operating and acquisition:
        return "ambiguous", "Rubrica mistura aquisição operacional e investimento financeiro/societário"
    if financial:
        return "exclude", "Fluxo financeiro ou societário não é CAPEX operacional"
    if disposal:
        return "exclude", "Receita de alienação não é desembolso de aquisição"
    if operating and acquisition:
        return "include", "Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC"
    return "ambiguous", "Descrição não permite determinar CAPEX operacional de caixa"


def analyze_cashflow(frame: pd.DataFrame, review: dict | None = None) -> dict:
    result = {"fco": None, "capex": None, "fcf": None, "period": None, "accounts": [], "issues": [], "warnings": []}
    if frame.empty:
        result["issues"].append("dfc_documento_selecionado_ausente")
        return result
    rows = frame[frame.ORDEM_EXERC.map(text).eq("ULTIMO")].copy()
    # ÚLTIMO identifica coluna do exercício dentro deste documento, não publicação.
    if rows.empty:
        result["issues"].append("periodo_corrente_dfc_ausente")
        return result
    periods = rows[["DT_INI_EXERC", "DT_FIM_EXERC"]].drop_duplicates()
    if len(periods) != 1:
        result["issues"].append("periodos_dfc_inconsistentes")
    else:
        start, end = periods.iloc[0].tolist()
        try:
            days = (date.fromisoformat(end) - date.fromisoformat(start)).days + 1
            if days <= 0 or end != str(rows.iloc[0].DT_REFER):
                raise ValueError()
            result["period"] = {"start": start, "end": end, "days": days, "annualized": False}
            if not 350 <= days <= 380:
                result["warnings"].append("exercicio_duracao_incomum_sem_anualizacao")
        except (ValueError, TypeError):
            result["issues"].append("periodo_reportado_invalido")
    relevant = rows[rows.CD_CONTA.eq("6.01") | rows.CD_CONTA.str.startswith("6.02") | (rows.CD_CONTA.str.startswith("6.03") & rows.DS_CONTA.map(text).str.contains("ARREND"))]
    if relevant.CD_CONTA.duplicated().any():
        result["issues"].append("conta_duplicada_mesmo_documento")
        return result
    records = []
    for row in relevant.to_dict("records"):
        code = row["CD_CONTA"]
        original, representation = _audit_value(row['VL_CONTA'])
        audit = {"code": code, "description": row["DS_CONTA"], "raw_value": original,
                 "scale": row["ESCALA_MOEDA"], "currency": row["MOEDA"], "value_brl": None,
                 "declared_zero": False}
        if representation is not None:audit['raw_representation']=representation
        try:
            audit["value_brl"] = money({**row,'VL_CONTA':original})
            audit["declared_zero"] = audit["value_brl"] == 0
            audit['value_state']='declared_zero' if audit['declared_zero'] else 'normalized'
        except ValueError as exc:
            audit["normalization_issue"] = str(exc)
            audit['value_state']='missing' if str(exc)=='valor_ausente' else 'invalid'
        if code == "6.01":
            audit.update(decision="fco", reason="Total de caixa das atividades operacionais 6.01")
            result["fco"] = audit["value_brl"]
            if audit["value_brl"] is None:
                result["issues"].append("fco_" + audit["normalization_issue"])
        elif code == "6.02":
            audit.update(decision="subtotal", reason="Investimento total não é CAPEX; não utilizado na soma")
        elif code.startswith("6.03"):
            audit.update(decision="exclude", reason="Arrendamento não incorporado automaticamente")
        else:
            decision, reason = classify(row["DS_CONTA"])
            audit.update(decision=decision, reason=reason)
            override = (review or {}).get("accounts", {}).get(code)
            if override:
                if not validate_account_review(override,row):
                    result["issues"].append(f"revisao_contabil_invalida:{code}")
                else:
                    audit.update(decision=override["decision"], reason=override["reason"], review_source=override["source"], review=override)
        records.append(audit)
    capex_rows = [r for r in records if r["code"].startswith("6.02.")]
    by_code = {r["code"]: r for r in capex_rows}
    for r in capex_rows:
        descendants = [d for d in capex_rows if d["code"].startswith(r["code"] + ".")]
        parents = [p for p in capex_rows if r["code"].startswith(p["code"] + ".") and p["decision"] == "include"]
        if descendants and r["decision"] == "include":
            immediate = [d for d in descendants if d["code"].count(".") == r["code"].count(".") + 1]
            incompatible = any(by_code[d["code"]]["decision"] not in {"include", "covered"} and d["value_brl"] != 0 for d in descendants)
            values = [d["value_brl"] for d in immediate]
            mismatch = bool(values) and all(v is not None for v in values) and r["value_brl"] is not None and abs(sum(values) - r["value_brl"]) > 1
            if incompatible or mismatch:
                result["issues"].append(f"capex_hierarquia_inconsistente:{r['code']}")
                r['hierarchy_invalid']=True
            child_signs={1 if d['value_brl']>0 else -1 for d in immediate
                         if d['decision'] in {'include','covered'} and d['value_brl'] not in {None,0}}
            if len(child_signs)>1:
                result['issues'].append(f"capex_hierarquia_compensacao_de_sinais:{r['code']}")
                r['hierarchy_invalid']=True
        if parents:
            r.update(decision="covered", reason="Descendente coberta por conta-pai incluída; evita dupla contagem")
        elif descendants and r["decision"] != "include":
            immediate = [d for d in descendants if d["code"].count(".") == r["code"].count(".") + 1]
            values = [d["value_brl"] for d in immediate]
            if r["decision"] == "ambiguous" and values and r["value_brl"] is not None and all(v is not None for v in values):
                if abs(sum(values) - r["value_brl"]) > 1:
                    result["issues"].append(f"capex_hierarquia_inconsistente:{r['code']}")
                    r['hierarchy_invalid']=True
            r.update(decision="subtotal", reason="Conta-pai detalhada em descendentes; avaliam-se as contas detalhadas")
    included = [r for r in capex_rows if r["decision"] == "include"]
    for r in capex_rows:
        unresolved_net_zero=(r['decision']=='ambiguous' and r['value_brl']==0 and
                             classify(r['description'])[1]==_NET_CAPEX_REASON and
                             any(w in text(r['description']) for w in ('VENDA','ALIENAC','BAIXA','DESINVEST','RECEBIMENTO')))
        if unresolved_net_zero:
            result['issues'].append('capex_zero_liquido_sem_abertura:'+r['code'])
            r.update(zero_treatment='gross_components_required',capex_contribution=None,
                     observation='Zero líquido de aquisições e alienações não comprova desembolso bruto zero; exige abertura dos componentes.')
        elif r.get('declared_zero'):
            r.update(zero_treatment='no_impact',observation='Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada.')
        if not unresolved_net_zero:
            r['capex_contribution']=(None if r.get('hierarchy_invalid') else abs(r['value_brl']) if r['decision']=='include' and r['value_brl'] is not None
                                     else 0 if r['decision'] in {'exclude','covered','subtotal'} or (r['decision']=='ambiguous' and r['value_brl']==0) else None)
        if r['value_brl'] is None and r['decision']=='exclude':
            r['observation']='Valor ausente ou inválido preservado; fluxo explicitamente alheio ao CAPEX definido, sem contribuição à soma.'
        if r.get('hierarchy_invalid'):
            r['observation']='Detalhamento incompatível ou com compensação de sinais; o subtotal não comprova o CAPEX bruto.'
        if r["decision"] == "ambiguous" and r["value_brl"] != 0:
            result["issues"].append("capex_ambiguo:" + r["code"])
        if r["decision"] in {"include", "ambiguous"} and r["value_brl"] is None:
            result["issues"].append("capex_" + r.get("normalization_issue", "valor_ausente") + ":" + r["code"])
    if not included:
        result["issues"].append("capex_nao_identificado")
    elif all(r["value_brl"] is not None for r in included):
        signs = {1 if r["value_brl"] > 0 else -1 for r in included if r["value_brl"] != 0}
        if len(signs) > 1:
            result["issues"].append("capex_conflito_de_sinal")
        else:
            result["capex"] = sum(abs(r["value_brl"]) for r in included)
            if not math.isfinite(result['capex']):
                result['capex']=None
                result['issues'].append('fluxo_nao_finito')
            if 1 in signs:
                result["warnings"].append("capex_fonte_positivo_tratado_como_desembolso")
    if any(r.get('hierarchy_invalid') for r in capex_rows):result['capex']=None
    if result["fco"] is None and not any(i.startswith("fco_") for i in result["issues"]):
        result["issues"].append("fco_601_ausente")
    result["accounts"] = records
    if not result["issues"] and result["fco"] is not None and result["capex"] is not None:
        value = result["fco"] - result["capex"]
        if math.isfinite(value) and math.isfinite(result["capex"]):
            result["fcf"] = value
        else:
            result["capex"] = None
            result["issues"].append("fluxo_nao_finito")
    return result


def choose_statement(tables: dict[str, pd.DataFrame], consolidated_applicable: bool) -> tuple[str | None, list[str]]:
    """Compatibilidade: não resolve pertinência documental; pipeline usa select_statement."""
    from .statements import content_state
    for scope in (["con"] if consolidated_applicable else ["ind"]):
        for method in ("MI", "MD"):
            key = f"DFC_{method}_{scope}"
            if content_state(tables.get(key))=='populated':
                return key, []
    return None, ["dfc_consolidada_ausente" if consolidated_applicable else "dfc_individual_ausente"]
