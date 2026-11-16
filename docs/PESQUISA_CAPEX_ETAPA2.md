# Pesquisa documental de CAPEX e mercado - etapa 2

Consulta em 13/11/2026. Este parecer usa documentos da CVM e dos RIs das próprias companhias. Não altera código nem configurações. As decisões são específicas da companhia, documento, demonstração e exercício; não constituem regra universal para um código de conta.

## 1. Fontes preservadas e localização

As páginas abaixo usam contagem física do PDF começando em 1. Quando a paginação impressa difere, as duas são informadas. Os PDFs, textos extraídos, recortes CSV da CVM e imagens das páginas relevantes estão em [evidencias/etapa2](evidencias/etapa2/). O arquivo `manifesto_fontes.json` registra fontes, tamanho e SHA-256 dos arquivos preservados.

| Ref. | Fonte primária | Cópia local e páginas relevantes |
| --- | --- | --- |
| W1 | [DFP WEG 2025 v1, RI](https://api.mziq.com/mzfilemanager/v2/d/50c1bd3e-8ac6-42d9-884f-b9d69f690602/04c048b4-e203-06a7-4f36-7c894db628dd?origin=2) | [PDF](evidencias/etapa2/weg_dfp2025_ri.pdf). Capital: PDF 3 / impressa 1. DFC consolidada: PDF 21-22 / impressas 19-20. Mercado: PDF 32 / impressa 30. |
| W2 | [Demonstrações financeiras WEG 2025, RI](https://api.mziq.com/mzfilemanager/v2/d/50c1bd3e-8ac6-42d9-884f-b9d69f690602/82dc7059-c26b-2e2d-c09b-278dde76456a?origin=2) | [PDF](evidencias/etapa2/weg_df2025_notas_ri.pdf). DFC: 18. Nota 12: 36-37. Nota 13: 38. Nota 19: 44. Mercado: 8. A paginação física coincide com a impressa. |
| V1 | [Demonstrações financeiras Vale 2025 BRGAAP, RI](https://api.mziq.com/mzfilemanager/v2/d/53207d1c-63b4-48f1-96b7-19869fae19fe/a07481cc-5a25-5356-cffa-99bdb817cb90?origin=2) | [PDF](evidencias/etapa2/vale_df2025_brgaap_ri.pdf). DFC consolidada/individual: 5. Nota 26(a): 72. Nota 29(a-b): 81. Nota 29(c): 82. A paginação física coincide com a impressa. |
| V2 | [Composição acionária Vale em 30/12/2025, RI](https://vale.com/documents/44618/454961/December_Shareholder%2BStructure_p.pdf/a9fc39ad-229a-3ad1-ea78-ba36e2bf22c2?download=false&t=1768586150002&version=2.0) | [PDF de uma página](evidencias/etapa2/vale_composicao_20251230.pdf). Contagens totais e tesouraria. |
| V3 | [Relatório Anual Vale 2025, RI](https://vale.com/documents/d/guest/relatorio-anual-2025_14042026) | [PDF](evidencias/etapa2/vale_ra2025.pdf). Página 10, seções 1.5.2 e 1.6: classes e preço de fechamento em reais. |
| V4 | [Relatório da Administração Vale 2025, RI](https://api.mziq.com/mzfilemanager/v2/d/53207d1c-63b4-48f1-96b7-19869fae19fe/f25423e3-58fc-2f94-0c5c-2e8300cd0802?origin=2) | [PDF](evidencias/etapa2/vale_ra_administracao2025_ri.pdf). Página 12: capital e critério de valor de mercado. |
| C1 | [ZIP oficial CVM DFP 2025](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_2025.zip) | Recortes locais `dfp_cia_aberta_2025.csv`, `dfp_cia_aberta_DFC_MI_con_2025.csv` e `dfp_cia_aberta_composicao_capital_2025.csv`, apenas Vale/WEG, preservando colunas. Extraídos do ZIP já coletado pelo projeto. |
| C2 | [Consulta CVM do documento Vale 155313](https://www.rad.cvm.gov.br/ENET/frmGerenciaPaginaFRE.aspx?CodigoTipoInstituicao=1&NumeroSequencialDocumento=155313) | [Transcrição dos metadados consultados](evidencias/etapa2/vale_dfp2025_v2_cvm_consulta.md). A tentativa de download binário expirou. O HTML obtido diretamente por requests veio com formulário vazio, portanto não comprova sozinho os metadados. |
| B1 | [B3: publicação de 30/12/2025 identificando o último pregão do ano](https://borainvestir.b3.com.br/noticias/mercado/mercados-hoje-caged-e-ata-do-fed-estao-no-radar-dos-investidores-no-ultimo-pregao-do-ano/) | Cópia já existente no projeto: `docs/evidencias/b3_ultimo_pregao_2025.html`. |

V1 foi localizado por meio do [site oficial Vale, seção de demonstrações](https://ri-vale.mz-sites.com/informacoes-para-o-mercado/demonstracoes-financeiras/). Preservaram-se o HTML, o script público que carrega o catálogo e a resposta JSON do catálogo (`vale_df_catalogo.json`). O registro de V1 informa referência 31/12/2025, categoria de demonstrações financeiras, idioma pt_BR e publicação em 12/02/2026. Esse catálogo é evidência de descoberta, não uma API pública cuja estabilidade esteja garantida.

## 2. WEG: revisão concluída do CAPEX

Identidade no índice C1: CNPJ `84.429.695/0001-11`, CVM `005410`, referência `2025-12-31`, versão `1`, documento `154872`, recebido em `2026-02-25`. O cabeçalho de W1 confirma companhia, referência e versão. O período é 01/01/2025 a 31/12/2025 e a DFC consolidada está em milhares de reais. [Índice e contas CVM](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_2025.zip), [W1, PDF 21-22](https://api.mziq.com/mzfilemanager/v2/d/50c1bd3e-8ac6-42d9-884f-b9d69f690602/04c048b4-e203-06a7-4f36-7c894db628dd?origin=2#page=21).

| Conta DFC_MI_con | Valor em R$ mil | Decisão para CAPEX | Fundamentação documental |
| --- | ---: | --- | --- |
| 6.02.02 Imobilizado | -2.563.450 | `include` | W2, p. 18, identifica aquisição de imobilizado. A nota 12(a), p. 36, concilia aquisições de 2.563.450 e separa negócios adquiridos, transferências, baixas, depreciação e câmbio. |
| 6.02.03 Intangível | -127.871 | `include` | W2, p. 18, identifica aquisição de intangível. A nota 13(a), p. 38, concilia adições de 127.871 separadas dos ativos incorporados por negócios adquiridos. |
| 6.02.04 Venda de imobilizado e intangível | +49.783 | `exclude` | Recebimento por alienação, separado dos desembolsos na DFC. Não abater do CAPEX bruto nesta definição. |
| 6.02.09 Combinação de negócios, líquida de caixa | -200.575 | `exclude` | Aquisição de empresas está apresentada separadamente das aquisições de ativos na DFC. O projeto usa CAPEX direto em ativos operacionais, excluindo combinações de negócios. |
| 6.02.11 Aplicações financeiras mantidas até o vencimento | -75.379 | `exclude` | A DFC W2, p. 18, separa aplicações financeiras das aquisições de imobilizado/intangível. |
| 6.02.12 Resgate de aplicações | +6.682 | `exclude` | Retorno de investimento financeiro, separado na DFC. |

Os valores e a correspondência entre as descrições abreviadas da DFP e as descrições explícitas das demonstrações publicadas coincidem. Isso resolve a ambiguidade dos títulos abreviados sem inferir sua natureza pela posição do código. [W2, p. 18 e notas 12-13](https://api.mziq.com/mzfilemanager/v2/d/50c1bd3e-8ac6-42d9-884f-b9d69f690602/82dc7059-c26b-2e2d-c09b-278dde76456a?origin=2#page=18).

```text
FCO líquido consolidado = 6.451.033 x 1.000 = R$ 6.451.033.000
CAPEX bruto = (2.563.450 + 127.871) x 1.000 = R$ 2.691.321.000
FCF simplificado = R$ 3.759.712.000
```

Não somar o total 6.02 com seus descendentes. O CAPEX de caixa é obtido da DFC; as notas confirmam a natureza e a conciliação. Não substituir a DFC por variação do saldo contábil líquido do imobilizado.

## 3. WEG: capital, preço e exemplo retrospectivo completo

W1, PDF 3 / impressa 1, identifica expressamente a quantidade de ações em **unidades**: 4.197.317.998 ON, zero PN e 1.622.025 ON em tesouraria em 31/12/2025. A nota 19(a), W2 p. 44, confirma que o total emitido inclui a tesouraria e que o aumento de capital de abril/2025 ocorreu por incorporação de reservas, sem aumento do número de ações. A nota 19(d) confirma a quantidade em tesouraria. Logo, `capital_scale = 1` está comprovado diretamente, e não inferido pela magnitude. [W1, capital](https://api.mziq.com/mzfilemanager/v2/d/50c1bd3e-8ac6-42d9-884f-b9d69f690602/04c048b4-e203-06a7-4f36-7c894db628dd?origin=2#page=3), [W2, nota 19](https://api.mziq.com/mzfilemanager/v2/d/50c1bd3e-8ac6-42d9-884f-b9d69f690602/82dc7059-c26b-2e2d-c09b-278dde76456a?origin=2#page=44).

W2 p. 8, tabela 3, identifica WEGE3 como ação ordinária e informa cotação de R$ 48,51 ao fim do último dia de negociação de 2025. A mesma tabela consta em W1 PDF 32 / impressa 30. Associar essa cotação a 30/12/2025 é inferência composta com o calendário B1, não conferência com COTAHIST. O RI apresenta o número como cotação de encerramento, e não como série histórica ajustada; a frase que antecede a tabela também menciona dividendos e JCP ao tratar do desempenho. Assim, `adjusted=false` corresponde ao uso do preço final publicado, com essa interpretação explicitada, sem afirmar que houve auditoria independente da metodologia de ajuste da tabela. [W2, mercado](https://api.mziq.com/mzfilemanager/v2/d/50c1bd3e-8ac6-42d9-884f-b9d69f690602/82dc7059-c26b-2e2d-c09b-278dde76456a?origin=2#page=8), [B3, último pregão](https://borainvestir.b3.com.br/noticias/mercado/mercados-hoje-caged-e-ata-do-fed-estao-no-radar-dos-investidores-no-ultimo-pregao-do-ano/).

```text
Ações ON excluída tesouraria = 4.197.317.998 - 1.622.025 = 4.195.695.973
Valor de mercado = 4.195.695.973 x R$ 48,51 = R$ 203.533.211.650,23
FCF Yield retrospectivo = 100 x 3.759.712.000 / 203.533.211.650,23
                       = 1,8472228535%, aproximadamente 1,85%
```

O valor de mercado próprio difere do valor arredondado de R$ 203,6 bilhões do RI porque aqui se exclui tesouraria. O produto do total emitido pelo mesmo preço é R$ 203.611.896.082,98, compatível com a tabela arredondada. A comparação reforça a consistência aritmética, sem demonstrar por si só a política completa de preços do provedor.

O exemplo utiliza posição societária de 31/12/2025 e cotação final do exercício do pregão anterior. Não foi auditado todo o livro diário de eventos entre 30 e 31/12/2025; a nota 19 documenta a posição de fechamento e a natureza dos eventos anuais. A DFP só foi recebida em fevereiro/2026. O exemplo é retrospectivo e não simula um sinal que estivesse disponível no pregão de dezembro/2025.

## 4. Vale: decisões de CAPEX e separação de Samarco

Identidade no índice C1: CNPJ `33.592.510/0001-54`, CVM `004170`, referência `2025-12-31`, versão `2`, documento `155313`, recebido em `2026-03-12`. A versão 1 é o documento 154745, recebido em 12/02/2026. As contas no ZIP consultado correspondem à v2. [CVM, índice e DFC](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_2025.zip).

A consulta oficial C2 identifica envio da v2 em 12/03/2026 às 18:51:57 e informa como motivo alterações no Relatório da Administração: número de terceiros na p. 17 e valor de mercado/nota do gráfico acionário na p. 12. A consulta não anuncia alteração da DFC. V1 é uma publicação do RI com data de fevereiro/2026 no catálogo. Os montantes da DFC V1 conciliam com a v2 no ZIP após converter milhões para milhares; não se declara que o PDF de V1 é o arquivo binário do documento 155313. A recuperação do binário da v2 não foi concluída. [CVM, documento 155313](https://www.rad.cvm.gov.br/ENET/frmGerenciaPaginaFRE.aspx?CodigoTipoInstituicao=1&NumeroSequencialDocumento=155313), [V1, DFC p. 5](https://api.mziq.com/mzfilemanager/v2/d/53207d1c-63b4-48f1-96b7-19869fae19fe/a07481cc-5a25-5356-cffa-99bdb817cb90?origin=2#page=5).

| Conta DFC_MI_con v2 | R$ mil no CSV | R$ milhões em V1 p. 5 | Decisão proposta |
| --- | ---: | ---: | --- |
| 6.02.01 Investimentos a curto prazo | +1.865.000 | +1.865 | `exclude`: aplicações financeiras líquidas, identificadas separadamente na DFC. |
| 6.02.05 Adições ao imobilizado | -33.390.000 | -33.390 | `include`: a DFC publicada esclarece que a rubrica abrange investimento em imobilizado **e intangível**. Não acrescentar um segundo intangível estimado. |
| 6.02.07 Alienação de investimentos, líquida | +4.674.000 | +4.674 | `exclude`: recebimentos líquidos de alienação/aquisição de participações, separados do investimento direto em ativos. |
| 6.02.08 Dividendos/JCP recebidos | +1.719.000 | +1.719 | `exclude`: remuneração de participações. |
| 6.02.10 Outras atividades de investimentos | -605.000 | -605 | `exclude` **por escopo restrito**: a DFC apresenta esse agregado separadamente do investimento identificado em imobilizado/intangível. Não foi localizada abertura dos seus componentes em nota específica. |
| 6.02.13 Pagamentos relacionados a Samarco | -12.726.000 | -12.726 | `exclude` do CAPEX direto em ativos e conservar como fluxo separado de reparação. A nota 26(a), p. 72, concilia o montante como desembolso da provisão ligada ao rompimento. |

As decisões de exclusão não significam que os desembolsos deixaram de existir. Em particular, a DFC classifica Samarco em investimento; o presente indicador simplificado exclui esse pagamento de sua definição de CAPEX. A nota 26 descreve obrigações de mitigação, reparação e compensação assumidas no contexto de uma joint venture. Não representa aquisição de 12.726 milhões em ativos da operação consolidada da Vale. [V1, DFC e nota 26(a)](https://api.mziq.com/mzfilemanager/v2/d/53207d1c-63b4-48f1-96b7-19869fae19fe/a07481cc-5a25-5356-cffa-99bdb817cb90?origin=2#page=72).

Para a conta 6.02.10, a conclusão tem limite: a fonte comprova a apresentação separada, mas não permite afirmar quais operações compõem os R$ 605 milhões. A exclusão é defensável para a política explicitamente restrita ao fluxo identificado de imobilizado/intangível. Se o sistema exigir comprovação da natureza de cada componente para afirmar integralidade econômica do CAPEX, manter essa conta pendente até obter abertura do RI. Não apresentar uma revisão documental completa dos componentes.

```text
FCO líquido consolidado = 48.765 milhões = R$ 48.765.000.000
CAPEX identificado = 33.390 milhões = R$ 33.390.000.000
FCF simplificado = R$ 15.375.000.000
Desembolso Samarco separado = R$ 12.726.000.000
FCF após também deduzir Samarco, em cenário separado = R$ 2.649.000.000
```

O último valor é um cenário adicional, não o mesmo indicador do projeto. Arrendamentos e outros pagamentos de financiamento também não são acrescentados automaticamente ao CAPEX.

## 5. Vale: precisão das ações e impedimentos para um yield total

O CSV de capital C1 contém ON `4539007`, PN `0` e ON em tesouraria `270228`. Esse registro não preserva as contagens exatas. A nota 29(a), V1 p. 81, fornece a abertura em unidades; V2 confirma os totais e a tesouraria em 30/12/2025. [CVM, capital](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_2025.zip), [V1, nota 29](https://api.mziq.com/mzfilemanager/v2/d/53207d1c-63b4-48f1-96b7-19869fae19fe/a07481cc-5a25-5356-cffa-99bdb817cb90?origin=2#page=81), [V2, posição de 30/12](https://vale.com/documents/44618/454961/December_Shareholder%2BStructure_p.pdf/a9fc39ad-229a-3ad1-ea78-ba36e2bf22c2?download=false&t=1768586150002&version=2.0).

| Item | Contagem exata documentada |
| --- | ---: |
| Ordinárias emitidas | 4.539.007.568 |
| Golden shares preferenciais especiais | 12 |
| Capital total, somadas as classes | 4.539.007.580 |
| ON em tesouraria | 270.227.427 |
| ON excluída tesouraria | 4.268.780.141 |
| Total excluída tesouraria, incluindo golden shares | 4.268.780.153 |

Multiplicar o ON bruto do CSV por 1.000 produz 4.539.007.000, diferença de 568 ON para a nota; a tesouraria escalada seria 270.228.000, diferença de 573. A quantidade líquida escalada do CSV seria 4.268.779.000, diferença de 1.141 ON. Portanto, `capital_scale=1000` sozinho não recupera o capital exato. O CSV também não mantém a classe especial de 12 ações. Não substituir o registro bruto silenciosamente: guardar fonte original, escala/precisão e eventual substituição exata por classe. A designação literal da unidade do quadro de capital da DFP binária v2 ainda não foi conferida; a perda de precisão é comprovada pela conciliação entre as fontes primárias.

V1 p. 81 informa ausência de cancelamentos em 2025; p. 82 informa ausência de recompras em 2025. V2 e V1 conciliam exatamente as quantidades agregadas de 30 e 31/12. V3 p. 10 confirma ON negociadas como VALE3, ADS na razão de 1 ON e 12 ações preferenciais de classe especial. A tabela de mercado informa fechamento de **R$ 71,96** para VALE3 em 2025. A data de 30/12 decorre de B1 combinado com o fechamento anual; não houve leitura de COTAHIST. [V1, notas 29(a-c)](https://api.mziq.com/mzfilemanager/v2/d/53207d1c-63b4-48f1-96b7-19869fae19fe/a07481cc-5a25-5356-cffa-99bdb817cb90?origin=2#page=81), [V3, p. 10](https://vale.com/documents/d/guest/relatorio-anual-2025_14042026#page=10), [B3](https://borainvestir.b3.com.br/noticias/mercado/mercados-hoje-caged-e-ata-do-fed-estao-no-radar-dos-investidores-no-ultimo-pregao-do-ano/).

```text
Valor de mercado apenas das ON = 4.268.780.141 x 71,96
                              = R$ 307.181.418.946,36
```

Não há preço independente das 12 golden shares nas fontes consultadas. Não atribuir preço zero nem preço VALE3 por conveniência. Se a política exige preço de todas as classes para um valor total, o yield total da Vale continua **pendente**. Um valor calculado apenas sobre ON deve ser apresentado com esse escopo ou como estimativa aprovada pela metodologia. Os ADRs representam as mesmas ON e não devem ser somados novamente.

V3 p. 10 e V4 p. 12 divulgam valor de mercado arredondado de aproximadamente R$ 307,7 bilhões. Esse total não reconcilia exatamente com 71,96 vezes as ON excluída tesouraria da nota 29; a diferença é aproximadamente R$ 518,6 milhões e excede o arredondamento a uma casa de bilhão. Não copiar o valor de mercado divulgado como se fosse a memória aritmética acima. A consulta da reapresentação justamente informa ajuste de valor de mercado no RA. Essa divergência permanece documentada, sem correção inventada.

## 6. Material pronto para configurar e limites

O arquivo [decisoes_capex_propostas.json](evidencias/etapa2/decisoes_capex_propostas.json) contém propostas no formato de revisão por documento/conta. O arquivo [mercado_weg_proposto.json](evidencias/etapa2/mercado_weg_proposto.json) contém a evidência WEG preparada para o formato atual de configuração. Eles são anexos do parecer, não alterações de `config/`.

WEG possui evidência suficiente para uma segunda memória retrospectiva completa ao lado da Petrobras já documentada no projeto. Vale possui CAPEX identificado e fontes exatas de capital, mas exige tratamento explícito da precisão do CSV e da classe especial para publicar um yield total. A exclusão de 6.02.10 precisa carregar seu limite de escopo. O binário CVM v2 não foi recuperado; as rubricas monetárias foram conciliadas entre o CSV v2 e as demonstrações anuais publicadas pelo RI.

Todas as contas monetárias principais são posteriores ao último pregão de 2025 quanto à sua divulgação. Não usar os exemplos como evidência de uma estratégia disponível em tempo real em 30/12/2025.
