"""Reexecuta somente a validação de mercado sobre entradas imutáveis da etapa3."""
from fcf.storage import ROOT,read_json,write_json
from fcf.market_selection import compose_evidence
from fcf.market import validate_market

runs={'current':'20261113T143446_359db4b7','latest':'20261113T143824_23bdb628'}
results={}
for mode,rid in runs.items():
    run=read_json(ROOT/'data/runs'/rid/'results.json')
    bundle=read_json(ROOT/'data/runs'/rid/'market_bundle.json')
    legacy=read_json(ROOT/'data/runs'/rid/'market_evidence.json')
    changed=[];checks={k:[0,0] for k in ['identity','quantities','scale','prices','events','capital_date']};complete=[0,0]
    for c in run['companies']:
        doc=c['document'];cap=c['capital_raw']
        matches=[m for m in legacy if m['cnpj']==c['cnpj'] and m['document_id']==doc['ID_DOC']]
        target=run['as_of'] if mode=='latest' else doc['DT_REFER']
        e=compose_evidence(bundle,doc,cap,matches[0] if len(matches)==1 else None,mode=='latest',target)
        market=validate_market(cap,e,doc,valuation_date=target)
        # Mesmo pós-tratamento do pipeline para ausência de ações cadastradas.
        if c['trading_status']=='no_equity_identified' and e is None:
            market['issues']=['sem_acao_b3_identificada_no_cadastro_da_data']
        for k in checks:
            checks[k][0]+=bool(c['market']['checks'].get(k));checks[k][1]+=bool(market['checks'].get(k))
        complete[0]+=c['market']['market_cap'] is not None;complete[1]+=market['market_cap'] is not None
        if c['market']['checks']!=market['checks'] or c['market']['issues']!=market['issues']:
            changed.append({'cnpj':c['cnpj'],'name':c['name'],'checks_before':c['market']['checks'],'checks_after':market['checks'],
                            'issues_before':c['market']['issues'],'issues_after':market['issues']})
    results[mode]={'source_run':rid,'method':'Only market functions replayed using immutable original inputs; accounting not recomputed',
                   'checks_before_after':checks,'complete_market_before_after':complete,'changed':changed}
write_json(ROOT/'docs/evidencias/etapa4/market_replay_frozen_inputs.json',results)
print({k:{'checks':v['checks_before_after'],'market':v['complete_market_before_after'],'changed':len(v['changed'])} for k,v in results.items()})
