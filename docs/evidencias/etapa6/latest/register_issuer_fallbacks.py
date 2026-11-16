"""Completa a pesquisa com posição primária RI, sem prolongar sua vigência."""
from pathlib import Path
from collections import Counter
import hashlib,io,json,re,sys,zipfile
import pdfplumber
from bs4 import BeautifulSoup

P=Path(__file__).parent;sys.path.insert(0,str(P.parents[3]/'src'))
from fcf.cvm_capital import parse_official_pdf_capital

def write(name,value):
    target=P/name;temporary=target.with_suffix(target.suffix+'.tmp')
    temporary.write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8');temporary.replace(target)

def main():
    candidates={r['cnpj']:r for r in json.loads((P.parent/'candidates_before_latest.json').read_text(encoding='utf-8'))}
    findings=json.loads((P/'findings.json').read_text(encoding='utf-8'));by_cnpj={r['cnpj']:r for r in findings}
    registered=json.loads((P/'registered_capital_sources.json').read_text(encoding='utf-8'));by_reg={r['cnpj']:r for r in registered}
    proposed=json.loads((P/'proposed_capital_rows.json').read_text(encoding='utf-8'))
    fallback_cnpjs={'16590234000176','90441460000148','35654688000108','08312229000173'}
    proposed=[p for p in proposed if p['cnpj'] not in fallback_cnpjs]
    sources=json.loads((P/'issuer/sources.json').read_text(encoding='utf-8'))
    source_by_file={r.get('file'):r for r in sources};fallbacks=[]
    for cnpj,file in [('16590234000176','azzas_itr_3t26.pdf'),('90441460000148','unicasa_itr_3t26.pdf')]:
        c=candidates[cnpj];index=by_cnpj[cnpj]['source_index']['latest']
        raw=(P/'issuer'/file).read_bytes()
        with pdfplumber.open(P/'issuer'/file) as pdf:
            identity=pdf.pages[0].extract_text();text=pdf.pages[8].extract_text()
        identity_file=f'proofs/identity_pdf_{cnpj}.txt';text_file=f'proofs/capital_pdf_{cnpj}.txt'
        (P/identity_file).write_text(identity,encoding='utf-8');(P/text_file).write_text(text,encoding='utf-8')
        expected={'cnpj':cnpj,'cvm':c['cvm'],'document_id':index['urlSearch'].split('=')[-1],
                  'type':'ITR','reference':'2026-09-30','version':index['version'],'name':c['name']}
        facts=parse_official_pdf_capital(raw,expected,identity,text)
        source=source_by_file['issuer/'+file]
        fallbacks.append({'cnpj':cnpj,'method':'official_pdf_position','facts':facts,'source':source,
            'location':f'issuer/{file}, página física 9 (quadro Composição do Capital), capa física 1 (identidade)',
            'proof':{'pdf_composition_page':9,'pdf_composition_text_file':text_file,'identity_page':1,'identity_text_file':identity_file},
            'reason':'ITR do RI oficial substitui apenas a indisponibilidade do download nativo; a capa, versão, data-base e quadro em unidades identificam a posição. Protocolo associado pelo índice estruturado CVM/B3.'})

    cnpj='35654688000108';c=candidates[cnpj];source=source_by_file['issuer/automob_capital.html']
    html=(P/source['file']).read_bytes();soup=BeautifulSoup(html.decode('utf-8'),'html.parser')
    text=soup.get_text(' ',strip=True);tables=soup.find_all('table')
    matching=[table for table in tables if 'TOTAL DE AÇÕES' in table.get_text(' ',strip=True)]
    if len(matching)!=1:raise ValueError('quadro_HTML_nao_univoco')
    rows=[[' '.join(cell.get_text(' ',strip=True).split()) for cell in row.find_all(['td','th'])] for row in matching[0].find_all('tr')]
    def count(label):
        found=[row for row in rows if row and row[0].strip()==label]
        if len(found)!=1 or len(found[0])<2 or not re.fullmatch(r'\d+|\d{1,3}(?:\.\d{3})+',found[0][1]):raise ValueError('quantidade_HTML_nao_univoca')
        return str(int(found[0][1].replace('.','')))
    if not any('ON' in row for row in rows):raise ValueError('especie_HTML_ausente')
    issued=count('TOTAL DE AÇÕES');treasury=count('AÇÕES EM TESOURARIA')
    dates=re.findall(r'Data-base:\s*(\d{2}/\d{2}/\d{4})',text)
    if dates!=['30/10/2026'] or int(treasury)>int(issued):raise ValueError('data_ou_limite_HTML_incompativel')
    text_file='proofs/capital_html_35654688000108.txt';(P/text_file).write_text(text,encoding='utf-8')
    facts={'source_document':{'cnpj':cnpj,'cvm':c['cvm'],'document_id':'RI-AUTOMOB-CAPITAL-20261030',
            'type':'RI_HTML','reference':'2026-10-30','version':'snapshot_20261114T022428Z'},
        'position_date':'2026-10-30','valid_to':'2026-10-30','scale':'1',
        'issued':{'ON':issued},'treasury':{'ON':treasury},
        'raw_values':{'QT_ACAO_ORDIN_CAP_INTEGR':issued,'QT_ACAO_ORDIN_TESOURO':treasury},
        'provenance':{'html_sha256':hashlib.sha256(html).hexdigest(),'quantity_unit':'número de ações',
            'table_rows':rows,'date_label':dates[0],'source_identity':'RI oficial AUTOMOB, composição acionária',
            'related_itr_document_id':'161955','html_text_sha256':hashlib.sha256(text.encode('utf-8')).hexdigest()},
        'latest_validity_proven':False}
    fallbacks.append({'cnpj':cnpj,'method':'official_html_position','facts':facts,'source':source,
        'location':'issuer/automob_capital.html, quadro COMPOSIÇÃO ACIONÁRIA / ON; linhas TOTAL DE AÇÕES e AÇÕES EM TESOURARIA; Data-base:30/10/2026',
        'proof':{'html_text_file':text_file},
        'reason':'Quadro oficial do RI apresenta explicitamente total ON e tesouraria ON em30/10/2026; possui identidade própria de snapshot. O ITR161955 refere-se a30/09 e não é usado como identificador desta posição de outubro. A data de coleta não prolonga a data-base.'})

    cnpj='08312229000173';c=candidates[cnpj]
    meta=json.loads((P/f'native/meta_{cnpj}.json').read_text(encoding='utf-8'))
    with zipfile.ZipFile(P/meta['file']) as archive:
        pdf_member=next(x['member'] for x in meta['pdf_members'] if x['member'].startswith(meta['document_id']+'_'))
        pdf_bytes=archive.read(pdf_member)
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            note=pdf.pages[34].extract_text();table=pdf.pages[42].extract_text()
    for text in [note,table]:
        if '30/09/2026' not in text or c['name'] not in text or 'Versão : 1' not in text:
            raise ValueError('identidade_EZTEC_nota_incompativel')
    if ('277.359.027 ações ordinárias' not in note or '(em unidades de ações)' not in table
        or table.count('Total 277.359.027 100% 277.359.027 100%')!=2
        or table.count('Ações em Tesouraria 0 0,00% 0 0,00%')!=2
        or 'não houve recompra' not in note or '3.640.973 ações em tesouraria foram' not in note):
        raise ValueError('prova_explicita_EZTEC_incompleta')
    note_file=f'proofs/capital_notes_{cnpj}_p35.txt';table_file=f'proofs/capital_notes_{cnpj}_p43.txt'
    (P/note_file).write_text(note,encoding='utf-8');(P/table_file).write_text(table,encoding='utf-8')
    facts={'source_document':{'cnpj':cnpj,'cvm':c['cvm'],'document_id':meta['document_id'],
            'type':'ITR','reference':'2026-09-30','version':meta['document_version']},
        'position_date':'2026-09-30','valid_to':'2026-09-30','scale':'1',
        'issued':{'ON':'277359027','PN':'0','total':'277359027'},'treasury':{'ON':'0','PN':'0','total':'0'},
        'raw_values':{'QT_ACAO_ORDIN_CAP_INTEGR':'277359027','QT_ACAO_PREF_CAP_INTEGR':'0','QT_ACAO_TOTAL_CAP_INTEGR':'277359027',
            'QT_ACAO_ORDIN_TESOURO':'0','QT_ACAO_PREF_TESOURO':'0','QT_ACAO_TOTAL_TESOURO':'0'},
        'provenance':{'package_sha256':meta['sha256'],'pdf_member':pdf_member,'pdf_sha256':hashlib.sha256(pdf_bytes).hexdigest(),
            'quantity_unit':'unidades de ações, explicitamente no quadro p43',
            'note_text_sha256':hashlib.sha256(note.encode('utf-8')).hexdigest(),'table_text_sha256':hashlib.sha256(table.encode('utf-8')).hexdigest(),
            'unit_conflict_preserved':{'native_composition_page':2,'xml_scale':'2','pdf_unit_label':'Mil','parser_rejected':True},
            'zero_pn_basis':'Nota16(a) representa todo o capital em ordinárias; quadro p43 ON=total. O zero explícito PN do quadro2 é invariante à escala e não substitui a prova do total ON.',
            'treasury_basis':'Dois quadros em unidades p43 declaram tesouraria0; nota16(f)p35 reconcilia cancelamento de3.640.973 em11/06 e ausência de recompra até fechamento das informações.'},
        'latest_validity_proven':False}
    source={'cnpj':cnpj,'file':meta['file'],'url':meta['url'],'sha256':meta['sha256'],'collected_at':meta['collected_at'],
        'pdf_member':pdf_member,'pdf_sha256':facts['provenance']['pdf_sha256']}
    fallbacks.append({'cnpj':cnpj,'method':'official_pdf_notes_position','facts':facts,'source':source,
        'location':f"{meta['file']} / {pdf_member}, páginas físicas35 nota16(a)/(f) e43 quadros em unidades de ações; quadro2/Mil rejeitado e preservado",
        'proof':{'pdf_notes_pages':[35,43],'pdf_note_text_file':note_file,'pdf_shareholder_text_file':table_file},
        'reason':'Posição30/09/2026 comprovada por nota16(a) que declara277.359.027ordinárias representando todo capital e pelos dois quadros p43 explicitamente em unidades com ON=total277.359.027 e tesouraria0. Nota16(f) informa cancelamento de3.640.973ações11/06 e nenhuma recompra até fechamento das informações. A escalaMil incorreta do quadro2 permanece rejeitada pelo parser; não se escolhe unidade por magnitude nem se reescreve o raw.'})

    for fallback in fallbacks:
        cnpj=fallback['cnpj'];c=candidates[cnpj];facts=fallback['facts'];source=fallback['source'];f=by_cnpj[cnpj]
        for key in ['position_collection_error','missing']:f.pop(key,None)
        f.update(position_document=facts['source_document'],position_date=facts['position_date'],
            position_proof={'file':source['file'],'source_url':source['url'],'provenance':facts['provenance'],**fallback['proof']},
            source_limitation_resolved=fallback['reason'],fallback_source=source)
        classes=json.loads(c['classes'])
        for kind in ['ON','PN']:
            count_classes=sum(a['kind']==kind for a in classes)
            if count_classes>1 or (int(facts['issued'].get(kind,'0'))>0 and count_classes!=1):
                raise ValueError('classe_fallback_nao_univoca')
        f['proposed_position_quantities']={a['class_id']:{'kind':a['kind'],'issued':facts['issued'][a['kind']],'treasury':facts['treasury'][a['kind']]} for a in classes}
        f['required_intervals']=[{'class_id':q['class_id'],'ticker':q['ticker'],'position_date':facts['position_date'],
            'effective_quote_date':q['date'],'missing':f"Ponte entre {facts['position_date']} e {q['date']} para emitidas e tesouraria desta classe."} for q in f['quotes_used'] if q.get('date')]
        if by_reg[cnpj].get('error'):by_reg[cnpj]['native_parser_or_collection_rejection']=by_reg[cnpj]['error']
        by_reg[cnpj].update(status='position_proven_gap_open',facts=facts,fallback_source=source,**fallback['proof'])
        by_reg[cnpj].pop('error',None)
        for asset in classes:
            kind=asset['kind'];doc=facts['source_document']
            proposed.append({'cnpj':cnpj,'document_id':c['document_id'],'reference':c['reference'],'version':c['version'],
                'class_id':asset['class_id'],'kind':kind,'issued':facts['issued'][kind],'treasury':facts['treasury'][kind],
                'scale':'1','precision':'exact_override','scenario':'latest','position_date':facts['position_date'],
                'valid_from':facts['position_date'],'valid_to':facts['position_date'],'position_basis':'period_end',
                'capital_document_id':doc['document_id'],'capital_document_type':doc['type'],'capital_document_version':doc['version'],
                'source_reference':facts['position_date'],'source':source['url'],'location':fallback['location'],
                'reconciliation_reason':fallback['reason']+' Posição independente para o denominador; FCO/CAPEX anuais e raw anual permanecem inalterados; nenhuma vigência posterior é inferida.',
                'unit_evidence':{'method':fallback['method'],'source_document':doc,'raw_values':facts['raw_values'],
                    'provenance':facts['provenance'],**fallback['proof'],'source_file':source['file'],
                    'role':'market_capital_position_only','numerator_changed':False}})

    ez=by_cnpj['08312229000173'];ez['status']='partial'
    ez['source_conflict']={'requirement':'quantity_scale','xml':'EscalaQtdAcoes=2','pdf':'Número de Ações (Mil)',
        'raw_issued_on':'277359027','pdf_file':ez['native_source']['file'],'pdf_page':2,
        'resolution':'A posição foi comprovada independentemente pelas notas p35 e quadros p43 em unidades; permanece rejeição do quadro2 no parser nativo.',
        'specific_missing':'Apenas ponte de vigência30/09→pregão efetivo; fonte quantitativa independente suficiente. Não reinterpretar a escala do quadro2.'}
    ou=by_cnpj['20258278000170'];ou['issued_position_only']={'position_date':'2026-09-30','kind':'ON','issued':'53949006',
        'source':source_by_file['issuer/ourofino_itr_3t26.pdf'],'page':29,'note':'16(a) Capital social',
        'treasury_quantity':None,'treasury_book_value_monetary_not_quantity':'R$5.125mil',
        'undated_html_treasury':'181400','undated_html_file':'issuer/ourofino_capital.html'}
    by_reg['20258278000170']['status']='partial_issued_only'
    for f in findings:
        intervals=f.get('required_intervals',[])
        gap='; '.join(f"{r['ticker']}:{r['position_date']}→{r['effective_quote_date']}" for r in intervals)
        if f['cnpj']=='20258278000170':
            missing='Quantidade exata de ações em tesouraria com data-base explícita compatível; a DF3T26 comprova emitidas30/09, mas o R$5.125mil do balanço não é número de ações e a tabelaRI181.400 não informa data-base.'
        else:missing='Comprovar vigência de ambas as quantidades entre a posição pontual e o pregão efetivo: '+gap+'. A entrega/publicação não muda a referência.'
        f['missing_information']=[{'requirement':'capital_date','missing':missing},
            {'requirement':'events','missing':'Conciliação documental das emissões, cancelamentos, conversões, desdobramentos/grupamentos, bonificações e movimentos de tesouraria que afetem o intervalo '+(gap or 'entre a posição confirmada e os pregões efetivos')+'. RespostaAPIvazia não comprova ausência; atos posteriores ao corte não integram a ponte.'}]
        f['missing']=missing;f['financial_requirement_legitimate']=True
        f['implementation_error_detected_here']=False
    write('fallback_positions.json',fallbacks);write('registered_capital_sources.json',registered)
    write('findings.json',findings);write('proposed_capital_rows.json',proposed)
    summary={'companies':len(findings),'position_status':dict(Counter(r['status'] for r in registered)),
        'proposed_classes':len(proposed),'latest_yields_proven_by_this_research':0,
        'dates':dict(Counter(r.get('facts',{}).get('position_date','incomplete') for r in registered)),
        'sources':{'native_xml_pdf':32,'official_issuer_pdf':2,'official_pdf_notes':1,'official_issuer_html':1},
        'quantity_pending':['20258278000170']}
    write('summary.json',summary);print(json.dumps(summary,ensure_ascii=True,indent=2))

if __name__=='__main__':main()
