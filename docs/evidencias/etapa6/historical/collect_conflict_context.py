"""Collect adjacent monthly ledgers and the Technos board proposal; no model mutation."""
from pathlib import Path
import concurrent.futures
import hashlib
import json
import requests
import pypdfium2 as pdfium

OUT = Path(__file__).parent

def collect(item):
    path = OUT / item['file']
    url = item['url']
    if not path.exists():
        r = requests.get(url, timeout=60)
        r.raise_for_status()
        if not r.content.startswith(b'%PDF'):
            url = url.replace('/ENET/', '/ENETCONSULTA/')
            r = requests.get(url, timeout=60)
            r.raise_for_status()
        if not r.content.startswith(b'%PDF'):
            raise ValueError('Non-PDF response from official route')
        path.write_bytes(r.content)
    return dict(item, url=url, sha256=hashlib.sha256(path.read_bytes()).hexdigest(), bytes=path.stat().st_size)

if __name__ == '__main__':
    index = json.loads((OUT / 'conflict_monthly_history_index.json').read_text(encoding='utf-8'))
    items = [dict(file=f"individual_{r['cnpj']}_{r['Data_Referencia'][:7].replace('-', '')}.pdf", url=r['Link_Download'], source=r) for r in index if r['Data_Referencia'] != '2025-12-01']
    items.append({'file': 'technos_approved_rca_plan.pdf', 'url': 'https://www.grupotechnos.com.br/upload/files/1408_RCA-Technos-SOP-e-Matching-2025.pdf',
                  'source_qualification':'RCA de12/12/2024 aprova submissão dos planos à AGE de10/01/2025. O nome legado do arquivo não significa aprovação final pela AGE nem comprova titularidade de ações em31/12/2025.'})
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(collect, items))
    for r in results:
        p = OUT / r['file']
        doc = pdfium.PdfDocument(p)
        texts = [page.get_textpage().get_text_range() for page in doc]
        r['pages'] = len(texts)
        p.with_suffix('.txt').write_text('\n\n'.join(f'PAGE {i+1}\n{t}' for i, t in enumerate(texts)), encoding='utf-8')
        print(r['file'], r['pages'], r['bytes'], flush=True)
    (OUT / 'conflict_context_sources.json').write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
