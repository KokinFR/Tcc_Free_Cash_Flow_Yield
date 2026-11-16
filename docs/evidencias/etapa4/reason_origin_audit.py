"""Mapa de origem dos motivos nos snapshots de base; nenhuma execução é alterada."""
from pathlib import Path
from collections import Counter
import sys
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import read_json,write_json,now

E=Path(__file__).parent
audit=read_json(E/'pipeline_audit.json')
runs={s:read_json(ROOT/'data/runs'/audit[s]['id']/'results.json') for s in ['current','latest']}
if '--after' in sys.argv:
 from fcf.storage import latest_run
 runs={s:latest_run(s) for s in ['current','latest']}
# Arquivo, função, condição geradora e requisito de evidência. A frequência é
# calculada da execução preservada, nunca usada como alvo de aprovação.
definitions={
 'escala_quantidade_nao_verificada':('market.py','validate_market','Sem escala acionária explícita comprovada nem revisão exata válida; também emitida no retorno antecipado sem evidência.','Fonte própria da unidade/precisão, distinta de ESCALA_MOEDA.'),
 'identidade_ativo_classe_nao_verificada':('market.py','validate_market','Classes não únicas, espécie fora de ON/PN, classe/fonte ausente, ticker ausente sem identificação de não negociada, ou conflito; também retorno sem evidência.','Mapeamento documental de CNPJ/CVM/classe/ativo e vigência.'),
 'cotacoes_compativeis_ausentes':('market.py','validate_market','Retorno antecipado quando compose_evidence não produziu evidência de mercado para documento/data.','Identidade vigente e cotação aplicável; ausência genérica não significa preço zero.'),
 'capex_ambiguo':('accounting.py','analyze_cashflow','Subconta 6.02 continua economicamente ambígua e tem valor relevante ou desconhecido; composição líquida/compensada pode requerer abertura mesmo com resultado zero.','Descrição/contexto/revisão que identifique aquisição operacional bruta ou exclusão.'),
 'capex_nao_identificado':('accounting.py','analyze_cashflow','Não há subconta incluída como aquisição operacional após classificação e tratamento da hierarquia.','Aquisição identificada ou prova explícita de CAPEX zero; total 6.02 não substitui.'),
 'composicao_capital_ausente':('market.py','validate_market','capital_rows não contém uma única linha da composição da identidade selecionada (zero linhas neste motivo).','CNPJ/referência/versão e código CVM compatíveis, sem substituir versão.'),
 'sem_acao_b3_identificada_no_cadastro_da_data':('pipeline.py','_process','trading_status=no_equity_identified e nenhuma evidência de mercado: substitui os erros genéricos de mercado por ausência de ação na data.','Cadastro FCA da data/ano; não é erro contábil.'),
 'eventos_societarios_nao_verificados':('market.py','validate_market','events_review e/ou events_review_source não foram comprovados por build_evidence no intervalo pertinente.','Revisão com fonte/intervalo; posição e todas as cotações na mesma data dispensam transporte.'),
 'valor_mercado_nao_positivo_finito':('market.py','validate_market','Soma reconstruída parcial não é finita/positiva; pode ser consequência da falta de quantidades, não sinal de preço zero.','Quantidades e preços suficientes para total positivo e finito.'),
 'valor_mercado_incompleto_quantidades':('market.py','validate_market','checks.quantities=false após integração, completude das classes, escala e reconciliação do capital.','Todas as contagens emitidas/tesouraria por classe reconciliadas ou revisão exata justificada.'),
 'quantidade':('market.py','validate_market','Conversão inteira falhou, espécie inválida ou tesouraria excedeu emitidas, por classe.','Inteiros exatos não negativos; precisão preservada e tesouraria não superior às emitidas.'),
 'classes_capital_nao_reconciliadas':('market.py','validate_market','Evidência não declara todas as classes verificadas e/ou falta fonte das classes; build_evidence não encontrou posições necessárias.','Fechamento do conjunto de classes documentado, incluindo especiais sem negociação.'),
 'classe':('market.py','validate_market','Falha de preço/identidade do fornecedor/moeda/ajuste/data ou classe não negociada, por classe. Ver sufixo de cada motivo.','Preço positivo BRL, sem ajuste incompatível, fonte e pregão compatível com o cenário.'),
 'valor_mercado_incompleto_precos':('market.py','validate_market','checks.prices=false porque falta preço válido de classe líquida necessária ou as classes têm pregões diferentes.','Todas as classes necessárias com cotações na mesma data compatível.'),
 'dfc_documento_selecionado_ausente':('accounting.py','analyze_cashflow','Frame vazio: a versão selecionada não foi encontrada ou select_statement não pôde escolher demonstração.','Conteúdo da DFC da identidade exata e aplicabilidade do quadro.'),
 'entregas_mesmo_dia_referencias_distintas':('selection.py','select_documents','Última data de recebimento tem mais de uma referência; índice diário não prova ordem intradiária.','Ordem/documento inequívoco; não desempatar referências pelo número da versão.'),
 'conta_duplicada_mesmo_documento':('accounting.py','analyze_cashflow','Código de conta relevante aparece mais de uma vez na mesma DFC/coluna ÚLTIMO.','Unicidade/explicação documental; não somar duplicatas automaticamente.'),
 'dfc_individual_incompleta':('statements.py','select_statement','Escopo individual aplicável, mas nenhum método tem conteúdo útil ou prova explícita de DFC zero.','DFC individual pertinente e dados necessários preenchidos.'),
 'dfc_integralmente_zerada_exige_comprovacao':('statements.py','select_statement','Método do escopo aplicável contém somente zeros, sem revisão zero_validated válida.','Prova de preenchimento/aplicabilidade; não confundir quadro zerado com FCO zero legítimo.'),
 'consolidado_sem_conteudo_aplicabilidade_nao_comprovada':('statements.py','select_statement','Quadro consolidado existe, mas não tem conteúdo útil e não há revisão válida que resolva escopo.','Revisão societária documental; não escolher individual por valor maior.'),
 'classes_duplicadas_ou_ausentes':('market.py','validate_market','Lista de classes vazia, IDs de classe repetidos ou ticker duplicado dentro da evidência.','Classes e identidades unívocas; não duplicar capital por ativos sobrepostos.'),
 'capex_conflito_de_sinal':('accounting.py','analyze_cashflow','Aquisições incluídas possuem sinais positivos e negativos no mesmo total sem revisão que esclareça.','Convenção e natureza dos fluxos compatíveis; não compensar desembolsos silenciosamente.'),
 'posicao_acionaria_nao_comprovada_no_fechamento_atual':('market.py','validate_market','No latest, data/limite de validade da posição não incluem todos os pregões efetivos (ou faltam/ são inválidos).','Posição e eventos até o pregão escolhido; conciliação aritmética anual não demonstra vigência atual.'),
}

suffix_conditions={
 'quantidade_ausente_ou_invalida':'Campo issued/treasury vazio, None, bool ou ilegível; nunca é convertido em zero.',
 'yahoo_sem_historico_ou_fechamento_compativel':'Sem preço selecionado e última tentativa Yahoo no_history/no_completed_close.',
 'yahoo_adjustment_unverified':'Sem preço selecionado e cobertura de ajustes do fornecedor não comprovada.',
 'yahoo_identity_conflict':'Sem preço selecionado e metadados do símbolo/tipo de instrumento divergem da consulta.',
 'preco_ausente':'Nenhuma cotação aplicável, sem estado específico de fornecedor que a explique.',
 'preco_bruto_brl_invalido':'Preço não positivo/não finito, moeda não BRL, adjusted diferente de false ou sem fonte.',
 'classe_sem_preco_negociado':'Classe documentada não negociada com quantidade líquida positiva; exige valoração própria, não preço zero nem preço de outra classe.',
}
definitions.update({
 'capex_hierarquia_compensacao_de_sinais':('accounting.py','analyze_cashflow','Descendentes de aquisição misturam sinais de entrada e saída; o subtotal não comprova o desembolso bruto.','Abertura sem compensação ou revisão documental pertinente.'),
 'capex_hierarquia_inconsistente':('accounting.py','analyze_cashflow','Detalhamento incompatível ou subtotal divergente dos filhos.','Reconciliação da hierarquia completa.'),
 'capex_zero_liquido_sem_abertura':('accounting.py','analyze_cashflow','Zero em rubrica explicitamente mista de aquisição e alienação sem abertura dos componentes brutos.','Separação documental; zero genérico ou palavra líquido isolada não aciona o veto.'),
 'fluxo_nao_finito':('accounting.py','analyze_cashflow','Soma de CAPEX ou FCF resulta não finita, inclusive quando outra pendência já existe.','Valores finitos que componham uma soma finita.')})
counts={s:Counter(x for c in r['companies'] for x in set(c['issues'])) for s,r in runs.items()}
prefix_counts={s:Counter(x for c in r['companies'] for x in {i.split(':')[0] for i in c['issues']}) for s,r in runs.items()}
prefixes=sorted(set(prefix_counts['current'])|set(prefix_counts['latest']))
assert not set(prefixes)-definitions.keys(),set(prefixes)-definitions.keys()
categories=[]
for prefix in prefixes:
    file,function,condition,evidence=definitions[prefix]
    path=ROOT/'src/fcf'/file
    lines=path.read_text(encoding='utf-8').splitlines()
    categories.append({'prefix':prefix,'source_file':'src/fcf/'+file,'function':function,
       'source_line_hints_at_audit':[i for i,line in enumerate(lines,1) if prefix in line],
       'condition':condition,'evidence_required':evidence,
       'frequency':{s:prefix_counts[s][prefix] for s in runs}})
reasons=[]
for code in sorted(set(counts['current'])|set(counts['latest'])):
    suffix=code.split(':')[-1]
    reasons.append({'code':code,'origin_prefix':code.split(':')[0],
       'detail':suffix_conditions.get(suffix),'frequency':{s:counts[s][code] for s in runs}})
result={'checked_at':now(),'scope':('snapshots finais' if '--after' in sys.argv else 'snapshots de base reproduzidos')+'; contagens não se somam porque motivos se sobrepõem',
        'runs':{s:r['id'] for s,r in runs.items()},'categories':categories,'reasons':reasons,
        'hypotheses':[{'hypothesis':'CNPJ textual diverge entre seções e perde dados na pré-indexação','verdict':'Não observado: nenhum dos 17 ZIPs apresentou mais de uma representação por CNPJ entre DFC/BPA/capital.'},
          {'hypothesis':'Uma linha null não pertinente invalida a DFC inteira antes da análise de necessidade','verdict':'Confirmado em repro sintético e corrigido em statements.py; nenhum quadro da base atual tinha state invalid.'},
          {'hypothesis':'Revisões de Petrobras/WEG/TIM/Vale não são consumidas','verdict':'Não observado: quatro revisões correspondem à identidade e nove contas revisadas foram consumidas; individual TIM correta.'},
          {'hypothesis':'Flags contábeis remanescentes travam as companhias da interseção','verdict':'Não observado no baseline: das 33 current, 31 travam só por eventos e 2 não têm pendências. As 34 latest travam só por eventos+vigência do capital.'}]}
write_json(E/('reason_origins_after.json' if '--after' in sys.argv else 'reason_origins.json'),result)
print('Mapped',len(categories),'prefixes and',len(reasons),'full codes')
