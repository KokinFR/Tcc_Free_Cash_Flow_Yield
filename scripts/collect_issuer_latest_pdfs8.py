"""Rotas de PDF do RI descobertas nas páginas oficiais, independentes do ZIP CVM."""
from pathlib import Path
from datetime import datetime,timezone
import concurrent.futures,hashlib,json,httpx
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidencias/etapa8/capital'
sources=[
    {'cnpj':'07206816000115','parent_official_page':'https://ri.mdiasbranco.com.br/',
     'source':'https://filemanager-cdn.mziq.com/published/fcf0301a-c792-45d6-a615-fc81722c9abe/8970f77f-862f-4a99-812b-4180e4860b85'},
    {'cnpj':'16590234000176','parent_official_page':'https://ri.azzas2154.com.br/',
     'source':'https://filemanager-cdn.mziq.com/published/2edfd667-eaa1-4187-9777-1528284720de/fd3ee755-07fb-4152-afc8-99581fe18678'},
    {'cnpj':'12528708000107','parent_official_page':'https://www.ri.aerisenergy.com.br/pt',
     'source':'https://d169uzu5o4xu1k.cloudfront.net/7d17322d-a2f2-4c4a-891e-8453846b7acc/2026/a73c02a7-eaf6-4e7d-9bc1-03a999c9e70a.pdf'}
]
native={r['cnpj']:r for r in json.loads((OUT/'latest_itr_collection.json').read_text(encoding='utf8'))}
def collect(source):
    result=dict(source);initial=native[source['cnpj']];expected=dict(initial['expected'])
    expected['name']=initial['filing']['company']['companyName']
    result.update(expected=expected,format='official_pdf',collected_at=datetime.now(timezone.utc).isoformat(),
                  numerator_changed=False,temporal_transport_proven=False)
    try:
        response=httpx.get(source['source'],follow_redirects=True,timeout=httpx.Timeout(60,connect=10));raw=response.content
        digest=hashlib.sha256(raw).hexdigest();directory=OUT/'latest_issuer_pdf';directory.mkdir(exist_ok=True)
        path=directory/f'itr_{source["cnpj"]}_{expected["document_id"]}_{digest[:12]}.pdf';path.write_bytes(raw)
        response.raise_for_status();result.update(status='primary_pdf_obtained' if raw.startswith(b'%PDF-') else 'source_unavailable',
            sha256=digest,path=path.relative_to(ROOT).as_posix(),bytes=len(raw),http_status=response.status_code)
    except Exception as exc:result.update(status='source_unavailable',issue=str(exc))
    print(source['cnpj'],result['status'],flush=True);return result
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:results=list(pool.map(collect,sources))
(OUT/'latest_issuer_pdf_collection.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
(OUT/'latest_issuer_pdf_inputs.json').write_text(json.dumps([r for r in results if r['status']=='primary_pdf_obtained'],ensure_ascii=False,indent=2),encoding='utf8')
