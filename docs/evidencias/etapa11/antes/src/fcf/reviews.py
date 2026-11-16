"""Revisões vinculadas à identidade e aos fatos originais, com prazo de revalidação."""
from datetime import date


def review_matches(review, doc, statement):
    return (review.get('document_id')==doc['ID_DOC'] and review.get('cnpj')==doc['CNPJ_CIA'] and
            review.get('reference')==doc['DT_REFER'] and str(review.get('version'))==doc['VERSAO'] and review.get('statement')==statement)


def validate_account_review(override, row, review=None):
    from .normalization import number
    if not isinstance(override,dict) or not isinstance(row,dict):return False
    try:
        valid = (override.get('decision') in {'include','exclude','ambiguous','components'} and
                bool(override.get('source') and override.get('location') and override.get('reason')) and
                override.get('description')==row['DS_CONTA'] and
                number(override.get('raw_value'))==number(row['VL_CONTA']) and
                override.get('scale')==row['ESCALA_MOEDA'] and override.get('currency')==row['MOEDA'] and
                date.fromisoformat(override.get('valid_until',''))>=date.today())
        if valid and override.get('decision')=='components':
            from .cash_components import component_breakdown
            component_breakdown(override,row,review)
        if valid and override.get('documentary_conflict'):
            valid=validate_value_conflict(override,row,review)
        return valid
    except (ValueError,TypeError,KeyError):return False


def validate_value_conflict(override,row,review):
    """Contraprova anual de mesmo escopo; diferença preservada sem tolerância."""
    from .normalization import cnpj,money
    import re
    if not review or override.get('decision')!='ambiguous' or not isinstance(override.get('counterevidence'),list) or not override['counterevidence']:
        return False
    expected='consolidated' if review['statement'].endswith('_con') else 'individual'
    for source in override['counterevidence']:
        if not isinstance(source,dict):return False
        if (source.get('cnpj')!=cnpj(row['CNPJ_CIA']) or source.get('reference')!=row['DT_REFER']
                or source.get('period_start')!=row['DT_INI_EXERC'] or source.get('period_end')!=row['DT_FIM_EXERC']
                or source.get('scope')!=expected or source.get('scale')!=row['ESCALA_MOEDA'] or source.get('currency')!=row['MOEDA']
                or not source.get('file') or not str(source.get('url','')).startswith('https://')
                or not source.get('location') or not re.fullmatch('[0-9a-f]{64}',str(source.get('sha256','')))):
            return False
        value=money({'VL_CONTA':source.get('raw_value'),'ESCALA_MOEDA':source['scale'],'MOEDA':source['currency']})
        if value==money(row):return False
    return True
