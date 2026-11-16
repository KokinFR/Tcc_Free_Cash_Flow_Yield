"""Renderiza páginas primárias para inspeção, sem editar os PDFs."""
from pathlib import Path
import json,hashlib,pypdfium2 as pdf
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidencias/etapa9/capital';dest=OUT/'pages';dest.mkdir(exist_ok=True)
annual={r['cnpj']:r for r in json.loads((OUT/'annual_manifest.json').read_text(encoding='utf-8'))}
specs=[(annual[c]['file'],p) for c,ps in {'52017473000103':[2,7,8,19,20,61,62],'89463822000112':[2,11,12,25,26,75,76,81],'09295063000197':[53],'03220438000173':[3],'33611500000119':[2]}.items() for p in ps]
coverage={r['cnpj']:r for r in json.loads((ROOT/'docs/evidencias/etapa9/coverage/source_manifest.json').read_text(encoding='utf-8'))}
specs.extend((coverage[c]['file'],p) for c,ps in {'11992680000193':[12,95,96],'33113309000147':[12,26,145,146],
 '61856571000117':[8,9,58],'06626253000151':[81,82],'00242184000104':[87],'09042817000105':[90],'10760260000119':[77]}.items() for p in ps)
curated={'933633':[1,2],'951713':[1],'951709':[1,2,3],'989504':[1],'990578':[1],'990146':[1,2],
 '985843':[1,2],'985813':[7],'1005931':[1,2],'1093381':[1],'988690':[1],'989969':[1]}
for meta in (OUT/'sources').glob('*.json'):
 if meta.name.endswith('_pages.json'):continue
 r=json.loads(meta.read_text(encoding='utf-8'))
 if r.get('status')=='retrieved':
  for s,pgs in curated.items():
   if f'_{s}_' in meta.name:specs.extend((r['file'],i) for i in pgs)
manifest=[]
for name,page in specs:
 file=ROOT/name;image=dest/(file.stem+f'_p{page}.png')
 with pdf.PdfDocument(file) as document:document[page-1].render(scale=1.3).to_pil().save(image)
 manifest.append({'file':image.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(image.read_bytes()).hexdigest(),
  'source_file':name,'source_sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'physical_page':page,'render_scale':1.3,'source_pdf_unchanged':True})
(dest/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'pages_rendered':len(manifest)}))
