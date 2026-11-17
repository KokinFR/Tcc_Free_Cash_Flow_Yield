"""Revisões vinculadas à identidade e aos fatos originais, com prazo de revalidação."""
from datetime import date


def review_source_integrity(accounts, root):
    """Verifica os bytes de fontes físicas explicitamente consumidas.

    Um hash escrito em uma revisão não prova que o arquivo está disponível.
    Revisões legadas apenas por URL continuam identificadas como tal.
    """
    import hashlib
    import re
    checks, cache = [], {}
    for account in accounts:
        review = account.get('review') or {}
        name = review.get('source_file')
        if not name:
            continue
        sha = review.get('source_sha256')
        path = (root / name).resolve()
        if not path.is_relative_to(root.resolve()):
            state = 'outside_workspace'
        elif not path.is_file():
            state = 'missing'
        elif not re.fullmatch('[0-9a-f]{64}', str(sha)):
            state = 'invalid_hash'
        else:
            if path not in cache:
                cache[path] = hashlib.sha256(path.read_bytes()).hexdigest()
            state = 'verified' if cache[path] == sha else 'hash_mismatch'
        checks.append({'account': account['code'], 'file': name, 'expected_sha256': sha,
                       'state': state, 'actual_sha256': cache.get(path)})
    return checks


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
