"""Abertura documental de uma rubrica; o valor original nunca é substituído.

O CPC 03 distingue caixa de aquisições, passivo de arrendamento e não caixa.
A seleção do CAPEX é a política explícita do projeto, não uma prescrição de FCF.
"""
from decimal import Decimal,InvalidOperation
import re
from .normalization import cnpj,text

POLICY='operating_cash_assets_v1'
INCLUDED={'property_plant_equipment','intangible','other_long_lived_operating_asset'}
EXCLUDED={'lease_initial_direct_cost','lease_liability_payment','non_cash_asset_acquisition',
          'financial_or_corporate','disposal_receipt','inventory_or_consumable_biological_asset',
          'cash_acquired','restricted_cash_transfer'}
SCALES={'UNIDADE':1,'UNIDADES':1,'MIL':1000,'MILHAO':1000000,'MILHOES':1000000}


def _decimal(value):
    try:result=Decimal(str(value))
    except InvalidOperation:raise ValueError('Componente ausente ou não numérico') from None
    if not result.is_finite():raise ValueError('Componente não finito')
    return result


def component_breakdown(override,row,review):
    """Exige conciliação exata, fontes e vínculo ao documento/coluna anuais."""
    if not isinstance(review,dict) or override.get('policy')!=POLICY:
        raise ValueError('Política ou contexto documental ausente')
    if not isinstance(review.get('accounts'),dict) or review['accounts'].get(row['CD_CONTA'])!=override:
        raise ValueError('Abertura vinculada a outra rubrica')
    if _decimal(override.get('raw_value'))!=_decimal(row['VL_CONTA']):
        raise ValueError('Abertura de outro valor original')
    binding=override.get('binding',{})
    if not isinstance(binding,dict):raise ValueError('Vínculo documental inválido')
    if not all(binding.get(k) for k in ['cvm','period_start','period_end']):
        raise ValueError('Identidade/período incompletos')
    for key in ['cnpj','document_id','reference','version','statement']:
        if not binding.get(key) or str(binding[key])!=str(review.get(key)):
            raise ValueError('Abertura de outro documento/escopo')
    if (cnpj(row['CNPJ_CIA'])!=binding['cnpj'] or row['DT_REFER']!=binding['reference']
            or str(row['VERSAO'])!=str(binding['version'])
            or str(row.get('CD_CVM','')).zfill(6)!=str(binding.get('cvm','')).zfill(6)
            or row['DT_INI_EXERC']!=binding.get('period_start')
            or row['DT_FIM_EXERC']!=binding.get('period_end')
            or text(row['ORDEM_EXERC'])!='ULTIMO'):
        raise ValueError('Abertura de outra identidade/período/coluna')
    source=override.get('source_document',{})
    if not isinstance(source,dict):raise ValueError('Fonte documental inválida')
    expected_scope='consolidated' if binding['statement'].endswith('_con') else 'individual'
    if (source.get('annual') is not True or source.get('scope')!=expected_scope
            or source.get('cnpj')!=binding['cnpj'] or str(source.get('cvm','')).zfill(6)!=str(binding['cvm']).zfill(6)
            or any(source.get(key)!=binding.get(key) for key in ['period_start','period_end'])
            or source.get('scale')!=row['ESCALA_MOEDA'] or source.get('currency')!=row['MOEDA']):
        raise ValueError('Abertura sem prova do escopo/unidade/identidade anual')
    if (not str(override.get('source','')).startswith('https://') or not override.get('source_file')
            or not re.fullmatch('[0-9a-f]{64}',str(override.get('source_sha256','')))):
        raise ValueError('Abertura sem referência física e hash da fonte')
    scale=SCALES.get(text(row['ESCALA_MOEDA']))
    if scale is None or text(row['MOEDA']) not in {'REAL','REAIS','BRL'}:
        raise ValueError('Unidade ou moeda desconhecida')
    components=override.get('components')
    if not isinstance(components,list) or len(components)<2:
        raise ValueError('Abertura requer componentes completos')
    outflow_sign=override.get('source_outflow_sign')
    if outflow_sign not in {'negative','positive'}:raise ValueError('Convenção de sinal não comprovada')
    sign=-1 if outflow_sign=='negative' else 1
    seen=set();result=[];total=Decimal(0)
    for component in components:
        if not isinstance(component,dict):raise ValueError('Componente estruturalmente inválido')
        identifier=component.get('id');nature=component.get('nature');decision=component.get('decision')
        effect=component.get('cash_effect')
        if not identifier or identifier in seen or not component.get('description') or not component.get('reason') or not component.get('location'):
            raise ValueError('Componente duplicado ou sem identificação/localizador/justificativa')
        seen.add(identifier)
        if component.get('scale')!=row['ESCALA_MOEDA'] or component.get('currency')!=row['MOEDA']:
            raise ValueError('Unidade do componente incompatível')
        amount=_decimal(component.get('raw_value'));total+=amount
        if effect not in {'cash_outflow','cash_inflow','non_cash'}:raise ValueError('Efeito de caixa desconhecido')
        if effect=='cash_outflow' and amount*sign<0 or effect=='cash_inflow' and amount*sign>0:
            raise ValueError('Sinal do componente contradiz efeito de caixa')
        if nature in INCLUDED:
            if decision!='include' or effect!='cash_outflow':raise ValueError('Aquisição operacional requer desembolso de caixa')
        elif nature in EXCLUDED:
            if decision!='exclude':raise ValueError('Componente fora da medida incluído indevidamente')
            if (nature=='non_cash_asset_acquisition')!=(effect=='non_cash'):
                raise ValueError('Aquisição sem caixa confundida com pagamento')
        else:raise ValueError('Natureza de componente ainda não resolvida')
        normalized=amount*scale;contribution=abs(normalized) if decision=='include' else Decimal(0)
        result.append({**component,'value_brl':float(normalized),'value_brl_exact':str(normalized),
                       'capex_contribution':float(contribution),'capex_contribution_exact':str(contribution)})
    if total!=_decimal(row['VL_CONTA']):raise ValueError('Componentes não conciliam exatamente a rubrica original')
    return {'policy':POLICY,'original_brl_exact':str(total*scale),'component_sum_brl_exact':str(total*scale),
            'components':result,'capex_contribution':sum(c['capex_contribution'] for c in result),
            'capex_contribution_exact':str(sum((Decimal(c['capex_contribution_exact']) for c in result),Decimal(0))),
            'reconciled':True,'source':override['source'],'source_file':override['source_file'],
            'source_sha256':override['source_sha256'],'binding':binding,'source_document':source}
