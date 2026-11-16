"""Coleta latest das 37 candidatas, sem executar pipeline ou substituir retrospectivo."""
from pathlib import Path
import hashlib
import json
import sys
from zoneinfo import ZoneInfo
from datetime import datetime

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import read_json,write_json,now
from fcf.market_service import collect_yfinance
from fcf.yahoo import YFinanceProvider

OUT=Path(__file__).parent
def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False,allow_nan=False).encode()).hexdigest()

def main():
    started=now();requested=datetime.now(ZoneInfo('America/Sao_Paulo')).date().isoformat()
    candidates=read_json(OUT/'candidates_before_latest.json')
    assert len(candidates)==len({r['cnpj'] for r in candidates})==37
    baseline=read_json(OUT/'baseline.json')
    run=read_json(ROOT/'data/runs'/baseline['runs']['latest']/'results.json')
    companies={r['cnpj']:r for r in run['companies']}
    docs=[companies[r['cnpj']]['document'] for r in candidates]
    old=read_json(ROOT/'data/market/bundle.json')
    retrospective=[q for q in old.get('yfinance_quotes',[]) if q.get('valuation_mode')=='retrospective']
    work=OUT/'quote_refresh_work';write_json(work/'bundle.json',old)
    provider=YFinanceProvider(max_attempts=1,timeout=15)
    report=collect_yfinance(work,docs,as_of=requested,batch_size=5,provider=provider,ensure_identities=False,modes=('latest',),progress=lambda m:print(m,flush=True))
    fresh=read_json(work/'bundle.json')
    assert digest(retrospective)==digest([q for q in fresh.get('yfinance_quotes',[]) if q.get('valuation_mode')=='retrospective'])
    # Rebase final preserva qualquer pesquisa adicionada por outro agente durante a rede.
    current=read_json(ROOT/'data/market/bundle.json')
    untouched=digest({k:v for k,v in current.items() if not k.startswith('yfinance_')})
    for key in ['yfinance_quotes','yfinance_events','yfinance_collection','yfinance_last_network']:
        if key in fresh:current[key]=fresh[key]
    assert untouched==digest({k:v for k,v in current.items() if not k.startswith('yfinance_')})
    write_json(ROOT/'data/market/bundle.json',current)
    write_json(ROOT/'data/market/collections'/('yfinance_'+report['started_at'].replace(':','-')+'.json'),report)
    write_json(OUT/'quote_refresh_report.json',report)
    selected=[q for q in current.get('yfinance_quotes',[]) if q.get('valuation_mode')=='latest' and q.get('requested_date')==requested and q.get('ticker') in set(report['requested_symbols_list'])]
    write_json(OUT/'quotes_latest37_after.json',selected)
    checks={'started_at':started,'finished_at':now(),'requested_date':requested,'requested_timezone':'America/Sao_Paulo','companies':37,
        'retrospective_quotes_unchanged':True,'retrospective_quotes_sha256':digest(retrospective),
        'non_yfinance_bundle_fields_preserved':True,'requested_symbols':report['requested_symbols_list'],
        'effective_quote_dates':sorted({q['date'] for q in selected}),
        'statistics':report['statistics'],'query_policy':'Uma tentativa por símbolo, concorrência1, pausas curtas, circuito de rate limit; sem repetir histórico retrospectivo.'}
    write_json(OUT/'quote_refresh_checks.json',checks)
    print(json.dumps(checks,ensure_ascii=True,indent=2))

if __name__=='__main__':main()
