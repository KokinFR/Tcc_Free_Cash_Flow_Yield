# Conciliação de capital e eventos — etapa9

Base retrospectiva preservada: `20261115T012614_c081c348`; último fechamento preservado: `20261115T012742_2ccf3310`. Este dossiê é pesquisa e proposta para registro central; não contém processamento de produção nem afirma novos yields.

A base traz 503 FCFs, 74 capitalizações e 72 yields. Dez companhias originais foram relidas em documentos anuais completos; nove candidatas contábeis adicionais foram investigadas. Romi, Dohler e Mundial são tratadas separadamente em `../coverage/`.

## Propostas e contraprovas entregues

- `temporal_original_proposals.json`: AZTE e Lupatech, cada umaON/30–31/12. A revisão independente do numeradorAZTE continua necessária.
- `temporal_ready_proposals.json`: QualicorpON, ValidON eComgásON/PN.
- `temporal_additional_proposals.json`: MetalfrioON eCEEE-DON/PN. Boletim primárioMetalfrio comprova subscrição e pagamento anteriores ao corte.
- `pgmn_price_quantity_proposal.json`: revisão especialPGMN sobre ações já emitidas versus direitos/recibos; não equivale a aprovação metodológica irrestrita.
- `quantity_counterevidence.json` e `new_quantity_counterevidence.json`: oito pontos exatos para seteCNPJs, conservando fontes simultâneas e conflitos. Nenhum override que apague contraprova.

As simulações `temporal_simulation.json` e `additional_simulation.json` validam o formato, os hashes físicos e a aritmética do mercado sem gravar ativos; o responsável central decide a suficiência documental e executa os cenários. Não se trata de teste de produção nem meta de yields.

## Regra aplicada

Uma representação anual completa pode resolver o intervalo real quando DMPL, notas, quadro em unidades e atos contemporâneos cobrem emitidas e próprias. Zero declarado, saldo monetário igual, aprovação de programa e resposta vazia não bastam isoladamente. O escopo é cada classe e30–31/12/2025, sem exigir eventos de2026 que não alterem esse cálculo. Datas de aprovação, divulgação, pagamento e crédito permanecem distintas. Eventos de31/12 impedem usar automaticamente o estoquefinal com preço30/12.

Os preços históricos preservados usam fechamentoBRL de30/12/2025, sem dividendos ajustados, reconstrução à data de negociação e fatores de split individualizados no snapshot. São cotações históricas coletadas posteriormente, nunca cotações atuais. Valores binários do provedor não são arredondados para fabricar compatibilidade.

## Revisão individual

### ENERGISA S.A. — 00864214000106

DFP selecionada **155361 v3**, referência **2025-12-31**, exercício **2025**, demonstração `DFC_MI_con`. FCO baseR$ 6.065.954.000,00, CAPEX baseR$ 5.644.560.000,00, FCF baseR$ 421.394.000,00. Estes são componentes da execução de origem; revisão contábil/reexecução central pode justificar alteração.

Fonte anual física: [annual_00864214000106_202512.pdf](../../etapa5/historical/annual_00864214000106_202512.pdf); SHA256 `dd11937a7e93ca0023beb682dccb42de79b63e7972113e6ab73ee0787902964f`. [URL primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1490448&numSequencia=1015154&numVersao=3). É anualIPE complementar, associada por companhia/exercício, sem fingir ser o arquivo daDFP selecionada.

| Classe/ativo | Emitidas | Próprias | Líquidas | Posição | PreçoBRL | Pregão | Coleta |
|---|---:|---:|---:|---|---:|---|---|
| ON/ENGI3 | 975954372 | 829922 | 975124450 | 2025-12-31 | 12.350000381469727 | 2025-12-30 | 2026-11-15T03:02:34.857273+00:00 |
| PN/ENGI4 | 1542412758 | 3319688 | 1539093070 | 2025-12-31 | 8.680000305175781 | 2025-12-30 | 2026-11-15T03:02:35.432241+00:00 |

**Achado (specific_document_missing):** Nota27p152 reconcilia bonificação10%:887.231.247+88.723.125=975.954.372ON e1.402.193.416+140.219.342=1.542.412.758PN. Próprias829.922units=829.922ON+3.319.688PN. A nota12p105–107 resolve o risco genéricoILP: programa5 encerrado20/05 sem transferência; os programas6–8 permanecem em vesting2026–28 e não houve opções exercíveis/expiradas2025. Porém nota27.2(1)p152 declara alienação de ações próprias em dezembro associada à reversão tributária42.280MIL, sem quantidade/dia/classe/escopo inequívocos. Crossnotas16p118–119 descrevem diversas transações de investidas, sem ligar de forma inequívoca essa alienação ao estoqueENGI.

**Conclusão/requisito exato:** Distinguir documentalmente quais ações foram alienadas na nota27.2(1), sua titularidade e data efetiva; se foremENGI, conciliar quantidades por classe até30/12. O individual990232p1–5 é de controladas, não livro de próprias da emissora. Sem isso não se afirma que toda alteração anual foi só bonificação.

### EQUATORIAL S.A. — 03220438000173

DFP selecionada **156081 v2**, referência **2025-12-31**, exercício **2025**, demonstração `DFC_MI_con`. FCO baseR$ 3.973.867.000,00, CAPEX baseR$ 8.095.382.000,00, FCF baseR$ -4.121.515.000,00. Estes são componentes da execução de origem; revisão contábil/reexecução central pode justificar alteração.

Fonte anual física: [03220438000173_dfp_156081_v2.pdf](03220438000173_dfp_156081_v2.pdf); SHA256 `5bed07da97e23a0b8e84dab54789c15113648bd053387d975947a6d223f74cde`. [URL primária](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=156081). Arquivo nativo do documento selecionado, com pacote/membro identificados no manifesto.

| Classe/ativo | Emitidas | Próprias | Líquidas | Posição | PreçoBRL | Pregão | Coleta |
|---|---:|---:|---:|---|---:|---|---|
| ON/EQTL3 | 1259019797 | 895716 | 1258124081 | 2025-12-31 | 38.5 | 2025-12-30 | 2026-11-15T03:02:39.673402+00:00 |

**Achado (conflicting_quantities):** Quadro anual156081v2p3 informa895.716ON próprias; o individual990455v1 fecha779.023 em31/12. Diferença116.693. Há versões de JCP com781.216 e895.716;2.193 e114.500 explicam aritmeticamente a diferença mas sem vinculação de data de titularidade/entrega. As duas fontes são posições declaradas de mesma data; não é variação entre anos. A contraprova foi preparada como ponto simultâneo exato, não override.

**Conclusão/requisito exato:** Conciliação ou retificação que explique a diferença116.693 por titularidade/competência e eventuais transferências, com quantidade e dia efetivo. Não substituir a nota por ledger sem resolver o conflito.

### PETRORECÔNCAVO S.A. — 03342704000130

DFP selecionada **155475 v1**, referência **2025-12-31**, exercício **2025**, demonstração `DFC_MI_con`. FCO baseR$ 1.504.449.000,00, CAPEX baseR$ 1.639.363.000,00, FCF baseR$ -134.914.000,00. Estes são componentes da execução de origem; revisão contábil/reexecução central pode justificar alteração.

Fonte anual física: [annual_03342704000130_202512.pdf](../../etapa5/historical/annual_03342704000130_202512.pdf); SHA256 `9f03032c5059d9f58b89f05448b42881168146db87a9b79fe48731c8a45f053a`. [URL primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1492224&numSequencia=1016930&numVersao=1). É anualIPE complementar, associada por companhia/exercício, sem fingir ser o arquivo daDFP selecionada.

| Classe/ativo | Emitidas | Próprias | Líquidas | Posição | PreçoBRL | Pregão | Coleta |
|---|---:|---:|---:|---|---:|---|---|
| ON/RECV3 | 293472126 | 494198 | 292977928 | 2025-12-31 | 11.319999694824219 | 2025-12-30 | 2026-11-15T03:03:36.113224+00:00 |

**Achado (specific_document_missing):** Nota15p86 da anual completa reconcilia293.472.126ON e494.198 próprias; compras498.000 e entregas356.738 no exercício não têm dias suficientes para excluir30–31/12. A narrativa administrativa p29 repete293.452.126 do exercício anterior, enquanto a nota15 e o quadro2025 trazem293.472.126: o número administrativo não é usado como posição atual. Pesquisa no índice não encontrou livro próprio mensal que resolva as datas; isso não comprova ausência de operações.

**Conclusão/requisito exato:** Datas efetivas e escopo das compras/entregas de próprias que determinem o saldo no fechamento30/12, ou livro próprio da emissora para dezembro com evolução completa.

### TECHNOS S.A. — 09295063000197

DFP selecionada **155198 v1**, referência **2025-12-31**, exercício **2025**, demonstração `DFC_MI_con`. FCO baseR$ 28.015.000,00, CAPEX baseR$ 13.519.000,00, FCF baseR$ 14.496.000,00. Estes são componentes da execução de origem; revisão contábil/reexecução central pode justificar alteração.

Fonte anual física: [annual_09295063000197_202512.pdf](../../etapa5/historical/annual_09295063000197_202512.pdf); SHA256 `739ca5680c73a81ff7cd9a8d07753a7f0e1738744a5f4974ec0fbf2fa193d67f`. [URL primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1487676&numSequencia=1012382&numVersao=1). É anualIPE complementar, associada por companhia/exercício, sem fingir ser o arquivo daDFP selecionada.

| Classe/ativo | Emitidas | Próprias | Líquidas | Posição | PreçoBRL | Pregão | Coleta |
|---|---:|---:|---:|---|---:|---|---|
| ON/TECN3 | 60906215 | 18588 | 60887627 | 2025-12-31 | 7.429999828338623 | 2025-12-30 | 2026-11-15T03:03:55.434936+00:00 |

**Achado (conflicting_quantities):** DFP155198v1/quadro e próprio mensal encerram18.588ON próprias; a nota15 da anual complementarIPE1012382v1p53 encerra3.628. Ambas referem31/12/2025, diferença14.960. O matching de14.960 aparece em janeiro, sem evidência suficiente para atribuir propriedade econômica/custódia em31/12. A anualIPE permanece identificada separadamente daDFP selecionada.

**Conclusão/requisito exato:** Retificação ou reconciliação da propriedade/competência das14.960 ações, com data de transferência e relação com o matching de janeiro. Não é diferença aceitável por materialidade.

### GERDAU S.A. — 33611500000119

DFP selecionada **154830 v1**, referência **2025-12-31**, exercício **2025**, demonstração `DFC_MI_con`. FCO baseR$ 7.987.454.000,00, CAPEX baseR$ 6.852.841.000,00, FCF baseR$ 1.134.613.000,00. Estes são componentes da execução de origem; revisão contábil/reexecução central pode justificar alteração.

Fonte anual física: [33611500000119_dfp_154830_v1.pdf](33611500000119_dfp_154830_v1.pdf); SHA256 `3616e2e33d332e04dc741c040473480530409de8605c18578a16de4e2c492bb1`. [URL primária](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=154830). Arquivo nativo do documento selecionado, com pacote/membro identificados no manifesto.

| Classe/ativo | Emitidas | Próprias | Líquidas | Posição | PreçoBRL | Pregão | Coleta |
|---|---:|---:|---:|---|---:|---|---|
| ON/GGBR3 | 717782619 | 418800 | 717363819 | 2025-12-31 | 17.469999313354492 | 2025-12-30 | 2026-11-15T03:02:46.479291+00:00 |
| PN/GGBR4 | 1283097330 | 25317258 | 1257780072 | 2025-12-31 | 20.389999389648438 | 2025-12-30 | 2026-11-15T03:02:47.334350+00:00 |

**Achado (conflicting_quantities):** Quadro154830v1p2: ON717.782.619/418.800 próprias;PN1.283.097.330/25.317.258. O individual990524v1PN fecha25.317.259, exatamente1ação acima. O ledger também contém entrega41.945PN em31/12, dentro do intervalo. AON tem última compra19/12, mas isso não libera aPN nem toda a companhia.

**Conclusão/requisito exato:** Conciliar a diferença exata1PN e a titularidade da entrega41.945 em31/12. A posição no fechamento30/12 depende de reverter apenas eventos comprovados, sem escolher arbitrariamente uma das fontes finais.

### AZEVEDO & TRAVASSOS ENERGIA S.A. — 52017473000103

DFP selecionada **155963 v1**, referência **2025-12-31**, exercício **2025**, demonstração `DFC_MI_con`. FCO baseR$ -37.807.000,00, CAPEX baseR$ 65.768.000,00, FCF baseR$ -103.575.000,00. Estes são componentes da execução de origem; revisão contábil/reexecução central pode justificar alteração.

Fonte anual física: [52017473000103_dfp_155963_v1.pdf](52017473000103_dfp_155963_v1.pdf); SHA256 `032a44019ec83ac12d5c932544bdee029903d80fc08e84541f40d48888d1deb5`. [URL primária](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=155963). Arquivo nativo do documento selecionado, com pacote/membro identificados no manifesto.

| Classe/ativo | Emitidas | Próprias | Líquidas | Posição | PreçoBRL | Pregão | Coleta |
|---|---:|---:|---:|---|---:|---|---|
| ON/AZTE3 | 339094779 | 0 | 339094779 | 2025-12-31 | 0.4099999904632568 | 2025-12-30 | 2026-11-15T03:01:57.992586+00:00 |

**Achado (proposed_temporal_accounting_independent):** Ata nova933633v1p2 declara aumento de06/08 já totalmente subscrito/integralizado:197.585.471+141.509.308=339.094.779ON. Nota20p61 confirma esse aumento; nota19 situa conversão de créditos no3ºtrimestre. DMPL anual completa/quadro em unidades sustentam o intervalo30–31/12 com próprias0. Não se cria ponto em agosto nem se usa aprovação como vigência. A DFC capital103.302MIL inclui84.926MIL em créditos, de modo que não se usa aCFF como prova exclusiva de caixa/invariância.

**Conclusão/requisito exato:** Proposta temporal em temporal_original_proposals.json; aprovação de registro pelo responsável central. A rubrica6.02.01 agrega investimentos, imobilizado e intangível65.768MIL e requer revisão contábil independente; ponte de capital não libera por si só oFCF/yield. Aviso933641 teve duas respostas nãoPDF, preservadas.

Tentativas primárias específicas novas:

- IPE933633 v1: referência2025-08-06, divulgação2025-08-06; **retrieved**; [origem](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1408921&numSequencia=933633&numVersao=1); registro`docs/evidencias/etapa9/capital/sources/52017473000103_933633_v1.json`. Arquivo`docs/evidencias/etapa9/capital/sources/52017473000103_933633_v1_4dcf2d06229f.pdf`, SHA256`4dcf2d06229fd6b4c3698b63025d67250ebd5e1d3083bc3f31d7e558cc758043`.
- IPE933641 v1: referência2025-08-06, divulgação2025-08-06; **source_unavailable**; [origem](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1408929&numSequencia=933641&numVersao=1); registro`docs/evidencias/etapa9/capital/sources/52017473000103_933641_v1.json`. Bytes/respostas e hashes de cada tentativa preservados no registro; falha de entrega não é prova de ausência de evento.

### AZEVEDO E TRAVASSOS S.A. — 61351532000168

DFP selecionada **155955 v1**, referência **2025-12-31**, exercício **2025**, demonstração `DFC_MI_con`. FCO baseR$ -9.003.000,00, CAPEX baseR$ 678.821.000,00, FCF baseR$ -687.824.000,00. Estes são componentes da execução de origem; revisão contábil/reexecução central pode justificar alteração.

Fonte anual física: [annual_61351532000168_202512.pdf](../../etapa5/historical/annual_61351532000168_202512.pdf); SHA256 `eb661c1813ced78d4f5cd6819ba70069a4869029a7cfdb3bfe334242eaa61328`. [URL primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1532313&numSequencia=1057019&numVersao=1). É anualIPE complementar, associada por companhia/exercício, sem fingir ser o arquivo daDFP selecionada.

| Classe/ativo | Emitidas | Próprias | Líquidas | Posição | PreçoBRL | Pregão | Coleta |
|---|---:|---:|---:|---|---:|---|---|
| ON/AZEV3 | 201978758 | 0 | 201978758 | 2025-12-31 | 0.25 | 2025-12-30 | 2026-11-15T03:01:55.865186+00:00 |
| PN/AZEV4 | 390776842 | 0 | 390776842 | 2025-12-31 | 0.20999999046325685 | 2025-12-30 | 2026-11-15T03:01:57.413043+00:00 |

**Achado (specific_document_missing):** Anual155955v1:201.978.758ON,390.776.842PN, próprias0. Aviso975146v2 divulgado26/11, sobre aprovação14/11, descreve1ON+2PN eR$10,51 com linguagem conflitante entre passado e futuro (emitidas/serãoemitidas/passará). Não há prova inequívoca de crédito/eficácia no fechamento. O quadro anual sozinho não situa o momento.

**Conclusão/requisito exato:** Comprovação de subscrição/integralização/registro efetivos das1ON+2PN antes do fechamento30/12, ou posição exata de30/12/retificação. Não substituir pela data de aprovação14/11.

### REDE ENERGIA PARTICIPAÇÕES S.A. — 61584140000149

DFP selecionada **155330 v1**, referência **2025-12-31**, exercício **2025**, demonstração `DFC_MI_con`. FCO baseR$ 3.591.520.000,00, CAPEX baseR$ 3.577.234.000,00, FCF baseR$ 14.286.000,00. Estes são componentes da execução de origem; revisão contábil/reexecução central pode justificar alteração.

Fonte anual física: [annual_61584140000149_202512.pdf](../../etapa5/historical/annual_61584140000149_202512.pdf); SHA256 `3d99d4b28a03e20795345210dca910f146b944e69408bc4dc9195a56282409da`. [URL primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1489870&numSequencia=1014576&numVersao=1). É anualIPE complementar, associada por companhia/exercício, sem fingir ser o arquivo daDFP selecionada.

| Classe/ativo | Emitidas | Próprias | Líquidas | Posição | PreçoBRL | Pregão | Coleta |
|---|---:|---:|---:|---|---:|---|---|
| ON/REDE3 | 2568204239 | 0 | 2568204239 | 2025-12-31 | 6.25 | 2025-12-30 | 2026-11-15T03:03:36.660698+00:00 |

**Achado (specific_document_missing):** Anual155330v1:2.568.204.239ON, próprias0. Aumento457.880.865 aprovado19/12, preferência22/12–21/01. Comunicado de30/01/2026 declara subscrição/pagamento no período, sem quantidade efetivamente integralizada até30/12. O preço jáEX-direitos não demonstra sozinho que todas as novas ações existiam no corte.

**Conclusão/requisito exato:** Quantidade de novas ações subscritas/integralizadas/creditadas até o pregão30/12 e vigência, ou documento que condicione a existência das ações à homologação posterior e reconcilie recibos/direitos com o preço. Não usar capital pós-aumento inteiro pela aprovação.

### LUPATECH S.A — 89463822000112

DFP selecionada **156474 v1**, referência **2025-12-31**, exercício **2025**, demonstração `DFC_MI_con`. FCO baseR$ 11.549.000,00, CAPEX baseR$ 5.041.000,00, FCF baseR$ 6.508.000,00. Estes são componentes da execução de origem; revisão contábil/reexecução central pode justificar alteração.

Fonte anual física: [89463822000112_dfp_156474_v1.pdf](89463822000112_dfp_156474_v1.pdf); SHA256 `714eb3386ef127b9d3cf51b7447acb044210bbabe07e03fa487effd87159d97e`. [URL primária](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=156474). Arquivo nativo do documento selecionado, com pacote/membro identificados no manifesto.

| Classe/ativo | Emitidas | Próprias | Líquidas | Posição | PreçoBRL | Pregão | Coleta |
|---|---:|---:|---:|---|---:|---|---|
| ON/LUPA3 | 46687694 | 0 | 46687694 | 2025-12-31 | 1.0 | 2025-12-30 | 2026-11-15T03:03:06.125344+00:00 |

**Achado (proposed_temporal):** Ata nova951709v1 e aviso951713v1 comprovam exercício1.446.435 opções e pagamento por créditos já ocorrido em19/09:45.241.259→46.687.694ON. Nota22p75–76 e DMPL integral discriminam os demais aumentos anteriores ao intervalo; planos são atendidos por novas ações, quadro exato declara próprias0. Bônus de subscrição em tesouraria são instrumentos diferentes de açõesON. CFF5.329MIL inclui crédito e não é tratada como caixa exclusivo.

**Conclusão/requisito exato:** Proposta temporal em temporal_original_proposals.json para registro central; sem pendência documental de capital identificada no intervalo30–31/12 após essa revisão. Não é afirmação de yield antes da reexecução.

Tentativas primárias específicas novas:

- IPE948873 v1: referência2025-09-10, divulgação2025-09-16; **retrieved**; [origem](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1424161&numSequencia=948873&numVersao=1); registro`docs/evidencias/etapa9/capital/sources/89463822000112_948873_v1.json`. Arquivo`docs/evidencias/etapa9/capital/sources/89463822000112_948873_v1_3f5d8e0a2ebb.pdf`, SHA256`3f5d8e0a2ebb68cd679bdd270595d1fb214e6dec7fba4085c964b1abb8facb6d`.
- IPE951709 v1: referência2025-09-19, divulgação2025-09-26; **retrieved**; [origem](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1426997&numSequencia=951709&numVersao=1); registro`docs/evidencias/etapa9/capital/sources/89463822000112_951709_v1.json`. Arquivo`docs/evidencias/etapa9/capital/sources/89463822000112_951709_v1_890c96c8eb07.pdf`, SHA256`890c96c8eb07a3ad63a001f2c98df60df8583266f14f2fd4dc208b4879a7a65e`.
- IPE951713 v1: referência2025-09-19, divulgação2025-09-26; **retrieved**; [origem](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1427001&numSequencia=951713&numVersao=1); registro`docs/evidencias/etapa9/capital/sources/89463822000112_951713_v1.json`. Arquivo`docs/evidencias/etapa9/capital/sources/89463822000112_951713_v1_de48e08ecd90.pdf`, SHA256`de48e08ecd909fdc098b777347864e41b989689c7cfa1f566e9dff74384e9e0b`.

### DIMED S.A. DISTRIBUIDORA DE MEDICAMENTOS — 92665611000177

DFP selecionada **155509 v1**, referência **2025-12-31**, exercício **2025**, demonstração `DFC_MI_con`. FCO baseR$ 473.100.000,00, CAPEX baseR$ 160.082.000,00, FCF baseR$ 313.018.000,00. Estes são componentes da execução de origem; revisão contábil/reexecução central pode justificar alteração.

Fonte anual física: [annual_92665611000177_202512.pdf](../../etapa5/historical/annual_92665611000177_202512.pdf); SHA256 `8b6cee980d11b35171c7ef9e99dd06a0d36677d8db385ae47138da4e438adf2a`. [URL primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1492828&numSequencia=1017534&numVersao=1). É anualIPE complementar, associada por companhia/exercício, sem fingir ser o arquivo daDFP selecionada.

| Classe/ativo | Emitidas | Próprias | Líquidas | Posição | PreçoBRL | Pregão | Coleta |
|---|---:|---:|---:|---|---:|---|---|
| ON/PNVL3 | 150377481 | 1692866 | 148684615 | 2025-12-31 | 11.989999771118164 | 2025-12-30 | 2026-11-15T03:03:27.237463+00:00 |

**Achado (conflicting_quantities):** Quadro/anual155509v1 informa150.377.481ON e1.692.866 próprias. O próprio retificado999462v2 fecha3.214.734 em31/12, diferença1.521.868. Nota22.2p84 menciona382.596 transferências antecipadas,38.776vesting e compras dezembro360.000; não reconciliam a diferença nem definem titularidade até o preço. Fontes simultâneas, não posição mais recente.

**Conclusão/requisito exato:** Reconciliação da diferença1.521.868, escopo de ações custodiadas/beneficiários e datas efetivas, ou retificação formal de uma das fontes. Preservar ambas como contraprovas.

### ARMAC LOCAÇÃO, LOGÍSTICA E SERVIÇOS S.A. — 00242184000104

DFP selecionada **155869 v1**, referência **2025-12-31**, exercício **2025**, demonstração `DFC_MI_con`. FCO baseR$ 450.644.000,00, CAPEX baseR$ 7.000,00, FCF baseR$ ausente/bloqueado. Estes são componentes da execução de origem; revisão contábil/reexecução central pode justificar alteração.

Fonte anual física: [00242184000104_155869_v1.pdf](../coverage/pdf/00242184000104_155869_v1.pdf); SHA256 `4134eba2b63dbec7213774c558f854c634c5d65129933df49445e7fca141f604`. [URL primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&numSequencia=155869&numVersao=1&numProtocolo=026069DFP311220250100155869-79&descTipo=Demonstrações Financeiras Padronizadas&CodigoInstituicao=1). Arquivo nativo do documento selecionado, com pacote/membro identificados no manifesto.

| Classe/ativo | Emitidas | Próprias | Líquidas | Posição | PreçoBRL | Pregão | Coleta |
|---|---:|---:|---:|---|---:|---|---|
| ON/ARML3 | 346494097 | 93898 | 346400199 | 2025-12-31 | 4.480000019073486 | 2025-12-30 | 2026-11-13T17:02:33.926462+00:00 |

**Achado (conflicting_quantities_and_accounting):** Quadro/nota23.4p87 informa346.494.097ON e93.898 próprias; livro1093381v1 fecha7.516.188, diferença7.422.290. A própria nota declara transferência349.960ON em31/12, evento real dentro do intervalo. Não revertida isoladamente como se resolvesse a divergência. A cobertura contábil também identificou conflito deFCO450.644MIL estruturado versus450.645MIL noPDF, mantido em revisão específica.

**Conclusão/requisito exato:** Retificação/conciliação de escopo e titularidade das quantidades próprias e transferência349.960 em31/12; também resolver formalmente conflito deFCO antes de publicar yield. Não inferir que7,5milhões se referem aoequityswap sem comprovação.

Tentativas primárias específicas novas:

- IPE1093381 v1: referência2025-12-01, divulgação2026-09-16; **retrieved**; [origem](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1568675&numSequencia=1093381&numVersao=1); registro`docs/evidencias/etapa9/capital/sources/00242184000104_1093381_v1.json`. Arquivo`docs/evidencias/etapa9/capital/sources/00242184000104_1093381_v1_e67f0b094a87.pdf`, SHA256`e67f0b094a875c1b3a8981a228187660c2fc1ca2dca57e7eaa2ecd15378d5266`.

### METALFRIO SOLUTIONS S.A. — 04821041000108

DFP selecionada **155550 v1**, referência **2025-12-31**, exercício **2025**, demonstração `DFC_MI_con`. FCO baseR$ 165.581.000,00, CAPEX baseR$ 78.489.000,00, FCF baseR$ ausente/bloqueado. Estes são componentes da execução de origem; revisão contábil/reexecução central pode justificar alteração.

Fonte anual física: [04821041000108_155550_v1.pdf](../coverage/pdf/04821041000108_155550_v1.pdf); SHA256 `daa29ba72b94285b4b4f73d5ff91df45d721af3558f1113e5b74f306ef95148f`. [URL primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&numSequencia=155550&numVersao=1&numProtocolo=020613DFP311220250100155550-71&descTipo=Demonstrações Financeiras Padronizadas&CodigoInstituicao=1). Arquivo nativo do documento selecionado, com pacote/membro identificados no manifesto.

| Classe/ativo | Emitidas | Próprias | Líquidas | Posição | PreçoBRL | Pregão | Coleta |
|---|---:|---:|---:|---|---:|---|---|
| ON/FRIO3 | 6382377 | 0 | 6382377 | 2025-12-31 | 209.97999572753906 | 2025-12-30 | 2026-11-13T17:05:14.305298+00:00 |

**Achado (proposed_temporal):** Ata nova975329v1p3 contém boletim de19/11:96.084ON todas subscritas naquela data e integralizadas à vista em dinheiro. Anual nota22 confirma6.286.293+96.084=6.382.377 e exercício total do plano. DMPL individual registra somente aumento7.123MIL;1.403MIL é transação em investidaTurquia segundo nota12p72. CFF individual completa fecha−22.416MIL sem residual próprio; quadro exato próprias0. A linha consolidada de2.627MIL pertence a transação em investida/participação de não controladores, não é recompra deFRIO3.

**Conclusão/requisito exato:** Proposta em temporal_additional_proposals.json; registro e reexecução central. O aviso975413 que diz serãoemitidas não foi tomado como data efetiva; o boletim contemporâneo fornece subscrição/pagamento.

Tentativas primárias específicas novas:

- IPE975329 v1: referência2025-11-19, divulgação2025-11-27; **retrieved**; [origem](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1450617&numSequencia=975329&numVersao=1); registro`docs/evidencias/etapa9/capital/sources/04821041000108_975329_v1.json`. Arquivo`docs/evidencias/etapa9/capital/sources/04821041000108_975329_v1_22e769d7fb90.pdf`, SHA256`22e769d7fb9075a05b36627f151c3da9789ac1f8aa2c90d5b4d3854e05a67959`.
- IPE975413 v1: referência2025-11-19, divulgação2025-11-28; **retrieved**; [origem](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1450701&numSequencia=975413&numVersao=1); registro`docs/evidencias/etapa9/capital/sources/04821041000108_975413_v1.json`. Arquivo`docs/evidencias/etapa9/capital/sources/04821041000108_975413_v1_8732108b578b.pdf`, SHA256`8732108b578b71755adb9fc951b477f98e733741cb20a29c9757a9822b4d0daa`.

### EMPREENDIMENTOS PAGUE MENOS S.A. — 06626253000151

DFP selecionada **154977 v1**, referência **2025-12-31**, exercício **2025**, demonstração `DFC_MI_con`. FCO baseR$ 200.372.000,00, CAPEX baseR$ 261.428.000,00, FCF baseR$ ausente/bloqueado. Estes são componentes da execução de origem; revisão contábil/reexecução central pode justificar alteração.

Fonte anual física: [06626253000151_154977_v1.pdf](../coverage/pdf/06626253000151_154977_v1.pdf); SHA256 `0c062a49843d031fb99bf2d980d369db5d9384feab376c13320d5fe198541a91`. [URL primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&numSequencia=154977&numVersao=1&numProtocolo=022608DFP311220250100154977-75&descTipo=Demonstrações Financeiras Padronizadas&CodigoInstituicao=1). Arquivo nativo do documento selecionado, com pacote/membro identificados no manifesto.

| Classe/ativo | Emitidas | Próprias | Líquidas | Posição | PreçoBRL | Pregão | Coleta |
|---|---:|---:|---:|---|---:|---|---|
| ON/PGMN3 | 662673160 | 3065072 | 659608088 | 2025-12-31 | 6.090000152587891 | 2025-12-30 | 2026-11-13T17:07:15.603180+00:00 |

**Achado (special_price_scope_review):** Anual18.1p81 reconcilia662.673.160ON integralizadas. Próprio990146 reconcilia3.968.088+1.700.000−2.610.004−4.162+11.150=3.065.072, último negócio26/12. Aumento privado aprovado16/12 tem direitos/recibosEX desde26/12 e período de preferência até26/01. Aviso985813v2p7 condiciona crédito de ações à homologação; novo1005931v1 comprova homologação24/02/2026, após o corte. Não acrescentadas26.225.046 ações futuras.

**Conclusão/requisito exato:** Proposta especial pgmn_price_quantity_proposal.json exige decisão metodológica sobre capitalização das ações efetivamente emitidas versus instrumentos condicionais negociáveis. As quantidades/tesouraria de ações comuns estão conciliadas; quantidade e valor de recibos já integralizados no corte não foram obtidos. Não afirmar capital totalmente diluído.

Tentativas primárias específicas novas:

- IPE1005931 v1: referência2026-02-24, divulgação2026-02-24; **retrieved**; [origem](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1481225&numSequencia=1005931&numVersao=1); registro`docs/evidencias/etapa9/capital/sources/06626253000151_1005931_v1.json`. Arquivo`docs/evidencias/etapa9/capital/sources/06626253000151_1005931_v1_9a1b0f8489dc.pdf`, SHA256`9a1b0f8489dc2a70b227aea98fcf30e6ca9ffea4498e4d4a38fe5236e73570f6`.
- IPE1005933 v1: referência2026-02-24, divulgação2026-02-24; **retrieved**; [origem](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1481227&numSequencia=1005933&numVersao=1); registro`docs/evidencias/etapa9/capital/sources/06626253000151_1005933_v1.json`. Arquivo`docs/evidencias/etapa9/capital/sources/06626253000151_1005933_v1_8bafdb7f1795.pdf`, SHA256`8bafdb7f17954e1f4afa6aa400d96d694fdd0eb5d9c87f0750c8ac478164581c`.
- IPE985813 v2: referência2025-12-16, divulgação2025-12-23; **retrieved**; [origem](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1461107&numSequencia=985813&numVersao=2); registro`docs/evidencias/etapa9/capital/sources/06626253000151_985813_v2.json`. Arquivo`docs/evidencias/etapa9/capital/sources/06626253000151_985813_v2_c6acb5a664a0.pdf`, SHA256`c6acb5a664a06c750376cbf70665425ca411a1adae86b7040cd25da58ffedddf`.
- IPE985843 v1: referência2025-12-23, divulgação2025-12-23; **retrieved**; [origem](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1461137&numSequencia=985843&numVersao=1); registro`docs/evidencias/etapa9/capital/sources/06626253000151_985843_v1.json`. Arquivo`docs/evidencias/etapa9/capital/sources/06626253000151_985843_v1_15cdecc9d497.pdf`, SHA256`15cdecc9d4974f3379aae097e3ce84846f43d6411fb38831c0de3b54b5bb33e2`.
- IPE990146 v1: referência2025-12-01, divulgação2026-01-09; **retrieved**; [origem](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1465440&numSequencia=990146&numVersao=1); registro`docs/evidencias/etapa9/capital/sources/06626253000151_990146_v1.json`. Arquivo`docs/evidencias/etapa9/capital/sources/06626253000151_990146_v1_4bc7a706836a.pdf`, SHA256`4bc7a706836a8cd3e8214373d5cc05664842f5d14a8751c38d522ab2751943f7`.

### CIA ESTADUAL DE DISTRIB ENER ELET-CEEE-D — 08467115000100

DFP selecionada **155697 v1**, referência **2025-12-31**, exercício **2025**, demonstração `DFC_MI_ind`. FCO baseR$ -672.526.000,00, CAPEX baseR$ 0,00, FCF baseR$ ausente/bloqueado. Estes são componentes da execução de origem; revisão contábil/reexecução central pode justificar alteração.

Fonte anual física: [08467115000100_155697_v1.pdf](../coverage/pdf/08467115000100_155697_v1.pdf); SHA256 `20faa479b299d848871200cbf17b408b176d9a00f8599e026e321c7d7edbcc72`. [URL primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&numSequencia=155697&numVersao=1&numProtocolo=020648DFP311220250100155697-79&descTipo=Demonstrações Financeiras Padronizadas&CodigoInstituicao=1). Arquivo nativo do documento selecionado, com pacote/membro identificados no manifesto.

| Classe/ativo | Emitidas | Próprias | Líquidas | Posição | PreçoBRL | Pregão | Coleta |
|---|---:|---:|---:|---|---:|---|---|
| ON/CEED3 | 68090916 | 0 | 68090916 | 2025-12-31 | 8.949999809265137 | 2025-12-30 | 2026-11-13T17:03:50.647700+00:00 |
| PN/CEED4 | 164014 | 0 | 164014 | 2025-12-31 | 20.0 | 2025-12-30 | 2026-11-13T17:03:51.368563+00:00 |

**Achado (proposed_temporal):** Nota20p94 informa68.090.916ON e164.014PN integralizadas e ausência de outras transaçõesON/potenciais entre2025/2024. DMPL completa não tem capital nem próprias:295MIL=241de opções sem exercício+54matching sem entrega. Phantom é passivo liquidável em caixa e ligado a açõesEquatorial. CFF reconcilia2.376.085MIL sem residual próprio. O individual990479 temEletrobras como titular, não é livro da emissoraCEEE-D; não foi usado como prova positiva.

**Conclusão/requisito exato:** PropostaON/PN em temporal_additional_proposals.json para registro/reexecução central. PN é sustentada pelo conjunto integralDMPL/CFF/quadros/notas dos planos, não extrapolação isolada da frase sobreON.

Tentativas primárias específicas novas:

- IPE990479 v1: referência2025-12-01, divulgação2026-01-09; **retrieved**; [origem](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1465773&numSequencia=990479&numVersao=1); registro`docs/evidencias/etapa9/capital/sources/08467115000100_990479_v1.json`. Arquivo`docs/evidencias/etapa9/capital/sources/08467115000100_990479_v1_967aa22851f2.pdf`, SHA256`967aa22851f221bed81e4e5aabe992f64417ffa5794d6710de0781d62a54e1bb`.

### BEMOBI MOBILE TECH S.A. — 09042817000105

DFP selecionada **155508 v1**, referência **2025-12-31**, exercício **2025**, demonstração `DFC_MI_con`. FCO baseR$ 117.609.000,00, CAPEX baseR$ 56.611.000,00, FCF baseR$ ausente/bloqueado. Estes são componentes da execução de origem; revisão contábil/reexecução central pode justificar alteração.

Fonte anual física: [09042817000105_155508_v1.pdf](../coverage/pdf/09042817000105_155508_v1.pdf); SHA256 `c23f066cb5c5e6bf41afc581742bc3558699169b3d212eb0ce43c1870b310367`. [URL primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&numSequencia=155508&numVersao=1&numProtocolo=025500DFP311220250100155508-75&descTipo=Demonstrações Financeiras Padronizadas&CodigoInstituicao=1). Arquivo nativo do documento selecionado, com pacote/membro identificados no manifesto.

| Classe/ativo | Emitidas | Próprias | Líquidas | Posição | PreçoBRL | Pregão | Coleta |
|---|---:|---:|---:|---|---:|---|---|
| ON/BMOB3 | 85608392 | 0 | 85608392 | 2025-12-31 | 22.709999084472656 | 2025-12-30 | 2026-11-13T17:03:17.573538+00:00 |

**Achado (conflicting_quantities):** QuadroDFP155508v1/FRE automático informa próprias0. A própria nota21.1p90 da mesma anual e o individual988690v1 informam1.224.442ON em31/12, emitidas85.608.392. O próprio não tem movimentação emdezembro. Contradição interna e externa da mesma data; duas contraprovas exatas preparadas, sem decisão por maioria de fontes.

**Conclusão/requisito exato:** Retificação ou conciliação específica do quadrozero com nota auditada e livro próprio1.224.442; preservar versões e vínculo da correção. Não escolher nota/ledger só por concordarem entre si.

Tentativas primárias específicas novas:

- IPE988690 v1: referência2025-12-01, divulgação2026-01-06; **retrieved**; [origem](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1463984&numSequencia=988690&numVersao=1); registro`docs/evidencias/etapa9/capital/sources/09042817000105_988690_v1.json`. Arquivo`docs/evidencias/etapa9/capital/sources/09042817000105_988690_v1_b5581b5bc2c1.pdf`, SHA256`b5581b5bc2c144d6d8b205050d92825e1057864eb2e30f2c0d117bd491e035ec`.

### CVC BRASIL OPERADORA E AGÊNCIA DE VIAGENS S.A. — 10760260000119

DFP selecionada **155466 v1**, referência **2025-12-31**, exercício **2025**, demonstração `DFC_MI_con`. FCO baseR$ 351.411.000,00, CAPEX baseR$ ausente/bloqueado, FCF baseR$ ausente/bloqueado. Estes são componentes da execução de origem; revisão contábil/reexecução central pode justificar alteração.

Fonte anual física: [10760260000119_155466_v1.pdf](../coverage/pdf/10760260000119_155466_v1.pdf); SHA256 `9ecf95314a4169b2f9e2a818ac2332c876447bec495009068b53e629f20c2538`. [URL primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&numSequencia=155466&numVersao=1&numProtocolo=023310DFP311220250100155466-72&descTipo=Demonstrações Financeiras Padronizadas&CodigoInstituicao=1). Arquivo nativo do documento selecionado, com pacote/membro identificados no manifesto.

| Classe/ativo | Emitidas | Próprias | Líquidas | Posição | PreçoBRL | Pregão | Coleta |
|---|---:|---:|---:|---|---:|---|---|
| ON/CVCB3 | 525591097 | 4792509 | 520798588 | 2025-12-31 | 2.1600000858306885 | 2025-12-30 | 2026-11-13T17:04:23.105499+00:00 |

**Achado (conflicting_quantities):** Anual155466v1/quadro e nota17.4p77 informam525.591.097ON e4.792.509 próprias. Individual989969v1 encerra4.801.226, sem operações dezembro, diferença8.717. A busca textual integral não identifica uma linha que explique exatamente8.717.

**Conclusão/requisito exato:** Retificação ou reconciliação das8.717 por titularidade/competência e eventual entrega do plano, com data. Contraprova exata não remove o ponto anual.

Tentativas primárias específicas novas:

- IPE989969 v1: referência2025-12-01, divulgação2026-01-08; **retrieved**; [origem](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1465263&numSequencia=989969&numVersao=1); registro`docs/evidencias/etapa9/capital/sources/10760260000119_989969_v1.json`. Arquivo`docs/evidencias/etapa9/capital/sources/10760260000119_989969_v1_c39dea41eba3.pdf`, SHA256`c39dea41eba3242e11b02d18ab6718e254b49a888e96e07df22843ee747047a5`.

### QUALICORP CONSULTORIA E CORRETORA DE SEGUROS S.A. — 11992680000193

DFP selecionada **154937 v1**, referência **2025-12-31**, exercício **2025**, demonstração `DFC_MI_con`. FCO baseR$ 286.480.000,00, CAPEX baseR$ 182.187.000,00, FCF baseR$ ausente/bloqueado. Estes são componentes da execução de origem; revisão contábil/reexecução central pode justificar alteração.

Fonte anual física: [11992680000193_154937_v1.pdf](../coverage/pdf/11992680000193_154937_v1.pdf); SHA256 `5d74dac39c5b0aeba8862322346e9aa4c163799b8a68f869203318fb687b6125`. [URL primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&numSequencia=154937&numVersao=1&numProtocolo=022497DFP311220250100154937-78&descTipo=Demonstrações Financeiras Padronizadas&CodigoInstituicao=1). Arquivo nativo do documento selecionado, com pacote/membro identificados no manifesto.

| Classe/ativo | Emitidas | Próprias | Líquidas | Posição | PreçoBRL | Pregão | Coleta |
|---|---:|---:|---:|---|---:|---|---|
| ON/QUAL3 | 284014325 | 891867 | 283122458 | 2025-12-31 | 2.2799999713897705 | 2025-12-30 | 2026-11-13T17:07:32.494568+00:00 |

**Achado (proposed_temporal):** Nota20p95–96 e DMPL2025p12 sustentam284.014.325ON integralizadas, sem emissão/cancelamento anual. Tesouraria2.690.749−1.798.882=891.867. Próprio989504v1 identifica CNPJ da emissora e891.867 no início/fim, nenhuma operação emtodo dezembro. Autorização350milhões não é emitida; concessão de plano não é transferência.

**Conclusão/requisito exato:** Proposta em temporal_ready_proposals.json para registro/reexecução central. Documentos suficientes para30–31/12; não exigir histórico irrelevante de2026.

Tentativas primárias específicas novas:

- IPE989504 v1: referência2025-12-01, divulgação2026-01-07; **retrieved**; [origem](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1464798&numSequencia=989504&numVersao=1); registro`docs/evidencias/etapa9/capital/sources/11992680000193_989504_v1.json`. Arquivo`docs/evidencias/etapa9/capital/sources/11992680000193_989504_v1_aecbc4b94def.pdf`, SHA256`aecbc4b94defba39ba55402fb124b10b130d75f713daa7a2972e67e54c74f31b`.

### VALID SOLUÇÕES S.A. — 33113309000147

DFP selecionada **155901 v3**, referência **2025-12-31**, exercício **2025**, demonstração `DFC_MI_con`. FCO baseR$ 440.704.000,00, CAPEX baseR$ 127.547.000,00, FCF baseR$ ausente/bloqueado. Estes são componentes da execução de origem; revisão contábil/reexecução central pode justificar alteração.

Fonte anual física: [33113309000147_155901_v3.pdf](../coverage/pdf/33113309000147_155901_v3.pdf); SHA256 `8fd2483caca62454262d30a63edf5e9bfd49470714f4f200e974cdec6a61bbba`. [URL primária](https://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=155901). Arquivo nativo do documento selecionado, com pacote/membro identificados no manifesto.

| Classe/ativo | Emitidas | Próprias | Líquidas | Posição | PreçoBRL | Pregão | Coleta |
|---|---:|---:|---:|---|---:|---|---|
| ON/VLID3 | 81836375 | 3376430 | 78459945 | 2025-12-31 | 21.399999618530273 | 2025-12-30 | 2026-11-13T17:09:06.624954+00:00 |

**Achado (proposed_temporal):** DFP155901v3; DMPL2025 e nota16 sustentam81.836.375ON sem emissão2025. Próprio990578v1 reconcilia3.282.920+230.000−136.490=3.376.430 próprias, com compra30.000 em30/12, já incluída no fechamento, e nenhum movimento31/12. Nota anual confirma saldo; sinal de baixas na tabela anual é apresentação deficiente, não alterado silenciosamente.

**Conclusão/requisito exato:** Proposta em temporal_ready_proposals.json; preço30/12 inclui operações daquele pregão, não exigir que todo negócio anteceda o início do dia. Registro/reexecução central.

Tentativas primárias específicas novas:

- IPE990578 v1: referência2025-12-01, divulgação2026-01-09; **retrieved**; [origem](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1465872&numSequencia=990578&numVersao=1); registro`docs/evidencias/etapa9/capital/sources/33113309000147_990578_v1.json`. Arquivo`docs/evidencias/etapa9/capital/sources/33113309000147_990578_v1_5c9fb79d5e27.pdf`, SHA256`5c9fb79d5e27334473d8324507fde97238c04417e03ad649d27a703d7e70979b`.

### CIA GAS DE SAO PAULO - COMGAS — 61856571000117

DFP selecionada **155069 v1**, referência **2025-12-31**, exercício **2025**, demonstração `DFC_MI_ind`. FCO baseR$ 3.514.036.000,00, CAPEX baseR$ ausente/bloqueado, FCF baseR$ ausente/bloqueado. Estes são componentes da execução de origem; revisão contábil/reexecução central pode justificar alteração.

Fonte anual física: [61856571000117_155069_v1.pdf](../coverage/pdf/61856571000117_155069_v1.pdf); SHA256 `9d508a6ccbdd14b27c20e1e4df03fed46315465fa3c2352b9cce21ffbe34117d`. [URL primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&numSequencia=155069&numVersao=1&numProtocolo=015636DFP311220250100155069-76&descTipo=Demonstrações Financeiras Padronizadas&CodigoInstituicao=1). Arquivo nativo do documento selecionado, com pacote/membro identificados no manifesto.

| Classe/ativo | Emitidas | Próprias | Líquidas | Posição | PreçoBRL | Pregão | Coleta |
|---|---:|---:|---:|---|---:|---|---|
| ON/CGAS3 | 103862768 | 0 | 103862768 | 2025-12-31 | 120.19999694824219 | 2025-12-30 | 2026-11-13T17:03:57.483348+00:00 |
| PN/CGAS5 | 28657819 | 0 | 28657819 | 2025-12-31 | 130.02999877929688 | 2025-12-30 | 2026-11-13T17:03:58.208322+00:00 |

**Achado (proposed_temporal):** DFP155069v1 nota23p58 diz explicitamente não houve movimentação dequantidade2025/2024. Quadro em unidades:103.862.768ON,28.657.819PN classeA, próprias0 ambas. DMPL integral apenas resultados/reservas/dividendos; CFF−2.730.560MIL reconcilia integralmente. AjusteFCO197MIL pagamento baseado em ações não é convertido em quantidade; nota28p65 exclui instrumentos conversíveis. Nota usa milhares arredondados, quadro fornece exatos.

**Conclusão/requisito exato:** PropostasON/PN em temporal_ready_proposals.json; a classePN modelada corresponde ao total da única preferencialA declarada, sem rateio ou preço deUNIT. Registro/reexecução central.

## Último fechamento:84 companhias

Data solicitada da base: **2026-11-15**. Todas as99 classes do quarteto usam **pregão13/11/2026**. A coleta de cada preço está em `individual_latest_classes.csv`; as novas consultas auxiliaresB3 foram coletadas em15/11, e as74fontes anteriores mantêm suas datas originais de13/11. Consultar uma fonte em15/11 não torna sua composição acionária vigente em15/11.

A coletaB3 fez93tentativas novas limitadas, reutilizou74arquivos preservados comhash, e retornou83fontes auxiliares parciais e1divergência cadastral. `latest_b3/review.json` contém URL, bytes, hash, data de coleta e interpretação porCNPJ; `individual_latest_classes.csv` contém as99classes com anual,FCF, quantidades, fonte, preço e intervalo. Não foram afirmados novos yields deste cenário.

Posições documentadas:48classes em31/12/2025,45em30/09/2026,2em30/06/2026 e1cada em17/12/2025,31/03/2026,28/02/2026 e30/10/2026. Falta provar emitidas e próprias no intervalo entre esse ponto e13/11. As linhas de tesourariaB3 são percentuais arredondados, não contagens; a data do título de capital costuma ser aprovação, e informationReceived é recebimento, não vigência.

TUPY: B3 retorna CVM6343/nome/ISIN compatíveis, mas CNPJ84.683.374/0003-00 versus cadastro84.683.374/0001-49. Pode ser filial do mesmo grupo cadastral; a fonte não foi associada automaticamente sem comprovação. O resultado histórico e identidadeFCA não são removidos por esse retorno.

Automob é a oportunidade temporal mais próxima: posição30/10/2026,37.886.057ON/próprias0, preço13/11. Ainda falta ponte documental dos14dias; B3 com rótulo25/04/2025 e percentual0,00% não a fornece. Para as45classes com posição30/09, o ledger mensal deoutubro mais evolução até13/11, ou representação primária equivalente de escopo completo, é informação específica adicional; o ano nominal de umFRE não resolve isso.

## Limitações e integridade

Conflitos de mesma data são requisitos financeiros/documentais legítimos, não corrigidos por tolerância. Livro de controlada/titularEletrobras associado à emissora é problema de escopo de evidência; as fontes foram retiradas apenas da conclusão positiva, preservando os arquivos. CampoB3 de aprovação/percentual insuficiente é limitação da fonte. Alterar um booleano de revisão seria erro de implementação se não representar a conclusão delimitada por documento/classe/intervalo.

A frente documental não alterou config, bundle ativo, pointers, documentos históricos ou relatórios globais; não executou cenários de produção. Todos os registros propostos são novos. Uma correção subsequente, solicitada pelo responsável central, alterou somente o parser `src/fcf/cvm_capital.py` e o novo `tests/test_capital9_xml.py` para reconhecer pacotes DFP antigos com envelope e ZIP interno, preservando identidade, unidade e seis contagens. O diagnóstico e seus21 testes pertinentes estão em `LEGACY_XML.md` e `legacy_xml_verification.json`. `findings.json` preserva a execução de origem e fonte real de cada anual, inclusiveIPE complementar. As imagens em `pages/manifest.json` e `pages/additional_manifest.json` são renderizações ligadas porhash aoPDF integral, sem editarPDF. Fontes grandes podem ser excluídas do pacote compacto desde que suas referências, URLs e hashes sejam preservados; nenhuma exclusão de arquivo do projeto foi feita.
