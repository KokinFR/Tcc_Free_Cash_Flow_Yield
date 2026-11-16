"""Read-only primary-source collection. No review or valuation is created."""
from pathlib import Path
import concurrent.futures
import hashlib
import json
import re
import requests
import pypdfium2 as pdfium

OUT = Path(__file__).parent


def fetch(item):
    cnpj = item['cnpj']
    path = OUT / f'annual_{cnpj}_202512.pdf'
    if not path.exists():
        response = requests.get(item['Link_Download'], timeout=60)
        response.raise_for_status()
        if not response.content.startswith(b'%PDF'):
            path.with_suffix('.html').write_bytes(response.content)
            alternate = item['Link_Download'].replace('/ENET/', '/ENETCONSULTA/')
            response = requests.get(alternate, timeout=60)
            response.raise_for_status()
            if not response.content.startswith(b'%PDF'):
                raise ValueError('Both official endpoints returned non-PDF content')
            item['download_url'] = alternate
        path.write_bytes(response.content)
    payload = path.read_bytes()
    result = {'cnpj': cnpj, 'source': item, 'file': path.name,
              'bytes': len(payload), 'sha256': hashlib.sha256(payload).hexdigest()}
    if payload.startswith(b'%PDF'):
        if path.with_suffix('.txt').exists():
            result['cached_extraction'] = True
            return result
        doc = pdfium.PdfDocument(path)
        texts = [page.get_textpage().get_text_range() for page in doc]
        result['pages'] = len(texts)
        path.with_suffix('.txt').write_text('\n\n'.join(f'PAGE {i+1}\n{t}' for i, t in enumerate(texts)), encoding='utf-8')
        matches = []
        for i, t in enumerate(texts):
            if re.search(r'capital social|ações em tesouraria|a[çc][õo]es em circula', t, re.I):
                matches.append({'page': i+1, 'text': t})
        path.with_suffix('.matches.json').write_text(json.dumps(matches, ensure_ascii=False, indent=2), encoding='utf-8')
    return result


if __name__ == '__main__':
    items = json.loads((OUT / 'annual_documents.json').read_text(encoding='utf-8'))
    # PDFium is not thread safe; parse each official document sequentially.
    results = []
    for item in items:
        try:
            result = fetch(item)
        except Exception as exc:
            result = {'cnpj': item['cnpj'], 'source': item, 'error': repr(exc)}
        results.append(result)
        print(item['cnpj'], result.get('pages'), flush=True)
        (OUT / 'annual_downloads.json').write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
    (OUT / 'annual_downloads.json').write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps([{k: v for k, v in r.items() if k != 'source'} for r in results], ensure_ascii=True))
