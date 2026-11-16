"""Coleta complementar limitada aos links reais da central de resultados do emissor."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup

OUT = Path(__file__).resolve().parent
page = OUT / 'saomartinho_results_index.html'
soup = BeautifulSoup(page.read_text(encoding='utf-8'), 'html.parser')
targets = {
    'Resultados 4T26': 'saomartinho_release_4t26.pdf',
    'Demonstrações Financeiras 4T26': 'saomartinho_financial_4t26.pdf',
    'Transcrição da Teleconferência de Resultados do 4T26': 'saomartinho_transcript_4t26.pdf',
}
manifest = json.loads((OUT / 'new_source_manifest.json').read_text(encoding='utf-8'))
for label, name in targets.items():
    links = [a for a in soup.find_all('a') if a.get_text(' ', strip=True) == label]
    assert len(links) == 1, label
    url = urljoin('https://ri.saomartinho.com.br/', links[0]['href'])
    record = {'file': name, 'url': url, 'label': label,
              'link_origin': page.name, 'collected_at': datetime.now(timezone.utc).isoformat()}
    try:
        response = requests.get(url, timeout=45, headers={'User-Agent': 'Mozilla/5.0'})
        response.raise_for_status()
        assert response.content.startswith(b'%PDF')
        (OUT / name).write_bytes(response.content)
        record.update(status=response.status_code, final_url=response.url,
                      sha256=hashlib.sha256(response.content).hexdigest(), bytes=len(response.content))
    except Exception as exc:
        record['error'] = str(exc)
    manifest = [v for v in manifest if v['file'] != name] + [record]
    print(json.dumps(record, ensure_ascii=True), flush=True)
(OUT / 'new_source_manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
