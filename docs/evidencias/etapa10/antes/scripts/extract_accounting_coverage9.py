"""Extrai texto e manifesta fontes; nenhuma decisão contábil automática."""
from pathlib import Path
import hashlib,json,re,zipfile,sys
import pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/evidencias/etapa9/coverage'
sys.stdout.reconfigure(encoding='utf-8')
def save(p,o):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf-8')
def sha(b):return hashlib.sha256(b).hexdigest()
collection=OUT/'source_collection.json'
sources=(json.loads(collection.read_text(encoding='utf-8')) if collection.exists() else
         [json.loads(p.read_text(encoding='utf-8')) for p in sorted((OUT/'annual').glob('meta_*.json'))])
manifest=[]
for source in sources:
    if source['status']!='package_obtained':continue
    package=ROOT/source['path'];assert sha(package.read_bytes())==source['sha256']
    document=source['annual_document'];cnpj=source['cnpj']
    with zipfile.ZipFile(package) as z:
        member=next(n for n in z.namelist() if re.fullmatch(re.escape(str(document['ID_DOC']))+r'_.*\.pdf',n,re.I))
        raw=z.read(member)
    stem=f"{cnpj}_{document['ID_DOC']}_v{document['VERSAO']}"
    pdf=OUT/'pdf'/f'{stem}.pdf';pdf.parent.mkdir(exist_ok=True);pdf.write_bytes(raw)
    doc=pdfium.PdfDocument(raw);pages=[]
    for n,page in enumerate(doc):
        tp=page.get_textpage();text=tp.get_text_range();tp.close();page.close()
        pages.append({'page':n+1,'text':text})
    doc.close()
    textfile=OUT/'pages'/f'{stem}.json';save(textfile,pages)
    item={'cnpj':cnpj,'name':source['name'],'document_id':document['ID_DOC'],'reference':document['DT_REFER'],
        'version':document['VERSAO'],'cvm':document['CD_CVM'],'url':source['source'],
        'file':pdf.relative_to(ROOT).as_posix(),'sha256':sha(raw),'package_file':source['path'],'package_sha256':source['sha256'],
        'pdf_member':member,'page_count':len(pages),'pages_file':textfile.relative_to(ROOT).as_posix(),
        'cashflow_candidates':[p['page'] for p in pages if '6.02' in p['text'] or ('caixa' in p['text'].lower() and 'investimento' in p['text'].lower() and ('financiamento' in p['text'].lower() or 'intang' in p['text'].lower()))]}
    manifest.append(item)
    print(cnpj,item['page_count'],item['cashflow_candidates'],flush=True)
save(OUT/'source_manifest.json',manifest)
