"""Análise comparativa do notebook; nunca fornece o numerador do ranking."""
import math

PRIMARY_POLICY = 'operating_cash_assets_v1'


def notebook_comparison(flow):
    accounts = flow.get('accounts', [])
    fco = next((a.get('value_brl') for a in accounts if a['code'] == '6.01'), None)
    fci = next((a.get('value_brl') for a in accounts if a['code'] == '6.02'), None)
    leases = [a for a in accounts if a['code'].startswith('6.03')]
    issues = []
    codes = [a['code'] for a in leases]
    if any(other.startswith(code + '.') for code in codes for other in codes):
        issues.append('lease_parent_child_overlap')
    if len(codes) != len(set(codes)):
        issues.append('duplicate_lease_account')
    if not leases:
        issues.append('lease_amount_not_declared_by_matching_account')
    amounts = [a.get('value_brl') for a in leases]
    if any(v is None or not math.isfinite(v) for v in amounts):
        issues.append('invalid_lease_amount')
    # A DFC conserva o sinal declarado. Não transforma pagamentos em adições.
    try:
        lease_sum = math.fsum(amounts) if leases and not issues else None
    except OverflowError:
        lease_sum = None
        issues.append('nonfinite_lease_sum')
    subtotal = fco + fci if fco is not None and fci is not None else None
    if subtotal is not None and not math.isfinite(subtotal):
        subtotal = None
        issues.append('nonfinite_investing_subtotal')
    proxy = subtotal + lease_sum if subtotal is not None and lease_sum is not None else None
    if proxy is not None and not math.isfinite(proxy):
        proxy = None
        issues.append('nonfinite_proxy')
    if fco is None or fci is None:
        issues.append('fco_or_fci_not_available')
    difference = proxy - flow['fcf'] if proxy is not None and flow.get('fcf') is not None else None
    if difference is not None and not math.isfinite(difference):
        difference = None
        issues.append('nonfinite_difference')
    return {
        'policy': 'notebook_fco_fci_signed_leases_comparison_v1',
        'status': 'diagnostic_only', 'ranking_eligible': False,
        'formula': 'FCO + FCI_TOTAL + ARRENDAMENTOS_COM_SINAL',
        'fco': fco, 'fci_total': fci, 'cash_after_investing': subtotal,
        'lease_accounts': leases, 'lease_sum_signed': lease_sum,
        'adjusted_proxy': proxy,
        'difference_from_primary': difference,
        'issues': issues,
        'note': 'Comparação algébrica, sem certificar natureza de todos os arrendamentos. '
                'Ausência de rubrica não vira zero; pais e filhos sobrepostos bloqueiam a soma. '
                'Não equivale a FCO menos CAPEX e não gera posição no ranking.',
    }
