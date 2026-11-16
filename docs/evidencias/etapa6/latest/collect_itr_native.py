"""Obtém o pacote oficial Empresas.NET e extrai somente a composição de capital."""
from pathlib import Path
import concurrent.futures,hashlib,json,re,shutil,zipfile,sys
from datetime import datetime,timezone
from urllib.parse import urlparse,parse_qs
import xml.etree.ElementTree as ET
import httpx

P=Path(__file__).parent
INDEX=json.loads((P/'itr_index_sources.json').read_text(encoding='utf-8'))
(P/'native').mkdir(exist_ok=True)
def flat(e):return {c.tag:(c.text or '').strip() for c in e}
def work(item):
    f=item.get('latest');m={'cnpj':item['cnpj'],'name':item['name'],'index_source':item,'used_for_fcf':False}
    if not f:return dict(m,status='unavailable')
    seq=parse_qs(urlparse(f['urlDownload']).query)['numSequencia'][0]
    path=P/'native'/f"itr_{item['cnpj']}_{seq}_v{f['version']}.zip"
    m.update(file=str(path.relative_to(P)),url=f['urlDownload'],collected_at=datetime.now(timezone.utc).isoformat())
    if '--canonical' in sys.argv:
        previous=json.loads((P/'native'/f"meta_{item['cnpj']}.json").read_text(encoding='utf-8'))
        if previous['status']=='position_found_gap_open':return previous
        initial=P/'native'/f"meta_{item['cnpj']}_initial.json"
        if not initial.exists():initial.write_text(json.dumps(previous,ensure_ascii=False,indent=2),encoding='utf-8')
        suffix='_retry2' if '--retry' in sys.argv else ''
        path=P/'native'/f"canonical_itr_{item['cnpj']}_{seq}_v{f['version']}{suffix}.zip"
        m.update(file=str(path.relative_to(P)),previous_attempt=previous,
                 url=f'https://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento={seq}',
                 route_basis='Formato LINK_DOC do índice CVM; mesma identidade NSD do registro B3, sem trocar documento/versão.')
    try:
        if not path.exists():
            if item['cnpj']=='84429695000111' and (P/'wege_itr_20260930_download.bin').exists():shutil.copy2(P/'wege_itr_20260930_download.bin',path)
            elif item['cnpj']=='08312229000173' and '--canonical' in sys.argv and (P/'eztc_itr_minimal_request.bin').exists():shutil.copy2(P/'eztc_itr_minimal_request.bin',path)
            else:
                r=httpx.get(m['url'],timeout=httpx.Timeout(90,connect=20),follow_redirects=True);r.raise_for_status();path.write_bytes(r.content);m['http_status']=r.status_code
        data=path.read_bytes();m.update(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
        with zipfile.ZipFile(path) as z:
            names=[n for n in z.namelist() if re.search(r'\d+ITR.*\.xml$',n,re.I)]
            if len(names)!=1:raise ValueError('XML principal não unívoco')
            xml=z.read(names[0]);root=ET.fromstring(xml);company=flat(root.find('DadosEmpresa'));doc=flat(root.find('Documento'));capitals=root.findall('.//ComposicaoCapital')
            assert re.sub(r'\D','',company['CnpjEmpresa'])==item['cnpj']
            assert company['CodigoCvm'].zfill(6)==f['company']['codeCVM'].zfill(6)
            assert doc['TipoDocumento']=='3' and doc['VersaoDocumento']==f['version'] and len(capitals)==1
            cap=capitals[0];issued=flat(cap.find('CaptalIntegralizado'));treasury=flat(cap.find('Tesouraria'))
            for counts in [issued,treasury]:
                assert all(re.fullmatch(r'\d+',counts[k]) for k in ['Ordinarias','Preferenciais','QtdeTotalAcoes'])
                assert int(counts['Ordinarias'])+int(counts['Preferenciais'])==int(counts['QtdeTotalAcoes'])
            assert all(int(treasury[k])<=int(issued[k]) for k in ['Ordinarias','Preferenciais'])
            ref=root.findtext('.//DataReferencia');assert ref==f['dateReference'],(ref,f['dateReference'])
            pdfs=[{'member':n,'bytes':z.getinfo(n).file_size,'sha256':hashlib.sha256(z.read(n)).hexdigest()} for n in z.namelist() if n.lower().endswith('.pdf')]
            m.update(status='position_found_gap_open',document_id=seq,document_type='ITR',document_reference=f['dateTimeReference'][:10],
                document_version=f['version'],document_delivery=f['deliveryDate'],company=company,
                xml_member=names[0],xml_sha256=hashlib.sha256(xml).hexdigest(),capital_xml=ET.tostring(cap,encoding='unicode'),issued=issued,treasury=treasury,pdf_members=pdfs,
                latest_validity_proven=False,required_gap=[f['dateTimeReference'][:10],'2026-11-13'])
    except Exception as exc:m.update(status='unavailable',error=type(exc).__name__+': '+str(exc))
    (P/'native'/f"meta_{item['cnpj']}.json").write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
    print(item['cnpj'],m['status'],m.get('document_reference'),flush=True)
    return m
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=2 if '--retry' in sys.argv else 4) as pool:results=list(pool.map(work,INDEX))
    (P/'itr_native_capital.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'companies':len(results),'positions_found':sum(r['status']=='position_found_gap_open' for r in results),'errors':sum(r['status']=='unavailable' for r in results)},indent=2))
