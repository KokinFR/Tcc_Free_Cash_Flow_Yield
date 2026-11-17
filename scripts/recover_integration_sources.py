"""Recuperação limitada a PDFs usados no ranking, com SHA anterior idêntico.

Não coleta emissores em massa e nunca substitui um arquivo existente.
"""
from pathlib import Path
import hashlib
import json
import sys
from datetime import datetime, timezone

import httpx

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from fcf.storage import latest_run


def main():
    out = ROOT/'docs/evidencias/integracao_metodologia'
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%f')
    targets = {}
    for c in latest_run('current')['companies']:
        recoverable = (c.get('eligibility', {}).get('eligible') is True
                       and c['market'].get('market_cap') is not None
                       and any(s['state'] != 'verified' for s in c['flow'].get('source_checks', [])))
        if c['yield_percent'] is None and not recoverable:
            continue
        for a in c['flow']['accounts']:
            r = a.get('review') or {}
            if r.get('source_file'):
                targets[r['source_file']] = r
    attempts = []
    with httpx.Client(follow_redirects=True, timeout=30, headers={'User-Agent': 'FCF-TCC academic source restoration'}) as client:
        for name, r in targets.items():
            path = (ROOT/name).resolve()
            if not path.is_relative_to(ROOT.resolve()):
                raise ValueError('Fonte fora do workspace')
            if path.exists():
                continue
            attempt = {'file': name, 'url': r['source'], 'expected_sha256': r['source_sha256']}
            try:
                response = client.get(r['source'])
                response.raise_for_status()
                raw = response.content
                sha = hashlib.sha256(raw).hexdigest()
                attempt.update(http_status=response.status_code, actual_sha256=sha, bytes=len(raw))
                if sha == r['source_sha256'] and raw.startswith(b'%PDF'):
                    path.parent.mkdir(parents=True, exist_ok=True)
                    with path.open('xb') as f:
                        f.write(raw)
                    attempt['status'] = 'restored_exact_original_hash'
                else:
                    path = out/'retrieved'/(sha+'.bin')
                    path.parent.mkdir(parents=True, exist_ok=True)
                    if not path.exists():
                        with path.open('xb') as f:
                            f.write(raw)
                    attempt.update(status='hash_mismatch_not_applied', response_file=path.relative_to(ROOT).as_posix())
            except httpx.HTTPError as exc:
                attempt.update(status='unavailable', error=str(exc))
            attempts.append(attempt)
            print(json.dumps(attempt, ensure_ascii=True), flush=True)
    with (out/f'source_recovery_{stamp}.json').open('x', encoding='utf-8') as f:
        json.dump(attempts, f, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    main()
