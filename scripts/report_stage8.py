"""Publica a auditoria de cobertura a partir de execuções imutáveis reais."""
from pathlib import Path
from collections import Counter,defaultdict
from decimal import Decimal
import csv,json,shutil,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import read_json,write_json,digest,now,latest_run
from fcf.diagnostics import REQUIREMENTS,requirements_audit,matrix_csv
from fcf.blockers import LABELS,ORDER
from report_stage7 import table,br,csv_file
from coverage_stage8_queue import build
OUT=ROOT/'docs/evidencias/etapa8'


def money(value):return 'ausente' if value is None else 'R$ '+br(value)


def missing_information(row):
    flags=row['requirements'];result=[]
    if not flags['fcf']:
        for a in row['accounts']:
            if a.get('blocks_fcf'):result.append({'requirement':'fcf','account':a['code'],'description':a['description'],
                'raw_value':a['raw_value'],'scale':a['scale'],'needed':'Abrir o fluxo de caixa desta rubrica anual; natureza, desembolso e eventual compensação.','reason':a['reason']})
        if not result:result.append({'requirement':'annual_document_or_fcf','needed':row['accounting_issues'] or row['issues']})
    if not flags['identity']:result.append({'requirement':'identity','needed':'Documento CNPJ/CVM que vincule espécie, classe e ticker ao pregão, sem inferência por nome/sufixo.','available_assets':row['effective_assets']})
    if not flags['quantities']:
        for s in row['classes']:
            if s.get('issued') is None or s.get('treasury') is None or s.get('quantity_conflict'):
                result.append({'requirement':'quantities','class_id':s['class_id'],'ticker':s.get('ticker'),
                    'needed':'Emitidas e tesouraria exatas com unidade e data efetiva; conciliar fontes conflitantes antes de selecionar.',
                    'source':s.get('quantity_source'),'known_issued':s.get('issued'),'known_treasury':s.get('treasury'),'conflict':s.get('quantity_conflict')})
        if not any(r['requirement']=='quantities' for r in result):result.append({'requirement':'quantities','needed':'Reconciliar a composição de todas as classes e precisão/unidade, inclusive classes sem ticker disponível.','raw_capital':row['capital_raw']})
    if not flags['prices']:result.append({'requirement':'prices','needed':'Fechamento compatível em BRL/base da quantidade para todas as classes líquidas positivas.','classes':[{'class_id':s['class_id'],'ticker':s.get('ticker'),'provider_status':s.get('provider_status'),'price':s.get('price'),'date':s.get('price_date')} for s in row['classes'] if s.get('price') is None or s.get('currency')!='BRL' or s.get('adjusted')]})
    intervals=row['events']['class_intervals']
    if not flags['events'] and flags['quantities'] and flags['prices']:
        result.append({'requirement':'events','needed':'Conciliar alterações/invariância de emitidas e tesouraria somente no intervalo definido por classe.','intervals':intervals})
    elif not flags['events']:result.append({'requirement':'events','needed':'Intervalo ainda dependente de posição/preço válidos. Obter esses componentes antes de exigir histórico de eventos.','intervals':intervals})
    return result


def signature(c):
    return {'document':{k:c['document'].get(k) for k in ['ID_DOC','DT_REFER','VERSAO','DT_RECEB']},
        'period':c['flow'].get('period'),'fco':c['flow'].get('fco'),'capex':c['flow'].get('capex'),'fcf':c['flow'].get('fcf'),
        'capital':c['market'].get('market_cap'),'yield':c['yield_percent'],
        'classes':sorted([{k:s.get(k) for k in ['class_id','ticker','issued','treasury','outstanding_exact','position_date','price','price_date','currency','adjusted','value_exact']} for s in c['market'].get('classes',[])],key=lambda s:str(s['class_id']))}


def memory(c,run,row):
    d=c['document'];f=c['flow'];m=c['market'];name=f"{run['scenario']}_{c['cnpj']}"
    path=OUT/'memorias'/f'{name}.md';path.parent.mkdir(exist_ok=True)
    text=f"# {c['name']} — {', '.join(c['tickers'])}\n\nExecução `{run['id']}`, cenário `{run['scenario']}`. CNPJ `{c['cnpj']}`, CVM `{c['cvm']}`.\n\n"
    text+=f"[DFP anual {d['ID_DOC']} v{d['VERSAO']}]({d['LINK_DOC']}), referência `{d['DT_REFER']}`, recebida `{d['DT_RECEB']}`; demonstração `{c['statement']}`, período `{f['period']['start']}` a `{f['period']['end']}`. Não anualizado.\n\n"
    text+=table(['FCO BRL','CAPEX de caixa BRL','FCF BRL','Capitalização BRL','Yield %'],[(br(f['fco']),br(f['capex']),br(f['fcf']),br(m['market_cap']),format(c['yield_percent'],'.10f'))])
    text+='\nFCF = FCO − CAPEX; capitalização = soma, por classe, de (emitidas − tesouraria) × preço compatível. O subtotal 6.02 não integra automaticamente o CAPEX. Valores abaixo são exibidos com arredondamento; JSON conserva os componentes e a precisão usados.\n\n'
    text+=table(['Classe / ativo','Emitidas','Tesouraria','Líquidas','Posição documental','Pregão','Preço BRL','Valor BRL'],[
        (s['class_id']+' / '+str(s.get('ticker')),s.get('issued_exact',s.get('issued')),s.get('treasury_exact',s.get('treasury')),s.get('outstanding_exact'),s.get('position_date'),s.get('price_date'),repr(s.get('price')),br(s.get('value'))) for s in m['classes']])
    for s in m['classes']:
        q=s.get('price_evidence') or {}
        capital_source=s.get('quantity_source') or (m.get('evidence') or {}).get('capital_scale_source')
        capital_location=s.get('quantity_location') or (m.get('evidence') or {}).get('capital_scale_note')
        text+=f"\n**{s['class_id']} / {s.get('ticker')}**. [Identidade]({s.get('identity_source')}); [quantidades]({capital_source}), {capital_location}. Unidade/precisão `{s.get('precision')}`. Documento de capital `{s.get('capital_document_id')}` / `{s.get('capital_document_type')}`, referência da posição `{s.get('source_reference')}`.\n\n"
        text+=f"[Preço]({s.get('price_source')}): pedido `{q.get('requested_date')}`, pregão `{s.get('price_date')}`, coleta `{q.get('collected_at')}`; moeda `{s.get('currency')}`; tratamento `{q.get('adjustment_basis')}`, Close Yahoo `{q.get('yahoo_close')}`, fator posterior `{q.get('split_factor_after_quote')}`, eventos observados até `{q.get('events_observed_through')}`. SHA-256 do conteúdo JSON descomprimido do snapshot yfinance `{q.get('snapshot_sha256')}`; hash do arquivo gzip é conferido separadamente na verificação de artefatos.\n"
    text+='\nConciliações efetivamente aplicáveis ao intervalo:\n\n'
    reviews=row['events'].get('reviews') or []
    if reviews:
        for e in reviews:
            text+=f"- `{e.get('class_id')}` `{e.get('from_date')}` a `{e.get('to_date')}`: {e.get('reason')}. [Fonte]({e.get('source')}), {e.get('location')}; SHA-256 `{e.get('source_sha256')}`."
            if e.get('documentary_judgment'):text+=' Julgamento de alcance: '+e['documentary_judgment']
            text+='\n'
    else:text+=str(row['events'].get('reason'))+'\n'
    text+='\n'+table(['Conta','Descrição original','Original / escala / moeda','Normalizado BRL','Natureza econômica','Contribuição CAPEX BRL','Impacto / justificativa'],[
        (a['code'],a['description'],f"{a.get('raw_value')} / {a.get('scale')} / {a.get('currency')}",br(a.get('value_brl')),a.get('economic_decision',a.get('decision')),br(a.get('capex_contribution')),str(a.get('calculation_message'))+'; '+str(a.get('reason'))) for a in f['accounts']])
    text+=f"\nObservações: {len(f.get('observations',[]))}; itens contábeis bloqueantes: {row['accounting_blocking_item_count']}. Uma classificação pendente de zero declarado permanece observação sem impacto numérico. [Memória JSON integral]({name}.json).\n"
    path.write_text(text,encoding='utf-8');write_json(path.with_suffix('.json'),{'run_id':run['id'],'scenario':run['scenario'],'company':c,'requirements':row})
    return name


def main():
    baseline=read_json(OUT/'baseline.json');verified=[]
    for path,sha in {**baseline['previous_run_files'],**baseline['originals']}.items():
        assert digest(ROOT/path)==sha,path;verified.append({'file':path,'sha256':sha})
    before={s:read_json(ROOT/'data/runs'/rid/'results.json') for s,rid in baseline['runs'].items()}
    after={s:latest_run(s) for s in before};audits={};metrics=[];changes=[];old_yields=[];new=[];complete=[];pending=[];original=[];date_rows=[]
    for s in before:
        assert after[s]['id']!=before[s]['id']
        for phase,run in [('before',before[s]),('after',after[s])]:
            base=ROOT/'data/runs'/run['id'];audit=read_json(base/'requirements_matrix.json');audits[phase,s]=audit
            shutil.copyfile(base/'requirements_matrix.csv',OUT/f'matrix_{phase}_{s}.csv');write_json(OUT/f'matrix_{phase}_{s}.json',audit)
        b,a=audits['before',s],audits['after',s];by_b={c['cnpj']:c for c in before[s]['companies']};by_a={c['cnpj']:c for c in after[s]['companies']}
        capital_pool=read_json(ROOT/'data/runs'/after[s]['id']/'market_bundle.json')['capital']
        for scope in ['cvm','eligible']:
            for k in REQUIREMENTS:
                metrics.append({'scenario':s,'scope':scope,'measure':k,'before':b['summary'][scope]['counts'][k],'after':a['summary'][scope]['counts'][k]})
            for k in ['denominator','quartet_count','yield_complete']:
                metrics.append({'scenario':s,'scope':scope,'measure':k,'before':b['summary'][scope][k],'after':a['summary'][scope][k]})
            fn=lambda audit:sum(r['market_cap'] is not None for r in audit['rows'] if scope=='cvm' or r['eligibility']['eligible'])
            metrics.append({'scenario':s,'scope':scope,'measure':'market_cap','before':fn(b),'after':fn(a)})
        cohort={r['cnpj'] for r in b['rows'] if r['yield_percent'] is None and all(r['requirements'][k] for k in ['fcf','identity','quantities','prices'])}
        for row in a['rows']:
            company=row['cnpj'];c=by_a[company];prior=by_b[company]
            if company in cohort:original.append({'run_id':after[s]['id'],**row})
            if row['yield_percent'] is None and (row['eligibility']['eligible'] or row['requirements']['fcf']):pending.append({'run_id':after[s]['id'],**row,'active_information_missing':missing_information(row),
                'available_capital_positions':[p for p in capital_pool if p['cnpj']==company and p['document_id']==row['document']['ID_DOC'] and p['reference']==row['document']['DT_REFER'] and str(p['version'])==str(row['document']['VERSAO'])]})
            if signature(prior)!=signature(c):changes.append({'scenario':s,'cnpj':company,'name':c['name'],'before':signature(prior),'after':signature(c)})
            if prior['yield_percent'] is not None:
                old_yields.append({'scenario':s,'cnpj':company,'name':c['name'],'before_run':before[s]['id'],'after_run':after[s]['id'],
                    'unchanged':signature(prior)==signature(c),'before':signature(prior),'after':signature(c)})
            if row['yield_percent'] is not None:
                name=memory(c,after[s],row);entry={'scenario':s,'run_id':after[s]['id'],'cnpj':company,'name':c['name'],
                    'tickers':c['tickers'],'document':c['document'],'period':c['flow']['period'],'fco':c['flow']['fco'],'capex':c['flow']['capex'],'fcf':c['flow']['fcf'],
                    'market_cap':c['market']['market_cap'],'yield_percent':c['yield_percent'],'memory':f'memorias/{name}.md','sources':[c['document']['LINK_DOC']]+[v.get('quantity_source') or (c['market'].get('evidence') or {}).get('capital_scale_source') for v in c['market']['classes']]}
                complete.append(entry)
                if prior['yield_percent'] is None:new.append(entry)
            for share in row['classes']:
                date_rows.append({'scenario':s,'run_id':after[s]['id'],'cnpj':company,'class_id':share['class_id'],'ticker':share.get('ticker'),
                    'scenario_requested_date':after[s]['as_of'] if s=='latest' else row['document']['DT_REFER'],
                    'provider_requested_date':share.get('quote_requested_date'),'quote_date':share.get('price_date'),'collected_at':share.get('quote_collected_at'),
                    'currency':share.get('currency'),'adjustment_basis':share.get('adjustment_basis')})
    for name,rows in [('coverage_comparison',metrics),('changes',changes),('previous_yield_comparison',old_yields),('new_complete_yields',new),('complete_results',complete),('pending_by_company',pending),('original_candidates_after',original),('market_dates',date_rows)]:
        write_json(OUT/(name+'.json'),rows);csv_file(OUT/(name+'.csv'),rows)
    final_bundle=read_json(ROOT/'data/runs'/after['current']['id']/'market_bundle.json');old_bundle=read_json(OUT/'bundle_before.json')
    write_json(OUT/'capital_positions_after.json',final_bundle['capital'])
    capital_columns=list(dict.fromkeys(k for r in final_bundle['capital'] for k in r))
    csv_file(OUT/'capital_positions_after.csv',[{k:r.get(k) for k in capital_columns} for r in final_bundle['capital']])
    ids=lambda rows:{r.get('capital_record_id') for r in rows if r.get('capital_record_id')}
    assert ids(old_bundle['capital'])<=ids(final_bundle['capital']),'Fato anterior de capital perdido'
    queue=build('final');tests=read_json(OUT/'tests_after.json',{});browser=read_json(OUT/'browser.json',{})
    financial=read_json(OUT/'financial_verification.json',{})
    expected_runs={s:r['id'] for s,r in after.items()}
    assert browser.get('passed') and browser.get('runs')==expected_runs,'Validação de navegador ausente ou de outra execução'
    assert financial.get('passed') and financial.get('runs')==expected_runs,'Verificação financeira ausente ou de outra execução'
    initial_pending={r['cnpj'] for s in before for r in audits['before',s]['rows'] if r['yield_percent'] is None and all(r['requirements'][k] for k in ['fcf','identity','quantities','prices'])}
    batches=[{'label':p.parent.name,'runs':read_json(p)} for p in sorted((OUT/'batches').glob('*/runs.json'))]
    summary={'checked_at':now(),'before':baseline['runs'],'after':{s:r['id'] for s,r in after.items()},'metrics':metrics,'batches':batches,
        'baseline_unique_quartet_pending':len(initial_pending),'new_complete_yields':len(new),'previous_yields':len(old_yields),
        'previous_yields_unchanged':sum(r['unchanged'] for r in old_yields),'capital_facts_before':len(old_bundle['capital']),'capital_facts_after':len(final_bundle['capital']),
        'old_capital_record_ids_preserved':True,'rejected_capital_facts':len(final_bundle.get('rejected_capital_evidence',[])),
        'primary_causes':{s:audits['after',s]['summary']['eligible']['primary_causes'] for s in before},'queue':queue,'tests':tests,'browser':browser}
    write_json(OUT/'comparison.json',summary);write_json(OUT/'artifacts_checked.json',{'checked_at':now(),'passed':True,'preserved':verified,
        'baseline_capital_facts_preserved':len(old_bundle['capital']),'complete_memories':len(complete),'matrices_match_runs':True,
        'financial_verification':read_json(OUT/'financial_verification.json',{}).get('passed')})
    labels={'fcf':'FCF anual válido','identity':'Identidade','quantities':'Quantidades','prices':'Preços','events':'Eventos','capital_date':'Vigência do capital','denominator':'Companhias no escopo','quartet_count':'FCF + identidade + quantidades + preços','yield_complete':'Yields completos','market_cap':'Capitalizações completas'}
    text='# Ampliação da cobertura FCF Yield — etapa8\n\n'
    text+='Baseline confirmado: 478 FCFs válidos, 17 yields retrospectivos, 37 companhias retrospectivas com os quatro requisitos e 39 no último fechamento. As 20 pendentes retrospectivas estão contidas nas 39 últimas: **39 CNPJs únicos** na fila inicial.\n\n'
    text+='Execuções antes: '+', '.join(f'`{s}: {rid}`' for s,rid in baseline['runs'].items())+'. Finais: '+', '.join(f'`{s}: {r["id"]}`' for s,r in after.items())+'. `current` significa retrospectivo na referência anual, não cotação atual nem backtest com disponibilidade da época.\n\n'
    text+=table(['Cenário','Medida (universo consultável)','Antes','Depois'],[(r['scenario'],labels[r['measure']],r['before'],r['after']) for r in metrics if r['scope']=='cvm'])
    text+='\nAs contagens entre elegíveis estão separadas na [comparação CSV](evidencias/etapa8/coverage_comparison.csv); o catálogo histórico permanece consultável. A fonte pode corroborar um fato conhecido sem ampliar a cobertura. Não se contam downloads como novas companhias resolvidas.\n\n'
    text+='## Novos resultados completos\n\n'
    text+=table(['Companhia / ativo','Referência / DFP','FCO BRL','CAPEX BRL','FCF BRL','Capitalização BRL','Yield % / memória'],[(e['name']+' / '+', '.join(e['tickers']),e['document']['DT_REFER']+' / '+e['document']['ID_DOC']+'v'+e['document']['VERSAO'],br(e['fco']),br(e['capex']),br(e['fcf']),br(e['market_cap']),f"[{e['yield_percent']:.6f}](evidencias/etapa8/{e['memory']})") for e in new])
    text+=f"\nSão {len(new)} novas entradas, derivadas das execuções, sem meta codificada. FCF negativo permanece negativo. [Tabela CSV com datas e fontes](evidencias/etapa8/new_complete_yields.csv); [todas as memórias](MEMORIAS_REAIS.md).\n\n"
    text+='## Correções e conciliações\n\n'
    text+='O reconhecimento reutilizável distingue mútuos, aplicações e transações societárias explicitamente identificadas dos desembolsos operacionais. Misturas com equipamentos, direitos de concessão, imobilizado ou intangível permanecem ambíguas. Outros e PartesRelacionadas não são excluídos por rotina. A revisão independente corrigiu uma proteção insuficiente para duas dessas misturas; o replay de1214DFCs preserva478FCFs e acrescenta24. A revisão específica ALLOS adiciona a aquisição de propriedades operacionais de shopping centers ao CAPEX de caixa, vinculada à DFP155236v1/6.02.02, sem usar CAPEX gerencial de outro escopo. [Pesquisa contábil](evidencias/etapa8/accounting/RESEARCH.md), [revisão independente](evidencias/etapa8/accounting/independent_code_review.md).\n\n'
    text+='O adaptador primário agora lê DFP e ITR, seleciona o XML principal em pacotes com múltiplos XMLs e reconhece a composição em Unidade mesmo após capas/índice. PDFium corrige a leitura de identidade intercalada no PDFMDIA. XML/PDF precisam concordar em identidade, referência, unidade e seis contagens; uma fonte primária suficiente dispensa concordância universal com FRE. Agregado PN não é atribuído à subclassePNA. Contagens emMIL com precisão perdida exigem nota exata; não há fator por magnitude. ITR entra exclusivamente como capital, sem fluxo trimestral/TTM. [Coleta e limites](evidencias/etapa8/capital/PRIMARY_CAPITAL_FINDINGS.md), [auditoria por companhia](evidencias/etapa8/capital/capital_coverage_audit.csv).\n\n'
    text+='As revisões documentais separam aprovação, divulgação, ex e crédito. Cogna: o pregão30/12 já eraEX desde26/12; não se inventa horário de crédito. Camil usa o exercício encerrado28/02/2026 e a ponte27–28/02. MaterDei tem compra própria em30/12 refletida no fechamento. JSL tem operação divulgada30/12 com vigência01/01/2026, separada do corte. Tegma: a DMPL anual e a nota de capital comprovam que a capitalização de reservas não emitiu ações; o mensal próprio comprova65.143em tesouraria.\n\n'
    text+='Tegma, Azzas, BAZA, GPS, CruzeirodoSul, Monark, Mahle e Unicasa têm julgamento de suficiência do instrumento anual completo explicitado, conciliando DMPL/DFC/notas e, quando pertinente, livro mensal próprio. A decisão não é teste genérico de igualdade de saldos, arredondamento monetário ou ausênciaAPI. O alcance é limitado à classe, versão e intervalo documentados. [Decisões de alcance](evidencias/etapa8/events/scope_decisions_lote6.json), [eventos](evidencias/etapa8/events/RESEARCH.md), [lote complementar](evidencias/etapa8/accounting/EXTRA_EVENTS.md).\n\n'
    text+='Foram retiradas quatro propostas novas antes do processamento: CoelcePNA confundia agregadoPNA+PNB, HerculesPNA não comprovava subclasse, Rossi divergia em6ações e Blau apresentava conflito de escopo/data. Os fatos e fontes continuam arquivados, sem substituir os260fatos do baseline. O importador e os coletores impedem reentrada do mesmo fato econômico rejeitado, ainda que outro hash/ID/fonte seja usado. Revisão de conflito exige prova estruturada e hash verificável; texto livre não libera o bloqueio. Todas as validações ocorrem antes da gravação ativa para evitar aplicação parcial após erro. [Retiradas](evidencias/etapa8/capital/proposal_withdrawals_v2.json), [revisão do registro](evidencias/etapa8/events/REGISTRATION_REVIEW.md).\n\n'
    text+='Identidades novas usam CNPJ/CVM e espécie/classe peloISIN oficialACN, sem inferência de sufixo. Snapshot atual é limitado ao período documentado. WDCN3 tem eficácia explícita01/10/2025, diferente da divulgação18/09. CRTE mantém conflito entre espécie/ticker noFCA, e respostas de outroCNPJ não foram aplicadas. [Registro e diagnósticos](evidencias/etapa8/identity/registered.json), [comunicadoCVM](evidencias/etapa8/identity/wdc_explicit_period_review.json).\n\n'
    text+='## Datas de mercado e limitações do último fechamento\n\n'
    latest=after['latest'];prices=read_json(OUT/'prices_lote2_retry/report.json',{})
    text+=f"Data solicitada final `{latest['as_of']}`; início da execução `{latest['started_at']}`; fim `{latest['finished_at']}`. Pedido da coleta yfinance `{prices.get('requested_as_of')}`, realizada `{prices.get('started_at')}` a `{prices.get('finished_at')}`. A data é resolvida pelo relógio da execução, sem corte fixo no código. Pregão e coleta são individuais e podem diferir, inclusive em papéis sem negócios recentes.\n\n"
    text+=table(['Cenário','Pregão','Classes'],[(s,q,n) for s in before for q,n in sorted(Counter(r['quote_date'] or 'ausente' for r in date_rows if r['scenario']==s).items())])
    text+='\n[Pedido, pregão, coleta, moeda e ajuste por classe](evidencias/etapa8/market_dates.csv). Um snapshot antigo preservado não é apresentado como coleta atual. Preços usamClose sem dividendos reinvestidos e reconstrução da base de splits com eventos posteriores observados; moedaBRL e compatibilidade de todas as classes continuam exigidas. Ausência de negociação e erro de transporte têm diagnósticos distintos. [Coleta yfinance](evidencias/etapa8/prices_lote2_retry/report.json); a tentativa inicial comPython fora do ambiente virtual falhou por dependência ausente e foi refeita no ambiente já instalado, sem alterar dados.\n\n'
    text+='As posições ITR recentes são em geral de30/09/2026. Sua publicação em novembro não torna essa a data da quantidade. Recolher as mesmas contagens comprova a fonte e não reconcilia automaticamente o período até o pregão de novembro. Faltam registros emitidas/tesouraria ou evento/ledger com eficácia nesse intervalo; API de eventos vazia, lastDate cadastral, aprovação de programa ou freefloat não bastam. Valores marketCap de fornecedores ficam como observações fora da capitalização reconstruída. As37/39candidatas anteriores e cada lacuna estão na coorte comparável abaixo.\n\n'
    supplement=read_json(OUT/'prices_capital_ready/report.json',{})
    text+=f"A coleta complementar das duas capitalizações com FCF pendente terminou em`{supplement.get('finished_at')}`: `{supplement.get('statistics')}`. A série já coletada foi reutilizada em cache; não houve nova consulta para cada tela. Os preços de companhias ainda sem FCF válido podem continuar em snapshots anteriores, sempre identificados como tal.\n\n"
    text+='## Leituras finais: precisão, classes e vigência\n\n'
    text+='Os [pontos e pontes adicionaisV3](evidencias/etapa8/accounting/capital_notes_extra_v3.md) recuperam quantidades nas notas em vez de multiplicar o quadroMIL. Frasle declara280.335.091emitidas e3.000.000próprias:277.335.091é a posição líquida, não emitidas. Renner tem cancelamento próprio52.991.847em08/12, anterior ao corte; uma nota de rodapé com mês divergente foi conciliada com o livro próprio e o texto principal. Tupy2025 foi corroborada no próprio, sem usar o comparativo2024 conflitante. Triunfo623.350foi inicialmente retida por falta da ponte histórica desde2019 e depois resolvida pelo próprio990621 de dezembro2025; nenhuma lacuna2019–2024 foi presumida inexistente.\n\n'
    text+='WDC: o estatuto/ata17/12 comprova63.461.463ON; a proposta63.461.000, derivada da representação em milhares, foi rejeitada antes de qualquer execução. O ponto permanece explicitamente intradiário17/12às16h; a ponte documental própria vai até30/31, sem inventar uma posição no fechamento31. A capitalização de reservas não emite ações, independentemente da eficácia monetária. [Prova de precisão](evidencias/etapa8/capital/wdc_precision_corrected_proposal.json), [ponte](evidencias/etapa8/capital/wdc_bridge_proposal.json).\n\n'
    text+='MGLU: o FCA bruto classifica PN/PNA. A anual e o próprio identificam ON; a revisão preserva o cadastro original e corrige apenas o registro/versão/período comprovados. O aviso985391 separa cum29/12,EX30/12 e crédito05/01/2026. O preço30/12 éEX e é compatível com a base pós-bônus anual; não se antecipa crédito para30/12 nem se trata a compatibilidade econômica como invariância legal presumida. O yfinance também localiza o fator1,05 em30/12. A correção atual tem prova B3 separada13–15/11/2026. A rota de importação exige arquivo/hash/URL da própria revisão, sem aproveitar a fonte de outra do lote. [Revisão histórica](evidencias/etapa8/identity/mglu_historical_class_review.json), [verificação por fonte](evidencias/etapa8/identity/per_review_source_verification.json).\n\n'
    text+='Porto: o próprio data as últimas compras em19/12 e reconcilia5.602.651+623.400=6.226.051. Ecorodovias: o aumento25.200MIL da DMPL pertence aos não controladores; capital da emissora e tesouraria permanecem separados, com próprio712.998sem operações em dezembro. Minas:19.997ON+16.727PN são unidades, não milhares; as linhas NÃO HOUVE/quantidade0 do próprio foram lidas com seus saldos, apesar do checkbox de operações assinalado. [Últimas leituras documentadas](evidencias/etapa8/final_review/last_documented_proposals.json), [livros próprios e novo conflito](evidencias/etapa8/final_review/last_ledger_proposals.json).\n\n'
    text+='## Pendências concretas\n\n'
    text+='[Coorte original, inclusive resolvidas](evidencias/etapa8/original_candidates_after.csv); [todas as pendências porCNPJ/cenário, com classes, intervalos, fontes e informação faltante](evidencias/etapa8/pending_by_company.csv); [fila deduplicada atualizada](evidencias/etapa8/queue_final.csv). A causa principal conta cada companhia uma vez por cenário; a mesma companhia pode ter outros requisitos dependentes no diagnóstico integral.\n\n'
    text+=table(['Causa principal entre elegíveis','Retrospectivo','Último fechamento'],[(LABELS.get(k,k),audits['after','current']['summary']['eligible']['primary_causes'].get(k,0),audits['after','latest']['summary']['eligible']['primary_causes'].get(k,0)) for k in ORDER if any(audits['after',s]['summary']['eligible']['primary_causes'].get(k,0) for s in before)])
    text+='\nB3: tesouraria anual231.938.708ON versus mensal próprio231.938.709; a diferença de uma ação não é tolerada. Technos: anual18.588 versus mensal3.628; a diferença14.960 coincide com plano de08/01, mas vigência31/12 não comprovada. Dimed: anual1.692.866 versus mensal próprio retificado3.214.734, exigindo conciliação das entregas e da revisão. Equatorial: anual895.716 versus mensal779.023; retificação do avisoJCP confirma mudança de base, sem datar suficientemente a operação própria. GerdauS.A.: entrega41.945PN em31/12 e diferença residual de uma ação entre mensal/DFP impedem transportar a tesouraria a30/12; não confundir GGBR com MetalúrgicaGerdau/GOAU.\n\n'
    text+='Blau: quadro230.984.962 emitidas versus nota233.212.121; próprias anuais2.227.160 versus dezembro1.713.200. Bonificação aprovada29/12 tem registro05/01/2026,EX06/01 e crédito08/01; não se usa capital pós-bônus com preço30/12COM. Rossi:20.272.198 no quadro versus20.272.204 na nota. Coelce: PN32.899.995 = PNA31.210.514 + PNB1.689.481; os três pontos corretos foram registrados, mas falta comprovar ativo/preço histórico dePNB, sem distribuição proporcional. Hercules:338.801preferenciais sem comprovação de classeA. Vale conserva suas exigências documentais.\n\n'
    text+='BB:22.370.399próprias na posição anual versus22.370.417no próprio990546v1p2; diferença18, preservada como conflito, sem precedência de override. Gafisa:1.646na anualIPE1026212v2 versus1.642no próprio990214v1; diferença4. Bradespar: próprio1.000ON+18.382PN versus quadroMIL0/0, sem promoção de zero ou escolha arbitrária. São contraprovas documentais, não falhas de coleta. [Últimas fontes próprias](evidencias/etapa8/final_review/remaining_ledgers/manifest.json), [contraprovaBB](evidencias/etapa8/final_review/bb_counterevidence_v2.json), [pesquisa multiclasse](evidencias/etapa8/events/multiclass/findings.json).\n\n'
    text+='REDE: a anual reconhece457.880.865novasON e total2.568.204.239; a preferência22/12–21/01 e o aviso30/01/2026 não delimitam quanto já estava emitido/integralizado no pregão30/12. AZEV: a ata14/11 coincide com o total anual, mas usa foram emitidas/serão emitidas para1ON+2PN; falta confirmação de eficácia/crédito antes do pregão. Energisa: o informe individual encontrado cobre outras pessoas jurídicas e suas próprias classes, não as units próprias da emissora. PetroRecôncavo tem recompras/entregas anuais sem datas suficientes para30–31; o relatório de administradores não substitui o da própria companhia. AZTE/Lupatech também precisam da vigência dos movimentos, não de histórico genérico de períodos alheios. [Estados de pesquisa atualizados, com histórico preservado](evidencias/etapa8/final_review/research_status_update.json).\n\n'
    text+='Localiza tem PN/RENT4 e evento de dezembro a conciliar; Embraer possui ação ordinária especial; OranjeBTC tem PNA/PNB não negociadas e40PNB do fundador; TFCOPN tem direitos econômicos diferentes daON. Nenhuma classe adicional foi omitida ou precificada pelo ticker de outra. Os pontos físicos extraídos continuam consultáveis, mesmo quando falta uma identidade histórica para usá-los: [todos os fatos de capital](evidencias/etapa8/capital_positions_after.csv), [posições novas e impedimentos](evidencias/etapa8/capital/new_identity_points_proposals_v2.json).\n\n'
    text+='As duas companhias com capitalização retrospectiva completa e sem yield são **TIM e São Martinho**. Na TIM, falta a abertura de 6.02.04 — Outros, 35.095 MIL. Em São Martinho, faltam caixa operacional de plantio/tratos em 6.02.03 e decomposição de 6.02.09 — Nova Egito; adição patrimonial não prova desembolso. A devolução de capital em 6.02.08 já foi resolvida. Esses são requisitos financeiros/documentais legítimos, distintos dos erros de parser/associação corrigidos. [Pesquisa contábil e limitações primárias](evidencias/etapa8/accounting/RESEARCH.md).\n\n'
    text+='## Preservação e verificação\n\n'
    text+=f"Dos {len(old_yields)} yields completos anteriores, {sum(r['unchanged'] for r in old_yields)} permanecem idênticos em documento, FCO, CAPEX, FCF, classes, quantidades, preços, capitalização e yield. Qualquer diferença consta explicitamente em [comparação por componentes](evidencias/etapa8/previous_yield_comparison.csv), sem fixar o número de resultados no processamento. [Todas as alterações financeiras](evidencias/etapa8/changes.json).\n\n"
    text+='Todos os arquivos das execuções baseline e os dois originais têm SHA-256 conferido; os260fatos de capital anteriores permanecem. [Integridade](evidencias/etapa8/artifacts_checked.json), [verificação numérica e de fontes](evidencias/etapa8/financial_verification.json), [identificação dos lotes](evidencias/etapa8/comparison.json), [validação](VALIDACAO.md). As execuções intermediárias não foram apagadas.\n'
    # Espaçamento editorial somente de expressões literais; caminhos, IDs e valores não são reinterpretados.
    presentation_replacements={
        '— etapa8':'— etapa 8','PartesRelacionadas':'Partes relacionadas','de1214DFCs':'de 1.214 DFCs',
        'preserva478FCFs':'preserva 478 FCFs','acrescenta24.':'acrescenta 24.',
        'DFP155236v1/6.02.02':'DFP 155236 v1 / 6.02.02','PDFMDIA':'PDF MDIA',
        'subclassePNA':'subclasse PNA','emMIL':'em MIL','pregão30/12':'pregão 30/12',
        'eraEX':'era EX','desde26/12':'desde 26/12','encerrado28/02/2026':'encerrado em 28/02/2026',
        'ponte27–28/02':'ponte 27–28/02','MaterDei':'Mater Dei','em30/12':'em 30/12',
        'divulgada30/12':'divulgada em 30/12','vigência01/01/2026':'vigência em 01/01/2026',
        'comprova65.143em':'comprova 65.143 em','CruzeirodoSul':'Cruzeiro do Sul',
        'ausênciaAPI':'ausência de resposta da API','CoelcePNA':'Coelce PNA','agregadoPNA+PNB':'agregado PNA + PNB',
        'HerculesPNA':'Hercules PNA','em6ações':'em 6 ações','os260fatos':'os 260 fatos',
        'peloISIN oficialACN':'pelo ISIN oficial ACN','explícita01/10/2025':'explícita em 01/10/2025',
        'divulgação18/09':'divulgação em 18/09','noFCA':'no FCA','outroCNPJ':'outro CNPJ',
        'comunicadoCVM':'comunicado CVM','usamClose':'usam Close','moedaBRL':'moeda BRL',
        'comPython':'com Python','de30/09/2026':'de 30/09/2026','As37/39candidatas':'As 37/39 candidatas',
        'em`':'em `','adicionaisV3':'adicionais V3','quadroMIL':'quadro MIL',
        'declara280.335.091emitidas':'declara 280.335.091 emitidas','e3.000.000próprias':'e 3.000.000 próprias',
        ':277.335.091é':': 277.335.091 é','próprio52.991.847em08/12':'próprio de 52.991.847 em 08/12',
        'Tupy2025':'Tupy 2025','comparativo2024':'comparativo 2024','Triunfo623.350foi':'Triunfo: 623.350 foi',
        'desde2019':'desde 2019','próprio990621':'próprio 990621','dezembro2025':'dezembro de 2025',
        'lacuna2019–2024':'lacuna 2019–2024','estatuto/ata17/12':'estatuto/ata de 17/12',
        'comprova63.461.463ON':'comprova 63.461.463 ON','proposta63.461.000':'proposta 63.461.000',
        'intradiário17/12às16h':'intradiário em 17/12 às 16h','até30/31':'até 30/31',
        'fechamento31':'fechamento de 31/12','aviso985391':'aviso 985391','cum29/12,EX30/12':'cum 29/12, EX 30/12',
        'crédito05/01/2026':'crédito em 05/01/2026','preço30/12 éEX':'preço de 30/12 é EX',
        'para30/12':'para 30/12','fator1,05':'fator 1,05','separada13–15/11/2026':'separada de 13–15/11/2026',
        'em19/12':'em 19/12','reconcilia5.602.651+623.400=6.226.051':'reconcilia 5.602.651 + 623.400 = 6.226.051',
        'aumento25.200MIL':'aumento de 25.200 MIL','próprio712.998sem':'próprio de 712.998 sem',
        'Minas:19.997ON+16.727PN':'Minas: 19.997 ON + 16.727 PN','quantidade0':'quantidade 0',
        'porCNPJ':'por CNPJ','anual231.938.708ON':'anual de 231.938.708 ON','próprio231.938.709':'próprio de 231.938.709',
        'anual18.588':'anual 18.588','mensal3.628':'mensal 3.628','diferença14.960':'diferença 14.960',
        'de08/01':'de 08/01','vigência31/12':'vigência em 31/12','anual1.692.866':'anual 1.692.866',
        'retificado3.214.734':'retificado 3.214.734','anual895.716':'anual 895.716','mensal779.023':'mensal 779.023',
        'avisoJCP':'aviso de JCP','GerdauS.A.':'Gerdau S.A.','entrega41.945PN':'entrega de 41.945 PN',
        'em31/12':'em 31/12','a30/12':'a 30/12','MetalúrgicaGerdau':'Metalúrgica Gerdau',
        'quadro230.984.962':'quadro 230.984.962','nota233.212.121':'nota 233.212.121',
        'anuais2.227.160':'anuais 2.227.160','dezembro1.713.200':'dezembro 1.713.200',
        'aprovada29/12':'aprovada em 29/12','registro05/01/2026,EX06/01':'registro em 05/01/2026, EX em 06/01',
        'crédito08/01':'crédito em 08/01','preço30/12COM':'preço de 30/12 COM',
        'Rossi:20.272.198':'Rossi: 20.272.198','versus20.272.204':'versus 20.272.204',
        'PN32.899.995 = PNA31.210.514 + PNB1.689.481':'PN 32.899.995 = PNA 31.210.514 + PNB 1.689.481',
        'dePNB':'de PNB','Hercules:338.801preferenciais':'Hercules: 338.801 preferenciais','classeA':'classe A',
        'BB:22.370.399próprias':'BB: 22.370.399 próprias','versus22.370.417no':'versus 22.370.417 no',
        'próprio990546v1p2':'próprio 990546 v1, p. 2','diferença18':'diferença 18',
        'Gafisa:1.646na':'Gafisa: 1.646 na','anualIPE1026212v2':'anual IPE 1026212 v2',
        'versus1.642no':'versus 1.642 no','próprio990214v1':'próprio 990214 v1','diferença4':'diferença 4',
        'próprio1.000ON+18.382PN':'próprio 1.000 ON + 18.382 PN','MIL0/0':'MIL 0/0','contraprovaBB':'contraprova BB',
        'reconhece457.880.865novasON':'reconhece 457.880.865 novas ON','total2.568.204.239':'total 2.568.204.239',
        'preferência22/12–21/01':'preferência de 22/12 a 21/01','aviso30/01/2026':'aviso de 30/01/2026',
        'ata14/11':'ata de 14/11','para1ON+2PN':'para 1 ON + 2 PN','para30–31':'para 30–31',
        'e40PNB':'e 40 PNB','TFCOPN':'TFCO PN','daON':'da ON',
    }
    for old,new_value in presentation_replacements.items():text=text.replace(old,new_value)
    (ROOT/'docs/RESULTADOS.md').write_text(text,encoding='utf-8')
    mem='# Memórias de cálculo — etapa8\n\nCada memória contém documento e exercício efetivos, FCO/CAPEX/FCF, rubricas originais, escala/moeda, quantidades por classe, posição, pedido/pregão/coleta do preço, ajuste, eventos, URLs e hashes. ITR é apenas fonte de capital. `current` é retrospectivo.\n\n'
    mem+=table(['Companhia','Ativos','Referência anual','Cenário','Yield %','Memória completa'],[(e['name'],', '.join(e['tickers']),e['document']['DT_REFER'],e['scenario'],format(e['yield_percent'],'.8f'),f"[MD + JSON](evidencias/etapa8/{e['memory']})") for e in complete])
    mem+='\n[Resultados completos CSV](evidencias/etapa8/complete_results.csv), [novas entradas CSV](evidencias/etapa8/new_complete_yields.csv), [comparação dos 17 anteriores](evidencias/etapa8/previous_yield_comparison.csv). Os exercícios não são presumidos idênticos: a referência de cada documento é mostrada individualmente.\n'
    (ROOT/'docs/MEMORIAS_REAIS.md').write_text(mem,encoding='utf-8')
    val='# Validação — etapa 8\n\n'+table(['Verificação','Resultado'],[(k,tests.get(k,'a executar')) for k in ['tests_run','failures','errors','skipped']]+[('Navegador','Aprovado' if browser.get('passed') else 'Pendente'),('Memórias completas',len(complete)),('Fontes físicas e snapshots com hash conferido',financial['physical_source_and_price_snapshot_hashes_verified']),('Baseline/originais','SHA-256 preservados'),('Fatos de capital anteriores',len(old_bundle['capital']))])
    val+='\n[Log integral dos testes](evidencias/etapa8/tests_after.txt), [resultado estruturado](evidencias/etapa8/tests_after.json), [navegador e telas](evidencias/etapa8/browser.json), [integridade](evidencias/etapa8/artifacts_checked.json).\n\n'
    val+='Regressões: misturas financeiras/operacionais; rubricas zero/nulas/compensadas; fluxo anual e hierarquia; DFP/ITR nativos com múltiplos XMLs; unidade singular/capas; classe PN agregada versus PNA; vinculação CNPJ/CVM/documento e ISIN ACN; identidade fora do pregão; conflito de quantidade e rejeição por fato econômico mesmo sob outro hash/ID; validação sem gravação parcial; posições por data; preço BRL/splits/sessão concluída; preservação de documentos e componentes. Testes IPE preservados também integram a suíte.\n\n'
    val+='Comandos executados e resultados nos logs: `.venv/Scripts/python.exe scripts/test_stage8.py`; `node --check web/app.js`; `.venv/Scripts/python.exe scripts/validate_stage8_browser.py`; `.venv/Scripts/python.exe scripts/verify_stage8_artifacts.py`; `.venv/Scripts/python.exe scripts/report_stage8.py`. A validação do navegador usa Chromium real, compara API/CSV/JSON com os arquivos das execuções, inspeciona ranking/detalhes/observações e verifica layout móvel.\n\n'
    val+=f"Foram registradas {len(browser.get('screenshots',[]))} telas. Todas as novas entradas e as anteriores foram conferidas no navegador, incluindo casos com FCF negativo, zero declarado e conflitos documentais que continuam bloqueados. A primeira tentativa revelou uma premissa incorreta do teste: o painel de bloqueios só existe quando há bloqueios reais. O teste foi corrigido e reexecutado; os dois registros foram preservados. Não houve alteração financeira para satisfazer o teste.\n\n"
    val+='A [verificação financeira independente](evidencias/etapa8/financial_verification.json) recalcula FCF, posições líquidas, capitalização e yield das memórias completas; confere os numeradores anteriores, os hashes das fontes e a permanência dos conflitos B3, Banco do Brasil e Gafisa. Os hashes do snapshot yfinance usam o JSON descomprimido; o hash do gzip físico é registrado separadamente.\n'
    (ROOT/'docs/VALIDACAO.md').write_text(val,encoding='utf-8')
    print(json.dumps({'runs':summary['after'],'new_complete':len(new),'previous_unchanged':summary['previous_yields_unchanged'],'tests':tests.get('tests_run'),'browser':browser.get('passed')},ensure_ascii=True))


if __name__=='__main__':main()
