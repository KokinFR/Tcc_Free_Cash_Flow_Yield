"""Additive CPFL proposal and Cedro effective-issuance finding, without active edits."""
from pathlib import Path
from datetime import datetime,timezone
import copy,hashlib,json,sys
import pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidencias/etapa10/capital'
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'scripts')]
from fcf.market_batch import build_evidence
from fcf.market import validate_market
from register_stage10_evidence import source_files
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
now=datetime.now(timezone.utc).isoformat()
base=load(ROOT/'data/runs/20261115T033937_36481ffc/results.json');companies={c['cnpj']:c for c in base['companies']}
annual={a['cnpj']:a for a in load(ROOT/'docs/evidencias/etapa10/coverage/source_manifest.json')}
def source(file,url,pages,role):
 p=ROOT/file;return {'file':file,'url':url,'pages':pages,'role':role,'sha256':sha(p),'bytes':p.stat().st_size}
def ann(cid,pages):
 a=annual[cid];return source(a['file'],a['url'],pages,'primary_annual_complete')
def own(seq,pages):
 m=next(load(p) for p in (OUT/'sources').glob('*_'+seq+'_v*.json') if not p.name.endswith('_pages.json'))
 assert m['status']=='retrieved'
 s=source(m['file'],m['url'],pages,'primary_ipe');s['source_document']=m['ipe'];return s
cid='02429144000193';c=companies[cid];d=c['document'];s=c['market']['classes'][0]
reason='A composição em unidades fixa1.152.254.440ON e0 próprias. A nota24.1,físico121, afirma que a Companhia historicamente não vem adquirindo próprias no mercado. A DMPL2025 integral individual12 e consolidada26 não contém emissão, cancelamento ou aquisição/alienação própria: as transações são dividendos e a redução de capital1.122MIL é exclusiva dos não controladores, não da emissora. A DFC de financiamento da controladora,p11, abre o total−3.209.618MIL integralmente como dividendos/JCP pagos, sem outra entrada/saída de financiamento. A nota23,p120, especifica oILP em recursos financeiros/múltiplos salariais, corroborado pela remuneração exclusivamente curta/pós-emprego/outros benefícios longos na nota31,p127. A participação por classe,p139, reconcilia o total exato sem próprias em2025/2024.'
judgment='A leitura conjunta do conjunto anual completo oferece evidência afirmativa sobre a inexistência de aquisições próprias, seus canais de remuneração em caixa e a abertura de todas as mutações/fluxos de financiamento; não se usa somente o zero final ou igualdade dos saldos. A nota13.6,p95, trata da conversão deON emPN e aporte de dezembro na investida CPFLTransmissão, não de novas açõesCPFE. A coluna acionária suplementar139 é corroborante e não substitui o quadro de composição3 e a DMPL. O mensal990206 contém controladores, administradores e controladas, sem titular próprio, e não foi usado como confirmação de tesouraria.'
a=ann(cid,[3,11,12,26,95,120,121,127,139]);extras=[own('990206',[1,4,9,14])]
event={'cnpj':cid,'cvm':d['CD_CVM'],'document_id':d['ID_DOC'],'reference':d['DT_REFER'],'version':d['VERSAO'],'class_id':'ON','ticker':s['ticker'],'from_date':s['price_date'],'to_date':s['position_date'],'status':'verified','evidence_kind':'capital_invariance','quantities':['issued','treasury'],'source':a['url'],'source_sha256':a['sha256'],'location':'Anual155108v1,páginas físicas3,11,12,26,95,120,121,127,139; próprio990206 analisado como contraprova de escopo, não como livro de tesouraria.','reason':reason,'documentary_judgment':judgment,'scope_limitation':'SomenteCPFE3/ON,30–31/12/2025. Não se estende à cotação2026; a nota histórica é julgada dentro do conjunto anual integral. Não afirma inexistência genérica de eventos pela ausência de registros emAPI.','supporting_sources':[a]+extras,'expected_position':{'position_date':s['position_date'],'issued':s['issued'],'treasury':s['treasury']},'reviewed_at':now,'method':'complete_primary_annual_capital_treasury_cashflow_and_compensation_reconciliation'}
dump(OUT/'temporal_followup_proposals_v3.json',{'events':[event],'baseline_run':base['id'],'active_records_modified':False,'registered_lotes_unchanged':True})
def note(cid,status,classification,finding,gaps,sources):
 c=companies[cid];d=c['document']
 return {'cnpj':cid,'name':c['name'],'cvm':d['CD_CVM'],'document_id':d['ID_DOC'],'reference':d['DT_REFER'],'version':d['VERSAO'],'scenario':'current','status':status,'classification':classification,'finding':finding,'missing_information':gaps,'class_intervals':c['market']['classes'],'supporting_sources':sources,'reviewed_at':now,'stage':'10','financial_values_changed_by_annotation':False}
findings=[note(cid,'verified','proposed_temporal_followup_v3',reason+' '+judgment,[],[a]+extras)]
cedros=[ann('17245234000100',[2,11,12,55,56,57,72]),own('962891',[1,2,3,5,6]),own('975839',[1,2,7,8,12,13]),own('990382',[1,2])]
findings.append(note('17245234000100','partial','issued_effective_but_own_stock_interval_unresolved',
 'A emissão11.167PN não está mais pendente apenas de data de aprovação: a ata962891v3,30/09,p5–6, declara capital todo realizado e nova estrutura5.707.104ON/4.304.063PN; comunicado975839v1,p1, informa averbaçãoJUCEMG em22/10/2025,nº13128389,protocolo256792682 de16/10 e publicação30/10. Nota16 anual55–57 registra a incorporação e nota26p72 concilia4.292.896+11.167=4.304.063PN. O conjunto situa a emissão integralizada antes de30/12. As quotas daMineração eCedroServiços incorporadas não geraram emissão adicional nem próprias herdadas. Resta a ponte de próprias: a composição0ON/0PN e a DMPL/DFC integral sem operações próprias não são acompanhadas de declaração explícita sem operações ou livro próprio; mensal990382 é pessoal de controlador/conselho, não da emissora.',
 [{'requirement':'events','needed':'Declaração própriaCedro de inexistência de aquisições/transferências/cancelamentos em30–31/12/2025 ou livro próprio de dezembro porON/PN. Não voltar a pedir a data das11.167PN: a ata integralizada e a averbação22/10 já a situam antes do intervalo.'}],cedros))
dump(OUT/'research_updates_v3.json',{'research':findings,'active_records_modified':False})
all_sources=[s for n in findings for s in n['supporting_sources']];checked=source_files(all_sources,OUT)
dump(OUT/'physical_sources_followup_v3_manifest.json',all_sources)
pages=load(ROOT/annual['02429144000193']['pages_file'])
assert '1.152.254.440' in pages[2]['text'] and 'não vem adquirindo suas próprias ações' in pages[120]['text']
assert 'recursos \r\nfinanceiros' in pages[119]['text']
assert '6.03.08 Dividendo e juros sobre o capital próprio pagos -3.209.618' in pages[10]['text']
assert 4292896+11167==4304063
bundle=copy.deepcopy(load(ROOT/'data/market/bundle.json'));bundle.setdefault('events',[]).append(event)
res=validate_market(c['capital_raw'],build_evidence(bundle,c['document'],c['capital_raw']),c['document']);assert all(res['checks'].values()),res
dump(OUT/'verification_v3.json',{'assertions':[{'check':'cpfl_identity_explicit_own_nonacquisition_cash_ilp_and_full_financing_reconciliation','passed':True},{'check':'cedro11167pn_effective_before_interval','passed':True}],'physical_refs_verified':len(checked),'market_simulation':{'cnpj':cid,'checks':res['checks'],'market_cap':res['market_cap'],'issues':res['issues']},'active_files_modified':False,'scope':'Bound_documentary_conclusions_and_isolated_market_simulation_only'})
renders=[]
for s in {json.dumps(s,sort_keys=True):s for s in all_sources}.values():
 p=ROOT/s['file'];doc=pdfium.PdfDocument(p)
 for page in s['pages']:
  png=OUT/'pages'/(p.stem+f'_followup_v3_p{page}.png');doc[page-1].render(scale=1.5).to_pil().save(png)
  renders.append({'file':png.relative_to(ROOT).as_posix(),'sha256':sha(png),'bytes':png.stat().st_size,'source_file':s['file'],'source_sha256':s['sha256'],'physical_page':page,'renderer':'pypdfium2'})
 doc.close()
dump(OUT/'pages/followup_v3_manifest.json',renders)
lines=['# Capital — etapa10, complemento v3','','Um eventoCPFL proposto; Cedro tem emissão efetiva resolvida mas próprias ainda sem ponte. Os lotes anteriores não foram sobrescritos. Nenhuma mutaçãoativa.','']
for n in findings:
 lines+=['## '+n['name']+' — '+n['cnpj'],'','Documento'+n['document_id']+'v'+n['version']+',referência'+n['reference']+'.','',n['finding'],'','| Classe | Emitidas | Próprias | Posição | PreçoBRL | Pregão |','|---|---:|---:|---|---:|---|']
 for s in n['class_intervals']:lines.append(f"| {s['class_id']}/{s['ticker']} | {s['issued']} | {s['treasury']} | {s['position_date']} | {s['price']} | {s['price_date']} |")
 for g in n['missing_information']:lines+=['','Informação específica necessária: '+g['needed']]
 lines+=['']
 for s in n['supporting_sources']:lines.append(f"- [Fonte oficial]({s['url']}): `{s['file']}`, {s['bytes']}bytes,SHA-256`{s['sha256']}`, páginas físicas{s['pages']}.")
 lines+=['']
lines+=['## Tentativas','','AtaCedro952448v1 devolveu duas respostas semPDF; versões2/3 foram preservadas e a v3 fornece a ata completa. O acesso direto ao comunicadoCedro com nomeIncorporacao-ata-averbada-Anexo-E.pdf falhou por validaçãoTLS; não foi aceita conexão sem verificação. O equivalente oficialCVM975839v1 foi obtido integralmente,13páginas. Buscaweb só localizou a fonte; a decisão usa oPDFCVM preservado. O comunicado951518 de25/09 trata de republicação do manual/votos e não foi confundido com a emissão concluída.','','## Cobertura das nove novas revisões contábeis','','Propostas de capital: FerbasaON/PN eCMHospitalarON no lote1; OceanPact/Intelbras/DasaON no v2; CPFLON nestev3. Baumer ainda necessita próprio porclasse11.890ON/3.600PN; Cedro própria/invariânciaON/PN apesar da emissão anterior já provada; Wiz exige conciliar137ON mensais versus0DFP. Nenhuma das três pendências é suprida por informe pessoal de administrador. Numerador/FCF continua responsabilidade da revisão contábil independente.']
(OUT/'RESEARCH_v3.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
dump(OUT/'direct_source_attempt_v3.json',{'url':'https://cedro.com.br/wp-content/uploads/2025/11/Comunicado-ao-Mercado-2025-11-30-Incorporacao-ata-averbada-Anexo-E.pdf','error':'SSL CERTIFICATE_VERIFY_FAILED: unable to get local issuer certificate','verified_transport_bypassed':False,'fallback_primary_cvm_sequence':'975839','collected_at':now})
print(json.dumps({'events':1,'cedro_partial':True,'renders':len(renders),'simulation':{'checks':res['checks'],'market_cap':res['market_cap']}},ensure_ascii=True))
