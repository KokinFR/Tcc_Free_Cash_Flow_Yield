"""Aplicabilidade documental é diferente de existência de linhas no CSV."""
from __future__ import annotations
from datetime import date
import pandas as pd
from .normalization import text


def content_profile(frame):
    if frame is None or frame.empty:
        return {'state':'absent','invalid_values':0,'finite_values':0}
    rows=frame[frame.ORDEM_EXERC.map(text).eq("ULTIMO")] if "ORDEM_EXERC" in frame else frame
    if rows.empty:
        return {'state':'absent','invalid_values':0,'finite_values':0}
    values=pd.to_numeric(rows.VL_CONTA,errors="coerce")
    finite=values.notna() & ~values.isin([float('inf'),float('-inf')])
    invalid=int((~finite).sum())
    # Conteúdo útil e completude são requisitos distintos. Uma rubrica ausente
    # não descarta a DFC inteira antes de sua necessidade econômica ser avaliada.
    # O analisador conserva null em FCO/CAPEX necessário e impede soma incompleta.
    state='populated' if values[finite].ne(0).any() else 'invalid' if invalid else 'zero_only'
    return {'state':state,'invalid_values':invalid,'finite_values':int(finite.sum())}


def content_state(frame):
    return content_profile(frame)['state']


def select_statement(tables, bpa, doc, review=None):
    profiles={k:content_profile(v) for k,v in tables.items()}
    profiles['BPA_con']=content_profile(bpa)
    states={k:v['state'] for k,v in profiles.items()}
    result={'chosen':None,'issues':[],'warnings':[], 'states':states,'evidence':review,
            'invalid_value_counts':{k:v['invalid_values'] for k,v in profiles.items()}}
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
        zero_proved=bool(verified and review.get('zero_validated') is True and
                         state in {'zero_only','invalid'} and profiles[key]['finite_values']>0)
        if state=='populated' or zero_proved:
            result['chosen']=key
            if result['invalid_value_counts'].get(key):result['warnings'].append('dfc_valores_invalidos_avaliados_por_conta')
            if applicable=='ind':result['warnings'].append('individual_pertinente_por_evidencia' if verified else 'individual_sem_quadro_consolidado_no_documento')
            return result
    result['issues'].append('dfc_consolidada_incompleta' if applicable=='con' else 'dfc_individual_incompleta')
    if any(states.get(f'DFC_{m}_{applicable}')=='zero_only' for m in ('MI','MD')):
        result['issues'].append('dfc_integralmente_zerada_exige_comprovacao')
    return result
