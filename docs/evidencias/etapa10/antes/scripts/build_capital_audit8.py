"""Matriz consultável da aquisição, dos pontos documentais e dos impedimentos."""
from pathlib import Path
from datetime import datetime,timezone
import csv,io,json,zipfile,xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidencias/etapa8/capital'
def read(path,default=None):
    return json.loads(path.read_text(encoding='utf8')) if path.exists() else default
queues=read(OUT/'quantity_queue_current.json',[])+read(OUT/'quantity_queue_new_fcf.json',[])
by={r['cnpj']:r for r in queues};withdrawn=read(OUT/'proposal_withdrawals_v2.json',{})
notes=[]
for name in ['batch5_annual_notes_proposals.json','batch6_annual_notes_proposals.json']:
    notes.extend(read(OUT/name,[]))
csu=read(OUT/'csu_capital_proposal.json');notes+=([csu] if csu else [])
annual_report=read(OUT/'batch4_final_report.json',{})
results={r['expected']['cnpj']:r for r in annual_report.get('processed',[])+annual_report.get('diagnostics',[])}
latest_reports=[read(OUT/name,{}) for name in ['latest_itr_report.json','latest_itr_retry_report.json','latest_issuer_pdf_final_report.json']]
latest_results={r['expected']['cnpj']:r for report in latest_reports for r in report.get('processed',[])+report.get('diagnostics',[])}
latest_sources={r['cnpj']:r for r in read(OUT/'latest_itr_collection.json',[])}
latest_baseline={r['cnpj']:r for r in read(ROOT/'docs/evidencias/etapa7/candidates_after_latest.json',[])}
for r in read(OUT/'latest_itr_retry_collection.json',[]):
    if r['status']=='package_obtained':latest_sources[r['cnpj']]=r
issuer_pdfs={r['cnpj']:r for r in read(OUT/'latest_issuer_pdf_collection.json',[])}
audit=[];manifest=[]
for c,row in sorted(by.items()):
    d=row['document'];meta=read(OUT/'annual'/f'meta_{c}_{d["ID_DOC"]}.json',{})
    result=results.get(c,{});point=next((p for p in notes if p['cnpj']==c),None)
    item={'cnpj':c,'name':row['name'],'annual_document':d,'fcf_at_queue':row.get('fcf'),
          'annual_acquisition_status':meta.get('status','not_collected'),'annual_validation':result,
          'native_raw_quantities':None,'exact_annual_note':point,
          'withdrawals':[w for w in withdrawn.get('withdrawn',[]) if w['cnpj']==c],
          'latest_acquisition':latest_sources.get(c),'latest_validation':latest_results.get(c),
          'temporal_transport_proven':False,'numerator_changed':False}
    if meta.get('status')=='package_obtained':
        path=ROOT/meta['path']
        with zipfile.ZipFile(path) as z:
            member=next(n for n in z.namelist() if n.endswith('.xml') and n[:1].isdigit() and 'DFP' in n)
            xml=ET.fromstring(z.read(member));capital=xml.find('.//ComposicaoCapital')
            item['native_raw_quantities']={'scale_code':xml.findtext('.//EscalaQtdAcoes'),
                'position_reference':xml.findtext('.//DataReferencia'),
                'issued':{n:capital.findtext('CaptalIntegralizado/'+n) for n in ['Ordinarias','Preferenciais','QtdeTotalAcoes']},
                'treasury':{n:capital.findtext('Tesouraria/'+n) for n in ['Ordinarias','Preferenciais','QtdeTotalAcoes']}}
        manifest.append({k:meta.get(k) for k in ['cnpj','source','path','sha256','collected_at','expected']})
    audit.append(item)
# A fila latest contém outras companhias cujos pontos anuais já existiam.
for c,source in sorted(latest_sources.items()):
    if c not in by:audit.append({'cnpj':c,'name':source.get('name'),'annual_document':source.get('annual_document'),
        'annual_acquisition_status':'outside_missing_quantity_queue','latest_acquisition':source,
        'latest_validation':latest_results.get(c),'withdrawals':[],
        'temporal_transport_proven':False,'numerator_changed':False})
    if source.get('status')=='package_obtained':manifest.append({k:source.get(k) for k in ['cnpj','source','path','sha256','collected_at','expected']})
annual_positions=read(OUT/'batch4_final_proposals.json',{}).get('all_extracted',[])
latest_positions=[]
for name in ['latest_itr_proposals.json','latest_itr_retry_proposals.json','latest_issuer_pdf_final_proposals.json']:
    latest_positions.extend(read(OUT/name,{}).get('all_extracted',[]))
def unique_facts(positions):
    found={}
    for p in positions:
        key=(p['cnpj'],p['document_id'],p['class_id'],p.get('position_date'),str(p.get('issued')),str(p.get('treasury')),str(p.get('scale')))
        found.setdefault(key,p)
    return list(found.values())
annual_positions=unique_facts(annual_positions);latest_positions=unique_facts(latest_positions)
for row in audit:
    c=row['cnpj'];row['annual_class_positions']=[p for p in annual_positions if p['cnpj']==c]
    row['latest_class_positions']=[p for p in latest_positions if p['cnpj']==c]
    baseline=latest_baseline.get(c,{})
    row['latest_baseline_components']={k:baseline.get(k) for k in ['fcf','fco','capex','classes','quote_dates','quote_date_audit','missing_evidence']}
    row['latest_alternative_official_pdf']=issuer_pdfs.get(c)
    source=row.get('latest_acquisition')or{}
    if source.get('status')=='package_obtained':
        with zipfile.ZipFile(ROOT/source['path'])as z:
            member=next(n for n in z.namelist() if n.endswith('.xml') and n[:1].isdigit() and 'ITR' in n)
            xml=ET.fromstring(z.read(member));capital=xml.find('.//ComposicaoCapital')
            row['latest_native_raw_quantities']={'scale_code':xml.findtext('.//EscalaQtdAcoes'),
                'position_reference':xml.findtext('.//DataReferencia'),
                'issued':{n:capital.findtext('CaptalIntegralizado/'+n) for n in ['Ordinarias','Preferenciais','QtdeTotalAcoes']},
                'treasury':{n:capital.findtext('Tesouraria/'+n) for n in ['Ordinarias','Preferenciais','QtdeTotalAcoes']}}
for point in notes:manifest.append(point['source_manifest'])
manifest.extend(issuer_pdfs.values())
(OUT/'capital_coverage_audit.json').write_text(json.dumps({'generated_at':datetime.now(timezone.utc).isoformat(),
    'annual_queue_companies':len(by),'latest_candidate_companies':len(latest_sources),'companies':audit},ensure_ascii=False,indent=2),encoding='utf8')
(OUT/'capital_sources_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8')
fields=['cnpj','name','annual_document_id','annual_reference','annual_acquisition','annual_validation','exact_note',
        'withdrawals','latest_document_id','latest_position_date','latest_acquisition','latest_validation','missing_temporal_evidence']
with (OUT/'capital_coverage_audit.csv').open('w',encoding='utf-8-sig',newline='') as stream:
    writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader()
    for r in audit:
        annual=r.get('annual_document') or {};latest=r.get('latest_acquisition')or{};expected=latest.get('expected')or{}
        writer.writerow({'cnpj':r['cnpj'],'name':r.get('name'),'annual_document_id':annual.get('ID_DOC'),
            'annual_reference':annual.get('DT_REFER'),'annual_acquisition':r['annual_acquisition_status'],
            'annual_validation':(r.get('annual_validation')or{}).get('issue')or(r.get('annual_validation')or{}).get('status'),
            'exact_note':bool(r.get('exact_annual_note')),'withdrawals':' | '.join(w['reason']for w in r.get('withdrawals',[])),
            'latest_document_id':expected.get('document_id'),'latest_position_date':expected.get('reference'),
            'latest_acquisition':latest.get('status'),'latest_validation':(r.get('latest_validation')or{}).get('issue')or(r.get('latest_validation')or{}).get('status'),
            'missing_temporal_evidence':'Ponto documental não prova ausência de alterações entre posição e pregão; ver matriz do cenário.'})
print(json.dumps({'annual_queue':len(by),'latest_candidates':len(latest_sources),'audited_companies':len(audit),'source_records':len(manifest)}))
