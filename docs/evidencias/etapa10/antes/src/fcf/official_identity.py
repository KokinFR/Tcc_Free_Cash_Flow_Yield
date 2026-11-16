"""Identidade pontual B3: CNPJ/CVM e espécie pelo ISIN, nunca pelo ticker."""
from datetime import datetime
from zoneinfo import ZoneInfo
import re
from .normalization import cnpj
from .market_batch import normalized_fca_ticker
from datetime import date

ISIN_TYPES={'OR':('ON','ON'),'PR':('PN','PN'),'PA':('PN','PNA')}


def corrected_asset(asset,bundle,target,document):
    """Revisão de espécie/classe vinculada ao registro bruto, sem apagá-lo.

    O nome ou sufixo do ticker não constitui prova. Uma correção só vale no
    intervalo explicitamente revisto e não se transfere à próxima DFP.
    """
    matches=[r for r in bundle.get('identity_class_reviews',[]) if
        r.get('cnpj')==asset['cnpj'] and str(r.get('cvm','')).zfill(6)==str(asset['cvm']).zfill(6)
        and r.get('ticker')==asset['ticker'] and r.get('original_kind')==asset['kind']
        and r.get('original_class_id')==asset['class_id']
        and r.get('original_source_document_id')==asset.get('source_document_id')
        and r.get('original_source_sha256')==asset.get('identity_sha256')
        and str(r.get('document_id',''))==str(document.get('ID_DOC',''))
        and r.get('reference')==document.get('DT_REFER') and str(r.get('version',''))==str(document.get('VERSAO',''))
        and r.get('scope_from','9999')<=target<=r.get('scope_to','0000')]
    if not matches:return dict(asset)
    invalid=False
    for r in matches:
        try:
            start,end=date.fromisoformat(r['scope_from']),date.fromisoformat(r['scope_to'])
            valid=(r.get('status')=='verified' and start<=end and r.get('kind') in {'ON','PN'}
                and re.fullmatch(r'(?:ON|PN)[A-Z0-9_]*',r.get('class_id',''))
                and r['class_id'].startswith(r['kind']) and r.get('source','').startswith(('https://','http://'))
                and re.fullmatch(r'[0-9a-f]{64}',r.get('sha256',''))
                and r.get('location') and r.get('reason') and r.get('effect_basis')=='documented_kind_class'
                and r.get('inferred_from_ticker') is False)
            invalid=invalid or not valid
        except (KeyError,ValueError,TypeError):invalid=True
    signatures={(r.get('kind'),r.get('class_id'),r.get('scope_from'),r.get('scope_to')) for r in matches}
    if invalid or len(signatures)!=1:
        return dict(asset,identity_conflict=True,identity_class_reviews=matches,
                    identity_review_issues=['identity_class_review_invalid_or_conflicting'])
    r=matches[0]
    return dict(asset,kind=r['kind'],class_id=r['class_id'],valid_from=max(asset['valid_from'],r['scope_from']),
        valid_to=min(asset['valid_to'],r['scope_to']),source=r['source'],location=r['location'],identity_sha256=r['sha256'],
        source_reference=r.get('source_reference') or r['reference'],source_document_id=r.get('source_document_id'),
        source_version=r.get('source_version'),
        identity_period_basis='documented_kind_class_correction',identity_class_reviews=matches,
        original_identity=dict(asset),validity_policy='documented_class_correction_intersected_with_source_period')


def b3_snapshot_assets(payload,expected,source,sha256,collected_at,classification_source):
    if cnpj(payload.get('cnpj',''))!=expected['cnpj'] or str(payload.get('codeCVM','')).zfill(6)!=str(expected['cvm']).zfill(6):
        raise ValueError('identidade_b3_outro_emissor')
    clock=datetime.fromisoformat(collected_at)
    if clock.tzinfo is None:raise ValueError('coleta_sem_fuso')
    observed=clock.astimezone(ZoneInfo('America/Sao_Paulo')).date().isoformat()
    updated=datetime.strptime(payload['lastDate'],'%d/%m/%Y %H:%M:%S').date().isoformat()
    if updated>observed:raise ValueError('cadastro_b3_data_futura')
    if payload.get('status')!='A':raise ValueError('cadastro_b3_estado_nao_ativo')
    if not source.startswith('https://sistemaswebb3-listados.b3.com.br/') or not re.fullmatch('[0-9a-f]{64}',sha256):
        raise ValueError('proveniencia_b3_invalida')
    result=[]
    for item in payload.get('otherCodes',[]):
        ticker=normalized_fca_ticker(item.get('code'));isin=item.get('isin','')
        if not ticker or not re.fullmatch(r'BR[A-Z0-9]{4}ACN[A-Z0-9]{2}\d',isin):continue
        kind=ISIN_TYPES.get(isin[9:11])
        if not kind:continue
        result.append({'cnpj':expected['cnpj'],'cvm':str(expected['cvm']).zfill(6),'class_id':kind[1],
            'kind':kind[0],'ticker':ticker,'ticker_original':item['code'],'isin':isin,
            'valid_from':updated,'valid_to':observed,'source':source,'identity_sha256':sha256,
            'source_reference':updated,'collected_at':collected_at,'source_document_id':'B3_GetDetail_'+str(expected['cvm']),
            'location':'GetDetail: cnpj, codeCVM, status, lastDate, otherCodes[].code/isin; espécie por legenda ISIN oficial B3',
            'classification_source':classification_source,'identity_period_basis':'official_registry_snapshot',
            'quantity_evidence':False,'ingestion_mode':'documented_b3_identity_snapshot',
            'note':'lastDate é referência cadastral, não data de quantidade. Não retroage antes do registro nem se projeta após a coleta.'})
    return result
