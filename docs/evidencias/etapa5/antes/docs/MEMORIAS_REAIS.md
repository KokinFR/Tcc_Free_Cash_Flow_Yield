# Memórias e diagnóstico por companhia — etapa 4

[Matrizes completas](RESULTADOS.md) contêm todas as companhias, fontes, classes, quantidades, datas, eventos, critérios e motivos.

## PETROLEO BRASILEIRO S.A. PETROBRAS

CNPJ `33000167000101`, documento `155122`, referência `2025-12-31`, recebimento `2026-03-05`, versão `1`.

| Cenário | FCO BRL | CAPEX BRL | FCF validado BRL | FCF provisório BRL | Mercado BRL | Yield % | Pendências |
| --- | --- | --- | --- | --- | --- | --- | --- |
| current | 200.333.000.000,00 | 108.714.000.000,00 | 91.619.000.000,00 | pendente | 410.254.648.612,52 | 22,33 | nenhuma |
| latest | 200.333.000.000,00 | 108.714.000.000,00 | 91.619.000.000,00 | pendente | pendente | pendente | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |

| Conta | Descrição | Bruto / escala | Estado | Decisão | Observação |
| --- | --- | --- | --- | --- | --- |
| 6.01 | Caixa Líquido Atividades Operacionais | 200333000.0000000000 / MIL | normalized | fco | Total de caixa das atividades operacionais 6.01 |
| 6.02 | Caixa Líquido Atividades de Investimento | -86114000.0000000000 / MIL | normalized | subtotal | Investimento total não é CAPEX; não utilizado na soma |
| 6.02.01 | Aquisições de ativos imobilizados e intangíveis | -108714000.0000000000 / MIL | normalized | include | Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.02 | Reduções (adições) em investimentos | 16000.0000000000 / MIL | normalized | exclude | Recebimento positivo de reduções em investimentos, separado de aquisições operacionais. Revisão mantida do exemplo Petrobras. |
| 6.02.03 | Recebimentos pela venda de ativos - Desinvestimentos | 3550000.0000000000 / MIL | normalized | exclude | Receita de alienação não é desembolso de aquisição |
| 6.02.04 | Resgates (investimentos) em aplicações financeiras | 16188000.0000000000 / MIL | normalized | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.05 | Dividendos recebidos | 706000.0000000000 / MIL | normalized | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.06 | Aquisição de direito exploratório do Excedente de Cessão Onerosa | 0.0000000000 / MIL | declared_zero | include | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.07 | Revisão Cessão Onerosa | 0.0000000000 / MIL | declared_zero | ambiguous | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.08 | Compensação financeira por Acordos de Coparticipação | 2140000.0000000000 / MIL | normalized | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.09 | Operações descontinuadas-Recursos líquidos gerados nas atividades de investimentos | 0.0000000000 / MIL | declared_zero | ambiguous | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.03.08 | Amortizações de arrendamentos | -52437000.0000000000 / MIL | normalized | exclude | Arrendamento não incorporado automaticamente |

| Cenário / classe | Ativo | Emitidas | Tesouraria | Posição | Pregão | Preço BRL | Fonte |
| --- | --- | --- | --- | --- | --- | --- | --- |
| current / ON | PETR3 | 7442231382 | 0 | 2025-12-31 | 2025-12-30 | 32,57 | documented_review |
| current / PN | PETR4 | 5446501379 | 0 | 2025-12-31 | 2025-12-30 | 30,82 | documented_review |
| latest / ON | PETR3 | 7442231382 | 0 | 2025-12-31 | 2026-11-12 | 51,05 | yfinance |
| latest / PN | PETR4 | 5446501379 | 0 | 2025-12-31 | 2026-11-12 | 44,70 | yfinance |

[Memória integral dos dois cenários](evidencias/etapa4/memory_33000167000101.json). Valores de classe sem aprovação global são parciais; estimativas do fornecedor continuam separadas.

## WEG S.A.

CNPJ `84429695000111`, documento `154872`, referência `2025-12-31`, recebimento `2026-02-25`, versão `1`.

| Cenário | FCO BRL | CAPEX BRL | FCF validado BRL | FCF provisório BRL | Mercado BRL | Yield % | Pendências |
| --- | --- | --- | --- | --- | --- | --- | --- |
| current | 6.451.033.000,00 | 2.691.321.000,00 | 3.759.712.000,00 | pendente | 203.533.211.650,23 | 1,85 | nenhuma |
| latest | 6.451.033.000,00 | 2.691.321.000,00 | 3.759.712.000,00 | pendente | pendente | pendente | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |

| Conta | Descrição | Bruto / escala | Estado | Decisão | Observação |
| --- | --- | --- | --- | --- | --- |
| 6.01 | Caixa Líquido Atividades Operacionais | 6451033.0000000000 / MIL | normalized | fco | Total de caixa das atividades operacionais 6.01 |
| 6.02 | Caixa Líquido Atividades de Investimento | -2910810.0000000000 / MIL | normalized | subtotal | Investimento total não é CAPEX; não utilizado na soma |
| 6.02.01 | Investimentos | 0.0000000000 / MIL | declared_zero | ambiguous | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.02 | Imobilizado | -2563450.0000000000 / MIL | normalized | include | DFC completa identifica expressamente aquisição de imobilizado, de caixa; concilia a rubrica abreviada do CSV. Não usar adições sem caixa das notas. |
| 6.02.03 | Intangível | -127871.0000000000 / MIL | normalized | include | DFC completa identifica expressamente aquisição de intangível, separada de alienações e de combinação de negócios. |
| 6.02.04 | Recebimento na venda de Ativo Imobilizado e Intangível | 49783.0000000000 / MIL | normalized | exclude | Receita de alienação não é desembolso de aquisição |
| 6.02.05 | Ajuste Acumulado de Conversão | 0.0000000000 / MIL | declared_zero | ambiguous | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.06 | Aquisição de Participação de não Controladores | 0.0000000000 / MIL | declared_zero | exclude | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.07 | Aplicação Financeira de Longo Prazo | 0.0000000000 / MIL | declared_zero | exclude | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.08 | Ágio em transação de capital | 0.0000000000 / MIL | declared_zero | ambiguous | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.09 | Aquisição de empresa - combinação de negócio (líquido do caixa) | -200575.0000000000 / MIL | normalized | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.10 | Caixa adquirido de combinação de negócios | 0.0000000000 / MIL | declared_zero | exclude | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.11 | Aplicações financeiras mantidas até o vencimento | -75379.0000000000 / MIL | normalized | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.12 | Resgate de aplicações financeiras | 6682.0000000000 / MIL | normalized | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.13 | Rendimento s/ aplicações financeiras | 0.0000000000 / MIL | declared_zero | exclude | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.14 | Resultado de venda de intangível | 0.0000000000 / MIL | declared_zero | exclude | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.15 | Aquisição de participação societária - coligadas | 0.0000000000 / MIL | declared_zero | exclude | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |

| Cenário / classe | Ativo | Emitidas | Tesouraria | Posição | Pregão | Preço BRL | Fonte |
| --- | --- | --- | --- | --- | --- | --- | --- |
| current / ON | WEGE3 | 4197317998 | 1622025 | 2025-12-31 | 2025-12-30 | 48,51 | documented_import |
| latest / ON | WEGE3 | 4197317998 | 1622025 | 2025-12-31 | 2026-11-12 | 51,65 | yfinance |

[Memória integral dos dois cenários](evidencias/etapa4/memory_84429695000111.json). Valores de classe sem aprovação global são parciais; estimativas do fornecedor continuam separadas.

## TIM S.A.

CNPJ `02421421000111`, documento `154688`, referência `2025-12-31`, recebimento `2026-02-10`, versão `1`.

| Cenário | FCO BRL | CAPEX BRL | FCF validado BRL | FCF provisório BRL | Mercado BRL | Yield % | Pendências |
| --- | --- | --- | --- | --- | --- | --- | --- |
| current | 13.440.069.000,00 | 4.541.495.000,00 | pendente | 8.898.574.000,00 | 50.974.181.991,48 | pendente | capex_ambiguo:6.02.04 |
| latest | 13.440.069.000,00 | 4.541.495.000,00 | pendente | 8.898.574.000,00 | pendente | pendente | capex_ambiguo:6.02.04, eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |

| Conta | Descrição | Bruto / escala | Estado | Decisão | Observação |
| --- | --- | --- | --- | --- | --- |
| 6.01 | Caixa Líquido Atividades Operacionais | 13440069.0000000000 / MIL | normalized | fco | Total de caixa das atividades operacionais 6.01 |
| 6.02 | Caixa Líquido Atividades de Investimento | -3560621.0000000000 / MIL | normalized | subtotal | Investimento total não é CAPEX; não utilizado na soma |
| 6.02.01 | Ativos financeiros ao valor justo | 0.0000000000 / MIL | declared_zero | exclude | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.02 | Adições ao imobilizado e intangível. | -4541495.0000000000 / MIL | normalized | include | Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.03 | Caixa recebido na venda de ativo imobilizado | 0.0000000000 / MIL | declared_zero | exclude | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.04 | Outros | 35095.0000000000 / MIL | normalized | ambiguous | Ingresso líquido residual Outros de35.095MIL. A DFC o separa das adições operacionais, mas sua composição não foi localizada. Política conservadora mantém pendência; não atribui natureza por sinal. |
| 6.02.05 | Caixa proveniente da incorporação da TIM PArticipações | 0.0000000000 / MIL | declared_zero | exclude | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.06 | Caixa proveniente da venda de 51% I-Systems (antiga FiberCo) (nota 1) | 0.0000000000 / MIL | declared_zero | exclude | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.07 | Contraprestação na aquisição da Cozani, líquido de caixa adquirido | 0.0000000000 / MIL | declared_zero | ambiguous | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.08 | Aumento de capital controlada Cozani | 0.0000000000 / MIL | declared_zero | exclude | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.09 | Resgates de títulos e valores mobiliários | 8002980.0000000000 / MIL | normalized | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.10 | Aplicações de títulos e valores mobiliários | -7492217.0000000000 / MIL | normalized | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.11 | Caixa proveniente da aquisição da Cozani | 0.0000000000 / MIL | declared_zero | ambiguous | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.12 | Outros ativos financeiros | 0.0000000000 / MIL | declared_zero | exclude | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.13 | Recuperação valores retidos - aquisicao Cozani | 0.0000000000 / MIL | declared_zero | ambiguous | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.14 | Aporte 5G | -84984.0000000000 / MIL | normalized | exclude | Fundo5G Upload Ventures Growth: ativo financeiro mensurado a valor justo por resultado, não infraestrutura operacional. |
| 6.02.15 | Recebimento - Acordo com Banco C6 | 520000.0000000000 / MIL | normalized | exclude | Receita de alienação não é desembolso de aquisição |
| 6.03.07 | Pagamento de passivo de arrendamento | -1563393.0000000000 / MIL | normalized | exclude | Arrendamento não incorporado automaticamente |
| 6.03.08 | Juros pagos sobre passivo de arrendamento | -1646393.0000000000 / MIL | normalized | exclude | Arrendamento não incorporado automaticamente |
| 6.03.11 | Incentivos de arrendamentos recebidos | 77918.0000000000 / MIL | normalized | exclude | Arrendamento não incorporado automaticamente |

| Cenário / classe | Ativo | Emitidas | Tesouraria | Posição | Pregão | Preço BRL | Fonte |
| --- | --- | --- | --- | --- | --- | --- | --- |
| current / ON | TIMS3 | 2392125889 | 3457567 | 2025-12-31 | 2025-12-30 | 21,34 | documented_import |
| latest / ON | TIMS3 | 2392125889 | 3457567 | 2025-12-31 | 2026-11-12 | 21,49 | yfinance |

[Memória integral dos dois cenários](evidencias/etapa4/memory_02421421000111.json). Valores de classe sem aprovação global são parciais; estimativas do fornecedor continuam separadas.

## VALE S.A.

CNPJ `33592510000154`, documento `155313`, referência `2025-12-31`, recebimento `2026-03-12`, versão `2`.

| Cenário | FCO BRL | CAPEX BRL | FCF validado BRL | FCF provisório BRL | Mercado BRL | Yield % | Pendências |
| --- | --- | --- | --- | --- | --- | --- | --- |
| current | 48.765.000.000,00 | 33.390.000.000,00 | pendente | 15.375.000.000,00 | pendente | pendente | capex_ambiguo:6.02.10, classe:PNE_GOLDEN:classe_sem_preco_negociado, valor_mercado_incompleto_precos |
| latest | 48.765.000.000,00 | 33.390.000.000,00 | pendente | 15.375.000.000,00 | pendente | pendente | capex_ambiguo:6.02.10, classe:PNE_GOLDEN:classe_sem_preco_negociado, eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual, valor_mercado_incompleto_precos |

| Conta | Descrição | Bruto / escala | Estado | Decisão | Observação |
| --- | --- | --- | --- | --- | --- |
| 6.01 | Caixa Líquido Atividades Operacionais | 48765000.0000000000 / MIL | normalized | fco | Total de caixa das atividades operacionais 6.01 |
| 6.02 | Caixa Líquido Atividades de Investimento | -38463000.0000000000 / MIL | normalized | subtotal | Investimento total não é CAPEX; não utilizado na soma |
| 6.02.01 | Investimentos a Curto Prazo | 1865000.0000000000 / MIL | normalized | exclude | Aplicações financeiras líquidas explicitadas na DFC do PDF, não aquisição operacional. |
| 6.02.02 | Empréstimos e Adiantamentos concedidos | 0.0000000000 / MIL | declared_zero | exclude | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.03 | Bloqueios e depósitos | 0.0000000000 / MIL | declared_zero | exclude | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.04 | Adições em Investimentos | 0.0000000000 / MIL | declared_zero | ambiguous | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.05 | Adições ao Imobilizado | -33390000.0000000000 / MIL | normalized | include | Investimento de caixa em imobilizado e intangível explicitado na DFC; não confundir com adições patrimoniais sem caixa. |
| 6.02.06 | Desembolso relacionado à venda da VNC | 0.0000000000 / MIL | declared_zero | exclude | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.07 | Recursos provenientes (desembolsos) da alienação de investimentos, líquidos | 4674000.0000000000 / MIL | normalized | exclude | Receita de alienação não é desembolso de aquisição |
| 6.02.08 | Dividendos/JCP Recebidos | 1719000.0000000000 / MIL | normalized | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.09 | Aquisição de subsidiária | 0.0000000000 / MIL | declared_zero | ambiguous | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.10 | Outras atividades de investimentos | -605000.0000000000 / MIL | normalized | ambiguous | Outras atividades de investimento líquidas de 605000 MIL (R$ 605 milhões): composição não localizada. Não equiparar a aplicação financeira ou CAPEX. Mantida pendência material. |
| 6.02.11 | Aplicações em fundos de investimento | 0.0000000000 / MIL | declared_zero | exclude | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.12 | Operações descontinuadas | 0.0000000000 / MIL | declared_zero | ambiguous | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.13 | Pagamentos relacionados ao rompimento da barragem de Samarco | -12726000.0000000000 / MIL | normalized | exclude | Desembolsos de reparação/provisão relativos a Samarco; divulgar separadamente. Não são aquisições operacionais do período. |
| 6.02.14 | Pagamento antecipado relacionado à repactuação dos contratos de concessão ferroviária | 0.0000000000 / MIL | declared_zero | ambiguous | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.03.05 | Arrendamentos - pagamentos | -971000.0000000000 / MIL | normalized | exclude | Arrendamento não incorporado automaticamente |

| Cenário / classe | Ativo | Emitidas | Tesouraria | Posição | Pregão | Preço BRL | Fonte |
| --- | --- | --- | --- | --- | --- | --- | --- |
| current / ON | VALE3 | 4539007568 | 270227427 | 2025-12-31 | 2025-12-30 | 71,96 | documented_import |
| current / PNE_GOLDEN | sem negociação | 12 | 0 | 2025-12-31 | None | pendente | None |
| latest / ON | VALE3 | 4539007568 | 270227427 | 2025-12-31 | 2026-11-12 | 63,95 | yfinance |
| latest / PNE_GOLDEN | sem negociação | 12 | 0 | 2025-12-31 | None | pendente | None |

[Memória integral dos dois cenários](evidencias/etapa4/memory_33592510000154.json). Valores de classe sem aprovação global são parciais; estimativas do fornecedor continuam separadas.

## 2W ECOBANK S.A. - EM RECUPERAÇÃO JUDICIAL

CNPJ `08773135000100`, documento `162083`, referência `2025-12-31`, recebimento `2026-11-05`, versão `1`.

| Cenário | FCO BRL | CAPEX BRL | FCF validado BRL | FCF provisório BRL | Mercado BRL | Yield % | Pendências |
| --- | --- | --- | --- | --- | --- | --- | --- |
| current | 5.997.000,00 | 1.038.000,00 | 4.959.000,00 | pendente | pendente | pendente | sem_acao_b3_identificada_no_cadastro_da_data |
| latest | 5.997.000,00 | 1.038.000,00 | 4.959.000,00 | pendente | pendente | pendente | sem_acao_b3_identificada_no_cadastro_da_data |

| Conta | Descrição | Bruto / escala | Estado | Decisão | Observação |
| --- | --- | --- | --- | --- | --- |
| 6.01 | Caixa Líquido Atividades Operacionais | 5997.0000000000 / MIL | normalized | fco | Total de caixa das atividades operacionais 6.01 |
| 6.02 | Caixa Líquido Atividades de Investimento | 1030.0000000000 / MIL | normalized | subtotal | Investimento total não é CAPEX; não utilizado na soma |
| 6.02.01 | Transação de capital | 0.0000000000 / MIL | declared_zero | ambiguous | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.02 | Aumento de capital em investidas | 0.0000000000 / MIL | declared_zero | exclude | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.03 | Aquisição de imobilizado | -1038.0000000000 / MIL | normalized | include | Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.06 | Aquisição de intangível - Aracati | 0.0000000000 / MIL | declared_zero | include | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.08 | Aplicações financeiras | 0.0000000000 / MIL | declared_zero | exclude | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.09 | Aquisição de Empresas | 0.0000000000 / MIL | declared_zero | exclude | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.10 | Aplicações Caixa Restrito | 0.0000000000 / MIL | declared_zero | exclude | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.11 | Resgates Caixa Restrito | 0.0000000000 / MIL | declared_zero | exclude | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.12 | Aplicação em Títulos e valores mobiliários | 0.0000000000 / MIL | declared_zero | exclude | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.13 | Resgate em Títulos e valores mobiliários | 0.0000000000 / MIL | declared_zero | exclude | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.14 | Resgastes de aplicações financeiras | 2068.0000000000 / MIL | normalized | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.15 | Recebiveis por venda de participação acionaria | 0.0000000000 / MIL | declared_zero | exclude | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.03.08 | Arrendamento financeiro - pagamento | -85.0000000000 / MIL | normalized | exclude | Arrendamento não incorporado automaticamente |

| Cenário / classe | Ativo | Emitidas | Tesouraria | Posição | Pregão | Preço BRL | Fonte |
| --- | --- | --- | --- | --- | --- | --- | --- |

[Memória integral dos dois cenários](evidencias/etapa4/memory_08773135000100.json). Valores de classe sem aprovação global são parciais; estimativas do fornecedor continuam separadas.

## JALLES MACHADO S.A.

CNPJ `02635522000195`, documento `159112`, referência `2026-03-31`, recebimento `2026-06-16`, versão `1`.

| Cenário | FCO BRL | CAPEX BRL | FCF validado BRL | FCF provisório BRL | Mercado BRL | Yield % | Pendências |
| --- | --- | --- | --- | --- | --- | --- | --- |
| current | 819.334.000,00 | 674.468.000,00 | 144.866.000,00 | pendente | 1.076.525.140,35 | 13,46 | nenhuma |
| latest | 819.334.000,00 | 674.468.000,00 | 144.866.000,00 | pendente | pendente | pendente | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |

| Conta | Descrição | Bruto / escala | Estado | Decisão | Observação |
| --- | --- | --- | --- | --- | --- |
| 6.01 | Caixa Líquido Atividades Operacionais | 819334.0000000000 / MIL | normalized | fco | Total de caixa das atividades operacionais 6.01 |
| 6.02 | Caixa Líquido Atividades de Investimento | -664104.0000000000 / MIL | normalized | subtotal | Investimento total não é CAPEX; não utilizado na soma |
| 6.02.01 | Aquisição de outros investimentos | 0.0000000000 / MIL | declared_zero | ambiguous | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.02 | Aquisição de ativo imobilizado | -340507.0000000000 / MIL | normalized | include | Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.03 | Aquisição de ativo intangível | -19301.0000000000 / MIL | normalized | include | Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.04 | Valor recebido por redução de capital em investida | 0.0000000000 / MIL | declared_zero | exclude | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.05 | Dividendos recebidos | 4937.0000000000 / MIL | normalized | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.06 | Valor recebido em caixa por venda de imobilizado | 5678.0000000000 / MIL | normalized | exclude | Receita de alienação não é desembolso de aquisição |
| 6.02.07 | Plantações e aquisições de lavoura de cana-de-açúcar | -314660.0000000000 / MIL | normalized | include | DFC identifica desembolso de plantio e aquisição de lavouras. Nota 9 classifica lavouras no imobilizado; nota 26 concilia 658120 - 2953 - 314660 = 340507 MIL, retirando o plantio da outra rubrica de aquisição de imobilizado. Incluir 314660 MIL uma vez, além de 340507 MIL e do intangível, sem usar adições sem caixa ou gastos de cultivo já refletidos no FCO. |
| 6.02.08 | Aumento de capital em investida | -251.0000000000 / MIL | normalized | exclude | Descrição identifica transferência de caixa restrito ou movimento de capital societário, não aquisição operacional |
| 6.03.05 | Amortização de arrendamentos | -150096.0000000000 / MIL | normalized | exclude | Arrendamento não incorporado automaticamente |

| Cenário / classe | Ativo | Emitidas | Tesouraria | Posição | Pregão | Preço BRL | Fonte |
| --- | --- | --- | --- | --- | --- | --- | --- |
| current / ON | JALL3 | 303541864 | 1994200 | 2026-03-31 | 2026-03-31 | 3,57 | yfinance |
| latest / ON | JALL3 | 303541864 | 1994200 | 2026-03-31 | 2026-11-12 | 2,18 | yfinance |

[Memória integral dos dois cenários](evidencias/etapa4/memory_02635522000195.json). Valores de classe sem aprovação global são parciais; estimativas do fornecedor continuam separadas.

## BRASILAGRO - CIA BRAS DE PROP AGRICOLAS

CNPJ `07628528000159`, documento `161221`, referência `2026-06-30`, recebimento `2026-09-03`, versão `1`.

| Cenário | FCO BRL | CAPEX BRL | FCF validado BRL | FCF provisório BRL | Mercado BRL | Yield % | Pendências |
| --- | --- | --- | --- | --- | --- | --- | --- |
| current | 176.219.000,00 | 119.310.000,00 | 56.909.000,00 | pendente | 1.814.993.558,14 | 3,14 | nenhuma |
| latest | 176.219.000,00 | 119.310.000,00 | 56.909.000,00 | pendente | pendente | pendente | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |

| Conta | Descrição | Bruto / escala | Estado | Decisão | Observação |
| --- | --- | --- | --- | --- | --- |
| 6.01 | Caixa Líquido Atividades Operacionais | 176219.0000000000 / MIL | normalized | fco | Total de caixa das atividades operacionais 6.01 |
| 6.02 | Caixa Líquido Atividades de Investimento | -113446.0000000000 / MIL | normalized | subtotal | Investimento total não é CAPEX; não utilizado na soma |
| 6.02.01 | Adições ao imobilizado e intangível | -63912.0000000000 / MIL | normalized | include | Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.02 | Adições às propriedades para investimento | -55398.0000000000 / MIL | normalized | include | 20-F identifica desembolsos em obras, benfeitorias e preparo de terras, separados de títulos financeiros e de reincorporação sem caixa. Manter FCO CVM de 176219 MIL e deduzir 55398 MIL uma vez, além de 63912 MIL de imobilizado/intangível. A SEC apresenta os 55398 MIL nas operações: 176219 - 55398 = 120821 MIL; ambas as apresentações resultam em FCF de 56909 MIL. |
| 6.02.03 | Resgate (aplicação) em títulos e valores mobiliários, líquido | 5864.0000000000 / MIL | normalized | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.04 | Dividendos recebidos | 0.0000000000 / MIL | declared_zero | exclude | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.05 | Aumento de investimento e participações | 0.0000000000 / MIL | declared_zero | exclude | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.06 | Adiantamento para futuro aumento de capital | 0.0000000000 / MIL | declared_zero | exclude | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.07 | Caixa recebido por venda de fazendas | 0.0000000000 / MIL | declared_zero | exclude | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.08 | Caixa adquirido em combinação de negócios | 0.0000000000 / MIL | declared_zero | exclude | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.09 | Aquisição de investimento e participações | 0.0000000000 / MIL | declared_zero | exclude | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.10 | Aquisições - combinações de negócios | 0.0000000000 / MIL | declared_zero | ambiguous | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |

| Cenário / classe | Ativo | Emitidas | Tesouraria | Posição | Pregão | Preço BRL | Fonte |
| --- | --- | --- | --- | --- | --- | --- | --- |
| current / ON | AGRO3 | 102683444 | 3067987 | 2026-06-30 | 2026-06-30 | 18,22 | yfinance |
| latest / ON | AGRO3 | 102683444 | 3067987 | 2026-06-30 | 2026-11-12 | 17,74 | yfinance |

[Memória integral dos dois cenários](evidencias/etapa4/memory_07628528000159.json). Valores de classe sem aprovação global são parciais; estimativas do fornecedor continuam separadas.

## SAO MARTINHO S.A.

CNPJ `51466860000156`, documento `157941`, referência `2026-03-31`, recebimento `2026-05-25`, versão `1`.

| Cenário | FCO BRL | CAPEX BRL | FCF validado BRL | FCF provisório BRL | Mercado BRL | Yield % | Pendências |
| --- | --- | --- | --- | --- | --- | --- | --- |
| current | 3.224.879.000,00 | 1.106.204.000,00 | pendente | 2.118.675.000,00 | 6.842.794.015,46 | pendente | capex_ambiguo:6.02.03, capex_ambiguo:6.02.08, capex_ambiguo:6.02.09 |
| latest | 3.224.879.000,00 | 1.106.204.000,00 | pendente | 2.118.675.000,00 | pendente | pendente | capex_ambiguo:6.02.03, capex_ambiguo:6.02.08, capex_ambiguo:6.02.09, eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |

| Conta | Descrição | Bruto / escala | Estado | Decisão | Observação |
| --- | --- | --- | --- | --- | --- |
| 6.01 | Caixa Líquido Atividades Operacionais | 3224879.0000000000 / MIL | normalized | fco | Total de caixa das atividades operacionais 6.01 |
| 6.02 | Caixa Líquido Atividades de Investimento | -4215626.0000000000 / MIL | normalized | subtotal | Investimento total não é CAPEX; não utilizado na soma |
| 6.02.01 | Aplicação de recursos em investimentos | 0.0000000000 / MIL | declared_zero | exclude | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.02 | Adições ao imobilizado e intangível | -1106204.0000000000 / MIL | normalized | include | Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.03 | Adições ao ativo (plantio e tratos) | -1411892.0000000000 / MIL | normalized | ambiguous | Descrição não permite determinar CAPEX operacional de caixa |
| 6.02.04 | Aplicações financeiras | -1534989.0000000000 / MIL | normalized | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.05 | Recebimento de recursos pela venda de imobilizado | 10150.0000000000 / MIL | normalized | exclude | Receita de alienação não é desembolso de aquisição |
| 6.02.06 | Adiantamento para futuro aumento de capital | 0.0000000000 / MIL | declared_zero | exclude | Zero declarado na DFP: contribuição numérica zero; a classificação econômica permanece registrada. |
| 6.02.07 | Recebimento de dividendos | 2716.0000000000 / MIL | normalized | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.08 | Devolução de capital | 559.0000000000 / MIL | normalized | ambiguous | Descrição não permite determinar CAPEX operacional de caixa |
| 6.02.09 | Aquisição de ativos Nova Egito | -175966.0000000000 / MIL | normalized | ambiguous | Descrição não permite determinar CAPEX operacional de caixa |
| 6.03.01 | Pagamento de arrendamento e parceria | -696232.0000000000 / MIL | normalized | exclude | Arrendamento não incorporado automaticamente |

| Cenário / classe | Ativo | Emitidas | Tesouraria | Posição | Pregão | Preço BRL | Fonte |
| --- | --- | --- | --- | --- | --- | --- | --- |
| current / ON | SMTO3 | 332435391 | 9662100 | 2026-03-31 | 2026-03-31 | 21,20 | yfinance |
| latest / ON | SMTO3 | 332435391 | 9662100 | 2026-03-31 | 2026-11-12 | 18,43 | yfinance |

[Memória integral dos dois cenários](evidencias/etapa4/memory_51466860000156.json). Valores de classe sem aprovação global são parciais; estimativas do fornecedor continuam separadas.

