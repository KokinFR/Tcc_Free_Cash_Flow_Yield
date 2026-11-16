"""Rejeições documentais persistem na coleta de rotina e na CLI."""
from pathlib import Path
from unittest.mock import patch
from contextlib import nullcontext,redirect_stdout
import copy,hashlib,io,json,sys,tempfile,unittest,zipfile
import pandas as pd
from fcf import capital,cli,storage
from test_capital8 import EXPECTED,DFP_XML,DFP_TEXT
from test_stage6_capital import package


ANNUAL={'CNPJ_CIA':EXPECTED['cnpj'],'CD_CVM':EXPECTED['cvm'],'ID_DOC':'selected-annual',
        'DT_REFER':'2025-12-31','VERSAO':'1','exercise':'2025','archive':'annual-fixture.zip'}


def fixture_bundle():
    rejected={'cnpj':EXPECTED['cnpj'],'document_id':'different-annual','reference':'2025-12-31','version':'2',
        'class_id':'ON','kind':'ON','position_date':'2025-12-31','issued':'9007199254740993','treasury':'3',
        'scale':'1','source':'https://official.test/previous','location':'previous physical2','precision':'exact_override'}
    return {'capital':[],'assets':[{'cnpj':EXPECTED['cnpj'],'cvm':EXPECTED['cvm'],'class_id':'ON','kind':'ON',
        'ticker':'TEST3','valid_from':'2025-01-01','valid_to':'2026-12-31','source':'https://official.test/identity'}],
        'rejected_capital_evidence':[{'record':rejected,'status':'rejected_for_valuation',
            'review_file':'documentary-review.json','review_sha256':'a'*64,'review':{'reason':'Contradição documental comprovada.'}}]}


class RejectedCollectorTests(unittest.TestCase):
    def test_document_collector_filters_rejected_fact_and_preserves_every_source(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);raw=package(DFP_XML,'123456DFP31-12-2025v1.xml','155000_123456.pdf')
            source=root/'new-primary.zip';source.write_bytes(raw)
            entry={'path':str(source),'source':'https://official.test/new-primary',
                   'sha256':hashlib.sha256(raw).hexdigest(),'expected':EXPECTED}
            bundle=fixture_bundle();original_rejections=copy.deepcopy(bundle['rejected_capital_evidence'])
            report=capital.collect_document_capital(root/'output',[entry],[ANNUAL],bundle,pdf_extractor=lambda _: (DFP_TEXT,2))
            result=storage.read_json(root/'output/bundle.json')
            self.assertEqual(report['class_positions_generated'],1)
            self.assertEqual(report['class_positions_accepted'],0)
            self.assertEqual(report['class_positions_filtered'],1)
            self.assertEqual(result['capital'],[])
            self.assertEqual(result['rejected_capital_evidence'],original_rejections)
            self.assertEqual(len(result['capital_rejection_log']),1)
            self.assertEqual(source.read_bytes(),raw)
            capital.collect_document_capital(root/'repeat',[entry],[ANNUAL],result,pdf_extractor=lambda _: (DFP_TEXT,2))
            self.assertEqual(len(storage.read_json(root/'repeat/bundle.json')['capital_rejection_log']),1)

    def test_distinct_primary_fact_is_accepted_by_the_document_collector(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);raw=package(DFP_XML,'123456DFP31-12-2025v1.xml','155000_123456.pdf')
            source=root/'primary.zip';source.write_bytes(raw)
            entry={'path':str(source),'source':'https://official.test/primary','sha256':hashlib.sha256(raw).hexdigest(),'expected':EXPECTED}
            bundle=fixture_bundle();bundle['rejected_capital_evidence'][0]['record']['issued']='9007199254740994'
            report=capital.collect_document_capital(root/'output',[entry],[ANNUAL],bundle,pdf_extractor=lambda _: (DFP_TEXT,2))
            self.assertEqual(report['class_positions_accepted'],1)
            self.assertEqual(report['class_positions_filtered'],0)
            self.assertEqual(storage.read_json(root/'output/bundle.json')['capital'][0]['issued'],'9007199254740993')

    def test_legacy_capital_cli_cannot_reintroduce_a_rejected_fact(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);target=root/'data/market';target.mkdir(parents=True);(root/'data/raw').mkdir()
            bundle=fixture_bundle();storage.write_json(target/'bundle.json',bundle)
            raw=root/'data/raw'/ANNUAL['archive']
            with zipfile.ZipFile(raw,'w')as z:z.writestr('source.csv','preserved source fixture')
            fre=root/'fre.zip';fre.write_bytes(b'preserved FRE fixture')
            proposed=copy.deepcopy(bundle['rejected_capital_evidence'][0]['record'])
            proposed.update(document_id=ANNUAL['ID_DOC'],version='1',source='https://official.test/other-representation')
            argv=['fcf','market-capital','--fre-archive','2025='+str(fre)]
            with patch.object(capital,'ROOT',root),patch.object(storage,'ROOT',root),patch.object(cli,'execution_lock',return_value=nullcontext()),patch.object(sys,'argv',argv),patch('fcf.collection.read_indices',return_value=[]),patch('fcf.selection.select_documents',return_value=[ANNUAL]),patch('fcf.collection.read_csv_member',return_value=pd.DataFrame([{'raw':'source'}])),patch('fcf.selection.match_document',return_value=pd.DataFrame([{'raw':'source'}])),patch('fcf.market_batch.assets_at',return_value=bundle['assets']),patch.object(capital,'load_fre',return_value={}),patch.object(capital,'corroborate',return_value=([proposed],[])),redirect_stdout(io.StringIO()):
                cli.main()
            result=storage.read_json(target/'bundle.json')
            self.assertEqual(result['capital'],[])
            self.assertEqual(result['capital_collection']['class_positions_filtered'],1)
            self.assertEqual(len(result['capital_rejection_log']),1)
            self.assertEqual(result['rejected_capital_evidence'],bundle['rejected_capital_evidence'])
            self.assertTrue(raw.exists());self.assertTrue(fre.exists())

    def test_long_integer_facts_and_conflicts_do_not_round_at_28_digits(self):
        first=fixture_bundle()['rejected_capital_evidence'][0]['record']
        first.update(issued='1000000000000000000000000000001',treasury='0')
        second=dict(first,issued='1000000000000000000000000000002')
        self.assertNotEqual(capital.capital_record_id(first),capital.capital_record_id(second))
        self.assertNotEqual(capital.economic_capital_fact(first),capital.economic_capital_fact(second))
        representative,audit=capital.resolve_position_records([first,second])
        self.assertIsNone(representative);self.assertTrue(audit['conflict'])
