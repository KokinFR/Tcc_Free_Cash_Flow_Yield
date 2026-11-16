"""Pontos primários por CNPJ/classe, sem inferir ticker histórico."""
from pathlib import Path
import hashlib,io,json,re,sys,zipfile,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.capital import reject_withdrawn_capital
from fcf.normalization import text,cnpj
OUT=ROOT/'docs/evidencias/etapa8/capital';NOTES=OUT/'new_identity_notes'
queue=json.loads((OUT/'quantity_queue_new_identity.json').read_text(encoding='utf8'));annual={r['cnpj']:r['document']for r in queue}
fields=[]
for label in ['new_identity_annual_pdfium','new_identity_itr_pdfium']:
    fields.extend(json.loads((OUT/f'{label}_native_fields.json').read_text(encoding='utf8')))
records=[];sources=[]

def point(source,parsed,class_id,kind,issued,treasury,reason,pages,class_proof,treasury_proof,extra_sources=None):
    identity=parsed['source_document'];doc=annual[identity['cnpj']];ref=parsed['position_date']
    row={'cnpj':doc['CNPJ_CIA'],'cvm':doc['CD_CVM'],'document_id':doc['ID_DOC'],'reference':doc['DT_REFER'],
         'version':doc['VERSAO'],'class_id':class_id,'kind':kind,'issued':str(issued),'treasury':str(treasury),
         'scale':'1','precision':'exact_override','position_date':ref,'valid_from':ref,'valid_to':ref,'position_basis':'period_end',
         'capital_document_id':identity['document_id'],'capital_document_type':identity['type'],'capital_document_version':identity['version'],
         'source_reference':identity['reference'],'source':source['source'],'location':'Pacote CVM '+identity['type']+' '+identity['document_id']+' v'+identity['version']+'; páginas físicas '+', '.join(map(str,pages))+'.',
         'reconciliation_reason':reason,
         'unit_evidence':{'method':'primary_annual_note_exact_quantities','source_document':identity,'raw_values':parsed['raw_values'],
             'provenance':parsed['provenance'],'physical_pages':pages,'class_proof':class_proof,'treasury_proof':treasury_proof,
             'historical_ticker_identity_inferred':False,'role':'market_capital_position_only','numerator_changed':False},
         'ingestion_mode':'documented_primary_capital_without_historical_ticker_inference'}
    if extra_sources:row['unit_evidence']['supporting_sources']=extra_sources
    records.append(row);sources.append(source)

# Lifemed: quadro em unidades e nota integral ON; a identidade de negociação
# histórica permanece um requisito separado da posição de capital documental.
for item in fields:
    if item['status']!='native_fields_parsed' or item['source_manifest']['expected']['cnpj']!='02357251000153':continue
    parsed=item['parsed'];source=item['source_manifest'];kind=parsed['source_document']['type']
    note=json.loads(next(NOTES.glob('02357251000153_'+kind+'*')).read_text(encoding='utf8'))
    physical=71 if kind=='DFP' else 54
    value=next(p['text']for p in note['pages']if p['physical_page']==physical)
    assert '2.576.438'in value and 'ACOES ORDINARIAS'in text(value)
    assert parsed['issued']=={'ON':'2576438','PN':'0','total':'2576438'}and parsed['treasury']=={'ON':'0','PN':'0','total':'0'}
    point(source,parsed,'ON','ON','2576438','0',
        'O quadro CVM declara as seis contagens em unidades. A nota de capital declara a composição integral por 2.576.438 ações ordinárias. O ponto não depende de conhecer um ticker em 2025 e não cria essa identidade histórica.',
        [item['physical_page'],physical],'Nota de capital e tabela integral com 100% em ordinárias; PN zero explícito no quadro em unidades.',
        'ON, PN e total de tesouraria iguais a zero explicitamente em unidades no quadro CVM.')

# OranjeBTC: classes preferenciais não negociadas continuam necessárias ao
# denominador. PN agregado nunca se transforma integralmente em PNA.
for item in fields:
    if item['status']!='native_fields_parsed' or item['source_manifest']['expected']['cnpj']!='59693110000129':continue
    parsed=item['parsed'];source=item['source_manifest'];kind=parsed['source_document']['type']
    note=json.loads(next(NOTES.glob('59693110000129_'+kind+'*')).read_text(encoding='utf8'))
    pages=[72]if kind=='DFP'else[70,71]
    value='\n'.join(p['text']for p in note['pages']if p['physical_page']in pages)
    assert '40'in value and 'INTEGRALMENTE DETIDAS PELO FUNDADOR'in text(value)
    pn=int(parsed['issued']['PN']);pna=pn-40;pn_treasury=int(parsed['treasury']['PN'])
    assert pna>=pn_treasury>=0 and pna+40==pn
    class_proof='A nota distingue PNA resgatáveis não negociadas e PNB de 40 ações integralmente detidas pelo fundador. PNA = PN total menos as 40 PNB; não se usa proporção nem free float.'
    treasury_proof='A tesouraria ON e o total PN são exatos no quadro em unidades. Como todas as 40 PNB estão com o fundador, PNB em tesouraria é zero e a tesouraria PN pertence integralmente à PNA. A nota confirma a PNA em tesouraria (em aproximação no anual e em unidades no ITR).'
    for class_id,class_kind,issued,treasury in [('ON','ON',parsed['issued']['ON'],parsed['treasury']['ON']),('PNA','PN',str(pna),str(pn_treasury)),('PNB','PN','40','0')]:
        point(source,parsed,class_id,class_kind,issued,treasury,
            'Composição por classe reconstruída a partir do quadro CVM em unidades e da nota que distingue as duas preferenciais. O registro de capital não supõe negociação, ticker ou preço das PNA/PNB; seu valor continua pendente de fonte compatível.',
            [item['physical_page']]+pages,class_proof,treasury_proof)

# WDC: a nota anual declara a quantidade por extenso. O zero em MIL não é
# usado como tesouraria exata: o informe individual da própria companhia resolve.
c='05917486000140';meta=json.loads((OUT/'annual/meta_05917486000140_155859.json').read_text(encoding='utf8'))
raw=(ROOT/meta['path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==meta['sha256']
with zipfile.ZipFile(io.BytesIO(raw))as z:
    xml_name=next(n for n in z.namelist()if n[:1].isdigit()and n.endswith('.xml')and'DFP'in n)
    xml_raw=z.read(xml_name);xml=ET.fromstring(xml_raw)
    pdf_name=next(n for n in z.namelist()if n.lower().endswith('.pdf'));pdf_raw=z.read(pdf_name)
assert cnpj(xml.findtext('DadosEmpresa/CnpjEmpresa'))==c and xml.findtext('DadosEmpresa/CodigoCvm').zfill(6)=='025895'
assert xml.findtext('.//DataReferencia')=='31/12/2025' and xml.findtext('Documento/TipoDocumento')=='4' and xml.findtext('Documento/VersaoDocumento')=='1'
capital=xml.find('.//ComposicaoCapital');raw_values={}
for branch,ending in [('CaptalIntegralizado','CAP_INTEGR'),('Tesouraria','TESOURO')]:
    for tag,key in [('Ordinarias','ORDIN'),('Preferenciais','PREF'),('QtdeTotalAcoes','TOTAL')]:raw_values['QT_ACAO_'+key+'_'+ending]=capital.findtext(branch+'/'+tag)
note=json.loads((NOTES/'05917486000140_DFP_155859.json').read_text(encoding='utf8'))
value='\n'.join(p['text']for p in note['pages']if p['physical_page']in[106,107])
assert 'SESSENTA E TRES MILHOES, QUATROCENTAS E SESSENTA E UMA MIL'in text(value)and'ACOES ORDINARIAS'in text(value)
monthly=json.loads((ROOT/'docs/evidencias/etapa8/accounting/capital_notes/monthly/retry_manifest.json').read_text(encoding='utf8'))
monthly=next(r for r in monthly if r['cnpj']==c)
assert hashlib.sha256((ROOT/monthly['file']).read_bytes()).hexdigest()==monthly['sha256']
ledger_path=ROOT/monthly['file'].replace('.pdf','.txt');ledger=ledger_path.read_text(encoding='utf8')
assert '05.917.486/0001-40'in ledger and'Em 12/2025'in ledger and'(X)'in ledger and'NAO FORAM REALIZADAS OPERACOES'in text(ledger)
assert len(re.findall(r'Ações\s+ON\s+0',ledger))==2
parsed={'source_document':meta['expected'],'position_date':'2025-12-31','raw_values':raw_values,
        'provenance':{'package_sha256':meta['sha256'],'xml_member':xml_name,'xml_sha256':hashlib.sha256(xml_raw).hexdigest(),
                      'pdf_member':pdf_name,'pdf_sha256':hashlib.sha256(pdf_raw).hexdigest()}}
support=[{'file':monthly['file'],'sha256':monthly['sha256'],'source':monthly['url'],'document_id':'989611','physical_page':1},
         {'file':ledger_path.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(ledger_path.read_bytes()).hexdigest()}]
point(meta,parsed,'ON','ON','63461000','0',
    'A nota 19.1 anual declara por extenso sessenta e três milhões, quatrocentas e sessenta e uma mil ações ordinárias, equivalentes a 63.461.000. O informe individual CVM 989611 v1, da própria companhia, declara zero ON no início e no fim de dezembro de 2025 e nenhuma operação. O zero do quadro em MIL não foi convertido automaticamente em uma quantidade exata.',
    [3,106,107],'A nota 19.1 declara todo o capital em ordinárias nominativas, sem valor nominal.',
    'Informe próprio, CNPJ 05.917.486/0001-40, mês 12/2025: saldo final ON 0 em quantidade, sem escala monetária.',support)
# A revisão posterior localizou o estatuto de17/12 com63.461.463ON. A nota
# financeira por extenso também perde463ações; a versão1 fica preservada como
# ensaio recusado e esta versão não reapresenta sua quantidade como exata.
excluded_wdc=records.pop()

bundle=json.loads((ROOT/'data/market/bundle.json').read_text(encoding='utf8'));reject_withdrawn_capital(records,bundle)
source_files=[]
for source in sources:
    source_files.append({'file':source['path'],'sha256':source['sha256'],'source':source['source']})
for p in NOTES.glob('*.json'):
    if p.name.startswith(('02357251000153_','05917486000140_','59693110000129_')):
        source_files.append({'file':p.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
source_files.extend(support)
result={'capital':records,'source_files':source_files,'historical_ticker_identity_inferred':False,
        'temporal_transport_proven':False,'numerator_changed':False,'companies':sorted({r['cnpj']for r in records}),
        'supersedes_proposal_file':'new_identity_points_proposals_v1.json',
        'excluded_wdc_note_only':{'record':excluded_wdc,'reason':'O estatuto oficial17/12/2025 declara63.461.463ON; não promover63.461.000 da nota em milhares como contagem exata. Ver proposta precisa separada.'},
        'pending':'Pontos documentais apenas. Identidade e preços históricos, todas as classes e intervalos de eventos continuam separados.'}
(OUT/'new_identity_points_proposals_v2.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'companies':len(result['companies']),'class_positions':len(records),'withdrawal_guard':'passed'}))
