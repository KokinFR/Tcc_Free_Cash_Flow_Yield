"""Seleção da evidência mensal IPE, independente do mês da entrega."""
import re


def select_individual_month(records, reference, as_of):
    candidates = [r for r in records if r['Data_Referencia'] == reference
                  and 'Valores Mobili' in r['Categoria'] and 'Individual' in r['Tipo']
                  and r['Data_Entrega'] <= as_of]
    selected = {}
    for row in candidates:
        key = (re.sub(r'\D', '', row['CNPJ_Companhia']), str(row['Codigo_CVM']).zfill(6),
               row['Data_Referencia'], row['Tipo'])
        if key not in selected or (int(row['Versao']), row['Data_Entrega']) > (int(selected[key]['Versao']), selected[key]['Data_Entrega']):
            selected[key] = row
    return list(selected.values())
