"""Pesquisa isolada latest após a confirmação explícita do recorte atual.

Não altera bundle, configurações, preços ou fontes preservadas. O arquivo de
população deve ser produzido somente depois da atualização oficial da etapa 11.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Lock

import httpx
import pypdfium2 as pdf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from fcf.storage import digest, now, read_json, write_json
from fcf.cvm_monthly import parse_own_monthly
from fcf.normalization import text

OUT = ROOT / 'docs/evidencias/etapa11/latest'
PRIOR = ROOT / 'docs/evidencias/etapa10/latest'
PDF_LOCK = Lock()


def select(run_id, population_file):
    run = read_json(ROOT / 'data/runs' / run_id / 'results.json')
    matrix = read_json(ROOT / 'data/runs' / run_id / 'requirements_matrix.json')
    population_path = Path(population_file)
    population = read_json(population_path)
    if not population.get('official_activity_updated'):
        raise ValueError('A população precisa confirmar atualização oficial prévia.')
    visible = set(population['visible_cnpjs'])
    ids = {r['cnpj'] for r in matrix['rows'] if r['cnpj'] in visible
           and all(r['requirements'][k] for k in ('fcf', 'identity', 'quantities', 'prices'))}
    old = {r['cnpj'] for r in read_json(PRIOR / 'individual_audit.json')['rows']}
    companies = [c for c in run['companies'] if c['cnpj'] in ids]
    fresh = [c for c in companies if c['cnpj'] not in old]
    OUT.mkdir(parents=True, exist_ok=True)
    source = read_json(PRIOR / 'ipe_2026_source.json')
    if digest(ROOT / source['file']) != source['sha256']:
        raise ValueError('Índice preservado diverge do hash.')
    # A coleta de hoje não é repetida sem fato novo. Data original fica visível.
    with zipfile.ZipFile(ROOT / source['file']) as z:
        member = next(n for n in z.namelist() if n.endswith('.csv'))
        all_rows = list(csv.DictReader(io.TextIOWrapper(z.open(member), encoding='latin-1'), delimiter=';'))
    selected = []
    cases = []
    for c in fresh:
        cid = c['cnpj']
        positions = [s['position_date'] for s in c['market']['classes'] if s.get('position_date')]
        start = min(positions)
        rows = [dict(r, cnpj=cid) for r in all_rows
                if re.sub(r'\D', '', r['CNPJ_Companhia']) == cid
                and r['Data_Entrega'][:10] <= run['as_of']
                and start[:7] + '-01' <= r['Data_Referencia'][:10] <= run['as_of']]
        monthly = [r for r in rows if 'Mobili' in r['Categoria']
                   and any(w in r.get('Tipo', '').lower() for w in ('companhia', 'consolidada', 'individual'))]
        month = max((r['Data_Referencia'][:7] for r in monthly), default='')
        latest = {}
        for r in monthly:
            if r['Data_Referencia'][:7] != month:
                continue
            key = (r['Tipo'], r['Especie'], r['Data_Referencia'])
            if key not in latest or (int(r['Versao']), r['Data_Entrega']) > (int(latest[key]['Versao']), latest[key]['Data_Entrega']):
                latest[key] = r
        strong = r'CANCELAMENTO|AUMENTO (?:DE |DO )?CAPITAL|REDUCAO (?:DE |DO )?CAPITAL|BONIFICAC|DESDOBRAMENTO|GRUPAMENTO|HOMOLOGAC|SUBSCRIC|CONVERSAO|RECOMPRA'
        events = [r for r in rows if 'Mobili' not in r['Categoria']
                  and re.search(strong, text(r.get('Assunto', '')))]
        # Índice integral da natureza fica preservado. PDFs recentes são uma
        # seleção de pistas, sem transformar ausência em prova de invariância.
        recent = sorted((r for r in events if r['Data_Referencia'][:10] >= '2026-10-01'),
                        key=lambda r: (r['Data_Referencia'], r['Data_Entrega'], int(r['Versao'])), reverse=True)
        recent = recent[:6]
        cases.append({'cnpj': cid, 'name': c['name'], 'annual_document': c['document'],
                      'monthly_reference_latest': month or None, 'monthly_documents': list(latest.values()),
                      'event_documents': events, 'recent_event_selection': recent,
                      'event_selection_limitation': 'Até seis atos explícitos de capital desde outubro; não certifica exaustividade nem eficácia.'})
        selected.extend(list(latest.values()) + recent)
    unique = {r['Link_Download']: r for r in selected}
    result = {'created_at': now(), 'input_run': run_id, 'requested_date': run['as_of'],
              'population_proof': {'file': population_path.as_posix(), 'sha256': digest(population_path), **population},
              'source': {**source, 'reused_preserved_source': True}, 'cohort_cnpjs': sorted(ids),
              'cohort_count': len(ids), 'prior_audit_members_retained': sorted(ids & old),
              'prior_audit_members_removed': sorted(old - ids), 'new_count': len(fresh),
              'companies': cases, 'rows': list(unique.values()), 'active_market_records_modified': False}
    write_json(OUT / 'index.json', result)
    print(json.dumps({k: result[k] for k in ('input_run', 'cohort_count', 'new_count')}, ensure_ascii=True))


def fetch():
    index = read_json(OUT / 'index.json')
    folder = OUT / 'sources'
    folder.mkdir(exist_ok=True)
    old = [p for p in (ROOT / 'docs/evidencias').rglob('*.pdf') if 'antes' not in p.parts]

    def one(row):
        seq = re.search(r'numSequencia=(\d+)', row['Link_Download']).group(1)
        stem = f'{row["cnpj"]}_{seq}_v{row["Versao"]}'
        meta = folder / (stem + '.json')
        if meta.exists():
            return read_json(meta)
        record = {'cnpj': row['cnpj'], 'ipe': row, 'url': row['Link_Download'],
                  'started_at': now(), 'attempts': []}
        prior = next((p for p in old if re.search(r'(?<!\d)' + seq + r'(?!\d)', p.name)
                      and ('v' + str(row['Versao'])) in p.name and p.read_bytes().startswith(b'%PDF')), None)
        if prior:
            record.update(file=prior.relative_to(ROOT).as_posix(), sha256=digest(prior), reused_preserved_source=True)
        else:
            urls = (row['Link_Download'].replace('/ENET/', '/ENETCONSULTA/').replace('Tela=ext', 'Tela=99'), row['Link_Download'])
            for url in urls:
                try:
                    response = httpx.get(url, follow_redirects=True, timeout=25)
                    raw = response.content
                    sha = hashlib.sha256(raw).hexdigest()
                    path = folder / (stem + '_' + sha[:12] + ('.pdf' if raw.startswith(b'%PDF') else '.response'))
                    path.write_bytes(raw)
                    record['attempts'].append({'url': url, 'status': response.status_code, 'bytes': len(raw),
                                               'file': path.relative_to(ROOT).as_posix(), 'sha256': sha, 'collected_at': now()})
                    if response.status_code == 200 and raw.startswith(b'%PDF'):
                        record.update(file=path.relative_to(ROOT).as_posix(), sha256=sha)
                        break
                except Exception as exc:
                    record['attempts'].append({'url': url, 'error': str(exc), 'checked_at': now()})
        if record.get('file'):
            with PDF_LOCK, pdf.PdfDocument(ROOT / record['file']) as doc:
                pages = [{'page': i + 1, 'text': doc[i].get_textpage().get_text_range()} for i in range(len(doc))]
            pagefile = folder / (stem + '_pages.json')
            write_json(pagefile, pages)
            record.update(status='retrieved', pages=len(pages), extracted_pages=pagefile.relative_to(ROOT).as_posix())
        else:
            record['status'] = 'source_unavailable'
        record['finished_at'] = now()
        write_json(meta, record)
        return record

    with ThreadPoolExecutor(max_workers=4) as pool:
        result = list(pool.map(one, index['rows']))
    write_json(OUT / 'source_manifest.json', result)
    facts = []
    companies = {c['cnpj']: c for c in index['companies']}
    for source in result:
        if source['status'] != 'retrieved' or 'Mobili' not in source['ipe']['Categoria']:
            continue
        c = companies[source['cnpj']]
        parsed = parse_own_monthly(read_json(ROOT / source['extracted_pages']), c['cnpj'],
                                  [c['name'], c['annual_document']['DENOM_CIA'], source['ipe']['Nome_Companhia']],
                                  source['ipe']['Data_Referencia'][:7])
        facts.append({'cnpj': c['cnpj'], 'source': source, 'parsed': parsed})
    write_json(OUT / 'monthly_facts.json', facts)
    print(json.dumps({'requested': len(result), 'retrieved': sum(r['status'] == 'retrieved' for r in result),
                      'monthly': len(facts), 'active_market_records_modified': False}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('operation', choices=('select', 'fetch'))
    parser.add_argument('--run')
    parser.add_argument('--population-file')
    args = parser.parse_args()
    if args.operation == 'select':
        if not args.run or not args.population_file:
            parser.error('select exige --run e --population-file após atualização oficial')
        select(args.run, args.population_file)
    else:
        fetch()
