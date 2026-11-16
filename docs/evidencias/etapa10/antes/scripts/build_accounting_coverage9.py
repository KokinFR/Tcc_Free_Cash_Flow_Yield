"""Revisões específicas confrontadas com as DFPs anuais selecionadas.

Não registra configuração nem altera execuções. Os dados brutos permanecem.
"""
from pathlib import Path
from decimal import Decimal
from datetime import date
import json,hashlib,sys,zipfile
import pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from fcf.collection import read_csv_member
from fcf.selection import match_document
from fcf.accounting import analyze_cashflow
from fcf.reviews import validate_account_review,review_matches
OUT=ROOT/'docs/evidencias/etapa9/coverage'
BASELINE='20261115T012614_c081c348'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def save(p,o):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(o,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
run=read(ROOT/'data/runs'/BASELINE/'results.json')
companies={c['cnpj']:c for c in run['companies']}
sources={m['cnpj']:m for m in read(OUT/'source_manifest.json')}
# Este mapa registra julgamentos documentais, nunca regras por nome na aplicação.
DECISIONS={
 '00242184000104':([23,49,50],{'6.02.04':('exclude','A assunção de caixa de 587 MIL corresponde exatamente ao caixa da Termov adquirido na combinação de negócios da nota 3.1, PDF físico49–50. A compra de participação de 23.838 MIL está separada. Não é aquisição operacional. As compras de frota de 551.462 MIL e as vendas de 335.901 MIL já integram o FCO consolidado declarado de 450.645 MIL em 6.01.02.16/18; não deduzir essas compras novamente como CAPEX em 6.02. A única aquisição operacional em 6.02 é intangível de 7 MIL.')}),
 '04821041000108':([27,95],{'6.02.06':('exclude','A nota de patrimônio líquido, alínea g, define Transações de capital entre acionistas como mudanças de participação entre controladores e não controladores, sem perda de controle. O recebimento de 2.627 MIL em 6.02.06 é societário; aquisição de imobilizado/intangível tem linhas próprias na DFC. Não se infere exclusão pelo sinal do fluxo.')}),
 '06626253000151':([22,62],{'6.02.12':('exclude','A nota 9.3 concilia os 6.564 MIL da DFC consolidada com dividendos e JCP recebidos da e-Pharma, distinguindo-os de imobilizado de 214.296 MIL e intangível de 47.132 MIL em linhas próprias. A descrição genérica Investimentos do CSV não modifica a natureza comprovada de recebimento de dividendos.')}),
 '08467115000100':([11,57,83],{'6.02.04':('include','A DFC e a nota de ativos de contrato comprovam 1.250.016 MIL de desembolso de caixa em infraestrutura da distribuição de energia. A nota 11, alínea a, separa explicitamente o caixa das adições sem caixa (30.942 MIL fornecedores, 64.789 MIL obrigações, juros capitalizados e outros ajustes). A alínea b identifica postes, cabos, medidores, religadores e transformadores destinados à melhoria/expansão da rede. Usar o fluxo de caixa de 1.250.016 MIL, sem substituir por adições patrimoniais de 1.306.599 MIL nem somar ambos.')}),
 '09042817000105':([23],{'6.02.11':('exclude','Caixa e equivalentes recebidos em aquisição de controle de 12.530 MIL é caixa adquirido em combinação de negócios, separado da aquisição de imobilizado e intangível de 56.611 MIL e dos pagamentos por controladas. O próprio texto da DFC consolidada identifica sua natureza; não se deduz como aquisição operacional nem se usa o sinal positivo para inferir CAPEX zero.')}),
 '11992680000193':([25,51,53],{'6.02.10':('exclude','O pagamento de 6.000 MIL refere-se à aquisição dos 25% residuais do capital social da Uniconsult, conforme a transação relevante V e a base de consolidação, de 75% para 100%. Trata-se de participação societária de sócios minoritários, separada das compras operacionais de imobilizado/intangível na DFC.')}),
 '10760260000119':([22,60,61],{
   '6.02.01':('include','A DFC consolidada anual, em MIL, apresenta desembolso identificado de ativo imobilizado de 3.647 MIL dentro de investimento, separado do intangível e das linhas societárias. A descrição abreviada não é um saldo patrimonial. Considerar uma vez este fluxo de caixa, preservando a unidade e sem incorporar transferências ou adições sem caixa da nota.'),
   '6.02.02':('include','A DFC consolidada anual apresenta desembolso de 118.128 MIL em ativo intangível. A nota de intangível identifica os investimentos em sistemas de informática/software e distingue baixas, amortização e conversão cambial. Usar o desembolso da DFC e não a variação do saldo ou os ajustes sem caixa.')}),
 '33113309000147':([24,86,90],{'6.02.08':('exclude','O pagamento de earn out Flexdoc de 33.659 MIL é contraprestação por aquisição societária. A DFC completa o apresenta como Pagamento de obrigações por aquisição de investimentos e a base de consolidação identifica Flexdoc como controlada; os desembolsos de imobilizado 52.550 MIL e intangível 74.997 MIL são linhas independentes. Revisão vinculada à versão 3 selecionada, não reutilizada em outra versão.')}),
 '56720428000163':([23,76],{'6.02.02':('include','O aumento de intangível de 23 MIL é uma saída na DFC consolidada de investimento, separada de venda de imobilizado e aplicações financeiras. A nota14 identifica adição de 23 MIL em Tecnologia no consolidado, com amortização e câmbio em linhas separadas. A classificação usa o fluxo de caixa anual, não uma variação líquida do balanço. Revisão vinculada à versão2 selecionada.')}),
 '61856571000117':([8,30,31,33],{'6.02.03':('include','A DFC individual anual apresenta saída de caixa de 1.452.748 MIL em adições ao ativo e ativos de contrato. As notas12/13 identificam infraestrutura da concessão de distribuição de gás, obras em andamento, tubulações, máquinas/equipamentos e intangível operacional; não se trata de aplicação financeira em títulos. Utiliza-se exclusivamente o desembolso da DFC; não somar as adições patrimoniais de 1.337.217 MIL, capitalização de juros de 79.018 MIL ou transferências de 1.489.118 MIL. O direito indenizável do contrato não transforma o caixa empregado na infraestrutura em compra de instrumento financeiro de carteira.')}),
 '84683408000103':([8,31,32],{
   '6.02.01':('include','A DFC individual identifica desembolso de 23.128 MIL em Ativos Imobilizados e apresenta separadamente o recebimento na venda de imobilizado de 7.907 MIL. A nota10 confirma aquisições de 23.128 MIL em obras/imobilizado em andamento, separando baixas e depreciação. Não é fluxo líquido de compra e venda; usar o bruto desembolsado uma vez.'),
   '6.02.02':('include','A DFC individual identifica saída de 4.541 MIL em Ativos Intangíveis. A nota11 identifica sistemas aplicativos/software e concilia Aquisições4.541 MIL separadamente de amortizações1.388 MIL. Não usar a variação líquida do saldo de16.835−13.682 MIL como CAPEX.')}),
 '88610191000154':([21],{
   '6.02.01':('include','A DFC consolidada anual declara a saída identificada de 25.175 MIL em imobilizado, separada de 2.722 MIL em intangíveis e de investimentos societários declarados zero no exercício. Sua natureza está comprovada pelo contexto da DFC de caixa; não usar o saldo, depreciação ou conversão cambial das notas para substituir o desembolso.'),
   '6.02.02':('include','A DFC consolidada anual declara desembolso separado de 2.722 MIL em intangíveis. O valor é fluxo de investimento da DFC, não saldo nem amortização. Deduzir uma vez junto ao imobilizado, sem atribuir natureza econômica por sinal isolado.')})
}
proposals=[];verification=[];frames={};rendered=[]
for cnpj,(pages,decisions) in DECISIONS.items():
    c=companies[cnpj];d=c['document'];s=sources[cnpj]
    assert (s['document_id'],s['reference'],s['version'])==(d['ID_DOC'],d['DT_REFER'],d['VERSAO'])
    assert sha(ROOT/s['file'])==s['sha256'] and sha(ROOT/s['package_file'])==s['package_sha256']
    full=read(ROOT/s['pages_file'])
    assert any('2025' in p['text'] for p in full if p['page'] in pages)
    header_versions={x for p in full for x in __import__('re').findall(r'Vers.o\s*:\s*(\d+)',p['text'])}
    assert header_versions=={d['VERSAO']},('PDF_version_differs',cnpj,header_versions,d['VERSAO'])
    p={'cnpj':cnpj,'reference':d['DT_REFER'],'version':d['VERSAO'],'document_id':d['ID_DOC'],'statement':c['statement'],'accounts':{},
       'supporting_sources':[{'kind':'selected_annual_cvm_native_package','file':s['package_file'],'sha256':s['package_sha256'],
         'url':s['url'],'pdf_file':s['file'],'pdf_sha256':s['sha256'],'pages':pages,'reference':d['DT_REFER'],'version':d['VERSAO'],'scope':c['statement']}],
       'scope':'Decisão de rubricas específicas do documento anual selecionado; sem alteração de FCO bruto, sem mudança de identidade/capital/preços/eventos.'}
    for code,(decision,reason) in decisions.items():
        a=next(a for a in c['flow']['accounts'] if a['code']==code)
        p['accounts'][code]={'decision':decision,'reason':reason,'source':s['url'],'source_sha256':s['package_sha256'],'source_pdf_sha256':s['sha256'],
          'location':f"DFP {d['ID_DOC']} v{d['VERSAO']}; PDF físico "+', '.join(map(str,pages)),
          'description':a['description'],'raw_value':a['raw_value'],'scale':a['scale'],'currency':a['currency'],
          'sign':'negative' if Decimal(a['raw_value'])<0 else 'positive' if Decimal(a['raw_value'])>0 else 'zero',
          'reviewed_at':'2026-11-15','valid_until':'2027-11-15','revalidate_on':'Mudança de CNPJ, documento, versão, período, escopo, conta, descrição, valor, unidade ou moeda; e ao vencer a validade.'}
    source=next(r for r in run['sources'] if r['name']==d['archive'])
    key=(source['snapshot'],c['statement'])
    if key not in frames:
        assert sha(ROOT/source['snapshot'])==source['sha256']
        with zipfile.ZipFile(ROOT/source['snapshot']) as z:
            frames[key]=read_csv_member(z,f"dfp_cia_aberta_{c['statement']}_{d['archive'][-8:-4]}.csv")
    frame=match_document(frames[key],d)
    assert review_matches(p,d,c['statement'])
    for code,override in p['accounts'].items():
        row=frame[frame.CD_CONTA.eq(code)&frame.ORDEM_EXERC.eq('ÚLTIMO')].iloc[0].to_dict()
        assert validate_account_review(override,row),(cnpj,code)
    result=analyze_cashflow(frame,p)
    assert result['fcf'] is not None and not result['issues'],(cnpj,result['issues'])
    assert result['fco']==c['flow']['fco'],('FCO_changed',cnpj)
    csv=OUT/'fixtures'/f'{cnpj}_{c["statement"]}.csv';csv.parent.mkdir(exist_ok=True);frame.to_csv(csv,sep=';',encoding='utf-8-sig',index=False)
    verification.append({'cnpj':cnpj,'name':c['name'],'document':d,'statement':c['statement'],
      'before':{k:c['flow'][k] for k in ['fco','capex','fcf','issues']},'after':{k:result[k] for k in ['fco','capex','fcf','issues']},
      'source':s,'review_accounts':list(decisions),'fixture':csv.relative_to(ROOT).as_posix(),'fixture_sha256':sha(csv),
      'market_checks_before':c['market']['checks'],'no_automatic_market_release':True})
    proposals.append(p)
    pdf=pdfium.PdfDocument(ROOT/s['file']);selected=[]
    for n in pages:
        page=pdf[n-1];img=page.render(scale=1.5).to_pil();path=OUT/'screens'/f'{cnpj}_p{n}.png';path.parent.mkdir(exist_ok=True);img.save(path);page.close()
        selected.append({'file':path.relative_to(ROOT).as_posix(),'sha256':sha(path),'physical_page':n})
    pdf.close();rendered.append({'cnpj':cnpj,'pdf':s['file'],'pdf_sha256':s['sha256'],'pages':selected})
save(OUT/'documented_account_reviews_v2.json',proposals)
save(OUT/'review_verification_v2.json',verification)
save(OUT/'rendered_pages_v2.json',rendered)
print(json.dumps({'proposed_companies':len(proposals),'accounts':sum(len(r['accounts']) for r in proposals),'fcf_resolved':sum(r['after']['fcf'] is not None for r in verification)},ensure_ascii=True))
