"""Extrai fatos físicos CVM sem inferir ticker ou seu período de identidade."""
from pathlib import Path
import argparse,hashlib,json,sys,re,zipfile,io
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.capital import _native_pdf_composition_text
from fcf.cvm_capital import parse_native_capital
from fcf.normalization import text as normalized_text
OUT=ROOT/'docs/evidencias/etapa8/capital'
parser=argparse.ArgumentParser();parser.add_argument('--inputs',required=True);parser.add_argument('--label',required=True)
parser.add_argument('--engine',choices=['default','pdfium'],default='default');args=parser.parse_args()
def extract(raw):
    if args.engine=='default':return _native_pdf_composition_text(raw)
    import pypdfium2 as pdfium
    with zipfile.ZipFile(io.BytesIO(raw))as z:pdf_raw=z.read(next(n for n in z.namelist()if n.lower().endswith('.pdf')))
    pdf=pdfium.PdfDocument(pdf_raw);found=[]
    try:
        for i in range(min(16,len(pdf))):
            page=pdf[i];tp=page.get_textpage()
            try:value=tp.get_text_range()
            finally:tp.close();page.close()
            normalized=normalized_text(value)
            if 'NUMERO DE ACOES'in normalized and re.search(r'\(UNIDADES?\)',normalized):found.append((value,i+1))
    finally:pdf.close()
    if len(found)!=1:raise ValueError('pagina_capital_ausente_ou_nao_univoca')
    return found[0]
records=[]
for source in json.loads((OUT/args.inputs).read_text(encoding='utf8')):
    path=Path(source['path']);path=path if path.is_absolute()else ROOT/path
    raw=path.read_bytes();assert hashlib.sha256(raw).hexdigest()==source['sha256']
    record={'source_manifest':source,'identity_period_inferred':False,'temporal_transport_proven':False,'numerator_changed':False}
    try:
        text,page=extract(raw);parsed=parse_native_capital(raw,source['expected'],text)
        record.update(status='native_fields_parsed',parsed=parsed,physical_page=page,composition_text=text)
    except(ValueError,RuntimeError)as exc:record.update(status='requires_documentary_review',issue=str(exc))
    records.append(record)
(OUT/f'{args.label}_native_fields.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'sources':len(records),'parsed':sum(r['status']=='native_fields_parsed'for r in records),'review':sum(r['status']!='native_fields_parsed'for r in records)}))
