"""Decomposição primária de preferenciais; zero agregado não é rateio."""
from pathlib import Path
import hashlib,io,json,sys,zipfile
import pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.capital import _native_pdf_composition_text,reject_withdrawn_capital
from fcf.cvm_capital import parse_native_capital
OUT=ROOT/'docs/evidencias/etapa8/capital'
meta=json.loads((OUT/'annual/meta_07047251000170_154867.json').read_text(encoding='utf8'))
raw=(ROOT/meta['path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==meta['sha256']
text,composition_page=_native_pdf_composition_text(raw);parsed=parse_native_capital(raw,meta['expected'],text)
with zipfile.ZipFile(io.BytesIO(raw))as z:pdf_raw=z.read(parsed['provenance']['pdf_member'])
pdf=pdfium.PdfDocument(pdf_raw);notes=[]
try:
    for i in [103,104]:
        page=pdf[i];tp=page.get_textpage()
        try:notes.append({'physical_page':i+1,'text':tp.get_text_range()})
        finally:tp.close();page.close()
finally:pdf.close()
assert all(v in notes[0]['text']for v in ['53.402.024','31.210.514','1.689.481','32.899.995','86.302.019','Classe A','Classe B'])
assert parsed['issued']['ON']=='53402024' and parsed['issued']['PN']=='32899995'
assert parsed['treasury']=={'ON':'0','PN':'0','total':'0'}
assert 31210514+1689481==32899995 and 53402024+31210514+1689481==86302019
proof=OUT/'coelce_note22_1_extract.json';proof.write_text(json.dumps({'source_manifest':meta,'notes':notes,
    'composition_page':composition_page,'composition_text':text},ensure_ascii=False,indent=2),encoding='utf8')
doc=next(r['document']for r in json.loads((OUT/'quantity_queue_current.json').read_text(encoding='utf8'))if r['cnpj']=='07047251000170')
capital=[]
for class_id,kind,issued in [('ON','ON','53402024'),('PNA','PN','31210514'),('PNB','PN','1689481')]:
    capital.append({'cnpj':doc['CNPJ_CIA'],'cvm':doc['CD_CVM'],'document_id':doc['ID_DOC'],'reference':doc['DT_REFER'],
        'version':doc['VERSAO'],'class_id':class_id,'kind':kind,'issued':issued,'treasury':'0','scale':'1',
        'precision':'exact_override','position_date':'2025-12-31','valid_from':'2025-12-31','valid_to':'2025-12-31',
        'position_basis':'period_end','capital_document_id':'154867','capital_document_type':'DFP','capital_document_version':'1',
        'source_reference':'2025-12-31','source':meta['source'],'location':'DFP 154867 v1: composição na página física 2; nota 22.1, tabela em unidades na página física 104; descrição das classes na página física 105.',
        'reconciliation_reason':'A nota 22.1 declara ON 53.402.024, PNA 31.210.514 e PNB 1.689.481 em 31/12/2025; os totais conciliam o quadro CVM. O agregado PN 32.899.995 não corresponde à PNA. Tesouraria ON zero e PN agregado zero estão explícitos em unidades. Como as tesourarias por subclasse são não negativas, PNA + PNB = 0 implica ambas zero. É dedução aritmética exata, sem rateio e sem converter null em zero.',
        'unit_evidence':{'method':'primary_annual_note_exact_quantities','source_document':parsed['source_document'],
            'raw_values':parsed['raw_values'],'provenance':parsed['provenance'],'physical_pages':[2,104,105],
            'class_proof':'A nota 22.1 distingue expressamente preferenciais Classe A e Classe B e suas quantidades integrais.',
            'treasury_proof':'Quadro CVM em unidades: ON 0, PN 0, total 0. PNA e PNB são partições não negativas do PN zero.',
            'arithmetic_judgment':'Se x >= 0, y >= 0 e x + y = 0, então x = y = 0. Não há distribuição proporcional de quantidade positiva.',
            'role':'market_capital_position_only','numerator_changed':False},
        'ingestion_mode':'documented_primary_class_decomposition'})
bundle=json.loads((ROOT/'data/market/bundle.json').read_text(encoding='utf8'));reject_withdrawn_capital(capital,bundle)
result={'capital':capital,'source_files':[{'file':meta['path'],'sha256':meta['sha256']},
    {'file':proof.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(proof.read_bytes()).hexdigest()}],
    'rejected_aggregate_remains_rejected':True,'historical_ticker_identity_inferred':False,
    'temporal_transport_proven':False,'numerator_changed':False,
    'pending':'Identidade e preço histórico da PNB continuam requisitos separados; a proposta não cria ticker nem cotação.'}
(OUT/'coelce_replacement_proposal.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'positions':len(capital),'withdrawal_guard':'passed','PN_total':32899995,'PNA':31210514,'PNB':1689481}))
