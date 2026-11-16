from pathlib import Path
from datetime import datetime,timezone
import httpx,hashlib,json,zipfile,pypdfium2 as pdfium
OUT=Path(__file__).resolve().parent;results=[]
for c,doc in [('61351532000168','155955'),('61584140000149','155330')]:
    url='https://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento='+doc
    file=OUT/f'dfp_{c}_{doc}_v1.zip';r=dict(cnpj=c,document_id=doc,url=url,file=file.name,collected_at=datetime.now(timezone.utc).isoformat())
    try:
        if file.exists() and file.read_bytes().startswith(b'PK'):data=file.read_bytes();r['reused']=True
        else:
            response=httpx.get(url,follow_redirects=True,timeout=90);data=response.content;r.update(status=response.status_code,final_url=str(response.url))
            if data.startswith(b'PK'):file.write_bytes(data)
            else:file.with_suffix('.response').write_bytes(data);r['error']='source_not_native_zip'
        r.update(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
        if 'error' not in r:
            with zipfile.ZipFile(file) as z:
                names=[n for n in z.namelist() if n.lower().endswith('.pdf')];assert len(names)==1
                r['pdf_member']=names[0];pdfpath=file.with_suffix('.pdf');pdfpath.write_bytes(z.read(names[0]));r['pdf_sha256']=hashlib.sha256(pdfpath.read_bytes()).hexdigest()
            with pdfium.PdfDocument(pdfpath) as pdf:pages=[dict(page=i+1,text=pdf[i].get_textpage().get_text_range()) for i in range(len(pdf))]
            r['pages']=len(pages);pdfpath.with_suffix('.json').write_text(json.dumps(pages,ensure_ascii=False,indent=2),encoding='utf8')
    except Exception as e:r['error']=str(e)
    results.append(r)
(OUT/'two_native_manifest.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(results,ensure_ascii=True))
