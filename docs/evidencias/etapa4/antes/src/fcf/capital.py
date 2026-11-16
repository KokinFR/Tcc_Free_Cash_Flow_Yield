"""Conciliação inteira da posição anual DFP com o capital estruturado FRE.

FRE não substitui uma posição passada pela atual: apenas corrobora unidade e
espécie quando as contagens emitidas coincidem exatamente e a aprovação não
é posterior à referência. Tesouraria e data da posição permanecem da DFP.
"""
from __future__ import annotations
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
import zipfile
import httpx
import pandas as pd
from .normalization import cnpj,text
from .storage import ROOT,read_json,write_json,digest,now


def quantity(value):
    if value is None or isinstance(value,bool) or str(value).strip()=='':raise ValueError('quantidade_ausente_ou_invalida')
    if isinstance(value,float) and abs(value)>=2**53:raise ValueError('quantidade_float_sem_precisao_exata')
    try:q=Decimal(str(value))
    except InvalidOperation:raise ValueError('quantidade_invalida') from None
    if not q.is_finite() or q<0 or q!=q.to_integral_value():raise ValueError('quantidade_nao_inteira_positiva')
    return int(q)


def load_fre(path,year):
    from .collection import read_csv_member
    with zipfile.ZipFile(path) as z:
        return {k:read_csv_member(z,f'fre_cia_aberta_{k}_{year}.csv') for k in ['capital_social','capital_social_classe_acao','posicao_acionaria']}


def corroborate(capital,doc,assets,fre,source,sha):
    """Não usa razão nem arredondamento para inventar uma escala."""
    problems=[];company=doc['CNPJ_CIA'];ref=doc['DT_REFER']
    try:
        issued={k:quantity(capital['QT_ACAO_'+field+'_CAP_INTEGR']) for k,field in [('ON','ORDIN'),('PN','PREF')]}
        treasury={k:quantity(capital['QT_ACAO_'+field+'_TESOURO']) for k,field in [('ON','ORDIN'),('PN','PREF')]}
        if sum(issued.values())<=0 or sum(issued.values())!=quantity(capital['QT_ACAO_TOTAL_CAP_INTEGR']) or sum(treasury.values())!=quantity(capital['QT_ACAO_TOTAL_TESOURO']):raise ValueError('totais_acionarios_inconsistentes')
        if any(treasury[k]>issued[k] for k in issued):raise ValueError('tesouraria_superior_emitidas')
    except (ValueError,KeyError) as exc:return [],[str(exc)]
    f=fre['capital_social']
    f=f[f.CNPJ_Companhia.map(cnpj).eq(company)&f.Data_Referencia.eq(ref)]
    f=f[f.Tipo_Capital.map(text).isin(['CAPITAL EMITIDO','CAPITAL INTEGRALIZADO'])]
    matches=[]
    for r in f.to_dict('records'):
        # Datas futuras e em branco não comprovam o requisito temporal.
        if not r['Data_Autorizacao_Aprovacao'] or r['Data_Autorizacao_Aprovacao']>ref:continue
        try:
            if [quantity(r[x]) for x in ['Quantidade_Acoes_Ordinarias','Quantidade_Acoes_Preferenciais','Quantidade_Total_Acoes']]==[issued['ON'],issued['PN'],sum(issued.values())]:matches.append(r)
        except ValueError:continue
    if not matches:return [],['emissao_dfp_fre_sem_concordancia_exata_na_data']
    # Não desagrega PN por proporção, nome de ticker ou free float.
    classes=fre['capital_social_classe_acao']
    rows=[]
    for kind in ['ON','PN']:
        if issued[kind]==0:continue
        known=[a for a in assets if a['kind']==kind and not a.get('identity_conflict')]
        if len(known)!=1:return [],['subclasses_ou_ativos_nao_univocos:'+kind]
        linked=classes[classes.ID_Capital_Social.isin([r['ID_Capital_Social'] for r in matches])]
        if kind=='PN' and linked.Tipo_Classe_Acao_Preferencial.nunique()>1:return [],['pn_sem_tesouraria_por_subclasse']
        rows.append({'cnpj':company,'document_id':doc['ID_DOC'],'reference':ref,'version':doc['VERSAO'],
            'position_date':ref,'valid_from':ref,'valid_to':ref,'class_id':known[0]['class_id'],'kind':kind,
            'issued':issued[kind],'treasury':treasury[kind],'scale':'1','precision':'exact_cross_source',
            'source':source,'location':f"DFP composição de capital ID{doc['ID_DOC']} e FRE ID{matches[0]['ID_Documento']} / capital ID{matches[0]['ID_Capital_Social']}",
            'unit_evidence':{'method':'exact_cross_source_counts','dfp_raw':capital,'fre_records':matches,'fre_sha256':sha,
             'interpretation':'campos de quantidade de ações (não monetários) concordam exatamente entre formulários; sem fator por magnitude; tesouraria/data são da DFP'},
            'ingestion_mode':'automatic_cvm_reconciliation'})
    return rows,problems


def collect_capital(destination:Path,archive_paths=None,progress=lambda m:None):
    from .collection import read_indices,read_csv_member
    from .selection import select_documents,match_document
    docs=select_documents(read_indices(ROOT/'data/raw'),date.today().isoformat())
    bundle=read_json(destination/'bundle.json',{});assets=bundle.get('assets',[])
    years=sorted({int(d['exercise']) for d in docs if any(a['cnpj']==d['CNPJ_CIA'] and a['valid_from']<=d['DT_REFER']<=a['valid_to'] for a in assets)})
    acquired={};sources=[]
    for year in years:
        source=f'https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FRE/DADOS/fre_cia_aberta_{year}.zip'
        supplied=(archive_paths or {}).get(year)
        path=Path(supplied) if supplied else destination/'fre'/f'fre_{year}.zip'
        if not supplied and not path.exists():
            previous=next((s for s in bundle.get('capital_collection',{}).get('sources',[]) if s['year']==year),None)
            cached=Path(previous['path']) if previous else None
            if cached is not None and not cached.is_absolute():cached=ROOT/cached
            if cached is not None and cached.exists() and digest(cached)==previous['sha256']:path=cached
        if not path.exists():
            progress(f'Coletando capital FRE {year}');response=httpx.get(source,follow_redirects=True,timeout=120);response.raise_for_status()
            path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(response.content)
        sha=digest(path);acquired[year]=(load_fre(path,year),source,sha)
        sources.append({'year':year,'source':source,'sha256':sha,'path':str(path),'checked_at':now()})
    diagnostics=[];generated=[];cache={}
    for doc in docs:
        matched_assets=[a for a in assets if a['cnpj']==doc['CNPJ_CIA'] and str(a['cvm']).zfill(6)==doc['CD_CVM'].zfill(6) and a['valid_from']<=doc['DT_REFER']<=a['valid_to']]
        if not matched_assets:continue
        name=doc['archive'];year=int(doc['exercise'])
        if name not in cache:
            with zipfile.ZipFile(ROOT/'data/raw'/name) as z:cache[name]=read_csv_member(z,f'dfp_cia_aberta_composicao_capital_{year}.csv')
        raw=match_document(cache[name],doc)
        if len(raw)!=1:diagnostics.append({'cnpj':doc['CNPJ_CIA'],'document_id':doc['ID_DOC'],'issues':['composicao_capital_ausente_ou_duplicada']});continue
        records,issues=corroborate(raw.iloc[0].to_dict(),doc,matched_assets,*acquired[year])
        if issues:diagnostics.append({'cnpj':doc['CNPJ_CIA'],'document_id':doc['ID_DOC'],'issues':issues})
        generated.extend(records)
    # Revisões/importações explícitas têm precedência; não apaga posições anteriores.
    existing=bundle.get('capital',[])
    merged={(r['cnpj'],r['document_id'],r['class_id']):r for r in generated}
    merged.update({(r['cnpj'],r['document_id'],r['class_id']):r for r in existing if r.get('ingestion_mode')!='automatic_cvm_reconciliation'})
    bundle['capital']=list(merged.values())
    bundle['capital_collection']={'finished_at':now(),'companies':len({r['cnpj'] for r in generated}),'class_positions':len(generated),'sources':sources,'diagnostics':diagnostics}
    write_json(destination/'bundle.json',bundle)
    return bundle['capital_collection']
