"""Quantidade estatutária precisa e ponte documental delimitada da WDC."""
from pathlib import Path
from urllib.parse import parse_qs,urlparse
import hashlib,io,json,re,sys,zipfile
import pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.normalization import text
from fcf.capital import reject_withdrawn_capital
OUT=ROOT/'docs/evidencias/etapa8/capital'
proposal=json.loads((OUT/'new_identity_points_proposals_v1.json').read_text(encoding='utf8'))
old=next(r for r in proposal['capital']if r['cnpj']=='05917486000140')
sources=json.loads((OUT/'wdc_bridge_sources.json').read_text(encoding='utf8'))
ata=next(r for r in sources if r['ipe']['Especie']=='Ata');statute=next(r for r in sources if r['ipe']['Categoria']=='Estatuto Social')
for record in sources:assert hashlib.sha256((ROOT/record['file']).read_bytes()).hexdigest()==record['sha256']
assert '05.917.486/0001-40'in ata['pages'][0]['text']and'16:00'in ata['pages'][0]['text']
ata_text='\n'.join(p['text']for p in ata['pages']);statute_text='\n'.join(p['text']for p in statute['pages'])
assert 'SEM A EMISSAO DE NOVAS ACOES'in ' '.join(text(ata_text).split())
assert '63.461.463'in ata_text and '63.461.463'in statute_text
assert 'EXCLUSIVAMENTE POR ACOES ORDINARIAS'in ' '.join(text(statute_text).split())
capital=dict(old);capital['unit_evidence']=dict(old['unit_evidence'])
capital.update(issued='63461463',position_date='2025-12-17',valid_from='2025-12-17',valid_to='2025-12-17',
    position_basis='intraday',position_time='16:00:00',position_timezone='America/Sao_Paulo',
    capital_document_id='983485',capital_document_type='IPE',capital_document_version='1',source_reference='2025-12-17',
    source=ata['source'],location='Ata CVM 983485 v1, páginas físicas 1, 4 e 8; estatuto CVM 983802 v1, página física 2; informe próprio 989611 v1, página física 1.',
    reconciliation_reason='O artigo 5º do estatuto consolidado integrante da ata de 17/12/2025 declara 63.461.463 ações ordinárias subscritas e integralizadas. A DFP em MIL apresenta 63.461, que perde 463 ações; seu texto por extenso também omite essa fração. Não se trata 63.461.000 como exato. O ponto documental é contemporâneo à assembleia, às 16h; não se inventa uma posição no fechamento de 31/12. Tesouraria zero nessa data decorre do informe próprio de dezembro com saldo inicial/final zero e nenhuma operação. A ponte até o pregão e o balanço é uma revisão documental separada.')
capital['unit_evidence'].update(method='primary_statutory_current_state_exact_units',
    source_document={'cnpj':capital['cnpj'],'cvm':capital['cvm'],'document_id':'983485','type':'IPE','reference':'2025-12-17','version':'1'},
    source_approval_date='2025-12-17',source_disclosure_date=ata['ipe']['Data_Entrega'],
    physical_pages=[1,4,8],issued_proof='Artigo 5º: 63.461.463 ON em algarismos e por extenso. O estatuto separado 983802 repete o mesmo total.',
    position_date_basis='Estado do capital já subscrito e integralizado declarado na ata e no estatuto contemporâneos à assembleia. A data não é usada como eficácia presumida de uma emissão; a operação declara não emitir ações.',
    monetary_event_effective_date=None,quantity_effect_of_capitalization='0',
    source_priority_reason='A contagem estatutária é em unidades e explicita os 463 omitidos na apresentação financeira em milhares.',
    supporting_sources=old['unit_evidence']['supporting_sources']+[{'file':r['file'],'sha256':r['sha256'],'source':r['source']}for r in sources])
capital['unit_evidence']['provenance']={'pdf_sha256':ata['sha256'],'secondary_statute_pdf_sha256':statute['sha256']}
capital['ingestion_mode']='documented_statutory_precision_reconstruction'
support=[{'file':r['file'],'sha256':r['sha256'],'source':r['source']}for r in sources]
support+=old['unit_evidence']['supporting_sources']
native=json.loads((OUT/'annual/meta_05917486000140_155859.json').read_text(encoding='utf8'))
support.append({'file':native['path'],'sha256':native['sha256'],'source':native['source']})
notes_path=OUT/'new_identity_notes/05917486000140_DFP_155859.json';notes=json.loads(notes_path.read_text(encoding='utf8'))
support.append({'file':notes_path.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(notes_path.read_bytes()).hexdigest()})
# Preserva também DFC e DMPL completas do mesmo pacote, sem usar dinheiro como
# contagem. A emissão em dinheiro e a recompra da DFC são zero; a DMPL registra
# apenas a capitalização de reservas e o cancelamento já concluído em fevereiro.
with zipfile.ZipFile(ROOT/native['path'])as z:raw=z.read(next(n for n in z.namelist()if n.lower().endswith('.pdf')))
pdf=pdfium.PdfDocument(raw);relevant=[]
try:
    for i in range(len(pdf)):
        page=pdf[i];tp=page.get_textpage()
        try:value=tp.get_text_range()
        finally:tp.close();page.close()
        normalized=text(value)
        if ('DEMONSTRACAO DO FLUXO DE CAIXA'in normalized and '31/12/2025'in value)or('DMPL - 01/01/2025'in normalized)or i+1 in [106,107,108]:
            relevant.append({'physical_page':i+1,'text':value})
finally:pdf.close()
extract=OUT/'wdc_bridge/annual_rollforward_extract.json';extract.write_text(json.dumps({'source':native,'pages':relevant},ensure_ascii=False,indent=2),encoding='utf8')
support.append({'file':extract.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(extract.read_bytes()).hexdigest()})
reason=('A revisão cobre exclusivamente 17–31/12/2025, incluindo o pregão de 30/12. A DMPL anual individual e consolidada apresenta a capitalização de R$108.878MIL e o cancelamento de ações em tesouraria. A nota19.2 informa que o cancelamento de1.201.600 ações foi concluído em06/02/2025, após aprovação em03/02; esse efeito está fora do intervalo. Para o outro movimento, a ata983485 de17/12 declara expressamente capitalização sem emissão de novas ações: seu efeito quantitativo é zero em qualquer data de eficácia monetária, que não foi inventada. O estatuto anexo fixa63.461.463ON; a DFP emmilhares é compatível com esse total à precisão declarada. O informe próprio989611, CNPJ05.917.486/0001-40, declara nenhuma operação durante dezembro e saldoONzero no início/fim. A DFC não registra emissão emdinheiro nem recompra no exercício. O conjunto integral das notas de capital, do rollforward, da ata e do informe resolve a passagem da quantidade documentada até30/31; a completude é julgamento documental explícito, não uma frase literal de ausência de eventos inventada nem ausência deAPI. Médias ponderadas de ações não foram usadas como posição emitida. Nenhuma conclusão se estende para2026.')
bridge={k:capital[k]for k in ['cnpj','cvm','document_id','reference','version','class_id']}
bridge.update(status='verified',evidence_kind='capital_invariance',quantities=['issued','treasury'],
    from_date='2025-12-17',to_date='2025-12-31',source=ata['source'],source_sha256=ata['sha256'],
    location='Ata983485 v1 física1/4/8; estatuto983802 v1 física2; DFP155859 v1 DMPL físicas12/24, notas106–108 e DFC preservada; próprio989611 v1 física1.',
    reason=reason,review_basis='complete_primary_annual_reconciliation_and_explicit_no_issuance_minutes_and_own_monthly_ledger',
    expected_position={'position_date':'2025-12-17','issued':'63461463','treasury':'0'},supporting_sources=support,
    event_dates=[{'event':'cancelamento de tesouraria','approval_date':'2025-02-03','effective_date':'2025-02-06','quantity_change':'-1201600','outside_reconciliation_interval':True},
        {'event':'capitalização de reservas','approval_date':'2025-12-17','disclosure_date':ata['ipe']['Data_Entrega'],'monetary_effective_date':None,'issued_quantity_effect':'0','basis':'Ata declara ausência de emissão; data de aprovação não é convertida em vigência de quantidade.'}],
    limitations='Não prova preço ou identidade, não estende vigência para2026 e não usa o total arredondado63.461.000 como exato.')
bundle=json.loads((ROOT/'data/market/bundle.json').read_text(encoding='utf8'));reject_withdrawn_capital([capital],bundle)
(OUT/'wdc_precision_corrected_proposal.json').write_text(json.dumps({'capital':[capital],'source_files':support,
    'supersedes_proposal_file':'new_identity_points_proposals_v1.json','excluded_note_only_quantity':'63461000',
    'historical_ticker_identity_inferred':False,'numerator_changed':False},ensure_ascii=False,indent=2),encoding='utf8')
(OUT/'wdc_bridge_proposal.json').write_text(json.dumps([bridge],ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'issued':'63461463','treasury':'0','source_point':'2025-12-17T16:00:00-03:00','review_interval':['2025-12-17','2025-12-31'],'supporting_sources':len(support)}))
