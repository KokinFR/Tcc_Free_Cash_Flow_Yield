"""Parecer reproduzivel: leitura de codigo/inputs; escrita apenas de evidencias."""
from pathlib import Path
from datetime import datetime,timezone
import ast,copy,hashlib,json,sys
import pandas as pd

ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent;DETAIL=OUT/'independent_review'
sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'tests'))
from fcf.accounting import classify,analyze_cashflow
from fcf.reviews import review_matches,validate_account_review
from fcf.market import validate_market
from fcf.market_batch import build_evidence
from fcf.market_selection import compose_evidence
from fcf.calculations import yield_percent
from fcf.official_identity import b3_snapshot_assets
from test_core import doc

def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
baseline=read(ROOT/'docs/evidencias/etapa8/baseline.json');rid=baseline['runs']['current']
run=read(ROOT/'data/runs'/rid/'results.json');bundle=read(ROOT/'data/runs'/rid/'market_bundle.json')
legacy=read(ROOT/'data/runs'/rid/'market_evidence.json')
unchanged={name:sha(ROOT/name)==expected for name,expected in baseline['previous_run_files'].items()}
assert all(unchanged.values())
prior=[c for c in run['companies'] if c['yield_percent'] is not None];market_replay=[]
for company in prior:
 d=company['document'];matches=[r for r in legacy if r['cnpj']==company['cnpj'] and r['document_id']==d['ID_DOC']]
 assert len(matches)<=1
 evidence=compose_evidence(bundle,d,company['capital_raw'],matches[0] if matches else None,False,d['DT_REFER'])
 market=validate_market(company['capital_raw'],evidence,d,valuation_date=d['DT_REFER'])
 value=yield_percent(company['flow']['fcf'],market['market_cap'])
 row={'cnpj':company['cnpj'],'name':company['name'],'document_id':d['ID_DOC'],'reference':d['DT_REFER'],'version':d['VERSAO'],
      'fco':company['flow']['fco'],'capex':company['flow']['capex'],'fcf':company['flow']['fcf'],
      'market_cap_before':company['market']['market_cap'],'market_cap_after':market['market_cap'],
      'yield_before':company['yield_percent'],'yield_after':value,'issues_after':market['issues']}
 assert (row['market_cap_before'],row['yield_before'])==(row['market_cap_after'],row['yield_after']),row
 market_replay.append(row)
(DETAIL/'prior_yields_same_input_replay.json').write_text(json.dumps(market_replay,ensure_ascii=False,indent=2),encoding='utf-8')

replay=read(DETAIL/'replay/semantic_replay_summary.json');gains=read(DETAIL/'replay/semantic_fcf_gains.json');original=read(OUT/'semantic_fcf_gains.json')
assert gains==original and replay['new_valid_fcfs']==24 and replay['prior_valid_numerators_unchanged']==478 and not replay['prior_valid_changes']
assert all(g['document']['CATEG_DOC']=='DFP' and not g['period']['annualized'] and 350<=g['period']['days']<=380 for g in gains)
actual_descriptions=[{'cnpj':g['cnpj'],'document_id':g['document']['ID_DOC'],'code':a['code'],'description':a['description'],
                     'value_brl':a['value_brl'],'decision_after':a['decision_after']} for g in gains for a in g['account_changes']]

frame=pd.read_csv(OUT/'allos_annual_dfc.csv',sep=';',dtype=str)
review=read(OUT/'documented_account_reviews.json')[0]
d={'CNPJ_CIA':'05878397000132','DT_REFER':'2025-12-31','VERSAO':'1','ID_DOC':'155236'}
assert review_matches(review,d,review['statement']) and not review_matches(review,{**d,'VERSAO':'2'},review['statement'])
row=frame[frame.CD_CONTA.eq('6.02.02') & frame.ORDEM_EXERC.eq('\u00daLTIMO')].iloc[0].to_dict()
assert validate_account_review(review['accounts']['6.02.02'],row)
assert not validate_account_review(review['accounts']['6.02.02'],{**row,'VL_CONTA':'-386082'})
flow=analyze_cashflow(frame,review);assert (flow['fco'],flow['capex'],flow['fcf'])==(1726228000,514218000,1212010000)
assert flow['period']['start']=='2025-01-01' and flow['period']['end']=='2025-12-31' and not flow['issues']

def functions(path):
 return {node.name:ast.dump(node,include_attributes=False) for node in ast.parse(Path(path).read_text(encoding='utf-8')).body if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef))}
before=functions(ROOT/'docs/evidencias/etapa8/antes/src/fcf/accounting.py');after=functions(ROOT/'src/fcf/accounting.py')
unchanged_financial_functions={name:before[name]==after[name] for name in ['account_audit','accounting_observations','analyze_cashflow','choose_statement']}
assert all(unchanged_financial_functions.values())

# Exercita a rota completa, nao apenas a flag passada manualmente ao validador.
document=doc(ref='2026-11-14');payload={'cnpj':document['CNPJ_CIA'],'codeCVM':'1','lastDate':'13/11/2026 23:00:00','status':'A','otherCodes':[{'code':'SYNX3','isin':'BRSYNXACNOR1'}]}
asset=b3_snapshot_assets(payload,{'cnpj':document['CNPJ_CIA'],'cvm':'000001'},'https://sistemaswebb3-listados.b3.com.br/source','a'*64,'2026-11-15T01:00:00+00:00','https://www.b3.com.br/isin')[0]
capital={'QT_ACAO_ORDIN_CAP_INTEGR':'100','QT_ACAO_PREF_CAP_INTEGR':'0','QT_ACAO_TOTAL_CAP_INTEGR':'100','QT_ACAO_ORDIN_TESOURO':'0','QT_ACAO_PREF_TESOURO':'0','QT_ACAO_TOTAL_TESOURO':'0'}
position={'cnpj':document['CNPJ_CIA'],'cvm':'000001','document_id':'100','reference':'2026-11-14','version':'1','class_id':'ON','kind':'ON','issued':'100','treasury':'0',
 'scale':'1','precision':'exact','source':'https://issuer.test/capital','location':'synthetic','position_date':'2026-11-14','valid_to':'2026-11-14','position_basis':'period_end'}
event={'cnpj':document['CNPJ_CIA'],'cvm':'000001','document_id':'100','reference':'2026-11-14','version':'1','class_id':'ON','ticker':'SYNX3','from_date':'2026-11-12','to_date':'2026-11-14',
 'evidence_kind':'capital_invariance','quantities':['issued','treasury'],'status':'verified','source':'https://issuer.test/event','location':'synthetic','reason':'Synthetic invariance'}
identity_wiring=[]
for day in ['2026-11-12','2026-11-13']:
 quote={'ticker':'SYNX3','date':day,'price':10,'currency':'BRL','adjusted':False,'source':'https://provider.test/price','location':'synthetic'}
 b={'assets':[asset],'capital':[position],'events':[event],'quotes':[quote]}
 ev=build_evidence(b,document,[capital],document['DT_REFER'],False)
 result=validate_market([capital],ev,document,valuation_date=document['DT_REFER'])
 compatible=day>='2026-11-13'
 assert ev['classes'][0]['identity_price_compatible']==compatible
 assert result['checks']['identity']==compatible
 assert (result['market_cap'] is not None)==compatible,result
 identity_wiring.append({'quote_date':day,'identity_period':[asset['valid_from'],asset['valid_to']],'compatible':compatible,'market_cap':result['market_cap'],'issues':result['issues']})
(DETAIL/'identity_wiring_check.json').write_text(json.dumps(identity_wiring,ensure_ascii=False,indent=2),encoding='utf-8')

manifest=read(ROOT/'docs/evidencias/etapa8/identity/manifest.json');real=[]
docs={c['cnpj']:c['document'] for c in run['companies']}
for source in manifest:
 path=ROOT/'docs/evidencias/etapa8/identity'/source['file'];assert sha(path)==source['sha256'];payload=read(path)
 if payload.get('cnpj') not in docs:continue
 d=docs[payload['cnpj']]
 assets=b3_snapshot_assets(payload,{'cnpj':d['CNPJ_CIA'],'cvm':d['CD_CVM']},source['url'],source['sha256'],source['collected_at'],'https://sistemaswebb3-listados.b3.com.br/listedCompaniesPage/main/21610/B3SA/corporate-actions?language=pt-BR')
 assert all(not a['quantity_evidence'] and a['valid_from']<=a['valid_to'] for a in assets)
 real.append({'file':source['file'],'sha256_verified':True,'cnpj':payload['cnpj'],'assets':assets})
(DETAIL/'real_identity_snapshots_review.json').write_text(json.dumps(real,ensure_ascii=False,indent=2),encoding='utf-8')
summary={'reviewed_at':datetime.now(timezone.utc).isoformat(),'fixed_point':'docs/evidencias/etapa8/antes/','baseline_run':rid,
 'scope':['src/fcf/accounting.py','tests/test_accounting8.py','src/fcf/official_identity.py','src/fcf/market.py','src/fcf/market_batch.py','scripts/register_stage8_identities.py','tests/test_identity8.py'],
 'method':'Snapshot diff and two review axes; workspace has no Git repository/commit range. Production mutation was limited to the separately authorized accounting regression fix.',
 'standards':{'sources':['README.md','pyproject.toml'],'hard_findings':[],'actionable_smells':[]},
 'spec':{'source':'C:/Users/KokinFR/.codex/attachments/13047355-b910-40b1-810a-3759523a24c7/Pasted text.txt',
  'findings':[{'id':'A8-ACCOUNTING-MIX','severity':'P1','status':'fixed_and_verified','description':'New financial tokens could exclude mixed equipment/concession-rights purchases because the existing operating-word list did not recognize the asset.',
    'reproductions':['Aquisicao de equipamentos e mutuos','Aquisicao de direitos de concessao e mutuos','Aquisicao de concessoes e cotas de FIDC'],
    'fix':'explicit_operating_mix guards ambiguous mixtures without including these asset words automatically in CAPEX; loan concessions remain financial.',
    'red_failures':3,'green':read(DETAIL/'targeted_green.json'),'current_real_gain_impact':0}],
  'open_material_findings':[]},
 'accounting':{'current_code_sha256':sha(ROOT/'src/fcf/accounting.py'),'baseline_code_sha256':sha(ROOT/'docs/evidencias/etapa8/antes/src/fcf/accounting.py'),
  'financial_functions_ast_unchanged':unchanged_financial_functions,'replay_summary':replay,'gain_rows_equal_to_first_replay':True,
  'new_gain_description_review':actual_descriptions,'annual_only':True,'allos':{'document':{'cnpj':'05878397000132','document_id':'155236','version':'1','reference':'2025-12-31'},
   'fco':flow['fco'],'capex':flow['capex'],'fcf':flow['fcf'],'source':review['accounts']['6.02.02']['source'],'wrong_version_rejected':True,'changed_raw_value_rejected':True}},
 'prior_results':{'same_input_yields_checked':len(prior),'all_yields_and_market_caps_identical':True,'baseline_files_checked':len(unchanged),'baseline_file_hashes_unchanged':all(unchanged.values()),'rows_file':'docs/evidencias/etapa8/accounting/independent_review/prior_yields_same_input_replay.json'},
 'identity_market':{'real_snapshot_files_verified':len(real),'isin_kind_not_ticker_suffix':True,'snapshot_is_not_quantity_evidence':True,'before_snapshot_quote_rejected_end_to_end':True,'within_snapshot_quote_accepted_end_to_end':True,
  'capital_price_event_checks_preserved':True,'unsupported_isin_kinds_remain_unresolved':True,'no_market_service_network_change':sha(ROOT/'src/fcf/market_service.py')==sha(ROOT/'docs/evidencias/etapa8/antes/src/fcf/market_service.py')},
 'wdc_primary_source':read(DETAIL/'wdc_ticker_source.json'),
 'limitations':['The 17 checks reuse identical baseline inputs; integrated runs may legitimately change market components only with explicit source-backed comparisons.','The lexical classifier is not proof for arbitrary unseen descriptions; all24 real gained cases and specified mixed-asset regressions were examined.','Root owns full reprocessing, report/ranking integration and browser validation.']}
(OUT/'independent_code_review.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'prior_yields':len(prior),'new_fcfs':len(gains),'old_fcfs_unchanged':replay['prior_valid_numerators_unchanged'],'identity_snapshots_verified':len(real),'open_material_findings':0},ensure_ascii=True))
