"""Contratos SINTÉTICOS offline; consultas reais são evidenciadas separadamente."""
import copy
import gzip
import hashlib
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pandas as pd
from fastapi.testclient import TestClient

from fcf.api import app
from fcf.capital import corroborate, quantity
from fcf.accounting import classify
from fcf.market import validate_market
from fcf.market_batch import build_evidence
from fcf.market_selection import compose_evidence, trading_status
from fcf.market_service import collect_yfinance
from fcf.storage import ROOT,latest_run,read_json, write_json
from fcf.yahoo import YFinanceProvider, normalize_history, split_frames
from test_core import doc, market_fixture


NOW=datetime(2026,11,13,17,tzinfo=timezone.utc)  # 14h em São Paulo: pregão em curso
PARAMS={'start':'2025-12-01','end':'2026-11-14','auto_adjust':False,'actions':True}


def history():
    return pd.DataFrame({'Close':[50.0,50.0,100.0,101.0],
                         'Adj Close':[40.0,41.0,90.0,91.0],
                         'Stock Splits':[0.0,2.0,0.0,0.0]},
                        index=pd.to_datetime(['2025-12-30','2026-02-02','2026-11-12','2026-11-13']))


def metadata(symbol='SYN3.SA'):
    return {'currency':'BRL','symbol':symbol,'instrumentType':'EQUITY','exchangeName':'SAO',
            'exchangeTimezoneName':'America/Sao_Paulo',
            'currentTradingPeriod':{'regular':{'end':pd.Timestamp('2026-11-13T18:00:00-03:00')}}}


class FakeSDK:
    __version__='synthetic-1'
    def __init__(self,errors=None,frame=None):
        self.calls=[];self.errors=list(errors or []);self.frame=history() if frame is None else frame
    def Ticker(self,symbol):
        parent=self
        class Ticker:
            def history(self,**params):
                parent.calls.append((symbol,params))
                if parent.errors:raise parent.errors.pop(0)
                return parent.frame.copy()
            def get_history_metadata(self):return metadata(symbol)
            def get_info(self):return {'symbol':symbol,'currency':'BRL','marketCap':1000000,'sharesOutstanding':9999}
            def get_shares_full(self,**params):return pd.Series([9999],index=[pd.Timestamp('2026-11-12')])
        return Ticker()


class HistoryContractTests(unittest.TestCase):
    def normalize(self,frame=None,meta=None,params=None,at=NOW):
        return normalize_history(history() if frame is None else frame,'SYN3.SA',metadata() if meta is None else meta,params or PARAMS,at.isoformat())

    def test_split_reconstructs_historical_trade_price_not_dividends(self):
        r=self.normalize();quotes={q['date']:q for q in r['quotes']}
        self.assertEqual(r['status'],'ok')
        self.assertEqual(quotes['2025-12-30']['price'],100)
        self.assertEqual(quotes['2025-12-30']['split_factor_after_quote'],'2.0')
        self.assertEqual(quotes['2026-11-12']['price'],100)
        self.assertNotEqual(quotes['2025-12-30']['price'],40)  # Adj Close não é preço bruto

    def test_current_bar_requires_completed_market_session(self):
        self.assertNotIn('2026-11-13',[q['date'] for q in self.normalize()['quotes']])
        after=self.normalize(at=datetime(2026,11,13,22,tzinfo=timezone.utc))
        self.assertEqual(after['quotes'][-1]['date'],'2026-11-13')
        missing=metadata();missing['currentTradingPeriod']={}
        self.assertNotIn('2026-11-13',[q['date'] for q in self.normalize(meta=missing)['quotes']])
        epoch=metadata();epoch['currentTradingPeriod']['regular']['end']=1794603600  # 13/11 21:00 UTC
        self.assertNotIn('2026-11-13',[q['date'] for q in self.normalize(meta=epoch)['quotes']])

    def test_future_split_is_not_applied_to_past_price(self):
        frame=history();frame.loc[pd.Timestamp('2026-11-14')]=[101,91,4]
        r=self.normalize(frame,params=dict(PARAMS,end='2026-11-16'))
        self.assertEqual(r['quotes'][0]['price'],100)
        self.assertFalse(any(e['date']>'2026-11-13' for e in r['events']))

    def test_start_inclusive_end_exclusive(self):
        p=dict(PARAMS,start='2025-12-30',end='2026-02-02')
        r=self.normalize(params=p)
        self.assertEqual([q['date'] for q in r['quotes']],['2025-12-30'])
        self.assertEqual(r['status'],'adjustment_unverified')  # janela não alcança a coleta

    def test_auto_adjust_false_without_events_is_not_raw_proof(self):
        r=self.normalize(history().drop(columns=['Stock Splits']))
        self.assertEqual(r['status'],'adjustment_unverified')
        self.assertTrue(all(q['adjusted']=='true' for q in r['quotes']))

    def test_nan_zero_negative_empty_currency_and_identity(self):
        bad=history();bad['Close']=[float('nan'),0,-1,float('inf')]
        self.assertFalse(self.normalize(bad)['quotes'])
        self.assertEqual(self.normalize(pd.DataFrame())['status'],'no_history')
        for field,value,state in [('currency','USD','invalid_currency'),('exchangeName','NYQ','exchange_unverified'),
                                  ('symbol','OTHER3.SA','identity_conflict'),('instrumentType','ETF','identity_conflict')]:
            with self.subTest(field=field):
                meta=metadata();meta[field]=value
                self.assertEqual(self.normalize(meta=meta)['status'],state)

    def test_multiindex_both_column_orders_and_flat_ambiguity(self):
        original=history();multi=pd.concat({'SYN3.SA':original,'SYN4.SA':original*2},axis=1)
        for frame in [multi,multi.swaplevel(0,1,axis=1)]:
            parts=split_frames(frame,['SYN3.SA','SYN4.SA','MISSING.SA'])
            self.assertEqual(parts['SYN3.SA']['Close'].iloc[0],50)
            self.assertEqual(parts['SYN4.SA']['Close'].iloc[0],100)
            self.assertTrue(parts['MISSING.SA'].empty)
        self.assertEqual(split_frames(original,['SYN3.SA'])['SYN3.SA'].shape,original.shape)
        with self.assertRaises(ValueError):split_frames(original,['SYN3.SA','SYN4.SA'])


class ProviderRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.path=Path(self.temp.name)

    def provider(self,sdk,**kwargs):
        return YFinanceProvider(cache_dir=self.path,sdk=sdk,clock=lambda:NOW,sleep=lambda _:None,**kwargs)

    def test_cache_preserves_snapshot_and_explicit_parameters(self):
        sdk=FakeSDK();p=self.provider(sdk)
        first=p.fetch(['SYN3'],PARAMS['start'],PARAMS['end'])
        second=p.fetch(['SYN3'],PARAMS['start'],PARAMS['end'])
        self.assertEqual(len(sdk.calls),1);self.assertTrue(second['attempts'][0]['from_cache'])
        self.assertEqual(p.stats['logical_queries'],2);self.assertEqual(p.stats['cache_hits'],1)
        params=sdk.calls[0][1]
        for key,value in {'auto_adjust':False,'back_adjust':False,'repair':False,'rounding':False,
                          'actions':True,'prepost':False,'keepna':True,'interval':'1d','timeout':15}.items():
            self.assertEqual(params[key],value)
        q=first['quotes'][0];raw=gzip.open(q['snapshot'],'rt',encoding='utf-8').read()
        pointer=read_json(next((self.path/'cache').glob('*.json')))
        self.assertEqual(hashlib.sha256(raw.encode()).hexdigest(),pointer['snapshot_sha256'])
        self.assertEqual(q['library_version'],'synthetic-1')
        self.assertEqual(q['symbol'],'SYN3.SA')
        self.assertEqual(q['collected_at'],NOW.isoformat())

    def test_rate_limit_opens_circuit_without_retries(self):
        YFRateLimitError=type('YFRateLimitError',(Exception,),{})
        sdk=FakeSDK([YFRateLimitError('429')]);p=self.provider(sdk,max_attempts=3)
        r=p.fetch(['SYN3','SYN4'],PARAMS['start'],PARAMS['end'])
        self.assertEqual([a['status'] for a in r['attempts']],['rate_limited','not_attempted_rate_limit'])
        self.assertEqual(len(sdk.calls),1);self.assertEqual(p.stats['attempts'],1)
        self.assertEqual(p.stats['not_attempted'],1);self.assertFalse(r['quotes'])
        cached=self.provider(sdk)
        cached.fetch(['SYN3','SYN5'],PARAMS['start'],PARAMS['end'])
        self.assertTrue(cached.rate_limited);self.assertEqual(len(sdk.calls),1)
        with patch.object(sdk,'Ticker',side_effect=AssertionError('não consultar diagnóstico após 429')):
            observations=p.diagnostics(['SYN3','SYN4'],'2025-01-01','2026-11-14')
        self.assertTrue(all(o['status']=='not_attempted_rate_limit' for o in observations))

    def test_cache_collected_during_session_expires_when_new_close_completes(self):
        sdk=FakeSDK();p=self.provider(sdk)
        first=p.fetch(['SYN3'],PARAMS['start'],PARAMS['end'])
        self.assertEqual(first['quotes'][-1]['date'],'2026-11-12')
        p.clock=lambda:datetime(2026,11,13,22,tzinfo=timezone.utc)
        second=p.fetch(['SYN3'],PARAMS['start'],PARAMS['end'])
        self.assertEqual(len(sdk.calls),2);self.assertFalse(second['attempts'][0]['from_cache'])
        self.assertEqual(second['quotes'][-1]['date'],'2026-11-13')

    def test_transient_errors_have_bounded_backoff(self):
        sdk=FakeSDK([TimeoutError('first'),TimeoutError('second')]);waits=[]
        p=self.provider(sdk,max_attempts=2);p.sleep=waits.append
        r=p.fetch(['SYN3'],PARAMS['start'],PARAMS['end'])
        self.assertEqual(r['status'],'transport_failure');self.assertFalse(r['quotes'])
        self.assertEqual(p.stats['attempts'],2);self.assertIn(1,waits)
        self.assertEqual(len(sdk.calls),2)

    def test_missing_history_is_not_zero_and_not_retried(self):
        YFPricesMissingError=type('YFPricesMissingError',(Exception,),{})
        sdk=FakeSDK([YFPricesMissingError('delisted')]);p=self.provider(sdk)
        r=p.fetch(['SYN3'],PARAMS['start'],PARAMS['end'])
        self.assertEqual(r['status'],'no_history');self.assertFalse(r['quotes'])
        self.assertEqual(p.stats['attempts'],1)
        with self.assertRaises(ValueError):p.fetch(['SYN3'],'2026-01-01','2026-01-01')

    def test_sdk_http404_is_missing_history_without_repeating_request(self):
        HTTPError=type('HTTPError',(Exception,),{})
        sdk=FakeSDK([HTTPError('HTTP Error 404: ')]);p=self.provider(sdk)
        r=p.fetch(['SYN3'],PARAMS['start'],PARAMS['end'])
        self.assertEqual(r['status'],'no_history');self.assertEqual(p.stats['attempts'],1)

    def test_supplier_estimates_are_diagnostics_only(self):
        p=self.provider(FakeSDK());observations=p.diagnostics(['SYN3','SYN4'],'2025-01-01','2026-11-14')
        self.assertTrue(all(o['used_in_valuation'] is False for o in observations))
        self.assertTrue(all(o['scope']=='supplier_estimate_unverified_company_vs_class' for o in observations))
        self.assertEqual(observations[0]['shares_full'][0]['shares'],'9999')


def structured_assets(reference='2025-12-31'):
    return [{'cnpj':doc()['CNPJ_CIA'],'cvm':doc()['CD_CVM'],'ticker':ticker,'class_id':kind,'kind':kind,
             'valid_from':reference[:4]+'-01-01','valid_to':reference[:4]+'-12-31',
             'source':'https://example.test/fca','location':'synthetic identity'}
            for kind,ticker in [('ON','SYN3'),('PN','SYN4')]]


class CapitalReconciliationTests(unittest.TestCase):
    def fre(self):
        return {'capital_social':pd.DataFrame([{'CNPJ_Companhia':doc()['CNPJ_CIA'],'Data_Referencia':'2025-12-31',
            'Tipo_Capital':'Capital Emitido','Data_Autorizacao_Aprovacao':'2025-06-01','Quantidade_Acoes_Ordinarias':'100',
            'Quantidade_Acoes_Preferenciais':'50','Quantidade_Total_Acoes':'150','ID_Documento':'900','ID_Capital_Social':'1'}]),
            'capital_social_classe_acao':pd.DataFrame(columns=['ID_Capital_Social','Tipo_Classe_Acao_Preferencial']),
            'posicao_acionaria':pd.DataFrame()}

    def test_integer_quantity_without_float_or_monetary_scale(self):
        self.assertEqual(quantity('9007199254740993.0000000000'),9007199254740993)
        for invalid in [None,True,'',float('nan'),-1,'2.5',float(2**53+1)]:
            with self.subTest(value=invalid),self.assertRaises(ValueError):quantity(invalid)
        capital,_=market_fixture()
        positions,issues=corroborate(capital,doc(),structured_assets(),self.fre(),'https://example.test/fre','sha')
        self.assertFalse(issues);self.assertEqual(len(positions),2)
        self.assertEqual(positions[0]['issued'],100);self.assertEqual(positions[0]['scale'],'1')
        self.assertEqual(positions[0]['treasury'],10)  # da DFP, não do quadro de acionistas do FRE
        self.assertEqual(positions[0]['valid_to'],'2025-12-31')

    def test_magnitude_future_approval_and_missing_date_do_not_prove_unit(self):
        capital,_=market_fixture()
        for change in [{'Quantidade_Acoes_Ordinarias':'100000'}, {'Data_Autorizacao_Aprovacao':'2026-01-01'},
                       {'Data_Autorizacao_Aprovacao':''}]:
            f=self.fre()
            for k,v in change.items():f['capital_social'].loc[0,k]=v
            positions,issues=corroborate(capital,doc(),structured_assets(),f,'https://example.test/fre','sha')
            self.assertFalse(positions);self.assertTrue(issues)

    def test_subclasses_require_exact_separation(self):
        capital,_=market_fixture();f=self.fre()
        f['capital_social_classe_acao']=pd.DataFrame([{'ID_Capital_Social':'1','Tipo_Classe_Acao_Preferencial':v} for v in ['A','B']])
        positions,issues=corroborate(capital,doc(),structured_assets(),f,'https://example.test/fre','sha')
        self.assertFalse(positions);self.assertIn('pn_sem_tesouraria_por_subclasse',issues)

    def test_exact_market_multiplication_and_overlapping_vendor_caps_ignored(self):
        capital,evidence=market_fixture()
        big=9007199254740993
        capital.update(QT_ACAO_ORDIN_CAP_INTEGR=str(big),QT_ACAO_TOTAL_CAP_INTEGR=str(big+50))
        evidence['classes'][0]['issued']=str(big)
        for s in evidence['classes']:s['marketCap']=1000000
        evidence['supplier_market_cap']=2000000
        r=validate_market([capital],evidence,doc())
        expected=(big-10)*10+400
        self.assertEqual(r['market_cap_exact'],str(expected))
        self.assertEqual(r['classes'][0]['issued_exact'],str(big))
        self.assertNotEqual(r['market_cap'],evidence['supplier_market_cap'])

    def test_latest_prices_cannot_use_annual_position_without_validity(self):
        capital,evidence=market_fixture()
        evidence.update(valuation_mode='latest',position_date='2025-12-31',position_valid_to='2025-12-31')
        for s in evidence['classes']:s['price_date']='2026-11-12'
        r=validate_market([capital],evidence,doc(),valuation_date='2026-11-13')
        self.assertTrue(r['checks']['prices']);self.assertTrue(r['checks']['quantities'])
        self.assertFalse(r['checks']['capital_date']);self.assertIsNone(r['market_cap'])
        evidence['position_valid_to']='2026-11-13'
        self.assertEqual(validate_market([capital],evidence,doc(),valuation_date='2026-11-13')['market_cap'],1300)

    def test_latest_requires_same_price_day_for_all_classes(self):
        capital,evidence=market_fixture()
        evidence.update(valuation_mode='latest',position_date='2025-12-31',position_valid_to='2026-11-13')
        for s,d in zip(evidence['classes'],['2026-11-11','2026-11-12']):s['price_date']=d
        r=validate_market([capital],evidence,doc(),valuation_date='2026-11-13')
        self.assertIn('cotacoes_classes_datas_distintas',r['issues']);self.assertIsNone(r['market_cap'])

    def test_documented_later_position_can_differ_from_annual_capital(self):
        capital,evidence=market_fixture()
        evidence.update(valuation_mode='latest',position_date='2026-11-12',position_valid_to='2026-11-12')
        evidence['classes'][0].update(issued=200,treasury=5)
        for s in evidence['classes']:s['price_date']='2026-11-12'
        evidence['exact_capital_override']={'source':'https://example.test/dated-capital','location':'Posição sintética completa em unidades',
            'reason':'Nova posição com classes e tesouraria exatas; a DFP anterior é preservada como comparação', 'raw_values':dict(capital)}
        r=validate_market([capital],evidence,doc(),valuation_date='2026-11-13')
        self.assertEqual(r['market_cap'],2350)
        self.assertIn('quantidades_de_posicao_posterior_com_fonte_propria',r['warnings'])
        self.assertEqual(r['capital_reconciliation']['raw'],[capital])
        evidence['position_valid_to']='forever'
        self.assertIsNone(validate_market([capital],evidence,doc(),valuation_date='2026-11-13')['market_cap'])

    def test_retrospective_rejects_explicit_current_quantity_position(self):
        capital,evidence=market_fixture();evidence['position_date']='2026-11-12'
        r=validate_market([capital],evidence,doc())
        self.assertIn('posicao_acionaria_fora_referencia_balanco',r['issues']);self.assertIsNone(r['market_cap'])

    def test_latest_does_not_import_legacy_quote_or_extend_quantity_date(self):
        capital,evidence=market_fixture()
        bundle={'assets':structured_assets('2026-11-13')}
        r=compose_evidence(bundle,doc(),[capital],evidence,True,'2026-11-13')
        self.assertEqual(r['position_valid_to'],'2025-12-31')
        self.assertTrue(all('price' not in c for c in r['classes']))
        self.assertNotIn('capital',bundle)  # sem mutação da fonte

    def test_events_required_for_transport_even_when_yahoo_has_no_splits(self):
        capital,_=market_fixture()
        bundle={'assets':structured_assets(),'capital':[],'yfinance_quotes':[]}
        for kind,issued,treasury in [('ON','100','10'),('PN','50','0')]:
            bundle['capital'].append({'cnpj':doc()['CNPJ_CIA'],'document_id':'100','reference':'2025-12-31','version':'1',
             'class_id':kind,'issued':issued,'treasury':treasury,'scale':'1','precision':'exact','source':'https://example.test/dfp','location':'test'})
        for a in bundle['assets']:
            bundle['yfinance_quotes'].append({'ticker':a['ticker'],'date':'2025-12-30','price':10,'currency':'BRL','adjusted':'false',
             'source':'https://example.test/yahoo','location':'test','provider':'yfinance','split_reconciliation_complete':True})
        e=build_evidence(bundle,doc(),[capital]);r=validate_market([capital],e,doc())
        self.assertTrue(r['checks']['prices']);self.assertFalse(r['checks']['events']);self.assertIsNone(r['market_cap'])
        for q in bundle['yfinance_quotes']:q['date']='2025-12-31'
        e=build_evidence(bundle,doc(),[capital]);self.assertTrue(validate_market([capital],e,doc())['checks']['events'])


class BatchAndCoverageTests(unittest.TestCase):
    def test_batch_collects_both_targets_once_and_preserves_requested_actual_dates(self):
        with tempfile.TemporaryDirectory() as temp:
            destination=Path(temp)/'market';destination.mkdir()
            assets=structured_assets()+structured_assets('2026-11-13')
            write_json(destination/'bundle.json',{'assets':assets})
            sdk=FakeSDK();p=YFinanceProvider(Path(temp)/'cache',sdk,clock=lambda:NOW,sleep=lambda _:None)
            report=collect_yfinance(destination,[doc()],as_of='2026-11-13',batch_size=5,provider=p,ensure_identities=False)
            self.assertEqual(report['requested_symbols'],2);self.assertEqual(len(sdk.calls),2)
            self.assertEqual({call[1]['end'] for call in sdk.calls},{'2026-11-14'})
            quotes=read_json(destination/'bundle.json')['yfinance_quotes']
            self.assertEqual(len(quotes),4)
            self.assertEqual({q['date'] for q in quotes if q['valuation_mode']=='latest'},{'2026-11-12'})
            self.assertEqual({q['requested_date'] for q in quotes if q['valuation_mode']=='retrospective'},{'2025-12-31'})
            waits=[];replay=YFinanceProvider(Path(temp)/'cache',sdk,clock=lambda:NOW,sleep=waits.append)
            cached=collect_yfinance(destination,[doc()],as_of='2026-11-13',batch_size=1,provider=replay,ensure_identities=False)
            self.assertEqual(cached['statistics']['network_queries'],0);self.assertEqual(cached['statistics']['cache_hits'],2)
            self.assertFalse(waits)  # espera de proteção é para acesso ao serviço, sem atrasar cache

    def test_no_equity_is_distinct_from_unknown_and_unit_only(self):
        d=doc();coverage=[{'cnpj':d['CNPJ_CIA'],'cvm':d['CD_CVM'],'status':'no_equity_declared'}]
        b={'issuer_coverage':{'2025':coverage}}
        self.assertEqual(trading_status(b,d,'2025-12-31'),'no_equity_identified')
        self.assertEqual(trading_status({},d,'2025-12-31'),'identity_unresolved')
        coverage[0]['status']='unit_only'
        self.assertEqual(trading_status(b,d,'2025-12-31'),'unit_only')
        b['assets']=structured_assets()
        self.assertEqual(trading_status(b,d,'2025-12-31'),'equity_identified')
        b.pop('assets');coverage[0].update(status='equity_declared',equity_intervals=[{'start':'2010-01-01','end':'2025-01-31'}])
        self.assertEqual(trading_status(b,d,'2025-12-31'),'no_equity_identified')

    def test_new_description_rules_preserve_generic_other_and_mixed_cashflows(self):
        for description in ['Aquisição de software','Aplicações no ativo fixo','Adições à infraestrutura em construção']:
            self.assertEqual(classify(description)[0],'include',description)
        for description in ['Adições ao imobilizado sem efeito de caixa','Recompra de ações','Movimentação de caixa restrito']:
            self.assertEqual(classify(description)[0],'exclude',description)
        for description in ['Outros','Outras atividades de investimentos','Aquisição de software e participações','Investimentos líquidos em ativos fixos']:
            self.assertEqual(classify(description)[0],'ambiguous',description)

    def test_api_accepts_latest_and_validates_provider(self):
        client=TestClient(app)
        with patch('fcf.api.latest_run',return_value=None) as latest:
            self.assertEqual(client.get('/api/summary?scenario=latest').status_code,404)
            latest.assert_called_with('latest')
        headers={'X-FCF-Client':'web'}
        self.assertEqual(client.post('/api/run',headers=headers,json={'scenario':'latest','as_of':'2026-11-13'}).status_code,422)
        self.assertEqual(client.post('/api/run',headers=headers,json={'market_provider':'unknown'}).status_code,422)


class Stage3RecordedRealTests(unittest.TestCase):
    """Conferências offline de respostas REAIS preservadas, sem nova consulta Yahoo."""
    def test_real_network_and_cache_statistics_reconcile(self):
        evidence=ROOT/'docs/evidencias/etapa3'
        real=read_json(evidence/'coleta_rede.json');cached=read_json(evidence/'coleta_cache.json')
        if real is None or cached is None:self.skipTest('Coleta real da etapa 3 ainda não executada')
        for report in [real,cached]:
            s=report['statistics']
            self.assertEqual(s['logical_queries'],s['succeeded']+s['failed']+s['not_attempted'])
            self.assertEqual(report['concurrency'],1)
            self.assertEqual(report['requested_symbols'],len(report['attempts']))
        self.assertGreater(real['statistics']['network_queries'],0)
        self.assertEqual(cached['statistics']['network_queries'],0)
        self.assertEqual(cached['statistics']['cache_hits'],cached['statistics']['logical_queries'])

    def test_same_annual_documents_and_numerator_in_both_scenarios(self):
        current=latest_run();latest=latest_run('latest')
        if current is None or latest is None:self.skipTest('Executar ambos os cenários')
        a={c['cnpj']:c for c in current['companies']};b={c['cnpj']:c for c in latest['companies']}
        self.assertEqual(a.keys(),b.keys())
        for cnpj,c in a.items():
            self.assertEqual(c['document']['ID_DOC'],b[cnpj]['document']['ID_DOC'])
            self.assertEqual(c['flow']['fcf'],b[cnpj]['flow']['fcf'])
        for run in [current,latest]:
            self.assertEqual(run['universe'],run['pending']+run['calculated'])
            for c in run['companies']:
                if c['yield_percent'] is not None:self.assertTrue(all(c['market']['checks'].values()))

    def test_real_weg_price_matches_documented_date_and_snapshot_hash(self):
        bundle=read_json(ROOT/'data/market/bundle.json',{})
        quote=next((q for q in bundle.get('yfinance_quotes',[]) if q['ticker']=='WEGE3' and q['date']=='2025-12-30'),None)
        if not quote:self.skipTest('Resposta real WEG não coletada')
        self.assertAlmostEqual(quote['price'],48.51,places=4)
        self.assertEqual(quote['currency'],'BRL');self.assertEqual(quote['adjusted'],'false')
        self.assertEqual(quote['library_version'],'1.8.0')
        self.assertEqual(quote['adjustment_basis'],'reconstructed_trade_date')
        if quote.get('snapshot_sha256'):
            with gzip.open(quote['snapshot'],'rt',encoding='utf-8') as f:raw=f.read()
            self.assertEqual(hashlib.sha256(raw.encode()).hexdigest(),quote['snapshot_sha256'])


if __name__=='__main__':unittest.main()
