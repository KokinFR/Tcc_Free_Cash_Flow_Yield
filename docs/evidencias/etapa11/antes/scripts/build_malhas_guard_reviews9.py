"""Individual primary-source reconciliation of abbreviated Malhas cashflow labels."""
from pathlib import Path
import sys,json,hashlib,zipfile
import pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.accounting import analyze_cashflow
from fcf.collection import read_csv_member
from fcf.selection import match_document
from fcf.reviews import review_matches,validate_account_review
OUT=ROOT/'docs/evidencias/etapa9/coverage'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def save(p,o):p.write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
run=read(ROOT/'data/runs/20261115T012614_c081c348/results.json')
sources=read(OUT/'malhas/supplementary/manifest.json')
specs={
 '01258944000126':(15,'737.021','729.827','Adições ao imobilizado e intangível',737021),
 '24962466000136':(17,'909.599','2.782.115','Adições ao imobilizado e intangível',909599),
 '33572408000197':(15,'450.107','1.250.345','Adições ao imobilizado',450107),
 '39115514000128':(15,None,'65.070',None,0)}
reviews=[];checks=[]
for cnpj,(page_no,amount,operating,label,capex) in specs.items():
 c=next(c for c in run['companies'] if c['cnpj']==cnpj);d=c['document']
 s=next(s for s in sources if s['cnpj']==cnpj)
 assert s['status']=='valid_pdf_obtained' and sha(ROOT/s['file'])==s['sha256']
 assert s['ipe']['Data_Referencia']==d['DT_REFER'] and s['ipe']['Codigo_CVM'].zfill(6)==d['CD_CVM'].zfill(6)
 pages=read(ROOT/s['extracted_pages']);t=pages[page_no-1]['text']
 assert operating in t and ('31/12/2025' in t)
 if amount:assert amount in t and label in t
 else:assert 'Títulos e valores mobiliários 3.665' in t and 'Caixa líquido gerado pelas atividades de investimento 3.665' in t
 a=next(a for a in c['flow']['accounts'] if a['code']=='6.02.08')
 assert a['scale']=='MIL' and a['currency']=='REAL' and float(a['raw_value'])==-capex
 if amount:
  reason=f'A anual completa própria desta emissora, IPE{s["ipe"]["Link_Download"].split("numSequencia=")[1].split("&")[0]}v{s["ipe"]["Versao"]}, página física{page_no}, discrimina o caixa exato de {amount}MIL como {label}. O agregado abreviado da DFP diz também investimentos, mas a DFC completa da mesma companhia, exercício2025 e escala identifica apenas ativo operacional. Títulos e valores mobiliários/caixa restrito estão em linhas distintas e não entram noCAPEX. FCO{operating}MIL confere com o estruturado. A fonte é da própria emissora e não a anual da controladora Rumo; não se usam adições patrimoniais como caixa.'
 else:
  reason='A DFP declara exatamente zero nesta rubrica. A anual completa própria da Malha Oeste, IPE1024182v1, página física15, apresenta a DFC anual2025 válida e não integralmente zerada, com FCO−65.070MIL, CFI3.665MIL e CFF59.094MIL. A totalidade do CFI é explicitamente a única linha Títulos e valores mobiliários3.665MIL; não há desembolso de aquisição operacional dentro desse total, nem compensação com recebimentos de alienação no CFI. A conferência independente da DFC completa e sua aritmética confirmam o zero de caixa operacional desta rubrica na DFP, sem transformar nulo em zero, deduzir natureza só pelo zero ou tomar variação patrimonial como desembolso. A natureza operacional/abrangência da rubrica de aquisições segue documentada, contribuição0; não se classifica como nãoCAPEX por serzero.'
 seq=s['ipe']['Link_Download'].split('numSequencia=')[1].split('&')[0]
 review={'cnpj':cnpj,'reference':d['DT_REFER'],'version':d['VERSAO'],'document_id':d['ID_DOC'],'statement':c['statement'],
  'accounts':{'6.02.08':{'decision':'include','reason':reason,'source':s['url'],'source_file':s['file'],'source_sha256':s['sha256'],
   'location':f'Anual completa própria IPE{seq}v{s["ipe"]["Versao"]}, página física{page_no}, DFC anual2025 emMIL; associada à DFP{d["ID_DOC"]}v{d["VERSAO"]}',
   'description':a['description'],'raw_value':a['raw_value'],'scale':a['scale'],'currency':a['currency'],
   'sign':'zero' if capex==0 else 'negative','reviewed_at':'2026-11-15','valid_until':'2027-11-15',
   'revalidate_on':'Qualquer alteração de companhia, documento, versão, exercício, escopo, conta, valor, descrição, escala, moeda ou prazo exige nova revisão.'}},
  'supporting_sources':[{'kind':'complete_annual_cvm_financial_statements','file':s['file'],'sha256':s['sha256'],'url':s['url'],
    'pages':[1,page_no],'source_ipe':s['ipe'],'selected_annual_document':d,'scope':'individual','period_start':'2025-01-01','period_end':'2025-12-31','scale':'MIL','currency':'REAL'}]}
 snapshot=next(s for s in run['sources'] if s['name']==d['archive']);assert sha(ROOT/snapshot['snapshot'])==snapshot['sha256']
 with zipfile.ZipFile(ROOT/snapshot['snapshot']) as z:frame=match_document(read_csv_member(z,'dfp_cia_aberta_'+c['statement']+'_2025.csv'),d)
 row=frame[frame.CD_CONTA.eq('6.02.08')&frame.ORDEM_EXERC.eq('ÚLTIMO')].iloc[0].to_dict()
 assert review_matches(review,d,c['statement']) and validate_account_review(review['accounts']['6.02.08'],row)
 after=analyze_cashflow(frame,review)
 assert not after['issues'] and (after['fco'],after['capex'],after['fcf'])==(c['flow']['fco'],c['flow']['capex'],c['flow']['fcf'])
 doc=pdfium.PdfDocument(ROOT/s['file']);page=doc[page_no-1];image=OUT/f'screens/{cnpj}_malha_cash_p{page_no}.png';page.render(scale=1.5).to_pil().save(image);page.close();doc.close()
 reviews.append(review);checks.append({'cnpj':cnpj,'document':d,'before':{k:c['flow'][k] for k in ['fco','capex','fcf']},'after':{k:after[k] for k in ['fco','capex','fcf','issues']},'source':s,'source_page':page_no,'screenshot':image.relative_to(ROOT).as_posix(),'screenshot_sha256':sha(image),'unchanged_components_proved':True})
save(OUT/'malhas_guard_reviews.json',reviews);save(OUT/'malhas_guard_verification.json',checks)
print(json.dumps({'own_annually_verified':len(reviews),'unchanged_fcf':[c['after']['fcf'] for c in checks]}))
