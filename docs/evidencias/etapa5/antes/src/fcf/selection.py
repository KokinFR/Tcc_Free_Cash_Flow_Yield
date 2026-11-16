from __future__ import annotations

import pandas as pd

from .normalization import cnpj, text

IDENTITY = ["CNPJ_CIA", "DT_REFER", "VERSAO"]


def select_documents(index: pd.DataFrame, as_of: str, reference_year: int | None = None) -> list[dict]:
    required = {"CNPJ_CIA", "CD_CVM", "DT_REFER", "VERSAO", "ID_DOC", "DT_RECEB", "CATEG_DOC"}
    if not required.issubset(index.columns):
        raise ValueError(f"indice_sem_colunas: {sorted(required - set(index.columns))}")
    d = index.copy()
    d = d[d.CATEG_DOC.map(text).eq("DFP")].copy()
    d["CNPJ_CIA"] = d.CNPJ_CIA.map(cnpj)
    d["_received"] = pd.to_datetime(d.DT_RECEB, errors="raise")
    d["_reference"] = pd.to_datetime(d.DT_REFER, errors="raise")
    d["_version"] = pd.to_numeric(d.VERSAO, errors="raise")
    d["_id"] = pd.to_numeric(d.ID_DOC, errors="raise")
    cutoff = pd.Timestamp(as_of).normalize() + pd.Timedelta(days=1)
    d = d[(d._received < cutoff) & (d._reference < cutoff)]
    if reference_year is not None:
        d = d[d._reference.dt.year.eq(reference_year)]
    result = []
    # Um mesmo CNPJ pode receber novo registro CVM ao longo dos anos.
    # O código da entrega é preservado na junção, sem duplicar a pessoa jurídica.
    for _, company in d.groupby("CNPJ_CIA", sort=True):
        newest = company[company._received.eq(company._received.max())]
        issues = []
        # A fonte tem resolução diária. ID não prova ordem intradiária entre exercícios.
        if newest.DT_REFER.nunique() > 1:
            issues.append("entregas_mesmo_dia_referencias_distintas")
        row = newest.sort_values(["_version", "_id"]).iloc[-1]
        if len(company[(company.DT_REFER == row.DT_REFER) & (company.VERSAO == row.VERSAO)].ID_DOC.unique()) != 1:
            issues.append("identidade_documental_ambigua")
        doc = {k: str(v) for k, v in row.items() if not k.startswith("_")}
        doc["selection_issues"] = issues
        doc["cvm_codes_observed"] = sorted(company.CD_CVM.unique().tolist())
        doc["exercise"] = str(row.DT_REFER)[:4]
        doc["older_reference_restatement"] = row._reference < company._reference.max()
        result.append(doc)
    return result


def match_document(frame: pd.DataFrame, doc: dict) -> pd.DataFrame:
    """Nunca substitui a versão selecionada pela que estiver disponível."""
    if frame.empty:
        return frame
    mask = frame.CNPJ_CIA.map(cnpj).eq(doc["CNPJ_CIA"])
    mask &= frame.DT_REFER.eq(doc["DT_REFER"])
    mask &= pd.to_numeric(frame.VERSAO, errors="raise").eq(int(doc["VERSAO"]))
    if "CD_CVM" in frame:
        mask &= frame.CD_CVM.astype(str).str.zfill(6).eq(doc["CD_CVM"].zfill(6))
    return frame[mask].copy()
