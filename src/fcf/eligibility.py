"""Elegibilidade temporal, separada da disponibilidade dos componentes do yield.

Nenhum registro é removido do universo. Um cadastro ativo não prova negociação;
um ticker ausente/rejeitado não prova ausência de ações. Evidência negativa tem
de estar vinculada à data examinada. O cadastro atual não exclui o passado.
"""
from .normalization import text, number
from datetime import date
import math

POLICY = 'equity-ranking-temporal-v2'


def activity_scope(sector):
    """Política de comparabilidade por atividade CVM, sem lista de tickers.

    Holdings operacionais com ramo explícito continuam no escopo. Holdings
    genéricas não comprovam natureza não financeira e exigem revisão.
    """
    value = text(sector or '')
    financial = ('BANCOS', 'BANCO ', 'SEGURADOR', 'CORRETORA', 'PREVID',
                 'INTERMEDIACAO FINANCEIRA', 'SERVICOS FINANCEIROS',
                 'CREDITO, FINANCIAMENTO', 'ARRENDAMENTO MERCANTIL',
                 'CREDITO IMOBILIARIO', 'SECURITIZACAO', 'FACTORING', 'BOLSAS DE VALORES')
    if any(term in value for term in financial):
        state, reason = 'out_of_scope', 'financial_activity_out_of_scope'
    elif (not value or 'SEM SETOR PRINCIPAL' in value or value in {'NAO INFORMADO', 'NAO INFORMADO NA FONTE',
                                 'HOLDING', 'HOLDINGS', 'EMP. ADM. PART.', 'PARTICIPACOES'}):
        state, reason = 'review', 'activity_scope_not_proven'
    else:
        state, reason = 'in_scope', 'documented_nonfinancial_sector'
    return {'policy': 'operating-fcf-sector-v1', 'state': state, 'reason': reason,
            'sector': sector, 'basis': 'SETOR_ATIV do cadastro CVM preservado; não inferido pelo ticker'}


def _compatible_quote(share, target):
    try:
        value=number(share.get('price'))
        gap=(date.fromisoformat(target)-date.fromisoformat(share.get('price_date',''))).days
        return (math.isfinite(value) and value>0 and 0<=gap<=7 and share.get('currency')=='BRL'
                and share.get('adjusted') is False and bool(share.get('price_source'))
                and bool(share.get('identity_source')) and bool(share.get('ticker'))
                and not share.get('identity_conflict'))
    except (ValueError,TypeError):
        return False


def _quote_context_ok(market):
    context=market.get('input_context',{})
    return not (context.get('document_match') is False or context.get('reference_match') is False
                or any(i in {'evidencia_mercado_outro_documento','quantidade_data_incompativel'} for i in market.get('issues',[])))


def trading_assessment(bundle, doc, target, market=None):
    company, cvm = doc['CNPJ_CIA'], str(doc['CD_CVM']).zfill(6)
    from .market_batch import assets_at
    assets = assets_at(bundle,doc,target)
    coverage = [r for r in bundle.get('issuer_coverage', {}).get(target[:4], [])
                if r.get('cnpj') == company and str(r.get('cvm', '')).zfill(6) == cvm]
    evidence = [{'source': a.get('source'), 'source_reference': a.get('source_reference'),
                 'valid_from': a.get('valid_from'), 'valid_to': a.get('valid_to'),
                 'ticker': a.get('ticker'), 'ticker_original': a.get('ticker_original'),
                 'sha256': a.get('identity_sha256'), 'location': a.get('location')} for a in assets]
    if assets and not any(a.get('identity_conflict') for a in assets):
        status = 'equity_identified'
    elif assets:
        status = 'identity_conflict'
    else:
        def active(i):
            return (not i.get('start') or i['start'] <= target) and (not i.get('end') or target <= i['end'])
        statuses = {r.get('status') for r in coverage}
        evidence = coverage
        if len(statuses) > 1:
            status = 'coverage_conflict'
        elif coverage:
            eq = [i for r in coverage for i in r.get('equity_intervals', [])]
            units = [i for r in coverage for i in r.get('unit_intervals', [])]
            if any(active(i) for i in eq) or 'equity_declared' in statuses and not eq:
                status = 'equity_declared_unresolved'
            elif any(active(i) for i in units) or 'unit_only' in statuses and not units:
                status = 'unit_only'
            elif eq or units:
                ended = all(i.get('end') and i['end'] < target for i in eq + units)
                status = 'trading_ended' if ended else 'trading_not_started' if all(i.get('start', '') > target for i in eq + units) else 'identity_unresolved'
            else:
                status = 'no_equity_declared'
        else:
            status = 'coverage_missing'
        # Uma revisão documental com identidade por classe e cotação da época
        # também pode provar negociação histórica, sem inventar ticker no FCA.
        if status in {'coverage_missing', 'equity_declared_unresolved'} and market and _quote_context_ok(market):
            classes = market.get('classes', [])
            proof = [c for c in classes if _compatible_quote(c,target)]
            if proof and market.get('checks', {}).get('identity'):
                status = 'equity_identified'
                evidence = evidence + [{'source': c['identity_source'], 'ticker': c['ticker'],
                    'price_source': c['price_source'], 'price_date': c['price_date'],
                    'basis': 'documented_identity_and_compatible_quote'} for c in proof]
    return {'status': status, 'target_date': target, 'evidence': evidence,
            'scope': 'Ações B3 individuais; ausência no parser não comprova ausência de mercado.'}


def registry_assessment(records, target, source=None):
    source = source or {}
    fields = ('SIT', 'DT_INI_SIT', 'DT_CANCEL', 'DT_REG', 'CATEG_REG', 'DT_INI_CATEG')
    unique = {tuple(r.get(k, '') for k in fields) for r in records}
    evidence = [dict(zip(fields, values)) for values in sorted(unique)]
    state = 'unknown'
    if len(unique) > 1:
        state = 'conflict'
    elif evidence:
        r = evidence[0]
        situation = text(r['SIT'])
        begin, cancellation = r['DT_INI_SIT'], r['DT_CANCEL']
        if cancellation and cancellation <= target:
            state = 'cancelled'
        elif cancellation and target < cancellation:
            state = 'historical_state_unknown'
        elif begin and begin <= target:
            state = 'active' if situation == 'ATIVO' else 'suspended' if 'SUSP' in situation else 'cancelled' if 'CANCEL' in situation else 'unknown'
        elif begin and target < begin or cancellation and target < cancellation:
            state = 'historical_state_unknown'
    return {'state': state, 'target_date': target, 'records': evidence,
            'source': source.get('url'), 'sha256': source.get('sha256'),
            'collected_at': source.get('retrieved_at'), 'checked_at': source.get('checked_at'),
            'note': 'A situação corrente só se aplica a partir de sua data efetiva; não reconstrói estados anteriores.'}


def assess_eligibility(bundle, doc, registry_records, market, scenario, target, registry_source=None):
    quotes = sorted({c.get('price_date') for c in market.get('classes', []) if c.get('price_date')})
    effective = quotes[-1] if scenario == 'latest' and quotes else target
    trading = trading_assessment(bundle, doc, effective, market)
    registry = registry_assessment(registry_records, effective, registry_source)
    status, reg = trading['status'], registry['state']
    if reg in {'cancelled', 'suspended'}:
        state, reason = 'ineligible', 'registry_' + reg + '_at_target'
    elif status in {'trading_ended', 'trading_not_started', 'no_equity_declared'}:
        state, reason = 'ineligible', status
    elif status != 'equity_identified':
        state, reason = 'review', status
    elif reg == 'active':
        state, reason = 'eligible', 'active_registry_and_documented_equity'
    else:
        state, reason = 'review', 'registry_state_not_proven_at_target'
    sectors = {r.get('SETOR_ATIV') for r in registry_records if r.get('SETOR_ATIV')}
    scope = activity_scope(next(iter(sectors)) if len(sectors) == 1 else None)
    if scope['state'] == 'out_of_scope':
        state, reason = 'ineligible', scope['reason']
    elif state == 'eligible' and scope['state'] == 'review':
        state, reason = 'review', scope['reason']
    return {'policy': POLICY, 'state': state, 'eligible': state == 'eligible', 'reason': reason,
            'scenario': scenario, 'requested_date': target, 'assessment_date': effective,
            'trading': trading, 'registry': registry, 'activity_scope': scope,
            'criteria': ['identidade documental de ação B3 na data', 'situação cadastral pertinente à data',
                         'cotação não substitui prova de situação cadastral na data',
                         'atividade não financeira documentada; holdings operacionais com ramo explícito admitidas'],
            'financial_requirements_separate': True}
