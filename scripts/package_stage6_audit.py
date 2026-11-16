"""Pacote autocontido da etapa 6; executar somente após relatório e checks finais.

Não modifica fontes, originais ou runs. O ZIP inclui cópias byte a byte e um
manifesto interno; o registro externo não entra no ZIP, evitando autorreferência.
"""
from __future__ import annotations
import argparse
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path,PurePosixPath
import re
from urllib.parse import unquote
import zipfile

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/evidencias/etapa6'
DEST=ROOT/'AUDITORIA_ETAPA6.zip'
BLOCKED={'.venv','.git','.aws','.codex','.agents','__pycache__','library_cache','cookie_cache','cookies'}
MANIFEST='MANIFESTO_SHA256.json'


def now():return datetime.now(timezone.utc).isoformat()
def json_bytes(value):return json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False).encode('utf-8')
def load(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def sha_bytes(value):return hashlib.sha256(value).hexdigest()
def file_sha(path):
    h=hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()


def safe_name(name):
    p=PurePosixPath(name)
    return bool(name and '\\' not in name and not p.is_absolute() and '..' not in p.parts
                and not any(':' in part for part in p.parts) and not set(x.lower() for x in p.parts)&BLOCKED)


def allowed(path):
    try:rel=path.resolve().relative_to(ROOT.resolve())
    except ValueError:return False
    if not safe_name(rel.as_posix()) or path.is_symlink():return False
    if path.suffix.lower() in {'.pyc','.pyo','.sqlite','.sqlite3','.db'}:return False
    if path.name.lower().startswith('.env') or path.name.lower() in {'credentials.json','secrets.json','cookies.json','cookiejar'}:return False
    return path.is_file() and path not in {DEST,OUT/'package_checked.json'}


def add_tree(files,folder):
    if folder.exists():
        files.update({p.relative_to(ROOT).as_posix():p for p in folder.rglob('*') if allowed(p)})


def active_links(files):
    """Fechamento dos relatórios ativos; documentos arquivados preservam contexto."""
    checked=[];self_links=[]
    names=['README.md','docs/RESULTADOS.md','docs/VALIDACAO.md','docs/MEMORIAS_REAIS.md','docs/FONTES.md','docs/ALINHAMENTO_TCC.md']
    for name in names:
        path=ROOT/name
        for target in re.findall(r'\]\(([^)]+)\)',path.read_text(encoding='utf-8')):
            target=unquote(target.strip('<>').split('#')[0])
            if not target or re.match(r'^[a-zA-Z]+://',target) or target.startswith('mailto:'):continue
            target=re.sub(r':\d+$','',target)
            resolved=(path.parent/target).resolve()
            if resolved==DEST:
                self_links.append({'document':name,'target':target,'reason':'Link de entrega do ZIP externo; não pode ser incluído dentro de si.'});continue
            try:rel=resolved.relative_to(ROOT.resolve()).as_posix()
            except ValueError:raise ValueError(f'Link fora do workspace: {name} → {target}')
            if rel=='docs/evidencias/etapa6/package_checked.json':
                self_links.append({'document':name,'target':target,'reason':'Registro externo contém hash do próprio ZIP e é excluído para evitar ciclo.'});continue
            if rel not in files:
                if resolved.is_dir() and any(n.startswith(rel.rstrip('/')+'/') for n in files):
                    checked.append({'document':name,'target':rel,'directory':True});continue
                if not allowed(resolved):raise FileNotFoundError(f'Link local ausente/excluído: {name} → {target}')
                files[rel]=resolved
            checked.append({'document':name,'target':rel})
    return {'checked':checked,'intentional_external_delivery_links':self_links,'archive_documents_not_rebased':True}


def verify_archive(path):
    with zipfile.ZipFile(path) as archive:
        names=archive.namelist()
        if len(names)!=len(set(names)):raise ValueError('Entradas duplicadas no ZIP')
        if any(not safe_name(name) for name in names):raise ValueError('Caminho inseguro ou não POSIX no ZIP')
        bad=archive.testzip()
        if bad:raise ValueError('CRC inválido: '+bad)
        manifest=json.loads(archive.read(MANIFEST))
        expected=set(manifest['files'])|{MANIFEST}
        if set(names)!=expected:raise ValueError('Conteúdo e manifesto não coincidem')
        for name,entry in manifest['files'].items():
            h=hashlib.sha256();count=0
            with archive.open(name) as stream:
                for chunk in iter(lambda:stream.read(1024*1024),b''):h.update(chunk);count+=len(chunk)
            if h.hexdigest()!=entry['sha256'] or count!=entry['bytes']:raise ValueError('Hash/tamanho divergente: '+name)
        return {'files':len(names),'all_file_hashes_verified':True,'zip_crc_verified':True,
                'safe_posix_paths':True,'uncompressed_bytes':sum(i.file_size for i in archive.infolist()),
                'manifest_sha256':sha_bytes(archive.read(MANIFEST))}


VERIFY_SOURCE='''"""Verifica o pacote com a biblioteca padrão; sem rede ou dependências."""
import hashlib,json,sys,zipfile
from pathlib import Path,PurePosixPath
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('AUDITORIA_ETAPA6.zip')
with zipfile.ZipFile(p) as z:
 names=z.namelist();assert len(names)==len(set(names))
 assert all(not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts and '\\\\' not in n for n in names)
 assert z.testzip() is None
 m=json.loads(z.read('MANIFESTO_SHA256.json'));assert set(names)==set(m['files'])|{'MANIFESTO_SHA256.json'}
 for n,e in m['files'].items():
  h=hashlib.sha256();size=0
  with z.open(n) as f:
   for c in iter(lambda:f.read(1048576),b''):h.update(c);size+=len(c)
  assert h.hexdigest()==e['sha256'] and size==e['bytes'],n
print('OK:',len(names),'arquivos; CRC, SHA-256 e caminhos conferidos')
'''

TEST_RUNNER='''"""Executa testes offline, remapeando apenas caminhos originais de snapshots gzip."""
import gzip,json,sys,unittest
from pathlib import Path
r=Path(__file__).resolve().parent
sys.path[:0]=[str(r/'src'),str(r/'tests')]
m=json.loads((r/'MAPA_CAMINHOS_ORIGINAIS.json').read_text(encoding='utf-8'))
prefix=m['original_root'].replace('\\\\','/').rstrip('/')
original=gzip.open
def portable_open(filename,*args,**kwargs):
 if isinstance(filename,(str,Path)):
  s=str(filename).replace('\\\\','/')
  if s.lower().startswith(prefix.lower()+'/'):filename=r/s[len(prefix)+1:]
 return original(filename,*args,**kwargs)
gzip.open=portable_open
result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover(str(r/'tests')))
sys.exit(not result.wasSuccessful())
'''


def build():
    baseline=load(OUT/'baseline.json');comparison=load(OUT/'comparison.json');browser=load(OUT/'browser.json')
    before=baseline['runs'];after={s:load(ROOT/f'data/latest_{s}.json')['id'] for s in ['current','latest']}
    assert comparison['after']==after and browser['runs']==after,'Relatório/navegador ainda não correspondem aos snapshots finais'
    assert (OUT/'external_inputs').is_dir(),'Faltam entradas contábeis selecionadas para revisão externa'
    selected_inputs=load(OUT/'external_inputs/manifest.json')
    assert selected_inputs,'Manifesto de entradas externas vazio'
    for entry in selected_inputs:
        assert safe_name(entry['export']),'Caminho inválido nas entradas externas'
        assert file_sha(OUT/'external_inputs'/entry['export'])==entry['sha256'],entry['export']
    for name,expected in baseline['originals'].items():assert file_sha(ROOT/name)==expected,name
    files={}
    for name in ['src','web','config','tests','scripts','docs']:add_tree(files,ROOT/name)
    for name in ['README.md','requirements.txt','pyproject.toml',*baseline['originals']]:
        p=ROOT/name
        if allowed(p):files[name]=p
    for runs in [before,after]:
        for run_id in runs.values():add_tree(files,ROOT/'data/runs'/run_id)
    for scenario in ['current','latest']:files[f'data/latest_{scenario}.json']=ROOT/f'data/latest_{scenario}.json'
    for name in ['data/market/bundle.json','data/raw/cad_cia_aberta.csv']:
        p=ROOT/name
        if allowed(p):files[name]=p
    # Todo o acervo operacional DFP (17 ZIPs nesta etapa), sem as duplicatas
    # content-addressed de data/raw/snapshots. Permite replay integral offline.
    included_raw=set();raw_inventory=[]
    for p in sorted((ROOT/'data/raw').glob('dfp_cia_aberta_*.zip')):
        if allowed(p):
            files[p.relative_to(ROOT).as_posix()]=p;included_raw.add(p.name)
            raw_inventory.append({'path':p.relative_to(ROOT).as_posix(),'url':'https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/'+p.name,
                                  'sha256':file_sha(p),'bytes':p.stat().st_size})
    for name in ['data/yfinance/snapshots','data/yfinance/responses','data/market/identity_snapshots']:
        add_tree(files,ROOT/name)
    closure=active_links(files)
    omitted=[]
    for p in sorted((ROOT/'data/raw').glob('dfp_cia_aberta_*.zip')):
        if p.name not in included_raw:
            omitted.append({'path':p.relative_to(ROOT).as_posix(),'url':'https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/'+p.name,
                            'sha256':file_sha(p),'bytes':p.stat().st_size,'reason':'Acervo histórico integral não necessário ao replay selecionado; entradas relevantes exportadas em external_inputs.'})
    raw_fixture_description=f"Incluídos todos os {len(raw_inventory)} ZIPs DFP operacionais, somando {sum(r['bytes'] for r in raw_inventory):,} bytes. URLs e hashes constam em ARQUIVOS_BRUTOS_INCLUIDOS.json. Apenas cópias idênticas redundantes em data/raw/snapshots foram dispensadas; os ZIPs originais permanecem íntegros."
    readme=f'''# Auditoria da etapa 6

Pacote congelado em {now()}. Abra [RESULTADOS](docs/RESULTADOS.md), [VALIDACAO](docs/VALIDACAO.md) e [MEMORIAS_REAIS](docs/MEMORIAS_REAIS.md).

Runs anteriores: {json.dumps(before,ensure_ascii=False)}. Runs finais: {json.dumps(after,ensure_ascii=False)}.

O pacote contém as matrizes completas antes/depois, coortes, auditorias de datas, memórias, logs, testes, código, configurações, snapshots dos quatro runs e as fontes primárias preservadas nas pastas de evidências. Os arquivos de origem não foram modificados. [Entradas anuais selecionadas](docs/evidencias/etapa6/external_inputs) permitem revisar os cálculos sem baixar todo o acervo CVM; não substituem o numerador por ITR/TTM.

## Verificação independente

Antes de extrair, execute `python VERIFICAR_PACOTE.py caminho/AUDITORIA_ETAPA6.zip` (o verificador também pode ser extraído separadamente). O manifesto `MANIFESTO_SHA256.json` contém caminho POSIX, tamanho e SHA-256 de cada entrada, exceto seu próprio hash. O ZIP é reaberto e todos os hashes/CRC são conferidos na criação. O SHA-256 do ZIP e o registro de entrega ficam fora do arquivo em `docs/evidencias/etapa6/package_checked.json`, evitando referência circular.

Depois de extrair, com Python 3.11+ e as dependências de `requirements.txt` disponíveis, execute `python EXECUTAR_TESTES_PORTATEIS.py`. Ele usa testes offline e apenas remapeia os caminhos originais de snapshots gzip para a pasta extraída. Os JSONs de evidência preservam os caminhos originais como proveniência; `MAPA_CAMINHOS_ORIGINAIS.json` fornece a correspondência com caminhos relativos do pacote. Não execute scripts de coleta se desejar preservar o congelamento.

Para repetir o processamento integral sem rede, instale o projeto localmente (`python -m pip install -e .`) e execute `python -m fcf.cli process --market-provider cached` e `python -m fcf.cli process --scenario latest --market-provider cached`. Isso cria novos snapshots; os congelados permanecem preservados. No latest, a data civil da nova execução pode ser diferente da data dos dados congelados: compare sempre o pregão e a coleta efetivos, sem chamar o pacote histórico de atualização de mercado ao vivo.

## Escopo e tamanho

{raw_fixture_description} Não foram incluídos ambiente virtual, configurações de agentes, credenciais, cookies, caches internos da biblioteca nem o ZIP dentro de si. Os PDFs e ZIPs nativos já são comprimidos; o tamanho resulta principalmente das fontes primárias necessárias à revisão externa. HTMLs SEC preservam seus dados/tabelas; recursos de estilo externos não são necessários para a análise dos valores.

Links dos relatórios ativos foram conferidos em `FECHAMENTO_LINKS.json`. Links de entrega para o próprio ZIP e seu hash externo são exceções explícitas; arquivos arquivados conservam seu contexto histórico. O pacote não promete repetir toda a coleta histórica da CVM nem reconstruir documentos não preservados.
'''
    generated={'README_AUDITORIA.md':readme.encode('utf-8'),'VERIFICAR_PACOTE.py':VERIFY_SOURCE.encode('utf-8'),
               'EXECUTAR_TESTES_PORTATEIS.py':TEST_RUNNER.encode('utf-8'),
               'IDENTIFICACAO_RUNS.json':json_bytes({'before':before,'after':after}),
               'ARQUIVOS_BRUTOS_INCLUIDOS.json':json_bytes(raw_inventory),
               'ARQUIVOS_BRUTOS_OMITIDOS.json':json_bytes(omitted),'FECHAMENTO_LINKS.json':json_bytes(closure),
               'MAPA_CAMINHOS_ORIGINAIS.json':json_bytes({'original_root':str(ROOT),'files':{str(p.resolve()):n for n,p in sorted(files.items())}})}
    manifest={'format_version':1,'created_at_utc':now(),'before':before,'after':after,'files':{}}
    temporary=DEST.with_suffix('.zip.partial')
    try:
        with zipfile.ZipFile(temporary,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as archive:
            for name in sorted(set(files)|set(generated)):
                if not safe_name(name):raise ValueError('Caminho não portátil: '+name)
                data=generated[name] if name in generated else files[name].read_bytes()
                archive.writestr(name,data)
                manifest['files'][name]={'sha256':sha_bytes(data),'bytes':len(data),'kind':'generated_package_metadata' if name in generated else 'original_workspace_bytes'}
            archive.writestr(MANIFEST,json_bytes(manifest))
        checked=verify_archive(temporary)
        temporary.replace(DEST)
    except BaseException:
        temporary.unlink(missing_ok=True);raise
    checked.update(checked_at=now(),archive=DEST.name,zip_bytes=DEST.stat().st_size,zip_sha256=file_sha(DEST),
                   before=before,after=after,local_links_checked=len(closure['checked']),intentional_external_links=len(closure['intentional_external_delivery_links']),
                   original_files_modified=False,raw_archives_omitted=len(omitted))
    checked['external_inputs_verified']=len(selected_inputs)
    checked['raw_archives_included']=len(raw_inventory)
    checked['raw_archives_bytes']=sum(r['bytes'] for r in raw_inventory)
    with zipfile.ZipFile(DEST) as archive:
        groups={}
        for entry in archive.infolist():
            name=entry.filename
            group=next((prefix for prefix in ['docs/evidencias/etapa6/latest','docs/evidencias/etapa5/historical','data/raw','data/runs'] if name.startswith(prefix+'/')),'demais_arquivos')
            total=groups.setdefault(group,{'files':0,'uncompressed_bytes':0,'compressed_bytes':0})
            total['files']+=1;total['uncompressed_bytes']+=entry.file_size;total['compressed_bytes']+=entry.compress_size
        checked['size_breakdown']=groups
    (OUT/'package_checked.json').write_bytes(json_bytes(checked))
    print(json.dumps(checked,ensure_ascii=True,indent=2))
    return checked


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify',type=Path,help='Somente verificar um ZIP existente; não gerar pacote')
    args=parser.parse_args()
    if args.verify:print(json.dumps(verify_archive(args.verify),indent=2))
    else:build()
