"""Uma nova representação física não reabilita um fato de capital rejeitado."""
from pathlib import Path
from unittest.mock import patch
from contextlib import nullcontext
import copy,hashlib,importlib.util,json,sys,tempfile,unittest

SCRIPT=Path(__file__).resolve().parents[1]/'scripts/register_stage8_evidence.py'
spec=importlib.util.spec_from_file_location('register_stage8_reviewed',SCRIPT)
registration=importlib.util.module_from_spec(spec);spec.loader.exec_module(registration)


def point(cnpj,class_id,issued,treasury):
    return {'cnpj':cnpj,'class_id':class_id,'issued':issued,'treasury':treasury,'scale':'1',
        'position_date':'2025-12-31','reference':'2025-12-31','version':'1','document_id':'annual',
        'capital_document_id':'old-source-document','capital_record_id':'old-record',
        'source':'https://official.test/old','location':'old physical2','precision':'exact_override'}


WITHDRAWN=[point('07047251000170','PNA','32899995','0'),
           point('92749225000163','PNA','338801','0'),
           point('61065751000180','ON','20272198','245081'),
           point('58430828000160','ON','230984962','2227160')]


class CapitalRegistrationTests(unittest.TestCase):
    def test_accounting_conflict_leaves_active_bundle_and_config_unchanged(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);(root/'data/market').mkdir(parents=True);(root/'config').mkdir()
            proof=root/'primary-extract.txt';proof.write_text('Extrato da fonte primária revisada.',encoding='utf8')
            support={'file':'primary-extract.txt','sha256':hashlib.sha256(proof.read_bytes()).hexdigest()}
            capital=point('12345678000190','ON','2000','0');capital['supporting_sources']=[support]
            event={k:capital[k] for k in ['cnpj','document_id','reference','version','class_id']}
            event.update(status='verified',source='https://official.test/monthly',location='physical1',
                reason='Nenhuma operação no intervalo declarado.',from_date='2025-12-30',to_date='2025-12-31',
                evidence_kind='capital_invariance',quantities=['issued','treasury'],supporting_sources=[support],
                expected_position={'position_date':'2025-12-31','issued':'2000','treasury':'0'})
            prior={k:capital[k] for k in ['cnpj','document_id','reference','version']}
            prior.update(statement='DFC_MI_con',accounts={'6.02.01':{'classification':'capex'}})
            conflicting=copy.deepcopy(prior);conflicting['accounts']['6.02.01']={'classification':'not_capex'}
            conflicting['supporting_sources']=[support]
            files={'data/market/bundle.json':{'capital':[],'events':[]},'config/accounting_reviews.json':[prior],
                   'capital.json':{'capital':[capital]},'events.json':[event],'reviews.json':[conflicting]}
            for name,value in files.items():(root/name).write_text(json.dumps(value),encoding='utf8')
            bundle_path=root/'data/market/bundle.json';config_path=root/'config/accounting_reviews.json'
            bundle_before=bundle_path.read_bytes();config_before=config_path.read_bytes()
            annual={'CNPJ_CIA':capital['cnpj'],'CD_CVM':'123456','ID_DOC':'annual','DT_REFER':'2025-12-31','VERSAO':'1'}
            argv=['register','--capital',str(root/'capital.json'),'--events',str(root/'events.json'),
                  '--reviews',str(root/'reviews.json'),'--label','invalid-accounting']
            with patch.object(registration,'ROOT',root),patch.object(registration,'latest_run',return_value={'companies':[{'cnpj':capital['cnpj'],'document':annual}]}),patch.object(registration,'execution_lock',return_value=nullcontext()),patch.object(sys,'argv',argv):
                with self.assertRaisesRegex(ValueError,'Revisão conflitante'):
                    registration.main()
            self.assertEqual(bundle_path.read_bytes(),bundle_before)
            self.assertEqual(config_path.read_bytes(),config_before)
            self.assertFalse((root/'docs/evidencias/etapa8/registered_invalid-accounting.json').exists())

    def bundle(self,rows=WITHDRAWN):
        return {'capital':[],'rejected_capital_evidence':[{'record':copy.deepcopy(r),
            'status':'rejected_for_valuation','review_file':'official_documentary_review.json'}for r in rows]}

    def test_all_four_withdrawals_stay_rejected_under_new_file_hash_and_ids(self):
        for old in WITHDRAWN:
            changed=dict(old,document_id='other-annual',capital_document_id='new-source-document',
                capital_record_id='new-record',source='https://official.test/new',location='new physical99',
                source_sha256='b'*64,precision='exact')
            with self.subTest(cnpj=old['cnpj']),self.assertRaisesRegex(ValueError,'previamente rejeitado'):
                registration.reject_withdrawn_capital([changed],self.bundle())

    def test_equivalent_scale_and_masked_identity_cannot_bypass_the_withdrawal(self):
        old=point('12345678000190','ON','2000','1000')
        changed=dict(old,cnpj='12.345.678/0001-90',class_id='on',issued='2',treasury='1',scale='1000')
        with self.assertRaisesRegex(ValueError,'previamente rejeitado'):
            registration.reject_withdrawn_capital([changed],self.bundle([old]))

    def test_freeform_conflict_resolution_is_not_reviewed_evidence(self):
        changed=dict(WITHDRAWN[0],conflict_resolution={'status':'verified','reason':'Resolvido','source':'https://official.test/new'})
        with self.assertRaisesRegex(ValueError,'previamente rejeitado'):
            registration.reject_withdrawn_capital([changed],self.bundle())

    def test_distinct_documented_subclass_quantity_can_be_registered(self):
        corrected=dict(WITHDRAWN[0],issued='31210514',capital_document_id='correct-annual-note',
                       source='https://official.test/correct-primary',location='note22.1 physical104')
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);proof=root/'primary-extract.txt'
            proof.write_text('31/12/2025: PNA31.210.514; PNB1.689.481; PNtotal32.899.995; tesouraria0.',encoding='utf8')
            corrected['unit_evidence']={'file':'primary-extract.txt','sha256':hashlib.sha256(proof.read_bytes()).hexdigest()}
            with patch.object(registration,'ROOT',root):
                self.assertEqual(len(registration.source_files(corrected,root)),1)
                registration.reject_withdrawn_capital([corrected],self.bundle())

    def test_invalid_scale_cannot_disguise_the_same_factual_scope(self):
        for scale in [None,'NaN','0','-1','100']:
            with self.subTest(scale=scale),self.assertRaisesRegex(ValueError,'sem data/escala/quantidades válidas'):
                registration.reject_withdrawn_capital([dict(WITHDRAWN[0],scale=scale)],self.bundle())

    def test_event_conflict_is_not_released_by_truthy_freeform_text(self):
        event={'cnpj':'12345678000190','conflict_resolution':'Confirmado e resolvido'}
        with self.assertRaisesRegex(ValueError,'revisão documental verificável'):
            registration.validate_conflict_resolution(event,[{'status':'conflict'}])

    def test_event_conflict_accepts_only_a_bound_physical_documentary_review(self):
        event={'cnpj':'12345678000190','document_id':'annual','reference':'2025-12-31','version':'1',
               'class_id':'ON','from_date':'2025-12-30','to_date':'2025-12-31'}
        conflict={'cnpj':event['cnpj'],'document_id':'annual','scenario':'current','status':'conflict','issue':'quantidades divergentes'}
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);proof=root/'official-primary.txt';proof.write_text('Extrato da fonte primária revisada.',encoding='utf8')
            review=dict(event,status='verified',review_kind='documentary_conflict_resolution',reason='A nota esclarece a divergência.',
                supporting_sources=[{'file':'official-primary.txt','sha256':hashlib.sha256(proof.read_bytes()).hexdigest()}],
                resolved_conflict_sha256=[registration.conflict_fingerprint(conflict)])
            path=root/'review.json';path.write_text(json.dumps(review),encoding='utf8')
            proposed=dict(event,conflict_resolution={'review_file':'review.json','review_sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
            with patch.object(registration,'ROOT',root):
                self.assertEqual(len(registration.validate_conflict_resolution(proposed,[conflict])),2)
                with self.assertRaisesRegex(ValueError,'outro emissor/documento/classe/intervalo'):
                    registration.validate_conflict_resolution(dict(proposed,to_date='2026-11-13'),[conflict])
