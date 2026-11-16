"""Regressões de associação e intervalo: sintéticos, mais um recorte FCA real."""
import unittest

from fcf.storage import ROOT,read_json
from fcf.market_batch import build_evidence
from fcf.market import validate_market
from fcf.market_selection import compose_evidence
from test_core import doc,market_fixture


def fixture(position='2025-12-31',price_day='2025-12-31',valid_to=None):
    capital,evidence=market_fixture();d=doc();b={'assets':[],'capital':[],'quotes':[],'events':[]}
    for s in evidence['classes']:
        b['assets'].append({'cnpj':d['CNPJ_CIA'],'cvm':d['CD_CVM'],'class_id':s['class_id'],'kind':s['kind'],
             'ticker':s['ticker'],'valid_from':'2025-01-01','valid_to':'2026-12-31','source':s['identity_source'],'location':'Identidade sintética'})
        b['capital'].append({'cnpj':d['CNPJ_CIA'],'document_id':d['ID_DOC'],'reference':d['DT_REFER'],'version':d['VERSAO'],
             'class_id':s['class_id'],'kind':s['kind'],'issued':s['issued'],'treasury':s['treasury'],'scale':'1',
             'precision':'exact','source':'https://example.test/capital','location':'Posição sintética',
             'position_date':position,'valid_to':valid_to or position})
        b['quotes'].append({'ticker':s['ticker'],'date':price_day,'price':s['price'],'currency':'BRL','adjusted':'false',
             'source':s['price_source'],'location':'Fechamento sintético','ingestion_mode':'file_import'})
    return d,capital,b


def review(d,start,end):
    return {'cnpj':d['CNPJ_CIA'],'document_id':d['ID_DOC'],'reference':d['DT_REFER'],
            'from_date':start,'to_date':end,'status':'verified','source':'https://example.test/event-review',
            'location':'Intervalo sintético documentado','reason':'Revisão explícita de todas as classes no intervalo; não inferência de resposta vazia'}


class MarketStage4Tests(unittest.TestCase):
    def test_real_revee_overlapping_records_are_one_class_not_two(self):
        real=read_json(ROOT/'docs/evidencias/etapa4/market_identity_revee.json')
        b={'assets':real['assets']}
        e=build_evidence(b,real['document'],real['capital'],'2026-11-13',True)
        self.assertEqual(len(e['classes']),1)
        self.assertEqual(e['classes'][0]['ticker'],'RVEE3')
        result=validate_market(real['capital'],e,real['document'],valuation_date='2026-11-13')
        self.assertTrue(result['checks']['identity'])
        self.assertIsNone(result['market_cap'])  # deduplicar identidade não inventa capital/preço
        self.assertEqual(len(e['classes'][0]['identity_records']),2)

    def test_different_tickers_of_same_class_remain_unresolved(self):
        d,capital,b=fixture();other=dict(b['assets'][0],ticker='OTHER3')
        b['assets'].append(other)
        result=validate_market([capital],build_evidence(b,d,[capital]),d)
        self.assertFalse(result['checks']['identity']);self.assertIsNone(result['market_cap'])

    def test_zero_outstanding_class_does_not_create_missing_price_interval(self):
        d,capital,b=fixture()
        capital.update(QT_ACAO_PREF_TESOURO='50',QT_ACAO_TOTAL_TESOURO='60')
        b['capital'][1]['treasury']=50
        b['quotes']=b['quotes'][:1]
        e=build_evidence(b,d,[capital]);result=validate_market([capital],e,d)
        self.assertTrue(result['checks']['events'])
        self.assertTrue(result['checks']['prices'])
        self.assertEqual(result['market_cap'],900)

    def test_review_covers_position_to_actual_close_not_requested_calendar_day(self):
        d,capital,b=fixture('2026-11-10','2026-11-12','2026-11-12')
        b['events']=[review(d,'2026-11-10','2026-11-12')]
        e=build_evidence(b,d,[capital],'2026-11-13',True)
        result=validate_market([capital],e,d,valuation_date='2026-11-13')
        self.assertTrue(result['checks']['events'])
        self.assertEqual(result['market_cap'],1300)

    def test_review_must_also_cover_quantity_position_not_only_quotes(self):
        d,capital,b=fixture('2026-11-10','2026-11-12','2026-11-12')
        b['events']=[review(d,'2026-11-12','2026-11-13')]
        result=validate_market([capital],build_evidence(b,d,[capital],'2026-11-13',True),d,valuation_date='2026-11-13')
        self.assertFalse(result['checks']['events']);self.assertIsNone(result['market_cap'])

    def test_irrelevant_review_does_not_mask_applicable_documented_interval(self):
        d,capital,b=fixture('2026-11-10','2026-11-12','2026-11-12')
        b['events']=[review(d,'2025-12-30','2025-12-31'),review(d,'2026-11-10','2026-11-12')]
        result=validate_market([capital],build_evidence(b,d,[capital],'2026-11-13',True),d,valuation_date='2026-11-13')
        self.assertTrue(result['checks']['events']);self.assertEqual(result['market_cap'],1300)

    def test_invalid_imported_price_does_not_mask_valid_same_day_alternative(self):
        d,capital,b=fixture()
        good=dict(b['quotes'][0],provider='yfinance',ingestion_mode='provider')
        b['quotes'][0]['price']=0;b['yfinance_quotes']=[good]
        result=validate_market([capital],build_evidence(b,d,[capital]),d)
        self.assertTrue(result['checks']['prices']);self.assertEqual(result['market_cap'],1300)
        self.assertEqual(result['classes'][0]['price_provider'],'yfinance')
        self.assertTrue(any(q['price']==0 for q in result['classes'][0]['alternative_quotes']))

    def test_mixed_current_position_cannot_be_used_as_annual_position(self):
        d,capital,b=fixture();b['capital'][1]['position_date']='2026-11-12'
        b['capital'][1]['valid_to']='2026-11-12'
        result=validate_market([capital],build_evidence(b,d,[capital]),d)
        self.assertFalse(result['checks']['capital_date']);self.assertIsNone(result['market_cap'])

    def test_blank_optional_dates_use_annual_reference_not_unlimited_validity(self):
        d,capital,b=fixture()
        for p in b['capital']:p.update(position_date='',valid_to='')
        e=build_evidence(b,d,[capital]);result=validate_market([capital],e,d)
        self.assertEqual(e['position_date'],d['DT_REFER'])
        self.assertEqual(e['position_valid_to'],d['DT_REFER'])
        self.assertEqual(result['market_cap'],1300)
        for q in b['quotes']:q['date']='2026-11-12'
        latest=validate_market([capital],build_evidence(b,d,[capital],'2026-11-13',True),d,valuation_date='2026-11-13')
        self.assertFalse(latest['checks']['capital_date']);self.assertIsNone(latest['market_cap'])

    def test_documented_position_and_quote_on_same_prior_day_need_no_later_interval(self):
        d,capital,b=fixture('2025-12-30','2025-12-30')
        result=validate_market([capital],build_evidence(b,d,[capital]),d)
        self.assertTrue(result['checks']['events'])
        self.assertTrue(result['checks']['capital_date'])
        self.assertEqual(result['market_cap'],1300)

    def test_legacy_composition_must_not_overwrite_explicit_future_position(self):
        for scope in ['company','class']:
            with self.subTest(scope=scope):
                capital,legacy=market_fixture()
                if scope=='company':legacy['position_date']='2026-11-12'
                else:legacy['classes'][0]['position_date']='2026-11-12'
                e=compose_evidence({},doc(),[capital],legacy)
                result=validate_market([capital],e,doc())
                self.assertFalse(result['checks']['capital_date']);self.assertIsNone(result['market_cap'])


if __name__=='__main__':unittest.main()
