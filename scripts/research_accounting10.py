"""Read-only source collection for TIM/AZTE stage 10; no active evidence writes."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import argparse, hashlib, json, re
import httpx

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/evidencias/etapa10/accounting'

SPECS = [
    {'label': 'azte_annual_v2_enet', 'url': 'https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1500161&numSequencia=1024867&numVersao=2'},
    {'label': 'azte_annual_v2_consulta', 'url': 'https://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?Tela=99&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1500161&numSequencia=1024867&numVersao=2'},
    {'label': 'azte_ri_home', 'url': 'https://www.azevedotravassosenergia.com.br/'},
    {'label': 'azte_annual_legal_publication', 'url': 'https://www.jornalodiasp.com.br/wp-content/uploads/2026/04/ODIA_18-04-26_DIGITAL-Manifesto.pdf'},
    {'label': 'tim_ri_results', 'url': 'https://ri.tim.com.br/informacoes-financeiras/central-de-resultados/'},
]

def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')

def fetch(spec):
    row = dict(spec, collected_at=datetime.now(timezone.utc).isoformat())
    try:
        r = httpx.request(spec.get('method', 'GET'), spec['url'], json=spec.get('json'),
                          timeout=45, follow_redirects=True,
                          headers={'User-Agent': 'Mozilla/5.0 Academic FCFYield source audit'})
        raw = r.content
        sha = hashlib.sha256(raw).hexdigest()
        suffix = ('.pdf' if raw.startswith(b'%PDF') else '.zip' if raw.startswith(b'PK')
                  else '.json' if 'json' in r.headers.get('content-type', '') else '.html')
        path = OUT / 'sources' / (spec['label'] + '_' + sha[:12] + suffix)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        row.update(status=r.status_code, final_url=str(r.url), bytes=len(raw),
                   content_type=r.headers.get('content-type'), sha256=sha,
                   file=path.relative_to(ROOT).as_posix(), pdf_header=raw.startswith(b'%PDF'))
    except Exception as exc:
        row['error'] = type(exc).__name__ + ': ' + str(exc)
    return row

def extract(records):
    import pypdfium2 as pdf
    for row in records:
        if not row.get('pdf_header'):
            continue
        path = ROOT / row['file']
        try:
            doc = pdf.PdfDocument(path)
            pages = []
            for i, page in enumerate(doc):
                tp = page.get_textpage()
                pages.append({'physical_page': i + 1, 'text': tp.get_text_range()})
                tp.close()
                page.close()
            doc.close()
            target = path.with_suffix('.pages.json')
            save(target, pages)
            row.update(pages=len(pages), pages_file=target.relative_to(ROOT).as_posix())
        except Exception as exc:
            row['pdf_error'] = type(exc).__name__ + ': ' + str(exc)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--specs', type=Path)
    parser.add_argument('--label', default='initial_sources')
    args = parser.parse_args()
    specs = json.loads(args.specs.read_text(encoding='utf-8')) if args.specs else SPECS
    with ThreadPoolExecutor(max_workers=4) as pool:
        records = list(pool.map(fetch, specs))
    extract(records)
    save(OUT / (args.label + '.json'), records)
    print(json.dumps(records, ensure_ascii=True, indent=2))

if __name__ == '__main__':
    main()
