"""Fatos de tesouraria mensal nunca viram emitidas ou ponte além do mês."""
from pathlib import Path
from copy import deepcopy
import json,unittest
from fcf.cvm_monthly import parse_own_monthly,covers_treasury_invariance
ROOT=Path(__file__).resolve().parents[1]
FOLDER=ROOT/'docs/evidencias/etapa10/latest/fixtures'

class MonthlyOwnScopeTests(unittest.TestCase):
    def proof(self,cnpj):
        source=next(r for r in json.loads((FOLDER/'manifest.json').read_text(encoding='utf-8')) if r['cnpj']==cnpj)
        pages=json.loads((ROOT/source['fixture_file']).read_text(encoding='utf-8'))
        return source,pages,parse_own_monthly(pages,cnpj,[source['ipe']['Nome_Companhia']],source['ipe']['Data_Referencia'][:7])

    def test_real_issuer_zero_is_explicit_and_confined_to_october(self):
        _,_,proof=self.proof('35654688000108');form=proof['forms'][0]
        self.assertEqual(form['closing'],{'ON':0});self.assertEqual(form['period_end'],'2026-10-31')
        self.assertTrue(covers_treasury_invariance(form,'ON','2026-10-01','2026-10-30'))
        self.assertFalse(covers_treasury_invariance(form,'ON','2026-10-30','2026-11-13'))
        self.assertFalse(proof['issued_supported']);self.assertFalse(proof['automatic_capital_transport'])

    def test_submission_date_does_not_become_position_date(self):
        source,_,proof=self.proof('02255187000108');form=proof['forms'][0]
        self.assertEqual(source['ipe']['Data_Entrega'],'2026-11-05')
        self.assertEqual(form['period_end'],'2026-10-31');self.assertEqual(form['closing']['ON'],9642952)
        self.assertFalse(covers_treasury_invariance(form,'PNB','2026-10-30','2026-10-31'))

    def test_consolidated_or_subsidiary_holder_is_not_issuer_treasury(self):
        _,_,proof=self.proof('08467115000100');form=proof['forms'][0]
        self.assertEqual(form['holder_cnpj'],'00001180000126')
        self.assertFalse(form['own_issuer']);self.assertFalse(form['treasury_month_invariance_supported'])

    def test_real_operations_and_changed_balance_are_not_invariance(self):
        _,_,proof=self.proof('09295063000197');form=proof['forms'][0]
        self.assertEqual(form['opening']['ON'],790428);self.assertEqual(form['closing']['ON'],846928)
        self.assertFalse(form['declares_no_operations']);self.assertFalse(form['treasury_month_invariance_supported'])

    def test_missing_count_remains_missing(self):
        source,pages,_=self.proof('35654688000108')
        pages=deepcopy(pages);pages[0]['text']=pages[0]['text'].replace('ON 0','ON ')
        proof=parse_own_monthly(pages,source['cnpj'],[source['ipe']['Nome_Companhia']])
        self.assertEqual(proof['forms'][0]['closing'],{})
        self.assertFalse(proof['forms'][0]['treasury_month_invariance_supported'])

    def test_wrong_month_or_issuer_name_does_not_match(self):
        source,pages,_=self.proof('35654688000108')
        for names,month in [(['OUTRA COMPANHIA S.A.'],'2026-10'),([source['ipe']['Nome_Companhia']],'2026-09')]:
            proof=parse_own_monthly(pages,source['cnpj'],names,month)
            self.assertFalse(proof['forms'][0]['treasury_month_invariance_supported'])

    def test_same_endpoints_without_explicit_no_operations_is_not_proof(self):
        source,pages,_=self.proof('35654688000108');pages=deepcopy(pages)
        pages[0]['text']=pages[0]['text'].replace('(X)','( )')
        proof=parse_own_monthly(pages,source['cnpj'],[source['ipe']['Nome_Companhia']])
        self.assertEqual(proof['forms'][0]['opening'],proof['forms'][0]['closing'])
        self.assertFalse(proof['forms'][0]['treasury_month_invariance_supported'])

    def test_invalid_grouping_is_not_repaired_or_rounded(self):
        source,pages,_=self.proof('02255187000108');pages=deepcopy(pages)
        pages[0]['text']=pages[0]['text'].replace('9.642.952','9.64.952')
        proof=parse_own_monthly(pages,source['cnpj'],[source['ipe']['Nome_Companhia']])
        self.assertEqual(proof['forms'][0]['closing'],{})
        self.assertFalse(proof['forms'][0]['treasury_month_invariance_supported'])

    def test_conflicting_own_forms_in_same_document_do_not_get_precedence(self):
        source,pages,_=self.proof('35654688000108');other=deepcopy(pages[0])
        other['text']=other['text'].replace('ON 0','ON 10')
        proof=parse_own_monthly(pages+[other],source['cnpj'],[source['ipe']['Nome_Companhia']])
        self.assertEqual(len(proof['forms']),2)
        self.assertTrue(all(not f['treasury_month_invariance_supported'] for f in proof['forms']))
        self.assertTrue(all('saldos_proprios_conflitantes_no_documento' in f['issues'] for f in proof['forms']))

    def test_continuation_pages_keep_holders_separate_without_repeated_header(self):
        _,_,proof=self.proof('02351877000152')
        own=[f for f in proof['forms'] if f['own_issuer']]
        self.assertEqual(len(proof['forms']),4);self.assertEqual(len(own),1)
        self.assertEqual(own[0]['closing'],{'ON':7394011})
        self.assertFalse(own[0]['treasury_month_invariance_supported'])
        self.assertEqual(proof['forms'][1]['holder_cnpj'],'14338304000178')
        self.assertEqual(proof['forms'][1]['closing'],{'ON':469})

    def test_own_on_and_pn_are_not_added_to_subsidiary_holdings(self):
        _,_,proof=self.proof('60746948000112')
        self.assertEqual(proof['forms'][0]['closing'],{'ON':15444600,'PN':16042300})
        self.assertFalse(proof['forms'][1]['own_issuer'])
        self.assertFalse(proof['forms'][1]['declares_no_operations'])

    def test_same_endpoints_do_not_override_conflicting_operation_declarations(self):
        source,pages,_=self.proof('35654688000108');other=deepcopy(pages[0])
        other['text']=other['text'].replace('(X)','( )').replace('( ) ocorreram','(X) ocorreram')
        proof=parse_own_monthly(pages+[other],source['cnpj'],[source['ipe']['Nome_Companhia']])
        self.assertTrue(all(not f['treasury_month_invariance_supported'] for f in proof['forms']))
        self.assertTrue(all('declaracoes_proprias_de_operacao_conflitantes' in f['issues'] for f in proof['forms']))

if __name__=='__main__':unittest.main()
