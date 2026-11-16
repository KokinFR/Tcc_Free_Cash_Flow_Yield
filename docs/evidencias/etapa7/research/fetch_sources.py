"""Coleta limitada de fontes primárias adicionais; não altera política ou dados financeiros."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import requests

OUT = Path(__file__).resolve().parent
SOURCES = [
    ('tim_2025_sec_20f.html', 'https://www.sec.gov/Archives/edgar/data/1826168/000129281426001915/timbform20f_2025.htm'),
    ('tim_2025_sec_6k.html', 'https://www.sec.gov/Archives/edgar/data/1826168/000129281426000307/timbfs4q25_6k.htm'),
    ('saomartinho_fre_4t26.pdf', 'https://ri.saomartinho.com.br/Download.aspx?Arquivo=NgPf6SxMfvPiIQCmEdJbJQ%3D%3D&IdCanal=1FRJ+fCaqsx5abYnluycDg%3D%3D'),
    ('saomartinho_results_index.html', 'https://ri.saomartinho.com.br/listresultados.aspx?idCanal=fS+4uUvKjHXkO8cVhhZAlQ%3D%3D'),
    ('saomartinho_capital_august2026.html', 'https://ri.saomartinho.com.br/show.aspx?idCanal=R5Ij3GOB94xTwT3cJ6Cf5w%3D%3D'),
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = []
    for name, url in SOURCES:
        path = OUT / name
        record = {'file': name, 'url': url, 'collected_at': datetime.now(timezone.utc).isoformat()}
        try:
            response = requests.get(url, timeout=45, headers={'User-Agent': 'Mozilla/5.0 (compatible; academic financial document audit)'})
            record.update(status=response.status_code, final_url=response.url, content_type=response.headers.get('Content-Type'))
            response.raise_for_status()
            if name.endswith('.pdf') and not response.content.startswith(b'%PDF'):
                raise ValueError('Resposta não contém PDF')
            path.write_bytes(response.content)
            record.update(sha256=hashlib.sha256(response.content).hexdigest(), bytes=len(response.content))
        except Exception as exc:
            record['error'] = str(exc)
        manifest.append(record)
        print(json.dumps(record, ensure_ascii=True), flush=True)
    (OUT / 'new_source_manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
