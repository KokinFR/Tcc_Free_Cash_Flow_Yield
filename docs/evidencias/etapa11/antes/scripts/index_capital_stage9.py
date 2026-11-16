"""Indexa os documentos específicos que podem fechar as lacunas da etapa9."""
from pathlib import Path
import csv,io,json,re,zipfile,hashlib
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidencias/etapa9/capital';OUT.mkdir(parents=True,exist_ok=True)
targets=['00864214000106','03220438000173','03342704000130','09295063000197','33611500000119','52017473000103','61351532000168','61584140000149','89463822000112','92665611000177']
targets+=['00242184000104','04821041000108','06626253000151','08467115000100','09042817000105','11992680000193','10760260000119','33113309000147','61856571000117']
records=[];sources=[]
for rel in ['docs/evidencias/etapa8/accounting/extra_events/ipe_cia_aberta_2025.zip','docs/evidencias/etapa7/research/ipe_2026_recheck.zip']:
 p=ROOT/rel;sources.append({'file':rel,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
 with zipfile.ZipFile(p) as z:
  n=next(n for n in z.namelist() if n.endswith('.csv'))
  for r in csv.DictReader(io.TextIOWrapper(z.open(n),encoding='latin-1'),delimiter=';'):
   cid=re.sub(r'\D','',r['CNPJ_Companhia'])
   if cid in targets:records.append({'cnpj':cid,'index_archive':rel,**r})
(OUT/'ipe_targets_index.json').write_text(json.dumps({'sources':sources,'rows':records},ensure_ascii=False,indent=2),encoding='utf-8')
chosen=[]
for r in records:
 t=' '.join(r.get(k,'') for k in ['Categoria','Tipo','Especie','Assunto']).lower()
 if ((r['cnpj'] in ['52017473000103','89463822000112'] and any(k in t for k in ['capital','bônus','subscri','compra','proposta']))
     or ('mobili' in t and ('2025-12'<=r['Data_Referencia']<='2026-01-31'))):chosen.append(r)
(OUT/'ipe_candidates.json').write_text(json.dumps(chosen,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'companies':len(targets),'index_rows':len(records),'candidate_rows':len(chosen),'new_own_monthlies':[
 {'cnpj':r['cnpj'],'date':r['Data_Referencia'],'type':r['Tipo'],'seq':re.search(r'numSequencia=(\d+)',r['Link_Download']).group(1),'version':r['Versao']}
 for r in chosen if r['cnpj'] in targets[10:] and 'Individual' in r['Tipo'] and r['Data_Referencia'][:7]=='2025-12']},ensure_ascii=True,indent=2))
