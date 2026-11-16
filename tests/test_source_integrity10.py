"""SHA do payload de uma cotação não é o SHA físico de seu contêiner gzip."""
from pathlib import Path
import gzip,hashlib,importlib.util,tempfile,unittest
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('register_stage10_under_test',ROOT/'scripts/register_stage10_evidence.py')
register=importlib.util.module_from_spec(spec);spec.loader.exec_module(register)

class QuoteSnapshotIntegrityTests(unittest.TestCase):
    def test_payload_hash_is_verified_and_physical_hash_is_recorded_separately(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as folder:
            self.assertIn(ROOT,Path(folder).resolve().parents)
            p=Path(folder)/'quote.json.gz';payload=b'{"close": 10.25}'
            p.write_bytes(gzip.compress(payload,mtime=123))
            expected=hashlib.sha256(payload).hexdigest()
            rows=register.source_files({'snapshot':str(p),'snapshot_sha256':expected},ROOT)
            self.assertEqual(rows[0]['payload_sha256'],expected)
            self.assertEqual(rows[0]['sha256'],hashlib.sha256(p.read_bytes()).hexdigest())
            self.assertNotEqual(rows[0]['sha256'],expected)
            p.write_bytes(gzip.compress(b'{"close": 0}',mtime=123))
            with self.assertRaises(ValueError):register.source_files({'snapshot':str(p),'snapshot_sha256':expected},ROOT)

    def test_primary_file_hash_still_requires_physical_bytes(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as folder:
            self.assertIn(ROOT,Path(folder).resolve().parents)
            p=Path(folder)/'source.gz';payload=b'primary source bytes';p.write_bytes(gzip.compress(payload))
            with self.assertRaises(ValueError):
                register.source_files({'file':str(p),'sha256':hashlib.sha256(payload).hexdigest()},ROOT)

if __name__=='__main__':unittest.main()
