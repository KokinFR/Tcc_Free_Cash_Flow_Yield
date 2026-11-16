"""Publica a etapa 9 a partir de duas execuções preservadas, sem processar dados.

Os relatórios mostram os resultados existentes e os limites de cada verificação.
Uma igualdade de assinaturas ou um teste aprovado não certifica a natureza das
rubricas de todas as DFCs. Nenhum número esperado de yields entra no cálculo.
"""
from __future__ import annotations

import argparse
from collections import Counter
import copy
import csv
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from fcf.storage import read_json, write_json, digest, now, latest_run
from fcf.diagnostics import REQUIREMENTS
from fcf.blockers import LABELS, ORDER
from report_stage7 import table, br
from coverage_stage9_queue import build as build_queue

OUT = ROOT / 'docs/evidencias/etapa9'
SMART = '07594978000178'
ARMAC = '00242184000104'
AZTE = '52017473000103'
UNIFIQUE = '02255187000108'
TIM = '02421421000111'
ORIGINAL_TEN = {'00864214000106','03220438000173','03342704000130','09295063000197',
                '33611500000119','52017473000103','61351532000168','61584140000149',
                '89463822000112','92665611000177'}


def money(value):
    return 'pendente' if value is None else 'R$ ' + br(value)


def percent(value):
    return 'pendente' if value is None else f'{value:.8f}%'


def csv_file(path, rows, empty_fields=('scenario','cnpj','name')):
    """Exporta também lotes vazios e colunas heterogêneas, sem arquivos antigos."""
    fields = list(dict.fromkeys(k for row in rows for k in row)) or list(empty_fields)
    with path.open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, delimiter=';')
        writer.writeheader()
        for row in rows:
            values = {k: json.dumps(v, ensure_ascii=False, allow_nan=False) if isinstance(v, (dict,list)) else v
                      for k,v in row.items()}
            writer.writerow({k: "'" + v if isinstance(v,str) and v.startswith(('=','+','-','@','\t','\r')) else v
                             for k,v in values.items()})


def save_rows(name, rows):
    write_json(OUT / (name + '.json'), rows)
    csv_file(OUT / (name + '.csv'), rows)


def context(document):
    return {k: document.get(k) for k in ['ID_DOC','DT_REFER','VERSAO']}


def signature(company):
    if company is None:
        return None
    f = company['flow']; m = company['market']
    return {'document':context(company['document']), 'statement':company.get('statement'),
            'period':f.get('period'), 'fco':f.get('fco'), 'capex':f.get('capex'), 'fcf':f.get('fcf'),
            'capital':m.get('market_cap'), 'yield':company.get('yield_percent'),
            'classes':sorted([{k:s.get(k) for k in ['class_id','kind','ticker','issued','treasury','outstanding_exact',
                'position_date','position_basis','price','price_date','currency','adjusted','value_exact']}
                for s in m.get('classes',[])], key=lambda s:str(s['class_id']))}


def account_signature(company):
    if company is None:
        return None
    return [{k:a.get(k) for k in ['code','raw_value','scale','currency','value_brl','economic_decision',
            'decision','calculation_status','blocks_fcf','capex_contribution','component_review','documentary_conflict']}
            for a in company['flow'].get('accounts',[])]


def comparison_record(before, after, scenario, before_run, after_run):
    b = signature(before); a = signature(after)
    was_yield = before is not None and before.get('yield_percent') is not None
    has_yield = after is not None and after.get('yield_percent') is not None
    status = ('withdrawn' if was_yield and not has_yield else 'preserved' if b == a else
              'corrected' if was_yield and has_yield else 'new_complete' if has_yield else 'changed')
    c = after or before
    return {'scenario':scenario, 'cnpj':c['cnpj'], 'name':c['name'], 'before_run':before_run,
            'after_run':after_run, 'status':status, 'unchanged':b == a,
            'accounting_decisions_changed':account_signature(before) != account_signature(after),
            'before':b, 'after':a,
            'after_issues':after.get('issues',[]) if after else ['companhia_ausente_na_execucao'],
            'economic_certification_of_all_accounts':False}


def latest_research(row):
    rows = row.get('source_research') or []
    if not rows:
        return None
    def priority(item):
        i,r = item
        stage = str(r.get('stage','0'))
        return (int(stage) if stage.isdigit() else 0, str(r.get('reviewed_at','')), i)
    return max(enumerate(rows), key=priority)[1]


def gap_active(gap, flags):
    key = gap.get('requirement','')
    if key=='auxiliary_identity':
        return not flags['identity']
    if key in flags:
        return not flags[key]
    if key.startswith(('fcf','annual','account')):
        return not flags['fcf']
    if key.startswith('events'):
        return not flags['events']
    if key.startswith('issued'):
        return not (flags['events'] and flags['quantities'])
    return True


def missing_information(row, additional=None):
    """Usa a revisão contextual mais recente, conservando o histórico na matriz."""
    flags = row['requirements']
    gaps = [copy.deepcopy(g) for g in row.get('missing_evidence',[])
            if g.get('origin') != 'source_research' and gap_active(g, flags)]
    research = latest_research(row)
    if research:
        gaps.extend({**g, 'origin':'latest_contextual_source_research', 'research_reviewed_at':research.get('reviewed_at')}
                    for g in research.get('missing_information',[]) if gap_active(g, flags))
    if not flags['fcf']:
        for a in row.get('accounts',[]):
            if a.get('blocks_fcf'):
                conflict = a.get('documentary_conflict')
                gaps.append({'requirement':'fcf','account':a['code'],'description':a['description'],
                    'raw_value':a.get('raw_value'),'scale':a.get('scale'),'currency':a.get('currency'),
                    'needed':('Conciliar ou retificar as fontes anuais de mesmo escopo antes de selecionar o valor.' if conflict else
                              'Obter abertura documental de natureza e caixa da rubrica anual, com coluna, período e unidade compatíveis.'),
                    'reason':a.get('reason'),'counterevidence':conflict})
        d=row['document']
        if additional and all(str(additional.get(k))==str(d.get(f)) for k,f in [('document_id','ID_DOC'),('reference','DT_REFER'),('version','VERSAO')]):
            gaps.append({'requirement':'fcf','needed':additional.get('specific_missing_information'),
                         'reason':additional.get('reason'),'origin':'stage9_accounting_case_review'})
        if not any(g.get('requirement') == 'fcf' for g in gaps):
            gaps.append({'requirement':'fcf','needed':row.get('accounting_issues') or 'Documento/demonstração anual válidos e componentes necessários.'})
    if not flags['identity']:
        gaps.append({'requirement':'identity','needed':'Vincular CNPJ/CVM, espécie, classe e ativo ao pregão por documento; sem inferência pelo sufixo.',
                     'available_assets':row.get('effective_assets')})
    if not flags['quantities']:
        for s in row.get('classes',[]):
            if s.get('issued') is None or s.get('treasury') is None or s.get('quantity_conflict'):
                gaps.append({'requirement':'quantities','class_id':s['class_id'],'ticker':s.get('ticker'),
                    'known_issued':s.get('issued'),'known_treasury':s.get('treasury'),
                    'conflict':s.get('quantity_conflict'),'conflict_reason':s.get('quantity_conflict_reason'),
                    'needed':'Quantidades exatas emitidas/próprias por classe e data; retificação ou conciliação específica de fontes conflitantes, sem tolerância.'})
        if not any(g.get('requirement') == 'quantities' for g in gaps):
            gaps.append({'requirement':'quantities','needed':'Composição integral das classes, unidade, precisão e reconciliação das seis contagens do quadro.'})
    if not flags['prices']:
        gaps.append({'requirement':'prices','needed':'Fechamento compatível em BRL na base das quantidades, para toda classe líquida positiva.',
            'classes':[{'class_id':s['class_id'],'ticker':s.get('ticker'),'provider_status':s.get('provider_status'),
                       'price':s.get('price'),'date':s.get('price_date')} for s in row.get('classes',[])
                       if s.get('price') is None or s.get('currency') != 'BRL' or s.get('adjusted')]})
    return list({json.dumps(g,sort_keys=True,ensure_ascii=False):g for g in gaps}.values())


def cause_category(row):
    if any(a.get('documentary_conflict') for a in row.get('accounts',[])) or any(s.get('quantity_conflict') for s in row.get('classes',[])):
        return 'conflito documental legítimo'
    research = latest_research(row) or {}
    if research.get('status') == 'conflict':
        return 'conflito documental legítimo'
    if any(term in str(research.get('classification','')) for term in ['source_limitation','unavailable','mismatch']):
        return 'limitação ou escopo da fonte'
    if not row['requirements']['prices'] and any(s.get('provider_status') in {'rate_limited','transport_failure','credential_required','temporary_failure'} for s in row.get('classes',[])):
        return 'limitação do fornecedor'
    return 'requisito financeiro ou documental'


def linked_source(source, label='Fonte'):
    return f'[{label}]({source})' if source else 'fonte não informada'


def memory(company, run, row):
    """Memória integral também para casos retirados ou com contraprova de FCO."""
    d=company['document']; f=company['flow']; m=company['market']; period=f.get('period') or {}
    name=f"{run['scenario']}_{company['cnpj']}"; folder=OUT/'memorias'; folder.mkdir(exist_ok=True)
    relative=f'memorias/{name}.md'
    text=f"# {company['name']} — {', '.join(company.get('tickers',[]))}\n\n"
    text+=f"Execução `{run['id']}`, cenário `{run['scenario']}`. CNPJ `{company['cnpj']}`, CVM `{company['cvm']}`.\n\n"
    text+=f"{linked_source(d.get('LINK_DOC'), 'DFP anual '+str(d['ID_DOC'])+' v'+str(d['VERSAO']))}, referência `{d['DT_REFER']}`, recebida `{d.get('DT_RECEB')}`, exercício `{d.get('exercise',d['DT_REFER'][:4])}`. Demonstração `{company.get('statement')}`; período `{period.get('start')}` a `{period.get('end')}`; anualização `{period.get('annualized')}`.\n\n"
    text+=table(['FCO BRL','CAPEX principal BRL','FCF BRL','Capitalização reconstruída BRL','Yield'],
        [(money(f.get('fco')),money(f.get('capex')),money(f.get('fcf')),money(m.get('market_cap')),percent(company.get('yield_percent')))])
    text+='\nFCF = FCO − CAPEX. Capitalização = soma de (emitidas − próprias) × preço compatível por classe. Valores pendentes permanecem pendentes; nenhum nulo é convertido em zero. O subtotal 6.02 não é automaticamente CAPEX. O JSON conserva as rubricas e a precisão originais.\n\n'
    text+=table(['Classe / ativo','Emitidas','Próprias','Líquidas','Posição / base','Pregão','Preço / moeda','Valor BRL'],[
        (s.get('class_id')+' / '+str(s.get('ticker')),s.get('issued_exact',s.get('issued')),s.get('treasury_exact',s.get('treasury')),
         s.get('outstanding_exact',s.get('outstanding')),str(s.get('position_date'))+' / '+str(s.get('position_basis')),
         s.get('price_date'),str(s.get('price'))+' / '+str(s.get('currency')),money(s.get('value'))) for s in m.get('classes',[])])
    for s in m.get('classes',[]):
        q=s.get('price_evidence') or {}; unit=s.get('unit_evidence') or {}
        text+=f"\n**{s['class_id']} / {s.get('ticker')}**: {linked_source(s.get('identity_source'),'identidade')}; {linked_source(s.get('quantity_source'),'quantidades')}, {s.get('quantity_location')}. Precisão `{s.get('precision')}`; método `{unit.get('method')}`. Documento próprio do capital `{s.get('capital_document_id')}` / `{s.get('capital_document_type')}` v`{s.get('capital_document_version')}`, referência da fonte `{s.get('source_reference')}`.\n\n"
        text+=f"{linked_source(s.get('price_source'),'Preço')}: pedido ao provedor `{q.get('requested_date')}`, pregão `{s.get('price_date')}`, coleta `{q.get('collected_at')}`. Ajustado `{s.get('adjusted')}`, tratamento `{q.get('adjustment_basis')}`, Close original `{q.get('yahoo_close')}`, fator posterior `{q.get('split_factor_after_quote')}`, eventos observados até `{q.get('events_observed_through')}`. O hash do conteúdo descomprimido é `{q.get('snapshot_sha256')}`; caminho preservado `{q.get('snapshot')}`. Essa data de coleta não é a data da posição nem torna a cotação histórica atual.\n"
        if s.get('quantity_conflict'):
            text+=f"\nConflito de quantidades: `{s.get('quantity_conflict')}`. {s.get('quantity_conflict_reason')}. Registros simultâneos e datas permanecem no JSON.\n"
    text+='\n## Rubricas originais e decisões\n\n'
    text+=table(['Conta / descrição original','Original / escala / moeda','Normalizado BRL','Classificação econômica','Decisão de caixa / bloqueio','Contribuição selecionada CAPEX BRL','Justificativa'],[
        (a.get('code')+' — '+str(a.get('description')),f"{a.get('raw_value')} / {a.get('scale')} / {a.get('currency')}",
         money(a.get('value_brl')),a.get('economic_decision',a.get('decision')),
         str(a.get('calculation_message',a.get('calculation_status')))+'; impede FCF: '+str(a.get('blocks_fcf')),
         money(a.get('capex_contribution')),a.get('reason')) for a in f.get('accounts',[])])
    alternatives=[]
    for a in f.get('accounts',[]):
        breakdown=a.get('component_review') or {}; review=a.get('review') or {}
        if breakdown:
            text+=f"\n### Componentes documentados de {a['code']}\n\n"
            text+=f"A rubrica original permanece `{a.get('raw_value')}` / `{a.get('scale')}` / `{a.get('currency')}`. Política `{breakdown.get('policy')}`, conciliação exata `{breakdown.get('reconciled')}`: original BRL `{breakdown.get('original_brl_exact')}` = soma dos componentes BRL `{breakdown.get('component_sum_brl_exact')}`.\n\n"
            text+=table(['Componente / descrição original','Original / escala / moeda','Natureza econômica','Efeito e decisão de caixa','Contribuição selecionada CAPEX BRL','Localizador e justificativa'],[
                (x.get('id')+' — '+str(x.get('description')),f"{x.get('raw_value')} / {x.get('scale')} / {x.get('currency')}",
                 x.get('nature'),str(x.get('cash_effect'))+' / '+str(x.get('decision')),
                 money(x.get('capex_contribution')),str(x.get('location'))+'; '+str(x.get('reason'))) for x in breakdown.get('components',[])])
            text+=f"\n{linked_source(breakdown.get('source'))}; arquivo `{breakdown.get('source_file')}`, SHA-256 `{breakdown.get('source_sha256')}`. Método: abertura documental exata vinculada à identidade, documento, versão, coluna, período, escala e moeda; vínculo `{json.dumps(breakdown.get('binding'),ensure_ascii=False)}`. Escopo da fonte `{json.dumps(breakdown.get('source_document'),ensure_ascii=False)}`.\n"
            rou=sum(abs(x.get('value_brl',0)) for x in breakdown.get('components',[]) if x.get('nature')=='lease_initial_direct_cost' and x.get('cash_effect')=='cash_outflow' and x.get('decision')=='exclude')
            if rou and f.get('capex') is not None and f.get('fco') is not None:
                capex=f['capex']+rou; fcf=f['fco']-capex
                alternatives.append({'policy':'alternative_including_initial_rou_costs','additional_capex':rou,'capex':capex,'fcf':fcf,
                    'yield_percent':100*fcf/m['market_cap'] if m.get('market_cap') else None,'used_in_principal_result':False})
        if review:
            text+=f"\nRevisão de `{a['code']}`: {linked_source(review.get('source'))}, {review.get('location')}; arquivo `{review.get('source_file')}`, SHA-256 `{review.get('source_sha256')}`; validade `{review.get('valid_until')}`. {review.get('reason')}.\n"
        conflict=a.get('documentary_conflict') or []
        if conflict:
            text+=f"\n### Contraprovas de valor de {a['code']}\n\nO valor estruturado `{a.get('raw_value')}` permanece preservado. As fontes seguintes divergem no mesmo escopo; a memória não escolhe uma delas por materialidade, arredondamento ou número de fontes.\n\n"
            text+=table(['Valor original / escala / moeda','Período / escopo','Fonte / documento','Arquivo / SHA-256','Localizador'],[
                (f"{x.get('raw_value')} / {x.get('scale')} / {x.get('currency')}",str(x.get('period_start'))+' a '+str(x.get('period_end'))+' / '+str(x.get('scope')),
                 linked_source(x.get('url')),str(x.get('file'))+' / '+str(x.get('sha256')),x.get('location')) for x in conflict])
    if alternatives:
        text+='\n## Alternativa de política, fora do resultado principal\n\n'
        text+=table(['Alternativa','CAPEX adicional BRL','CAPEX BRL','FCF BRL','Yield'],[(a['policy'],money(a['additional_capex']),money(a['capex']),money(a['fcf']),percent(a['yield_percent'])) for a in alternatives])
        text+='\nA inclusão dos custos iniciais ROU é mostrada como alternativa explícita. Pagamento do passivo de arrendamento e adição sem caixa são componentes distintos e não são deduzidos novamente por essa alternativa.\n'
    text+='\n## Intervalos e evidências de capital\n\n'
    text+=table(['Classe / ativo','Posição','Pregão','Intervalo necessário'],[(str(x.get('class_id'))+' / '+str(x.get('ticker')),x.get('position_date'),x.get('quote_date'),
        ' a '.join(x.get('required_interval') or []) or 'dependente dos componentes') for x in row.get('events',{}).get('class_intervals',[])])
    for review in row.get('events',{}).get('reviews',[]):
        text+=f"\n- `{review.get('class_id')}`, `{review.get('from_date')}` a `{review.get('to_date')}`: {review.get('reason')}. {linked_source(review.get('source'))}; {review.get('location')}; SHA-256 `{review.get('source_sha256')}`. Alcance: {review.get('documentary_judgment')}. Limites: {review.get('scope_limitation')}.\n"
    text+=f"\nObservações contábeis: `{row.get('accounting_observation_count')}`; itens que impedem o FCF: `{row.get('accounting_blocking_item_count')}`. Zero declarado válido mantém sua classificação econômica, mas tem contribuição numérica zero.\n\n"
    text+=table(['Requisito','Satisfeito na execução'],[(k,row['requirements'].get(k)) for k in REQUIREMENTS])
    text+=f"\nQuestões da execução: `{json.dumps(company.get('issues',[]),ensure_ascii=False)}`. [Memória JSON integral]({name}.json). Testes e recálculos não substituem a leitura econômica dos documentos de origem.\n"
    (folder/(name+'.md')).write_text(text,encoding='utf-8')
    write_json(folder/(name+'.json'),{'run_id':run['id'],'scenario':run['scenario'],'company':company,
        'requirements':row,'alternative_policies':alternatives,'economic_certification_of_other_companies':False})
    return relative


def load_run(scenario, identifier=None):
    run=read_json(ROOT/'data/runs'/identifier/'results.json') if identifier else latest_run(scenario)
    if not run or run.get('scenario')!=scenario:
        raise ValueError('Execução ausente ou de outro cenário: '+scenario)
    return run


def validation_status(kind, report, runs):
    ids={s:r['id'] for s,r in runs.items()}
    if not report:
        return {'passed':False,'available':False,'compatible':False,'label':'Pendente: artefato ausente'}
    compatible=report.get('runs')==ids
    binding='exact_run_ids'
    if kind=='tests' and not report.get('runs'):
        checked={k:v for k,v in report.get('implementation',{}).items() if k.startswith('src/fcf/')}
        web={k:v for k,v in report.get('implementation',{}).items() if k.startswith('web/')}
        compatible=bool(checked) and all(all(read_json(ROOT/'data/runs'/r['id']/'implementation_manifest.json').get('files',{}).get(k)==v for k,v in checked.items()) for r in runs.values())
        compatible=compatible and all((ROOT/k).is_file() and digest(ROOT/k)==v for k,v in web.items())
        binding='engine_hashes_match_both_run_manifests_and_tested_web_hashes_preserved'
    passed=report.get('passed') is True and compatible
    return {'passed':passed,'available':True,'compatible':compatible,'binding':binding,
            'reported_passed':report.get('passed'),'reported_runs':report.get('runs'),
            'label':'Aprovado para as execuções usadas' if passed else 'Pendente ou não aprovado para estas execuções'}


def run_metrics(run, audit):
    return {'run_id':run['id'],'requested_date':run['as_of'],'fcf':run.get('fcf_available'),
            'capitalizations':run.get('market_complete'),'yields':run.get('calculated'),
            'cvm_companies':len(run['companies']),'eligible_companies':audit['summary']['eligible']['denominator'],
            'quartet':audit['summary']['cvm']['quartet_count']}


def entry(company, run, memory_path=None):
    return {'scenario':run['scenario'],'run_id':run['id'],'cnpj':company['cnpj'],'name':company['name'],
        'tickers':company.get('tickers',[]),'document':company['document'],'period':company['flow'].get('period'),
        'fco':company['flow'].get('fco'),'capex':company['flow'].get('capex'),'fcf':company['flow'].get('fcf'),
        'market_cap':company['market'].get('market_cap'),'yield_percent':company.get('yield_percent'),
        'memory':memory_path,'sources':[company['document'].get('LINK_DOC')]+[s.get('quantity_source') for s in company['market'].get('classes',[])]}


def simple_gap(gaps, limit=360):
    parts=[str(g.get('needed') or g.get('missing') or g.get('reason')) for g in gaps]
    text='; '.join(dict.fromkeys(parts))
    return text if len(text)<=limit else text[:limit-1]+'…'


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--current-run'); parser.add_argument('--latest-run')
    args=parser.parse_args(argv)
    baseline=read_json(OUT/'baseline.json'); preserved=[]
    for name,sha in {**baseline.get('previous_run_files',{}),**baseline.get('originals',{}),**baseline.get('snapshot_files',{})}.items():
        if digest(ROOT/name)!=sha:
            raise ValueError('Arquivo preservado foi alterado: '+name)
        preserved.append({'file':name,'sha256':sha})
    before={s:load_run(s,rid) for s,rid in baseline['runs'].items()}
    after={s:load_run(s,getattr(args,s+'_run')) for s in before}
    if any(after[s]['id']==before[s]['id'] for s in before):
        raise ValueError('A etapa 9 precisa de uma reexecução posterior ao baseline nos dois cenários.')
    expected_runs={s:r['id'] for s,r in after.items()}
    if {s:latest_run(s)['id'] for s in after}!=expected_runs:
        raise ValueError('A fila da etapa 9 usa os pointers atuais: os IDs explicitados precisam corresponder ao par atual antes da publicação.')
    audits={}; metrics=[]; complete=[]; new=[]; new_fcfs=[]; withdrawn_fcfs=[]; changes=[]; old_yields=[]
    pending=[]; dates=[]; cohorts=[]; memory_index=[]
    extras={r['cnpj']:r for r in read_json(OUT/'coverage/remaining_case_reviews.json',[])}
    focus=set(ORIGINAL_TEN)|{SMART,ARMAC,UNIFIQUE,TIM}
    focus.update(extras)
    for name in ['classification_scope.json','lease_scope.json']:
        focus.update(r['cnpj'] for r in read_json(OUT/name,[]) if r.get('cnpj'))
    for scenario in before:
        for phase,run in [('before',before[scenario]),('after',after[scenario])]:
            base=ROOT/'data/runs'/run['id']; audit=read_json(base/'requirements_matrix.json')
            if audit.get('scenario')!=scenario:raise ValueError('Matriz de outro cenário: '+run['id'])
            audits[phase,scenario]=audit
            for suffix in ['csv','json']:
                shutil.copyfile(base/('requirements_matrix.'+suffix),OUT/f'matrix_{phase}_{scenario}.{suffix}')
        b=audits['before',scenario]; a=audits['after',scenario]
        for scope in ['cvm','b3','eligible']:
            for measure in list(REQUIREMENTS)+['denominator','quartet_count','yield_complete','market_cap']:
                def value(audit):
                    if measure in REQUIREMENTS:return audit['summary'][scope]['counts'][measure]
                    if measure=='market_cap':return sum(r['market_cap'] is not None for r in audit['rows'] if scope=='cvm' or scope=='b3' and r['trading_status']=='equity_identified' or scope=='eligible' and (r.get('eligibility') or {}).get('eligible'))
                    return audit['summary'][scope][measure]
                metrics.append({'scenario':scenario,'scope':scope,'measure':measure,'before':value(b),'after':value(a)})
        by_b={c['cnpj']:c for c in before[scenario]['companies']}; by_a={c['cnpj']:c for c in after[scenario]['companies']}
        rows_a={r['cnpj']:r for r in a['rows']}
        initial={r['cnpj'] for r in b['rows'] if r['yield_percent'] is None and all(r['requirements'][k] for k in ['fcf','identity','quantities','prices'])}
        capital=read_json(ROOT/'data/runs'/after[scenario]['id']/'market_bundle.json').get('capital',[])
        for cid in sorted(set(by_b)|set(by_a)):
            prior=by_b.get(cid); company=by_a.get(cid)
            compared=comparison_record(prior,company,scenario,before[scenario]['id'],after[scenario]['id'])
            if not compared['unchanged']:changes.append(compared)
            if prior and prior.get('yield_percent') is not None:old_yields.append(compared)
            if not company:continue
            row=rows_a[cid]; flow=company['flow']; previous_flow=(prior or {}).get('flow',{})
            had_fcf=previous_flow.get('fcf') is not None; has_fcf=flow.get('fcf') is not None
            is_new_fcf=has_fcf and not had_fcf
            is_complete=company.get('yield_percent') is not None
            is_new_complete=is_complete and (not prior or prior.get('yield_percent') is None)
            needs_memory=(is_complete or is_new_fcf or cid in focus or any(x.get('documentary_conflict') for x in flow.get('accounts',[]))
                          or prior and prior.get('yield_percent') is not None)
            memory_path=memory(company,after[scenario],row) if needs_memory else None
            if memory_path:memory_index.append({'scenario':scenario,'run_id':after[scenario]['id'],'cnpj':cid,'name':company['name'],
                'reference':company['document']['DT_REFER'],'yield_complete':is_complete,'fcf_available':has_fcf,'memory':memory_path})
            if is_complete:
                e=entry(company,after[scenario],memory_path); complete.append(e)
                if is_new_complete:new.append(e)
            if is_new_fcf:new_fcfs.append(entry(company,after[scenario],memory_path))
            if had_fcf and not has_fcf:withdrawn_fcfs.append({'scenario':scenario,'cnpj':cid,'name':company['name'],
                'before':signature(prior),'after':signature(company),'issues':flow.get('issues'),'memory':memory_path})
            if cid in initial:
                cohorts.append({'run_id':after[scenario]['id'],'cohort_baseline_run':before[scenario]['id'],**row,
                    'active_information_missing':missing_information(row,extras.get(cid)),'memory':memory_path})
            if not is_complete:
                gaps=missing_information(row,extras.get(cid))
                pending.append({'run_id':after[scenario]['id'],**row,'cause_category':cause_category(row),
                    'active_information_missing':gaps,'latest_contextual_research':latest_research(row),'memory':memory_path,
                    'available_capital_positions':[p for p in capital if p.get('cnpj')==cid and p.get('document_id')==row['document']['ID_DOC']
                        and p.get('reference')==row['document']['DT_REFER'] and str(p.get('version'))==str(row['document']['VERSAO'])]})
            for s in company['market'].get('classes',[]):
                q=s.get('price_evidence') or {}
                dates.append({'scenario':scenario,'run_id':after[scenario]['id'],'cnpj':cid,'name':company['name'],
                    'document_id':company['document']['ID_DOC'],'reference':company['document']['DT_REFER'],'version':company['document']['VERSAO'],
                    'class_id':s.get('class_id'),'ticker':s.get('ticker'),'scenario_requested_date':after[scenario]['as_of'] if scenario=='latest' else company['document']['DT_REFER'],
                    'provider_requested_date':q.get('requested_date'),'quote_date':s.get('price_date'),'collected_at':q.get('collected_at'),
                    'position_date':s.get('position_date'),'position_valid_to':s.get('position_valid_to'),'position_basis':s.get('position_basis'),
                    'issued':s.get('issued'),'treasury':s.get('treasury'),'price':s.get('price'),'currency':s.get('currency'),
                    'adjusted':s.get('adjusted'),'adjustment_basis':q.get('adjustment_basis'),'price_source':s.get('price_source'),
                    'quantity_source':s.get('quantity_source'),'snapshot':q.get('snapshot'),'snapshot_sha256':q.get('snapshot_sha256')})
    old_current=[r for r in old_yields if r['scenario']=='current']
    initial8=read_json(ROOT/'docs/evidencias/etapa8/baseline.json')
    for name,sha in initial8.get('previous_run_files',{}).items():
        if digest(ROOT/name)!=sha:
            raise ValueError('Execução original da coorte da etapa 8 foi alterada: '+name)
    original17=[]
    for scenario,identifier in initial8['runs'].items():
        first=load_run(scenario,identifier); final={c['cnpj']:c for c in after[scenario]['companies']}
        original17.extend(comparison_record(c,final.get(c['cnpj']),scenario,identifier,after[scenario]['id'])
                          for c in first['companies'] if c.get('yield_percent') is not None)
    pending_summary=[{'scenario':r['scenario'],'run_id':r['run_id'],'cnpj':r['cnpj'],'name':r['name'],
        'document_id':r['document']['ID_DOC'],'reference':r['document']['DT_REFER'],'version':r['document']['VERSAO'],
        'eligible':(r.get('eligibility') or {}).get('eligible'),'fcf_available':r['requirements']['fcf'],
        'capitalization_complete':r['market_cap'] is not None,'cause_category':r['cause_category'],'primary_cause':r['primary_cause'],
        'missing_requirements':[k for k,v in r['requirements'].items() if not v],
        'information_needed':simple_gap(r['active_information_missing'],720),'observation_count':r['accounting_observation_count'],
        'blocking_account_count':r['accounting_blocking_item_count'],'memory':r['memory']} for r in pending]
    for name,rows in [('coverage_comparison',metrics),('changes',changes),('old72_comparison',old_current),
            ('previous_yield_comparison',old_yields),('original17_comparison',original17),('new_complete_yields',new),
            ('complete_results',complete),('new_fcfs',new_fcfs),('withdrawn_fcfs',withdrawn_fcfs),('pending_by_company',pending),
            ('pending_summary',pending_summary),('original_candidates_after',cohorts),('market_dates',dates),('memory_index',memory_index)]:
        save_rows(name,rows)
    final_bundle=read_json(ROOT/'data/runs'/after['current']['id']/'market_bundle.json')
    original_bundle=read_json(ROOT/'data/runs'/before['current']['id']/'market_bundle.json')
    save_rows('capital_positions_after',final_bundle.get('capital',[]))
    ids=lambda rows:{r.get('capital_record_id') for r in rows if r.get('capital_record_id')}
    capital_preservation={'before_records':len(original_bundle.get('capital',[])), 'after_records':len(final_bundle.get('capital',[])),
        'before_ids':len(ids(original_bundle.get('capital',[]))),
        'active_ids_preserved':ids(original_bundle.get('capital',[])) <= ids(final_bundle.get('capital',[])),
        'missing_active_ids':sorted(ids(original_bundle.get('capital',[]))-ids(final_bundle.get('capital',[]))),
        'rejected_capital_evidence':len(final_bundle.get('rejected_capital_evidence',[])),
        'baseline_run_files_unchanged':True}
    write_json(OUT/'capital_fact_preservation.json',capital_preservation)
    queue=build_queue('final')
    if queue['runs']!=expected_runs:raise ValueError('Pointers mudaram durante a publicação; nenhuma fila de outro par será apresentada como final.')
    tests=read_json(OUT/'tests_after.json',{}); browser=read_json(OUT/'browser.json',{}); financial=read_json(OUT/'financial_verification.json',{})
    validation={k:validation_status(k,r,after) for k,r in [('tests',tests),('browser',browser),('financial',financial)]}
    primary=read_json(OUT/'accounting/primary_scope_verification.json',{})
    by_current={c['cnpj']:c for c in after['current']['companies']}
    primary_bound=[r for r in primary.get('companies',[]) if r.get('cnpj') in by_current and
        all(str(r.get(k))==str(by_current[r['cnpj']]['document'].get(f)) for k,f in [('document_id','ID_DOC'),('reference','DT_REFER'),('version','VERSAO')])
        and r.get('statement')==by_current[r['cnpj']].get('statement')
        and all(r.get(k)==(by_current[r['cnpj']]['flow'].get('period') or {}).get(f) for k,f in [('period_start','start'),('period_end','end')])]
    summary={'checked_at':now(),'before':baseline['runs'],'after':expected_runs,
        'before_metrics':{s:run_metrics(before[s],audits['before',s]) for s in before},
        'after_metrics':{s:run_metrics(after[s],audits['after',s]) for s in after},'metrics':metrics,
        'batches':[{'label':p.parent.name,'runs':read_json(p)} for p in sorted((OUT/'batches').glob('*/runs.json'))],
        'new_complete_yields':len(new),'new_fcfs':len(new_fcfs),'withdrawn_fcfs':len(withdrawn_fcfs),
        'new_fcf_unique_companies':len({r['cnpj'] for r in new_fcfs}),
        'new_fcfs_by_scenario':dict(Counter(r['scenario'] for r in new_fcfs)),
        'withdrawn_fcfs_by_scenario':dict(Counter(r['scenario'] for r in withdrawn_fcfs)),
        'old72_status_counts':dict(Counter(r['status'] for r in old_current)),
        'original17_status_counts':dict(Counter(r['status'] for r in original17)),
        'previous_yields':len(old_yields),'previous_yields_unchanged':sum(r['unchanged'] for r in old_yields),
        'complete_memories':sum(r['yield_complete'] for r in memory_index),'all_memories':len(memory_index),
        'capital_preservation':capital_preservation,'queue':queue,'validation':validation,
        'tests':{k:tests.get(k) for k in ['tests_run','failures','errors','skipped','passed','started_at','finished_at']},
        'browser':{'passed':browser.get('passed'),'runs':browser.get('runs'),'screenshots':len(browser.get('screenshots',[]))},
        'financial_verification':{'passed':financial.get('passed'),'runs':financial.get('runs'),
                                'scope':'integrity_arithmetic_and_explicit_checks_only_no_global_economic_certification'},
        'primary_scope_review':{'reported_passed':primary.get('passed'),'bound_contexts':len(primary_bound),
            'documents':[{'cnpj':r['cnpj'],'document_id':r['document_id'],'reference':r['reference'],'version':r['version']} for r in primary_bound],
            'economic_certification_of_all_previous_yields':False},
        'primary_causes':{s:audits['after',s]['summary']['eligible']['primary_causes'] for s in after},
        'report_does_not_process_or_collect':True}
    write_json(OUT/'comparison.json',summary)
    write_json(OUT/'artifacts_checked.json',{'checked_at':now(),'passed':True,'scope':'baseline_and_copied_matrix_integrity_only',
        'preserved':preserved,'matrices_match_runs':True,'runs':expected_runs,'financial_values_economically_certified':False})
    publish_documents(before,after,audits,summary,complete,new,new_fcfs,withdrawn_fcfs,old_current,original17,pending_summary,cohorts,dates,validation,tests,browser,financial,memory_index)
    print(json.dumps({'runs':expected_runs,'new_complete':len(new),'old_yield_status':summary['old72_status_counts'],
        'new_fcfs':len(new_fcfs),'withdrawn_fcfs':len(withdrawn_fcfs),'validation':validation},ensure_ascii=True))
    return summary


def publish_documents(before,after,audits,summary,complete,new,new_fcfs,withdrawn_fcfs,old_current,original17,pending,cohorts,dates,validation,tests,browser,financial,memory_index):
    labels={'fcf':'FCF anual disponível','identity':'Identidade','quantities':'Quantidades','prices':'Preços',
        'events':'Eventos','capital_date':'Vigência do capital','denominator':'Companhias no escopo',
        'quartet_count':'FCF + identidade + quantidades + preços','yield_complete':'Yields completos','market_cap':'Capitalizações completas'}
    before_ids=', '.join(f'`{s}: {r["id"]}`' for s,r in before.items())
    after_ids=', '.join(f'`{s}: {r["id"]}`' for s,r in after.items())
    text='# Revisão econômica e ampliação documentada — etapa 9\n\n'
    b=summary['before_metrics']['current']; a=summary['after_metrics']['current']
    text+=f"O retrospectivo passou de **{b['fcf']} FCFs, {b['capitalizations']} capitalizações e {b['yields']} yields** para **{a['fcf']} FCFs, {a['capitalizations']} capitalizações e {a['yields']} yields**. O último fechamento contém **{summary['after_metrics']['latest']['yields']} yields completos**. As contagens são lidas das execuções; não são metas nem constantes do processamento.\n\n"
    text+=f'Antes: {before_ids}. Depois: {after_ids}. Os lotes intermediários ficam identificados em [comparison.json](evidencias/etapa9/comparison.json); o par acima é o utilizado neste relatório. `current` é retrospectivo na referência anual, sem alegar disponibilidade documental naquela época.\n\n'
    text+=table(['Cenário','Medida — universo CVM consultável','Antes','Depois'],[(r['scenario'],labels[r['measure']],r['before'],r['after']) for r in summary['metrics'] if r['scope']=='cvm'])
    text+='\n[Comparação por universo CVM, ações identificadas e elegíveis](evidencias/etapa9/coverage_comparison.csv). A [matriz completa](evidencias/etapa9/matrix_after_current.csv) conserva observações separadas de bloqueios e não trata todo item de classificação como pendência financeira.\n\n'
    text+='## Correção de Smart Fit e alcance da política\n\n'
    smart_rou=0; smart_capital_preserved=None
    for s in after:
        prior=next((c for c in before[s]['companies'] if c['cnpj']==SMART),None)
        current=next((c for c in after[s]['companies'] if c['cnpj']==SMART),None)
        if not current:continue
        text+=table(['Cenário','Fase','FCO BRL','CAPEX BRL','FCF BRL','Capitalização BRL','Yield'],[(s,phase,money(c['flow'].get('fco')),money(c['flow'].get('capex')),money(c['flow'].get('fcf')),money(c['market'].get('market_cap')),percent(c.get('yield_percent'))) for phase,c in [('antes',prior),('depois',current)] if c])+'\n'
        if s=='current':
            smart_rou=sum(abs(x.get('value_brl',0)) for ac in current['flow'].get('accounts',[]) for x in (ac.get('component_review') or {}).get('components',[])
                          if x.get('nature')=='lease_initial_direct_cost' and x.get('cash_effect')=='cash_outflow' and x.get('decision')=='exclude')
            smart_capital_preserved=bool(prior and prior['market'].get('market_cap') is not None and
                signature(prior)['capital']==signature(current)['capital'] and signature(prior)['classes']==signature(current)['classes'])
    text+='A conta 6.02.01 foi aberta em imobilizado de caixa e custos diretos iniciais de direito de uso, sem alterar o valor bruto CVM. O CAPEX principal inclui imobilizado e intangível de caixa; custos iniciais ROU continuam identificados e fora dessa política. '
    text+=f"A alternativa que os inclui soma {money(smart_rou)} ao CAPEX e está explicitada na [memória](evidencias/etapa9/memorias/current_{SMART}.md). Preservação da capitalização retrospectiva e seus componentes: **{'Sim' if smart_capital_preserved else 'Não'}**. "
    text+='Pagamento do passivo de arrendamento e adição ROU sem caixa são fatos diferentes, sem dupla dedução. [Conciliação anual e fontes](evidencias/etapa9/smartfit/reference_reconciliation.json), [metodologia](METODOLOGIA.md).\n\n'
    text+='A correção reutilizável impede excluir integralmente uma rubrica mista apenas por conter “arrendamento” ou “investimentos”. As aberturas exigem documento, versão, coluna, período, unidade e soma exata dos componentes. Unifique inclui R$ 12.918.000,00 pagos por carteiras e ativos operacionais, preservando juros e principal societário separados; o saldo ou preço total de uma transação não substitui seu pagamento anual. [Memória Unifique](evidencias/etapa9/memorias/current_'+UNIFIQUE+'.md).\n\n'
    text+='Rumo, suas quatro malhas e as duas Cosan tiveram revisões vinculadas às fontes preservadas. Quando os mesmos componentes de caixa continuaram comprovados, os valores foram mantidos; a mudança de método não foi contada como novo FCF. O parser legado distingue o envelope público do ZIP interno e exige as provas de identidade, escala e seis quantidades: reconhecer o formato não dispensa esses requisitos. [Pesquisa contábil](evidencias/etapa9/accounting/RESEARCH.md), [pesquisa de cobertura](evidencias/etapa9/coverage/RESEARCH.md), [diagnóstico do formato legado](evidencias/etapa9/capital/LEGACY_XML.md).\n\n'
    text+='## Resultados anteriores e novos\n\n'
    text+=table(['Coorte','Preservados por assinatura financeira','Corrigidos','Retirados'],[
        ('Yields da base da etapa 9',sum(r['status']=='preserved' for r in old_current),sum(r['status']=='corrected' for r in old_current),sum(r['status']=='withdrawn' for r in old_current)),
        ('Coorte original da base da etapa 8',sum(r['status']=='preserved' for r in original17),sum(r['status']=='corrected' for r in original17),sum(r['status']=='withdrawn' for r in original17))])
    text+='\nAs assinaturas comparam documento, demonstração, período, FCO, CAPEX, FCF, classes, quantidades, posições, preços, capitalização e yield. Igualdade desses componentes comprova preservação do resultado, sem certificar independentemente a natureza econômica de todas as contas das companhias. [Coorte da etapa 9](evidencias/etapa9/old72_comparison.csv), [coorte original](evidencias/etapa9/original17_comparison.csv), [alterações por CNPJ](evidencias/etapa9/changes.json).\n\n'
    text+=table(['Nova entrada / ativos','Referência / DFP','FCO BRL','CAPEX BRL','FCF BRL','Capitalização BRL','Yield / memória'],[
        (r['name']+' / '+', '.join(r['tickers']),r['document']['DT_REFER']+' / '+r['document']['ID_DOC']+' v'+r['document']['VERSAO'],
         money(r['fco']),money(r['capex']),money(r['fcf']),money(r['market_cap']),f"[{percent(r['yield_percent'])}](evidencias/etapa9/{r['memory']})") for r in new])
    text+=f"\nNovas entradas completas: **{len(new)}**. Novos FCFs: **{summary['new_fcf_unique_companies']} companhias**, **{len(new_fcfs)} contextos/cenários**; FCFs anteriormente disponíveis que ficaram bloqueados: **{len(withdrawn_fcfs)} contextos/cenários**. A contagem bruta dos dois cenários pode conter a mesma companhia duas vezes; os arquivos registram cenário e documento. [Novos FCFs](evidencias/etapa9/new_fcfs.csv), [FCFs retirados](evidencias/etapa9/withdrawn_fcfs.csv), [todas as memórias](MEMORIAS_REAIS.md). FCF negativo permanece negativo.\n\n"
    text+='## Capital, eventos e impedimentos específicos\n\n'
    original=[r for r in cohorts if r['scenario']=='current' and r['cnpj'] in ORIGINAL_TEN]
    text+=table(['Companhia / CNPJ','FCF','Capitalização','Yield','Informação que ainda falta'],[(r['name']+' / '+r['cnpj'],money(r['fcf']),money(r['market_cap']),percent(r['yield_percent']),simple_gap(r['active_information_missing'],480)) for r in original])
    text+='\nLupatech e AZTE receberam pontes de capital documentadas com atos já efetivos e demonstrações anuais completas. Isso não resolve automaticamente o numerador: na AZTE, os R$ 65.768.000,00 de aquisições agregadas a investimentos continuam sem abertura suficiente. São Martinho tem revisão dos pagamentos de plantio/tratos e Nova Egito; TIM conserva as rubricas ainda não conciliadas, conforme a execução e sua memória. [Coorte original por cenário](evidencias/etapa9/original_candidates_after.csv), [pesquisa individual de capital](evidencias/etapa9/capital/RESEARCH.md).\n\n'
    capital_without_yield=[r for r in audits['after','current']['rows'] if r['market_cap'] is not None and r['yield_percent'] is None]
    text+=table(['Capitalização completa sem yield','Documento / referência','FCO BRL','CAPEX BRL','Requisitos que faltam'],[(r['name'],r['document']['ID_DOC']+' / '+r['document']['DT_REFER'],money(r['fco']),money(r['capex']),simple_gap([g for g in r.get('missing_evidence',[]) if g.get('requirement','').startswith(('fcf','account'))],300) or '; '.join(r.get('accounting_issues',[]))) for r in capital_without_yield])+'\n'
    text+='Pague Menos usa somente ações emitidas/integralizadas: os recibos condicionais são instrumentos separados, e a homologação de 24/02/2026 não foi antecipada ao fechamento de 30/12/2025. O preço EX-JCP/EX-direitos é preservado; não se somam as novas ações futuras nem se apresenta capital totalmente diluído. [Decisão de escopo e fontes](evidencias/etapa9/capital/pgmn_scope_decision.json).\n\n'
    text+='Foram registrados oito pontos quantitativos de contraprova para sete companhias, com as fontes simultâneas preservadas. Technos, Dimed, Equatorial, Gerdau, Armac, Bemobi e CVC conservam os conflitos efetivamente existentes; a diferença de uma ação não recebe tolerância. B3, Banco do Brasil, Gafisa e outros conflitos já conhecidos permanecem expostos na matriz. [Contraprovas originais](evidencias/etapa9/capital/quantity_counterevidence.json), [novas contraprovas](evidencias/etapa9/capital/new_quantity_counterevidence.json).\n\n'
    text+='Armac permanece bloqueada: FCO de 450.644 MIL no CSV e na DFC padronizada versus 450.645 MIL nas duas versões anuais completas do mesmo escopo. O valor bruto de 450.644 MIL não foi substituído nem tolerado; CAPEX de 7 MIL e a decisão sobre o caixa da Termov não eliminam essa divergência. Há também conflito de próprias e uma transferência em 31/12. [Memória e contraprovas](evidencias/etapa9/memorias/current_'+ARMAC+'.md). Padtec conserva o conflito UNIDADE/MIL; Mitre precisa vincular o caixa de sua rubrica ao evento e escopo; TOTVS precisa reconciliar o caixa de operações descontinuadas, sem excluir um agregado pelo nome da sociedade. [Casos contábeis restantes](evidencias/etapa9/coverage/remaining_case_reviews.json).\n\n'
    text+='## Último fechamento e datas efetivamente utilizadas\n\n'
    current_latest=after['latest']
    text+=f"Data solicitada: **{current_latest['as_of']}**. Execução de `{current_latest.get('started_at')}` a `{current_latest.get('finished_at')}`. O pregão e a coleta são registrados individualmente, sem corte fixo em 12/11.\n\n"
    text+=table(['Cenário','Pregão observado','Classes'],[(s,date,count) for s in after for date,count in sorted(Counter(r['quote_date'] or 'ausente' for r in dates if r['scenario']==s).items())])
    text+='\n[Pedido, pregão, coleta, moeda, ajustes, posição e fonte por classe](evidencias/etapa9/market_dates.csv). Um snapshot histórico reutilizado mantém sua coleta original. As 84 candidatas da investigação de capital do último fechamento foram examinadas em [registros individuais](evidencias/etapa9/capital/latest_b3/review.json); suas 99 classes usam o pregão efetivamente preservado na base investigada. Esses números identificam a coorte de pesquisa, sem substituir a cobertura da execução final. Título B3 de capital, recebimento cadastral, percentual de tesouraria e resposta vazia não viraram prova de quantidade/vigência. As diferenças auxiliares de emitidas são pistas datadas, não conflitos simultâneos presumidos nem saldos automaticamente aplicáveis.\n\n'
    text+='## Pendências e validação\n\n'
    text+=table(['Causa principal entre elegíveis','Retrospectivo','Último fechamento'],[(LABELS.get(k,k),audits['after','current']['summary']['eligible']['primary_causes'].get(k,0),audits['after','latest']['summary']['eligible']['primary_causes'].get(k,0)) for k in ORDER if any(audits['after',s]['summary']['eligible']['primary_causes'].get(k,0) for s in after)])
    text+='\n[Resumo consultável das pendências](evidencias/etapa9/pending_by_company.md), [resumo CSV](evidencias/etapa9/pending_summary.csv), [diagnóstico integral por companhia/cenário](evidencias/etapa9/pending_by_company.csv), [fila deduplicada final](evidencias/etapa9/queue_final.csv). Requisito financeiro legítimo, limitação de fonte/fornecedor e erro de implementação corrigido são tratados separadamente; nenhuma validação foi removida para produzir resultados.\n\n'
    text+='[Validação e seus limites](VALIDACAO.md). A integridade de arquivos e o recálculo aritmético têm alcance diferente da interpretação econômica das fontes. A revisão dirigida tem companhias, documentos e páginas próprios; nenhum total de testes certifica todas as DFCs. Baselines, originais, fontes e execuções intermediárias foram preservados e são identificados por hash.\n'
    (ROOT/'docs/RESULTADOS.md').write_text(text,encoding='utf-8')
    mem='# Memórias de cálculo — etapa 9\n\nCada resultado completo tem memória MD e JSON, com documento e exercício próprios, rubricas originais, natureza econômica, decisão de caixa, componentes selecionados, fontes/método e quantidades/preços por classe. Casos pendentes relevantes também têm memória, inclusive contraprovas de FCO.\n\n'
    mem+=table(['Companhia','Ativos','Referência anual','Cenário','Yield','Memória completa'],[(r['name'],', '.join(r['tickers']),r['document']['DT_REFER'],r['scenario'],percent(r['yield_percent']),f"[MD + JSON](evidencias/etapa9/{r['memory']})") for r in complete])
    mem+='\n[Índice de todas as memórias, inclusive pendentes](evidencias/etapa9/memory_index.csv), [resultados completos](evidencias/etapa9/complete_results.csv), [novos FCFs](evidencias/etapa9/new_fcfs.csv). Referências anuais diferentes são mostradas por companhia; não se presume exercício uniforme.\n'
    (ROOT/'docs/MEMORIAS_REAIS.md').write_text(mem,encoding='utf-8')
    val='# Validação — etapa 9\n\n'
    val+=f'Execuções vinculadas: {after_ids}.\n\n'
    val+=table(['Verificação','Estado para este par de execuções'],[(name,validation[k]['label']) for k,name in [('tests','Suíte e verificação estática'),('browser','Navegador real'),('financial','Integridade e recálculo financeiro')]])
    val+='\n'
    val+=table(['Registro da suíte','Valor observado'],[(k,tests.get(k,'ausente')) for k in ['tests_run','failures','errors','skipped','passed','started_at','finished_at']])
    val+='\nUm registro `passed` só é mostrado como aprovado quando corresponde aos IDs finais ou, para a suíte sem IDs, quando os hashes da implementação correspondem aos manifestos dos dois runs. Registros ausentes, reprovados ou de outra execução permanecem pendentes. A publicação não executa testes nem navegação.\n\n'
    val+='[Log dos testes](evidencias/etapa9/tests_after.txt), [registro estruturado](evidencias/etapa9/tests_after.json), [navegador e telas](evidencias/etapa9/browser.json), [verificação financeira](evidencias/etapa9/financial_verification.json), [integridade do baseline e matrizes](evidencias/etapa9/artifacts_checked.json).\n\n'
    val+='Os testes cobrem rubricas mistas, zero/nulo/compensações, identidade/período/coluna, abertura por componentes e contraprova de FCO; os testes de capital cobrem a associação documental, precisão, datas e formatos nativos. O navegador confronta apresentação e exportações com os registros das execuções. Esses controles detectam erros de implementação e transporte, mas não substituem DFC, notas e evidência de caixa.\n\n'
    val+=f"A revisão primária dirigida está **{'aprovada' if summary['primary_scope_review']['reported_passed'] else 'pendente'}** e possui **{summary['primary_scope_review']['bound_contexts']} contextos documentais** vinculados às anuais finais em [primary_scope_verification.json](evidencias/etapa9/accounting/primary_scope_verification.json). Ela não certifica os {len(old_current)} yields anteriores como conjunto. A [comparação de assinaturas](evidencias/etapa9/old72_comparison.json) é prova de preservação/correção/retirada, com alcance distinto.\n\n"
    val+='A verificação financeira usa os componentes efetivamente registrados para conferir aritmética e hashes e as contraprovas explicitamente incluídas em seu escopo. Aprovação desse arquivo não é apresentada como validação econômica universal. Ver os campos e casos do próprio relatório para o alcance exato. Os hashes yfinance do conteúdo descomprimido são distintos dos hashes físicos do gzip.\n\n'
    val+='As tentativas anteriores de navegação foram preservadas. A primeira tentativa do par de conclusão parou em uma comparação de URLs com acentos; o teste passou a comparar a representação normalizada pelo navegador, sem alteração da aplicação nem dos dados financeiros. A execução seguinte aprovou as verificações. A [resolução dos estados de pesquisa](evidencias/etapa9/research_resolution.json) atualizou 35 registros textuais que já tinham requisitos comprovados, preservou o histórico e não alterou as assinaturas financeiras entre os dois últimos pares de execuções.\n\n'
    val+='Reprodução após coleta/registro autorizados: `.venv/Scripts/python.exe scripts/run_stage9_batch.py --label NOVO_LOTE`, `scripts/test_stage9.py`, `scripts/validate_stage9_browser.py` e `scripts/report_stage9.py`. A geração deste documento apenas lê os runs preservados e publica auditoria; não recolhe nem altera capital, preços ou revisões ativas.\n'
    (ROOT/'docs/VALIDACAO.md').write_text(val,encoding='utf-8')
    priority=[r for r in pending if r['fcf_available'] or r['capitalization_complete'] or r['cnpj'] in ORIGINAL_TEN|{ARMAC,UNIFIQUE,TIM}]
    priority.sort(key=lambda r:(0 if r['cnpj'] in ORIGINAL_TEN|{ARMAC,UNIFIQUE,TIM} else
        1 if r['capitalization_complete'] else 2 if not ({'fcf','identity','quantities','prices'} & set(r['missing_requirements'])) else 3,
        r['cnpj'],r['scenario']))
    short='# Pendências por companhia e cenário — etapa 9\n\n'
    short+=f"Há {len(pending)} contextos sem yield no catálogo completo; o resumo abaixo mostra os primeiros {min(60,len(priority))} com FCF, capitalização ou investigação prioritária. Elegibilidade permanece separada de disponibilidade financeira. [Todos os contextos em CSV](pending_summary.csv), [diagnóstico integral CSV](pending_by_company.csv), [diagnóstico integral JSON](pending_by_company.json).\n\n"
    short+=table(['Cenário / CNPJ','Companhia','Documento / referência','Causa','Informação específica ainda necessária'],[(r['scenario']+' / '+r['cnpj'],r['name'],r['document_id']+' v'+r['version']+' / '+r['reference'],r['cause_category'],r['information_needed']) for r in priority[:60]])
    (OUT/'pending_by_company.md').write_text(short,encoding='utf-8')
    readme='# Auditoria da etapa 9\n\n'
    readme+=f'Antes: {before_ids}. Depois: {after_ids}.\n\n'
    readme+='[Comparação estruturada](comparison.json), [resultados completos](complete_results.csv), [memórias](memory_index.csv), [novos FCFs](new_fcfs.csv), [alterações](changes.json), [coorte anterior](old72_comparison.csv), [coorte original](original17_comparison.csv), [pendências consultáveis](pending_by_company.md), [fila final](queue_final.csv).\n\n'
    readme+='As quatro matrizes `matrix_before/after_current/latest.csv` e suas cópias JSON vêm dos arquivos imutáveis das execuções identificadas. Nenhuma matriz foi recomposta com o estado ativo posterior. `before` e `after` em `comparison.json` identificam o par usado; lotes intermediários ficam separados.\n\n'
    readme+='A integridade e a aritmética são verificações distintas da interpretação econômica. A revisão de uma companhia ou a preservação de assinatura não certifica todas as rubricas das demais. Preços históricos mantêm pedido, pregão e coleta próprios; posições não recebem vigência pela data da coleta.\n\n'
    readme+='Fontes grandes podem ser inventariadas por URL e hash fora do pacote compacto. O projeto e as execuções anteriores não são apagados para gerar o ZIP. O pacote será identificado pelo seu manifesto e hash após as verificações finais.\n'
    (OUT/'README.md').write_text(readme,encoding='utf-8')
    root_readme=(ROOT/'README.md').read_text(encoding='utf-8')
    start='<!-- ETAPA9:START -->'; finish='<!-- ETAPA9:END -->'
    block=start+'\n## Auditoria da etapa 9\n\n'+f"Execuções: {after_ids}. Retrospectivo: {a['fcf']} FCFs, {a['capitalizations']} capitalizações e {a['yields']} yields. Último fechamento: {summary['after_metrics']['latest']['yields']} yields completos.\n\n"+'[Auditoria consultável](docs/evidencias/etapa9/README.md), [comparação](docs/evidencias/etapa9/comparison.json), [pendências](docs/evidencias/etapa9/pending_by_company.md). A correção de Smart Fit, as aberturas documentais e as contraprovas estão descritas nos relatórios. A igualdade de assinaturas e a suíte não certificam economicamente todas as demonstrações.\n\n'+'Reprodução da auditoria: `.venv/Scripts/python.exe scripts/report_stage9.py` lê os runs atuais preservados; opções `--current-run ID --latest-run ID` fixam o par atual a publicar. Testes: `scripts/test_stage9.py`; processamento autorizado em lote: `scripts/run_stage9_batch.py --label NOVO_LOTE`. A documentação da etapa anterior permanece preservada.\n'+finish
    if start in root_readme and finish in root_readme:
        root_readme=re.sub(re.escape(start)+r'.*?'+re.escape(finish),lambda _:block,root_readme,flags=re.S)
    else:root_readme=root_readme.rstrip()+'\n\n'+block+'\n'
    (ROOT/'README.md').write_text(root_readme,encoding='utf-8')


if __name__=='__main__':
    main()
