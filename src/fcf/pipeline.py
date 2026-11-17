from __future__ import annotations

import json
import os
import uuid
import zipfile
from collections import Counter
from contextlib import contextmanager
from datetime import datetime
from zoneinfo import ZoneInfo

import pandas as pd

from .accounting import analyze_cashflow, choose_statement
from .calculations import ranking, yield_percent
from .collection import collect, read_csv_member, read_indices, snapshot
from .market import validate_market
from .normalization import cnpj
from .selection import match_document, select_documents
from .storage import ROOT, digest, now, read_json, settings, write_json
from .statements import select_statement
from .reviews import review_matches, review_source_integrity
from .market_batch import build_evidence
from .market_selection import compose_evidence,trading_status
from .eligibility import POLICY as ELIGIBILITY_POLICY, assess_eligibility, trading_assessment
from .blockers import blocker_tree
from .methodology import PRIMARY_POLICY, notebook_comparison


@contextmanager
def execution_lock():
    path = ROOT / "data/execution.lock"
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        handle = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        raise RuntimeError("Já existe execução em andamento. Se houve interrupção, confira o PID em data/execution.lock antes de removê-lo.") from None
    try:
        os.write(handle, json.dumps({"pid": os.getpid(), "started_at": now()}).encode())
        os.close(handle)
        yield
    finally:
        path.unlink(missing_ok=True)


def process(*, refresh=False, as_of=None, reference_year=None, scenario="current", market_provider='cached',reconcile_capital=False, progress=lambda message: None):
    if scenario not in {"current", "historical",'latest'}:
        raise ValueError("Cenário inválido")
    if market_provider not in {'cached','yfinance'}:raise ValueError('Provedor de mercado inválido')
    if scenario != "historical" and (as_of or reference_year):
        raise ValueError("Datas ou exercício fixo exigem cenário historical separado")
    with execution_lock():
        return _process(refresh, as_of, reference_year, scenario, progress,market_provider,reconcile_capital)


def _process(refresh, as_of, reference_year, scenario, progress,market_provider='cached',reconcile_capital=False):
    started = now()
    cfg = settings()
    as_of = as_of or datetime.now(ZoneInfo("America/Sao_Paulo")).date().isoformat()
    if refresh:
        collect(progress)
    raw = ROOT / "data/raw"
    progress("Lendo índices de entregas de todos os exercícios locais")
    index = read_indices(raw)
    selected = select_documents(index, as_of, reference_year)
    if market_provider=='yfinance':
        from .market_service import collect_yfinance
        collect_yfinance(ROOT/'data/market',selected,progress=progress)
    if reconcile_capital or market_provider=='yfinance':
        from .capital import collect_capital
        collect_capital(ROOT/'data/market',progress=progress)
    markets = read_json(ROOT / cfg["market_file"], [])
    bundle=read_json(ROOT / cfg.get('market_batch_file','data/market/bundle.json'),{})
    reviews = read_json(ROOT / cfg["accounting_file"], [])
    statement_reviews=read_json(ROOT / cfg.get('statement_file','config/statement_reviews.json'),[])
    registry = {};registry_records={}
    registry_source=read_json(raw/'manifest.json',{}).get('files',{}).get('cad_cia_aberta.csv',{})
    if (raw / "cad_cia_aberta.csv").exists():
        cadastro = pd.read_csv(raw / "cad_cia_aberta.csv", sep=";", encoding="latin-1", dtype=str, keep_default_na=False)
        registry = {(cnpj(r["CNPJ_CIA"]), str(r["CD_CVM"]).zfill(6)): r for r in cadastro.to_dict("records")}
        for r in cadastro.to_dict('records'):
            registry_records.setdefault((cnpj(r['CNPJ_CIA']),str(r['CD_CVM']).zfill(6)),[]).append(r)
    companies = []
    archive_groups = {}
    for doc in selected:
        archive_groups.setdefault(doc["archive"], []).append(doc)
    for archive_name, docs in archive_groups.items():
        progress(f"Processando {archive_name} · {len(docs)} companhias")
        year = archive_name[-8:-4]
        with zipfile.ZipFile(raw / archive_name) as archive:
            tables = {f"DFC_{method}_{scope}": read_csv_member(archive, f"dfp_cia_aberta_DFC_{method}_{scope}_{year}.csv")
                      for scope in ("con", "ind") for method in ("MI", "MD")}
            capital = read_csv_member(archive, f"dfp_cia_aberta_composicao_capital_{year}.csv")
            bpa = read_csv_member(archive, f"dfp_cia_aberta_BPA_con_{year}.csv")
        # Pré-indexa por CNPJ para não varrer toda a DFC para cada companhia.
        grouped = {key: {str(k): v for k, v in value.groupby("CNPJ_CIA", sort=False)} if not value.empty else {} for key, value in tables.items()}
        cap_groups = {str(k): v for k, v in capital.groupby("CNPJ_CIA", sort=False)} if not capital.empty else {}
        bpa_groups = {str(k): v for k, v in bpa.groupby("CNPJ_CIA", sort=False)} if not bpa.empty else {}
        for doc in docs:
            original_cnpj = next((k for k in set().union(*(set(g) for g in grouped.values()), set(cap_groups), set(bpa_groups)) if cnpj(k) == doc["CNPJ_CIA"]), None)
            matched = {key: match_document(g.get(original_cnpj, pd.DataFrame()), doc) for key, g in grouped.items()}
            sr=[r for r in statement_reviews if r.get('document_id')==doc['ID_DOC'] and r.get('cnpj')==doc['CNPJ_CIA']]
            assessment=select_statement(matched,match_document(bpa_groups.get(original_cnpj,pd.DataFrame()),doc),doc,sr[0] if len(sr)==1 else None)
            statement,statement_issues=assessment['chosen'],assessment['issues']
            if len(sr)>1:statement_issues.append('revisao_demonstracao_duplicada')
            matching_reviews = [r for r in reviews if review_matches(r,doc,statement)]
            review = matching_reviews[0] if len(matching_reviews) == 1 else None
            flow = analyze_cashflow(matched[statement] if statement else pd.DataFrame(), review)
            flow['source_checks'] = review_source_integrity(flow['accounts'], ROOT)
            flow['issues'].extend('revisao_contabil_fonte_' + check['state'] + ':' + check['account']
                                  for check in flow['source_checks'] if check['state'] != 'verified')
            issues = doc["selection_issues"] + statement_issues + flow["issues"]
            if len(matching_reviews)>1:issues.append('revisao_contabil_duplicada')
            warnings = list(flow["warnings"])+assessment['warnings']
            flow['provisional_fcf']=(flow['fco']-flow['capex']) if flow['fco'] is not None and flow['capex'] is not None else None
            if statement_issues or doc['selection_issues']:
                flow['fcf']=None
            flow['status']='validated' if flow['fcf'] is not None else 'pending'
            if flow['fcf'] is not None:flow['provisional_fcf']=None
            if statement:
                alternate = statement.replace("MI", "MD") if "MI" in statement else statement.replace("MD", "MI")
                if assessment['states'].get(alternate)=='populated':
                    other = analyze_cashflow(matched[alternate])
                    if (flow["fco"], flow["capex"]) != (other["fco"], other["capex"]):
                        issues.append("dfc_metodos_direto_indireto_divergentes")
                    else:
                        warnings.append("dfc_dois_metodos_equivalentes_usado_apenas_um")
            # Todas as pendências anteriores ao mercado são contábeis/documentais.
            if issues:
                flow['fcf']=None;flow['status']='pending'
                flow['provisional_fcf']=(flow['fco']-flow['capex']) if flow['fco'] is not None and flow['capex'] is not None else None
            flow['methodology'] = PRIMARY_POLICY
            flow['formula'] = 'FCO - CAPEX_OPERACIONAL_DE_CAIXA'
            flow['notebook_comparison'] = notebook_comparison(flow)
            matching_markets = [m for m in markets if m.get("document_id") == doc["ID_DOC"] and m.get("cnpj") == doc["CNPJ_CIA"]]
            evidence = matching_markets[0] if len(matching_markets) == 1 else None
            if len(matching_markets) > 1:
                issues.append("evidencia_mercado_duplicada")
            cap_rows = match_document(cap_groups.get(original_cnpj, pd.DataFrame()), doc).to_dict("records")
            target_date=as_of if scenario=='latest' else doc['DT_REFER']
            evidence=compose_evidence(bundle,doc,cap_rows,evidence,scenario=='latest',target_date)
            trading=trading_assessment(bundle,doc,target_date)['status']
            market = validate_market(cap_rows, evidence, doc, cfg["quote_max_gap_days"],target_date)
            market.update(valuation_date=target_date,position_date=evidence.get('position_date') if evidence else None,
                          quote_dates=sorted({c.get('price_date') for c in market['classes'] if c.get('price_date')}),
                          price_sources=sorted({c.get('price_provider','documented_review') for c in market['classes'] if c.get('price') is not None}))
            market['supplier_observations']=[o for o in bundle.get('supplier_diagnostics',[]) if o.get('query',{}).get('symbol') in {str(c.get('ticker'))+'.SA' for c in market['classes']}]
            issues.extend(market["issues"])
            warnings.extend(market["warnings"])
            reg = registry.get((doc["CNPJ_CIA"], doc["CD_CVM"].zfill(6)), {})
            sector = reg.get("SETOR_ATIV", "Não informado na fonte")
            if any(term in sector.upper() for term in ("BANC", "SEGUR", "INTERMEDIA", "HOLDING", "PARTICIPA")):
                warnings.append("setor_com_limitacoes_de_comparabilidade_do_fcf")
            if doc["older_reference_restatement"]:
                warnings.append("ultima_entrega_reapresenta_exercicio_anterior")
            if len(doc["cvm_codes_observed"]) > 1:
                warnings.append("codigo_cvm_alterado_no_historico")
            eligibility=assess_eligibility(bundle,doc,registry_records.get((doc['CNPJ_CIA'],doc['CD_CVM'].zfill(6)),[]),market,scenario,target_date,registry_source)
            trading=eligibility['trading']['status']
            diagnostic_value = yield_percent(flow["fcf"], market["market_cap"]) if not issues else None
            if not eligibility['eligible']:issues.append('eligibilidade:'+eligibility['reason'])
            value = diagnostic_value if eligibility['eligible'] else None
            company = {"cnpj": doc["CNPJ_CIA"], "cvm": doc["CD_CVM"], "name": doc.get("DENOM_CIA", ""),
                       "sector": sector, "registry_status": reg.get("SIT", "Não informado"), "document": doc,
                       "statement": statement, "statement_assessment":assessment, "flow": flow, "capital_raw": cap_rows, "market": market,
                       "trading_status":trading,
                       "eligibility":eligibility,"diagnostic_yield_percent":diagnostic_value,
                       "valuation_mode":'latest' if scenario=='latest' else 'retrospective',"scenario":scenario,
                       "yield_percent": value, "status": "calculado" if value is not None else "pendente",
                       "issues": sorted(set(issues)), "warnings": sorted(set(warnings)),
                       "tickers": [c['ticker'] for c in market['classes'] if c.get('ticker')]}
            company['blockers']=blocker_tree(company['issues'],eligibility)
            companies.append(company)
    ordered = ranking(companies)
    rank_positions = {c["cnpj"]: i + 1 for i, c in enumerate(ordered)}
    for company in companies:
        company["rank"] = rank_positions.get(company["cnpj"])
    issues_counter = Counter(i for c in companies for i in {issue.split(":")[0] for issue in c["issues"]})
    manifest = read_json(raw / "manifest.json", {})
    run_id = datetime.now().strftime("%Y%m%dT%H%M%S") + "_" + uuid.uuid4().hex[:8]
    source_files = [{"name": p.name, **manifest.get("files", {}).get(p.name, {}), "sha256": digest(p), "snapshot": snapshot(p)} for p in sorted(raw.glob("dfp_cia_aberta_*.zip"))]
    notices = [
        "Universo: emissores com entrega DFP no catálogo coletado, inclusive registros históricos e companhias sem ações negociadas.",
        "Seleção pela última data de recebimento por companhia entre todos os exercícios disponíveis; ITR excluída.",
        "O catálogo CVM atualiza continuamente os últimos cinco anos. Entregas recentes de exercícios mais antigos podem não constar nos ZIPs congelados. A execução não certifica exaustividade do RAD.",
        "Mercado: último fechamento diário concluído disponível; posição acionária válida no pregão e eventos revisados, com FCF da última DFP anual." if scenario=='latest' else "Mercado: fechamento bruto na referência do balanço ou pregão anterior em até sete dias, com revisão de eventos; análise retrospectiva, sem backtest.",
        "Histórico usa as versões ainda disponíveis nos ZIPs: não reconstrói automaticamente informação conhecida no passado.",
    ]
    available = set(manifest.get("available_years", []))
    local = {int(p.stem[-4:]) for p in raw.glob("dfp_cia_aberta_*.zip")}
    if available - local or manifest.get("errors") or not manifest:
        notices.append("Coleta incompleta ou sem manifesto: cobertura documental não confirmada; confira fontes e erros.")
    run = {"id": run_id, "scenario": scenario, "as_of": as_of, "reference_year": reference_year,
           "valuation_mode":'latest' if scenario=='latest' else 'retrospective',
           "valuation_label":'FCF da última DFP anual / valor de mercado no último fechamento disponível' if scenario=='latest' else 'FCF anual / valor de mercado na referência do balanço',
           "trading_counts":dict(Counter(c['trading_status'] for c in companies)),
           "yfinance":bundle.get('yfinance_collection',{}),"yfinance_last_network":bundle.get('yfinance_last_network',{}),"capital_collection":bundle.get('capital_collection',{}),
           "started_at": started, "finished_at": now(), "universe": len(companies), "calculated": len(ordered),
           "pending": len(companies) - len(ordered), "fcf_available": sum(c["flow"]["fcf"] is not None for c in companies),
           "coverage": {key:sum(bool(c['market'].get('checks',{}).get(key)) for c in companies) for key in ['identity','quantities','scale','prices','events','capital_date']},
           "market_complete":sum(c['market']['market_cap'] is not None for c in companies),
           "index_rows": len(index), "cvm_registration_count": sum(len(d["cvm_codes_observed"]) for d in selected),
           "sources": source_files, "collection": manifest,
           "notices": notices, "issue_counts": dict(issues_counter.most_common()), "companies": companies,
           "policy_files": {cfg["market_file"]: digest(ROOT / cfg["market_file"]), cfg["accounting_file"]: digest(ROOT / cfg["accounting_file"])}}
    run['registry_source']=registry_source
    run['identity_registry_update']=bundle.get('identity_registry_update')
    run['eligibility_summary']={
        'policy':ELIGIBILITY_POLICY,'consultable_universe':len(companies),
        'states':dict(Counter(c['eligibility']['state'] for c in companies)),
        'trading_states':dict(Counter(c['trading_status'] for c in companies)),
        'primary_causes':dict(Counter(c['blockers']['primary']['requirement'] for c in companies)),
        'eligible_fcf':sum(c['eligibility']['eligible'] and c['flow']['fcf'] is not None for c in companies),
        'note':'Registros históricos CVM não equivalem a ações negociáveis. Requisitos financeiros e elegibilidade são medidos separadamente.'}
    run['price_provider_counts']=dict(Counter(p for c in companies for p in c['market']['price_sources']))
    date_audit=None
    if scenario=='latest':
        from .market_clock import market_date_audit
        date_audit=market_date_audit(companies,bundle,as_of,started,market_provider)
        dates_by_company={}
        for row in date_audit['rows']:dates_by_company.setdefault(row['cnpj'],[]).append(row)
        for company in companies:company['market']['date_audit']=dates_by_company.get(company['cnpj'],[])
        run['market_date_audit']={k:v for k,v in date_audit.items() if k!='rows'}
        run['valuation_label']='FCF da última DFP anual / valor de mercado nos pregões selecionados'
        run['notices'].append('Data solicitada, pregão selecionado e coleta são fatos distintos. Snapshots preservados não certificam cotação atual; consulte a auditoria de datas por classe.')
    run['notices'].append('Cenário: '+run['valuation_label']+'. Numerador anual CVM; posição e pregão têm datas próprias. Estimativas marketCap do fornecedor não são somadas nem usadas no cálculo validado.')
    directory = ROOT / "data/runs" / run_id
    from .diagnostics import requirements_audit,matrix_csv,capital_events_audit
    audit=requirements_audit(companies,bundle,scenario)
    research_by_cnpj={r['cnpj']:r['source_research'] for r in audit['rows']}
    for company in companies:
        company['market']['source_research']=research_by_cnpj[company['cnpj']]
    run['requirements_summary']={scope:{**s,'intersections':{key:{'count':v['count']} for key,v in s['intersections'].items()}} for scope,s in audit['summary'].items()}
    write_json(directory/'requirements_matrix.json',audit)
    write_json(directory/'capital_events_audit.json',capital_events_audit(run,audit,bundle))
    if date_audit:write_json(directory/'market_date_audit.json',date_audit)
    (directory/'requirements_matrix.csv').write_text(matrix_csv(audit),encoding='utf-8')
    write_json(directory / "results.json", run)
    index.to_csv(directory / "document_index.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame([{k: v for k, v in d.items() if k != "selection_issues"} for d in selected]).to_csv(directory / "selected_documents.csv", index=False, encoding="utf-8-sig")
    write_json(directory / "market_evidence.json", markets)
    write_json(directory / "accounting_reviews.json", reviews)
    write_json(directory / "statement_reviews.json",statement_reviews)
    write_json(directory / "market_bundle.json",bundle)
    write_json(directory / "settings.json", cfg)
    write_json(directory/'implementation_manifest.json',{
        'run_id':run_id,'files':{p.relative_to(ROOT).as_posix():digest(p)
             for p in sorted((ROOT/'src/fcf').glob('*.py'))}})
    write_json(ROOT / "data" / f"latest_{scenario}.json", {"id": run_id})
    progress(f"Concluído · {len(companies)} companhias · {len(ordered)} indicadores · {len(companies)-len(ordered)} pendências")
    return run
