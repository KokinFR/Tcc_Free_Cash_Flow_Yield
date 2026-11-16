"""Build isolated stage-10 proposals and render cited source pages, never active data."""
from pathlib import Path
from datetime import datetime, timezone
import copy, hashlib, json, re, sys, xml.etree.ElementTree as ET
import pymupdf
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/evidencias/etapa10/capital';PAGES=OUT/'pages';PAGES.mkdir(exist_ok=True)
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'scripts')]
from fcf.market_batch import build_evidence
from fcf.market import validate_market
from register_stage10_evidence import source_files
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
now=datetime.now(timezone.utc).isoformat()
baseline=load(ROOT/'data/runs/20261115T033937_36481ffc/results.json');companies={c['cnpj']:c for c in baseline['companies']}
annual={}
for stage in [9,10]:
 for a in load(ROOT/f'docs/evidencias/etapa{stage}/coverage/source_manifest.json'):annual[a['cnpj']]=a
for a in load(ROOT/'docs/evidencias/etapa9/capital/annual_manifest.json'):annual.setdefault(a['cnpj'],a)
def source(filename,url,pages,role):
 p=ROOT/filename;assert p.is_file(),p
 return {'file':p.relative_to(ROOT).as_posix(),'url':url,'sha256':sha(p),'bytes':p.stat().st_size,'pages':pages,'role':role}
def ann(cid,pages):
 a=annual[cid];return source(a['file'],a['url'],pages,'primary_annual_complete')
def own(seq,pages=None):
 m=next(load(p) for p in (OUT/'sources').glob('*_'+seq+'_v*.json') if not p.name.endswith('_pages.json'))
 assert m['status']=='retrieved',seq
 s=source(m['file'],m['url'],pages or list(range(1,m['pages']+1)),'primary_ipe')
 s['source_document']=m['ipe'];return s
def existing(filename,cid,pages,seq):
 rows=load(OUT/'primary_index.json')['rows'];r=next(r for r in rows if r['cnpj']==cid and 'numSequencia='+seq+'&' in r['Link_Download'])
 s=source(filename,r['Link_Download'],pages,'preserved_primary_ipe');s['source_document']=r;return s
events=[]
def event(cid,cls,pages,extras,reason,judgment,limitation):
 c=companies[cid];d=c['document'];s=next(s for s in c['market']['classes'] if s['class_id']==cls);a=ann(cid,pages)
 e={'cnpj':cid,'cvm':d['CD_CVM'],'document_id':d['ID_DOC'],'reference':d['DT_REFER'],'version':d['VERSAO'],
 'class_id':cls,'ticker':s['ticker'],'from_date':s['price_date'],'to_date':s['position_date'],'status':'verified',
 'evidence_kind':'capital_invariance','quantities':['issued','treasury'],'source':a['url'],'source_sha256':a['sha256'],
 'location':'Páginas físicas '+', '.join(map(str,pages))+' da anual; informes próprios e atos individualizados nos supporting_sources.',
 'reason':reason,'documentary_judgment':judgment,'scope_limitation':limitation,'supporting_sources':[a]+extras,
 'expected_position':{'position_date':s['position_date'],'issued':s['issued'],'treasury':s['treasury']},'reviewed_at':now,
 'method':'complete_documentary_reconciliation_scoped_to_actual_class_interval'}
 events.append(e)
event('02255187000108','ON',[3,12,25,130,131],[own('990180'),own('986783',[1,2,4,5]),own('986709',[1,4])],
 'A nota21 e o aviso986783v2 conciliam362.049.609+37.037.037=399.086.646ON. O próprio990180v1 identifica a emissora pelo CNPJ e declara exclusivamente bonificação de915.061ON no dia30/12, passando8.945.041 para9.860.102ON próprias. O registro cobre todo dezembro e não apresenta operação31/12. A DMPL anual integral separa a capitalização de reservas200.000MIL dos55.000 títulos entregues no ano e dos custos de custódia1MIL, conciliados na nota21.',
 'A vigência econômica em30/12 decorre do evento ex-bonificação explicitamente iniciado nesse dia e do registro próprio de bonificação no dia30, com fechamento anual exato. A inclusão operacional na posição dos acionistas02/01/2026 é preservada como data distinta; não se usa02/01 como aprovação nem se recua um aumento por subscrição futura. Os novos títulos derivam automaticamente da capitalização sem ingresso de recursos e o preço30/12 já é ex-bonificação. O demonstrativo mensal, identificado como próprio da emissora, exclui outras operações de tesouraria no intervalo.',
 'O crédito02/01/2026 não é apagado; a ponte é da base econômica pós-bonificação que o próprio registra30/12 à posição anual31/12. ApenasON/FIQE3,30–31/12/2025. A versão1 do aviso tinha fator divergente e não prevalece sobrev2, que foi lida integralmente.')
for cls in ['ON','PN']:
 event('15141799000103',cls,[2,11,25,99,100],[own('990185')],
 'Nota29 identifica117.725.000ON e235.450.000PN integralizadas. A DMPL2025 integral tem coluna capital sem emissão/cancelamento e abre somente recompraPN1.519.200 no ano, conciliando12.663.200+1.519.200=14.182.400PN. O próprio990185v1 identifica CNPJ15.141.799/0001-03, qualificação emissoraFESA3/FESA4, e afirma não realizadas operações em todo dezembro:125.000ON e14.182.400PN na abertura e no fechamento.',
 'As emitidas são sustentadas pela nota de capital completa e todas as mutações anuais; o calendário das próprias vem da declaração mensal explícita da própria emissora sem operações. Não se deduz invariância apenas da igualdade dos saldos nem da aprovação do programa de recompra. Quantidades exatas da tabela em unidades distinguem-se dos títulos em milhares da nota29.1 e dos valores monetáriosMIL.',
 'O limite autorizado3.000.000MIL e o programa3.200.000PN são autorizações, não ações emitidas/compradas. A ponte limita-se à classe individual e30–31/12/2025; não alcança o último fechamento2026.')
event('12420164000157','ON',[3,13,28,129,130],[own('989984')],
 'Nota23(a) identifica322.820.608ON; a DMPL anual integral não contém emissão/cancelamento na coluna capital. A nota23(b)(iv) apresenta7.012.300ON adquiridas e o próprio989984v1 identifica expressamente CMHospitalar/CNPJ12.420.164/0001-57 e qualificaçãoTesouraria, com declaração de nenhuma operação em todo dezembro e7.012.300ON na abertura/fechamento.',
 'A nota e a DMPL integral sustentam emitidas; a declaração mensal própria sustenta invariância da tesouraria na janela30–31/12. Os3.173MIL de remuneração reconhecida2025 não são automaticamente entregas: o próprio confirma ausência de operações em dezembro. As debêntures declaradas na mesma página são mantidas separadas e não entram nas própriasON.',
 'O encerramento do programa25/04/2025 e a igualdade do custo59.169MIL não são o fundamento exclusivo. ApenasON/VVEO3 e30–31/12/2025; nenhuma conclusão sobre2026.')
dump(OUT/'temporal_proposals.json',{'events':events,'baseline_run':baseline['id'],'active_records_modified':False})

petro=load(OUT/'native/03342704000130_itr_152784_v1.json')
xml=ET.fromstring(petro['xml_fields']['025780ITR30-09-2025v1.xml'])
assert xml.findtext('DadosEmpresa/CnpjEmpresa')=='03342704000130'
assert xml.findtext('DadosEmpresa/CodigoCvm')=='025780'
assert xml.findtext('Documento/VersaoDocumento')=='1'
petros=source(petro['file'],petro['url'],[57,59],'primary_itr_capital_scope_only')
petros['source_document']={'document_id':'152784','version':'1','type':'ITR','reference':'2025-09-30','cvm':'025780','cnpj':'03342704000130'}
cases={
 '00864214000106':('specific_treasury_ownership_unresolved',
 'A nota27.2(1),físico152, diz que42.280MIL de tributos sobre mais-valia de ações próprias foram revertidos em dezembro após alienação. Os atos981692/984507 documentam EPM/EMT/Denerge e outras investidas; não vinculam aquela reversão a um lote/titular inequívoco. O próprio990232 tem cinco páginas e todos os titulares são controladas/coligadas; nenhum quadro identifica a própria Energisa/CNPJ00.864.214/0001-06 como titular. A bonificação10% já explica emitidas e o próprio saldo829.922units, mas não exclui outra alienação com escopo ambíguo.',
 'Identificar o emissor e titular do lote associado à reversão42.280MIL e a data efetiva de alienação; se foremENGI próprias, obter quantidadesON/PN e transferência até o fechamento30/12. Se forem de investida, demonstrar essa ligação por documento, não pela semelhança com transações de dezembro.',
 [ann('00864214000106',[60,105,106,107,108,118,119,152]),own('990232'),own('981692',[1,2]),own('984507',[2,3]),own('972251',[3,4])]),
 '03342704000130':('specific_delivery_166_shares_unresolved',
 'A ITR152784v1,nota14,físicos57/59, comprova498.000ON recompradas e356.572 entregues até30/09. A anual,nota15,físico86 e plano,físico89, declara as mesmas498.000 compras mas356.738 entregas. Portanto não há compra residual no4T nos totais brutos publicados; restam166ON entregues doILP2023 (118.567 anual menos118.401 em9M), levando494.364 a494.198 próprias. Os informes967746/979520 são de conselho/diretoria e suas compras/vendas pessoais não documentam esse lote. A anual discrimina única emissão20.000ON em30/01/2025.',
 'Data efetiva de transferência das166ON residuais doILP2023 no4T2025 ou livro próprio completo de dezembro que exclua31/12 e reconcilie494.198ON. Não voltar a exigir datas de todas498.000 compras: os totais brutos anuais e9M já as situam antes do intervalo, sem usar simples igualdade de saldos finais.',
 [ann('03342704000130',[86,89]),petros,own('967746'),own('979520'),existing('docs/evidencias/etapa6/historical/consolidated_03342704000130_20251201.pdf','03342704000130',[1,2],'989964')]),
 '61351532000168':('issuance_effective_date_unresolved',
 'A ata975542v2,físico2, é de homologação do exercícioAZEV11 de04–26/09/2025 e afirma foram emitidas1ON+2PN; logo não é uma mera autorização inicial. O mesmo texto mantém a serem emitidas/passará e autorização de implementação, sem data de crédito/registro ou boletim quitado. A nota25 anual declara as quantidades finais integralizadas, sem resolver o dia dessa última emissão. A dúvida residual é de eficácia, não de magnitude:1ON+2PN continuam relevantes.',
 'Documento de liquidação, subscrição/integralização ou registro das1ON+2PN do exercício04–26/09, com eficácia até30/12, ou posição exata de30/12. Não substituir a evidência pelo simples carimbo da aprovação/homologação14/11. CNPJ61.351.532/0001-68/AZEV, distinto deAZTE.',
 [ann('61351532000168',[24,25,58]),own('975542',[1,2,3])]),
 '61584140000149':('subscription_receipts_and_effective_shares_unresolved',
 'O aviso984407,7.4,físico5, explicita recibos meramente comprobatórios até o crédito e não negociáveisB3, substituídos após liquidação operacional. O item8.1 impede homologação parcial e prevê coberturaEPM, mas não fixa a data efetiva da subscrição/crédito de todo o lote457.880.865. O aviso996389 de30/01 confirma subscrição durante22/12–21/01; não informa a fração já existente no fechamento30/12. A incorporaçãoRedePower,por sua vez,não emite novas açõesREDE,conforme ata984374,7.4.2.',
 'Identificar quantidade efetivamente subscrita/integralizada/creditada até30/12 e seu lote/titularEPM/minoritários, ou ato inequívoco de que a existência de todas457.880.865 só ocorreu depois do intervalo. Conciliar a base do preçoREDE3 jáex-direitos22/12 com os recibos não negociáveis; não multiplicar automaticamente pelo aumento integral.',
 [ann('61584140000149',[84]),own('984407',[1,3,5,6]),existing('docs/evidencias/etapa8/events/legacy_final/61584140000149_ipe_984374_v1.pdf','61584140000149',[3,4,5,6],'984374'),existing('docs/evidencias/etapa8/events/legacy_final/61584140000149_ipe_996389_v1.pdf','61584140000149',[1],'996389')]),
 '84683408000103':('preferred_treasury_purchases_dates_unresolved',
 'A composição anual separaON54.467.820/próprias0 ePN21.177.465/próprias443.193; DMPL2025 registra814MIL de próprias adquiridas, sem dias. O informe990191 de dezembro é consolidado de controladores/conselho/diretoria/fiscal; não identifica a tesouraria da emissora. Sem um próprio datado, a recompraPN real não pode ser transportada do31/12 para30/12 somente pela ausência de pregão31/12.',
 'Livro próprio ou relação datada das comprasPN que compõem443.193 até30/12 e cobertura das demais transferências no intervalo30–31/12. AON pode ter prova de emitidas/zero pela anual, mas não libera a companhia comPN pendente; compras do conselho fiscal não equivalem a compras da emissora.',
 [ann('84683408000103',[2,8,10,37,38]),existing('docs/evidencias/etapa9/coverage/monthly/84683408000103_990191_v1.pdf','84683408000103',[1,2,3,4],'990191')]),
 '88610191000154':('issuer_own_stock_movement_unresolved',
 'A composição3.064 próprias e nota20/21 com9.921.040 emitidas e9.917.976 ações usadas noEPS são consistentes. A DMPL e saldo monetário−36MIL não discriminam datas/quantidades de compras e transferências eventualmente compensadas. A retificação1033419v2 segue sendo de pessoas do conselho/diretoria e troca de escriturador; não retifica o capital próprio.',
 'Confirmação explícita de inexistência de operações próprias em dezembro ou livro com saldos e movimentos datados até30/12 de3.064ON. A constância do custo−36MIL e médiaEPS igual ao saldo final não eliminam, sozinhas, possível movimentação compensada.',
 [ann('88610191000154',[2,13,22,80,81,82]),existing('docs/evidencias/etapa9/coverage/monthly/88610191000154_1033419_v2.pdf','88610191000154',[1,2],'1033419')]),
 '61374161000130':('issuer_own_stock_movement_unresolved',
 'Nota11,physical74, informa4.900.000ON e4.900.000PN. As próprias11.890ON/3.600PN vêm da composição. O informe1057117 entregue09/06/2026 refere-se ao mês12/2025, mas seus dois quadros são de conselho/diretoria, com1.901.020ON/1.861.784PN e16.100PN pessoais; não é tesourariaBaumer.',
 'Obter próprioBaumer com posições11.890ON/3.600PN e movimentos/invariância em30–31/12, ou nota anual explícita que detalhe quantidades/datas próprias. A data de entrega09/06/2026 não transforma o informe de dezembro em capital de junho.',
 [ann('61374161000130',[3,13,74]),own('1057117')])}
findings=[]
positive={e['cnpj'] for e in events}
for cid in ['00864214000106','02255187000108','03342704000130','61351532000168','61584140000149','84683408000103','88610191000154','12420164000157','15141799000103','61374161000130']:
 c=companies[cid];d=c['document'];cl=[{k:s.get(k) for k in ['class_id','ticker','issued','treasury','position_date','price_date','price','currency']} for s in c['market']['classes']]
 if cid in positive:
  es=[e for e in events if e['cnpj']==cid];classification='proposed_temporal';finding=' '.join(dict.fromkeys(e['reason'] for e in es));needed=[];sources=[s for e in es for s in e['supporting_sources']]
 else:
  classification,finding,missing,sources=cases[cid];needed=[{'requirement':'events','needed':missing}]
 sources=list({json.dumps(s,sort_keys=True,ensure_ascii=False):s for s in sources}.values())
 findings.append({'cnpj':cid,'name':c['name'],'scenario':'current','cvm':d['CD_CVM'],'document_id':d['ID_DOC'],'reference':d['DT_REFER'],'version':d['VERSAO'],
 'baseline_run':baseline['id'],'status':'verified' if cid in positive else 'partial','classification':classification,
 'required_interval':['2025-12-30','2025-12-31'],'class_intervals':cl,'finding':finding,'missing_information':needed,'conflicts':[],
 'supporting_sources':sources,'reviewed_at':now,'stage':'10','financial_values_changed_by_annotation':False,'preserve_prior_research':True})
dump(OUT/'research_updates.json',{'research':findings,'baseline_run':baseline['id'],'active_records_modified':False})

# Executable assertions cover identity, exact movements and timestamp semantics, not just outputs.
checks=[]
for seq,cid,need in [('990180','02255187000108',['8.945.041','915.061','9.860.102']),('990185','15141799000103',['125.000','14.182.400']),('989984','12420164000157',['7.012.300'])]:
 s=own(seq);m=next(load(p) for p in (OUT/'sources').glob('*_'+seq+'_v*.json') if not p.name.endswith('_pages.json'))
 text='\n'.join(r['text'] for r in load(ROOT/m['extracted_pages']))
 assert 'FORMULÁRIO INDIVIDUAL' in text and 'Em 12/2025' in text
 assert re.search(r'CPF/CNPJ:\s*'+re.escape('.'.join([cid[:2],cid[2:5],cid[5:8]])+'/'+cid[8:12]+'-'+cid[12:]),text)
 assert all(n in text for n in need)
 checks.append({'check':'own_monthly_identity_month_quantities','sequence':seq,'passed':True})
assert 8945041+915061==9860102 and 362049609+37037037==399086646
assert 352936+498000-356572==494364 and 356738-356572==166 and 118567-118401==166 and 494364-166==494198
assert '30/12/2025' in '\n'.join(p['text'] for p in load(OUT/'sources/02255187000108_986783_v2_pages.json'))
checks.extend([{'check':'unifique_exact_bonus_and_issued_bridge','passed':True},{'check':'petroreconcavo_gross_movements_and_specific_ilp2023_residual166','passed':True},{'check':'petroreconcavo_native_xml_identity_version','passed':True}])
all_sources=[s for r in findings for s in r['supporting_sources']]
checked=source_files(all_sources,OUT)
dump(OUT/'physical_sources_manifest.json',all_sources)
bundle=copy.deepcopy(load(ROOT/'data/market/bundle.json'));bundle.setdefault('events',[]).extend(events);sim=[]
for cid in sorted(positive):
 c=companies[cid];evidence=build_evidence(bundle,c['document'],c['capital_raw']);result=validate_market(c['capital_raw'],evidence,c['document'])
 sim.append({'cnpj':cid,'checks':result['checks'],'market_cap':result['market_cap'],'issues':result['issues']})
 assert all(result['checks'].values()),sim[-1]
dump(OUT/'verification.json',{'assertions':checks,'physical_refs_verified':len(checked),'market_simulation':sim,'scope':'source_binding_and_market_arithmetic_only_not_production_or_universal_economic_certification','active_files_modified':False})
renders=[]
for s in {json.dumps(s,sort_keys=True):s for s in all_sources}.values():
 path=ROOT/s['file']
 if path.suffix.lower()!='.pdf':continue
 with pymupdf.open(path) as doc:
  for page in s['pages']:
   if not 1<=page<=len(doc):continue
   png=PAGES/(path.stem+f'_p{page}.png')
   doc[page-1].get_pixmap(matrix=pymupdf.Matrix(1.3,1.3),alpha=False).save(png)
   renders.append({'file':png.relative_to(ROOT).as_posix(),'sha256':sha(png),'bytes':png.stat().st_size,'source_file':s['file'],'source_sha256':s['sha256'],'physical_page':page,'renderer':'PyMuPDF','source_pdf_unchanged':True})
dump(PAGES/'manifest.json',list({r['file']:r for r in renders}.values()))
lines=['# Capital e eventos - etapa 10','','Base retrospectiva preservada: `'+baseline['id']+'`. Pesquisa isolada; propostas pendentes de registro central. Nenhuma execução/bundle/config foi alterada por estes scripts.','','## Conclusões propostas','','`temporal_proposals.json` contém quatro eventos para três companhias: Unifique ON, Ferbasa ON/PN e CM Hospitalar ON. Apenas a Unifique pertence às sete prioridades originais. Ferbasa/CM completam a ponte de capital das novas revisões contábeis da etapa 10; a revisão do FCF é independente.','','Os eventos abrangem cada intervalo real entre o fechamento de 30/12/2025 e a posição de 31/12/2025. Todos os preços, quantidades, classes e documentos da comparação estão em `research_updates.json`. O aviso Unifique preserva separadamente posição de direito29/12, ex-bonificação30/12 e crédito operacional02/01/2026. O próprio mensal registra a bonificação em30/12 e comprova o saldo na base econômica do preço; o crédito posterior não é omitido.','','`verification.json` registra checagens de CNPJ do titular, mês, quantidades exatas, conciliação da bonificação e resíduo166 doILP2023, XML nativo daITR, hashes físicos e simulação isolada de mercado. Essas verificações não certificam economicamente todo o ranking.','','## Casos e fontes primárias','']
for r in findings:
 lines+=['### '+r['name']+' - '+r['cnpj'],'',f"Documento selecionado: {r['document_id']} v{r['version']}, referência {r['reference']}. Estado: **{r['classification']}**.",'','| Classe/ativo | Emitidas | Próprias | Posição | Preço BRL | Pregão |','|---|---:|---:|---|---:|---|']
 for c in r['class_intervals']:lines.append(f"| {c['class_id']}/{c['ticker']} | {c['issued']} | {c['treasury']} | {c['position_date']} | {c['price']} | {c['price_date']} |")
 lines+=['',r['finding'],'']
 if r['missing_information']:lines+=['**Informação exata ainda necessária:** '+r['missing_information'][0]['needed'],'']
 for s in r['supporting_sources']:lines.append(f"- [Fonte primária]({s['url']}): `{s['file']}`, {s['bytes']} bytes, SHA-256 `{s['sha256']}`, páginas físicas {', '.join(map(str,s['pages']))}.")
 lines+=['']
lines+=['## Tentativas e limites','','`sources/*.json` preserva cada resposta/erro com URL, horário, bytes e hash. `native/*.json` contém o índice B3, a referência/versão selecionada e os XMLs/pacote obtidos. A DFP Energisa2019/91629 retornou respostas sem pacote válido nas duas rotas; não foi substituída por cópia secundária. O boletim Energisa984425 também não entregou PDF nas duas rotas. Essas falhas não sustentam invariância. A ITR PetroRecôncavo152784v1 foi obtida e vincula CNPJ/CVM/versão internamente; tem escopo exclusivo de capital e não altera o numerador anual.','','Foram consultadas buscas na web para localizar fontes oficiais Energisa, PetroRecôncavo, Unifique, Döhler, Mundial e AZEV. Fontes secundárias foram usadas somente para descoberta; as decisões usam CVM/emissores preservados. A página pública B3 sobre funcionamento31/12 confirma ausência de pregão, mas não foi usada para excluir transferências de próprias. Nenhuma consulta vazia ou ausência de split emAPI foi promovida a prova.','','## Entrega para integração','','- `temporal_proposals.json`: eventos no formato do registrador central, quatro classes/trêsCNPJs.','- `research_updates.json`: dez notas específicas, sem remover histórico; seis prioridades originais eBaumer continuam pendentes.','- `physical_sources_manifest.json` e `pages/manifest.json`: bytes, SHA-256, localizador e PNG dos recortes usados.','- `verification.json`: simulações e assertivas executadas, sem modificar produção.','- Scripts exclusivos: `scripts/collect_capital_stage10.py`, `scripts/collect_capital_native_stage10.py`, `scripts/build_capital_stage10.py`.','']
(OUT/'RESEARCH.md').write_text('\n'.join(lines),encoding='utf-8')
print(json.dumps({'events':len(events),'positive_companies':len(positive),'research_records':len(findings),'renders':len({r['file'] for r in renders}),'physical_refs':len(checked),'simulations':sim},ensure_ascii=True))
