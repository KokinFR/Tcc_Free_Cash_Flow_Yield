"""Congela a etapa 2 e prepara reprodução isolada do commit pré-integração."""
from pathlib import Path
import hashlib
import io
import json
import os
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'docs/evidencias/estabilizacao'


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024*1024), b''):
            h.update(block)
    return h.hexdigest()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    baseline = OUT/'baseline.json'
    if not baseline.exists():
        runs = {}
        for s in ('current', 'latest'):
            rid = json.loads((ROOT/f'data/latest_{s}.json').read_text())['id']
            r = json.loads((ROOT/'data/runs'/rid/'results.json').read_text(encoding='utf-8'))
            runs[s] = {'id': rid, 'fcf': r['fcf_available'], 'capital': r['market_complete'],
                       'yields': r['calculated'], 'pending': r['pending'],
                       'companies': {c['cnpj']: {'fcf': c['flow']['fcf'], 'market_cap': c['market']['market_cap'],
                           'yield_percent': c['yield_percent'], 'rank': c['rank']} for c in r['companies']}}
        files = list((ROOT/'src/fcf').glob('*.py')) + list((ROOT/'tests').glob('*.py'))
        files += list((ROOT/'config').rglob('*')) + list((ROOT/'web').glob('*'))
        for s in runs:
            files.append(ROOT/'data/runs'/runs[s]['id']/'results.json')
        data = {'runs': runs, 'files': {p.relative_to(ROOT).as_posix(): sha(p) for p in files if p.is_file()},
                'git_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()}
        with baseline.open('x', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    frozen = json.loads(baseline.read_text(encoding='utf-8'))
    before = json.loads((ROOT/'docs/evidencias/integracao_metodologia/baseline.json').read_text(encoding='utf-8'))
    work = ROOT/'.audit'
    work.mkdir(exist_ok=True)
    (work/'.gitignore').write_text('*\n', encoding='utf-8')
    dest = work/'preintegration'
    if not dest.exists():
        dest.mkdir()
        raw = subprocess.check_output(['git', 'archive', '--format=zip', frozen['git_commit']], cwd=ROOT)
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            for name in z.namelist():
                path = (dest/name).resolve()
                if not path.is_relative_to(dest.resolve()):
                    raise ValueError('Archive path outside isolated copy')
                if name.endswith('/'):
                    path.mkdir(parents=True, exist_ok=True)
                else:
                    path.parent.mkdir(parents=True, exist_ok=True)
                    with path.open('xb') as f:
                        f.write(z.read(name))
        # Dados locais compartilhados por hardlink, somente para testes de leitura.
        for folder in ('raw', 'runs'):
            for source in (ROOT/'data'/folder).rglob('*'):
                if source.is_file():
                    target = dest/source.relative_to(ROOT)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    os.link(source, target)
    matched = {}
    for name, expected in before['preserved_files'].items():
        if name.startswith('src/'):
            p = dest/name
            payload = p.read_bytes()
            variants = [payload, payload.replace(b'\r\n', b'\n'), payload.replace(b'\r\n', b'\n').replace(b'\n', b'\r\n')]
            matched[name] = any(hashlib.sha256(v).hexdigest() == expected for v in variants)
    assert all(matched.values()), matched
    proof = {'commit': frozen['git_commit'], 'source_matches_preintegration_hashes_allowing_checkout_newlines': matched,
             'isolated_root': dest.relative_to(ROOT).as_posix(), 'original_docs_not_restored_yet': True}
    path = OUT/'preintegration_source_proof.json'
    if not path.exists():
        with path.open('x', encoding='utf-8') as f:
            json.dump(proof, f, ensure_ascii=False, indent=2)
    print(json.dumps({'isolated_root': str(dest), 'matching_original_modules': len(matched)}))


if __name__ == '__main__':
    main()
