"""Decisão documental: pagamentos por shopping centers físicos, não participações."""
from pathlib import Path
import sys,json,zipfile
ROOT=Path(__file__).resolve().parents[4];sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import read_json,write_json,digest
from fcf.collection import read_csv_member
from fcf.selection import match_document
from fcf.accounting import analyze_cashflow
from fcf.reviews import validate_account_review,review_matches

OUT=Path(__file__).resolve().parent
baseline=read_json(ROOT/'docs/evidencias/etapa8/baseline.json')
run=read_json(ROOT/'data/runs'/baseline['runs']['current']/'results.json')
c=next(c for c in run['companies'] if c['cnpj']=='05878397000132');d=c['document'];source=read_json(OUT/'allos_source.json')
assert d['ID_DOC']==source['document_id'] and d['VERSAO']=='1' and d['DT_REFER']=='2025-12-31'
account=next(a for a in c['flow']['accounts'] if a['code']=='6.02.02')
review={'cnpj':c['cnpj'],'reference':d['DT_REFER'],'version':d['VERSAO'],'document_id':d['ID_DOC'],'statement':c['statement'],
    'accounts':{'6.02.02':{'decision':'include','reason':'A DFC consolidada anual identifica pagamento de caixa por propriedades para investimento, separado de participação societária, alienações e aplicações financeiras. Nota2.16 comprova que são shopping centers físicos em operação/desenvolvimento mantidos para receita de aluguel, ativos operacionais de longo prazo ao custo com depreciação. Deduzir386081MIL uma vez, junto a26310MIL de imobilizado e101827MIL de intangível; não usar o CAPEX gerencial de483,3milhões, de outro escopo, nem as adições patrimoniais sem caixa.',
        'source':source['url'],'source_sha256':source['sha256'],'source_pdf_sha256':source['pdf_sha256'],
        'location':'DFP155236v1; PDF físico23 DFC padronizada, físico44 DFC completa (CVM42), físico57 nota2.16 (CVM55)',
        'description':account['description'],'raw_value':account['raw_value'],'scale':account['scale'],'currency':account['currency'],
        'sign':'negative','reviewed_at':'2026-11-14','valid_until':'2027-11-14',
        'revalidate_on':'qualquer mudança de documento, versão, rubrica, descrição, valor, escala ou moeda; no máximo na validade'}},
    'supporting_sources':[{'kind':'complete_annual_financial_statements','file':source['file'],'url':source['url'],'sha256':source['sha256'],
        'pdf_file':source['pdf_file'],'pdf_sha256':source['pdf_sha256'],'pages':[23,44,57],'reference':d['DT_REFER'],'version':d['VERSAO']}],
    'scope':'Somente a compra de propriedades físicas identificadas nesta DFP; não é classificação automática de todo investimento financeiro ou propriedade mencionada em outra conta.'}
archive=next(s for s in run['sources'] if s['name']==d['archive']);path=ROOT/archive['snapshot'];assert digest(path)==archive['sha256']
with zipfile.ZipFile(path) as z:frame=read_csv_member(z,f"dfp_cia_aberta_{c['statement']}_{d['archive'][-8:-4]}.csv")
frame=match_document(frame,d);assert not frame.empty and review_matches(review,d,c['statement'])
row=frame[frame.CD_CONTA.eq('6.02.02') & frame.ORDEM_EXERC.eq('ÚLTIMO')].iloc[0].to_dict();assert validate_account_review(review['accounts']['6.02.02'],row)
frame.to_csv(OUT/'allos_annual_dfc.csv',sep=';',index=False,encoding='utf-8-sig')
after=analyze_cashflow(frame,review)
assert (after['fco'],after['capex'],after['fcf'])==(1726228000,514218000,1212010000) and not after['issues']
write_json(OUT/'documented_account_reviews.json',[review])
write_json(OUT/'allos_review_verification.json',{'cnpj':c['cnpj'],'document':d,'source':source,'before':{k:c['flow'][k] for k in ['fco','capex','fcf','issues']},
    'after':{k:after[k] for k in ['fco','capex','fcf','issues']},'market_checks':c['market']['checks'],'market_issues':c['market']['issues'],
    'csv_sha256':digest(OUT/'allos_annual_dfc.csv'),'parent_and_descendants_double_counted':False,
    'financial_and_corporate_investments_kept_separate':True})
print(json.dumps({'cnpj':c['cnpj'],'document_id':d['ID_DOC'],'fco':after['fco'],'capex':after['capex'],'fcf':after['fcf'],'market':c['market']['checks']},ensure_ascii=True))
