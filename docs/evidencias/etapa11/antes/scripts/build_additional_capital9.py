"""Revisões adicionais por instrumento primário; não altera registros ativos."""
from pathlib import Path
from datetime import datetime, timezone
import copy
import hashlib
import json
import sys
import pypdfium2 as pdf

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/evidencias/etapa9/capital'
sys.path.insert(0, str(ROOT / 'src'))
sys.path.insert(0, str(ROOT / 'scripts'))
from fcf.market_batch import build_evidence
from fcf.market import validate_market
from register_stage8_evidence import source_files

def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

baseline = load(ROOT / 'data/runs/20261115T012614_c081c348/results.json')
companies = {c['cnpj']: c for c in baseline['companies']}
annual = {r['cnpj']: r for r in load(ROOT / 'docs/evidencias/etapa9/coverage/source_manifest.json')}

def event(cid, cls, pages, extras, reason, judgment, limitation):
    c = companies[cid]
    d = c['document']
    s = next(s for s in c['market']['classes'] if s['class_id'] == cls)
    a = annual[cid]
    source = {'file': a['file'], 'sha256': a['sha256'], 'url': a['url'], 'pages': pages,
              'role': 'complete_primary_annual_with_selected_document_binding'}
    return {'cnpj': cid, 'cvm': d['CD_CVM'], 'document_id': d['ID_DOC'], 'reference': d['DT_REFER'],
            'version': d['VERSAO'], 'class_id': cls, 'ticker': s['ticker'],
            'from_date': s['price_date'], 'to_date': s['position_date'], 'status': 'verified',
            'evidence_kind': 'capital_invariance', 'quantities': ['issued', 'treasury'],
            'source': a['url'], 'source_sha256': a['sha256'],
            'location': 'Anual completa, páginas físicas ' + ', '.join(map(str, pages)) + '; complementos individualizados.',
            'reason': reason, 'documentary_judgment': judgment, 'scope_limitation': limitation,
            'supporting_sources': [source] + extras,
            'expected_position': {'position_date': s['position_date'], 'issued': s['issued'], 'treasury': s['treasury']},
            'reviewed_at': datetime.now(timezone.utc).isoformat(),
            'method': 'complete_documentary_reconciliation_scoped_to_actual_class_interval'}

meta = load(OUT / 'sources/04821041000108_975329_v1.json')
assert meta['status'] == 'retrieved'
ata = {'file': meta['file'], 'sha256': meta['sha256'], 'url': meta['url'], 'pages': [1, 2, 3],
       'source_document': meta['ipe']}
events = [event('04821041000108', 'ON', [3, 7, 12, 13, 14, 27, 28, 72, 92, 93, 94, 109], [ata],
    'A nota22 e o quadro em unidades reconciliam6.286.293+96.084=6.382.377ON integralizadas. A ata975329v1 de19/11/2025 contém boletim de subscrição (p3) que declara todas96.084 subscritas naquela data e integralizadas à vista em dinheiro, e não apenas autorização futura. A nota do plano confirma exercício integral, saldo de opções0. A DMPL individual completa registra somente esse aumento7.123MIL e1.403MIL de transação entre acionistas de investida; a nota12p72 vincula os1.403MIL à MetalfrioTurquia. A CFF individual fecha345.188−289.046−12.736−61.820+7.123−7.755−3.370=−22.416MIL, sem fluxo próprio residual. Quadro exato declara próprias0 e quadro acionário complementar confirma tesouraria ausente.',
    'A cronologia de emissão/pagamento decorre do boletim contemporâneo assinado, não da data de aprovação isolada nem do aviso975413 que usa futuro. A única alteração anual de emitidas é anterior ao intervalo30–31/12. A representação anual integral de DMPL, plano exercido e financiamento permite excluir outro movimento de próprias nesse intervalo com o quadro exato. A linha consolidada intitulada ações em tesouraria não é aplicada à emissora:1.403MIL são da investidaTurquia e1.224MIL são participação de não controladores; a DFC classifica2.627MIL como transações entre acionistas de investidas.',
    'A composição acionária complementar p109 é expressamente informação não revisada; ela é corroboração e não o fundamento exclusivo. EscalaMIL vale para valores monetários;6.382.377 e96.084 são quantidades expressas em unidades. Revisão limitada aON/FRIO3 e30–31/12/2025.')]
for cls in ['ON', 'PN']:
    events.append(event('08467115000100', cls, [2, 8, 10, 11, 12, 13, 94, 95, 96], [],
        'A nota20p94 identifica capital subscrito e integralizado por68.090.916ON e164.014PN, distinguindo capital autorizado, e declara não ter havido outras transações envolvendo açõesON ou potenciais entre os balanços2025/2024. A DMPL integral2025 não tem alteração de capital nem aquisição/entrega de próprias:295MIL são241MIL do plano de opções sem exercício e54MIL do matching sem entrega, conforme nota21. A CFF fecha723.762−426.672+3.680.362−1.600.000−1.367=2.376.085MIL, sem movimento financeiro próprio. O quadro primário em unidades declara próprias0 em ambas as classes.',
        'O conjunto anual integral cobre as duas classes no intervalo30–31/12: capital/quadros exatos, representação completa de mutações, ausência explícita de outras operaçõesON, e explicação dos únicos lançamentos de remuneração. As opções mantêm112.500 no início/fim sem exercício; matching outorgado8.201 permanece integralmente pendente. Phantom refere-se a açõesEquatorial e é explicitamente passivo liquidável em caixa, não novas açõesCEEE-D. Não se converte despesa de remuneração em entrega nem se aplica operação da controladora à controlada.',
        'O informe990479 foi consultado mas seu corpo pertence aEletrobras/AXIA e suas participações, não ao livro de própriasCEEE-D, e por isso não sustenta esta revisão. A afirmação explícita de ausência de operaçõesON não é extrapolada sozinha àPN: a coberturaPN vem de toda aDMPL/CFF, composição integral de capital e nota dos planos sem entrega. Não é liberação por igualdade de pontas ou tesouraria0 isoladas.'))

proposal = {'events': events, 'baseline_run': baseline['id'], 'active_records_modified': False}
(OUT / 'temporal_additional_proposals.json').write_text(json.dumps(proposal, ensure_ascii=False, indent=2), encoding='utf-8')
checked = source_files(proposal, OUT)
bundle = copy.deepcopy(load(ROOT / 'data/market/bundle.json'))
bundle.setdefault('events', []).extend(events)
simulation = []
for cid in sorted({e['cnpj'] for e in events}):
    c = companies[cid]
    evidence = build_evidence(bundle, c['document'], c['capital_raw'])
    result = validate_market(c['capital_raw'], evidence, c['document'])
    simulation.append({'cnpj': cid, 'checks': result['checks'], 'market_cap': result['market_cap'], 'issues': result['issues']})
    assert all(result['checks'].values()), simulation[-1]
(OUT / 'additional_simulation.json').write_text(json.dumps({'checked_physical_refs': len(checked), 'results': simulation,
    'active_files_modified': False, 'scope': 'schema_and_arithmetic_only_not_production_processing'}, ensure_ascii=False, indent=2), encoding='utf-8')

renders = []
specs = [(annual[cid]['file'], p) for cid, ps in {'04821041000108': [13, 14, 28, 72, 92, 93],
         '08467115000100': [11, 13, 94, 95, 96]}.items() for p in ps] + [(meta['file'], 3)]
for filename, page in specs:
    path = ROOT / filename
    image = OUT / 'pages' / (path.stem + f'_p{page}.png')
    with pdf.PdfDocument(path) as document:
        document[page-1].render(scale=1.3).to_pil().save(image)
    renders.append({'file': image.relative_to(ROOT).as_posix(), 'sha256': sha(image), 'source_file': filename,
                    'source_sha256': sha(path), 'physical_page': page, 'render_scale': 1.3, 'source_pdf_unchanged': True})
(OUT / 'pages/additional_manifest.json').write_text(json.dumps(renders, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({'events': len(events), 'companies': len(simulation), 'checked_physical_refs': len(checked),
                  'renders': len(renders), 'simulation': simulation}, ensure_ascii=True))
