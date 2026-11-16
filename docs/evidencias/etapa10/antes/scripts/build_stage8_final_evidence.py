"""Materializa as últimas leituras documentais verificadas nesta auditoria."""
from pathlib import Path
from copy import deepcopy
import json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import read_json,write_json,digest,latest_run,now
from fcf.pipeline import execution_lock
OUT=ROOT/'docs/evidencias/etapa8/final_review';OUT.mkdir(exist_ok=True)
run=latest_run('current');companies={c['cnpj']:c for c in run['companies']}
events=[];capital=[]


def annual_event(company,pages,reason,arithmetic):
    c=companies[company];d=c['document'];extract=read_json(ROOT/f'docs/evidencias/etapa8/events/legacy_final/{company}_annual_pages.json')
    source=extract['source'];path=ROOT/source['source_file'];assert digest(path)==source['sha256']
    for share in c['market']['classes']:
        events.append({'cnpj':company,'cvm':c['cvm'],'document_id':d['ID_DOC'],'reference':d['DT_REFER'],'version':d['VERSAO'],
            'class_id':share['class_id'],'ticker':share['ticker'],'from_date':'2025-12-30','to_date':'2025-12-31','status':'verified',
            'evidence_kind':'capital_invariance','quantities':['issued','treasury'],'source':source['sources'][0]['url'],
            'source_sha256':source['sha256'],'location':'PDF físico'+','.join(map(str,pages))+'; DMPL/DFC e notas completas conferidas.',
            'reason':reason,'documentary_judgment':'Suficiência do instrumento anual completo para o intervalo específico. Não é declaração literal de nenhum evento nesses dias nem inferência por API vazia ou simples igualdade de saldos.',
            'expected_position':{'issued':str(share['issued']),'treasury':str(share['treasury']),'position_date':'2025-12-31'},
            'supporting_sources':[{'file':source['source_file'],'sha256':source['sha256'],'url':source['sources'][0]['url'],'pages':pages}],
            'arithmetic':arithmetic,'limitations':'Não estende a vigência para2026. Valores monetários da DMPL não são convertidos em quantidades; a posição exata previamente comprovada permanece a âncora.'})


annual_event('20258278000170',[41,42,71,72,73],
    'A nota20a fixa53.949.006ON subscritas/integralizadas. A DMPL anual completa apresenta somente devolução monetária de capital120.134MIL; a nota20a afirma expressamente que não cancela ações e data o pagamento31/01/2025. Não se usa a aprovação29/10/2024 como vigência presumida. A coluna própria permanece(5.125)MIL em todas as linhas2025. A nota20d identifica liquidação prevista com tesouraria, mas declara metas de vesting não atingidas e reversão integral da provisão, sem entrega; a DMPL registra apenas reversão(1.015) na reserva do plano. A DFC consolidada discrimina todos os financiamentos sem compra/venda/entrega própria e concilia166.408−39.922−8.235−120.134−35.000−3.763=−40.646MIL. O conjunto completo resolve30–31/12 para a posição exata53.949.006/181.400; não se deduz quantidade do valor contábil de tesouraria.',
    {'financing_mil':[166408,-39922,-8235,-120134,-35000,-3763],'financing_total_mil':-40646,'capital_mil':[599823,-120134,479689],'own_book_mil_opening_closing':[-5125,-5125]})
annual_event('14127813000151',[20,22,32,74,75,76,77],
    'A DMPL anual completa separa aumento420.936MIL, reduções134.019MIL sem cancelamento e o único movimento próprio de reembolso1.056MIL. A nota24d informa execução e pagamento do reembolso em15/01/2025, anterior ao intervalo; não se usa aprovação09/12/2024 como eficácia. Notas2.2g/24a comprovam que90.136.090ON foram subscritas e integralizadas na operação homologada emjunho, completando50.855.716+90.136.090=140.991.806. As duas cisões reduzem capital monetário sem cancelar ações. A nota24e afirma que não havia plano vigente em2025 nem outorgas, exercícios ou cancelamentos no período. A DFC consolidada discrimina−134.019−12.304−1.056−527=−147.906MIL, sem movimento próprio residual. O conjunto resolve30–31/12 com191.719ações próprias da posição exata já comprovada. Não usa freefloat, provisões ou dados de fluxo de caixa da investida Turbi como quantidade/fluxo da emissora.',
    {'issued_rollforward':[50855716,90136090,140991806],'financing_mil':[-134019,-12304,-1056,-527],'financing_total_mil':-147906,'own_movement_paid_date':'2025-01-15'})

finding=next(r for r in read_json(ROOT/'docs/evidencias/etapa8/events/multiclass/findings.json') if r['cnpj']=='17161241000115')
c=companies[finding['cnpj']];d=c['document'];s=finding['annual_source'];monthly=finding['primary_own_monthly']
sources=[{'file':s['zip_file'],'sha256':s['zip_sha256'],'url':s['url']},
    {'file':s['pdf_file'],'sha256':s['pdf_sha256'],'url':s['url'],'pages':[9,10,11,51,52]},
    {'file':monthly['file'],'sha256':monthly['sha256'],'url':monthly['url'],'pages':[1]}]
for item in sources:assert digest(ROOT/item['file'])==item['sha256']
for share in c['market']['classes']:
    cls=share['class_id'];issued=finding['issued_exact'][cls]
    record={'cnpj':c['cnpj'],'cvm':c['cvm'],'document_id':d['ID_DOC'],'reference':d['DT_REFER'],'version':d['VERSAO'],
        'class_id':cls,'kind':share['kind'],'issued':issued,'treasury':'0','scale':'1','precision':'exact_override',
        'position_date':'2025-12-31','valid_from':'2025-12-31','valid_to':'2025-12-31','position_basis':'period_end',
        'capital_document_id':d['ID_DOC'],'capital_document_type':'DFP','capital_document_version':d['VERSAO'],'source_reference':d['DT_REFER'],
        'source':s['url'],'location':'Nota18a física51, quantidades em unidades; próprio987733v1 física1.',
        'reconciliation_reason':'A nota18a declara36.724ações,19.997ON+16.727PN, em reais/unidades. O próprio987733 da mesma companhia confirma0ações próprias por classe. Não se convertem os20/17MIL do quadro em quantidades exatas nem null em zero.',
        'ingestion_mode':'documented_primary_annual_note','unit_evidence':{'method':'primary_annual_exact_note_and_own_report','raw_values':{k:v for k,v in c['capital_raw'][0].items() if k.startswith('QT_ACAO_')},'supporting_sources':sources}}
    capital.append(record)
    events.append({'cnpj':c['cnpj'],'cvm':c['cvm'],'document_id':d['ID_DOC'],'reference':d['DT_REFER'],'version':d['VERSAO'],
        'class_id':cls,'ticker':share['ticker'],'from_date':'2025-12-30','to_date':'2025-12-31','status':'verified',
        'evidence_kind':'capital_invariance','quantities':['issued','treasury'],'source':s['url'],'source_sha256':s['zip_sha256'],
        'location':'DFP155528v1, DMPL física11, DFC físicas9–10, nota18a física51; próprio987733v1 física1.',
        'reason':'A DMPL completa2025 conserva capital238.621MIL sem emissão/cancelamento; a nota18a data o último aumento em2024 e fixa as duas classes em unidades. A DFC financeira concilia259.161−197.587−33.408−3.393=24.773MIL, sem transação própria. O informe mensal próprio identifica o CNPJ da emissora,0ON/0PN iniciais/finais e duas linhas NÃO HOUVE com quantidade/preço/volume0 no dia30. O checkbox operações está assinalado, mas não transforma linhas explicitamente nulas em negociação positiva. O conjunto completo comprova30–31/12; não se usa o zeroMIL do quadro isoladamente nem média deEPS como total emitido.',
        'expected_position':{'issued':issued,'treasury':'0','position_date':'2025-12-31'},'supporting_sources':sources,
        'documentary_judgment':'DMPL/DFC/notas completas e informe próprio com operações numericamente nulas; julgamento específico de suficiência para as duas classes.'})
write_json(OUT/'last_documented_proposals.json',{'capital':capital,'events':events,'input_run':run['id'],'reviewed_at':now()})

# A quantidade arredondada WDC nunca foi aplicada; sua representação antiga
# é arquivada para que reimportação não a faça voltar como fato exato.
v1=ROOT/'docs/evidencias/etapa8/capital/new_identity_points_proposals_v1.json'
bad=next(r for r in read_json(v1)['capital'] if r['cnpj']=='05917486000140')
counter=ROOT/'docs/evidencias/etapa8/capital/wdc_precision_corrected_proposal.json'
with execution_lock():
    path=ROOT/'data/market/bundle.json';bundle=read_json(path);write_json(OUT/'bundle_before_wdc_proposal_rejection.json',bundle)
    if not any(r['record']==bad for r in bundle.get('rejected_capital_evidence',[])):
        bundle.setdefault('rejected_capital_evidence',[]).append({'record':bad,'status':'rejected_for_valuation','was_active':False,
            'review':{'reason':'63.461.000 era representação arredondada da nota emMIL, não quantidade exata. Ata/estatuto contemporâneos comprovam63.461.463; fonte e ponte estão em revisão substitutiva.'},
            'review_file':counter.relative_to(ROOT).as_posix(),'review_sha256':digest(counter),'original_proposal_file':v1.relative_to(ROOT).as_posix(),'original_proposal_sha256':digest(v1),'reviewed_at':now()})
        write_json(path,bundle)
write_json(OUT/'review_summary.json',{'capital_proposed':len(capital),'events_proposed':len(events),'source_files_preserved':True,'wdc_rounded_fact_never_applied':True,'reviewed_at':now()})
print(json.dumps({'capital':len(capital),'events':len(events)}))
