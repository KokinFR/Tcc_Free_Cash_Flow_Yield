import math


def yield_percent(fcf, market_cap):
    if fcf is None or market_cap is None:
        return None
    if not math.isfinite(fcf) or not math.isfinite(market_cap) or market_cap <= 0:
        return None
    value = 100 * fcf / market_cap
    return value if math.isfinite(value) else None


def ranking(companies):
    complete = [c for c in companies if c["yield_percent"] is not None and math.isfinite(c["yield_percent"]) and not c["issues"] and c.get('eligibility',{}).get('eligible',True)]
    return sorted(complete, key=lambda c: (-c["yield_percent"], c["cnpj"]))
