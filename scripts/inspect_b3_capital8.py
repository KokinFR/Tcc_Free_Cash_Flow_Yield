"""Preserva os endpoints publicados no aplicativo oficial de companhias B3."""
from pathlib import Path
from urllib.parse import urljoin,urlparse
import hashlib,json,re,httpx

OUT=Path(__file__).resolve().parents[1]/'docs/evidencias/etapa8/capital/b3'
OUT.mkdir(parents=True,exist_ok=True)
BASE='https://sistemaswebb3-listados.b3.com.br/listedCompaniesPage/'
client=httpx.Client(timeout=60,follow_redirects=True)
response=client.get(BASE);response.raise_for_status();(OUT/'index.html').write_bytes(response.content)
manifest=[]
for src in re.findall(r'<script[^>]+src="([^"]+)"',response.text):
    url=urljoin(BASE,src);r=client.get(url);r.raise_for_status()
    filename=urlparse(src).path.rsplit('/',1)[-1] or hashlib.sha256(src.encode()).hexdigest()[:12]
    (OUT/filename).write_bytes(r.content)
    manifest.append({'url':url,'file':filename,'sha256':hashlib.sha256(r.content).hexdigest()})
    if 'main' in filename:
        endpoints=sorted(set(re.findall(r'Get[A-Z][A-Za-z]+',r.text)))
        (OUT/'endpoints.json').write_text(json.dumps(endpoints,indent=2),encoding='utf-8')
        print(json.dumps(endpoints))
(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
