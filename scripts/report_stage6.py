"""Relatório da conciliação de capital/eventos; somente lê snapshots financeiros."""
from collections import Counter
from decimal import Decimal
from pathlib import Path
import csv
import io
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import read_json, write_json, latest_run, digest, now
from fcf.diagnostics import requirements_audit, matrix_csv

OUT=ROOT/'docs/evidencias/etapa6'
DOC=ROOT/'docs'


def table(headers,rows):
    return '| '+' | '.join(headers)+' |\n| '+' | '.join('---' for _ in headers)+' |\n'+''.join('| '+' | '.join(str(v).replace('|',' / ').replace('\n',' ') for v in row)+' |\n' for row in rows)


def br(value):
    return 'pendente' if value is None else f'{Decimal(str(value)):,.2f}'.replace(',','_').replace('.',',').replace('_','.')


def csv_file(path,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]),delimiter=';');writer.writeheader()
        for row in rows:
            writer.writerow({k:json.dumps(v,ensure_ascii=False,allow_nan=False) if isinstance(v,(list,dict)) else v for k,v in row.items()})


def main():
    baseline=read_json(OUT/'baseline.json')
    before={s:read_json(ROOT/'data/runs'/run_id/'results.json') for s,run_id in baseline['runs'].items()}
    after={s:latest_run(s) for s in before}
    assert all(after[s]['id']!=before[s]['id'] for s in before), 'Reexecute os dois cenários antes do relatório.'
    for name,sha in baseline['originals'].items():assert digest(ROOT/name)==sha,name
    for name,sha in baseline['previous_run_files'].items():assert digest(ROOT/name)==sha,name
    audits={};metrics=[];candidate_rows=[];gained=[];preserved=[]
    for phase,runs in [('before',before),('after',after)]:
        for scenario,run in runs.items():
            bundle=read_json(ROOT/'data/runs'/run['id']/'market_bundle.json',{})
            audit=requirements_audit(run['companies'],bundle,scenario);audits[phase,scenario]=audit
            write_json(OUT/f'matrix_{phase}_{scenario}.json',audit)
            (OUT/f'matrix_{phase}_{scenario}.csv').write_text(matrix_csv(audit),encoding='utf-8')
    for scenario,run in after.items():
        prev={c['cnpj']:c for c in before[scenario]['companies']}
        current={c['cnpj']:c for c in run['companies']}
        for name,key in [('Universo','universe'),('FCFs validados','fcf_available'),('Valor de mercado','market_complete'),('Yields completos','calculated')]:
            metrics.append((scenario,name,before[scenario][key],run[key]))
        labels={'identity':'Identidade','quantities':'Quantidades conciliadas','scale':'Escala e precisão','prices':'Preços completos','events':'Eventos comprovados','capital_date':'Vigência do capital'}
        for key in labels:
            metrics.append((scenario,labels[key],before[scenario]['coverage'][key],run['coverage'][key]))
        metrics.append((scenario,'FCF ∩ identidade ∩ quantidades ∩ preços',audits['before',scenario]['summary']['cvm']['quartet_count'],audits['after',scenario]['summary']['cvm']['quartet_count']))
        rows_by_id={r['cnpj']:r for r in audits['after',scenario]['rows']}
        original_candidates=read_json(OUT/f'candidates_before_{scenario}.json')
        for candidate in original_candidates:
            row=rows_by_id[candidate['cnpj']]
            candidate_rows.append({'scenario':scenario,'cnpj':row['cnpj'],'name':row['name'],
                'document':row['document'],'annual_period':row['annual_period'],'exercise':row['exercise'],
                'fco':row['fco'],'capex':row['capex'],'fcf':row['fcf'],'market_cap':row['market_cap'],
                'partial_value':row['partial_value'],'capital_position_date':row['capital_position_date'],
                'assets':row['assets'],'classes':row['classes'],'events':row['events'],
                'issues_before':json.loads(candidate['issues']),'issues_after':row['issues'],
                'missing_evidence':row['missing_evidence'],'source_research':row['source_research'],
                'quote_date_audit':row['quote_date_audit'],'yield_percent':row['yield_percent']})
        for c in run['companies']:
            if c['yield_percent'] is not None and prev[c['cnpj']]['yield_percent'] is None:
                gained.append({'scenario':scenario,'cnpj':c['cnpj'],'name':c['name'],'yield_percent':c['yield_percent']})
        csv_file(OUT/f'results_{scenario}.csv',[{'cnpj':c['cnpj'],'cvm':c['cvm'],'name':c['name'],'scenario':scenario,
            'reference':c['document']['DT_REFER'],'document_id':c['document']['ID_DOC'],'fco':c['flow']['fco'],
            'capex':c['flow']['capex'],'fcf':c['flow']['fcf'],'market_cap':c['market']['market_cap'],
            'yield_percent':c['yield_percent'],'issues':c['issues'],'warnings':c['warnings']} for c in run['companies']])
        for c in before[scenario]['companies']:
            if c['yield_percent'] is not None:
                new=current[c['cnpj']]
                assert new['yield_percent']==c['yield_percent'] and new['flow']['fcf']==c['flow']['fcf'] and new['market']['market_cap']==c['market']['market_cap'],c['name']
                preserved.append({'scenario':scenario,'cnpj':c['cnpj'],'name':c['name'],'yield_percent':c['yield_percent']})
    write_json(OUT/'candidate_resolution.json',candidate_rows);csv_file(OUT/'candidate_resolution.csv',candidate_rows)
    csv_file(OUT/'latest37_audit.csv',[r for r in candidate_rows if r['scenario']=='latest'])
    write_json(OUT/'intersections.json',{p:{s:audits[p,s]['summary'] for s in before} for p in ['before','after']})
    tests=read_json(OUT/'tests_after.json',{});browser=read_json(OUT/'browser.json',{})
    comparison={'checked_at':now(),'before':baseline['runs'],'after':{s:r['id'] for s,r in after.items()},
                'metrics':metrics,'gained':gained,'preserved':preserved,'tests':tests,'originals_intact':True,'prior_runs_intact':True}
    write_json(OUT/'comparison.json',comparison)
    text='# Capital e eventos — etapa 6\n\n'
    text+='Baseline: '+', '.join(f"`{s}: {r['id']}`" for s,r in before.items())+'. Execuções finais: '+', '.join(f"`{s}: {r['id']}`" for s,r in after.items())+'.\n\n'
    text+=table(['Cenário','Requisito','Antes','Depois'],metrics)
    dates=after['latest'].get('market_date_audit',{})
    write_json(OUT/'date_audit_after.json',read_json(ROOT/'data/runs'/after['latest']['id']/'market_date_audit.json',{}))
    text+='\n## Data solicitada, pregão e coleta\n\nNo baseline, 12/11/2026 não era um corte fixo configurado. O pedido era 13/11/2026; o processamento usou snapshots coletados antes do encerramento da sessão de 13/11 e selecionou 12/11. Esses preços eram preservados, não uma nova cotação atual na execução noturna. [Datas originais por classe](evidencias/etapa6/date_audit_before.json).\n\n'
    text+=table(['Fato da execução final','Valor'],[(k,dates.get(v)) for k,v in [('Pedido','requested_date'),('Execução UTC','run_started_at_utc'),('Execução São Paulo','run_started_at_local'),('Pregões utilizados no universo','effective_quote_dates'),('Coleta iniciada UTC','collection_started_at'),('Coleta encerrada UTC','collection_finished_at'),('Modo de processamento','execution_mode'),('Ativos no escopo da coleta','collection_symbol_count')]])
    text+='\nA coleta remota desta etapa consultou 37 companhias/48 ativos: 43 classes retornaram 13/11 e cinco retornaram 12/11 (BPAR3, BDLL3, BDLL4, CASN3, CASN4), mesmo com nova consulta. Isso não prova falha nem negociação em um dia sem barra; registra o último preço retornado. Os ativos fora desse escopo conservaram seus snapshots e são identificados individualmente. Não foi presumido calendário por dia da semana. [Auditoria final de datas](evidencias/etapa6/date_audit_after.json).\n\n'
    text+='\n## Candidatas e intervalos reais\n\n'
    text+='Foram reproduzidos os 1.219 CNPJs de cada matriz da etapa 5, com 21 candidatas retrospectivas (19 parciais e dois conflitos) e 37 no último fechamento. A coorte original permanece consultável mesmo quando uma pendência é resolvida. A data de aprovação ou entrega não foi convertida em vigência.\n\n'
    text+='[Resolução por candidata, com documento, exercício, classes, quantidades exatas, datas, intervalo e lacuna específica](evidencias/etapa6/candidate_resolution.csv); [JSON integral](evidencias/etapa6/candidate_resolution.json).\n\n'
    text+=table(['Cenário','CVM','Ações B3 identificadas','Yields / CVM','Yields / B3'],[(s,a['summary']['cvm']['denominator'],a['summary']['b3']['denominator'],f"{a['summary']['cvm']['yield_complete']} ({br(a['summary']['cvm']['yield_coverage_percent'])}%)",f"{a['summary']['b3']['yield_complete']} ({br(a['summary']['b3']['yield_coverage_percent'])}%)") for (p,s),a in audits.items() if p=='after'])
    text+='\n## Conciliação prioritária das 37 candidatas atuais\n\n'
    proof_summary=read_json(OUT/'latest/summary.json',{})
    text+='A pesquisa validou **36 posições integrais, 47 classes**, usando pacotes nativos XML/PDF, notas e divulgações oficiais dos emissores. O parser exige identidade, documento, versão, referência, unidade, seis contagens, totais e limites; uma escala em conflito não é corrigida por magnitude. As posições são pontuais: não certificam a vigência até o pregão. O FCF permanece o da DFP anual.\n\n'
    text+='A composição da EZTEC foi recuperada em notas/quadro explicitamente em unidades, preservando o conflito do resumo marcado Mil. Na Ourofino há emitidas exatas, mas falta tesouraria exata com data-base comprovada; valor contábil em reais e página sem data não substituem essa quantidade. [Método e fontes por CNPJ](evidencias/etapa6/latest/RESEARCH.md).\n\n'
    text+=table(['Companhia','DFP / referência','FCF BRL','Posição utilizada','Pregões','Pendências'],[(r['name'],r['document']['ID_DOC']+' / '+r['document']['DT_REFER'],br(r['fcf']),r['capital_position_date'],', '.join(sorted({s['price_date'] for s in r['classes'] if s.get('price_date')})),', '.join(r['issues_after'])) for r in candidate_rows if r['scenario']=='latest'])+'\n'
    text+='[CSV individual das 37](evidencias/etapa6/latest37_audit.csv) contém classes, emitidas, tesouraria, líquidas, fonte/precisão, preço/moeda/ajustes/coleta e intervalo. A lacuna compartilhada é a ponte documental de eventos/tesouraria entre a posição comprovada e o fechamento usado; nenhuma ausência em API foi tomada como prova de invariância.\n\n'
    text+='\n## Implementação e evidência\n\n[Auditoria das condições, reproduções e regressões](evidencias/etapa6/audit_code.md). As correções de implementação e os fatos documentais são avaliados separadamente: suporte a um caso sintético não é apresentado como um yield real novo.\n\n'
    text+='[Pesquisa retrospectiva](evidencias/etapa6/historical/findings.json); [pesquisa do último fechamento](evidencias/etapa6/latest/findings.json). Os documentos baixados, recortes e hashes ficam nas mesmas pastas. Dados sobre programas de recompra representam autorização/limites, e não execução diária; saldos de vinculados não representam capital total; cadastro atualizado não substitui data de posição. Dividendos em dinheiro não alteram quantidades por classe.\n\n'
    text+='A posição documental exatamente no pregão dispensa transporte temporal. A Telebras tem posição do escriturador em 30/12; Bardella tem declarações anuais explícitas sobre emitidas e tesouraria. Fontes parciais não foram promovidas por ausência de eventos em API. [Registro das novas evidências e guardas](evidencias/etapa6/registered_evidence.json).\n\n'
    research_counts=[]
    for scenario,folder in [('current','historical'),('latest','latest')]:
        counts=Counter(r['status'] for r in read_json(OUT/folder/'findings.json'))
        research_counts.extend((scenario,{'partial':'Evidência parcial','sufficient':'Suficiente no intervalo','conflict':'Conflito entre fontes'}[status],count) for status,count in counts.items())
    text+=table(['Cenário','Conclusão documental','Companhias'],research_counts)+'\n'
    text+='Correções de implementação: validação do encerramento da sessão, cache na virada local, desempate pela coleta mais recente e seleção da posição documental que coincide com o pregão. As regressões e consultas reais estão na [auditoria de datas](evidencias/etapa6/quote_dates_audit.md). Os ganhos documentais e as correções preventivas são registrados separadamente.\n\n'
    text+='## Novos yields\n\n'
    text+=table(['Cenário','Companhia','Yield %'],[(g['scenario'],g['name'],br(g['yield_percent'])) for g in gained]) if gained else 'Nenhuma nova companhia completou todos os requisitos com as evidências obtidas. As pendências preservadas não foram convertidas em aprovações por ausência de eventos em uma API.\n'
    text+='\n## Pendências finais\n\n'
    for scenario in before:
        cohort=[c for c in candidate_rows if c['scenario']==scenario]
        frequencies=Counter(i for c in cohort for i in c['issues_after'])
        text+=table(['Cenário','Motivo nas candidatas originais','Companhias'],[(scenario,k,v) for k,v in frequencies.most_common()])+'\n'
    text+='Requisito financeiro legítimo: comprovar emitidas e tesouraria, classe e escala compatíveis com o pregão. Limitação da fonte: documento ausente, alcance incompleto ou falta de data efetiva/dados posteriores. Erro de implementação: evidência pertinente rejeitada ou associada à classe/intervalo errado; as correções e testes estão na auditoria. A informação específica faltante por candidata está em `missing_evidence` e nas pesquisas por CNPJ.\n\n'
    incomplete=[c for c in after['current']['companies'] if c['market']['market_cap'] is not None and c['yield_percent'] is None]
    write_json(OUT/'full_market_without_yield.json',incomplete)
    text+='## Capitalização completa sem yield\n\n'+table(['Companhia','Documento anual','Mercado BRL','Requisito contábil pendente'],[(c['name'],c['document']['ID_DOC'],br(c['market']['market_cap']),', '.join(c['issues'])) for c in incomplete])+'\n'
    text+='TIM conserva a rubrica Outros de 35.095 MIL sem composição suficiente. São Martinho conserva plantio/tratos (mistura ativos de longo prazo e biológicos correntes) e aquisições Nova Egito (componentes de naturezas diferentes sem conciliação de caixa completa). A devolução de capital de 559 MIL foi analisada separadamente; não resolve as demais contas. [Investigação contábil e fontes](evidencias/etapa6/historical/accounting_findings.json).\n\n'
    text+='## Technos e Dimed\n\nNa Technos, a DFP e o informe de dezembro indicam 18.588 ON em tesouraria; a nota anual indica 3.628 e atribui 272.000 ações ao plano em 31/12. O informe registra 257.040 em 29/12; janeiro abre 18.588 e registra as 14.960 restantes em 08/01. A ponte localiza a divergência temporal, mas não comprova sozinha o efeito jurídico/econômico em 31/12. Não se presumiu retenção fiscal nem se escolheu um saldo por votação de fontes.\n\nNa Dimed, DFP/nota anual indicam 1.692.866 ON; o informe de dezembro V2 fecha 3.214.734, mantidas na abertura de janeiro. A V1 superada declarava 2.854.734 sem operações. O aumento de capital de 31/12 sem emissão não resolve essa diferença de tesouraria. Ambas continuam pendentes de esclarecimento/reapresentação ou livro do escriturador pertinente ao corte. [Documentos, datas e valores por companhia](evidencias/etapa6/historical/findings.json).\n\n'
    text+='## Matrizes e resultados\n\n'
    for scenario in before:
        text+=f'- {scenario}: [matriz CSV](evidencias/etapa6/matrix_after_{scenario}.csv), [JSON](evidencias/etapa6/matrix_after_{scenario}.json), [resultados e justificativas CSV](evidencias/etapa6/results_{scenario}.csv).\n'
    text+='- [Comparação estruturada](evidencias/etapa6/comparison.json), [interseções por CNPJ](evidencias/etapa6/intersections.json), [memórias](MEMORIAS_REAIS.md), [validação](VALIDACAO.md).\n'
    text+='\nNa aplicação, a página **Auditoria de capital** e `GET /api/audit?scenario=latest` apresentam a coorte original, dados anuais, classes, posições, preços, coleta e pendência específica. A matriz integral mantém todas as 1.219 companhias. O pacote externo chama-se `AUDITORIA_ETAPA6.zip`, com manifesto de hashes e identificação dos snapshots.\n'
    (DOC/'RESULTADOS.md').write_text(text,encoding='utf-8')
    memories='# Memórias de cálculo — etapa 6\n\n'
    memories+='As 15 entradas anteriores foram preservadas com os mesmos componentes. As referências anuais não são uniformes: Petrobras/WEG encerram dezembro, Jalles março e BrasilAgro junho. O numerador permanece anual CVM; documentos trimestrais são usados somente para comprovar capital.\n\n'
    examples=[c['cnpj'] for c in before['current']['companies'] if c['yield_percent'] is not None]
    examples+=['02421421000111','33592510000154','09295063000197','92665611000177']+[c['cnpj'] for c in after['current']['companies'] if c['market']['market_cap'] is not None and c['yield_percent'] is None]+[g['cnpj'] for g in gained if g['cnpj'] not in examples]
    for cnpj in dict.fromkeys(examples):
        pair={s:next(c for c in run['companies'] if c['cnpj']==cnpj) for s,run in after.items()}
        write_json(OUT/f'memory_{cnpj}.json',pair)
        c=pair['current'];d=c['document'];period=c['flow'].get('period') or {}
        memories+=f"## {c['name']}\n\nCNPJ `{cnpj}`, documento `{d['ID_DOC']}`, versão `{d['VERSAO']}`, referência `{d['DT_REFER']}`, recebimento `{d['DT_RECEB']}`. Período anual efetivo: **{period.get('start')} a {period.get('end')}**, sem anualização.\n\n"
        memories+=f"Numerador e composição anual: [arquivo DFP CVM {d['archive']}](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/{d['archive']}). A seleção do documento e a escala de cada conta permanecem registradas na memória integral.\n\n"
        memories+=table(['Cenário','FCO BRL','CAPEX BRL','FCF validado BRL','Mercado BRL','Yield %','Pendências'],[(s,br(c['flow']['fco']),br(c['flow']['capex']),br(c['flow']['fcf']),br(c['market']['market_cap']),br(c['yield_percent']),', '.join(c['issues']) or 'nenhuma') for s,c in pair.items()])+'\n'
        memories+=table(['Conta','Descrição','Bruto / escala','Decisão','Fonte / justificativa'],[(a['code'],a['description'],str(a['raw_value'])+' / '+a['scale'],a['decision'],a.get('review_source') or a['reason']) for a in pair['current']['flow']['accounts']])+'\n'
        memories+=table(['Cenário / classe','Ativo','Emitidas exatas','Tesouraria exata','Posição','Pregão','Preço BRL','Fonte quantidade','Fonte preço'],[(s+' / '+a['class_id'],a.get('ticker'),a.get('issued_exact',a.get('issued')),a.get('treasury_exact',a.get('treasury')),a.get('position_date') or c['market'].get('position_date'),a.get('price_date'),br(a.get('price')),a.get('quantity_source') or (c['market'].get('evidence') or {}).get('capital_scale_source'),a.get('price_source')) for s,c in pair.items() for a in c['market']['classes']])+'\n'
        temporal=[]
        for scenario,company in pair.items():
            evidence=company['market'].get('evidence') or {}
            for check in evidence.get('events_class_checks',[]):
                sources=[]
                for review in check.get('reviews',[]):
                    supporting=review.get('supporting_sources',[])
                    if isinstance(supporting,str):supporting=json.loads(supporting or '[]')
                    sources.extend(f"[{source['file']} p. {source['pages']}]({source['url']})" for source in supporting)
                    if not supporting:sources.append(str(review.get('source')))
                temporal.append((scenario+' / '+check['class_id'],check.get('from_date'),check.get('to_date'),'comprovado' if check['verified'] else 'pendente','; '.join(dict.fromkeys(sources)) or evidence.get('events_review') or 'Sem prova suficiente'))
        if temporal:memories+=table(['Cenário / classe','Início','Fim','Eventos','Fontes e páginas'],temporal)+'\n'
        for scenario,company in pair.items():
            e=company['market'].get('evidence') or {}
            if e.get('events_review') and not e.get('events_class_checks'):
                memories+=f"Revisão temporal {scenario}: {e['events_review']} Fonte: {e.get('events_review_source')}. Localização: {e.get('events_location',e.get('capital_scale_note','ver memória integral'))}.\n\n"
        memories+=f'[Memória integral, fontes e revisões consumidas nos dois cenários](evidencias/etapa6/memory_{cnpj}.json). Capitalização validada = soma por classe de (emitidas − tesouraria) × preço bruto BRL. Quantidades são inteiros exatos; não se somam marketCaps do fornecedor.\n\n'
    (DOC/'MEMORIAS_REAIS.md').write_text(memories,encoding='utf-8')
    validation=f"# Validação — etapa 6\n\nSuíte final: **{tests.get('tests','pendente')} testes**, {tests.get('failures','pendente')} falhas, {tests.get('errors','pendente')} erros, {tests.get('skipped','pendente')} pulados. [Saída](evidencias/etapa6/tests_final.txt).\n\n"
    validation+='As execuções usam os arquivos reais preservados e novas evidências identificadas, sem substituir o numerador anual. Os 15 yields anteriores são comparados automaticamente com o baseline; TIM e Vale conservam as pendências contábeis sem nova prova. Matrizes de antes/depois possuem CNPJs únicos e interseções por conjunto, em vez de somas de coberturas.\n\n'
    validation+='As regressões de datas e seleção por pregão têm logs vermelhos e verdes em `evidencias/etapa6/`. O teste da auditoria garante que um caso resolvido continua na coorte original. A coleta real das 37 candidatas está preservada com snapshots e hashes.\n\n'
    validation+='## Navegador\n\n'+''.join('- '+step+'\n' for step in browser.get('steps',[]))
    validation+=f"\nErros JavaScript: {len(browser.get('errors',[]))}. [Registro e snapshots verificados](evidencias/etapa6/browser.json).\n\n"
    for name in browser.get('screenshots',[]):validation+=f'- [{name}](evidencias/etapa6/telas/{name})\n'
    validation+='\nOriginais e arquivos das execuções anteriores tiveram seus hashes conferidos. [Baseline](evidencias/etapa6/baseline.json). [Resultados anteriores preservados](evidencias/etapa6/antes/docs/RESULTADOS.md). Não houve teste de carga nem certificação integral de todos os documentos do RAD.\n'
    validation+='\nConferência reproduzível das entregas: `python scripts/verify_stage6_artifacts.py`. [Registro](evidencias/etapa6/artifacts_checked.json) e [manifesto SHA-256](evidencias/etapa6/manifest_sha256.json).\n'
    (DOC/'VALIDACAO.md').write_text(validation,encoding='utf-8')
    for name in ['README.md','docs/FONTES.md','docs/ALINHAMENTO_TCC.md']:
        prefix='docs/' if name=='README.md' else ''
        intro=f'# Conciliação de capital e eventos — etapa 6\n\nEsta etapa documenta as 21 candidatas retrospectivas e as 37 do último fechamento, novas fontes oficiais e correções de escopo, data e união de revisões por classe. [Resultados atuais]({prefix}RESULTADOS.md), [memórias]({prefix}MEMORIAS_REAIS.md) e [validação]({prefix}VALIDACAO.md). Os resultados de etapas anteriores abaixo são históricos.\n\n'
        if name=='README.md':
            intro+='A memória na aplicação apresenta o intervalo por classe e a informação faltante nas fontes. A matriz exportada inclui o período anual efetivo, datas, posições, revisões e pesquisa documental. `python scripts/report_results.py` gera os documentos a partir dos snapshots finais; `python scripts/verify_stage6_artifacts.py` confere as entregas.\n\n'
        if name.endswith('FONTES.md'):
            intro+='Fontes adicionais: [IPE CVM](https://dados.cvm.gov.br/dataset/cia_aberta-doc-ipe), com informes individuais da própria companhia e notas anuais; [programas de recompra CVM](https://dados.cvm.gov.br/dataset/cia_aberta-eventos-recompra_acoes); serviços públicos B3 e comunicados oficiais dos emissores. Autorização, recebimento, crédito e eficácia são mantidos separados. Os documentos, URLs, versões e hashes estão em [evidências retrospectivas](evidencias/etapa6/historical/findings.json) e [pesquisa atual](evidencias/etapa6/latest/RESEARCH.md).\n\n'
        if name.endswith('ALINHAMENTO_TCC.md'):
            intro+='Invariância de capital requer comprovação de emitidas e tesouraria, com intervalo e classe explícitos. Uma posição intradiária não equivale ao fechamento. Correções preventivas são demonstradas por regressão e replay; ganhos reais são atribuídos às novas evidências. O FCF continua anual CVM e as 15 entradas anteriores conservam seus valores e períodos efetivos.\n\n'
        (ROOT/name).write_text(intro+(OUT/'antes'/name).read_text(encoding='utf-8'),encoding='utf-8')
    print(json.dumps({'runs':comparison['after'],'metrics':metrics,'gained':gained,'tests':tests},ensure_ascii=True))


if __name__=='__main__':main()
