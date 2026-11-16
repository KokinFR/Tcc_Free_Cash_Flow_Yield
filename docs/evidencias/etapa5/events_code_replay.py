"""Replay isolado: insumos dos snapshots da etapa 4, sem coleta ou escrita de runs."""
from pathlib import Path
from collections import Counter
import hashlib
import sys

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import read_json,write_json
from fcf.market_selection import compose_evidence,trading_status
from fcf.market import validate_market

OUT=Path(__file__).parent
baseline=read_json(OUT/'baseline.json')
result={'scope':'Mercado apenas, com os mesmos insumos congelados; não é processamento integral nem coleta externa.','scenarios':{}}
for scenario,run_id in baseline['runs'].items():
    folder=ROOT/'data/runs'/run_id
    run=read_json(folder/'results.json');bundle=read_json(folder/'market_bundle.json')
    legacy=read_json(folder/'market_evidence.json')
    counts_before=Counter();counts_after=Counter();changes=[];approved=[]
    for c in run['companies']:
        d=c['document'];target=c['market']['valuation_date']
        matching=[e for e in legacy if e['cnpj']==d['CNPJ_CIA'] and e['document_id']==d['ID_DOC']]
        e=compose_evidence(bundle,d,c['capital_raw'],matching[0] if len(matching)==1 else None,scenario=='latest',target)
        new=validate_market(c['capital_raw'],e,d,valuation_date=target)
        if trading_status(bundle,d,target)=='no_equity_identified' and e is None:
            new['issues']=['sem_acao_b3_identificada_no_cadastro_da_data']
        old=c['market']
        for label,market in [('before',old),('after',new)]:
            counts=counts_before if label=='before' else counts_after
            for k,v in market['checks'].items():counts[k]+=bool(v)
            counts['market_complete']+=market['market_cap'] is not None
            counts['yield_complete']+=market['market_cap'] is not None and c['flow']['fcf'] is not None
        fields={k:{'before':old.get(k),'after':new.get(k)} for k in ['market_cap','partial_value','checks','issues'] if old.get(k)!=new.get(k)}
        if fields:changes.append({'cnpj':c['cnpj'],'name':c['name'],'changes':fields})
        if c['yield_percent'] is not None:
            assert new['market_cap']==old['market_cap'],c['name']
            approved.append({'cnpj':c['cnpj'],'name':c['name'],'reference':d['DT_REFER'],'market_cap':new['market_cap'],'yield_percent':c['yield_percent']})
    result['scenarios'][scenario]={'run_id':run_id,'companies':len(run['companies']),
                                  'counts_before':dict(counts_before),'counts_after':dict(counts_after),
                                  'differences':changes,'preserved_yields':approved}
result['source_sha256']={name:hashlib.sha256((ROOT/'src/fcf'/name).read_bytes()).hexdigest() for name in ['market.py','market_batch.py','market_selection.py']}
write_json(OUT/'events_code_replay.json',result)
for scenario,data in result['scenarios'].items():
    print(scenario,data['counts_before'],data['counts_after'],'differing companies',len(data['differences']))
