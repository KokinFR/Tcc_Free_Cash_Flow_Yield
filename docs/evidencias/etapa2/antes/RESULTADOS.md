# Resultados efetivamente observados

Execução atual `20261113T115618_5d8058e2`, corte de recebimento `2026-11-13`, concluída em `2026-11-13T14:56:19.704204+00:00`. Dados reais da CVM, com evidências de mercado documentadas no RI Petrobras e calendário B3. Não são resultados simulados.

| Medida | Quantidade |
| --- | --- |
| ZIPs DFP anuais processados | 17 |
| Anos disponíveis | 2010 a 2026 |
| Linhas do catálogo de entregas | 14015 |
| Registros CNPJ/código CVM observados | 1224 |
| Companhias distintas por CNPJ no universo | 1219 |
| FCF contabilmente disponível | 386 |
| FCF Yield completo no ranking | 1 |
| Companhias pendentes | 1218 |
| Reconciliação | 1219 = 1 + 1218 |

Cobertura do indicador: **0,08%**. A baixa cobertura de mercado decorre da existência de uma evidência completa revisada, e não de um corte por quantidade desejada no ranking. Há 386 fluxos contábeis disponíveis; isso não dispensa os requisitos de mercado.

## Motivos de pendência por companhia

Contam-se companhias distintas em cada categoria. Uma companhia com duas contas ambíguas conta uma vez nessa categoria. Categorias se sobrepõem; não se deve somar as linhas para obter o universo. A memória individual preserva todos os códigos de conta e motivos.

| Categoria | Companhias |
| --- | --- |
| escala_quantidade_nao_verificada | 1218 |
| identidade_ativo_classe_nao_verificada | 1218 |
| cotacoes_compativeis_ausentes | 1218 |
| capex_ambiguo | 502 |
| capex_nao_identificado | 476 |
| composicao_capital_ausente | 338 |
| entregas_mesmo_dia_referencias_distintas | 4 |
| conta_duplicada_mesmo_documento | 3 |
| capex_conflito_de_sinal | 1 |

## Distribuição documental selecionada

Cinco CNPJs possuem códigos CVM diferentes no histórico. São preservados como uma companhia por CNPJ, com os códigos observados nos metadados, evitando duplicação do universo. A seleção não concentra todas as companhias no ZIP de maior ano. As referências efetivamente selecionadas são:

| Exercício de referência | Companhias |
| --- | --- |
| 2026 | 9 |
| 2025 | 660 |
| 2024 | 51 |
| 2023 | 40 |
| 2022 | 36 |
| 2021 | 59 |
| 2020 | 26 |
| 2019 | 25 |
| 2018 | 37 |
| 2017 | 34 |
| 2016 | 24 |
| 2015 | 35 |
| 2014 | 37 |
| 2013 | 34 |
| 2012 | 31 |
| 2011 | 44 |
| 2010 | 37 |

Situação cadastral observada na coleta atual, incluindo companhias históricas:

| Situação | Companhias |
| --- | --- |
| ATIVO | 656 |
| CANCELADA | 533 |
| Não informado | 23 |
| SUSPENSO(A) - DECISÃO ADM | 7 |

## Ranking principal

| Posição | Companhia | Referência | FCF (R$) | Valor de mercado (R$) | Yield (%) |
| --- | --- | --- | --- | --- | --- |
| 1 | PETROLEO BRASILEIRO S.A. PETROBRAS | 2025-12-31 | 91.619.000.000,00 | 410.254.648.612,52 | 22,332227 |

Preços referem-se ao fechamento do balanço, não ao dia da coleta. O exemplo é retrospectivo, com data efetiva do preço identificada por evidência composta e descrita na memória.

## Reapresentações de referências anteriores

| Companhia | Referência selecionada | Recebimento | Documento | Seleção ambígua |
| --- | --- | --- | --- | --- |
| BIOMM S.A. | 2024-12-31 | 2026-04-17 | 156277 | não |
| BCO INDUSVAL S.A. | 2018-12-31 | 2020-04-17 | 92427 | não |
| AUTOMETAL S.A. | 2012-12-31 | 2014-06-25 | 39483 | não |
| SOLAR BEBIDAS S.A. | 2023-12-31 | 2026-03-31 | 155871 | sim |

A BIOMM fornece um caso real de entrega posterior relativa a exercício anterior: referência 2025 recebida em 25/03/2026 e reapresentação 2024 recebida em 17/04/2026. O teste confere ambos os índices e seleciona o documento 156277 de 2024, versão 2.

## Histórico separado executado no navegador

Execução `20261113T115634_64ce25d2`; corte `2026-03-12`; exercício `2025`: **289 companhias = 1 calculada(s) + 288 pendente(s)**; 84 com FCF disponível. O ponteiro atual foi preservado.

A Energisa ilustra a indisponibilidade de conteúdo histórico: o índice conserva a versão 1 recebida em 12/03/2026, mas a DFC e o capital no ZIP atual contêm versão 3. A seleção histórica não utiliza os valores de versão 3 para preencher versão 1. Esse cenário não é um backtest.

## Limitações materiais

- O catálogo aberto não certifica a captura de toda reapresentação recente de exercícios antigos fora da política de atualização da CVM. RAD/Download Múltiplo ainda não foram integrados e reconciliados.
- A coleta de cotações B3 não foi automatizada. A ampliação do mercado depende de fontes autorizadas e de revisão de classes, escalas e eventos.
- A classificação textual de CAPEX é conservadora e exige revisões documentais em várias companhias; não é uma classificação contábil universal.
- CSVs de capital podem perder precisão ou não separar PNA/PNB; o sistema não inventa divisões ou escalas.
- A medida FCO menos CAPEX e setores financeiros/holdings possuem limitações de comparabilidade. Preços e referências de balanço podem diferir entre companhias.
- Não foram executados backtest, estudo de retorno, avaliação com usuários, integração autenticada com RAD nem testes de produção.

A relação completa das companhias e suas memórias permanece em `data/runs/<id>/results.json`, no JSON da API e no CSV em [evidencias/universo_exportado.csv](evidencias/universo_exportado.csv). As fontes estão em [FONTES.md](FONTES.md).
