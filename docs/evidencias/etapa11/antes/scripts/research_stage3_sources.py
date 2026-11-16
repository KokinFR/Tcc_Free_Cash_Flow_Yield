"""Preserva fontes primárias consultadas nesta etapa; não aprova dados de mercado."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import csv
import hashlib
import io
import json
import sys
import zipfile
import httpx

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import now,write_json

OUT=ROOT/'docs/evidencias/etapa3/fontes'
OUT.mkdir(parents=True,exist_ok=True)
SOURCES={
 'yfinance_download.html':'https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html',
 'yfinance_adjustment.html':'https://ranaroussi.github.io/yfinance/advanced/price_adjustment.html',
 'yfinance_shares.html':'https://ranaroussi.github.io/yfinance/reference/api/yfinance.Ticker.get_shares_full.html',
 'cvm_capital_2011.pdf':'https://sistemas.cvm.gov.br/port/atos/oficios/Of%C3%ADcio%20Circular%20CVM%20SEP%2002-11.pdf',
 'cvm_orientacao_2026.pdf':'https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/oficios-circulares/sep/anexos/oc-anual-sep-2026.pdf',
 'cvm_migracao_2026.pdf':'https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/oficios-circulares/sep/anexos/oc-sep-0326.pdf',
 'dfp_dictionary.zip':'https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/META/meta_dfp_cia_aberta_txt.zip',
 'vale_golden_remuneracao.pdf':'https://api.mziq.com/mzfilemanager/v2/d/53207d1c-63b4-48f1-96b7-19869fae19fe/a8670b10-227c-44c6-9c3e-e90775bd7051?origin=1',
 'tim_sec_2025.html':'https://www.sec.gov/Archives/edgar/data/1826168/000129281426000307/timbfs4q25_6k.htm',
}

def fetch(item):
    name,url=item;path=OUT/name
    result={'url':url,'checked_at':now(),'file':name}
    try:
        if path.exists():result['reused_local_file']=True
        else:
            r=httpx.get(url,follow_redirects=True,timeout=25,headers={'User-Agent':'FCF-TCC academic source verification'})
            result.update(http_status=r.status_code,final_url=str(r.url))
            r.raise_for_status();path.write_bytes(r.content)
        result.update(bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    except Exception as exc:result['error']={'type':type(exc).__name__,'message':str(exc)[:600]}
    return result

results=list(ThreadPoolExecutor(max_workers=2).map(fetch,SOURCES.items()))
write_json(OUT/'acessos.json',results)

fre=[]
for year in [2025,2026]:
    path=ROOT/f'docs/evidencias/etapa2/cvm_fre{year}.zip'
    with zipfile.ZipFile(path) as z:
        member=f'fre_cia_aberta_posicao_acionaria_{year}.csv'
        with z.open(member) as f:rows=list(csv.DictReader(io.TextIOWrapper(f,encoding='latin-1'),delimiter=';'))
        roots=[r for r in rows if not r.get('ID_Acionista_Relacionado')]
        fre.append({'year':year,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
            'rows':len(rows),'root_rows':len(roots),
            'root_missing_position_date':sum(not r.get('Data_Composicao_Capital_Social') for r in roots),
            'event_members':[n for n in z.namelist() if any(x in n for x in ['capital_social_desdobramento','capital_social_aumento','capital_social_reducao'])],
            'interpretation':'Data de referência do FRE não substitui data ausente de posição; raízes e controladas indiretas não são somadas.'})
write_json(OUT/'fre_date_coverage.json',fre)
dictionary=OUT/'dfp_dictionary.zip'
if dictionary.exists():
    with zipfile.ZipFile(dictionary) as z:
        for name in z.namelist():
            if 'composicao_capital' in name.lower():
                (OUT/'dfp_capital_dictionary.txt').write_text(z.read(name).decode('latin-1'),encoding='utf-8')
                break
print(json.dumps({'sources':len(results),'successful_files':sum('sha256' in r for r in results),
                  'errors':[r for r in results if r.get('error')],'fre_dates':fre},ensure_ascii=False,indent=2))
