"""Auditoria de datas da cotação; não certifica calendário nem altera capital."""
from collections import Counter
from datetime import date,datetime,timezone
from zoneinfo import ZoneInfo

LOCAL_ZONE='America/Sao_Paulo'


def _instant(value):
    try:
        result=datetime.fromisoformat(value)
        return result if result.tzinfo is not None else None
    except (TypeError,ValueError):return None


def market_date_audit(companies,bundle,requested_date,run_started_at,provider='cached'):
    """Mantém pedido, execução, pregão efetivo e coleta como quatro fatos.

    Uma consulta de subset não torna as outras cotações atuais. Dia anterior
    pode ser o último negociado, mas não é certificado como tal sem calendário
    e evidência pertinente. O modo cached é declarado mesmo com snapshot novo.
    """
    date.fromisoformat(requested_date)
    instant=_instant(run_started_at)
    local=instant.astimezone(ZoneInfo(LOCAL_ZONE)) if instant else None
    report=bundle.get('yfinance_collection',{})
    symbols=set(report.get('requested_symbols_list',[]))
    if not symbols:
        symbols={str(a.get('symbol','')).removesuffix('.SA') for a in report.get('attempts',[])}
    attempts={str(a.get('symbol','')).removesuffix('.SA'):a for a in report.get('attempts',[])}
    rows=[];no_quote_needed=0;company_count=0;without_classes=0
    for company in companies:
        company_count+=1
        market=company.get('market',{})
        if not market.get('classes'):without_classes+=1
        for share in market.get('classes',[]):
            if share.get('outstanding_exact')=='0' or share.get('outstanding') in {0,'0'}:
                no_quote_needed+=1;continue
            q=share.get('price_evidence') or {}
            ticker=share.get('ticker');effective=share.get('price_date') or q.get('date')
            collected_at=q.get('collected_at');collected=_instant(collected_at)
            end=_instant(q.get('session_end_at'))
            attempt=attempts.get(ticker,{})
            same_collection=bool(ticker in symbols and collected_at and collected_at==attempt.get('collected_at') and report.get('requested_as_of')==requested_date)
            if not effective or share.get('price') is None:
                status='quote_missing';reason='A classe não tem cotação selecionada.'
            elif effective>requested_date:
                status='future_quote';reason='O pregão é posterior à data solicitada.'
            elif collected is None:
                status='collection_time_unverified';reason='Não há instante de coleta com fuso comprovado.'
            elif effective==requested_date:
                closed=bool(q.get('session_completed') is True or end is not None and collected>=end)
                status='requested_close_observed' if closed else 'same_date_completion_unverified'
                reason='Preço da data solicitada, com sessão diária concluída na coleta.' if closed else 'A data coincide, mas falta comprovação explícita da conclusão da sessão.'
            elif same_collection:
                status='prior_close_after_refresh';reason='A consulta deste lote retornou pregão anterior; calendário/negociação não foram certificados para chamá-lo de fechamento atual.'
            else:
                status='prior_snapshot_not_refreshed';reason='Snapshot de pregão anterior preservado; a coleta deste lote não o substituiu nem comprova a atualidade do fechamento.'
            rows.append({'cnpj':company.get('cnpj'),'class_id':share.get('class_id'),'ticker':ticker,
                'requested_date':requested_date,'quote_requested_date':q.get('requested_date'),
                'effective_quote_date':effective,'collected_at':collected_at,
                'collected_at_local':collected.astimezone(ZoneInfo(LOCAL_ZONE)).isoformat() if collected else None,
                'collected_after_run_started':collected>instant if collected and instant else None,
                'provider':share.get('price_provider') or q.get('provider'),
                'quote_from_cache':q.get('from_cache'),'snapshot':q.get('snapshot'),'snapshot_sha256':q.get('snapshot_sha256'),
                'requested_in_collection':ticker in symbols,'same_collection':same_collection,
                'latest_attempt_status':attempt.get('status'),'latest_attempt_collected_at':attempt.get('collected_at'),
                'freshness_status':status,'reason':reason})
    counts=Counter(r['freshness_status'] for r in rows)
    observed_dates=sorted({r['effective_quote_date'] for r in rows if r['effective_quote_date']})
    collection_status='cache_only'
    stats=report.get('statistics',{})
    if stats.get('network_queries',0):
        collection_status='partial_refresh' if stats.get('failed',0) or stats.get('not_attempted',0) else 'refreshed'
        if not stats.get('succeeded',0):collection_status='refresh_failed'
    return {'requested_date':requested_date,'execution_timezone':LOCAL_ZONE,
        'run_started_at_utc':instant.astimezone(timezone.utc).isoformat() if instant else None,
        'run_started_at_local':local.isoformat() if local else None,'run_local_date':local.date().isoformat() if local else None,
        'execution_mode':'cached_snapshot' if provider=='cached' else 'refreshed',
        'collection_mode':'cached_snapshot' if provider=='cached' else 'refreshed',
        'collection_status':collection_status,'collection_requested_as_of':report.get('requested_as_of'),
        'collection_started_at':report.get('started_at'),'collection_finished_at':report.get('finished_at'),
        'collection_requested_companies':report.get('requested_companies'),'collection_requested_symbols':sorted(symbols),
        'collection_symbol_count':len(symbols),'company_count':company_count,'companies_without_selected_classes':without_classes,
        'class_count':len(rows),'zero_outstanding_classes_without_quote_requirement':no_quote_needed,
        'effective_quote_dates':observed_dates,'status_counts':dict(counts),
        'requested_close_observed_classes':counts.get('requested_close_observed',0),
        'prior_quote_classes':sum(v for k,v in counts.items() if k.startswith('prior_')),
        'calendar_certified':False,'all_classes_requested_close_observed':bool(rows) and all(r['freshness_status']=='requested_close_observed' for r in rows),
        'note':'Modo de execução e data do snapshot são independentes. Atualização de um subconjunto não certifica o restante do universo; sem calendário oficial não se presume que um dia civil anterior seja inadequado ou o último pregão.',
        'rows':rows}
