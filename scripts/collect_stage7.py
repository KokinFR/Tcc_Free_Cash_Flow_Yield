"""Atualiza fontes oficiais com snapshots e consulta as identidades recuperadas."""
from pathlib import Path
from contextlib import redirect_stdout, redirect_stderr
import sys
import json
from datetime import datetime
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import read_json,write_json
from fcf.pipeline import execution_lock
from fcf.collection import collect,read_indices
from fcf.selection import select_documents
from fcf.market_service import ensure_identity_registry,collect_yfinance

OUT=ROOT/'docs/evidencias/etapa7'
with execution_lock():
    with (OUT/'collection.txt').open('w',encoding='utf-8') as log,redirect_stdout(log),redirect_stderr(log):
        manifest=collect(lambda message:print(message,flush=True))
        today=datetime.now(ZoneInfo('America/Sao_Paulo')).date()
        identity=ensure_identity_registry(ROOT/'data/market',[today.year-1,today.year],refresh=True,
                                          progress=lambda message:print(message,flush=True))
        before=read_json(OUT/'bundle_before.json',{})
        bundle=read_json(ROOT/'data/market/bundle.json',{})
        prior_tickers={a['ticker'] for a in before.get('assets',[])}
        added_assets=[a for a in bundle.get('assets',[]) if a['ticker'] not in prior_tickers]
        new={a['cnpj'] for a in added_assets}
        docs=select_documents(read_indices(ROOT/'data/raw'),today.isoformat())
        chosen=[d for d in docs if d['CNPJ_CIA'] in new]
        prices=collect_yfinance(ROOT/'data/market',chosen,batch_size=3,ensure_identities=False,
                                progress=lambda message:print(message,flush=True))
        report={'source_collection':manifest,'identity':identity,'new_identity_cnpjs':sorted(new),
                'price_document_ids':{d['CNPJ_CIA']:d['ID_DOC'] for d in chosen},'prices':prices}
        write_json(OUT/'collection.json',report)
print(json.dumps({'source_errors':len(manifest.get('errors',[])),'new_identity_cnpjs':sorted(new),
                  'prices':prices['statistics']},ensure_ascii=True))
