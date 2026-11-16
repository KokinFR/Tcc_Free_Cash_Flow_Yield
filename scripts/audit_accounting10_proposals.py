"""Independent provenance/binding/arithmetic checks after manual economic review."""
from pathlib import Path
from datetime import datetime, timezone
from decimal import Decimal
import argparse, csv, hashlib, json, re

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/evidencias/etapa10/accounting'
EXPECTED = {
    '15141799000103': ('403186', ['231851', '68265'], '103070'),
    '61374161000130': ('54887', ['12874'], '42013'),
    '12420164000157': ('276580', ['45494', '105823'], '125263'),
    '17245234000100': ('18395', ['20642'], '-2247'),
    '82901000000127': ('920024', ['63885', '36264'], '819875'),
    '61486650000183': ('-36349', ['270396', '19901'], '-326646'),
    '09114805000130': ('401422', ['480119'], '-78697'),
    '42278473000103': ('518243', ['2044', '17265'], '498934'),
    '02429144000193': ('7162797', ['369941', '20543', '4963868'], '1808445'),
}
GUARDS = {
    '15141799000103': 'Cultivo/manutenção de floresta não circulante com ciclo aproximado de sete anos, documentado em BPA/políticas6.3/6.4/notas18/37. Não denominar planta portadora, não incluir madeira colhida em estoque/produto biológico circulante comprado, valor justo ou exaustão.',
    '61374161000130': 'Exclusão da natureza societária documentada por DFC separada/política2.6/nota7. Não afirmar conciliação de evento individual8291MIL nem usar saldos de participações como caixa.',
    '12420164000157': 'Exclusão da natureza societária documentada pela DFC separada e notas12/14. Não afirmar conciliação de evento individual14209MIL; goodwill/mais-valias/adquiridas não são CAPEX operacional próprio.',
    '17245234000100': 'Caixa incorporado169MIL exato na nota1.2, físico34, e DFC anual. Incorporadas em30/09/2025; nota1.2, físico33, explica apresentação individual2025. Não somar ao CAPEX os ativos incorporados191226MIL/PPE,3290MIL/ROU e38MIL/intangível.',
    '82901000000127': 'Outros investimentos consolidados são cotasFIP e participaçãoGruvi; a atividade software da investida não é software adquirido para uso próprio. Saldos7400/5849MIL são totais consolidados2025/2024, não valores individuais deFIP/Gruvi. Não usar diferença de saldo como pagamento.',
    '61486650000183': 'Quatro linhas explicitam caixa desconsolidado, separado de PPE/intangível e receita de alienação. Ímpar93498MIL corroborado na nota2; operaçõesMaipú/Mantris em30/09 eHSD em30/12 confirmadas nas notas. Não se afirma abertura bruta autônoma pelas notas das outras três cifras; a classificação de caixa retirado do perímetro já está explícita na própriaDFC.',
    '09114805000130': 'A compra de95%daAiuká é societária: primeira parcela5890MIL paga em02/01/2025,950MIL a pagar em2027 e411MIL caixa adquirido corroborado noPPA. Não incluir contraprestação futura, ativos e goodwill incorporados; PPE480119MIL permanece separado.',
    '42278473000103': 'Aquisições2969MIL referem-se à natureza societária/contas a pagar de investidas. Transação615MIL corresponde à saída do sócio não controladorConsegBSB emnovembro, sem perda de controle, DMPLnotaIII. DFCanualconsolidada estruturada está nos físicos21/22, e completa nos59/60;23/24sãoDMPL. Comparativo2024deFCOestruturado512456difere daDFCcompleta506884, não usado no numerador2025de518243MIL, que coincide.',
    '02429144000193': 'Ativo contratual representa infraestrutura de concessões em construção, não carteira de títulos. Usar4963868MIL daDFCdeinvestimento, sem usar5990727MIL de adições patrimoniais nem os111696MIL nãocaixa da nota35. Adições de transmissão757746MIL já deduzidas em6.01.02.08 permanecem noFCO, sem segunda dedução. Redução de capital44377MIL permanece fora deCAPEX; não compensar recebimento contra compras brutas.',
}

def load(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8-sig'))

def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--version', default='v2')
    args = p.parse_args()
    proposal_path = f'docs/evidencias/etapa10/coverage/documented_account_reviews_{args.version}.json'
    verification_path = f'docs/evidencias/etapa10/coverage/review_verification_{args.version}.json'
    image_path = f'docs/evidencias/etapa10/coverage/rendered_pages_{args.version}.json'
    proposals, verification, images = load(proposal_path), load(verification_path), load(image_path)
    proposal_sha = sha(proposal_path)
    snapshot_path = OUT / 'audit_inputs' / f'proposals_{args.version}_{proposal_sha[:12]}.json'
    snapshot_path.parent.mkdir(exist_ok=True)
    if not snapshot_path.exists():
        snapshot_path.write_bytes((ROOT / proposal_path).read_bytes())
    assert sha(snapshot_path.relative_to(ROOT)) == proposal_sha
    image_count = 0
    for row in images:
        assert sha(row['pdf']) == row['pdf_sha256']
        for pg in row['pages']:
            assert sha(pg['file']) == pg['sha256']
            image_count += 1
    audit = []
    for review in proposals:
        cnpj = review['cnpj']
        replay = next(r for r in verification if r['cnpj'] == cnpj)
        source = review['supporting_sources'][0]
        for file_key, sha_key in [('file', 'sha256'), ('pdf_file', 'pdf_sha256')]:
            assert sha(source[file_key]) == source[sha_key]
        assert sha(replay['fixture']) == replay['fixture_sha256']
        with (ROOT / replay['fixture']).open(encoding='utf-8-sig', newline='') as stream:
            rows = [r for r in csv.DictReader(stream, delimiter=';') if r['ORDEM_EXERC'] == 'ÚLTIMO']
        for row in rows:
            assert re.sub(r'\D', '', row['CNPJ_CIA']) == cnpj
            assert row['VERSAO'] == review['version'] and row['DT_REFER'] == review['reference']
            assert row['DT_INI_EXERC'] == '2025-01-01' and row['DT_FIM_EXERC'] == '2025-12-31'
            assert row['MOEDA'] == 'REAL' and row['ESCALA_MOEDA'] == 'MIL'
            assert ('Consolidado' in row['GRUPO_DFP']) == review['statement'].endswith('_con')
        for code, account in review['accounts'].items():
            row = next(r for r in rows if r['CD_CONTA'] == code)
            assert Decimal(row['VL_CONTA']) == Decimal(account['raw_value'])
            assert row['DS_CONTA'] == account['description']
        fco, capex, fcf = EXPECTED[cnpj]
        assert Decimal(fco) - sum(Decimal(n) for n in capex) == Decimal(fcf)
        assert Decimal(str(replay['after']['fcf'])) == Decimal(fcf) * 1000
        audit.append({'cnpj': cnpj, 'document_id': review['document_id'], 'version': review['version'],
                      'statement': review['statement'], 'accepted': True,
                      'originals_fixtures_and_bindings_verified': True,
                      'independent_arithmetic_mil': {'fco': fco, 'capex_components': capex, 'fcf': fcf},
                      'decision_scope_guard': GUARDS[cnpj],
                      'review_accounts': list(review['accounts']),
                      'source_file': source['pdf_file'], 'source_sha256': source['pdf_sha256'],
                      'physical_pages': source['pages']})
    result = {'audited_at': datetime.now(timezone.utc).isoformat(),
              'proposal_file': proposal_path, 'proposal_sha256': proposal_sha,
              'proposal_snapshot': snapshot_path.relative_to(ROOT).as_posix(),
              'cases': audit, 'png_hashes_verified': image_count,
              'limitations': 'Revisão manual de natureza das rubricas indicadas, integridade física/vínculos e aritmética independente. Não certifica todas as linhas, todo o ranking, quantidades, preços ou eventos. Nenhuma evidência ativa foi alterada.'}
    target = OUT / f'primary_audit10_{args.version}.json'
    target.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'audit': target.relative_to(ROOT).as_posix(), 'accepted_companies': len(audit),
                      'accepted_account_decisions': sum(len(r['review_accounts']) for r in audit),
                      'verified_pngs': image_count}, ensure_ascii=True))

if __name__ == '__main__':
    main()
