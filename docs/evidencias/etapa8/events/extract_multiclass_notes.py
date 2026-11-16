from pathlib import Path
import zipfile,re,json,hashlib,pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent/'multiclass';OUT.mkdir(exist_ok=True)
ids=['03847461000192','17161241000115','33467572000134','82640558000104','84683671000194','92693019000189']
report=[]
report.extend(json.loads((ROOT/'docs/evidencias/etapa8/capital/capital_sources_manifest.json').read_text(encoding='utf8')))
for file in (ROOT/'docs/evidencias/etapa8/capital').glob('batch*report.json'):
    report.extend(json.loads(file.read_text(encoding='utf8')).get('processed',[]))
for c in ids:
    files=list((ROOT/'docs/evidencias/etapa8/capital/annual').glob('dfp_'+c+'*.zip'));assert len(files)==1,(c,files)
    package=files[0];meta=next(r for r in report if Path(r['path']).name==package.name)
    with zipfile.ZipFile(package) as z:
        names=[n for n in z.namelist() if n.lower().endswith('.pdf')];assert len(names)==1
        path=OUT/(package.stem+'.pdf')
        if not path.exists():path.write_bytes(z.read(names[0]))
    with pdfium.PdfDocument(path) as pdf:pages=[dict(page=i+1,text=pdf[i].get_textpage().get_text_range()) for i in range(len(pdf))]
    record=dict(cnpj=c,selected_document=meta['expected'],url=meta['source'],zip_file=package.relative_to(ROOT).as_posix(),zip_sha256=hashlib.sha256(package.read_bytes()).hexdigest(),pdf_member=names[0],pdf_file=path.relative_to(ROOT).as_posix(),pdf_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),pages=pages)
    (OUT/(c+'_pages.json')).write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf8')
    hits=[]
    for p in pages:
        matches=list(re.finditer(r'capital\s+social|a.{1,4}es\s+em\s+tesouraria',p['text'],re.I))
        if matches and p['page']>3:
            snippets=[' '.join(p['text'][max(0,m.start()-100):m.end()+550].split()) for m in matches[:2]]
            hits.append(dict(page=p['page'],snippets=snippets))
    (OUT/(c+'_matches.json')).write_text(json.dumps(hits,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(dict(cnpj=c,pages=len(pages),matches=hits),ensure_ascii=True),flush=True)
