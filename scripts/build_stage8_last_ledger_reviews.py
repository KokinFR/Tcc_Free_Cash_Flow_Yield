"""Conciliações do último lote próprio e novo conflito de quatro ações."""
from pathlib import Path
from copy import deepcopy
import sys,json
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import read_json,write_json,digest,latest_run,now
out=ROOT/'docs/evidencias/etapa8/final_review';bundle=read_json(ROOT/'data/market/bundle.json')
companies={c['cnpj']:c for c in latest_run('current')['companies']}
rows=read_json(out/'remaining_ledgers/manifest.json');proposals=[];conflicts=[]
base=read_json(ROOT/'docs/evidencias/etapa8/capital/batch5_annual_notes_proposals.json')+read_json(ROOT/'docs/evidencias/etapa8/capital/batch6_annual_notes_proposals.json')
reasons={
 '02149205000169':('A DMPL anual completa2025 conserva8.500.000MIL de capital em todas as transações; nota27a fixa646.586.060ON. Recompras e entregas próprias aparecem em coluna separada:−155.607−381.331+208.286=−328.652MIL, sem emissão/cancelamento de capital. O informe próprio990381 identifica a emissora e posição inicial5.602.651 em01/12, compras200.800em16/12,288.000em17/12,4.600em18/12 e130.000em19/12;5.602.651+623.400=6.226.051. Não contém operação posterior no mês. Concilia exatamente o saldo da nota27a e o intervalo30–31/12. Preços/volumes0 do informe não são usados como preço da ação; servem aqui apenas as contagens e datas, corroboradas pelo saldo anual.',[36,121]),
 '04149454000180':('A DMPL anual completa2025 conserva o capital próprio da emissora2.054.305MIL, plano de opções56.936MIL e tesouraria−9.387MIL em todas as transações. O aumento25.200MIL está exclusivamente na coluna de não controladores, não é emissão ECOR3. A nota24.1 discrimina todo capital696.334.224ON e712.998próprias. O informe próprio991002 identifica a emissora/CNPJ, declara nenhuma operação durante dezembro e712.998ON iniciais/finais. O conjunto completo reconcilia emitidas e tesouraria30–31/12, sem transportar eventos de uma investida ou exigir livro genérico adicional.',[28,113])}
for company,(reason,pages) in reasons.items():
    item=next(x for x in base if x['cnpj']==company);point=item['capital'][0];u=point['unit_evidence']
    own=next(r for r in rows if r['cnpj']==company and 'Individual' in r['ipe']['Tipo'])
    sources=[{'file':u['pdf_path'],'sha256':u['pdf_sha256'],'url':point['source'],'pages':pages},
             {'file':own['file'],'sha256':own['sha256'],'url':own['url'],'pages':[1]}]
    for source in sources:assert digest(ROOT/source['file'])==source['sha256']
    proposals.append({**{k:point[k] for k in ['cnpj','cvm','document_id','reference','version','class_id']},
        'ticker':next(s['ticker'] for s in companies[company]['market']['classes'] if s['class_id']==point['class_id']),
        'status':'verified','evidence_kind':'capital_invariance','quantities':['issued','treasury'],
        'from_date':'2025-12-30','to_date':'2025-12-31','source':point['source'],'source_sha256':u['pdf_sha256'],
        'location':'Anual completa físicas'+','.join(map(str,pages))+'; informe próprio'+own['ipe']['Protocolo_Entrega']+'p1',
        'reason':reason,'documentary_judgment':'Leitura das colunas da DMPL completa, notas e livro próprio conciliado. Fonte suficiente para o intervalo, sem API vazia nem igualdade de pontas isolada.',
        'expected_position':{'issued':point['issued'],'treasury':point['treasury'],'position_date':point['position_date']},
        'supporting_sources':sources})
item=next(x for x in base if x['cnpj']=='01545826000107');prior=item['capital'][0]
own=next(r for r in rows if r['cnpj']==prior['cnpj'] and 'Individual' in r['ipe']['Tipo'])
assert digest(ROOT/own['file'])==own['sha256']
counter=deepcopy(prior);counter.update(treasury='1642',source=own['url'],location='Informe próprio CVM990214v1, página1, saldo final de dezembro2025.',
    capital_document_id='990214',capital_document_type='IPE',capital_document_version='1',source_reference='2025-12-01',
    reconciliation_reason='Contraprova preservada sem preferência: emitidas11.162.216 da anual, próprias1.642 do informe próprio de dezembro. A anualIPE1026212v2 declara1.646; diferença4ações não foi tolerada ou resolvida arbitrariamente.',
    ingestion_mode='documented_conflicting_primary_position')
counter['unit_evidence']={'method':'field_bound_primary_sources_conflict_preserved','issued_source':deepcopy(prior['unit_evidence']),
    'treasury_source':{'file':own['file'],'sha256':own['sha256'],'url':own['url'],'pages':[1],'quantity':'1642','monthly_scope':'2025-12','position_basis':'monthly_closing_balance'},
    'raw_values':prior['unit_evidence']['raw_values'],'automatic_conflict_resolution':False}
conflicts.append(counter)
write_json(out/'last_ledger_proposals.json',{'capital':conflicts,'events':proposals,'generated_at':now(),
    'gafisa_conflict':{'annual_treasury':'1646','monthly_treasury':'1642','difference':'4','annual_source':prior['source'],'monthly_source':own['url'],
        'needed':'Retificação ou conciliação das quatro ações, com data efetiva e escopo; manter as duas posições sem escolha por ordem de coleta.'}})
print(json.dumps({'positive_reviews':len(proposals),'conflicting_positions':len(conflicts)}))
