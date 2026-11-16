# TIM: evidência documental para a etapa 2

Verificação em 13/11/2026. Escopo estrito: CNPJ `02.421.421/0001-11`, CVM `024929`, DFP de `2025-12-31`, versão `1`, documento `154688`, recebido em `2026-02-10`. Nenhum código ou configuração foi alterado nesta pesquisa.

## Resultado

A DFC **individual** contém o fluxo econômico publicado pela TIM em 2025. Os quadros consolidados existentes no CSV são integralmente zerados; a presença dessas linhas, isoladamente, não comprova uma consolidação aplicável. Há evidência societária para uma revisão humana limitada a este documento: a I-Systems é coligada com participação de 49%, deixou de ser consolidada após perda de controle, a Cozani havia sido incorporada e a nova aquisição V8.Tech só foi concluída em janeiro de 2026. Isso sustenta a escolha documentada da individual; não cria uma regra geral para usar individual quando o consolidado for zero. [DFP aberta CVM](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_2025.zip), [DF 2025 publicada no RI TIM](https://api.mziq.com/mzfilemanager/v2/d/4c4aa51f-1235-4aa1-8b83-adc92e8dacc3/197553f9-c229-4f09-b201-bcf48f2026d6?origin=2).

O aporte no Fundo 5G pode ser excluído de CAPEX operacional com evidência econômica: é investimento financeiro no fundo Upload Ventures Growth. A rubrica positiva `Outros`, de R$ 35.095.000, não teve composição localizada: sua exclusão da soma de desembolsos de CAPEX é uma inferência explícita da apresentação de ingresso separado, não uma identificação de sua natureza. Se a política exigir decomposição de toda rubrica residual material, este ponto deve permanecer pendente. [DF 2025, notas 12 e DFC](https://api.mziq.com/mzfilemanager/v2/d/4c4aa51f-1235-4aa1-8b83-adc92e8dacc3/197553f9-c229-4f09-b201-bcf48f2026d6?origin=2).

## Fontes primárias e localizadores

As páginas físicas abaixo contam a capa como página 1; o número impresso aparece em coluna separada. A leitura foi feita no PDF baixado, com extração de texto por `pypdf`.

| Evidência | Página física | Página impressa / seção |
| --- | ---: | --- |
| FCO de 13.440.069, em milhares de reais; exercícios 2025 e 2024 | 14 | 12, DFC, atividades operacionais |
| Adições a imobilizado/intangível de (4.541.495), Fundo 5G de (84.984), Outros de 35.095; títulos e arrendamentos separados | 15 | 13, DFC, investimentos e financiamentos |
| TIMS3: ON negociadas na B3; cotação final de 2025 R$ 21,34 | 29 | 27, Mercado de Capitais |
| Estrutura societária: participação de 49% na coligada I-Systems | 30 | 28, nota 1.1 |
| Fundo 5G em Outros ativos financeiros; investimento Upload Ventures Growth; aporte aproximado R$ 85 milhões em 16/01/2025 | 49 | 47, nota 12, item (ii) |
| Mensuração do Fundo 5G a valor justo | 50 | 48, continuação da nota 12 |
| I-Systems: venda de 51% em 2021, perda de controle, cessação da consolidação, 49% por equivalência patrimonial | 51 | 49, nota 14 |
| Tabela de investimento apenas na coligada I-Systems | 52 | 50, nota 14(a) |
| Capital: 2.392.125.889 ações ordinárias, quantidade em unidades | 83 | 81, nota 25(a) |
| Tesouraria: 3.458 milhares de ON (arredondado); cancelamento de ações no exercício | 87 | 85, nota 25(e) |
| Adições sem efeito de caixa de 2.821.905, em milhares; V8.Tech só adquirida em 30/01/2026 | 110 | 108, notas 39 e 40 |

Fonte de todas as linhas: [DF 2025 oficial da TIM](https://api.mziq.com/mzfilemanager/v2/d/4c4aa51f-1235-4aa1-8b83-adc92e8dacc3/197553f9-c229-4f09-b201-bcf48f2026d6?origin=2), vinculada diretamente na [home RI, bloco 4T25](https://ri.tim.com.br/). PDF preservado em [tim_df_2025.pdf](evidencias/etapa2/tim_df_2025.pdf); extrato das páginas em [tim_df_2025_paginas_relevantes.txt](evidencias/etapa2/tim_df_2025_paginas_relevantes.txt).

Como confirmação histórica adicional, a [DF 2024 apresentada pela própria TIM à SEC em 10/02/2025](https://www.sec.gov/Archives/edgar/data/1826168/000129281425000364/timbfs4q24_6k.htm), nota 14(a), página impressa 79, informa a incorporação da Cozani pela TIM em 01/04/2023 e declara expressamente a inexistência de companhia controlada pela TIM. A consulta pelo mecanismo web funcionou; o download HTTP direto foi recusado pela SEC com 403, sem tentativa de contorno. Essa evidência histórica é combinada com as notas de 2025; não se presume que o estado de 2024 se prorrogue indefinidamente.

## Conferência dos CSVs oficiais

Foi lido o ZIP público já existente em `data/raw/dfp_cia_aberta_2025.zip`. A identidade do índice coincide com o escopo acima. Os recortes completos das tabelas examinadas, incluindo comparativos, foram salvos em [tim_cvm_2025_recorte.json](evidencias/etapa2/tim_cvm_2025_recorte.json). [Origem CVM](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_2025.zip).

| Tabela | Linhas da TIM na versão 1 | Valores não zero |
| --- | ---: | ---: |
| BPA consolidado | 144 | 0 |
| DFC método indireto consolidada | 112 | 0 |
| DFC método indireto individual | 138 | 101 |

Essas contagens incluem `ÚLTIMO` e `PENÚLTIMO`. No exercício corrente individual, `DT_INI_EXERC=2025-01-01`, `DT_FIM_EXERC=2025-12-31`, moeda `REAL` e escala `MIL`. A conta `6.01` contém `13440069.0000000000`; a conta `6.02.02`, descrição `Adições ao imobilizado e intangível.`, contém `-4541495.0000000000`. Multiplicar por mil reconcilia exatamente aos valores da DFC no PDF. O FCO consolidado zero é incompatível com interpretar esse quadro como retrato econômico das operações publicadas.

## Revisão de CAPEX, por conta não zero de investimento

| Conta | Valor bruto em MIL | Decisão proposta e fundamento |
| --- | ---: | --- |
| 6.02 | -3.560.621 | Excluir da soma: total do grupo, evita dupla contagem e contém fluxos financeiros. |
| 6.02.02 | -4.541.495 | Incluir como desembolso operacional. DFC física 15 separa as adições de títulos, fundo e demais entradas; nota 39, física 110, divulga separadamente adições sem caixa. Não somar as adições das notas de movimentação do ativo. |
| 6.02.04 | +35.095 | Excluir apenas mediante revisão específica como ingresso residual de investimento, apresentado separadamente das adições. Composição econômica não localizada; não afirmar que é alienação, juros ou resgate. Esta decisão é inferencial e pode ser recusada por política mais estrita. |
| 6.02.09 | +8.002.980 | Excluir: resgates de títulos e valores mobiliários, entrada financeira identificada na DFC. |
| 6.02.10 | -7.492.217 | Excluir: aplicações de títulos e valores mobiliários, investimento financeiro identificado na DFC. |
| 6.02.14 | -84.984 | Excluir: aporte no fundo de investimentos 5G Upload Ventures Growth, ativo financeiro a valor justo por resultado; nota 12(ii), física 49. O nome 5G não transforma a aquisição de investimento financeiro em aquisição de infraestrutura operacional. |
| 6.02.15 | +520.000 | Excluir: recebimento do acordo com Banco C6, referente à alienação integral de participação/ações/bônus de subscrição; nota 12(i), física 49; acordo recebido integralmente em dezembro de 2025. |

Fonte: [DF 2025, DFC e notas 12 e 39](https://api.mziq.com/mzfilemanager/v2/d/4c4aa51f-1235-4aa1-8b83-adc92e8dacc3/197553f9-c229-4f09-b201-bcf48f2026d6?origin=2), reconciliada ao [recorte CVM](evidencias/etapa2/tim_cvm_2025_recorte.json). As outras subcontas do grupo 6.02 na individual corrente têm valor declarado zero; preservá-las como zero, sem fabricar componentes. O total reconcilia: `-4541495 + 35095 + 8002980 - 7492217 - 84984 + 520000 = -3560621` (MIL).

Os R$ 1.563.393 mil de pagamento de passivo de arrendamento e R$ 1.646.393 mil de juros de arrendamento estão nas atividades de financiamento da DFC, física 15. A métrica simplificada do projeto não os incorpora automaticamente. O FCOL gerencial divulgado pela TIM não é igual a FCO menos a linha de CAPEX aqui usada.

## Capital, ticker e preço

O CSV de composição do capital do mesmo documento fornece 2.392.125.889 ON integralizadas, zero PN, 3.457.567 ON em tesouraria e zero PN em tesouraria. A nota 25(a), física 83, confirma o total em **unidades**; a nota 25(e), física 87, confirma a tesouraria em **milhares arredondados** (3.458). Portanto, para o denominador, usar a quantidade exata do CSV e não `3.458 × 1.000`. A quantidade líquida é `2.392.125.889 - 3.457.567 = 2.388.668.322` ON. [CVM](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_2025.zip), [DF 2025](https://api.mziq.com/mzfilemanager/v2/d/4c4aa51f-1235-4aa1-8b83-adc92e8dacc3/197553f9-c229-4f09-b201-bcf48f2026d6?origin=2).

A própria companhia identifica as ON por `TIMS3` e informa preço de encerramento de 2025 de **R$ 21,34** na página física 29 (impressa 27). A data efetiva `2025-12-30` resulta de evidência composta: preço anual do RI e [publicação da própria B3 que identifica 30/12 como último pregão de 2025](https://borainvestir.b3.com.br/noticias/mercado/mercados-hoje-caged-e-ata-do-fed-estao-no-radar-dos-investidores-no-ultimo-pregao-do-ano/), já preservada em [b3_ultimo_pregao_2025.html](evidencias/b3_ultimo_pregao_2025.html). Trata-se de inferência de calendário explícita; não houve verificação linha a linha do COTAHIST nem confirmação de FATCOT no arquivo de cotações. O preço é apresentado pelo RI como cotação das ações ordinárias; não é cotação de ADR, preço atual nem série retroajustada.

O relatório da administração também menciona valor de mercado de R$ 59,0 bilhões na mesma página, que não reconcilia com o total de ações ao fim do exercício multiplicado por R$ 21,34. Não usar esse total pronto: conservar quantidade e preço documentados e calcular o denominador. A data de recebimento da DFP, fevereiro de 2026, é posterior ao preço, caracterizando análise retrospectiva.

## Memória aritmética, condicionada às revisões acima

```text
FCO                  13.440.069.000,00 BRL
CAPEX de caixa        4.541.495.000,00 BRL
FCF simplificado      8.898.574.000,00 BRL
Ações ON líquidas     2.388.668.322 unidades
Preço final anual    21,34 BRL/ação (data efetiva inferida: 30/12/2025)
Valor de mercado     50.974.181.991,48 BRL
FCF Yield            17,4570216771%
```

Esses são cálculos da pesquisa, não números adicionais publicados pela companhia. A entrada real no lote depende da revisão de demonstração individual, da decisão residual para `6.02.04` e da aceitação da inferência de calendário conforme a política do projeto. Nenhuma aprovação foi aplicada à configuração por esta pesquisa.

## Preservação

Arquivos novos em `docs/evidencias/etapa2/`: PDF original da TIM, HTML da home que oferece o link, texto integral extraído, páginas relevantes e recorte dos CSVs da CVM. SHA-256 do PDF: `d866e16fa9bf135a36634ccb26c3863e50e354aaf7d0fdea2778160c8f5bc115`.

Tentativa de baixar o BDI da B3 de 30/12/2025 retornou HTTP 500. Não se salvou um arquivo inválido como evidência de cotação. O PDF do RI foi baixado com sucesso; os valores de FCO, CAPEX, capital, tesouraria arredondada, ticker e preço foram conferidos em suas páginas completas.
