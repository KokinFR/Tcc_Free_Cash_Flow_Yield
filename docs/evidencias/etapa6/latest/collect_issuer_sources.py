"""Fontes RI pontuais; bytes originais e proveniência, sem inferência de vigência."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib,json,requests

P=Path(__file__).parent/'issuer';P.mkdir(exist_ok=True)
SOURCES=[
 ('azzas_itr_3t26.pdf','16590234000176','https://filemanager-cdn.mziq.com/published/2edfd667-eaa1-4187-9777-1528284720de/fd3ee755-07fb-4152-afc8-99581fe18678'),
 ('azzas_capital.html','16590234000176','https://ri.azzas2154.com.br/governanca-corporativa/composicao-acionaria/'),
 ('automob_capital.html','35654688000108','https://ri.automob.com.br/governanca-corporativa/composicao-acionaria/'),
 ('automob_results.html','35654688000108','https://ri.automob.com.br/divulgacoes-e-documentos/central-de-resultados/'),
 ('ourofino_home.html','20258278000170','https://ri.ourofino.com/'),
 ('unicasa_home.html','90441460000148','https://ri.unicasamoveis.com.br/'),
 ('petrobras_capital.html','33000167000101','https://www.investidorpetrobras.com.br/visao-geral/composicao-acionaria/'),
 ('brasilagro_capital.html','07962830000133','https://ri.brasil-agro.com/brasilagro/composicao-acionaria/'),
 ('ourofino_itr_3t26.pdf','20258278000170','https://ri.ourofino.com/Download.aspx?Arquivo=kCVhTPaJwUnrLcbn2svPig=='),
 ('ourofino_capital.html','20258278000170','https://ri.ourofino.com/show.aspx?idCanal=jFaOEN9UYDWUCpultSya8A=='),
 ('unicasa_itr_3t26.pdf','90441460000148','https://ri.unicasamoveis.com.br/downloader.php?arquivo=ITR_3T26.pdf'),
 ('unicasa_capital.html','90441460000148','https://ri.unicasamoveis.com.br/governanca-corporativa/composicao-acionaria'),
]
def collect(source):
 name,cnpj,url=source;m={'cnpj':cnpj,'url':url,'collected_at':datetime.now(timezone.utc).isoformat()}
 try:
  r=requests.get(url,timeout=65,headers={'User-Agent':'Mozilla/5.0'});data=r.content;(P/name).write_bytes(data)
  m.update(file='issuer/'+name,http_status=r.status_code,bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),content_type=r.headers.get('Content-Type'))
 except requests.RequestException as e:m['error']=str(e)
 return m
if __name__=='__main__':
 with ThreadPoolExecutor(max_workers=4) as pool:records=list(pool.map(collect,SOURCES))
 (P/'sources.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps([{k:v for k,v in m.items() if k not in ['url','sha256']} for m in records],ensure_ascii=True,indent=2))
