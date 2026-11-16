"""Revisão externa compacta da política de zero declarado, sem alterar fontes.

Executar somente após docs/evidencias/etapa6_zero/revision.json e runs finais.
Os binários omitidos recebem inventário com SHA real e URLs já registradas.
"""
from __future__ import annotations
import argparse
from collections import defaultdict
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path,PurePosixPath
import re
import time
from urllib.parse import unquote
import zipfile

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/evidencias/etapa6_zero'
DEST=ROOT/'AUDITORIA_ETAPA6_COMPACTA.zip'
MANIFEST='MANIFESTO_SHA256.json'
OMITTED='INVENTARIO_FONTES_OMITIDAS.json'
BLOCKED={'.venv','.git','.aws','.codex','.agents','__pycache__','library_cache','cookie_cache','cookies'}
TEXT={'.py','.json','.csv','.tsv','.txt','.md','.html','.js','.css','.toml','.ipynb'}
BINARY={'.pdf','.zip','.bin','.gz','.xlsx','.xls','.sqlite','.sqlite3','.db','.pyc','.pyo'}
MAX_TEXT=64*1024*1024
MAX_IMAGE=2*1024*1024
TOP_DOCS=['README.md','docs/RESULTADOS.md','docs/VALIDACAO.md','docs/MEMORIAS_REAIS.md','docs/FONTES.md','docs/ALINHAMENTO_TCC.md']


def now():return datetime.now(timezone.utc).isoformat()
def encode(value):return json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False).encode('utf-8')
def load(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def sha(data):return hashlib.sha256(data).hexdigest()
def file_sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()


def safe_name(name):
    p=PurePosixPath(name)
    return bool(name and '\\' not in name and not p.is_absolute() and '..' not in p.parts
                and not any(':' in part for part in p.parts) and not set(x.lower() for x in p.parts)&BLOCKED)


def public_file(path):
    try:
        relative=path.resolve().relative_to(ROOT.resolve())
        if not safe_name(relative.as_posix()) or path.is_symlink() or not path.is_file():return False
    except (OSError,RuntimeError,ValueError):return False
    if path.name.lower().startswith('.env') or path.name.lower() in {'credentials.json','secrets.json','cookies.json','cookiejar'}:return False
    return path.suffix.lower() not in {'.pyc','.pyo','.sqlite','.sqlite3','.db'}


def compact_file(path):
    if not public_file(path) or path in {DEST,DEST.with_suffix('.zip.partial')}:return False
    relative=path.relative_to(ROOT).as_posix()
    if relative.startswith('data/raw/') or path.suffix.lower() in BINARY:return False
    if path.name.startswith('package_checked'):return False
    suffix=path.suffix.lower();size=path.stat().st_size
    return suffix in TEXT and size<=MAX_TEXT or suffix in {'.png','.jpg','.jpeg','.svg'} and size<=MAX_IMAGE


def tree(files,folder):
    if folder.exists():files.update({p.relative_to(ROOT).as_posix():p for p in folder.rglob('*') if compact_file(p)})


def run_ids(value):
    if not isinstance(value,dict):raise ValueError('before/after precisa mapear cenários a IDs')
    result={}
    for scenario in ['current','latest']:
        item=value.get(scenario)
        identifier=item.get('id') or item.get('run_id') if isinstance(item,dict) else item
        if not isinstance(identifier,str) or not re.fullmatch(r'\d{8}T\d{6}_[a-zA-Z0-9]+',identifier):
            raise ValueError(f'ID de execução ausente/inválido: {scenario}')
        result[scenario]=identifier
    return result


def source_url_index(source_files):
    """Associa caminhos a URLs existentes; não cria endpoint por convenção."""
    names=defaultdict(list)
    for path in source_files:names[path.name].append(path)
    result=defaultdict(lambda:{'urls':set(),'manifests':set()})
    def local_paths(raw,base):
        if not isinstance(raw,str) or raw.startswith(('http://','https://')):return []
        p=Path(raw.replace('\\','/'))
        candidates=[p] if p.is_absolute() else [base/p,ROOT/p,ROOT/'data/raw'/p]
        found=[]
        for candidate in candidates:
            if public_file(candidate):
                rel=candidate.resolve().relative_to(ROOT.resolve()).as_posix()
                if rel not in found:found.append(rel)
        if not found and len(names.get(p.name,[]))==1:found=[names[p.name][0].relative_to(ROOT).as_posix()]
        return found
    def own_urls(obj):
        urls={v for v in obj.values() if isinstance(v,str) and v.startswith(('http://','https://'))}
        for key in ['source','origin','source_document']:
            nested=obj.get(key)
            if isinstance(nested,dict):urls.update(v for v in nested.values() if isinstance(v,str) and v.startswith(('http://','https://')))
        return urls
    def visit(obj,base,label):
        if isinstance(obj,dict):
            urls=own_urls(obj)
            if urls:
                for key in ['path','file','filename','archive','snapshot','source_snapshot','export','local_path','source_file','native_zip']:
                    for rel in local_paths(obj.get(key),base):
                        result[rel]['urls'].update(urls);result[rel]['manifests'].add(label)
            for value in obj.values():
                if isinstance(value,(dict,list)):visit(value,base,label)
        elif isinstance(obj,list):
            for value in obj:visit(value,base,label)
    manifests=[]
    for folder in [ROOT/'docs/evidencias',ROOT/'data/market',ROOT/'data/collections',ROOT/'data/manifests']:
        if folder.exists():
            manifests.extend(p for p in folder.rglob('*.json') if public_file(p)
                             and re.search(r'manifest|sources?|downloads?|registered|findings|bundle|external_inputs',p.name,re.I)
                             and p.stat().st_size<=MAX_TEXT)
    for path in sorted(set(manifests)):
        try:visit(load(path),path.parent,path.relative_to(ROOT).as_posix())
        except (ValueError,UnicodeError):continue
    # O pacote integral já contém inventário explícito dos 17 ZIPs originais.
    full=ROOT/'AUDITORIA_ETAPA6.zip'
    if full.exists():
        with zipfile.ZipFile(full) as archive:
            key='ARQUIVOS_BRUTOS_INCLUIDOS.json'
            if key in archive.namelist():visit(json.loads(archive.read(key)),ROOT,'AUDITORIA_ETAPA6.zip!'+key)
    return result


def verify_archive(path):
    with zipfile.ZipFile(path) as archive:
        names=archive.namelist()
        if len(names)!=len(set(names)) or any(not safe_name(n) for n in names):raise ValueError('Entradas duplicadas ou caminhos inseguros')
        bad=archive.testzip()
        if bad:raise ValueError('CRC inválido: '+bad)
        manifest=json.loads(archive.read(MANIFEST))
        if set(names)!=set(manifest['files'])|{MANIFEST}:raise ValueError('Manifesto e entradas não coincidem')
        for name,entry in manifest['files'].items():
            data=archive.read(name)
            if len(data)!=entry['bytes'] or sha(data)!=entry['sha256']:raise ValueError('SHA/tamanho inválido: '+name)
        return {'files':len(names),'zip_crc_verified':True,'all_file_hashes_verified':True,'safe_posix_paths':True,
                'uncompressed_bytes':sum(i.file_size for i in archive.infolist()),'manifest_sha256':sha(archive.read(MANIFEST))}


VERIFY_SOURCE='''"""Verificação independente com a biblioteca padrão, sem rede."""
import hashlib,json,sys,zipfile
from pathlib import Path,PurePosixPath
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('AUDITORIA_ETAPA6_COMPACTA.zip')
with zipfile.ZipFile(p) as z:
 names=z.namelist();assert len(names)==len(set(names))
 assert all(not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts and '\\\\' not in n for n in names)
 assert z.testzip() is None
 m=json.loads(z.read('MANIFESTO_SHA256.json'));assert set(names)==set(m['files'])|{'MANIFESTO_SHA256.json'}
 for n,e in m['files'].items():
  data=z.read(n);assert len(data)==e['bytes'] and hashlib.sha256(data).hexdigest()==e['sha256'],n
print('OK:',len(names),'arquivos íntegros; CRC e SHA-256 conferidos')
'''


def build():
    started=now();clock=time.monotonic();revision=load(OUT/'revision.json')
    before=run_ids(revision['before']);after=run_ids(revision['after'])
    assert after=={s:load(ROOT/f'data/latest_{s}.json')['id'] for s in after},'revision.json não corresponde aos pointers finais'
    files={}
    for folder in ['src','tests','web','config']:tree(files,ROOT/folder)
    for path in (ROOT/'scripts').glob('*.py'):
        if 'zero' in path.name or path.name in {'package_stage6_compact.py','report_results.py','report_stage6.py','export_stage6_inputs.py','verify_stage6_artifacts.py','validate_stage6_browser.py'}:
            if compact_file(path):files[path.relative_to(ROOT).as_posix()]=path
    for name in TOP_DOCS+['requirements.txt','pyproject.toml']:
        path=ROOT/name
        if compact_file(path):files[name]=path
    tree(files,OUT)
    prior=ROOT/'docs/evidencias/etapa6'
    for path in prior.iterdir():
        if compact_file(path):files[path.relative_to(ROOT).as_posix()]=path
    tree(files,prior/'external_inputs')
    for runs in [before,after]:
        for identifier in runs.values():tree(files,ROOT/'data/runs'/identifier)
    for scenario in after:files[f'data/latest_{scenario}.json']=ROOT/f'data/latest_{scenario}.json'
    bundle=ROOT/'data/market/bundle.json'
    if compact_file(bundle):files[bundle.relative_to(ROOT).as_posix()]=bundle
    # Arquivos pequenos diretamente referenciados nos relatórios ativos também entram.
    links=[];external_links=[]
    for name in TOP_DOCS:
        for target in re.findall(r'\]\(([^)]+)\)',(ROOT/name).read_text(encoding='utf-8')):
            raw=unquote(target.strip('<>').split('#')[0])
            if not raw or re.match(r'^[a-zA-Z]+://',raw) or raw.startswith('mailto:'):continue
            path=((ROOT/name).parent/re.sub(r':\d+$','',raw)).resolve()
            try:relative=path.relative_to(ROOT.resolve()).as_posix()
            except ValueError:external_links.append({'document':name,'target':raw,'reason':'fora do workspace'});continue
            if path.is_dir() and any(n.startswith(relative.rstrip('/')+'/') for n in files):
                links.append({'document':name,'target':relative,'directory':True});continue
            if relative not in files and compact_file(path):files[relative]=path
            if relative in files:links.append({'document':name,'target':relative})
            else:external_links.append({'document':name,'target':relative,'reason':'fonte/pacote omitido do compacto; consultar inventário'})
    sources=set()
    for folder in ['docs/evidencias','data/raw','data/yfinance/snapshots','data/yfinance/responses','data/market/identity_snapshots']:
        base=ROOT/folder
        if base.exists():sources.update(p for p in base.rglob('*') if public_file(p))
    for path in ROOT.glob('AUDITORIA_*.zip'):
        if path!=DEST:sources.add(path)
    for path in ROOT.glob('*.pdf'):sources.add(path)
    # Metadados gerados de empacotamento são externos e nunca entram no próprio inventário.
    sources={p for p in sources if not p.name.startswith('package_checked') and p!=DEST}
    urls=source_url_index(sources)
    omitted=[]
    for path in sorted(sources):
        relative=path.relative_to(ROOT).as_posix()
        if relative in files:continue
        info=urls.get(relative,{})
        reason='data/raw excluído do pacote compacto' if relative.startswith('data/raw/') else 'binário/download primário omitido' if path.suffix.lower() in BINARY else 'fora do escopo compacto da revisão'
        omitted.append({'path':relative,'bytes':path.stat().st_size,'sha256':file_sha(path),
                        'urls':sorted(info.get('urls',[])),'url_evidence':sorted(info.get('manifests',[])),
                        'url_status':'registered' if info.get('urls') else 'not_registered_in_available_manifests','reason':reason})
    inventory={'created_at':started,'scope':'Fontes presentes no workspace e omitidas; nenhuma URL foi criada por inferência.',
               'files':omitted,'file_count':len(omitted),'bytes':sum(e['bytes'] for e in omitted),
               'with_registered_urls':sum(bool(e['urls']) for e in omitted)}
    synthetic_links=''
    if all((OUT/name).exists() for name in ['package_synthetic_tests.txt','package_synthetic_tests.json']):
        synthetic_links='[Testes sintéticos executados em extração temporária independente](docs/evidencias/etapa6_zero/package_synthetic_tests.txt) e [resultado estruturado](docs/evidencias/etapa6_zero/package_synthetic_tests.json). Foram testados somente os dois módulos novos; a suíte integral permanece documentada em VALIDACAO.'
    readme=f'''# Auditoria compacta — revisão de zero declarado

Pacote de revisão externa criado em {started}. Não substitui o arquivo integral `AUDITORIA_ETAPA6.zip` nem uma coleta nova. Abra [RESULTADOS](docs/RESULTADOS.md), [VALIDACAO](docs/VALIDACAO.md) e [MEMORIAS_REAIS](docs/MEMORIAS_REAIS.md).

Antes: {json.dumps(before,ensure_ascii=False)}. Depois: {json.dumps(after,ensure_ascii=False)}. O registro integral da revisão está em [revision.json](docs/evidencias/etapa6_zero/revision.json).

Incluídos: código, testes, interface, relatórios, matrizes, memórias, evidências textuais da revisão, metadados da etapa 6, snapshots estruturados dos runs e CSVs anuais extraídos em `docs/evidencias/etapa6_zero/external_inputs` e `docs/evidencias/etapa6/external_inputs`. Não foram alterados ou apagados arquivos do projeto.

Excluídos do ZIP compacto: PDFs, ZIPs nativos, grandes downloads brutos, `data/raw`, arquivos de auditoria integrais, ambientes virtuais, caches de autenticação/biblioteca e credenciais. Os arquivos excluídos permanecem no workspace. Fontes omitidas possuem caminho, tamanho e SHA-256 real no [inventário](INVENTARIO_FONTES_OMITIDAS.json). URLs aparecem somente quando estavam registradas em manifests/bundles existentes; `not_registered_in_available_manifests` significa que nenhuma URL foi inventada para completar a lista.

Execute `python VERIFICAR_COMPACTO.py caminho/AUDITORIA_ETAPA6_COMPACTA.zip` com a biblioteca padrão para conferir CRC e todos os hashes. O manifesto interno não inclui o hash de si mesmo. O SHA-256 do ZIP e uma cópia do inventário ficam externamente em `docs/evidencias/etapa6_zero/package_checked_compact*.json`, evitando referência circular.

O compacto permite inspecionar regras, contas originais extraídas, diferenças e memórias. Testes dependentes dos grandes arquivos omitidos exigem restaurar essas fontes e verificar seus hashes; a suíte integral e seus resultados estão documentados em VALIDACAO. Não se promete replay integral offline apenas com este ZIP. Caminhos absolutos eventualmente preservados dentro dos JSONs são proveniência original; as entradas do ZIP são relativas e POSIX.

{synthetic_links}

O fechamento dos links dos relatórios está em `LINKS_REVISAO.json`: referências a fontes e pacotes binários excluídos são explícitas e podem ser localizadas pelo inventário. Arquivos históricos conservam seu contexto original.
'''
    generated={'README_AUDITORIA_COMPACTA.md':readme.encode('utf-8'),'VERIFICAR_COMPACTO.py':VERIFY_SOURCE.encode('utf-8'),
               OMITTED:encode(inventory),'IDENTIFICACAO_REVISAO.json':encode({'before':before,'after':after,'revision':revision}),
               'LINKS_REVISAO.json':encode({'included':links,'omitted_or_external':external_links})}
    manifest={'version':1,'created_at':started,'before':before,'after':after,'files':{}}
    temporary=DEST.with_suffix('.zip.partial')
    try:
        with zipfile.ZipFile(temporary,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9,allowZip64=True) as archive:
            for name in sorted(set(files)|set(generated)):
                if not safe_name(name):raise ValueError('Caminho inseguro: '+name)
                data=generated[name] if name in generated else files[name].read_bytes()
                archive.writestr(name,data);manifest['files'][name]={'sha256':sha(data),'bytes':len(data)}
            archive.writestr(MANIFEST,encode(manifest))
        checked=verify_archive(temporary);temporary.replace(DEST)
    except BaseException:
        temporary.unlink(missing_ok=True);raise
    checked.update(started_at=started,finished_at=now(),seconds=round(time.monotonic()-clock,3),archive=DEST.name,
                   zip_bytes=DEST.stat().st_size,zip_sha256=file_sha(DEST),before=before,after=after,
                   sources_omitted=len(omitted),source_bytes_omitted=inventory['bytes'],sources_with_registered_urls=inventory['with_registered_urls'],
                   local_links_included=len(links),links_to_omitted_or_external_sources=len(external_links),project_files_deleted_or_modified=False)
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'package_checked_compact_sources.json').write_bytes(encode(inventory))
    (OUT/'package_checked_compact.json').write_bytes(encode(checked))
    print(json.dumps(checked,ensure_ascii=True,indent=2))
    return checked


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify',type=Path,help='Somente verificar ZIP existente; não empacotar')
    args=parser.parse_args()
    if args.verify:print(json.dumps(verify_archive(args.verify),indent=2))
    else:build()
