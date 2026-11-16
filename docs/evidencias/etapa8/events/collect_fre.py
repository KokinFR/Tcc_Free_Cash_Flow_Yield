"""Consulta FREs oficiais selecionados por proximidade e procura datas de posição."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
import zipfile,io,json,hashlib,re
import pandas as pd
import httpx,pdfplumber

ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent/'fre';OUT.mkdir(exist_ok=True)
targets={'02351144000118','62984091000102','90441460000148','56992423000190','60476884000187'}
with zipfile.ZipFile(ROOT/'docs/evidencias/etapa2/cvm_fre2026.zip') as z:
    frame=pd.read_csv(z.open('fre_cia_aberta_capital_social_2026.csv'),sep=';',encoding='latin1',dtype=str,keep_default_na=False)
frame['cnpj']=frame.CNPJ_Companhia.str.replace(r'\D','',regex=True)
selected=frame[frame.cnpj.isin(targets)].drop_duplicates(['cnpj','ID_Documento']).to_dict('records')

def fetch(row):
    url='https://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento='+row['ID_Documento']
    result={'cnpj':row['cnpj'],'document_id':row['ID_Documento'],'reference_nominal':row['Data_Referencia'],'version':row['Versao'],
            'url':url,'collected_at':datetime.now(timezone.utc).isoformat()}
    try:
        response=httpx.get(url,follow_redirects=True,timeout=90);data=response.content
        result.update(status=response.status_code,bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),content_type=response.headers.get('content-type'))
        path=OUT/f"{row['cnpj']}_{row['ID_Documento']}.bin";path.write_bytes(data);result['file']=path.name
        pdfs=[]
        if data.startswith(b'%PDF'):pdfs=[(path.name,data)]
        elif zipfile.is_zipfile(io.BytesIO(data)):
            path=path.with_suffix('.zip');path.write_bytes(data);result['file']=path.name
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                pdfs=[(n,z.read(n)) for n in z.namelist() if n.lower().endswith('.pdf')]
        else:result['classification']='source_unavailable';return result
        for name,raw in pdfs:
            target=OUT/f"{row['cnpj']}_{Path(name).name}";target.write_bytes(raw)
            text=[];matches=[]
            with pdfplumber.open(io.BytesIO(raw)) as pdf:
                for i,page in enumerate(pdf.pages):
                    t=page.extract_text() or ''
                    text.append(f'PHYSICAL PAGE {i+1}\n{t}')
                    if re.search(r'30[/\-.]12[/\-.]2025|30 de dezembro de 2025|posição acion|composição.*capital|ações em tesouraria',t,re.I):matches.append(i+1)
            target.with_suffix('.txt').write_text('\n\n'.join(text),encoding='utf8')
            result.setdefault('pdfs',[]).append({'file':target.name,'sha256':hashlib.sha256(raw).hexdigest(),'pages':len(text),'candidate_pages':matches})
        result['classification']='collected_parsed_pdf' if pdfs else 'collected_native_xml_without_pdf'
        if not pdfs:
            with zipfile.ZipFile(io.BytesIO(data)) as native:
                result['native_members']=[{'name':name,'sha256':hashlib.sha256(native.read(name)).hexdigest()} for name in native.namelist()]
            result['scope_note']='Pacote nativo XML sem PDF. Nenhuma data nominal ou de aprovação é promovida automaticamente a data de posição acionária.'
    except Exception as exc:result.update(classification='transport_or_parser_failure',error=str(exc))
    return result

with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(fetch,selected))
(OUT/'manifest.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(results,ensure_ascii=True)[:4000])
