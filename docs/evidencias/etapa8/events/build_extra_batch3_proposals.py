"""Conciliações documentais das seis posições novas; mantém bloqueios reais."""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent
BASE=OUT/'extra_batch3'
annual={x['cnpj']:x for x in json.loads((BASE/'annual_manifest.json').read_text(encoding='utf8'))}
monthly=json.loads((BASE/'monthly_manifest.json').read_text(encoding='utf8'))

def build(c, ticker, seq, pages, reason, facts, opening, closing, movements):
    a=annual[c];cap=a['capital'];m=next(x for x in monthly if x['cnpj']==c and seq in x['file'])
    src=a['source'];url=src.get('url',cap['source']);container=src.get('native_package')
    p=dict(cnpj=c,cvm=cap['cvm'],document_id=cap['document_id'],reference=cap['reference'],version=cap['version'],
        class_id='ON',ticker=ticker,from_date='2025-12-30',to_date='2025-12-31',status='verified',
        evidence_kind='capital_invariance',quantities=['issued','treasury'],source=url,
        source_sha256=src.get('sha256',a['pdf_sha256']),location='Anual páginas físicas '+','.join(map(str,pages))+'; informe próprio dezembroIPE'+seq+'v1p1.',
        reason=reason,expected_position={'issued':cap['issued'],'treasury':cap['treasury'],'position_date':'2025-12-31'},
        classification='primary_complete_annual_rollforward_and_own_ledger',financial_components_not_modified=True)
    source=dict(kind='complete_annual_equity_reconciliation',component='issued',url=url,file=a['pdf_file'],sha256=a['pdf_sha256'],pages=pages,facts=facts,scope=['2025-01-01','2025-12-31'])
    if container:source.update(container_file=container,container_sha256=src['sha256'],member=src['pdf_member'])
    p['supporting_sources']=[source,dict(kind='individual_own_monthly_treasury_ledger',component='treasury',url=m.get('final_url',m['url']),
        file=m['file'],sha256=m['sha256'],pages=[1],ipe=m['ipe'],opening=opening,closing=closing,movements=movements,scope=['2025-12-01','2025-12-31'])]
    assert closing==cap['treasury']
    return p

proposals=[]
proposals.append(build('08170849000115','DESK3','988993',[17,68,69,70],
    'A nota17a apresenta tabela completa de movimentos efetivos de emitidas, com datas04/02,18/03,20/06,21/07,13/11/2025 e soma exata340408ON, conciliando115625360+340408=115965768. O informe próprio de dezembro registra somente transferência248ON em08/12, fecha12471ON igual à nota17b. As quantidades do fechamento30/12 permanecem válidas31/12; não se converte aprovação em vigência, pois a fonte rotula a tabela como movimentações e dá saldos acumulados após cada movimento.',
    {'issued_opening':'115625360','issued_increases':['23340','217640','11670','29175','58583'],'issued_closing':'115965768','residual':'0','last_issued_movement_date':'2025-11-13','annual_treasury_rollforward':'116094-103623=12471'},
    '12719','12471',[{'date':'2025-12-08','quantity':'-248','kind':'ILP_transfer'}]))

proposals.append(build('04986320000113','SEER3','990127',[18,70,71,72],
    'A DMPL completa mantém a coluna capital inalterada em2025; nota17a fixa128721560ON e distingue limite autorizado de emissão efetiva. Notas17b/e conciliam o plano por transferência de tesouraria:2100900-604479(fevereiro)-389498(agosto)=1106923. O informe próprio de dezembro marca ausência de operações e repete1106923ON inicial/final. A conclusão decorre da conciliação anual completa mais o livro próprio do mês, não apenas de saldos iguais ou consulta vazia.',
    {'issued':'128721560','capital_gross_mil':'991644','capital_costs_mil':'4095','capital_net_mil':'987549','annual_capital_movement_mil':'0','treasury_rollforward':'2100900-604479-389498=1106923'},
    '1106923','1106923',[]))

proposals.append(build('52548435000179','JSLG3','990030',[27,31,32,101,102],
    'A nota25.1 fixa286431078ON em2025/2024; a DMPL completa mantém capital806688MIL sem movimento. O plano descrito na nota25.2 utiliza ações da controladoraSimpar, não cria açõesJSL. Reorganização aprovada30/12 tem eficácia explicitamente01/01/2026 e não impacta capital, conforme nota1.2(p31-32), portanto não se antecipa esse evento ao corte. O informe próprio de dezembro marca nenhuma operação emON, mantendo1986132ON. O saldoCRA1000 é outro instrumento e não integra o valor de mercado do capital.',
    {'issued':'286431078','capital_net_mil':'806688','annual_capital_movement_mil':'0','treasury':'1986132','reorganization_approval_date':'2025-12-30','reorganization_effective_date':'2026-01-01','reorganization_capital_impact':'none_explicit'},
    '1986132','1986132',[]))

proposals.append(build('16676520000159','MATD3','989362',[33,84,85,87],
    'A nota21 apresenta333548825ON e o rollforward completo das próprias. A redução de emitidas345157525-5729500-5879200=333548825 é conciliada pelos cancelamentos apresentados; as datas de aprovação19/03 e10/09 permanecem identificadas como aprovação, sem serem rotuladas como eficácia. O informe próprio declara ser a recompra50000ON em30/12 a única operação de dezembro, saldo1372400→1422400, igual à anual. A compra ocorre no pregão30/12 e está refletida na posição de fechamento; a revisão cobre esse fechamento e31/12, não um momento anterior à execução. Nota21b também informa que nenhum beneficiário exerceu opções disponíveis, sem inventar emissão em2025.',
    {'issued_opening':'345157525','cancellations':['5729500','5879200'],'issued_closing':'333548825','issued_residual':'0','treasury_opening_december':'1372400','treasury_close':'1422400','only_december_operation':'50000ON purchase on30Dec'},
    '1372400','1422400',[{'date':'2025-12-30','quantity':'50000','kind':'market_repurchase','boundary':'completed_in_price_trading_day_before_close'}]))

(OUT/'proposals_extra_batch3.json').write_text(json.dumps(proposals,ensure_ascii=False,indent=2),encoding='utf8')

# Casos ainda não aptos: nunca recebem revisão genérica positiva.
blau_native=BASE/'58430828000160_annual_157378_native.pdf'
blau_notices=json.loads((BASE/'blau_bonus_manifest.json').read_text(encoding='utf8'))
pending=[{'cnpj':'58430828000160','status':'intra_document_scope_conflict_and_price_basis_event',
    'annual_document':annual['58430828000160']['capital']['document_id'],'version':'2',
    'standard_composition_issued':'230984962','standard_treasury':'2227160','note27_gross_issued':'233212121','note27_treasury':'2227160',
    'note27_net':'230984961','standard_vs_note_net_residual':'1','monthly_own_dec_treasury':'1713200',
    'bonus_new_issued':'53818182','pre_bonus_gross_issued_derived':'179393939','bonus_factor':'1.3',
    'approval_date':'2025-12-29','record_date':'2026-01-05','ex_date':'2026-01-06','credit_date':'2026-01-08',
    'native_pdf':{'file':blau_native.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(blau_native.read_bytes()).hexdigest(),'pages':[3,93,94]},
    'notices':blau_notices,'monthly_source':next(x for x in monthly if x['cnpj']=='58430828000160' and '989701' in x['file']),
    'conclusion':'Não transportar a posição anual pós-bonificação ao preço30/12/combonificação. Eventual reconstrução histórica precisa declarar a base econômica anterior, preservar os fatos brutos contraditórios e comprovar suas quantidades; não basta corrigir data de aprovação. Nenhuma proposta positiva neste arquivo.'},
    {'cnpj':'89463822000112','status':'effective_issued_dates_and_own_treasury_bridge_missing','annual_document':annual['89463822000112']['capital']['document_id'],
     'issued':'46687694','treasury':'0','source_annual':annual['89463822000112'],'monthly_2026_index':[m['ipe'] for m in monthly if m['cnpj']=='89463822000112'],
     'missing':'A nota22 abre emitidas emMIL e atos de janeiro/junho/setembro, mas não oferece posição exata pré-pregão30/12 nem livro próprio de tesouraria do intervalo. O índice contém somente consolidado de administradores; data da ata não é automaticamente vigência.'}]
(OUT/'pending_extra_batch3.json').write_text(json.dumps(pending,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'proposals':len(proposals),'pending':len(pending)}))
