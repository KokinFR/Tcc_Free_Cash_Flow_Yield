"""Registra testes pertinentes e a regressão com pacote anual CVM real."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,hashlib,io,json,sys,unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'tests')]
from fcf.capital import _native_pdf_composition_text
from fcf.cvm_capital import parse_native_capital,parse_official_pdf_capital
OUT=ROOT/'docs/evidencias/etapa8/capital'
parser=argparse.ArgumentParser();parser.add_argument('--label',default='tests_green_v2');args=parser.parse_args()
suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name) for name in
                         ['test_capital8','test_stage6_capital','test_capital_positions7'])
stream=io.StringIO();result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
(OUT/f'{args.label}.txt').write_text(stream.getvalue(),encoding='utf8')
summary={'collected_at':datetime.now(timezone.utc).isoformat(),'tests_run':result.testsRun,
         'failures':len(result.failures),'errors':len(result.errors),'successful':result.wasSuccessful()}
path=ROOT/'docs/evidencias/etapa8/accounting/allos_annual_155236.zip';raw=path.read_bytes()
expected={'cnpj':'05878397000132','cvm':'022357','document_id':'155236','type':'DFP','reference':'2025-12-31','version':'1'}
text,page=_native_pdf_composition_text(raw);parsed=parse_native_capital(raw,expected,text)
assert parsed['issued']=={'ON':'504190947','PN':'0','total':'504190947'}
assert parsed['treasury']=={'ON':'5010167','PN':'0','total':'5010167'}
summary['real_dfp_sample']={'path':path.relative_to(ROOT).as_posix(),'package_sha256':hashlib.sha256(raw).hexdigest(),
    'physical_page':page,'parsed':parsed,'expected_quantities_match':True}
mdia=next(r for r in json.loads((OUT/'latest_issuer_pdf_inputs.json').read_text(encoding='utf8')) if r['cnpj']=='07206816000115')
path=ROOT/mdia['path'];raw=path.read_bytes();text,page=_native_pdf_composition_text(raw)
parsed=parse_official_pdf_capital(raw,mdia['expected'],text,text)
assert page==9
assert parsed['issued']=={'ON':'339000000','PN':'0','total':'339000000'}
assert parsed['treasury']=={'ON':'3416506','PN':'0','total':'3416506'}
summary['real_primary_pdf_sample']={'path':path.relative_to(ROOT).as_posix(),'pdf_sha256':hashlib.sha256(raw).hexdigest(),
    'physical_page':page,'parsed':parsed,'expected_quantities_match':True}
(OUT/f'{args.label}.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({k:v for k,v in summary.items() if not k.startswith('real_')}));sys.exit(not result.wasSuccessful())
