"""Recortes primarios identicos visualmente; nenhum arquivo de origem e apagado."""
from pathlib import Path
import json,hashlib,zipfile
import pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[4];BASE=Path(__file__).resolve().parent;OUT=BASE/'capital_notes/compact_v3'
OUT.mkdir(exist_ok=True)
proposals=json.loads((BASE/'capital_notes_extra_v3.json').read_text(encoding='utf-8'))
sources={}
for company in proposals['companies']:
    for s in company['sources']:
        key=(s['file'],s.get('pdf_member'))
        entry=sources.setdefault(key,dict(s,pages=set()))
        entry['pages'].update(s['pages'])
for d in proposals['diagnostics']:
    for k in ['native_source','additional_annual_source']:
        s=d.get(k)
        if not s or not s['pages']:continue
        key=(s['file'],s.get('pdf_member'));entry=sources.setdefault(key,dict(s,pages=set()));entry['pages'].update(s['pages'])
records=[]
for i,((file,member),s) in enumerate(sources.items(),1):
    path=ROOT/file;raw=path.read_bytes();assert hashlib.sha256(raw).hexdigest()==s['sha256']
    if member:
        with zipfile.ZipFile(path) as z:raw=z.read(member)
    source_hash=hashlib.sha256(raw).hexdigest()
    if member:assert source_hash==s['pdf_sha256']
    original=pdfium.PdfDocument(raw);pages=sorted(s['pages'])
    assert all(1<=p<=len(original) for p in pages)
    copy=pdfium.PdfDocument.new();copy.import_pages(original,[p-1 for p in pages])
    doc=s['source_document'];dest=OUT/f"{i:02d}_{doc['cnpj']}_{doc['document_id']}_v{doc['version']}_pages.pdf"
    copy.save(dest);copy.close();check=pdfium.PdfDocument(dest);assert len(check)==len(pages)
    verification=[]
    for j,p in enumerate(pages):
        a=original[p-1];b=check[j];ia=a.render(scale=.6).to_pil();ib=b.render(scale=.6).to_pil()
        assert ia.size==ib.size and ia.tobytes()==ib.tobytes(),(file,p)
        verification.append({'clip_page':j+1,'physical_source_page':p,'pixels_equal':True})
        if doc['cnpj']=='47960950000121' and doc['document_id']=='985391' and p==2:ib.save(OUT/'mglu_bonus_cum_ex_credit_preview.png')
        a.close();b.close()
    original.close();check.close()
    records.append({'file':dest.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'bytes':dest.stat().st_size,
        'original_file':file,'original_package_sha256':s['sha256'] if member else None,'original_pdf_member':member,'original_pdf_sha256':source_hash,
        'url':s['url'],'source_document':doc,'physical_pages':pages,'page_mapping':verification,
        'verification':'Recorte reaberto e renderizado; todos os pixels em43,2dpi identicos a pagina de origem. O corpo original e cabecalhos nao foram editados.'})
(OUT/'manifest.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'pdfs':len(records),'pages':sum(len(r['physical_pages']) for r in records),'bytes':sum(r['bytes'] for r in records),'all_pixels_equal':True}))
