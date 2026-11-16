from pathlib import Path
import hashlib,sys,tempfile,unittest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from register_stage8_identity_corrections import verify_review_sources


class PerReviewIdentitySourceTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(dir=ROOT/'data');self.addCleanup(self.temp.cleanup)
        self.base=Path(self.temp.name);p=self.base/'primary.txt';p.write_text('primary source',encoding='utf-8')
        self.sha=hashlib.sha256(p.read_bytes()).hexdigest();self.url='https://www.rad.cvm.gov.br/source'
        self.review={'source':self.url,'sha256':self.sha,'supporting_sources':[{'file':str(p),'sha256':self.sha,'url':self.url}]}
    def test_main_source_hash_url_and_physical_bytes_are_bound(self):
        self.assertEqual(verify_review_sources(self.review,self.base)[0]['sha256'],self.sha)
    def test_a_valid_source_elsewhere_in_the_batch_does_not_cover_an_empty_review(self):
        verify_review_sources(self.review,self.base)
        with self.assertRaisesRegex(ValueError,'sem_fonte_fisica'):
            verify_review_sources({'source':self.url,'sha256':self.sha},self.base)
    def test_invented_primary_hash_or_other_url_is_rejected(self):
        for change in [{'sha256':'f'*64},{'source':'https://www.rad.cvm.gov.br/other'}]:
            with self.subTest(change=change),self.assertRaisesRegex(ValueError,'nao_vinculada'):
                verify_review_sources({**self.review,**change},self.base)
    def test_tampered_physical_source_is_rejected(self):
        (self.base/'primary.txt').write_text('different',encoding='utf-8')
        with self.assertRaisesRegex(ValueError,'SHA divergente'):verify_review_sources(self.review,self.base)
