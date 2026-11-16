"""Conflito de FCO ARMAC: preserva rubrica bruta e versões anteriores."""
from pathlib import Path
import json,hashlib,copy
import pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidencias/etapa9/coverage'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def save(p,o):p.write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
reviews=read(OUT/'documented_account_reviews_v2.json');company='00242184000104'
r=next(r for r in reviews if r['cnpj']==company)
c=next(c for c in read(ROOT/'data/runs/20261115T012614_c081c348/results.json')['companies'] if c['cnpj']==company)
source=next(s for s in read(OUT/'source_manifest.json') if s['cnpj']==company)
body=[s for s in read(OUT/'supplementary/manifest.json') if s['cnpj']==company and s['status']=='valid_pdf_obtained']
counter=[]
for s in body:
    page_number=29 if s['ipe']['Versao']=='1' else 30
    assert sha(ROOT/s['file'])==s['sha256']
    text=next(p['text'] for p in read(ROOT/s['extracted_pages']) if p['page']==page_number)
    assert '450.645' in text and '2025' in text and 'operacionais' in text
    counter.append({'cnpj':company,'reference':'2025-12-31','period_start':'2025-01-01','period_end':'2025-12-31',
      'scope':'consolidated','raw_value':'450645','scale':'MIL','currency':'REAL',
      'file':s['file'],'sha256':s['sha256'],'url':s['url'],
      'location':f"Anual completa CVM IPE{s['ipe']['Link_Download'].split('numSequencia=')[1].split('&')[0]} v{s['ipe']['Versao']}; PDF físico{page_number}; DFC coluna Consolidado2025",
      'source_ipe':s['ipe']})
    doc=pdfium.PdfDocument(ROOT/s['file']);page=doc[page_number-1];image=page.render(scale=1.5).to_pil();image.save(OUT/'screens'/f'{company}_fco_counter_v{s["ipe"]["Versao"]}_p{page_number}.png');page.close();doc.close()
a=next(a for a in c['flow']['accounts'] if a['code']=='6.01')
assert a['value_brl']==450644000
r['accounts']['6.01']={'decision':'ambiguous','documentary_conflict':True,
 'reason':'O CSV e a DFC padronizada da DFP155869v1, físico22, declaram FCO450.644MIL. As demonstrações anuais completas2025 IPE1023259v1 físico29 e IPE1023264v2 físico30 declaram FCO450.645MIL na mesma coluna Consolidado2025, emMIL. A diferença de1MIL está documentada em duas versões e não é só erro textual de justificativa ou do release. Preservar FCO450.644MIL bruto e CAPEXde7MIL; não substituir pelo valor complementar nem liberarFCF até conciliação/retificação do emissor. A revisão de natureza do recebimento587MIL daTermov é válida por conta, mas não sana a divergência doFCO.',
 'description':a['description'],'raw_value':a['raw_value'],'scale':a['scale'],'currency':a['currency'],
 'source':source['url'],'source_file':source['file'],'source_sha256':source['sha256'],
 'location':'DFP155869v1, PDF físico22; FCO6.01, Consolidado,01/01/2025–31/12/2025, ReaisMIL',
 'reviewed_at':'2026-11-15','valid_until':'2027-11-15','revalidate_on':'Qualquer mudança de documento/versão/período/coluna, valor, escala/moeda, ou conciliação formal das fontes; e validade.',
 'counterevidence':counter}
r['accounts']['6.02.04']['reason']=r['accounts']['6.02.04']['reason'].replace('450.645 MIL','450.644 MIL')+' O valor formal deFCO450.644MIL não deve ser confundido com450.645MIL nas anuais completas complementares; a divergência está registrada separadamente em6.01 e impedeFCF.'
r['supporting_sources'].extend([{'kind':'complete_annual_cvm_fco_counterevidence','file':s['file'],'sha256':s['sha256'],'url':s['url'],
    'pages':[29 if s['ipe']['Versao']=='1' else 30],'reference':'2025-12-31','version':s['ipe']['Versao'],'scope':'consolidated','source_ipe':s['ipe']} for s in body])
save(OUT/'documented_account_reviews_v3.json',reviews)
save(OUT/'armac_fco_conflict_review.json',[r])
save(OUT/'armac_fco_conflict_dossier.json',{'cnpj':company,'selected_document':c['document'],
 'selected_fco':{'file':source['file'],'sha256':source['sha256'],'url':source['url'],'physical_page':22,'raw_value':a['raw_value'],'scale':a['scale'],'normalized_brl':a['value_brl']},
 'counterevidence':counter,'difference_brl':1000,'status':'unresolved_primary_documentary_conflict',
 'original_numerator_not_replaced':True,'capex_nature_review_separate':True,
 'correction_to_previous_review_text':'450.645MIL na justificativa6.02.04 deV1/V2 foi copiado do release embutido; V3 passa a mencionar450.644formal e o conflito real com anuais estatutárias.',
 'versions_preserved':['documented_account_reviews.json','documented_account_reviews_v2.json'],
 'specific_information_missing':'Conciliação ou retificação do emissor entre FCO6.01 padronizado450.644MIL e anual completa450.645MIL no mesmo exercício/escopo.'})
print(json.dumps({'counterevidence_sources':len(counter),'fco_original_brl':a['value_brl'],'capex_account_review_kept':True,'v3_companies':len(reviews)}))
