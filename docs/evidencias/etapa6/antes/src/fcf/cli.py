from __future__ import annotations

import argparse
import json

from .collection import collect
from .pipeline import execution_lock, process


def main():
    parser = argparse.ArgumentParser(description="Coleta e cálculo auditável de FCF Yield")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("collect", help="Atualiza todos os ZIP DFP disponíveis")
    p=sub.add_parser('market-import',help='Importa tabelas CSV de mercado em lote')
    p.add_argument('folder')
    p=sub.add_parser('market-identities',help='Coleta identificação FCA CVM em lote')
    p.add_argument('--year',type=int,required=True);p.add_argument('--archive')
    p=sub.add_parser('market-prices',help='Consulta preços BRAPI brutos para posições em lote; BRAPI_TOKEN opcional')
    p.add_argument('--symbols',nargs='+');p.add_argument('--reference')
    p=sub.add_parser('market-yfinance',help='Coleta Yahoo em lotes com cache, eventos e ajustes explícitos')
    p.add_argument('--batch-size',type=int,default=5)
    p.add_argument('--diagnostics',nargs='*')
    p=sub.add_parser('market-capital',help='Concilia DFP/FRE em lote, sem escala por magnitude')
    p.add_argument('--fre-archive',action='append',default=[],help='ANO=CAMINHO para ZIP oficial obtido previamente')
    for name in ("process", "update"):
        p = sub.add_parser(name)
        p.add_argument("--scenario", choices=["current", "historical", "latest"], default="current")
        p.add_argument('--market-provider',choices=['cached','yfinance'],default='cached')
        p.add_argument("--as-of", help="Data limite de recebimento YYYY-MM-DD, somente historical")
        p.add_argument("--reference-year", type=int, help="Exercício de referência, somente historical")
    p = sub.add_parser("serve")
    p.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    if args.command.startswith('market-'):
        from pathlib import Path
        from .storage import ROOT
        from .market_batch import import_tables,collect_prices,collect_identities
        with execution_lock():
            target=ROOT/'data/market'
            if args.command=='market-yfinance':
                from .market_service import collect_yfinance,supplier_diagnostics
                from .selection import select_documents
                from .collection import read_indices
                from datetime import date
                from .yahoo import YFinanceProvider
                docs=select_documents(read_indices(ROOT/'data/raw'),date.today().isoformat())
                provider=YFinanceProvider()
                result=collect_yfinance(target,docs,batch_size=args.batch_size,provider=provider,progress=lambda m:print(m,flush=True))
                if args.diagnostics:supplier_diagnostics(target,args.diagnostics,provider=provider)
            elif args.command=='market-capital':
                from .capital import collect_capital
                archives={int(v.split('=',1)[0]):Path(v.split('=',1)[1]) for v in args.fre_archive}
                result=collect_capital(target,archives,lambda m:print(m,flush=True))
            else:result=import_tables(Path(args.folder),target) if args.command=='market-import' else collect_identities(args.year,target,args.archive) if args.command=='market-identities' else collect_prices(target,symbols=args.symbols,reference=args.reference)
        print(json.dumps({k:v for k,v in result.items() if k not in ['attempts','diagnostics']},ensure_ascii=False))
    elif args.command == "serve":
        import uvicorn
        uvicorn.run("fcf.api:app", host="127.0.0.1", port=args.port)
    elif args.command == "collect":
        with execution_lock():
            manifest = collect(print)
        print(json.dumps({"errors": manifest["errors"], "files": len(manifest["files"])}))
    else:
        result = process(refresh=args.command == "update", as_of=args.as_of, reference_year=args.reference_year, scenario=args.scenario,market_provider=args.market_provider, progress=print)
        print(json.dumps({k: result[k] for k in ("id", "universe", "calculated", "pending", "fcf_available")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
