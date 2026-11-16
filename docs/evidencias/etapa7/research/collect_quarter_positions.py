"""Coleta pontual de posição ITR: apenas capital, sem modificar o numerador anual."""
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import urlparse, parse_qs
import base64
import hashlib
import io
import json
import re
import zipfile
import requests

OUT = Path(__file__).resolve().parent
BASE = 'https://sistemaswebb3-listados.b3.com.br/listedCompaniesProxy/CompanyCall/GetListStructuredReports/'
TARGETS = [('09346601000125', '21610'), ('02351144000118', '20800'), ('52270350000171', '27634')]
CUTOFF = '2026-11-14'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    records, inputs = [], []
    for cnpj, cvm in TARGETS:
        payload = {'codeCVM': cvm, 'language': 'pt-br', 'status': True, 'year': '2026', 'typeReport': '3'}
        url = BASE + base64.b64encode(json.dumps(payload, separators=(',', ':')).encode()).decode()
        record = {'cnpj': cnpj, 'cvm': cvm, 'collected_at': datetime.now(timezone.utc).isoformat(),
                  'index_source': url, 'cutoff': CUTOFF, 'used_for_fcf': False, 'attempts': []}
        try:
            response = requests.get(url, timeout=(10, 30))
            response.raise_for_status()
            index_path = OUT / f'quarter_index_{cnpj}.json'
            index_path.write_bytes(response.content)
            record.update(index_file=index_path.name, index_sha256=digest(response.content), index_status=response.status_code)
            filings = [f for f in response.json().get('itr', []) if f.get('dateTimeReference', '9999')[:10] <= CUTOFF
                       and f.get('deliveryDateTime', '9999')[:10] <= CUTOFF]
            assert all(str(f['company']['codeCVM']).zfill(6) == cvm.zfill(6) for f in filings)
            filings.sort(key=lambda f: (f['dateTimeReference'], f['deliveryDateTime'], int(f['version'])))
            record['latest'] = filings[-1] if filings else None
            if not filings:
                raise ValueError('Nenhum ITR no índice dentro do corte')
            filing = filings[-1]
            query = parse_qs(urlparse(filing['urlDownload']).query)
            seq = (query.get('numSequencia') or query.get('NumeroSequencialDocumento'))[0]
            expected = {'cnpj': cnpj, 'cvm': cvm.zfill(6), 'document_id': seq, 'type': 'ITR',
                        'reference': filing['dateTimeReference'][:10], 'version': str(filing['version'])}
            record['expected'] = expected
            endpoints = [filing['urlDownload'], f'https://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento={seq}']
            for n, endpoint in enumerate(endpoints, 1):
                attempt = {'url': endpoint, 'collected_at': datetime.now(timezone.utc).isoformat()}
                try:
                    download = requests.get(endpoint, timeout=(10, 60))
                    attempt.update(status=download.status_code, bytes=len(download.content), sha256=digest(download.content),
                                   content_type=download.headers.get('Content-Type'))
                    download.raise_for_status()
                    raw_path = OUT / f'quarter_{cnpj}_{seq}_attempt{n}.bin'
                    raw_path.write_bytes(download.content)
                    attempt['raw_response'] = raw_path.name
                    if not zipfile.is_zipfile(io.BytesIO(download.content)):
                        raise ValueError('Resposta não é pacote ZIP nativo')
                    with zipfile.ZipFile(io.BytesIO(download.content)) as z:
                        xmls = [name for name in z.namelist() if re.fullmatch(r'\d+ITR.*\.xml', name, re.I)]
                        pdfs = [name for name in z.namelist() if name.lower().endswith('.pdf')]
                        assert len(xmls) == 1 and pdfs, 'Pacote sem XML/PDF unívoco'
                    path = OUT / f'quarter_{cnpj}_{seq}_v{filing["version"]}.zip'
                    path.write_bytes(download.content)
                    record.update(package_file=path.name, source=endpoint, sha256=digest(download.content),
                                  bytes=len(download.content), status='native_package_obtained_not_yet_validated')
                    inputs.append({'path': path.relative_to(OUT.parents[3]).as_posix(), 'sha256': record['sha256'],
                                   'source': endpoint, 'expected': expected})
                    record['attempts'].append(attempt)
                    break
                except Exception as exc:
                    attempt['error'] = str(exc)
                    record['attempts'].append(attempt)
            if not record.get('package_file'):
                record['status'] = 'native_package_unavailable'
        except Exception as exc:
            record['error'] = str(exc)
        records.append(record)
        print(json.dumps(record, ensure_ascii=True), flush=True)
    (OUT / 'quarter_position_sources.json').write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding='utf-8')
    (OUT / 'quarter_capital_inputs.json').write_text(json.dumps(inputs, ensure_ascii=False, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
