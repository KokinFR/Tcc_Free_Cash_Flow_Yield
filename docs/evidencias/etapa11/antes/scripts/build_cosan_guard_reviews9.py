"""Exact documentary openings, preserving the historical annuals and periods."""
from pathlib import Path
from datetime import datetime,timezone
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
run=read(ROOT/'data/runs/20261115T012614_c081c348/results.json');native=read(OUT/'cosan_historical/validated_manifest.json')
gazette=[]
for n in [52,60]:
 path=OUT/f'cosan_historical/gazette/gazette_20200220_p{n}_windows.pdf'
 doc=pdfium.PdfDocument(path);page=doc[0];tp=page.get_textpage();t=tp.get_text_range();tp.close();page.close();doc.close()
 save(path.with_suffix('.json'),[{'page':1,'text':t}])
 gazette.append({'file':path.relative_to(ROOT).as_posix(),'sha256':sha(path),'extracted_pages':path.with_suffix('.json').relative_to(ROOT).as_posix(),
  'source':f'https://diariooficial.imprensaoficial.com.br/doflash/prototipo/2020/Fevereiro/20/empresarial/pdf/pg_{n:04d}.pdf',
  'publication_date':'2020-02-20','gazette_page':n,'file_saved_at':datetime.fromtimestamp(path.stat().st_mtime,timezone.utc).isoformat(),
  'collection_method':'PowerShell Invoke-WebRequest, native Windows TLS validation enabled; Python httpx failed certificate-chain construction and attempts remain separately preserved.'})
save(OUT/'cosan_historical/gazette/windows_manifest.json',gazette)
reviews=[];checks=[]
for cnpj in ['17346997000139','08887330000152']:
 c=next(c for c in run['companies'] if c['cnpj']==cnpj);d=c['document'];ns=next(s for s in native if s['cnpj']==cnpj)
 code='6.02.08' if cnpj=='17346997000139' else '6.02.07'
 a=next(a for a in c['flow']['accounts'] if a['code']==code)
 if cnpj=='17346997000139':
  s=gazette[0];page_no=1;loc='Publicação legal no Diário Oficial Empresarial de20/02/2020,página52,DFC,colunaConsolidado31/12/2019'
  t=read(ROOT/s['extracted_pages'])[0]['text']
  assert '17.346.997/0001-39' in t and 'Adições ao imobilizado e intangível' in t and '(1.943.063)' in t and '3.522.242' in t
  reason='A publicação legal própria da Cosan Logística, CNPJ17.346.997/0001-39, Diário Oficial Empresarial20/02/2020,página52, apresenta a DFC anual consolidada2019 emMIL e identifica o valor exato−1.943.063MIL como Adições ao imobilizado e intangível. FCO3.522.242MIL e totalCFI−797.879MIL conferem comDFP91019v1 selecionada, cuja identidade nativa foi validada nos campos internos doXML. Títulos1.169.671MIL,caixa restrito−31.456MIL e dividendos6.969MIL são linhas próprias. A publicação separa as aquisições semcaixa53.621MIL e novos direitos deuso2.916.632MIL; não foram adicionados aoCAPEX emcaixa. O parecer da mesma publicação,página60, é sobre o exercício2019. Não se usa o valor do release arredondado emMM, não se altera o exercício para2025 nem se extrapola a anual2025 daRumo.'
  support=[{**s,'kind':'official_statutory_publication_annual_cashflow','scope':'consolidated','period_start':'2019-01-01','period_end':'2019-12-31','scale':'MIL','currency':'REAL'},{**gazette[1],'kind':'same_publication_auditor_opinion'},ns]
 else:
  s=ns;page_no=58;loc='DFP71923v1,página física58(fólio57),nota de segmentos,colunaConsolidado2017'
  t=read(ROOT/s['extracted_pages'])[page_no-1]['text']
  assert 'Adições ao imobilizado e intangível (caixa)' in t and '2.457.458' in t and '31/12/2017' in t
  reason='A nota de segmentos na própriaDFP71923v1,página física58(fólio57),identifica Adições ao imobilizado e intangível (caixa),colunaConsolidado2017,2.457.458MIL,exatamente o valor da6.02.07. A tabela parte dos segmentos e reconcilia as controladas emconjunto/eliminações até oConsolidado; não se somam os segmentos brutos nem se confunde a colunaCosanS.A.408.489MIL ouCosanLogística2.045.390MIL com oConsolidadoCosanLimited2.457.458MIL. A DFCpadronizada separa aporte societário15.320MIL,caixa da combinação116.514MIL,títulos e dividendos,foraCAPEX. O exercício efetivo é2017,não2025. A origem foi validada peloXMLinterno da mesmaDFPv1,CNPJ/CVM/documento/data/tipo,semreaproveitar a fonte deoutraentidade.'
  support=[{**s,'kind':'selected_native_annual_segment_note','physical_pages':[10,11,58],'scope':'consolidated','period_start':'2017-01-01','period_end':'2017-12-31','scale':'MIL','currency':'REAL'}]
 assert sha(ROOT/s['file'])==s['sha256']
 review={'cnpj':cnpj,'reference':d['DT_REFER'],'version':d['VERSAO'],'document_id':d['ID_DOC'],'statement':c['statement'],
  'accounts':{code:{'decision':'include','reason':reason,'source':s['source'],'source_file':s['file'],'source_sha256':s['sha256'],'location':loc,
   'description':a['description'],'raw_value':a['raw_value'],'scale':a['scale'],'currency':a['currency'],'sign':'negative',
   'reviewed_at':'2026-11-15','valid_until':'2027-11-15','revalidate_on':'Qualquer mudança de documento,versão,referência,escopo,conta,descrição,valor,escala,moeda ou validade exige nova revisão.'}},'supporting_sources':support}
 snapshot=next(s for s in run['sources'] if s['name']==d['archive']);assert sha(ROOT/snapshot['snapshot'])==snapshot['sha256']
 with zipfile.ZipFile(ROOT/snapshot['snapshot']) as z:frame=match_document(read_csv_member(z,'dfp_cia_aberta_'+c['statement']+'_'+d['DT_REFER'][:4]+'.csv'),d)
 row=frame[frame.CD_CONTA.eq(code)&frame.ORDEM_EXERC.eq('ÚLTIMO')].iloc[0].to_dict()
 assert review_matches(review,d,c['statement']) and validate_account_review(review['accounts'][code],row)
 after=analyze_cashflow(frame,review)
 assert not after['issues'] and (after['fco'],after['capex'],after['fcf'])==(c['flow']['fco'],c['flow']['capex'],c['flow']['fcf'])
 doc=pdfium.PdfDocument(ROOT/s['file']);p=doc[page_no-1];image=OUT/f'screens/{cnpj}_historical_cash_p{page_no}.png';p.render(scale=1.6).to_pil().save(image);p.close();doc.close()
 reviews.append(review);checks.append({'cnpj':cnpj,'document':d,'before':{k:c['flow'][k] for k in ['fco','capex','fcf']},'after':{k:after[k] for k in ['fco','capex','fcf','issues']},'source':s,'source_page':page_no,'screenshot':image.relative_to(ROOT).as_posix(),'screenshot_sha256':sha(image),'unchanged_components_proved':True})
save(OUT/'cosan_guard_reviews.json',reviews);save(OUT/'cosan_guard_verification.json',checks)
print(json.dumps({'individual_historical_reviews':len(reviews),'unchanged_fcf':[r['after']['fcf'] for r in checks]}))
