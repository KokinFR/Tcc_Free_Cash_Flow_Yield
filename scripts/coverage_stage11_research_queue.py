"""Fila de pesquisa contábil isolada; não altera configuração, runs ou fontes.

O filtro de CNPJs é fornecido pelo processamento central após atualização oficial
da situação corrente. Grupos são somente hipóteses de coleta, não decisões.
"""
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
import argparse, csv, hashlib, json, re

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/evidencias/etapa11/coverage'

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False), encoding='utf-8')

def groups(accounts, issues):
    text = ' '.join(a.get('description', '') for a in accounts).casefold()
    result = []
    for group, words in [
        ('operacoes_descontinuadas', ['descontinuad']),
        ('fluxo_liquido_ou_compensacao', ['líquid', 'liquid', 'baixa', 'redução', 'reducao']),
        ('ativo_biologico', ['biológ', 'biolog', 'gado', 'florest']),
        ('direito_de_uso', ['direito de uso', 'arrendamento']),
        ('propriedade_para_investimento', ['propriedade', 'terras']),
        ('agregado_misto', ['outros', 'outras', 'partes relacionadas']),
        ('investimento_societario_financeiro', ['investid', 'subsidi', 'sps', 'scps', 'spes', 'debênt', 'debent', 'financiamento', 'investimento']),
        ('ativo_operacional_rotulo_curto', ['imobilizado', 'intangível', 'intangivel', 'óleo', 'oleo']),
    ]:
        if any(word in text for word in words):
            result.append(group)
    if any(i.startswith('dfc_') for i in issues):
        result.append('documento_demonstracao_anual_ausente')
    if 'capex_nao_identificado' in issues:
        result.append('capex_global_nao_identificado')
    if any(a.get('scale') == 'UNIDADE' for a in accounts):
        result.append('unidade_periodo_a_conferir')
    return result or ['abertura_documental_especifica']

def old_evidence():
    sources, findings = {}, {}
    for stage in ['etapa9', 'etapa10']:
        base = ROOT / 'docs/evidencias' / stage / 'coverage'
        manifest = base / 'source_manifest.json'
        if manifest.exists():
            for source in read(manifest):
                metadata = base / 'annual' / f"meta_{source['cnpj']}_{source['document_id']}.json"
                if metadata.exists():
                    original = read(metadata)
                    source = {**source, 'collected_at': original.get('collected_at'),
                              'preserved_attempts': original.get('attempts', [])}
                sources.setdefault(source['cnpj'], []).append(source)
        remaining = base / 'remaining_case_reviews.json'
        if remaining.exists():
            for item in read(remaining):
                findings.setdefault(item['cnpj'], []).append({'file': remaining.relative_to(ROOT).as_posix(), **item})
    accounting = ROOT / 'docs/evidencias/etapa10/accounting'
    dossier_file = accounting / 'case_dossiers.json'
    if dossier_file.exists():
        for dossier in read(dossier_file):
            binding = dossier.get('binding', {})
            if binding.get('cnpj') not in {'02421421000111', '52017473000103'}:
                continue
            company = binding['cnpj']
            findings.setdefault(company, []).append({'file': dossier_file.relative_to(ROOT).as_posix(),
                'specific_missing_information': dossier.get('missing'), **dossier})
            for manifest_name in ['source_manifest.json', 'preserved_source_manifest.json']:
                for source in read(accounting / manifest_name):
                    prefix = 'tim' if company == '02421421000111' else 'azte'
                    if prefix in (str(source.get('label', '')) + str(source.get('file', ''))).lower():
                        sources.setdefault(company, []).append(source)
    return sources, findings

def build(args):
    run_dir = ROOT / 'data/runs' / args.run
    matrix = read(run_dir / 'requirements_matrix.json')
    sources, findings = old_evidence()
    visible = None
    if args.visible_cnpjs:
        raw = read(Path(args.visible_cnpjs))
        visible = set(raw if isinstance(raw, list) else raw['cnpjs'])
    rows = []
    for row in matrix['rows']:
        flags = row['requirements']
        if not row['eligibility']['eligible'] or flags['fcf'] or not all(flags[k] for k in ['identity', 'quantities', 'prices']):
            continue
        if visible is not None and row['cnpj'] not in visible:
            continue
        accounts = [{k: a.get(k) for k in ['code', 'description', 'raw_value', 'scale', 'currency', 'blocks_fcf', 'blocking_issues']} for a in row['accounts'] if a['blocks_fcf']]
        prior = findings.get(row['cnpj'], [])
        # Uma rubrica global não identificada é pendência desconhecida, nunca zero.
        global_unknown = 'capex_nao_identificado' in row['accounting_issues']
        prior_missing = [p.get('specific_missing_information') or p.get('gap') for p in prior if p.get('specific_missing_information') or p.get('gap')]
        rows.append({
            'cnpj': row['cnpj'], 'name': row['name'], 'document': row['document'],
            'statement': row['statement'], 'annual_period': row.get('annual_period'),
            'requirements': flags, 'accounting_issues': row['accounting_issues'],
            'all_company_issues': row.get('issues', []),
            'blocking_account_count': len(accounts), 'capex_global_unknown': global_unknown,
            'capex_value_semantics': 'unknown_not_zero' if global_unknown else 'requires_blocking_account_review',
            'required_accounts': accounts,
            'all_investing_accounts': [a for a in row['accounts'] if a['code'].startswith('6.02')],
            'research_groups_not_decisions': groups(accounts, row['accounting_issues']),
            'sources_already_obtained': sources.get(row['cnpj'], []),
            'previous_documented_findings': prior,
            'last_attempt': max([p['collected_at'] for p in sources.get(row['cnpj'], []) if p.get('collected_at')] or ['not_collected_in_previous_coverage_lots']),
            'specific_missing_information': prior_missing or [
                'Obter a DFC completa e notas do documento/versão selecionados; vincular cada fluxo ao escopo anual, natureza, caixa bruto e unidade. O total de CFI e adições patrimoniais não substituem pagamentos.'
            ],
            'lacuna_diagnosis': 'documented_specific_gap_reuse_prior_source' if prior else 'selected_primary_source_not_collected_in_previous_coverage_lots',
            'market_intervals': row.get('events', {}).get('class_intervals', []),
            'market_events_verified': flags.get('events'),
            'must_pair_with_capital_event_research': not flags.get('events', False),
        })
    rows.sort(key=lambda r: (bool(r['previous_documented_findings']), r['blocking_account_count'] if not r['capex_global_unknown'] else 999, r['cnpj']))
    result = {'created_at': datetime.now(timezone.utc).isoformat(), 'source_run': args.run,
              'matrix_sha256': hashlib.sha256((run_dir/'requirements_matrix.json').read_bytes()).hexdigest(),
              'population': 'official_current_activity_filtered' if visible is not None else 'baseline_historical_eligible_pending_current_activity_refresh',
              'official_current_filter_supplied': visible is not None, 'companies': len(rows),
              'research_group_counts_nonexclusive': dict(Counter(g for r in rows for g in r['research_groups_not_decisions'])), 'rows': rows}
    save(OUT / f'queue_{args.label}.json', result)
    with (OUT / f'queue_{args.label}.csv').open('w', encoding='utf-8-sig', newline='') as stream:
        keys = ['cnpj', 'name', 'document', 'statement', 'required_accounts', 'capex_global_unknown', 'research_groups_not_decisions', 'lacuna_diagnosis', 'specific_missing_information', 'sources_already_obtained', 'last_attempt', 'market_intervals']
        writer = csv.DictWriter(stream, fieldnames=keys, delimiter=';'); writer.writeheader()
        for row in rows:
            writer.writerow({key: json.dumps(row[key], ensure_ascii=False, allow_nan=False) if isinstance(row[key], (dict, list)) else row[key] for key in keys})
    print(json.dumps({k: v for k, v in result.items() if k != 'rows'}, ensure_ascii=True))

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--run', required=True)
    parser.add_argument('--visible-cnpjs')
    parser.add_argument('--label', default='baseline')
    build(parser.parse_args())
