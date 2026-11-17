from __future__ import annotations

from datetime import date
import math

import pandas as pd

from .normalization import money, text
from .reviews import validate_account_review

_NET_CAPEX_REASON = "Aquisições e alienações líquidas não separam desembolso bruto"
_OPERATING_TERMS=("IMOBILIZ", "INTANGIV", "ATIVOS OPERACIONAIS", "DIREITO EXPLORATORIO", "SOFTWARE", "ATIVOS FIXOS", "ATIVO FIXO", "INFRAESTRUTURA EM CONSTRUCAO")
_ACQUISITION_TERMS=("AQUIS", "ADICO", "ADICA", "ACRESCIMO", "COMPRA", "PAGAMENTO")


def account_audit(account: dict, issues: list[str]) -> dict:
    """Expõe dois eixos independentes; não decide o FCF nem modifica a fonte.

    Bloqueios de documento/demonstração pertencem ao fluxo/companhia. Aqui se
    identificam somente os bloqueios atribuíveis à própria rubrica.
    """
    a = dict(account)
    code, decision = a['code'], a['decision']
    economic = a.get('economic_decision', decision)
    blockers = [i for i in issues if i.endswith(':' + code)]
    if decision == 'fco':
        blockers.extend(i for i in issues if i.startswith('fco_'))
    relevant_amount=(a.get('capex_contribution') if decision=='components' else a.get('value_brl'))
    if decision in {'include','components'} and relevant_amount not in (None, 0):
        blockers.extend(i for i in issues if i in {'capex_conflito_de_sinal', 'fluxo_nao_finito'})
    necessary = decision in {'include', 'components', 'ambiguous', 'fco'}
    if a.get('value_brl') is None and necessary:
        status, message = 'required_data_missing', 'Dado necessário ausente'
    elif blockers:
        if decision == 'ambiguous' and a.get('value_brl') != 0:
            status, message = 'classification_pending', 'Classificação pendente'
        else:
            status, message = 'reconciliation_required', 'Conciliação necessária'
    elif a.get('declared_zero') and not (a.get('component_review') and a.get('capex_contribution')):
        status, message = 'zero_no_impact', 'Zero declarado — sem impacto no cálculo'
    elif decision=='components':
        status,message='documented_components','Componentes conciliados — contribuição parcial ao CAPEX'
    elif decision in {'exclude', 'covered', 'subtotal'}:
        status, message = 'outside_measure', 'Sem contribuição direta à soma do CAPEX'
    else:
        status, message = 'included', 'Valor utilizado no cálculo'
    a.update(economic_decision=economic,
             classification_status='pending' if economic == 'ambiguous' else 'classified',
             classification_message='Classificação pendente' if economic == 'ambiguous' else None,
             calculation_status=status, calculation_message=message,
             blocks_fcf=bool(blockers), blocking_issues=sorted(set(blockers)))
    # Um pai zerado com filhos incompatíveis não é um zero liberado.
    if a.get('declared_zero') and blockers and a.get('zero_treatment') == 'no_impact':
        a['zero_treatment'] = 'reconciliation_required'
    return a


def accounting_observations(accounts: list[dict]) -> list[dict]:
    """Observações não entram em issues, cobertura ou ranking."""
    return [{k: a.get(k) for k in ('code', 'description', 'raw_value', 'scale', 'currency',
                                  'value_brl', 'economic_decision', 'classification_message',
                                  'calculation_status', 'calculation_message', 'observation', 'reason')}
            for a in accounts if not a.get('blocks_fcf') and
            (a.get('calculation_status') == 'zero_no_impact' or a.get('observation'))]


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
    import re
    d = text(description)
    operating = any(w in d for w in _OPERATING_TERMS)
    disposal = any(w in d for w in ("VENDA", "ALIENAC", "BAIXA", "DESINVEST", "RECEBIMENTO"))
    acquisition = any(w in d for w in _ACQUISITION_TERMS) or ("INVESTIMENTO" in d and not disposal) or (operating and 'APLICAC' in d)
    if operating and acquisition and (disposal or "LIQUID" in d or "REDUCA" in d):
        return "ambiguous", _NET_CAPEX_REASON
    generic_investment_mix=operating and acquisition and bool(re.search(
        r'\bINVESTIMENTOS?\s*[,;]|(?:,| E | / )\s*(?:OUTROS? )?INVESTIMENTOS?\b',d))
    if generic_investment_mix:
        return 'ambiguous','Aquisição operacional agregada a investimentos não identificados exige abertura'
    non_cash=any(w in d for w in ('SEM EFEITO DE CAIXA','SEM EFEITO NO CAIXA','NAO CAIXA','SEM CAIXA'))
    if non_cash and (' E ' in d or ' COM ' in d) and acquisition:
        return 'ambiguous','Rubrica pode combinar aquisição de caixa e componente sem caixa; exige abertura'
    if non_cash:
        return 'exclude','Movimentação explicitamente sem caixa não é CAPEX de desembolso'
    if "ARREND" in d:
        # A palavra não informa a natureza dos outros objetos de uma rubrica.
        # Também protege equipamentos/ativos que não estejam no vocabulário de inclusão.
        isolated_payment=bool(re.match(r'^(?:PAGAMENT\w*|AMORTIZAC\w*|LIQUIDAC\w*) (?:DE |DO |DOS |DAS |DA )?(?:ARREND|PASSIVO|OBRIGAC)',d))
        mixed_payment=isolated_payment and ' E ' in d and any(classify(part)[0]!='exclude' for part in d.split(' E ')[1:])
        explicit_acquisition=any(w in d for w in ('AQUIS','ADICO','ADICA','COMPRA','INVESTIMENTO'))
        if operating or explicit_acquisition or mixed_payment or acquisition and not isolated_payment:
            return 'ambiguous','Rubrica de aquisição/ativo com arrendamento exige separar caixa operacional, passivo e não caixa'
        return 'exclude','Arrendamento isolado, sem aquisição operacional identificada; fora da medida principal'
    if not operating and any(w in d for w in ('CAIXA RESTRITO','RECOMPRA DE ACOES','AUMENTO DE CAPITAL EM','REDUCAO DE CAPITAL EM','ADIANTAMENTO PARA FUTURO AUMENTO DE CAPITAL')):
        return 'exclude','Descrição identifica transferência de caixa restrito ou movimento de capital societário, não aquisição operacional'
    # CPC03(R2),16(c)-(f),17(b),39/42: instrumentos, empréstimos, ações
    # próprias e obtenção de controle são naturezas distintas de aquisição
    # operacional de ativos. A localização sob6.02 não os torna CAPEX.
    # Novas equivalências só identificam natureza explícita; "investimentos",
    # "partes relacionadas" e "outros", isoladamente, continuam pendentes.
    explicit_financial = (bool(re.search(r'\b(?:MUTUOS?|FIDC|CDB)\b', d))
        or any(w in d for w in ('FUNDO DE INVESTIMENTO', 'FUNDOS DE INVESTIMENTO',
                               'ACOES EM TESOURARIA', 'ACOES PROPRIAS',
                               'APORTE DE CAPITAL SOCIAL', 'APORTES DE CAPITAL SOCIAL',
                               'INTEGRALIZACAO DE CAPITAL', 'INTEGRALIZACOES DE CAPITAL',
                               'CONTROLE DE EMPRESA', 'EMPRESAS ADQUIRIDAS',
                               'AQUISICAO DE EMPRES', 'AQUISICAO DE CONTROLAD',
                               'AQUISICOES DE CONTROLAD', 'AQUISICAO DE COLIGAD',
                               'AQUISICOES DE EMPRES', 'AQUISICAO DE NEGOC',
                               'AQUISICOES DE NEGOC', 'AQUISICAO DE INVESTID',
                               'AQUISICOES DE INVESTID', 'AQUISICAO DE SUBSIDIAR',
                               'AQUISICOES DE SUBSIDIAR')))
    # CPC03,39/42: caixa que acompanha aquisição/alienação de subsidiária
    # integra a operação societária, não compra de ativo operacional.
    if (not operating and re.fullmatch(
            r'CAIXA E EQUIVALENTES DE CAIXA DE SUBSIDIARIAS? (?:ADQUIRIDA|ALIENADA|INCORPORADA)S?', d)):
        return 'exclude', 'Caixa de operação societária, distinto do CAPEX operacional (CPC03,39/42)'
    # O caixa agregado de uma entidade pode conter aquisições operacionais.
    # "Participações", "controladas" e "coligadas" podem ser nomes/escopo;
    # não comprovam, sozinhos, investimento societário ou fluxo financeiro.
    entity_cash_aggregate=bool(re.search(
        r'\bCAIXA\b.*\b(?:PROVENIENT\w*|UTILIZAD\w*|GERAD\w*|CONSUMID\w*)\b',d))
    # A natureza deve qualificar o fluxo logo após o verbo, não ocorrer em
    # qualquer parte do nome da entidade ("Investimentos Imobilizados S.A.").
    explicit_cash_nature=bool(re.search(
        r'\b(?:PROVENIENTE|UTILIZAD[OA]|GERAD[OA]|CONSUMID[OA])\s+'
        r'(?:(?:NA|NO|NAS|NOS|EM|COM|PARA|DE|DA|DO|DAS|DOS)\s+)?'
        r'(?:(?:AQUISIC\w*|COMPRA\w*|ADICOES|VENDA\w*|ALIENAC\w*|PAGAMENT\w*|AMORTIZAC\w*)\s+(?:DE|DO|DA|DOS|DAS|EM)\b'
        r'|APLICACOES? FINANCEIRAS?\b|DIVIDEND\w*\b|JUROS\b|EMPRESTIM\w*\b|MUTUOS?\b)',d))
    if entity_cash_aggregate and not explicit_cash_nature:
        return 'ambiguous','Caixa agregado de entidade exige abertura de natureza; nome societário não comprova exclusão do CAPEX'
    financial = explicit_financial or any(w in d for w in ("RESGATE", "PARTICIPAC", "SOCIETAR", "DIVIDEND", "CONTROLAD", "COLIGAD", "AQUISICAO DE EMPRES", "COMBINACAO DE NEGOC", "EMPRESTIM", "DEPOSIT", "TITULOS", "JUROS", "FINANCEIR")) or ("APLICAC" in d and not operating)
    # Termos novos não podem excluir uma compra mista apenas porque o nome
    # do ativo ainda não integra a lista de inclusão automática do CAPEX.
    # "Mútuos (concessões)" é concessão de empréstimo; sem descrição de
    # aquisição de direito/ativo de concessão continua financeiro explícito.
    explicit_operating_mix = explicit_financial and acquisition and any(w in d for w in (
        'EQUIPAMENT', 'DIREITO DE CONCESS', 'DIREITOS DE CONCESS',
        'AQUISICAO DE CONCESSOES E', 'AQUISICOES DE CONCESSOES E',
        'MAQUIN', 'TERREN', 'IMOVE', 'PROPRIEDADES PARA INVESTIMENTO',
        'ATIVOS BIOLOG', 'ATIVO BIOLOG', 'PLANTIO', 'TRATOS', 'VEICUL',
        'PATENT', 'LICENCAS OPERACIONAIS'))
    # Um objeto genérico ("ativos") junto de mútuos/fundos não tem sua
    # natureza provada pelo outro componente. Instrumentos explicitamente
    # financeiros são removidos apenas desta guarda, nunca da conta-fonte.
    unidentified_asset = explicit_financial and acquisition and bool(re.search(
        r'\bATIVOS?\b', re.sub(r'\bATIVOS? FINANCEIROS?\b', '', d)))
    if financial and (operating or explicit_operating_mix or unidentified_asset) and (acquisition or explicit_financial):
        return "ambiguous", "Rubrica mistura aquisição operacional e investimento financeiro/societário"
    if financial:
        return "exclude", "Fluxo financeiro ou societário não é CAPEX operacional"
    if disposal:
        return "exclude", "Receita de alienação não é desembolso de aquisição"
    if operating and acquisition:
        return "include", "Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC"
    return "ambiguous", "Descrição não permite determinar CAPEX operacional de caixa"


def analyze_cashflow(frame: pd.DataFrame, review: dict | None = None) -> dict:
    result = {"fco": None, "capex": None, "fcf": None, "period": None, "accounts": [], "issues": [], "warnings": [], "observations": []}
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
            override=(review or {}).get('accounts',{}).get(code)
            if override:
                if not validate_account_review(override,row,review) or not override.get('documentary_conflict'):
                    result['issues'].append('revisao_contabil_invalida:'+code)
                else:
                    result['issues'].append('fco_conflito_documental:'+code)
                    audit.update(reason=override['reason'],review_source=override['source'],review=override,
                                 documentary_conflict=override['counterevidence'])
        elif code == "6.02":
            audit.update(decision="subtotal", reason="Investimento total não é CAPEX; não utilizado na soma")
        elif code.startswith("6.03"):
            audit.update(decision="exclude", reason="Arrendamento não incorporado automaticamente")
        else:
            decision, reason = classify(row["DS_CONTA"])
            audit.update(decision=decision, reason=reason)
            override = (review or {}).get("accounts", {}).get(code)
            if override:
                if not validate_account_review(override,row,review):
                    result["issues"].append(f"revisao_contabil_invalida:{code}")
                else:
                    audit.update(decision=override["decision"], reason=override["reason"], review_source=override["source"], review=override)
                    if override['decision']=='components':
                        from .cash_components import component_breakdown
                        audit['component_review']=component_breakdown(override,row,review)
        audit['economic_decision'] = audit['decision']
        records.append(audit)
    capex_rows = [r for r in records if r["code"].startswith("6.02.")]
    by_code = {r["code"]: r for r in capex_rows}
    for r in capex_rows:
        descendants = [d for d in capex_rows if d["code"].startswith(r["code"] + ".")]
        if r['decision']=='components' and descendants:
            result['issues'].append('capex_hierarquia_componentes_sobrepostos:'+r['code'])
            r['hierarchy_invalid']=True
        parents = [p for p in capex_rows if r["code"].startswith(p["code"] + ".") and p["decision"] == "include"]
        if descendants and r["decision"] == "include":
            immediate = [d for d in descendants if d["code"].count(".") == r["code"].count(".") + 1]
            incompatible = any((by_code[d["code"]]["decision"] not in {"include", "covered"} and d["value_brl"] != 0)
                               or (d['decision']=='components' and d['component_review']['capex_contribution']!=0) for d in descendants)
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
        elif descendants and r["decision"] not in {"include","components"}:
            immediate = [d for d in descendants if d["code"].count(".") == r["code"].count(".") + 1]
            values = [d["value_brl"] for d in immediate]
            if r["decision"] == "ambiguous" and values and r["value_brl"] is not None and all(v is not None for v in values):
                if abs(sum(values) - r["value_brl"]) > 1:
                    result["issues"].append(f"capex_hierarquia_inconsistente:{r['code']}")
                    r['hierarchy_invalid']=True
            r.update(decision="subtotal", reason="Conta-pai detalhada em descendentes; avaliam-se as contas detalhadas")
    included = [r for r in capex_rows if r['decision']=='include' or
                r['decision']=='components' and any(c['decision']=='include' for c in r['component_review']['components'])]
    for r in capex_rows:
        descendants = [d for d in capex_rows if d['code'].startswith(r['code'] + '.')]
        leaves = [d for d in descendants if not any(x['code'].startswith(d['code'] + '.') for x in descendants)]
        disposal_words = ('VENDA', 'ALIENAC', 'BAIXA', 'DESINVEST', 'RECEBIMENTO')
        # Virar subtotal não resolve a ambiguidade econômica. Uma filha
        # genérica zero não abre os desembolsos e recebimentos brutos.
        gross_opening = (bool(leaves)
                         and all(d['economic_decision'] in {'include', 'exclude'} and d['value_brl'] is not None for d in leaves)
                         and any(d['economic_decision'] == 'include' for d in leaves)
                         and any(d['economic_decision'] == 'exclude' and any(w in text(d['description']) for w in disposal_words) for d in leaves)
                         and r['value_brl'] is not None and abs(sum(d['value_brl'] for d in leaves) - r['value_brl']) <= 1)
        unresolved_net_zero=(r['economic_decision']=='ambiguous' and r['value_brl']==0 and
                             classify(r['description'])[1]==_NET_CAPEX_REASON and
                             any(w in text(r['description']) for w in disposal_words) and not gross_opening)
        if unresolved_net_zero:
            result['issues'].append('capex_zero_liquido_sem_abertura:'+r['code'])
            r.update(zero_treatment='gross_components_required',capex_contribution=None,
                     observation='Zero líquido de aquisições e alienações não comprova desembolso bruto zero; exige abertura dos componentes.')
        elif r.get('declared_zero') and r.get('component_review',{}).get('capex_contribution'):
            r.update(zero_treatment='documented_gross_components',observation='Saldo agregado zero com desembolso bruto comprovado nos componentes; há contribuição ao CAPEX.')
        elif r.get('declared_zero'):
            r.update(zero_treatment='no_impact',observation='Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada.')
        if not unresolved_net_zero:
            r['capex_contribution']=(None if r.get('hierarchy_invalid') else r['component_review']['capex_contribution'] if r['decision']=='components' else abs(r['value_brl']) if r['decision']=='include' and r['value_brl'] is not None
                                     else 0 if r['decision'] in {'exclude','covered','subtotal'} or (r['decision']=='ambiguous' and r['value_brl']==0) else None)
        if r['value_brl'] is None and r['decision']=='exclude':
            r['observation']='Valor ausente ou inválido preservado; fluxo explicitamente alheio ao CAPEX definido, sem contribuição à soma.'
        if r.get('hierarchy_invalid'):
            r['observation']='Detalhamento incompatível ou com compensação de sinais; o subtotal não comprova o CAPEX bruto.'
        if r["decision"] == "ambiguous" and r["value_brl"] != 0:
            result["issues"].append("capex_ambiguo:" + r["code"])
        if r["decision"] in {"include", "components", "ambiguous"} and r["value_brl"] is None:
            result["issues"].append("capex_" + r.get("normalization_issue", "valor_ausente") + ":" + r["code"])
    if not included:
        investing_total = next((r for r in records if r['code'] == '6.02'), None)
        # Não é preciso resolver a natureza de cada zero para somar zeros.
        # Exige detalhe presente e subtotal reconciliado; não infere zero de
        # ausência, de um subtotal isolado ou de aquisições/alienações líquidas.
        # Aplicabilidade/conteúdo da DFC continuam validados em statements.py.
        zero_detail = (bool(capex_rows) and investing_total is not None
                       and investing_total['value_brl'] == 0
                       and all(r['value_brl'] == 0 for r in capex_rows)
                       and not any(i.startswith(('capex_', 'revisao_contabil_')) for i in result['issues']))
        explicit_operating_zero=any(r['declared_zero'] and r['decision']!='components' and any(w in text(r['description']) for w in _OPERATING_TERMS)
            and any(w in text(r['description']) for w in _ACQUISITION_TERMS)
            and not any(w in text(r['description']) for w in ('VENDA','ALIENAC','BAIXA','DESINVEST','RECEBIMENTO','LIQUID')) for r in capex_rows)
        resolved_remainder=bool(capex_rows) and all(r['decision'] in {'exclude','covered','subtotal'} or r['declared_zero'] for r in capex_rows)
        explicit_zero_basis=explicit_operating_zero and resolved_remainder and not any(i.startswith(('capex_','revisao_contabil_')) for i in result['issues'])
        if explicit_zero_basis:
            result['capex']=0
            result['zero_capex_basis']={'rule':'explicit_operating_acquisition_declared_zero',
                'detail_codes':[r['code'] for r in capex_rows if r['declared_zero']],
                'reason':'Aquisição operacional explicitamente identificada declara zero; todas as demais rubricas estão resolvidas fora do CAPEX ou zeradas. A dúvida econômica do zero permanece registrada, sem inventar classificação nem exigir subtotal de investimento zero.'}
        elif zero_detail:
            result['capex'] = 0
            result['zero_capex_basis'] = {
                'rule': 'disclosed_zero_investing_detail_reconciled',
                'subtotal_code': '6.02', 'subtotal_brl': 0,
                'detail_codes': [r['code'] for r in capex_rows],
                'reason': 'Subtotal e todas as rubricas detalhadas de investimento declaram zero na precisão da fonte; nenhuma classificação foi convertida em exclusão. A validade da demonstração é verificada separadamente.'}
        else:
            result["issues"].append("capex_nao_identificado")
    elif all(r["value_brl"] is not None for r in included):
        included_values=[value for r in included for value in (
            [c['value_brl'] for c in r['component_review']['components'] if c['decision']=='include']
            if r['decision']=='components' else [r['value_brl']])]
        signs = {1 if value > 0 else -1 for value in included_values if value != 0}
        if len(signs) > 1:
            result["issues"].append("capex_conflito_de_sinal")
        else:
            result["capex"] = sum(r['capex_contribution'] for r in included if r['capex_contribution'] is not None)
            if not math.isfinite(result['capex']):
                result['capex']=None
                result['issues'].append('fluxo_nao_finito')
            if 1 in signs:
                result["warnings"].append("capex_fonte_positivo_tratado_como_desembolso")
    if any(r.get('hierarchy_invalid') for r in capex_rows):result['capex']=None
    if result["fco"] is None and not any(i.startswith("fco_") for i in result["issues"]):
        result["issues"].append("fco_601_ausente")
    if not result["issues"] and result["fco"] is not None and result["capex"] is not None:
        value = result["fco"] - result["capex"]
        if math.isfinite(value) and math.isfinite(result["capex"]):
            result["fcf"] = value
        else:
            result["capex"] = None
            result["issues"].append("fluxo_nao_finito")
    result["accounts"] = [account_audit(r, result['issues']) for r in records]
    result['observations'] = accounting_observations(result['accounts'])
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
