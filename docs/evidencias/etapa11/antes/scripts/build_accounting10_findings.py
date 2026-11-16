"""Preserve stage-10 accounting findings and independent source checks only."""
from pathlib import Path
from datetime import datetime, timezone
from decimal import Decimal
import csv, hashlib, io, json, re, zipfile
import pypdfium2 as pdf

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/evidencias/etapa10/accounting'

def read(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8-sig'))

def save(name, obj):
    p = OUT / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding='utf-8')

def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()

def render(path, label, wanted, scale=1.45):
    doc = pdf.PdfDocument(ROOT / path)
    rows = []
    for number in wanted:
        page = doc[number - 1]
        target = OUT / 'pages' / f'{label}_p{number}.png'
        target.parent.mkdir(exist_ok=True)
        page.render(scale=scale).to_pil().save(target)
        tp = page.get_textpage()
        text = tp.get_text_range()
        tp.close()
        page.close()
        rows.append({'physical_page': number, 'png': target.relative_to(ROOT).as_posix(),
                     'png_sha256': sha(target.relative_to(ROOT)), 'text': text})
    doc.close()
    return {'source_file': path, 'source_sha256': sha(path), 'pages': rows}

def main():
    manifests = ['initial_sources.json', 'followup_sources.json', 'api_sources.json',
                 'final_followup_sources.json', 'credit_sources.json']
    sources = []
    for name in manifests:
        sources += read(OUT.relative_to(ROOT) / name)
    for row in sources:
        if row.get('file'):
            assert sha(row['file']) == row['sha256'], row['file']
            assert (ROOT / row['file']).stat().st_size == row['bytes']
            row['bytes_hash_verified'] = True
    save('source_manifest.json', sources)
    by_label = {r['label']: r for r in sources}

    baseline = read('data/runs/20261115T033937_36481ffc/results.json')
    companies = [c for c in baseline['companies'] if c['cnpj'] in {'02421421000111', '52017473000103'}]
    save('baseline_companies.json', companies)
    archive = ROOT / 'data/raw/dfp_cia_aberta_2025.zip'
    fixture_manifest = []
    with zipfile.ZipFile(archive) as z:
        for company in companies:
            member = 'dfp_cia_aberta_' + company['statement'] + '_2025.csv'
            rows = [r for r in csv.DictReader(io.StringIO(z.read(member).decode('latin1')), delimiter=';')
                    if re.sub(r'\D', '', r['CNPJ_CIA']) == company['cnpj']
                    and r['DT_REFER'] == company['document']['DT_REFER']
                    and r['VERSAO'] == company['document']['VERSAO']]
            target = OUT / 'fixtures' / (company['cnpj'] + '_' + company['statement'] + '.csv')
            target.parent.mkdir(exist_ok=True)
            with target.open('w', encoding='utf-8-sig', newline='') as stream:
                writer = csv.DictWriter(stream, fieldnames=list(rows[0]), delimiter=';')
                writer.writeheader()
                writer.writerows(rows)
            fixture_manifest.append({'cnpj': company['cnpj'], 'archive': archive.relative_to(ROOT).as_posix(),
                                     'archive_sha256': sha(archive.relative_to(ROOT)), 'member': member,
                                     'file': target.relative_to(ROOT).as_posix(), 'sha256': sha(target.relative_to(ROOT)),
                                     'rows': len(rows), 'document': company['document'], 'statement': company['statement']})
    save('annual_input_manifest.json', fixture_manifest)

    specs = [
        ('docs/evidencias/etapa2/tim_df_2025.pdf', 'tim_annual', [14, 15, 61, 62, 93, 110]),
        (by_label['azte_annual_v2_consulta']['file'], 'azte_v2', [1, 22, 44, 45, 46, 47, 48, 51, 52]),
        (by_label['azte_annual_legal_publication']['file'], 'azte_legal', [6, 7, 8]),
        (by_label['azte_ri_2025_dfp']['file'], 'azte_ri_dfp', [18, 19]),
        (by_label['azte_credit_912824']['file'], 'azte_rca_912824', [2]),
        (by_label['azte_credit_912845']['file'], 'azte_notice_912845', [2, 11]),
        ('docs/evidencias/etapa10/coverage/pdf/15141799000103_155153_v1.pdf', 'ferbasa_additional', [16, 17, 61, 73, 106]),
    ]
    rendered = [render(*spec) for spec in specs]
    save('page_index.json', rendered)

    workbook = read(OUT.relative_to(ROOT) / 'tim_support_workbook_cells.json')
    sheet = next(s for s in workbook['sheets'] if s['sheet'] == 'Fluxo de Caixa')
    wanted_rows = {6, 7, 23, 48, 50, 54, 58, 59, 61}
    workbook_excerpt = {'source': workbook['source'], 'sheet': 'Fluxo de Caixa',
                        'rows': [{'row': r['row'], 'cells': [c for c in r['cells']
                                 if re.match(r'^(B|AG|AH|AI|AJ|AK)\d+$', c['cell'])]}
                                 for r in sheet['rows'] if int(r['row']) in wanted_rows],
                        'interpretation': 'B6 declares R$ milhões; AK7=2025. AK59 is Other 35.095 million with no formula or component disclosure. No quarterly value is used as numerator.'}
    save('tim_support_selected_cells.json', workbook_excerpt)

    binding = lambda c: {'cnpj': c['cnpj'], 'cvm': c['cvm'], 'document_id': c['document']['ID_DOC'],
                         'reference': c['document']['DT_REFER'], 'version': c['document']['VERSAO'],
                         'statement': c['statement'], 'period_start': '2025-01-01',
                         'period_end': '2025-12-31', 'scale': 'MIL', 'currency': 'REAL', 'column': 'ULTIMO'}
    cases = [
        {'binding': binding(next(c for c in companies if c['cnpj'] == '02421421000111')),
         'account': '6.02.04', 'raw_value': '35095.0000000000',
         'conclusion': 'unresolved_no_account_review_proposed',
         'new_attempts': ['Official result-center catalogue and 4Q25 supporting workbook',
                          'Official 4Q25 conference transcript', 'Reinspection of SEC inline-XBRL facts'],
         'findings': {'annual_fco_mil': 13440069, 'identified_ppe_intangible_cash_mil': 4541495,
                      'unopened_other_investing_mil': 35095,
                      'workbook_2025_other_million': '35.094999999999999',
                      'workbook_2025_other_location': 'Fluxo de Caixa!B59/AK59',
                      'workbook_other_has_formula': False,
                      'xbrl_fact': 'timb:OtherInvestmentActivities', 'xbrl_context': 'From2025-01-01to2025-12-31'},
         'rejected_inference': {'hypothesis': 'Other consists entirely of finance-lease receipts',
                                'opening_lease_asset_mil': 240387, 'annual_interest_mil': 28955,
                                'closing_lease_asset_mil': 234246, 'arithmetical_residual_mil': 35096,
                                'reported_other_mil': 35095, 'gap_mil': 1,
                                'reason': 'A balance rollforward is not a complete signed breakdown of cash Other; exact annual account reconciliation and issuer identification remain absent. No tolerance, residual plug or sign-based exclusion.'},
         'missing': 'Issuer disclosure linking complete gross signed cash components to account 6.02.04, 2025 annual individual REAL/MIL.',
         'proposal_compatible_with_register': []},
        {'binding': binding(next(c for c in companies if c['cnpj'] == '52017473000103')),
         'account': '6.02.01', 'raw_value': '-65768.0000000000',
         'conclusion': 'unresolved_mixed_nature_and_cash_non_cash_reconciliation',
         'new_attempts': ['IPE1024867v2 obtained as a valid 59-page scanned PDF',
                          'Current issuer result center: annual full PDF, native DFP and 4Q25 presentation',
                          'Issuer legal annual publication dated 18 April 2026',
                          'RCA912824 and notice912845, 6 June 2025; homologation RCA933633, 6 August 2025'],
         'findings': {'annual_fco_mil': -37807, 'mixed_acquisitions_mil': -65768,
                      'ppe_accrual_additions_mil': 67496, 'intangible_accrual_additions_mil': 251,
                      'accrual_additions_sum_mil': 67747, 'accrual_cash_gap_mil': 1979,
                      'capital_in_dfc_mil': 103302, 'capital_cash_note20_mil': 18376,
                      'capital_credit_conversion_note20_mil': 84926,
                      'drake_debt_converted_to_capital_note19_mil': 22417,
                      'new_direct_non_cash_proof': 'RCA912824 p2 / notice912845 p2: capitalized credits reduce liabilities without cash disbursement.',
                      'v2_2024_comparative_fco_mil': 28382, 'v2_2024_comparative_investment_mil': -223859,
                      'v2_2024_closing_cash_mil': 37,
                      'scope_note': 'IPE v2 changes 2024 comparative figures relative to IPE v1. It does not replace selected DFP155963v1 or change 2025 numerator silently.'},
         'rejected_inferences': [
             {'hypothesis': 'Treat all balance-sheet additions as cash', 'unsupported_capex_mil': 67747,
              'reason': 'Accrual additions differ from signed annual cash aggregate by1979 MIL and do not explain investment/lease/noncash components.'},
             {'hypothesis': 'Deduct remaining converted credit from mixed acquisitions',
              'formula': '65768 - (84926 - 22417) = 3259 MIL',
              'reason': 'No issuer source allocates the remaining62509 MIL of converted liabilities to this investing line. A plausible signed identity cannot manufacture a cash acquisition amount.'},
             {'hypothesis': 'Use concession transaction price or year-end advances as annual cash',
              'reason': 'Notes10/12 identify assets/advances and deferred Phoenix consideration, without a complete current-year cash breakdown of65768 MIL.'}],
         'missing': 'Complete annual cash and noncash reconciliation, split of mixed investing account by economic nature, and assignment of converted liabilities to original cash-flow lines.',
         'proposal_compatible_with_register': []},
    ]
    save('case_dossiers.json', cases)
    save('documented_account_reviews.json', [])

    reviews = read('docs/evidencias/etapa10/coverage/documented_account_reviews_v1.json')
    verified = read('docs/evidencias/etapa10/coverage/review_verification_v1.json')
    expected = {'15141799000103': ('403186', ['231851', '68265'], '103070'),
                '61374161000130': ('54887', ['12874'], '42013'),
                '12420164000157': ('276580', ['45494', '105823'], '125263')}
    audit = []
    for review in reviews:
        cnpj = review['cnpj']
        row = next(v for v in verified if v['cnpj'] == cnpj)
        source = review['supporting_sources'][0]
        for file_key, sha_key in [('file', 'sha256'), ('pdf_file', 'pdf_sha256')]:
            assert sha(source[file_key]) == source[sha_key]
        assert sha(row['fixture']) == row['fixture_sha256']
        with (ROOT / row['fixture']).open(encoding='utf-8-sig', newline='') as stream:
            records = [r for r in csv.DictReader(stream, delimiter=';') if r['ORDEM_EXERC'] == 'ÚLTIMO']
        for record in records:
            assert re.sub(r'\D', '', record['CNPJ_CIA']) == cnpj
            assert record['VERSAO'] == review['version']
            assert record['DT_REFER'] == review['reference']
            assert record['DT_INI_EXERC'] == '2025-01-01' and record['DT_FIM_EXERC'] == '2025-12-31'
            assert record['MOEDA'] == 'REAL' and record['ESCALA_MOEDA'] == 'MIL'
        for code, account in review['accounts'].items():
            record = next(r for r in records if r['CD_CONTA'] == code)
            assert Decimal(record['VL_CONTA']) == Decimal(account['raw_value'])
            assert record['DS_CONTA'] == account['description']
        fco, capex, fcf = expected[cnpj]
        assert Decimal(fco) - sum(Decimal(n) for n in capex) == Decimal(fcf)
        assert Decimal(str(row['after']['fcf'])) == Decimal(fcf) * 1000
        audit.append({'cnpj': cnpj, 'document_id': review['document_id'], 'version': review['version'],
                      'statement': review['statement'], 'source_hashes_verified': True,
                      'fixture_binding_values_verified': True,
                      'independent_arithmetic_mil': {'fco': fco, 'capex_components': capex, 'fcf': fcf},
                      'conclusion': 'accepted_scoped_economic_classification',
                      'source_files': [source['file'], source['pdf_file'], row['fixture']],
                      'limitations': 'Review of specified annual accounting lines only; no certification of market events, capital or all ranking entries.'})
    audit[0]['economic_scope_guard'] = ('Include only cultivation/maintenance cash of noncurrent forest with approximately7-year cycle, note6.4p61/note18p86/BPA. It is not a bearer plant assertion. Harvested wood inventory and purchased current biological product remain outside long-term CAPEX; no fair-value/exhaustion/accrual addition substitution.')
    audit[1]['economic_scope_guard'] = ('Exclude the cash line only as equity/permanent investment defined in policy2.6 and note7, with PPE acquired separately in DFC. The exact underlying8291 MIL transaction has not been reconciled; it is unnecessary for classifying this documented non-operating-acquisition scope, and is not asserted as proved.')
    audit[2]['economic_scope_guard'] = ('Exclude the acquisitions-of-investments line as corporate/equity/business acquisition; DFC separately identifies PPE and intangible. Note12/note14 support corporate scope. No allocation of14209 MIL to a specific event is asserted; consolidation balance movements are not substituted for cash.')
    save('primary_audit10_v1.json', {'audited_at': datetime.now(timezone.utc).isoformat(),
                                 'proposal_file': 'docs/evidencias/etapa10/coverage/documented_account_reviews_v1.json',
                                 'proposal_sha256': sha('docs/evidencias/etapa10/coverage/documented_account_reviews_v1.json'),
                                 'cases': audit})
    print(json.dumps({'sources': len(sources), 'rendered_pages': sum(len(r['pages']) for r in rendered),
                      'unresolved_priority_cases': len(cases), 'numeric_priority_reviews_proposed': 0,
                      'independently_audited_v1_cases': len(audit)}, ensure_ascii=True))

if __name__ == '__main__':
    main()
