"""Extrai notas de PDFs primários de coleções documentais já preservadas."""
from pathlib import Path
from urllib.parse import urlparse,parse_qs
import argparse,hashlib,json
import pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidencias/etapa8/capital'
parser=argparse.ArgumentParser();parser.add_argument('--collection',action='append',required=True);args=parser.parse_args()
records={}
for name in args.collection:
    for r in json.loads((OUT/name).read_text(encoding='utf8')):
        if r['status']=='primary_pdf_obtained':records[r['cnpj']]=r
directory=OUT/'new_identity_notes';directory.mkdir(exist_ok=True)
for c,source in records.items():
    path=ROOT/source['path'];raw=path.read_bytes();assert hashlib.sha256(raw).hexdigest()==source['sha256']
    pdf=pdfium.PdfDocument(raw);pages=[]
    try:
        for i in range(len(pdf)):
            page=pdf[i];tp=page.get_textpage()
            try:value=tp.get_text_range()
            finally:tp.close();page.close()
            lower=value.lower()
            if('capital social'in lower and ('ações'in lower or'acoes'in lower))or('tesouraria'in lower and any(w in lower for w in ['quantidade','ordin','preferencia','ações','acoes'])):
                pages.append({'physical_page':i+1,'text':value})
    finally:pdf.close()
    sequence=parse_qs(urlparse(source['source']).query).get('numSequencia',['unknown'])[0]
    target=directory/f'{c}_IPE_{sequence}.json';target.write_text(json.dumps({'source_manifest':source,'pages':pages},ensure_ascii=False,indent=2),encoding='utf8')
    print(c,sequence,len(pages),flush=True)
