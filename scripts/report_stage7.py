"""Relatórios e matrizes: fatos registrados, elegibilidade temporal e causas."""
from pathlib import Path
from collections import Counter, defaultdict
import csv
import copy
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import latest_run,read_json,write_json,digest,now
from fcf.eligibility import assess_eligibility
from fcf.blockers import blocker_tree
from fcf.blockers import LABELS,ORDER
from fcf.diagnostics import requirements_audit,matrix_csv
from fcf.normalization import cnpj

OUT=ROOT/'docs/evidencias/etapa7'


def table(headers,rows):
    clean=lambda v:str(v).replace('|',' / ').replace('\n',' ')
    return '| '+' | '.join(headers)+' |\n| '+' | '.join('---' for _ in headers)+' |\n'+''.join('| '+' | '.join(clean(v) for v in row)+' |\n' for row in rows)


def br(v):
    return 'pendente' if v is None else f'{v:,.2f}'.replace(',','_').replace('.',',').replace('_','.')


def csv_file(path,rows):
    if not rows:return
    with path.open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]),delimiter=';');writer.writeheader()
        for row in rows:
            values={k:json.dumps(v,ensure_ascii=False,allow_nan=False) if isinstance(v,(dict,list)) else v for k,v in row.items()}
            writer.writerow({k:"'"+v if isinstance(v,str) and v.startswith(('=','+','-','@','\t','\r')) else v for k,v in values.items()})


def annotated_before(run,bundle):
    result=copy.deepcopy(run)
    source=run.get('collection',{}).get('files',{}).get('cad_cia_aberta.csv',{})
    path=ROOT/source['snapshot'];assert digest(path)==source['sha256']
    registry=defaultdict(list)
    with path.open(encoding='latin-1',newline='') as stream:
        for r in csv.DictReader(stream,delimiter=';'):registry[cnpj(r['CNPJ_CIA']),r['CD_CVM'].zfill(6)].append(r)
    for c in result['companies']:
        target=run['as_of'] if run['scenario']=='latest' else c['document']['DT_REFER']
        e=assess_eligibility(bundle,c['document'],registry[c['cnpj'],c['cvm'].zfill(6)],c['market'],run['scenario'],target,source)
        c['eligibility']=e;c['trading_status']=e['trading']['status'];c['blockers']=blocker_tree(c['issues'],e)
    return result


def main():
    baseline=read_json(OUT/'baseline.json')
    for path,sha in {**baseline['previous_run_files'],**baseline['originals']}.items():assert digest(ROOT/path)==sha,path
    before={s:read_json(ROOT/'data/runs'/rid/'results.json') for s,rid in baseline['runs'].items()}
    after={s:latest_run(s) for s in before}
    assert all(after[s]['id']!=before[s]['id'] for s in before),'Reprocesse os dois cenários.'
    prior_bundle=read_json(OUT/'bundle_before.json');audits={};metrics=[];changes=[];yield_diffs=[];all_cases=[];queue=[]
    for s in before:
        for phase,run in [('before',annotated_before(before[s],prior_bundle)),('after',after[s])]:
            bundle=prior_bundle if phase=='before' else read_json(ROOT/'data/runs'/run['id']/'market_bundle.json')
            audit=requirements_audit(run['companies'],bundle,s);audits[phase,s]=audit
            write_json(OUT/f'matrix_{phase}_{s}.json',audit)
            (OUT/f'matrix_{phase}_{s}.csv').write_text(matrix_csv(audit),encoding='utf-8')
        b,a=audits['before',s],audits['after',s]
        for label,key in [('Universo consultável','universe'),('FCF anual válido no universo','fcf_available'),('Capitalização validada no universo','market_complete'),('Yield registrado no universo','calculated')]:
            metrics.append((s,label,before[s][key],after[s][key]))
        for label,fn in [
            ('Elegíveis comprovadas',lambda r:(r['eligibility'] or {}).get('state')=='eligible'),
            ('Elegibilidade em revisão',lambda r:(r['eligibility'] or {}).get('state')=='review'),
            ('Fora do ranking por evidência',lambda r:(r['eligibility'] or {}).get('state')=='ineligible'),
            ('Identidade de ação resolvida',lambda r:r['trading_status']=='equity_identified'),
            ('Ação declarada, identidade pendente',lambda r:r['trading_status']=='equity_declared_unresolved'),
            ('Falta de cobertura de negociação',lambda r:r['trading_status']=='coverage_missing')]:
            metrics.append((s,label,sum(fn(r) for r in b['rows']),sum(fn(r) for r in a['rows'])))
        for label,key in [('FCF entre elegíveis','fcf'),('Identidade entre elegíveis','identity'),('Quantidades entre elegíveis','quantities'),('Preços entre elegíveis','prices'),('Eventos entre elegíveis','events'),('Vigência entre elegíveis','capital_date')]:
            metrics.append((s,label,b['summary']['eligible']['counts'][key],a['summary']['eligible']['counts'][key]))
        for label,fn in [('Capitalização entre elegíveis',lambda r:r['market_cap'] is not None),('Yield entre elegíveis',lambda r:r['yield_percent'] is not None)]:
            metrics.append((s,label,sum(fn(r) and r['eligibility']['eligible'] for r in b['rows']),sum(fn(r) and r['eligibility']['eligible'] for r in a['rows'])))
        metrics.append((s,'FCF ∩ identidade ∩ quantidades ∩ preços',b['summary']['cvm']['quartet_count'],a['summary']['cvm']['quartet_count']))
        old={c['cnpj']:c for c in before[s]['companies']}
        for c in after[s]['companies']:
            p=old[c['cnpj']]
            delta={key:{'before':x,'after':y} for key,x,y in [
                ('document',p['document'],c['document']),('fco',p['flow']['fco'],c['flow']['fco']),
                ('capex',p['flow']['capex'],c['flow']['capex']),('fcf',p['flow']['fcf'],c['flow']['fcf']),
                ('market_cap',p['market']['market_cap'],c['market']['market_cap']),('yield_percent',p['yield_percent'],c['yield_percent'])] if x!=y}
            if delta:changes.append({'scenario':s,'cnpj':c['cnpj'],'name':c['name'],'changes':delta,'document':c['document'],'issues':c['issues'],'eligibility':c['eligibility']})
            if p['yield_percent'] is not None or c['yield_percent'] is not None:
                yield_diffs.append({'scenario':s,'cnpj':c['cnpj'],'name':c['name'],'before_yield':p['yield_percent'],'after_yield':c['yield_percent'],
                    'changed':p['yield_percent']!=c['yield_percent'],'fco':c['flow']['fco'],'capex':c['flow']['capex'],'fcf':c['flow']['fcf'],
                    'market_cap':c['market']['market_cap'],'document':c['document'],'issues':c['issues'],'eligibility':c['eligibility']})
            all_cases.append({'scenario':s,'cnpj':c['cnpj'],'name':c['name'],'primary_cause':c['blockers']['primary']['requirement'],
                'primary_details':c['blockers']['primary'],'causes':c['blockers']['causes'],'consequences':c['blockers']['consequences'],
                'eligibility':c['eligibility'],'document':c['document'],'fcf':c['flow']['fcf'],'market_cap':c['market']['market_cap'],
                'yield_percent':c['yield_percent'],'all_issues':c['issues']})
            if s=='current' and c['flow']['fcf'] is None:
                for account in c['flow']['accounts']:
                    if not account.get('blocks_fcf'):continue
                    queue.append({'priority':0 if c['market']['market_cap'] is not None else 1 if c['eligibility']['eligible'] else 2,
                        'cnpj':c['cnpj'],'name':c['name'],'document':c['document'],'statement':c['statement'],
                        'market_cap':c['market']['market_cap'],'eligibility':c['eligibility']['state'],'account':account,
                        'needed':'Abertura dos desembolsos brutos operacionais de caixa e dos componentes financeiros/societários da rubrica, vinculada ao documento, versão e período; ou valor necessário declarado quando ausente.'})
    queue.sort(key=lambda r:(r['priority'],r['account']['code'],r['cnpj']))
    write_json(OUT/'changes.json',changes);write_json(OUT/'yield_comparison.json',yield_diffs)
    csv_file(OUT/'yield_comparison.csv',yield_diffs);csv_file(OUT/'primary_causes_by_company.csv',all_cases)
    write_json(OUT/'primary_causes_by_company.json',all_cases);csv_file(OUT/'accounting_queue.csv',queue);write_json(OUT/'accounting_queue.json',queue)
    cohort=[]
    for s in before:
        ids={r['cnpj'] for r in audits['before',s]['rows'] if all(r['requirements'][k] for k in ('fcf','identity','quantities','prices')) and r['yield_percent'] is None}
        for r in audits['after',s]['rows']:
            if r['cnpj'] in ids:cohort.append(r)
        pending=[r for r in audits['after',s]['rows'] if r['yield_percent'] is None and all(r['requirements'][k] for k in ('fcf','identity','quantities','prices'))]
        write_json(OUT/f'candidates_after_{s}.json',pending);csv_file(OUT/f'candidates_after_{s}.csv',pending)
    write_json(OUT/'original_candidates_after.json',cohort);csv_file(OUT/'original_candidates_after.csv',cohort)
    full={s:[c for c in run['companies'] if c['yield_percent'] is not None] for s,run in after.items()}
    write_json(OUT/'complete_yield_memories.json',{'runs':{s:r['id'] for s,r in after.items()},'companies':full})
    tests=read_json(OUT/'tests_after.json',{});browser=read_json(OUT/'browser.json',{})
    summary={'checked_at':now(),'before':baseline['runs'],'after':{s:r['id'] for s,r in after.items()},'metrics':metrics,
        'yield_changes':[c for c in yield_diffs if c['changed']],'financial_changes':len(changes),
        'primary_causes':{s:dict(Counter(c['primary_cause'] for c in all_cases if c['scenario']==s)) for s in before},
        'eligibility_policy':'equity-ranking-temporal-v1','tests':tests,'browser':browser,
        'baseline_pointers_match_requested':baseline['requested_baseline']==baseline['runs'],'old_runs_and_originals_verified':True}
    write_json(OUT/'comparison.json',summary)
    links='[Matriz retrospectiva](evidencias/etapa7/matrix_after_current.csv), [matriz último fechamento](evidencias/etapa7/matrix_after_latest.csv), [causa principal e diagnóstico integral por CNPJ](evidencias/etapa7/primary_causes_by_company.csv).'
    text='# Auditoria de identidade, capital e elegibilidade — etapa 7\n\n'
    text+='Os ponteiros informados foram confirmados sem execução posterior não registrada. Baseline: '+', '.join(f'`{s}: {rid}`' for s,rid in baseline['runs'].items())+'. Finais: '+', '.join(f'`{s}: {r["id"]}`' for s,r in after.items())+'. `current` é o **retrospectivo**, não uma avaliação atual.\n\n'
    text+='As [execuções intermediárias desta auditoria](evidencias/etapa7/intermediate_runs.json) e seus hashes foram preservados, além dos snapshots usados no baseline. [Verificação final dos artefatos](evidencias/etapa7/artifacts_checked.json).\n\n'
    text+=table(['Cenário','Medida','Antes','Depois'],metrics)+'\n'+links+'\n\n'
    text+='As medidas de elegibilidade do antes foram reaplicadas aos snapshots antigos pela política nova, sem alterar suas execuções. O total consultável é um catálogo histórico CVM, não o número de ações negociáveis. Cadastro ativo isolado não basta; falta de cobertura ou ticker rejeitado não comprova ausência de ações. O retrospectivo usa fatos pertinentes à referência/pregão, sem aplicar cancelamento posterior como veto ao passado. Situações sem evidência continuam em revisão. Nenhum setor ou nome de companhia é excluído automaticamente.\n\n'
    text+='## Causas principais mutuamente exclusivas\n\n'
    text+=table(['Causa / grupo','Retrospectivo antes','Retrospectivo depois','Último antes','Último depois'],[
        (LABELS[key],*[audits[p,s]['summary']['cvm']['primary_causes'].get(key,0) for s in ['current','latest'] for p in ['before','after']])
        for key in ORDER if any(audits[p,s]['summary']['cvm']['primary_causes'].get(key,0) for p in ['before','after'] for s in before)])+'\n'
    text+='Cada coluna soma o universo consultável, incluindo o estado completo. Elegibilidade agrega os motivos documentados de exclusão ou revisão; o motivo específico e a fonte estão por CNPJ no CSV, sem converter desconhecido em ausência. As consequências não entram novamente nessa contagem.\n\n'
    text+='Os requisitos financeiros brutos permanecem disponíveis para diagnóstico. Para uma companhia fora do ranking por evidência, eles não constituem uma nova exigência de habilitação. Quando ainda faltam classe, posição ou pregão, o intervalo de eventos não está definido; primeiro é necessário obter esses componentes, sem exigir um histórico genérico de eventos.\n\n'
    text+='## Correções comprovadas\n\n'
    text+='O parser FCA aceita o ticker alfanumérico documental e normaliza caixa sem inferir classe pelo sufixo, preservando o original. B3SA3 e tgma3→TGMA3 foram recuperados nos dois anos; B1003 também foi recuperado documentalmente. A política3 migra snapshots locais e separa versão do parser, processamento, coleta e referência. Atualização é explícita, com TTL7dias, uma tentativa por ano, HTTP condicional e resguardo após falha; abrir telas não consulta a rede. [Migração e regressões](evidencias/etapa7/identity/README.md).\n\n'
    text+='A coleta e importação de capital conservam fatos por identidade documental, classe, data, fonte e revisão. Todos os 47 grupos multidata encontrados no baseline foram preservados. Concordância permite usar uma posição com todas as fontes acessíveis; divergência na mesma data não é resolvida pela ordem de chegada. Revisões explícitas têm escopo documentado. O adaptador nativo XML/PDF recebe manifesto genérico, verifica identidade/escala/contagens e usa ITR somente para capital, sem inserir FCO/CAPEX trimestral. [Coleta genérica e limitações](evidencias/etapa7/capital/native/report.json).\n\n'
    text+='O mercado distingue indisponível, parcial, completo e inválido. Zero no acumulador sem componentes deixou de ser classificado como capitalização completa não positiva. Zero completo comprovado continua inválido para o denominador. As causas são agrupadas por requisito; consequências e lista integral permanecem no JSON, CSV e detalhe. A causa principal conta cada companhia uma vez, nesta ordem: elegibilidade, identidade, documento anual, FCF, quantidades, preços, eventos, vigência, valor inválido e outros.\n\n'
    text+='## Evidências novas e requisitos restantes\n\n'
    text+='As candidatas atuais com os quatro componentes iniciais estão em [retrospectivo](evidencias/etapa7/candidates_after_current.csv) e [último fechamento](evidencias/etapa7/candidates_after_latest.csv), com intervalos, fontes e requisitos individuais. As coortes originais também foram preservadas. Não há novos yields completos; as melhorias de cobertura não substituem a comprovação temporal.\n\n'
    text+='Tegma: DFP155185 v1, posição31/12/2025, nota19p64–65: 66.002.915ON emitidas e65.143ON em tesouraria, líquidas65.937.772. O CSV declarava65.143PN emitidas e tesouraria0; a correção é documental de campos, não fator de magnitude. O mensal próprio prova a tesouraria em dezembro; o transporte das emitidas até30/12 continua separado. B3: DFP154935 v1, nota12p76–77:5.266.500.000ON emitidas e231.938.708 em tesouraria; mensal próprio fecha231.938.709. A diferença de uma ação não foi ignorada. [Conclusões e fontes oficiais novas](evidencias/etapa7/research/RESEARCH.md), [manifesto com URLs e hashes](evidencias/etapa7/research/new_source_manifest.json).\n\n'
    text+='TIM permanece sem composição da rubrica6.02.04 “Outros”35.095MIL. SãoMartinho mantém a abertura de caixa de plantio/tratos6.02.03 e a separação dos componentes de NovaEgito6.02.09; adições patrimoniais não são automaticamente desembolsos. As fontes oficiais novas não demonstraram a decomposição necessária. A devolução de capital6.02.08 já estava resolvida e não foi reapresentada como pendência. [Fila de rubricas, priorizada por mercado pronto e elegibilidade](evidencias/etapa7/accounting_queue.csv). Zeros válidos, nulos, hierarquias e compensações conservaram o tratamento da revisão anterior.\n\n'
    text+='[Coorte original pendente, com intervalos por classe e informação faltante](evidencias/etapa7/original_candidates_after.csv). A revisão documental não encontrou posição exatamente no pregão nas19+37 candidatas originais. Os intervalos efetivos permanecem necessários: não foram criados por ano nominal, nem se aceitou resposta de API vazia como inexistência de eventos. Emitidas e tesouraria exigem prova própria até o fechamento; aprovação/divulgação não foi convertida em vigência. Falha do parser, fonte indisponível, conflito e ausência comprovada são registrados separadamente. O índice IPE recolhido em14/11 tinha Last-Modified08/11: não certifica publicações09–13/11 fora desse catálogo.\n\n'
    text+='As novas coletas CVM/identidade e yfinance estão em [collection.json](evidencias/etapa7/collection.json) e [consulta adicional de tickers](evidencias/etapa7/collection_additional_tickers.json). Alguns preços são snapshots anteriores; pedido, pregão e coleta permanecem separados por classe. Não são apresentados como cotação atual apenas por reprocessamento.\n\n'
    text+='A revisão B100 limita B1003 à eficácia comprovada de08/04/2026; a aprovação/divulgação31/03 não foi usada como início. O FCA original e ADMF3 em2025 foram conservados. Um comunicado04/02/2026 identifica ADMF3, mas não comprova sozinho todo o intervalo anterior; onde falta delimitação a identidade permanece em revisão. [Revisão temporal aplicada](evidencias/etapa7/identity/b100_period_review_registered.json).\n\n'
    text+='## Resultados completos e diferenças\n\n'+table(['Companhia','Cenário','Yield antes %','Yield depois %','Mudou'],[(r['name'],r['scenario'],r['before_yield'],r['after_yield'],r['changed']) for r in yield_diffs])
    text+='\n[Memória integral dos yields completos](evidencias/etapa7/complete_yield_memories.json), [diferenças de componentes/documentos](evidencias/etapa7/changes.json), [comparação estruturada](evidencias/etapa7/comparison.json). Não há meta de resultados nem preservação forçada quando a fonte demonstra correção.\n'
    (ROOT/'docs/RESULTADOS.md').write_text(text,encoding='utf-8')
    validation='# Validação — etapa 7\n\n'+table(['Verificação','Resultado'],[('Testes',tests.get('tests')),('Falhas',tests.get('failures')),('Erros',tests.get('errors')),('Ignorados',tests.get('skipped')),('Navegador',browser.get('passed')),('Snapshots anteriores e originais','SHA-256 preservados')])
    validation+='\n[Log dos testes](evidencias/etapa7/tests_after.txt), [resultado estruturado](evidencias/etapa7/tests_after.json), [navegador e telas](evidencias/etapa7/browser.json), [integridade de fontes, matrizes e componentes](evidencias/etapa7/artifacts_checked.json). Regressões RED: [identidade/cache](evidencias/etapa7/identity/tests_red.txt), [capital/importação](evidencias/etapa7/capital/tests_before.txt), [falso zero de mercado](evidencias/etapa7/market_states_red.txt), [associação documental e prova de elegibilidade](evidencias/etapa7/document_binding_red.txt).\n\n'
    validation+='Os testes exercitam ZIP FCA real sintético (B3SA3, tgma3, controle e inválidos), migração/TTL/304/falha, coleta de capital anual+posterior, importação/idempotência/revisões/conflitos, falta de quantidade versus zero completo, elegibilidade histórica versus situação atual, causas exclusivas, zeros válidos/nulos/compensações e seleção anual. A suíte inclui os testes IPE preservados em docs/evidencias/etapa5/historical.\n\n'
    validation+='Comandos: `python -m unittest discover -s tests`; incluir `test_ipe_selection` no PYTHONPATH para a contagem integral. `node --check web/app.js`; `python scripts/validate_stage7_browser.py`; `python scripts/report_stage7.py`. Coletas e processamentos foram registrados, sem prometer testes ou consultas não executados.\n'
    (ROOT/'docs/VALIDACAO.md').write_text(validation,encoding='utf-8')
    memory='# Memórias de cálculo — etapa 7\n\n'
    memory+='Os componentes completos, contas originais/escala/moeda, períodos anuais, quantidades por classe, fontes, pregões, eventos e elegibilidade estão no [JSON integral dos resultados completos](evidencias/etapa7/complete_yield_memories.json). [Diferenças auditáveis](evidencias/etapa7/yield_comparison.csv). ITR é somente fonte de capital.\n\n'
    for s,companies in full.items():
        for c in companies:
            d=c['document'];f=c['flow'];m=c['market']
            memory+=f'## {c["name"]} — {s}\n\nCNPJ `{c["cnpj"]}`, documento `{d["ID_DOC"]}`, versão `{d["VERSAO"]}`, referência `{d["DT_REFER"]}`, recebimento `{d["DT_RECEB"]}`. Período anual: `{f["period"]}`. [Documento CVM]({d["LINK_DOC"]}).\n\n'
            memory+=table(['FCO BRL','CAPEX BRL','FCF BRL','Capitalização BRL','Yield %'],[(br(f['fco']),br(f['capex']),br(f['fcf']),br(m['market_cap']),c['yield_percent'])])+'\n'
            memory+=table(['Classe','Ticker','Emitidas','Tesouraria','Posição','Pregão','Preço BRL','Fonte quantidade','Fonte preço'],[(x['class_id'],x.get('ticker'),x.get('issued_exact',x.get('issued')),x.get('treasury_exact',x.get('treasury')),x.get('position_date') or m.get('position_date'),x.get('price_date'),x.get('price'),x.get('quantity_source') or (m.get('evidence') or {}).get('capital_scale_source'),x.get('price_source')) for x in m['classes']])+'\n'
            memory+=table(['Conta','Descrição original','Valor bruto / escala / moeda','Normalizado BRL','Classificação econômica','Impacto / justificativa'],[(x['code'],x['description'],f"{x['raw_value']} / {x['scale']} / {x['currency']}",br(x['value_brl']),x.get('economic_decision',x['decision']),x.get('calculation_message','')+'; '+x['reason']) for x in f['accounts']])+'\n'
    (ROOT/'docs/MEMORIAS_REAIS.md').write_text(memory,encoding='utf-8')
    readme='# Observatório FCF — auditoria de identidade, capital e elegibilidade\n\nAplicação local do TCC: DFP anual CVM e capitalização conciliada por classe. `current` é o retrospectivo; `latest` combina a última DFP anual com os pregões efetivamente retornados. O catálogo histórico consultável permanece separado das companhias elegíveis ao ranking.\n\n[Resultados e comparação](docs/RESULTADOS.md) · [Validação](docs/VALIDACAO.md) · [Memórias](docs/MEMORIAS_REAIS.md) · [Fontes](docs/FONTES.md).\n\n## Executar\n\n```powershell\n.\\.venv\\Scripts\\python.exe -m fcf.cli serve\n.\\.venv\\Scripts\\python.exe -m fcf.cli process\n.\\.venv\\Scripts\\python.exe -m fcf.cli process --scenario latest\n```\n\nAplicação: http://127.0.0.1:8000. Instalação: Python3.11+, `python -m venv .venv` e `.venv/Scripts/python.exe -m pip install -e .`. Atualização explícita com preços: `python -m fcf.cli process --market-provider yfinance`. Abrir telas não coleta dados. `python scripts/report_results.py` atualiza os relatórios a partir dos runs preservados.\n\n## Políticas e consulta\n\n- Última entrega anual por companhia, incluindo reapresentações; ITR/TTM não substituem o numerador.\n- Ticker documental normalizado, classe comprovada; FCA parser3 e atualização controlada, sem inferência de espécie pelo sufixo.\n- Posições múltiplas preservadas por data/documento/fonte; conflitos não usam último registro como decisão.\n- Cadastro ativo não basta para elegibilidade. Estado atual não veta um passado anterior à sua vigência. Desconhecido permanece revisão.\n- Requisitos de quantidade, preço bruto BRL, eventos e vigência continuam necessários. marketCap/sharesOutstanding do fornecedor ficam em diagnóstico separado.\n- Zero declarado válido não é nulo nem classificação automaticamente excluída; compensações e DFC vazia conservam bloqueios.\n\nAPI: `/api/companies?scenario=current&eligibility=eligible`; filtros independentes `registry` e `trading`; `/api/requirements?scenario=current&format=csv`; `/api/export?scenario=latest&format=json`. JSON/CSV mantêm causa principal, causas agrupadas, consequências e diagnóstico integral.\n\n[Baseline e snapshots da revisão](docs/evidencias/etapa7/baseline.json), [pesquisa documental](docs/evidencias/etapa7/research/RESEARCH.md). Originais, runs e pacotes anteriores são preservados. A documentação anterior está arquivada em [README anterior](docs/evidencias/etapa7/antes/README.md).\n'
    readme+='\n## Extração documental de capital\n\nInstale `pip install -e ".[documents]"` para o adaptador XML/PDF (pdfplumber0.11.10 testado). `python scripts/reconcile_native_capital7.py --manifest CAMINHO.json` recebe fontes registradas por URL, hash e identidade documental. O padrão descobre pacotes preservados e produz saída isolada; a ausência de unidade/identidade ou dependência é diagnóstico, sem liberar quantidades.\n'
    (ROOT/'README.md').write_text(readme,encoding='utf-8')
    print(json.dumps({'after':summary['after'],'yield_changes':summary['yield_changes'],'tests':tests,'metrics':metrics},ensure_ascii=True)[:2600])


if __name__=='__main__':main()
