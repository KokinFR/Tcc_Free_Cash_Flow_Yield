from __future__ import annotations
import math
from datetime import date
from decimal import Decimal
from .normalization import number
from .capital import quantity


def validate_market(capital_rows, evidence, doc, max_gap=7,valuation_date=None):
    result={'market_cap':None,'partial_value':None,'classes':[],'issues':[],'warnings':[],'evidence':evidence,
            'checks':dict(identity=False,quantities=False,scale=False,prices=False,events=False),
            'valuation_state':'unavailable','reconstruction_state':'unavailable',
            'component_coverage':{'expected_classes':0,'valued_classes':0,'invalid_component':False}}
    issues=result['issues'];checks=result['checks']
    if len(capital_rows)!=1:issues.append('composicao_capital_ausente' if not capital_rows else 'composicao_capital_duplicada')
    if not evidence:
        issues.extend(['identidade_ativo_classe_nao_verificada','escala_quantidade_nao_verificada','cotacoes_compativeis_ausentes'])
        return result
    document_match=evidence.get('cnpj')==doc['CNPJ_CIA'] and evidence.get('document_id')==doc['ID_DOC']
    reference_match=evidence.get('reference')==doc['DT_REFER']
    context_ok=document_match and reference_match
    result['input_context']={'document_match':document_match,'reference_match':reference_match}
    if not document_match:
        issues.append('evidencia_mercado_outro_documento')
    if evidence.get('reference')!=doc['DT_REFER']:issues.append('quantidade_data_incompativel')
    classes=evidence.get('classes',[])
    unique=bool(classes) and len({c.get('class_id') for c in classes})==len(classes) and len({c.get('ticker') for c in classes if c.get('ticker')})==len([c for c in classes if c.get('ticker')])
    if not unique:issues.append('classes_duplicadas_ou_ausentes')
    checks['identity']=context_ok and unique and all(c.get('kind') in {'ON','PN'} and c.get('class_id') and c.get('identity_source') and (c.get('ticker') or c.get('tradable') is False) and not c.get('identity_conflict') and c.get('identity_price_compatible') is not False for c in classes)
    issues.extend('identidade_pregao_fora_vigencia:'+c['class_id'] for c in classes if c.get('identity_price_compatible') is False)
    if not checks['identity']:issues.append('identidade_ativo_classe_nao_verificada')
    override=evidence.get('exact_capital_override')
    override_ok=bool(override and override.get('source') and override.get('location') and override.get('reason') and len(capital_rows)==1 and
                     override.get('raw_values')=={k:v for k,v in capital_rows[0].items() if k.startswith('QT_ACAO_')})
    checks['scale']=bool((evidence.get('capital_scale') in {1,1000,1_000_000} and evidence.get('capital_scale_source')) or override_ok)
    if not checks['scale']:issues.append('escala_quantidade_nao_verificada')
    checks['events']=bool(evidence.get('events_review') and evidence.get('events_review_source'))
    if not checks['events']:issues.append('eventos_societarios_nao_verificados')
    target=valuation_date or doc['DT_REFER']
    totals={'ON':[0,0],'PN':[0,0]};total=Decimal(0);dates=set();quant_ok=True;price_ok=True
    valued_count=0;invalid_component=False
    for c in classes:
        used=dict(c);valid=None
        try:
            if c.get('quantity_conflict'):raise ValueError('fontes_conflitantes')
            issued,treasury=quantity(c.get('issued')),quantity(c.get('treasury'))
            if c.get('kind') not in totals or treasury>issued:raise ValueError('quantidade_acoes_invalida')
            totals[c['kind']][0]+=issued;totals[c['kind']][1]+=treasury
            valid=issued-treasury;used.update(outstanding=valid,issued_exact=str(issued),treasury_exact=str(treasury),outstanding_exact=str(valid))
        except (ValueError,TypeError) as exc:
            quant_ok=False;issues.append(f"quantidade:{c.get('class_id')}:{exc}")
            if c.get('quantity_conflict') or str(exc)!='quantidade_ausente_ou_invalida' or any(isinstance(c.get(k),bool) for k in ('issued','treasury')):invalid_component=True
        if valid==0:
            valued_count+=1;used['value']=0;result['classes'].append(used);continue
        try:
            if c.get('tradable') is False:raise ValueError('classe_sem_preco_negociado')
            if c.get('price') is None:
                state=c.get('provider_status')
                yf_state=c.get('yfinance_status')
                if yf_state in {'rate_limited','not_attempted_rate_limit'}:raise ValueError('yahoo_limite_de_acesso')
                if yf_state=='transport_failure':raise ValueError('yahoo_falha_temporaria')
                if yf_state in {'no_history','no_completed_close'}:raise ValueError('yahoo_sem_historico_ou_fechamento_compativel')
                if yf_state in {'invalid_currency','exchange_unverified','identity_conflict','adjustment_unverified'}:raise ValueError('yahoo_'+yf_state)
                raise ValueError('fornecedor_credencial_ausente' if state=='credential_required' else 'consulta_fornecedor_temporariamente_falhou' if state=='temporary_failure' else 'ausencia_historico_ou_negociacao' if state=='no_history' else 'preco_bruto_indisponivel' if state=='raw_unavailable' else 'preco_ausente')
            price=number(c.get('price'))
            if price<=0 or c.get('currency')!='BRL' or c.get('adjusted') is not False or not c.get('price_source'):
                invalid_component=True;raise ValueError('preco_bruto_brl_invalido')
            day=date.fromisoformat(c.get('price_date',''))
            if not 0<=(date.fromisoformat(target)-day).days<=max_gap:raise ValueError('cotacao_temporalmente_incompativel')
            dates.add(day)
            if valid is not None:
                amount=Decimal(str(c['price']))*valid;numeric_amount=float(amount)
                used['value']=numeric_amount if math.isfinite(numeric_amount) else None
                used['value_exact']=str(amount);total+=amount;valued_count+=1
                if not math.isfinite(numeric_amount):
                    invalid_component=True;issues.append(f"classe:{c.get('class_id')}:valor_classe_nao_finito")
        except (ValueError,TypeError) as exc:
            price_ok=False;issues.append(f"classe:{c.get('class_id')}:{exc}")
            if c.get('price') is not None and str(c.get('price')).strip():invalid_component=True
        result['classes'].append(used)
    checks['prices']=bool(classes) and price_ok and len(dates)<=1
    if len(dates)>1:issues.append('cotacoes_classes_datas_distintas')
    reconciled=bool(context_ok and len(capital_rows)==1 and checks['scale'] and classes and quant_ok and evidence.get('all_classes_verified') and evidence.get('classes_source'))
    if not evidence.get('all_classes_verified') or not evidence.get('classes_source'):issues.append('classes_capital_nao_reconciliadas')
    if reconciled and not override_ok:
        try:
            capital=capital_rows[0];scale=evidence['capital_scale']
            for kind,key in [('ON','ORDIN'),('PN','PREF')]:
                expected=[quantity(capital.get(f'QT_ACAO_{key}_{s}'))*int(scale) for s in ['CAP_INTEGR','TESOURO']]
                if totals[kind]!=expected:reconciled=False;issues.append('quantidades_classes_nao_reconciliam:'+kind)
            for idx,suffix in enumerate(['CAP_INTEGR','TESOURO']):
                if quantity(capital.get('QT_ACAO_TOTAL_'+suffix))*int(scale)!=totals['ON'][idx]+totals['PN'][idx]:
                    reconciled=False;issues.append('total_capital_nao_reconcilia:'+suffix)
        except (ValueError,KeyError):reconciled=False;issues.append('capital_valor_ausente_ou_invalido')
    if override_ok:
        result['capital_reconciliation']={'raw':capital_rows,'exact_totals':totals,'review':override}
        result['warnings'].append('quantidades_de_posicao_posterior_com_fonte_propria' if evidence.get('valuation_mode')=='latest' and evidence.get('position_date')!=doc['DT_REFER'] else 'quantidades_exatas_substituem_csv_com_perda_de_precisao')
    checks['quantities']=reconciled
    if evidence.get('valuation_mode')=='latest':
        position=evidence.get('position_date');valid_to=evidence.get('position_valid_to')
        # A posição global não substitui a vigência própria de cada classe.
        # Invariância explícita das emitidas E da tesouraria pode transportar
        # uma posição anterior, sem mudar sua data nem confundir aprovação.
        from .market_batch import _reviews_covering
        class_proofs={r.get('class_id'):r for r in evidence.get('events_class_checks',[])}
        class_dates=[]
        try:
            for c in classes:
                begin=date.fromisoformat(c.get('position_date') or position)
                end=date.fromisoformat(c.get('position_valid_to') or valid_to)
                needed_dates=[date.fromisoformat(c['price_date'])] if c.get('price_date') else list(dates)
                proof=class_proofs.get(c.get('class_id'),{})
                reviews=[r for r in proof.get('capital_invariance_reviews',[]) if r.get('evidence_kind')=='capital_invariance']
                covered=bool(needed_dates) and all(begin<=d and ((d<=end and not (begin==d and c.get('position_basis') in {'intraday','start_of_day'})) or bool(_reviews_covering(reviews,c,begin,d))) for d in needed_dates)
                class_dates.append(covered)
            checks['capital_date']=bool(dates and class_dates and all(class_dates))
        except (ValueError,TypeError):checks['capital_date']=False
        if not checks['capital_date']:issues.append('posicao_acionaria_nao_comprovada_no_fechamento_atual')
    else:
        # A data do balanço define o alvo, não exige que uma posição documentada
        # no pregão compatível tenha sido produzida no dia civil posterior.
        # Datas diferentes do preço ainda dependem do gate separado de eventos.
        try:
            target_day=date.fromisoformat(target)
            positions=[evidence.get('position_date') or doc['DT_REFER']]+[c.get('position_date') or evidence.get('position_date') or doc['DT_REFER'] for c in classes]
            wrong_position=any(date.fromisoformat(p)>target_day for p in positions)
        except (TypeError,ValueError):wrong_position=True
        checks['capital_date']=reconciled and not wrong_position
        if wrong_position:issues.append('posicao_acionaria_fora_referencia_balanco')
    component_complete=bool(classes) and valued_count==len(classes) and reconciled and checks['prices']
    invalid_total=not total.is_finite() or not math.isfinite(float(total)) or (component_complete and total<=0)
    if invalid_total:issues.append('valor_mercado_nao_positivo_finito')
    if not reconciled:issues.append('valor_mercado_incompleto_quantidades')
    if not checks['prices']:issues.append('valor_mercado_incompleto_precos')
    result['partial_value']=float(total) if valued_count and math.isfinite(float(total)) else None
    result['partial_value_exact']=str(total) if result['partial_value'] is not None else None
    if all(checks.values()) and not issues:
        result['market_cap']=float(total);result['market_cap_exact']=str(total)
        result['warnings'].append('fcf_anual_sobre_ultimo_fechamento' if evidence.get('valuation_mode')=='latest' else 'valoracao_retrospectiva_na_data_do_balanco_nao_backtest')
    result['component_coverage']={'expected_classes':len(classes),'valued_classes':valued_count,'invalid_component':invalid_component}
    result['reconstruction_state']=('invalid' if invalid_component or invalid_total else 'complete' if component_complete else 'partial' if valued_count else 'unavailable')
    result['valuation_state']=('complete' if result['market_cap'] is not None else 'invalid' if invalid_component or invalid_total else 'partial' if valued_count else 'unavailable')
    result['issues']=sorted(set(issues))
    return result
