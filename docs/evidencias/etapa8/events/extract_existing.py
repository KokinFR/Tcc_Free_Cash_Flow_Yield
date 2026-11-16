"""Preserva excertos das fontes primárias anuais já obtidas; nenhuma decisão."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,hashlib
import pdfplumber
import pypdfium2 as pdfium

ROOT=Path(__file__).resolve().parents[4]
OUT=Path(__file__).resolve().parent
rows=json.loads((ROOT/'docs/evidencias/etapa7/candidates_after_current.json').read_text(encoding='utf8'))

def extract(row):
    cnpj=row['cnpj']
    pdf=ROOT/f'docs/evidencias/etapa5/historical/annual_{cnpj}_202512.pdf'
    if cnpj=='02351144000118':pdf=ROOT/'docs/evidencias/etapa7/research/tegma_annual_2025.pdf'
    sources=[s for f in row.get('source_research',[]) for s in f.get('supporting_sources',[]) if s.get('kind')=='annual_capital_note']
    pages=sorted({p for s in sources for p in s.get('pages',[])})
    if cnpj=='02351144000118':pages=[64,65]
    if not pdf.exists():return {'cnpj':cnpj,'status':'missing_pdf','file':str(pdf)}
    sha=hashlib.sha256(pdf.read_bytes()).hexdigest()
    if sources:assert any(s['sha256']==sha for s in sources)
    excerpts=[]
    try:
        with pdfplumber.open(pdf) as doc:
            selected=sorted({q for p in pages for q in range(max(1,p-1),min(len(doc.pages),p+2)+1)})
            for p in selected:excerpts.append({'page':p,'text':doc.pages[p-1].extract_text() or ''})
    except Exception as exc:
        try:
            excerpts=[]
            with pdfium.PdfDocument(pdf) as native:
                selected=sorted({q for p in pages for q in range(max(1,p-1),min(len(native),p+2)+1)})
                for p in selected:excerpts.append({'page':p,'text':native[p-1].get_textpage().get_text_range()})
            fallback_error=str(exc)
        except Exception as fallback:
            return {'cnpj':cnpj,'name':row['name'],'status':'parser_failure','error':str(exc),'fallback_error':str(fallback),
                    'source_file':pdf.relative_to(ROOT).as_posix(),'sha256':sha,'sources':sources}
    else:fallback_error=None
    path=OUT/f'{cnpj}_annual_excerpt.txt'
    path.write_text('\n\n'.join(f'PHYSICAL PAGE {x["page"]}\n{x["text"]}' for x in excerpts),encoding='utf8')
    return {'cnpj':cnpj,'name':row['name'],'annual_document':row['document'],'source_file':pdf.relative_to(ROOT).as_posix(),
            'sha256':sha,'pages':selected,'excerpt':path.name,'status':'extracted','sources':sources,
            'parser_fallback':'pdfium' if fallback_error else None,'original_parser_error':fallback_error,
            'empty_text_pages':[e['page'] for e in excerpts if not e['text'].strip()]}

with ThreadPoolExecutor(max_workers=1) as pool:result=list(pool.map(extract,rows))
(OUT/'source_excerpt_manifest.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'companies':len(result),'extracted':sum(r['status']=='extracted' for r in result)}))

