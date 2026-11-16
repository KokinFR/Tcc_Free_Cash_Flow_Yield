"""Anotações integráveis de pesquisa; não registra nem remove pesquisa anterior."""
from pathlib import Path
from datetime import datetime, timezone
from collections import defaultdict
import copy
import hashlib
import json
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/evidencias/etapa9/capital'
sys.path.insert(0, str(ROOT / 'scripts'))
from register_stage8_evidence import source_files
def load(p): return json.loads(p.read_text(encoding='utf-8-sig'))
cache = {}
def sha(p):
    if p not in cache: cache[p] = hashlib.sha256(p.read_bytes()).hexdigest()
    return cache[p]
file_index = defaultdict(list)
for line in subprocess.run(['rg', '--files', 'docs', 'data'], cwd=ROOT, capture_output=True, text=True, encoding='utf-8', check=True).stdout.splitlines():
    p = ROOT / line
    file_index[p.name].append(p)
unresolved = []
def normalize(s):
    if not isinstance(s, dict) or not s.get('file') or not s.get('sha256'): return None
    raw = Path(s['file']); candidates = [raw] if raw.is_absolute() else [ROOT / raw]
    candidates.extend(file_index.get(raw.name, []))
    match = next((p for p in candidates if p.is_file() and sha(p) == s['sha256']), None)
    if match is None:
        unresolved.append({'file': s['file'], 'sha256': s['sha256'], 'url': s.get('url')}); return None
    return {**s, 'file': match.resolve().relative_to(ROOT.resolve()).as_posix()}
def unique(sources):
    valid = [normalize(s) for s in sources]
    return list({json.dumps(s, sort_keys=True, ensure_ascii=False): s for s in valid if s}.values())
def collect_sources(obj):
    out = []
    if isinstance(obj, dict):
        if obj.get('file') and obj.get('sha256'):
            out.append({k: v for k, v in obj.items() if k in ['file','sha256','url','pages','kind','role','source_document','reference','disclosed_at','version']})
        for v in obj.values():
            if isinstance(v, (dict, list)): out.extend(collect_sources(v))
    elif isinstance(obj, list):
        for v in obj: out.extend(collect_sources(v))
    return out

findings = load(OUT / 'findings.json')
aux = load(OUT / 'latest_b3/review.json')
current = load(ROOT / 'data/runs/20261115T012614_c081c348/results.json')
latest = load(ROOT / 'data/runs/20261115T012742_2ccf3310/results.json')
latest_companies = {c['cnpj']: c for c in latest['companies']}
bundle = load(ROOT / 'data/market/bundle.json')
proposals = []
for name in ['temporal_original_proposals','temporal_ready_proposals','temporal_additional_proposals','pgmn_price_quantity_proposal']:
    proposals.extend(load(OUT / (name + '.json'))['events'])
updates = []
now = datetime.now(timezone.utc).isoformat()
for r in findings['findings']:
    cid = r['cnpj']; d = r['annual_document']; status = r['research_status']
    old = [x for x in bundle.get('capital_event_research', []) if x.get('cnpj') == cid and x.get('scenario') == 'current']
    sources = collect_sources(r['annual_physical_source']) + collect_sources(r['new_source_attempts']) + collect_sources(r['capital_proposals'])
    sources.extend(collect_sources([x.get('supporting_sources', []) for x in old]))
    sources.extend(collect_sources([x for x in proposals if x['cnpj'] == cid]))
    conflict = 'conflict' in status
    positive = status in {'proposed_temporal', 'proposed_temporal_accounting_independent'}
    missing = [] if positive else [{'requirement': 'quantities' if conflict else 'events', 'needed': r['specific_information_needed']}]
    if status == 'proposed_temporal_accounting_independent':
        missing = [{'requirement': 'fcf_accounting', 'needed': r['specific_information_needed']}]
    if cid == '06626253000151':
        missing = [{'requirement': 'events_price_quantity_scope', 'needed': r['specific_information_needed']}]
    record = {'cnpj': cid, 'name': r['name'], 'scenario': 'current', 'cvm': d['CD_CVM'], 'document_id': d['ID_DOC'],
        'reference': d['DT_REFER'], 'version': d['VERSAO'], 'baseline_run': current['id'],
        'status': 'conflict' if conflict else 'verified' if positive else 'partial',
        'classification': status, 'required_interval': ['2025-12-30','2025-12-31'],
        'class_intervals': [{k: s[k] for k in ['class_id','ticker','issued','treasury','outstanding','position_date','price_date','reconciliation_interval']} for s in r['classes']],
        'expected_quantities': [{k: s[k] for k in ['class_id','kind','issued','treasury']} for s in r['classes']],
        'finding': r['finding'], 'missing_information': missing,
        'conflicts': [x for x in (r['finding'],) if conflict], 'supporting_sources': unique(sources),
        'source_attempts': [{'metadata_file': a['metadata_file'], 'url': a['url'], 'status': a['status'],
                            'reference': a['ipe']['Data_Referencia'], 'disclosed_at': a['ipe']['Data_Entrega'],
                            'attempts': a['attempts']} for a in r['new_source_attempts']],
        'proposal_files': r['proposal_files'], 'reviewed_at': now, 'stage': '9',
        'financial_values_changed_by_annotation': False, 'preserve_prior_research': True}
    if cid == '00864214000106':
        record['resolved_observations'] = [{'requirement': 'share_plan_deliveries_2025', 'status': 'resolved_no_transfer',
            'finding': 'Nota12p105–107: programa5 encerrado20/05/2025 sem transferência deunits por desempenho; programas6–8 comvesting2026–28; nenhuma opção exercível/expirada2025. Remover a exigência genérica de datasILP2025, preservando a pendência específica de alienação da nota27.2(1).'}]
    updates.append(record)

for row in aux['rows']:
    cid = row['cnpj']; c = latest_companies[cid]; d = c['document']; sources = list(row['sources'])
    intervals = []; positions = []; missing = []; comparisons = []
    composition = row.get('capital_stock_composition') or {}
    b3 = {}
    for item in composition.get('results', []):
        k = 'ON' if item.get('describle') == 'Ordinárias' else 'PN' if item.get('describle') == 'Preferenciais' else None
        if k:
            try: b3[k] = int(item['value'].replace('.', '').replace(',', ''))
            except (KeyError, ValueError): pass
    for s in c['market']['classes']:
        start = s.get('position_date'); finish = s.get('price_date'); cls = s['class_id']
        intervals.append({'class_id': cls, 'ticker': s.get('ticker'), 'from_date': start, 'to_date': finish,
                          'issued': str(s.get('issued')), 'treasury': str(s.get('treasury')), 'basis': 'class_position_to_actual_quote'})
        missing.append({'requirement': 'events', 'class_id': cls,
            'needed': f'Conciliar emitidas e próprias de{cls}/{s.get("ticker")} entre posição{start} ({s.get("issued")}emitidas/{s.get("treasury")}próprias) e fechamento{finish}, com atos efetivos e livro próprio/movimentação datada de todo esse intervalo; aprovação de programa não é operação e resposta vazia não é invariância.'})
        if not any(x.get('requirement') == 'capital_date' and x.get('class_id') == cls for x in missing):
            missing.append({'requirement': 'capital_date', 'class_id': cls,
                'needed': f'Comprovar vigência da quantidade exata de{cls} até{finish}; rótuloB3{composition.get("title")} e informação recebida{row.get("shareholder_information_received")} não são data de posição. TesourariaB3 é percentual arredondado, não saldo exato.'})
        for p in s.get('position_records', []):
            positions.append({k: p.get(k) for k in ['class_id','position_date','valid_from','valid_to','issued','treasury','precision','source','location','capital_document_id','capital_document_type','capital_document_version','source_reference']})
            provenance = p.get('unit_evidence', {}).get('provenance', {})
            if provenance.get('package_sha256'):
                name = re.search(r'([A-Za-z0-9_]+\.zip)', p.get('location', ''))
                if name:
                    sources.append({'file': name.group(1), 'sha256': provenance['package_sha256'], 'url': p['source'],
                                    'kind': 'primary_native_capital_position_package', 'source_document': p.get('unit_evidence', {}).get('source_document')})
        if s.get('kind') in b3 and sum(x.get('kind') == s.get('kind') for x in c['market']['classes']) == 1:
            difference = b3[s['kind']] - int(s['issued'])
            comparisons.append({'class_id': cls, 'primary_issued': str(s['issued']), 'primary_position_date': start,
                 'b3_issued': str(b3[s['kind']]), 'b3_label_date_not_effective_position': composition.get('title'),
                 'difference': str(difference), 'same_date_conflict_asserted': False,
                 'interpretation': 'Diferença auxiliar exige identificar eventos/vigência; não se trata de fontes simultâneas demonstradas.' if difference else 'Concordância nominal não demonstra invariância durante o intervalo.'})
            if difference:
                missing.append({'requirement': 'issued_event_reconciliation', 'class_id': cls,
                    'needed': f'Identificar documentalmente a diferença de{difference}emitidas: ponto primário{start}={s["issued"]} versus rótuloB3{composition.get("title")}={b3[s["kind"]]}; obter ato, divulgação e eficácia separados, sem tratar rótulo como fechamento.'})
    identity_issue = row['status'] == 'identity_unavailable_or_mismatch'
    if identity_issue:
        missing.insert(0, {'requirement': 'auxiliary_identity', 'needed': 'B3GetDetail/CVM6343 retornaTUPY eCNPJ84.683.374/0003-00, enquanto o vínculo anual/FCA usa84.683.374/0001-49. Comprovar vínculo matriz/filial para essa fonte antes de utilizá-la. Não invalida por si a identidadeFCA nem o histórico.'})
    updates.append({'cnpj': cid, 'name': c['name'], 'scenario': 'latest', 'cvm': d['CD_CVM'], 'document_id': d['ID_DOC'],
        'reference': d['DT_REFER'], 'version': d['VERSAO'], 'baseline_run': latest['id'],
        'requested_date': latest['as_of'], 'actual_price_dates': sorted({s.get('price_date') for s in c['market']['classes']} - {None}),
        'status': 'partial', 'classification': 'auxiliary_identity_branch_mismatch' if identity_issue else 'source_limitation_exact_treasury_and_temporal_bridge',
        'required_interval': [min(x['from_date'] for x in intervals), max(x['to_date'] for x in intervals)],
        'class_intervals': intervals, 'capital_positions': positions, 'auxiliary_comparisons': comparisons,
        'conflicts': [], 'missing_information': missing, 'supporting_sources': unique(sources),
        'provider_treasury_observation': row.get('treasury_rows'), 'provider_capital_label': composition,
        'provider_date_interpretation': row.get('date_interpretation'),
        'finding': 'Fontes auxiliares preservadas porURL/hash/coleta; percentuais e datas de aprovação/recebimento não promovidos a quantidade/data efetiva. Nenhuma conclusão positiva ou yield acrescentado por esta anotação.',
        'reviewed_at': now, 'stage': '9', 'financial_values_changed_by_annotation': False,
        'preserve_prior_research': True})

result = {'research': updates, 'baseline_runs': {'current': current['id'], 'latest': latest['id']},
          'merge_policy': 'append_history_keep_prior_records_select_latest_review_by_context; annotations_do_not_change_financial_values',
          'created_at': now, 'active_records_modified': False, 'unresolved_legacy_source_paths': list({json.dumps(r, sort_keys=True): r for r in unresolved}.values())}
checked = source_files(updates, OUT)
result['physical_source_references_verified'] = len(checked)
(OUT / 'research_updates.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({'records': len(updates), 'current': sum(x['scenario']=='current' for x in updates),
                  'latest': sum(x['scenario']=='latest' for x in updates), 'physical_source_refs_verified': len(checked),
                  'unresolved_legacy_source_paths': len(result['unresolved_legacy_source_paths'])}, ensure_ascii=True))
