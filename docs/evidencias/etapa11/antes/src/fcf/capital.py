"""Conciliação inteira da posição anual DFP com o capital estruturado FRE.

FRE não substitui uma posição passada pela atual: apenas corrobora unidade e
espécie quando as contagens emitidas coincidem exatamente e a aprovação não
é posterior à referência. Tesouraria e data da posição permanecem da DFP.
"""
from __future__ import annotations
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
import copy
import re
import hashlib
import json
import zipfile
import httpx
import pandas as pd
from .normalization import cnpj,text
from .storage import ROOT,read_json,write_json,digest,now


def capital_position_key(record):
    """Escopo econômico completo; fonte/revisão distinguem fatos dentro dele."""
    return (cnpj(record.get('cnpj', '')), str(record.get('document_id', '')),
            str(record.get('reference', '')), str(record.get('version', '')),
            str(record.get('class_id', '')),
            str(record.get('position_date') or record.get('reference', '')))


def capital_record_id(record):
    """Identificador determinístico da evidência, não uma ordem de preferência.

    Inclui documento-fonte, fonte, revisão e conteúdo. Instantes de consulta
    não transformam o mesmo fato em uma nova posição nem resolvem conflitos.
    """
    payload = {k: v for k, v in record.items() if k not in
               {'capital_record_id', 'checked_at', 'collected_at', 'updated_at', 'imported_at'}}
    payload['cnpj'] = cnpj(payload.get('cnpj', ''))
    for field in ['document_id', 'reference', 'version', 'class_id']:
        payload[field] = str(payload.get(field, ''))
    payload['position_date'] = str(payload.get('position_date') or payload.get('reference', ''))
    for field in ['issued', 'treasury', 'scale']:
        try:
            value = Decimal(str(payload.get(field)))
            if value.is_finite():
                # normalize() aplica a precisão do contexto Decimal (28 por
                # padrão), podendo fazer inteiros longos diferentes colidirem.
                exact=format(value,'f')
                payload[field]=exact.rstrip('0').rstrip('.') if '.' in exact else exact
        except (InvalidOperation, ValueError):pass
    raw = json.dumps(payload, sort_keys=True, ensure_ascii=False, allow_nan=False, default=str)
    return hashlib.sha256(raw.encode('utf-8')).hexdigest()


def merge_capital_positions(*groups):
    """União de fatos, sem sobrescrever datas, documentos ou discordâncias."""
    merged = {}
    for group in groups:
        for original in group:
            identifier = capital_record_id(original)
            if identifier not in merged:
                record = copy.deepcopy(original)
                record['capital_record_id'] = identifier
                merged[identifier] = record
    return sorted(merged.values(), key=lambda r: (capital_position_key(r), r['capital_record_id']))


def _economic_position(record):
    try:
        scale = Decimal(str(record.get('scale')))
        if not scale.is_finite() or scale not in {1, 1000, 1000000}:raise ValueError('escala_invalida')
        return (str(quantity(record.get('issued'))*int(scale)),
                str(quantity(record.get('treasury'))*int(scale)))
    except (InvalidOperation, ValueError):
        return ('invalid', str(record.get('issued')), str(record.get('treasury')), str(record.get('scale')))


def resolve_position_records(records):
    """Mesma data/classe: corroboração ou conflito, salvo revisão vinculada.

    `supersedes` referencia IDs de evidências desta mesma posição. O contrato
    legado `exact_override` + fonte/localização/justificativa substitui somente
    a reconstrução automática, mantendo ambos os registros para auditoria.
    """
    rows = merge_capital_positions(records)
    by_id = {r['capital_record_id']: r for r in rows}
    superseded = set(); revision_issues = []
    for row in rows:
        review = row.get('review') if isinstance(row.get('review'), dict) else {}
        targets = row.get('supersedes') or review.get('supersedes') or []
        if isinstance(targets, str):targets = [targets]
        valid_targets=[]
        bound = bool((review.get('source') or row.get('source')) and
                     (review.get('location') or row.get('location')) and
                     (review.get('reason') or row.get('reconciliation_reason')))
        for target in targets:
            target_row = by_id.get(target) if isinstance(target, str) else None
            if not bound or target_row is None or capital_position_key(target_row) != capital_position_key(row) or target == row['capital_record_id']:
                revision_issues.append({'record_id': row['capital_record_id'], 'target': target, 'issue': 'revisao_capital_sem_vinculo_documental_valido'})
                continue
            valid_targets.append(target)
        if len(valid_targets)==len(targets):superseded.update(valid_targets)
        if (bound and row.get('precision') == 'exact_override'
                and not targets
                and row.get('ingestion_mode') != 'automatic_cvm_reconciliation'):
            superseded.update(other['capital_record_id'] for other in rows
                              if other.get('ingestion_mode') == 'automatic_cvm_reconciliation'
                              and capital_position_key(other) == capital_position_key(row))
    active = [r for r in rows if r['capital_record_id'] not in superseded]
    # Um ciclo de revisões não é autorização para descartar toda a posição.
    if not active:
        active = rows; superseded = set()
        revision_issues.append({'issue': 'revisoes_capital_ciclicas_ou_sem_posicao_ativa'})
    conflict = len({_economic_position(r) for r in active}) > 1
    def preference(r):
        return (r.get('position_basis') not in {'intraday', 'start_of_day'},
                {'exact_override': 3, 'exact': 2, 'exact_cross_source': 1}.get(r.get('precision'), 0),
                bool(r.get('source') and r.get('location')), r['capital_record_id'])
    representative = copy.deepcopy(max(active, key=preference)) if active and not conflict else None
    if representative is not None:
        representative['position_records'] = rows
    return representative, {'records': rows, 'conflict': conflict,
                            'active_record_ids': [r['capital_record_id'] for r in active],
                            'superseded_record_ids': sorted(superseded), 'revision_issues': revision_issues}


def select_capital_positions(records, doc, target, quote_dates=None):
    """Seleciona data por classe; data da fonte não é vigência até o pregão."""
    reference = doc['DT_REFER']; quote_dates = quote_dates or {}
    matching = [p for p in records if cnpj(p.get('cnpj', '')) == doc['CNPJ_CIA']
                and str(p.get('document_id')) == str(doc['ID_DOC'])
                and p.get('reference') == reference and str(p.get('version')) == str(doc['VERSAO'])
                and (not p.get('cvm') or str(p['cvm']).zfill(6) == str(doc['CD_CVM']).zfill(6))]
    eligible = [p for p in matching if (p.get('position_date') or reference) <= target]
    selected = []; audit = []; conflicts = []
    def documented(p):
        try:
            return bool(p.get('source') and p.get('location')
                        and p.get('precision') in {'exact', 'exact_override', 'exact_cross_source'}
                        and p.get('position_basis') not in {'intraday', 'start_of_day'}
                        and quantity(p.get('issued')) >= quantity(p.get('treasury')))
        except (ValueError, TypeError):return False
    for class_id in sorted({p['class_id'] for p in eligible}):
        available = sorted({p.get('position_date') or reference for p in eligible if p['class_id'] == class_id})
        chosen = available[-1]
        days = quote_dates.get(class_id, set())
        same_day = next(iter(days)) if len(days) == 1 else None
        same = [p for p in eligible if p['class_id'] == class_id and (p.get('position_date') or reference) == same_day]
        prefer = bool(same) and all(documented(p) for p in same)
        if prefer:chosen = same_day
        group = [p for p in eligible if p['class_id'] == class_id and (p.get('position_date') or reference) == chosen]
        record, resolved = resolve_position_records(group)
        item = {'class_id': class_id, 'date': chosen, 'basis': 'same_quote_date' if prefer else 'latest_eligible',
                'available_dates': available, **resolved}
        audit.append(item)
        if record is not None:selected.append(record)
        if resolved['conflict']:conflicts.append(item)
    return selected, audit, conflicts


def quantity(value):
    if value is None or isinstance(value,bool) or str(value).strip()=='':raise ValueError('quantidade_ausente_ou_invalida')
    if isinstance(value,float) and abs(value)>=2**53:raise ValueError('quantidade_float_sem_precisao_exata')
    try:q=Decimal(str(value))
    except InvalidOperation:raise ValueError('quantidade_invalida') from None
    if not q.is_finite() or q<0 or q!=q.to_integral_value():raise ValueError('quantidade_nao_inteira_positiva')
    return int(q)


def economic_capital_fact(record):
    """Mesmo fato econômico, ainda que arquivo, fonte ou documento mude."""
    position=record.get('position_date') or record.get('reference')
    try:
        position=date.fromisoformat(position).isoformat()
        scale=Decimal(str(record.get('scale')))
        if not scale.is_finite() or scale not in {1,1000,1000000}:raise ValueError('escala_invalida')
        # Multiplicação inteira evita o arredondamento do contexto Decimal.
        issued=quantity(record.get('issued'))*int(scale)
        treasury=quantity(record.get('treasury'))*int(scale)
        if treasury>issued:raise ValueError('tesouraria_superior_emitidas')
    except (InvalidOperation,TypeError,ValueError) as exc:
        raise ValueError('Fato de capital sem data/escala/quantidades válidas: '+str(exc)) from None
    company=cnpj(record.get('cnpj',''));class_id=str(record.get('class_id','')).strip().upper()
    if not company or not class_id:raise ValueError('Fato de capital sem companhia/classe')
    return (company,class_id,position,issued,treasury)


def filter_rejected_capital_positions(proposed,bundle):
    """Decisões documentais persistem entre registradores e recoletas.

    Retorna os fatos aceitos e o registro completo das representações filtradas.
    Nenhum texto livre no novo fato modifica a decisão de rejeição anterior.
    """
    rejected={}
    for item in bundle.get('rejected_capital_evidence',[]):
        if item.get('status')=='rejected_for_valuation':
            rejected.setdefault(economic_capital_fact(item['record']),[]).append(item)
    accepted=[];filtered=[]
    for record in proposed:
        key=economic_capital_fact(record)
        if key not in rejected:
            accepted.append(record);continue
        filtered.append({'record':copy.deepcopy(record),'status':'blocked_by_previous_rejection',
            'economic_fact':{'cnpj':key[0],'class_id':key[1],'position_date':key[2],
                             'issued_units':str(key[3]),'treasury_units':str(key[4])},
            'matched_rejections':copy.deepcopy(rejected[key]),
            'source_files_deleted':False})
    return accepted,filtered


def retain_filtered_capital_attempts(bundle,filtered):
    """Preserva as novas representações rejeitadas sem reativar a posição."""
    history=bundle.setdefault('capital_rejection_log',[])
    def key(item):
        return (capital_record_id(item['record']),tuple(sorted(capital_record_id(r['record'])
                    for r in item.get('matched_rejections',[]))))
    known={key(item) for item in history}
    for item in filtered:
        identifier=key(item)
        if identifier not in known:
            history.append(copy.deepcopy(item));known.add(identifier)


def reject_withdrawn_capital(proposed,bundle):
    """Registrador rejeita o lote; coletores preservam a tentativa filtrada."""
    _,filtered=filter_rejected_capital_positions(proposed,bundle)
    if filtered:
        first=filtered[0];fact=first['economic_fact'];review=first['matched_rejections'][0]
        raise ValueError('Fato econômico de capital previamente rejeitado: '
            +fact['cnpj']+' '+fact['class_id']+' '+fact['position_date']
            +'; revisão: '+str(review.get('review_file') or review.get('review',{}).get('reason','')))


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


def capital_from_native_document(package,expected,pdf_text,documents,bundle,source,location):
    """Converte posição nativa comprovada em fatos de capital, nunca em FCF.

    Não há lista de emissores. O documento anual é selecionado fora deste
    adaptador pela política única do projeto; o ITR só identifica o capital.
    """
    from .cvm_capital import parse_native_capital
    parsed=parse_native_capital(package,expected,pdf_text)
    return _capital_from_parsed_document(parsed,documents,bundle,source,location,
        'native_cvm_xml_pdf_units',
        'Documento nativo de capital independente: identidade, unidade e seis contagens concordam entre XML e PDF. O vínculo à última DFP anual identifica apenas o numerador; não transporta a posição até outro pregão.')


def capital_from_official_pdf_document(pdf,expected,pdf_text,documents,bundle,source,location):
    """Uma fonte primária PDF completa basta; FRE/XML não são pré-requisitos."""
    from .cvm_capital import parse_official_pdf_capital
    parsed=parse_official_pdf_capital(pdf,expected,pdf_text,pdf_text)
    return _capital_from_parsed_document(parsed,documents,bundle,source,location,
        'official_primary_pdf_units',
        'Documento PDF primário de capital: identidade e versão vinculadas ao índice oficial, data, unidade explícita e seis contagens verificadas no mesmo PDF. Não exige concordância com FRE nem outro formato; não transporta a posição até outro pregão.')


def _capital_from_parsed_document(parsed,documents,bundle,source,location,method,reason):
    from .market_batch import assets_at
    if not source or not location:raise ValueError('fonte_documental_ausente')
    identity=parsed['source_document']
    matches=[d for d in documents if d['CNPJ_CIA']==identity['cnpj']
             and str(d['CD_CVM']).zfill(6)==identity['cvm']]
    if len(matches)!=1:raise ValueError('vinculo_dfp_anual_ausente_ou_ambiguo')
    annual=matches[0];assets=assets_at(bundle,annual,parsed['position_date'])
    records=[]
    for kind in ['ON','PN']:
        known=[a for a in assets if a.get('kind')==kind and not a.get('identity_conflict')]
        if int(parsed['issued'][kind])==0 and not known:continue
        if len(known)!=1:raise ValueError('subclasses_ou_ativos_nao_univocos:'+kind)
        # O quadro CVM agrega todas as preferenciais. Um único ticker PNA
        # conhecido não comprova que inexistem PNB/PNC sem ticker identificado.
        # Ex.: COELCE tem PNA+PNB; atribuir o totalPN ao preçoCOCE5 é incorreto.
        if known[0].get('class_id')!=kind:
            raise ValueError('quantidade_agregada_sem_decomposicao_subclasse:'+kind)
        records.append({'cnpj':annual['CNPJ_CIA'],'document_id':annual['ID_DOC'],
            'reference':annual['DT_REFER'],'version':annual['VERSAO'],'cvm':str(annual['CD_CVM']).zfill(6),
            'class_id':known[0]['class_id'],'kind':kind,
            'issued':parsed['issued'][kind],'treasury':parsed['treasury'][kind],
            'scale':'1','precision':'exact_override','position_date':parsed['position_date'],
            'valid_from':parsed['position_date'],'valid_to':parsed['position_date'],'position_basis':'period_end',
            'capital_document_id':identity['document_id'],'capital_document_type':identity['type'],
            'capital_document_version':identity['version'],'source_reference':identity['reference'],
            'source':source,'location':location,
            'reconciliation_reason':reason,
            'unit_evidence':{'method':method,'source_document':identity,
                'raw_values':parsed['raw_values'],'provenance':parsed['provenance'],
                'role':'market_capital_position_only','numerator_changed':False},
            'ingestion_mode':'automatic_primary_pdf_capital' if method=='official_primary_pdf_units' else 'automatic_native_cvm_capital'})
    return records


def _native_pdf_composition_text(package):
    """Extrator opcional. Falhar na leitura nunca autoriza adivinhar números."""
    import io
    if package.startswith(b'%PDF-'):
        # Os PDFs diagramados pelo RI podem sobrepor o rodapé do emissor ao
        # cabeçalho CVM. PDFium preserva os dois objetos textuais separados,
        # evitando que a ordenação visual intercale as letras do nome.
        try:import pypdfium2 as pdfium
        except ImportError:raise RuntimeError('extrator_pdf_indisponivel') from None
        try:
            pdf=pdfium.PdfDocument(package);found=[]
            try:
                for index in range(min(16,len(pdf))):
                    page=pdf[index];text_page=page.get_textpage()
                    try:value=text_page.get_text_range()
                    finally:text_page.close();page.close()
                    normalized=text(value)
                    if 'NUMERO DE ACOES' in normalized and re.search(r'\(UNIDADES?\)',normalized):found.append((value,index+1))
            finally:pdf.close()
            if len(found)!=1:raise ValueError('pagina_capital_ausente_ou_nao_univoca')
            return found[0]
        except ValueError:raise
        except Exception as exc:raise ValueError('falha_extracao_pdf:'+type(exc).__name__) from None
    try:import pdfplumber
    except ImportError:raise RuntimeError('extrator_pdf_indisponivel') from None
    with zipfile.ZipFile(io.BytesIO(package)) as archive:
        pdfs=[name for name in archive.namelist() if name.lower().endswith('.pdf')]
        if len(pdfs)!=1:raise ValueError('membro_pdf_ausente_ou_nao_univoco')
        pdf_bytes=archive.read(pdfs[0])
    try:
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            found=[]
            # PDFs oficiais do RI podem acrescentar capa e sumário ao mesmo
            # quadro CVM (ex.: MDIA3T26, composição na página física9).
            for page_number,page in enumerate(pdf.pages[:16],1):
                value=page.extract_text() or ''
                normalized=text(value)
                if 'NUMERO DE ACOES' in normalized and re.search(r'\(UNIDADES?\)',normalized):
                    found.append((value,page_number))
            if len(found)!=1:raise ValueError('pagina_capital_ausente_ou_nao_univoca')
            return found[0]
    except ValueError:raise
    except Exception as exc:raise ValueError('falha_extracao_pdf:'+type(exc).__name__) from None


def collect_document_capital(destination,sources,documents,bundle=None,pdf_extractor=None):
    """Reprocessa qualquer manifesto documental registrado, sem coorte fixa.

    Cada entrada fornece path/sha256/source/expected. O parser não substitui
    fonte indisponível, associação inválida ou conflito por quantidade atual.
    """
    bundle=copy.deepcopy(bundle if bundle is not None else read_json(destination/'bundle.json',{}))
    generated=[];diagnostics=[];processed=[]
    for entry in sources:
        path=Path(entry['path'])
        if not path.is_absolute():path=ROOT/path
        context={'path':str(path),'source':entry.get('source'),'expected':entry.get('expected')}
        if not path.exists():
            diagnostics.append({**context,'status':'source_unavailable','issue':'arquivo_documental_ausente'});continue
        package=path.read_bytes();sha=hashlib.sha256(package).hexdigest()
        if not entry.get('sha256') or sha!=entry['sha256']:
            diagnostics.append({**context,'status':'source_conflict','issue':'hash_documental_incompativel','sha256':sha});continue
        try:
            composition,page=(pdf_extractor or _native_pdf_composition_text)(package)
            converter=capital_from_official_pdf_document if entry.get('format')=='official_pdf' else capital_from_native_document
            rows=converter(package,entry['expected'],composition,documents,bundle,
                entry.get('source'),entry.get('location') or f'{path.name}; composição do capital, página física {page}')
            generated.extend(rows)
            processed.append({**context,'status':'parsed','sha256':sha,'page':page,'class_positions':len(rows)})
        except (ValueError,RuntimeError,zipfile.BadZipFile,KeyError) as exc:
            issue=str(exc)
            status=('parser_dependency_missing' if issue=='extrator_pdf_indisponivel' else
                    'identity_or_class_unresolved' if issue.startswith(('vinculo_dfp','subclasses_','quantidade_agregada_')) else
                    'source_identity_conflict' if issue.startswith(('identidade_','companhia_pdf_','versao_ou_tipo_','referencia_','membro_xml_outro','membro_pdf_outro')) else
                    'source_conflict' if issue=='quantidades_xml_pdf_divergentes' else 'parser_failure')
            diagnostics.append({**context,'status':status,'issue':issue,'sha256':sha})
    generated_count=len(generated)
    generated,filtered=filter_rejected_capital_positions(generated,bundle)
    retain_filtered_capital_attempts(bundle,filtered)
    before=len(bundle.get('capital',[]))
    bundle['capital']=merge_capital_positions(bundle.get('capital',[]),generated)
    report={'finished_at':now(),'parser_policy':'primary_dfp_itr_exact_units_v2','sources_received':len(sources),
            'class_positions_generated':generated_count,'class_positions_accepted':len(generated),
            'class_positions_filtered':len(filtered),'filtered_rejected_capital':filtered,
            'positions_before':before,'positions_after':len(bundle['capital']),
            'processed':processed,'diagnostics':diagnostics,'numerator_role':'annual_dfp_only',
            'temporal_transport_proven':False}
    bundle['capital_document_collection']=report
    write_json(destination/'bundle.json',bundle)
    return report


def collect_capital(destination:Path,archive_paths=None,progress=lambda m:None):
    from .collection import read_indices,read_csv_member
    from .selection import select_documents,match_document
    from .market_batch import assets_at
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
        matched_assets=assets_at(bundle,doc,doc['DT_REFER'])
        if not matched_assets:continue
        name=doc['archive'];year=int(doc['exercise'])
        if name not in cache:
            with zipfile.ZipFile(ROOT/'data/raw'/name) as z:cache[name]=read_csv_member(z,f'dfp_cia_aberta_composicao_capital_{year}.csv')
        raw=match_document(cache[name],doc)
        if len(raw)!=1:diagnostics.append({'cnpj':doc['CNPJ_CIA'],'document_id':doc['ID_DOC'],'issues':['composicao_capital_ausente_ou_duplicada']});continue
        records,issues=corroborate(raw.iloc[0].to_dict(),doc,matched_assets,*acquired[year])
        if issues:diagnostics.append({'cnpj':doc['CNPJ_CIA'],'document_id':doc['ID_DOC'],'issues':issues})
        generated.extend(records)
    # A coleta acrescenta fatos. Precedência de revisão é avaliada na seleção,
    # por documento, classe e data; não apaga a evidência substituída.
    generated_count=len(generated)
    generated,filtered=filter_rejected_capital_positions(generated,bundle)
    retain_filtered_capital_attempts(bundle,filtered)
    existing=bundle.get('capital',[])
    bundle['capital']=merge_capital_positions(existing,generated)
    bundle['capital_collection']={'finished_at':now(),'companies':len({r['cnpj'] for r in generated}),'class_positions':len(generated),
        'class_positions_generated':generated_count,'class_positions_filtered':len(filtered),'filtered_rejected_capital':filtered,
        'retained_positions':len(bundle['capital']),'merge_policy':'dated_document_source_facts_v3','sources':sources,'diagnostics':diagnostics}
    write_json(destination/'bundle.json',bundle)
    return bundle['capital_collection']
