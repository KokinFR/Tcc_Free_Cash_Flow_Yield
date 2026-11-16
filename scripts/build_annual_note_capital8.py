"""Propostas documentais de notas anuais, sem aplicar o bundle principal.

Revisões pontuais declaram contagens e páginas, nunca deduzem precisão de um
fator de escala por magnitude. Cada fonte IPE mantém sua própria versão.
"""
from pathlib import Path
from urllib.parse import urlparse,parse_qs
import argparse,hashlib,json,re

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidencias/etapa8/capital'
rows=json.loads((OUT/'quantity_queue_current.json').read_text(encoding='utf8'))
sources=[]
for p in OUT.glob('annual_pdf_collection_*.json'):sources.extend(json.loads(p.read_text(encoding='utf8')))
reviews=[
    {'cnpj':'01545826000107','page':77,'issued':'11162216','treasury':'1646',
     'note':'14.1','needed_text':['11.162.216','1.646','31 de dezembro de 2025'],
     'issued_proof':'Nota14.1: capital em31/12/2025 representado por11.162.216 ações ordinárias nominativas.',
     'treasury_proof':'Mesma nota declara1.646 ações ordinárias mantidas em tesouraria nessa posição.',
     'precision_reason':'A nota declara contagens exatas; o quadro inicial MIL traz11162emitidas e1646tesouraria. Não existe fator homogêneo a inferir. O grupamento20:1 e a emissão constam das notas76/77; nenhuma data de aprovação é usada como posição.'},
    {'cnpj':'02149205000169','page':121,'issued':'646586060','treasury':'6226051',
     'note':'27(a)','needed_text':['646.586.060','6.226.051'],
     'issued_proof':'Nota27(a): capital em31/12/2025 dividido em646.586.060 ações ordinárias nominativas escriturais.',
     'treasury_proof':'Tabela da composição, colunaDezembro2025, Ações emtesouraria6.226.051. Totalreconcilia457.883.778+182.476.231+6.226.051=646.586.060.',
     'precision_reason':'As colunas são Qtde de ações ordinárias e percentual. O valor monetárioR$8.500.000 é campo separado. Contagens exatas substituem os valores arredondados646586/6226 do quadro inicialMIL.'}
]
parser=argparse.ArgumentParser();parser.add_argument('--batch',default='batch5');args=parser.parse_args()
if args.batch=='batch6':reviews=[
    {'cnpj':'04149454000180','page':113,'issued':'696334224','treasury':'712998',
     'note':'24.1','needed_text':['696.334.224','712.998','31/12/2025'],
     'issued_proof':'Tabela24.1, coluna31/12/2025: Total ações ordinárias696.334.224.',
     'treasury_proof':'Mesma tabela: ações emtesouraria712.998. Soma321.627.460+44.989.150+329.004.616+712.998=696.334.224.',
     'precision_reason':'Tabela informaQuantidade de ações eParticipação emcampos separados. Contagens exatas da nota, nãoum fator inferido doMIL no quadroinicial.'},
]
proposals=[]
for review in reviews:
    row=next(r for r in rows if r['cnpj']==review['cnpj']);d=row['document']
    source=next(s for s in sources if s['cnpj']==review['cnpj'] and s['status']=='primary_pdf_obtained')
    path=ROOT/source['path'];assert hashlib.sha256(path.read_bytes()).hexdigest()==source['sha256']
    pages=json.loads((OUT/'text'/f'capital_pages_{review["cnpj"]}.json').read_text(encoding='utf8'))
    page=next(p for p in pages if p['page']==review['page']);compact=' '.join(page['text'].split())
    assert all(v in compact for v in review['needed_text'])
    assert 'ordin' in compact.casefold() and 'tesouraria' in compact.casefold()
    assert int(review['treasury'])<int(review['issued'])
    ipe=source['ipe_document'];query=parse_qs(urlparse(source['source']).query);identity={
        'cnpj':review['cnpj'],'cvm':d['CD_CVM'],'document_id':query['numSequencia'][0],
        'type':'IPE','reference':ipe['Data_Referencia'],'version':ipe['Versao']}
    raw={k:v for k,v in row['capital_raw'][0].items() if k.startswith('QT_ACAO_')}
    capital={'cnpj':row['cnpj'],'cvm':d['CD_CVM'],'document_id':d['ID_DOC'],'reference':d['DT_REFER'],
        'version':d['VERSAO'],'class_id':'ON','kind':'ON','issued':review['issued'],'treasury':review['treasury'],
        'scale':'1','precision':'exact_override','position_date':ipe['Data_Referencia'],
        'valid_from':ipe['Data_Referencia'],'valid_to':ipe['Data_Referencia'],'position_basis':'period_end',
        'capital_document_id':identity['document_id'],'capital_document_type':'IPE',
        'capital_document_version':ipe['Versao'],'source_reference':ipe['Data_Referencia'],
        'source':source['source'],'location':f'PDF físico{review["page"]}, nota{review["note"]}',
        'reconciliation_reason':review['precision_reason'],
        'unit_evidence':{'method':'primary_annual_note_exact_quantities','source_document':identity,
            'pdf_path':source['path'],'pdf_sha256':source['sha256'],'raw_values':raw,
            'physical_pages':[review['page']],'issued_proof':review['issued_proof'],
            'treasury_proof':review['treasury_proof'],'class_proof':'Todo capital declarado em ações ordinárias; PNzero no quadro inicial.',
            'identity_basis':'ÍndiceCVM/IPE vinculaCNPJ/CVM/ref/famíliaAnuaisCompletas; nome e data nas notas doPDF.',
            'role':'market_capital_position_only','numerator_changed':False},
        'ingestion_mode':'documented_primary_annual_note'}
    proposals.append({'cnpj':row['cnpj'],'name':row['name'],'annual_document':d,'capital':[capital],
        'status':'quantity_point_sufficient','outstanding':str(int(review['issued'])-int(review['treasury'])),
        'source_manifest':source,'note_review':review,'temporal_transport_proven':False})
(OUT/f'{args.batch}_annual_notes_proposals.json').write_text(json.dumps(proposals,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'companies':len(proposals),'positions':sum(len(p['capital']) for p in proposals)}))
