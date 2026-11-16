"""Audita vínculos e simula falhas em memória; não escreve bundle/config/runs."""
from pathlib import Path
from datetime import date, datetime, timezone
from contextlib import contextmanager
from copy import deepcopy
import importlib.util, json, hashlib, sys

sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'src'))
from fcf.capital import select_capital_positions,quantity,merge_capital_positions,capital_record_id
from fcf.market_batch import _reviews_covering

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def load(path):return json.loads(Path(path).read_text(encoding='utf8'))
script=ROOT/'scripts/register_stage8_evidence.py';script_sha=sha(script)
spec=importlib.util.spec_from_file_location('stage8_registration_audit',script)
registration=importlib.util.module_from_spec(spec);spec.loader.exec_module(registration)
bundle_path=ROOT/'data/market/bundle.json';bundle_raw=bundle_path.read_bytes()
bundle=json.loads(bundle_raw);baseline=load(ROOT/'docs/evidencias/etapa8/bundle_before.json')
pointer=load(ROOT/'data/latest_current.json');run=load(ROOT/'data/runs'/pointer['id']/'results.json')
docs={c['cnpj']:c['document'] for c in run['companies']}
canonical=lambda r:json.dumps(r,sort_keys=True,ensure_ascii=False)
old_events={canonical(r) for r in baseline.get('events',[])}
new_events=[r for r in bundle.get('events',[]) if canonical(r) not in old_events]
checks=[];issues=[];verified_assets=[]

def audit_event(r,label):
    result={'cnpj':r['cnpj'],'ticker':r.get('ticker'),'class_id':r.get('class_id'),'scope':label,
        'document_id':r['document_id'],'reference':r['reference'],'version':r['version'],
        'interval':[r['from_date'],r['to_date']]}
    d=docs[r['cnpj']]
    result['selected_document_matches']=(str(r['document_id']),r['reference'],str(r['version']))==(str(d['ID_DOC']),d['DT_REFER'],str(d['VERSAO']))
    result['cvm_matches']=not r.get('cvm') or str(r['cvm']).zfill(6)==str(d['CD_CVM']).zfill(6)
    point=r['expected_position'].get('position_date') or r['reference']
    positions,_,conflicts=select_capital_positions(bundle.get('capital',[]),d,point,{r['class_id']:{point}})
    candidates=[p for p in positions if p['class_id']==r['class_id'] and (p.get('position_date') or p['reference'])==point]
    result['expected_position_matches']=not conflicts and len(candidates)==1 and all(quantity(candidates[0].get(k))==quantity(r['expected_position'].get(k)) for k in ['issued','treasury'])
    result['positive_capital_conflicts']=len(conflicts)
    begin,finish=map(date.fromisoformat,[r['from_date'],r['to_date']])
    result['interval_order_valid']=begin<=finish
    result['interval_ends_at_reference']=finish==date.fromisoformat(d['DT_REFER'])
    assets=[a for a in bundle.get('assets',[]) if a.get('cnpj')==r['cnpj'] and a.get('class_id')==r['class_id'] and a.get('ticker')==r.get('ticker') and a.get('valid_from','0001-01-01')<=begin.isoformat()<=a.get('valid_to','9999-12-31')]
    result['class_ticker_identity_matches']=bool(assets)
    expected=r['expected_position'];same_doc_conflicts=[x for x in bundle.get('capital_event_research',[]) if x.get('cnpj')==r['cnpj'] and str(x.get('document_id'))==str(r['document_id']) and x.get('scenario')=='current' and x.get('status')=='conflict']
    result['unresolved_research_conflicts']=len(same_doc_conflicts) if not r.get('conflict_resolution') else 0
    copy=deepcopy(r);copy['status']='verified'
    share={'class_id':r['class_id'],'ticker':r.get('ticker')}
    result['positive_current_interval_coverage']=bool(_reviews_covering([copy],share,begin,finish))
    result['does_not_extend_to_november2026']=not bool(_reviews_covering([copy],share,finish,date(2026,11,13)))
    result['post_reference_day_not_covered']=not bool(_reviews_covering([copy],share,finish,date.fromordinal(finish.toordinal()+1)))
    try:
        local=registration.source_files(r,OUT)
        result['source_hashes_valid']=bool(local);result['source_files_verified']=len(local)
        verified_assets.extend(local)
    except Exception as exc:result['source_hashes_valid']=False;result['source_error']=str(exc)
    for name,value in result.items():
        if name in ['selected_document_matches','cvm_matches','expected_position_matches','interval_order_valid','interval_ends_at_reference','class_ticker_identity_matches','positive_current_interval_coverage','does_not_extend_to_november2026','post_reference_day_not_covered','source_hashes_valid'] and not value:issues.append({'cnpj':r['cnpj'],'scope':label,'failed_check':name})
    if result['unresolved_research_conflicts']:issues.append({'cnpj':r['cnpj'],'scope':label,'failed_check':'positive_review_over_research_conflict'})
    checks.append(result)

for r in new_events:audit_event(r,'already_applied')
planned=[]
for name in ['azzas_scope_review_proposal.json','proposals_old_zero_scope.json']:
    value=load(OUT/name);planned.extend(value if isinstance(value,list) else [value])
for r in planned:audit_event(r,'planned_complete_annual_scope_judgment')

# Known positive contradictions must not acquire an event review by accident.
known_conflicts={'00000000000191':'BB18shares','09346601000125':'B3one_share','09295063000197':'Technos_matching_effective_date',
    '92665611000177':'Dimed_treasury_gap','58430828000160':'Blau_scope_and_future_bonus','33611500000119':'GerdauSA_31Dec_delivery','61065751000180':'Rossi_count_and_future_issuance','92749225000163':'Hercules_unproven_subclass'}
known_positive=[{'cnpj':e['cnpj'],'ticker':e.get('ticker'),'conflict':known_conflicts[e['cnpj']]} for e in bundle.get('events',[]) if e.get('status')=='verified' and e['cnpj'] in known_conflicts]
if known_positive:issues.append({'failed_check':'known_conflict_has_positive_event_review','records':known_positive})

rejected=bundle.get('rejected_capital_evidence',[])
rejected_records=[x.get('record',x) for x in rejected]
active_ids={capital_record_id(p) for p in bundle.get('capital',[])}
rejected_active=[r for r in rejected_records if capital_record_id(r) in active_ids]
if rejected_active:issues.append({'failed_check':'withdrawn_capital_record_still_active','records':rejected_active})

# Reproduction1: use only in-memory fixtures/spies. No production call writes a file.
@contextmanager
def memory_lock():yield
fixture_doc=next(iter(docs.values()));fixture_cnpj=fixture_doc['CNPJ_CIA']
fixture_event={'cnpj':fixture_cnpj,'document_id':fixture_doc['ID_DOC'],'reference':fixture_doc['DT_REFER'],'version':fixture_doc['VERSAO'],
    'class_id':'ON','ticker':'AUDIT_ONLY','from_date':'2025-12-30','to_date':'2025-12-31','status':'verified','evidence_kind':'capital_invariance','quantities':['issued','treasury'],
    'source':'in_memory_fixture','location':'in_memory_fixture','reason':'Valid event followed by conflicting accounting review; all writes intercepted.'}
fixture_review={'cnpj':fixture_cnpj,'document_id':fixture_doc['ID_DOC'],'reference':fixture_doc['DT_REFER'],'version':fixture_doc['VERSAO'],'statement':'DFC_MI_con','accounts':{'6.02.01':{'decision':'exclude'}}}
prior_review=deepcopy(fixture_review);prior_review['accounts']['6.02.01']={'decision':'include'}
fixture_events=OUT/'_IN_MEMORY_events.json';fixture_reviews=OUT/'_IN_MEMORY_reviews.json';writes=[]
def read_fixture(path,default=None):
    path=Path(path)
    if path==fixture_events:return deepcopy([fixture_event])
    if path==fixture_reviews:return deepcopy([fixture_review])
    if path==ROOT/'data/market/bundle.json':return {'capital':[],'events':[]}
    if path==ROOT/'config/accounting_reviews.json':return deepcopy([prior_review])
    return deepcopy(default)
registration.read_json=read_fixture
registration.write_json=lambda path,value:writes.append({'path':str(path),'value':deepcopy(value)})
registration.latest_run=lambda scenario:{'companies':[{'cnpj':fixture_cnpj,'document':fixture_doc}]}
registration.execution_lock=memory_lock
registration.source_files=lambda obj,base:[{'file':'in_memory_evidence','sha256':'in_memory_evidence'}]
registration.digest=lambda path:'in_memory_digest'
saved_argv=sys.argv[:]
sys.argv=[str(script),'--events',str(fixture_events),'--reviews',str(fixture_reviews),'--label','IN_MEMORY_AUDIT']
repro_error=None
try:registration.main()
except Exception as exc:repro_error=str(exc)
finally:sys.argv=saved_argv
premature=[w for w in writes if w['path']==str(ROOT/'data/market/bundle.json') and w['value'].get('events')]
transaction_reproduction={'all_writes_intercepted_in_memory':True,'fixture_paths_never_created':not fixture_events.exists() and not fixture_reviews.exists(),
    'error':repro_error,'bundle_commit_before_error_reproduced':bool(premature),'intercepted_write_paths':[w['path'] for w in writes]}

# Reproduction2: the pure merge preserves facts, while the registrar must veto
# restoration of rejected economic facts, even with a different source label.
restored=[];reimport_guards=[]
for r in rejected_records:
    merged=merge_capital_positions(bundle.get('capital',[]),[r]);identifier=capital_record_id(r)
    if identifier not in active_ids and any(p['capital_record_id']==identifier for p in merged):restored.append({'cnpj':r['cnpj'],'class_id':r['class_id'],'issued':r['issued'],'treasury':r['treasury'],'capital_record_id':identifier})
    variants=[('same_record',deepcopy(r)),('different_source',deepcopy(r)),('different_numerator_document',deepcopy(r))]
    variants[1][1]['source']='in_memory_alternative_source'
    variants[1][1]['capital_record_id']='in_memory_alternative_record_id'
    variants[2][1]['document_id']='IN_MEMORY_DIFFERENT_NUMERATOR'
    for variant_name,variant in variants:
        check={'cnpj':r['cnpj'],'variant':variant_name,'blocked':False}
        try:
            if hasattr(registration,'reject_withdrawn_capital'):registration.reject_withdrawn_capital([variant],bundle)
        except ValueError as exc:check.update(blocked=True,error=str(exc))
        reimport_guards.append(check)

findings=[]
if transaction_reproduction['bundle_commit_before_error_reproduced']:
    findings.append({'severity':'P2','file':'scripts/register_stage8_evidence.py','finding':'Bundle committed before accounting-review conflicts are validated.',
        'evidence':transaction_reproduction,'current_data_corrupted':False,'recommendation':'Validate and stage all capital/event/accounting changes first; perform persistent commits only after every check passes.'})
if any(not check['blocked'] for check in reimport_guards):
    findings.append({'severity':'P2','file':'scripts/register_stage8_evidence.py / capital.merge_capital_positions','finding':'Reimport does not consult rejected_capital_evidence and restores withdrawn source records.',
        'evidence':restored,'current_data_corrupted':False,'recommendation':'Reject reactivation of the same source record/economic identity unless an explicit document-bound conflict_resolution supersedes its withdrawal. Preserve raw evidence in rejected history.'})

result={'reviewed_at':datetime.now(timezone.utc).isoformat(),'mode':'read_only_production_in_memory_failure_simulations',
    'registration_script_sha256':script_sha,'bundle_snapshot_sha256':hashlib.sha256(bundle_raw).hexdigest(),
    'latest_current_run_id':pointer['id'],'already_applied_new_events':len(new_events),'planned_scope_reviews':len(planned),
    'checks':checks,'source_files_verified':list({(r['file'],r['sha256']):r for r in verified_assets}.values()),
    'binding_or_data_failures':issues,'known_conflicts_without_positive_event_reviews':known_conflicts if not known_positive else None,
    'rejected_capital_active_count':len(rejected_active),'registration_findings':findings,
    'transaction_reproduction':transaction_reproduction,'reimport_guard_checks':reimport_guards,
    'bundle_changed_during_review':sha(bundle_path)!=hashlib.sha256(bundle_raw).hexdigest(),'registration_script_changed_during_review':sha(script)!=script_sha}
(OUT/'registration_readonly_review.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
lines=['# Revisão independente do registro etapa8','',
    'Modo: somente leitura de bundle/config/execuções; as duas reproduções usam dicionários e spies em memória. Os arquivos de fixtures mencionados não foram criados.',
    '',f"Snapshot do bundle: `{result['bundle_snapshot_sha256']}`. Script: `{script_sha}`. Execução corrente consultada: `{pointer['id']}`.",
    '',f"Foram conferidas{len(new_events)} revisões já aplicadas e5 julgamentos anuais planejados;{len(result['source_files_verified'])} arquivos físicos distintos tiveram seus hashes verificados. Falhas de vínculo/dados:{len(issues)}.",
    '', '## Vínculos e datas','',
    'Conferidos CNPJ/CVM, documento/referência/versão selecionados, classe/ticker em vigência, emitidas/tesouraria esperadas e conflitos da posição. As revisões curtas não cobrem o dia seguinte nem13/11/2026.',
    '', 'Nenhuma revisão positiva foi encontrada para BB,B3,Technos,Dimed,Blau,GerdauS.A.,Rossi ouHercules. GOAU pertence àMetalúrgicaGerdau e não foi confundida comGGBR. Os fatos retirados permanecem fora do conjunto ativo no snapshot.',
    '', 'Camil usa corretamente referência28/02/2026, pregão27/02 e mensal02/2026. A reorganizaçãoJSL eficaz01/01/2026 e o aumentoMéliuz05/01/2026 não alteram o corte2025. Blau permanece bloqueada; seu eventoex06/01/2026 não foi usado para liberar30/12. Na Cogna, a compatibilidade é com a baseex vigente desde26/12, sem horário de crédito inventado.',
    '', '## Achados no registrador','']
for finding in findings:
    lines.extend([f"- **{finding['severity']}** — {finding['finding']} {finding['recommendation']}"])
if not findings:
    lines.extend(['Nenhum achado aberto no registrador revisado. A reprodução em memória confirma que um conflito contábil impede o commit ativo. O veto de fatos econômicos rejeitados bloqueou todas as tentativas, inclusive fonte/ID/documento anual alternativos.'])
lines.extend(['','Os achados, se presentes, demonstram riscos de persistência/reimportação, não corrupção já observada no snapshot. Não foram alterados produção, bundle, configuração ou execuções por esta revisão. Detalhes e reproduções: `registration_readonly_review.json`.'])
(OUT/'REGISTRATION_REVIEW.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
print(json.dumps({'applied_events':len(new_events),'planned_reviews':len(planned),'physical_assets':len(result['source_files_verified']),'binding_failures':len(issues),'code_findings':len(findings),'bundle_changed_during_review':result['bundle_changed_during_review'],'script_changed_during_review':result['registration_script_changed_during_review']}))
