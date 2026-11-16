"""Prova documental do alcance da linha mista abreviada da Rumo."""
from pathlib import Path
import sys,json,hashlib,zipfile
import pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.accounting import analyze_cashflow
from fcf.collection import read_csv_member
from fcf.selection import match_document
from fcf.reviews import review_matches,validate_account_review
OUT=ROOT/'docs/evidencias/etapa9/coverage';cnpj='02387241000160'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def save(p,o):p.write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
run=read(ROOT/'data/runs/20261115T012614_c081c348/results.json');c=next(c for c in run['companies'] if c['cnpj']==cnpj);d=c['document']
meta=read(ROOT/'docs/evidencias/etapa8/capital/annual_pdf/meta_02387241000160_155068.json')
assert sha(ROOT/meta['path'])==meta['sha256']
pdf=pdfium.PdfDocument(ROOT/meta['path']);page=pdf[28];tp=page.get_textpage();page_text=tp.get_text_range();tp.close()
assert '6.096.341' in page_text and 'Adições ao imobilizado e intangível' in page_text
img=page.render(scale=1.5).to_pil();image=OUT/'screens/02387241000160_annual_ipe_p29.png';img.save(image);page.close();pdf.close()
a=next(a for a in c['flow']['accounts'] if a['code']=='6.02.08')
assert a['raw_value']=='-6096341.0000000000' and a['scale']=='MIL'
review={'cnpj':cnpj,'reference':d['DT_REFER'],'version':d['VERSAO'],'document_id':d['ID_DOC'],'statement':c['statement'],
 'accounts':{'6.02.08':{'decision':'include',
  'reason':'A DFC anual completa de Rumo, entregue na CVM como IPE1010388v1 no mesmo dia da DFP155068v1, identifica o valor exato−6.096.341MIL como Adições ao imobilizado e intangível, sem a expressão e investimentos do rótulo abreviado padronizado. A DFC consolidada separa−15.000MIL de aumento de capital em controladas/coligadas,45.660MIL de dividendos e545.107MIL de títulos e valores mobiliários, excluídos doCAPEX. A natureza operacional não decorre de preservar um yield anterior; decorre da abertura descritiva documental da mesma linha de caixa, referência/escopo/unidade/valor eFCO7.141.811MIL. Não somar adições patrimoniais das notas nemCAPEXgerencial do release.',
  'source':meta['source'],'source_sha256':meta['sha256'],'location':'Anual completa IPE1010388v1, página física29 DFC, coluna Consolidado2025; vinculada à DFP155068v1,6.02.08',
  'description':a['description'],'raw_value':a['raw_value'],'scale':a['scale'],'currency':a['currency'],
  'sign':'negative','reviewed_at':'2026-11-15','valid_until':'2027-11-15',
  'revalidate_on':'Qualquer mudança de documento, versão, período, escopo, rubrica, descrição, valor, escala ou moeda; e validade.'}},
 'supporting_sources':[{'kind':'complete_annual_cvm_financial_statements','file':meta['path'],'sha256':meta['sha256'],'url':meta['source'],
  'pages':[1,29],'source_ipe':meta['ipe_document'],'selected_annual_document':d,'scope':'consolidated','period_start':'2025-01-01','period_end':'2025-12-31','scale':'MIL','currency':'REAL'}]}
s=next(s for s in run['sources'] if s['name']==d['archive'])
assert sha(ROOT/s['snapshot'])==s['sha256']
with zipfile.ZipFile(ROOT/s['snapshot']) as z:frame=match_document(read_csv_member(z,'dfp_cia_aberta_'+c['statement']+'_2025.csv'),d)
row=frame[frame.CD_CONTA.eq('6.02.08')&frame.ORDEM_EXERC.eq('ÚLTIMO')].iloc[0].to_dict()
assert review_matches(review,d,c['statement']) and validate_account_review(review['accounts']['6.02.08'],row)
after=analyze_cashflow(frame,review)
assert not after['issues'] and (after['fco'],after['capex'],after['fcf'])==(c['flow']['fco'],c['flow']['capex'],c['flow']['fcf'])
save(OUT/'rumo_guard_review.json',[review])
save(OUT/'rumo_guard_verification.json',{'cnpj':cnpj,'document':d,'before':{k:c['flow'][k] for k in ['fco','capex','fcf']},'after':{k:after[k] for k in ['fco','capex','fcf','issues']},'source':meta,'source_page':29,'screenshot':image.relative_to(ROOT).as_posix(),'screenshot_sha256':sha(image),'amount_and_scope_reconciled':True})
print(json.dumps({'cnpj':cnpj,'fcf':after['fcf'],'unchanged_components':True}))
