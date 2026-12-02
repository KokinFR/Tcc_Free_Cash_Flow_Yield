"""Inventaria as provas que faltam no último fechamento sem alterar os runs."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
from io import TextIOWrapper
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from fcf.normalization import text

BASE = ROOT / 'docs/evidencias/estabilizacao'
PREVIOUS = BASE / 'report_20261117T180453085529/latest_class_audit.csv'
STRONG_SUBJECT = re.compile(r'GRUPAME|BONIFICA|RECOMPRA|ACOES EM TESOUR|AUMENTO.{1,9}CAPITAL|'
                            r'REDUCAO.{1,9}CAPITAL|CANCELAMENTO.{1,9}AC|CAPITAL SOCIAL|'
                            r'ENCERRAMENTO.{1,30}AQUISICAO|ACAO DE PROPRIA|PROPRIA EMISSAO')


def rows(path, member):
    with ZipFile(path) as archive, archive.open(member) as binary:
        return list(csv.DictReader(TextIOWrapper(binary, encoding='latin-1'), delimiter=';'))


def cnpj(value):
    return re.sub(r'\D', '', value).zfill(14)


def group(rows_to_group, cutoff):
    result = defaultdict(list)
    for row in rows_to_group:
        if row['Data_Entrega'][:10] <= cutoff:
            result[cnpj(row['CNPJ_Companhia'])].append(row)
    return result


def write_csv(path, records):
    with path.open('x', encoding='utf-8-sig', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=list(records[0]), delimiter=';')
        writer.writeheader()
        writer.writerows(records)


def latest_month(rows_for_company):
    return max((r['Data_Referencia'][:7] for r in rows_for_company), default='')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', default='20261117T153420_a1e40c3d')
    parser.add_argument('--sources', type=Path, default=BASE / 'latest_20261117')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    run = json.loads((ROOT / 'data/runs' / args.run / 'results.json').read_text(encoding='utf-8'))
    assert run['scenario'] == 'latest'
    cutoff = run['as_of']
    with PREVIOUS.open(encoding='utf-8-sig', newline='') as file:
        previous = {(r['cnpj'], r['class']): r for r in csv.DictReader(file, delimiter=';')}
    vlmo = args.sources / 'vlmo_cia_aberta_2026.zip'
    ipe = args.sources / 'ipe_cia_aberta_2026.zip'
    reports = group(rows(vlmo, 'vlmo_cia_aberta_2026.csv'), cutoff)
    events = group(rows(ipe, 'ipe_cia_aberta_2026.csv'), cutoff)
    cases, cohort, candidate_docs = [], [], []
    for c in run['companies']:
        if c['eligibility']['state'] != 'eligible' or c['yield_percent'] is not None:
            continue
        cid = c['cnpj']
        fcf = c['flow']['fcf'] is not None
        market = c['market']
        checks = market['checks']
        complete_quartet = fcf and all(checks.get(k) is True for k in ('identity', 'quantities', 'prices'))
        cases.append({'cnpj': cid, 'companhia': c['name'], 'documento': c['document']['ID_DOC'],
                      'causa_principal': c['blockers']['primary']['requirement'], 'fcf_disponivel': fcf,
                      'identidade': checks.get('identity'), 'quantidades': checks.get('quantities'),
                      'precos': checks.get('prices'), 'eventos': checks.get('events'), 'data_capital': checks.get('capital_date'),
                      'grupo_temporal_prioritario': complete_quartet, 'impedimentos': ' | '.join(c['issues'])})
        if not complete_quartet:
            continue
        month = latest_month(reports[cid])
        exact = [d for d in reports[cid] if d['Data_Referencia'][:7] == month]
        november = [d for d in events[cid] if '2026-11-01' <= d['Data_Referencia'][:10] <= cutoff]
        prioritized = [d for d in november if STRONG_SUBJECT.search(text(' '.join(d[k] for k in ('Assunto', 'Tipo', 'Especie', 'Categoria'))))]
        for d in prioritized:
            candidate_docs.append({'cnpj': cid, 'companhia': c['name'], 'referencia': d['Data_Referencia'][:10],
                                   'entrega': d['Data_Entrega'][:10], 'assunto': d['Assunto'], 'url': d['Link_Download']})
        for cls in market['classes']:
            old = previous[(cid, cls['class_id'])]
            for key in ('ticker', 'position_date', 'price_date'):
                assert (cls.get(key) or '') == old[key], (cid, cls['class_id'], key)
            end = cls['price_date']
            cohort.append({'cnpj': cid, 'companhia': c['name'], 'classe': cls['class_id'], 'ticker': cls['ticker'],
                           'posicao': cls['position_date'], 'vigencia_ate': old['position_valid_to'], 'pregao': end,
                           'emitidas_na_posicao': cls['issued_exact'], 'tesouraria_na_posicao': cls['treasury_exact'],
                           'mes_ultimo_vlmo_consolidado': month, 'mes_vlmo_alcanca_pregao': bool(month and month == end[:7]),
                           'vlmo_ultimo_link': ' | '.join(d['Link_Download'] for d in exact),
                           'formulario_proprio_anterior_identificado': bool(old['monthly_position']),
                           'ipe_novembro_documentos': len(november), 'ipe_priorizados': len(prioritized),
                           'prova_necessaria': ' | '.join(x['needed'] if isinstance(x, dict) else x
                                                        for x in json.loads(old['required_evidence']))})
    out = args.output
    out.mkdir(parents=True, exist_ok=True)
    write_csv(out / 'companhias_elegiveis_pendentes.csv', cases)
    write_csv(out / 'classes_e_prova_necessaria.csv', cohort)
    write_csv(out / 'ipe_assuntos_priorizados.csv', candidate_docs)
    names = {c['cnpj'] for c in cohort}
    month_summary = Counter(latest_month(reports[cid]) or 'ausente' for cid in names)
    result = {'run': run['id'], 'cutoff': cutoff, 'eligible_pending': len(cases),
              'causes': dict(Counter(c['causa_principal'] for c in cases)),
              'priority_companies': len(names), 'priority_classes': len(cohort),
              'target_quotes': dict(Counter(c['pregao'] for c in cohort)),
              'capital_positions': dict(Counter(c['posicao'] for c in cohort)),
              'vlmo_latest_month_by_company': dict(month_summary),
              'own_form_previously_found_classes': sum(c['formulario_proprio_anterior_identificado'] for c in cohort),
              'vlmo_report_month_reaches_target_classes': sum(c['mes_vlmo_alcanca_pregao'] for c in cohort),
              'ipe_november_total': sum(1 for cid in names for d in events[cid] if '2026-11-01' <= d['Data_Referencia'][:10] <= cutoff),
              'ipe_prioritized': len(candidate_docs),
              'sources_sha256': {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                                 for p in (vlmo.resolve(), ipe.resolve(), PREVIOUS)}}
    with (out / 'triagem.json').open('x', encoding='utf-8') as file:
        json.dump(result, file, ensure_ascii=False, indent=2)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
