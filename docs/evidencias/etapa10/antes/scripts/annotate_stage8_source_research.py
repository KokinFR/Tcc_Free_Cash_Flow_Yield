"""Atualiza estados de pesquisa pelas provas atuais, guardando o histórico."""
from pathlib import Path
from copy import deepcopy
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import read_json,write_json,latest_run,now,digest
from fcf.pipeline import execution_lock
from fcf.market_selection import compose_evidence
from fcf.market import validate_market
out=ROOT/'docs/evidencias/etapa8/final_review'
legacy=read_json(ROOT/'config/market_evidence.json');legacy=legacy if isinstance(legacy,list) else legacy.get('companies',[])
runs={s:latest_run(s) for s in ['current','latest']};docs={c['cnpj']:c for c in runs['current']['companies']}
with execution_lock():
    path=ROOT/'data/market/bundle.json';bundle=read_json(path);write_json(out/('bundle_before_research_status_update_'+now().replace(':','-')+'.json'),bundle)
    updated=[];resolved=[]
    for old in bundle.get('capital_event_research',[]):
        r=deepcopy(old);c=docs.get(r['cnpj']);scenario=r.get('scenario','current')
        if not c or scenario not in runs:updated.append(r);continue
        matches=[m for m in legacy if m.get('cnpj')==r['cnpj'] and m.get('document_id')==c['document']['ID_DOC']]
        evidence=compose_evidence(bundle,c['document'],c['capital_raw'],matches[0] if len(matches)==1 else None,scenario=='latest',runs[scenario]['as_of'])
        m=validate_market(c['capital_raw'],evidence,c['document'],valuation_date=runs[scenario]['as_of'] if scenario=='latest' else c['document']['DT_REFER'])
        if m['market_cap'] is not None:
            if r.get('status') not in {'sufficient','complete'} or r.get('missing_information'):
                r.update(status='sufficient',missing_information=[],resolved_by_stage='8',resolved_at=now(),
                    resolution_sources=(evidence or {}).get('events_reviews_applicable',[]),
                    resolution_reason='Capitalização reconstruída comprovada pela composição atual de fontes; a pesquisa anterior permanece no histórico.')
                resolved.append({'cnpj':r['cnpj'],'scenario':scenario,'previous_status':old.get('status')})
        else:
            r['missing_information']=[gap for gap in old.get('missing_information',[]) if not m['checks'].get(gap.get('requirement'),False)]
        if r!=old:bundle.setdefault('capital_event_research_history',[]).append({'previous':old,'replacement':r,'at':now(),'reason':'Estado de pesquisa atualizado sem alterar quantidades, preços ou regras.'})
        updated.append(r)
    def finding(company,status,classification,needed,sources):
        c=docs[company];d=c['document']
        for source in sources:assert digest(ROOT/source['file'])==source['sha256']
        return {'cnpj':company,'name':c['name'],'scenario':'current','document_id':d['ID_DOC'],'reference':d['DT_REFER'],'version':d['VERSAO'],
            'status':status,'classification':classification,'missing_information':needed,'supporting_sources':sources,
            'reviewed_at':now(),'stage':'8','financial_values_changed_by_annotation':False}
    def add_finding(row):
        keys=['cnpj','scenario','document_id','reference','version','stage','classification']
        for old in list(updated):
            if all(old.get(k)==row.get(k) for k in keys):
                updated.remove(old)
                bundle.setdefault('capital_event_research_history',[]).append({'previous':old,'replacement':row,'at':now(),'reason':'Atualização da mesma investigação, sem duplicar a pendência.'})
        updated.append(row)
    last=read_json(out/'last_ledger_proposals.json');monthly=read_json(out/'remaining_ledgers/manifest.json')
    g=last['capital'][0];annual=g['unit_evidence']['issued_source'];own=g['unit_evidence']['treasury_source']
    annual_url=next(p['source'] for p in bundle['capital'] if p.get('cnpj')==g['cnpj'] and p.get('unit_evidence',{}).get('pdf_sha256')==annual['pdf_sha256'])
    add_finding(finding('01545826000107','conflict','different_exact_treasury_quantities_same_month',
        [{'requirement':'quantities','needed':'Conciliar próprias1.646 na anualIPE1026212v2 com1.642 no próprio990214v1 (diferença4), com retificação e data efetiva; nenhuma fonte escolhida por ordem.'}],
        [{'file':annual['pdf_path'],'sha256':annual['pdf_sha256'],'url':annual_url,'pages':[77]},own]))
    def local_source(name,manifest):
        p=ROOT/'docs/evidencias/etapa8/events/legacy_final'/name
        metadata=read_json(p.parent/manifest,{})
        records=metadata if isinstance(metadata,list) else [metadata]
        meta=next(r for r in records if Path(r.get('file','')).name==name)
        assert meta['sha256']==digest(p)
        source=meta.get('url') or meta.get('source') or meta.get('ipe',{}).get('Link_Download')
        return {'file':p.relative_to(ROOT).as_posix(),'sha256':digest(p),'url':source,'collection_manifest':manifest}
    rede_annual=read_json(ROOT/'docs/evidencias/etapa8/events/legacy_final/61584140000149_annual_pages.json')['source']
    add_finding(finding('61584140000149','conflict','annual_post_issue_quantity_and_subscription_effectiveness_unresolved',
        [{'requirement':'events','needed':'A anual declara2.568.204.239ON integralizadas em31/12; a emissão457.880.865 aprovada19/12 teve preferência22/12–21/01 e o aviso30/01/2026 informa subscrição/integralização no período. Falta quantidade efetivamente emitida e integralizada até o pregão30/12 e eventual base de direitos, não uma data de aprovação como proxy.'}],
        [{'file':rede_annual['source_file'],'sha256':rede_annual['sha256'],'url':rede_annual['sources'][0]['url'],'pages':[84]},
         local_source('61584140000149_ipe_984374_v1.pdf','remaining_notices_manifest.json'),local_source('61584140000149_ipe_996389_v1.pdf','rede_jan_notice_manifest.json')]))
    add_finding(finding('61351532000168','partial','three_share_issuance_effectiveness_requires_reconciliation',
        [{'requirement':'events','needed':'A ata14/11 itemb.2 diz foram emitidas1ON+2PN, mas também serão emitidas e o capital passará ao total da anual. Falta confirmação inequívoca de emissão/crédito dessas3ações antes do pregão30/12 e quadro próprio. Não usar homologação/aprovação como eficácia presumida, nem ignorar1ON/2PN.'}],
        [local_source('61351532000168_ipe_975542_v2.pdf','remaining_notices_manifest.json')]))
    bb=read_json(out/'bb_counterevidence_v2.json')['capital'][0]
    add_finding(finding(bb['cnpj'],'conflict','exact_annual_and_own_monthly_treasury_differ_18_shares',
        [{'requirement':'quantities','needed':'Posição anual22.370.399ON versus próprio990546v1p2 com22.370.417ON iniciais/finais em dezembro: diferença18. Falta conciliação formal de abrangência/vigência ou retificação, sem tolerância ou escolha arbitrária.'}],
        [bb['unit_evidence']['treasury_source']]))
    brap=next(r for r in read_json(ROOT/'docs/evidencias/etapa8/events/multiclass/findings.json') if r['cnpj']=='03847461000192')
    own=brap['primary_own_monthly'];annual=brap['annual_source']
    add_finding(finding(brap['cnpj'],'conflict','positive_own_monthly_treasury_versus_annual_mil_zero',
        [{'requirement':'quantities','needed':'Próprio990867v1 declara1.000ON+18.382PN em dezembro; quadro anualMIL0/0 e tabela de acionistas não resolvem o escopo. Falta retificação/conciliação formal, sem promover zero arredondado.'}],
        [{'file':own['file'],'sha256':own['sha256'],'url':own['url'],'pages':[1]},
         {'file':annual['pdf_file'],'sha256':annual['pdf_sha256'],'url':annual['url'],'pages':brap['annual_pages']}]))
    # As pendências dos dois cenários continuam separadas; uma prova de2025
    # não altera o estado da posição no pregão de novembro2026.
    bundle['capital_event_research']=updated;write_json(path,bundle)
    write_json(out/'research_status_update.json',{'updated_at':now(),'resolved_previous_research':resolved,'new_findings':5,
        'history_entries':len(bundle.get('capital_event_research_history',[])),'quantity_price_or_fcf_changed':False})
print(json.dumps({'resolved_previous_research':len(resolved),'new_findings':5}))
