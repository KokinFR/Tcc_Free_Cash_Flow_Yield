"""Pacote externo da etapa 8; lê fontes e cria artefatos sem apagar o projeto.

Executar depois dos relatórios, da verificação financeira e do navegador finais.
O pacote inclui provas compactas e inventaria os brutos omitidos. Não promete
reprocessamento integral offline sem restaurar os downloads identificados.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import time
from urllib.parse import unquote
import zipfile

from package_stage6_compact import source_url_index


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/evidencias/etapa8'
DEST = ROOT / 'AUDITORIA_ETAPA8_COMPACTA.zip'
MANIFEST = 'MANIFESTO_SHA256.json'
INVENTORY = 'INVENTARIO_FONTES_OMITIDAS.json'
BLOCKED = {'.venv', '.git', '.aws', '.codex', '.agents', '.vendor',
           '__pycache__', 'cache', 'library_cache', 'cookie_cache', 'cookies'}
TEXT = {'.py', '.json', '.csv', '.tsv', '.txt', '.md', '.html', '.js', '.css', '.toml'}
TOP_DOCS = ['README.md', 'docs/RESULTADOS.md', 'docs/VALIDACAO.md',
            'docs/MEMORIAS_REAIS.md', 'docs/FONTES.md', 'docs/ALINHAMENTO_TCC.md']
MAX_METADATA = 8 * 1024 * 1024
MAX_SMALL_PDF = 1500 * 1024
COMPACT_PDF_DIRS = ['accounting/capital_notes/compact_v3', 'accounting/extra_events/compact']


def now():
    return datetime.now(timezone.utc).isoformat()


def stamp():
    return datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')


def encode(value):
    return json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False).encode('utf-8')


def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def file_sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def safe_name(name):
    path = PurePosixPath(name)
    return bool(name and '\\' not in name and not path.is_absolute()
                and '..' not in path.parts and not any(':' in part for part in path.parts)
                and not {part.lower() for part in path.parts} & BLOCKED)


def public_file(path):
    try:
        relative = path.resolve().relative_to(ROOT.resolve())
        if not safe_name(relative.as_posix()) or path.is_symlink() or not path.is_file():
            return False
    except (OSError, RuntimeError, ValueError):
        return False
    name = path.name.lower()
    return not (name.startswith('.env') or name in {'credentials.json', 'secrets.json',
                'cookies.json', 'cookiejar'} or path.suffix.lower() in
                {'.pyc', '.pyo', '.sqlite', '.sqlite3', '.db', '.pem', '.key', '.pfx'})


def add(files, path, required=False):
    if public_file(path):
        files[path.resolve().relative_to(ROOT.resolve()).as_posix()] = path
    elif required:
        raise ValueError('Arquivo obrigatório ausente/inseguro: ' + str(path))


def add_tree(files, folder, allowed=TEXT):
    if folder.exists():
        for path in folder.rglob('*'):
            if path.suffix.lower() in allowed:
                add(files, path)


def references(value):
    if not isinstance(value, dict):
        raise ValueError('Identificação de execuções inválida')
    result = {}
    for scenario in ['current', 'latest']:
        identifier = value.get(scenario)
        if not isinstance(identifier, str) or not re.fullmatch(r'\d{8}T\d{6}_[A-Za-z0-9]+', identifier):
            raise ValueError('ID de execução ausente/inválido: ' + scenario)
        result[scenario] = identifier
    return result


def validate_final_state():
    comparison = load(OUT / 'comparison.json')
    before, after = references(comparison['before']), references(comparison['after'])
    pointers = {scenario: load(ROOT / f'data/latest_{scenario}.json')['id'] for scenario in after}
    if pointers != after:
        raise ValueError('Relatório e pointers não correspondem às mesmas execuções')
    for name in ['financial_verification.json', 'browser.json']:
        report = load(OUT / name)
        if report.get('passed') is not True or report.get('runs') != after:
            raise ValueError(name + ' não aprovou as execuções finais')
    tests = load(OUT / 'tests_after.json')
    if not tests.get('tests_run') or any(tests.get(key) != 0 for key in ['failures', 'errors', 'skipped']):
        raise ValueError('A suíte documentada não está integralmente aprovada')
    return before, after, comparison


def stage8_metadata(path):
    """Evita cópias volumosas; as matrizes canônicas são incluídas à parte."""
    relative = path.relative_to(OUT)
    name = path.name.lower()
    if path.suffix.lower() not in TEXT or path.stat().st_size > MAX_METADATA:
        return False
    if 'antes' in relative.parts or 'telas' in relative.parts:
        return False
    if name.startswith(('bundle_before', 'browser_export_', 'browser_matrix_', 'package_checked')):
        return False
    if name.startswith('queue_') and name not in {'queue_baseline.csv', 'queue_final.csv', 'queue_summary.json'}:
        return False
    if name.startswith('matrix_') and name.endswith('.json'):
        return False
    return True


def select_files(before, after):
    files = {}
    for directory in ['src', 'config', 'tests', 'web', 'scripts']:
        add_tree(files, ROOT / directory)
    for name in TOP_DOCS + ['requirements.txt', 'pyproject.toml']:
        add(files, ROOT / name, required=True)
    for path in OUT.rglob('*'):
        if public_file(path) and stage8_metadata(path):
            add(files, path)
    # Formatos canônicos: CSV para as quatro matrizes e a fila completa.
    for name in ['matrix_before_current.csv', 'matrix_before_latest.csv',
                 'matrix_after_current.csv', 'matrix_after_latest.csv',
                 'pending_by_company.csv', 'queue_baseline.csv', 'queue_final.csv']:
        add(files, OUT / name, required=True)
    # Memórias MD/JSON são pequenas e mantêm todos os componentes e proveniência.
    add_tree(files, OUT / 'memorias')
    for name in COMPACT_PDF_DIRS:
        add_tree(files, OUT / name, allowed=TEXT | {'.pdf'})
    for path in OUT.rglob('*.pdf'):
        relative = path.relative_to(OUT).as_posix().lower()
        if path.stat().st_size <= MAX_SMALL_PDF and (
                '/monthly' in relative or 'monthly_' in path.name.lower()
                or '/remaining_ledgers/' in relative or '/wdc_bridge/' in relative
                or re.search(r'own_|bonus|notice|wdc_ticker|cpc03', path.name, re.I)):
            add(files, path)
    # Páginas primárias efetivamente inspecionadas; não as telas de sessões antigas.
    for directory in ['final_review', 'capital', 'events', 'accounting/independent_review']:
        add_tree(files, OUT / directory, allowed={'.png'})
    browser = load(OUT / 'browser.json')
    for item in browser.get('screenshots', []):
        name = item.get('file', '') if isinstance(item, dict) else item
        if not isinstance(name, str):
            continue
        # Visão geral/filtros/ranking/auditoria/móvel + casos positivos e negativos.
        if ('/05_detail_' not in name or any(cnpj in name for cnpj in
                ['01896779000138', '02351144000118', '05878397000132', '05917486000140',
                 '47960950000121', '33839910000111', '01545826000107', '00000000000191'])):
            add(files, ROOT / name, required=True)
    # Os resultados finais bastam para revisão; os IDs e hashes baseline ficam preservados.
    for identifier in after.values():
        run = ROOT / 'data/runs' / identifier
        for path in run.iterdir():
            if path.suffix.lower() in TEXT and not path.name.startswith('requirements_matrix'):
                add(files, path)
    for identifier in before.values():
        for name in ['implementation_manifest.json', 'selected_documents.csv', 'settings.json']:
            add(files, ROOT / 'data/runs' / identifier / name)
    for scenario in after:
        add(files, ROOT / f'data/latest_{scenario}.json', required=True)
    add(files, ROOT / 'data/market/bundle.json', required=True)
    # Respostas comprimidas de preços são pequenas e permitem rever os snapshots.
    add_tree(files, ROOT / 'data/yfinance/snapshots', allowed={'.gz'})
    # Fixtures pequenas realmente referidas pelos testes, sem os ZIPs/PDFs nativos.
    for name in ['docs/evidencias/etapa2/brapi_v2_raw_demo.json',
                 'docs/evidencias/etapa3/coleta_rede.json', 'docs/evidencias/etapa3/coleta_cache.json',
                 'docs/evidencias/etapa4/market_identity_revee.json',
                 'docs/evidencias/etapa5/historical/ipe_candidates_2026.csv',
                 'docs/evidencias/etapa6/baseline.json',
                 'docs/evidencias/etapa6/telebras_same_quote_position_fixture.json',
                 'docs/evidencias/etapa7/capital/documented_proposals.json',
                 'docs/evidencias/etapa8/accounting/allos_annual_dfc.csv',
                 'docs/evidencias/etapa8/accounting/documented_account_reviews.json']:
        add(files, ROOT / name, required=True)
    add_tree(files, ROOT / 'docs/evidencias/etapa5/historical', allowed={'.py'})
    add_tree(files, ROOT / 'docs/evidencias/etapa6/latest/proofs', allowed={'.txt', '.json'})
    for path in (ROOT / 'docs/evidencias/etapa6/latest/native').glob('meta_*.json'):
        add(files, path)
    return files


def local_links(files):
    included, omitted = [], []
    # Auditamos os relatórios de entrada e cada memória; não alteramos links históricos.
    documents = TOP_DOCS + [name for name in files if name.startswith('docs/evidencias/etapa8/memorias/') and name.endswith('.md')]
    for name in documents:
        for target in re.findall(r'\]\(([^)]+)\)', (ROOT / name).read_text(encoding='utf-8')):
            raw = unquote(target.strip('<>').split('#')[0])
            if not raw or re.match(r'^[A-Za-z]+://', raw) or raw.startswith('mailto:'):
                continue
            path = ((ROOT / name).parent / re.sub(r':\d+$', '', raw)).resolve()
            try:
                relative = path.relative_to(ROOT.resolve()).as_posix()
            except ValueError:
                omitted.append({'document': name, 'target': raw, 'reason': 'fora do workspace'})
                continue
            if relative not in files and public_file(path) and path.suffix.lower() in TEXT and path.stat().st_size <= MAX_METADATA:
                add(files, path)
            entry = {'document': name, 'target': relative}
            (included if relative in files else omitted).append(entry)
    return {'included': included, 'omitted_or_external': omitted}


def source_inventory(files, before, after):
    sources = set()
    folders = ['docs/evidencias', 'data/raw', 'data/yfinance/snapshots',
               'data/yfinance/responses', 'data/market/identity_snapshots']
    folders += ['data/runs/' + identifier for identifier in set(before.values()) | set(after.values())]
    for name in folders:
        folder = ROOT / name
        if folder.exists():
            sources.update(path for path in folder.rglob('*') if public_file(path))
    sources.update(path for path in ROOT.iterdir() if public_file(path) and path.suffix.lower() in {'.zip', '.pdf', '.ipynb'})
    sources = {path for path in sources if not path.name.startswith(('package_checked', 'AUDITORIA_ETAPA8_COMPACTA'))}
    urls = source_url_index(sources)
    omitted = []
    for path in sorted(sources):
        relative = path.relative_to(ROOT).as_posix()
        if relative in files:
            continue
        info = urls.get(relative, {})
        omitted.append({'path': relative, 'bytes': path.stat().st_size, 'sha256': file_sha(path),
                        'urls': sorted(info.get('urls', [])), 'url_evidence': sorted(info.get('manifests', [])),
                        'url_status': 'registered' if info.get('urls') else 'not_registered_in_available_manifests',
                        'reason': 'download bruto/nativo, fonte integral, duplicata ou histórico fora do recorte compacto'})
    return {'created_at': now(), 'scope': 'Fontes e artefatos presentes no workspace, omitidos deste recorte. URLs somente quando já registradas; nenhuma URL inferida.',
            'file_count': len(omitted), 'bytes': sum(item['bytes'] for item in omitted),
            'with_registered_urls': sum(bool(item['urls']) for item in omitted), 'files': omitted}


def verify_archive(path):
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)) or any(not safe_name(name) for name in names):
            raise ValueError('Entradas duplicadas ou caminhos inseguros')
        bad = archive.testzip()
        if bad:
            raise ValueError('CRC inválido: ' + bad)
        manifest = json.loads(archive.read(MANIFEST))
        if set(names) != set(manifest['files']) | {MANIFEST}:
            raise ValueError('Manifesto e entradas não coincidem')
        for name, item in manifest['files'].items():
            data = archive.read(name)
            if len(data) != item['bytes'] or sha(data) != item['sha256']:
                raise ValueError('SHA/tamanho inválido: ' + name)
        return {'files': len(names), 'zip_crc_verified': True, 'all_file_hashes_verified': True,
                'safe_posix_paths': True, 'uncompressed_bytes': sum(item.file_size for item in archive.infolist()),
                'manifest_sha256': sha(archive.read(MANIFEST))}


VERIFY_SOURCE = '''"""Verifica CRC, caminhos e SHA-256 com a biblioteca padrão, sem rede."""
import hashlib,json,sys,zipfile
from pathlib import Path,PurePosixPath
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('AUDITORIA_ETAPA8_COMPACTA.zip')
with zipfile.ZipFile(p) as z:
 names=z.namelist();assert len(names)==len(set(names))
 assert all(not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts and '\\\\' not in n and ':' not in n for n in names)
 assert z.testzip() is None
 m=json.loads(z.read('MANIFESTO_SHA256.json'));assert set(names)==set(m['files'])|{'MANIFESTO_SHA256.json'}
 for n,e in m['files'].items():
  data=z.read(n);assert len(data)==e['bytes'] and hashlib.sha256(data).hexdigest()==e['sha256'],n
print('OK:',len(names),'arquivos íntegros; CRC e SHA-256 conferidos')
'''


def build():
    started, clock = now(), time.monotonic()
    before, after, comparison = validate_final_state()
    files = select_files(before, after)
    links = local_links(files)
    inventory = source_inventory(files, before, after)
    test_count = load(OUT / 'tests_after.json')['tests_run']
    destination = DEST if not DEST.exists() else DEST.with_name(DEST.stem + '_' + stamp() + DEST.suffix)
    # Mesmo um parcial anterior é preservado; cada construção tem nome temporário único.
    temporary = destination.with_name(destination.name + '.' + stamp() + '.partial')
    readme = f'''# Auditoria compacta — etapa 8

Criado em {started}. Comece por [RESULTADOS](docs/RESULTADOS.md), [VALIDACAO](docs/VALIDACAO.md) e [MEMORIAS_REAIS](docs/MEMORIAS_REAIS.md). As referências anuais, classes e datas são individuais; `current` significa retrospectivo e não cotação atual.

Baseline: {json.dumps(before, ensure_ascii=False)}. Execuções finais: {json.dumps(after, ensure_ascii=False)}. São {comparison['new_complete_yields']} novas entradas e {comparison['previous_yields_unchanged']} entradas anteriores preservadas. Os IDs, manifestos e comparações não foram substituídos pelos de outra execução.

Incluídos: código, configurações públicas, testes, interface, relatórios, matrizes CSV antes/depois, memórias MD/JSON completas, resultados/snapshots estruturados finais, logs de lotes/testes/navegador, propostas e manifests documentais, recortes PDF v3 e extra_events, documentos próprios pequenos, WDC, páginas primárias e telas representativas. Os recortes mantêm referências às páginas e aos arquivos integrais originais em seus manifests. Snapshots gzip de preço mantêm os bytes originais: o hash do payload JSON descomprimido pode diferir do hash físico do arquivo gzip.

Excluídos: grandes PDFs integrais, ZIPs DFP/FCA/FRE/ITR nativos, data/raw, ambientes, caches, credenciais, arquivos de auditorias anteriores e duplicatas volumosas de exports/bundles intermediários. Nada foi excluído ou alterado no projeto para reduzir o ZIP. [INVENTARIO_FONTES_OMITIDAS.json](INVENTARIO_FONTES_OMITIDAS.json) preserva caminhos, tamanhos e SHA-256 físicos, URLs e manifests já disponíveis. `not_registered_in_available_manifests` indica ausência de URL vinculada nos metadados disponíveis; não é prova de ausência do fato nem autorização para inventar endpoint. [LINKS_REVISAO.json](LINKS_REVISAO.json) identifica referências incluídas e omitidas.

Não se promete reconstrução integral offline só com este pacote. Testes que leem ZIPs/PDFs reais omitidos exigem restaurar as fontes com os hashes inventariados; os {test_count} testes aprovados estão documentados nos logs originais. As fixtures textuais pequenas e os testes sintéticos acompanham o código. Os resultados completos podem ser examinados sem novas consultas. Não executar scripts de coleta/importação apenas para abrir as memórias. Caminhos absolutos eventualmente presentes nos JSONs são proveniência original; entradas ZIP são relativas e POSIX.

Execute `python VERIFICAR_COMPACTO.py caminho/{destination.name}` para conferir CRC e releitura de todos os SHA-256. O manifesto não contém hash de si mesmo; o hash físico do ZIP está no arquivo externo `{destination.name}.sha256` e no registro externo package_checked. A construção conserva qualquer ZIP preexistente e usa outro nome com timestamp.
'''
    generated = {'README_AUDITORIA_COMPACTA.md': readme.encode('utf-8'),
                 'VERIFICAR_COMPACTO.py': VERIFY_SOURCE.encode('utf-8'),
                 INVENTORY: encode(inventory), 'LINKS_REVISAO.json': encode(links),
                 'IDENTIFICACAO_REVISAO.json': encode({'before': before, 'after': after, 'created_at': started,
                                                      'comparison': 'docs/evidencias/etapa8/comparison.json'})}
    manifest = {'version': 1, 'created_at': started, 'before': before, 'after': after, 'files': {}}
    # Não há remoção nem sobrescrita de arquivos existentes, mesmo em falha.
    with zipfile.ZipFile(temporary, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=9, allowZip64=True) as archive:
        for name in sorted(set(files) | set(generated)):
            if not safe_name(name):
                raise ValueError('Caminho inseguro: ' + name)
            data = generated[name] if name in generated else files[name].read_bytes()
            archive.writestr(name, data)
            manifest['files'][name] = {'sha256': sha(data), 'bytes': len(data)}
        archive.writestr(MANIFEST, encode(manifest))
    checked = verify_archive(temporary)
    # Path.rename no Windows recusa destino existente; evita sobrescrever em corrida.
    temporary.rename(destination)
    checked.update(started_at=started, finished_at=now(), seconds=round(time.monotonic()-clock, 3),
                   archive=destination.name, zip_bytes=destination.stat().st_size, zip_sha256=file_sha(destination),
                   before=before, after=after, sources_omitted=inventory['file_count'],
                   source_bytes_omitted=inventory['bytes'], sources_with_registered_urls=inventory['with_registered_urls'],
                   local_links_included=len(links['included']), links_to_omitted_or_external_sources=len(links['omitted_or_external']),
                   project_files_deleted_or_modified=False)
    destination.with_suffix(destination.suffix + '.sha256').write_text(checked['zip_sha256']+'  '+destination.name+'\n', encoding='ascii')
    record = OUT / ('package_checked_compact_' + stamp() + '.json')
    record.write_bytes(encode(checked))
    print(json.dumps(checked, ensure_ascii=True, indent=2))
    return checked


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify', type=Path, help='Conferir ZIP existente, sem construir outro')
    parser.add_argument('--plan', action='store_true', help='Listar seleção e tamanho sem gravar pacote')
    args = parser.parse_args()
    if args.verify:
        print(json.dumps(verify_archive(args.verify), indent=2))
    elif args.plan:
        before, after, _ = validate_final_state()
        files = select_files(before, after)
        links = local_links(files)
        print(json.dumps({'before': before, 'after': after, 'files': len(files),
                          'bytes': sum(path.stat().st_size for path in files.values()),
                          'links_omitted': links['omitted_or_external'], 'selected': sorted(files)}, ensure_ascii=True, indent=2))
    else:
        build()
