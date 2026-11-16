"""Rota pública Tela99 para PDFs IPE, mantendo a resposta inicial preservada."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,concurrent.futures,hashlib,json,httpx
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidencias/etapa8/capital'
parser=argparse.ArgumentParser();parser.add_argument('--collection',required=True);parser.add_argument('--label',required=True);args=parser.parse_args()
rows=json.loads((OUT/args.collection).read_text(encoding='utf8'))
def retry(row):
    result=dict(row);source=row['source'].replace('Tela=ext','Tela=99')
    result.update(source=source,previous_source=row['source'],collected_at=datetime.now(timezone.utc).isoformat(),
                  previous_status=row['status'],attempts=[])
    try:
        response=httpx.get(source,follow_redirects=True,timeout=httpx.Timeout(45,connect=10));raw=response.content
        sha=hashlib.sha256(raw).hexdigest();path=OUT/'annual_pdf'/f'retry_{row["cnpj"]}_{row["annual_document"]["ID_DOC"]}_{sha[:12]}.pdf'
        path.write_bytes(raw);response.raise_for_status();result.update(path=path.relative_to(ROOT).as_posix(),sha256=sha,
            bytes=len(raw),http_status=response.status_code,status='primary_pdf_obtained'if raw.startswith(b'%PDF-')else'source_unavailable')
    except Exception as exc:result.update(status='source_unavailable',issue=str(exc))
    print(row['cnpj'],result['status'],flush=True);return result
with concurrent.futures.ThreadPoolExecutor(max_workers=3)as pool:records=list(pool.map(retry,[r for r in rows if r['status']!='primary_pdf_obtained']))
(OUT/f'{args.label}_collection.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'attempted':len(records),'primary_pdfs':sum(r['status']=='primary_pdf_obtained'for r in records)}))
