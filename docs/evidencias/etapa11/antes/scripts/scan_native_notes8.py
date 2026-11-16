"""Indexa notas do PDF do próprio pacote nativo, preservando páginas e hashes."""
from pathlib import Path
import argparse,hashlib,io,json,zipfile
import pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidencias/etapa8/capital'
parser=argparse.ArgumentParser();parser.add_argument('--inputs',required=True);parser.add_argument('--label',required=True);args=parser.parse_args()
result=[];directory=OUT/'new_identity_notes';directory.mkdir(exist_ok=True)
for source in json.loads((OUT/args.inputs).read_text(encoding='utf8')):
    path=Path(source['path']);path=path if path.is_absolute()else ROOT/path
    data=path.read_bytes();assert hashlib.sha256(data).hexdigest()==source['sha256']
    with zipfile.ZipFile(io.BytesIO(data))as z:
        name=next(n for n in z.namelist()if n.lower().endswith('.pdf'));raw=z.read(name)
    pdf=pdfium.PdfDocument(raw);pages=[]
    try:
        for index in range(len(pdf)):
            page=pdf[index];tp=page.get_textpage()
            try:value=tp.get_text_range()
            finally:tp.close();page.close()
            lower=value.lower()
            if ('tesouraria'in lower and any(w in lower for w in ['quantidade','ordin','preferencia','ações','acoes']))or('capital social'in lower and any(w in lower for w in ['ações','acoes'])):
                pages.append({'physical_page':index+1,'text':value})
    finally:pdf.close()
    expected=source['expected'];target=directory/f'{expected["cnpj"]}_{expected["type"]}_{expected["document_id"]}.json'
    record={'source_manifest':source,'pdf_member':name,'pdf_sha256':hashlib.sha256(raw).hexdigest(),'pages':pages}
    target.write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf8')
    result.append({'cnpj':expected['cnpj'],'document_id':expected['document_id'],'file':target.relative_to(ROOT).as_posix(),'capital_pages':[p['physical_page']for p in pages]})
    print(expected['cnpj'],expected['type'],len(pages),flush=True)
(OUT/f'{args.label}_notes_index.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
