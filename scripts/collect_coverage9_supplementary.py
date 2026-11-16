"""Retentativa de anuais complementares, mantendo versões e respostas distintas."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
import json,hashlib,re,threading
import httpx,pypdfium2 as pdf
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidencias/etapa9/coverage/supplementary';OUT.mkdir(exist_ok=True)
rows=json.loads((OUT.parent/'supplementary_index.json').read_text(encoding='utf-8'))
PDF_LOCK=threading.Lock()
def save(p,o):p.write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf-8')
def sha(b):return hashlib.sha256(b).hexdigest()
def fetch(row):
    cnpj=re.sub(r'\D','',row['CNPJ_Companhia']);seq=re.search(r'numSequencia=(\d+)',row['Link_Download']).group(1)
    result={'cnpj':cnpj,'ipe':row,'url':row['Link_Download'],'collected_at':datetime.now(timezone.utc).isoformat(),'attempts':[]}
    for url in [row['Link_Download'].replace('/ENET/','/ENETCONSULTA/').replace('Tela=ext','Tela=99'),row['Link_Download']]:
        try:
            r=httpx.get(url,follow_redirects=True,timeout=45);raw=r.content;attempt={'url':url,'status':r.status_code,'bytes':len(raw),'sha256':sha(raw)}
            result['attempts'].append(attempt)
            if r.status_code!=200 or not raw.startswith(b'%PDF'):continue
            # PDFium is not thread-safe; HTTP downloads may overlap, native parsing may not.
            with PDF_LOCK:
                doc=pdf.PdfDocument(raw);texts=[]
                for i,page in enumerate(doc):
                    tp=page.get_textpage();texts.append({'page':i+1,'text':tp.get_text_range()});tp.close();page.close()
                doc.close()
            path=OUT/f'{cnpj}_{seq}_v{row["Versao"]}_{sha(raw)[:12]}.pdf';path.write_bytes(raw)
            save(path.with_suffix('.json'),texts);result.update(status='valid_pdf_obtained',file=path.relative_to(ROOT).as_posix(),sha256=sha(raw),pages=len(texts),extracted_pages=path.with_suffix('.json').relative_to(ROOT).as_posix());return result
        except Exception as exc:
            result['attempts'].append({'url':url,'error':str(exc)})
    result['status']='source_unavailable_or_invalid_pdf';return result
def main():
    with ThreadPoolExecutor(max_workers=3) as pool:records=list(pool.map(fetch,rows))
    save(OUT/'manifest.json',records)
    print(json.dumps({'rows':len(rows),'valid':sum(r['status']=='valid_pdf_obtained' for r in records)},ensure_ascii=True))
if __name__=='__main__':main()
