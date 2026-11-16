"""Coleta em lote desacoplada das requisições HTTP da interface."""
from __future__ import annotations
from datetime import date,datetime,timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
import time
from .storage import ROOT,read_json,write_json,now
from .market_batch import collect_identities, assets_at, IDENTITY_COVERAGE_POLICY, IDENTITY_PARSER_VERSION
from .yahoo import YFinanceProvider


def ensure_identity_registry(destination:Path, years, *, refresh=False, max_age_days=7,
                             allow_network=True, force_refresh=False, checked_at=None,
                             retry_cooldown_hours=6,
                             progress=lambda message:None):
    """Migra snapshots localmente; a rede só é acionada em atualização explícita.

    O parser tem versão própria. Processar um ZIP preservado não é uma coleta
    nova, e a referência anual do FCA não é a data de validade do capital.
    Refresh solicitado usa TTL e uma tentativa por ano; falhas conservam o
    cadastro anterior e são declaradas no resultado. Não é chamado por telas.
    """
    destination=Path(destination);at=checked_at or now()
    clock=datetime.fromisoformat(at)
    if clock.tzinfo is None:raise ValueError('identity_check_requires_timezone')
    if max_age_days<0:raise ValueError('identity_max_age_days_negative')
    if retry_cooldown_hours<0:raise ValueError('identity_retry_cooldown_negative')
    results=[];errors=[]
    for year in dict.fromkeys(int(y) for y in years):
        bundle=read_json(destination/'bundle.json',{})
        prior=(bundle.get('manifest',{}).get('identity_collections',{}).get(str(year)) or
               bundle.get('manifest',{}).get('identity_collection',{}))
        if prior.get('year')!=year:prior={}
        cached=destination/'identity_snapshots'/f"{prior.get('sha256','missing')}.zip"
        current=(str(year) in bundle.get('issuer_coverage',{}) and
                 prior.get('coverage_policy')==IDENTITY_COVERAGE_POLICY and prior.get('parser_version')==IDENTITY_PARSER_VERSION)
        result={'year':year,'action':'reused' if current else 'unavailable','network_attempted':False,
                'refresh_status':'not_requested','parser_version':IDENTITY_PARSER_VERSION,
                'coverage_policy':IDENTITY_COVERAGE_POLICY,'checked_at':at,'before_sha256':prior.get('sha256')}
        if not current and cached.exists():
            try:
                import hashlib
                if hashlib.sha256(cached.read_bytes()).hexdigest()!=prior.get('sha256'):
                    raise ValueError('fca_snapshot_hash_mismatch')
                progress(f'Reprocessando snapshot FCA {year} com {IDENTITY_PARSER_VERSION}')
                prior=collect_identities(year,destination,cached,processed_at=at)
                current=True;result['action']='reprocessed'
            except Exception as exc:
                error={'year':year,'stage':'reprocess','type':type(exc).__name__,'error':str(exc)[:500]}
                errors.append(error);result['error']=error
        checked=prior.get('last_checked_at') or prior.get('collected_at')
        try:
            checked_time=datetime.fromisoformat(checked)
            age=(clock-checked_time).total_seconds()/86400 if checked_time.tzinfo else None
            if age is not None and age<0:age=None
        except (ValueError,TypeError):age=None
        stale=age is None or age>=max_age_days
        result.update(source_check_age_days=age,refresh_due=stale,refresh_max_age_days=max_age_days)
        attempt=bundle.get('manifest',{}).get('identity_refresh_attempts',{}).get(str(year),{})
        try:
            attempted=datetime.fromisoformat(attempt['at'])
            elapsed=(clock-attempted).total_seconds()/3600 if attempted.tzinfo else None
        except (KeyError,ValueError,TypeError):elapsed=None
        cooling=(attempt.get('status')=='failed' and elapsed is not None and 0<=elapsed<retry_cooldown_hours)
        requested=not current or force_refresh or (refresh and stale)
        if requested and allow_network and (force_refresh or not cooling):
            result['network_attempted']=True
            try:
                progress(f'Atualizando cadastro FCA {year} (uma tentativa, snapshots preservados)')
                prior=collect_identities(year,destination,processed_at=at)
                current=True;result.update(action=prior['action'],refresh_status='not_modified' if prior['input_mode']=='http_not_modified' else 'updated')
            except Exception as exc:
                error={'year':year,'stage':'refresh','type':type(exc).__name__,'error':str(exc)[:500]}
                errors.append(error);result.update(refresh_status='failed',error=error)
            saved=read_json(destination/'bundle.json',{})
            saved.setdefault('manifest',{}).setdefault('identity_refresh_attempts',{})[str(year)]={
                'at':at,'status':'failed' if result['refresh_status']=='failed' else 'succeeded'}
            write_json(destination/'bundle.json',saved)
        elif requested and allow_network and cooling:
            result.update(refresh_status='retry_cooldown',retry_cooldown_hours=retry_cooldown_hours,
                          last_refresh_attempt_at=attempt.get('at'))
        elif requested and not allow_network:
            result['refresh_status']='network_disabled'
        elif refresh:
            result['refresh_status']='within_ttl'
        result.update(after_sha256=prior.get('sha256'),collected_at=prior.get('collected_at'),
                      source_changed=prior.get('sha256')!=result['before_sha256'],
                      parsed_at=prior.get('parsed_at'),last_checked_at=prior.get('last_checked_at'),
                      source_validity=prior.get('source_validity'),available=current)
        results.append(result)
    report={'checked_at':at,'years':results,'errors':errors,'refresh_requested':refresh,
            'network_allowed':allow_network,'max_age_days':max_age_days,
            'retry_cooldown_hours':retry_cooldown_hours,
            'policy':'Parser migration reuses preserved bytes; source refresh is explicit, TTL controlled and limited to one request per year.'}
    bundle=read_json(destination/'bundle.json',{})
    bundle['identity_registry_update']=report;bundle['identity_errors']=errors
    write_json(destination/'bundle.json',bundle)
    write_json(destination/'collections'/('identity_'+at.replace(':','-')+'.json'),report)
    return report


def collect_yfinance(destination:Path,documents,as_of=None,batch_size=5,progress=lambda m:None,provider=None,ensure_identities=True,modes=('retrospective','latest'),
                     identity_refresh=True,identity_max_age_days=7,identity_allow_network=True):
    modes=tuple(dict.fromkeys(modes))
    if not modes or set(modes)-{'retrospective','latest'}:raise ValueError('modos_de_valoracao_invalidos')
    target=as_of or datetime.now(ZoneInfo('America/Sao_Paulo')).date().isoformat()
    today=date.fromisoformat(target)
    bundle=read_json(destination/'bundle.json',{})
    registry_report=None
    if ensure_identities:
        # Descoberta relativa à execução; nenhum ano financeiro é fixado aqui.
        registry_report=ensure_identity_registry(destination,[today.year-1,today.year],
            refresh=identity_refresh,max_age_days=identity_max_age_days,allow_network=identity_allow_network,progress=progress)
        bundle=read_json(destination/'bundle.json',{})
    requests={}
    by_cnpj={d['CNPJ_CIA']:d for d in documents}
    for d in by_cnpj.values():
        for mode,requested in [('retrospective',d['DT_REFER']),('latest',target)]:
            if mode not in modes:continue
            for a in assets_at(bundle,d,requested):
                if a.get('identity_conflict') or not a.get('ticker'):continue
                requests.setdefault(a['ticker'],set()).add((mode,requested))
    # Uma série por ativo atende ambos os cenários, incluindo splits após o alvo.
    provider=provider or YFinanceProvider()
    symbols=sorted(requests);attempts=[];new_quotes=[];events=[]
    size=max(1,min(int(batch_size),20));started=now()
    for offset in range(0,len(symbols),size):
        chunk=symbols[offset:offset+size]
        network_before=provider.stats['network_queries']
        progress(f'yfinance · lote {offset//size+1}/{(len(symbols)+size-1)//size} · {offset+1}–{offset+len(chunk)} de {len(symbols)} ativos')
        # Grupos moderados; a biblioteca roda sequencialmente com concorrência1.
        for ticker in chunk:
            first=min(ref for _,ref in requests[ticker])
            start=(date.fromisoformat(first)-timedelta(days=14)).isoformat()
            end=(today+timedelta(days=1)).isoformat() # fim exclusivo
            result=provider.fetch([ticker],start,end)
            attempts.extend(result['attempts']);events.extend(result.get('events',[]))
            for mode,requested in requests[ticker]:
                usable=[q for q in result['quotes'] if q['date']<=requested and (date.fromisoformat(requested)-date.fromisoformat(q['date'])).days<=7]
                if usable:
                    chosen=max(usable,key=lambda q:q['date'])
                    new_quotes.append(dict(chosen,requested_date=requested,valuation_mode=mode))
        progress(f'yfinance · atendidas {provider.stats["succeeded"]}, cache {provider.stats["cache_hits"]}, malsucedidas {provider.stats["failed"]}, não tentadas {provider.stats["not_attempted"]}')
        if offset+size<len(symbols) and provider.stats['network_queries']>network_before and not provider.rate_limited:provider.sleep(1)
    prior=bundle.get('yfinance_quotes',[])
    merged={(q['ticker'],q['requested_date'],q['valuation_mode']):q for q in prior}
    merged.update({(q['ticker'],q['requested_date'],q['valuation_mode']):q for q in new_quotes})
    bundle['yfinance_quotes']=list(merged.values())
    bundle['yfinance_events']=list({(e['ticker'],e['date'],e['type'],e['ratio']):e for e in bundle.get('yfinance_events',[])+events}.values())
    report={'started_at':started,'finished_at':now(),'requested_as_of':target,'requested_symbols':len(symbols),'requested_companies':len(by_cnpj),
            'identity_registry':registry_report,
            'valuation_modes':list(modes),'requested_symbols_list':symbols,'execution_timezone':'America/Sao_Paulo',
            'batch_size':size,'concurrency':1,'statistics':provider.stats,'attempts':attempts,'library_version':provider.version,
            'scope':'consultas lógicas por ativo; não contagem de requisições HTTP internas da biblioteca'}
    # Conserva também o resumo da última ida real à rede quando o lote atual é só cache.
    if provider.stats['network_queries']:
        bundle['yfinance_last_network']={k:v for k,v in report.items() if k!='attempts'}
    elif not bundle.get('yfinance_last_network'):
        for previous in sorted((destination/'collections').glob('yfinance_*.json'),reverse=True):
            saved=read_json(previous)
            if saved.get('statistics',{}).get('network_queries'):
                bundle['yfinance_last_network']={k:v for k,v in saved.items() if k!='attempts'};break
    bundle['yfinance_collection']=report
    write_json(destination/'bundle.json',bundle)
    write_json(destination/'collections'/('yfinance_'+started.replace(':','-')+'.json'),report)
    return report


def supplier_diagnostics(destination,symbols,provider=None):
    provider=provider or YFinanceProvider();today=datetime.now(ZoneInfo('America/Sao_Paulo')).date()
    observations=provider.diagnostics(symbols,(today-timedelta(days=730)).isoformat(),(today+timedelta(days=1)).isoformat())
    bundle=read_json(destination/'bundle.json',{});bundle['supplier_diagnostics']=observations
    write_json(destination/'bundle.json',bundle)
    return observations
