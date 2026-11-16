# Diagnóstico e resultados — etapa 4

Baselines preservados: `current: 20261113T151912_4e501acb`, `latest: 20261113T152100_8597062d`. A reprodução confirmou os números informados. Execuções finais: `current: 20261113T155704_72cd0900`, `latest: 20261113T160226_996e638f`.

| Cenário | Requisito | Antes | Depois |
| --- | --- | --- | --- |
| current | Universo CVM | 1219 | 1219 |
| current | FCF validado | 426 | 433 |
| current | Identidade | 313 | 313 |
| current | Quantidades | 130 | 130 |
| current | Preços de todas as classes | 257 | 257 |
| current | Eventos | 7 | 7 |
| current | Data do capital | 130 | 130 |
| current | Valor de mercado completo | 6 | 6 |
| current | Yield completo | 2 | 4 |
| latest | Universo CVM | 1219 | 1219 |
| latest | FCF validado | 426 | 433 |
| latest | Identidade | 312 | 313 |
| latest | Quantidades | 126 | 126 |
| latest | Preços de todas as classes | 272 | 272 |
| latest | Eventos | 0 | 0 |
| latest | Data do capital | 0 | 0 |
| latest | Valor de mercado completo | 0 | 0 |
| latest | Yield completo | 0 | 0 |

## Interseções reais e denominadores

Cada linha conta as mesmas companhias. Não se usa mínimo, soma ou produto das coberturas individuais.

| Fase / cenário | CVM | B3 vigente | FCF∩identidade∩quantidades∩preços (CVM / B3) | Yields / CVM | Yields / B3 |
| --- | --- | --- | --- | --- | --- |
| before / current | 1219 | 313 | 33 / 33 | 2 / 1219 (0,16%) | 2 / 313 (0,64%) |
| before / latest | 1219 | 313 | 34 / 34 | 0 / 1219 (0,00%) | 0 / 313 (0,00%) |
| after / current | 1219 | 313 | 36 / 36 | 4 / 1219 (0,33%) | 4 / 313 (1,28%) |
| after / latest | 1219 | 313 | 37 / 37 | 0 / 1219 (0,00%) | 0 / 313 (0,00%) |

No baseline retrospectivo, 33 companhias satisfazem os quatro requisitos; duas completam o yield e 31 têm somente `eventos_societarios_nao_verificados`, no intervalo entre 30 e 31/12/2025. No último fechamento, as 34 companhias com os quatro requisitos têm exatamente duas pendências: eventos e posição acionária sem vigência no pregão. Os conjuntos de 426 FCFs, 130 quantidades e 257 preços não são coincidentes.

Depois das correções, as interseções dos quatro requisitos são current: 36 companhias, latest: 37 companhias. Os grupos exclusivos e seus CNPJs estão nos arquivos de assinaturas e interseções.

No conjunto final retrospectivo, quatro yields estão completos e 32 companhias continuam bloqueadas somente por eventos. No último fechamento, todas as 37 da interseção continuam com eventos e vigência do capital pendentes.

## Frequências e sobreposições dos bloqueios finais

As categorias abaixo contam companhias, uma vez por categoria; uma companhia pode ter várias pendências. A frequência não representa quantidade de cálculos que seriam liberados por resolver apenas esse motivo.

| Cenário | Categoria | Companhias |
| --- | --- | --- |
| current | escala_quantidade_nao_verificada | 772 |
| current | identidade_ativo_classe_nao_verificada | 589 |
| current | cotacoes_compativeis_ausentes | 588 |
| current | capex_ambiguo | 451 |
| current | capex_nao_identificado | 443 |
| current | composicao_capital_ausente | 338 |
| current | sem_acao_b3_identificada_no_cadastro_da_data | 317 |
| current | eventos_societarios_nao_verificados | 307 |
| current | valor_mercado_nao_positivo_finito | 206 |
| current | classes_capital_nao_reconciliadas | 184 |
| latest | escala_quantidade_nao_verificada | 761 |
| latest | identidade_ativo_classe_nao_verificada | 574 |
| latest | cotacoes_compativeis_ausentes | 573 |
| latest | capex_ambiguo | 451 |
| latest | capex_nao_identificado | 443 |
| latest | composicao_capital_ausente | 333 |
| latest | sem_acao_b3_identificada_no_cadastro_da_data | 332 |
| latest | eventos_societarios_nao_verificados | 314 |
| latest | posicao_acionaria_nao_comprovada_no_fechamento_atual | 314 |
| latest | valor_mercado_nao_positivo_finito | 204 |

[Todas as frequências e condições geradoras](evidencias/etapa4/reason_origins_after.json); [sobreposições por par de categorias, cenário e universo](evidencias/etapa4/blocker_overlaps.csv). As combinações completas de requisitos estão em [grupos exclusivos](evidencias/etapa4/requirement_signatures.csv).

## As seis capitalizações completas do baseline

| Companhia | Documento | FCF BRL | Mercado BRL | Impedimentos ao yield |
| --- | --- | --- | --- | --- |
| TIM S.A. | 154688 | pendente | 50.974.181.991,48 | capex_ambiguo:6.02.04 |
| PETROLEO BRASILEIRO S.A. PETROBRAS | 155122 | 91.619.000.000,00 | 410.254.648.612,52 | nenhum |
| WEG S.A. | 154872 | 3.759.712.000,00 | 203.533.211.650,23 | nenhum |
| JALLES MACHADO S.A. | 159112 | pendente | 1.076.525.140,35 | capex_ambiguo:6.02.07 |
| BRASILAGRO - CIA BRAS DE PROP AGRICOLAS | 161221 | pendente | 1.814.993.558,14 | capex_ambiguo:6.02.02 |
| SAO MARTINHO S.A. | 157941 | pendente | 6.842.794.015,46 | capex_ambiguo:6.02.03, capex_ambiguo:6.02.08, capex_ambiguo:6.02.09 |

Petrobras e WEG têm numerador e denominador completos. TIM mantém Outros positivo de 35.095 MIL sem composição. Jalles tem plantações/aquisições de lavoura; BrasilAgro tem propriedades para investimento; São Martinho tem plantio/tratos, devolução de capital e ativos Nova Egito. As descrições e sua adequação ao escopo do CAPEX foram examinadas; ver [pesquisa contábil](evidencias/etapa4/accounting_notes.md). A validação de mercado não elimina pendência do numerador.

## Correções comprovadas

- Jalles e BrasilAgro receberam revisões específicas por documento/conta, com fontes anuais primárias que comprovam o CAPEX e sua ausência de dupla contagem. Não foi criada aprovação genérica de toda lavoura ou propriedade.
- Alienação pura deixa de ser confundida com aquisição apenas pela palavra INVESTIMENTOS; isso resolve outros cinco FCFs, inclusive negativos, sem mudar FCO/CAPEX declarados. [Mudanças por conta](evidencias/etapa4/fcf_changes.json).
- Identidade econômica duplicada da REVEE no FCA vigente: conserva os dois registros de origem sem contar duas ON.
- Revisões de eventos passam a cobrir o intervalo real entre posição e pregão, incluindo as duas extremidades; não se exige chegar a um dia solicitado posterior ao fechamento. Revisões irrelevantes não ocultam a pertinente.
- Uma classe integralmente em tesouraria não exige cotação nem cria intervalo de transporte fictício. Cotação inválida não mascara alternativa válida; datas explícitas por classe ou revisão não são sobrescritas por uma flag global.
- DFC com conteúdo útil chega ao analisador apesar de ausência em linha financeira alheia ao CAPEX. Nulos necessários permanecem pendentes; infinito não comprova conteúdo útil.
- Zero declarado genérico contribui zero e recebe observação. Compensações entre filhos e rubricas explicitamente mistas de aquisição/alienação sem abertura permanecem bloqueadas. A mera palavra líquido em um zero não cria o veto. Ausências não viram zero; NaN é preservado como ausência serializável, e overflow da soma permanece pendente mesmo quando há outro bloqueio.
- A matriz diferencia CAPEX identificado/provisório de validado; revisão contábil inválida ou duplicada impede declarar o componente validado.

Os testes de regressão foram executados vermelhos antes das alterações e verdes depois. Bugs sintéticos que não ocorrem no lote atual são identificados como preventivos; não lhes é atribuído ganho fictício de cobertura. [Mapa final motivo→condição](evidencias/etapa4/reason_origins_after.json), [mapa baseline](evidencias/etapa4/reason_origins.json), [auditoria de associação documental](evidencias/etapa4/pipeline_audit.json).

## Zero, ausência e o exemplo real

O exemplo é a 2W Ecobank, CNPJ 08773135000100, documento 162083, referência 31/12/2025. A DFC completa já validava FCO 5.997 MIL, aquisição 1.038 MIL e FCF 4.959 MIL antes das correções. Há também resgate financeiro 2.068 MIL, excluído do CAPEX; investimento total 1.030 MIL não substitui a aquisição. Os dois zeros genéricos não bloqueavam o caso. A companhia não tinha ação B3 vigente identificada no cadastro da referência. A correção acrescenta observação auditável e protege contra compensações; não apresenta esse FCF como aprovação nova.

## FCFs e empresas que passaram ao ranking

| Novo FCF validado | Documento | FCF BRL | Contas esclarecidas |
| --- | --- | --- | --- |
| SANSUY S.A. INDUSTRIA DE PLASTICOS | 154981 | -19.009.000,00 | 6.02.04 Venda de imobilizado e investimentos |
| BARDELLA S.A. INDUSTRIAS MECANICAS EM RECUPERAÇÃO JUDICIAL | 155860 | -196.000,00 | 6.02.02 Recebimento venda ativo imobilizado/investimento; 6.02.06 Recebimento venda imobilizado e investimentos |
| TIGRE S.A. PARTICIPAÇÕES | 155594 | 344.770.000,00 | 6.02.04 Baixas de investimentos, ativo imobilizado e intangível |
| MAGNESITA MINERAÇÃO S.A. | 72460 | 187.577.000,00 | 6.02.01 Vendas de imobilizado, investimento e intangível |
| COSAN LIMITED | 71923 | 1.630.643.000,00 | 6.02.08 Caixa recebido na venda de ativos imobilizado, intangível e investimentos |
| JALLES MACHADO S.A. | 159112 | 144.866.000,00 | 6.02.07 Plantações e aquisições de lavoura de cana-de-açúcar |
| BRASILAGRO - CIA BRAS DE PROP AGRICOLAS | 161221 | 56.909.000,00 | 6.02.02 Adições às propriedades para investimento |

| Cenário | Companhia | Yield (%) | Bloqueios anteriores |
| --- | --- | --- | --- |
| current | JALLES MACHADO S.A. | 13,46 | capex_ambiguo:6.02.07 |
| current | BRASILAGRO - CIA BRAS DE PROP AGRICOLAS | 3,14 | capex_ambiguo:6.02.02 |

## Pendências legítimas e último fechamento

As posições conciliadas continuam anuais. Não se transportam até 12/11/2026 sem posição e eventos pertinentes. A fonte CVM VLMO foi consultada e baixada: contém participações de vinculados, não o capital/tesouraria total; sua cobertura mensal encontrada não chega ao pregão. Não se soma essa tabela como ações da companhia. O FRE observado tem datas de composição vazias e não oferece livro atual completo de eventos. MarketCap/shares do Yahoo continuam diagnósticos, sem dupla contagem entre tickers. [Pesquisa de fontes atuais](evidencias/etapa4/latest_sources.md).

Ausência de ação B3 no cadastro da data é situação de mercado, não falha de coleta nem erro contábil. O universo CVM permanece inteiro; os denominadores B3 e CVM aparecem separadamente na tela. O numerador continua anual CVM. A política dos ZIPs antigos não certifica todas as reapresentações globais do RAD.

## Entregáveis

- current: [matriz CSV](evidencias/etapa4/matrix_after_current.csv), [matriz JSON](evidencias/etapa4/matrix_after_current.json), [resultados/justificativas CSV](evidencias/etapa4/results_current.csv).
- latest: [matriz CSV](evidencias/etapa4/matrix_after_latest.csv), [matriz JSON](evidencias/etapa4/matrix_after_latest.json), [resultados/justificativas CSV](evidencias/etapa4/results_latest.csv).
- [Interseções e CNPJs](evidencias/etapa4/intersections.json), [sobreposições de motivos](evidencias/etapa4/blocker_overlaps.csv), [grupos exclusivos de requisitos](evidencias/etapa4/requirement_signatures.csv).
- [Comparação estruturada](evidencias/etapa4/comparison.json), [validação](VALIDACAO.md), [memórias](MEMORIAS_REAIS.md).
