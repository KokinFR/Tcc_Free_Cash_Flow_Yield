# Memórias de exemplos reais

Valores efetivamente extraídos na execução `20261113T115618_5d8058e2`. Os exemplos abaixo incluem um indicador completo e casos pendentes; não se substitui informação ausente por zero.

## Petrobras: cálculo completo retrospectivo

CNPJ `33000167000101`; CVM `009512`; referência **2025-12-31**; versão **1**; documento **155122**; recebido em **2026-03-05**; demonstração `DFC_MI_con`. Origem: `dfp_cia_aberta_2025.zip` e [documento CVM](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=155122).

Período `2025-01-01` a `2025-12-31`, 365 dias, sem anualização.

| Conta | Descrição | Valor bruto | Escala | Valor em R$ | Decisão |
| --- | --- | --- | --- | --- | --- |
| 6.01 | Caixa Líquido Atividades Operacionais | 200333000.0000000000 | MIL | 200.333.000.000,00 | fco |
| 6.02 | Caixa Líquido Atividades de Investimento | -86114000.0000000000 | MIL | -86.114.000.000,00 | subtotal |
| 6.02.01 | Aquisições de ativos imobilizados e intangíveis | -108714000.0000000000 | MIL | -108.714.000.000,00 | include |
| 6.02.02 | Reduções (adições) em investimentos | 16000.0000000000 | MIL | 16.000.000,00 | exclude |
| 6.02.03 | Recebimentos pela venda de ativos - Desinvestimentos | 3550000.0000000000 | MIL | 3.550.000.000,00 | exclude |
| 6.02.04 | Resgates (investimentos) em aplicações financeiras | 16188000.0000000000 | MIL | 16.188.000.000,00 | exclude |
| 6.02.05 | Dividendos recebidos | 706000.0000000000 | MIL | 706.000.000,00 | exclude |
| 6.02.06 | Aquisição de direito exploratório do Excedente de Cessão Onerosa | 0.0000000000 | MIL | 0,00 | include |
| 6.02.07 | Revisão Cessão Onerosa | 0.0000000000 | MIL | 0,00 | ambiguous |
| 6.02.08 | Compensação financeira por Acordos de Coparticipação | 2140000.0000000000 | MIL | 2.140.000.000,00 | exclude |
| 6.02.09 | Operações descontinuadas-Recursos líquidos gerados nas atividades de investimentos | 0.0000000000 | MIL | 0,00 | ambiguous |
| 6.03.08 | Amortizações de arrendamentos | -52437000.0000000000 | MIL | -52.437.000.000,00 | exclude |

FCO: **R$ 200.333.000.000,00**. CAPEX identificado: **R$ 108.714.000.000,00**. FCF publicável: **R$ 91.619.000.000,00**.

| Classe | Ações integralizadas | Tesouraria | Preço (R$) | Pregão efetivo | Valor (R$) |
| --- | --- | --- | --- | --- | --- |
| ON | 7.442.231.382 | 0 | 32,57 | 2025-12-30 | 242.393.476.111,74 |
| PN | 5.446.501.379 | 0 | 30,82 | 2025-12-30 | 167.861.172.500,78 |

Valor de mercado: **R$ 410.254.648.612,52**. Yield: **22,332227%**.

Fonte das ações e escala: [histórico oficial do capital Petrobras](https://filemanager-cdn.mziq.com/published/25fdf098-34f5-4608-b7fa-17d60b2de47d/1ed1c84c-5cdf-488c-b45c-851f89f0ce1b), planilha `Capital_Social`, coluna de 31/12/2025. Fonte de identidade e preços: [RI Petrobras](https://www.investidorpetrobras.com.br/servicos-ao-investidor/investidor-individual/informes-de-rendimento/). O RI rotula o preço como final em 31/12, e a [B3 identifica 30/12/2025 como último pregão](https://borainvestir.b3.com.br/noticias/mercado/mercados-hoje-caged-e-ata-do-fed-estao-no-radar-dos-investidores-no-ultimo-pregao-do-ano/). A data efetiva é inferida dessa combinação, sem conferência de linha COTAHIST.

A rubrica 6.02.02 foi excluída por revisão específica: recebimento positivo de reduções em investimentos, distinto das aquisições operacionais identificadas. A revisão e a fonte estão no JSON. Arrendamentos 6.03.08 não foram adicionados. Rubricas de valor zero permanecem distintas de ausência.

[Memória JSON completa](evidencias/memoria_petrobras.json), com valores brutos, decisões e todos os motivos.

## WEG: contas candidatas sem definição suficiente na descrição

CNPJ `84429695000111`; CVM `005410`; referência **2025-12-31**; versão **1**; documento **154872**; recebido em **2026-02-25**; demonstração `DFC_MI_con`. Origem: `dfp_cia_aberta_2025.zip` e [documento CVM](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=154872).

Período `2025-01-01` a `2025-12-31`, 365 dias, sem anualização.

| Conta | Descrição | Valor bruto | Escala | Valor em R$ | Decisão |
| --- | --- | --- | --- | --- | --- |
| 6.01 | Caixa Líquido Atividades Operacionais | 6451033.0000000000 | MIL | 6.451.033.000,00 | fco |
| 6.02 | Caixa Líquido Atividades de Investimento | -2910810.0000000000 | MIL | -2.910.810.000,00 | subtotal |
| 6.02.01 | Investimentos | 0.0000000000 | MIL | 0,00 | ambiguous |
| 6.02.02 | Imobilizado | -2563450.0000000000 | MIL | -2.563.450.000,00 | ambiguous |
| 6.02.03 | Intangível | -127871.0000000000 | MIL | -127.871.000,00 | ambiguous |
| 6.02.04 | Recebimento na venda de Ativo Imobilizado e Intangível | 49783.0000000000 | MIL | 49.783.000,00 | exclude |
| 6.02.05 | Ajuste Acumulado de Conversão | 0.0000000000 | MIL | 0,00 | ambiguous |
| 6.02.06 | Aquisição de Participação de não Controladores | 0.0000000000 | MIL | 0,00 | exclude |
| 6.02.07 | Aplicação Financeira de Longo Prazo | 0.0000000000 | MIL | 0,00 | exclude |
| 6.02.08 | Ágio em transação de capital | 0.0000000000 | MIL | 0,00 | ambiguous |
| 6.02.09 | Aquisição de empresa - combinação de negócio (líquido do caixa) | -200575.0000000000 | MIL | -200.575.000,00 | exclude |
| 6.02.10 | Caixa adquirido de combinação de negócios | 0.0000000000 | MIL | 0,00 | exclude |
| 6.02.11 | Aplicações financeiras mantidas até o vencimento | -75379.0000000000 | MIL | -75.379.000,00 | exclude |
| 6.02.12 | Resgate de aplicações financeiras | 6682.0000000000 | MIL | 6.682.000,00 | exclude |
| 6.02.13 | Rendimento s/ aplicações financeiras | 0.0000000000 | MIL | 0,00 | exclude |
| 6.02.14 | Resultado de venda de intangível | 0.0000000000 | MIL | 0,00 | exclude |
| 6.02.15 | Aquisição de participação societária - coligadas | 0.0000000000 | MIL | 0,00 | exclude |

FCO: **R$ 6.451.033.000,00**. CAPEX identificado: **indisponível**. FCF publicável: **indisponível**.

Pendências:

- `capex_ambiguo:6.02.02`
- `capex_ambiguo:6.02.03`
- `capex_nao_identificado`
- `cotacoes_compativeis_ausentes`
- `escala_quantidade_nao_verificada`
- `identidade_ativo_classe_nao_verificada`

As descrições originais são apenas “Imobilizado” e “Intangível”, sem verbo de aquisição. O classificador não as promove automaticamente a CAPEX. Há venda de ativos apresentada separadamente, uma evidência para revisão futura. O somatório dos candidatos é R$ 2.691.321.000, mas não foi publicado como CAPEX validado. A contagem ON líquida de tesouraria é 4.195.695.973; faltam evidências completas de mercado desta entrega.

[Memória JSON completa](evidencias/memoria_weg.json), com valores brutos, decisões e todos os motivos.

## Vale: escala, precisão e classificação pendentes

CNPJ `33592510000154`; CVM `004170`; referência **2025-12-31**; versão **2**; documento **155313**; recebido em **2026-03-12**; demonstração `DFC_MI_con`. Origem: `dfp_cia_aberta_2025.zip` e [documento CVM](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=155313).

Período `2025-01-01` a `2025-12-31`, 365 dias, sem anualização.

| Conta | Descrição | Valor bruto | Escala | Valor em R$ | Decisão |
| --- | --- | --- | --- | --- | --- |
| 6.01 | Caixa Líquido Atividades Operacionais | 48765000.0000000000 | MIL | 48.765.000.000,00 | fco |
| 6.02 | Caixa Líquido Atividades de Investimento | -38463000.0000000000 | MIL | -38.463.000.000,00 | subtotal |
| 6.02.01 | Investimentos a Curto Prazo | 1865000.0000000000 | MIL | 1.865.000.000,00 | ambiguous |
| 6.02.02 | Empréstimos e Adiantamentos concedidos | 0.0000000000 | MIL | 0,00 | exclude |
| 6.02.03 | Bloqueios e depósitos | 0.0000000000 | MIL | 0,00 | exclude |
| 6.02.04 | Adições em Investimentos | 0.0000000000 | MIL | 0,00 | ambiguous |
| 6.02.05 | Adições ao Imobilizado | -33390000.0000000000 | MIL | -33.390.000.000,00 | include |
| 6.02.06 | Desembolso relacionado à venda da VNC | 0.0000000000 | MIL | 0,00 | exclude |
| 6.02.07 | Recursos provenientes (desembolsos) da alienação de investimentos, líquidos | 4674000.0000000000 | MIL | 4.674.000.000,00 | exclude |
| 6.02.08 | Dividendos/JCP Recebidos | 1719000.0000000000 | MIL | 1.719.000.000,00 | exclude |
| 6.02.09 | Aquisição de subsidiária | 0.0000000000 | MIL | 0,00 | ambiguous |
| 6.02.10 | Outras atividades de investimentos | -605000.0000000000 | MIL | -605.000.000,00 | ambiguous |
| 6.02.11 | Aplicações em fundos de investimento | 0.0000000000 | MIL | 0,00 | exclude |
| 6.02.12 | Operações descontinuadas | 0.0000000000 | MIL | 0,00 | ambiguous |
| 6.02.13 | Pagamentos relacionados ao rompimento da barragem de Samarco | -12726000.0000000000 | MIL | -12.726.000.000,00 | ambiguous |
| 6.02.14 | Pagamento antecipado relacionado à repactuação dos contratos de concessão ferroviária | 0.0000000000 | MIL | 0,00 | ambiguous |
| 6.03.05 | Arrendamentos - pagamentos | -971000.0000000000 | MIL | -971.000.000,00 | exclude |

FCO: **R$ 48.765.000.000,00**. CAPEX identificado: **R$ 33.390.000.000,00**. FCF publicável: **indisponível**.

Pendências:

- `capex_ambiguo:6.02.01`
- `capex_ambiguo:6.02.10`
- `capex_ambiguo:6.02.13`
- `cotacoes_compativeis_ausentes`
- `escala_quantidade_nao_verificada`
- `identidade_ativo_classe_nao_verificada`

O CSV de capital contém ON 4.539.007 e tesouraria 270.228, sem campo de escala. O [histórico oficial Vale em dezembro de 2025](https://vale.com/documents/44618/454961/December_Shareholder%2BStructure_p.pdf/a9fc39ad-229a-3ad1-ea78-ba36e2bf22c2?download=false&t=1768586150002&version=2.0) apresenta bilhões/centenas de milhões de ações e distingue golden shares. Multiplicar por mil não recupera a precisão exata nem resolve a diferença de tesouraria. Não foi inventada escala ou preço.

[Memória JSON completa](evidencias/memoria_vale.json), com valores brutos, decisões e todos os motivos.

## BIOMM: entrega posterior de exercício anterior

CNPJ `04752991000110`; CVM `019305`; referência **2024-12-31**; versão **2**; documento **156277**; recebido em **2026-04-17**; demonstração `DFC_MI_con`. Origem: `dfp_cia_aberta_2024.zip` e [documento CVM](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=156277).

Período `2024-01-01` a `2024-12-31`, 366 dias, sem anualização.

| Conta | Descrição | Valor bruto | Escala | Valor em R$ | Decisão |
| --- | --- | --- | --- | --- | --- |
| 6.01 | Caixa Líquido Atividades Operacionais | -91845.0000000000 | MIL | -91.845.000,00 | fco |
| 6.02 | Caixa Líquido Atividades de Investimento | -37986.0000000000 | MIL | -37.986.000,00 | subtotal |
| 6.02.01 | Aquisição de Imobilizado e Intangível | -19158.0000000000 | MIL | -19.158.000,00 | include |
| 6.02.02 | Baixas de intangível | 0.0000000000 | MIL | 0,00 | exclude |
| 6.02.05 | Aplicações financeiras realizadas | -160204.0000000000 | MIL | -160.204.000,00 | exclude |
| 6.02.06 | Aplicações financeiras resgatadas | 141376.0000000000 | MIL | 141.376.000,00 | exclude |
| 6.03.07 | Pagamento de arrendamentos | -42.0000000000 | MIL | -42.000,00 | exclude |

FCO: **R$ -91.845.000,00**. CAPEX identificado: **R$ 19.158.000,00**. FCF publicável: **R$ -111.003.000,00**.

Pendências:

- `cotacoes_compativeis_ausentes`
- `escala_quantidade_nao_verificada`
- `identidade_ativo_classe_nao_verificada`

[Memória JSON completa](evidencias/memoria_biomm.json), com valores brutos, decisões e todos os motivos.

