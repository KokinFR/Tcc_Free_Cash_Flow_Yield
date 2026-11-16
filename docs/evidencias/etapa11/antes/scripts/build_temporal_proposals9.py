"""Propostas limitadas a classe/documento/intervalo; nenhuma gravação ativa."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidencias/etapa9/capital'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
run=load(ROOT/'data/runs/20261115T012614_c081c348/results.json');companies={c['cnpj']:c for c in run['companies']}
annual={r['cnpj']:r for r in load(OUT/'annual_manifest.json')}
coverage={r['cnpj']:r for r in load(ROOT/'docs/evidencias/etapa9/coverage/source_manifest.json')}
def source(cid,pages):
 a=annual.get(cid) or coverage[cid];p=ROOT/a['file']
 return {'file':a['file'],'sha256':digest(p),'url':a['url'],'pages':pages,'role':'complete_primary_annual_with_selected_document_binding'}
def extra(cid,seq,pages):
 p=next(p for p in (OUT/'sources').glob(f'{cid}_{seq}_v*.json') if not p.name.endswith('_pages.json'))
 r=load(p);assert r['status']=='retrieved'
 return {'file':r['file'],'sha256':r['sha256'],'url':r['url'],'pages':pages,'source_document':r['ipe']}
def event(cid,cls,pages,extras,reason,judgment,limitation):
 c=companies[cid];d=c['document'];s=next(s for s in c['market']['classes'] if s['class_id']==cls);src=source(cid,pages)
 return {'cnpj':cid,'cvm':d['CD_CVM'],'document_id':d['ID_DOC'],'reference':d['DT_REFER'],'version':d['VERSAO'],
  'class_id':cls,'ticker':s['ticker'],'from_date':s['price_date'],'to_date':s['position_date'],
  'status':'verified','evidence_kind':'capital_invariance','quantities':['issued','treasury'],
  'source':src['url'],'source_sha256':src['sha256'],'location':'Páginas físicas '+', '.join(map(str,pages))+' da anual e fontes complementares individualizadas.',
  'reason':reason,'documentary_judgment':judgment,'scope_limitation':limitation,
  'supporting_sources':[src]+extras,
  'expected_position':{'position_date':s['position_date'],'issued':s['issued'],'treasury':s['treasury']},
  'reviewed_at':datetime.now(timezone.utc).isoformat(),'method':'complete_documentary_reconciliation_scoped_to_actual_class_interval'}
original=[];ready=[];special=[]
original.append(event('52017473000103','ON',[2,8,18,20,61,62],[extra('52017473000103','933633',[1,2])],
 'A ata933633 de06/08/2025 registra aumento já totalmente subscrito e integralizado, passando197.585.471+141.509.308=339.094.779ON. A nota20 anual confirma esse único aumento; a nota19 data a conversão dos créditos no3ºtrimestre. DMPL2025 discrimina aumento103.302MIL e AFAC−70, sem outras alterações de ações ou tesouraria; quadro primário em unidades informa próprias0. O conjunto documental cobre30–31/12, sem usar o livro de administradores como prova da companhia.',
 'Suficiência do instrumento anual completo, com cronologia legal externa e escopo de ações efetivamente emitidas/pagas, não inferência de vigência a partir de uma aprovação. As reservas e notas restantes não mostram plano/entrega própria ou emissão adicional no exercício. O ponto exato continua o quadro anual, não se cria posição em agosto para a seleção.',
 'A DFC reporta103.302MIL de capital, enquanto a nota separa dinheiro18.376MIL e créditos84.926MIL. Não se usa essa CFF como prova de que todo o capital foi em caixa nem como fundamento único de invariância; a revisão trata somente de quantidade e vigência. A conta6.02.01 deve manter sua revisão contábil independente antes de liberar yield.'))
original.append(event('89463822000112','ON',[2,11,12,24,25,26,75,76,80,81],[extra('89463822000112','951709',[1,2,3]),extra('89463822000112','951713',[1])],
 'A nota22 anual apresenta todos os aumentos de2025, com atas anteriores ao corte (janeiro,junho,10/09 e19/09). A ata951709 comprova exercício efetivo de1.446.435opções e pagamento por créditos já ocorridos, passando45.241.259 para46.687.694ON; o aviso951713 confirma a emissão. A DMPL anual integral discrimina apenas aumento de capital5.329MIL, sem aquisição, alienação ou entrega de ações próprias; os planos são satisfeitos por novas ações. O quadro em unidades declara próprias0. Não se usa a tabelaMIL para fabricar46.687.000.',
 'O alcance da representação anual completa, sua evolução de emitidas e os atos efetivamente pagos anteriores ao intervalo, juntamente com o zero exato por classe, sustentam46.687.694ON e próprias0 em30–31/12. Não é liberação por saldo zero ou igualdade de pontas isolados. Bônus de subscrição mantidos em tesouraria na nota32 não são ações ordinárias emitidas e não são subtraídos como próprias.',
 'A CFF agrega5.329MIL; como a ata descreve pagamento por créditos, essa rubrica não é tratada como prova exclusiva de movimento de caixa. Não se antecipa exercício de2026 nem se altera o numerador anual. Revisão limitada à ON e30–31/12/2025.'))
ready.append(event('11992680000193','ON',[3,12,27,95,96,97],[extra('11992680000193','989504',[1])],
 'A nota20 discrimina284.014.325ON e a evolução da tesouraria2.690.749−1.798.882=891.867. A DMPL completa de2025 não apresenta emissão/cancelamento na coluna capital; os movimentos de ações restritas estão separados. O próprio989504, da emissora/CNPJ11.992.680/0001-93, declara891.867ON na abertura/fechamento e nenhuma operação em todo dezembro. Assim o saldo de31/12 se aplica ao fechamento30/12.',
 'A nota de capital completa e DMPL sustentam emitidas; o livro próprio mensal sustenta a tesouraria sem movimento no intervalo. A autorização de350.000.000 de ações não é emissão. A concessão de plano não é entrega de ações; a própria nota21 exige transferência efetiva para direitos de acionista.',
 'A nota95 apresenta saldos de capital2024/2025; sua igualdade não é a única prova: toda a DMPL2025 foi lida, com o próprio mensal sem operações e a evolução de quantidades. A revisão não se estende a2026.'))
ready.append(event('33113309000147','ON',[2,12,26,145,146],[extra('33113309000147','990578',[1])],
 'A DMPL integral e nota16 não têm emissão em2025; capital monetário, custos de2015 e ações exatas81.836.375 permanecem separados. O próprio990578 reconcilia3.282.920+230.000compras−136.490entregas=3.376.430ON; a última compra30/12 (30.000ON) integra o próprio fechamento30/12 e não há movimento31/12. A nota anual confirma o mesmo saldo exato.',
 'As compras e a entrega do plano têm dias individuais no livro próprio, inclusive a operação de30/12. O saldo inclui as operações do pregão usado; não é necessário exigir que o mensal tenha cessado antes do início do dia. A nota16/DMPL são a prova de emitidas, não a ausência de eventos em API.',
 'O programa de recompra é autorização; as operações reais provêm do livro. A linha de baixas anual tem apresentação de sinal deficiente, mas a conta do próprio é explícita e fecha no saldo primário. Não se usa saldo de novembro em vez do fechamento30/12.'))
for cls in ['ON','PN']:
 ready.append(event('61856571000117',cls,[2,8,9,57,58,59,65,66],[],
  'A nota23 declara expressamente que não houve movimentação da quantidade de ações nos exercícios2025/2024. A DMPL completa de2025 discrimina somente dividendos/JCP, reservas e resultado; não apresenta emissão, cancelamento, compra ou alienação própria. A CFF reconcilia2.453.412−2.963.057−629.219−418.794+31.112−6.641−3.363−1.194.010=−2.730.560MIL, sem fluxo próprio ou resíduo. O quadro em unidades comprova103.862.768ON e28.657.819preferenciais, próprias0 em ambas; não se multiplicam os103.863/28.658MIL arredondados da nota. A nota28 explicita ausência de instrumentos com potencial de conversão em ações.',
  'O documento primário anual completo, a afirmação explícita de quantidade sem movimentos e a conciliação de todas as mutações/fluxos sustentam a passagem30–31/12 por classe. A ausência de informe próprio adicional não gera revisão manual quando esse conjunto já resolve o requisito. As preferenciais são a única classeA descrita pela nota; o rótuloPN do snapshot identifica todo esse conjunto, sem rateio entre subclasses.',
  'Tesouraria zero é parte do conjunto, não liberação automática. O ajuste de197MIL por pagamento baseado em ações noFCO não é convertido em quantidade ou tratado como entrega: a nota de capital declara ausência de movimentação e a nota28 exclui instrumentos conversíveis. Não se confunde derivativo de dívida com ação própria. Capital autorizado não é emitido. Aplicação exclusiva das duas classes já identificadas e deste intervalo.'))
special.append(event('06626253000151','ON',[2,11,23,81,82,83],[extra('06626253000151','990146',[1,2]),extra('06626253000151','985843',[1,2,3]),extra('06626253000151','985813',[2,6,7,8,9]),extra('06626253000151','1005931',[1,2])],
 'A evolução completa de ações integralizadas na nota18.1 reconcilia662.673.160ON; o próprio990146 reconcilia3.968.088+1.700.000−2.610.004−4.162+11.150=3.065.072 próprias, com última compra26/12 e nenhuma operação30–31. O aumento aprovado16/12 não é automaticamente emitido nessa data: o aviso985813p7 condiciona crédito das ações à homologação;1005931 comprova homologação24/02/2026 e crédito posterior. O preço30/12 éEX-JCP/EX-direito desde26/12, sem split; não se adicionam26.225.046 ações futuras.',
 'Compatibilidade das ações ordinárias efetivamente existentes no fechamento, com os registros anuais e o livro de próprias. Direitos e recibos de subscrição são instrumentos distintos de novas ações já creditadas; esta prova não transforma aprovação16/12 em vigência nem usa capital de fevereiro num cenário histórico.',
 'Houve negociação separada de direitos/recibos no aumento privado. A revisão cobre a capitalização das ações ordinárias efetivamente emitidas, preservando a observação de instrumentos condicionais; não é estimativa de capital totalmente diluído. Root deve revisar a adequação desse escopo à metodologia antes de registrar esta proposta especial.'))
special[0]['evidence_kind']='documented_price_quantity_basis'
for name,events in [('temporal_original_proposals',original),('temporal_ready_proposals',ready),('pgmn_price_quantity_proposal',special)]:
 (OUT/(name+'.json')).write_text(json.dumps({'events':events,'baseline_run':run['id'],'active_records_modified':False},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'original_events':len(original),'ready_events':len(ready),'special_review':len(special)}))
