from __future__ import annotations

import math
import re
import unicodedata
from decimal import Decimal, InvalidOperation


def text(value) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", str(value)) if not unicodedata.combining(c)).upper().strip()


def cnpj(value) -> str:
    return re.sub(r"\D", "", str(value)).zfill(14)


def number(value) -> float:
    """CSV CVM usa ponto decimal, nunca concatena texto nem recupera por regex."""
    if value is None or str(value).strip() == "":
        raise ValueError("valor_ausente")
    try:
        result = float(Decimal(str(value).strip()))
    except (InvalidOperation, ValueError):
        raise ValueError("valor_nao_numerico") from None
    if not math.isfinite(result):
        raise ValueError("valor_nao_finito")
    return result


def money(row: dict) -> float:
    scales = {"UNIDADE": 1, "UNIDADES": 1, "MIL": 1000, "MILHAO": 1_000_000, "MILHOES": 1_000_000}
    scale = text(row.get("ESCALA_MOEDA", ""))
    if scale not in scales:
        raise ValueError("escala_monetaria_desconhecida")
    if text(row.get("MOEDA", "")) not in {"REAL", "REAIS", "BRL"}:
        raise ValueError("moeda_nao_brl")
    value = number(row.get("VL_CONTA")) * scales[scale]
    if not math.isfinite(value):
        raise ValueError("valor_nao_finito")
    return value
