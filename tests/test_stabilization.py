"""Regressões da estabilização, vinculadas a fontes reais preservadas."""
from copy import deepcopy
import hashlib
import zipfile

from fcf.accounting import analyze_cashflow
from fcf.collection import read_csv_member
from fcf.reviews import review_matches
from fcf.selection import match_document
from fcf.storage import ROOT, read_json


def test_suzano_fomento_is_not_wholly_excluded_by_the_word_recebimento():
    baseline = read_json(ROOT/'docs/evidencias/estabilizacao/baseline.json')
    run = read_json(ROOT/'data/runs'/baseline['runs']['current']['id']/'results.json')
    c = next(c for c in run['companies'] if c['cnpj'] == '16404287000155')
    with zipfile.ZipFile(ROOT/'data/raw'/c['document']['archive']) as z:
        frame = match_document(read_csv_member(z, 'dfp_cia_aberta_DFC_MI_con_2025.csv'), c['document'])
    review = next((r for r in read_json(ROOT/'config/accounting_reviews.json')
                   if review_matches(r, c['document'], c['statement'])), None)
    result = analyze_cashflow(frame, deepcopy(review))
    account = next(a for a in result['accounts'] if a['code'] == '6.02.07')
    assert account['decision'] == 'ambiguous'
    assert account['blocks_fcf'] is True
    assert 'capex_ambiguo:6.02.07' in result['issues']
    assert result['fcf'] is None
    assert account['raw_value'] == '-300040.0000000000'


def test_documentary_fixtures_are_restored_without_changing_original_bytes():
    paths = sorted((ROOT/'docs/evidencias/estabilizacao').glob('restored_evidence_*.json'))
    records = [r for p in paths for r in read_json(p)['files'] if r['status'] == 'restored']
    assert records
    for r in records:
        assert hashlib.sha256((ROOT/r['file']).read_bytes()).hexdigest() == r['sha256']
