# Auditoria de identidade, capital e elegibilidade — etapa 7

Os ponteiros informados foram confirmados sem execução posterior não registrada. Baseline: `current: 20261114T002355_69c56deb`, `latest: 20261114T002438_a3819538`. Finais: `current: 20261114T013733_4f361a0d`, `latest: 20261114T013800_17da6c6b`. `current` é o **retrospectivo**, não uma avaliação atual.

As [execuções intermediárias desta auditoria](evidencias/etapa7/intermediate_runs.json) e seus hashes foram preservados, além dos snapshots usados no baseline. [Verificação final dos artefatos](evidencias/etapa7/artifacts_checked.json).

| Cenário | Medida | Antes | Depois |
| --- | --- | --- | --- |
| current | Universo consultável | 1219 | 1219 |
| current | FCF anual válido no universo | 478 | 478 |
| current | Capitalização validada no universo | 19 | 19 |
| current | Yield registrado no universo | 17 | 17 |
| current | Elegíveis comprovadas | 306 | 308 |
| current | Elegibilidade em revisão | 582 | 580 |
| current | Fora do ranking por evidência | 331 | 331 |
| current | Identidade de ação resolvida | 313 | 315 |
| current | Ação declarada, identidade pendente | 21 | 19 |
| current | Falta de cobertura de negociação | 561 | 561 |
| current | FCF entre elegíveis | 117 | 119 |
| current | Identidade entre elegíveis | 306 | 308 |
| current | Quantidades entre elegíveis | 127 | 128 |
| current | Preços entre elegíveis | 257 | 259 |
| current | Eventos entre elegíveis | 20 | 20 |
| current | Vigência entre elegíveis | 127 | 128 |
| current | Capitalização entre elegíveis | 19 | 19 |
| current | Yield entre elegíveis | 17 | 17 |
| current | FCF ∩ identidade ∩ quantidades ∩ preços | 36 | 37 |
| latest | Universo consultável | 1219 | 1219 |
| latest | FCF anual válido no universo | 478 | 478 |
| latest | Capitalização validada no universo | 0 | 0 |
| latest | Yield registrado no universo | 0 | 0 |
| latest | Elegíveis comprovadas | 309 | 312 |
| latest | Elegibilidade em revisão | 52 | 49 |
| latest | Fora do ranking por evidência | 858 | 858 |
| latest | Identidade de ação resolvida | 313 | 316 |
| latest | Ação declarada, identidade pendente | 21 | 18 |
| latest | Falta de cobertura de negociação | 547 | 547 |
| latest | FCF entre elegíveis | 120 | 122 |
| latest | Identidade entre elegíveis | 309 | 312 |
| latest | Quantidades entre elegíveis | 124 | 127 |
| latest | Preços entre elegíveis | 272 | 275 |
| latest | Eventos entre elegíveis | 0 | 0 |
| latest | Vigência entre elegíveis | 0 | 0 |
| latest | Capitalização entre elegíveis | 0 | 0 |
| latest | Yield entre elegíveis | 0 | 0 |
| latest | FCF ∩ identidade ∩ quantidades ∩ preços | 37 | 39 |

[Matriz retrospectiva](evidencias/etapa7/matrix_after_current.csv), [matriz último fechamento](evidencias/etapa7/matrix_after_latest.csv), [causa principal e diagnóstico integral por CNPJ](evidencias/etapa7/primary_causes_by_company.csv).

As medidas de elegibilidade do antes foram reaplicadas aos snapshots antigos pela política nova, sem alterar suas execuções. O total consultável é um catálogo histórico CVM, não o número de ações negociáveis. Cadastro ativo isolado não basta; falta de cobertura ou ticker rejeitado não comprova ausência de ações. O retrospectivo usa fatos pertinentes à referência/pregão, sem aplicar cancelamento posterior como veto ao passado. Situações sem evidência continuam em revisão. Nenhum setor ou nome de companhia é excluído automaticamente.

## Causas principais mutuamente exclusivas

| Causa / grupo | Retrospectivo antes | Retrospectivo depois | Último antes | Último depois |
| --- | --- | --- | --- | --- |
| Elegibilidade na data | 913 | 911 | 910 | 907 |
| Documento e demonstração anual | 2 | 2 | 2 | 2 |
| FCO e CAPEX anuais | 187 | 187 | 187 | 188 |
| Quantidades, classes e escala | 74 | 75 | 77 | 77 |
| Preços compatíveis | 7 | 7 | 6 | 6 |
| Eventos no intervalo efetivo | 19 | 20 | 37 | 39 |
| Indicador completo | 17 | 17 | 0 | 0 |

Cada coluna soma o universo consultável, incluindo o estado completo. Elegibilidade agrega os motivos documentados de exclusão ou revisão; o motivo específico e a fonte estão por CNPJ no CSV, sem converter desconhecido em ausência. As consequências não entram novamente nessa contagem.

Os requisitos financeiros brutos permanecem disponíveis para diagnóstico. Para uma companhia fora do ranking por evidência, eles não constituem uma nova exigência de habilitação. Quando ainda faltam classe, posição ou pregão, o intervalo de eventos não está definido; primeiro é necessário obter esses componentes, sem exigir um histórico genérico de eventos.

## Correções comprovadas

O parser FCA aceita o ticker alfanumérico documental e normaliza caixa sem inferir classe pelo sufixo, preservando o original. B3SA3 e tgma3→TGMA3 foram recuperados nos dois anos; B1003 também foi recuperado documentalmente. A política3 migra snapshots locais e separa versão do parser, processamento, coleta e referência. Atualização é explícita, com TTL7dias, uma tentativa por ano, HTTP condicional e resguardo após falha; abrir telas não consulta a rede. [Migração e regressões](evidencias/etapa7/identity/README.md).

A coleta e importação de capital conservam fatos por identidade documental, classe, data, fonte e revisão. Todos os 47 grupos multidata encontrados no baseline foram preservados. Concordância permite usar uma posição com todas as fontes acessíveis; divergência na mesma data não é resolvida pela ordem de chegada. Revisões explícitas têm escopo documentado. O adaptador nativo XML/PDF recebe manifesto genérico, verifica identidade/escala/contagens e usa ITR somente para capital, sem inserir FCO/CAPEX trimestral. [Coleta genérica e limitações](evidencias/etapa7/capital/native/report.json).

O mercado distingue indisponível, parcial, completo e inválido. Zero no acumulador sem componentes deixou de ser classificado como capitalização completa não positiva. Zero completo comprovado continua inválido para o denominador. As causas são agrupadas por requisito; consequências e lista integral permanecem no JSON, CSV e detalhe. A causa principal conta cada companhia uma vez, nesta ordem: elegibilidade, identidade, documento anual, FCF, quantidades, preços, eventos, vigência, valor inválido e outros.

## Evidências novas e requisitos restantes

As candidatas atuais com os quatro componentes iniciais estão em [retrospectivo](evidencias/etapa7/candidates_after_current.csv) e [último fechamento](evidencias/etapa7/candidates_after_latest.csv), com intervalos, fontes e requisitos individuais. As coortes originais também foram preservadas. Não há novos yields completos; as melhorias de cobertura não substituem a comprovação temporal.

Tegma: DFP155185 v1, posição31/12/2025, nota19p64–65: 66.002.915ON emitidas e65.143ON em tesouraria, líquidas65.937.772. O CSV declarava65.143PN emitidas e tesouraria0; a correção é documental de campos, não fator de magnitude. O mensal próprio prova a tesouraria em dezembro; o transporte das emitidas até30/12 continua separado. B3: DFP154935 v1, nota12p76–77:5.266.500.000ON emitidas e231.938.708 em tesouraria; mensal próprio fecha231.938.709. A diferença de uma ação não foi ignorada. [Conclusões e fontes oficiais novas](evidencias/etapa7/research/RESEARCH.md), [manifesto com URLs e hashes](evidencias/etapa7/research/new_source_manifest.json).

TIM permanece sem composição da rubrica6.02.04 “Outros”35.095MIL. SãoMartinho mantém a abertura de caixa de plantio/tratos6.02.03 e a separação dos componentes de NovaEgito6.02.09; adições patrimoniais não são automaticamente desembolsos. As fontes oficiais novas não demonstraram a decomposição necessária. A devolução de capital6.02.08 já estava resolvida e não foi reapresentada como pendência. [Fila de rubricas, priorizada por mercado pronto e elegibilidade](evidencias/etapa7/accounting_queue.csv). Zeros válidos, nulos, hierarquias e compensações conservaram o tratamento da revisão anterior.

[Coorte original pendente, com intervalos por classe e informação faltante](evidencias/etapa7/original_candidates_after.csv). A revisão documental não encontrou posição exatamente no pregão nas19+37 candidatas originais. Os intervalos efetivos permanecem necessários: não foram criados por ano nominal, nem se aceitou resposta de API vazia como inexistência de eventos. Emitidas e tesouraria exigem prova própria até o fechamento; aprovação/divulgação não foi convertida em vigência. Falha do parser, fonte indisponível, conflito e ausência comprovada são registrados separadamente. O índice IPE recolhido em14/11 tinha Last-Modified08/11: não certifica publicações09–13/11 fora desse catálogo.

As novas coletas CVM/identidade e yfinance estão em [collection.json](evidencias/etapa7/collection.json) e [consulta adicional de tickers](evidencias/etapa7/collection_additional_tickers.json). Alguns preços são snapshots anteriores; pedido, pregão e coleta permanecem separados por classe. Não são apresentados como cotação atual apenas por reprocessamento.

A revisão B100 limita B1003 à eficácia comprovada de08/04/2026; a aprovação/divulgação31/03 não foi usada como início. O FCA original e ADMF3 em2025 foram conservados. Um comunicado04/02/2026 identifica ADMF3, mas não comprova sozinho todo o intervalo anterior; onde falta delimitação a identidade permanece em revisão. [Revisão temporal aplicada](evidencias/etapa7/identity/b100_period_review_registered.json).

## Resultados completos e diferenças

| Companhia | Cenário | Yield antes % | Yield depois % | Mudou |
| --- | --- | --- | --- | --- |
| TELEC BRASILEIRAS S.A. TELEBRAS | current | 2.508857903255048 | 2.508857903255048 | False |
| DEXXOS PARTICIPAÇÕES S.A. | current | 17.152946186506103 | 17.152946186506103 | False |
| M.DIAS BRANCO S.A. IND COM DE ALIMENTOS | current | 14.083967668100515 | 14.083967668100515 | False |
| EZ TEC EMPREEND. E PARTICIPACOES S.A. | current | 12.65736256707393 | 12.65736256707393 | False |
| BOA SAFRA SEMENTES S.A. | current | -13.494436981050349 | -13.494436981050349 | False |
| AERIS IND. E COM. DE EQUIP. PARA GER. DE ENG. S.A. | current | -137.4234672787134 | -137.4234672787134 | False |
| VITRU EDUCAÇÃO S.A. | current | 12.984766466547482 | 12.984766466547482 | False |
| MPM CORPÓREOS S.A. | current | 16.825345840977366 | 16.825345840977366 | False |
| PETROLEO BRASILEIRO S.A. PETROBRAS | current | 22.332227144739292 | 22.332227144739292 | False |
| AUTOMOB PARTICIPAÇÕES S.A. | current | 155.24652789724632 | 155.24652789724632 | False |
| LOG-IN LOGISTICA INTERMODAL S.A. | current | 11.099717164825856 | 11.099717164825856 | False |
| BARDELLA S.A. INDUSTRIAS MECANICAS EM RECUPERAÇÃO JUDICIAL | current | -1.6960594434678757 | -1.6960594434678757 | False |
| ALPARGATAS S.A. | current | 5.1643823875631885 | 5.1643823875631885 | False |
| RAIA DROGASIL S.A. | current | 2.5081602057456442 | 2.5081602057456442 | False |
| WEG S.A. | current | 1.8472228534677826 | 1.8472228534677826 | False |
| JALLES MACHADO S.A. | current | 13.456815319051957 | 13.456815319051957 | False |
| BRASILAGRO - CIA BRAS DE PROP AGRICOLAS | current | 3.1354932222644383 | 3.1354932222644383 | False |

[Memória integral dos yields completos](evidencias/etapa7/complete_yield_memories.json), [diferenças de componentes/documentos](evidencias/etapa7/changes.json), [comparação estruturada](evidencias/etapa7/comparison.json). Não há meta de resultados nem preservação forçada quando a fonte demonstra correção.
