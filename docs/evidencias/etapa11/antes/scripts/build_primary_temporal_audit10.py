"""Capture the independent, source-directed temporal audit; no active mutation."""
from pathlib import Path
import hashlib, json, shutil
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/evidencias/etapa10/accounting'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    inputs = []
    objects = {}
    for name in ['temporal_additional_proposals_v2.json', 'quantity_counterevidence_v2.json',
                 'temporal_followup_proposals_v3.json']:
        path = ROOT / 'docs/evidencias/etapa10/capital' / name
        value = json.loads(path.read_text(encoding='utf-8'))
        hashed = sha(path)
        copy = OUT / 'audit_inputs' / f'{path.stem}_{hashed[:12]}.json'
        copy.parent.mkdir(parents=True, exist_ok=True)
        if copy.exists():
            assert sha(copy) == hashed
        else:
            shutil.copyfile(path, copy)
        inputs.append({'file': path.relative_to(ROOT).as_posix(), 'sha256': hashed,
                       'immutable_snapshot': copy.relative_to(ROOT).as_posix()})
        objects[name] = value
    sources = json.loads((OUT / 'primary_temporal_pages10.json').read_text(encoding='utf-8'))
    cpfl = json.loads((OUT / 'primary_temporal_cpfl_pages10.json').read_text(encoding='utf-8'))
    sources += [{**s, 'cnpj': '02429144000193', 'source_url': s['url'],
                 'bytes_actual': (ROOT / s['file']).stat().st_size, 'bytes_metadata': s['bytes']}
                for s in cpfl]
    for source in sources:
        path = ROOT / source['source_file']
        assert sha(path) == source['source_sha256']
        assert path.stat().st_size == source['bytes_actual'] == source['bytes_metadata']
        for page in source['pages']:
            assert sha(ROOT / page['png']) == page['png_sha256']

    rows = [
      {'cnpj': '09114805000130', 'name': 'Oceanpact', 'document_id': '155072',
       'decision': 'accept_scoped_invariance', 'issued_units': 199959554, 'treasury_units': 612201,
       'annual_pages': [3, 13, 28, 91, 94, 95, 96], 'monthly_document': '990444',
       'holder_identity': 'Oceanpact Serviços Marítimos S.A.; CNPJ09.114.805/0001-30; qualificação saldo em tesouraria de valores mobiliários de emissão da Companhia.',
       'issued_effect': 'Nota24.1:199.959.554ON totalmente integralizadas. As DMPL individuais/consolidadas anuais completas não registram emissão ou cancelamento de capital. A nota23 distingue RSUs com vesting futuro2026–2028 de emissão já efetivada.',
       'treasury_effect': 'O próprio formulário990444v1,p1,dezembro2025, marca ocorreram somente as seguintes operações: saldo612.868ON, única transferência667ON em05/12 por concessão, saldo612.201ON. Assim,30–31/12 estão dentro do mês fechado e depois da única transferência declarada.',
       'rejected_inferences': ['A autorização para recomprar5.998.787ON até13/11 não significa compras efetivas.', 'As753.700 ações recompradas citadas cumulativamente não são automaticamente atribuídas a2025.', 'A igualdade de saldos anuais não é usada isoladamente para interpolar quantidade diária.']},
      {'cnpj': '82901000000127', 'name': 'Intelbras', 'document_id': '154903',
       'decision': 'accept_scoped_invariance', 'issued_units': 327611110, 'treasury_units': 329500,
       'annual_pages': [2, 11, 24, 77, 78, 80], 'monthly_document': '989342',
       'holder_identity': 'Titular Intelbras S.A., CNPJ82.901.000/0001-27, idêntico ao emissor. O campo qualificação vazio não invalida o CNPJ e o nome expressos; não é titular administrador ou terceiro.',
       'issued_effect': 'Nota21(a),p77: capitalização de reservas300.000MIL em29/04 sem emissão de novas ações, conciliada nas DMPL completas;327.611.110ON. Variação monetária do capital não é variação de quantidade.',
       'treasury_effect': 'Nota21(d),p78:46.730+282.770=329.500ON. Próprio989342v1,p1,dezembro2025, declara somente compras de11.750ON em17/12 e11.750ON em26/12:306.000+23.500=329.500ON. Ambas antecedem30/12 e não há outra operação declarada no mês.',
       'rejected_inferences': ['Limite400.000ON do programa até30/03/2026 não é quantidade efetivamente recomprada.', 'Ausência de instrumentos dilutivos em31/12 não substitui o exame das mutações anuais.', 'Não estender o fechamento mensal para cotações de2026.']},
      {'cnpj': '61486650000183', 'name': 'Dasa', 'document_id': '155752',
       'decision': 'accept_scoped_invariance', 'issued_units': 1255007048, 'treasury_units': 5232506,
       'annual_pages': [3, 12, 24, 85], 'monthly_document': '989966',
       'holder_identity': 'Diagnósticos da América S.A.; CNPJ61.486.650/0001-83; qualificação Companhia–Tesouraria, com denominação da própria emissora.',
       'issued_effect': 'RCA898206v1,30/04,p2:404 bônus efetivamente exercidos e pagos à vista;404ON totalmente subscritas e integralizadas; o capital passou de1.255.006.644 a1.255.007.048ON. Aviso898226v1 confirma exercício01–15/04. Nota22(a),p85 e DMPL completas anuais conciliam esse único aumento1MIL.',
       'treasury_effect': 'Próprio989966v1,p1,dezembro2025: checkbox explícito de nenhuma operação, saldo inicial e final5.232.506ON. Cobre30–31/12 no mês declarado.',
       'rejected_inferences': ['O limite autorizado1.600.000.000ON não é capital emitido.', 'A RCA não é tratada apenas como aprovação futura: a própria ata prova pagamento, integralização e quantidade que passou a compor o capital.', 'Custo contábil79.136MIL constante não implica quantidade constante: a tesouraria caiu129.244ON em2025.', 'Despesa de remuneração na DMPL não implica automaticamente entrega de ações em dezembro.']},
      {'cnpj': '02429144000193', 'name': 'CPFL Energia', 'document_id': '155108',
       'decision': 'accept_scoped_invariance', 'issued_units': 1152254440, 'treasury_units': 0,
       'annual_pages': [3, 11, 12, 26, 95, 120, 121, 127, 139], 'monthly_document': '990206',
       'holder_identity': 'O formulário990206 contém posições de controladores e administradores e não identifica um titular próprio. Nenhum saldo pessoal desse formulário é utilizado como tesouraria da emissora.',
       'issued_effect': 'DFP155108v1,p3,em unidades:1.152.254.440ON,0 próprias. DMPL completas individualp12 e consolidadap26 não contêm emissão/cancelamento da emissora: a redução1.122MIL é exclusivamente de não controladores. O aporte e conversãoON/PN de05/12 da nota13.6,p95,ocorrem na investida CPFL Transmissão, sem alterar CPFE3.',
       'treasury_effect': 'Nota24.1,p121,afirma que historicamente a Companhia não vem adquirindo suas próprias ações no mercado. A afirmação é julgada junto às DMPL completas sem compra/alienação própria, DFC individualp11 com financiamento integralmente aberto em dividendos/JCP−3.209.618MIL e ILP em recursos financeiros/múltiplos salariais,p120. Nota31,p127,corrobora benefícios curtos,pós-emprego e outros de longo prazo. O conjunto anual sustenta inexistência de aquisição/entrega própria no intervalo30–31/12; não depende só do zero final.',
       'rejected_inferences': ['Não usar o checkbox de ausência de operações dos controladores/administradores como prova da própria Companhia.', 'Não confundir conversãoON/PN da investida CPFL Transmissão com alteração de classe da emissora CPFL Energia.', 'Não usar saldo anual igual/zero de forma isolada nem estender a conclusão anual para2026.', 'A referência histórica a não adquirir próprias é contextualizada no conjunto anual completo; não é declaração mensal automática.']},
      {'cnpj': '42278473000103', 'name': 'Wiz', 'document_id': '155497',
       'decision': 'accept_conflicting_counterevidence_preserve_block', 'issued_units': 159907282,
       'annual_treasury_units': 0, 'monthly_treasury_units': 137,
       'annual_pages': [3, 12, 25, 100, 101], 'monthly_document': '990545',
       'holder_identity': 'Denominação WIZ CO; titular WIZ Soluções e Corretagem de Seguros S.A.; mesmo CNPJ42.278.473/0001-03 e qualificação Companhia–Tesouraria. A razão social antiga não transforma o titular em terceiro.',
       'issued_effect': 'DFP155497v1,p3:quadro explicitamente em unidades,159.907.282ON e tesouraria0ON; nota24,p101,capital integralizado. Não converter MIL da unidade monetária das notas em escala de ações.',
       'treasury_effect': '990545v1,p1,dezembro2025: nenhuma operação,137ON na abertura e no fechamento. Mesma emissora/classe/data da DFP com0ON: contradição documental material, mesmo que numericamente pequena.',
       'rejected_inferences': ['Não substituir0 por137 automaticamente por maior atualidade do envio.', 'Não arredondar137 para zero.', 'Não registrar ponte temporal ou desbloquear valuation sem retificação/conciliação documental específica.'],
       'metadata_gap_in_audited_v2': 'Registro proposto não contém source_sha256 superior; ambas as fontes físicas corretas constam em unit_evidence. Solicitei ao autor explicitar o hash primário no próximo arquivo, mantendo os fatos e o conflito.'}
    ]
    for row in rows:
        row.update(class_id='ON', reference='2025-12-31', version='1', quantity_unit='shares',
                   scope={'from_date': '2025-12-30', 'to_date': '2025-12-31',
                          'no_transport_beyond_month': True, 'issued_automatic_monthly_support': False})
        row['sources'] = [s for s in sources if s['cnpj'] == row['cnpj']]
    result = {'reviewed_at': datetime.now(timezone.utc).isoformat(), 'input_files': inputs,
              'audit_kind': 'independent_primary_documentary_temporal_review',
              'active_records_modified': False, 'accepted_invariance_events': 4,
              'accepted_conflicting_positions': 1, 'conflict_resolution_authorized': False,
              'scope': 'Mérito documental dirigido: período, classe, unidade, titular próprio, atos efetivamente realizados e intervalo. Não certifica todo o mercado nem substitui testes ou recálculo financeiro.',
              'all_physical_hashes_and_bytes_verified': True, 'all_selected_png_hashes_verified': True,
              'cases': rows}
    (OUT / 'primary_temporal_audit10.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    lines = ['# Auditoria independente das propostas temporais adicionais — etapa10', '', result['scope'], '',
             'Resultado: quatro invariâncias aceitas exclusivamente para ON,30–31/12/2025; contraprova Wiz aceita como conflito a preservar. Não houve alteração de configuração, bundle ou resultados ativos.', '',
             'Os arquivos propostos auditados foram copiados de forma imutável em `audit_inputs`; os hashes, bytes reais, textos por página e PNGs constam no [JSON desta auditoria](primary_temporal_audit10.json), no [índice visual adicional](primary_temporal_pages10.json) e no [índice visual CPFL](primary_temporal_cpfl_pages10.json). As páginas abaixo são físicas, começando em1.', '']
    for row in rows:
        lines += [f"## {row['name']} — {row['cnpj']}", '', f"**Decisão:** `{row['decision']}`. DFP{row['document_id']}v1,31/12/2025,ON,quantidades em ações.", '', row['holder_identity'], '', row['issued_effect'], '', row['treasury_effect'], '']
        lines += ['Limites da conclusão:', ''] + ['- '+s for s in row['rejected_inferences']] + ['']
        if row.get('metadata_gap_in_audited_v2'):
            lines += [row['metadata_gap_in_audited_v2'], '']
        lines += ['Fontes preservadas e inspecionadas:', '']
        for source in row['sources']:
            p = Path(source['source_file'])
            rel = Path('..') / Path(*p.parts[3:]) if p.parts[:3] == ('docs', 'evidencias', 'etapa10') else p
            links = ', '.join(f"[p{p['physical_page']}]({Path('temporal_pages') / Path(p['png']).name})" for p in source['pages'])
            lines += [f"- [{p.name}]({rel.as_posix()}) · [origem CVM](<{source['source_url']}>) · {source['bytes_actual']} bytes · SHA256 `{source['source_sha256']}`. PNGs: {links}."]
        lines += ['']
    (OUT / 'primary_temporal_audit10.md').write_text('\n'.join(lines)+'\n', encoding='utf-8')
    print(json.dumps({'accepted_events': 4, 'conflicting_counterevidence': 1,
                      'sources': len(sources), 'pngs': sum(len(s['pages']) for s in sources),
                      'active_records_modified': False}))

if __name__ == '__main__':
    main()
