"""Aplicabilidade documental é diferente de existência de linhas no CSV."""
from __future__ import annotations
from datetime import date
import pandas as pd
from .normalization import text


def content_state(frame):
    if frame is None or frame.empty:
        return "absent"
    rows=frame[frame.ORDEM_EXERC.map(text).eq("ULTIMO")] if "ORDEM_EXERC" in frame else frame
    if rows.empty:
        return "absent"
    values=pd.to_numeric(rows.VL_CONTA,errors="coerce")
    if values.isna().any():
        return "invalid"
    return "populated" if values.ne(0).any() else "zero_only"


def select_statement(tables, bpa, doc, review=None):
    states={k:content_state(v) for k,v in tables.items()}
    states['BPA_con']=content_state(bpa)
    result={'chosen':None,'issues':[],'warnings':[], 'states':states,'evidence':review}
    useful_con=any(states.get(k)=="populated" for k in ('BPA_con','DFC_MI_con','DFC_MD_con'))
    con_present=any(states.get(k) not in {None,'absent'} for k in ('BPA_con','DFC_MI_con','DFC_MD_con'))
    # Aprovação explícita precisa vigorar para esta identidade, sem regra por nome/maior fluxo.
    try:valid_until=date.fromisoformat((review or {}).get('valid_until',''))>=date.today()
    except (TypeError,ValueError):valid_until=False
    verified=bool(review and all(str(review.get(k))==str(doc.get(v)) for k,v in
        [('cnpj','CNPJ_CIA'),('reference','DT_REFER'),('version','VERSAO'),('document_id','ID_DOC')])
        and review.get('source') and review.get('location') and review.get('reason')
        and valid_until)
    applicable=review.get('scope') if verified else ('con' if useful_con else 'ind' if not con_present else None)
    if review and not verified:
        result['issues'].append('revisao_demonstracao_invalida_ou_expirada')
    if applicable is None:
        result['issues'].append('consolidado_sem_conteudo_aplicabilidade_nao_comprovada')
        return result
    if applicable not in {'con','ind'}:
        result['issues'].append('escopo_demonstracao_invalido');return result
    if applicable=='ind' and con_present and not verified:
        result['issues'].append('individual_pertinencia_nao_comprovada');return result
    for method in ('MI','MD'):
        key=f'DFC_{method}_{applicable}'
        state=states.get(key,'absent')
        if state=='populated' or (state=='zero_only' and verified and review.get('zero_validated') is True):
            result['chosen']=key
            if applicable=='ind':result['warnings'].append('individual_pertinente_por_evidencia' if verified else 'individual_sem_quadro_consolidado_no_documento')
            return result
    result['issues'].append('dfc_consolidada_incompleta' if applicable=='con' else 'dfc_individual_incompleta')
    if any(states.get(f'DFC_{m}_{applicable}')=='zero_only' for m in ('MI','MD')):
        result['issues'].append('dfc_integralmente_zerada_exige_comprovacao')
    return result
