"""Contraprovas documentais da etapa10; mantem FCF pendente sem forcar soma."""
from pathlib import Path
from decimal import Decimal
import hashlib,json,re,sys,zipfile
import pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.collection import read_csv_member
from fcf.selection import match_document
from fcf.normalization import text
from fcf.accounting import analyze_cashflow
from fcf.reviews import validate_account_review
OUT=ROOT/'docs/evidencias/etapa10/coverage'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def save(p,o):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(o,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
companies={c['cnpj']:c for c in read(ROOT/'data/runs/20261115T033937_36481ffc/results.json')['companies']}
sources={s['cnpj']:s for s in read(OUT/'source_manifest.json')}
DECISIONS={
 '43470988000165':([22,35,55],{
  '6.02.01':('ambiguous','A DFC padronizada descreve Aquisição de Bens para o Ativo Imobilizado de 12.618 MIL positivos. A DFC integral da mesma DFP, físico 35, identifica o valor como Aquisição (baixas) de bens do ativo imobilizado e intangível, coluna Consolidado 2025. O fluxo combina aquisições e baixas; o sinal positivo e a rubrica padronizada não comprovam aquisição bruta de 12.618 MIL. Exige abertura de pagamentos de compra e recebimentos de venda, sem usar variação patrimonial ou tolerância para liberar FCF.'),
  '6.02.04':('exclude','O pagamento de 80.367 MIL rotulado Aumento dos Investimentos na DFC padronizada é identificado na DFC integral, físico 35, como Aumento (redução) de adiantamento para futuro aumento de capital em sociedades investidas. A abertura documental prova o escopo de AFAC societário, separado da aquisição/baixas de bens operacionais. A exclusão desta natureza não resolve a rubrica líquida 6.02.01.'),
  '6.02.05':('exclude','Os 1.357 MIL de Lucros Recebidos estão separados na DFC integral de 2025, físico 35, e a nota de movimentação dos investimentos, físico 55, concilia exatamente Lucros recebidos (1.357) MIL na coluna Consolidado. É distribuição de resultado de participação societária, não aquisição de ativo operacional. A linha de compras/baixas de ativos permanece pendente de abertura bruta.') }),
 '12181987000177':([23,56],{
  '6.02.02':('ambiguous','A DFC padronizada e o CSV rotulam os 8.282 MIL negativos como Partes relacionadas. A DFC integral da mesma DFP, físico 56, identifica exatamente o valor como Aquisição (baixas) de bens do ativo imobilizado e intangível, na coluna Consolidado 2025. Não é seguro excluir pelo nome Partes relacionadas; também não se pode incluir o líquido como aquisição bruta sem separar baixas e pagamentos. A revisão registra a contraprova de descrição e exige a abertura bruta, preservando valor original, moeda, escala e FCO.'),
  '6.02.06':('exclude','A linha padronizada de 11.057 MIL negativos chamada Valor recebido na venda de imobilizado corresponde, na DFC integral da mesma DFP, físico 56, a Aumento (redução) de adiantamento para futuro aumento de capital em sociedades investidas. É movimento de AFAC societário, separado das aquisições/baixas de PPE/intangível. A exclusão é sustentada pelo contexto da DFC integral e não pelo nome equivocado de venda ou pelo sinal.') }),
 '53113791000122':([25,26,53,74,75,76,78],{
  '6.02.09':('exclude','A DFC consolidada anual identifica 97.068 MIL como pagamento de obrigações por aquisição de investimentos, separado das aquisições operacionais de imobilizado e intangível. A base de consolidação e a nota de investimentos descrevem aquisições de participações em investidas, cujo pagamento não é aquisição operacional de ativos. Esta decisão por natureza não resolve o agregado 6.02.17 das operações descontinuadas.'),
  '6.02.12':('exclude','A DFC consolidada anual apresenta 60.325 MIL de investimento em fundo CVC. A nota do CV Idexo Fundo de Investimento em Participações, físico 78, define-o como Corporate Venture Capital para investir em startups, gerido por gestor independente e com a companhia como cotista majoritária. É instrumento/participação societária, não software para uso próprio; a aquisição operacional de intangível tem linha separada.'),
  '6.02.17':('ambiguous','A DFC consolidada anual padronizada, físico 26, apresenta 578.823 MIL negativos em Caixa proveniente/(utilizado) da RJ Participações e Dimensa. A nota 5, físicos 74-76, caracteriza ambas como operações descontinuadas e informa apenas resumo por atividade, com CFI agregado 240.844 MIL negativos (RJ 29 MIL e Dimensa 240.815 MIL), sem abrir o desembolso bruto operacional e sem conciliar a diferença de 337.979 MIL ao valor formal de 6.02.17. Participações é parte da denominação de uma entidade e não prova natureza societária de todos os fluxos agregados. Não excluir integralmente, não substituir pelo resumo e não usar adições patrimoniais; manter FCF pendente até abertura e conciliação documental.') })
}
proposals=[];verification=[];rendered=[];frames={}
for cnpj,(pages,decisions) in DECISIONS.items():
 c=companies[cnpj];d=c['document'];s=sources[cnpj]
 assert (s['document_id'],s['reference'],s['version'])==(d['ID_DOC'],d['DT_REFER'],d['VERSAO'])
 assert sha(ROOT/s['file'])==s['sha256'] and sha(ROOT/s['package_file'])==s['package_sha256']
 review={'cnpj':cnpj,'document_id':d['ID_DOC'],'reference':d['DT_REFER'],'version':d['VERSAO'],'statement':c['statement'],'accounts':{},
  'supporting_sources':[{'file':s['package_file'],'sha256':s['package_sha256'],'url':s['url'],'pdf_file':s['file'],'pdf_sha256':s['sha256'],'pages':pages,'scope':c['statement'],'reference':d['DT_REFER'],'version':d['VERSAO']}],
  'scope':'Revisao documental parcial: preserva FCF pendente ate abertura de misturas/fluxos liquidos; sem substituir FCO ou contas brutas.'}
 for code,(decision,reason) in decisions.items():
  a=next(a for a in c['flow']['accounts'] if a['code']==code)
  review['accounts'][code]={'decision':decision,'reason':reason,'description':a['description'],'raw_value':a['raw_value'],'scale':a['scale'],'currency':a['currency'],
   'source':s['url'],'source_sha256':s['package_sha256'],'source_pdf_sha256':s['sha256'],'location':f"DFP {d['ID_DOC']} v{d['VERSAO']}; PDF fisico "+', '.join(map(str,pages)),
   'reviewed_at':'2026-11-15','valid_until':'2027-11-15','revalidate_on':'Qualquer mudanca na identidade, documento, versao, periodo, conta, descricao, valor, moeda, escala ou contraprova.'}
 key=(d['archive'],c['statement'])
 if key not in frames:
  with zipfile.ZipFile(ROOT/'data/raw'/d['archive']) as z:frames[key]=read_csv_member(z,f"dfp_cia_aberta_{c['statement']}_{d['archive'][-8:-4]}.csv")
 frame=match_document(frames[key],d);current=frame[frame.ORDEM_EXERC.map(text).eq('ULTIMO')]
 for code,value in review['accounts'].items():assert validate_account_review(value,current[current.CD_CONTA.eq(code)].iloc[0].to_dict(),review),(cnpj,code)
 after=analyze_cashflow(frame,review);assert after['fcf'] is None and after['issues'],cnpj
 assert after['fco']==c['flow']['fco'],('raw_fco_changed',cnpj)
 fixture=OUT/'fixtures'/f'{cnpj}_{c["statement"]}.csv';fixture.parent.mkdir(exist_ok=True);frame.to_csv(fixture,sep=';',encoding='utf-8-sig',index=False)
 verification.append({'cnpj':cnpj,'name':c['name'],'before':{k:c['flow'][k] for k in ['fco','capex','fcf','issues']},'after':{k:after[k] for k in ['fco','capex','fcf','issues']},'fixture':fixture.relative_to(ROOT).as_posix(),'fixture_sha256':sha(fixture),'source':s})
 proposals.append(review);pdf=pdfium.PdfDocument(ROOT/s['file']);screens=[]
 for n in pages:
  page=pdf[n-1];path=OUT/'screens'/f'{cnpj}_p{n}.png';path.parent.mkdir(exist_ok=True);page.render(scale=1.5).to_pil().save(path);page.close()
  screens.append({'file':path.relative_to(ROOT).as_posix(),'sha256':sha(path),'physical_page':n})
 pdf.close();rendered.append({'cnpj':cnpj,'pdf':s['file'],'pdf_sha256':s['sha256'],'pages':screens})
save(OUT/'documented_pending_reviews_v1.json',proposals);save(OUT/'pending_verification_v1.json',verification);save(OUT/'pending_rendered_v1.json',rendered)
print(json.dumps({'partial_reviews':len(proposals),'accounts':sum(len(r['accounts']) for r in proposals),'kept_pending':len(verification)}))
