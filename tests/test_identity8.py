import unittest
from fcf.official_identity import b3_snapshot_assets
from fcf.market import validate_market
from test_core import market_fixture,doc


class OfficialIdentityTests(unittest.TestCase):
    def make(self,code='ABCD4',isin='BRABCDACNOR1'):
        return {'cnpj':'12345678000190','codeCVM':'123','lastDate':'13/11/2026 23:00:00','status':'A','otherCodes':[{'code':code,'isin':isin}]}
    def parse(self,payload):
        return b3_snapshot_assets(payload,{'cnpj':'12345678000190','cvm':'000123'},'https://sistemaswebb3-listados.b3.com.br/source','a'*64,'2026-11-15T01:00:00+00:00','https://www.b3.com.br/isin')
    def test_kind_comes_from_isin_even_when_ticker_suffix_differs(self):
        row=self.parse(self.make())[0]
        self.assertEqual((row['ticker'],row['kind']),('ABCD4','ON'))
        self.assertEqual((row['valid_from'],row['valid_to']),('2026-11-13','2026-11-14'))
        self.assertFalse(row['quantity_evidence'])
    def test_issuer_mismatch_is_not_an_identity(self):
        p=self.make();p['cnpj']='99999999000199'
        with self.assertRaisesRegex(ValueError,'outro_emissor'):self.parse(p)
    def test_non_equity_or_invalid_code_is_not_guessed(self):
        self.assertEqual(self.parse(self.make(code='N/A')),[])
        self.assertEqual(self.parse(self.make(isin='BRABCDCTF001')),[])
        self.assertEqual(self.parse(self.make(isin='BRABCDCTFOR1')),[])
    def test_registry_timestamp_is_never_a_future_effective_date(self):
        p=self.make();p['lastDate']='16/11/2026 23:00:00'
        with self.assertRaisesRegex(ValueError,'futura'):self.parse(p)
    def test_quote_before_documented_identity_period_does_not_complete_yield(self):
        capital,evidence=market_fixture();evidence['classes'][0]['identity_price_compatible']=False
        result=validate_market([capital],evidence,doc())
        self.assertFalse(result['checks']['identity']);self.assertIsNone(result['market_cap'])
