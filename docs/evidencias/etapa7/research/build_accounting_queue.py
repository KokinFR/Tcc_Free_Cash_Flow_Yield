"""Fila documental por rubrica, derivada das execuções e sem alterar resultados."""
from pathlib import Path
from collections import Counter
import argparse
import csv
import json
import unicodedata

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent


def normalized(value):
    return ''.join(c for c in unicodedata.normalize('NFKD', value.upper()) if not unicodedata.combining(c))


def needed(account, issues):
    d = normalized(account.get('description', ''))
    if account.get('value_brl') is None and account.get('decision') in {'fco', 'include', 'ambiguous'}:
        return 'necessary_value_missing', 'Valor original necessário, moeda e escala na DFC do documento selecionado; ausência não é zero.'
    if any('hierarquia' in i or 'conflito_de_sinal' in i for i in issues):
        return 'hierarchy_or_sign_reconciliation', 'Abertura original de contas-pai e descendentes e conciliação dos sinais, para separar desembolso de entradas sem dupla contagem.'
    if 'PLANTIO' in d or 'TRATO' in d or 'BIOLOG' in d:
        return 'biological_vs_long_term_operating_cash', 'Conciliação da rubrica de caixa entre plantas portadoras/imobilizado e ativo biológico corrente; separar transferências, juros capitalizados, aquisição de ativos e itens sem caixa.'
    if ('AQUIS' in d or 'ADICO' in d) and any(w in d for w in ['VENDA', 'ALIENAC', 'LIQUID']):
        return 'gross_acquisition_cash_components', 'Desembolsos brutos operacionais separados de receitas de alienação/compensações, reconciliados à rubrica líquida.'
    if 'AQUIS' in d or 'ATIVO' in d:
        return 'asset_composition_and_cash_scope', 'Descrição e alocação da aquisição entre imobilizado, intangível, ativos circulantes, negócio/participação ou direito de uso, com vínculo ao caixa anual e sem duplicidade.'
    return 'unclassified_cash_flow', 'Abertura por natureza e sinal bruto da rubrica; demonstrar eventual componente de aquisição operacional ou sua ausência, com referência à DFC selecionada.'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scenario', choices=['current', 'latest'], default='current')
    parser.add_argument('--run')
    parser.add_argument('--label', default='baseline')
    args = parser.parse_args()
    rid = args.run or json.loads((ROOT / f'data/latest_{args.scenario}.json').read_text(encoding='utf-8'))['id']
    run = json.loads((ROOT / 'data/runs' / rid / 'results.json').read_text(encoding='utf-8'))
    companies, accounts = [], []
    for c in run['companies']:
        f, d = c['flow'], c['document']
        if f['fcf'] is not None:
            continue
        ready = c['market']['market_cap'] is not None
        identified = c.get('trading_status') == 'equity_identified'
        priority = 1 if ready else 2 if identified else 3
        pending = [a for a in f.get('accounts', []) if a.get('blocks_fcf') or
                   (a.get('decision') == 'ambiguous' and a.get('value_brl') != 0)]
        account_rows = []
        for a in pending:
            own = a.get('blocking_issues') or [i for i in f.get('issues', []) if i.endswith(':' + a['code'])]
            category, information = needed(a, own)
            row = {'priority': priority, 'scenario': args.scenario, 'run_id': rid,
                   'cnpj': c['cnpj'], 'cvm': c['cvm'], 'name': c['name'],
                   'trading_status': c.get('trading_status'), 'market_complete': ready,
                   'document_id': d['ID_DOC'], 'reference': d['DT_REFER'], 'version': d['VERSAO'],
                   'received': d['DT_RECEB'], 'statement': c.get('statement'),
                   'code': a['code'], 'description': a['description'], 'raw_value': a.get('raw_value'),
                   'scale': a.get('scale'), 'currency': a.get('currency'), 'value_brl': a.get('value_brl'),
                   'economic_decision': a.get('economic_decision', a.get('decision')),
                   'calculation_status': a.get('calculation_status'), 'blocking_issues': own,
                   'category': category, 'needed_information': information,
                   'document_source': d.get('LINK_DOC'), 'source_archive': d.get('archive'),
                   'existing_review_source': a.get('review_source')}
            accounts.append(row)
            account_rows.append(row)
        categories = {r['category'] for r in account_rows}
        ordered = ['necessary_value_missing', 'hierarchy_or_sign_reconciliation',
                   'gross_acquisition_cash_components', 'biological_vs_long_term_operating_cash',
                   'asset_composition_and_cash_scope', 'unclassified_cash_flow']
        primary = next((k for k in ordered if k in categories), 'annual_statement_or_document_gap')
        companies.append({'priority': priority, 'scenario': args.scenario, 'run_id': rid,
            'cnpj': c['cnpj'], 'name': c['name'], 'document': d, 'statement': c.get('statement'),
            'market_complete': ready, 'trading_status': c.get('trading_status'),
            'primary_accounting_cause': primary, 'accounting_issues': f.get('issues'),
            'document_selection_issues': d.get('selection_issues'),
            'statement_issues': c.get('statement_assessment', {}).get('issues'),
            'accounts': account_rows,
            'needed_information': 'Documento anual/DFC com conteúdo útil e aplicabilidade/escopo comprovados, ou correção documental específica às pendências registradas.' if not account_rows else None})
    companies.sort(key=lambda c: (c['priority'], c['cnpj']))
    accounts.sort(key=lambda c: (c['priority'], c['cnpj'], c['code']))
    summary = {'run_id': rid, 'scenario': args.scenario, 'pending_fcf_companies': len(companies),
        'ready_market_pending_fcf': sum(c['market_complete'] for c in companies),
        'identified_equity_pending_fcf': sum(c['trading_status'] == 'equity_identified' for c in companies),
        'blocking_account_rows': len(accounts),
        'company_primary_causes_exclusive': dict(Counter(c['primary_accounting_cause'] for c in companies)),
        'account_categories_nonexclusive_by_company': dict(Counter(c['category'] for c in accounts)),
        'priority_policy': '1: capitalização pronta; 2: ações identificadas; 3: demais registros consultáveis. Dentro de cada grupo, CNPJ e conta. Nenhum filtro por nome ou setor.'}
    prefix = OUT / f'accounting_queue_{args.label}_{args.scenario}'
    prefix.with_suffix('.json').write_text(json.dumps({'summary': summary, 'companies': companies, 'account_rows': accounts}, ensure_ascii=False, indent=2, allow_nan=False), encoding='utf-8')
    with prefix.with_suffix('.csv').open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(accounts[0]), delimiter=';')
        writer.writeheader()
        for row in accounts:
            values = {k: json.dumps(v, ensure_ascii=False, allow_nan=False) if isinstance(v, (dict, list)) else v for k, v in row.items()}
            writer.writerow({k: "'" + v if isinstance(v, str) and v.startswith(('=', '+', '-', '@', '\t', '\r')) else v for k, v in values.items()})
    print(json.dumps(summary, ensure_ascii=True))


if __name__ == '__main__':
    main()
