"""Leitura dos PDFs nativos ja obtidos; nenhuma coleta ou alteracao de bundle."""
from pathlib import Path
from datetime import datetime,timezone
import json,zipfile,hashlib,re,unicodedata
import pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent/'capital_notes';OUT.mkdir(exist_ok=True)
baseline=json.loads((ROOT/'docs/evidencias/etapa8/baseline.json').read_text(encoding='utf-8'))
run=json.loads((ROOT/'data/runs'/baseline['runs']['current']/'results.json').read_text(encoding='utf-8'))
companies={c['cnpj']:c for c in run['companies']}
gains={r['cnpj'] for r in json.loads((Path(__file__).resolve().parent/'semantic_fcf_gains.json').read_text(encoding='utf-8'))}
report=json.loads((ROOT/'docs/evidencias/etapa8/capital/batch4_final_report.json').read_text(encoding='utf-8'))
skip={'01545826000107','01896779000138','02149205000169','04149454000180','58430828000160','61065751000180','92749225000163','07047251000170'}
queue=[]
for r in report['diagnostics']:
 c=companies[r['expected']['cnpj']]
 if c['cnpj'] in skip or len(c.get('tickers',[]))!=1 or (c['flow']['fcf'] is None and c['cnpj'] not in gains):continue
 queue.append((r,c))
manifest=[]
for r,c in queue:
 package=Path(r['path']);data=package.read_bytes();assert hashlib.sha256(data).hexdigest()==r['sha256']
 with zipfile.ZipFile(package) as z:
  member=next(n for n in z.namelist() if n.lower().endswith('.pdf'));raw=z.read(member)
 pdf=pdfium.PdfDocument(raw);texts=[];matches=[]
 for index,page in enumerate(pdf):
  tp=page.get_textpage();s=tp.get_text_range();tp.close();page.close();texts.append(s)
  n=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
  if index>10 and (('capital social' in n and any(k in n for k in ['acoes ordinarias','acoes emitidas','acoes em tesouraria','quantidade de acoes'])) or 'quantidade de acoes em tesouraria' in n):
   matches.append({'physical_page':index+1,'text':s})
 pdf.close();stem=f"{c['cnpj']}_{r['expected']['document_id']}_v{r['expected']['version']}"
 textpath=OUT/f'{stem}.txt';textpath.write_text('\n\n'.join(f'PHYSICAL PAGE {i+1}\n{s}' for i,s in enumerate(texts)),encoding='utf-8')
 (OUT/f'{stem}_matches.json').write_text(json.dumps(matches,ensure_ascii=False,indent=2),encoding='utf-8')
 manifest.append({'cnpj':c['cnpj'],'name':c['name'],'tickers':c['tickers'],'expected':r['expected'],'source':r['source'],'package':package.relative_to(ROOT).as_posix(),
 'package_sha256':r['sha256'],'pdf_member':member,'pdf_sha256':hashlib.sha256(raw).hexdigest(),'pages':len(texts),'text_file':textpath.relative_to(ROOT).as_posix(),
 'text_sha256':hashlib.sha256(textpath.read_bytes()).hexdigest(),'matching_pages':[m['physical_page'] for m in matches],'original_parser_issue':r['issue']})
 print(json.dumps({'cnpj':c['cnpj'],'name':c['name'],'note_pages':[m['physical_page'] for m in matches]},ensure_ascii=True),flush=True)
(OUT/'manifest.json').write_text(json.dumps({'reviewed_at':datetime.now(timezone.utc).isoformat(),'companies':manifest},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'companies':len(manifest),'pages':sum(r['pages'] for r in manifest)},ensure_ascii=True))
