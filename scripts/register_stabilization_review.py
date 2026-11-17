"""Registra somente a revisão parcial Suzano conferida nas páginas primárias.

Não renova nem substitui outras revisões. Guarda bytes da configuração anterior.
"""
from pathlib import Path
from copy import deepcopy
import hashlib
import json
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from fcf.accounting import analyze_cashflow
from fcf.collection import read_csv_member
from fcf.reviews import review_matches, review_source_integrity, validate_account_review
from fcf.selection import match_document
from fcf.storage import read_json, write_json

OUT = ROOT/'docs/evidencias/estabilizacao'


def main():
    path = ROOT/'config/accounting_reviews.json'
    previous_bytes = path.read_bytes()
    records = json.loads(previous_bytes.decode('utf-8-sig'))
    proposal = deepcopy(read_json(ROOT/'docs/evidencias/etapa11/coverage/documented_account_reviews_partial_v1.json')[0])
    if any(r['cnpj'] == proposal['cnpj'] and r['document_id'] == proposal['document_id'] for r in records):
        raise ValueError('Já há revisão ativa para este documento; nenhuma substituição automática')
    baseline = read_json(OUT/'baseline.json')
    run = read_json(ROOT/'data/runs'/baseline['runs']['current']['id']/'results.json')
    c = next(c for c in run['companies'] if c['cnpj'] == proposal['cnpj'])
    source = proposal['supporting_sources'][0]
    payload = (ROOT/source['file']).read_bytes()
    sha = hashlib.sha256(payload).hexdigest()
    assert sha == source['sha256']
    assert source['xml_identity'] == {'cnpj': c['cnpj'], 'cvm': c['cvm'], 'type_code': '4',
                                      'version': c['document']['VERSAO'], 'reference': c['document']['DT_REFER']}
    reasons = {
        '6.02.03': 'A DFC consolidada, físico 27, declara 7.913.483 MIL de caixa em adições de ativos biológicos. A nota 13, físico 148, identifica formação de florestas de eucalipto com ciclo de 6 a 7 anos e separa adições de exaustão, valor justo, baixas, alienações e compras de controladas. Pelo escopo de ativos operacionais de longo prazo, incluir uma vez o desembolso da DFC; não substituir pelo saldo ou pelo ganho de valor justo, nem generalizar para produtos agrícolas em estoque.',
        '6.02.13': 'Os 9.392 MIL de aquisição de outros investimentos na DFC, físico 27, pertencem à rubrica de instrumentos patrimoniais e participações descrita pela política 3.2.6.1.2 e notas 4.1.2 e 14.1, físicos 104, 115 e 149. A natureza é financeira/societária, distinta da aquisição operacional de imobilizado, intangível e formação florestal declarada em linhas próprias. Não usar variação de saldo como pagamento.',
        '6.02.07': 'A DFC consolidada, físico 27, declara -300.040 MIL de Adiantamento para aquisição (recebimento) de madeira de operações com fomento e parcerias. A nota 10, físico 138, distingue adiantamentos a produtores, liquidação em madeira, oferta de compra de floresta e possibilidade de quitação em dinheiro por terceiros. A palavra recebimento não prova alienação nem exclusão de todo o agregado. Falta separar o objeto financiado/adquirido e pagamentos/retornos brutos; manter ambígua e FCF pendente, sem incluir todo o saldo de fomento como CAPEX.',
    }
    for code, a in proposal['accounts'].items():
        a.update(reason=reasons[code], source_file=source['file'], source_sha256=sha,
                 source_pdf_sha256=sha, reviewed_at='2026-11-17',
                 location='DFP 154674 v1, consolidado 2025; físicos 27, 104, 115, 138, 148 e 149; imagens conferidas nesta estabilização')
    with zipfile.ZipFile(ROOT/'data/raw'/c['document']['archive']) as z:
        frame = match_document(read_csv_member(z, 'dfp_cia_aberta_DFC_MI_con_2025.csv'), c['document'])
    assert review_matches(proposal, c['document'], c['statement'])
    for code, a in proposal['accounts'].items():
        row = frame[frame.CD_CONTA.eq(code) & frame.ORDEM_EXERC.eq('ÚLTIMO')].iloc[0].to_dict()
        assert validate_account_review(a, row, proposal), code
    result = analyze_cashflow(frame, proposal)
    assert result['fcf'] is None and result['fco'] == 18152175000
    assert result['capex'] == 12574801000
    assert result['issues'] == ['capex_ambiguo:6.02.07']
    assert all(v['state'] == 'verified' for v in review_source_integrity(result['accounts'], ROOT))
    backup = OUT/'accounting_reviews_before_suzano.json'
    with backup.open('xb') as f:
        f.write(previous_bytes)
    write_json(OUT/'suzano_partial_registered.json', {'review': proposal,
        'before_config_sha256': hashlib.sha256(previous_bytes).hexdigest(),
        'source_pdf_sha256': sha, 'after_flow': result})
    write_json(path, records+[proposal])
    print('Revisão parcial registrada: duas classificações resolvidas; fomento bloqueante e FCF nulo.')


if __name__ == '__main__':
    main()
