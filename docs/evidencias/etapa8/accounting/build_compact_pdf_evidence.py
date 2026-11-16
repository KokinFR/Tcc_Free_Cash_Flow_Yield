"""Extrai paginas citadas, preserva referencia/hash e verifica pixels renderizados."""
from pathlib import Path
import json,hashlib,argparse
import pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[4];BASE=Path(__file__).resolve().parent;OUT=BASE/'extra_events/compact'
parser=argparse.ArgumentParser();parser.add_argument('--describe',action='store_true');args=parser.parse_args()
reviews=json.loads((BASE/'proposals_extra_events.json').read_text(encoding='utf-8'))
sources={}
for review in reviews:
 for source in review['supporting_sources']:
  path=source.get('pdf_file',source['file'])
  if not path.lower().endswith('.pdf'):continue
  entry=sources.setdefault(path,{'source_file':path,'source_pdf_sha256':source.get('pdf_sha256',source['sha256']),
   'source_package':source['file'] if source.get('pdf_file') else None,'source_package_sha256':source['sha256'] if source.get('pdf_file') else None,
   'url':source['url'],'pages':set(),'reviews':[]})
  entry['pages'].update(source['pages']);entry['reviews'].append({k:review[k] for k in ['cnpj','document_id','version','class_id']})
if args.describe:
 print(json.dumps({'expected_pdf_count':len(sources),'original_pdf_pages_in_clips':sum(len(r['pages']) for r in sources.values())}));raise SystemExit()
OUT.mkdir(exist_ok=True)
records=[]
for index,(name,entry) in enumerate(sources.items(),1):
 source_path=ROOT/name
 assert hashlib.sha256(source_path.read_bytes()).hexdigest()==entry['source_pdf_sha256']
 entry['pages']=sorted(entry['pages']);original=pdfium.PdfDocument(source_path)
 for pg in entry['pages']:assert 1<=pg<=len(original)
 clip=pdfium.PdfDocument.new();clip.import_pages(original,[pg-1 for pg in entry['pages']])
 dest=OUT/f"{index:02d}_{source_path.stem}_recorte.pdf";clip.save(dest);clip.close()
 check=pdfium.PdfDocument(dest);assert len(check)==len(entry['pages'])
 visual=[]
 for number,physical in enumerate(entry['pages']):
  a=original[physical-1];b=check[number]
  left=a.render(scale=0.6).to_pil();right=b.render(scale=0.6).to_pil()
  equal=left.size==right.size and left.tobytes()==right.tobytes();assert equal,(name,physical)
  visual.append({'clip_page':number+1,'source_physical_page':physical,'pixel_equal':equal})
  if index in [1,11] and number==0:right.save(OUT/f'preview_{index:02d}.png')
  a.close();b.close()
 original.close();check.close()
 entry.update(file=dest.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),bytes=dest.stat().st_size,
  page_mapping=visual,visual_verification='Reaberto e renderizado; todos os pixels a43,2dpi iguais ao original da mesma pagina. Sem alteracao do conteudo.')
 records.append(entry)
(OUT/'manifest.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'pdfs':len(records),'pages':sum(len(r['pages']) for r in records),'total_bytes':sum(r['bytes'] for r in records),'all_rendered_pixels_equal':True},ensure_ascii=True))
