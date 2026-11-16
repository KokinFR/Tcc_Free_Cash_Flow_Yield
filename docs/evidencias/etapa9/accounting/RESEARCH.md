# Revisão documental contábil da etapa 9

Pesquisa de 15/11/2026. Baseline consultado: retrospectivo `20261115T012614_c081c348` e último fechamento `20261115T012742_2ccf3310`. Este diretório contém fontes, propostas e replay contábil isolado. O registro ativo e os novos cenários são feitos pelo processamento principal; uma proposta aqui não é um yield publicado.

A revisão externa da Smart Fit revelou que a preservação aritmética dos componentes não demonstra que todas as decisões econômicas estavam certas. Este trabalho não certifica as 72 decisões contábeis: investiga os objetos e documentos discriminados abaixo. O caso Smart Fit e o motor de componentes são tratados na correção principal.

## São Martinho: caixa e natureza esclarecidos por fontes já preservadas

CNPJ **51466860000156**, DFP **157941 v1**, referência **31/03/2026**, DFC consolidada do período **01/04/2025–31/03/2026**. A [anual publicada pelo RI](https://ri.saomartinho.com.br/Download.aspx?Arquivo=paPTq6vp7Lk6GQe4qrmPbA==), preservada na etapa 7, tem SHA-256 `4d8e471fc077b387fb8cea7e75df5a74f34089d44675d3703575a4895b7dbc93`. A DFC física 13 concilia o FCO e as linhas CVM usadas. Ela é fonte complementar vinculada à DFP escolhida; o numerador não passa a ser trimestral, gerencial ou de outro exercício.

A conta **6.02.03**, −**1.411.892 MIL**, é um desembolso de caixa declarado separadamente no fluxo anual. A nota 7, física 28, relaciona os tratos culturais à produtividade e vida útil da lavoura imobilizada. Essa prova resolve a natureza do pagamento. Não é necessário substituir o caixa por adições patrimoniais, nem exigir que o rollforward por competência seja idêntico ao pagamento. Não se aplica uma regra genérica a qualquer gasto de cultivo.

A conta **6.02.09**, −**175.966 MIL**, permite abertura exata do preço de caixa:

| Componente | MIL reais | Tratamento na medida principal | Prova |
| --- | ---: | --- | --- |
| Cana em pé adquirida da Nova Egito | 67.864 | Fora do CAPEX de longo prazo; desembolso continua exposto | Balanço físico 9: ativo biológico no circulante; nota 7, físicos 28/30: produto agrícola para colheita, distinto da planta portadora, e valor da aquisição |
| Lavoura / planta portadora | 94.655 | Incluído | Nota 11, físico 40: aquisição da Nova Egito no imobilizado |
| Direitos contratuais de parceria agrícola e fornecimento de cana | 13.447 | Incluído | Nota 12, físico 42: direitos com vida útil definida adquiridos da Nova Egito |
| Total da rubrica | **175.966** | **108.102** de CAPEX identificado | DFC consolidada, físico 13; a soma não usa rateio ou resíduo |

A nota 1, físicos 16–17, apresenta aquisição de ativos. Os **155.061 MIL** de novos contratos de direito de uso, com passivo de parceria agrícola correspondente, têm vencimentos futuros explicitados na nota 13, físico 44. Não são adicionados ao caixa de 175.966 MIL nem ao CAPEX.

O agregado original permanece intacto. A política de componentes identifica separadamente o desembolso por produto agrícola corrente e os ativos de longo prazo. Não se chama a cana em pé de planta portadora. As linhas de plantio/tratos, imobilizado/intangível e aquisição Nova Egito estão separadas na própria DFC. A identificação patrimonial serve para abrir a natureza da última linha; não se soma novamente o rollforward patrimonial.

Memória proposta, em reais: **FCO 3.224.879.000 − CAPEX (1.106.204.000 + 1.411.892.000 + 108.102.000) = FCF 598.681.000**. A conciliação foi testada contra o CSV CVM original em [smto_breakdown_validation.json](smto_breakdown_validation.json). O [replay isolado](documented_replay.json) conserva o documento, período e os hashes; os resultados oficiais posteriores devem ser consultados na documentação principal.

Uma releitura também corrige o cálculo auxiliar anteriormente descrito como adições patrimoniais ajustadas de 1.438.548 MIL e diferença de 26.656 MIL. Os valores visíveis no RI, físicos 30/40, são `962.779 + 618.328 − 67.864 − 94.655 = 1.418.588 MIL`, diferença de **6.696 MIL** contra a linha de caixa. Nenhuma dessas diferenças é incorporada como ajuste. O pagamento declarado continua sendo 1.411.892 MIL.

### Coerência com Jalles

A referência da Jalles continua sendo DFP **159112 v1**, **31/03/2026**. Na [anual oficial preservada](https://d169uzu5o4xu1k.cloudfront.net/7b06dc18-6b82-48a9-9389-7996b9988cc7/2026/77c43cb8-1934-4497-8a5a-ce99b6f67863.pdf), SHA-256 `36c33e2088c08768e4a5dd4ff6993fbeb93e21a94c7c26712eccf81d34c38632`, os **314.660 MIL** são lavouras dentro do imobilizado, nota 9, físico 99. A nota 26, físico 155, retira explicitamente o plantio da outra rubrica: `658.120 − 2.953 − 314.660 = 340.507 MIL`. Não se trata da compra de produto agrícola circulante. A distinção de natureza permite preservar a revisão da Jalles sem estendê-la à cana em pé da Nova Egito. Não foi encontrado erro que justifique alterar seu valor anterior.

## TIM: a composição de Outros continua necessária

CNPJ **02421421000111**, DFP **154688 v1**, anual **31/12/2025**, DFC individual. FCO **13.440.069.000**, aquisições de imobilizado/intangível identificadas **4.541.495.000**. A linha **6.02.04**, **+35.095 MIL**, continua sem abertura suficiente para excluir todos os possíveis pagamentos operacionais ou compensações que contenha.

Foram relidos o [6-K das demonstrações](https://www.sec.gov/Archives/edgar/data/1826168/000129281426000307/timbfs4q25_6k.htm) e o [20-F de 2025](https://www.sec.gov/Archives/edgar/data/1826168/000129281426001915/timbform20f_2025.htm), preservados na etapa 7. As novas coletas do [release anual](https://www.sec.gov/Archives/edgar/data/1826168/000129281426000299/timbpr4q25_6k.htm) e do [guia oficial de modelagem](https://ri.tim.com.br/informacoes-ao-mercado/guia-de-modelagem/) estão em [tim_followup_sources.json](tim_followup_sources.json). O guia explica CAPEX e diferenças entre competência, caixa e arrendamentos, mas não vincula os 35.095 MIL a componentes específicos. O release não substitui essa abertura.

Foi examinada a hipótese de recebimentos de arrendamento: `240.387 + 28.955 − 234.246 = 35.096 MIL`. A diferença de **1 MIL = R$ 1.000**, além da possibilidade de outros movimentos, impede usar essa igualdade aproximada como comprovação da conta Outros. Nenhuma tolerância ou valor residual foi aplicado. Falta nota/registro do emissor que decomponha a linha de 35.095 MIL e seus sinais brutos. Não houve contato com terceiros.

## Alcance nas demais ocorrências de arrendamento

As seis companhias abaixo, além da Smart Fit, têm sete rubricas de aquisição/adição com arrendamento apontadas na revisão externa. Banestes também tem baixa separada revisada por pertinência. As naturezas não foram equiparadas.

| Companhia / CNPJ | Documento e referência selecionados | Rubrica não zerada | Conclusão documental |
| --- | --- | --- | --- |
| Banestes / 28127603000178 | 158790 v2, 31/12/2025, consolidada | 6.02.11, aquisição de ativos de arrendamento −50.151 MIL | Coluna de direito de uso do arrendatário, separada dos bens próprios. A política IFRS 3(h.1), físicos 138–139, descreve ROU contra passivo; 3(h.2), físico 140, contabiliza a carteira do arrendador como ativo financeiro. Nota 15, físico 174, separa a coluna de contratos de aluguel. Exclusão mantida com prova própria, sem misturá-la ao imobilizado próprio. |
| São Paulo Turismo / 62002886000160 | 155795 v1, 31/12/2025, individual | 6.02.02, intangível imóvel arrendado −15 MIL | A nota 10, físico 36, identifica exatamente **15 MIL de software**, sem baixa, e distingue adição patrimonial de arrendamento de 51 MIL. O rótulo estruturado não corresponde à natureza dessa parcela. Inclusão documental de 15 MIL proposta. |
| RNI / 67010660000124 | 155472 v1, 31/12/2025, consolidada | 6.02.01, aquisição de imobilizado e arrendamento financeiro −118 MIL | Continua mista. A nota 9, físico 68, informa adições patrimoniais de 107 MIL; não prova a abertura do caixa de 118 MIL. Não se inventa parcela de leasing de 11 MIL por diferença. |
| Virgo / 08769451000108 | 145907 v1, 31/12/2024, consolidada | 6.02.03, adição em contratos de arrendamento −251 MIL | Notas 3.5/14, físicos 35/44: direito de uso de imóvel alugado da sede e passivo de aluguel. A DFC separa os 15 MIL de imobilizado próprio. Exclusão de ROU mantida com prova. O FCF anterior de 35.966.000 permanece. |
| Enauta / 11669021000110 | 134554 v1, 31/12/2023, consolidada | 6.02.09, adição de arrendamento −51.817 MIL | DFC completa física 50 remete à nota 15, Arrendamento — Direito de Uso, distinta dos pagamentos de imobilizado/ intangível (notas 13/14) e do passivo em financiamento. Notas 15, físicos 85–87, detalham ROU, políticas e passivo. Não é o agregado misto de imobilizado próprio da Smart Fit. Exclusão mantida por prova. |
| BV Leasing / 01858774000110 | 90807 v2, 31/12/2019, individual | 6.02.01, alienação +253.767 MIL; 6.02.02, aquisição −277.859 MIL | O emissor é **arrendador financeiro**. Na publicação anual própria, nota 7(c) reconcilia imobilizado de arrendamento à carteira de concessão de crédito; nota 11 abre contratos e valor presente. Fluxos da carteira financeira sob COSIF, distintos de compra para uso próprio e de passivo do arrendatário. As duas exclusões são mantidas. Falta comprovação de CAPEX próprio ou de zero declarado desse objeto; não se transforma ausência em zero. |

Fontes nativas CVM novas, bytes, URLs, hashes e membros PDF estão em [new_sources.json](new_sources.json); as páginas físicas estão em [page_index.json](page_index.json) e nos PNGs deste diretório. Para BV Leasing, o endpoint nativo devolveu HTML de indisponibilidade, não um documento válido; a [publicação anual do próprio emissor](https://s3.glbimg.com/v1/AUTH_63b422c2caee4269b8b34177e8876b93/valorri-uploads/bs/2020/8/H/s23TZ1TnSnIA8sTohyVQ/bv-leasing-arrendamento-mercantil-s.a..pdf) tem CNPJ, exercício, FCO e as duas rubricas coincidentes com a DFP. Seu SHA-256 é `9ef61fa15cdd0e98ff5f40926eeea8936b2190d61e9262a1de9a47b7ad67c29f`; fonte complementar, sem troca silenciosa da DFP. O download direto do RI Virgo sofreu falha DNS, enquanto seu pacote CVM completo foi obtido. O link de RI da SPTuris devolveu HTML; o pacote CVM completo supriu a prova. Os resultados de transporte continuam preservados e não são tratados como ausência do fato.

### Outras pendências resolvidas durante a revisão dessas companhias

- **Banestes:** cinco rótulos estruturados de instrumentos de dívida/patrimônio são abertos como aquisição, alienação e resgate de **ativos financeiros** na DFC IFRS completa, física 125. A exclusão documental resolve a classificação, sem usar sinal positivo como critério. CAPEX próprio continua **204.770.000** e FCO **−87.486.000**; FCF proposto **−292.256.000**, mantido negativo.
- **RNI:** 6.02.03, +4.248 MIL, é redução/distribuição de lucros de uma controlada em conjunto, identificada no rollforward da nota 8, físico 63. Essa pendência societária foi resolvida, mas a aquisição mista de 118 MIL continua pendente.
- **Enauta:** 6.02.06, −87.748 MIL, é adiantamento de caixa por direitos diretos de campos de petróleo e infraestrutura (Parque das Conchas e Uruguá/Tambaú), nota 28, físicos 111–112, e DFC física 50. Não é compra de ações de outra sociedade. A proposta inclui somente o caixa já pago, sem parcelas futuras, contingências ou depósito de plataforma realizado em janeiro de 2024. CAPEX proposto **1.420.325.000**, FCO **476.628.000**, FCF **−943.697.000**.
- **SPTuris:** a linha 6.02.01, −4.494 MIL, está como aquisição/baixa líquida na DFC completa; a nota de imobilizado não abre esse pagamento bruto. Permanece pendente apesar de o software de 15 MIL já ter sido esclarecido. Não se usa a adição patrimonial de 314 MIL nem as baixas de 160 MIL como substitutos automáticos.

## Propostas, validação e limites

O primeiro lote original foi preservado. O arquivo a registrar é [documented_account_reviews_v2.json](documented_account_reviews_v2.json), com localizadores adicionais que distinguem arrendatário de arrendador no Banestes; os fatos numéricos não foram alterados entre v1/v2. O segundo lote é [lease_scope_account_reviews.json](lease_scope_account_reviews.json). São **16 decisões de rubrica em sete companhias**, cada uma vinculada a CNPJ, documento, versão, exercício, demonstração, descrição, valor, escala, moeda, fonte e validade. TIM não recebeu decisão artificial.

O comando `python scripts/validate_accounting9_documentation.py` reavalia os CSVs originais selecionados e verifica hashes físicos. Ele só testa a camada contábil das oito companhias deste trabalho. Suas fixtures e hashes de ZIP CVM estão em [annual_inputs](annual_inputs) e [documented_replay.json](documented_replay.json). O registro ativo, a composição com capital, a contagem de yields e a validação no navegador pertencem à execução integrada principal. Igualdades aritméticas e contagem de testes não substituem a revisão de natureza demonstrada acima.

## Conferência adicional de FCO, coluna e base contábil

A leitura direta das páginas primárias foi confrontada com as rubricas CVM selecionadas em [primary_scope_verification.json](primary_scope_verification.json), reproduzível por `python scripts/check_primary_scope_accounting9.py`. Os valores esperados desse arquivo foram transcritos das páginas indicadas, e não copiados do replay como prova de si mesmos.

| Companhia | Coluna e base efetivamente usadas | FCO impresso na página primária, MIL | Aquisições de caixa pertinentes, MIL |
| --- | --- | ---: | --- |
| Banestes | Consolidado anual 2025 em IFRS, na própria DFP 158790 v2 | −87.486 | PPE próprio 101.994; intangível 102.776; ROU 50.151 e baixa ROU 2.712 em linhas separadas |
| São Martinho | Consolidado anual encerrado em 31/03/2026, CPC/BRGAAP e IFRS | 3.224.879 | PPE/intangível 1.106.204; plantio/tratos 1.411.892; Nova Egito 175.966, com abertura própria |
| Enauta | Consolidado anual de 2023, IFRS e BRGAAP/CPC | 476.628 | PPE 1.332.577; intangível zero declarado; adiantamento dos projetos 87.748; ROU 51.817 em linha distinta |

**Banestes:** a DFC estruturada dos físicos 22–23 não foi combinada com o FCO individual BRGAAP. Ela reproduz a DFC consolidada IFRS dos físicos 125–126, incluindo FCO −87.486, investimento 2.041.299, financiamento −235.778 e saldos inicial/final de caixa 4.394.363/6.112.398 MIL. O balanço estruturado físico 17 e o IFRS físico 121 corroboram ativo total 39.684.811, PPE com ROU 219.409 e intangível 404.959 MIL. A nota 2(a)/(b), físico 127, declara expressamente IFRS consolidado, moeda real e apresentação em milhares. A nota 15 abre bens de uso próprio e ROU; notas 3(h.1)/(h.2) distinguem arrendatário e arrendador. As duas aquisições de caixa incluídas têm baixas/receitas separadas, sem compensação na soma do CAPEX.

Existe diferença de 1 MIL entre o saldo de ROU do balanço estruturado (130.619) e a coluna da nota 15 (130.618); e adições patrimoniais não são iguais aos pagamentos. Essas diferenças foram registradas no artefato e não corrigidas por resíduo, não substituem a DFC e não recebem tolerância no cálculo. FCO e os componentes de **caixa efetivamente utilizados** coincidem exatamente nas duas apresentações do mesmo pacote.

**São Martinho:** a DFC física 13 imprime a coluna Consolidado/2026. Foram rejeitados os outros escopos: o FCO da controladora é 3.037.568 e o FCO consolidado comparativo de 2025 é 2.689.537 MIL. A compra de PPE/intangível da controladora, 1.065.082, tampouco foi usada em lugar dos 1.106.204 MIL consolidados. A nota 2.1 no físico 17 explicita as bases contábeis. A revisão conserva o FCO de 3.224.879 MIL da DFP e abre a natureza dos pagamentos pelo documento do mesmo exercício.

**Enauta:** na DFC completa física 50 a coluna Consolidado/2023 contém FCO 476.628 MIL e os pagamentos acima. O FCO individual é −20.135 MIL e o comparativo consolidado de 2022 é 1.450.365 MIL; nenhum deles foi utilizado. A nota 2.1, físico 54, comprova IFRS/BRGAAP/CPC; a nota 2.3 declara a apresentação em reais. O cabeçalho da DFC define milhares de reais. O adiantamento de 87.748 MIL é uma saída da própria DFC, cuja natureza é aberta pela nota 28; não é uma adição contábil tratada como caixa.

Esta conferência corrobora os componentes e as classificações documentadas dessas três companhias. Não amplia a conclusão para todas as demonstrações do projeto nem afirma comparabilidade econômica de bancos com empresas industriais.
