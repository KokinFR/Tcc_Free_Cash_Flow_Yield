"""Regressão com os registros IPE efetivamente baixados, sem inventar revisão."""
from pathlib import Path
import csv
import unittest
from ipe_selection import select_individual_month


class IPESelectionTests(unittest.TestCase):
    def setUp(self):
        with Path(__file__).with_name('ipe_candidates_2026.csv').open(encoding='utf-8-sig', newline='') as stream:
            self.records = list(csv.DictReader(stream, delimiter=';'))

    def test_latest_revision_for_competence_is_not_limited_to_january_delivery(self):
        chosen = select_individual_month(self.records, '2025-12-01', '2026-11-13')
        dimed = [r for r in chosen if r['Codigo_CVM'] == '9342']
        self.assertEqual(len(dimed), 1)
        self.assertEqual(dimed[0]['Versao'], '2')
        self.assertEqual(dimed[0]['Data_Entrega'], '2026-02-09')

    def test_late_first_delivery_is_preserved_and_asof_prevents_future_evidence(self):
        chosen = select_individual_month(self.records, '2025-12-01', '2026-11-13')
        self.assertEqual(len(chosen), 15)
        self.assertTrue(any(r['Codigo_CVM'] == '25704' for r in chosen))
        january = select_individual_month(self.records, '2025-12-01', '2026-01-31')
        self.assertEqual(len(january), 14)
        self.assertTrue(all(r['Versao'] == '1' for r in january))


if __name__ == '__main__': unittest.main()
