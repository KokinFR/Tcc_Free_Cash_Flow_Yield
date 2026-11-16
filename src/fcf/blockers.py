"""Causas agrupadas, consequências e causa principal mutuamente exclusiva."""

LABELS = {'eligibility': 'Elegibilidade na data', 'identity': 'Identidade das ações',
          'annual_document': 'Documento e demonstração anual', 'fcf': 'FCO e CAPEX anuais',
          'quantities': 'Quantidades, classes e escala', 'prices': 'Preços compatíveis',
          'events': 'Eventos no intervalo efetivo', 'capital_date': 'Vigência do capital',
          'invalid_value': 'Valor reconstruído inválido', 'other': 'Outros requisitos', 'complete': 'Indicador completo'}
ORDER = tuple(LABELS)


def issue_group(code):
    if code.startswith('eligibilidade:'): return 'eligibility'
    if code.startswith(('identidade_', 'sem_acao_', 'evidencia_mercado_', 'classes_duplicadas')): return 'identity'
    if code.startswith(('dfc_', 'documento_', 'selecao_', 'periodo_', 'revisao_demonstracao', 'conta_duplicada')): return 'annual_document'
    if code.startswith(('capex_', 'fco_', 'revisao_contabil_', 'fluxo_nao_finito')): return 'fcf'
    if code.startswith(('posicao_', 'quantidade_data')): return 'capital_date'
    if code.startswith(('quantidade', 'escala_quantidade', 'classes_capital', 'composicao_capital', 'total_capital', 'capital_valor')): return 'quantities'
    if code.startswith(('classe:', 'cotac', 'fornecedor', 'yahoo')): return 'prices'
    if code.startswith(('eventos_', 'evento_')): return 'events'
    if code.startswith(('posicao_', 'quantidade_data')): return 'capital_date'
    if code.startswith('valor_mercado_nao_positivo'): return 'invalid_value'
    return 'other'


def blocker_tree(issues, eligibility=None):
    grouped = {}; consequences = []
    for code in sorted(set(issues)):
        if code.startswith(('valor_mercado_incompleto_', 'yield_')):
            consequences.append(code)
        else:
            grouped.setdefault(issue_group(code), []).append(code)
    if eligibility and eligibility['state'] != 'eligible':
        grouped.setdefault('eligibility', []).append('eligibilidade:' + eligibility['reason'])
    groups = [{'requirement': key, 'label': LABELS[key], 'codes': sorted(set(grouped[key]))}
              for key in ORDER if key in grouped]
    primary = groups[0] if groups else {'requirement': 'complete' if not issues else 'other',
                                     'label': LABELS['complete' if not issues else 'other'], 'codes': []}
    return {'primary': primary, 'causes': groups, 'consequences': consequences,
            'all_issues': sorted(set(issues)), 'priority': list(ORDER),
            'note': 'Uma causa principal por companhia; consequências não contam como causas adicionais.'}
