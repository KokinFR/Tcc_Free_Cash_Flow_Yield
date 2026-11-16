"""Fonte anual e informes próprios da Tegma encontrados no índice IPE preservado."""
from pathlib import Path
from datetime import datetime, timezone
import csv
import hashlib
import io
import json
import re
import zipfile
import requests

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[3]
archive = ROOT / 'docs/evidencias/etapa5/historical/ipe2026.zip'
rows = []
with zipfile.ZipFile(archive) as z:
    member = next(n for n in z.namelist() if n.endswith('.csv'))
    with z.open(member) as raw:
        for r in csv.DictReader(io.TextIOWrapper(raw, encoding='latin1'), delimiter=';'):
            if re.sub(r'\D', '', r['CNPJ_Companhia']) == '02351144000118':
                if r['Data_Referencia'].startswith('2025-12'):
                    rows.append(r)
selected = [r for r in rows if r['Tipo'] == 'Demonstrações Financeiras Anuais Completas' or
            'Mobili' in r['Categoria']]
manifest = json.loads((OUT / 'new_source_manifest.json').read_text(encoding='utf-8'))
for n, row in enumerate(selected):
    name = 'tegma_annual_2025.pdf' if row['Tipo'] == 'Demonstrações Financeiras Anuais Completas' else f'tegma_monthly_dec2025_{n}.pdf'
    record = {'file': name, 'url': row['Link_Download'], 'ipe': row,
              'collected_at': datetime.now(timezone.utc).isoformat()}
    try:
        response = requests.get(row['Link_Download'], timeout=45)
        response.raise_for_status()
        assert response.content.startswith(b'%PDF')
        (OUT / name).write_bytes(response.content)
        record.update(status=response.status_code, bytes=len(response.content), sha256=hashlib.sha256(response.content).hexdigest())
    except Exception as exc:
        record['error'] = str(exc)
    manifest = [x for x in manifest if x['file'] != name] + [record]
    print(json.dumps(record, ensure_ascii=True), flush=True)
(OUT / 'tegma_dec2025_ipe_index.json').write_text(json.dumps({'archive': archive.relative_to(ROOT).as_posix(), 'sha256': hashlib.sha256(archive.read_bytes()).hexdigest(), 'rows': rows}, ensure_ascii=False, indent=2), encoding='utf-8')
(OUT / 'new_source_manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
