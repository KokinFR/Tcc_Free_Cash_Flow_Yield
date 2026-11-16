"""Replays isolados de decisões documentais; nunca registra configuração ativa."""
from pathlib import Path
from decimal import Decimal
import argparse, hashlib, json, sys, zipfile
import pypdfium2 as pdfium

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from fcf.collection import read_csv_member
from fcf.selection import match_document
from fcf.accounting import analyze_cashflow
from fcf.reviews import review_matches, validate_account_review

OUT = ROOT / 'docs/evidencias/etapa11/coverage'
def read(path): return json.loads(path.read_text(encoding='utf-8'))
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False), encoding='utf-8')

def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--run', required=True)
    parser.add_argument('--decisions', required=True); parser.add_argument('--label', required=True)
    args = parser.parse_args(); run = read(ROOT / 'data/runs' / args.run / 'results.json')
    companies = {c['cnpj']: c for c in run['companies']}
    proposals, verification, rendered = [], [], []
    for decision in read(Path(args.decisions)):
        company = companies[decision['cnpj']]; d = company['document']; source = decision['source']
        assert source['document_id'] == d['ID_DOC'] and source['version'] == d['VERSAO'] and source['reference'] == d['DT_REFER']
        assert sha(ROOT / source['file']) == source['sha256']
        if source.get('package_file'): assert sha(ROOT / source['package_file']) == source['package_sha256']
        proposal = {'cnpj': company['cnpj'], 'reference': d['DT_REFER'], 'version': d['VERSAO'], 'document_id': d['ID_DOC'],
                    'statement': company['statement'], 'accounts': {},
                    'supporting_sources': [{**source, 'pages': decision['pages']}],
                    'scope': decision['scope']}
        for code, evidence in decision['accounts'].items():
            account = next(a for a in company['flow']['accounts'] if a['code'] == code)
            proposal['accounts'][code] = {**evidence, 'source': source['url'], 'source_sha256': source.get('package_sha256', source['sha256']),
                'source_pdf_sha256': source['sha256'], 'location': f"DFP {d['ID_DOC']} v{d['VERSAO']}; físicos {', '.join(map(str, decision['pages']))}",
                **{key: account[key] for key in ['description', 'raw_value', 'scale', 'currency']},
                'sign': 'negative' if Decimal(account['raw_value']) < 0 else 'positive' if Decimal(account['raw_value']) > 0 else 'zero',
                'reviewed_at': '2026-11-15', 'valid_until': '2027-11-15',
                'revalidate_on': 'Mudança de CNPJ, documento, versão, período, escopo, conta, descrição, valor, unidade, moeda ou validade.'}
        archive_source = next(s for s in run['sources'] if s['name'] == d['archive'])
        assert sha(ROOT / archive_source['snapshot']) == archive_source['sha256']
        with zipfile.ZipFile(ROOT / archive_source['snapshot']) as archive:
            frame = match_document(read_csv_member(archive, f"dfp_cia_aberta_{company['statement']}_{d['archive'][-8:-4]}.csv"), d)
        assert review_matches(proposal, d, company['statement'])
        for code, evidence in proposal['accounts'].items():
            row = frame[frame.CD_CONTA.eq(code) & frame.ORDEM_EXERC.eq('ÚLTIMO')].iloc[0].to_dict()
            assert validate_account_review(evidence, row, proposal), (company['cnpj'], code)
        result = analyze_cashflow(frame, proposal)
        assert result['fco'] == company['flow']['fco'], ('fco_changed', company['cnpj'])
        assert (result['fcf'] is not None) == decision['expected_fcf_available'], (company['cnpj'], result['issues'])
        fixture = OUT / 'fixtures' / f"{company['cnpj']}_{company['statement']}.csv"
        fixture.parent.mkdir(parents=True, exist_ok=True); frame.to_csv(fixture, sep=';', index=False, encoding='utf-8-sig')
        proposals.append(proposal)
        verification.append({'cnpj': company['cnpj'], 'name': company['name'], 'document': d, 'statement': company['statement'],
            'before': {k: company['flow'][k] for k in ['fco', 'capex', 'fcf', 'issues']},
            'after': {k: result[k] for k in ['fco', 'capex', 'fcf', 'issues']},
            'resolved_numerator': result['fcf'] is not None,
            'fixture': fixture.relative_to(ROOT).as_posix(), 'fixture_sha256': sha(fixture),
            'no_automatic_capital_event_release': True, 'source': source})
        pdf = pdfium.PdfDocument(ROOT / source['file']); images = []
        for physical in decision['pages']:
            page = pdf[physical - 1]; img = page.render(scale=1.5).to_pil(); output = OUT / 'screens' / f"{company['cnpj']}_p{physical}.png"
            output.parent.mkdir(parents=True, exist_ok=True); img.save(output); page.close()
            images.append({'file': output.relative_to(ROOT).as_posix(), 'sha256': sha(output), 'physical_page': physical})
        pdf.close(); rendered.append({'cnpj': company['cnpj'], 'source': source, 'pages': images})
    save(OUT / f'documented_account_reviews_{args.label}.json', proposals)
    save(OUT / f'review_verification_{args.label}.json', verification)
    save(OUT / f'rendered_pages_{args.label}.json', rendered)
    print(json.dumps({'companies': len(proposals), 'accounts': sum(len(p['accounts']) for p in proposals), 'resolved_fcf': sum(v['resolved_numerator'] for v in verification)}))

if __name__ == '__main__': main()
