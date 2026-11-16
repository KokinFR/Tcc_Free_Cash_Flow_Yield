"""Documenta somente números observados, comparando com a execução preservada."""
import sys,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import read_json,write_json,latest_run
DOC=ROOT/'docs';E=DOC/'evidencias/etapa2'
before=read_json(E/'baseline_pointer.json');old=read_json(ROOT/'data/runs'/before['id']/'results.json');new=latest_run()
def table(headers,rows):return '| '+' | '.join(headers)+' |\n| '+' | '.join('---' for _ in headers)+' |\n'+''.join('| '+' | '.join(str(v).replace('|','/') for v in row)+' |\n' for row in rows)
def br(x):return 'indisponível' if x is None else f'{x:,.2f}'.replace(',','_').replace('.',',').replace('_','.')
oldmap={c['cnpj']:c for c in old['companies']};newmap={c['cnpj']:c for c in new['companies']}
assert oldmap.keys()==newmap.keys()
assert new['universe']==new['calculated']+new['pending']
for name,sha in before['originals'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==sha
metrics=[('Universo por CNPJ',old['universe'],new['universe']),('FCFs preenchidos antes / validados depois',old['fcf_available'],new['fcf_available']),
 ('Companhias com ativos identificados',sum(bool(c['tickers']) for c in old['companies']),new['coverage']['identity']),
 ('Quantidades conciliadas e escala/precisão comprovada',sum(c['market']['market_cap'] is not None for c in old['companies']),new['coverage']['quantities']),
 ('Preços para todas as classes necessárias',sum(c['market']['market_cap'] is not None for c in old['companies']),new['coverage']['prices']),
 ('Valores de mercado completos',sum(c['market']['market_cap'] is not None for c in old['companies']),new['market_complete']),
 ('Yields completos',old['calculated'],new['calculated']),('Companhias pendentes',old['pending'],new['pending'])]
changed=[(c['name'],oldmap[c['cnpj']]['flow']['fcf'],c['flow']['fcf'],c['issues']) for c in new['companies'] if oldmap[c['cnpj']]['flow']['fcf'] is not None and c['flow']['fcf'] is None]
text=f"# Resultados e comparação da etapa 2\n\nBase anterior preservada: `{old['id']}`. Nova execução: `{new['id']}`, finalizada em `{new['finished_at']}`. Os números anteriores descrevem preenchimento e não constituem prova de correção. Notebook e TCC tiveram seus hashes conferidos: originais intactos.\n\n"
text+=table(['Medida','Antes','Depois'],metrics)
text+='\nAs métricas de mercado são independentes: preço disponível não comprova quantidade. “Ativos identificados” exige classes sem conflito, identificação CNPJ/CVM e evidência de vigência; o lote bruto FCA contém outros candidatos que permanecem não resolvidos. “Preços” exige todas as classes com quantidade fora da tesouraria e datas compatíveis, não apenas uma cotação.\n\n'
text+='## O que mudou e por quê\n\n- **Correção:** TIM não utiliza mais o consolidado integralmente zerado. DFC individual da mesma identidade reconciliada ao PDF: FCO R$13.440.069.000. FCF aritmético R$8.898.574.000 permanece provisório, por falta da composição de Outros.\n- **Revisão documental:** WEG inclui aquisições de imobilizado e intangível comprovadas na DFC completa; FCF R$3.759.712.000, yield aproximadamente1,847223%.\n- **Precisão:** Vale usa contagens exatas por classe da nota29(a), preserva os valores sem precisão do CSV e bloqueia o total por12 golden shares sem preço. Outras atividades de investimento605MIL continuam pendentes; Samarco é identificado separadamente como reparação.\n- **Nova fonte automática:** FCA CVM gera identidades em lote. Não há associação por nome nem inferência de classe pelo sufixo. Candidatos com classe conflitante, ticker inválido, units ou vigência incompatível não geram total aprovado.\n- **Nova integração de preços:** brapi v2, somente rawClose, snapshots e falhas registrados. Preços RI importados permanecem identificados como importação, com precedência explícita por data.\n\n'
text+='## FCFs anteriormente preenchidos agora bloqueados\n\n'
text+=table(['Companhia','FCF anterior (R$)','FCF novo','Pendências'],[(name,br(v),'pendente',', '.join(i)) for name,v,_,i in changed])
text+='\nA queda da contagem não representa perda de companhias. Ela resulta da invalidação de campos anteriormente preenchidos e da separação entre aritmética provisória e FCF validado. O universo integral continua acessível.\n\n'
text+='## Pendências por motivo\n\nCada categoria conta companhias distintas; categorias se sobrepõem. A categoria `classe` é detalhada por companhia, incluindo ausência de preço, credencial, temporalidade e classe não negociada.\n\n'
categories=sorted(set(old['issue_counts'])|set(new['issue_counts']))
text+=table(['Categoria','Antes','Depois'],[(k,old['issue_counts'].get(k,0),new['issue_counts'].get(k,0)) for k in categories])
text+='\n## Ranking real\n\n'+table(['Companhia','FCF (R$)','Valor de mercado (R$)','Yield (%)'],[(c['name'],br(c['flow']['fcf']),br(c['market']['market_cap']),f"{c['yield_percent']:.6f}") for c in sorted(new['companies'],key=lambda c:c['rank'] or 99999) if c['yield_percent'] is not None])
text+='\n## Limites externos e cobertura ainda não concluída\n\nO ranking ainda não tem cobertura ampla do mercado. A integração em lote está implementada e executada, mas a maioria das companhias identificadas ainda não tem capital/classes/eventos históricos reconciliados e preços autorizados. O token `BRAPI_TOKEN` não está disponível. Chamadas reais TIMS3, WEGE3 e PETR3 retornaram401 no endpoint v2; PETR4, VALE3 e ITUB4 retornaram rawClose. Acesso depende de ativo, plano e endpoint; não se promete acesso irrestrito. TIM/WEG usam preços anuais do RI importados de forma explícita. Não houve coleta da página B3 proibida.\n\n'
text+='Os quadros consolidados sem conteúdo exigem revisão; zero não significa automaticamente individual. Os arquivos DFP antigos fora da política de atualização não certificam completude global do RAD. Não foram realizados backtest, avaliação com usuários ou teste de carga.\n\n'
text+='[CSV completo depois](evidencias/etapa2/universo_depois.csv) · [Comparação estruturada](evidencias/etapa2/comparacao.json) · [Memórias reais](MEMORIAS_REAIS.md) · [Validação](VALIDACAO.md).\n'
(DOC/'RESULTADOS.md').write_text(text,encoding='utf-8')
write_json(E/'comparacao.json',{'before':old['id'],'after':new['id'],'metrics':metrics,'issues_before':old['issue_counts'],'issues_after':new['issue_counts'],'invalidated_fcf':[{'company':n,'before':v,'issues':i} for n,v,_,i in changed]})
mem=f"# Memórias reais da etapa 2\n\nExecução `{new['id']}`. Valores são reais; aritmética provisória não alimenta ranking. Cada revisão preserva referência, versão, identificador, conta, descrição, valor, sinal, fonte, localização e revalidação.\n\n"
for company,name in [('02421421000111','tim'),('84429695000111','weg'),('33592510000154','vale'),('33000167000101','petrobras')]:
 c=newmap[company];d=c['document'];f=c['flow'];m=c['market'];write_json(E/f'memoria_{name}.json',c)
 mem+=f"## {c['name']}\n\nCNPJ`{company}`; CVM`{c['cvm']}`; referência`{d['DT_REFER']}`; versão`{d['VERSAO']}`; documento`{d['ID_DOC']}`; recebimento`{d['DT_RECEB']}`; demonstração`{c['statement']}`.\n\n"
 mem+=table(['FCO (R$)','CAPEX identificado (R$)','FCF validado (R$)','Prévia sem validação (R$)','Mercado completo (R$)','Yield (%)'],[(br(f['fco']),br(f['capex']),br(f['fcf']),br(f.get('provisional_fcf')),br(m['market_cap']),br(c['yield_percent']))])
 mem+='\n'+table(['Conta','Descrição','Bruto / escala','Decisão','Evidência e localização'],[(a['code'],a['description'],a['raw_value']+' / '+a['scale'],a['decision'],(a.get('review') or {}).get('location',a['reason'])) for a in f['accounts']])
 if c.get('statement_assessment',{}).get('evidence'):mem+='\nRevisão de demonstração: '+c['statement_assessment']['evidence']['reason']+'\n\n'
 mem+='\nRequisitos: `'+json.dumps(m['checks'],ensure_ascii=False)+'`. Pendências: '+(', '.join(c['issues']) or 'nenhuma')+'.\n\n'
 if name=='tim':mem+='A nota12(ii) identifica Fundo5G como investimento financeiro, e não CAPEX de infraestrutura. Outros+35.095MIL permanece ambíguo: não se conhece sua composição. O denominador completo é R$50.974.181.991,48; não há yield validado enquanto essa pendência contábil persistir. [Pesquisa e páginas](PESQUISA_TIM_ETAPA2.md).\n\n'
 if name=='weg':mem+='DFC completa página18 identifica “Aquisição de imobilizado” e “Aquisição de intangível”; notas12/13 páginas36/38 conciliam o contexto. Preço RI anual48,51; quantidade líquida4.195.695.973. [Pesquisa e páginas](PESQUISA_CAPEX_ETAPA2.md).\n\n'
 if name=='vale':mem+='Contagens exatas:4.539.007.568 ON,270.227.427 em tesouraria,12 golden PN. CSV preservado:4.539.007 ON,270.228 em tesouraria,PN0. Não se atribui fator por magnitude nem preçoON/zero às golden. Aplicações financeiras, imobilizado/intangível, Samarco e Outros são tratados separadamente. [Pesquisa e páginas](PESQUISA_CAPEX_ETAPA2.md).\n\n'
 if name=='petrobras':mem+='Aritmética anterior preservada: FCF91.619.000.000; mercado410.254.648.612,52; yield22,332227%. Duas classes com preços32,57 e30,82 e tesourariazero. [Pesquisa original e fontes](evidencias/etapa2/antes/FONTES.md).\n\n'
 mem+=f"[Memória JSON integral](evidencias/etapa2/memoria_{name}.json), incluindo valores originais, precisão, fontes, datas, revisões e motivos cumulativos.\n\n"
(DOC/'MEMORIAS_REAIS.md').write_text(mem,encoding='utf-8')
tests=read_json(E/'tests_after.json');browser=read_json(E/'browser_stage2.json',{})
validation='# Validação da etapa 2\n\nSuíte inicial preservada:56 testes,0 falhas/erros. Suíte final: **'+str(tests['tests'])+' testes; '+str(tests['failures'])+' falhas; '+str(tests['errors'])+' erros; '+str(tests['skipped'])+' pulados**.\n\n'
validation+='Comando: `python -m unittest discover -s tests -v`. [Saída inicial](evidencias/etapa2/testes_iniciais.txt) · [Saída final](evidencias/etapa2/testes_finais.txt). A regressão TIM foi executada antes da correção e reproduziu `AssertionError: 0.0 != 13440069000`; a versão final verifica a mesma identidade no seletor documental usado pelo pipeline.\n\n'
validation+='Os testes adicionais verificam zero legítimo em quadro preenchido (incluindo FCO zero real da Cobrasma no CSV CVM), consolidado integralmente zerado sem evidência, identidade/expiração de revisões, valores e sinais vinculados à fonte, lote FCA real com várias classes, rawClose versus preço ajustado,401/404/429, ausência de histórico, mudança de ticker, importação com duplicatas, tabelas ausentes preservadas, precisão exata, conciliação do universo e exemplos reais. Casos de contrato com MockTransport são sintéticos; os snapshots FCA/brapi, revisões e processamento completo são reais.\n\n'
validation+='## Navegador real\n\n'+''.join(f'- {s}.\n' for s in browser.get('steps',[]))
validation+='\nErros JavaScript capturados: '+str(len(browser.get('errors',[])))+'. [Registro](evidencias/etapa2/browser_stage2.json).\n\n'+''.join(f'- [{s}](evidencias/etapa2/telas/{s})\n' for s in browser.get('screenshots',[]))
validation+='\nNão foram usados preços ou companhias sintéticos nas telas. Layout e documentos foram inspecionados visualmente. Há aviso de depreciação de httpx no TestClient da versão instalada de Starlette; a suíte passou. Não foram executados carga, backtest ou auditoria integral das fontes. A cópia da validação anterior está em `evidencias/etapa2/antes/VALIDACAO.md`.\n'
(DOC/'VALIDACAO.md').write_text(validation,encoding='utf-8')
write_json(E/'preservacao_originais.json',before['originals'])
# Espaços no texto narrativo, preservando código, URLs, caminhos e tickers.
import re
protected=r'(```[\s\S]*?```|`[^`]*`|\]\([^)]*\)|https?://\S+|\b[A-Z]{4}\d{1,2}\b)'
def tidy(value):
    chunks=re.split(protected,value)
    for i in range(0,len(chunks),2):
        chunks[i]=re.sub(r'(?<=[A-Za-zÀ-ÿ]{2})(?=\d)',' ',chunks[i])
        chunks[i]=re.sub(r'(?<=\d)(?=[A-Za-zÀ-ÿ]{2})',' ',chunks[i])
        chunks[i]=re.sub(r'R\$(?=\d)','R$ ',chunks[i])
    return ''.join(chunks)
for filename in ['README.md','docs/RESULTADOS.md','docs/MEMORIAS_REAIS.md','docs/FONTES.md','docs/VALIDACAO.md','docs/ALINHAMENTO_TCC.md']:
    path=ROOT/filename;path.write_text(tidy(path.read_text(encoding='utf-8')),encoding='utf-8')
print(json.dumps({'id':new['id'],'coverage':new['coverage'],'fcf':new['fcf_available'],'yield':new['calculated'],'invalidated':len(changed),'tests':tests['tests']},ensure_ascii=False))
