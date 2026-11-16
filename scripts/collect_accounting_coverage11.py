"""Coleta/extrai DFPs selecionadas para propostas isoladas da etapa 11.

Reutiliza o coletor primário existente, mas conserva todos os novos bytes,
tentativas e extrações exclusivamente no diretório desta frente.
"""
from pathlib import Path
from datetime import datetime
import argparse, concurrent.futures, hashlib, json, re, sys, zipfile
import xml.etree.ElementTree as ET
import pypdfium2 as pdfium

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import collect_annual_capital8 as native

OUT = ROOT / 'docs/evidencias/etapa11/coverage'
native.OUT = OUT

def read(path): return json.loads(path.read_text(encoding='utf-8'))
def sha(raw): return hashlib.sha256(raw).hexdigest()
def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False), encoding='utf-8')

def extract(source):
    if source['status'] != 'package_obtained': return None
    package = ROOT / source['path']; raw_package = package.read_bytes()
    assert sha(raw_package) == source['sha256']
    d = source['annual_document']; cnpj = source['cnpj']
    with zipfile.ZipFile(package) as archive:
        assert archive.testzip() is None, ('zip_crc_failed', cnpj)
        member = next(n for n in archive.namelist() if re.fullmatch(r'\d+DFP\d{2}-\d{2}-\d{4}v\d+\.xml', n, re.I))
        xml_raw = archive.read(member); xml = ET.fromstring(xml_raw)
        identity = {'cnpj': xml.findtext('./DadosEmpresa/CnpjEmpresa'), 'cvm': xml.findtext('./DadosEmpresa/CodigoCvm'),
                    'type_code': xml.findtext('./Documento/TipoDocumento'), 'version': xml.findtext('./Documento/VersaoDocumento'),
                    'reference': datetime.strptime(xml.findtext('./DadosDFP/DataReferencia'), '%d/%m/%Y').date().isoformat()}
        assert identity == {'cnpj': cnpj, 'cvm': d['CD_CVM'].zfill(6), 'type_code': '4', 'version': d['VERSAO'], 'reference': d['DT_REFER']}, (cnpj, identity)
        pdf_member = next(n for n in archive.namelist() if re.fullmatch(re.escape(str(d['ID_DOC'])) + r'_.*\.pdf', n, re.I))
        raw = archive.read(pdf_member)
    stem = f"{cnpj}_{d['ID_DOC']}_v{d['VERSAO']}"
    pdf = OUT / 'pdf' / f'{stem}.pdf'; pdf.parent.mkdir(parents=True, exist_ok=True); pdf.write_bytes(raw)
    doc = pdfium.PdfDocument(raw); pages = []
    for n, page in enumerate(doc):
        textpage = page.get_textpage(); text = textpage.get_text_range(); textpage.close(); page.close()
        pages.append({'page': n + 1, 'text': text})
    doc.close()
    versions = {v for page in pages for v in re.findall(r'Vers.o\s*:\s*(\d+)', page['text'])}
    assert versions == {d['VERSAO']}, ('pdf_version_mismatch', cnpj, versions)
    textfile = OUT / 'pages' / f'{stem}.json'; save(textfile, pages)
    return {'cnpj': cnpj, 'name': source['name'], 'document_id': d['ID_DOC'], 'reference': d['DT_REFER'],
            'version': d['VERSAO'], 'cvm': d['CD_CVM'], 'url': source['source'], 'collected_at': source['collected_at'],
            'file': pdf.relative_to(ROOT).as_posix(), 'sha256': sha(raw), 'bytes': len(raw),
            'package_file': source['path'], 'package_sha256': source['sha256'], 'package_bytes': len(raw_package),
            'xml_member': member, 'xml_sha256': sha(xml_raw), 'xml_identity': identity, 'package_crc_verified': True,
            'pdf_header_versions': sorted(versions), 'pdf_member': pdf_member, 'page_count': len(pages),
            'pages_file': textfile.relative_to(ROOT).as_posix(),
            'cashflow_candidates': [p['page'] for p in pages if '6.02' in p['text'] or ('caixa' in p['text'].lower() and 'investimento' in p['text'].lower() and ('financiamento' in p['text'].lower() or 'intang' in p['text'].lower()))]}

def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--run', required=True)
    parser.add_argument('--cnpjs', nargs='+', required=True); parser.add_argument('--label', required=True)
    parser.add_argument('--extract-only', action='store_true'); args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    companies = {r['cnpj']: r for r in read(ROOT / 'data/runs' / args.run / 'results.json')['companies']}
    if args.extract_only:
        records = read(OUT / f'source_collection_{args.label}.json')
    else:
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
            records = list(pool.map(native.collect, [companies[n] for n in args.cnpjs]))
        save(OUT / f'source_collection_{args.label}.json', records)
    manifest = []
    for source in records:
        extracted = extract(source)
        if extracted:
            manifest.append(extracted); print(extracted['cnpj'], extracted['page_count'], extracted['cashflow_candidates'], flush=True)
    save(OUT / f'source_manifest_{args.label}.json', manifest)
    print(json.dumps({'requested': len(records), 'verified': len(manifest)}))

if __name__ == '__main__': main()
