from __future__ import annotations

import csv
import io
import json
import re
import threading
from datetime import date
from typing import Literal

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .pipeline import process
from .storage import ROOT, latest_run, now, read_json, settings, write_json
from .normalization import text
from .accounting import account_audit, accounting_observations
from .blockers import blocker_tree
from .calculations import is_rankable, ranking

app = FastAPI(title="Observatório FCF", version="1.0.0", description="DFPs anuais CVM; dados ausentes permanecem pendentes.")
job_guard = threading.Lock()
job = {"status": "idle", "message": "Nenhuma atualização nesta sessão", "events": []}


def load_run(scenario):
    run = latest_run(scenario)
    if not run:
        raise HTTPException(404, "Nenhuma execução disponível neste cenário. Use Atualização para coletar e processar.")
    return run


def compact(c):
    accounts=[account_audit(a,c['flow'].get('issues',[])) for a in c['flow'].get('accounts',[])]
    observations=accounting_observations(accounts)
    return {k: c[k] for k in ("cnpj", "cvm", "name", "sector", "registry_status", "status", "yield_percent", "rank", "issues", "warnings", "tickers")} | {
        'eligibility':c.get('eligibility'),'blockers':c.get('blockers') or blocker_tree(c['issues'],c.get('eligibility')),
        'primary_cause':(c.get('blockers') or blocker_tree(c['issues'],c.get('eligibility')))['primary']['requirement'],
        'valuation_state':c['market'].get('valuation_state'),'reconstruction_state':c['market'].get('reconstruction_state'),
        "accounting_observations":observations,"accounting_observation_count":len(observations),
        "accounting_blocking_item_count":sum(a['blocks_fcf'] for a in accounts),
        "reference": c["document"]["DT_REFER"], "received": c["document"]["DT_RECEB"], "version": c["document"]["VERSAO"],
        "document_id": c["document"]["ID_DOC"], "fco": c["flow"]["fco"], "capex": c["flow"]["capex"], "fcf": c["flow"]["fcf"], "market_cap": c["market"]["market_cap"],
        "accounting_status":c['flow'].get('status','legacy'),"provisional_fcf":c['flow'].get('provisional_fcf'),"market_checks":c['market'].get('checks',{}),
        "fcf_exercise":c['document'].get('exercise',c['document']['DT_REFER'][:4]),"capital_position_date":c['market'].get('position_date'),
        "quote_dates":c['market'].get('quote_dates',[]),"price_sources":c['market'].get('price_sources',[]),
        "valuation_mode":c.get('valuation_mode','retrospective'),"scenario":c.get('scenario','current'),"trading_status":c.get('trading_status','identity_unresolved')}


def registry_bucket(value):
    value=text(value)
    return 'active' if value=='ATIVO' else 'cancelled' if 'CANCEL' in value else 'suspended' if 'SUSP' in value else 'unknown'


@app.get("/api/summary")
def summary(scenario: Literal["current", "historical", "latest"] = "current",
            scope: Literal['all', 'ranking'] = 'all'):
    run = load_run(scenario)
    if scope == 'ranking':
        values = ranking(run['companies'])
        yields = [c['yield_percent'] for c in values]
        return {k: run.get(k) for k in ('id', 'scenario', 'as_of', 'finished_at', 'valuation_label')} | {
            'scope': 'ranking', 'calculated': len(values),
            'fcf_available': len(values), 'market_complete': len(values),
            'negative': sum(v < 0 for v in yields), 'zero': sum(v == 0 for v in yields),
            'positive': sum(v > 0 for v in yields),
            'sectors': len({c['sector'] for c in values}),
            'methodology': 'operating_cash_assets_v1',
            'notices': ['FCF = FCO − CAPEX operacional de caixa; yield = 100 × FCF / capitalização por classes.',
                        'Somente cálculos completos com elegibilidade comprovada na data.'],
            'sources': run.get('sources', []), 'collection': run.get('collection', {}),
        }
    return {k: v for k, v in run.items() if k != "companies"}


@app.get("/api/companies")
def companies(scenario: Literal["current", "historical", "latest"] = "current", q: str = "", status: Literal["all", "calculado", "pendente"] = "all",
              sector: str = "", issue: str = "", sort: Literal["yield_percent", "name", "reference", "fcf", "received"] = "yield_percent",
              direction: Literal["asc", "desc"] = "desc", profile: Literal["all", "nonfinancial"] = "all",
              registry: Literal['all','active','cancelled','suspended','unknown']='all',
              trading:Literal['all','equity_identified','no_equity_identified','identity_unresolved','unit_only','equity_declared_unresolved','no_equity_declared','trading_ended','trading_not_started','coverage_missing','identity_conflict','coverage_conflict']='all',
              eligibility:Literal['all','eligible','review','ineligible']='all',
              offset: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=2000)):
    raw = load_run(scenario)['companies']
    # Filtros existentes mantêm o contrato; "calculado" agora exige validação
    # efetiva, mesmo quando um snapshot antigo tem flags incompletas.
    if status == 'calculado':
        raw = [c for c in raw if is_rankable(c)]
    values = [compact(c) for c in raw]
    query = q.casefold()
    if query and re.fullmatch(r"[\d./\-\s]+", query):
        query = re.sub(r"\D", "", query)
    values = [c for c in values if (status == "all" or c["status"] == status) and
              (registry=='all' or registry_bucket(c['registry_status'])==registry) and
              (trading=='all' or c['trading_status']==trading) and
              (eligibility=='all' or (c.get('eligibility') or {}).get('state')==eligibility) and
              (not sector or c["sector"] == sector) and (not issue or any(i.startswith(issue) for i in c["issues"])) and
              (not query or query in " ".join([c["name"], c["cnpj"], c["cvm"], *c["tickers"]]).casefold()) and
              (profile == "all" or "setor_com_limitacoes_de_comparabilidade_do_fcf" not in c["warnings"])]
    present = sorted([c for c in values if c[sort] is not None], key=lambda c: (c[sort], c["cnpj"]), reverse=direction == "desc")
    missing = sorted([c for c in values if c[sort] is None], key=lambda c: c["name"])
    return {"total": len(values), "items": (present + missing)[offset:offset + limit]}


@app.get("/api/company/{company_cnpj}")
def detail(company_cnpj: str, scenario: Literal["current", "historical", "latest"] = "current"):
    found = next((c for c in load_run(scenario)["companies"] if c["cnpj"] == company_cnpj), None)
    if not found:
        raise HTTPException(404, "Companhia não encontrada neste cenário")
    return found | {'ranking_eligible': is_rankable(found)}


@app.get("/api/sectors")
def sectors(scenario: Literal["current", "historical", "latest"] = "current",
            status: Literal['all', 'calculado'] = 'all',
            eligibility: Literal['all', 'eligible'] = 'all'):
    values = load_run(scenario)['companies']
    if status == 'calculado':
        values = [c for c in values if is_rankable(c)]
    if eligibility == 'eligible':
        values = [c for c in values if (c.get('eligibility') or {}).get('state') == 'eligible']
    return sorted({c['sector'] for c in values})


@app.get('/api/requirements')
def requirements(scenario:Literal['current','historical','latest']='current',format:Literal['csv','json']='csv'):
    from .diagnostics import requirements_audit,matrix_csv
    run=load_run(scenario)
    path=ROOT/'data/runs'/run['id']/('requirements_matrix.'+format)
    if path.exists():return FileResponse(path,filename=f'requisitos_{scenario}_{run["id"]}.{format}',media_type='application/json' if format=='json' else 'text/csv; charset=utf-8')
    # Execuções preservadas anteriores à matriz continuam consultáveis, sem escrita ou rede.
    bundle=read_json(ROOT/'data/runs'/run['id']/'market_bundle.json',{})
    audit=requirements_audit(run['companies'],bundle,scenario)
    if format=='json':return audit
    return Response(matrix_csv(audit),media_type='text/csv; charset=utf-8',headers={'Content-Disposition':f'attachment; filename="requisitos_{scenario}_{run["id"]}.csv"'})


@app.get("/api/job")
def job_status():
    return job


@app.get('/api/audit')
def audit_cases(scenario:Literal['current','historical','latest']='latest'):
    from .diagnostics import requirements_audit,capital_events_audit
    run=load_run(scenario)
    folder=ROOT/'data/runs'/run['id'];path=folder/'capital_events_audit.json'
    if path.exists():return FileResponse(path,media_type='application/json')
    bundle=read_json(folder/'market_bundle.json',{})
    return capital_events_audit(run,requirements_audit(run['companies'],bundle,scenario),bundle)


class RunRequest(BaseModel):
    refresh: bool = True
    scenario: Literal["current", "historical", "latest"] = "current"
    as_of: date | None = None
    reference_year: int | None = None
    market_provider: Literal['cached','yfinance']='cached'
    reconcile_capital: bool=False


def require_local_header(request):
    if request.headers.get("x-fcf-client") != "web":
        raise HTTPException(403, "Atualizações exigem cabeçalho X-FCF-Client: web")


@app.post("/api/run", status_code=202)
def start_run(body: RunRequest, request: Request):
    require_local_header(request)
    if body.scenario != "historical" and (body.as_of or body.reference_year):
        raise HTTPException(422, "Datas e exercício fixo exigem cenário histórico")
    if body.reference_year and not 2010 <= body.reference_year <= 2100:
        raise HTTPException(422, "Exercício fora da faixa aceita")
    if not job_guard.acquire(blocking=False):
        raise HTTPException(409, "Execução em andamento")
    if (ROOT / "data/execution.lock").exists():
        job_guard.release()
        raise HTTPException(409, "Outra execução está em andamento; confira data/execution.lock")
    job.clear()
    job.update(status="running", started_at=now(), message="Iniciando execução", events=[])

    def progress(message):
        job["message"] = message
        job["events"].append({"at": now(), "message": message})
        write_json(ROOT / "data/state.json", job)

    def worker():
        try:
            run = process(refresh=body.refresh, scenario=body.scenario, as_of=body.as_of.isoformat() if body.as_of else None,
                          reference_year=body.reference_year, market_provider=body.market_provider,reconcile_capital=body.reconcile_capital, progress=progress)
            job.update(status="complete", run_id=run["id"], finished_at=now())
        except Exception as exc:
            job.update(status="failed", message=str(exc), finished_at=now())
        finally:
            write_json(ROOT / "data/state.json", job)
            job_guard.release()
    threading.Thread(target=worker, daemon=True).start()
    return {"status": "running"}


@app.get("/api/export")
def export(scenario: Literal["current", "historical", "latest"] = "current", format: Literal["csv", "json"] = "csv"):
    run = load_run(scenario)
    if format == "json":
        return FileResponse(ROOT / "data/runs" / run["id"] / "results.json", filename=f"fcf_{run['id']}.json", media_type="application/json")
    stream = io.StringIO(newline="")
    fields = ["cnpj", "cvm", "name", "sector", "registry_status", "trading_status", "status", "rank", "reference", "received", "version", "document_id", "fcf_exercise", "scenario", "valuation_mode", "capital_position_date", "quote_dates", "price_sources", "fco", "capex", "fcf", "provisional_fcf", "market_cap", "yield_percent", "tickers", "issues", "warnings", "accounting_observation_count", "accounting_blocking_item_count", "accounting_observations", "eligibility", "primary_cause", "blockers", "valuation_state", "reconstruction_state"]
    writer = csv.DictWriter(stream, fieldnames=fields, delimiter=";")
    writer.writeheader()
    for company in run["companies"]:
        row = compact(company)
        for key, value in row.items():
            if key in {'accounting_observations','blockers','eligibility'}:
                row[key] = json.dumps(value,ensure_ascii=False,allow_nan=False)
            elif isinstance(value, list):
                row[key] = " | ".join(value)
            if isinstance(row[key], str) and row[key].startswith(("=", "+", "-", "@", "\t", "\r")):
                row[key] = "'" + row[key]
        writer.writerow({k:row.get(k) for k in fields})
    return Response("\ufeff" + stream.getvalue(), media_type="text/csv; charset=utf-8", headers={"Content-Disposition": f'attachment; filename="fcf_{run["id"]}.csv"'})


@app.post("/api/market-evidence")
async def import_evidence(request: Request):
    require_local_header(request)
    raw = await request.body()
    if len(raw) > 5_000_000:
        raise HTTPException(413, "Arquivo de evidências excede 5 MB")
    try:
        import json
        def reject_constant(value):
            raise ValueError("Constante não finita: " + value)
        values = json.loads(raw, parse_constant=reject_constant)
    except (ValueError, UnicodeDecodeError):
        raise HTTPException(422, "JSON inválido") from None
    if not isinstance(values, list) or not values or any(not isinstance(v, dict) or not all(k in v for k in ("cnpj", "document_id", "reference", "classes")) for v in values):
        raise HTTPException(422, "Esperada lista de evidências com cnpj, document_id, reference e classes")
    for value in values:
        if (not isinstance(value["cnpj"], str) or len(value["cnpj"]) != 14 or not value["cnpj"].isdigit() or
            not isinstance(value["document_id"], str) or not value["document_id"].isdigit() or
            not isinstance(value["reference"], str) or not isinstance(value["classes"], list) or
            not all(isinstance(c, dict) for c in value["classes"])):
            raise HTTPException(422, "Identificadores devem ser texto (CNPJ com 14 dígitos) e classes deve ser uma lista de objetos")
        try:
            date.fromisoformat(value["reference"])
        except ValueError:
            raise HTTPException(422, "Referência deve ser data YYYY-MM-DD") from None
    if len({(v["cnpj"], v["document_id"]) for v in values}) != len(values):
        raise HTTPException(422, "Evidências duplicadas no arquivo")
    if job_guard.locked():
        raise HTTPException(409, "Aguarde a execução terminar")
    path = ROOT / settings()["market_file"]
    old = read_json(path, [])
    write_json(ROOT / "data/evidence_history" / (now().replace(":", "-") + ".json"), old)
    keys = {(v["cnpj"], v["document_id"]) for v in values}
    merged = [v for v in old if (v["cnpj"], v["document_id"]) not in keys] + values
    write_json(path, merged)
    return {"imported": len(values), "message": "Evidências salvas. Reprocesse para aplicar todas as validações de classes, quantidades e preços."}


@app.get("/")
def home():
    return FileResponse(ROOT / "web/index.html")


app.mount("/static", StaticFiles(directory=ROOT / "web"), name="static")
