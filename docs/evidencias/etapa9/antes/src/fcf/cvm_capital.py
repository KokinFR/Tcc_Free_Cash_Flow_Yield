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
