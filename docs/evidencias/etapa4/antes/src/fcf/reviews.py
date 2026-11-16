"""Revisões vinculadas à identidade e aos fatos originais, com prazo de revalidação."""
from datetime import date


def review_matches(review, doc, statement):
    return (review.get('document_id')==doc['ID_DOC'] and review.get('cnpj')==doc['CNPJ_CIA'] and
            review.get('reference')==doc['DT_REFER'] and str(review.get('version'))==doc['VERSAO'] and review.get('statement')==statement)


def validate_account_review(override, row):
    from .normalization import number
    try:
        return (override.get('decision') in {'include','exclude','ambiguous'} and
                bool(override.get('source') and override.get('location') and override.get('reason')) and
                override.get('description')==row['DS_CONTA'] and
                number(override.get('raw_value'))==number(row['VL_CONTA']) and
                override.get('scale')==row['ESCALA_MOEDA'] and override.get('currency')==row['MOEDA'] and
                date.fromisoformat(override.get('valid_until',''))>=date.today())
    except (ValueError,TypeError):return False
