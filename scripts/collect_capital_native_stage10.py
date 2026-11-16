"""Collect exact primary native filings for capital research only."""
from pathlib import Path
from datetime import datetime, timezone
import argparse, base64, hashlib, json, zipfile, io, re
import httpx, pymupdf
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/evidencias/etapa10/capital/native';OUT.mkdir(parents=True,exist_ok=True)
ap=argparse.ArgumentParser();ap.add_argument('cnpj');ap.add_argument('cvm');ap.add_argument('year');ap.add_argument('kind');ap.add_argument('--reference');ap.add_argument('--document');args=ap.parse_args()
def now():return datetime.now(timezone.utc).isoformat()
def digest(b):return hashlib.sha256(b).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
payload={'codeCVM':str(int(args.cvm)),'language':'pt-br','status':True,'year':args.year,'typeReport':'3' if args.kind=='itr' else '4'}
url='https://sistemaswebb3-listados.b3.com.br/listedCompaniesProxy/CompanyCall/GetListStructuredReports/'+base64.b64encode(json.dumps(payload,separators=(',',':')).encode()).decode()
idx=OUT/f'index_{args.cnpj}_{args.kind}_{args.year}.json';meta=idx.with_suffix('.meta.json')
if idx.exists():raw=idx.read_bytes();m=json.loads(meta.read_text(encoding='utf-8'))
else:
 r=httpx.get(url,follow_redirects=True,timeout=30);raw=r.content;idx.write_bytes(raw);m={'url':url,'status':r.status_code,'bytes':len(raw),'sha256':digest(raw),'collected_at':now(),'file':idx.relative_to(ROOT).as_posix()};dump(meta,m)
data=json.loads(raw);rows=data.get(args.kind,[])
selected=[r for r in rows if (not args.reference or r.get('dateTimeReference','').startswith(args.reference)) and (not args.document or ('numSequencia='+args.document+'&' in r['urlDownload']))]
records=[]
for row in selected:
 seq=re.search(r'numSequencia=(\d+)',row['urlDownload']).group(1)
 stem=f'{args.cnpj}_{args.kind}_{seq}_v{row["version"]}';mf=OUT/(stem+'.json')
 if mf.exists():records.append(json.loads(mf.read_text(encoding='utf-8')));continue
 record={'cnpj':args.cnpj,'cvm':args.cvm,'filing':row,'index':m,'url':row['urlDownload'],'attempts':[]}
 for u in [row['urlDownload'].replace('/ENET/','/ENETCONSULTA/').replace('Tela=ext','Tela=99'),row['urlDownload']]:
  try:
   res=httpx.get(u,follow_redirects=True,timeout=30);b=res.content;h=digest(b);p=OUT/(stem+'_'+h[:12]+'.bin');p.write_bytes(b);attempt={'url':u,'status':res.status_code,'sha256':h,'bytes':len(b),'file':p.relative_to(ROOT).as_posix(),'collected_at':now()};record['attempts'].append(attempt)
   if res.status_code!=200 or not zipfile.is_zipfile(io.BytesIO(b)):continue
   with zipfile.ZipFile(io.BytesIO(b)) as z:
    names=[n for n in z.namelist() if n.lower().endswith('.pdf')]
    assert len(names)==1,names
    pb=z.read(names[0]);pdf=OUT/(stem+'.pdf');pdf.write_bytes(pb)
    xmls={n:z.read(n).decode('utf-8',errors='replace') for n in z.namelist() if n.lower().endswith('.xml')}
   with pymupdf.open(pdf) as doc:pages=[{'page':i+1,'text':pg.get_text()} for i,pg in enumerate(doc)]
   pf=OUT/(stem+'_pages.json');dump(pf,pages)
   record.update(status='package_obtained',package=attempt,file=pdf.relative_to(ROOT).as_posix(),sha256=digest(pb),bytes=len(pb),pdf_member=names[0],page_count=len(pages),pages_file=pf.relative_to(ROOT).as_posix(),xml_fields=xmls)
   break
  except Exception as e:record['attempts'].append({'url':u,'error':str(e),'at':now()})
 record.setdefault('status','source_unavailable');dump(mf,record);records.append(record)
print(json.dumps([{'cnpj':r['cnpj'],'status':r['status'],'file':r.get('file'),'pages':r.get('page_count')} for r in records]))
