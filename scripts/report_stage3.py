"""Relatório das execuções observadas; não fixa metas de cobertura nem altera dados."""
from pathlib import Path
from collections import Counter
from decimal import Decimal
import csv
import hashlib
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import read_json,write_json,latest_run,digest,now

D=ROOT/'docs';E=D/'evidencias/etapa3'
base=read_json(E/'baseline.json')
before=read_json(ROOT/'data/runs'/base['id']/'results.json')
current=latest_run();latest=latest_run('latest')
tests=read_json(E/'tests_after.json');browser=read_json(E/'browser_stage3.json')
assert current and latest and tests and browser
assert tests['failures']==tests['errors']==0 and not browser['errors']
old={c['cnpj']:c for c in before['companies']}
after={c['cnpj']:c for c in current['companies']}
at_close={c['cnpj']:c for c in latest['companies']}
assert old.keys()==after.keys()==at_close.keys()
originals={name:digest(ROOT/name) for name in base['originals']}
assert originals==base['originals'],'Arquivos originais diferem da base preservada'
for run in [current,latest]:assert run['universe']==run['calculated']+run['pending']


def table(headers,rows):
    return '| '+' | '.join(headers)+' |\n| '+' | '.join('---' for _ in headers)+' |\n'+''.join(
        '| '+' | '.join(str(v if v is not None else 'pendente').replace('|',' / ').replace('\n',' ') for v in row)+' |\n' for row in rows)


def br(v):
    return 'pendente' if v is None else f'{Decimal(str(v)):,.2f}'.replace(',','_').replace('.',',').replace('_','.')


def integer(v):
    return 'ausente' if v is None else f'{int(Decimal(str(v))):,}'.replace(',','.')


def metric(run,key):
    if key.startswith('coverage.'):return run.get('coverage',{}).get(key.split('.')[1],'não medido')
    return run.get(key,'não medido')


metrics=[(title,*[metric(r,key) for r in [before,current,latest]]) for title,key in [
    ('Universo por CNPJ','universe'),('FCF anual validado','fcf_available'),('Identidade de todas as classes','coverage.identity'),
    ('Quantidades e precisão reconciliadas','coverage.quantities'),('Escala comprovada','coverage.scale'),
    ('Data da posição no critério do cenário','coverage.capital_date'),
    ('Preço de todas as classes necessárias','coverage.prices'),('Eventos/intervalo comprovado','coverage.events'),
    ('Valores de mercado completos','market_complete'),('Yields completos','calculated'),('Companhias pendentes','pending')]]

changes=[]
for company in current['companies']:
    previous=old[company['cnpj']]
    if previous['flow']['fcf'] is None and company['flow']['fcf'] is not None:
        prior={a['code']:a for a in previous['flow']['accounts']}
        changed=[{'code':a['code'],'description':a['description'],'raw_value':a['raw_value'],'scale':a['scale'],
                  'decision':a['decision'],'reason':a['reason'],'previous_decision':prior.get(a['code'],{}).get('decision')}
                 for a in company['flow']['accounts'] if a['decision']!=prior.get(a['code'],{}).get('decision')]
        changes.append({'cnpj':company['cnpj'],'name':company['name'],'document':company['document'],
                        'fcf':company['flow']['fcf'],'changed':changed})
write_json(E/'capex_changes.json',changes)
network=read_json(E/'coleta_rede.json');cached=read_json(E/'coleta_cache.json')
write_json(E/'coleta_navegador.json',current['yfinance'])
for key,run in [('current',current),('latest',latest)]:write_json(E/f'summary_{key}.json',{k:v for k,v in run.items() if k!='companies'})
comparison={'checked_at':now(),'before':before['id'],'reproduction':'20261113T132140_900f4a09','current':current['id'],'latest':latest['id'],
            'metrics':metrics,'originals':originals,'tests':tests,'network_statistics':network['statistics'],
            'cache_statistics':cached['statistics'],'browser_collection_statistics':current['yfinance']['statistics'],
            'issues_before':before['issue_counts'],'issues_current':current['issue_counts'],'issues_latest':latest['issue_counts']}
write_json(E/'comparacao.json',comparison)

text=f"""# Resultados e comparação — etapa 3

Base preservada: `{before['id']}`. A reprodução inicial `{comparison['reproduction']}` confirmou os números da etapa 2 e seus 73 testes. Execução retrospectiva final: `{current['id']}`; último fechamento: `{latest['id']}`. Notebook e PDF originais tiveram hashes conferidos e permanecem intactos. Não houve limitação artificial de companhias aprovadas.

"""
text+=table(['Requisito','Antes','Retrospectivo final','Último fechamento'],metrics)
text+='''
O numerador dos dois cenários continua na mesma DFP anual selecionada por companhia. `current` mantém o retrospectivo padrão; `latest` usa o último fechamento disponível e exige capital válido nesse pregão. As contagens de quantidade no cenário latest representam conciliação numérica da evidência, não vigência atual: esta é uma verificação independente. Identidade, preço e capital podem estar comprovados sem um yield completo.

No retrospectivo, a verificação da data documenta a posição anual; o transporte até o pregão anterior depende do requisito de eventos. No último fechamento, a data deve cobrir o pregão efetivo. A identificação de uma ação no cadastro também pode coexistir com pendência de identidade de outra classe.

## Melhorias e bloqueios efetivamente observados

'''
text+=f"Foram resolvidos {len(changes)} FCFs por regras reutilizáveis de descrição/contexto da DFC, sem liberar Outros genérico. A comparação por conta, valor bruto e decisão está em [capex_changes.json](evidencias/etapa3/capex_changes.json). Não se substituiu 6.02 por CAPEX nem o numerador por dados Yahoo.\n\n"
text+=f"A conciliação automática encontrou {current['capital_collection']['companies']} companhias com emissão DFP/FRE exatamente coincidente, antes da precedência de revisões/importações. Ao todo, {current['coverage']['quantities']} têm quantidades/precisão reconciliadas. As posições automáticas continuam anuais; não foram projetadas até o último fechamento.\n\n"
text+='''Novos valores de mercado retrospectivos não significam novos FCFs validados. Jalles Machado, BrasilAgro e São Martinho têm posição e preço na mesma data anual, mas rubricas de investimento ainda exigem definição documental. TIM continua com mercado completo e FCF provisório por Outros. Vale continua sem preço comprovado das golden shares e sem composição de Outras atividades de investimento.

'''
text+=table(['Companhia com mercado completo','Referência','FCF validado (R$)','Mercado (R$)','Yield (%)'],[
    (c['name'],c['document']['DT_REFER'],br(c['flow']['fcf']),br(c['market']['market_cap']),
     'pendente' if c['yield_percent'] is None else f"{c['yield_percent']:.6f}") for c in current['companies'] if c['market']['market_cap'] is not None])
text+='\n## Coletas reais de preços\n\n'
text+=table(['Execução','Solicitadas','Rede','Tentativas','Atendidas','Cache','Malsucedidas','Não tentadas'],[
    (label,*[report['statistics'][k] for k in ['logical_queries','network_queries','attempts','succeeded','cache_hits','failed','not_attempted']])
    for label,report in [('Lote inicial real',network),('Repetição controlada',cached),('Validação pela tela',current['yfinance'])]])
text+='''
São consultas lógicas por ativo, não cada HTTP interno do SDK. Atendimento/falha e cache se sobrepõem: uma falha pode ser recuperada do cache. A tela reconsultou dez falhas após expirar o cache de 30 minutos; os sucessos de seis horas não foram reconsultados. A biblioteca foi yfinance 1.8.0, em concorrência 1 e grupos de cinco. Nenhum novo 429 foi observado. Os cinco diagnósticos de marketCap/shares são separados e não alimentam o cálculo.

O primeiro lote teve 62 símbolos sem histórico, quatro séries sem cobertura de ajuste, um conflito de identidade e um HTTP 404 inicialmente classificado como transporte. Esse último tratamento foi corrigido para ausência de histórico sem repetição, conservando a observação inicial. No fechamento recente ainda faltam posições acionárias/eventos válidos: preços disponíveis não autorizam usar o capital anual como atual.

Os exemplos Petrobras, WEG, TIM e Vale tiveram preços Yahoo de 30/12/2025 compatíveis com RI/importações, com pequenas diferenças de representação. O preço usado continua identificado por fonte; os dados documentados mantêm precedência no mesmo pregão. Para esses exemplos, o último fechamento coletado foi 12/11/2026, pois 13/11 estava em curso.

## Universo e negociação

'''
states=['equity_identified','no_equity_identified','identity_unresolved','unit_only']
names=['Ações B3 identificadas na data','Sem ação B3 identificada no cadastro da data','Identidade ainda não resolvida','Somente units identificadas']
text+=table(['Situação','Retrospectivo','Último fechamento'],[(n,current['trading_counts'].get(s,0),latest['trading_counts'].get(s,0)) for s,n in zip(states,names)])
text+='\nAusência de mercado não exclui o emissor do universo nem é apresentada como erro contábil. Identidades de anos antigos não são inferidas do FCA recente. As fontes das cotações selecionadas, inclusive em companhias pendentes, foram:\n\n'
text+=table(['Provedor','Retrospectivo','Último fechamento'],[(p,current['price_provider_counts'].get(p,0),latest['price_provider_counts'].get(p,0)) for p in sorted(set(current['price_provider_counts'])|set(latest['price_provider_counts']))])
text+='\n## Pendências por requisito\n\nCategorias contam companhias e se sobrepõem; a memória contém o motivo completo por classe/conta.\n\n'
text+=table(['Categoria','Antes','Retrospectivo','Último fechamento'],[(k,before['issue_counts'].get(k,0),current['issue_counts'].get(k,0),latest['issue_counts'].get(k,0)) for k in sorted(set(before['issue_counts'])|set(current['issue_counts'])|set(latest['issue_counts']))])
restatements=[c for c in current['companies'] if c['document'].get('older_reference_restatement')]
text+=f"\n## Seleção anual e limite documental\n\nForam usados {len(current['sources'])} arquivos DFP; universo {current['universe']} CNPJs. O exercício não é fixo: as referências selecionadas distribuem-se por {len({c['document']['DT_REFER'][:4] for c in current['companies']})} anos. Há {len(restatements)} seleções que reapresentam exercício anterior ao maior observado para a companhia. A escolha segue recebimento, com versão comparada dentro da referência.\n\n"
text+=table(['Exemplo de reapresentação anterior','Referência','Recebimento','Versão','Documento'],[(c['name'],c['document']['DT_REFER'],c['document']['DT_RECEB'],c['document']['VERSAO'],c['document']['ID_DOC']) for c in restatements[:5]])
text+='''
A fonte CVM atualiza continuamente os últimos cinco anos; os ZIPs históricos podem ficar fora dessa política. Selecionar corretamente entre os índices coletados não certifica todas as últimas entregas globais no RAD, nem reconstrói conteúdo substituído de versões antigas. Não houve coleta autenticada de envio ou backtest.

## Arquivos alterados e evidências

Novos módulos `src/fcf/yahoo.py`, `capital.py`, `market_service.py` e `market_selection.py`; integração em `market_batch.py`, `market.py`, `pipeline.py`, `api.py`, `cli.py` e `accounting.py`; dependência em `pyproject.toml`/`requirements.txt`; telas em `web/index.html`, `app.js` e `style.css`; testes da etapa 3 e scripts de pesquisa, navegador e relatório. Cache Yahoo foi acrescentado ao `.gitignore`. Os seis documentos solicitados e esta pesquisa foram atualizados; os originais acadêmicos não foram editados.

'''
text+=f"Validação final: **{tests['tests']} testes**, {tests['failures']} falhas, {tests['errors']} erros e {tests['skipped']} pulados. Navegador real com {len(browser['screenshots'])} capturas e sem erro JavaScript. [VALIDACAO.md](VALIDACAO.md).\n\n"
text+='[Comparação estruturada](evidencias/etapa3/comparacao.json) · [CSV retrospectivo completo](evidencias/etapa3/universo_retrospectivo.csv) · [CSV do último fechamento](evidencias/etapa3/universo_ultimo_fechamento.csv) · [Memórias reais](MEMORIAS_REAIS.md) · [Fontes e limites](FONTES.md).\n'
(D/'RESULTADOS.md').write_text(text,encoding='utf-8')

mem=f"# Memórias reais — etapa 3\n\nRetrospectivo `{current['id']}`; último fechamento `{latest['id']}`. São dados reais preservados. FCF provisório, produto parcial por classe e estimativa do fornecedor não são indicador completo.\n\n"
for cnpj,slug in [('33000167000101','petrobras'),('84429695000111','weg'),('02421421000111','tim'),('33592510000154','vale')]:
    c=after[cnpj];l=at_close[cnpj];d=c['document'];f=c['flow'];m=c['market']
    write_json(E/f'memoria_{slug}.json',{'retrospective':c,'latest':l})
    mem+=f"## {c['name']}\n\nCNPJ `{cnpj}`; CVM `{c['cvm']}`. Exercício `{d.get('exercise',d['DT_REFER'][:4])}`, referência `{d['DT_REFER']}`, recebimento `{d['DT_RECEB']}`, versão `{d['VERSAO']}`, documento `{d['ID_DOC']}`, demonstração `{c['statement']}`. [Documento CVM]({d['LINK_DOC']}).\n\n"
    mem+=table(['Componente anual','BRL'],[('FCO',br(f['fco'])),('CAPEX identificado',br(f['capex'])),('FCF validado',br(f['fcf'])),('FCF aritmético provisório',br(f.get('provisional_fcf')))])
    mem+='\nDecisões das contas de investimento não zero:\n\n'
    mem+=table(['Conta','Descrição','Bruto / escala','Decisão','Motivo'],[(a['code'],a['description'],str(a['raw_value'])+' / '+a['scale'],a['decision'],a['reason']) for a in f['accounts'] if a['code'].startswith('6.02.') and a.get('value_brl') not in {None,0}])
    mem+=f"\nPosição acionária retrospectiva: `{m.get('position_date')}`.\n\n"
    mem+=table(['Classe / ticker','Emitidas exatas','Tesouraria','Líquidas','Preço BRL','Pregão','Fonte','Valor da classe BRL'],[
        (s['class_id']+' / '+str(s.get('ticker') or 'não negociada'),integer(s.get('issued_exact',s.get('issued'))),integer(s.get('treasury_exact',s.get('treasury'))),integer(s.get('outstanding_exact',s.get('outstanding'))),br(s.get('price')),s.get('price_date','ausente'),s.get('price_provider','sem preço'),br(s.get('value'))) for s in m['classes']])
    yield_text='pendente' if c['yield_percent'] is None else format(c['yield_percent'],'.6f')+'%'
    market_text='pendente' if m['market_cap'] is None else 'R$ '+br(m['market_cap'])
    mem+=f"\nValor de mercado total validado: **{market_text}**. Yield: **{yield_text}**. Pendências: {', '.join(c['issues']) or 'nenhuma'}.\n\n"
    if slug=='vale':
        raw={k:v for k,v in c['capital_raw'][0].items() if k.startswith('QT_ACAO_')}
        mem+='O subtotal apenas das ON não é valor total da companhia. As 12 golden shares permanecem sem cotação. Representação original CVM preservada:\n\n```json\n'+json.dumps(raw,ensure_ascii=False,indent=2)+'\n```\n\n'
    mem+='Último fechamento — mesmo numerador, sem transportar a posição anual:\n\n'
    mem+=table(['Ativo','Posição documentada','Pregão efetivo','Preço BRL','Fonte'],[(s.get('ticker') or s['class_id'],s.get('position_date',l['market'].get('position_date')),s.get('price_date','ausente'),br(s.get('price')),s.get('price_provider','sem preço')) for s in l['market']['classes']])
    latest_market_text='pendente' if l['market']['market_cap'] is None else 'R$ '+br(l['market']['market_cap'])
    mem+=f"\nMercado total no último fechamento: **{latest_market_text}**; yield **{'pendente' if l['yield_percent'] is None else str(l['yield_percent'])+'%'}**. Motivos: {', '.join(l['issues']) or 'nenhum'}. Preços não validam a vigência do capital.\n\n"
    if m.get('supplier_observations'):
        mem+='Estimativas Yahoo, somente diagnóstico, com coleta própria e abrangência não certificada:\n\n'
        mem+=table(['Símbolo','Coleta','marketCap informado BRL','sharesOutstanding informado','Observações shares_full'],[(o['query']['symbol'],o['collected_at'],br(o.get('info',{}).get('marketCap')),integer(o.get('info',{}).get('sharesOutstanding')),len(o.get('shares_full',[]))) for o in m['supplier_observations']])
        mem+='\nNão são somadas nem usadas no cálculo; sua diferença numérica para a valoração anual não constitui comparação temporal válida.\n\n'
    mem+=f"[Memória integral dos dois cenários](evidencias/etapa3/memoria_{slug}.json). Fontes e localizadores: [FONTES.md](FONTES.md).\n\n"
(D/'MEMORIAS_REAIS.md').write_text(mem,encoding='utf-8')

validation=f"""# Validação — etapa 3

Suíte inicial reproduzida: **73 testes aprovados**. Suíte final: **{tests['tests']} testes; {tests['failures']} falhas; {tests['errors']} erros; {tests['skipped']} pulados**. [Log inicial](evidencias/etapa3/testes_iniciais.txt), [log final](evidencias/etapa3/testes_finais.txt), [ambiente e versões](evidencias/etapa3/environment.json).

Comando: `.\\.venv\\Scripts\\python.exe -m unittest discover -s tests -v`. Código Python também compilado e JavaScript verificado com `node --check web/app.js`.

## Contratos sintéticos e conferências reais

Os testes novos de `test_stage3_yfinance.py` cobrem MultiIndex em ambas as ordens, preço solicitado/pregão, fim exclusivo, barra em formação, metadados de encerramento, splits posteriores/futuros, ausência de eventos, moedas e símbolos incompatíveis, NaN/zero/negativo/vazio, snapshots/hash, cache, expiração ao concluir sessão, timeout/backoff limitado e circuito de 429 que abrange diagnósticos. Casos sintéticos também verificam quantidade inteira acima de 2**53, ausência de fator por magnitude, aprovação futura, subclasses, dupla contagem de marketCap, datas/classes incompatíveis, transporte sem eventos e posição posterior documentada que difere do capital anual.

FakeSDK e MockTransport são testes offline de contrato, não consultas reais. As conferências reais utilizam ZIPs CVM, memórias existentes e respostas preservadas da coleta Yahoo. Verificam igualdade do documento/numerador anual entre cenários, preço WEG na data documentada e reconciliação das estatísticas. Os 73 testes anteriores continuam presentes.

## Execução real do provedor

O lote inicial consultou {network['requested_symbols']} ativos por yfinance {network['library_version']}, com {network['statistics']['succeeded']} atendidos e {network['statistics']['failed']} malsucedidos. Houve {network['statistics']['attempts']} tentativas, sem novo 429. A repetição controlada teve {cached['statistics']['cache_hits']} leituras de cache e {cached['statistics']['network_queries']} consultas à rede. [Rede](evidencias/etapa3/coleta_rede.json), [cache](evidencias/etapa3/coleta_cache.json), [coleta iniciada na tela](evidencias/etapa3/coleta_navegador.json).

Os diagnósticos reais de PETR3/PETR4/WEG/TIM/Vale foram mantidos separados do valor reconstruído. Nenhum preço ou emissor sintético foi exibido nas telas.

## Navegador real

O roteiro `scripts/validate_stage3_browser.py` foi executado em Chromium contra o servidor local. Iniciou uma execução com yfinance pela tela, recebeu HTTP 202, consultou a execução anterior durante o trabalho e observou conclusão. O processamento desse lote durou aproximadamente 116 segundos, incluindo cache, dez falhas expiradas reconsultadas, conciliação de capital e processamento do universo; isso não é teste de carga. O log do job e sua captura foram preservados. Iniciou também o cenário latest com cache local e confirmou execução separada.

O roteiro inicial precisou corrigir seletores que não incluíam ícones do menu e comparar a quantidade no campo textual exato. A revisão completa passou. As conferências finais de rótulos reutilizaram as execuções concluídas para evitar novas coletas desnecessárias.

"""
validation+='\n'.join('- '+s for s in browser['steps'])
validation+=f"\n\nErros JavaScript capturados: **{len(browser['errors'])}**. [Registro](evidencias/etapa3/browser_stage3.json), [job yfinance](evidencias/etapa3/browser_yfinance_job.json). Exportações dos dois cenários foram conferidas contra o universo, incluindo documento, recebimento, posição, pregão, fonte e pendências.\n\n"
validation+='\n'.join(f'- [{name}](evidencias/etapa3/telas/{name})' for name in browser['screenshots'])
validation+='\n\nAs telas foram inspecionadas visualmente em desktop e móvel. Há aviso de depreciação do httpx no TestClient da Starlette instalada; não impediu a suíte. Não foram realizados backtest, avaliação com usuários, teste de carga ou auditoria integral de eventos/fontes. [Relatório anterior preservado](evidencias/etapa3/antes/VALIDACAO.md).\n'
(D/'VALIDACAO.md').write_text(validation,encoding='utf-8')

artifacts={str(p.relative_to(ROOT)).replace('\\','/'):digest(p) for p in E.rglob('*') if p.is_file() and p.name!='MANIFESTO_SHA256.json'}
prices={q['snapshot'] for q in read_json(ROOT/'data/market/bundle.json',{}).get('yfinance_quotes',[]) if q.get('snapshot')}
implementation=list((ROOT/'src/fcf').glob('*.py'))+list((ROOT/'web').glob('*'))+list((ROOT/'tests').glob('test_*.py'))
implementation+=[ROOT/'README.md',ROOT/'pyproject.toml',ROOT/'requirements.txt',ROOT/'scripts/report_results.py']
implementation+=list((ROOT/'scripts').glob('*stage3*.py'))+[D/n for n in ['FONTES.md','RESULTADOS.md','MEMORIAS_REAIS.md','VALIDACAO.md','ALINHAMENTO_TCC.md','PESQUISA_ETAPA3.md']]
manifest={'checked_at':now(),'originals':originals,'artifacts':artifacts,
          'implementation':{str(p.relative_to(ROOT)).replace('\\','/'):digest(p) for p in implementation if p.is_file()},
          'price_snapshot_files':{str(Path(p).relative_to(ROOT)).replace('\\','/'):digest(Path(p)) for p in sorted(prices)}}
write_json(E/'MANIFESTO_SHA256.json',manifest)
print(json.dumps({'current':current['id'],'latest':latest['id'],'metrics':metrics,'tests':tests,'screenshots':len(browser['screenshots']),'originals_intact':True},ensure_ascii=False,indent=2))
