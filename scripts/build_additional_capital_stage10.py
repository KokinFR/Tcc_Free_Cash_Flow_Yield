"""Additive stage-10 capital proposals. Does not change registered evidence."""
from pathlib import Path
from datetime import datetime, timezone
import copy, hashlib, json, re, sys
import pypdfium2 as pdfium

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/evidencias/etapa10/capital'
PAGES=OUT/'pages';PAGES.mkdir(exist_ok=True)
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'scripts')]
from fcf.market_batch import build_evidence
from fcf.market import validate_market
from register_stage10_evidence import source_files

def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
NOW=datetime.now(timezone.utc).isoformat()
baseline=load(ROOT/'data/runs/20261115T033937_36481ffc/results.json')
companies={c['cnpj']:c for c in baseline['companies']}
annual={a['cnpj']:a for a in load(ROOT/'docs/evidencias/etapa10/coverage/source_manifest.json')}

def source(file,url,pages,role):
 p=ROOT/file;assert p.is_file(),p
 return {'file':p.relative_to(ROOT).as_posix(),'url':url,'sha256':sha(p),'bytes':p.stat().st_size,'pages':pages,'role':role}
def ann(cid,pages):
 a=annual[cid];return source(a['file'],a['url'],pages,'primary_annual_complete')
def own(seq,pages=None):
 m=next(load(p) for p in (OUT/'sources').glob('*_'+seq+'_v*.json') if not p.name.endswith('_pages.json'))
 assert m['status']=='retrieved',seq
 s=source(m['file'],m['url'],pages or list(range(1,m['pages']+1)),'primary_ipe')
 s['source_document']=m['ipe'];return s
def monthly(seq):
 m=next(p for p in (OUT/'sources').glob('*_'+seq+'_v1_pages.json'))
 return load(m)[0]['text']

events=[]
def event(cid,pages,extras,reason,judgment,limitation):
 c=companies[cid];d=c['document'];s=next(s for s in c['market']['classes'] if s['class_id']=='ON');a=ann(cid,pages)
 e={'cnpj':cid,'cvm':d['CD_CVM'],'document_id':d['ID_DOC'],'reference':d['DT_REFER'],'version':d['VERSAO'],
 'class_id':'ON','ticker':s['ticker'],'from_date':s['price_date'],'to_date':s['position_date'],'status':'verified',
 'evidence_kind':'capital_invariance','quantities':['issued','treasury'],'source':a['url'],'source_sha256':a['sha256'],
 'location':'Páginas físicas '+', '.join(map(str,pages))+' da anual, mais fontes individualizadas nos supporting_sources.',
 'reason':reason,'documentary_judgment':judgment,'scope_limitation':limitation,'supporting_sources':[a]+extras,
 'expected_position':{'position_date':s['position_date'],'issued':s['issued'],'treasury':s['treasury']},'reviewed_at':NOW,
 'method':'complete_documentary_reconciliation_scoped_to_actual_class_interval'}
 events.append(e)

event('09114805000130',[3,13,28,91,94,95,96],[own('990444')],
 'A nota24.1 identifica199.959.554ON totalmente integralizadas e a DMPL anual integral não contém emissão ou cancelamento de capital. O próprio990444v1 identifica OceanPact pelo CNPJ09.114.805/0001-30 e qualificação saldo de valores de emissão da Companhia:612.868ON no início de dezembro, somente667ON transferidas por programa de concessão no dia05/12,612.201ON no fechamento. A nota24.6 confirma612.201ON próprias e o plano na nota23 separa concessões futuras.',
 'A quantidade emitida provém da nota de capital lida com todas as mutações anuais. A janela30–31/12 da tesouraria é coberta pelo livro mensal próprio completo, que declara exclusivamente a transferência05/12. Não se transporta simplesmente a igualdade de saldos e não se confunde autorização de recompra5.998.787ON com compras realizadas. As753.700 ações recompradas mencionadas cumulativamente na nota24.6 não são atribuídas automaticamente ao exercício2025.',
 'SomenteON/OPCT3, preço30/12/2025 e posição31/12/2025. O controle das transferências por remuneração usa o próprio mensal; reconhecer despesa deRSU não implica automaticamente emissão ou entrega nessa data.')
event('82901000000127',[2,11,24,77,78,80],[own('989342')],
 'A nota21(a) discrimina327.611.110ON e o aumento monetário de300.000MIL em29/04 por capitalização de reservas, explicitamente sem emissão de novas ações; a DMPL anual integral reconcilia essa transferência. A nota21(d) reconcilia46.730+282.770=329.500ON próprias. O próprio989342v1 identifica o titular Intelbras/CNPJ82.901.000/0001-27 e declara somente compras17/12 e26/12 de11.750ON cada:306.000+11.750+11.750=329.500ON.',
 'A emissão é examinada separadamente do valor nominal do capital social; a capitalização monetária não altera a quantidade. O registro mensal próprio cobre dezembro inteiro e data ambas as compras antes30/12, sem outra operação30–31/12. A identidade decorre do nome e CNPJ do titular, embora o campo qualificação esteja vazio; não é a compra pessoal de um administrador. O saldo fecha exatamente com a nota21(d).',
 'SomenteON/INTB3,30–31/12/2025. O programa autoriza400.000ON até30/03/2026, sem implicar que esse limite tenha sido integralmente adquirido nem cobrir cotações de2026.')
event('61486650000183',[3,12,24,85],[own('989966'),own('898206',[1,2,3]),own('898226',[1,2,3])],
 'A nota22(a) declara1.255.007.048ON integralizadas e22(d)5.232.506ON próprias. A DMPL anual integral abre o único aumento1MIL por exercício de bônus. A RCA898206v1,30/04,p2, verifica404 exercícios pagos à vista, homologa404ON totalmente subscritas/integralizadas e diz que o capital passou de1.255.006.644 para1.255.007.048ON; o aviso898226v1 confirma o período01–15/04 e os mesmos títulos. O próprio989966v1 identifica Dasa/CNPJ61.486.650/0001-83, Companhia–Tesouraria e declara nenhuma operação durante todo dezembro, com5.232.506ON no início e fim.',
 'O aumento404ON já efetivado e pago em abril é separado de mera autorização até1.600.000.000ON e de eventual reforma estatutária posterior. A anual e todas as mutações reconciliam a única emissão anual, enquanto a ausência explícita de operações próprias vem do formulário mensal completo. O custo monetário79.136MIL inalterado entre anos não é usado como prova de invariância: as próprias caíram129.244ON durante2025 e a declaração mensal limita o calendário de dezembro.',
 'SomenteON/DASA3,30–31/12/2025. A homologação é corroborada por integralização paga e pela expressão passou na própria RCA, não apenas pela data de aprovação. Despesa de remuneração reconhecida na DMPL não é tratada como entrega automática em dezembro.')
dump(OUT/'temporal_additional_proposals_v2.json',{'events':events,'baseline_run':baseline['id'],'active_records_modified':False,'preserves_registered_lote1':True})

# Simultaneous primary quantities are retained as conflict; never zeroed silently.
cid='42278473000103';c=companies[cid];d=c['document'];s=c['market']['classes'][0]
a=ann(cid,[3,12,25,100,101]);o=own('990545',[1])
counter={'cnpj':cid,'cvm':d['CD_CVM'],'document_id':d['ID_DOC'],'reference':d['DT_REFER'],'version':d['VERSAO'],
 'position_date':'2025-12-31','valid_from':'2025-12-31','valid_to':'2025-12-31','class_id':'ON','kind':'ON',
 'issued':'159907282','treasury':'137','scale':'1','precision':'exact','source':o['url'],
 'location':'Mensal próprio990545v1,página física1, titular CNPJ42.278.473/0001-03, encerramento12/2025; emitidas DFP155497v1,p3 em unidades.',
 'unit_evidence':{'method':'field_bound_primary_sources_conflict_preserved','issued_source':a,'treasury_source':o,'automatic_conflict_resolution':False},
 'ingestion_mode':'documented_conflicting_primary_position','position_basis':'period_end','capital_document_id':'990545','capital_document_type':'IPE','capital_document_version':'1','source_reference':'2025-12-31',
 'reconciliation_reason':'O próprio mensal declara137ON na abertura e fechamento de dezembro e nenhuma operação; o quadroDFP declara0ON próprias. MesmoCNPJ e mesma referência: posição simultânea contraditória, sem substituição automática. A razão social antiga no campoNome mantém o mesmoCNPJ da emissora atual. Necessária retificação ou conciliação documental específica das137ON.'}
dump(OUT/'quantity_counterevidence_v2.json',{'capital':[counter],'active_records_modified':False,'preserves_registered_lote1':True})

findings=[]
for e in events:
 cid=e['cnpj'];c=companies[cid];d=c['document']
 findings.append({'cnpj':cid,'name':c['name'],'scenario':'current','cvm':d['CD_CVM'],'document_id':d['ID_DOC'],'reference':d['DT_REFER'],'version':d['VERSAO'],'baseline_run':baseline['id'],'classification':'proposed_temporal_additional_v2','status':'verified','finding':e['reason']+' '+e['documentary_judgment'],'missing_information':[],'class_intervals':c['market']['classes'],'supporting_sources':e['supporting_sources'],'reviewed_at':NOW,'stage':'10','financial_values_changed_by_annotation':False})
findings.append({'cnpj':'42278473000103','name':companies['42278473000103']['name'],'scenario':'current','cvm':companies['42278473000103']['document']['CD_CVM'],'document_id':'155497','reference':'2025-12-31','version':'1','baseline_run':baseline['id'],'classification':'simultaneous_treasury_quantity_conflict','status':'partial','finding':counter['reconciliation_reason'],'missing_information':[{'requirement':'shares','needed':'Retificação ou conciliação documental do saldo137ON próprias do mensal990545v1 frente ao0ON da composiçãoDFP155497v1 em31/12/2025; identificar eventual custódia/trânsito sem apagar a contraprova.'}],'class_intervals':companies['42278473000103']['market']['classes'],'supporting_sources':[a,o],'reviewed_at':NOW,'stage':'10','financial_values_changed_by_annotation':False})
dump(OUT/'research_updates_v2.json',{'research':findings,'baseline_run':baseline['id'],'active_records_modified':False})

checks=[]
for seq,cid,nums in [('990444','09114805000130',['612.868','667','612.201']),('989342','82901000000127',['306.000','11.750','329.500']),('989966','61486650000183',['5.232.506']),('990545','42278473000103',['137'])]:
 text=monthly(seq);formatted=cid[:2]+'.'+cid[2:5]+'.'+cid[5:8]+'/'+cid[8:12]+'-'+cid[12:]
 assert 'FORMULÁRIO INDIVIDUAL' in text and 'Em 12/2025' in text
 assert re.search(r'CPF/CNPJ:\s*'+re.escape(formatted),text) and all(n in text for n in nums)
 checks.append({'check':'own_monthly_identity_month_exact_quantities','sequence':seq,'passed':True})
assert 612868-667==612201 and 306000+11750+11750==329500 and 1255006644+404==1255007048
checks.append({'check':'oceanpact_intelbras_dasa_gross_quantity_reconciliation','passed':True})
all_sources=[s for f in findings for s in f['supporting_sources']]
checked=source_files(all_sources,OUT)
dump(OUT/'physical_sources_additional_v2_manifest.json',all_sources)
bundle=copy.deepcopy(load(ROOT/'data/market/bundle.json'));bundle.setdefault('events',[]).extend(events);sim=[]
for cid in sorted({e['cnpj'] for e in events}):
 c=companies[cid];res=validate_market(c['capital_raw'],build_evidence(bundle,c['document'],c['capital_raw']),c['document'])
 sim.append({'cnpj':cid,'checks':res['checks'],'market_cap':res['market_cap'],'issues':res['issues']});assert all(res['checks'].values()),sim[-1]
bundle.setdefault('capital',[]).append(counter)
c=companies['42278473000103'];res=validate_market(c['capital_raw'],build_evidence(bundle,c['document'],c['capital_raw']),c['document'])
assert not res['checks']['quantities'],res
conflict={'cnpj':c['cnpj'],'checks':res['checks'],'issues':res['issues'],'expected_conflict_retained':True}
dump(OUT/'verification_v2.json',{'assertions':checks,'physical_refs_verified':len(checked),'market_simulation':sim,'conflict_simulation':conflict,'scope':'source_binding_market_arithmetic_and_conflict_retention_only','active_files_modified':False})
renders=[]
for source in {json.dumps(s,sort_keys=True):s for s in all_sources}.values():
 p=ROOT/source['file'];doc=pdfium.PdfDocument(p)
 for page in source['pages']:
  assert 1<=page<=len(doc),(p,page)
  png=PAGES/(p.stem+f'_additional_v2_p{page}.png');doc[page-1].render(scale=1.5).to_pil().save(png)
  renders.append({'file':png.relative_to(ROOT).as_posix(),'sha256':sha(png),'bytes':png.stat().st_size,'source_file':source['file'],'source_sha256':source['sha256'],'physical_page':page,'renderer':'pypdfium2','source_pdf_unchanged':True})
 doc.close()
dump(PAGES/'additional_v2_manifest.json',renders)
lines=['# Capital adicional — etapa10, lote v2','','Pesquisa aditiva: os quatro eventos do lote1 e os respectivos arquivos registrados permanecem preservados. Três eventosON propostos para OceanPact, Intelbras e Dasa; nenhuma alteração em bundle, reviews ou execuções ativas. A Wiz recebe contraprova quantitativa, sem liberação de capitalização.','','## Casos e fontes','']
for f in findings:
 lines+=['### '+f['name']+' — '+f['cnpj'],'','Documento '+f['document_id']+' v'+f['version']+', referência '+f['reference']+'.','','| Classe | Emitidas | Próprias DFP | Posição | Preço BRL | Data preço |','|---|---:|---:|---|---:|---|']
 for s in f['class_intervals']:lines.append(f"| {s['class_id']}/{s['ticker']} | {s['issued']} | {s['treasury']} | {s['position_date']} | {s['price']} | {s['price_date']} |")
 lines+=['',f['finding'],'']
 for g in f['missing_information']:lines+=['Informação específica necessária: '+g['needed'],'']
 for s in f['supporting_sources']:lines.append(f"- [Fonte oficial]({s['url']}): `{s['file']}`, {s['bytes']} bytes, SHA-256 `{s['sha256']}`, páginas físicas {s['pages']}.")
 lines+=['']
lines+=['## Verificação e limites','','`verification_v2.json` guarda identificação do titular porCNPJ, mês, quantidades, conciliações de movimentos brutos e simulação independente dos três eventos. A simulação daWiz deve bloquear shares ao preservar137ON e0ON simultâneos. `pages/additional_v2_manifest.json` vincula cadaPNG ao PDF, hash e página física. A revisão visual é registrada separadamente após renderização. Não se usa API vazia, ausência de pregão31/12 ou igualdade de endpoints como prova. A prova das emitidas usa nota completa e todas as mutações anuais; as próprias usam os formulários mensais da própria emissora e datas efetivas.','','As fontes foram localizadas no índiceIPE oficialCVM e no pacote anualDFP oficial vinculado porCNPJ/CVM/referência/versão; buscasweb anteriores localizaram o aviso oficialDasa, confirmado aqui pelaCVM898206/898226. Despesas deRSU/SOP e limites de programas não são tratados como operações efetivas.']
(OUT/'RESEARCH_v2.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(json.dumps({'events':len(events),'conflicting_positions':1,'sources':len(checked),'renders':len(renders),'simulations':sim,'conflict':conflict},ensure_ascii=True))
