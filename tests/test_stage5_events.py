"""Integração de posições e revisões: escopo e corte efetivo."""
import copy
import csv
from pathlib import Path
import tempfile
import unittest

from fcf.market import validate_market
from fcf.market_batch import build_evidence, import_tables
from fcf.market_selection import compose_evidence
from test_core import market_fixture
from test_stage4_market import fixture, review


class Stage5EventTests(unittest.TestCase):
    def test_latest_keeps_each_class_latest_documented_position(self):
        d,capital,b=fixture('2026-11-10','2026-11-12','2026-11-12')
        b['capital'][1]['position_date']='2026-11-11'
        b['events']=[review(d,'2026-11-10','2026-11-12')]
        e=build_evidence(b,d,[capital],'2026-11-13',True)
        result=validate_market([capital],e,d,valuation_date='2026-11-13')
        self.assertTrue(result['checks']['quantities'])
        self.assertTrue(result['checks']['capital_date'])
        self.assertEqual(result['market_cap'],1300)
        self.assertEqual([c['position_date'] for c in e['classes']],['2026-11-10','2026-11-11'])

    def test_later_snapshot_does_not_displace_historical_snapshot(self):
        d,capital,b=fixture()
        for p in list(b['capital']):
            b['capital'].append(dict(p,position_date='2026-11-12',valid_to='2026-11-12',issued=999))
        result=validate_market([capital],build_evidence(b,d,[capital]),d)
        self.assertEqual(result['market_cap'],1300)
        self.assertTrue(result['checks']['events'])

    def test_on_only_event_review_does_not_approve_pn(self):
        d,capital,b=fixture('2025-12-30','2025-12-31')
        b['events']=[dict(review(d,'2025-12-30','2025-12-31'),class_id='ON')]
        result=validate_market([capital],build_evidence(b,d,[capital]),d)
        self.assertFalse(result['checks']['events'])
        self.assertIsNone(result['market_cap'])

    def test_consecutive_class_reviews_cover_only_their_relevant_interval(self):
        d,capital,b=fixture('2026-11-09','2026-11-12','2026-11-12')
        b['capital'][1]['position_date']='2026-11-11'
        b['events']=[dict(review(d,'2026-11-09','2026-11-10'),class_id='ON'),
                     dict(review(d,'2026-11-11','2026-11-12'),class_id='ON'),
                     dict(review(d,'2026-11-11','2026-11-12'),class_id='PN')]
        result=validate_market([capital],build_evidence(b,d,[capital],'2026-11-13',True),d,valuation_date='2026-11-13')
        self.assertTrue(result['checks']['events'])
        self.assertEqual(result['market_cap'],1300)

    def test_gap_in_review_union_is_not_evidence_of_no_events(self):
        d,capital,b=fixture('2026-11-09','2026-11-12','2026-11-12')
        b['events']=[review(d,'2026-11-09','2026-11-09'),review(d,'2026-11-11','2026-11-12')]
        result=validate_market([capital],build_evidence(b,d,[capital],'2026-11-13',True),d,valuation_date='2026-11-13')
        self.assertFalse(result['checks']['events'])
        self.assertIsNone(result['market_cap'])

    def test_two_issuer_reviews_jointly_cover_required_interval(self):
        d,capital,b=fixture('2026-11-09','2026-11-12','2026-11-12')
        b['events']=[review(d,'2026-11-09','2026-11-10'),review(d,'2026-11-11','2026-11-12')]
        result=validate_market([capital],build_evidence(b,d,[capital],'2026-11-13',True),d,valuation_date='2026-11-13')
        self.assertEqual(result['market_cap'],1300)

    def test_latest_global_position_cannot_hide_future_class_position(self):
        d,capital,b=fixture('2026-11-10','2026-11-12','2026-11-12')
        b['events']=[review(d,'2026-11-10','2026-11-12')]
        e=build_evidence(b,d,[capital],'2026-11-13',True)
        e['classes'][1]['position_date']='2026-11-13'
        result=validate_market([capital],e,d,valuation_date='2026-11-13')
        self.assertFalse(result['checks']['capital_date'])
        self.assertIsNone(result['market_cap'])

    def test_treasury_only_invariance_does_not_prove_issued_capital(self):
        d,capital,b=fixture('2026-11-09','2026-11-12','2026-11-12')
        b['events']=[dict(review(d,'2026-11-09','2026-11-12'),evidence_kind='capital_invariance',quantities=['treasury'])]
        result=validate_market([capital],build_evidence(b,d,[capital],'2026-11-13',True),d,valuation_date='2026-11-13')
        self.assertFalse(result['checks']['events'])
        self.assertIsNone(result['market_cap'])

    def test_explicit_issued_and_treasury_invariance_can_transport_position(self):
        d,capital,b=fixture('2026-11-09','2026-11-12','2026-11-09')
        b['events']=[dict(review(d,'2026-11-09','2026-11-12'),evidence_kind='capital_invariance',quantities=['issued','treasury'])]
        result=validate_market([capital],build_evidence(b,d,[capital],'2026-11-13',True),d,valuation_date='2026-11-13')
        self.assertTrue(result['checks']['capital_date'])
        self.assertEqual(result['market_cap'],1300)

    def test_generic_event_review_does_not_revalidate_old_capital(self):
        d,capital,b=fixture('2026-11-09','2026-11-12','2026-11-09')
        b['events']=[review(d,'2026-11-09','2026-11-12')]
        result=validate_market([capital],build_evidence(b,d,[capital],'2026-11-13',True),d,valuation_date='2026-11-13')
        self.assertTrue(result['checks']['events'])
        self.assertFalse(result['checks']['capital_date'])
        self.assertIsNone(result['market_cap'])

    def test_future_batch_position_does_not_hide_legacy_annual_quantity(self):
        d,capital,b=fixture('2026-11-14','2026-11-12','2026-11-14')
        _,legacy=market_fixture()
        for p in b['capital']:p['issued']=999
        e=compose_evidence(b,d,[capital],legacy,True,'2026-11-13')
        result=validate_market([capital],e,d,valuation_date='2026-11-13')
        self.assertTrue(result['checks']['quantities'])
        self.assertEqual([c['position_date'] for c in e['classes']],['2025-12-31','2025-12-31'])
        self.assertFalse(result['checks']['capital_date'])
        self.assertIsNone(result['market_cap'])

    def test_full_issuer_review_stays_valid_when_one_class_lacks_price(self):
        d,capital,b=fixture('2025-12-31','2025-12-30')
        b['quotes']=b['quotes'][:1]
        b['events']=[review(d,'2025-12-30','2025-12-31')]
        result=validate_market([capital],build_evidence(b,d,[capital]),d)
        self.assertTrue(result['checks']['events'])
        self.assertFalse(result['checks']['prices'])
        self.assertIsNone(result['market_cap'])

    def test_intraday_snapshot_is_not_automatically_a_closing_position(self):
        d,capital,b=fixture('2026-11-12','2026-11-12','2026-11-12')
        for p in b['capital']:p.update(position_basis='intraday',position_time='08:00',position_timezone='America/Sao_Paulo')
        result=validate_market([capital],build_evidence(b,d,[capital],'2026-11-13',True),d,valuation_date='2026-11-13')
        self.assertFalse(result['checks']['events'])
        self.assertFalse(result['checks']['capital_date'])
        self.assertIsNone(result['market_cap'])

    def test_intraday_snapshot_needs_documented_invariance_through_close(self):
        d,capital,b=fixture('2026-11-12','2026-11-12','2026-11-12')
        for p in b['capital']:p.update(position_basis='intraday',position_time='08:00',position_timezone='America/Sao_Paulo')
        b['events']=[dict(review(d,'2026-11-12','2026-11-12'),evidence_kind='capital_invariance',quantities=['issued','treasury'])]
        result=validate_market([capital],build_evidence(b,d,[capital],'2026-11-13',True),d,valuation_date='2026-11-13')
        self.assertTrue(result['checks']['events'])
        self.assertTrue(result['checks']['capital_date'])
        self.assertEqual(result['market_cap'],1300)

    def test_event_import_accepts_distinct_intervals_and_preserves_duplicate_rejection(self):
        d,_,_=fixture()
        rows=[review(d,'2026-11-09','2026-11-10'),review(d,'2026-11-11','2026-11-12')]
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)/'input';folder.mkdir();dest=Path(tmp)/'output'
            def save(records):
                with (folder/'events.csv').open('w',encoding='utf-8',newline='') as f:
                    w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
            save(rows)
            self.assertEqual(import_tables(folder,dest)['files']['events']['rows'],2)
            save([rows[0],copy.deepcopy(rows[0])])
            with self.assertRaisesRegex(ValueError,'duplicados'):import_tables(folder,dest)


if __name__=='__main__':unittest.main()
