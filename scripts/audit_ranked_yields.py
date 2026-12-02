"""Reconcilia todos os yields do run com a DFC estruturada e a memória de mercado."""
import argparse
from collections import Counter
import csv
from datetime import date
from decimal import Decimal
import hashlib
from pathlib import Path
import sys
import unicodedata
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from fcf.storage import latest_run, read_json

SCALES = {'UNIDADE': 1, 'UNIDADES': 1, 'MIL': 1000, 'MILHAO': 1_000_000, 'MILHOES': 1_000_000}


def normalize(text):
    return unicodedata.normalize('NFKD', text.upper()).encode('ascii', 'ignore').decode()


def amount(row):
    value, scale, currency = row
    assert normalize(currency) in {'REAL', 'REAIS', 'BRL'}
    return Decimal(value) * SCALES[normalize(scale)]


def relevant_rows(run, companies):
    keys = {(c['document']['archive'], c['statement']) for c in companies}
    wanted = {(c['document']['archive'], c['statement'], c['cnpj'], c['cvm'].zfill(6),
               c['document']['DT_REFER'], c['document']['VERSAO']) for c in companies}
    hashes = {s['name']: s['sha256'] for s in run['sources']}
    rows = {}
    for archive in sorted({k[0] for k in keys}):
        path = ROOT / 'data/raw' / archive
        with path.open('rb') as file:
            assert hashlib.file_digest(file, 'sha256').hexdigest() == hashes[archive], archive
        with ZipFile(path) as z:
            for _, statement in sorted(k for k in keys if k[0] == archive):
                member = f'dfp_cia_aberta_{statement}_{archive[-8:-4]}.csv'
                with z.open(member) as file:
                    from io import TextIOWrapper
                    for r in csv.DictReader(TextIOWrapper(file, encoding='latin-1'), delimiter=';'):
                        cnpj = ''.join(ch for ch in r['CNPJ_CIA'] if ch.isdigit()).zfill(14)
                        key = (archive, statement, cnpj, r['CD_CVM'].zfill(6), r['DT_REFER'], r['VERSAO'])
                        if key in wanted:
                            rows.setdefault(key, set()).add((r['CD_CONTA'], r['DS_CONTA'], r['VL_CONTA'],
                                                           r['ESCALA_MOEDA'], r['MOEDA'], r['DT_INI_EXERC'], r['DT_FIM_EXERC']))
    return rows


def check_equal(expected, recorded):
    difference = abs(expected - Decimal(str(recorded)))
    assert difference <= max(Decimal('0.000001'), abs(expected) * Decimal('1e-14')), (expected, recorded)


def reconcile(c, rows):
    d, f, m = c['document'], c['flow'], c['market']
    key = (d['archive'], c['statement'], c['cnpj'], c['cvm'].zfill(6), d['DT_REFER'], d['VERSAO'])
    assert rows[key] and len({a['code'] for a in f['accounts']}) == len(f['accounts'])
    start, end = f['period']['start'], f['period']['end']
    source = {r[:5] for r in rows[key] if r[5:] == (start, end)}
    ledger = {(a['code'], a['description'], a['raw_value'], a['scale'], a['currency']) for a in f['accounts']}
    assert all(r in source for r in ledger), ledger - source
    required = {r for r in source if r[0] == '6.01' or r[0] == '6.02' or r[0].startswith('6.02.')}
    assert required <= ledger, required - ledger
    operating, = [amount(r[2:]) for r in ledger if r[0] == '6.01']
    capex, selected = Decimal(0), []
    for a in f['accounts']:
        if a['decision'] not in {'include', 'components'}:
            continue
        raw = amount((a['raw_value'], a['scale'], a['currency']))
        check_equal(raw, a['value_brl'])
        if a['decision'] == 'components':
            opening = a['component_review']
            pieces = [(p['decision'], amount((p['raw_value'], p['scale'], p['currency']))) for p in opening['components']]
            assert sum(value for _, value in pieces) == raw
            assert all(value <= 0 for decision, value in pieces if decision == 'include')
            contribution = sum(-value for decision, value in pieces if decision == 'include')
        else:
            assert raw <= 0, a
            contribution = -raw
        check_equal(contribution, a['capex_contribution'])
        if contribution:
            selected.append(a['code'])
        capex += contribution
    assert not any(x.startswith(y + '.') for x in selected for y in selected)
    free = operating - capex
    for amount_computed, amount_recorded in [(operating, f['fco']), (capex, f['capex']), (free, f['fcf'])]:
        check_equal(amount_computed, amount_recorded)
    capital, dates = Decimal(0), set()
    assert m['valuation_state'] == 'complete' and all(m['checks'].values()) and not m['issues']
    assert len({v['class_id'] for v in m['classes']}) == len(m['classes'])
    assert len({v['ticker'] for v in m['classes']}) == len(m['classes'])
    quantities = {'ON': [0, 0], 'PN': [0, 0]}
    for v in m['classes']:
        issued, treasury, price = (Decimal(str(v[k])) for k in ('issued', 'treasury', 'price'))
        assert issued == issued.to_integral_value() and treasury == treasury.to_integral_value()
        assert issued >= treasury >= 0 and price > 0 and v['currency'] == 'BRL' and v['adjusted'] is False
        assert v['price_source'] and v['identity_source']
        if not (v.get('quantity_source') or v.get('quantity_sources')):
            assert c['capital_raw'] and m['evidence']['capital_scale_source'] and m['evidence']['classes_source']
        quantities[v['kind']][0] += issued
        quantities[v['kind']][1] += treasury
        dates.add(v['price_date'])
        assert (date.fromisoformat(d['DT_REFER']) - date.fromisoformat(v['price_date'])).days in range(8)
        contribution = (issued - treasury) * price
        assert contribution == Decimal(v['value_exact'])
        capital += contribution
    if not m.get('capital_reconciliation'):
        raw, = c['capital_raw']
        scale = Decimal(str(m['evidence']['capital_scale']))
        for kind, label in [('ON', 'ORDIN'), ('PN', 'PREF')]:
            assert quantities[kind] == [Decimal(raw[f'QT_ACAO_{label}_{suffix}'])*scale for suffix in ('CAP_INTEGR', 'TESOURO')]
    assert len(dates) == 1 and capital > 0 and capital == Decimal(m['market_cap_exact'])
    check_equal(capital, m['market_cap'])
    result = 100 * free / capital
    check_equal(result, c['yield_percent'])
    return dict(rank=c['rank'], cnpj=c['cnpj'], company=c['name'], document=d['ID_DOC'],
                version=d['VERSAO'], statement=c['statement'], reference=d['DT_REFER'],
                quote_date=next(iter(dates)), dfc_rows_matched=len(ledger),
                capex_codes=','.join(selected), classes=len(m['classes']), fco=operating,
                capex=capex, fcf=free, market_cap=capital, recomputed_yield=result,
                published_yield=c['yield_percent'], absolute_delta_pp=abs(result-Decimal(str(c['yield_percent']))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', help='Identificador de uma execução retrospectiva preservada')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    run = read_json(ROOT / 'data/runs' / args.run / 'results.json') if args.run else latest_run()
    assert run['scenario'] == 'current'
    companies = sorted((c for c in run['companies'] if c['yield_percent'] is not None), key=lambda c: c['rank'])
    rows = relevant_rows(run, companies)
    records, errors = [], []
    for c in companies:
        try:
            records.append(reconcile(c, rows))
        except (AssertionError, KeyError, ValueError) as exc:
            errors.append((c['cnpj'], c['name'], repr(exc)))
    if errors:
        for failure in errors:
            print(failure)
        raise SystemExit(1)
    assert len(records) == run['calculated']
    assert [r['rank'] for r in records] == list(range(1, len(records) + 1))
    assert [r['published_yield'] for r in records] == sorted((r['published_yield'] for r in records), reverse=True)
    with args.output.open('x', encoding='utf-8-sig', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=list(records[0]), delimiter=';')
        writer.writeheader()
        writer.writerows(records)
    print(run['id'], len(records), 'yields;', sum(r['dfc_rows_matched'] for r in records), 'linhas DFC;',
          sum(r['classes'] for r in records), 'classes; erro absoluto máximo em pontos percentuais:',
          max(r['absolute_delta_pp'] for r in records))
    print('Sinais:', Counter((p > 0)-(p < 0) for r in records if (p := r['published_yield']) is not None))


if __name__ == '__main__':
    main()
