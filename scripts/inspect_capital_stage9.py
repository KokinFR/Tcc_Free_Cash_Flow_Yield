"""Leitura documental isolada; não registra capital nem altera execuções."""
from pathlib import Path
import json, re, sys, zipfile, hashlib
import pypdfium2 as pdf
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/evidencias/etapa9/capital'
OUT.mkdir(parents=True,exist_ok=True)
COMPANIES=['00864214000106','03220438000173','03342704000130','09295063000197','33611500000119','52017473000103','61351532000168','61584140000149','89463822000112','92665611000177']
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
run=load(ROOT/'data/runs/20261115T012614_c081c348/results.json')
downloads=load(ROOT/'docs/evidencias/etapa5/historical/annual_downloads.json')
manifest=[]
for c in run['companies']:
    if c['cnpj'] not in COMPANIES:continue
    cid=c['cnpj'];d=c['document'];p=ROOT/'docs/evidencias/etapa8/capital/annual'/f'dfp_{cid}_{d["ID_DOC"]}_v{d["VERSAO"]}.zip'
    if p.is_file():
        with zipfile.ZipFile(p) as z:
            n=next(n for n in z.namelist() if n.lower().endswith('.pdf'))
            dest=OUT/f'{cid}_dfp_{d["ID_DOC"]}_v{d["VERSAO"]}.pdf'
            if not dest.exists():dest.write_bytes(z.read(n))
        m={'archive':p.relative_to(ROOT).as_posix(),'archive_sha256':sha(p),'member':n,'url':d['LINK_DOC'],'source_document':d,'source_type':'DFP_native_package'}
    else:
        candidates=list((ROOT/'docs/evidencias/etapa5/historical').glob(f'annual_{cid}_*.pdf'))
        candidates+=list((ROOT/'docs/evidencias/etapa8/capital/annual_pdf').glob(f'annual_{cid}_{d["ID_DOC"]}_*.pdf'))
        candidates=[p for p in candidates if p.read_bytes().startswith(b'%PDF')]
        if not candidates:continue
        dest=candidates[0]
        source=next(r for r in downloads if r['cnpj']==cid and Path(r['file']).name==dest.name and r['sha256']==sha(dest))
        m={'url':source['source']['Link_Download'],'source_document':source['source'],'source_type':'preserved_complementary_primary_annual_IPE',
           'association':'Companhia e exercício coincidem; documento IPE complementar preservado, não é uma substituição silenciosa da DFP selecionada.'}
    with pdf.PdfDocument(dest) as pd:
        pages=[{'page':i+1,'text':pd[i].get_textpage().get_text_range()} for i in range(len(pd))]
    pagefile=OUT/f'{cid}_annual_pages.json';pagefile.write_text(json.dumps(pages,ensure_ascii=False,indent=2),encoding='utf-8')
    (OUT/f'{cid}_annual.txt').write_text('\n\n'.join(f'PHYSICAL PAGE {p["page"]}\n{p["text"]}' for p in pages),encoding='utf-8')
    manifest.append({'cnpj':cid,'document':d,'file':dest.relative_to(ROOT).as_posix(),'sha256':sha(dest),'pages':len(pages),'extracted_pages':pagefile.relative_to(ROOT).as_posix(),**m})
(OUT/'annual_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps([{'cnpj':r['cnpj'],'pages':r['pages']} for r in manifest]))
