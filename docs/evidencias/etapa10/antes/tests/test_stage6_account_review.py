"""A exclusão documentada de um ingresso não libera outras aquisições ambíguas."""
import unittest
import zipfile
from copy import deepcopy
from fcf.storage import ROOT,read_json
from fcf.collection import read_csv_member
from fcf.selection import match_document
from fcf.accounting import analyze_cashflow
from fcf.reviews import review_matches


class RestrictedReceiptReviewTests(unittest.TestCase):
    def test_sao_martinho_return_of_capital_is_excluded_but_other_gaps_remain(self):
        base=read_json(ROOT/'docs/evidencias/etapa6/baseline.json')
        run=read_json(ROOT/'data/runs'/base['runs']['current']/'results.json')
        c=next(c for c in run['companies'] if c['cnpj']=='51466860000156')
        with zipfile.ZipFile(ROOT/'data/raw'/c['document']['archive']) as archive:
            frame=read_csv_member(archive,f"dfp_cia_aberta_DFC_MI_con_{c['document']['archive'][-8:-4]}.csv")
        frame=match_document(frame,c['document'])
        matches=[r for r in read_json(ROOT/'config/accounting_reviews.json') if review_matches(r,c['document'],c['statement'])]
        # Este caso verifica a revisão PARCIAL de devolução de capital. As
        # revisões posteriores de plantio/Nova Egito têm outro teste dirigido.
        review=deepcopy(matches[0]) if len(matches)==1 else None
        if review:review['accounts']={'6.02.08':review['accounts']['6.02.08']}
        result=analyze_cashflow(frame,review)
        account=next(a for a in result['accounts'] if a['code']=='6.02.08')
        self.assertEqual(account['decision'],'exclude')
        self.assertIsNone(result['fcf'])
        self.assertIn('capex_ambiguo:6.02.03',result['issues'])
        self.assertIn('capex_ambiguo:6.02.09',result['issues'])
