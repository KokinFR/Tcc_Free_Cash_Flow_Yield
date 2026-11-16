"""Uma rota canônica CVM alternativa para respostas nativas indisponíveis.

Os downloads e diagnósticos iniciais ficam preservados; nenhum arquivo é apagado.
"""
from pathlib import Path
from datetime import datetime,timezone
import concurrent.futures,hashlib,io,json,zipfile,httpx

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidencias/etapa8/capital'
rows=json.loads((OUT/'latest_itr_collection.json').read_text(encoding='utf8'))
def retry(row):
    expected=row.get('expected');result={'cnpj':row['cnpj'],'previous_status':row['status'],
        'collected_at':datetime.now(timezone.utc).isoformat(),'expected':expected,'numerator_changed':False,
        'temporal_transport_proven':False}
    if not expected:return dict(result,status='not_collected',issue='identificador_documental_ausente')
    source='https://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento='+expected['document_id']
    result['source']=source
    try:
        response=httpx.get(source,follow_redirects=True,timeout=httpx.Timeout(40,connect=10));data=response.content
        digest=hashlib.sha256(data).hexdigest();path=OUT/'latest_itr'/f'retry_{row["cnpj"]}_{expected["document_id"]}_{digest[:12]}.bin'
        path.write_bytes(data);result.update(path=path.relative_to(ROOT).as_posix(),sha256=digest,
                                           http_status=response.status_code,bytes=len(data))
        response.raise_for_status()
        result['status']='package_obtained' if zipfile.is_zipfile(io.BytesIO(data)) else 'source_unavailable'
        if result['status']!='package_obtained':result['issue']='resposta_nao_e_pacote_nativo_zip'
    except Exception as exc:result.update(status='source_unavailable',issue=str(exc))
    print(row['cnpj'],result['status'],flush=True);return result
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:records=list(pool.map(retry,[r for r in rows if r['status']!='package_obtained']))
(OUT/'latest_itr_retry_collection.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf8')
inputs=[{k:r[k] for k in ['path','source','sha256','expected']} for r in records if r['status']=='package_obtained']
(OUT/'latest_itr_retry_inputs.json').write_text(json.dumps(inputs,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'attempted':len(records),'packages':len(inputs)}))
