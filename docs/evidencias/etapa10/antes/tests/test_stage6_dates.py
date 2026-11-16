"""Data local, sessão efetiva e modo de coleta sem transformar cache em atualização."""
from datetime import datetime, timezone
from pathlib import Path
import tempfile
import unittest

import pandas as pd
from fcf.market_service import collect_yfinance
from fcf.market_clock import market_date_audit
from fcf.market_batch import build_evidence
from fcf.storage import ROOT,read_json,write_json
from fcf.market import validate_market
from fcf.yahoo import YFinanceProvider,normalize_history
from test_core import doc
from test_stage3_yfinance import FakeSDK,history,metadata,PARAMS,structured_assets
from test_stage4_market import fixture


class SessionDateTests(unittest.TestCase):
    def test_previous_session_end_does_not_approve_today_partial_bar(self):
        meta=metadata();meta['currentTradingPeriod']['regular']['end']=pd.Timestamp('2026-11-12T18:00:00-03:00')
        r=normalize_history(history(),'SYN3.SA',meta,PARAMS,'2026-11-13T17:00:00+00:00')
        self.assertNotIn('2026-11-13',[q['date'] for q in r['quotes']])

    def test_utc_next_day_still_uses_sao_paulo_session_date(self):
        r=normalize_history(history(),'SYN3.SA',metadata(),PARAMS,'2026-11-14T01:49:00+00:00')
        self.assertEqual(r['quotes'][-1]['date'],'2026-11-13')
        self.assertTrue(r['quotes'][-1]['split_reconciliation_complete'])

    def test_open_ended_cache_expires_at_local_day_rollover(self):
        with tempfile.TemporaryDirectory() as tmp:
            sdk=FakeSDK();p=YFinanceProvider(Path(tmp),sdk,clock=lambda:datetime(2026,11,14,1,tzinfo=timezone.utc),sleep=lambda _:None)
            p.fetch(['SYN3'],'2026-11-01','2026-11-17')
            p.clock=lambda:datetime(2026,11,14,4,tzinfo=timezone.utc)
            p.fetch(['SYN3'],'2026-11-01','2026-11-17')
            self.assertEqual(len(sdk.calls),2)

    def test_latest_only_refresh_preserves_retrospective_quotes(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)/'market';folder.mkdir()
            old={'ticker':'SYN3','date':'2025-12-30','requested_date':'2025-12-31','valuation_mode':'retrospective','price':999,'source':'preserved'}
            write_json(folder/'bundle.json',{'assets':structured_assets()+structured_assets('2026-11-13'),'yfinance_quotes':[old],'research_preserved':{'field':1}})
            p=YFinanceProvider(Path(tmp)/'cache',FakeSDK(),clock=lambda:datetime(2026,11,14,1,49,tzinfo=timezone.utc),sleep=lambda _:None)
            report=collect_yfinance(folder,[doc()],as_of='2026-11-13',provider=p,ensure_identities=False,modes=('latest',))
            b=read_json(folder/'bundle.json')
            self.assertEqual([q for q in b['yfinance_quotes'] if q['valuation_mode']=='retrospective'],[old])
            self.assertEqual(b['research_preserved'],{'field':1})
            self.assertEqual(report['valuation_modes'],['latest'])
            self.assertEqual({q['date'] for q in b['yfinance_quotes'] if q['valuation_mode']=='latest'},{'2026-11-13'})

    def test_subset_refresh_does_not_mark_other_quotes_as_current(self):
        def company(cnpj,ticker,day,at):
            return {'cnpj':cnpj,'market':{'classes':[{'class_id':'ON','ticker':ticker,'price':10,'price_date':day,'outstanding_exact':'100',
                'price_evidence':{'date':day,'collected_at':at,'session_completed':True,'requested_date':'2026-11-13'}}]}}
        values=[company('1','NEW3','2026-11-13','2026-11-14T01:30:00+00:00'),company('2','OLD3','2026-11-12','2026-11-13T17:00:00+00:00')]
        bundle={'yfinance_collection':{'requested_as_of':'2026-11-13','requested_symbols_list':['NEW3'],'attempts':[{'symbol':'NEW3.SA','collected_at':'2026-11-14T01:30:00+00:00','status':'ok'}],'statistics':{'network_queries':1,'succeeded':1}}}
        audit=market_date_audit(values,bundle,'2026-11-13','2026-11-14T01:49:00+00:00','cached')
        self.assertEqual(audit['run_local_date'],'2026-11-13')
        self.assertEqual(audit['execution_mode'],'cached_snapshot')
        self.assertEqual(audit['requested_close_observed_classes'],1)
        self.assertEqual(audit['prior_quote_classes'],1)
        self.assertFalse(audit['all_classes_requested_close_observed'])
        self.assertFalse(audit['calendar_certified'])

    def test_collection_inside_run_is_a_normal_observation(self):
        values=[{'cnpj':'1','market':{'classes':[{'class_id':'ON','ticker':'NEW3','price':10,'price_date':'2026-11-13','outstanding_exact':'100',
            'price_evidence':{'collected_at':'2026-11-14T01:30:00+00:00','session_completed':True}}]}}]
        audit=market_date_audit(values,{},'2026-11-13','2026-11-14T01:00:00+00:00','yfinance')
        self.assertEqual(audit['rows'][0]['freshness_status'],'requested_close_observed')

    def test_equal_day_provider_quotes_keep_newest_collected_provenance(self):
        d,capital,b=fixture('2026-11-13','2026-11-13','2026-11-14')
        old=[dict(q,ingestion_mode='provider',provider='yfinance',collected_at='2026-11-14T01:00:00+00:00',requested_date='2026-11-13') for q in b['quotes']]
        fresh=[dict(q,collected_at='2026-11-14T06:00:00+00:00',requested_date='2026-11-14') for q in old]
        b['quotes']=[];b['yfinance_quotes']=old+fresh
        e=build_evidence(b,d,[capital],'2026-11-14',True)
        self.assertEqual({c['price_evidence']['collected_at'] for c in e['classes']},{'2026-11-14T06:00:00+00:00'})

    def test_exact_documented_position_at_quote_date_avoids_later_interval(self):
        d,capital,b=fixture('2025-12-31','2025-12-30')
        b['capital'] += [dict(p,position_date='2025-12-30',valid_to='2025-12-30') for p in b['capital']]
        e=build_evidence(b,d,[capital]);r=validate_market([capital],e,d)
        self.assertEqual({c['position_date'] for c in e['classes']},{'2025-12-30'})
        self.assertTrue(r['checks']['events']);self.assertEqual(r['market_cap'],1300)

    def test_real_telebras_bank_position_is_used_at_the_same_quote_date(self):
        f=read_json(ROOT/'docs/evidencias/etapa6/telebras_same_quote_position_fixture.json')
        e=build_evidence(f['bundle'],f['document'],f['capital_raw'])
        r=validate_market(f['capital_raw'],e,f['document'])
        self.assertTrue(r['checks']['events'])
        self.assertTrue(r['checks']['quantities'])
        self.assertIsNotNone(r['market_cap'])
        self.assertEqual({c['position_date'] for c in e['classes']},{'2025-12-30'})


if __name__=='__main__':unittest.main()
