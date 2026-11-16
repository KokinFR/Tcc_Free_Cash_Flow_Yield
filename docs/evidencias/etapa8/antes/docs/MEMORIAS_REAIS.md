# Memórias de cálculo — etapa 7

Os componentes completos, contas originais/escala/moeda, períodos anuais, quantidades por classe, fontes, pregões, eventos e elegibilidade estão no [JSON integral dos resultados completos](evidencias/etapa7/complete_yield_memories.json). [Diferenças auditáveis](evidencias/etapa7/yield_comparison.csv). ITR é somente fonte de capital.

## TELEC BRASILEIRAS S.A. TELEBRAS — current

CNPJ `00336701000104`, documento `155551`, versão `1`, referência `2025-12-31`, recebimento `2026-03-20`. Período anual: `{'start': '2025-01-01', 'end': '2025-12-31', 'days': 365, 'annualized': False}`. [Documento CVM](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=155551).

| FCO BRL | CAPEX BRL | FCF BRL | Capitalização BRL | Yield % |
| --- | --- | --- | --- | --- |
| 52.129.000,00 | 25.584.000,00 | 26.545.000,00 | 1.058.051.154,10 | 2.508857903255048 |

| Classe | Ticker | Emitidas | Tesouraria | Posição | Pregão | Preço BRL | Fonte quantidade | Fonte preço |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ON | TELB3 | 83575912 | 193 | 2025-12-30 | 2025-12-30 | 10.899999618530273 | https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1493321&numSequencia=1018027&numVersao=1 | https://finance.yahoo.com/quote/TELB3.SA/history/ |
| PNA | TELB4 | 18407491 | 0 | 2025-12-30 | 2025-12-30 | 7.989999771118164 | https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1493321&numSequencia=1018027&numVersao=1 | https://finance.yahoo.com/quote/TELB4.SA/history/ |

| Conta | Descrição original | Valor bruto / escala / moeda | Normalizado BRL | Classificação econômica | Impacto / justificativa |
| --- | --- | --- | --- | --- | --- |
| 6.01 | Caixa Líquido Atividades Operacionais | 52129.0000000000 / MIL / REAL | 52.129.000,00 | fco | Valor utilizado no cálculo; Total de caixa das atividades operacionais 6.01 |
| 6.02 | Caixa Líquido Atividades de Investimento | 14389.0000000000 / MIL / REAL | 14.389.000,00 | subtotal | Sem contribuição direta à soma do CAPEX; Investimento total não é CAPEX; não utilizado na soma |
| 6.02.01 | Aquisição de Imobilizado/Intangível | -25584.0000000000 / MIL / REAL | -25.584.000,00 | include | Valor utilizado no cálculo; Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.02 | Aumento de Capital em Coligadas | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Descrição identifica transferência de caixa restrito ou movimento de capital societário, não aquisição operacional |
| 6.02.03 | Adiantamento para Futuro Aumento de Capital | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Descrição identifica transferência de caixa restrito ou movimento de capital societário, não aquisição operacional |
| 6.02.04 | Aplicações Financeiras | 39973.0000000000 / MIL / REAL | 39.973.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.05 | Receita de Alienação de Investimento | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Receita de alienação não é desembolso de aquisição |
| 6.03.05 | Pagamento de Principal - Arrendamento Mercantil Financeiro | -6179.0000000000 / MIL / REAL | -6.179.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Arrendamento não incorporado automaticamente |

## DEXXOS PARTICIPAÇÕES S.A. — current

CNPJ `02193750000152`, documento `155652`, versão `1`, referência `2025-12-31`, recebimento `2026-03-24`. Período anual: `{'start': '2025-01-01', 'end': '2025-12-31', 'days': 365, 'annualized': False}`. [Documento CVM](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=155652).

| FCO BRL | CAPEX BRL | FCF BRL | Capitalização BRL | Yield % |
| --- | --- | --- | --- | --- |
| 224.810.000,00 | 59.379.000,00 | 165.431.000,00 | 964.446.563,30 | 17.152946186506103 |

| Classe | Ticker | Emitidas | Tesouraria | Posição | Pregão | Preço BRL | Fonte quantidade | Fonte preço |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ON | DEXP3 | 116481187 | 1868940 | 2025-12-31 | 2025-12-30 | 7.989999771118164 | https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FRE/DADOS/fre_cia_aberta_2025.zip | https://finance.yahoo.com/quote/DEXP3.SA/history/ |
| PNA | DEXP4 | 6493280 | 406438 | 2025-12-31 | 2025-12-30 | 8.0 | https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FRE/DADOS/fre_cia_aberta_2025.zip | https://finance.yahoo.com/quote/DEXP4.SA/history/ |

| Conta | Descrição original | Valor bruto / escala / moeda | Normalizado BRL | Classificação econômica | Impacto / justificativa |
| --- | --- | --- | --- | --- | --- |
| 6.01 | Caixa Líquido Atividades Operacionais | 224810.0000000000 / MIL / REAL | 224.810.000,00 | fco | Valor utilizado no cálculo; Total de caixa das atividades operacionais 6.01 |
| 6.02 | Caixa Líquido Atividades de Investimento | -59379.0000000000 / MIL / REAL | -59.379.000,00 | subtotal | Sem contribuição direta à soma do CAPEX; Investimento total não é CAPEX; não utilizado na soma |
| 6.02.01 | Pgto das parcelas ref direito de uso em arrendamento | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Arrendamento exige ajuste próprio; fora da medida principal |
| 6.02.02 | Recebimento pela venda de bens para venda | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Receita de alienação não é desembolso de aquisição |
| 6.02.03 | Compras do ativo imobilizado | -59379.0000000000 / MIL / REAL | -59.379.000,00 | include | Valor utilizado no cálculo; Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.04 | Recebimento pela venda de proriedade para investimentos | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Receita de alienação não é desembolso de aquisição |
| 6.02.05 | Recebimento de bens e direitos | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Receita de alienação não é desembolso de aquisição |
| 6.03.05 | Pagamento das parcelas referente direito de uso em arrendamento | -3639.0000000000 / MIL / REAL | -3.639.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Arrendamento não incorporado automaticamente |

## M.DIAS BRANCO S.A. IND COM DE ALIMENTOS — current

CNPJ `07206816000115`, documento `154936`, versão `1`, referência `2025-12-31`, recebimento `2026-02-26`. Período anual: `{'start': '2025-01-01', 'end': '2025-12-31', 'days': 365, 'annualized': False}`. [Documento CVM](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=154936).

| FCO BRL | CAPEX BRL | FCF BRL | Capitalização BRL | Yield % |
| --- | --- | --- | --- | --- |
| 1.407.929.000,00 | 276.172.000,00 | 1.131.757.000,00 | 8.035.782.434,83 | 14.083967668100515 |

| Classe | Ticker | Emitidas | Tesouraria | Posição | Pregão | Preço BRL | Fonte quantidade | Fonte preço |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ON | MDIA3 | 339000000 | 3616747 | 2025-12-31 | 2025-12-30 | 23.959999084472656 | https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FRE/DADOS/fre_cia_aberta_2025.zip | https://finance.yahoo.com/quote/MDIA3.SA/history/ |

| Conta | Descrição original | Valor bruto / escala / moeda | Normalizado BRL | Classificação econômica | Impacto / justificativa |
| --- | --- | --- | --- | --- | --- |
| 6.01 | Caixa Líquido Atividades Operacionais | 1407929.0000000000 / MIL / REAL | 1.407.929.000,00 | fco | Valor utilizado no cálculo; Total de caixa das atividades operacionais 6.01 |
| 6.02 | Caixa Líquido Atividades de Investimento | -297531.0000000000 / MIL / REAL | -297.531.000,00 | subtotal | Sem contribuição direta à soma do CAPEX; Investimento total não é CAPEX; não utilizado na soma |
| 6.02.01 | Aquisição Imobilizado e Intangível | -276172.0000000000 / MIL / REAL | -276.172.000,00 | include | Valor utilizado no cálculo; Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.02 | Amortização de Dívida da Aquisição de Empresas | -18061.0000000000 / MIL / REAL | -18.061.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.03 | Aplicação Financeira a Longo Prazo | -5806.0000000000 / MIL / REAL | -5.806.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.04 | Aquisição de Participação Societária, Liquida do Caixa Adquirido | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.05 | Caixa e Equivalente de Caixa Adquirido | 0.0000000000 / MIL / REAL | 0,00 | ambiguous | Zero declarado — sem impacto no cálculo; Descrição não permite determinar CAPEX operacional de caixa |
| 6.02.06 | Resgate Aplicação Financeira a Longo Prazo | 2508.0000000000 / MIL / REAL | 2.508.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.07 | Adiantamento para Subscrição de Capital | 0.0000000000 / MIL / REAL | 0,00 | ambiguous | Zero declarado — sem impacto no cálculo; Descrição não permite determinar CAPEX operacional de caixa |
| 6.02.08 | Dividendos Recebidos | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.09 | Venda de Títulos e Valores Mobiliários | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.10 | Caixa e Equivalentes de Caixa Incorporados | 0.0000000000 / MIL / REAL | 0,00 | ambiguous | Zero declarado — sem impacto no cálculo; Descrição não permite determinar CAPEX operacional de caixa |
| 6.03.05 | Pagamentos de Arrendamento | -112739.0000000000 / MIL / REAL | -112.739.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Arrendamento não incorporado automaticamente |

## EZ TEC EMPREEND. E PARTICIPACOES S.A. — current

CNPJ `08312229000173`, documento `155329`, versão `1`, referência `2025-12-31`, recebimento `2026-03-12`. Período anual: `{'start': '2025-01-01', 'end': '2025-12-31', 'days': 365, 'annualized': False}`. [Documento CVM](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=155329).

| FCO BRL | CAPEX BRL | FCF BRL | Capitalização BRL | Yield % |
| --- | --- | --- | --- | --- |
| 503.785.000,00 | 21.775.000,00 | 482.010.000,00 | 3.808.139.313,75 | 12.65736256707393 |

| Classe | Ticker | Emitidas | Tesouraria | Posição | Pregão | Preço BRL | Fonte quantidade | Fonte preço |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ON | EZTC3 | 281000000 | 3640973 | 2025-12-31 | 2025-12-30 | 13.729999542236328 | https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FRE/DADOS/fre_cia_aberta_2025.zip | https://finance.yahoo.com/quote/EZTC3.SA/history/ |

| Conta | Descrição original | Valor bruto / escala / moeda | Normalizado BRL | Classificação econômica | Impacto / justificativa |
| --- | --- | --- | --- | --- | --- |
| 6.01 | Caixa Líquido Atividades Operacionais | 503785.0000000000 / MIL / REAL | 503.785.000,00 | fco | Valor utilizado no cálculo; Total de caixa das atividades operacionais 6.01 |
| 6.02 | Caixa Líquido Atividades de Investimento | -719602.0000000000 / MIL / REAL | -719.602.000,00 | subtotal | Sem contribuição direta à soma do CAPEX; Investimento total não é CAPEX; não utilizado na soma |
| 6.02.01 | Aquisição de títulos financeiros | -3446546.0000000000 / MIL / REAL | -3.446.546.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.02 | Resgate de títulos financeiros | 2809438.0000000000 / MIL / REAL | 2.809.438.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.03 | Aquisição de bens do imobilizado e intangível | -21775.0000000000 / MIL / REAL | -21.775.000,00 | include | Valor utilizado no cálculo; Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.04 | Aquisição e aportes em controladas, liquido de caixa recebido | -77288.0000000000 / MIL / REAL | -77.288.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.05 | Mais valia na aquisição de investimentos | 0.0000000000 / MIL / REAL | 0,00 | ambiguous | Zero declarado — sem impacto no cálculo; Descrição não permite determinar CAPEX operacional de caixa |
| 6.02.06 | Outras movimentações | 0.0000000000 / MIL / REAL | 0,00 | ambiguous | Zero declarado — sem impacto no cálculo; Descrição não permite determinar CAPEX operacional de caixa |
| 6.02.07 | Redução de Capital recebida de controladas e controladas em conjunto | 16569.0000000000 / MIL / REAL | 16.569.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Fluxo financeiro ou societário não é CAPEX operacional |

## BOA SAFRA SEMENTES S.A. — current

CNPJ `10807374000177`, documento `155657`, versão `2`, referência `2025-12-31`, recebimento `2026-03-25`. Período anual: `{'start': '2025-01-01', 'end': '2025-12-31', 'days': 365, 'annualized': False}`. [Documento CVM](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=155657).

| FCO BRL | CAPEX BRL | FCF BRL | Capitalização BRL | Yield % |
| --- | --- | --- | --- | --- |
| -88.511.000,00 | 83.570.000,00 | -172.081.000,00 | 1.275.199.552,54 | -13.494436981050349 |

| Classe | Ticker | Emitidas | Tesouraria | Posição | Pregão | Preço BRL | Fonte quantidade | Fonte preço |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ON | SOJA3 | 141902688 | 840790 | 2025-12-31 | 2025-12-30 | 9.039999961853027 | https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FRE/DADOS/fre_cia_aberta_2025.zip | https://finance.yahoo.com/quote/SOJA3.SA/history/ |

| Conta | Descrição original | Valor bruto / escala / moeda | Normalizado BRL | Classificação econômica | Impacto / justificativa |
| --- | --- | --- | --- | --- | --- |
| 6.01 | Caixa Líquido Atividades Operacionais | -88511.0000000000 / MIL / REAL | -88.511.000,00 | fco | Valor utilizado no cálculo; Total de caixa das atividades operacionais 6.01 |
| 6.02 | Caixa Líquido Atividades de Investimento | -354280.0000000000 / MIL / REAL | -354.280.000,00 | subtotal | Sem contribuição direta à soma do CAPEX; Investimento total não é CAPEX; não utilizado na soma |
| 6.02.01 | Aplicação/(Resgate) de títulos e valores mobiliários | -290540.0000000000 / MIL / REAL | -290.540.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.02 | Aportes de terceiros recebidos por controlada | -374.0000000000 / MIL / REAL | -374.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.03 | Recebimentos pela venda de participação em investidas | 20204.0000000000 / MIL / REAL | 20.204.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.04 | Dividendos recebidos | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.05 | Adições do imobilizado | -74696.0000000000 / MIL / REAL | -74.696.000,00 | include | Valor utilizado no cálculo; Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.06 | Recursos provenientes de alienação do imobilizado | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Receita de alienação não é desembolso de aquisição |
| 6.02.07 | Juros recebidos | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.08 | Adições do Intangível | -8874.0000000000 / MIL / REAL | -8.874.000,00 | include | Valor utilizado no cálculo; Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.03.02 | Pagamento do passivo de arrendamento | -10823.0000000000 / MIL / REAL | -10.823.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Arrendamento não incorporado automaticamente |

## AERIS IND. E COM. DE EQUIP. PARA GER. DE ENG. S.A. — current

CNPJ `12528708000107`, documento `155464`, versão `1`, referência `2025-12-31`, recebimento `2026-03-18`. Período anual: `{'start': '2025-01-01', 'end': '2025-12-31', 'days': 365, 'annualized': False}`. [Documento CVM](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=155464).

| FCO BRL | CAPEX BRL | FCF BRL | Capitalização BRL | Yield % |
| --- | --- | --- | --- | --- |
| -255.062.000,00 | 24.172.000,00 | -279.234.000,00 | 203.192.369,93 | -137.4234672787134 |

| Classe | Ticker | Emitidas | Tesouraria | Posição | Pregão | Preço BRL | Fonte quantidade | Fonte preço |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ON | AERI3 | 62120196 | 732772 | 2025-12-31 | 2025-12-30 | 3.309999942779541 | https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FRE/DADOS/fre_cia_aberta_2025.zip | https://finance.yahoo.com/quote/AERI3.SA/history/ |

| Conta | Descrição original | Valor bruto / escala / moeda | Normalizado BRL | Classificação econômica | Impacto / justificativa |
| --- | --- | --- | --- | --- | --- |
| 6.01 | Caixa Líquido Atividades Operacionais | -255062.0000000000 / MIL / REAL | -255.062.000,00 | fco | Valor utilizado no cálculo; Total de caixa das atividades operacionais 6.01 |
| 6.02 | Caixa Líquido Atividades de Investimento | -22543.0000000000 / MIL / REAL | -22.543.000,00 | subtotal | Sem contribuição direta à soma do CAPEX; Investimento total não é CAPEX; não utilizado na soma |
| 6.02.01 | Aquisição de imobilizado | -18872.0000000000 / MIL / REAL | -18.872.000,00 | include | Valor utilizado no cálculo; Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.02 | Recebimento pela venda de ativo imobilizado | 1813.0000000000 / MIL / REAL | 1.813.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Receita de alienação não é desembolso de aquisição |
| 6.02.03 | Aquisição de intangível | -5300.0000000000 / MIL / REAL | -5.300.000,00 | include | Valor utilizado no cálculo; Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.04 | Ativos financeiros | -184.0000000000 / MIL / REAL | -184.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.03.14 | Pagamentos de Arrendamento | -12898.0000000000 / MIL / REAL | -12.898.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Arrendamento não incorporado automaticamente |

## VITRU EDUCAÇÃO S.A. — current

CNPJ `20512706000140`, documento `156065`, versão `3`, referência `2025-12-31`, recebimento `2026-04-07`. Período anual: `{'start': '2025-01-01', 'end': '2025-12-31', 'days': 365, 'annualized': False}`. [Documento CVM](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=156065).

| FCO BRL | CAPEX BRL | FCF BRL | Capitalização BRL | Yield % |
| --- | --- | --- | --- | --- |
| 374.968.000,00 | 128.361.000,00 | 246.607.000,00 | 1.899.202.427,98 | 12.984766466547482 |

| Classe | Ticker | Emitidas | Tesouraria | Posição | Pregão | Preço BRL | Fonte quantidade | Fonte preço |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ON | VTRU3 | 134172428 | 519900 | 2025-12-31 | 2025-12-30 | 14.210000038146973 | https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FRE/DADOS/fre_cia_aberta_2025.zip | https://finance.yahoo.com/quote/VTRU3.SA/history/ |

| Conta | Descrição original | Valor bruto / escala / moeda | Normalizado BRL | Classificação econômica | Impacto / justificativa |
| --- | --- | --- | --- | --- | --- |
| 6.01 | Caixa Líquido Atividades Operacionais | 374968.0000000000 / MIL / REAL | 374.968.000,00 | fco | Valor utilizado no cálculo; Total de caixa das atividades operacionais 6.01 |
| 6.02 | Caixa Líquido Atividades de Investimento | -293861.0000000000 / MIL / REAL | -293.861.000,00 | subtotal | Sem contribuição direta à soma do CAPEX; Investimento total não é CAPEX; não utilizado na soma |
| 6.02.01 | Aquisição de imobilizado | -48231.0000000000 / MIL / REAL | -48.231.000,00 | include | Valor utilizado no cálculo; Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.02 | Aquisição e capitalização de ativos intangíveis | -80130.0000000000 / MIL / REAL | -80.130.000,00 | include | Valor utilizado no cálculo; Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.03 | Recebimento de dividendos (aumento de capital) de controladas - líquido | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.04 | Pagamentos pela aquisição de participações em controladas | -3450.0000000000 / MIL / REAL | -3.450.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.05 | Valor recebido de (investido em) aplicações financeiras, líquido | -162050.0000000000 / MIL / REAL | -162.050.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.06 | Recebimento de valores na venda de imobilizado | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Receita de alienação não é desembolso de aquisição |
| 6.02.07 | Caixa líquido recebido por efeito da incorporação reversa | 0.0000000000 / MIL / REAL | 0,00 | ambiguous | Zero declarado — sem impacto no cálculo; Descrição não permite determinar CAPEX operacional de caixa |
| 6.03.01 | Pagamentos de passivos de arrendamento | -30592.0000000000 / MIL / REAL | -30.592.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Arrendamento não incorporado automaticamente |

## MPM CORPÓREOS S.A. — current

CNPJ `26659061000159`, documento `155269`, versão `1`, referência `2025-12-31`, recebimento `2026-03-11`. Período anual: `{'start': '2025-01-01', 'end': '2025-12-31', 'days': 365, 'annualized': False}`. [Documento CVM](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=155269).

| FCO BRL | CAPEX BRL | FCF BRL | Capitalização BRL | Yield % |
| --- | --- | --- | --- | --- |
| 115.896.000,00 | 53.063.000,00 | 62.833.000,00 | 373.442.546,70 | 16.825345840977366 |

| Classe | Ticker | Emitidas | Tesouraria | Posição | Pregão | Preço BRL | Fonte quantidade | Fonte preço |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ON | ESPA3 | 361423066 | 2343681 | 2025-12-31 | 2025-12-30 | 1.0399999618530273 | https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FRE/DADOS/fre_cia_aberta_2025.zip | https://finance.yahoo.com/quote/ESPA3.SA/history/ |

| Conta | Descrição original | Valor bruto / escala / moeda | Normalizado BRL | Classificação econômica | Impacto / justificativa |
| --- | --- | --- | --- | --- | --- |
| 6.01 | Caixa Líquido Atividades Operacionais | 115896.0000000000 / MIL / REAL | 115.896.000,00 | fco | Valor utilizado no cálculo; Total de caixa das atividades operacionais 6.01 |
| 6.02 | Caixa Líquido Atividades de Investimento | -52056.0000000000 / MIL / REAL | -52.056.000,00 | subtotal | Sem contribuição direta à soma do CAPEX; Investimento total não é CAPEX; não utilizado na soma |
| 6.02.01 | Caixa adquirido na Aquisição de Controle | 0.0000000000 / MIL / REAL | 0,00 | ambiguous | Zero declarado — sem impacto no cálculo; Descrição não permite determinar CAPEX operacional de caixa |
| 6.02.02 | Aquisição de Controladas | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.03 | Aquisição de Imobilizado | -47811.0000000000 / MIL / REAL | -47.811.000,00 | include | Valor utilizado no cálculo; Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.04 | Aquisição de Intangível | -5252.0000000000 / MIL / REAL | -5.252.000,00 | include | Valor utilizado no cálculo; Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.05 | Variação Cambial de Investimentos no Exterior | 0.0000000000 / MIL / REAL | 0,00 | ambiguous | Zero declarado — sem impacto no cálculo; Descrição não permite determinar CAPEX operacional de caixa |
| 6.02.06 | Venda de Imobilizado | 745.0000000000 / MIL / REAL | 745.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Receita de alienação não é desembolso de aquisição |
| 6.02.07 | Recebimento - Venda de participação societária | 262.0000000000 / MIL / REAL | 262.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.08 | Dividendos Recebidos | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.03.10 | Contraprestação de Arrendamentos | -33797.0000000000 / MIL / REAL | -33.797.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Arrendamento não incorporado automaticamente |

## PETROLEO BRASILEIRO S.A. PETROBRAS — current

CNPJ `33000167000101`, documento `155122`, versão `1`, referência `2025-12-31`, recebimento `2026-03-05`. Período anual: `{'start': '2025-01-01', 'end': '2025-12-31', 'days': 365, 'annualized': False}`. [Documento CVM](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=155122).

| FCO BRL | CAPEX BRL | FCF BRL | Capitalização BRL | Yield % |
| --- | --- | --- | --- | --- |
| 200.333.000.000,00 | 108.714.000.000,00 | 91.619.000.000,00 | 410.254.648.612,52 | 22.332227144739292 |

| Classe | Ticker | Emitidas | Tesouraria | Posição | Pregão | Preço BRL | Fonte quantidade | Fonte preço |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ON | PETR3 | 7442231382 | 0 | 2025-12-31 | 2025-12-30 | 32.57 | https://filemanager-cdn.mziq.com/published/25fdf098-34f5-4608-b7fa-17d60b2de47d/1ed1c84c-5cdf-488c-b45c-851f89f0ce1b | https://www.investidorpetrobras.com.br/servicos-ao-investidor/investidor-individual/informes-de-rendimento/ |
| PN | PETR4 | 5446501379 | 0 | 2025-12-31 | 2025-12-30 | 30.82 | https://filemanager-cdn.mziq.com/published/25fdf098-34f5-4608-b7fa-17d60b2de47d/1ed1c84c-5cdf-488c-b45c-851f89f0ce1b | https://www.investidorpetrobras.com.br/servicos-ao-investidor/investidor-individual/informes-de-rendimento/ |

| Conta | Descrição original | Valor bruto / escala / moeda | Normalizado BRL | Classificação econômica | Impacto / justificativa |
| --- | --- | --- | --- | --- | --- |
| 6.01 | Caixa Líquido Atividades Operacionais | 200333000.0000000000 / MIL / REAL | 200.333.000.000,00 | fco | Valor utilizado no cálculo; Total de caixa das atividades operacionais 6.01 |
| 6.02 | Caixa Líquido Atividades de Investimento | -86114000.0000000000 / MIL / REAL | -86.114.000.000,00 | subtotal | Sem contribuição direta à soma do CAPEX; Investimento total não é CAPEX; não utilizado na soma |
| 6.02.01 | Aquisições de ativos imobilizados e intangíveis | -108714000.0000000000 / MIL / REAL | -108.714.000.000,00 | include | Valor utilizado no cálculo; Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.02 | Reduções (adições) em investimentos | 16000.0000000000 / MIL / REAL | 16.000.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Recebimento positivo de reduções em investimentos, separado de aquisições operacionais. Revisão mantida do exemplo Petrobras. |
| 6.02.03 | Recebimentos pela venda de ativos - Desinvestimentos | 3550000.0000000000 / MIL / REAL | 3.550.000.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Receita de alienação não é desembolso de aquisição |
| 6.02.04 | Resgates (investimentos) em aplicações financeiras | 16188000.0000000000 / MIL / REAL | 16.188.000.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.05 | Dividendos recebidos | 706000.0000000000 / MIL / REAL | 706.000.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.06 | Aquisição de direito exploratório do Excedente de Cessão Onerosa | 0.0000000000 / MIL / REAL | 0,00 | include | Zero declarado — sem impacto no cálculo; Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.07 | Revisão Cessão Onerosa | 0.0000000000 / MIL / REAL | 0,00 | ambiguous | Zero declarado — sem impacto no cálculo; Descrição não permite determinar CAPEX operacional de caixa |
| 6.02.08 | Compensação financeira por Acordos de Coparticipação | 2140000.0000000000 / MIL / REAL | 2.140.000.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.09 | Operações descontinuadas-Recursos líquidos gerados nas atividades de investimentos | 0.0000000000 / MIL / REAL | 0,00 | ambiguous | Zero declarado — sem impacto no cálculo; Descrição não permite determinar CAPEX operacional de caixa |
| 6.03.08 | Amortizações de arrendamentos | -52437000.0000000000 / MIL / REAL | -52.437.000.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Arrendamento não incorporado automaticamente |

## AUTOMOB PARTICIPAÇÕES S.A. — current

CNPJ `35654688000108`, documento `155654`, versão `1`, referência `2025-12-31`, recebimento `2026-03-24`. Período anual: `{'start': '2025-01-01', 'end': '2025-12-31', 'days': 365, 'annualized': False}`. [Documento CVM](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=155654).

| FCO BRL | CAPEX BRL | FCF BRL | Capitalização BRL | Yield % |
| --- | --- | --- | --- | --- |
| 1.089.712.000,00 | 357.443.000,00 | 732.269.000,00 | 471.681.402,42 | 155.24652789724632 |

| Classe | Ticker | Emitidas | Tesouraria | Posição | Pregão | Preço BRL | Fonte quantidade | Fonte preço |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ON | AMOB3 | 37886057 | 0 | 2025-12-31 | 2025-12-30 | 12.449999809265137 | https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FRE/DADOS/fre_cia_aberta_2025.zip | https://finance.yahoo.com/quote/AMOB3.SA/history/ |

| Conta | Descrição original | Valor bruto / escala / moeda | Normalizado BRL | Classificação econômica | Impacto / justificativa |
| --- | --- | --- | --- | --- | --- |
| 6.01 | Caixa Líquido Atividades Operacionais | 1089712.0000000000 / MIL / REAL | 1.089.712.000,00 | fco | Valor utilizado no cálculo; Total de caixa das atividades operacionais 6.01 |
| 6.02 | Caixa Líquido Atividades de Investimento | -377136.0000000000 / MIL / REAL | -377.136.000,00 | subtotal | Sem contribuição direta à soma do CAPEX; Investimento total não é CAPEX; não utilizado na soma |
| 6.02.01 | Aporte de capital em controladas | -19693.0000000000 / MIL / REAL | -19.693.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.02 | Adições ao ativo imobilizado | -357443.0000000000 / MIL / REAL | -357.443.000,00 | include | Valor utilizado no cálculo; Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.03 | Dividendos e juros sobre capital próprio recebidos | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.04 | Aquisição de empresas, líquido de caixa | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.05 | Investimento em títulos, valores mobiliários e aplicações financeiras | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.06 | Adições ao ativo intangível | 0.0000000000 / MIL / REAL | 0,00 | include | Zero declarado — sem impacto no cálculo; Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.07 | Reorganização societária | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.03.13 | Amortização de empréstimos e financiamentos, arrendamentos, debêntures e floor plan | -445685.0000000000 / MIL / REAL | -445.685.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Arrendamento não incorporado automaticamente |

## LOG-IN LOGISTICA INTERMODAL S.A. — current

CNPJ `42278291000124`, documento `155261`, versão `1`, referência `2025-12-31`, recebimento `2026-03-11`. Período anual: `{'start': '2025-01-01', 'end': '2025-12-31', 'days': 365, 'annualized': False}`. [Documento CVM](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=155261).

| FCO BRL | CAPEX BRL | FCF BRL | Capitalização BRL | Yield % |
| --- | --- | --- | --- | --- |
| 467.208.000,00 | 69.316.000,00 | 397.892.000,00 | 3.584.703.953,19 | 11.099717164825856 |

| Classe | Ticker | Emitidas | Tesouraria | Posição | Pregão | Preço BRL | Fonte quantidade | Fonte preço |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ON | LOGN3 | 107306486 | 1218772 | 2025-12-31 | 2025-12-30 | 33.790000915527344 | https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FRE/DADOS/fre_cia_aberta_2025.zip | https://finance.yahoo.com/quote/LOGN3.SA/history/ |

| Conta | Descrição original | Valor bruto / escala / moeda | Normalizado BRL | Classificação econômica | Impacto / justificativa |
| --- | --- | --- | --- | --- | --- |
| 6.01 | Caixa Líquido Atividades Operacionais | 467208.0000000000 / MIL / REAL | 467.208.000,00 | fco | Valor utilizado no cálculo; Total de caixa das atividades operacionais 6.01 |
| 6.02 | Caixa Líquido Atividades de Investimento | -61872.0000000000 / MIL / REAL | -61.872.000,00 | subtotal | Sem contribuição direta à soma do CAPEX; Investimento total não é CAPEX; não utilizado na soma |
| 6.02.02 | Integralização de capital e AFAC | 0.0000000000 / MIL / REAL | 0,00 | ambiguous | Zero declarado — sem impacto no cálculo; Descrição não permite determinar CAPEX operacional de caixa |
| 6.02.03 | Adições ao imobilizado e intangível | -69316.0000000000 / MIL / REAL | -69.316.000,00 | include | Valor utilizado no cálculo; Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.04 | Aplicações financeiras- (aplicações) e resgates, líquidas | 36660.0000000000 / MIL / REAL | 36.660.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.05 | Mútuos concedidos a controladas | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.06 | Aquisição de participação acionária | -29216.0000000000 / MIL / REAL | -29.216.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.07 | Caixa advindo de combinação de negócios | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.03.07 | Amortização de principal e juros ref. a obrigações com arrendamento mercantil | -166343.0000000000 / MIL / REAL | -166.343.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Arrendamento não incorporado automaticamente |

## BARDELLA S.A. INDUSTRIAS MECANICAS EM RECUPERAÇÃO JUDICIAL — current

CNPJ `60851615000153`, documento `155860`, versão `1`, referência `2025-12-31`, recebimento `2026-03-30`. Período anual: `{'start': '2025-01-01', 'end': '2025-12-31', 'days': 365, 'annualized': False}`. [Documento CVM](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=155860).

| FCO BRL | CAPEX BRL | FCF BRL | Capitalização BRL | Yield % |
| --- | --- | --- | --- | --- |
| 913.000,00 | 1.109.000,00 | -196.000,00 | 11.556.198,74 | -1.6960594434678757 |

| Classe | Ticker | Emitidas | Tesouraria | Posição | Pregão | Preço BRL | Fonte quantidade | Fonte preço |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ON | BDLL3 | 607192 | 0 | 2025-12-31 | 2025-12-30 | 7.929999828338623 | https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FRE/DADOS/fre_cia_aberta_2025.zip | https://finance.yahoo.com/quote/BDLL3.SA/history/ |
| PNA | BDLL4 | 992808 | 0 | 2025-12-31 | 2025-12-30 | 6.789999961853027 | https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FRE/DADOS/fre_cia_aberta_2025.zip | https://finance.yahoo.com/quote/BDLL4.SA/history/ |

| Conta | Descrição original | Valor bruto / escala / moeda | Normalizado BRL | Classificação econômica | Impacto / justificativa |
| --- | --- | --- | --- | --- | --- |
| 6.01 | Caixa Líquido Atividades Operacionais | 913.0000000000 / MIL / REAL | 913.000,00 | fco | Valor utilizado no cálculo; Total de caixa das atividades operacionais 6.01 |
| 6.02 | Caixa Líquido Atividades de Investimento | -849.0000000000 / MIL / REAL | -849.000,00 | subtotal | Sem contribuição direta à soma do CAPEX; Investimento total não é CAPEX; não utilizado na soma |
| 6.02.01 | Aquisição de ativo imobilizado | -1109.0000000000 / MIL / REAL | -1.109.000,00 | include | Valor utilizado no cálculo; Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.02 | Recebimento venda ativo imobilizado/investimento | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Receita de alienação não é desembolso de aquisição |
| 6.02.03 | Recebimento de lucros distribuídos | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Receita de alienação não é desembolso de aquisição |
| 6.02.04 | Aquisição de ativo intangível | 0.0000000000 / MIL / REAL | 0,00 | include | Zero declarado — sem impacto no cálculo; Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.06 | Recebimento venda imobilizado e investimentos | 260.0000000000 / MIL / REAL | 260.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Receita de alienação não é desembolso de aquisição |
| 6.02.07 | Recebimento de mútuo | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Receita de alienação não é desembolso de aquisição |
| 6.02.08 | Mútuos Concedidos | 0.0000000000 / MIL / REAL | 0,00 | ambiguous | Zero declarado — sem impacto no cálculo; Descrição não permite determinar CAPEX operacional de caixa |

## ALPARGATAS S.A. — current

CNPJ `61079117000105`, documento `155116`, versão `1`, referência `2025-12-31`, recebimento `2026-03-05`. Período anual: `{'start': '2025-01-01', 'end': '2025-12-31', 'days': 365, 'annualized': False}`. [Documento CVM](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=155116).

| FCO BRL | CAPEX BRL | FCF BRL | Capitalização BRL | Yield % |
| --- | --- | --- | --- | --- |
| 612.229.000,00 | 221.599.000,00 | 390.630.000,00 | 7.563.924.796,52 | 5.1643823875631885 |

| Classe | Ticker | Emitidas | Tesouraria | Posição | Pregão | Preço BRL | Fonte quantidade | Fonte preço |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ON | ALPA3 | 339510689 | 32 | 2025-12-31 | 2025-12-30 | 10.380000114440918 | https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FRE/DADOS/fre_cia_aberta_2025.zip | https://finance.yahoo.com/quote/ALPA3.SA/history/ |
| PN | ALPA4 | 343551533 | 5209466 | 2025-12-31 | 2025-12-30 | 11.9399995803833 | https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FRE/DADOS/fre_cia_aberta_2025.zip | https://finance.yahoo.com/quote/ALPA4.SA/history/ |

| Conta | Descrição original | Valor bruto / escala / moeda | Normalizado BRL | Classificação econômica | Impacto / justificativa |
| --- | --- | --- | --- | --- | --- |
| 6.01 | Caixa Líquido Atividades Operacionais | 612229.0000000000 / MIL / REAL | 612.229.000,00 | fco | Valor utilizado no cálculo; Total de caixa das atividades operacionais 6.01 |
| 6.02 | Caixa Líquido Atividades de Investimento | -221599.0000000000 / MIL / REAL | -221.599.000,00 | subtotal | Sem contribuição direta à soma do CAPEX; Investimento total não é CAPEX; não utilizado na soma |
| 6.02.01 | Aumento de Capital de Controladas e Aquisição de  Investimentos | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.02 | Aquisição de Imobilizado e Intangível | -221599.0000000000 / MIL / REAL | -221.599.000,00 | include | Valor utilizado no cálculo; Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.03 | Aplicações Financeiras | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.04 | Resgate Aplicações Financeiras | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.05 | Caixa líquido Consumido pelas Operações Descontinuadas | 0.0000000000 / MIL / REAL | 0,00 | ambiguous | Zero declarado — sem impacto no cálculo; Descrição não permite determinar CAPEX operacional de caixa |
| 6.02.06 | Dividendos/Juros s/ Capital Próprio Recebidos | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.07 | Pagamento pela Aquisição de Empresa (Rothy´s e Ioasys) | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.08 | Recebimento pela venda de controlada | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.03.04 | Pagamento de Principal Arrendamento Mercantil IFRS 16 | -43093.0000000000 / MIL / REAL | -43.093.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Arrendamento não incorporado automaticamente |

## RAIA DROGASIL S.A. — current

CNPJ `61585865000151`, documento `155035`, versão `1`, referência `2025-12-31`, recebimento `2026-03-03`. Período anual: `{'start': '2025-01-01', 'end': '2025-12-31', 'days': 365, 'annualized': False}`. [Documento CVM](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=155035).

| FCO BRL | CAPEX BRL | FCF BRL | Capitalização BRL | Yield % |
| --- | --- | --- | --- | --- |
| 2.430.654.000,00 | 1.402.977.000,00 | 1.027.677.000,00 | 40.973.339.647,36 | 2.5081602057456442 |

| Classe | Ticker | Emitidas | Tesouraria | Posição | Pregão | Preço BRL | Fonte quantidade | Fonte preço |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ON | RADL3 | 1752367344 | 5103450 | 2025-12-31 | 2025-12-30 | 23.450000762939453 | https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FRE/DADOS/fre_cia_aberta_2025.zip | https://finance.yahoo.com/quote/RADL3.SA/history/ |

| Conta | Descrição original | Valor bruto / escala / moeda | Normalizado BRL | Classificação econômica | Impacto / justificativa |
| --- | --- | --- | --- | --- | --- |
| 6.01 | Caixa Líquido Atividades Operacionais | 2430654.0000000000 / MIL / REAL | 2.430.654.000,00 | fco | Valor utilizado no cálculo; Total de caixa das atividades operacionais 6.01 |
| 6.02 | Caixa Líquido Atividades de Investimento | -1405739.0000000000 / MIL / REAL | -1.405.739.000,00 | subtotal | Sem contribuição direta à soma do CAPEX; Investimento total não é CAPEX; não utilizado na soma |
| 6.02.01 | Aquisição de Controlada | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.02 | Caixa Adquirido em Combinação de Negócio | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.03 | Aquisições de Imobilizado e Intangível | -1402977.0000000000 / MIL / REAL | -1.402.977.000,00 | include | Valor utilizado no cálculo; Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.04 | Recebimentos por Vendas de Imobilizados | 652.0000000000 / MIL / REAL | 652.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Receita de alienação não é desembolso de aquisição |
| 6.02.05 | Aquisição de Participação em Controlada, Sem Mudança de Controle | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.06 | Empréstimos concedidos a controladas | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.07 | Ativos líquidos da empresa incorporada | 0.0000000000 / MIL / REAL | 0,00 | ambiguous | Zero declarado — sem impacto no cálculo; Descrição não permite determinar CAPEX operacional de caixa |
| 6.02.08 | Aplicações Financeiras | -3414.0000000000 / MIL / REAL | -3.414.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.03.05 | Pagamentos de Arrendamentos | -921184.0000000000 / MIL / REAL | -921.184.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Arrendamento não incorporado automaticamente |

## WEG S.A. — current

CNPJ `84429695000111`, documento `154872`, versão `1`, referência `2025-12-31`, recebimento `2026-02-25`. Período anual: `{'start': '2025-01-01', 'end': '2025-12-31', 'days': 365, 'annualized': False}`. [Documento CVM](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=154872).

| FCO BRL | CAPEX BRL | FCF BRL | Capitalização BRL | Yield % |
| --- | --- | --- | --- | --- |
| 6.451.033.000,00 | 2.691.321.000,00 | 3.759.712.000,00 | 203.533.211.650,23 | 1.8472228534677826 |

| Classe | Ticker | Emitidas | Tesouraria | Posição | Pregão | Preço BRL | Fonte quantidade | Fonte preço |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ON | WEGE3 | 4197317998 | 1622025 | 2025-12-31 | 2025-12-30 | 48.51 | https://api.mziq.com/mzfilemanager/v2/d/50c1bd3e-8ac6-42d9-884f-b9d69f690602/04c048b4-e203-06a7-4f36-7c894db628dd?origin=2 | https://api.mziq.com/mzfilemanager/v2/d/50c1bd3e-8ac6-42d9-884f-b9d69f690602/04c048b4-e203-06a7-4f36-7c894db628dd?origin=2 |

| Conta | Descrição original | Valor bruto / escala / moeda | Normalizado BRL | Classificação econômica | Impacto / justificativa |
| --- | --- | --- | --- | --- | --- |
| 6.01 | Caixa Líquido Atividades Operacionais | 6451033.0000000000 / MIL / REAL | 6.451.033.000,00 | fco | Valor utilizado no cálculo; Total de caixa das atividades operacionais 6.01 |
| 6.02 | Caixa Líquido Atividades de Investimento | -2910810.0000000000 / MIL / REAL | -2.910.810.000,00 | subtotal | Sem contribuição direta à soma do CAPEX; Investimento total não é CAPEX; não utilizado na soma |
| 6.02.01 | Investimentos | 0.0000000000 / MIL / REAL | 0,00 | ambiguous | Zero declarado — sem impacto no cálculo; Descrição não permite determinar CAPEX operacional de caixa |
| 6.02.02 | Imobilizado | -2563450.0000000000 / MIL / REAL | -2.563.450.000,00 | include | Valor utilizado no cálculo; DFC completa identifica expressamente aquisição de imobilizado, de caixa; concilia a rubrica abreviada do CSV. Não usar adições sem caixa das notas. |
| 6.02.03 | Intangível | -127871.0000000000 / MIL / REAL | -127.871.000,00 | include | Valor utilizado no cálculo; DFC completa identifica expressamente aquisição de intangível, separada de alienações e de combinação de negócios. |
| 6.02.04 | Recebimento na venda de Ativo Imobilizado e Intangível | 49783.0000000000 / MIL / REAL | 49.783.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Receita de alienação não é desembolso de aquisição |
| 6.02.05 | Ajuste Acumulado de Conversão | 0.0000000000 / MIL / REAL | 0,00 | ambiguous | Zero declarado — sem impacto no cálculo; Descrição não permite determinar CAPEX operacional de caixa |
| 6.02.06 | Aquisição de Participação de não Controladores | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.07 | Aplicação Financeira de Longo Prazo | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.08 | Ágio em transação de capital | 0.0000000000 / MIL / REAL | 0,00 | ambiguous | Zero declarado — sem impacto no cálculo; Descrição não permite determinar CAPEX operacional de caixa |
| 6.02.09 | Aquisição de empresa - combinação de negócio (líquido do caixa) | -200575.0000000000 / MIL / REAL | -200.575.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.10 | Caixa adquirido de combinação de negócios | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.11 | Aplicações financeiras mantidas até o vencimento | -75379.0000000000 / MIL / REAL | -75.379.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.12 | Resgate de aplicações financeiras | 6682.0000000000 / MIL / REAL | 6.682.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.13 | Rendimento s/ aplicações financeiras | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.14 | Resultado de venda de intangível | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Receita de alienação não é desembolso de aquisição |
| 6.02.15 | Aquisição de participação societária - coligadas | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Fluxo financeiro ou societário não é CAPEX operacional |

## JALLES MACHADO S.A. — current

CNPJ `02635522000195`, documento `159112`, versão `1`, referência `2026-03-31`, recebimento `2026-06-16`. Período anual: `{'start': '2025-04-01', 'end': '2026-03-31', 'days': 365, 'annualized': False}`. [Documento CVM](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=159112).

| FCO BRL | CAPEX BRL | FCF BRL | Capitalização BRL | Yield % |
| --- | --- | --- | --- | --- |
| 819.334.000,00 | 674.468.000,00 | 144.866.000,00 | 1.076.525.140,35 | 13.456815319051957 |

| Classe | Ticker | Emitidas | Tesouraria | Posição | Pregão | Preço BRL | Fonte quantidade | Fonte preço |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ON | JALL3 | 303541864 | 1994200 | 2026-03-31 | 2026-03-31 | 3.569999933242798 | https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FRE/DADOS/fre_cia_aberta_2026.zip | https://finance.yahoo.com/quote/JALL3.SA/history/ |

| Conta | Descrição original | Valor bruto / escala / moeda | Normalizado BRL | Classificação econômica | Impacto / justificativa |
| --- | --- | --- | --- | --- | --- |
| 6.01 | Caixa Líquido Atividades Operacionais | 819334.0000000000 / MIL / REAL | 819.334.000,00 | fco | Valor utilizado no cálculo; Total de caixa das atividades operacionais 6.01 |
| 6.02 | Caixa Líquido Atividades de Investimento | -664104.0000000000 / MIL / REAL | -664.104.000,00 | subtotal | Sem contribuição direta à soma do CAPEX; Investimento total não é CAPEX; não utilizado na soma |
| 6.02.01 | Aquisição de outros investimentos | 0.0000000000 / MIL / REAL | 0,00 | ambiguous | Zero declarado — sem impacto no cálculo; Descrição não permite determinar CAPEX operacional de caixa |
| 6.02.02 | Aquisição de ativo imobilizado | -340507.0000000000 / MIL / REAL | -340.507.000,00 | include | Valor utilizado no cálculo; Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.03 | Aquisição de ativo intangível | -19301.0000000000 / MIL / REAL | -19.301.000,00 | include | Valor utilizado no cálculo; Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.04 | Valor recebido por redução de capital em investida | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Descrição identifica transferência de caixa restrito ou movimento de capital societário, não aquisição operacional |
| 6.02.05 | Dividendos recebidos | 4937.0000000000 / MIL / REAL | 4.937.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.06 | Valor recebido em caixa por venda de imobilizado | 5678.0000000000 / MIL / REAL | 5.678.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Receita de alienação não é desembolso de aquisição |
| 6.02.07 | Plantações e aquisições de lavoura de cana-de-açúcar | -314660.0000000000 / MIL / REAL | -314.660.000,00 | include | Valor utilizado no cálculo; DFC identifica desembolso de plantio e aquisição de lavouras. Nota 9 classifica lavouras no imobilizado; nota 26 concilia 658120 - 2953 - 314660 = 340507 MIL, retirando o plantio da outra rubrica de aquisição de imobilizado. Incluir 314660 MIL uma vez, além de 340507 MIL e do intangível, sem usar adições sem caixa ou gastos de cultivo já refletidos no FCO. |
| 6.02.08 | Aumento de capital em investida | -251.0000000000 / MIL / REAL | -251.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Descrição identifica transferência de caixa restrito ou movimento de capital societário, não aquisição operacional |
| 6.03.05 | Amortização de arrendamentos | -150096.0000000000 / MIL / REAL | -150.096.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Arrendamento não incorporado automaticamente |

## BRASILAGRO - CIA BRAS DE PROP AGRICOLAS — current

CNPJ `07628528000159`, documento `161221`, versão `1`, referência `2026-06-30`, recebimento `2026-09-03`. Período anual: `{'start': '2025-07-01', 'end': '2026-06-30', 'days': 365, 'annualized': False}`. [Documento CVM](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=161221).

| FCO BRL | CAPEX BRL | FCF BRL | Capitalização BRL | Yield % |
| --- | --- | --- | --- | --- |
| 176.219.000,00 | 119.310.000,00 | 56.909.000,00 | 1.814.993.558,14 | 3.1354932222644383 |

| Classe | Ticker | Emitidas | Tesouraria | Posição | Pregão | Preço BRL | Fonte quantidade | Fonte preço |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ON | AGRO3 | 102683444 | 3067987 | 2026-06-30 | 2026-06-30 | 18.219999313354492 | https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FRE/DADOS/fre_cia_aberta_2026.zip | https://finance.yahoo.com/quote/AGRO3.SA/history/ |

| Conta | Descrição original | Valor bruto / escala / moeda | Normalizado BRL | Classificação econômica | Impacto / justificativa |
| --- | --- | --- | --- | --- | --- |
| 6.01 | Caixa Líquido Atividades Operacionais | 176219.0000000000 / MIL / REAL | 176.219.000,00 | fco | Valor utilizado no cálculo; Total de caixa das atividades operacionais 6.01 |
| 6.02 | Caixa Líquido Atividades de Investimento | -113446.0000000000 / MIL / REAL | -113.446.000,00 | subtotal | Sem contribuição direta à soma do CAPEX; Investimento total não é CAPEX; não utilizado na soma |
| 6.02.01 | Adições ao imobilizado e intangível | -63912.0000000000 / MIL / REAL | -63.912.000,00 | include | Valor utilizado no cálculo; Aquisição de imobilizado, intangível ou ativo operacional identificada na DFC |
| 6.02.02 | Adições às propriedades para investimento | -55398.0000000000 / MIL / REAL | -55.398.000,00 | include | Valor utilizado no cálculo; 20-F identifica desembolsos em obras, benfeitorias e preparo de terras, separados de títulos financeiros e de reincorporação sem caixa. Manter FCO CVM de 176219 MIL e deduzir 55398 MIL uma vez, além de 63912 MIL de imobilizado/intangível. A SEC apresenta os 55398 MIL nas operações: 176219 - 55398 = 120821 MIL; ambas as apresentações resultam em FCF de 56909 MIL. |
| 6.02.03 | Resgate (aplicação) em títulos e valores mobiliários, líquido | 5864.0000000000 / MIL / REAL | 5.864.000,00 | exclude | Sem contribuição direta à soma do CAPEX; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.04 | Dividendos recebidos | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.05 | Aumento de investimento e participações | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.06 | Adiantamento para futuro aumento de capital | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Descrição identifica transferência de caixa restrito ou movimento de capital societário, não aquisição operacional |
| 6.02.07 | Caixa recebido por venda de fazendas | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Receita de alienação não é desembolso de aquisição |
| 6.02.08 | Caixa adquirido em combinação de negócios | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.09 | Aquisição de investimento e participações | 0.0000000000 / MIL / REAL | 0,00 | exclude | Zero declarado — sem impacto no cálculo; Fluxo financeiro ou societário não é CAPEX operacional |
| 6.02.10 | Aquisições - combinações de negócios | 0.0000000000 / MIL / REAL | 0,00 | ambiguous | Zero declarado — sem impacto no cálculo; Descrição não permite determinar CAPEX operacional de caixa |

