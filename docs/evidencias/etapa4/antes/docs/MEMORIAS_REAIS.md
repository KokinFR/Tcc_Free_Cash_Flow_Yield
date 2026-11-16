# Memórias reais — etapa 3

Retrospectivo `20261113T143446_359db4b7`; último fechamento `20261113T143824_23bdb628`. São dados reais preservados. FCF provisório, produto parcial por classe e estimativa do fornecedor não são indicador completo.

## PETROLEO BRASILEIRO S.A. PETROBRAS

CNPJ `33000167000101`; CVM `009512`. Exercício `2025`, referência `2025-12-31`, recebimento `2026-03-05`, versão `1`, documento `155122`, demonstração `DFC_MI_con`. [Documento CVM](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=155122).

| Componente anual | BRL |
| --- | --- |
| FCO | 200.333.000.000,00 |
| CAPEX identificado | 108.714.000.000,00 |
| FCF validado | 91.619.000.000,00 |
| FCF aritmético provisório | pendente |

Decisões das contas de investimento não zero:

| Conta | Descrição | Bruto / escala | Decisão | Motivo |
| --- | --- | --- | --- | --- |
| 6.02.01 | Aquisições de ativos imobilizados e intangíveis | -108714000.0000000000 / MIL | include | Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.02 | Reduções (adições) em investimentos | 16000.0000000000 / MIL | exclude | Recebimento positivo de reduções em investimentos, separado de aquisições operacionais. Revisão mantida do exemplo Petrobras. |
| 6.02.03 | Recebimentos pela venda de ativos - Desinvestimentos | 3550000.0000000000 / MIL | exclude | Receita de alienação não é desembolso de aquisição |
| 6.02.04 | Resgates (investimentos) em aplicações financeiras | 16188000.0000000000 / MIL | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.05 | Dividendos recebidos | 706000.0000000000 / MIL | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.08 | Compensação financeira por Acordos de Coparticipação | 2140000.0000000000 / MIL | exclude | Fluxo financeiro ou societário não é CAPEX operacional |

Posição acionária retrospectiva: `2025-12-31`.

| Classe / ticker | Emitidas exatas | Tesouraria | Líquidas | Preço BRL | Pregão | Fonte | Valor da classe BRL |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ON / PETR3 | 7.442.231.382 | 0 | 7.442.231.382 | 32,57 | 2025-12-30 | documented_review | 242.393.476.111,74 |
| PN / PETR4 | 5.446.501.379 | 0 | 5.446.501.379 | 30,82 | 2025-12-30 | documented_review | 167.861.172.500,78 |

Valor de mercado total validado: **R$ 410.254.648.612,52**. Yield: **22.332227%**. Pendências: nenhuma.

Último fechamento — mesmo numerador, sem transportar a posição anual:

| Ativo | Posição documentada | Pregão efetivo | Preço BRL | Fonte |
| --- | --- | --- | --- | --- |
| PETR3 | 2025-12-31 | 2026-11-12 | 51,05 | yfinance |
| PETR4 | 2025-12-31 | 2026-11-12 | 44,70 | yfinance |

Mercado total no último fechamento: **pendente**; yield **pendente**. Motivos: eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual. Preços não validam a vigência do capital.

Estimativas Yahoo, somente diagnóstico, com coleta própria e abrangência não certificada:

| Símbolo | Coleta | marketCap informado BRL | sharesOutstanding informado | Observações shares_full |
| --- | --- | --- | --- | --- |
| PETR3.SA | 2026-11-13T17:09:21.940518+00:00 | 661.449.736.192,00 | 7.442.231.382 | 335 |
| PETR4.SA | 2026-11-13T17:09:23.269351+00:00 | 613.353.848.832,00 | 5.446.501.379 | 338 |

Não são somadas nem usadas no cálculo; sua diferença numérica para a valoração anual não constitui comparação temporal válida.

[Memória integral dos dois cenários](evidencias/etapa3/memoria_petrobras.json). Fontes e localizadores: [FONTES.md](FONTES.md).

## WEG S.A.

CNPJ `84429695000111`; CVM `005410`. Exercício `2025`, referência `2025-12-31`, recebimento `2026-02-25`, versão `1`, documento `154872`, demonstração `DFC_MI_con`. [Documento CVM](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=154872).

| Componente anual | BRL |
| --- | --- |
| FCO | 6.451.033.000,00 |
| CAPEX identificado | 2.691.321.000,00 |
| FCF validado | 3.759.712.000,00 |
| FCF aritmético provisório | pendente |

Decisões das contas de investimento não zero:

| Conta | Descrição | Bruto / escala | Decisão | Motivo |
| --- | --- | --- | --- | --- |
| 6.02.02 | Imobilizado | -2563450.0000000000 / MIL | include | DFC completa identifica expressamente aquisição de imobilizado, de caixa; concilia a rubrica abreviada do CSV. Não usar adições sem caixa das notas. |
| 6.02.03 | Intangível | -127871.0000000000 / MIL | include | DFC completa identifica expressamente aquisição de intangível, separada de alienações e de combinação de negócios. |
| 6.02.04 | Recebimento na venda de Ativo Imobilizado e Intangível | 49783.0000000000 / MIL | exclude | Receita de alienação não é desembolso de aquisição |
| 6.02.09 | Aquisição de empresa - combinação de negócio (líquido do caixa) | -200575.0000000000 / MIL | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.11 | Aplicações financeiras mantidas até o vencimento | -75379.0000000000 / MIL | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.12 | Resgate de aplicações financeiras | 6682.0000000000 / MIL | exclude | Fluxo financeiro ou societário não é CAPEX operacional |

Posição acionária retrospectiva: `2025-12-31`.

| Classe / ticker | Emitidas exatas | Tesouraria | Líquidas | Preço BRL | Pregão | Fonte | Valor da classe BRL |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ON / WEGE3 | 4.197.317.998 | 1.622.025 | 4.195.695.973 | 48,51 | 2025-12-30 | documented_import | 203.533.211.650,23 |

Valor de mercado total validado: **R$ 203.533.211.650,23**. Yield: **1.847223%**. Pendências: nenhuma.

Último fechamento — mesmo numerador, sem transportar a posição anual:

| Ativo | Posição documentada | Pregão efetivo | Preço BRL | Fonte |
| --- | --- | --- | --- | --- |
| WEGE3 | 2025-12-31 | 2026-11-12 | 51,65 | yfinance |

Mercado total no último fechamento: **pendente**; yield **pendente**. Motivos: eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual. Preços não validam a vigência do capital.

Estimativas Yahoo, somente diagnóstico, com coleta própria e abrangência não certificada:

| Símbolo | Coleta | marketCap informado BRL | sharesOutstanding informado | Observações shares_full |
| --- | --- | --- | --- | --- |
| WEGE3.SA | 2026-11-13T17:09:24.694549+00:00 | 215.120.199.680,00 | 4.195.829.691 | 190 |

Não são somadas nem usadas no cálculo; sua diferença numérica para a valoração anual não constitui comparação temporal válida.

[Memória integral dos dois cenários](evidencias/etapa3/memoria_weg.json). Fontes e localizadores: [FONTES.md](FONTES.md).

## TIM S.A.

CNPJ `02421421000111`; CVM `024929`. Exercício `2025`, referência `2025-12-31`, recebimento `2026-02-10`, versão `1`, documento `154688`, demonstração `DFC_MI_ind`. [Documento CVM](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=154688).

| Componente anual | BRL |
| --- | --- |
| FCO | 13.440.069.000,00 |
| CAPEX identificado | 4.541.495.000,00 |
| FCF validado | pendente |
| FCF aritmético provisório | 8.898.574.000,00 |

Decisões das contas de investimento não zero:

| Conta | Descrição | Bruto / escala | Decisão | Motivo |
| --- | --- | --- | --- | --- |
| 6.02.02 | Adições ao imobilizado e intangível. | -4541495.0000000000 / MIL | include | Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.04 | Outros | 35095.0000000000 / MIL | ambiguous | Ingresso líquido residual Outros de35.095MIL. A DFC o separa das adições operacionais, mas sua composição não foi localizada. Política conservadora mantém pendência; não atribui natureza por sinal. |
| 6.02.09 | Resgates de títulos e valores mobiliários | 8002980.0000000000 / MIL | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.10 | Aplicações de títulos e valores mobiliários | -7492217.0000000000 / MIL | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.14 | Aporte 5G | -84984.0000000000 / MIL | exclude | Fundo5G Upload Ventures Growth: ativo financeiro mensurado a valor justo por resultado, não infraestrutura operacional. |
| 6.02.15 | Recebimento - Acordo com Banco C6 | 520000.0000000000 / MIL | exclude | Receita de alienação não é desembolso de aquisição |

Posição acionária retrospectiva: `2025-12-31`.

| Classe / ticker | Emitidas exatas | Tesouraria | Líquidas | Preço BRL | Pregão | Fonte | Valor da classe BRL |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ON / TIMS3 | 2.392.125.889 | 3.457.567 | 2.388.668.322 | 21,34 | 2025-12-30 | documented_import | 50.974.181.991,48 |

Valor de mercado total validado: **R$ 50.974.181.991,48**. Yield: **pendente**. Pendências: capex_ambiguo:6.02.04.

Último fechamento — mesmo numerador, sem transportar a posição anual:

| Ativo | Posição documentada | Pregão efetivo | Preço BRL | Fonte |
| --- | --- | --- | --- | --- |
| TIMS3 | 2025-12-31 | 2026-11-12 | 21,49 | yfinance |

Mercado total no último fechamento: **pendente**; yield **pendente**. Motivos: capex_ambiguo:6.02.04, eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual. Preços não validam a vigência do capital.

Estimativas Yahoo, somente diagnóstico, com coleta própria e abrangência não certificada:

| Símbolo | Coleta | marketCap informado BRL | sharesOutstanding informado | Observações shares_full |
| --- | --- | --- | --- | --- |
| TIMS3.SA | 2026-11-13T17:09:26.155527+00:00 | 51.243.786.240,00 | 2.376.799.012 | 150 |

Não são somadas nem usadas no cálculo; sua diferença numérica para a valoração anual não constitui comparação temporal válida.

[Memória integral dos dois cenários](evidencias/etapa3/memoria_tim.json). Fontes e localizadores: [FONTES.md](FONTES.md).

## VALE S.A.

CNPJ `33592510000154`; CVM `004170`. Exercício `2025`, referência `2025-12-31`, recebimento `2026-03-12`, versão `2`, documento `155313`, demonstração `DFC_MI_con`. [Documento CVM](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=155313).

| Componente anual | BRL |
| --- | --- |
| FCO | 48.765.000.000,00 |
| CAPEX identificado | 33.390.000.000,00 |
| FCF validado | pendente |
| FCF aritmético provisório | 15.375.000.000,00 |

Decisões das contas de investimento não zero:

| Conta | Descrição | Bruto / escala | Decisão | Motivo |
| --- | --- | --- | --- | --- |
| 6.02.01 | Investimentos a Curto Prazo | 1865000.0000000000 / MIL | exclude | Aplicações financeiras líquidas explicitadas na DFC do PDF, não aquisição operacional. |
| 6.02.05 | Adições ao Imobilizado | -33390000.0000000000 / MIL | include | Investimento de caixa em imobilizado e intangível explicitado na DFC; não confundir com adições patrimoniais sem caixa. |
| 6.02.07 | Recursos provenientes (desembolsos) da alienação de investimentos, líquidos | 4674000.0000000000 / MIL | exclude | Receita de alienação não é desembolso de aquisição |
| 6.02.08 | Dividendos/JCP Recebidos | 1719000.0000000000 / MIL | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.10 | Outras atividades de investimentos | -605000.0000000000 / MIL | ambiguous | Outras atividades de investimento líquidas605MIL: composição não localizada. Não equiparar a aplicação financeira ou CAPEX. Mantida pendência material. |
| 6.02.13 | Pagamentos relacionados ao rompimento da barragem de Samarco | -12726000.0000000000 / MIL | exclude | Desembolsos de reparação/provisão relativos a Samarco; divulgar separadamente. Não são aquisições operacionais do período. |

Posição acionária retrospectiva: `2025-12-31`.

| Classe / ticker | Emitidas exatas | Tesouraria | Líquidas | Preço BRL | Pregão | Fonte | Valor da classe BRL |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ON / VALE3 | 4.539.007.568 | 270.227.427 | 4.268.780.141 | 71,96 | 2025-12-30 | documented_import | 307.181.418.946,36 |
| PNE_GOLDEN / não negociada | 12 | 0 | 12 | pendente | ausente | sem preço | pendente |

Valor de mercado total validado: **pendente**. Yield: **pendente**. Pendências: capex_ambiguo:6.02.10, classe:PNE_GOLDEN:classe_sem_preco_negociado, valor_mercado_incompleto_precos.

O subtotal apenas das ON não é valor total da companhia. As 12 golden shares permanecem sem cotação. Representação original CVM preservada:

```json
{
  "QT_ACAO_ORDIN_CAP_INTEGR": "4539007",
  "QT_ACAO_PREF_CAP_INTEGR": "0",
  "QT_ACAO_TOTAL_CAP_INTEGR": "4539007",
  "QT_ACAO_ORDIN_TESOURO": "270228",
  "QT_ACAO_PREF_TESOURO": "0",
  "QT_ACAO_TOTAL_TESOURO": "270228"
}
```

Último fechamento — mesmo numerador, sem transportar a posição anual:

| Ativo | Posição documentada | Pregão efetivo | Preço BRL | Fonte |
| --- | --- | --- | --- | --- |
| VALE3 | 2025-12-31 | 2026-11-12 | 63,95 | yfinance |
| PNE_GOLDEN | 2025-12-31 | ausente | pendente | sem preço |

Mercado total no último fechamento: **pendente**; yield **pendente**. Motivos: capex_ambiguo:6.02.10, classe:PNE_GOLDEN:classe_sem_preco_negociado, eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual, valor_mercado_incompleto_precos. Preços não validam a vigência do capital.

Estimativas Yahoo, somente diagnóstico, com coleta própria e abrangência não certificada:

| Símbolo | Coleta | marketCap informado BRL | sharesOutstanding informado | Observações shares_full |
| --- | --- | --- | --- | --- |
| VALE3.SA | 2026-11-13T17:09:27.675429+00:00 | 269.347.291.136,00 | 4.255.763.713 | 213 |

Não são somadas nem usadas no cálculo; sua diferença numérica para a valoração anual não constitui comparação temporal válida.

[Memória integral dos dois cenários](evidencias/etapa3/memoria_vale.json). Fontes e localizadores: [FONTES.md](FONTES.md).

