"""Fila pesquisada e fontes preservadas; não infere ausência de eventos."""
from pathlib import Path
import json,csv,re,hashlib
ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent
load=lambda p:json.loads((ROOT/p).read_text(encoding='utf8'))
baseline=load('docs/evidencias/etapa7/candidates_after_current.json')
excerpts={r['cnpj']:r for r in load('docs/evidencias/etapa8/events/source_excerpt_manifest.json')}
monthly=load('docs/evidencias/etapa8/events/old20_monthly_index.json')
fre={r['cnpj']:r for r in load('docs/evidencias/etapa8/events/fre/manifest.json')}
findings=[]
for r in baseline:
    c=r['cnpj'];old=r.get('source_research',[])
    ipe=[i for i in monthly if re.sub(r'\D','',i['CNPJ_Companhia'])==c]
    individual=[i for i in ipe if 'Individual' in i['Tipo']]
    status='conflict_unresolved' if any(s.get('status')=='conflict' for s in old) else 'specific_documentary_gap'
    if c in {'02351144000118','16590234000176','62984091000102','56992423000190','60476884000187','90441460000148'}:status='additional_complete_annual_scope_review'
    reasons=[m for s in old for m in s.get('missing_information',[])]
    classes=[{k:v for k,v in x.items() if k in {'class_id','kind','ticker','issued','issued_exact','treasury','treasury_exact',
        'outstanding','outstanding_exact','position_date','position_valid_to','precision','quantity_source','quantity_location','price','price_date','currency','price_source','price_provider','adjusted','adjustment_basis','quote_collected_at','quote_requested_date'}} for x in r['classes']]
    item={'cnpj':c,'cvm':r['cvm'],'company':r['name'],'scenario':'current','baseline_run_id':'20261114T013733_4f361a0d',
        'annual_document':r['document'],'fco':r['fco'],'capex':r['capex'],'fcf':r['fcf'],'classes':classes,
        'requested_date':r['valuation_date'],'quote_dates':r['quote_dates'],'capital_position_date':r['capital_position_date'],
        'required_interval':r['events']['required_interval'],'status':status,'specific_missing_information':reasons,
        'source_research_preserved':old,'annual_excerpt_review':excerpts.get(c),'monthly_2026_rechecked_index':ipe,
        'individual_document_indexed':bool(individual),'absence_of_own_document_is_not_invariance':not bool(individual),
        'source_scope_rule':'Informe de administrador/controlada não substitui posição própria; ano nominal FRE não prova data da posição; aprovação não prova eficácia.'}
    if c in fre:item['additional_fre_native']=fre[c]
    if c=='02351144000118':item['additional_scope_proposal']='docs/evidencias/etapa8/events/tegma_scope_review_proposal.json'
    if c=='16590234000176':item['additional_scope_proposal']='docs/evidencias/etapa8/events/azzas_scope_review_proposal.json'
    if c in {'62984091000102','56992423000190','60476884000187','90441460000148'}:item['additional_scope_proposal']='docs/evidencias/etapa8/events/proposals_old_zero_scope.json'
    item['snapshot_scope']='Pendência original da execução preservada; decisões posteriores de aceitação/rejeição pertencem ao registro do orquestrador e às matrizes reprocessadas.'
    findings.append(item)
(OUT/'findings_current20.json').write_text(json.dumps(findings,ensure_ascii=False,indent=2),encoding='utf8')
with (OUT/'findings_current20.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=['cnpj','cvm','company','document_id','version','reference','fcf_brl','classes',
        'position_date','quote_dates','interval','research_status','specific_missing','own_monthly_indexed','annual_evidence_file','annual_sha256'])
    writer.writeheader()
    for x in findings:
        s=x.get('annual_excerpt_review') or {}
        writer.writerow({'cnpj':x['cnpj'],'cvm':x['cvm'],'company':x['company'],'document_id':x['annual_document']['ID_DOC'],
            'version':x['annual_document']['VERSAO'],'reference':x['annual_document']['DT_REFER'],'fcf_brl':x['fcf'],
            'classes':json.dumps(x['classes'],ensure_ascii=False),'position_date':x['capital_position_date'],
            'quote_dates':'|'.join(x['quote_dates']),'interval':'|'.join(x['required_interval']),'research_status':x['status'],
            'specific_missing':json.dumps(x['specific_missing_information'],ensure_ascii=False),'own_monthly_indexed':x['individual_document_indexed'],
            'annual_evidence_file':s.get('source_file'),'annual_sha256':s.get('sha256')})
print(json.dumps({'companies':len(findings),'annual_excerpts':sum(bool(x.get('annual_excerpt_review')) for x in findings),
    'individual_monthly_indexed':sum(x['individual_document_indexed'] for x in findings),'native_fre_additional':len(fre)}))
