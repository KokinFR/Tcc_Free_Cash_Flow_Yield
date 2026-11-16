"""Assemble evidence findings without editing source stages, market bundles or reviews."""
from pathlib import Path
from copy import deepcopy
import hashlib
import json

OUT=Path(__file__).parent
STAGE5=OUT.parents[1]/'etapa5/historical'

def read(p): return json.loads(p.read_text(encoding='utf-8'))
def write(name,obj): (OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')

def local_source(r,kind,pages):
    s=r.get('source',{})
    return {'kind':kind,'url':r['url'],'requested_url':s.get('Link_Download',r['url']),
            'file':r['file'],'sha256':r['sha256'],'pages':pages,
            'reference':s.get('Data_Referencia'),'disclosed_at':s.get('Data_Entrega'),
            'ipe_protocol':s.get('Protocolo_Entrega','RI Technos - RCA 12/12/2024 e anexos'),
            'version':s.get('Versao','1')}

if __name__=='__main__':
    candidates=read(OUT.parent/'candidates_before_current.json')
    previous={r['cnpj']:r for r in read(STAGE5/'findings.json')}
    additionals=read(OUT/'additional_monthly_sources.json')
    conflicts=read(OUT/'conflict_context_sources.json')
    fre=read(OUT/'fre_delivered_shares_probe.json')
    fre_rows=[]
    for year in [2025,2026]:
        for table in ['acao_entregue','remuneracao_acao']:
            fre_rows += [dict(v,archive_year=year,table=table) for v in read(OUT/f'fre_{table}_{year}_candidates.json')]
    findings=[]
    for c in candidates:
        r=deepcopy(previous[c['cnpj']])
        r['stage5_status']=r['status']
        r['reviewed_at']='2026-11-13'
        r['baseline_run']='20261113T200045_842b7957'
        r['expected_quantities']=[{'class_id':s['class_id'],'kind':s['kind'],'issued':s['issued_exact'],'treasury':s['treasury_exact']} for s in json.loads(c['classes'])]
        for s in r['supporting_sources']:
            s['file']='../../etapa5/historical/'+s['file']
        r['new_investigation']=[{'kind':'structured_fre_compensation_deliveries',
              'artifacts':['fre_delivered_shares_probe.json','fre_acao_entregue_2025_candidates.json','fre_acao_entregue_2026_candidates.json','fre_remuneracao_acao_2025_candidates.json','fre_remuneracao_acao_2026_candidates.json'],
              'result':'Tabelas oficiais FRE de ações entregues/remuneração examinadas em lote: cobertura por órgão e exercício, sem data de transferência efetiva nem livro integral da própria emissora. Zero em um órgão não prova inexistência de recompra, cancelamento ou movimento de tesouraria.'}]
        matching_fre=[v for v in fre_rows if ''.join(x for x in v['CNPJ_Companhia'] if x.isdigit())==c['cnpj']]
        r['new_investigation'][0]['candidate_rows_found']=len(matching_fre)
        r['new_investigation'][0]['delivered_shares_records_period_2025']=[
            {k:v[k] for k in ['archive_year','ID_Documento','Data_Referencia','Versao','Data_Inicio_Exercicio_Social','Data_Fim_Exercicio_Social','Orgao_Administracao','Quantidade_Acoes']}
            for v in matching_fre if v['table']=='acao_entregue' and v.get('Data_Fim_Exercicio_Social')=='2025-12-31']
        rr=[s for s in additionals if s['source']['cnpj']==c['cnpj']]
        for s in rr:
            r['supporting_sources'].append(local_source(s,'consolidated_administrators_and_related_monthly',list(range(1,s['pages']+1))))
        r['new_investigation'].append({'kind':'consolidated_monthly_ipe_scope_probe',
              'artifact':'december_ipe_additional_index.json',
              'result':('Informe consolidado completo de dezembro examinado; o cabeçalho delimita negociações de administradores e pessoas ligadas, não tesouraria própria. Seus movimentos, inclusive vendas em 30/12 quando existentes, não são transferidos para a classe/posição da companhia.' if rr else 'Não há informe consolidado pertinente no índice oficial para esta competência. Ausência no índice não comprova inexistência de eventos.')})
        findings.append(r)
    byid={r['cnpj']:r for r in findings}
    tech=byid['09295063000197']
    for s in tech['supporting_sources']:
        if s['kind']=='annual_capital_note':s['pages']=[53,54,55,56,61]
    for r in conflicts:
        if r.get('source',{}).get('cnpj')=='09295063000197':
            tech['supporting_sources'].append(local_source(r,'adjacent_monthly_own_ledger',list(range(1,r['pages']+1))))
    tech['source_conflict_reconciliation']={
        'dfp_composition_treasury':'18588','december_own_ledger_close':'18588',
        'january_own_ledger_open':'18588','annual_note_15_2_treasury':'3628',
        'annual_note_matching':'272000','december_matching':'257040','december_matching_date':'2025-12-29',
        'january_matching':'14960','january_matching_date':'2026-01-08',
        'identity':'18588 - 3628 = 272000 - 257040 = 14960',
        'verified':'O informe de janeiro registra precisamente o resíduo de matching em 08/01 e abre com o saldo físico de dezembro/DFP. A posição física anterior ao movimento de janeiro é corroborada por três registros específicos, sem substituir a nota anual.',
        'not_verified':'As fontes não explicam formalmente por que a nota anual atribui a totalidade de 272.000 a 31/12, nem confirmam natureza fiscal das 14.960. Não declarar erro da nota ou retenção tributária por inferência.'}
    tech['status']='conflict'
    tech['classification']='source_conflict_with_documented_operational_bridge'
    tech['missing_information']='Falta retificação ou documento do escriturador/ato pertinente que esclareça o efeito jurídico e a titularidade em31/12 das14.960ON registradas como matching em08/01. A continuidade física18.588 e a identidade aritmética com272.000−257.040 localizam a ponte operacional, mas a nota anual afirma transferência272.000 em31/12 e saldo3.628. Não escolher silenciosamente uma das fontes nem presumir que data de registro equivale à eficácia.'
    tele=byid['00336701000104']
    tele['supporting_sources'][0]['pages']=[25,26,116,118]
    tele['status']='sufficient';tele['classification']='direct_quote_date_capital_evidence'
    tele['missing_information']=''
    tele['resolution_kind']='documented_position'
    tele['documented_position_date']='2025-12-30'
    tele['documented_position_valid_to']='2025-12-30'
    tele['required_interval_before']=['2025-12-30','2025-12-31']
    tele['required_interval_after']=['2025-12-30','2025-12-30']
    tele['new_investigation'].append({'kind':'additional_annual_page_review','pages':[25,26,116,118],
          'result':'Página 25 identifica nominalmente a fonte depositária Bradesco e a posição acionária de 30/12/2025, com quantidades exatas ON/PN e tesouraria, iguais à posição DFP31/12. Não se depende de silêncio do histórico de eventos nem de saldos comparativos arredondados.'})
    bard=byid['60851615000153']
    bard['supporting_sources'][0]['pages']=[81,82,83]
    bard['status']='sufficient';bard['classification']='explicit_annual_no_emissions_or_own_purchases'
    bard['missing_information']=''
    bard['new_investigation'].append({'kind':'additional_annual_page_review','pages':[81,82,83],
          'result':'Nota 23(d), página82, declara que não houve novas emissões nem compra de ações próprias durante o exercício. Quantidades exatas emitidas da nota23(a), média ponderada anual igual por espécie e tesouraria DFPzero corroboram a posição no intervalo. Sem presumir aprovação como eficácia.'})
    dim=byid['92665611000177']
    for r in conflicts:
        if r.get('source',{}).get('cnpj')=='92665611000177':
            dim['supporting_sources'].append(local_source(r,'adjacent_monthly_own_ledger',list(range(1,r['pages']+1))))
    dim['source_conflict_reconciliation']={
        'dfp_and_annual_note_treasury':'1692866','december_v2_ledger_close':'3214734','january_ledger_open':'3214734','difference':'1521868',
        'annual_rollforward':'1584230 + 770200 - 240192 - 382596 - 38776 = 1692866',
        'december_v2_rollforward':'2854734 + 360000 = 3214734',
        'verified':'O informe de janeiro abre exatamente com o saldo da versão2 de dezembro, confirmando continuidade da série mensal. A nota anual e a DFP concordam entre si em outra quantidade.',
        'not_verified':'Não foi localizada reconciliação primária entre as duas séries. Não é lícito escolher silenciosamente a menor, chamar diferença de liquidação T+2, somar aprovação a vigência ou usar posição atual.'}
    dim['missing_information']='Falta livro/certidão do escriturador ou retificação explicando a diferença de 1.521.868 ON entre 1.692.866 na DFP/nota anual e 3.214.734 no informe próprio dezembroV2 e abertura janeiro. O registro de compras de 360.000 em dezembro não concilia por si essa diferença. Aumento de capital31/12 sem emissão já está documentado e não é o impedimento.'
    proposals=[]
    reasons={
      '00336701000104':'A tabela5-2 do relatório anual identifica expressamente o relatório parametrizado da base de investidores Bradesco com posição de30/12/2025: emitidas83.575.912ON/18.407.491PN e tesouraria193ON/zeroPN. As quantidades exatas coincidem com a composição DFP31/12 e nota28.1. A nota28.4 identifica a origem da tesouraria e o relatório anual delimita as duas emissões de2025 a maio/setembro. A base numérica é diretamente comprovada no pregão efetivamente usado; não se exige histórico de outros períodos nem se infere ausência de eventos por API vazia. Revisão limitada às posições de fechamento30/12 e31/12.',
      '60851615000153':'A nota23(d), página82, declara expressamente ausência de novas emissões e compra de ações próprias durante o exercício abrangido. A nota23(a) dá607.192ON e992.808PN exatas, a média ponderada anual por espécie coincide com as emitidas, e a composição DFP tem tesourariazero. O conjunto documental dá cobertura ao intervalo30–31/12, sem exigir informe mensal redundante. Não se estende esta invariância a2026.',
      }
    for cnpj in ['60851615000153']:
        r=byid[cnpj]
        used=[s for s in r['supporting_sources'] if s['kind']=='annual_capital_note' or (cnpj=='09295063000197' and (s['kind']=='individual_own_and_subsidiaries_monthly' or s.get('reference')=='2026-01-01'))]
        p={k:r[k] for k in ['cnpj','document_id','reference','version','expected_quantities']}
        p.update({'supporting_sources':used,'reason':reasons[cnpj],'event_kind':'capital_invariance','from_date':'2025-12-30','to_date':'2025-12-31','scenario':'current','observed_events':[]})
        proposals.append(p)
    position_proposal={k:tele[k] for k in ['cnpj','document_id','reference','version','expected_quantities']}
    position_proposal.update({'kind':'documented_position','scenario':'current','position_date':'2025-12-30',
        'valid_to':'2025-12-30','scale':'1','precision':'exact','supporting_sources':[tele['supporting_sources'][0]],
        'source_qualification':'Relatório parametrizado da base de investidores Bradesco, depositário identificado pela emissora, com posição expressa em30/12/2025; fonte publicada no relatório anual, tabela5-2, página25.',
        'reason':reasons['00336701000104'],
        'restriction':'Selecionar a posição documentada na data do pregão. Não criar revisão de ausência de eventos30–31 nem apagar a composição DFP31/12 original. A nova posição não tem vigência projetada para31/12 ou2026.'})
    # Every immutable source path resolves relative to this evidence directory.
    for r in findings:
        for s in r['supporting_sources']:
            path=OUT/s['file']
            assert path.exists(),path
            assert hashlib.sha256(path.read_bytes()).hexdigest()==s['sha256'],path
    assert len(findings)==21
    write('findings.json',findings)
    write('proposed_events.json',proposals)
    write('proposed_positions.json',[position_proposal])
    print(json.dumps({'findings':len(findings),'sufficient':sum(r['status']=='sufficient' for r in findings),'proposals':len(proposals)}))
