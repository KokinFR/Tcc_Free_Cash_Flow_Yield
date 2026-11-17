"""Restaura evidências locais originais, sem rede e sem substituir arquivos.

O catálogo de pacotes confirma hashes de fixtures quando disponíveis. Fontes
físicas consumidas têm também o hash exigido pela revisão contábil preservada.
"""
from pathlib import Path
from datetime import datetime, timezone
from collections import defaultdict
import argparse
import ast
import hashlib
import json
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'docs/evidencias/estabilizacao'


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024*1024), b''):
            h.update(block)
    return h.hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', type=Path, default=ROOT.parent/'Test')
    parser.add_argument('--additional-list', type=Path)
    args = parser.parse_args()
    source = args.source.resolve()
    seeds, required_hash = set(), {}
    for path in (ROOT/'tests').glob('*.py'):
        tree = ast.parse(path.read_text(encoding='utf-8-sig'))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value.startswith('docs/'):
                candidate = source/node.value
                if candidate.is_file():
                    seeds.add(node.value)
    folders = ['etapa10/coverage', 'etapa10/accounting', 'etapa10/latest/fixtures',
               'etapa9/coverage', 'etapa9/smartfit', 'etapa11/coverage', 'etapa11/activity']
    for folder in folders:
        for path in (source/'docs/evidencias'/folder).rglob('*'):
            if path.is_file() and path.suffix in {'.csv', '.json', '.txt', '.md', '.html'} and 'antes' not in path.parts:
                seeds.add(path.relative_to(source).as_posix())
    seeds.update(['docs/evidencias/etapa8/accounting/allos_annual_dfc.csv',
        'docs/evidencias/etapa8/accounting/documented_account_reviews.json',
        'docs/evidencias/etapa9/antes/config/accounting_reviews.json',
        'docs/evidencias/etapa6/latest/native/itr_84429695000111_161774_v1.zip',
        'docs/evidencias/etapa6/latest/native/meta_08312229000173.json',
        'docs/evidencias/etapa6/latest/issuer/azzas_itr_3t26.pdf',
        'docs/evidencias/etapa6/latest/issuer/unicasa_itr_3t26.pdf'])
    for path in (source/'docs/evidencias/etapa6/latest/proofs').glob('*.txt'):
        seeds.add(path.relative_to(source).as_posix())
    eztec = read(source/'docs/evidencias/etapa6/latest/native/meta_08312229000173.json')
    seeds.add('docs/evidencias/etapa6/latest/'+eztec['file'])
    for row in read(source/'docs/evidencias/etapa9/coverage/cosan_historical/validated_manifest.json'):
        seeds.update([row['raw_file'], row['extracted_pages']])
        required_hash[row['raw_file']] = row['raw_sha256']
    if args.additional_list:
        for item in read(args.additional_list):
            if isinstance(item, str):
                seeds.add(item)
            else:
                seeds.add(item['file'])
                if item.get('sha256'):
                    required_hash[item['file']] = item['sha256']
    for s in ('current', 'latest'):
        rid = read(ROOT/f'data/latest_{s}.json')['id']
        for c in read(ROOT/'data/runs'/rid/'results.json')['companies']:
            for check in c['flow'].get('source_checks', []):
                seeds.add(check['file'])
                required_hash[check['file']] = check['expected_sha256']
    catalog, packages = defaultdict(list), []
    for name in ['AUDITORIA_ETAPA6_COMPACTA.zip', 'AUDITORIA_ETAPA8_COMPACTA.zip',
                 'AUDITORIA_ETAPA9_COMPACTA_20261115T065708437575Z.zip', 'AUDITORIA_ETAPA10_COMPACTA.zip']:
        path = source/name
        archive_sha = sha(path)
        sidecar = path.with_name(path.name+'.sha256')
        expected = sidecar.read_text(encoding='utf-8-sig').split()[0] if sidecar.exists() else None
        packages.append({'file': name, 'sha256': archive_sha, 'sidecar_sha256': expected,
                         'status': 'verified' if expected == archive_sha else 'sidecar_mismatch_not_used'})
        if expected != archive_sha:
            continue
        with zipfile.ZipFile(path) as z:
            manifest = json.loads(z.read('MANIFESTO_SHA256.json'))
        for file, proof in manifest.get('files', {}).items():
            catalog[file].append({'archive': name, 'archive_sha256': archive_sha, 'sha256': proof['sha256']})
    records = []
    for name in sorted(seeds):
        original, target = (source/name).resolve(), (ROOT/name).resolve()
        if not original.is_relative_to(source) or not target.is_relative_to(ROOT.resolve()) or not name.startswith('docs/'):
            raise ValueError('Caminho de evidência fora do escopo: '+name)
        if not original.is_file():
            records.append({'file': name, 'status': 'original_unavailable'})
            continue
        value = sha(original)
        if name in required_hash and required_hash[name] != value:
            records.append({'file': name, 'sha256': value, 'status': 'bound_source_hash_mismatch_not_applied'})
            continue
        matches = [c for c in catalog.get(name, []) if c['sha256'] == value]
        record = {'file': name, 'original': str(original), 'sha256': value, 'bytes': original.stat().st_size,
                  'historical_package_proofs': matches, 'bound_source_hash': required_hash.get(name)}
        if target.exists():
            record['status'] = 'already_present_matching' if sha(target) == value else 'existing_different_not_overwritten'
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            with original.open('rb') as src, target.open('xb') as dst:
                shutil.copyfileobj(src, dst)
            assert sha(target) == value
            record['status'] = 'restored'
        records.append(record)
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%f')
    with (OUT/f'restored_evidence_{stamp}.json').open('x', encoding='utf-8') as f:
        json.dump({'source': str(source), 'packages': packages, 'files': records}, f, ensure_ascii=False, indent=2)
    print(json.dumps({'restored': sum(r['status'] == 'restored' for r in records),
                      'bytes_restored': sum(r.get('bytes', 0) for r in records if r['status'] == 'restored'),
                      'unavailable': [r for r in records if r['status'] not in {'restored', 'already_present_matching'}]}))


if __name__ == '__main__':
    main()
