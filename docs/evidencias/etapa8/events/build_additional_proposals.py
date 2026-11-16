"""Decisões documentais para revisão do orquestrador; não altera produção."""
from pathlib import Path
import json, hashlib

ROOT=Path(__file__).resolve().parents[4]
OUT=Path(__file__).resolve().parent
load=lambda p: json.loads((ROOT/p).read_text(encoding='utf8'))
proposals=json.loads((OUT/'proposals.json').read_text(encoding='utf8'))
proposals=[p for p in proposals if p['cnpj'] in {'01896779000138','05878397000132'}]
annual={r['cnpj']:r for r in load('docs/evidencias/etapa8/events/new_annual/manifest.json')}
monthly=load('docs/evidencias/etapa8/events/monthly/manifest.json')
notes=load('docs/evidencias/etapa8/accounting/issued_note_findings.json')

def base(cnpj, cls, ticker, issued, treasury, pages, reason):
    a=annual[cnpj];d=a['annual_document']
    return dict(cnpj=cnpj,cvm=d['CD_CVM'],document_id=d['ID_DOC'],reference=d['DT_REFER'],version=d['VERSAO'],
        class_id=cls,ticker=ticker,from_date='2025-12-30',to_date='2025-12-31',status='verified',
        evidence_kind='capital_invariance',quantities=['issued','treasury'],source=a['url'],source_sha256=a['sha256'],
        location='Documento anual completo, páginas físicas '+','.join(map(str,pages))+'; informe próprio de dezembro conforme fontes auxiliares.',
        reason=reason,supporting_sources=[],expected_position={'issued':str(issued),'treasury':str(treasury),'position_date':'2025-12-31'},
        financial_components_not_modified=True,scope=['closing_2025-12-30','closing_2025-12-31'])

def monthly_source(cnpj, seq, opening, closing, movements, pages=[1]):
    m=next(r for r in monthly if r['cnpj']==cnpj and '_'+seq+'_' in r['file'])
    return dict(kind='individual_own_monthly_treasury_ledger',component='treasury',url=m['url'],
        file='docs/evidencias/etapa8/events/monthly/'+m['file'],sha256=m['sha256'],pages=pages,ipe=m['ipe'],
        opening=str(opening),closing=str(closing),movements=movements,scope=['2025-12-01','2025-12-31'])

details={
 '09288252000132':('ANIM3','991182','26008863','26008863',[]),
 '33839910000111':('VIVA3','989916','1125955','1125955',[]),
 '60840055000131':('FLRY3','990603','2175555','2175555',[]),
 '06047087000139':('RDOR3','990777','82755036','82882567',[{'date':'2025-12-29','quantity':'127531','kind':'return_to_own_treasury'}]),
}
for note in notes:
    c=note['cnpj'];ticker,seq,opening,closing,moves=details[c]
    pages=sorted({p for ps in note['pages'].values() for p in ps})
    reason=('Conciliação conjunta da demonstração anual completa: '+ ' '.join(note['findings'])+
        ' O formulário individual da própria emissora identifica explicitamente todas as operações de dezembro: '+
        ('nenhuma operação, com posição inicial e final idênticas.' if not moves else 'somente retorno de127531ON em29/12, antes do fechamento utilizado.')+
        ' Não se presume ausência por retorno vazio de API. A conclusão fica limitada à ponte30–31/12, sem transportar o capital até2026.')
    p=base(c,'ON',ticker,note['issued_on'],note['treasury_on'],pages,reason)
    p['classification']='primary_complete_annual_equity_reconciliation_and_own_monthly_ledger'
    p['audit_scope_note']=note['limitation']
    p['supporting_sources']=[dict(kind='complete_annual_equity_reconciliation',component='issued',**{k:v for k,v in note['source'].items() if k!='pages'},
        pages=pages,locations=note['pages'],findings=note['findings'],scope=['2025-01-01','2025-12-31']),
        monthly_source(c,seq,opening,closing,moves)]
    proposals.append(p)

# A bonificação efetivamente creditada em22/12 antecede o pregão histórico.
c='92690783000109';a=annual[c]
notice=next(x for x in load('docs/evidencias/etapa8/events/bonus_notices_manifest.json') if x['file'].startswith('metalgerdau'))
for cls,ticker,issued,treasury,opening,bonus,cancel in [('ON','GOAU3',486802764,959,365111201,121691563,0),('PN','GOAU4',838105184,1724,649238303,209510581,20643700)]:
    reason=('O relatório anual declara que o crédito da bonificação ocorreu em22/12/2025; a nota de capital fornece o rollforward exato por espécie. '
        'O formulário próprio de dezembro registra somente frações da bonificação no dia22, com fechamento idêntico ao anual. '
        'A autorização15/12, a data-base18/12 e o crédito22/12 ficam separados; nenhum desses movimentos ocorre após o fechamento30/12.')
    p=base(c,cls,ticker,issued,treasury,[18,91,92],reason)
    p['classification']='quantified_class_rollforward_bonus_credit_and_own_ledger'
    p['supporting_sources']=[dict(kind='annual_quantified_issued_rollforward',component='issued',file='docs/evidencias/etapa8/events/new_annual/'+a['file'],url=a['url'],sha256=a['sha256'],pages=[18,91,92],
        opening=str(opening),bonus=str(bonus),cancellations=str(cancel),closing=str(issued),residual='0',
        effective_bonus_date='2025-12-22',date_basis='annual_reports_credit_actually_occurred'),
        dict(kind='official_bonus_notice',component='issued',file='docs/evidencias/etapa8/events/'+notice['file'],url=notice['url'],sha256=notice['sha256'],pages=[1],approval_date='2025-12-15',record_date='2025-12-18',credit_date='2025-12-22'),
        monthly_source(c,'990561','0',treasury,[{'date':'2025-12-22','quantity':str(treasury),'kind':'bonus_fraction_pool','class_id':cls}])]
    proposals.append(p)

c='02800026000140';a=annual[c];notice=load('docs/evidencias/etapa8/events/cogna_issuer_notice_manifest.json')
p=base(c,'ON','COGN3',2064266831,68678656,[85],
    'A nota28.1 anual declara emissão efetivada de187660621ON, conciliando1876606210+187660621=2064266831. O aviso oficial separa aprovação18/12, data-base23/12, ex26/12 e crédito30/12. O preço30/12 está na base ex-bonificação desde26/12; quantidades pós-bonificação são compatíveis com essa base. Não se inventa horário do crédito30/12. O informe próprio retificadov2p25 fecha62435142+6243514=68678656ON, sendo bonificação a única operação de dezembro; o campo dia23 corresponde à data-base declarada, não é adotado como crédito. Não há outra operação posterior ao preço neste conjunto de movimentos explícitos.')
p['classification']='post_bonus_quantity_compatible_with_ex_price_basis_since_26Dec'
p['audit_scope_note']='A revisão usa a compatibilidade com a base ex-bonificação do preço, vigente desde26/12. O aviso informa a data30 de crédito, mas não seu horário; não se afirma que o crédito ocorreu antes de uma hora específica. Dia23 do informe não substitui a data30 de crédito do aviso.'
p['supporting_sources']=[dict(kind='annual_quantified_issued_rollforward',component='issued',file='docs/evidencias/etapa8/events/new_annual/'+a['file'],url=a['url'],sha256=a['sha256'],pages=[85],opening='1876606210',issued_bonus='187660621',closing='2064266831',residual='0'),
    dict(kind='official_issuer_bonus_notice',component='issued',file='docs/evidencias/etapa8/events/'+notice['file'],url=notice['url'],sha256=notice['sha256'],pages=[3,4],approval_date='2025-12-18',record_date='2025-12-23',ex_date='2025-12-26',credit_date='2025-12-30'),
    monthly_source(c,'995835','62435142','68678656',[{'record_date_reported':'2025-12-23','credit_date_per_official_notice':'2025-12-30','quantity':'6243514','kind':'bonus'}],[25])]
proposals.append(p)

(OUT/'proposals.json').write_text(json.dumps(proposals,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'proposals':len(proposals),'companies':len({x['cnpj'] for x in proposals})}))


