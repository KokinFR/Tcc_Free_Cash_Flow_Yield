from pathlib import Path
import importlib.util,json,zipfile,hashlib,pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[5];OUT=Path(__file__).resolve().parent/'native_two';OUT.mkdir(exist_ok=True)
spec=importlib.util.spec_from_file_location('capital_collector_readonly_route',ROOT/'scripts/collect_annual_capital8.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
m.OUT=OUT
run=json.loads((ROOT/'data/runs/20261115T000750_1f41cca5/results.json').read_text(encoding='utf8'));results=[]
for c in ['61351532000168','61584140000149']:
    row=next(r for r in run['companies'] if r['cnpj']==c);r=m.collect(row)
    if r.get('status')=='package_obtained':
        path=ROOT/r['path']
        with zipfile.ZipFile(path) as z:
            pdfs=[n for n in z.namelist() if n.lower().endswith('.pdf')];assert len(pdfs)==1
            pdfpath=OUT/(path.stem+'.pdf');pdfpath.write_bytes(z.read(pdfs[0]));r['pdf_file']=pdfpath.relative_to(ROOT).as_posix();r['pdf_sha256']=hashlib.sha256(pdfpath.read_bytes()).hexdigest()
        with pdfium.PdfDocument(pdfpath) as pdf:pages=[dict(page=i+1,text=pdf[i].get_textpage().get_text_range()) for i in range(len(pdf))]
        r['pages']=len(pages);pdfpath.with_suffix('.json').write_text(json.dumps(pages,ensure_ascii=False,indent=2),encoding='utf8')
    results.append(r)
(OUT/'manifest.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps([dict(cnpj=r['cnpj'],status=r['status'],pages=r.get('pages')) for r in results]))
