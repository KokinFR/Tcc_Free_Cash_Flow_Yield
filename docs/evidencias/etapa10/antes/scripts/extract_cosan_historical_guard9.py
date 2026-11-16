"""Validate legacy native packages by their internal identity, without renaming filings."""
from pathlib import Path
from datetime import datetime,timezone
import json,re,zipfile,hashlib,xml.etree.ElementTree as ET
import pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidencias/etapa9/coverage/cosan_historical'
def save(p,o):p.write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf-8')
def sha(b):return hashlib.sha256(b).hexdigest()
run=json.loads((ROOT/'data/runs/20261115T012614_c081c348/results.json').read_text(encoding='utf-8'))
manifest=[]
for c in run['companies']:
 if c['cnpj'] not in {'17346997000139','08887330000152'}:continue
 d=c['document'];paths=list((OUT/'annual').glob(f'raw_{c["cnpj"]}_{d["ID_DOC"]}_*'))
 index_file=OUT/f'annual/index_{c["cnpj"]}_{d["DT_RECEB"][:4]}.json'
 index=json.loads(index_file.read_text(encoding='utf-8'))
 filing=next((r for r in index.get('dfp',[]) if re.search(r'(?:numSequencia|NumeroSequencialDocumento)='+d['ID_DOC']+r'(?:&|$)',r.get('urlDownload',''))),None)
 for raw in paths:
  if not zipfile.is_zipfile(raw):continue
  with zipfile.ZipFile(raw) as z:
   root=ET.fromstring(z.read('FormularioDemonstracaoFinanceiraDFP.xml'))
   fields={k:root.findtext('.//'+k) for k in ['CodigoCvm','NumeroCnpjCompanhiaAberta','NumeroSequencialDocumento','CodigoTipoDocumento','DataReferenciaDocumento','NumeroVersaoDocumento','DataEntrega']}
   assert re.sub(r'\D','',fields['CodigoCvm'])==d['CD_CVM'].zfill(6)
   assert re.sub(r'\D','',fields['NumeroCnpjCompanhiaAberta'])==c['cnpj']
   assert fields['NumeroSequencialDocumento']==d['ID_DOC'] and fields['CodigoTipoDocumento']=='4'
   assert fields['DataReferenciaDocumento'][:10]==d['DT_REFER'] and fields['NumeroVersaoDocumento']==d['VERSAO']
   member=next(n for n in z.namelist() if re.fullmatch(d['ID_DOC']+r'_.*\.pdf',n,re.I))
   pdf_bytes=z.read(member);path=OUT/f'{c["cnpj"]}_{d["ID_DOC"]}_{sha(pdf_bytes)[:12]}.pdf';path.write_bytes(pdf_bytes)
   pdf=pdfium.PdfDocument(pdf_bytes);pages=[]
   for i,p in enumerate(pdf):
    tp=p.get_textpage();pages.append({'page':i+1,'text':tp.get_text_range()});tp.close();p.close()
   pdf.close();save(path.with_suffix('.json'),pages)
   manifest.append({'cnpj':c['cnpj'],'document':d,'status':'legacy_package_identity_validated','file':path.relative_to(ROOT).as_posix(),'sha256':sha(pdf_bytes),'pages':len(pages),'extracted_pages':path.with_suffix('.json').relative_to(ROOT).as_posix(),
    'raw_file':raw.relative_to(ROOT).as_posix(),'raw_sha256':sha(raw.read_bytes()),'raw_file_saved_at':datetime.fromtimestamp(raw.stat().st_mtime,timezone.utc).isoformat(),
    'source':filing['urlDownload'] if filing and '_attempt1_' in raw.name else d['LINK_DOC'].replace('http://','https://'),
    'selected_document_canonical_url':d['LINK_DOC'].replace('http://','https://'),
    'index_file':index_file.relative_to(ROOT).as_posix(),'index_sha256':sha(index_file.read_bytes()),'index_filing':filing,
    'native_pdf_member':member,'xml_member':'FormularioDemonstracaoFinanceiraDFP.xml','validated_xml_fields':fields,
    'collector_limitation':'A resposta oficial era um pacote nativo válido do formato antigo: XML genérico FormularioDemonstracaoFinanceiraDFP.xml, não nomeado 6dígitosDFPdataVersão.xml. O coletor retornou source_unavailable por expectativa de nome; a identidade completa interna foi conferida antes da recuperação. Nenhuma fonte foi substituída.'})
   break
save(OUT/'validated_manifest.json',manifest)
print(json.dumps({'validated':len(manifest),'pages':[s['pages'] for s in manifest]}))
