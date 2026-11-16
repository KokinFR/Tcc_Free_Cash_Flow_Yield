"""FCA: sintaxe documental, migração de parser e atualização controlada."""
import csv
import copy
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import httpx

from fcf.market_batch import collect_identities, assets_at
from fcf.storage import read_json, write_json


def synthetic_fca(year=2026, ticker='B3SA3'):
    general_fields = ['CNPJ_Companhia', 'Data_Referencia', 'Versao', 'ID_Documento', 'Codigo_CVM',
                      'Situacao_Registro_CVM', 'Data_Situacao_Registro_CVM']
    security_fields = ['CNPJ_Companhia', 'Data_Referencia', 'Versao', 'ID_Documento', 'Valor_Mobiliario',
                       'Sigla_Classe_Acao_Preferencial', 'Codigo_Negociacao', 'Composicao_BDR_Unit',
                       'Mercado', 'Sigla_Entidade_Administradora', 'Data_Inicio_Negociacao', 'Data_Fim_Negociacao']
    cases = [(ticker, 'Ações Ordinárias', ''), ('tgma3', 'Ações Preferenciais', 'PNB'),
             ('CTRL4', 'Ações Ordinárias', ''), ('N/A', 'Ações Ordinárias', ''),
             ('ADR', 'Ações Ordinárias', ''), ('12345', 'Ações Ordinárias', ''),
             ('AB$D3', 'Ações Ordinárias', ''), ('UNIT11', 'Units', ''), ('', 'Ações Ordinárias', '')]
    general, securities = [], []
    for i, (code, kind, cls) in enumerate(cases, 1):
        identity = {'CNPJ_Companhia': f'12345678{i:06d}', 'Data_Referencia': f'{year}-01-01',
                    'Versao': '2', 'ID_Documento': str(1000 + i)}
        general.append({**identity, 'Codigo_CVM': f'{i:06d}', 'Situacao_Registro_CVM': 'Ativo',
                        'Data_Situacao_Registro_CVM': '2020-01-01'})
        securities.append({**identity, 'Valor_Mobiliario': kind, 'Sigla_Classe_Acao_Preferencial': cls,
                           'Codigo_Negociacao': code, 'Composicao_BDR_Unit': '', 'Mercado': 'Bolsa',
                           'Sigla_Entidade_Administradora': 'B3', 'Data_Inicio_Negociacao': '2020-06-01',
                           'Data_Fim_Negociacao': ''})
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w') as archive:
        for section, fields, records in [('geral', general_fields, general), ('valor_mobiliario', security_fields, securities)]:
            stream = io.StringIO(newline='')
            writer = csv.DictWriter(stream, fields, delimiter=';')
            writer.writeheader(); writer.writerows(records)
            archive.writestr(f'fca_cia_aberta_{section}_{year}.csv', stream.getvalue().encode('latin-1'))
    return buffer.getvalue()


class IdentityParserTests(unittest.TestCase):
    def test_real_collection_admits_documented_alphanumeric_and_lowercase_tickers(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); archive = root/'fca.zip'; archive.write_bytes(synthetic_fca())
            collect_identities(2026, root/'market', archive)
            bundle = read_json(root/'market/bundle.json')
            by_ticker = {a['ticker']: a for a in bundle['assets']}
            self.assertEqual(set(by_ticker), {'B3SA3', 'TGMA3', 'CTRL4'})
            self.assertEqual(by_ticker['TGMA3']['ticker_original'], 'tgma3')
            self.assertEqual((by_ticker['TGMA3']['kind'], by_ticker['TGMA3']['class_id']), ('PN', 'PNB'))
            self.assertEqual(by_ticker['CTRL4']['kind'], 'ON')  # espécie vem da fonte, não de "4"
            self.assertEqual(by_ticker['B3SA3']['source_reference'], '2026-01-01')
            self.assertEqual(by_ticker['B3SA3']['source_version'], '2')
            self.assertEqual(by_ticker['B3SA3']['source_trading_from'], '2020-06-01')
            self.assertEqual(by_ticker['B3SA3']['valid_from'], '2026-01-01')
            excluded = read_json(root/'market/excluded_instruments_2026.json')
            self.assertEqual({a['ticker_original'] for a in excluded}, {'N/A', 'ADR', '12345', 'AB$D3', 'UNIT11', ''})
            bad = next(r for r in bundle['issuer_coverage']['2026'] if r['document_id'] == '1004')
            self.assertEqual(bad['status'], 'equity_declared')
            self.assertFalse(bad['equity_identity_resolved'])
            self.assertEqual(bad['parser_rejections'][0]['reason'], 'invalid_ticker_syntax')
            self.assertTrue((root/'market/identity_snapshots'/f"{bundle['manifest']['identity_collection']['sha256']}.zip").exists())

    def test_reprocessing_only_replaces_managed_fca_records_and_keeps_external_evidence(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); archive = root/'fca.zip'; archive.write_bytes(synthetic_fca())
            external = {'cnpj': '99999999000199', 'cvm': '999999', 'ticker': 'DOCU3', 'class_id': 'ON', 'kind': 'ON',
                        'valid_from': '2026-01-01', 'valid_to': '2026-12-31', 'source': 'https://issuer.test/report', 'location': 'official note'}
            write_json(root/'market/bundle.json', {'assets': [external]})
            collect_identities(2026, root/'market', archive)
            once = read_json(root/'market/bundle.json')
            collect_identities(2026, root/'market', archive)
            twice = read_json(root/'market/bundle.json')
            self.assertIn(external, twice['assets'])
            self.assertEqual(once['assets'], twice['assets'])
            self.assertEqual(len(twice['assets']), 4)


class RegistryCacheTests(unittest.TestCase):
    def seed(self, root, *, policy=2, collected='2026-11-13T12:00:00+00:00'):
        import hashlib
        raw = synthetic_fca(); sha = hashlib.sha256(raw).hexdigest()
        saved = root/'identity_snapshots'/f'{sha}.zip'; saved.parent.mkdir(parents=True); saved.write_bytes(raw)
        metadata = {'year': 2026, 'sha256': sha, 'coverage_policy': policy, 'retrieved_at': collected}
        if policy == 3:
            metadata.update(parser_version='fca-identity-v3', collected_at=collected, last_checked_at=collected)
        write_json(root/'bundle.json', {'assets': [], 'issuer_coverage': {'2026': []},
                                       'manifest': {'identity_collections': {'2026': metadata}}})
        return saved

    def test_policy2_migrates_preserved_snapshot_without_network_and_keeps_collection_unknown(self):
        from fcf.market_service import ensure_identity_registry
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); snapshot = self.seed(root); original = snapshot.read_bytes()
            with patch('fcf.market_batch.httpx.get', side_effect=AssertionError('network forbidden')):
                result = ensure_identity_registry(root, [2026], allow_network=False, checked_at='2026-11-14T12:00:00+00:00')
            self.assertEqual(result['years'][0]['action'], 'reprocessed')
            metadata = read_json(root/'bundle.json')['manifest']['identity_collections']['2026']
            self.assertEqual(metadata['coverage_policy'], 3)
            self.assertEqual(metadata['parser_version'], 'fca-identity-v3')
            self.assertIsNone(metadata['collected_at'])
            self.assertEqual(metadata['legacy_retrieved_at'], '2026-11-13T12:00:00+00:00')
            self.assertEqual(metadata['parsed_at'], '2026-11-14T12:00:00+00:00')
            self.assertNotEqual(metadata['source_validity']['references'], [metadata['parsed_at']])
            self.assertEqual(snapshot.read_bytes(), original)
            self.assertEqual({a['ticker'] for a in read_json(root/'bundle.json')['assets']}, {'B3SA3', 'TGMA3', 'CTRL4'})

    def test_current_policy_reuses_fresh_registry_without_network(self):
        from fcf.market_service import ensure_identity_registry
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); self.seed(root, policy=3)
            with patch('fcf.market_batch.httpx.get', side_effect=AssertionError('network forbidden')):
                result = ensure_identity_registry(root, [2026], refresh=True, checked_at='2026-11-14T12:00:00+00:00')
            self.assertEqual(result['years'][0]['action'], 'reused')
            self.assertFalse(result['years'][0]['network_attempted'])

    def test_explicit_stale_refresh_observes_same_year_changes_and_keeps_old_snapshot(self):
        from fcf.market_service import ensure_identity_registry
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); snapshot = self.seed(root, policy=3, collected='2026-10-01T12:00:00+00:00')
            old = snapshot.read_bytes(); response = httpx.Response(200, content=synthetic_fca(ticker='NEWB3'),
                headers={'ETag': 'new-revision'}, request=httpx.Request('GET', 'https://dados.cvm.gov.br/test.zip'))
            with patch('fcf.market_batch.httpx.get', return_value=response) as get:
                result = ensure_identity_registry(root, [2026], refresh=True, max_age_days=7, checked_at='2026-11-14T12:00:00+00:00')
            self.assertEqual(get.call_count, 1)
            self.assertEqual(result['years'][0]['action'], 'refreshed')
            bundle = read_json(root/'bundle.json')
            self.assertIn('NEWB3', {a['ticker'] for a in bundle['assets']})
            self.assertNotIn('B3SA3', {a['ticker'] for a in bundle['assets']})
            self.assertEqual(snapshot.read_bytes(), old)
            metadata = bundle['manifest']['identity_collections']['2026']
            self.assertEqual(metadata['collected_at'], '2026-11-14T12:00:00+00:00')
            self.assertEqual(metadata['source_validity']['references'], ['2026-01-01'])
            self.assertEqual(len(list((root/'identity_snapshots').glob('*.zip'))), 2)

    def test_failed_refresh_preserves_registry_and_reports_failure_without_false_success(self):
        from fcf.market_service import ensure_identity_registry
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); self.seed(root, policy=3, collected='2026-10-01T12:00:00+00:00')
            original = read_json(root/'bundle.json')['manifest']['identity_collections']['2026']
            with patch('fcf.market_batch.httpx.get', side_effect=httpx.ConnectError('offline')):
                result = ensure_identity_registry(root, [2026], refresh=True, checked_at='2026-11-14T12:00:00+00:00')
            self.assertEqual(result['years'][0]['action'], 'reused')
            self.assertTrue(result['years'][0]['network_attempted'])
            self.assertEqual(result['years'][0]['refresh_status'], 'failed')
            self.assertTrue(result['errors'])
            self.assertEqual(read_json(root/'bundle.json')['manifest']['identity_collections']['2026'], original)

    def test_conditional_refresh_not_modified_updates_check_not_collection_time(self):
        from fcf.market_service import ensure_identity_registry
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); snapshot = self.seed(root, policy=3, collected='2026-10-01T12:00:00+00:00')
            b = read_json(root/'bundle.json'); b['manifest']['identity_collections']['2026']['etag'] = 'old-revision'
            write_json(root/'bundle.json', b)
            response = httpx.Response(304, request=httpx.Request('GET', 'https://dados.cvm.gov.br/test.zip'))
            with patch('fcf.market_batch.httpx.get', return_value=response) as get:
                report = ensure_identity_registry(root, [2026], refresh=True, checked_at='2026-11-14T12:00:00+00:00')
            self.assertEqual(get.call_args.kwargs['headers']['If-None-Match'], 'old-revision')
            m = read_json(root/'bundle.json')['manifest']['identity_collections']['2026']
            self.assertEqual(m['collected_at'], '2026-10-01T12:00:00+00:00')
            self.assertEqual(m['last_checked_at'], '2026-11-14T12:00:00+00:00')
            self.assertEqual(report['years'][0]['action'], 'reused')
            self.assertEqual(report['years'][0]['refresh_status'], 'not_modified')
            self.assertFalse(report['years'][0]['source_changed'])
            self.assertEqual(len(list(snapshot.parent.glob('*.zip'))), 1)

    def test_corrupted_snapshot_cannot_be_migrated_under_old_hash(self):
        from fcf.market_service import ensure_identity_registry
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); snapshot = self.seed(root)
            snapshot.write_bytes(synthetic_fca(ticker='FAKE3'))
            report = ensure_identity_registry(root, [2026], allow_network=False, checked_at='2026-11-14T12:00:00+00:00')
            self.assertFalse(report['years'][0]['available'])
            self.assertEqual(report['years'][0]['action'], 'unavailable')
            self.assertEqual(report['errors'][0]['error'], 'fca_snapshot_hash_mismatch')
            self.assertEqual(read_json(root/'bundle.json')['assets'], [])

    def test_public_quote_update_migrates_old_policy_and_declares_registry_action(self):
        from fcf.market_service import collect_yfinance
        class Provider:
            version = 'synthetic'; rate_limited = False
            stats = dict(network_queries=0, cache_hits=0, succeeded=0, failed=0, not_attempted=0)
            def fetch(self, symbols, start, end):
                self.stats['not_attempted'] += 1
                return {'quotes': [], 'events': [], 'attempts': [{'ticker': symbols[0], 'status': 'synthetic_not_attempted'}]}
            def sleep(self, seconds):
                raise AssertionError('no network wait in this test')
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); self.seed(root)
            document = {'CNPJ_CIA': '12345678000001', 'CD_CVM': '000001', 'DT_REFER': '2026-10-31'}
            with patch('fcf.market_batch.httpx.get', side_effect=AssertionError('network forbidden')):
                result = collect_yfinance(root, [document], as_of='2026-11-14', provider=Provider(),
                                          identity_allow_network=False)
            migrated = next(r for r in result['identity_registry']['years'] if r['year'] == 2026)
            self.assertEqual(migrated['action'], 'reprocessed')
            self.assertEqual(result['requested_symbols_list'], ['B3SA3'])
            self.assertFalse(migrated['network_attempted'])

    def test_failed_refresh_has_retry_cooldown_and_explicit_force_can_override_it(self):
        from fcf.market_service import ensure_identity_registry
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); self.seed(root, policy=3, collected='2026-10-01T12:00:00+00:00')
            with patch('fcf.market_batch.httpx.get', side_effect=httpx.ConnectError('offline')) as get:
                ensure_identity_registry(root, [2026], refresh=True, checked_at='2026-11-14T12:00:00+00:00')
                second = ensure_identity_registry(root, [2026], refresh=True, checked_at='2026-11-14T13:00:00+00:00')
                self.assertEqual(get.call_count, 1)
                self.assertEqual(second['years'][0]['refresh_status'], 'retry_cooldown')
                self.assertFalse(second['years'][0]['network_attempted'])
                ensure_identity_registry(root, [2026], force_refresh=True, checked_at='2026-11-14T13:00:00+00:00')
                self.assertEqual(get.call_count, 2)


class IdentityPeriodReviewTests(unittest.TestCase):
    def fixture(self):
        asset = {'cnpj': '52270350000171', 'cvm': '027634', 'class_id': 'ON', 'kind': 'ON',
                 'ticker': 'B1003', 'ticker_original': 'B1003', 'valid_from': '2026-01-01', 'valid_to': '2026-12-31',
                 'source': 'https://dados.cvm.gov.br/fca2026.zip', 'source_reference': '2026-01-01',
                 'identity_source_year': 2026, 'location': 'FCA nominal com data de listagem anterior ao novo ticker'}
        review = {'review_id': 'official-change', 'review_type': 'ticker_change',
                  'cnpj': asset['cnpj'], 'cvm': asset['cvm'], 'class_id': 'ON', 'kind': 'ON', 'new_ticker': 'B1003',
                  'scope_from': '2026-01-01', 'scope_to': '2026-12-31',
                  'approval_date': '2026-03-31', 'disclosure_date': '2026-03-31', 'effective_date': '2026-04-08',
                  'effect_basis': 'explicit_official_effective_date', 'source': 'https://issuer.test/material-fact',
                  'sha256': 'a'*64, 'location': 'p.1, common shares and effective date',
                  'reason': 'Documento explicita eficácia do ticker; data de listagem não é eficácia da alteração.'}
        return {'assets': [asset], 'identity_period_reviews': [review]}, {'CNPJ_CIA': asset['cnpj'], 'CD_CVM': asset['cvm']}

    def test_effective_date_limits_ticker_without_inventing_former_symbol(self):
        bundle, document = self.fixture(); original = copy.deepcopy(bundle)
        self.assertEqual(assets_at(bundle, document, '2026-04-07'), [])
        after = assets_at(bundle, document, '2026-04-08')
        self.assertEqual([r['ticker'] for r in after], ['B1003'])
        self.assertEqual(after[0]['valid_from'], '2026-04-08')
        self.assertEqual(after[0]['original_identity']['valid_from'], '2026-01-01')
        self.assertTrue(after[0]['identity_period_reviews'])
        self.assertEqual(bundle, original)

    def test_explicit_former_period_uses_its_own_documentary_basis_and_preserves_kind(self):
        bundle, document = self.fixture(); r = bundle['identity_period_reviews'][0]
        r['periods'] = [
            {'ticker': 'ADMF3', 'valid_from': '2026-01-01', 'valid_to': '2026-04-07',
             'source': 'https://issuer.test/former-period', 'sha256': 'b'*64,
             'location': 'p.2 former common-share ticker and bounded interval', 'interval_basis': 'explicit_source_period'},
            {'ticker': 'B1003', 'valid_from': '2026-04-08', 'valid_to': '2026-12-31'}]
        self.assertEqual([a['ticker'] for a in assets_at(bundle, document, '2026-04-07')], ['ADMF3'])
        self.assertEqual([a['ticker'] for a in assets_at(bundle, document, '2026-04-08')], ['B1003'])
        self.assertEqual(assets_at(bundle, document, '2026-04-07')[0]['kind'], 'ON')

    def test_approval_is_not_a_fallback_for_missing_effective_date(self):
        bundle, document = self.fixture(); bundle['identity_period_reviews'][0]['effective_date'] = None
        selected = assets_at(bundle, document, '2026-04-01')
        self.assertTrue(selected[0]['identity_conflict'])
        self.assertIn('identity_period_review_invalid', selected[0]['identity_review_issues'])

    def test_conflicting_official_periods_do_not_use_last_record_wins(self):
        bundle, document = self.fixture(); other = copy.deepcopy(bundle['identity_period_reviews'][0])
        other.update(review_id='conflicting-change', effective_date='2026-04-09', sha256='c'*64)
        bundle['identity_period_reviews'].append(other)
        selected = assets_at(bundle, document, '2026-04-08')
        self.assertTrue(selected[0]['identity_conflict'])
        self.assertEqual(len(selected[0]['identity_period_reviews']), 2)
        self.assertIn('identity_period_reviews_conflicting', selected[0]['identity_review_issues'])

    def test_cache_reprocessing_keeps_the_explicit_identity_period_review(self):
        from fcf.market_service import ensure_identity_registry
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); RegistryCacheTests().seed(root)
            b = read_json(root/'bundle.json'); review = self.fixture()[0]['identity_period_reviews'][0]
            review.update(cnpj='12345678000001', cvm='000001', new_ticker='B3SA3')
            b['identity_period_reviews'] = [review]; write_json(root/'bundle.json', b)
            ensure_identity_registry(root, [2026], allow_network=False)
            after = read_json(root/'bundle.json'); self.assertEqual(after['identity_period_reviews'], [review])
            d = {'CNPJ_CIA': review['cnpj'], 'CD_CVM': review['cvm']}
            self.assertEqual(assets_at(after, d, '2026-04-07'), [])
            self.assertEqual([a['ticker'] for a in assets_at(after, d, '2026-04-08')], ['B3SA3'])

    def test_quote_planning_respects_documented_ticker_effective_period(self):
        from fcf.market_service import collect_yfinance
        class Provider:
            version='synthetic';rate_limited=False
            stats=dict(network_queries=0,cache_hits=0,succeeded=0,failed=0,not_attempted=0)
            def __init__(self):self.calls=[]
            def fetch(self,symbols,start,end):
                self.calls.append(symbols)
                return {'quotes':[],'events':[],'attempts':[]}
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);bundle,d=self.fixture();d['DT_REFER']='2026-04-07';write_json(root/'bundle.json',bundle)
            provider=Provider()
            before=collect_yfinance(root,[d],as_of='2026-04-07',provider=provider,ensure_identities=False,modes=('latest',))
            self.assertEqual(before['requested_symbols'],0);self.assertFalse(provider.calls)
            after=collect_yfinance(root,[d],as_of='2026-04-08',provider=provider,ensure_identities=False,modes=('latest',))
            self.assertEqual(after['requested_symbols_list'],['B1003'])
            self.assertEqual(provider.calls,[['B1003']])
