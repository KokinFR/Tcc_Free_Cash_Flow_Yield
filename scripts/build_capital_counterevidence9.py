"""Contraprovas simultâneas; não seleciona nem substitui uma fonte conflitante."""
from pathlib import Path
import json,hashlib,re,copy
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidencias/etapa9/capital';OUT.mkdir(parents=True,exist_ok=True)
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
index=load(OUT/'ipe_targets_index.json')['rows'];run=load(ROOT/'data/runs/20261115T012614_c081c348/results.json')
annual={r['cnpj']:r for r in load(OUT/'annual_manifest.json')}
companies={r['cnpj']:r for r in run['companies']}
def primary(path,url,pages):
 p=ROOT/path
 return {'file':path,'sha256':digest(p),'url':url,'pages':pages}
def monthly(cid,seq,path,pages):
 row=next(r for r in index if r['cnpj']==cid and 'numSequencia='+seq+'&' in r['Link_Download'])
 return row,primary(path,row['Link_Download'],pages)
specs=[
 ('09295063000197','ON','3628',None,None,[53],18588,'A nota anual15.2 declara3.628ON em31/12; o quadroDFP e o livro próprio declaram18.588. Diferença14.960 corresponde ao matching descrito, mas não há prova suficiente para equiparar a eficácia do registro08/01 ao corte31/12. Ponto simultâneo, não resolução.'),
 ('92665611000177','ON','3214734','999462','docs/evidencias/etapa8/final_review/remaining_ledgers/92665611000177_999462_v2.pdf',[1],1692866,'O próprio retificado999462v2 declara fechamento3.214.734ON em dezembro; a anual/DFP declara1.692.866. Diferença1.521.868 permanece sem reconciliação de escopo/competência/entregas; não escolher por ordem ou data de publicação.'),
 ('03220438000173','ON','779023','990455','docs/evidencias/etapa8/accounting/extra_events/03220438000173_monthly_990455_v1.pdf',[1],895716,'O próprio990455declara779.023ON, sem operações em dezembro; a DFP declara895.716. A retificação do aviso JCP confirma alteração de base, sem os dias de aquisição necessários. Diferença116.693 preservada, sem inferir vigência de aprovação/publicação.'),
 ('33611500000119','PN','25317259','990524','docs/evidencias/etapa8/accounting/extra_events/semantic2/33611500000119_monthly_990524_v1.pdf',[1],25317258,'O próprio990524 reconcilia23.800.561+1.558.643−41.945=25.317.259PN no fechamento31/12, contra25.317.258PN anual. A entrega41.945em31/12 é evento real no intervalo; esta contraprova não transporta saldo31 ao pregão30 nem tolera uma ação.'),
]
capital=[];findings=[]
for cid,cls,treasury,seq,file,pages,prior,reason in specs:
 c=companies[cid];d=c['document'];a=annual[cid];s=next(s for s in c['market']['classes'] if s['class_id']==cls)
 annual_pages=[3] if cid=='03220438000173' else [53] if cid=='09295063000197' else [2]
 issued_source=primary(a['file'],a['url'],annual_pages)
 if seq:
  row,source=monthly(cid,seq,file,pages);ctype='IPE';cref=row['Data_Referencia'];cv=row['Versao'];document=seq
 else:
  source=primary(a['file'],a['url'],pages)
  sd=a.get('source_document') or d
  ctype='IPE' if a.get('source_type')=='preserved_complementary_primary_annual_IPE' else 'DFP'
  cref=sd.get('Data_Referencia',d['DT_REFER']);cv=sd.get('Versao',d['VERSAO'])
  document=re.search(r'numSequencia=(\d+)',a['url'],re.I).group(1) if ctype=='IPE' else d['ID_DOC']
 p={'cnpj':cid,'cvm':d['CD_CVM'],'document_id':d['ID_DOC'],'reference':d['DT_REFER'],'version':d['VERSAO'],
    'position_date':'2025-12-31','valid_from':'2025-12-31','valid_to':'2025-12-31','class_id':cls,'kind':cls,
    'issued':str(s['issued']),'treasury':treasury,'scale':'1','precision':'exact',
    'source':source['url'],'location':f'PDF físico {source["file"]}; páginas {pages}; posição de fechamento31/12/2025 por classe {cls}, quantidade em unidades.',
    'unit_evidence':{'method':'field_bound_primary_sources_conflict_preserved','issued_source':issued_source,
                     'treasury_source':source,'automatic_conflict_resolution':False},
    'ingestion_mode':'documented_conflicting_primary_position','position_basis':'period_end',
    'capital_document_id':document,'capital_document_type':ctype,'capital_document_version':cv,'source_reference':cref,
    'reconciliation_reason':reason}
 capital.append(p);findings.append({'cnpj':cid,'class_id':cls,'position_date':'2025-12-31','annual_document':d,
    'baseline_treasury':str(prior),'counter_treasury':treasury,'absolute_difference':str(abs(int(prior)-int(treasury))),
    'status':'conflict_same_class_same_date','needed':reason,'source':source,'issued_source':issued_source,
    'event_interval':{'from_date':'2025-12-30','to_date':'2025-12-31'},'arbitrary_selection':False})
result={'capital':capital,'findings':findings,'purpose':'Expose known documentary contradictions as simultaneous exact positions. No positive bridge is inferred.','baseline_run':run['id']}
(OUT/'quantity_counterevidence.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps([{'cnpj':r['cnpj'],'class_id':r['class_id'],'before':r['baseline_treasury'],'counter':r['counter_treasury']} for r in findings]))
