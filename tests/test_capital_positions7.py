"""Posições acionárias são fatos datados, não um cadastro sobrescrito por classe."""
import copy
import csv
from datetime import date
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import pandas as pd

from fcf.capital import collect_capital
from fcf.market_batch import build_evidence, import_tables
from fcf.market_selection import compose_evidence
from fcf.storage import read_json, write_json
from test_core import doc, market_fixture
from test_stage4_market import fixture


def csv_bytes(rows):
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), delimiter=';')
    writer.writeheader(); writer.writerows(rows)
    return stream.getvalue().encode('latin-1')


class CapitalPositionsTests(unittest.TestCase):
    def collection_fixture(self, root):
        d, raw, bundle = fixture()
        d['archive'] = 'dfp_cia_aberta_2025.zip'
        (root / 'data/raw').mkdir(parents=True)
        raw.update({k: d[k] for k in ['CNPJ_CIA', 'CD_CVM', 'DT_REFER', 'VERSAO']})
        with zipfile.ZipFile(root / 'data/raw' / d['archive'], 'w') as archive:
            archive.writestr('dfp_cia_aberta_2025.csv', csv_bytes([d]))
            archive.writestr('dfp_cia_aberta_composicao_capital_2025.csv', csv_bytes([raw]))
        fre = root / 'fre2025.zip'
        capital = dict(CNPJ_Companhia=d['CNPJ_CIA'], Data_Referencia=d['DT_REFER'],
                       Tipo_Capital='Capital Integralizado', Data_Autorizacao_Aprovacao='2025-12-01',
                       Quantidade_Acoes_Ordinarias='100', Quantidade_Acoes_Preferenciais='50',
                       Quantidade_Total_Acoes='150', ID_Capital_Social='1', ID_Documento='300')
        with zipfile.ZipFile(fre, 'w') as archive:
            archive.writestr('fre_cia_aberta_capital_social_2025.csv', csv_bytes([capital]))
            archive.writestr('fre_cia_aberta_capital_social_classe_acao_2025.csv',
                             b'ID_Capital_Social;Tipo_Classe_Acao_Preferencial\n1;A\n')
            archive.writestr('fre_cia_aberta_posicao_acionaria_2025.csv', b'ID_Documento\n300\n')
        # A coleta de posição anual precisa conservar a posição independente posterior.
        bundle['capital'] = [dict(p, position_date='2026-09-30', valid_to='2026-09-30',
                                  issued=110 if p['kind'] == 'ON' else 50,
                                  source='https://example.test/itr', capital_document_id='400',
                                  capital_document_type='ITR', capital_document_version='1',
                                  source_reference='2026-09-30') for p in bundle['capital']]
        destination = root / 'market'
        write_json(destination / 'bundle.json', bundle)
        return d, raw, bundle, destination, fre

    def test_real_collection_preserves_annual_and_later_positions_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            d, raw, bundle, destination, fre = self.collection_fixture(root)
            with patch('fcf.capital.ROOT', root), patch('fcf.capital.httpx.get', side_effect=AssertionError('network')):
                collect_capital(destination, {2025: fre})
                first = read_json(destination / 'bundle.json')['capital']
                collect_capital(destination, {2025: fre})
                second = read_json(destination / 'bundle.json')['capital']
            self.assertEqual(len(first), 4)
            self.assertEqual(first, second)
            self.assertEqual({p['position_date'] for p in first}, {'2025-12-31', '2026-09-30'})
            historical = build_evidence(dict(bundle, capital=first), d, [raw])
            self.assertEqual({p['position_date'] for p in historical['classes']}, {'2025-12-31'})
            latest_bundle = dict(bundle, capital=first,
                                 quotes=[dict(q, date='2026-09-30') for q in bundle['quotes']])
            latest = build_evidence(latest_bundle, d, [raw], '2026-11-14', True)
            self.assertEqual({p['position_date'] for p in latest['classes']}, {'2026-09-30'})
            self.assertEqual(next(p for p in latest['classes'] if p['kind'] == 'ON')['issued'], 110)

    def test_import_preserves_previous_dates_and_other_document_versions(self):
        d, raw, bundle = fixture()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); source = root / 'input'; source.mkdir()
            destination = root / 'market'; write_json(destination / 'bundle.json', bundle)
            rows = [dict(p, position_date='2026-09-30', valid_to='2026-09-30') for p in bundle['capital']]
            with (source / 'capital.csv').open('w', encoding='utf-8', newline='') as stream:
                writer = csv.DictWriter(stream, fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
            import_tables(source, destination)
            first = read_json(destination / 'bundle.json')['capital']
            import_tables(source, destination)
            self.assertEqual(first, read_json(destination / 'bundle.json')['capital'])
            self.assertEqual({p['position_date'] for p in first}, {'2025-12-31', '2026-09-30'})
            rows = [dict(rows[0], version='2', document_id='101')]
            with (source / 'capital.csv').open('w', encoding='utf-8', newline='') as stream:
                writer = csv.DictWriter(stream, fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
            import_tables(source, destination)
            self.assertEqual(len(read_json(destination / 'bundle.json')['capital']), 5)

    def test_same_day_equivalent_sources_are_corroboration_not_duplicate_classes(self):
        d, raw, bundle = fixture()
        bundle['capital'].append(dict(bundle['capital'][0], source='https://example.test/second', location='p2'))
        evidence = build_evidence(bundle, d, [raw])
        share = next(p for p in evidence['classes'] if p['class_id'] == 'ON')
        self.assertEqual(share['issued'], 100)
        self.assertFalse(share.get('quantity_conflict'))
        self.assertEqual(len(share['position_records']), 2)

    def test_same_day_conflicting_sources_remain_visible_without_last_record_wins(self):
        d, raw, bundle = fixture()
        bundle['capital'].append(dict(bundle['capital'][0], treasury=11,
                                      source='https://example.test/second', location='p2'))
        e = build_evidence(bundle, d, [raw])
        share = next(p for p in e['classes'] if p['class_id'] == 'ON')
        self.assertTrue(share['quantity_conflict'])
        self.assertNotIn('issued', share)
        self.assertEqual(len(share['position_records']), 2)
        self.assertEqual(e['position_conflicts'][0]['class_id'], 'ON')

    def test_same_day_quantity_conflict_does_not_erase_proven_consensus_units(self):
        d,raw,bundle=fixture()
        bundle['capital']=[bundle['capital'][0],dict(bundle['capital'][0],treasury=11,
            source='https://example.test/second',location='p2')]
        evidence=build_evidence(bundle,d,[raw])
        self.assertEqual(evidence['capital_scale'],1)
        self.assertTrue(evidence['capital_scale_source'])
        self.assertTrue(evidence['position_conflicts'])
        share=next(c for c in evidence['classes'] if c['class_id']=='ON')
        self.assertTrue(share['quantity_conflict'])
        self.assertNotIn('issued',share)
        self.assertEqual(share['position_date'],'2025-12-31')
        self.assertEqual(share['position_valid_to'],'2025-12-31')
        self.assertEqual(evidence['position_date'],'2025-12-31')
        self.assertEqual(evidence['position_valid_to'],'2025-12-31')
        self.assertEqual(len(share['quantity_sources']),2)

    def test_scale_conflict_remains_distinct_from_quantity_conflict(self):
        d,raw,bundle=fixture()
        bundle['capital']=[bundle['capital'][0],dict(bundle['capital'][0],scale='1000',
            source='https://example.test/second',location='p2')]
        evidence=build_evidence(bundle,d,[raw])
        self.assertNotIn('capital_scale',evidence)
        self.assertTrue(evidence['position_conflicts'])

    def test_validity_disagreement_is_explicit_without_picking_last_or_largest_date(self):
        d,raw,bundle=fixture()
        bundle['capital']=[bundle['capital'][0],dict(bundle['capital'][0],treasury=11,
            valid_to='2026-01-02',source='https://example.test/second',location='p2')]
        evidence=build_evidence(bundle,d,[raw])
        share=next(c for c in evidence['classes'] if c['class_id']=='ON')
        self.assertEqual(share['position_date'],'2025-12-31')
        self.assertIsNone(share['position_valid_to'])
        self.assertIsNone(evidence['position_valid_to'])
        self.assertTrue(share['quantity_conflict'])
        self.assertEqual(share['conflict_dates'][0]['valid_to_dates'],['2025-12-31','2026-01-02'])

    def test_explicit_revision_supersedes_only_referenced_same_date_fact(self):
        from fcf.capital import capital_record_id, merge_capital_positions
        d, raw, bundle = fixture()
        original = bundle['capital'][0]
        correction = dict(original, treasury=11, source='https://example.test/correction',
                          location='Retificação da posição na data', reconciliation_reason='Documento corrige tesouraria',
                          supersedes=[capital_record_id(original)])
        bundle['capital'] = merge_capital_positions(bundle['capital'], [correction])
        e = build_evidence(bundle, d, [raw]);s = next(p for p in e['classes'] if p['class_id'] == 'ON')
        self.assertEqual(s['treasury'], 11)
        self.assertFalse(s.get('quantity_conflict'))
        self.assertEqual(len(bundle['capital']), 3)
        self.assertTrue(e['position_selection'][0]['superseded_record_ids'])

    def test_unbound_revision_or_newer_publication_does_not_resolve_conflict(self):
        from fcf.capital import capital_record_id
        d, raw, bundle = fixture()
        p = bundle['capital'][0]
        correction = dict(p, treasury=11, source='https://example.test/newer', location='p2',
                          collected_at='2026-11-14T00:00:00+00:00', supersedes=[capital_record_id(p)])
        bundle['capital'].append(correction)  # sem justificativa documental: não autoriza precedência.
        share = next(p for p in build_evidence(bundle, d, [raw])['classes'] if p['class_id'] == 'ON')
        self.assertTrue(share['quantity_conflict'])

    def test_explicit_precision_override_does_not_erase_source_or_another_review(self):
        from fcf.capital import merge_capital_positions
        d, raw, bundle = fixture()
        p = dict(bundle['capital'][0], ingestion_mode='automatic_cvm_reconciliation')
        review = dict(p, treasury=11, ingestion_mode='file_import', precision='exact_override',
                      reconciliation_reason='Nota identifica precisão perdida no CSV',
                      source='https://example.test/note', location='Nota de capital')
        bundle['capital'] = merge_capital_positions([p, bundle['capital'][1]], [review])
        s = next(p for p in build_evidence(bundle, d, [raw])['classes'] if p['class_id'] == 'ON')
        self.assertEqual(s['treasury'], 11)
        self.assertEqual(len(bundle['capital']), 3)
        bundle['capital'].append(dict(review, treasury=12, source='https://example.test/another-note'))
        s = next(p for p in build_evidence(bundle, d, [raw])['classes'] if p['class_id'] == 'ON')
        self.assertTrue(s['quantity_conflict'])

    def test_latest_legacy_overlay_keeps_annual_point_even_with_later_position(self):
        d, raw, bundle = fixture()
        legacy = market_fixture()[1]
        bundle['capital'] = [dict(p, position_date='2026-09-30', valid_to='2026-09-30') for p in bundle['capital']]
        result = compose_evidence(bundle, d, [raw], legacy, True, '2026-11-14')
        available = {tuple(p['available_dates']) for p in result['position_selection']}
        self.assertEqual(available, {('2025-12-31', '2026-09-30')})


class GenericCapitalDocumentTests(unittest.TestCase):
    def setup_document(self):
        from test_stage6_capital import EXPECTED, PDF_TEXT, package
        expected=copy.deepcopy(EXPECTED)
        annual=doc();annual['CD_CVM']=expected['cvm']
        assets=[{'cnpj':annual['CNPJ_CIA'],'cvm':annual['CD_CVM'],'class_id':'ON','kind':'ON','ticker':'SYN3',
                 'valid_from':'2025-01-01','valid_to':'2026-12-31','source':'https://example.test/fca','location':'FCA'}]
        return expected,PDF_TEXT,package(),annual,{'assets':assets,'capital':[]}

    def test_native_adapter_has_no_issuer_cohort_and_never_produces_a_quarterly_numerator(self):
        from fcf.capital import capital_from_native_document
        expected,pdf_text,data,annual,bundle=self.setup_document()
        rows=capital_from_native_document(data,expected,pdf_text,[annual],bundle,'https://example.test/native','PDF p2')
        self.assertEqual(len(rows),1)
        row=rows[0]
        self.assertEqual(row['issued'],'9007199254740993')
        self.assertEqual(row['document_id'],annual['ID_DOC'])
        self.assertEqual(row['reference'],'2025-12-31')
        self.assertEqual(row['capital_document_id'],expected['document_id'])
        self.assertEqual(row['source_reference'],'2026-09-30')
        self.assertEqual(row['position_date'],row['valid_to'])
        self.assertEqual(row['unit_evidence']['role'],'market_capital_position_only')
        self.assertFalse(any(k in row for k in ['fco','capex','fcf','freeCashflow']))

    def test_adapter_requires_selected_annual_identity_and_does_not_guess_pn_subclasses(self):
        from fcf.capital import capital_from_native_document
        expected,pdf_text,data,annual,bundle=self.setup_document()
        with self.assertRaisesRegex(ValueError,'vinculo_dfp_anual'):
            capital_from_native_document(data,expected,pdf_text,[dict(annual,CD_CVM='000001')],bundle,'https://example.test/native','p2')
        from test_stage6_capital import XML,package
        xml=XML.replace('<Preferenciais>0</Preferenciais>','<Preferenciais>1</Preferenciais>',1)
        xml=xml.replace('<QtdeTotalAcoes>9007199254740993</QtdeTotalAcoes>','<QtdeTotalAcoes>9007199254740994</QtdeTotalAcoes>',1)
        pdf_text=pdf_text.replace('Preferenciais 0','Preferenciais 1',1).replace('Total 9.007.199.254.740.993','Total 9.007.199.254.740.994',1)
        bundle['assets'] += [dict(bundle['assets'][0],class_id=cls,kind='PN',ticker=ticker)
                             for cls,ticker in [('PNA','SYN5'),('PNB','SYN6')]]
        with self.assertRaisesRegex(ValueError,'subclasses_ou_ativos_nao_univocos:PN'):
            capital_from_native_document(package(xml),expected,pdf_text,[annual],bundle,'https://example.test/native','p2')

    def test_manifest_collection_preserves_evidence_and_distinguishes_source_and_parser_failures(self):
        import hashlib
        from fcf.capital import collect_document_capital
        expected,pdf_text,data,annual,bundle=self.setup_document()
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);path=root/'native.zip';path.write_bytes(data)
            entry={'path':str(path),'sha256':hashlib.sha256(data).hexdigest(),
                   'source':'https://example.test/native','expected':expected}
            missing=dict(entry,path=str(root/'missing.zip'))
            wrong=dict(entry,sha256='0'*64)
            malformed=dict(entry,expected=dict(expected,version='2'))
            report=collect_document_capital(root/'out',[entry,missing,wrong,malformed],[annual],bundle,
                                           pdf_extractor=lambda value:(pdf_text,2))
            saved=read_json(root/'out/bundle.json')
            self.assertEqual(report['class_positions_generated'],1)
            self.assertEqual({r['status'] for r in report['diagnostics']},
                             {'source_unavailable','source_conflict','source_identity_conflict'})
            second=collect_document_capital(root/'out',[entry],[annual],pdf_extractor=lambda value:(pdf_text,2))
            self.assertEqual(second['positions_after'],len(saved['capital']))


class RealDocumentCapitalTests(unittest.TestCase):
    """Fontes registradas: valores reais; nenhum preço ou yield é inventado."""
    def records(self,company):
        from fcf.storage import ROOT
        data=read_json(ROOT/'docs/evidencias/etapa7/capital/documented_proposals.json')
        rows=[r for r in data['capital'] if r['cnpj']==company]
        base=rows[0]
        document=doc(ref=base['reference'],version=base['version'],doc_id=base['document_id'])
        document.update(CNPJ_CIA=company,CD_CVM=base['cvm'])
        asset={'cnpj':company,'cvm':base['cvm'],'class_id':'ON','kind':'ON',
               'ticker':'B3SA3' if company=='09346601000125' else 'TGMA3',
               'valid_from':'2025-01-01','valid_to':'2026-12-31',
               'source':'https://example.test/synthetic-asset-binding','location':'Identidade sintética para testar evidências reais'}
        return rows,document,{'assets':[asset],'capital':rows,'quotes':[]}

    def test_b3_one_share_conflict_is_preserved_and_monthly_does_not_supply_issued(self):
        rows,document,bundle=self.records('09346601000125')
        evidence=build_evidence(bundle,document,[])
        share=evidence['classes'][0]
        self.assertTrue(share['quantity_conflict'])
        self.assertNotIn('issued',share)
        self.assertEqual({r['treasury'] for r in share['position_records']},{'231938708','231938709'})
        monthly=next(r for r in rows if r['capital_document_type']=='IPE_OWN_SHARES_MONTHLY')
        self.assertEqual(monthly['source_reference'],'2025-12-01')
        self.assertEqual(monthly['position_date'],'2025-12-31')
        self.assertNotEqual(monthly['component_sources']['issued']['source'],monthly['source'])
        self.assertEqual(monthly['component_sources']['treasury']['source'],monthly['source'])

    def test_tegma_source_corrects_quantity_columns_without_authorizing_events(self):
        from fcf.market import validate_market
        rows,document,bundle=self.records('02351144000118')
        raw=rows[0]['unit_evidence']['raw_values']
        evidence=build_evidence(bundle,document,[raw])
        share=evidence['classes'][0]
        self.assertEqual((share['issued'],share['treasury']),('66002915','65143'))
        self.assertEqual(raw['QT_ACAO_PREF_CAP_INTEGR'],'65143')
        self.assertEqual(raw['QT_ACAO_ORDIN_TESOURO'],'0')
        self.assertTrue(evidence['exact_capital_override']['reason'])
        result=validate_market([raw],evidence,document)
        self.assertTrue(result['checks']['quantities'])
        self.assertFalse(result['checks']['events'])
        self.assertIsNone(result['market_cap'])

    def test_annual_conflict_does_not_invalidate_a_later_independent_point(self):
        from fcf.capital import select_capital_positions
        rows,document,bundle=self.records('09346601000125')
        # Novo ponto sintético serve apenas para verificar escopo temporal.
        later=dict(rows[0],position_date='2026-09-30',valid_to='2026-09-30',
                   source='https://example.test/later-capital-point',treasury='7')
        selected,audit,conflicts=select_capital_positions(rows+[later],document,'2026-11-14')
        self.assertFalse(conflicts)
        self.assertEqual(selected[0]['position_date'],'2026-09-30')
        selected,audit,conflicts=select_capital_positions(rows+[later],document,document['DT_REFER'])
        self.assertTrue(conflicts)
        self.assertFalse(selected)


if __name__ == '__main__':unittest.main()
