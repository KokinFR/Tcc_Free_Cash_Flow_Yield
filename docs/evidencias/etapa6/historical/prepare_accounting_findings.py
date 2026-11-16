"""Record annual accounting ambiguities and one bounded review proposal; no config mutation."""
from pathlib import Path
from copy import deepcopy
import json

OUT=Path(__file__).parent
def read(n):return json.loads((OUT/n).read_text(encoding='utf-8'))
def write(n,o):(OUT/n).write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf-8')

if __name__=='__main__':
    cs=read('market_complete_no_fcf_before.json'); sources=read('accounting_sources.json')
    findings=[]
    for c,s in zip(cs,sources):
        flow=c['flow'];doc=c['document']
        issues=[deepcopy(a) for a in flow['accounts'] if a.get('decision')=='ambiguous' and a.get('value_brl')]
        findings.append({'cnpj':c['cnpj'],'name':c['name'],'document_id':doc['ID_DOC'],
          'reference':doc['DT_REFER'],'version':doc['VERSAO'],'received':doc['DT_RECEB'],
          'statement':c['statement'],'annual_period':flow['period'],'fco_brl':str(int(flow['fco'])),
          'identified_capex_brl':str(int(flow['capex'])),'fcf':None,
          'provisional_fcf_brl':str(int(flow['provisional_fcf'])),
          'market_cap_brl':str(c['market']['market_cap']),
          'market_complete':True,'yield_percent':None,
          'capital_classes':[{k:a.get(k) for k in ['class_id','kind','ticker','issued_exact','treasury_exact','outstanding_exact','position_date','price','price_date','price_source','currency','adjusted','adjustment_basis']} for a in c['market']['classes']],
          'classification':'legitimate_financial_requirement_with_source_composition_gap',
          'supporting_sources':[{'kind':'complete_annual_financial_statements','file':s['file'],
             'url':s['url'],'sha256':s['sha256'],'ipe_protocol':s['source']['Protocolo_Entrega'],
             'disclosed_at':s['source']['Data_Entrega'],'reference':doc['DT_REFER'],
             'version':s['source']['Versao']}],'unresolved_accounts':issues})
    tim,sm=findings
    tim['supporting_sources'][0]['pages']=[15,49,50,53,54,55,56,57,58,59]
    tim['new_findings']=[{'account':'6.02.04','raw_value':'35095.0000000000','scale':'MIL','currency':'REAL',
       'description':'Outros','evidence':'A DFC anual apresenta ingresso de35.095MIL em linha separada; o PDF completo não remete a nota explicativa para esta conta. Busca por valor e análise das notas12–16 não fornece composição conciliada.',
       'missing_information':'Composição dos35.095MIL por natureza e sinal bruto, para excluir possível compensação de desembolsos operacionais com ingressos. O sinal líquido positivo, isoladamente, não prova exclusão de CAPEX.'}]
    sm['supporting_sources'][0]['pages']=[39,42,43,56,61,62,64,66,68,70]
    sm['new_findings']=[
      {'account':'6.02.03','raw_value':'-1411892.0000000000','scale':'MIL','currency':'REAL',
       'description':'Adições ao ativo (plantio e tratos)',
       'evidence':'A DFC discrimina desembolso1.411.892MIL. Notas7 e11 distinguem tratos do ativo biológico corrente e plantas portadoras do imobilizado; as plantas portadoras têm ciclo produtivo médio de oito anos. Movimentações de ativo incluem itens que não são a rubrica de caixa.',
       'missing_information':'Conciliação da rubrica de caixa1.411.892MIL entre plantas portadoras e ativo biológico corrente, separando aquisições Nova Egito, juros capitalizados, transferências e movimentos sem caixa. Não transformar a soma das adições contábeis em CAPEX de caixa.'},
      {'account':'6.02.08','raw_value':'559.0000000000','scale':'MIL','currency':'REAL',
       'description':'Devolução de capital',
       'evidence':'A DFC anual, página39, nomeia esta entrada de559MIL como devolução de capital, em linha separada das aquisições operacionais e das adições ao ativo. Há proposta restrita de exclusão por natureza societária e direção de ingresso; não se atribui investida específica nem se confunde com as reduções da controladora na nota10.',
       'missing_information':'A contraparte do recebimento não é identificada nas notas examinadas; não é necessária para concluir que a própria rubrica não nomeia desembolso de aquisição operacional. A aceitação da revisão específica fica sujeita à conferência independente.'},
      {'account':'6.02.09','raw_value':'-175966.0000000000','scale':'MIL','currency':'REAL',
       'description':'Aquisição de ativos Nova Egito',
       'evidence':'Nota1, páginas42–43, qualifica aquisição de ativos, não combinação de negócios. A composição operacional175.966MIL concilia exatamente67.864 de ativos biológicos +94.655 de plantas portadoras no imobilizado +13.447 de direitos de contratos no intangível. O direito de uso155.061MIL é adicional não monetário com passivo de arrendamento correspondente, não deve ser somado outra vez ao desembolso.',
       'missing_information':'Tratamento documental da parcela de ativo biológico corrente67.864MIL na definição de CAPEX operacional de longo prazo e conciliação completa com as rubricas6.02.02/03, evitando duplicidade. Não incluir175.966 por simples rótulo aquisição de ativos.'}]
    sm['non_cash_vs_cash_checks']={'nova_egito_cash_allocation_mil':{'biological':'67864','bearer_plants_ppe':'94655','contract_rights_intangible':'13447','sum':'175966'},
        'nova_egito_right_of_use_and_lease_non_cash_mil':'155061',
        'cash_plantio_tratos_mil':'1411892',
        'accounting_additions_excluding_nova_egito_mil':'(638288 - 94655) + (962779 - 67864) = 1438548',
        'unreconciled_difference_mil':'26656',
        'restriction':'A diferença26.656MIL não é ajuste autorizado nem parâmetro para forçar igualdade.'}
    write('accounting_findings.json',findings)
    s=sm['supporting_sources'][0]
    proposal={'cnpj':sm['cnpj'],'reference':sm['reference'],'version':sm['version'],
      'document_id':sm['document_id'],'statement':sm['statement'],'accounts':{
        '6.02.08':{'decision':'exclude',
          'reason':'A DFC anual identifica expressamente entrada de caixa por devolução de capital, separada das adições a ativos e da aquisição Nova Egito. Movimento de capital societário recebido não é desembolso de aquisição operacional. Revisão exclusiva desta conta; as duas demais ambiguidades permanecem e não há FCF/yield validado.',
          'source':s['url'],'location':'PDF físico39, DFC consolidada; IPE '+s['ipe_protocol']+'; DFP157941V1 exercício01/04/2025–31/03/2026; conta6.02.08',
          'description':'Devolução de capital','raw_value':'559.0000000000','scale':'MIL','currency':'REAL','sign':'positive',
          'reviewed_at':'2026-11-13','valid_until':'2027-11-13',
          'revalidate_on':'qualquer mudança de documento, versão, conta, valor ou descrição; no máximo na validade'}},
      'supporting_sources':[dict(s,pages=[39])],
      'limitation':'A contraparte da devolução não é identificada; não se usa a redução296.204MIL de investimento da controladora como reconciliação dos559MIL consolidados.'}
    write('proposed_accounting_reviews.json',[proposal])
    print('2 findings, 1 bounded account proposal; no source/config mutation')
