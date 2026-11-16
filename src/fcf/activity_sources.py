"""Fontes oficiais atuais de cadastro/suspensão, independentes de DFP e preços.

Cada resposta é preservada por conteúdo. Falha ou HTML incompleto mantém a
última observação comprovada e nunca transforma ausência em reativação.
"""
from __future__ import annotations

import csv
import hashlib
import io
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from html.parser import HTMLParser
from pathlib import Path

import httpx

from .normalization import text
from .storage import ROOT, digest, now, read_json, write_json

REGISTRY_URL = 'https://dados.cvm.gov.br/dados/CIA_ABERTA/CAD/DADOS/cad_cia_aberta.csv'
SUSPENSIONS_URL = 'https://sistemas.cvm.gov.br/asp/cvmwww/ciasabertas/suspensas.asp?tipo=abertas'
POLICY = 'official-current-activity-sources-v1'


def _decode(raw):
    try:
        return raw.decode('utf-8-sig')
    except UnicodeDecodeError:
        return raw.decode('latin-1')


def parse_registry_csv(raw):
    """Preserva os campos CVM; exige identidade e datas sem inferir pelo nome."""
    reader = csv.DictReader(io.StringIO(_decode(raw)), delimiter=';')
    required = {'CNPJ_CIA', 'DENOM_SOCIAL', 'CD_CVM', 'SIT', 'DT_INI_SIT', 'DT_CANCEL', 'DT_REG'}
    if not required.issubset(reader.fieldnames or []):
        raise ValueError('cadastro_cvm_cabecalho_invalido')
    records = []
    for row in reader:
        if None in row or any(value is None for value in row.values()):
            raise ValueError('cadastro_cvm_linha_incompleta')
        cid = re.sub(r'\D', '', row['CNPJ_CIA'])
        if len(cid) != 14 or not re.fullmatch(r'\d{1,6}', row['CD_CVM'].strip()) or not row['SIT'].strip():
            raise ValueError('cadastro_cvm_identidade_invalida')
        for key in ('DT_INI_SIT', 'DT_CANCEL', 'DT_REG'):
            if row[key]:
                try:
                    if date.fromisoformat(row[key]).isoformat() != row[key]:
                        raise ValueError()
                except ValueError as exc:
                    raise ValueError('cadastro_cvm_data_invalida') from exc
        records.append(dict(row))
    if not records:
        raise ValueError('cadastro_cvm_vazio_nao_comprova_situacao')
    return records


class _TableReader(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rows = []
        self.row = None
        self.cell = None
        self.content = []
        self.ignored = 0

    def handle_starttag(self, tag, attrs):
        if tag in {'script', 'style'}:
            self.ignored += 1
        if tag == 'tr':
            if self.row:
                self.rows.append(self.row)
            self.row = []
        elif tag in {'td', 'th'}:
            if self.row is None:
                self.row = []
            self.cell = []

    def handle_endtag(self, tag):
        if tag in {'script', 'style'}:
            self.ignored = max(0, self.ignored - 1)
        if tag in {'td', 'th'} and self.cell is not None:
            self.row.append(' '.join(' '.join(self.cell).split()))
            self.cell = None
        elif tag == 'tr' and self.row is not None:
            self.rows.append(self.row)
            self.row = None

    def handle_data(self, data):
        if self.ignored:
            return
        self.content.append(data)
        if self.cell is not None:
            self.cell.append(data)


def parse_suspensions_html(raw):
    """Valida a tabela, TOTAL e posição portuguesa; zero ambíguo é falha."""
    parser = _TableReader()
    parser.feed(_decode(raw))
    normalized = text(' '.join(parser.content))
    if not re.search(r'SUSPENSAO\s+DE\s+REGISTRO', normalized):
        raise ValueError('suspensoes_cvm_titulo_ausente')
    total = re.findall(r'\bTOTAL\s+(\d+)\s+EMPRESAS?\b', normalized)
    if len(set(total)) != 1 or not total or int(total[0]) == 0:
        raise ValueError('suspensoes_cvm_total_ausente_ou_vazio_ambiguo')
    months = {'JANEIRO': 1, 'FEVEREIRO': 2, 'MARCO': 3, 'ABRIL': 4, 'MAIO': 5,
              'JUNHO': 6, 'JULHO': 7, 'AGOSTO': 8, 'SETEMBRO': 9, 'OUTUBRO': 10,
              'NOVEMBRO': 11, 'DEZEMBRO': 12}
    position = re.search(r'POSICAO\s+EM\s*:\s*(?:[A-Z -]+,\s*)?(\d{1,2})\s+DE\s+([A-Z]+)\s+DE\s+(\d{4})', normalized)
    try:
        position_date = date(int(position[3]), months[position[2]], int(position[1])).isoformat()
    except (TypeError, ValueError, KeyError) as exc:
        raise ValueError('suspensoes_cvm_posicao_invalida') from exc
    header = any(len(r) >= 3 and re.sub(r'\W', '', text(r[0])) == 'CNPJ'
                 and 'DENOMINACAO' in text(r[1]) and 'INICIO' in text(r[2]) for r in parser.rows)
    if not header:
        raise ValueError('suspensoes_cvm_cabecalho_ausente')
    records = []
    for row in parser.rows:
        if not row or not re.fullmatch(r'\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}|\d{14}', row[0].strip()):
            continue
        if len(row) != 3 or not row[1].strip():
            raise ValueError('suspensoes_cvm_linha_incompleta')
        try:
            day, month, year = map(int, row[2].strip().split('/'))
            effective = date(year, month, day).isoformat()
        except (ValueError, TypeError) as exc:
            raise ValueError('suspensoes_cvm_data_invalida') from exc
        if effective > position_date:
            raise ValueError('suspensoes_cvm_efeito_apos_posicao')
        records.append({'cnpj': re.sub(r'\D', '', row[0]), 'name': row[1].strip(), 'effective_date': effective})
    if len(records) != int(total[0]) or len({r['cnpj'] for r in records}) != len(records):
        raise ValueError('suspensoes_cvm_total_divergente_ou_cnpj_repetido')
    return {'records': records, 'position_date': position_date,
            'reason': 'Registro suspenso por atraso superior a doze meses na prestação de informações à CVM; negociação vedada conforme a fonte.'}


def _relative(path, root):
    return path.relative_to(root).as_posix()


def _store_bytes(folder, kind, raw, suffix):
    sha = hashlib.sha256(raw).hexdigest()
    path = folder / 'sources' / kind / (sha + suffix)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if digest(path) != sha:
            raise ValueError('fonte_imutavel_hash_divergente')
    else:
        # Conteúdo já existente nunca é substituído.
        with path.open('xb') as stream:
            stream.write(raw)
    return path, sha


def _confirmed_cache(component, kind, root):
    if not component or not component.get('source'):
        return None
    source = component['source']
    path = Path(source['file'])
    if not path.is_absolute():
        path = root / path
    if not path.exists() or digest(path) != source['sha256']:
        raise ValueError(kind + '_cache_fonte_ausente_ou_hash_divergente')
    parsed = {'records': parse_registry_csv(path.read_bytes())} if kind == 'registry' else parse_suspensions_html(path.read_bytes())
    return {**component, **parsed, 'source': dict(source)}


def refresh_activity_sources(refresh=True, network_allowed=True, root=ROOT, cfg=None):
    """Obtém fontes independentes e conserva confirmações por fonte em falhas.

    `cfg.activity_sources` aceita timeout_seconds e URLs para ambientes de teste.
    `source_state.json` guarda somente componentes confirmados; cada tentativa tem
    snapshot próprio, com erros e a indicação explícita de atualização pendente.
    Ausência na lista de suspensas jamais é classificada aqui como reativação.
    """
    root = Path(root)
    folder = root / 'data/activity'
    folder.mkdir(parents=True, exist_ok=True)
    checked = now()
    options = (cfg or {}).get('activity_sources', cfg or {})
    errors = []
    try:
        previous = read_json(folder / 'source_state.json', {})
    except (ValueError, OSError) as exc:
        previous = {}
        errors.append({'source': 'source_state', 'stage': 'cache', 'error': str(exc), 'checked_at': checked})
    confirmed = {}
    for kind in ('registry', 'suspensions'):
        try:
            cached = _confirmed_cache(previous.get(kind), kind, root)
            if cached:
                confirmed[kind] = cached
        except Exception as exc:
            errors.append({'source': kind, 'stage': 'cache', 'error': str(exc), 'checked_at': checked})
    urls = {'registry': options.get('registry_url', REGISTRY_URL),
            'suspensions': options.get('suspensions_url', SUSPENSIONS_URL)}
    attempts = {}

    def collect(kind):
        result = {'kind': kind, 'attempts': []}
        candidates = [urls[kind]]
        # O servidor legado pode encerrar HTTPS direto mas redirecionar HTTP
        # para o mesmo HTTPS. TLS continua validado na rota redirecionada.
        if kind == 'suspensions' and urls[kind] == SUSPENSIONS_URL:
            candidates.append(SUSPENSIONS_URL.replace('https://', 'http://', 1))
        for url in candidates:
            attempt = {'url': url, 'checked_at': checked}
            try:
                response = httpx.get(url, follow_redirects=True, timeout=options.get('timeout_seconds', 30),
                                     headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'text/csv,text/html,*/*'})
                path, sha = _store_bytes(folder, kind, response.content, '.csv' if kind == 'registry' else '.html')
                source = {'url': urls[kind], 'requested_url': url, 'final_url': str(response.url),
                          'file': _relative(path, root), 'sha256': sha, 'bytes': len(response.content),
                          'retrieved_at': now(), 'checked_at': checked, 'http_status': response.status_code,
                          'content_type': response.headers.get('content-type'), 'etag': response.headers.get('etag'),
                          'last_modified': response.headers.get('last-modified')}
                attempt.update(source)
                response.raise_for_status()
                parsed = {'records': parse_registry_csv(response.content)} if kind == 'registry' else parse_suspensions_html(response.content)
                if kind == 'suspensions' and parsed['position_date'] > checked[:10]:
                    raise ValueError('suspensoes_cvm_posicao_futura')
                result['confirmed'] = {**parsed, 'source': source}
                result['attempts'].append(attempt)
                return result
            except Exception as exc:
                attempt['error'] = str(exc)
                result['attempts'].append(attempt)
        return result

    if refresh and network_allowed:
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(collect, ('registry', 'suspensions')))
        for result in results:
            kind = result['kind']
            attempts[kind] = result['attempts']
            if result.get('confirmed'):
                confirmed[kind] = result['confirmed']
            else:
                errors.append({'source': kind, 'stage': 'refresh', 'error': 'coleta_oficial_nao_confirmada',
                               'attempts': result['attempts'], 'checked_at': checked})
    elif refresh:
        errors.extend({'source': kind, 'stage': 'refresh', 'error': 'rede_nao_autorizada', 'checked_at': checked}
                      for kind in ('registry', 'suspensions'))
    result = {'policy': POLICY, 'checked_at': checked, 'errors': errors, 'attempts': attempts,
              'absence_is_not_reactivation': True}
    for kind in ('registry', 'suspensions'):
        component = confirmed.get(kind)
        succeeded = bool(attempts.get(kind) and not attempts[kind][-1].get('error'))
        result[kind] = {**(component or {'records': [], 'source': None}),
                        'status': 'confirmed' if succeeded else 'cached' if component and not refresh else 'stale' if component else 'unavailable',
                        'update_pending': bool((refresh and not succeeded) or not component),
                        'checked_at': checked}
    success_count = sum(result[k]['status'] == 'confirmed' for k in ('registry', 'suspensions'))
    result['status'] = ('updated' if success_count == 2 else 'partial' if success_count
                        else 'cached' if not refresh and len(confirmed) == 2
                        else 'stale' if confirmed else 'unavailable')
    result['update_pending'] = any(result[k]['update_pending'] for k in ('registry', 'suspensions'))
    if confirmed:
        write_json(folder / 'source_state.json', {'policy': POLICY, 'last_checked_at': checked, **confirmed})
    # Tentativas são imutáveis, inclusive quando nenhuma fonte respondeu.
    snapshot = folder / 'snapshots' / (re.sub(r'[^0-9A-Za-z]', '', checked) + '.json')
    if snapshot.exists():
        snapshot = snapshot.with_name(snapshot.stem + '_' + hashlib.sha256(str(result).encode()).hexdigest()[:12] + '.json')
    if snapshot.exists():
        raise ValueError('snapshot_atividade_ja_existe')
    write_json(snapshot, result)
    result['snapshot'] = _relative(snapshot, root)
    result['snapshot_sha256'] = digest(snapshot)
    return result
