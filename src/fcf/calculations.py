import math

from .eligibility import activity_scope


def finite_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def yield_percent(fcf, market_cap):
    if fcf is None or market_cap is None:
        return None
    if not finite_number(fcf) or not finite_number(market_cap) or market_cap <= 0:
        return None
    value = (fcf / market_cap) * 100
    return value if math.isfinite(value) else None


def is_rankable(company):
    """Gate único para pipeline e leitura pública, inclusive runs legados.

    Ausência de validação nunca equivale a aprovação. Não modifica o histórico.
    """
    flow = company.get('flow') or {}
    market = company.get('market') or {}
    eligibility = company.get('eligibility') or {}
    checks = market.get('checks') or {}
    if (company.get('status') != 'calculado' or company.get('issues')
            or flow.get('status') != 'validated' or flow.get('issues') or market.get('issues')
            or eligibility.get('state') != 'eligible' or eligibility.get('eligible') is not True
            or eligibility.get('registry', {}).get('state') != 'active'
            or activity_scope(company.get('sector'))['state'] != 'in_scope'
            or (company.get('document') or {}).get('selection_issues')
            or (company.get('statement_assessment') or {}).get('issues')
            or (company.get('blockers') or {}).get('causes')
            or market.get('valuation_state') != 'complete'
            or not all(checks.get(k) is True for k in
                       ('identity', 'quantities', 'scale', 'prices', 'events', 'capital_date'))):
        return False
    fco, capex, fcf = (flow.get(k) for k in ('fco', 'capex', 'fcf'))
    cap, value = market.get('market_cap'), company.get('yield_percent')
    expected = yield_percent(fcf, cap)
    return (all(finite_number(v) for v in (fco, capex, fcf, cap, value, expected))
            and capex >= 0 and cap > 0
            and math.isclose(fcf, fco - capex, rel_tol=1e-12, abs_tol=1e-6)
            and math.isclose(value, expected, rel_tol=1e-12, abs_tol=1e-10))


def ranking(companies):
    complete = [c for c in companies if is_rankable(c)]
    return sorted(complete, key=lambda c: (-c["yield_percent"], c["cnpj"]))
