"""Vincula a eficácia expressa do ticker à classe comprovada no ISIN oficial."""
from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import read_json,write_json,digest
from fcf.official_identity import b3_snapshot_assets
out=ROOT/'docs/evidencias/etapa8/identity'
source=read_json(ROOT/'docs/evidencias/etapa8/accounting/independent_review/wdc_ticker_source.json')
assert digest(ROOT/source['file'])==source['sha256']
record=next(r for r in read_json(out/'manifest.json') if r['file']=='b3_detail_25895.json')
assert digest(out/record['file'])==record['sha256']
assets=b3_snapshot_assets(read_json(out/record['file']),{'cnpj':'05917486000140','cvm':'025895'},record['url'],record['sha256'],record['collected_at'],'https://sistemaswebb3-listados.b3.com.br/listedCompaniesPage/main/21610/B3SA/corporate-actions?language=pt-BR')
base=next(r for r in assets if r['ticker']=='WDCN3');assert base['class_id']=='ON'
review={'review_id':'cvm_949490_v1_explicit_ticker_effective','review_type':'ticker_change','cnpj':base['cnpj'],
    'cvm':base['cvm'],'class_id':base['class_id'],'kind':base['kind'],'new_ticker':'WDCN3',
    'scope_from':'2025-10-01','scope_to':base['valid_to'],'effective_date':'2025-10-01',
    'disclosure_date':'2025-09-18','approval_date':None,'effect_basis':'explicit_official_effective_date',
    'source':source['url'],'sha256':source['sha256'],'source_document_id':'949490','source_version':'1',
    'location':'Fato relevante CVM IPE949490v1, página física1 (português),2 (inglês); CNPJ/CVM no cabeçalho e eficácia expressa no primeiro parágrafo.',
    'reason':'O comunicado18/09/2025 informa WDCN3 em substituição aLVTC3 desde o pregão01/10/2025 inclusive. Divulgação não é usada como eficácia. A espécie ON provém do ISINBRWDCNACNOR2 no cadastro oficial B3, não do sufixo. O cadastro atual corrobora a permanência do código até a coleta; não fornece quantidades nem permite retroagir antes da data expressa.',
    'supporting_sources':[{'file':source['file'],'sha256':source['sha256'],'pages':[1,2]},
                          {'file':str((out/record['file']).relative_to(ROOT)),'sha256':record['sha256']}],
    'periods':[{'ticker':'WDCN3','valid_from':'2025-10-01','valid_to':base['valid_to']}],
    'old_ticker_period_not_inferred':True,'quantity_evidence':False}
write_json(out/'wdc_ticker_cvm_manifest.json',source);write_json(out/'wdc_explicit_period_review.json',review)
print(json.dumps({'review':review['review_id'],'valid_from':review['effective_date'],'valid_to':review['scope_to']}))
