# Memórias reais da etapa 2

Execução `20261113T125633_2493435b`. Valores são reais; aritmética provisória não alimenta ranking. Cada revisão preserva referência, versão, identificador, conta, descrição, valor, sinal, fonte, localização e revalidação.

## TIM S.A.

CNPJ`02421421000111`; CVM`024929`; referência`2025-12-31`; versão`1`; documento`154688`; recebimento`2026-02-10`; demonstração`DFC_MI_ind`.

| FCO (R$) | CAPEX identificado (R$) | FCF validado (R$) | Prévia sem validação (R$) | Mercado completo (R$) | Yield (%) |
| --- | --- | --- | --- | --- | --- |
| 13.440.069.000,00 | 4.541.495.000,00 | indisponível | 8.898.574.000,00 | 50.974.181.991,48 | indisponível |

| Conta | Descrição | Bruto / escala | Decisão | Evidência e localização |
| --- | --- | --- | --- | --- |
| 6.01 | Caixa Líquido Atividades Operacionais | 13440069.0000000000 / MIL | fco | Total de caixa das atividades operacionais 6.01 |
| 6.02 | Caixa Líquido Atividades de Investimento | -3560621.0000000000 / MIL | subtotal | Investimento total não é CAPEX; não utilizado na soma |
| 6.02.01 | Ativos financeiros ao valor justo | 0.0000000000 / MIL | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.02 | Adições ao imobilizado e intangível. | -4541495.0000000000 / MIL | include | Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.03 | Caixa recebido na venda de ativo imobilizado | 0.0000000000 / MIL | exclude | Receita de alienação não é desembolso de aquisição |
| 6.02.04 | Outros | 35095.0000000000 / MIL | ambiguous | PDF físico 15 DFC; composição não localizada |
| 6.02.05 | Caixa proveniente da incorporação da TIM PArticipações | 0.0000000000 / MIL | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.06 | Caixa proveniente da venda de 51% I-Systems (antiga FiberCo) (nota 1) | 0.0000000000 / MIL | exclude | Receita de alienação não é desembolso de aquisição |
| 6.02.07 | Contraprestação na aquisição da Cozani, líquido de caixa adquirido | 0.0000000000 / MIL | ambiguous | Descrição não permite determinar CAPEX operacional de caixa |
| 6.02.08 | Aumento de capital controlada Cozani | 0.0000000000 / MIL | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.09 | Resgates de títulos e valores mobiliários | 8002980.0000000000 / MIL | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.10 | Aplicações de títulos e valores mobiliários | -7492217.0000000000 / MIL | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.11 | Caixa proveniente da aquisição da Cozani | 0.0000000000 / MIL | ambiguous | Descrição não permite determinar CAPEX operacional de caixa |
| 6.02.12 | Outros ativos financeiros | 0.0000000000 / MIL | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.13 | Recuperação valores retidos - aquisicao Cozani | 0.0000000000 / MIL | ambiguous | Descrição não permite determinar CAPEX operacional de caixa |
| 6.02.14 | Aporte 5G | -84984.0000000000 / MIL | exclude | PDF físico 49-50 nota 12(ii), DFC físico 15 |
| 6.02.15 | Recebimento - Acordo com Banco C6 | 520000.0000000000 / MIL | exclude | Receita de alienação não é desembolso de aquisição |
| 6.03.07 | Pagamento de passivo de arrendamento | -1563393.0000000000 / MIL | exclude | Arrendamento não incorporado automaticamente |
| 6.03.08 | Juros pagos sobre passivo de arrendamento | -1646393.0000000000 / MIL | exclude | Arrendamento não incorporado automaticamente |
| 6.03.11 | Incentivos de arrendamentos recebidos | 77918.0000000000 / MIL | exclude | Arrendamento não incorporado automaticamente |

Revisão de demonstração: I-Systems é coligada 49%, sem controle desde 2021; Cozani incorporada 2023; V8.Tech só adquirida 30/01/2026. Quadro consolidado inteiramente zerado no CSV, individual reconcilia DFC do PDF. Decisão limitada à identidade 154688.


Requisitos: `{"identity": true, "quantities": true, "scale": true, "prices": true, "events": true}`. Pendências: capex_ambiguo:6.02.04.

A nota 12(ii) identifica Fundo 5G como investimento financeiro, e não CAPEX de infraestrutura. Outros+35.095 MIL permanece ambíguo: não se conhece sua composição. O denominador completo é R$ 50.974.181.991,48; não há yield validado enquanto essa pendência contábil persistir. [Pesquisa e páginas](PESQUISA_TIM_ETAPA2.md).

[Memória JSON integral](evidencias/etapa2/memoria_tim.json), incluindo valores originais, precisão, fontes, datas, revisões e motivos cumulativos.

## WEG S.A.

CNPJ`84429695000111`; CVM`005410`; referência`2025-12-31`; versão`1`; documento`154872`; recebimento`2026-02-25`; demonstração`DFC_MI_con`.

| FCO (R$) | CAPEX identificado (R$) | FCF validado (R$) | Prévia sem validação (R$) | Mercado completo (R$) | Yield (%) |
| --- | --- | --- | --- | --- | --- |
| 6.451.033.000,00 | 2.691.321.000,00 | 3.759.712.000,00 | indisponível | 203.533.211.650,23 | 1,85 |

| Conta | Descrição | Bruto / escala | Decisão | Evidência e localização |
| --- | --- | --- | --- | --- |
| 6.01 | Caixa Líquido Atividades Operacionais | 6451033.0000000000 / MIL | fco | Total de caixa das atividades operacionais 6.01 |
| 6.02 | Caixa Líquido Atividades de Investimento | -2910810.0000000000 / MIL | subtotal | Investimento total não é CAPEX; não utilizado na soma |
| 6.02.01 | Investimentos | 0.0000000000 / MIL | ambiguous | Descrição não permite determinar CAPEX operacional de caixa |
| 6.02.02 | Imobilizado | -2563450.0000000000 / MIL | include | PDF físico 18 DFC; nota 12 físico 36 |
| 6.02.03 | Intangível | -127871.0000000000 / MIL | include | PDF físico 18 DFC; nota 13 físico 38 |
| 6.02.04 | Recebimento na venda de Ativo Imobilizado e Intangível | 49783.0000000000 / MIL | exclude | Receita de alienação não é desembolso de aquisição |
| 6.02.05 | Ajuste Acumulado de Conversão | 0.0000000000 / MIL | ambiguous | Descrição não permite determinar CAPEX operacional de caixa |
| 6.02.06 | Aquisição de Participação de não Controladores | 0.0000000000 / MIL | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.07 | Aplicação Financeira de Longo Prazo | 0.0000000000 / MIL | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.08 | Ágio em transação de capital | 0.0000000000 / MIL | ambiguous | Descrição não permite determinar CAPEX operacional de caixa |
| 6.02.09 | Aquisição de empresa - combinação de negócio (líquido do caixa) | -200575.0000000000 / MIL | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.10 | Caixa adquirido de combinação de negócios | 0.0000000000 / MIL | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.11 | Aplicações financeiras mantidas até o vencimento | -75379.0000000000 / MIL | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.12 | Resgate de aplicações financeiras | 6682.0000000000 / MIL | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.13 | Rendimento s/ aplicações financeiras | 0.0000000000 / MIL | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.14 | Resultado de venda de intangível | 0.0000000000 / MIL | exclude | Receita de alienação não é desembolso de aquisição |
| 6.02.15 | Aquisição de participação societária - coligadas | 0.0000000000 / MIL | exclude | Fluxo financeiro ou societário não é CAPEX operacional |

Requisitos: `{"identity": true, "quantities": true, "scale": true, "prices": true, "events": true}`. Pendências: nenhuma.

DFC completa página 18 identifica “Aquisição de imobilizado” e “Aquisição de intangível”; notas 12/13 páginas 36/38 conciliam o contexto. Preço RI anual 48,51; quantidade líquida 4.195.695.973. [Pesquisa e páginas](PESQUISA_CAPEX_ETAPA2.md).

[Memória JSON integral](evidencias/etapa2/memoria_weg.json), incluindo valores originais, precisão, fontes, datas, revisões e motivos cumulativos.

## VALE S.A.

CNPJ`33592510000154`; CVM`004170`; referência`2025-12-31`; versão`2`; documento`155313`; recebimento`2026-03-12`; demonstração`DFC_MI_con`.

| FCO (R$) | CAPEX identificado (R$) | FCF validado (R$) | Prévia sem validação (R$) | Mercado completo (R$) | Yield (%) |
| --- | --- | --- | --- | --- | --- |
| 48.765.000.000,00 | 33.390.000.000,00 | indisponível | 15.375.000.000,00 | indisponível | indisponível |

| Conta | Descrição | Bruto / escala | Decisão | Evidência e localização |
| --- | --- | --- | --- | --- |
| 6.01 | Caixa Líquido Atividades Operacionais | 48765000.0000000000 / MIL | fco | Total de caixa das atividades operacionais 6.01 |
| 6.02 | Caixa Líquido Atividades de Investimento | -38463000.0000000000 / MIL | subtotal | Investimento total não é CAPEX; não utilizado na soma |
| 6.02.01 | Investimentos a Curto Prazo | 1865000.0000000000 / MIL | exclude | PDF físico 5 DFC: Aplicações financeiras, líquido |
| 6.02.02 | Empréstimos e Adiantamentos concedidos | 0.0000000000 / MIL | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.03 | Bloqueios e depósitos | 0.0000000000 / MIL | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.04 | Adições em Investimentos | 0.0000000000 / MIL | ambiguous | Descrição não permite determinar CAPEX operacional de caixa |
| 6.02.05 | Adições ao Imobilizado | -33390000.0000000000 / MIL | include | PDF físico 5 DFC: Investimentos em imobilizado e intangível |
| 6.02.06 | Desembolso relacionado à venda da VNC | 0.0000000000 / MIL | exclude | Receita de alienação não é desembolso de aquisição |
| 6.02.07 | Recursos provenientes (desembolsos) da alienação de investimentos, líquidos | 4674000.0000000000 / MIL | exclude | Receita de alienação não é desembolso de aquisição |
| 6.02.08 | Dividendos/JCP Recebidos | 1719000.0000000000 / MIL | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.09 | Aquisição de subsidiária | 0.0000000000 / MIL | ambiguous | Descrição não permite determinar CAPEX operacional de caixa |
| 6.02.10 | Outras atividades de investimentos | -605000.0000000000 / MIL | ambiguous | PDF físico 5 DFC; detalhe econômico não localizado |
| 6.02.11 | Aplicações em fundos de investimento | 0.0000000000 / MIL | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.12 | Operações descontinuadas | 0.0000000000 / MIL | ambiguous | Descrição não permite determinar CAPEX operacional de caixa |
| 6.02.13 | Pagamentos relacionados ao rompimento da barragem de Samarco | -12726000.0000000000 / MIL | exclude | PDF físico 5 DFC e físico 72 nota 26(a) |
| 6.02.14 | Pagamento antecipado relacionado à repactuação dos contratos de concessão ferroviária | 0.0000000000 / MIL | ambiguous | Descrição não permite determinar CAPEX operacional de caixa |
| 6.03.05 | Arrendamentos - pagamentos | -971000.0000000000 / MIL | exclude | Arrendamento não incorporado automaticamente |

Requisitos: `{"identity": true, "quantities": true, "scale": true, "prices": false, "events": true}`. Pendências: capex_ambiguo:6.02.10, classe:PNE_GOLDEN:classe_sem_preco_negociado, valor_mercado_incompleto_precos.

Contagens exatas:4.539.007.568 ON,270.227.427 em tesouraria,12 golden PN. CSV preservado:4.539.007 ON,270.228 em tesouraria,PN 0. Não se atribui fator por magnitude nem preçoON/zero às golden. Aplicações financeiras, imobilizado/intangível, Samarco e Outros são tratados separadamente. [Pesquisa e páginas](PESQUISA_CAPEX_ETAPA2.md).

[Memória JSON integral](evidencias/etapa2/memoria_vale.json), incluindo valores originais, precisão, fontes, datas, revisões e motivos cumulativos.

## PETROLEO BRASILEIRO S.A. PETROBRAS

CNPJ`33000167000101`; CVM`009512`; referência`2025-12-31`; versão`1`; documento`155122`; recebimento`2026-03-05`; demonstração`DFC_MI_con`.

| FCO (R$) | CAPEX identificado (R$) | FCF validado (R$) | Prévia sem validação (R$) | Mercado completo (R$) | Yield (%) |
| --- | --- | --- | --- | --- | --- |
| 200.333.000.000,00 | 108.714.000.000,00 | 91.619.000.000,00 | indisponível | 410.254.648.612,52 | 22,33 |

| Conta | Descrição | Bruto / escala | Decisão | Evidência e localização |
| --- | --- | --- | --- | --- |
| 6.01 | Caixa Líquido Atividades Operacionais | 200333000.0000000000 / MIL | fco | Total de caixa das atividades operacionais 6.01 |
| 6.02 | Caixa Líquido Atividades de Investimento | -86114000.0000000000 / MIL | subtotal | Investimento total não é CAPEX; não utilizado na soma |
| 6.02.01 | Aquisições de ativos imobilizados e intangíveis | -108714000.0000000000 / MIL | include | Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.02 | Reduções (adições) em investimentos | 16000.0000000000 / MIL | exclude | DFC_MI_con; CNPJ 33000167000101, ref 2025-12-31 v1 ID 155122, conta 6.02.02 |
| 6.02.03 | Recebimentos pela venda de ativos - Desinvestimentos | 3550000.0000000000 / MIL | exclude | Receita de alienação não é desembolso de aquisição |
| 6.02.04 | Resgates (investimentos) em aplicações financeiras | 16188000.0000000000 / MIL | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.05 | Dividendos recebidos | 706000.0000000000 / MIL | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.06 | Aquisição de direito exploratório do Excedente de Cessão Onerosa | 0.0000000000 / MIL | include | Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.07 | Revisão Cessão Onerosa | 0.0000000000 / MIL | ambiguous | Descrição não permite determinar CAPEX operacional de caixa |
| 6.02.08 | Compensação financeira por Acordos de Coparticipação | 2140000.0000000000 / MIL | exclude | Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.09 | Operações descontinuadas-Recursos líquidos gerados nas atividades de investimentos | 0.0000000000 / MIL | ambiguous | Descrição não permite determinar CAPEX operacional de caixa |
| 6.03.08 | Amortizações de arrendamentos | -52437000.0000000000 / MIL | exclude | Arrendamento não incorporado automaticamente |

Requisitos: `{"identity": true, "quantities": true, "scale": true, "prices": true, "events": true}`. Pendências: nenhuma.

Aritmética anterior preservada: FCF 91.619.000.000; mercado 410.254.648.612,52; yield 22,332227%. Duas classes com preços 32,57 e30,82 e tesourariazero. [Pesquisa original e fontes](evidencias/etapa2/antes/FONTES.md).

[Memória JSON integral](evidencias/etapa2/memoria_petrobras.json), incluindo valores originais, precisão, fontes, datas, revisões e motivos cumulativos.

