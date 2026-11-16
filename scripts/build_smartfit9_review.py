"""Conciliação explícita da rubrica anual CVM com a DFC publicada pelo emissor."""
from pathlib import Path
import sys,json,zipfile,hashlib
import pandas as pd
import pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import read_json,write_json,digest
from fcf.accounting import analyze_cashflow
from fcf.reviews import review_matches
OUT=ROOT/'docs/evidencias/etapa9/smartfit'

def main():
    c=read_json(OUT/'baseline_company.json');d=c['document']
    frame=pd.read_csv(OUT/'selected_annual_dfc.csv',sep=';',dtype=str)
    row=frame[(frame.CD_CONTA=='6.02.01') & (frame.ORDEM_EXERC=='ÚLTIMO')].iloc[0].to_dict()
    source=next(s for s in read_json(OUT/'source_manifest.json') if s['file'].endswith('ri_annual_2025.pdf'))
    binding={'cnpj':c['cnpj'],'cvm':c['cvm'],'document_id':d['ID_DOC'],'reference':d['DT_REFER'],'version':d['VERSAO'],
             'statement':c['statement'],'period_start':c['flow']['period']['start'],'period_end':c['flow']['period']['end']}
    override={'decision':'components','policy':'operating_cash_assets_v1','source_outflow_sign':'negative',
        'description':row['DS_CONTA'],'raw_value':row['VL_CONTA'],'scale':row['ESCALA_MOEDA'],'currency':row['MOEDA'],
        'source':source['url'],'source_file':source['file'],'source_sha256':source['sha256'],'location':'RI anual 2025, página física 7, DFC consolidada; física 56, transações sem caixa',
        'reason':'A rubrica CVM agrega imobilizado de caixa e custos iniciais de direito de uso. A abertura anual do emissor concilia exatamente a conta original. Inclui somente imobilizado no CAPEX principal; custos iniciais ROU são preservados e excluídos pela política explícita de componentes de arrendamento. Não são pagamentos de passivo nem adições não caixa.',
        'valid_until':'2027-11-15','reviewed_at':'2026-11-15','binding':binding,
        'source_document':{'annual':True,'scope':'consolidated','cnpj':c['cnpj'],'cvm':c['cvm'],
                           'period_start':binding['period_start'],'period_end':binding['period_end'],'scale':'MIL','currency':'REAL'},
        'components':[]}
    for identifier,description,raw,nature,decision in [
        ('ppe_cash','Adições do imobilizado','-2322912','property_plant_equipment','include'),
        ('initial_rou_costs','Custos diretos iniciais de ativos de direito de uso','-41307','lease_initial_direct_cost','exclude')]:
        override['components'].append({'id':identifier,'description':description,'raw_value':raw,'scale':'MIL','currency':'REAL',
            'nature':nature,'decision':decision,'cash_effect':'cash_outflow','location':'Página física 7, coluna Consolidado 31/12/2025',
            'reason':'Desembolso de aquisição de imobilizado operacional.' if decision=='include' else 'Custos iniciais ROU são caixa, mas permanecem fora do CAPEX principal segundo política explicitada; não se deduzem os pagamentos de passivo novamente.'})
    native=ROOT/'docs/evidencias/etapa8/capital/annual/dfp_07594978000178_155246_v1.zip'
    with zipfile.ZipFile(native) as z:
        member=next(n for n in z.namelist() if n.lower().endswith('.pdf'));payload=z.read(member)
    pdfpath=OUT/'selected_cvm_155246_v1.pdf'
    if not pdfpath.exists():pdfpath.write_bytes(payload)
    pdf=pdfium.PdfDocument(payload);matches=[]
    for i in range(len(pdf)):
        page=pdf[i];content=page.get_textpage().get_text_range()
        if any(v in content for v in ['2.364.219','2.322.912','07.594.978']):
            matches.append({'physical_page':i+1,'text':content})
            if i<30:page.render(scale=1).to_pil().save(OUT/f'cvm_page_{i+1}.png')
    write_json(OUT/'cvm_binding_pages.json',matches)
    review={k:binding[k] for k in ['cnpj','document_id','reference','version','statement']}
    review.update(cvm=c['cvm'],accounts={'6.02.01':override},supporting_sources=[source,
        {'file':native.relative_to(ROOT).as_posix(),'sha256':digest(native),'url':d['LINK_DOC'],'pdf_file':pdfpath.relative_to(ROOT).as_posix(),'pdf_sha256':digest(pdfpath),'physical_pages':[m['physical_page'] for m in matches]}])
    assert review_matches(review,d,c['statement'])
    result=analyze_cashflow(frame,review)
    assert not result['issues'] and (result['fco'],result['capex'],result['fcf'])==(2092680000,2339120000,-246440000),result['issues']
    write_json(OUT/'documented_account_reviews.json',[review])
    write_json(OUT/'reference_reconciliation.json',{'cnpj':c['cnpj'],'document':d,'source_document_unchanged':True,
        'original_mixed_brl':-2364219000,'ppe_cash_brl':2322912000,'initial_rou_costs_brl':41307000,
        'intangible_cash_brl':16208000,'lease_liability_payment_brl':677625000,'rou_non_cash_additions_brl':1590214000,
        'principal_policy':'operating_cash_assets_v1','fco':result['fco'],'capex':result['capex'],'fcf':result['fcf'],
        'alternative_including_initial_rou_costs':{'capex':2380427000,'fcf':-287747000},
        'reference_is_not_economic_certification_of_other_companies':True})
    print(json.dumps({'issues':result['issues'],'fco':result['fco'],'capex':result['capex'],'fcf':result['fcf'],'native_binding_pages':len(matches)}))

if __name__=='__main__':main()
