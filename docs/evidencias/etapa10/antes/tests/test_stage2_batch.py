"""Casos sintéticos de contrato e conferências reais dos snapshots identificados."""
import copy,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import httpx
from fcf.market_batch import BrapiProvider,build_evidence,import_tables,collect_identities
from fcf.market import validate_market
from fcf.statements import select_statement
from fcf.reviews import validate_account_review,review_matches
from fcf.storage import ROOT,read_json,latest_run
from fcf.api import app,registry_bucket
from fastapi.testclient import TestClient
from test_core import market_fixture,doc,cashframe


class ProviderContractTests(unittest.TestCase):
    def provider(self,code,payload):
        client=httpx.Client(transport=httpx.MockTransport(lambda request:httpx.Response(code,json=payload,request=request)))
        self.addCleanup(client.close)
        return BrapiProvider(client=client)

    def test_batch_real_recorded_raw_prices(self):
        payload=read_json(ROOT/'docs/evidencias/etapa2/brapi_v2_raw_demo.json')
        # Snapshot wrapper da pesquisa pode incluir envelope tool; o conteúdo é JSON primário.
        if 'payload' in payload:payload=payload['payload']
        result=self.provider(200,payload).fetch(['PETR4','VALE3','ITUB4'],'2025-12-30','2025-12-30')
        self.assertEqual({q['ticker']:q['price'] for q in result['quotes']},{'PETR4':30.82,'VALE3':71.96,'ITUB4':39.23})

    def test_adjusted_close_cannot_replace_raw(self):
        result=self.provider(200,{'results':[{'symbol':'SYN3','data':{'historicalDataPrice':[{'date':1767052800,'close':10,'adjustedClose':9}]}}]}).fetch(['SYN3'],'2025-12-30','2025-12-30')
        self.assertFalse(result['quotes']);self.assertEqual(result['unavailable'][0]['reason'],'raw_price_unavailable')

    def test_auth_rate_limit_and_network_failure_distinct(self):
        self.assertEqual(self.provider(401,{}).fetch(['X'],'2025-12-30','2025-12-30')['status'],'credential_required')
        self.assertEqual(self.provider(429,{}).fetch(['X'],'2025-12-30','2025-12-30')['status'],'temporary_failure')
        self.assertEqual(self.provider(404,{}).fetch(['X'],'2025-12-30','2025-12-30')['status'],'no_history')
        self.assertEqual(self.provider(200,{'results':[]}).fetch(['X'],'2025-12-30','2025-12-30')['quotes'],[])

    def test_renamed_symbol_requires_reconciliation(self):
        r=self.provider(200,{'results':[{'requestedSymbol':'OLD3','symbol':'NEW3','changed':True}]}).fetch(['OLD3'],'2025-12-30','2025-12-30')
        self.assertFalse(r['quotes'])


class BatchAndReviewsTests(unittest.TestCase):
    def test_official_fca_multiple_issuers_no_suffix_inference(self):
        with tempfile.TemporaryDirectory() as tmp:
            collect_identities(2025,Path(tmp),ROOT/'docs/evidencias/etapa2/cvm_fca2025.zip')
            rows=read_json(Path(tmp)/'bundle.json')['assets']
        for ticker,cnpj,kind in [('TIMS3','02421421000111','ON'),('WEGE3','84429695000111','ON'),('PETR4','33000167000101','PN')]:
            self.assertTrue(any(a['ticker']==ticker and a['cnpj']==cnpj and a['kind']==kind for a in rows))
        self.assertGreater(len({a['cnpj'] for a in rows}),300)
        self.assertFalse(any(a['ticker']=='TAEE11' for a in rows))
        self.assertTrue(any(a['class_id']=='PNB' for a in rows))

    def test_partial_identity_does_not_revert_to_generic_unresolved(self):
        c,e=market_fixture();e.pop('capital_scale');e.pop('events_review');e['classes'][0].pop('price')
        r=validate_market([c],e,doc())
        self.assertTrue(r['checks']['identity']);self.assertNotIn('identidade_ativo_classe_nao_verificada',r['issues'])
        self.assertIsNone(r['market_cap'])

    def test_explicit_exact_reconciliation_keeps_both_precisions(self):
        c,e=market_fixture();e['capital_scale']=None
        e['exact_capital_override']={'source':'https://example.test/report','location':'nota do teste sintético','reason':'Fonte com contagens exatas','raw_values':dict(c)}
        e['classes'][0]['issued']=101
        r=validate_market([c],e,doc());self.assertTrue(r['checks']['quantities'])
        self.assertEqual(r['capital_reconciliation']['raw'][0],c)
        e['exact_capital_override']['raw_values']['QT_ACAO_ORDIN_CAP_INTEGR']='99'
        self.assertIsNone(validate_market([c],e,doc())['market_cap'])

    def test_reviews_expire_and_bind_to_source_value(self):
        row=cashframe().iloc[2].to_dict()
        r={'decision':'include','source':'https://example.test','location':'DFC sintética','reason':'teste','description':row['DS_CONTA'],
           'raw_value':row['VL_CONTA'],'scale':row['ESCALA_MOEDA'],'currency':row['MOEDA'],'valid_until':'2099-01-01'}
        self.assertTrue(validate_account_review(r,row))
        r['raw_value']='-31';self.assertFalse(validate_account_review(r,row))
        r['raw_value']=row['VL_CONTA'];r['valid_until']='2020-01-01';self.assertFalse(validate_account_review(r,row))

    def test_structured_import_duplicate_rejected_and_missing_table_preserved(self):
        from fcf.storage import write_json
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp);(path/'input').mkdir();write_json(path/'dest/bundle.json',{'assets':[{'ticker':'SYN3'}],'manifest':{'identity_collection':{'sha256':'synthetic'}}})
            import_tables(path/'input',path/'dest')
            self.assertEqual(read_json(path/'dest/bundle.json')['assets'][0]['ticker'],'SYN3')
            self.assertEqual(read_json(path/'dest/bundle.json')['manifest']['identity_collection']['sha256'],'synthetic')
            (path/'input/quotes.csv').write_text('ticker,date,price,currency,adjusted,source,location\nSYN3,2025-12-30,10,BRL,false,https://example.test,p1\nSYN3,2025-12-30,10,BRL,false,https://example.test,p1\n',encoding='utf-8')
            with self.assertRaises(ValueError):import_tables(path/'input',path/'dest')

    def test_scope_review_cannot_apply_to_other_version(self):
        r=read_json(ROOT/'config/statement_reviews.json')[0];d=doc();d.update(CNPJ_CIA=r['cnpj'],DT_REFER=r['reference'],VERSAO='2',ID_DOC=r['document_id'])
        result=select_statement({'DFC_MI_con':cashframe()},cashframe(),d,r)
        self.assertIn('revisao_demonstracao_invalida_ou_expirada',result['issues'])

    def test_registry_filters(self):
        self.assertEqual([registry_bucket(s) for s in ['ATIVO','CANCELADA','SUSPENSO','Não informado']],['active','cancelled','suspended','unknown'])


class Stage2RealRunTests(unittest.TestCase):
    def test_registry_api_partitions_real_universe(self):
        r=latest_run();client=TestClient(app);total=0
        with patch('fcf.api.latest_run',return_value=r):
            for bucket in ['active','cancelled','suspended','unknown']:
                response=client.get('/api/companies',params={'registry':bucket,'limit':2000})
                self.assertEqual(response.status_code,200)
                payload=response.json();total+=payload['total']
                self.assertTrue(all(registry_bucket(c['registry_status'])==bucket for c in payload['items']))
        self.assertEqual(total,r['universe'])

    def test_full_run_reconciliation_and_multiple_real_results(self):
        r=latest_run()
        if not r.get('coverage'):self.skipTest('Execute processamento etapa2')
        self.assertEqual(r['universe'],r['pending']+r['calculated'])
        self.assertEqual(len({c['cnpj'] for c in r['companies']}),r['universe'])
        self.assertGreater(r['coverage']['identity'],300)
        c={c['cnpj']:c for c in r['companies']}
        self.assertEqual(c['02421421000111']['flow']['fco'],13440069000)
        self.assertIsNone(c['02421421000111']['flow']['fcf'])
        self.assertEqual(c['84429695000111']['flow']['fcf'],3759712000)
        self.assertGreater(c['84429695000111']['yield_percent'],0)
        self.assertIsNone(c['33592510000154']['market']['market_cap'])
        self.assertTrue(c['33592510000154']['market']['checks']['quantities'])
        p=c['33000167000101'];self.assertEqual(p['flow']['fcf'],91619000000)
        self.assertAlmostEqual(p['market']['market_cap'],410254648612.52,places=2)
