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
OUT=ROOT/'docs/evidencias/etapa10/coverage'
BASELINE='20261115T033937_36481ffc'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def save(p,o):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(o,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
run=read(ROOT/'data/runs'/BASELINE/'results.json')
companies={c['cnpj']:c for c in run['companies']}
sources={m['cnpj']:m for m in read(OUT/'source_manifest.json')}
# Este mapa registra julgamentos documentais, nunca regras por nome na aplicação.
DECISIONS={
 '15141799000103':([16,23,24,61,73,86,106],{'6.02.02':('include','A DFC consolidada anual apresenta desembolso de 68.265 MIL em Ativo Biológico. A nota 18 identifica esse mesmo valor como Plantios e manutenção das florestas destinadas ao biorredutor usado na produção de ferroligas. A nota 6.4, físico 61, informa ciclo aproximado de sete anos; o BPA consolidado, físico 16, classifica as florestas no não circulante. Inclui-se a formação de outro ativo operacional de longo prazo; não se denomina a floresta planta portadora e não se estende a compra de produto biológico circulante ou estoque. A nota 6.3 separa madeira já colhida transferida a estoque, e a nota 37 discrimina transações sem caixa. Exaustão 78.397 MIL, variação de valor justo 143.401 MIL e baixas 76 MIL estão separados e não são adicionados ao caixa. Usar uma vez 68.265 MIL da DFC, junto ao imobilizado 231.851 MIL; não substituir o desembolso pela variação patrimonial nem pelo valor justo.') }),
 '61374161000130':([23,66,71],{'6.02.02':('exclude','A DFC consolidada declara 8.291 MIL em Aquisição Investimentos Permanentes, em linha separada da compra de imobilizados 12.874 MIL. A política 2.6 define investimentos como participações societárias avaliadas por equivalência; a nota 7 enumera as participações em investidas, enquanto a nota 8 apresenta o imobilizado separadamente. A fonte comprova o escopo societário desta rubrica; não converter a aquisição permanente em CAPEX de máquinas pelo nome investimento nem usar a diferença dos saldos de participações como caixa.') }),
 '12420164000157':([25,26,92,93,94,99,104],{'6.02.01':('exclude','A DFC consolidada anual declara aquisição de investimentos líquida de caixa 14.209 MIL, separada dos desembolsos 45.494 MIL de imobilizado e 105.823 MIL de intangível. A nota 12 define investimentos como participações societárias em controladas/coligadas e apresenta sua composição; a nota 14(b) identifica goodwill como contraprestação de aquisição de negócios. A revisão se restringe à natureza societária de 6.02.01, sem confundir o preço líquido de participações com compras de ativos operacionais, sem tomar aquisições patrimoniais/mais-valias sem caixa como CAPEX e sem alterar o FCO bruto.') })
}
DECISIONS.update({
 '17245234000100':([10,11,31,33,34],{'6.02.08':('exclude','A DFC individual anual apresenta 169 MIL de caixa proveniente de incorporação, separado da aquisição de imobilizado e intangível de 20.642 MIL. A nota da incorporação em 30/09/2025, físico 34, identifica exatamente 169 MIL de caixa e equivalentes de caixa da Santo Antonio no acervo incorporado, com zero da Cedro Serviços. É entrada de caixa incorporado em reorganização societária; não é compra de ativos operacionais. Não somar o imobilizado incorporado 191.226 MIL, direito de uso 3.290 MIL ou intangível 38 MIL ao CAPEX de caixa.') }),
 '82901000000127':([22,23,62],{'6.02.04':('exclude','A DFC consolidada declara 1.551 MIL em aquisição ou perdas em investimentos, separada das aquisições de imobilizado 63.885 MIL e intangível 36.264 MIL. A nota 11 identifica os Outros investimentos consolidados como cotas no FIP Sul Inovação e participação de 4,99% na Gruvi Tecnologias. Os saldos totais consolidados são 7.400 MIL em 2025 e 5.849 MIL em 2024; não são valores individuais atribuídos ao FIP e à Gruvi. Estes são instrumentos e participações societárias, não software comprado para uso próprio. A natureza desta rubrica é comprovada pela composição documental. Não usar a variação patrimonial como novo pagamento ou deduzir os 1.551 MIL como aquisição operacional.') }),
 '61486650000183':([23,36,41,42,45,46],{
  '6.02.15':('exclude','A DFC consolidada apresenta 93.498 MIL como desconsolidação de caixa da Ímpar, separada das compras de imobilizado 270.396 MIL e intangível 19.901 MIL. O balanço da Ímpar em 01/04/2025, utilizado para sua desconsolidação e reproduzido na nota 2, físico 42, confirma exatamente 93.498 MIL de caixa e equivalentes. É retirada do caixa da investida do perímetro consolidado decorrente do acordo de associação, não desembolso de aquisição de ativo operacional.'),
  '6.02.16':('exclude','A DFC consolidada anual identifica expressamente 40.302 MIL de desconsolidação de caixa e equivalentes da Maipu. A nota 2(e), físico 45, documenta a venda da operação de diagnósticos na Argentina em 30/09/2025. O objeto desta rubrica é caixa que deixou o perímetro consolidado, separado das aquisições de imobilizado/intangível declaradas em linhas próprias. A revisão se limita à natureza explícita de retirada de caixa por desconsolidação; não presume que o sinal negativo indique compra operacional ou mistura pagamentos com o preço de venda.'),
  '6.02.17':('exclude','A DFC consolidada anual identifica expressamente 13.402 MIL de desconsolidação de caixa e equivalentes da Mantris. A nota 2(f), físico 46, documenta a alienação das quotas e ações da controlada em 30/09/2025. É caixa da investida retirado da consolidação, separado do preço de venda recebido e dos desembolsos em PPE/intangível; não é CAPEX de aquisição operacional.'),
  '6.02.18':('exclude','A DFC consolidada anual identifica expressamente 23.216 MIL de desconsolidação de caixa e equivalentes do Hospital São Domingos. A nota de alienação, físicos 36 e 46, documenta a venda de quotas do Hospital São Domingos, Neuro Imagens e São Domingos RE em 30/12/2025. O caixa retirado do perímetro consolidado está separado do recebimento por venda e das aquisições de imobilizado/intangível; não deduzir como aquisição operacional.') })
})
DECISIONS.update({
 '09114805000130':([26,27,75,76],{
  '6.02.08':('exclude','Os 411 MIL de Caixa recebido na aquisição de investimento na DFC consolidada conferem exatamente com o caixa e equivalentes da Aiuká no balanço a valor justo da combinação de negócios, nota 12.2, físico 76. É caixa adquirido na compra de controle; não aquisição operacional e não compensação dos 480.119 MIL de aquisição de ativos fixos separados em 6.02.07.'),
  '6.02.10':('exclude','A nota 12.2, físico 75, vincula os 5.890 MIL de aquisição de investimentos da DFC à primeira parcela paga em 02/01/2025 pela compra de 95% do capital social da Aiuká. A parcela de 950 MIL a pagar em 2027 é separada e não foi confundida com pagamento em 2025. É aquisição societária, distinta dos 480.119 MIL de ativos fixos pagos na DFC. O imobilizado, intangível e goodwill incorporados na alocação do preço não são somados como compras operacionais de caixa.') }),
 '42278473000103':([21,22,23,24,58,59,60,84],{
  '6.02.06':('exclude','A DFC consolidada anual apresenta 2.969 MIL em Aquisições - Pagamento de Principal (Líquido de Caixa Inicial), separada da compra de imobilizado 2.044 MIL e intangível 17.265 MIL. A nota 13, físico 84, identifica os investimentos em empresas controladas, coligadas e controle conjunto; a política anexa à DFC, físico 60, relaciona os pagamentos de aquisições e seus financiamentos às obrigações pela compra de investidas. A revisão classifica a aquisição societária fora do CAPEX operacional, sem transformar o preço líquido de caixa adquirido em compra de ativos operacionais ou antecipar o saldo de obrigações ainda não pago.'),
  '6.02.11':('exclude','A DFC consolidada declara entrada de 615 MIL de Transações de Capital, também identificada na DMPL de 2025. A nota III à DMPL, físico 58, atribui exatamente essa transação à saída do sócio não controlador da Conseg BSB em novembro de 2025 por rescisão contratual, sem alteração do controle. É transação entre acionistas registrada no patrimônio líquido, não aquisição de PPE/intangível ou receita de sua alienação. A decisão usa a transação e o escopo documentados, não o sinal positivo isolado.') })
})
DECISIONS.update({
 '02429144000193':([24,25,62,70,71,99,136],{
  '6.02.01':('exclude','A DFC consolidada anual identifica 44.377 MIL de redução ou aumento de capital em investidas, separado das aquisições de imobilizado, intangível e ativo contratual. A DFC integral no físico 62 confirma esta mesma linha na coluna consolidada 2025, enquanto o aumento de capital em investidas da controladora tem valor e coluna distintos. A natureza é movimento de participação societária, não compra de ativo operacional; preservar o recebimento sem compensar o CAPEX bruto.'),
  '6.02.03':('include','A DFC consolidada anual declara 4.963.868 MIL de desembolso em Adições de ativo contratual. As políticas 3.2, físicos 70-71, e nota 15, físico 99, identificam estes ativos como infraestrutura em construção e melhorias das concessões de distribuição e transmissão de energia; não títulos de carteira. A nota 15 apresenta adições patrimoniais consolidadas de 5.990.727 MIL, além de transferências, remuneração e amortização, enquanto a nota 35, físico 136, separa transações sem caixa. Usar somente o fluxo de investimento da DFC 4.963.868 MIL, sem substituir pelas adições patrimoniais nem adicionar os 757.746 MIL de infraestrutura de transmissão já incorporados ao FCO em sua linha própria na DFC integral.') })
})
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
save(OUT/'documented_account_reviews_v5.json',proposals)
save(OUT/'review_verification_v5.json',verification)
save(OUT/'rendered_pages_v5.json',rendered)
print(json.dumps({'proposed_companies':len(proposals),'accounts':sum(len(r['accounts']) for r in proposals),'fcf_resolved':sum(r['after']['fcf'] is not None for r in verification)},ensure_ascii=True))
