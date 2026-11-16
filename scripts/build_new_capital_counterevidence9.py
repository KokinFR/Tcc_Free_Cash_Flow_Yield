"""Registra propostas de novas contraprovas, sem resolver a divergência por maioria."""
from pathlib import Path
import json,hashlib,sys
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidencias/etapa9/capital';sys.path[:0]=[str(ROOT/'src')]
from fcf.capital import merge_capital_positions,select_capital_positions
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
run=load(ROOT/'data/runs/20261115T012614_c081c348/results.json');companies={c['cnpj']:c for c in run['companies']}
source={r['cnpj']:r for r in load(ROOT/'docs/evidencias/etapa9/coverage/source_manifest.json')}
specs=[('00242184000104','1093381','7516188',93898,[2,87]),('09042817000105','988690','1224442',0,[3,90]),('10760260000119','989969','4801226',4792509,[2,77])]
capital=[];findings=[]
for cid,seq,value,prior,pages in specs:
 c=companies[cid];d=c['document'];s=c['market']['classes'][0];a=source[cid]
 mf=next(p for p in (OUT/'sources').glob(f'{cid}_{seq}_v*.json') if not p.name.endswith('_pages.json'));m=load(mf)
 issued={'file':a['file'],'sha256':a['sha256'],'url':a['url'],'pages':pages}
 own={'file':m['file'],'sha256':m['sha256'],'url':m['url'],'pages':list(range(1,m['pages']+1))}
 reason=f'Contraprova do próprio da emissora em dezembro: fechamento{value}ON versus{prior}na posiçãoCVM/FRE usada. Datas declaradas referem31/12/2025. Não há retificação ou conciliação suficiente de titularidade/escopo/vigência; ambos são preservados e não se escolhe a fonte pela ordem.'
 row={'cnpj':cid,'cvm':d['CD_CVM'],'document_id':d['ID_DOC'],'reference':d['DT_REFER'],'version':d['VERSAO'],
  'class_id':'ON','kind':'ON','position_date':'2025-12-31','valid_from':'2025-12-31','valid_to':'2025-12-31',
  'issued':str(s['issued']),'treasury':value,'scale':'1','precision':'exact','source':m['url'],
  'location':f'Informe próprio CVM{seq}v{m["ipe"]["Versao"]}, todas as páginas; CNPJ e saldo final de açõesON.',
  'unit_evidence':{'method':'field_bound_primary_sources_conflict_preserved','issued_source':issued,'treasury_source':own,'automatic_conflict_resolution':False},
  'ingestion_mode':'documented_conflicting_primary_position','position_basis':'period_end',
  'capital_document_id':seq,'capital_document_type':'IPE','capital_document_version':m['ipe']['Versao'],'source_reference':m['ipe']['Data_Referencia'],
  'reconciliation_reason':reason}
 capital.append(row)
 if cid=='09042817000105':
  # A nota auditada identifica a mesma posição do próprio; o quadro zero continua arquivado/ativo.
  ar=dict(row);ar['source']=a['url'];ar['location']='Nota21.1, página física90: próprias1.224.442ON e emitidas85.608.392, em unidades.'
  ar['unit_evidence']={'method':'explicit_annual_note_counterproof','source':issued,'automatic_conflict_resolution':False}
  ar.update(capital_document_id=d['ID_DOC'],capital_document_type='DFP',capital_document_version=d['VERSAO'],source_reference=d['DT_REFER'])
  capital.append(ar)
 findings.append({'cnpj':cid,'status':'conflict','baseline_treasury':str(prior),'own_treasury':value,'difference':str(abs(int(value)-prior)),'annual_source':issued,'own_source':own,
   'needed':'Retificação ou conciliação específica de escopo/titularidade/competência; não transporte da posição anual apesar da contraprova.','interval':['2025-12-30','2025-12-31']})
bundle=load(ROOT/'data/market/bundle.json');merged=merge_capital_positions(bundle['capital'],capital)
sim=[]
for cid,_,_,_,_ in specs:
 _,_,conflicts=select_capital_positions(merged,companies[cid]['document'],'2025-12-31')
 sim.append({'cnpj':cid,'same_date_conflict':bool(conflicts)})
 assert conflicts,cid
(OUT/'new_quantity_counterevidence.json').write_text(json.dumps({'capital':capital,'findings':findings,'simulation':sim,'active_files_modified':False},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(sim))
