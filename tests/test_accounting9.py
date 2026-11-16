"""Regressões dirigidas ao erro material de exclusão da etapa 8."""
from pathlib import Path
from copy import deepcopy
from datetime import date,timedelta
import json
import unittest
import pandas as pd
from fcf.accounting import classify,analyze_cashflow
from fcf.reviews import validate_account_review,review_matches
from fcf.cash_components import component_breakdown
from test_core import cashframe,flow_row

ROOT=Path(__file__).resolve().parents[1]

class LeaseMixedRegressionTests(unittest.TestCase):
    def test_mixed_lease_asset_acquisition_is_not_wholly_excluded(self):
        self.assertEqual(classify('Adições do ativo imobilizado e arrendamento')[0],'ambiguous')

    def test_real_selected_dfc_cannot_publish_fcf_without_mixed_opening(self):
        frame=pd.read_csv(ROOT/'docs/evidencias/etapa9/smartfit/selected_annual_dfc.csv',sep=';',dtype=str)
        result=analyze_cashflow(frame)
        self.assertIsNone(result['fcf'])
        self.assertIn('capex_ambiguo:6.02.01',result['issues'])

    def test_isolated_lease_and_liability_payment_remain_outside_capex(self):
        for description in ['Arrendamentos','Pagamento de arrendamento','Pagamento do passivo de arrendamento',
                            'Amortização de arrendamentos de imóveis']:
            with self.subTest(description=description):self.assertEqual(classify(description)[0],'exclude')
        self.assertEqual(classify('Pagamento de arrendamentos e juros')[0],'exclude')
        self.assertEqual(classify('Pagamentos de arrendamentos e equipamentos')[0],'ambiguous')

    def test_explicit_non_cash_acquisition_is_not_cash_capex(self):
        for description in ['Aquisição de imobilizado sem efeito de caixa','Adições de ativos de direito de uso sem caixa']:
            with self.subTest(description=description):self.assertEqual(classify(description)[0],'exclude')

    def test_unknown_operating_asset_vocabulary_cannot_be_erased_by_lease_word(self):
        for description in ['Aquisição de tornos e arrendamentos','Compra de equipamentos de tomografia e arrendamento',
                            'Adições de outros ativos e arrendamento','Aquisições de licenças operacionais e arrendamentos']:
            with self.subTest(description=description):self.assertEqual(classify(description)[0],'ambiguous')

    def test_unidentified_investments_mixed_with_operating_assets_need_opening(self):
        self.assertEqual(classify('Aquisições de investimentos, imobilizados e intangivel')[0],'ambiguous')
        self.assertEqual(classify('Investimentos em imobilizado e intangível')[0],'include')
        for description in ['Aquisição de imobilizado e investimentos diversos','Aquisição de imobilizado e outros investimentos de capital']:
            self.assertEqual(classify(description)[0],'ambiguous')

    def test_explicit_zero_acquisition_is_not_blocked_by_its_unneeded_classification(self):
        frame=cashframe(flow_row('6.02.02','Aplicações financeiras','-900'))
        frame.loc[frame.CD_CONTA=='6.02.01',['DS_CONTA','VL_CONTA']]=['Adições ao imobilizado, intangível e investimentos','0']
        result=analyze_cashflow(frame)
        self.assertFalse(result['issues']);self.assertEqual(result['fcf'],100000)
        a=next(a for a in result['accounts'] if a['code']=='6.02.01')
        self.assertEqual(a['economic_decision'],'ambiguous');self.assertEqual(a['calculation_status'],'zero_no_impact')
        self.assertEqual(result['zero_capex_basis']['rule'],'explicit_operating_acquisition_declared_zero')

    def test_zero_other_without_operating_acquisition_does_not_infer_zero_capex(self):
        frame=cashframe(flow_row('6.02.02','Aplicações financeiras','-900'))
        frame.loc[frame.CD_CONTA=='6.02.01',['DS_CONTA','VL_CONTA']]=['Outros','0']
        self.assertIsNone(analyze_cashflow(frame)['fcf'])

    def test_zero_acquisition_does_not_resolve_unknown_nonzero_or_missing(self):
        for unknown in ['-1',None]:
            frame=cashframe(flow_row('6.02.02','Outros',unknown))
            frame.loc[frame.CD_CONTA=='6.02.01',['DS_CONTA','VL_CONTA']]=['Adições ao imobilizado, intangível e investimentos','0']
            self.assertIsNone(analyze_cashflow(frame)['fcf'])


class DocumentaryFcoConflictTests(unittest.TestCase):
    def review(self):
        return {'cnpj':'12345678000190','document_id':'100','reference':'2025-12-31','version':'1','statement':'DFC_MI_con',
            'accounts':{'6.01':{'decision':'ambiguous','documentary_conflict':True,'description':'Caixa operacional','raw_value':'100','scale':'MIL','currency':'REAL',
                'source':'https://example.test/selected','source_sha256':'a'*64,'location':'DFC anual','reason':'Fontes anuais do mesmo escopo divergem; sem precedência arbitrária.',
                'valid_until':(date.today()+timedelta(days=365)).isoformat(),'counterevidence':[{'cnpj':'12345678000190','reference':'2025-12-31',
                    'period_start':'2025-01-01','period_end':'2025-12-31','scope':'consolidated','raw_value':'101','scale':'MIL','currency':'REAL',
                    'file':'synthetic.pdf','sha256':'b'*64,'url':'https://example.test/counter','location':'DFC anual, coluna consolidada'}]}}}

    def test_same_scope_conflicting_fco_blocks_only_indicator_preserves_source_values(self):
        result=analyze_cashflow(cashframe(),self.review())
        self.assertEqual((result['fco'],result['capex']),(100000,30000));self.assertIsNone(result['fcf'])
        self.assertIn('fco_conflito_documental:6.01',result['issues'])
        self.assertTrue(next(a for a in result['accounts'] if a['code']=='6.01')['blocks_fcf'])

    def test_different_scope_period_unit_or_no_difference_is_not_a_valid_conflict(self):
        for key,value in [('scope','individual'),('reference','2024-12-31'),('period_end','2024-12-31'),('scale','UNIDADE'),('raw_value','100')]:
            review=self.review();review['accounts']['6.01']['counterevidence'][0][key]=value
            result=analyze_cashflow(cashframe(),review)
            self.assertIn('revisao_contabil_invalida:6.01',result['issues'])


class DocumentedComponentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frame=pd.read_csv(ROOT/'docs/evidencias/etapa9/smartfit/selected_annual_dfc.csv',sep=';',dtype=str)
        cls.original=json.loads((ROOT/'docs/evidencias/etapa9/smartfit/documented_account_reviews.json').read_text(encoding='utf-8'))[0]

    def setUp(self):
        self.review=deepcopy(self.original)
        self.review['accounts']['6.02.01']['valid_until']=(date.today()+timedelta(days=365)).isoformat()
        self.override=self.review['accounts']['6.02.01']
        self.row=self.frame[(self.frame.CD_CONTA=='6.02.01') & (self.frame.ORDEM_EXERC=='ÚLTIMO')].iloc[0].to_dict()

    def test_real_annual_document_opening_reconciles_and_reverses_wrong_positive_fcf(self):
        result=analyze_cashflow(self.frame,self.review)
        self.assertEqual((result['fco'],result['capex'],result['fcf']),(2092680000,2339120000,-246440000))
        self.assertFalse(result['issues'])
        a=next(a for a in result['accounts'] if a['code']=='6.02.01')
        self.assertEqual(a['raw_value'],self.row['VL_CONTA'])
        self.assertEqual(a['value_brl'],-2364219000)
        self.assertEqual(a['capex_contribution'],2322912000)
        self.assertEqual(sum(c['value_brl'] for c in a['component_review']['components']),a['value_brl'])
        self.assertEqual(a['component_review']['components'][1]['capex_contribution'],0)

    def test_other_document_or_statement_cannot_reuse_the_opening(self):
        doc={'CNPJ_CIA':self.review['cnpj'],'ID_DOC':self.review['document_id'],'DT_REFER':self.review['reference'],'VERSAO':self.review['version']}
        self.assertTrue(review_matches(self.review,doc,self.review['statement']))
        for key,value in [('ID_DOC','different'),('DT_REFER','2024-12-31'),('VERSAO','2'),('CNPJ_CIA','00000000000191')]:
            with self.subTest(key=key):self.assertFalse(review_matches(self.review,{**doc,key:value},self.review['statement']))
        self.assertFalse(review_matches(self.review,doc,'DFC_MI_ind'))

    def test_other_row_value_unit_period_version_or_company_is_rejected(self):
        for key,value in [('VL_CONTA','-2364220'),('ESCALA_MOEDA','UNIDADE'),('MOEDA','USD'),('VERSAO','2'),
                          ('DT_REFER','2024-12-31'),('DT_INI_EXERC','2024-01-01'),('DT_FIM_EXERC','2024-12-31'),
                          ('CNPJ_CIA','00.000.000/0001-91'),('CD_CVM','999999'),('CD_CONTA','6.02.99'),('ORDEM_EXERC','PENÚLTIMO')]:
            with self.subTest(key=key):self.assertFalse(validate_account_review(self.override,{**self.row,key:value},self.review))

    def test_incomplete_or_inconsistent_component_evidence_stays_pending(self):
        mutations=[lambda o:o['components'][0].update(raw_value='-2322913'),
                   lambda o:o['components'][1].update(id='ppe_cash'),
                   lambda o:o['components'][0].update(raw_value=None),
                   lambda o:o['components'][0].update(raw_value='NaN'),
                   lambda o:o['components'][0].update(scale='UNIDADE'),
                   lambda o:o['components'][0].update(nature='unidentified'),
                   lambda o:o['components'][0].update(cash_effect='non_cash'),
                   lambda o:o['components'][1].update(decision='include'),
                   lambda o:o['source_document'].update(scope='individual'),
                   lambda o:o.update(source_sha256=''),lambda o:o.update(source_file=''),
                   lambda o:o['binding'].update(document_id='different'),lambda o:o['components'].__setitem__(0,None)]
        for mutate in mutations:
            review=deepcopy(self.review);mutate(review['accounts']['6.02.01'])
            with self.subTest(mutation=mutations.index(mutate)):
                result=analyze_cashflow(self.frame,review)
                self.assertIsNone(result['fcf']);self.assertIn('revisao_contabil_invalida:6.02.01',result['issues'])

    def test_native_descendants_cannot_double_count_a_documentary_opening(self):
        frame=pd.concat([self.frame,pd.DataFrame([{**self.row,'CD_CONTA':'6.02.01.01','DS_CONTA':'Aquisição de imobilizado','VL_CONTA':'-2322912'}])],ignore_index=True)
        result=analyze_cashflow(frame,self.review)
        self.assertIsNone(result['fcf'])
        self.assertIn('capex_hierarquia_componentes_sobrepostos:6.02.01',result['issues'])

    def test_documented_gross_components_of_zero_net_are_not_labelled_no_impact(self):
        review=deepcopy(self.review);override=review['accounts']['6.02.01'];override['raw_value']='0'
        override['components'][0]['raw_value']='-2322912'
        override['components'][1].update(raw_value='2322912',nature='disposal_receipt',cash_effect='cash_inflow')
        frame=self.frame.copy();frame.loc[(frame.CD_CONTA=='6.02.01') & (frame.ORDEM_EXERC=='ÚLTIMO'),'VL_CONTA']='0'
        result=analyze_cashflow(frame,review)
        self.assertFalse(result['issues']);self.assertEqual(result['capex'],2339120000)
        a=next(a for a in result['accounts'] if a['code']=='6.02.01')
        self.assertTrue(a['declared_zero']);self.assertEqual(a['calculation_status'],'documented_components')
        self.assertEqual(a['zero_treatment'],'documented_gross_components')

    def zero_net_review(self):
        review=deepcopy(self.review);override=review['accounts']['6.02.01'];override['raw_value']='0'
        override['components'][1].update(raw_value='2322912',nature='disposal_receipt',cash_effect='cash_inflow')
        frame=self.frame.copy();frame.loc[(frame.CD_CONTA=='6.02.01') & (frame.ORDEM_EXERC=='ÚLTIMO'),'VL_CONTA']='0'
        return frame,review

    def test_zero_net_component_child_cannot_be_hidden_under_included_parent(self):
        frame,review=self.zero_net_review();override=review['accounts'].pop('6.02.01')
        frame.loc[(frame.CD_CONTA=='6.02.01') & (frame.ORDEM_EXERC=='ÚLTIMO'),'DS_CONTA']='Aquisição de imobilizado'
        child={**self.row,'CD_CONTA':'6.02.01.01','VL_CONTA':'0'}
        frame=pd.concat([frame,pd.DataFrame([child])],ignore_index=True);review['accounts']['6.02.01.01']=override
        result=analyze_cashflow(frame,review)
        self.assertIsNone(result['fcf']);self.assertIn('capex_hierarquia_inconsistente:6.02.01',result['issues'])

    def test_zero_net_component_receives_global_sign_block_and_is_not_observation(self):
        frame,review=self.zero_net_review()
        frame.loc[(frame.CD_CONTA=='6.02.02') & (frame.ORDEM_EXERC=='ÚLTIMO'),'VL_CONTA']='16208'
        result=analyze_cashflow(frame,review);self.assertIsNone(result['fcf'])
        self.assertIn('capex_conflito_de_sinal',result['issues'])
        account=next(a for a in result['accounts'] if a['code']=='6.02.01')
        self.assertTrue(account['blocks_fcf']);self.assertFalse(any(a['code']=='6.02.01' for a in result['observations']))

    def test_all_excluded_components_do_not_infer_zero_global_capex(self):
        review=deepcopy(self.review);review['accounts']['6.02.01']['components'][0].update(nature='financial_or_corporate',decision='exclude')
        frame=self.frame[~self.frame.CD_CONTA.eq('6.02.02')]
        result=analyze_cashflow(frame,review)
        self.assertIsNone(result['fcf']);self.assertIsNone(result['capex'])
        self.assertIn('capex_nao_identificado',result['issues'])


class MetadataProtectionTests(unittest.TestCase):
    def test_source_bytes_or_economic_decision_are_not_metadata_only_changes(self):
        import sys
        sys.path.insert(0,str(ROOT/'scripts'))
        from register_stage9_evidence import same_review_financial_facts
        before={'decision':'include','raw_value':'-100','scale':'MIL','currency':'REAL','source_sha256':'a'*64,'reason':'original'}
        self.assertTrue(same_review_financial_facts(before,{**before,'reason':'localizador corrigido'}))
        self.assertFalse(same_review_financial_facts(before,{**before,'source_sha256':'b'*64}))
        self.assertFalse(same_review_financial_facts(before,{**before,'raw_value':'-101'}))

    def test_invalid_fco_review_is_attributed_to_fco_in_requirements(self):
        from fcf.diagnostics import requirements_audit
        import test_api_pipeline as pipeline_tests
        pipeline_tests.PipelineAPITests.setUpClass();self.addCleanup(pipeline_tests.PipelineAPITests.tearDownClass)
        company=deepcopy(pipeline_tests.PipelineAPITests.result_data['companies'][0])
        company['flow']['fcf']=None;company['flow']['issues']=['revisao_contabil_invalida:6.01']
        company['issues'].append('revisao_contabil_invalida:6.01')
        row=requirements_audit([company])['rows'][0]
        self.assertFalse(row['fco_valid']);self.assertTrue(row['capex_valid'])


class AdditionalPrimaryReferenceTests(unittest.TestCase):
    def test_sao_martinho_annual_reference_with_documented_crop_and_contract_split(self):
        frame=pd.read_csv(ROOT/'docs/evidencias/etapa9/accounting/annual_inputs/51466860000156_157941_DFC_MI_con.csv',sep=';',dtype=str)
        before=json.loads((ROOT/'docs/evidencias/etapa9/antes/config/accounting_reviews.json').read_text(encoding='utf-8'))
        original=deepcopy(next(r for r in before if r['cnpj']=='51466860000156'))
        proposals=json.loads((ROOT/'docs/evidencias/etapa9/accounting/documented_account_reviews_v2.json').read_text(encoding='utf-8'))
        addition=next(r for r in proposals if r['cnpj']==original['cnpj']);original['accounts'].update(deepcopy(addition['accounts']))
        for review in original['accounts'].values():review['valid_until']=(date.today()+timedelta(days=365)).isoformat()
        result=analyze_cashflow(frame,original)
        self.assertFalse(result['issues']);self.assertEqual((result['fco'],result['capex'],result['fcf']),(3224879000,2626198000,598681000))
        account=next(a for a in result['accounts'] if a['code']=='6.02.09')
        self.assertEqual(account['value_brl'],-175966000);self.assertEqual(account['capex_contribution'],108102000)
        self.assertEqual(sum(c['value_brl'] for c in account['component_review']['components']),-175966000)

    def test_unifique_direct_customer_portfolios_are_separate_from_shares_and_interest(self):
        folder=ROOT/'docs/evidencias/etapa9/coverage'
        reviews=json.loads((folder/'unifique_component_review.json').read_text(encoding='utf-8'))
        review=deepcopy(reviews[0])
        for item in review['accounts'].values():item['valid_until']=(date.today()+timedelta(days=365)).isoformat()
        candidates=list((folder/'fixtures').glob('02255187000108*.csv'))
        self.assertEqual(len(candidates),1)
        frame=pd.read_csv(candidates[0],sep=';',dtype=str)
        result=analyze_cashflow(frame,review)
        self.assertFalse(result['issues']);self.assertEqual((result['fco'],result['capex'],result['fcf']),(553791000,352751000,201040000))
        account=next(a for a in result['accounts'] if a['code']=='6.02.01')
        self.assertEqual(account['capex_contribution'],12918000)
        self.assertEqual(sum(c['value_brl'] for c in account['component_review']['components']),-178498000)

if __name__=='__main__':unittest.main()
