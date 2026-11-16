"""Adapter de pesquisa: PDF do pacote nativo, parser puro e propostas não aplicadas."""
from pathlib import Path
from collections import Counter
import csv,hashlib,io,json,re,sys,unicodedata,zipfile
import pdfplumber

P=Path(__file__).parent;ROOT=P.parents[3]
sys.path.insert(0,str(ROOT/'src'))
from fcf.cvm_capital import parse_native_capital

C=json.loads((P.parent/'candidates_before_latest.json').read_text(encoding='utf-8'))
Q={x['cnpj']:x for x in json.loads((P.parent/'quote_dates_candidates_after.json').read_text(encoding='utf-8'))['companies']}
INDEX={x['cnpj']:x for x in json.loads((P/'itr_index_sources.json').read_text(encoding='utf-8'))}
OLDER={x['cnpj']:x for x in json.loads((P/'itr_capital_candidates.json').read_text(encoding='utf-8'))}
(P/'proofs').mkdir(exist_ok=True)

def norm(text):return ''.join(c for c in unicodedata.normalize('NFKD',text) if not unicodedata.combining(c)).upper()
def write(name,data):(P/name).write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')

def main():
    registered=[];proposed=[];findings=[];all_raw=[]
    for c in C:
        m=json.loads((P/'native'/f"meta_{c['cnpj']}.json").read_text(encoding='utf-8'))
        quotes=Q.get(c['cnpj'],{}).get('quotes',[])
        f={'cnpj':c['cnpj'],'name':c['name'],'annual_document':{k:c[k] for k in ['document_id','reference','version']},
           'target_close':'2026-11-13','quotes_used':quotes,'status':'partial','latest_validity_proven':False,
           'source_index':INDEX[c['cnpj']],'native_source':m,'previous_research':'docs/evidencias/etapa5/latest/findings.json',
           'older_weekly_position':OLDER[c['cnpj']],
           'missing':'Posição integral no fechamento efetivo das classes, ou ponte documental de emitidas, tesouraria e eventos entre a posição comprovada e esse fechamento.'}
        reg={'cnpj':c['cnpj'],'status':'unavailable','used_for_fcf':False,'source_metadata':m}
        try:
            if m['status']!='position_found_gap_open':raise ValueError('pacote_CVM_indisponivel_apos_tentativas')
            raw=(P/m['file']).read_bytes()
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                members=[x['member'] for x in m['pdf_members'] if x['member'].startswith(m['document_id']+'_')]
                if len(members)!=1:raise ValueError('pdf_nativo_nao_univoco')
                pdf_bytes=z.read(members[0])
                with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
                    found=[]
                    for page in range(min(5,len(pdf.pages))):
                        text=pdf.pages[page].extract_text() or ''
                        if 'COMPOSICAO DO CAPITAL' in norm(text) and 'NUMERO DE ACOES' in norm(text):found.append((page+1,text))
                    if len(found)!=1:raise ValueError('pagina_composicao_nao_univoca')
                    page,text=found[0]
            expected={'cnpj':c['cnpj'],'cvm':c['cvm'],'document_id':m['document_id'],'type':'ITR',
                      'reference':m['document_reference'],'version':m['document_version']}
            facts=parse_native_capital(raw,expected,text)
            textfile=f"proofs/capital_pdf_{c['cnpj']}.txt";(P/textfile).write_text(text,encoding='utf-8')
            reg.update(status='position_proven_gap_open',facts=facts,pdf_composition_page=page,pdf_composition_text_file=textfile)
            f['position_document']=facts['source_document'];f['position_date']=facts['position_date']
            f['position_proof']={'file':m['file'],'source_url':m['url'],'provenance':facts['provenance'],'pdf_composition_page':page,'pdf_composition_text_file':textfile}
            f['required_intervals']=[{'class_id':q['class_id'],'ticker':q['ticker'],'position_date':facts['position_date'],
                                      'effective_quote_date':q['date'],'missing':f"Ponte entre {facts['position_date']} e {q['date']} para emitidas e tesouraria desta classe."} for q in quotes if q.get('date')]
            classes=json.loads(c['classes']);mapping={kind:[a for a in classes if a['kind']==kind] for kind in ['ON','PN']}
            for kind in ['ON','PN']:
                if int(facts['issued'][kind])>0 and len(mapping[kind])!=1:raise ValueError('classe_de_especie_nao_univoca:'+kind)
                if len(mapping[kind])>1:raise ValueError('nao_desagregar_especie_por_proporcao:'+kind)
            for kind,assets in mapping.items():
                if not assets:continue
                asset=assets[0]
                proposed.append({'cnpj':c['cnpj'],'document_id':c['document_id'],'reference':c['reference'],'version':c['version'],
                    'class_id':asset['class_id'],'kind':kind,'issued':facts['issued'][kind],'treasury':facts['treasury'][kind],
                    'scale':'1','precision':'exact_override','scenario':'latest','position_date':facts['position_date'],
                    'valid_from':facts['position_date'],'valid_to':facts['position_date'],'position_basis':'period_end',
                    'capital_document_id':m['document_id'],'capital_document_type':'ITR','capital_document_version':m['document_version'],
                    'source_reference':facts['position_date'],'source':m['url'],
                    'location':f"{m['file']} / {facts['provenance']['xml_member']}: ComposicaoCapital; PDF {facts['provenance']['pdf_member']}, página física {page}, Número de Ações (Unidades)",
                    'reconciliation_reason':f"Posição acionária independente ITR {m['document_id']}, versão {m['document_version']}, em {facts['position_date']}; PDF em unidades e XML concordam exatamente nas duas espécies e tesouraria. Associação à DFP anual identifica o numerador, que permanece inalterado. Não substitui o raw anual nem comprova vigência até novembro.",
                    'unit_evidence':{'method':'native_cvm_xml_pdf_units','source_document':facts['source_document'],
                        'raw_values':facts['raw_values'],'provenance':facts['provenance'],'pdf_composition_page':page,
                        'pdf_composition_text_file':textfile,'role':'market_capital_position_only','numerator_changed':False}})
            f['proposed_position_quantities']={a['class_id']:{'kind':a['kind'],'issued':facts['issued'][a['kind']],
                'treasury':facts['treasury'][a['kind']]} for a in classes}
            f['missing']='Faltam movimentos/eventos e validade de emitidas e tesouraria entre a posição ITR comprovada e os pregões efetivos indicados; o protocolo/entrega não atualiza a data-base.'
            all_raw.append({'CNPJ_CIA':c['cnpj'],'DT_REFER':facts['position_date'],'VERSAO':m['document_version'],'ID_DOC':m['document_id'],**facts['raw_values']})
        except Exception as error:
            reg['error']=type(error).__name__+': '+str(error);f['position_collection_error']=reg['error']
            f['missing']='Obter o pacote/posição trimestral atual com unidade, classes e tesouraria verificáveis; o serviço CVM retornou indisponibilidade ou a validação documental não foi satisfeita. Depois, conciliar o intervalo até o fechamento efetivo.'
        registered.append(reg);findings.append(f)
    write('registered_capital_sources.json',registered);write('proposed_capital_rows.json',proposed);write('findings.json',findings)
    if all_raw:
        with (P/'native_capital_extracted.csv').open('w',encoding='utf-8-sig',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(all_raw[0]),delimiter=';');writer.writeheader();writer.writerows(all_raw)
    with zipfile.ZipFile(P/'itr_2026.zip') as archive:
        (P/'itr_capital_complete_2026.csv').write_bytes(archive.read('itr_cia_aberta_composicao_capital_2026.csv'))
    summary={'companies':len(C),'position_status':dict(Counter(r['status'] for r in registered)),
             'proposed_classes':len(proposed),'latest_yields_proven_by_this_research':0,
             'dates':dict(Counter(r.get('facts',{}).get('position_date','unavailable') for r in registered)),
             'errors':{r['cnpj']:r.get('error') for r in registered if r['status']!='position_proven_gap_open'}}
    write('summary.json',summary);print(json.dumps(summary,ensure_ascii=True,indent=2))

if __name__=='__main__':main()
