"""Empacota a etapa 10 somente depois das verificações finais, sem excluir fontes.

Não usa o indexador global de URLs das etapas anteriores. Associa caminhos e
URLs no mesmo objeto dos manifests selecionados, uma vez por arquivo JSON.
--plan é leitura; a construção preserva ZIPs existentes e verifica CRC/SHA-256.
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
import zlib

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/evidencias/etapa10'
OLD = ROOT / 'docs/evidencias/etapa9'
OLD8 = ROOT / 'docs/evidencias/etapa8'
DEST = ROOT / 'AUDITORIA_ETAPA10_COMPACTA.zip'
MANIFEST = 'MANIFESTO_SHA256.json'
INVENTORY = 'INVENTARIO_FONTES_OMITIDAS.json'
BLOCKED = {'.venv', '.git', '.aws', '.codex', '.agents', '.vendor', '__pycache__',
           'cache', 'library_cache', 'cookie_cache', 'cookies', 'node_modules'}
TEXT = {'.py', '.ps1', '.json', '.csv', '.tsv', '.txt', '.log', '.md', '.html', '.js', '.css', '.toml'}
SOURCE = {'.pdf', '.zip', '.gz', '.response', '.bin', '.xml', '.html'}
MAX_METADATA = 8 * 1024 * 1024
MAX_SMALL_PDF = 1500 * 1024
TOP_DOCS = ['README.md', 'docs/METODOLOGIA.md', 'docs/RESULTADOS.md',
            'docs/VALIDACAO.md', 'docs/MEMORIAS_REAIS.md', 'docs/FONTES.md',
            'docs/ALINHAMENTO_TCC.md']
COMPACT8 = ['accounting/capital_notes/compact_v3', 'accounting/extra_events/compact']
BASELINE_ZIP = 'AUDITORIA_ETAPA9_COMPACTA_20261115T065708437575Z.zip'
BASELINE_ZIP_SHA256 = '3a5d4c736161061ddd03bfbd6a38e245d49abc06e3d154762544e46d739bd883'
FIXTURES = ['docs/evidencias/etapa2/brapi_v2_raw_demo.json',
            'docs/evidencias/etapa8/antes/README.md',
            'docs/evidencias/etapa3/antes/FONTES.md',
            'docs/evidencias/etapa3/coleta_rede.json',
            'docs/evidencias/etapa3/coleta_cache.json',
            'docs/evidencias/etapa4/market_identity_revee.json',
            'docs/evidencias/etapa5/historical/ipe_candidates_2026.csv',
            'docs/evidencias/etapa6/baseline.json',
            'docs/evidencias/etapa6/telebras_same_quote_position_fixture.json',
            'docs/evidencias/etapa7/capital/documented_proposals.json',
            'docs/evidencias/etapa7/research/new_source_manifest.json',
            'docs/evidencias/etapa8/accounting/independent_review/wdc_ticker_source.json',
            'docs/evidencias/etapa8/capital/annual_pdf/meta_01545826000107_155755.json',
            'docs/evidencias/etapa8/accounting/allos_annual_dfc.csv',
            'docs/evidencias/etapa8/accounting/documented_account_reviews.json',
            'docs/evidencias/etapa9/smartfit/selected_annual_dfc.csv',
            'docs/evidencias/etapa9/smartfit/documented_account_reviews.json',
            'docs/evidencias/etapa9/antes/config/accounting_reviews.json',
            'docs/evidencias/etapa9/accounting/annual_inputs/51466860000156_157941_DFC_MI_con.csv',
            'docs/evidencias/etapa9/accounting/documented_account_reviews_v2.json',
            'docs/evidencias/etapa10/classifier/totvs_selected_annual_dfc.csv',
            'docs/evidencias/etapa10/antes/config/accounting_reviews.json']


def now():
    return datetime.now(timezone.utc).isoformat()


def stamp():
    return datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')


def encode(value):
    return json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False).encode('utf-8')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def file_sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


class Cache:
    """Evita reler manifests e recalcular o hash físico do mesmo arquivo."""
    def __init__(self):
        self.json = {}
        self.hashes = {}

    def load(self, path):
        path = path.resolve()
        if path not in self.json:
            raw = path.read_bytes()
            encoding = 'utf-16' if raw.startswith((b'\xff\xfe', b'\xfe\xff')) else 'utf-8-sig'
            self.json[path] = json.loads(raw.decode(encoding))
        return self.json[path]

    def digest(self, path):
        path = path.resolve()
        stat = path.stat()
        key = (path, stat.st_size, stat.st_mtime_ns)
        if key not in self.hashes:
            self.hashes[key] = file_sha(path)
        return self.hashes[key]


def safe_name(name):
    path = PurePosixPath(name)
    return bool(name and '\\' not in name and not path.is_absolute()
                and '..' not in path.parts and not any(':' in part for part in path.parts)
                and not {part.lower() for part in path.parts} & BLOCKED
                and not any(part.lower().startswith('.env') for part in path.parts))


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


def add_tree(files, folder, extensions=TEXT):
    if folder.exists():
        for path in folder.rglob('*'):
            if path.suffix.lower() in extensions:
                add(files, path)


def references(value):
    if not isinstance(value, dict):
        raise ValueError('Identificação de execuções inválida')
    result = {}
    for scenario in ['current', 'latest']:
        identifier = value.get(scenario)
        if not isinstance(identifier, str) or not re.fullmatch(r'\d{8}T\d{6}_[A-Za-z0-9]+', identifier):
            raise ValueError('ID de execução inválido: ' + scenario)
        result[scenario] = identifier
    return result


def validate_final_state(cache):
    comparison = cache.load(OUT / 'comparison.json')
    before, after = references(comparison['before']), references(comparison['after'])
    if before != references(cache.load(OUT / 'baseline.json')['runs']):
        raise ValueError('Comparison trocou a identificação do baseline da etapa 10')
    pointers = {s: cache.load(ROOT / f'data/latest_{s}.json')['id'] for s in after}
    if pointers != after:
        raise ValueError('Relatórios e pointers não identificam as mesmas execuções finais')
    for name in ['financial_verification.json', 'browser.json']:
        report = cache.load(OUT / name)
        if report.get('passed') is not True or report.get('runs') != after:
            raise ValueError(name + ' não aprovou as execuções finais')
    tests = cache.load(OUT / 'tests_after.json')
    if (not tests.get('tests_run') or tests.get('passed') is not True
            or any(tests.get(k) != 0 for k in ['failures', 'errors', 'skipped'])):
        raise ValueError('A suíte documentada não está integralmente aprovada')
    for name, expected in tests.get('implementation', {}).items():
        if cache.digest(ROOT / name) != expected:
            raise ValueError('Código alterado depois dos testes: ' + name)
    for identifier in after.values():
        run = ROOT / 'data/runs' / identifier
        result = cache.load(run / 'results.json')
        implementation = cache.load(run / 'implementation_manifest.json')
        if result.get('id') != identifier or implementation.get('run_id') != identifier:
            raise ValueError('Manifest/result de outra execução: ' + identifier)
        for name, expected in implementation.get('files', {}).items():
            if cache.digest(ROOT / name) != expected:
                raise ValueError('Código difere da execução final: ' + name)
    baseline = cache.load(OUT / 'baseline.json')
    old_zip = ROOT / BASELINE_ZIP
    expected = baseline.get('originals', {}).get(old_zip.name)
    if expected != BASELINE_ZIP_SHA256 or not old_zip.is_file() or cache.digest(old_zip) != expected:
        raise ValueError('ZIP baseline da etapa 9 ausente ou alterado')
    return before, after, comparison


def stage10_metadata(path):
    relative = path.relative_to(OUT)
    name = path.name.lower()
    if path.suffix.lower() not in TEXT or path.stat().st_size > MAX_METADATA:
        return False
    if 'antes' in relative.parts or 'telas' in relative.parts:
        return False
    if name.startswith(('bundle_before', 'browser_export_', 'browser_matrix_', 'package_')):
        return False
    if name.startswith('queue_') and name not in {'queue_baseline.csv', 'queue_final.csv',
                                                'queue_summary.json', 'queue_prioritization.csv',
                                                'queue_prioritization.json'}:
        return False
    return not (name.startswith('matrix_') and path.suffix.lower() == '.json')


def select_files(before, after, cache):
    files, aliases = {}, []
    for directory in ['src', 'config', 'tests', 'web', 'scripts']:
        add_tree(files, ROOT / directory)
    for name in TOP_DOCS + ['requirements.txt', 'requirements-audit.txt', 'pyproject.toml']:
        add(files, ROOT / name, required=True)
    add(files, ROOT / (BASELINE_ZIP + '.sha256'), required=True)
    for path in OUT.rglob('*'):
        if public_file(path) and stage10_metadata(path):
            add(files, path)
        if (public_file(path) and 'antes' not in path.relative_to(OUT).parts
                and path.suffix.lower() == '.pdf' and path.stat().st_size <= MAX_SMALL_PDF):
            add(files, path)
    for name in ['matrix_before_current.csv', 'matrix_before_latest.csv',
                 'matrix_after_current.csv', 'matrix_after_latest.csv', 'pending_by_company.csv',
                 'pending_by_company.json']:
        add(files, OUT / name, required=True)
    add_tree(files, OUT / 'memorias', {'.md', '.json'})
    if not any(n.startswith('docs/evidencias/etapa10/memorias/') for n in files):
        raise ValueError('Memórias finais da etapa 10 ausentes')
    # Todas as páginas primárias da etapa; telas somente se aprovadas no browser.json.
    # O escopo da etapa 10 pode crescer em novos diretórios; inclui cada PNG
    # primário preservado, sem depender do nome do pesquisador ou do subdossiê.
    for path in OUT.rglob('*.png'):
        if 'antes' not in path.relative_to(OUT).parts and 'telas' not in path.relative_to(OUT).parts:
            add(files, path, required=True)
    # Fontes anteriores usadas nos controles Smart Fit/SMTO/Unifique e nos
    # testes de regressão. Metadados pequenos e fixtures são reaproveitados;
    # arquivos nativos e PDFs integrais volumosos continuam no inventário.
    for path in OLD.rglob('*'):
        relative = path.relative_to(OLD)
        if ('antes' not in relative.parts and 'telas' not in relative.parts
                and path.suffix.lower() in TEXT and public_file(path)
                and path.stat().st_size <= MAX_METADATA
                and not path.name.startswith(('bundle_before', 'browser_export_', 'browser_matrix_', 'package_'))):
            add(files,path)
    for directory in ['smartfit/screens','accounting/screens']:
        add_tree(files,OLD/directory,{'.png'})
    shots = cache.load(OUT / 'browser.json').get('screenshots', [])
    if not shots:
        raise ValueError('Relatório aprovado sem telas registradas')
    for item in shots:
        name = item.get('file') if isinstance(item, dict) else item
        if not isinstance(name, str):
            raise ValueError('Referência de tela inválida')
        add(files, ROOT / name, required=True)
    for directory in COMPACT8:
        add_tree(files, OLD8 / directory, TEXT | {'.pdf', '.png'})
    # Estes manifests mantêm a relação recorte -> PDF integral/URL/página original.
    for directory in ['accounting/capital_notes', 'accounting/extra_events']:
        for path in (OLD8 / directory).glob('*manifest*.json'):
            add(files, path)
    for name in FIXTURES:
        add(files, ROOT / name, required=True)
    # Dois pacotes reais pequenos são fixtures da regressão de XML legado.
    # Mantêm bytes/hashes completos; não se incluem os demais downloads brutos.
    legacy_manifest=OLD/'coverage/cosan_historical/validated_manifest.json'
    for record in cache.load(legacy_manifest):
        fixture=ROOT/record['raw_file']
        if cache.digest(fixture)!=record['raw_sha256']:
            raise ValueError('Fixture XML legado alterada: '+str(fixture))
        add(files,fixture,required=True)
    add_tree(files, ROOT / 'docs/evidencias/etapa5/historical', {'.py'})
    add_tree(files, ROOT / 'docs/evidencias/etapa6/latest/proofs', {'.json', '.txt'})
    for path in (ROOT / 'docs/evidencias/etapa6/latest/native').glob('meta_*.json'):
        add(files, path)
    for path in (ROOT / 'docs/evidencias/etapa7/research').glob('*ipe*.json'):
        add(files, path)
    canonical = ROOT / 'data/market/bundle.json'
    add(files, canonical, required=True)
    for identifier in after.values():
        run = ROOT / 'data/runs' / identifier
        for path in run.iterdir():
            if path.suffix.lower() not in TEXT or path.name.startswith('requirements_matrix'):
                continue
            if path.name == 'market_bundle.json' and cache.digest(path) == cache.digest(canonical):
                aliases.append({'path': path.relative_to(ROOT).as_posix(),
                                'included_copy': canonical.relative_to(ROOT).as_posix(),
                                'sha256': cache.digest(path), 'bytes': path.stat().st_size,
                                'reason': 'Cópia byte a byte do bundle canônico; duplicata omitida.'})
            else:
                add(files, path)
    for identifier in before.values():
        for name in ['implementation_manifest.json', 'selected_documents.csv', 'settings.json']:
            add(files, ROOT / 'data/runs' / identifier / name, required=True)
    for scenario in after:
        add(files, ROOT / f'data/latest_{scenario}.json', required=True)
    add_tree(files, ROOT / 'data/yfinance/snapshots', {'.gz'})
    return files, aliases


def local_links(files):
    included, omitted = [], []
    documents = TOP_DOCS + [n for n in files if n.startswith('docs/evidencias/etapa10/memorias/') and n.endswith('.md')]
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
            if (relative not in files and public_file(path) and path.suffix.lower() in TEXT
                    and path.stat().st_size <= MAX_METADATA and 'antes' not in path.parts
                    and not path.name.startswith(('bundle_before', 'browser_export_', 'browser_matrix_'))):
                add(files, path)
            entry = {'document': name, 'target': relative}
            (included if relative in files else omitted).append(entry)
    return {'included': included, 'omitted_or_external': omitted}


def resolve_reference(value, manifest):
    """Só resolve caminhos literais existentes; não busca por hash/nome no projeto."""
    if not isinstance(value, str) or re.match(r'^https?://', value) or '\n' in value:
        return None
    path = Path(value.replace('\\', '/'))
    if path.suffix.lower() not in TEXT | SOURCE | {'.png', '.ipynb'}:
        return None
    choices = [path] if path.is_absolute() else [ROOT / path, manifest.parent / path]
    if len(path.parts) == 1 and path.suffix.lower() in {'.zip', '.csv'}:
        choices.append(ROOT / 'data/raw' / path)
    return next((p.resolve() for p in choices if public_file(p)), None)


def scoped_sources(files, before, after, cache):
    """Inventário limitado à etapa 10 e entradas efetivas; sem rglob do histórico."""
    candidates, index, missing, resolved, recorded_raw_hashes = set(), {}, [], {}, {}
    manifests = {p for p in OUT.rglob('*.json') if public_file(p)
                 and 'antes' not in p.relative_to(OUT).parts
                 and p.stat().st_size <= MAX_METADATA
                 and not p.name.startswith(('bundle_before', 'package_', 'queue_'))}
    # Apenas manifests anteriores úteis e já selecionados, nunca todos docs/evidencias.
    manifests.update(p for n, p in files.items() if p.suffix.lower() == '.json'
                     and not n.startswith('data/runs/') and p.stat().st_size <= MAX_METADATA)
    for path in OUT.rglob('*'):
        if public_file(path) and 'antes' not in path.relative_to(OUT).parts and path.suffix.lower() in SOURCE:
            candidates.add(path.resolve())

    def walk(value, manifest, pointer='', collect=True, inherited_urls=()):
        if isinstance(value, dict):
            urls = [v for v in value.values() if isinstance(v, str) and re.match(r'^https?://', v)]
            # Ex.: o objeto pai identifica o download ZIP; pdf_members identifica o membro.
            if not urls:
                urls = list(inherited_urls)
            local = []
            for key, child in value.items():
                for literal in [key, child] if isinstance(child, str) else [key]:
                    cache_key = (literal, manifest.parent)
                    if cache_key not in resolved:
                        resolved[cache_key] = resolve_reference(literal, manifest)
                    path = resolved[cache_key]
                    if path is not None:
                        local.append(path)
                        if (collect and path.suffix.lower() in SOURCE) or path.parent == ROOT / 'data/raw':
                            candidates.add(path)
            for path in local:
                info = index.setdefault(path.relative_to(ROOT).as_posix(), {'urls': set(), 'evidence': set()})
                info['urls'].update(urls)
                if urls:
                    info['evidence'].add(manifest.relative_to(ROOT).as_posix() + '#' + pointer)
            for key, child in value.items():
                if isinstance(child, (dict, list)):
                    # Só os membros da mesma resposta herdam a URL; outros objetos são independentes.
                    inherited = urls if key in {'pdf_members', 'members', 'extracted_members'} else ()
                    walk(child, manifest, pointer + '/' + str(key), collect, inherited)
        elif isinstance(value, list):
            for i, child in enumerate(value):
                walk(child, manifest, pointer + '/' + str(i), collect, inherited_urls)

    for manifest in sorted(manifests):
        # Fontes antigas servem para localizar URL, não para inventariar seus 7 GB históricos.
        collect = manifest.is_relative_to(OUT) or manifest.is_relative_to(OLD)
        walk(cache.load(manifest), manifest, collect=collect)
    for identifier in set(after.values()) | set(before.values()):
        run = ROOT / 'data/runs' / identifier
        result = cache.load(run / 'results.json')
        # Os índices de todos os arquivos coletados participam da seleção documental.
        for item in result.get('sources', []):
            name = item.get('name')
            path = ROOT / 'data/raw' / name if isinstance(name, str) else None
            if path is not None and public_file(path):
                candidates.add(path.resolve())
                relative = path.relative_to(ROOT).as_posix()
                info = index.setdefault(relative, {'urls': set(), 'evidence': set()})
                if item.get('url'):
                    info['urls'].add(item['url']); info['evidence'].add(f'data/runs/{identifier}/results.json#/sources')
                if item.get('sha256'):
                    recorded_raw_hashes.setdefault(relative, {})[identifier] = item['sha256']
                    if identifier in after.values() and cache.digest(path) != item['sha256']:
                        raise ValueError('Fonte física diverge da execução final: ' + relative)
            elif name:
                missing.append({'path': 'data/raw/' + name, 'reason': 'Fonte referenciada não está no workspace', 'recorded_sha256': item.get('sha256')})
        for company in result.get('companies', []):
            name = company.get('document', {}).get('archive')
            if name:
                path = ROOT / 'data/raw' / name
                if public_file(path):
                    candidates.add(path.resolve())
    # Originais e ZIP baseline não são embutidos; sua integridade fica identificada.
    for name in cache.load(OUT / 'baseline.json').get('originals', {}):
        path = ROOT / name
        if public_file(path):
            candidates.add(path.resolve())
    omitted = []
    for path in sorted(candidates):
        relative = path.relative_to(ROOT).as_posix()
        if relative in files:
            continue
        info = index.get(relative, {})
        physical_sha = cache.digest(path)
        expected = recorded_raw_hashes.get(relative, {})
        omitted.append({'path': relative, 'bytes': path.stat().st_size, 'sha256': physical_sha,
                        'hash_basis': 'physical_workspace_bytes_verified_at_packaging',
                        'recorded_sha256_by_run': expected,
                        'physical_matches_recorded_by_run': {r: physical_sha == h for r, h in expected.items()},
                        'urls': sorted(info.get('urls', [])), 'url_evidence': sorted(info.get('evidence', [])),
                        'url_status': 'registered' if info.get('urls') else 'not_registered_in_scoped_manifests',
                        'reason': 'Fonte integral/nativa, download bruto ou original preservado fora do ZIP compacto.'})
    return {'created_at': now(), 'scope': 'Fontes físicas da etapa 10 e manifests selecionados da etapa 9, fontes anteriores diretamente referidas, originais identificados e data/raw necessário às execuções baseline/finais. Não é inventário universal do histórico.',
            'url_association': 'Caminhos e URLs no mesmo objeto lexical; membros extraídos podem herdar a URL da mesma resposta. Nenhuma busca global por hash nem endpoint inferido.',
            'manifests_scanned': len(manifests), 'file_count': len(omitted),
            'bytes': sum(x['bytes'] for x in omitted), 'with_registered_urls': sum(bool(x['urls']) for x in omitted),
            'missing_referenced_files': missing, 'files': omitted}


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
            if (len(data) != item['bytes'] or sha(data) != item['sha256']
                    or format(archive.getinfo(name).CRC, '08x') != item['crc32']):
                raise ValueError('SHA/CRC/tamanho inválido: ' + name)
        return {'files': len(names), 'zip_crc_verified': True, 'all_file_hashes_verified': True,
                'safe_posix_paths': True, 'uncompressed_bytes': sum(i.file_size for i in archive.infolist()),
                'manifest_sha256': sha(archive.read(MANIFEST))}


VERIFY_SOURCE = '''"""Verifica CRC e SHA-256 sem rede nem dependências externas."""
import hashlib,json,sys,zipfile
from pathlib import Path,PurePosixPath
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('AUDITORIA_ETAPA10_COMPACTA.zip')
with zipfile.ZipFile(p) as z:
 names=z.namelist()
 if len(names)!=len(set(names)) or any(PurePosixPath(n).is_absolute() or '..' in PurePosixPath(n).parts or '\\\\' in n or ':' in n for n in names):raise ValueError('Caminhos invalidos')
 if z.testzip() is not None:raise ValueError('CRC invalido')
 m=json.loads(z.read('MANIFESTO_SHA256.json'))
 if set(names)!=set(m['files'])|{'MANIFESTO_SHA256.json'}:raise ValueError('Manifesto divergente')
 for n,e in m['files'].items():
  data=z.read(n)
  if len(data)!=e['bytes'] or hashlib.sha256(data).hexdigest()!=e['sha256'] or format(z.getinfo(n).CRC,'08x')!=e['crc32']:raise ValueError(n)
print('OK:',len(names),'arquivos; CRC e SHA-256 conferidos')
'''


def build():
    started, clock, cache = now(), time.monotonic(), Cache()
    before, after, comparison = validate_final_state(cache)
    files, aliases = select_files(before, after, cache)
    links = local_links(files)
    print(json.dumps({'phase': 'selected', 'files': len(files), 'runs': after}), flush=True)
    inventory = scoped_sources(files, before, after, cache)
    print(json.dumps({'phase': 'inventory', 'omitted_sources': inventory['file_count'],
                      'omitted_bytes': inventory['bytes']}), flush=True)
    destination = DEST if not DEST.exists() else DEST.with_name(DEST.stem + '_' + stamp() + DEST.suffix)
    temporary = destination.with_name(destination.name + '.' + stamp() + '.partial')
    baseline = cache.load(OUT / 'baseline.json')
    readme = f'''# Auditoria compacta — etapa 10

Criado em {started}. Comece por [RESULTADOS](docs/RESULTADOS.md), [VALIDACAO](docs/VALIDACAO.md), [MEMORIAS_REAIS](docs/MEMORIAS_REAIS.md) e [METODOLOGIA](docs/METODOLOGIA.md).

Baseline: {json.dumps(before, ensure_ascii=False)}. Execuções finais: {json.dumps(after, ensure_ascii=False)}. A identificação e o SHA-256 do ZIP baseline da etapa 9 ({BASELINE_ZIP}) estão em IDENTIFICACAO_REVISAO.json e baseline.json. `current` significa retrospectivo; não representa cotação atual. As referências anuais, pregões, coletas, fontes e classes são individuais.

Incluídos: src/config/tests/web/scripts, relatórios, quatro matrizes CSV antes/depois, memórias completas MD/JSON, resultados e manifests das execuções finais, bundle canônico, logs dos testes/lotes/navegador, propostas e manifests documentais, todos os PNGs primários preservados na etapa 10, telas aprovadas no relatório do navegador e os recortes PDF da etapa 8 (capital_notes/compact_v3 e extra_events/compact). Os metadados/fixtures textuais necessários das etapas 9/8 e os PNGs de Smart Fit/componentes acompanham os novos casos, inclusive a seleção IPE original e os dois pequenos ZIPs de regressão de XML legado. DUPLICATAS_REFERENCIADAS.json identifica bundles finais byte a byte iguais ao canônico, omitidos para evitar duplicação; copiar a entrada canônica para o caminho indicado restaura essas cópias sem alterar os bytes.

Excluídos: downloads brutos grandes, PDFs integrais volumosos, ZIPs nativos DFP/FCA/FRE/ITR, ambientes, caches, credenciais, ZIPs de auditorias anteriores, snapshots antigos de código e exports/bundles intermediários volumosos. Nenhum arquivo do projeto foi removido para produzir o pacote. INVENTARIO_FONTES_OMITIDAS.json registra caminhos, tamanhos e SHA-256 físicos das fontes necessárias omitidas, com URLs lexicalmente vinculadas nos manifests selecionados. A ausência de URL registrada não prova ausência do evento. O recorte não inventaria os demais gigabytes de história de outras etapas. Os manifests dos recortes PDF preservam páginas e hashes dos documentos integrais anteriores.

Limites de reprodução: resultados e memórias são consultáveis sem rede, mas o pacote não promete reprocessamento integral offline sem os brutos inventariados. Testes que leem ZIPs/PDFs reais omitidos exigem restaurá-los com os SHA-256 indicados. Não rode coletores/importadores apenas para examinar os resultados. A suíte integral aprovada está documentada em tests_after.json/txt; a revisão dirigida de código tem seus próprios limites em code_review.md/json. Os snippets e fixtures sintéticos não substituem a evidência primária. Caminhos absolutos preservados em JSON são proveniência original; entradas do ZIP são relativas e POSIX.

Execute `python VERIFICAR_COMPACTO.py caminho/{destination.name}` para verificar CRC e releitura dos SHA-256. O manifesto não contém seu próprio hash; o SHA-256 físico do ZIP fica no arquivo externo `{destination.name}.sha256` e no registro externo package_checked. Toda construção conserva o ZIP anterior e usa novo nome com timestamp quando necessário.
'''
    generated = {'README_AUDITORIA_COMPACTA.md': readme.encode('utf-8'),
                 'VERIFICAR_COMPACTO.py': VERIFY_SOURCE.encode('utf-8'),
                 INVENTORY: encode(inventory), 'LINKS_REVISAO.json': encode(links),
                 'DUPLICATAS_REFERENCIADAS.json': encode({'files': aliases}),
                 'IDENTIFICACAO_REVISAO.json': encode({'created_at': started, 'before': before,
                     'after': after, 'baseline_originals_sha256': baseline.get('originals', {}),
                     'comparison': 'docs/evidencias/etapa10/comparison.json',
                     'baseline': 'docs/evidencias/etapa10/baseline.json'})}
    manifest = {'version': 1, 'created_at': started, 'before': before, 'after': after, 'files': {}}
    with zipfile.ZipFile(temporary, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=9, allowZip64=True) as archive:
        for name in sorted(set(files) | set(generated)):
            if not safe_name(name):
                raise ValueError('Caminho inseguro: ' + name)
            data = generated[name] if name in generated else files[name].read_bytes()
            archive.writestr(name, data)
            manifest['files'][name] = {'sha256': sha(data), 'crc32': format(zlib.crc32(data), '08x'), 'bytes': len(data)}
        archive.writestr(MANIFEST, encode(manifest))
    checked = verify_archive(temporary)
    # Nenhum overwrite: o destino preexistente e até um parcial anterior são preservados.
    if destination.exists():
        raise FileExistsError('Destino passou a existir durante a construção: ' + str(destination))
    temporary.rename(destination)
    checked.update(started_at=started, finished_at=now(), seconds=round(time.monotonic() - clock, 3),
                   archive=destination.name, zip_bytes=destination.stat().st_size, zip_sha256=cache.digest(destination),
                   before=before, after=after, sources_omitted=inventory['file_count'],
                   source_bytes_omitted=inventory['bytes'], sources_with_registered_urls=inventory['with_registered_urls'],
                   duplicate_bundles_omitted=len(aliases), project_files_deleted_or_modified=False)
    with destination.with_suffix(destination.suffix + '.sha256').open('x', encoding='ascii') as stream:
        stream.write(checked['zip_sha256'] + '  ' + destination.name + '\n')
    record = OUT / ('package_checked_compact_' + stamp() + '.json')
    with record.open('xb') as stream:
        stream.write(encode(checked))
    print(json.dumps(checked, ensure_ascii=True, indent=2))
    return checked


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify', type=Path, help='Conferir ZIP existente, sem construir outro')
    parser.add_argument('--plan', action='store_true', help='Listar seleção e tamanho, sem gravar pacote')
    args = parser.parse_args()
    if args.verify:
        print(json.dumps(verify_archive(args.verify), indent=2))
    elif args.plan:
        cache = Cache(); before, after, _ = validate_final_state(cache)
        files, aliases = select_files(before, after, cache); links = local_links(files)
        print(json.dumps({'before': before, 'after': after, 'files': len(files),
                          'bytes': sum(p.stat().st_size for p in files.values()),
                          'aliases': aliases, 'links_omitted': links['omitted_or_external'],
                          'selected': sorted(files)}, ensure_ascii=True, indent=2))
    else:
        build()
