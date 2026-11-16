# Revisao independente do codigo - etapa 9

Revisao encerrada em 2026-11-15T06:04:54.121963+00:00. Resultado: APROVADA nas reproducoes verificadas.

Foram executados 22 testes dirigidos, com 0 falhas, 0 erros e 0 ignorados. Os hashes do codigo examinado, nomes de testes e log integral estao em [code_review.json](code_review.json). Nenhum arquivo ativo ou fonte foi alterado por esta revisao.

## CR9-01 - Hierarquia com abertura documental de agregado zero

Antes: Pai include cobria filha components de agregado zero e CAPEX bruto relevante, omitindo o desembolso.

Depois: A hierarquia fica inconsistente; CAPEX e FCF ficam indisponiveis.

Verificacao: `test_accounting9.DocumentedComponentTests.test_zero_net_component_child_cannot_be_hidden_under_included_parent`.

## CR9-02 - Abertura somente de componentes excluidos

Antes: A representacao components inferia CAPEX global zero sem aquisicao operacional declarada.

Depois: Sem componente incluido ou base explicita de zero, preserva capex_nao_identificado.

Verificacao: `test_accounting9.DocumentedComponentTests.test_all_excluded_components_do_not_infer_zero_global_capex`.

## CR9-03 - Rubricas mistas com arrendamento e investimentos genericos

Antes: Pagamentos de arrendamentos e equipamentos era excluido; aquisicao de imobilizado e investimentos diversos era integralmente incluida.

Depois: Os dois objetos exigem abertura; pagamentos isolados de arrendamento e juros continuam excluidos.

Verificacao: `test_accounting9.LeaseMixedRegressionTests.test_isolated_lease_and_liability_payment_remain_outside_capex`, `test_accounting9.LeaseMixedRegressionTests.test_unidentified_investments_mixed_with_operating_assets_need_opening`.

## CR9-04 - Protecao do hash em atualizacao de metadata

Antes: Trocar source_sha256 era aceito como fatos financeiros inalterados.

Depois: Troca de bytes/hash deixa de ser atualizacao exclusiva de metadata.

Verificacao: `test_accounting9.MetadataProtectionTests.test_source_bytes_or_economic_decision_are_not_metadata_only_changes`.

## CR9-05 - Bloqueio global em componente com agregado zero

Antes: Conflito de sinais bloqueava o FCF, mas a rubrica com CAPEX bruto era apresentada como observacao.

Depois: A rubrica recebe blocks_fcf e sai das observacoes sem bloqueio.

Verificacao: `test_accounting9.DocumentedComponentTests.test_zero_net_component_receives_global_sign_block_and_is_not_observation`.

## CR9-06 - Estrutura nula em componente

Antes: Um elemento null provocava AttributeError e interrompia a validacao.

Depois: Estrutura invalida retorna revisao contabil invalida e preserva FCF indisponivel.

Verificacao: `test_accounting9.DocumentedComponentTests.test_incomplete_or_inconsistent_component_evidence_stays_pending`.

## CR9-07 - Atribuicao de revisao invalida de FCO na matriz

Antes: revisao_contabil_invalida:6.01 mantinha fco_valid verdadeiro e derrubava capex_valid.

Depois: A matriz invalida FCO e preserva a validacao independente do CAPEX.

Verificacao: `test_accounting9.MetadataProtectionTests.test_invalid_fco_review_is_attributed_to_fco_in_requirements`.

## Aplicabilidade e limites

Smart Fit: o fixture anual selecionado e a abertura documentada preservam FCO de R$2.092.680.000, CAPEX de R$2.339.120.000 e FCF de -R$246.440.000. SMTO: o replay isolado anterior corroborou FCO de R$3.224.879.000, CAPEX de R$2.626.198.000 e FCF de R$598.681.000; a prova primaria de exercicio, escopo e unidade acompanha [primary_scope_verification.json](accounting/primary_scope_verification.json). Estes controles nao substituem as execucoes finais e suas regras de mercado.

- Nao equivale a auditoria universal das descricoes textuais ou a prova automatica do conteudo economico de qualquer PDF.
- Os cenarios finais, cobertura total, capital/precos/eventos e navegador pertencem aos respectivos relatorios e execucoes finais.
- Fixtures sinteticas mutadas demonstram as condicoes dos bugs; seus numeros nao substituem os resultados reais publicados.
- A aprovacao cobre os hashes registrados; alteracoes posteriores exigem nova verificacao pertinente.
- Uma abertura valida mantem exigencias de identidade, periodo, versao, escopo, moeda, escala, sinais e soma exata; ausencia documental nao virou zero.

## Preparacao do pacote compacto

O script `scripts/package_stage9_compact.py` foi apenas escrito e verificado por AST/importacao. O verificador independente foi compilado; um ZIP sintetico em memoria passou na verificacao CRC/SHA e uma adulteracao foi recusada. Caminhos inseguros foram recusados. Nenhum build financeiro foi executado nesta frente. A construcao exige comparacao, execucoes finais, testes e navegador aprovados e mutuamente vinculados.
