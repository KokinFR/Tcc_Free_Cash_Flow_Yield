"""Verificação independente dos arquivos citados, hashes e localizadores PDF."""
from pathlib import Path
import hashlib, json, re
import pypdfium2 as pdfium

ROOT=Path(__file__).resolve().parents[4]
OUT=Path(__file__).resolve().parent
proposals=[]
for proposal_file in ('proposals.json','proposals_extra_batch3.json'):
    path=OUT/proposal_file
    if path.exists():proposals.extend(json.loads(path.read_text(encoding='utf8')))
results=[]
for proposal in proposals:
    for source in proposal['supporting_sources']:
        file=source.get('file')
        if not file:
            continue
        path=ROOT/file
        row={'cnpj':proposal['cnpj'],'class_id':proposal['class_id'],'file':file,'component':source.get('component')}
        try:
            raw=path.read_bytes()
            assert raw.startswith(b'%PDF'), 'not_pdf'
            assert hashlib.sha256(raw).hexdigest()==source['sha256'], 'sha256_mismatch'
            with pdfium.PdfDocument(path) as pdf:
                pages=source.get('pages',[])
                # Some annual sources describe page locators as a mapping.
                if isinstance(pages,dict):
                    pages=[p for group in pages.values() for p in group]
                for page in pages:
                    assert 1 <= page <= len(pdf), 'page_out_of_range'
                    assert pdf[page-1].get_textpage().get_text_range().strip(), 'empty_text_at_locator'
                row.update(pdf_pages=len(pdf),checked_pages=pages,hash_verified=True)
            row['status']='passed'
        except Exception as exc:
            row.update(status='failed',error=str(exc))
        results.append(row)
(OUT/'proposal_assets_validation.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
summary={'checks':len(results),'passed':sum(r['status']=='passed' for r in results),'failed':sum(r['status']=='failed' for r in results)}
print(json.dumps(summary))
raise SystemExit(1 if summary['failed'] else 0)
