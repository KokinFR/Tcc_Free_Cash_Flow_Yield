"""Obtém ata e estatuto oficiais que esclarecem o efeito quantitativo da AGE."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,httpx
import pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidencias/etapa8/capital'
rows=json.loads((OUT/'wdc_17dec2025_ipe_candidates.json').read_text(encoding='utf8'))
rows=[r for r in rows if r['Especie']=='Ata'or r['Categoria']=='Estatuto Social']
directory=OUT/'wdc_bridge';directory.mkdir(exist_ok=True);records=[]
for row in rows:
    record={'ipe':row,'collected_at':datetime.now(timezone.utc).isoformat(),'attempts':[]}
    for index,source in enumerate([row['Link_Download'],row['Link_Download'].replace('/ENET/','/ENETCONSULTA/').replace('Tela=ext','Tela=99')]):
        try:
            response=httpx.get(source,follow_redirects=True,timeout=httpx.Timeout(45,connect=10));raw=response.content
            sha=hashlib.sha256(raw).hexdigest();path=directory/f'wdc_{row["Especie"]or"estatuto"}_attempt{index+1}_{sha[:12]}.pdf'
            path.write_bytes(raw);record['attempts'].append({'source':source,'file':path.relative_to(ROOT).as_posix(),'sha256':sha,'http_status':response.status_code,'bytes':len(raw)})
            response.raise_for_status()
            if not raw.startswith(b'%PDF-'):continue
            pdf=pdfium.PdfDocument(raw);pages=[]
            try:
                for i in range(len(pdf)):
                    page=pdf[i];tp=page.get_textpage()
                    try:pages.append({'physical_page':i+1,'text':tp.get_text_range()})
                    finally:tp.close();page.close()
            finally:pdf.close()
            record.update(source=source,file=path.relative_to(ROOT).as_posix(),sha256=sha,status='primary_pdf_obtained',pages=pages);break
        except Exception as exc:record['attempts'].append({'source':source,'issue':str(exc)})
    record.setdefault('status','source_unavailable');records.append(record);print(row['Especie']or row['Categoria'],record['status'],flush=True)
(OUT/'wdc_bridge_sources.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf8')
