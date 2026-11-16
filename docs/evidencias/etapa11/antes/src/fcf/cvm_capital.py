"""Posição acionária documental DFP/ITR independente do numerador anual.

Fronteira pura: pacote Empresas.NET e texto da página de composição extraído
desse mesmo PDF pelo adaptador. Não faz rede, IO, transporte temporal nem FCF.
"""
from datetime import datetime
import hashlib
import io
import re
import unicodedata
import xml.etree.ElementTree as ET
import zipfile


def _normalize(value):
    return ''.join(c for c in unicodedata.normalize('NFKD',value) if not unicodedata.combining(c)).upper()


def _pdf_quantities(text):
    if 'NUMERO DE ACOES' not in text or not re.search(r'\(UNIDADES?\)',text):
        raise ValueError('unidade_acoes_pdf_nao_comprovada')
    sections=re.split(r'DO CAPITAL INTEGRALIZADO|EM TESOURARIA',text)
    if len(sections)!=3:raise ValueError('composicao_pdf_nao_univoca')
    def values(section):
        rows=re.findall(r'^(ORDINARIAS|PREFERENCIAIS|TOTAL)\s+(\d+|\d{1,3}(?:\.\d{3})+)\s*$',section,re.M)
        if len(rows)!=3 or {k for k,_ in rows}!={'ORDINARIAS','PREFERENCIAIS','TOTAL'}:
            raise ValueError('quantidades_pdf_ausentes_ou_duplicadas')
        result={dict(ORDINARIAS='ON',PREFERENCIAIS='PN',TOTAL='total')[k]:str(int(v.replace('.',''))) for k,v in rows}
        if int(result['ON'])+int(result['PN'])!=int(result['total']):raise ValueError('totais_acionarios_inconsistentes')
        return result
    issued=values(sections[1]);treasury=values(sections[2])
    if any(int(treasury[k])>int(issued[k]) for k in ['ON','PN']):raise ValueError('tesouraria_superior_emitidas')
    return issued,treasury


def _pdf_position_dates(text):
    # Ambas as grafias rotulam a mesma unidade física. A coluna pode aparecer
    # entre a unidade e a data na ordem textual do PDF, sem mudar a posição.
    return re.findall(r'\(UNIDADES?\)\s+(?:(?:TRIMESTRE\s+ATUAL|ULTIMO\s+EXERCICIO\s+SOCIAL)\s+)?(\d{2}/\d{2}/\d{4})',text)


def _raw_quantities(issued,treasury):
    raw={}
    for source,ending in [(issued,'CAP_INTEGR'),(treasury,'TESOURO')]:
        for kind,field in [('ON','ORDIN'),('PN','PREF'),('total','TOTAL')]:raw[f'QT_ACAO_{field}_{ending}']=source[kind]
    return raw


def parse_official_pdf_capital(pdf_bytes: bytes, expected: dict, identity_text: str, composition_text: str) -> dict:
    """PDF DFP/ITR primário, com identificação/indexação verificadas pelo adaptador.

    Os textos precisam ser extraídos do mesmo PDF preservado. O identificador de
    protocolo vem do índice CVM/B3, pois o PDF do emissor pode omiti-lo.
    """
    reference=datetime.strptime(expected['reference'],'%Y-%m-%d').date()
    document_type=expected.get('type')
    if document_type not in {'ITR','DFP'}:raise ValueError('tipo_documento_incompativel')
    if not isinstance(pdf_bytes,bytes) or not pdf_bytes.startswith(b'%PDF-'):
        raise ValueError('pdf_oficial_invalido')
    if not isinstance(identity_text,str) or not isinstance(composition_text,str):
        raise ValueError('composicao_pdf_ausente')
    identity=' '.join(_normalize(identity_text).split())
    name=' '.join(_normalize(expected['name']).split())
    if not name or name not in identity:raise ValueError('companhia_pdf_incompativel')
    text=_normalize(composition_text)
    label=r'INFORMACOES\s+TRIMESTRAIS' if document_type=='ITR' else r'DEMONSTRACOES\s+FINANCEIRAS\s+PADRONIZADAS'
    dated=re.search(document_type+r'\s*-\s*'+label+r'\s*-\s*(\d{2}/\d{2}/\d{4})\s*-\s*(.*?)\s+VERSAO\s*:\s*(\d+)',text,re.S)
    if dated:
        if dated[1]!=reference.strftime('%d/%m/%Y') or dated[3]!=str(expected['version']):raise ValueError('identidade_pdf_incompativel')
        if ' '.join(dated[2].split())!=name:raise ValueError('companhia_pdf_incompativel')
    elif document_type=='ITR':
        headings=re.findall(r'ITR\s*-\s*INFORMACOES\s+TRIMESTRAIS\s+ANO\s*:\s*(\d{4})\s+VERSAO\s*:\s*(\d+)',text)
        if not headings or any(year!=str(reference.year) or version!=str(expected['version']) for year,version in headings):
            raise ValueError('identidade_pdf_incompativel')
    else:raise ValueError('identidade_pdf_incompativel')
    dates=_pdf_position_dates(text)
    if dates!=[reference.strftime('%d/%m/%Y')]:raise ValueError('referencia_pdf_incompativel')
    issued,treasury=_pdf_quantities(text)
    source_document={k:str(expected[k]) for k in ['cnpj','cvm','document_id','type','reference','version']}
    source_document['cvm']=source_document['cvm'].zfill(6)
    return {'source_document':source_document,'position_date':reference.isoformat(),'valid_to':reference.isoformat(),
            'scale':'1','issued':issued,'treasury':treasury,'raw_values':_raw_quantities(issued,treasury),
            'provenance':{'pdf_sha256':hashlib.sha256(pdf_bytes).hexdigest(),
                'pdf_text_sha256':hashlib.sha256(composition_text.encode('utf-8')).hexdigest(),
                'identity_text_sha256':hashlib.sha256(identity_text.encode('utf-8')).hexdigest(),
                'quantity_unit':'unidades','identity_basis':'official_issuer_pdf_and_structured_document_index'},
            'latest_validity_proven':False}


def _legacy_identity(root, expected, public_document_id=None, partial_company=False):
    """Campos do envelope antigo, sem inferir identidade pelo nome do arquivo."""
    if root.tag!='Documento':raise ValueError('formato_xml_nativo_invalido')
    def one(node,path):
        found=node.findall(path)
        if len(found)!=1:raise ValueError('identidade_xml_ausente_ou_duplicada')
        return found[0]
    def text(node,path):return (one(node,path).text or '').strip()
    company=one(root,'CompanhiaAberta')
    cnpj=re.sub(r'\D','',text(company,'NumeroCnpjCompanhiaAberta'))
    cvm=re.sub(r'\D','',text(company,'CodigoCvm')).zfill(6)
    name=text(company,'NomeRazaoSocialCompanhiaAberta')
    registration=text(company,'NumeroSequencialRegistroCvm')
    if (not re.fullmatch(r'[1-9]\d*',registration) or (not partial_company and (not name or not cnpj))
            or (cnpj and cnpj!=re.sub(r'\D','',str(expected['cnpj']))) or cvm!=str(expected['cvm']).zfill(6)):
        raise ValueError('identidade_documento_incompativel')
    document_id=text(root,'NumeroSequencialDocumento')
    if not re.fullmatch(r'[1-9]\d*',document_id):raise ValueError('identidade_documento_incompativel')
    if public_document_id is not None and document_id!=str(public_document_id):raise ValueError('identidade_documento_incompativel')
    if text(root,'CodigoTipoDocumento')!='4' or text(root,'NumeroVersaoDocumento')!=str(expected['version']):
        raise ValueError('versao_ou_tipo_documento_incompativel')
    try:reference=datetime.fromisoformat(text(root,'DataReferenciaDocumento')).date().isoformat()
    except ValueError:raise ValueError('referencia_documento_incompativel') from None
    if reference!=expected['reference']:raise ValueError('referencia_documento_incompativel')
    if text(root,'CodigoEscalaQuantidade')!='1':raise ValueError('escala_acoes_xml_nao_unitaria_ou_ambigua')
    return {'cnpj':cnpj,'cvm':cvm,'name':name,'registration_id':registration,'document_id':document_id,'reference':reference}


def _legacy_capital_context(capital, expected, public_identity, authoring_identity):
    """Metadados preenchidos do próprio membro não podem contradizer seu dono.

    O serializador legado grava esqueletos com zero/vazio e datetime mínimo
    dentro da composição. Eles não provam identidade nem substituem o envelope
    e os dois documentos de autoria, que continuam validados separadamente.
    """
    def optional(node,path):
        fields=node.findall(path)
        if len(fields)>1:raise ValueError('identidade_contexto_capital_nao_univoca')
        return (fields[0].text or '').strip() if fields else None
    def populated(value):return value not in {None,'','0'}
    def dated(value):
        if value in {None,'','0','0001-01-01','0001-01-01T00:00:00'}:return None
        try:return datetime.fromisoformat(value).date().isoformat()
        except ValueError:raise ValueError('periodo_capital_xml_incompativel') from None
    periods=capital.findall('PeriodoDemonstracaoFinanceira')
    if len(periods)!=1 or optional(periods[0],'NumeroIdentificacaoPeriodo')!='1':
        raise ValueError('periodo_capital_xml_incompativel')
    start=dated(optional(periods[0],'DataInicioPeriodo'))
    end=dated(optional(periods[0],'DataFimPeriodo'))
    if (end and end!=expected['reference']) or (start and start>(end or expected['reference'])):
        raise ValueError('periodo_capital_xml_incompativel')
    checked=[]
    # Inclui tanto a referência do período quanto a do formulário direto.
    # Qualquer Documento preenchido neste membro precisa referenciar a autoria.
    for document in capital.findall('.//Documento'):
        record={'validated_fields':[],'placeholder_fields':[]}
        fields={'NumeroSequencialDocumento':authoring_identity['document_id'],
                'CodigoTipoDocumento':'4','NumeroVersaoDocumento':str(expected['version']),
                'CodigoEscalaQuantidade':'1'}
        for field,required in fields.items():
            value=optional(document,field)
            if populated(value):
                if value!=required:raise ValueError('identidade_contexto_capital_incompativel')
                record['validated_fields'].append(field)
            elif value is not None:record['placeholder_fields'].append(field)
        raw_reference=optional(document,'DataReferenciaDocumento')
        reference=dated(raw_reference)
        if reference:
            if reference!=expected['reference']:raise ValueError('identidade_contexto_capital_incompativel')
            record['validated_fields'].append('DataReferenciaDocumento')
        elif raw_reference is not None:record['placeholder_fields'].append('DataReferenciaDocumento')
        companies=document.findall('CompanhiaAberta')
        if len(companies)>1:raise ValueError('identidade_contexto_capital_nao_univoca')
        if companies:
            company=companies[0]
            company_fields={'NumeroCnpjCompanhiaAberta':public_identity['cnpj'],
                            'CodigoCvm':public_identity['cvm'],
                            'NomeRazaoSocialCompanhiaAberta':public_identity['name'],
                            'NumeroSequencialRegistroCvm':authoring_identity['registration_id']}
            for field,required in company_fields.items():
                value=optional(company,field)
                if populated(value):
                    if field in {'NumeroCnpjCompanhiaAberta','CodigoCvm'}:
                        normalized=re.sub(r'\D','',value)
                        if field=='CodigoCvm':normalized=normalized.zfill(6)
                    elif field=='NomeRazaoSocialCompanhiaAberta':
                        normalized=' '.join(_normalize(value).split());required=' '.join(_normalize(required).split())
                    else:normalized=value
                    if normalized!=required:raise ValueError('identidade_contexto_capital_incompativel')
                    record['validated_fields'].append('CompanhiaAberta/'+field)
                elif value is not None:record['placeholder_fields'].append('CompanhiaAberta/'+field)
        checked.append(record)
    return {'period_id':'1','period_start':start,'period_end':end,
            'position_reference_from_envelope_and_pdf':expected['reference'],
            'embedded_document_checks':checked}


def _parse_legacy_dfp_capital(archive, package, expected, pdf_text):
    """DFP antiga: envelope público + .dfp interno + seis contagens no PDF.

    O identificador local do sistema autor pode diferir do número público da
    entrega. O número público é exigido no envelope; os dois documentos internos
    têm de confirmar companhia, data, tipo, versão e unidade desse envelope.
    """
    generic='FormularioDemonstracaoFinanceiraDFP.xml'
    def read_xml(z,name):
        if z.namelist().count(name)!=1:raise ValueError('membro_xml_outro_documento')
        raw=z.read(name)
        try:return ET.fromstring(raw),raw
        except ET.ParseError:raise ValueError('xml_nativo_invalido') from None
    envelope,xml_bytes=read_xml(archive,generic)
    identity=_legacy_identity(envelope,expected,expected['document_id'])
    pdfs=[n for n in archive.namelist() if re.fullmatch(re.escape(str(expected['document_id']))+r'_.*\.pdf',n,re.I)]
    if len(pdfs)!=1:raise ValueError('membro_pdf_outro_documento')
    pdf_bytes=archive.read(pdfs[0])
    if not pdf_bytes.startswith(b'%PDF-'):raise ValueError('pdf_oficial_invalido')
    reference=datetime.strptime(expected['reference'],'%Y-%m-%d').date()
    nested_name=f"{identity['cvm']}{reference:%Y%m%d}04{str(expected['version']).zfill(2)}.dfp"
    nested=[n for n in archive.namelist() if n.lower().endswith('.dfp')]
    if nested!=[nested_name]:raise ValueError('membro_nativo_legado_outro_documento')
    nested_bytes=archive.read(nested_name)
    try:nested_archive=zipfile.ZipFile(io.BytesIO(nested_bytes))
    except zipfile.BadZipFile:raise ValueError('pacote_nativo_legado_invalido') from None
    capital_name='ComposicaoCapitalSocialDemonstracaoFinanceiraNegocios.xml'
    with nested_archive:
        document,document_bytes=read_xml(nested_archive,'Documento.xml')
        form,form_bytes=read_xml(nested_archive,generic)
        if form.tag!='FormularioDemonstracaoFinanceira':raise ValueError('formato_xml_nativo_invalido')
        form_documents=form.findall('Documento')
        if len(form_documents)!=1:raise ValueError('identidade_xml_ausente_ou_duplicada')
        inner=_legacy_identity(document,expected)
        # O formulário interno referencia CompanhiaAberta por CVM/registro e
        # documento local; versões antigas deixam razão social/CNPJ vazios nele.
        # Ambos continuam obrigatórios no envelope público e Documento.xml.
        form_identity=_legacy_identity(form_documents[0],expected,partial_company=True)
        if (any(inner[k]!=form_identity[k] for k in ['cvm','registration_id','document_id','reference'])
                or (form_identity['cnpj'] and inner['cnpj']!=form_identity['cnpj'])
                or (form_identity['name'] and _normalize(inner['name'])!=_normalize(form_identity['name']))
                or _normalize(inner['name'])!=_normalize(identity['name'])):
            raise ValueError('identidade_documento_incompativel')
        capital_root,capital_bytes=read_xml(nested_archive,capital_name)
    capitals=capital_root.findall('ComposicaoCapitalSocialDemonstracaoFinanceira')
    if capital_root.tag!='ArrayOfComposicaoCapitalSocialDemonstracaoFinanceira' or len(capitals)!=1 or len(capital_root)!=1:
        raise ValueError('composicao_xml_nao_univoca')
    capital=capitals[0]
    capital_context=_legacy_capital_context(capital,expected,identity,inner)
    def values(suffix):
        result={}
        for kind,field in [('ON','QuantidadeAcaoOrdinaria'),('PN','QuantidadeAcaoPreferencial'),('total','QuantidadeTotalAcao')]:
            fields=capital.findall(field+suffix)
            if len(fields)!=1 or not re.fullmatch(r'\d+',(fields[0].text or '').strip()):
                raise ValueError('quantidade_xml_ausente_invalida_ou_duplicada')
            result[kind]=str(int(fields[0].text))
        if int(result['ON'])+int(result['PN'])!=int(result['total']):raise ValueError('totais_acionarios_inconsistentes')
        return result
    issued=values('CapitalIntegralizado');treasury=values('Tesouraria')
    if any(int(treasury[k])>int(issued[k]) for k in ['ON','PN']):raise ValueError('tesouraria_superior_emitidas')
    if not isinstance(pdf_text,str):raise ValueError('composicao_pdf_ausente')
    text=_normalize(pdf_text)
    heading=re.search(r'DFP\s*-\s*DEMONSTRACOES\s+FINANCEIRAS\s+PADRONIZADAS\s*-\s*(\d{2}/\d{2}/\d{4})\s*-\s*(.*?)\s+VERSAO\s*:\s*(\d+)',text,re.S)
    if not heading or heading[1]!=reference.strftime('%d/%m/%Y') or heading[3]!=str(expected['version']):
        raise ValueError('identidade_pdf_incompativel')
    if ' '.join(heading[2].split())!=' '.join(_normalize(identity['name']).split()):raise ValueError('companhia_pdf_incompativel')
    if _pdf_position_dates(text)!=[reference.strftime('%d/%m/%Y')]:raise ValueError('referencia_pdf_incompativel')
    if _pdf_quantities(text)!=(issued,treasury):raise ValueError('quantidades_xml_pdf_divergentes')
    return {'source_document':{'cnpj':identity['cnpj'],'cvm':identity['cvm'],'document_id':str(expected['document_id']),
                'type':'DFP','reference':identity['reference'],'version':str(expected['version'])},
            'position_date':identity['reference'],'valid_to':identity['reference'],'scale':'1',
            'issued':issued,'treasury':treasury,'raw_values':_raw_quantities(issued,treasury),
            'provenance':{'package_sha256':hashlib.sha256(package).hexdigest(),'xml_member':generic,
                'xml_sha256':hashlib.sha256(xml_bytes).hexdigest(),'pdf_member':pdfs[0],
                'pdf_sha256':hashlib.sha256(pdf_bytes).hexdigest(),'pdf_text_sha256':hashlib.sha256(pdf_text.encode('utf-8')).hexdigest(),
                'legacy_document_member':nested_name,'legacy_document_sha256':hashlib.sha256(nested_bytes).hexdigest(),
                'legacy_local_document_id':inner['document_id'],'capital_xml_member':capital_name,
                # Chaves de bases distintas:71923 tem1349 no envelope e3379
                # nos dois documentos de autoria; CNPJ/CVM/nome permanecem iguais.
                'legacy_registry_ids':{'public_envelope':identity['registration_id'],
                    'authoring_document':inner['registration_id'],'authoring_form':form_identity['registration_id']},
                'legacy_capital_context':capital_context,
                'legacy_form_company_fields_absent':[k for k in ['cnpj','name'] if not form_identity[k]],
                'capital_xml_sha256':hashlib.sha256(capital_bytes).hexdigest(),
                'legacy_identity_members':{'Documento.xml':hashlib.sha256(document_bytes).hexdigest(),generic:hashlib.sha256(form_bytes).hexdigest()},
                'quantity_unit':'unidades','xml_capital':ET.tostring(capital,encoding='unicode'),
                'identity_basis':'legacy_public_envelope_nested_document_and_same_package_pdf'},
            'latest_validity_proven':False}


def parse_native_capital(package: bytes, expected: dict, pdf_text: str) -> dict:
    cvm=str(expected['cvm']).zfill(6)
    reference=datetime.strptime(expected['reference'],'%Y-%m-%d').date()
    version=str(expected['version']);document_id=str(expected['document_id'])
    document_type=expected.get('type')
    if document_type not in {'ITR','DFP'}:raise ValueError('tipo_documento_incompativel')
    try:archive=zipfile.ZipFile(io.BytesIO(package))
    except (zipfile.BadZipFile,TypeError):raise ValueError('pacote_nativo_invalido') from None
    with archive:
        member=f"{cvm}{document_type}{reference:%d-%m-%Y}v{version}.xml"
        generic='FormularioDemonstracaoFinanceiraDFP.xml'
        if document_type=='DFP' and generic in archive.namelist():
            if any(re.fullmatch(r'\d{6}(?:DFP|ITR).*\.xml',n) for n in archive.namelist()):
                raise ValueError('membro_xml_outro_documento')
            return _parse_legacy_dfp_capital(archive,package,expected,pdf_text)
        if archive.namelist().count(member)!=1:raise ValueError('membro_xml_outro_documento')
        pdfs=[n for n in archive.namelist() if re.fullmatch(re.escape(document_id)+r'_.*\.pdf',n,re.I)]
        if len(pdfs)!=1:raise ValueError('membro_pdf_outro_documento')
        xml_bytes=archive.read(member);pdf_bytes=archive.read(pdfs[0])
        try:root=ET.fromstring(xml_bytes)
        except ET.ParseError:raise ValueError('xml_nativo_invalido') from None
    root_tag={'ITR':'XmlInformacoesTrimestraisFinanceiras','DFP':'XmlDemonstracoesFinanceiras'}[document_type]
    if root.tag!=root_tag:raise ValueError('formato_xml_nativo_invalido')
    def one(node,path):
        found=node.findall(path)
        if len(found)!=1:raise ValueError('identidade_xml_ausente_ou_duplicada')
        return found[0]
    company=one(root,'DadosEmpresa');doc=one(root,'Documento')
    company_cnpj=(one(company,'CnpjEmpresa').text or '').strip()
    company_cvm=(one(company,'CodigoCvm').text or '').strip()
    company_name=(one(company,'RazaoSocialEmpresa').text or '').strip()
    if (re.sub(r'\D','',company_cnpj)!=re.sub(r'\D','',str(expected['cnpj']))
            or company_cvm.zfill(6)!=cvm):raise ValueError('identidade_documento_incompativel')
    if one(doc,'TipoDocumento').text!={'ITR':'3','DFP':'4'}[document_type] or one(doc,'VersaoDocumento').text!=version:raise ValueError('versao_ou_tipo_documento_incompativel')
    capitals=root.findall('.//ComposicaoCapital')
    if len(capitals)!=1:raise ValueError('composicao_xml_nao_univoca')
    capital=capitals[0]
    def values(tag):
        nodes=capital.findall(tag)
        if len(nodes)!=1:raise ValueError('componente_capital_xml_nao_univoco')
        result={}
        for kind,field in [('ON','Ordinarias'),('PN','Preferenciais'),('total','QtdeTotalAcoes')]:
            fields=nodes[0].findall(field)
            if len(fields)!=1 or not re.fullmatch(r'\d+',(fields[0].text or '').strip()):raise ValueError('quantidade_xml_ausente_invalida_ou_duplicada')
            result[kind]=str(int(fields[0].text))
        if int(result['ON'])+int(result['PN'])!=int(result['total']):raise ValueError('totais_acionarios_inconsistentes')
        return result
    dates=root.findall('.//DataReferencia')
    if len(dates)!=1:raise ValueError('referencia_xml_nao_univoca')
    position=datetime.strptime(dates[0].text,'%d/%m/%Y').date().isoformat()
    if position!=reference.isoformat():raise ValueError('referencia_documento_incompativel')
    share_scales=root.findall('.//EscalaQtdAcoes')
    if len(share_scales)!=1 or (share_scales[0].text or '').strip()!='1':raise ValueError('escala_acoes_xml_nao_unitaria_ou_ambigua')
    if not isinstance(pdf_text,str):raise ValueError('composicao_pdf_ausente')
    text=_normalize(pdf_text)
    label=r'INFORMACOES\s+TRIMESTRAIS' if document_type=='ITR' else r'DEMONSTRACOES\s+FINANCEIRAS\s+PADRONIZADAS'
    heading=re.search(document_type+r'\s*-\s*'+label+r'\s*-\s*(\d{2}/\d{2}/\d{4})\s*-\s*(.*?)\s+VERSAO\s*:\s*(\d+)',text,re.S)
    if not heading or heading[1]!=reference.strftime('%d/%m/%Y') or heading[3]!=version:raise ValueError('identidade_pdf_incompativel')
    if ' '.join(heading[2].split())!=' '.join(_normalize(company_name).split()):raise ValueError('companhia_pdf_incompativel')
    if _pdf_position_dates(text)!=[reference.strftime('%d/%m/%Y')]:
        raise ValueError('referencia_pdf_incompativel')
    issued=values('CaptalIntegralizado');treasury=values('Tesouraria')
    if any(int(treasury[k])>int(issued[k]) for k in ['ON','PN']):raise ValueError('tesouraria_superior_emitidas')
    pdf_issued,pdf_treasury=_pdf_quantities(text)
    if pdf_issued!=issued or pdf_treasury!=treasury:raise ValueError('quantidades_xml_pdf_divergentes')
    source_document={'cnpj':re.sub(r'\D','',company_cnpj),'cvm':cvm,
                     'document_id':document_id,'type':document_type,'reference':position,'version':version}
    raw=_raw_quantities(issued,treasury)
    return {'source_document':source_document,'position_date':position,'valid_to':position,'scale':'1',
            'issued':issued,'treasury':treasury,
            'raw_values':raw,
            'provenance':{'package_sha256':hashlib.sha256(package).hexdigest(),'xml_member':member,
                          'xml_sha256':hashlib.sha256(xml_bytes).hexdigest(),'pdf_member':pdfs[0],
                          'pdf_sha256':hashlib.sha256(pdf_bytes).hexdigest(),'pdf_text_sha256':hashlib.sha256(pdf_text.encode('utf-8')).hexdigest(),
                          'quantity_unit':'unidades','xml_capital':ET.tostring(capital,encoding='unicode')},
            'latest_validity_proven':False}
