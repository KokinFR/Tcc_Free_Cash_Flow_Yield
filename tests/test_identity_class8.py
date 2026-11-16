from copy import deepcopy
import unittest
from fcf.market_batch import assets_at


class DocumentedKindClassCorrectionTests(unittest.TestCase):
    def setUp(self):
        self.doc={'CNPJ_CIA':'12345678000190','CD_CVM':'000123','ID_DOC':'55','DT_REFER':'2025-12-31','VERSAO':'1'}
        self.asset={'cnpj':'12345678000190','cvm':'000123','ticker':'ABCD3','kind':'PN','class_id':'PNA',
            'valid_from':'2025-01-01','valid_to':'2025-12-31','source':'https://dados.cvm.gov.br/fca.zip',
            'source_document_id':'1234','identity_sha256':'a'*64}
        self.review={'cnpj':self.asset['cnpj'],'cvm':'000123','ticker':'ABCD3','original_kind':'PN','original_class_id':'PNA',
            'original_source_document_id':'1234','original_source_sha256':'a'*64,'document_id':'55','reference':'2025-12-31','version':'1',
            'scope_from':'2025-12-30','scope_to':'2025-12-31','status':'verified','kind':'ON','class_id':'ON',
            'source':'https://www.rad.cvm.gov.br/annual.pdf','sha256':'b'*64,'location':'Annual note and own monthly statement',
            'reason':'Primary sources explicitly identify the whole capital as ordinary; the ticker comes from the original registry.',
            'effect_basis':'documented_kind_class','inferred_from_ticker':False}
    def bundle(self,review=None):return {'assets':[deepcopy(self.asset)],'identity_class_reviews':[deepcopy(review or self.review)]}
    def test_only_bound_class_changes_and_original_registry_is_preserved(self):
        b=self.bundle();r=assets_at(b,self.doc,'2025-12-31')[0]
        self.assertEqual((r['kind'],r['class_id']),('ON','ON'))
        self.assertEqual(r['original_identity'],self.asset)
        self.assertEqual(b['assets'][0],self.asset)
        self.assertEqual(r['valid_from'],'2025-12-30')
    def test_no_projection_before_scope_or_to_another_document_version(self):
        self.assertEqual(assets_at(self.bundle(),self.doc,'2025-12-29')[0]['class_id'],'PNA')
        self.assertEqual(assets_at(self.bundle(),{**self.doc,'VERSAO':'2'},'2025-12-31')[0]['class_id'],'PNA')
    def test_other_source_record_is_not_silently_corrected(self):
        b=self.bundle();b['assets'][0]['identity_sha256']='c'*64
        self.assertEqual(assets_at(b,self.doc,'2025-12-31')[0]['class_id'],'PNA')
    def test_ticker_inference_or_missing_primary_proof_is_a_conflict(self):
        for change in [{'inferred_from_ticker':True},{'sha256':''},{'kind':'ON','class_id':'PNA'}]:
            with self.subTest(change=change):
                row=assets_at(self.bundle({**self.review,**change}),self.doc,'2025-12-31')[0]
                self.assertTrue(row['identity_conflict'])
    def test_conflicting_reviews_are_not_selected_by_arrival_order(self):
        b=self.bundle();b['identity_class_reviews'].append({**self.review,'kind':'ON','class_id':'ONA'})
        self.assertTrue(assets_at(b,self.doc,'2025-12-31')[0]['identity_conflict'])
