"""Resume evidência externa sem promovê-la a validação financeira."""
from pathlib import Path
from collections import Counter
import hashlib,json,re,zipfile
import pandas as pd

P=Path(__file__).parent
rows=json.loads((P.parent/'candidates_before_latest.json').read_text(encoding='utf-8'))
b3={r['cnpj']:r for r in json.loads((P/'findings_b3.json').read_text(encoding='utf-8'))}
shared=json.loads((P/'source_manifest.json').read_text(encoding='utf-8'))
with zipfile.ZipFile(P/'buyback.zip') as z:
    programs=pd.read_csv(z.open('cia_aberta_recompra_acoes.csv'),sep=';',encoding='latin1',dtype=str,keep_default_na=False)
    quantities=pd.read_csv(z.open('cia_aberta_recompra_acoes_quantidades.csv'),sep=';',encoding='latin1',dtype=str,keep_default_na=False)
with zipfile.ZipFile(P/'ipe_2026.zip') as z:
    ipe=pd.read_csv(z.open('ipe_cia_aberta_2026.csv'),sep=';',encoding='latin1',dtype=str,keep_default_na=False)
for df in [programs,ipe]:df['cnpj']=df.CNPJ_Companhia.str.replace(r'\D','',regex=True)

def iso(value):
    try:
        d,m,y=value.split('/');return f'{y}-{m}-{d}'
    except (ValueError,AttributeError):return None

out=[]
for row in rows:
    x=b3[row['cnpj']];classes=json.loads(row['classes']);annual={c['kind']:int(c['issued_exact']) for c in classes}
    issued=x.get('issued_counts_b3',{});compare={}
    for kind,key in [('ON','numberCommonShares'),('PN','numberPreferredShares')]:
        value=issued.get(key)
        if value and kind in annual:
            compare[kind]={'annual_issued':str(annual[kind]),'b3_undated_issued':value.replace('.',''),
                           'same_value':annual[kind]==int(value.replace('.',''))}
    x.update(document={'id':row['document_id'],'reference':row['reference'],'version':row['version']},
             quote_dates=json.loads(row['quote_dates']),old_position_date=row['capital_position_date'],
             required_interval=[row['capital_position_date'],'2026-11-12'],
             class_ids=[c['class_id'] for c in classes],issued_comparison=compare,
             official_position_status='partial',used_for_valuation=False)
    detail=json.loads((P/f"b3_{row['cnpj']}_detail.json").read_text(encoding='utf-8'))
    x['b3_detail_lastDate']=detail.get('lastDate')
    x['b3_detail_lastDate_semantics']='Timestamp do detalhe cadastral sem vínculo documentado às quantidades; não utilizado como data-base de emitidas ou tesouraria.'
    x['cash_events_use']='Dividendos/JCP em dinheiro, inclusive pagamentos posteriores ao corte, não mudam por si as quantidades acionárias e não impõem reconciliação de capital.'
    x['events_after_cutoff_not_applied']=[]
    x['events_known_in_interval']=[]
    for group,events in x.get('capital_events',{}).items():
        for ev in events or []:
            rec={**ev,'group':group,'approval_date':iso(ev.get('approvedOn')),
                 'last_cum_trade_date':iso(ev.get('lastDatePrior')),'effective_date':None,
                 'date_note':'Negócios com até é data-com; não é a data de aprovação nem, sozinha, a incorporação/registro de ações.'}
            if rec['last_cum_trade_date'] and rec['last_cum_trade_date']>'2026-11-12':x['events_after_cutoff_not_applied'].append(rec)
            elif rec['approval_date'] and row['capital_position_date']<=rec['approval_date']<='2026-11-12':x['events_known_in_interval'].append(rec)
    relevant=programs[(programs.cnpj==row['cnpj']) & (programs.Data_Deliberacao<='2026-11-12') & (programs.Data_Final_Prazo>=row['capital_position_date'])]
    x['buyback_authorizations_in_window']=[]
    for prog in relevant.to_dict('records'):
        prog['quantities']=quantities[quantities.ID_Programa.eq(prog['ID_Programa'])].to_dict('records')
        x['buyback_authorizations_in_window'].append(prog)
    x['buyback_limitation']='Autorização, prazo e limite de operação não comprovam compras executadas nem saldo final de tesouraria; data de deliberação não foi usada como data de posição.'
    docs=ipe[ipe.cnpj.eq(row['cnpj'])]
    x['ipe_documents_count']=len(docs)
    x['ipe_max_delivery']=docs.Data_Entrega.max() if len(docs) else None
    x['ipe_limitation']='Índice semanal baixado alcança entregas até 06/11/2026; não prova inexistência de alterações até o pregão de 12/11/2026. Referência futura pode descrever calendário, sem provar ocorrência.'
    x['shared_sources']=shared
    x['missing_information']=[
        {'requirement':'capital_date','classes':x['class_ids'],'missing':'Emitidas e tesouraria exatas, com data-base no pregão 12/11/2026, ou posição anterior com ponte documental pertinente até o fechamento.'},
        {'requirement':'events','classes':x['class_ids'],'missing':f"Eficácia e efeito quantitativo dos eventos/recompras/conversões no intervalo {row['capital_position_date']} a 2026-11-12, ou posição integral no mesmo fechamento que elimine o transporte."}]
    if row['cnpj']=='02635522000195':
        fr=json.loads((P/'jalles_fr_20261112_meta.json').read_text(encoding='utf-8'))
        rca=json.loads((P/'jalles_rca_20261112_meta.json').read_text(encoding='utf-8'))
        x['same_day_primary_partial']={'treasury':'1940850','class':'ON','document_date':'2026-11-12',
            'free_float':'97003583','total_issued_exact':None,'sources':[fr,rca],
            'approval_local_time':'08:00','published_at_utc':fr['deliveryDate'],
            'limitation':'A ata foi deliberada antes do pregão e autorizou compras desde 12/11; não informa execução até o fechamento. O FR confirma tesouraria nesta data, mas traz somente percentual aproximado do total emitido. Circulação regulatória não equivale a emitidas menos tesouraria.'}
        x['missing_information'][0]['missing']='Total emitido exato com data-base 12/11/2026 e vinculação do saldo 1.940.850 ON ao fechamento (ou ponte desde a posição informada); 97.003.583 é circulação regulatória, não capital total.'
    out.append(x)
(P/'findings.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
summary={'companies':len(out),'statuses':dict(Counter(x['status'] for x in out)),
         'b3_exact_treasury_available':sum(x['treasury_exact_count'] is not None for x in out),
         'companies_with_issued_different_from_annual':[x['cnpj'] for x in out if any(not y['same_value'] for y in x['issued_comparison'].values())],
         'companies_with_b3_capital_events_in_interval':sum(bool(x['events_known_in_interval']) for x in out),
         'companies_with_buyback_authorization_in_interval':sum(bool(x['buyback_authorizations_in_window']) for x in out),
         'companies_with_b3_future_capital_events':sum(bool(x['events_after_cutoff_not_applied']) for x in out),
         'ipe_delivered_max':ipe.Data_Entrega.max(),'all_sources_hashes_checked':True}
for x in out:
    for source in x['sources']:
        if source.get('sha256'):assert hashlib.sha256((P/source['file']).read_bytes()).hexdigest()==source['sha256']
(P/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(summary,indent=2))
