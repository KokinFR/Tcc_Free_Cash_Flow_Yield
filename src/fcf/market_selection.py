from __future__ import annotations
import copy
from datetime import date
from .market_batch import build_evidence


def compose_evidence(bundle,doc,capital,legacy=None,latest=False,valuation_date=None):
    target=(valuation_date or doc['DT_REFER']) if latest else doc['DT_REFER']
    if not latest and legacy:
        result=copy.deepcopy(legacy)
        result.update(valuation_mode='retrospective',valuation_date=target)
        result['position_date']=result.get('position_date') or doc['DT_REFER']
        result['position_valid_to']=result.get('position_valid_to') or result['position_date']
        for c in result['classes']:
            c['position_date']=c.get('position_date') or result['position_date'];c['price_provider']='documented_review'
            c['alternative_quotes']=[q for q in bundle.get('yfinance_quotes',[]) if q['ticker']==c['ticker'] and q['date']==c.get('price_date')]
        return result
    if latest and legacy:
        # Pode reutilizar a comprovação da quantidade ANUAL, mas nunca sua vigência.
        from .capital import capital_position_key,merge_capital_positions
        overlay=dict(bundle);positions=list(bundle.get('capital',[]))
        existing={capital_position_key(r) for r in positions}
        annual=[]
        for c in legacy['classes']:
            position=c.get('position_date') or legacy.get('position_date') or doc['DT_REFER']
            key=(doc['CNPJ_CIA'],str(doc['ID_DOC']),doc['DT_REFER'],str(doc['VERSAO']),c['class_id'],position)
            if key not in existing:
                annual.append({'cnpj':doc['CNPJ_CIA'],'document_id':doc['ID_DOC'],'reference':doc['DT_REFER'],'version':doc['VERSAO'],
                    'class_id':c['class_id'],'issued':c['issued'],'treasury':c['treasury'],'scale':str(legacy['capital_scale']),
                    'precision':'exact','source':legacy['capital_scale_source'],'location':legacy.get('capital_scale_note','revisão anual'),
                    'kind':c.get('kind'),'position_date':position,'valid_to':c.get('position_valid_to') or legacy.get('position_valid_to') or position,
                    'ingestion_mode':'documented_legacy_overlay'})
        overlay['capital']=merge_capital_positions(positions,annual)
        return build_evidence(overlay,doc,capital,target,True)
    return build_evidence(bundle,doc,capital,target,latest)


def trading_status(bundle,doc,target):
    assets=[a for a in bundle.get('assets',[]) if a['cnpj']==doc['CNPJ_CIA'] and str(a['cvm']).zfill(6)==doc['CD_CVM'].zfill(6) and a['valid_from']<=target<=a['valid_to']]
    if assets and not any(a.get('identity_conflict') for a in assets):return 'equity_identified'
    rows=[r for r in bundle.get('issuer_coverage',{}).get(target[:4],[]) if r['cnpj']==doc['CNPJ_CIA'] and r['cvm']==doc['CD_CVM'].zfill(6)]
    if len(rows)==1:
        row=rows[0]
        def active(interval):return (not interval.get('start') or interval['start']<=target) and (not interval.get('end') or target<=interval['end'])
        if row['status']=='no_equity_declared':return 'no_equity_identified'
        if row['status']=='unit_only':
            return 'unit_only' if 'unit_intervals' not in row or any(active(i) for i in row['unit_intervals']) else 'no_equity_identified'
        if row.get('equity_intervals') and not any(active(i) for i in row['equity_intervals']):
            return 'unit_only' if any(active(i) for i in row.get('unit_intervals',[])) else 'no_equity_identified'
    return 'identity_unresolved'
