"""Preserva fontes primárias e extrai páginas de referência sem trocar a DFP."""
from pathlib import Path
import json,sys,hashlib
import httpx,pdfplumber,pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import write_json,now,digest
OUT=ROOT/'docs/evidencias/etapa9/smartfit'
URLS={
 'ri_annual_2025.pdf':'https://api.mziq.com/mzfilemanager/v2/d/757d3905-6a2d-496a-bbb0-32ddd17de6a0/45ddb5e6-3e5b-d499-4248-56cd2eeb69b4?origin=2',
 'cpc03_r2_rev24.pdf':'https://www.cpc.org.br/Arquivos/Documentos/183_CPC_03_R2_rev%2024.pdf',
}

def main():
    OUT.mkdir(parents=True,exist_ok=True);manifest=[]
    with httpx.Client(follow_redirects=True,timeout=90) as client:
        for filename,url in URLS.items():
            path=OUT/filename
            if not path.exists():
                response=client.get(url);response.raise_for_status()
                assert response.content.startswith(b'%PDF'),filename
                path.write_bytes(response.content)
            with pdfplumber.open(path) as doc:
                pages=[{'physical_page':i+1,'text':p.extract_text() or ''} for i,p in enumerate(doc.pages)]
            write_json(path.with_suffix('.pages.json'),pages)
            manifest.append({'file':path.relative_to(ROOT).as_posix(),'url':url,'sha256':digest(path),
                             'bytes':path.stat().st_size,'collected_at':now(),'pages':len(pages)})
            if filename.startswith('ri_'):
                pdf=pdfium.PdfDocument(path)
                for page in [1,7,56]:
                    pdf[page-1].render(scale=1.5).to_pil().save(OUT/f'ri_page_{page}.png')
            print(json.dumps({'file':filename,'pages':len(pages),'sha256':digest(path)}),flush=True)
    write_json(OUT/'source_manifest.json',manifest)

if __name__=='__main__':main()
