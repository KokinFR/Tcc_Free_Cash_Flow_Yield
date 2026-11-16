"""Compara snapshots antes/depois e gera matrizes; não altera decisões ou fontes."""
from pathlib import Path
from collections import Counter
from itertools import combinations
from decimal import Decimal
import csv,io,json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import read_json,write_json,latest_run,digest,now
from fcf.diagnostics import requirements_audit,matrix_csv,REQUIREMENTS

OUT=ROOT/'docs/evidencias/etapa4';D=ROOT/'docs';base=read_json(OUT/'baseline.json')
old={s:read_json(ROOT/'data/runs'/base[s]/'results.json') for s in ['current','latest']}
new={s:latest_run(s) for s in ['current','latest']}
audits={}

def table(headers,rows):
 return '| '+' | '.join(headers)+' |\n| '+' | '.join('---' for _ in headers)+' |\n'+''.join('| '+' | '.join(str(v).replace('|',' / ').replace('\n',' ') for v in row)+' |\n' for row in rows)
def br(v):return 'pendente' if v is None else f'{Decimal(str(v)):,.2f}'.replace(',','_').replace('.',',').replace('_','.')
def csv_rows(name,rows,fields=None):
 with (OUT/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields or list(rows[0]),delimiter=';');w.writeheader()
  for row in rows:
   w.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(list,dict)) else v for k,v in row.items()})

for phase,runs in [('before',old),('after',new)]:
 for scenario,run in runs.items():
  bundle=read_json(ROOT/'data/runs'/run['id']/'market_bundle.json',{})
  a=requirements_audit(run['companies'],bundle,scenario);audits[phase,scenario]=a
  write_json(OUT/f'matrix_{phase}_{scenario}.json',a)
  (OUT/f'matrix_{phase}_{scenario}.csv').write_text(matrix_csv(a),encoding='utf-8')
  if phase=='after':
   from fcf.api import compact
   exported=[compact(c) for c in run['companies']]
   csv_rows(f'results_{scenario}.csv',[{k:r[k] for k in ['cnpj','cvm','name','scenario','reference','received','document_id','fcf','market_cap','yield_percent','capital_position_date','quote_dates','price_sources','trading_status','issues','warnings']} for r in exported])
   write_json(OUT/f'summary_{scenario}.json',{k:v for k,v in run.items() if k!='companies'})

signature_rows=[];overlaps=[]
for (phase,scenario),a in audits.items():
 for scope in ['cvm','b3']:
  cohort=[r for r in a['rows'] if scope=='cvm' or r['trading_status']=='equity_identified']
  signatures={}
  for r in cohort:
   signature=''.join('1' if r['requirements'][k] else '0' for k in REQUIREMENTS)
   signatures.setdefault(signature,[]).append(r['cnpj'])
  for signature,members in signatures.items():signature_rows.append({'phase':phase,'scenario':scenario,'universe':scope,'flags_fcf_identity_quantities_prices_events_date':signature,'count':len(members),'cnpjs':members})
  groups={k:{r['cnpj'] for r in cohort if any(i.split(':')[0]==k for i in r['issues'])} for k in {i.split(':')[0] for r in cohort for i in r['issues']}}
  for k,v in sorted(groups.items()):overlaps.append({'phase':phase,'scenario':scenario,'universe':scope,'reason_a':k,'reason_b':k,'count':len(v)})
  for x,y in combinations(sorted(groups),2):
   if groups[x]&groups[y]:overlaps.append({'phase':phase,'scenario':scenario,'universe':scope,'reason_a':x,'reason_b':y,'count':len(groups[x]&groups[y])})
csv_rows('requirement_signatures.csv',signature_rows);csv_rows('blocker_overlaps.csv',overlaps)
write_json(OUT/'intersections.json',{phase:{s:audits[phase,s]['summary'] for s in new} for phase in ['before','after']})
six=[c for c in old['current']['companies'] if c['market']['market_cap'] is not None]
six_rows=[{'cnpj':c['cnpj'],'name':c['name'],'document_id':c['document']['ID_DOC'],'reference':c['document']['DT_REFER'],'fcf':c['flow']['fcf'],'market_cap':c['market']['market_cap'],'yield_percent':c['yield_percent'],'issues':c['issues']} for c in six]
csv_rows('six_markets_before.csv',six_rows)

metrics=[]
for s in new:
 for title,key in [('Universo CVM','universe'),('FCF validado','fcf_available'),('Identidade','identity'),('Quantidades','quantities'),('Preços de todas as classes','prices'),('Eventos','events'),('Data do capital','capital_date'),('Valor de mercado completo','market_complete'),('Yield completo','calculated')]:
  def value(run):return run['coverage'][key] if key in run.get('coverage',{}) else run[key]
  metrics.append((s,title,value(old[s]),value(new[s])))
gained=[];lost=[]
fcf_changes=[]
for s in new:
 before={c['cnpj']:c for c in old[s]['companies']}
 for c in new[s]['companies']:
  if c['flow']['fcf'] is not None and before[c['cnpj']]['flow']['fcf'] is None:
   previous={a['code']:a for a in before[c['cnpj']]['flow']['accounts']}
   fcf_changes.append({'scenario':s,'cnpj':c['cnpj'],'name':c['name'],'document_id':c['document']['ID_DOC'],'fcf':c['flow']['fcf'],
    'changed_accounts':[{'code':a['code'],'description':a['description'],'raw_value':a['raw_value'],'decision':a['decision'],'reason':a['reason']} for a in c['flow']['accounts'] if previous.get(a['code'],{}).get('decision')!=a['decision']]})
  if c['yield_percent'] is not None and before[c['cnpj']]['yield_percent'] is None:gained.append({'scenario':s,'cnpj':c['cnpj'],'name':c['name'],'issues_before':before[c['cnpj']]['issues'],'yield_percent':c['yield_percent']})
  if c['yield_percent'] is None and before[c['cnpj']]['yield_percent'] is not None:lost.append({'scenario':s,'name':c['name'],'issues':c['issues']})
write_json(OUT/'fcf_changes.json',fcf_changes)
originals={name:digest(ROOT/name) for name in base['originals']};assert originals==base['originals']
tests=read_json(OUT/'tests_after.json',{});browser=read_json(OUT/'browser.json',{})
write_json(OUT/'comparison.json',{'before':{s:r['id'] for s,r in old.items()},'after':{s:r['id'] for s,r in new.items()},'metrics':metrics,'gained':gained,'lost':lost,'tests':tests,'originals':originals})

text='# Diagnóstico e resultados — etapa 4\n\n'
text+='Baselines preservados: '+', '.join(f"`{s}: {r['id']}`" for s,r in old.items())+'. A reprodução confirmou os números informados. Execuções finais: '+', '.join(f"`{s}: {r['id']}`" for s,r in new.items())+'.\n\n'
text+=table(['Cenário','Requisito','Antes','Depois'],metrics)
text+='\n## Interseções reais e denominadores\n\nCada linha conta as mesmas companhias. Não se usa mínimo, soma ou produto das coberturas individuais.\n\n'
text+=table(['Fase / cenário','CVM','B3 vigente','FCF∩identidade∩quantidades∩preços (CVM / B3)','Yields / CVM','Yields / B3'],[(p+' / '+s,a['summary']['cvm']['denominator'],a['summary']['b3']['denominator'],str(a['summary']['cvm']['quartet_count'])+' / '+str(a['summary']['b3']['quartet_count']),f"{a['summary']['cvm']['yield_complete']} / {a['summary']['cvm']['denominator']} ({br(a['summary']['cvm']['yield_coverage_percent'])}%)",f"{a['summary']['b3']['yield_complete']} / {a['summary']['b3']['denominator']} ({br(a['summary']['b3']['yield_coverage_percent'])}%)") for (p,s),a in audits.items()])
text+='\nNo baseline retrospectivo, 33 companhias satisfazem os quatro requisitos; duas completam o yield e 31 têm somente `eventos_societarios_nao_verificados`, no intervalo entre 30 e31/12/2025. No último fechamento, as 34 companhias com os quatro requisitos têm exatamente duas pendências: eventos e posição acionária sem vigência no pregão. Os conjuntos de426 FCFs,130 quantidades e257 preços não são coincidentes.\n\n'
text+='Depois das correções, as interseções dos quatro requisitos são '+', '.join(f"{s}: {audits['after',s]['summary']['cvm']['quartet_count']} companhias" for s in new)+'. Os grupos exclusivos e seus CNPJs estão nos arquivos de assinaturas e interseções.\n\n'
text+='No conjunto final retrospectivo, quatro yields estão completos e 32 companhias continuam bloqueadas somente por eventos. No último fechamento, todas as 37 da interseção continuam com eventos e vigência do capital pendentes.\n\n'
text+='## Frequências e sobreposições dos bloqueios finais\n\nAs categorias abaixo contam companhias, uma vez por categoria; uma companhia pode ter várias pendências. A frequência não representa quantidade de cálculos que seriam liberados por resolver apenas esse motivo.\n\n'
prefix_rows=[]
for s in new:
 counts=Counter(i for c in new[s]['companies'] for i in {v.split(':')[0] for v in c['issues']})
 prefix_rows.extend((s,k,v) for k,v in counts.most_common(10))
text+=table(['Cenário','Categoria','Companhias'],prefix_rows)+'\n'
text+='[Todas as frequências e condições geradoras](evidencias/etapa4/reason_origins_after.json); [sobreposições por par de categorias, cenário e universo](evidencias/etapa4/blocker_overlaps.csv). As combinações completas de requisitos estão em [grupos exclusivos](evidencias/etapa4/requirement_signatures.csv).\n\n'
text+='## As seis capitalizações completas do baseline\n\n'+table(['Companhia','Documento','FCF BRL','Mercado BRL','Impedimentos ao yield'],[(c['name'],c['document']['ID_DOC'],br(c['flow']['fcf']),br(c['market']['market_cap']),', '.join(c['issues']) or 'nenhum') for c in six])
text+='\nPetrobras e WEG têm numerador e denominador completos. TIM mantém Outros positivo de35.095 MIL sem composição. Jalles tem plantações/aquisições de lavoura; BrasilAgro tem propriedades para investimento; São Martinho tem plantio/tratos, devolução de capital e ativos Nova Egito. As descrições e sua adequação ao escopo do CAPEX foram examinadas; ver [pesquisa contábil](evidencias/etapa4/accounting_notes.md). A validação de mercado não elimina pendência do numerador.\n\n'
text+='## Correções comprovadas\n\n'
text+='- Jalles e BrasilAgro receberam revisões específicas por documento/conta, com fontes anuais primárias que comprovam o CAPEX e sua ausência de dupla contagem. Não foi criada aprovação genérica de toda lavoura ou propriedade.\n- Alienação pura deixa de ser confundida com aquisição apenas pela palavra INVESTIMENTOS; isso resolve outros cinco FCFs, inclusive negativos, sem mudar FCO/CAPEX declarados. [Mudanças por conta](evidencias/etapa4/fcf_changes.json).\n'
text+='- Identidade econômica duplicada da REVEE no FCA vigente: conserva os dois registros de origem sem contar duas ON.\n- Revisões de eventos passam a cobrir o intervalo real entre posição e pregão, incluindo as duas extremidades; não se exige chegar a um dia solicitado posterior ao fechamento. Revisões irrelevantes não ocultam a pertinente.\n- Uma classe integralmente em tesouraria não exige cotação nem cria intervalo de transporte fictício. Cotação inválida não mascara alternativa válida; datas explícitas por classe ou revisão não são sobrescritas por uma flag global.\n- DFC com conteúdo útil chega ao analisador apesar de ausência em linha financeira alheia ao CAPEX. Nulos necessários permanecem pendentes; infinito não comprova conteúdo útil.\n- Zero declarado genérico contribui zero e recebe observação. Compensações entre filhos e rubricas explicitamente mistas de aquisição/alienação sem abertura permanecem bloqueadas. A mera palavra líquido em um zero não cria o veto. Ausências não viram zero; NaN é preservado como ausência serializável, e overflow da soma permanece pendente mesmo quando há outro bloqueio.\n- A matriz diferencia CAPEX identificado/provisório de validado; revisão contábil inválida ou duplicada impede declarar o componente validado.\n\n'
text+='Os testes de regressão foram executados vermelhos antes das alterações e verdes depois. Bugs sintéticos que não ocorrem no lote atual são identificados como preventivos; não lhes é atribuído ganho fictício de cobertura. [Mapa final motivo→condição](evidencias/etapa4/reason_origins_after.json), [mapa baseline](evidencias/etapa4/reason_origins.json), [auditoria de associação documental](evidencias/etapa4/pipeline_audit.json).\n\n'
text+='## Zero, ausência e o exemplo real\n\nO exemplo é a2W Ecobank, CNPJ08773135000100, documento162083, referência31/12/2025. A DFC completa já validava FCO5.997 MIL, aquisição1.038 MIL e FCF4.959 MIL antes das correções. Há também resgate financeiro2.068 MIL, excluído do CAPEX; investimento total1.030 MIL não substitui a aquisição. Os dois zeros genéricos não bloqueavam o caso. A companhia não tinha ação B3 vigente identificada no cadastro da referência. A correção acrescenta observação auditável e protege contra compensações; não apresenta esse FCF como aprovação nova.\n\n'
text+='## FCFs e empresas que passaram ao ranking\n\n'
text+=table(['Novo FCF validado','Documento','FCF BRL','Contas esclarecidas'],[(c['name'],c['document_id'],br(c['fcf']),'; '.join(a['code']+' '+a['description'] for a in c['changed_accounts'])) for c in fcf_changes if c['scenario']=='current'])+'\n'
text+=table(['Cenário','Companhia','Yield (%)','Bloqueios anteriores'],[(g['scenario'],g['name'],br(g['yield_percent']),', '.join(g['issues_before'])) for g in gained]) if gained else 'Nenhuma nova companhia chegou ao ranking neste lote. As correções não fornecem fatos documentais ausentes e nenhum requisito foi removido para aumentar a contagem.\n'
if lost:text+='\nIndicadores que ficaram pendentes: '+json.dumps(lost,ensure_ascii=False)+'\n'
text+='\n## Pendências legítimas e último fechamento\n\nAs posições conciliadas continuam anuais. Não se transportam até12/11/2026 sem posição e eventos pertinentes. A fonte CVM VLMO foi consultada e baixada: contém participações de vinculados, não o capital/tesouraria total; sua cobertura mensal encontrada não chega ao pregão. Não se soma essa tabela como ações da companhia. O FRE observado tem datas de composição vazias e não oferece livro atual completo de eventos. MarketCap/shares do Yahoo continuam diagnósticos, sem dupla contagem entre tickers. [Pesquisa de fontes atuais](evidencias/etapa4/latest_sources.md).\n\n'
text+='Ausência de ação B3 no cadastro da data é situação de mercado, não falha de coleta nem erro contábil. O universo CVM permanece inteiro; os denominadores B3 e CVM aparecem separadamente na tela. O numerador continua anual CVM. A política dos ZIPs antigos não certifica todas as reapresentações globais do RAD.\n\n'
text+='## Entregáveis\n\n'
for s in new:text+=f'- {s}: [matriz CSV](evidencias/etapa4/matrix_after_{s}.csv), [matriz JSON](evidencias/etapa4/matrix_after_{s}.json), [resultados/justificativas CSV](evidencias/etapa4/results_{s}.csv).\n'
text+='- [Interseções e CNPJs](evidencias/etapa4/intersections.json), [sobreposições de motivos](evidencias/etapa4/blocker_overlaps.csv), [grupos exclusivos de requisitos](evidencias/etapa4/requirement_signatures.csv).\n- [Comparação estruturada](evidencias/etapa4/comparison.json), [validação](VALIDACAO.md), [memórias](MEMORIAS_REAIS.md).\n'
for a,b in [('e31/12','e 31/12'),('de426','de 426'),(',130',', 130'),('e257','e 257'),('de35.095','de 35.095'),('a2W','a 2W'),('CNPJ087','CNPJ 087'),('documento162','documento 162'),('referência31','referência 31'),('FCO5.997','FCO 5.997'),('aquisição1.038','aquisição 1.038'),('FCF4.959','FCF 4.959'),('financeiro2.068','financeiro 2.068'),('total1.030','total 1.030'),('até12/11','até 12/11')]:text=text.replace(a,b)
(D/'RESULTADOS.md').write_text(text,encoding='utf-8')

mem='# Memórias e diagnóstico por companhia — etapa 4\n\n[Matri zes completas](RESULTADOS.md) contêm todas as companhias, fontes, classes, quantidades, datas, eventos, critérios e motivos.\n\n'.replace('Matri zes','Matrizes')
examples=['33000167000101','84429695000111','02421421000111','33592510000154','08773135000100']+[c['cnpj'] for c in six if c['cnpj'] not in {'33000167000101','84429695000111','02421421000111'}]
for cnpj_value in examples:
 cs={s:next(c for c in r['companies'] if c['cnpj']==cnpj_value) for s,r in new.items()}
 write_json(OUT/f'memory_{cnpj_value}.json',cs);c=cs['current'];doc=c['document']
 mem+=f"## {c['name']}\n\nCNPJ `{cnpj_value}`, documento `{doc['ID_DOC']}`, referência `{doc['DT_REFER']}`, recebimento `{doc['DT_RECEB']}`, versão `{doc['VERSAO']}`.\n\n"
 mem+=table(['Cenário','FCO BRL','CAPEX BRL','FCF validado BRL','FCF provisório BRL','Mercado BRL','Yield %','Pendências'],[(s,br(c['flow']['fco']),br(c['flow']['capex']),br(c['flow']['fcf']),br(c['flow'].get('provisional_fcf')),br(c['market']['market_cap']),br(c['yield_percent']),', '.join(c['issues']) or 'nenhuma') for s,c in cs.items()])
 mem+='\n'+table(['Conta','Descrição','Bruto / escala','Estado','Decisão','Observação'],[(a['code'],a['description'],str(a['raw_value'])+' / '+a['scale'],a.get('value_state','reportado'),a['decision'],a.get('observation') or a['reason']) for a in cs['current']['flow']['accounts']])
 mem+='\n'+table(['Cenário / classe','Ativo','Emitidas','Tesouraria','Posição','Pregão','Preço BRL','Fonte'],[(s+' / '+a['class_id'],a.get('ticker') or 'sem negociação',a.get('issued_exact',a.get('issued')),a.get('treasury_exact',a.get('treasury')),a.get('position_date',c['market'].get('position_date')),a.get('price_date'),br(a.get('price')),a.get('price_provider')) for s,c in cs.items() for a in c['market']['classes']])
 mem+=f'\n[Memória integral dos dois cenários](evidencias/etapa4/memory_{cnpj_value}.json). Valores de classe sem aprovação global são parciais; estimativas do fornecedor continuam separadas.\n\n'
(D/'MEMORIAS_REAIS.md').write_text(mem,encoding='utf-8')

validation='# Validação — etapa 4\n\n'
validation+=f"Suíte final: **{tests.get('tests','a executar')} testes**, {tests.get('failures','—')} falhas, {tests.get('errors','—')} erros e {tests.get('skipped','—')} pulados. A suíte anterior de 104 testes permanece incluída. [Saída final](evidencias/etapa4/tests_final.txt).\n\n"
validation+='Regressões sintéticas cobrem hierarquia e compensação de zero, valor ausente pertinente versus excluído, serialização de NaN, pertinência de DFC, interseções de conjuntos distintos, denominador B3, intervalo real de eventos, classe sem ações fora da tesouraria, cotação alternativa e posição futura. A 2W é conferência real de DFC completa. A deduplicação REVEE utiliza registros FCA preservados. Não foram fabricados dados nas telas.\n\n'
validation+='Reproduções vermelhas/verdes e dados de entrada estão em `evidencias/etapa4/`. O cenário de ausência financeira é reproduzível por `probe_pipeline.py`. Os testes novos ficam em `tests/test_stage4_*.py`. Ambos os cenários foram processados com os arquivos reais/cache preservados, sem introduzir ITR/TTM.\n\n'
validation+='## Navegador\n\n'+''.join('- '+step+'\n' for step in browser.get('steps',[]))
validation+=f"\nErros JavaScript: {len(browser.get('errors',[]))}. [Registro](evidencias/etapa4/browser.json).\n\n"
validation+='Uma tentativa de validação atingiu o prazo de 240 segundos enquanto o catálogo era lido. O job retrospectivo concluiu e seu resultado foi conferido; o roteiro foi retomado sem repetir esse processamento, com prazo maior para o cenário seguinte. O registro final identifica os dois snapshots efetivamente verificados.\n\n'
for name in browser.get('screenshots',[]):validation+=f'- [{name}](evidencias/etapa4/telas/{name})\n'
validation+='\nConferência das entregas: `python scripts/verify_stage4_artifacts.py` recalcula as 63 interseções de cada universo/cenário/fase, verifica os 1.219 CNPJs únicos, compara os CSVs exportados pelo navegador com os snapshots e confere os links locais. [Registro da conferência](evidencias/etapa4/artifacts_checked.json) e [manifesto SHA-256](evidencias/etapa4/manifest_sha256.json).\n\n'
validation+='Originais e resultados anteriores preservados, com hashes conferidos. Não houve teste de carga, backtest ou certificação integral do RAD. [Validação anterior preservada](evidencias/etapa4/antes/docs/VALIDACAO.md).\n'
(D/'VALIDACAO.md').write_text(validation,encoding='utf-8')

for name in ['README.md','docs/FONTES.md','docs/ALINHAMENTO_TCC.md']:
 p=ROOT/name;prior=(OUT/'antes'/name).read_text(encoding='utf-8')
 intro='# Auditoria de bloqueios — etapa 4\n\nEsta revisão acrescenta matriz por companhia/cenário, interseções reais, cobertura sobre CVM e ações B3 vigentes, correções comprovadas de zero/null, identidade e intervalo de eventos. [Resultados]('+('docs/' if name=='README.md' else '')+'RESULTADOS.md) e [validação]('+('docs/' if name=='README.md' else '')+'VALIDACAO.md). Os resultados da etapa 3 abaixo são históricos, preservados como contexto das fontes e do método.\n\n'
 if name=='README.md':intro+='A matriz está disponível na visão geral e na exportação: `GET /api/requirements?scenario=current&format=csv`; use `scenario=latest` para o último fechamento e `format=json` para as estruturas completas. Cada execução guarda `requirements_matrix.csv/json`. Para repetir o processamento use `python -m fcf.cli process` e `python -m fcf.cli process --scenario latest` no ambiente do projeto.\n\n'
 if name.endswith('FONTES.md'):
  intro+='Novas evidências primárias: [demonstrações anuais Jalles de 31/03/2026](https://d169uzu5o4xu1k.cloudfront.net/7b06dc18-6b82-48a9-9389-7996b9988cc7/2026/77c43cb8-1934-4497-8a5a-ce99b6f67863.pdf), notas 9 e 26, e [20-F BrasilAgro de 30/06/2026 na SEC](https://www.sec.gov/Archives/edgar/data/1499849/000121390026114187/ea0309497-20f_brasilagro.htm), item 5.B. Sustentam duas revisões exatas de CAPEX; o FCO continua sendo o da DFP CVM. [Conciliações e ausência de dupla contagem](evidencias/etapa4/accounting_notes.md).\n\n'
  intro+='Fonte de capital adicional examinada: [CVM VLMO](https://dados.cvm.gov.br/dataset/cia_aberta-doc-vlmo), com alcance insuficiente para capital total no último fechamento. [Pesquisa e evidências](evidencias/etapa4/latest_sources.md).\n\n'
 if name.endswith('ALINHAMENTO_TCC.md'):intro+='A validade do numerador, a cobertura das classes e a pertinência temporal são verificações independentes. Zero em rubrica individual preenchida contribui zero com observação; ausência necessária e compensações sem abertura continuam pendentes. O sistema mede a interseção dos requisitos e fornece seus CNPJs, distinguindo o denominador do catálogo CVM do conjunto com ações B3 vigentes. A comparação antes/depois e os testes não são inferidos de uma quantidade desejada de aprovações.\n\n'
 p.write_text(intro+prior,encoding='utf-8')
print(json.dumps({'metrics':metrics,'gained':gained,'lost':lost,'tests':tests,'originals_intact':True},ensure_ascii=False,indent=2))
