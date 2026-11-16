"""Contraprovas das fontes atuais; transições de negócio pertencem a activity."""
import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import httpx

from fcf.activity_sources import (REGISTRY_URL, SUSPENSIONS_URL, parse_registry_csv,
                                  parse_suspensions_html, refresh_activity_sources)


def registry_bytes(situation='ATIVO', effective='2020-01-01'):
    return ('CNPJ_CIA;DENOM_SOCIAL;CD_CVM;SIT;DT_INI_SIT;DT_CANCEL;DT_REG\n'
            f'12.345.678/0001-90;EMISSORA SINTÉTICA EM RECUPERAÇÃO JUDICIAL;123;{situation};{effective};;2020-01-01\n').encode('latin-1')


def suspended_html(total=1, rows=None):
    rows = rows if rows is not None else [('12.345.678/0001-90', 'EMISSORA SINTÉTICA', '19/05/2026')]
    body = ''.join(f'<tr><td>{cid}</td><td>{name}</td><td>{effect}</td></tr>' for cid, name, effect in rows)
    return ('<h2>SUSPENSÃO DE REGISTRO</h2><h3>Posição em: domingo, 15 de novembro de 2026</h3>'
            '<table><tr><td>C.N.P.J</td><td>Denominação Social</td><td>Início da Situação</td></tr>'
            + body + f'<tr><td colspan="3">TOTAL {total} EMPRESAS</td></tr></table>').encode('latin-1')


def response_for(url, content):
    return httpx.Response(200, content=content, request=httpx.Request('GET', url))


class ActivitySourceParsingTests(unittest.TestCase):
    def test_registry_preserves_cvm_fields_and_latin1_without_name_inference(self):
        row = parse_registry_csv(registry_bytes())[0]
        self.assertEqual(row['CNPJ_CIA'], '12.345.678/0001-90')
        self.assertEqual(row['CD_CVM'], '123')
        self.assertEqual(row['SIT'], 'ATIVO')
        self.assertIn('RECUPERAÇÃO JUDICIAL', row['DENOM_SOCIAL'])

    def test_registry_empty_wrong_header_invalid_identity_or_date_are_failures(self):
        samples = [b'CNPJ;Nome\n', registry_bytes().splitlines()[0] + b'\n',
                   registry_bytes().replace(b'12.345.678/0001-90', b'123'),
                   registry_bytes().replace(b'2020-01-01', b'01/01/2020')]
        for sample in samples:
            with self.subTest(sample=sample[:30]), self.assertRaises(ValueError):
                parse_registry_csv(sample)

    def test_suspension_identity_effective_date_and_portuguese_position_are_separate(self):
        result = parse_suspensions_html(suspended_html())
        self.assertEqual(result['position_date'], '2026-11-15')
        self.assertEqual(result['records'][0], {'cnpj': '12345678000190', 'name': 'EMISSORA SINTÉTICA', 'effective_date': '2026-05-19'})

    def test_empty_wrong_total_duplicate_or_incomplete_html_never_means_zero_suspensions(self):
        samples = [b'<html>Servidor indisponivel</html>', suspended_html(0, []),
                   suspended_html(2), suspended_html().replace(b'TOTAL 1 EMPRESAS', b''),
                   suspended_html(2, [('12.345.678/0001-90', 'A', '19/05/2026'), ('12.345.678/0001-90', 'A', '19/05/2026')]),
                   suspended_html(rows=[('12.345.678/0001-90', 'A', '16/11/2026')])]
        for sample in samples:
            with self.subTest(sample=sample[:40]), self.assertRaises(ValueError):
                parse_suspensions_html(sample)

    def test_real_official_2w_fixture_matches_both_primary_sources(self):
        folder = Path(__file__).resolve().parents[1] / 'docs/evidencias/etapa11/activity'
        registry_source = json.loads((folder / 'registry_source.json').read_text(encoding='utf-8'))
        suspension_source = json.loads((folder / 'suspensions_source.json').read_text(encoding='utf-8'))
        root = folder.parents[3]
        registry_raw = (root / registry_source['file']).read_bytes()
        suspension_raw = (root / suspension_source['file']).read_bytes()
        self.assertEqual(hashlib.sha256(registry_raw).hexdigest(), registry_source['sha256'])
        self.assertEqual(hashlib.sha256(suspension_raw).hexdigest(), suspension_source['sha256'])
        issuer = next(r for r in parse_registry_csv(registry_raw) if r['CNPJ_CIA'] == '08.773.135/0001-00')
        suspension = next(r for r in parse_suspensions_html(suspension_raw)['records'] if r['cnpj'] == '08773135000100')
        self.assertEqual(issuer['CD_CVM'], '25224')
        self.assertIn('SUSPENSO', issuer['SIT'])
        self.assertEqual(issuer['DT_INI_SIT'], suspension['effective_date'])
        self.assertEqual(suspension['effective_date'], '2026-05-19')


class ActivitySourceRefreshTests(unittest.TestCase):
    def collect(self, root, registry=None, suspensions=None, **kwargs):
        data = {REGISTRY_URL: registry if registry is not None else registry_bytes(),
                SUSPENSIONS_URL: suspensions if suspensions is not None else suspended_html()}

        def get(url, **options):
            raw = data.get(url, data[SUSPENSIONS_URL])
            if isinstance(raw, Exception):
                raise raw
            return response_for(url, raw)

        with patch('fcf.activity_sources.httpx.get', side_effect=get):
            return refresh_activity_sources(root=root, **kwargs)

    def test_independent_sources_have_immutable_hashes_and_separate_business_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            business = root / 'data/activity/state.json'
            business.parent.mkdir(parents=True)
            business.write_text('{"business_state":"preserved"}', encoding='utf-8')
            first = self.collect(root)
            second = self.collect(root, registry=registry_bytes('CANCELADA', '2026-11-01'))
            self.assertEqual(first['status'], 'updated')
            self.assertEqual(second['status'], 'updated')
            self.assertNotEqual(first['registry']['source']['sha256'], second['registry']['source']['sha256'])
            self.assertEqual(business.read_text(encoding='utf-8'), '{"business_state":"preserved"}')
            for item in (first, second):
                for kind in ('registry', 'suspensions'):
                    source = item[kind]['source']
                    self.assertEqual(hashlib.sha256((root / source['file']).read_bytes()).hexdigest(), source['sha256'])
                self.assertEqual(hashlib.sha256((root / item['snapshot']).read_bytes()).hexdigest(), item['snapshot_sha256'])
            self.assertNotEqual(first['snapshot'], second['snapshot'])

    def test_network_failure_keeps_last_confirmed_records_and_original_collection_dates(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first = self.collect(root)
            error = httpx.ConnectError('simulated failure')
            second = self.collect(root, registry=error, suspensions=error)
            self.assertEqual(second['status'], 'stale')
            self.assertTrue(second['update_pending'])
            for kind in ('registry', 'suspensions'):
                self.assertEqual(second[kind]['records'], first[kind]['records'])
                self.assertEqual(second[kind]['source'], first[kind]['source'])
                self.assertEqual(second[kind]['status'], 'stale')
            self.assertEqual(len(second['errors']), 2)

    def test_html_empty_failure_does_not_erase_suspended_records_when_registry_succeeds(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first = self.collect(root)
            second = self.collect(root, suspensions=suspended_html(0, []))
            self.assertEqual(second['status'], 'partial')
            self.assertEqual(second['registry']['status'], 'confirmed')
            self.assertEqual(second['suspensions']['status'], 'stale')
            self.assertEqual(second['suspensions']['records'], first['suspensions']['records'])

    def test_valid_absence_is_a_source_observation_and_never_a_reactivation_claim(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.collect(root)
            second = self.collect(root, suspensions=suspended_html(1, [('98.765.432/0001-09', 'OUTRA SINTÉTICA', '01/11/2026')]))
            self.assertEqual(second['status'], 'updated')
            self.assertTrue(second['absence_is_not_reactivation'])
            self.assertNotIn('reactivated', second)

    def test_offline_without_cache_has_no_confirmed_active_state(self):
        with tempfile.TemporaryDirectory() as tmp, patch('fcf.activity_sources.httpx.get') as get:
            result = refresh_activity_sources(root=Path(tmp), network_allowed=False)
            get.assert_not_called()
            self.assertEqual(result['status'], 'unavailable')
            self.assertTrue(result['update_pending'])
            self.assertIsNone(result['registry']['source'])

    def test_nonrefresh_cache_does_not_repeat_network_or_rebrand_collection(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first = self.collect(root)
            with patch('fcf.activity_sources.httpx.get') as get:
                second = refresh_activity_sources(root=root, refresh=False, network_allowed=False)
            get.assert_not_called()
            self.assertEqual(second['status'], 'cached')
            self.assertEqual(second['registry']['source'], first['registry']['source'])

    def test_corrupt_cached_source_cannot_confirm_activity(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first = self.collect(root)
            (root / first['registry']['source']['file']).write_bytes(b'corruption')
            result = refresh_activity_sources(root=root, refresh=False, network_allowed=False)
            self.assertEqual(result['registry']['status'], 'unavailable')
            self.assertEqual(result['registry']['records'], [])
            self.assertTrue(result['update_pending'])


if __name__ == '__main__':
    unittest.main()
