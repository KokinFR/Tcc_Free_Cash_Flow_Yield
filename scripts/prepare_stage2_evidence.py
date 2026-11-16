"""Materializa revisões documentais e CSVs REAIS da pesquisa da etapa 2.

Não é coletor automático de notas de PDF. Os fatos e localizadores foram revisados
nos documentos preservados; a coleta de identidades FCA é uma etapa independente.
"""
import sys,csv,zipfile,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import read_json,write_json,latest_run
from fcf.collection import read_csv_member
from fcf.selection import match_document

sources=read_json(ROOT/'docs/evidencias/etapa2/fontes_download.json')
tim='https://api.mziq.com/mzfilemanager/v2/d/4c4aa51f-1235-4aa1-8b83-adc92e8dacc3/197553f9-c229-4f09-b201-bcf48f2026d6?origin=2'
weg=sources['weg_df2025_notas_ri.pdf'];vale=sources['vale_df2025_brgaap_ri.pdf']
baseline=read_json(ROOT/'docs/evidencias/etapa2/baseline_pointer.json')
old=read_json(ROOT/'data/runs'/baseline['id']/'results.json')
companies={c['cnpj']:c for c in old['companies']}
reviews=[]
def review(company,statement,decisions):
    c=companies[company];d=c['document']
    with zipfile.ZipFile(ROOT/'data/raw'/d['archive']) as z:
        rows=match_document(read_csv_member(z,f'dfp_cia_aberta_{statement}_{d["exercise"]}.csv'),d)
    accounts={}
    for code,(decision,reason,source,location) in decisions.items():
        row=rows[(rows.CD_CONTA==code)&(~rows.ORDEM_EXERC.str.startswith('PEN'))].iloc[0]
        accounts[code]={'decision':decision,'reason':reason,'source':source,'location':location,'description':row.DS_CONTA,
           'raw_value':row.VL_CONTA,'scale':row.ESCALA_MOEDA,'currency':row.MOEDA,'sign':'negative' if float(row.VL_CONTA)<0 else 'positive' if float(row.VL_CONTA)>0 else 'zero',
           'reviewed_at':'2026-11-13','valid_until':'2027-11-13','revalidate_on':'qualquer mudança de documento, versão, conta, valor ou descrição; no máximo na validade'}
    reviews.append({'cnpj':company,'reference':d['DT_REFER'],'version':d['VERSAO'],'document_id':d['ID_DOC'],'statement':statement,'accounts':accounts})
review('33000167000101','DFC_MI_con',{'6.02.02':('exclude','Recebimento positivo de reduções em investimentos, separado de aquisições operacionais. Revisão mantida do exemplo Petrobras.',
 'https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_2025.zip','DFC_MI_con; CNPJ33000167000101, ref2025-12-31 v1 ID155122, conta6.02.02')})
review('84429695000111','DFC_MI_con',{
 '6.02.02':('include','DFC completa identifica expressamente aquisição de imobilizado, de caixa; concilia a rubrica abreviada do CSV. Não usar adições sem caixa das notas.',weg,'PDF físico18 DFC; nota12 físico36'),
 '6.02.03':('include','DFC completa identifica expressamente aquisição de intangível, separada de alienações e de combinação de negócios.',weg,'PDF físico18 DFC; nota13 físico38')})
review('02421421000111','DFC_MI_ind',{
 '6.02.14':('exclude','Fundo5G Upload Ventures Growth: ativo financeiro mensurado a valor justo por resultado, não infraestrutura operacional.',tim,'PDF físico49-50 nota12(ii), DFC físico15'),
 '6.02.04':('ambiguous','Ingresso líquido residual Outros de35.095MIL. A DFC o separa das adições operacionais, mas sua composição não foi localizada. Política conservadora mantém pendência; não atribui natureza por sinal.',tim,'PDF físico15 DFC; composição não localizada')})
review('33592510000154','DFC_MI_con',{
 '6.02.01':('exclude','Aplicações financeiras líquidas explicitadas na DFC do PDF, não aquisição operacional.',vale,'PDF físico5 DFC: Aplicações financeiras, líquido'),
 '6.02.05':('include','Investimento de caixa em imobilizado e intangível explicitado na DFC; não confundir com adições patrimoniais sem caixa.',vale,'PDF físico5 DFC: Investimentos em imobilizado e intangível'),
 '6.02.13':('exclude','Desembolsos de reparação/provisão relativos a Samarco; divulgar separadamente. Não são aquisições operacionais do período.',vale,'PDF físico5 DFC e físico72 nota26(a)'),
 '6.02.10':('ambiguous','Outras atividades de investimento líquidas605MIL: composição não localizada. Não equiparar a aplicação financeira ou CAPEX. Mantida pendência material.',vale,'PDF físico5 DFC; detalhe econômico não localizado')})
write_json(ROOT/'config/accounting_reviews.json',reviews)
write_json(ROOT/'config/statement_reviews.json',[{'cnpj':'02421421000111','reference':'2025-12-31','version':'1','document_id':'154688','scope':'ind','source':tim,
 'location':'PDF físico30 nota1.1; físico51-52 nota14; físico110 nota40; SEC DF2024 nota14(a)',
 'reason':'I-Systems é coligada49%, sem controle desde2021; Cozani incorporada2023; V8.Tech só adquirida30/01/2026. Quadro consolidado inteiramente zerado no CSV, individual reconcilia DFC do PDF. Decisão limitada à identidade154688.',
 'reviewed_at':'2026-11-13','valid_until':'2027-11-13','revalidate_on':'nova DFP/reapresentação ou evento de controle; no máximo na validade'}])

folder=ROOT/'config/market_import_2025';folder.mkdir(exist_ok=True)
def save(name,rows):
    with (folder/f'{name}.csv').open('w',encoding='utf-8',newline='') as f:
        if rows:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
positions=[];quotes=[];events=[]
facts=[('84429695000111','154872','ON',4197317998,1622025,'1','exact',sources['weg_dfp2025_ri.pdf'],'DFP físico3 capital (unidades) e notas de capital','WEGE3',48.51,sources['weg_dfp2025_ri.pdf'],'PDF físico32 tabela3: fechamento anual2025'),
 ('02421421000111','154688','ON',2392125889,3457567,'1','exact',tim,'PDF físico83 nota25(a) unidades; físico87 nota25(e) tesouraria3.458MIL arredondada, concilia CSV exato','TIMS3',21.34,tim,'PDF físico29 Mercado de Capitais, preço final2025'),
 ('33592510000154','155313','ON',4539007568,270227427,'','exact_override',vale,'PDF físico81 nota29(a): contagens exatas por classe e tesouraria','VALE3',71.96,sources['vale_ra2025.pdf'],'PDF físico10 tabela1.6 cotação de fechamento2025'),
 ('33592510000154','155313','PN',12,0,'','exact_override',vale,'PDF físico81 nota29(a):12 ações golden preferenciais, sem cotação independente','',None,'','')]
for company,doc,kind,issued,treasury,scale,precision,source,location,ticker,price,price_source,price_location in facts:
    positions.append({'cnpj':company,'document_id':doc,'reference':'2025-12-31','version':companies[company]['document']['VERSAO'],'class_id':kind if ticker else 'PNE_GOLDEN','kind':kind,
     'issued':issued,'treasury':treasury,'scale':scale,'precision':precision,'source':source,'location':location,
     'reconciliation_reason':'Nota29(a) comprova contagens exatas em unidades e12 golden PN. CSV original4539007ON/270228tesouraria/PN0 não recupera precisão por multiplicador. Preservam-se ambos; total de mercado bloqueado por classe sem preço.' if company=='33592510000154' else ''})
    if price is not None:quotes.append({'ticker':ticker,'date':'2025-12-30','price':price,'currency':'BRL','adjusted':'false','source':price_source,'location':price_location+'; data efetiva inferida do último pregão B3; sem série retroajustada'})
    if ticker:events.append({'cnpj':company,'document_id':doc,'reference':'2025-12-31','from_date':'2025-12-30','to_date':'2025-12-31','status':'verified','source':source,'location':location,
      'reason':'Revisão retrospectiva na referência: capital de31/12 conciliado ao relatório anual e preço de fechamento do mesmo exercício. Cancelamentos/recompras do exercício já refletidos na posição final; não se empregam quantidades atuais. Data30/12 inferida do calendário B3. Não é auditoria independente do livro intradiário.'})
save('capital',positions);save('quotes',quotes);save('events',events)
print('Revisões e CSVs reais gerados. Assets serão coletados separadamente do FCA CVM.')
