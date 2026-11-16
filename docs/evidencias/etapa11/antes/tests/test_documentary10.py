"""Replays numéricos de DFCs reais vinculados à auditoria documental da etapa 10.

Os valores esperados abaixo foram transcritos da aritmética independente em
primary_audit10_v5.json, não do resultado do analisador. Estes testes preservam
os vínculos e os números; não certificam a natureza econômica de todo o ranking.
Não exigem rede ou PDFs/ZIPs integrais omitidos do pacote compacto.
"""
from copy import deepcopy
from datetime import date, timedelta
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import unittest

import pandas as pd

from fcf.accounting import analyze_cashflow
from fcf.normalization import cnpj, text
from fcf.reviews import review_matches, validate_account_review
from fcf.selection import match_document


ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / 'docs/evidencias/etapa10'
COVERAGE = EVIDENCE / 'coverage'

# FCO, componentes de CAPEX e FCF em MIL, conforme a auditoria independente.
# Não adicionar valores incorporados/sem caixa, preços futuros ou compensações.
AUDITED_MIL = {
    '15141799000103': ('403186', ('231851', '68265'), '103070'),
    '61374161000130': ('54887', ('12874',), '42013'),
    '12420164000157': ('276580', ('45494', '105823'), '125263'),
    '17245234000100': ('18395', ('20642',), '-2247'),
    '82901000000127': ('920024', ('63885', '36264'), '819875'),
    '61486650000183': ('-36349', ('270396', '19901'), '-326646'),
    '09114805000130': ('401422', ('480119',), '-78697'),
    '42278473000103': ('518243', ('2044', '17265'), '498934'),
    '02429144000193': ('7162797', ('369941', '20543', '4963868'), '1808445'),
}

# Rubricas cuja contraprova não permite transformar o líquido/agregado em bruto.
PENDING_RAW = {
    '43470988000165': ('6.02.01', '12618.0000000000', '88842000'),
    '12181987000177': ('6.02.02', '-8282.0000000000', '-137586000'),
    '53113791000122': ('6.02.17', '-578823.0000000000', '1203183000'),
}


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def replay_review(review):
    """Isola a aritmética histórica da expiração, testada em outros módulos.

    Não escreve nem renova a revisão ativa. Os fatos/documentos permanecem os
    mesmos; somente a validade da cópia em memória acompanha a data do teste.
    """
    result = deepcopy(review)
    for account in result['accounts'].values():
        account['valid_until'] = (date.today() + timedelta(days=1)).isoformat()
    return result


class DocumentaryStage10RegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.review_file = COVERAGE / 'documented_account_reviews_v5.json'
        cls.pending_file = COVERAGE / 'documented_pending_reviews_v1.json'
        cls.reviews = {r['cnpj']: r for r in read(cls.review_file)}
        cls.pending_reviews = {r['cnpj']: r for r in read(cls.pending_file)}
        cls.verification = {r['cnpj']: r for r in read(COVERAGE / 'review_verification_v5.json')}
        cls.pending_verification = {r['cnpj']: r for r in read(COVERAGE / 'pending_verification_v1.json')}
        cls.audit = read(EVIDENCE / 'accounting/primary_audit10_v5.json')
        cls.pending_audit = read(EVIDENCE / 'accounting/primary_audit10_pending_v1.json')

    def fixture(self, identifier, pending=False):
        record = (self.pending_verification if pending else self.verification)[identifier]
        path = ROOT / record['fixture']
        self.assertEqual(digest(path), record['fixture_sha256'], identifier)
        return pd.read_csv(path, sep=';', dtype=str)

    def document(self, identifier, pending=False):
        record = (self.pending_verification if pending else self.verification)[identifier]
        source = record['source']
        return {'CNPJ_CIA': source['cnpj'], 'CD_CVM': source['cvm'],
                'DT_REFER': source['reference'], 'VERSAO': source['version'],
                'ID_DOC': source['document_id']}

    def test_expected_numbers_and_proposal_bytes_are_bound_to_independent_audits(self):
        self.assertEqual(digest(self.review_file), self.audit['proposal_sha256'])
        self.assertEqual(digest(self.pending_file), self.pending_audit['proposal_sha256'])
        self.assertEqual(set(self.reviews), set(AUDITED_MIL))
        self.assertEqual(set(self.pending_reviews), set(PENDING_RAW))
        cases = {r['cnpj']: r for r in self.audit['cases']}
        self.assertEqual(set(cases), set(AUDITED_MIL))
        for identifier, (fco, components, fcf) in AUDITED_MIL.items():
            with self.subTest(cnpj=identifier):
                case = cases[identifier]
                self.assertIs(case['accepted'], True)
                self.assertEqual(case['independent_arithmetic_mil'], {
                    'fco': fco, 'capex_components': list(components), 'fcf': fcf})
                own = self.reviews[identifier]
                self.assertEqual(case['document_id'], own['document_id'])
                self.assertEqual(case['version'], own['version'])
                self.assertEqual(case['statement'], own['statement'])
                self.assertEqual(set(case['review_accounts']), set(own['accounts']))
                self.assertTrue(all(a['source_pdf_sha256'] == case['source_sha256']
                                    for a in own['accounts'].values()))

    def test_each_real_frame_and_own_review_share_identity_period_scale_and_scope(self):
        for pending, reviews in [(False, self.reviews), (True, self.pending_reviews)]:
            for identifier, original in reviews.items():
                with self.subTest(cnpj=identifier, pending=pending):
                    frame = self.fixture(identifier, pending)
                    document = self.document(identifier, pending)
                    review = replay_review(original)
                    self.assertEqual(set(frame.CNPJ_CIA.map(cnpj)), {identifier})
                    self.assertEqual(set(frame.DT_REFER), {review['reference']})
                    self.assertEqual(set(frame.VERSAO), {review['version']})
                    self.assertEqual(set(frame.CD_CVM.str.zfill(6)), {document['CD_CVM']})
                    self.assertTrue(review_matches(review, document, review['statement']))
                    selected = match_document(frame, document)
                    self.assertEqual(len(selected), len(frame))
                    current = selected[selected.ORDEM_EXERC.map(text).eq('ULTIMO')]
                    self.assertEqual(set(current.DT_INI_EXERC), {'2025-01-01'})
                    self.assertEqual(set(current.DT_FIM_EXERC), {'2025-12-31'})
                    self.assertEqual(set(current.MOEDA), {'REAL'})
                    self.assertEqual(set(current.ESCALA_MOEDA), {'MIL'})
                    scope = 'CONSOLIDADO' if review['statement'].endswith('_con') else 'INDIVIDUAL'
                    self.assertTrue(all(scope in text(group) for group in current.GRUPO_DFP))
                    for code, account in review['accounts'].items():
                        rows = current[current.CD_CONTA.eq(code)]
                        self.assertEqual(len(rows), 1, code)
                        self.assertTrue(validate_account_review(account, rows.iloc[0].to_dict(), review), code)

    def test_nine_own_documentary_replays_preserve_audited_fco_capex_and_fcf(self):
        for identifier, (fco, components, fcf) in AUDITED_MIL.items():
            with self.subTest(cnpj=identifier):
                frame = self.fixture(identifier)
                before = frame.copy(deep=True)
                result = analyze_cashflow(frame, replay_review(self.reviews[identifier]))
                self.assertFalse(result['issues'])
                expected_capex = sum((Decimal(v) for v in components), Decimal(0)) * 1000
                self.assertEqual(Decimal(str(result['fco'])), Decimal(fco) * 1000)
                self.assertEqual(Decimal(str(result['capex'])), expected_capex)
                self.assertEqual(Decimal(str(result['fcf'])), Decimal(fcf) * 1000)
                self.assertEqual(result['period'], {
                    'start': '2025-01-01', 'end': '2025-12-31',
                    'days': 365, 'annualized': False})
                contributions = sorted(Decimal(str(a['capex_contribution']))
                                       for a in result['accounts']
                                       if a.get('capex_contribution'))
                self.assertEqual(contributions, sorted(Decimal(v) * 1000 for v in components))
                pd.testing.assert_frame_equal(frame, before)

    def test_three_counterevidence_reviews_keep_fcf_null_and_original_mixed_values(self):
        accepted = {r['cnpj']: r for r in self.pending_audit['accepted_cases']}
        self.assertEqual(set(accepted), set(PENDING_RAW))
        for identifier, (code, raw_value, fco_brl) in PENDING_RAW.items():
            with self.subTest(cnpj=identifier, code=code):
                frame = self.fixture(identifier, pending=True)
                before = frame.copy(deep=True)
                own = replay_review(self.pending_reviews[identifier])
                self.assertIs(accepted[identifier]['accepted'], True)
                self.assertEqual(digest(ROOT / self.pending_verification[identifier]['fixture']),
                                 accepted[identifier]['fixture_sha256'])
                result = analyze_cashflow(frame, own)
                self.assertIsNone(result['fcf'])
                self.assertEqual(Decimal(str(result['fco'])), Decimal(fco_brl))
                self.assertIn('capex_ambiguo:' + code, result['issues'])
                account = next(a for a in result['accounts'] if a['code'] == code)
                original = frame[frame.CD_CONTA.eq(code) & frame.ORDEM_EXERC.map(text).eq('ULTIMO')].iloc[0]
                self.assertEqual(account['raw_value'], raw_value)
                self.assertEqual(account['description'], original.DS_CONTA)
                self.assertEqual(account['scale'], 'MIL')
                self.assertEqual(account['currency'], 'REAL')
                self.assertEqual(Decimal(str(account['value_brl'])), Decimal(raw_value) * 1000)
                self.assertEqual(account['decision'], 'ambiguous')
                self.assertTrue(account['blocks_fcf'])
                pd.testing.assert_frame_equal(frame, before)

    def test_cm_hospitalar_version_two_and_real_company_binding_never_fall_back(self):
        identifier = '12420164000157'  # A revisão auditada é especificamente da versão 2.
        frame = self.fixture(identifier)
        document = self.document(identifier)
        own = self.reviews[identifier]
        self.assertEqual(own['version'], '2')
        older = frame.copy(deep=True)
        older['VERSAO'] = '1'
        mixed = pd.concat([older, frame, self.fixture('61374161000130')], ignore_index=True)
        selected = match_document(mixed, document)
        pd.testing.assert_frame_equal(selected.reset_index(drop=True), frame.reset_index(drop=True))
        self.assertTrue(match_document(older, document).empty)
        self.assertTrue(match_document(self.fixture('61374161000130'), document).empty)
        self.assertTrue(match_document(frame, {**document, 'DT_REFER': '2024-12-31'}).empty)
        self.assertFalse(review_matches(own, {**document, 'VERSAO': '1'}, own['statement']))


if __name__ == '__main__':
    unittest.main()
