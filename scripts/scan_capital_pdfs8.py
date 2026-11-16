"""Localiza notas de capital em PDFs primários preservados, sem inferir quantidades."""
from pathlib import Path
import json,re
import pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidencias/etapa8/capital';TEXT=OUT/'text';TEXT.mkdir(exist_ok=True)
records=[]
for meta in sorted((OUT/'annual_pdf').glob('meta*.json')):
    item=json.loads(meta.read_text(encoding='utf8'));c=item['cnpj']
    if item['status']!='primary_pdf_obtained':records.append({'cnpj':c,'status':item['status']});continue
    try:
        pdf=pdfium.PdfDocument(ROOT/item['path']);pages=[]
        for i in range(len(pdf)):
            page=pdf[i];tp=page.get_textpage();t=tp.get_text_range();tp.close();page.close()
            if ('tesouraria' in t.lower() and any(w in t.lower() for w in ['quantidade','ordin','preferencia','acoes','ações'])) or ('capital social' in t.lower() and ('ações' in t.lower() or 'acoes' in t.lower())):
                pages.append({'page':i+1,'text':t})
        total=len(pdf);pdf.close();path=TEXT/f'capital_pages_{c}.json';path.write_text(json.dumps(pages,ensure_ascii=False,indent=2),encoding='utf8')
        records.append({'cnpj':c,'name':item['name'],'status':'extracted','total_pages':total,'pages':[p['page'] for p in pages],'file':path.relative_to(ROOT).as_posix()})
    except Exception as exc:records.append({'cnpj':c,'status':'parser_failure','issue':str(exc)})
(OUT/'capital_page_index.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'source_pdfs':len(records),'extracted':sum(r['status']=='extracted' for r in records)},ensure_ascii=True))
