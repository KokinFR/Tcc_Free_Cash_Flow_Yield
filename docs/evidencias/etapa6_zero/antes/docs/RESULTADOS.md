# Capital e eventos — etapa 6

Baseline: `current: 20261113T200045_842b7957`, `latest: 20261113T200402_798341cd`. Execuções finais: `current: 20261113T233440_0f5e1133`, `latest: 20261113T233951_5ad8ad63`.

| Cenário | Requisito | Antes | Depois |
| --- | --- | --- | --- |
| current | Universo | 1219 | 1219 |
| current | FCFs validados | 433 | 433 |
| current | Valor de mercado | 17 | 19 |
| current | Yields completos | 15 | 17 |
| current | Identidade | 313 | 313 |
| current | Quantidades conciliadas | 130 | 130 |
| current | Escala e precisão | 130 | 130 |
| current | Preços completos | 257 | 257 |
| current | Eventos comprovados | 18 | 20 |
| current | Vigência do capital | 130 | 130 |
| current | FCF ∩ identidade ∩ quantidades ∩ preços | 36 | 36 |
| latest | Universo | 1219 | 1219 |
| latest | FCFs validados | 433 | 433 |
| latest | Valor de mercado | 0 | 0 |
| latest | Yields completos | 0 | 0 |
| latest | Identidade | 313 | 313 |
| latest | Quantidades conciliadas | 126 | 126 |
| latest | Escala e precisão | 126 | 126 |
| latest | Preços completos | 272 | 272 |
| latest | Eventos comprovados | 0 | 0 |
| latest | Vigência do capital | 0 | 0 |
| latest | FCF ∩ identidade ∩ quantidades ∩ preços | 37 | 37 |

## Data solicitada, pregão e coleta

No baseline, 12/11/2026 não era um corte fixo configurado. O pedido era 13/11/2026; o processamento usou snapshots coletados antes do encerramento da sessão de 13/11 e selecionou 12/11. Esses preços eram preservados, não uma nova cotação atual na execução noturna. [Datas originais por classe](evidencias/etapa6/date_audit_before.json).

| Fato da execução final | Valor |
| --- | --- |
| Pedido | 2026-11-13 |
| Execução UTC | 2026-11-14T02:39:12.933943+00:00 |
| Execução São Paulo | 2026-11-13T23:39:12.933943-03:00 |
| Pregões utilizados no universo | ['2026-11-12', '2026-11-13'] |
| Coleta iniciada UTC | 2026-11-14T01:57:43.398003+00:00 |
| Coleta encerrada UTC | 2026-11-14T01:58:17.460522+00:00 |
| Modo de processamento | cached_snapshot |
| Ativos no escopo da coleta | 48 |

A coleta remota desta etapa consultou 37 companhias/48 ativos: 43 classes retornaram 13/11 e cinco retornaram 12/11 (BPAR3, BDLL3, BDLL4, CASN3, CASN4), mesmo com nova consulta. Isso não prova falha nem negociação em um dia sem barra; registra o último preço retornado. Os ativos fora desse escopo conservaram seus snapshots e são identificados individualmente. Não foi presumido calendário por dia da semana. [Auditoria final de datas](evidencias/etapa6/date_audit_after.json).


## Candidatas e intervalos reais

Foram reproduzidos os 1.219 CNPJs de cada matriz da etapa 5, com 21 candidatas retrospectivas (19 parciais e dois conflitos) e 37 no último fechamento. A coorte original permanece consultável mesmo quando uma pendência é resolvida. A data de aprovação ou entrega não foi convertida em vigência.

[Resolução por candidata, com documento, exercício, classes, quantidades exatas, datas, intervalo e lacuna específica](evidencias/etapa6/candidate_resolution.csv); [JSON integral](evidencias/etapa6/candidate_resolution.json).

| Cenário | CVM | Ações B3 identificadas | Yields / CVM | Yields / B3 |
| --- | --- | --- | --- | --- |
| current | 1219 | 313 | 17 (1,39%) | 17 (5,43%) |
| latest | 1219 | 313 | 0 (0,00%) | 0 (0,00%) |

## Conciliação prioritária das 37 candidatas atuais

A pesquisa validou **36 posições integrais, 47 classes**, usando pacotes nativos XML/PDF, notas e divulgações oficiais dos emissores. O parser exige identidade, documento, versão, referência, unidade, seis contagens, totais e limites; uma escala em conflito não é corrigida por magnitude. As posições são pontuais: não certificam a vigência até o pregão. O FCF permanece o da DFP anual.

A composição da EZTEC foi recuperada em notas/quadro explicitamente em unidades, preservando o conflito do resumo marcado Mil. Na Ourofino há emitidas exatas, mas falta tesouraria exata com data-base comprovada; valor contábil em reais e página sem data não substituem essa quantidade. [Método e fontes por CNPJ](evidencias/etapa6/latest/RESEARCH.md).

| Companhia | DFP / referência | FCF BRL | Posição utilizada | Pregões | Pendências |
| --- | --- | --- | --- | --- | --- |
| TELEC BRASILEIRAS S.A. TELEBRAS | 155551 / 2025-12-31 | 26.545.000,00 | 2026-09-30 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| ENERGISA S.A. | 155361 / 2025-12-31 | 421.394.000,00 | 2026-09-30 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| DEXXOS PARTICIPAÇÕES S.A. | 155652 / 2025-12-31 | 165.431.000,00 | 2026-09-30 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| PETRORECÔNCAVO S.A. | 155475 / 2025-12-31 | -134.914.000,00 | 2026-09-30 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| LIGHT S.A. | 155559 / 2025-12-31 | -1.033.959.000,00 | 2026-09-30 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| ENERGISA MATO GROSSO-DISTRIBUIDORA DE ENERGIA S/A | 155319 / 2025-12-31 | -374.136.000,00 | 2026-09-30 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| BCO ESTADO DO PARA S.A. | 155558 / 2025-12-31 | 309.835.000,00 | 2026-09-30 | 2026-11-12 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| M.DIAS BRANCO S.A. IND COM DE ALIMENTOS | 154936 / 2025-12-31 | 1.131.757.000,00 | 2026-09-30 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| EZ TEC EMPREEND. E PARTICIPACOES S.A. | 155329 / 2025-12-31 | 482.010.000,00 | 2026-09-30 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| RENOVA ENERGIA S.A. | 155951 / 2025-12-31 | -75.514.000,00 | 2026-09-30 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| TECHNOS S.A. | 155198 / 2025-12-31 | 14.496.000,00 | 2026-09-30 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| BOA SAFRA SEMENTES S.A. | 155657 / 2025-12-31 | -172.081.000,00 | 2026-09-30 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| AERIS IND. E COM. DE EQUIP. PARA GER. DE ENG. S.A. | 155464 / 2025-12-31 | -279.234.000,00 | 2026-09-30 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| ARANDU INVESTIMENTOS S.A. | 158493 / 2025-12-31 | 37.641.000,00 | 2026-09-30 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| AZZAS 2154 S.A. | 155271 / 2025-12-31 | 691.230.000,00 | 2026-09-30 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| OUROFINO S.A. | 155090 / 2025-12-31 | 52.597.000,00 | 2025-12-31 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| VITRU EDUCAÇÃO S.A. | 156065 / 2025-12-31 | 246.607.000,00 | 2026-09-30 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| MPM CORPÓREOS S.A. | 155269 / 2025-12-31 | 62.833.000,00 | 2026-09-30 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| PETROLEO BRASILEIRO S.A. PETROBRAS | 155122 / 2025-12-31 | 91.619.000.000,00 | 2026-09-30 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| AUTOMOB PARTICIPAÇÕES S.A. | 155654 / 2025-12-31 | 732.269.000,00 | 2026-10-30 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| LOG-IN LOGISTICA INTERMODAL S.A. | 155261 / 2025-12-31 | 397.892.000,00 | 2026-09-30 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| BIOMA EDUCAÇÃO S.A. | 155970 / 2025-12-31 | 44.969.000,00 | 2026-09-30 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| BICICLETAS MONARK S.A. | 155759 / 2025-12-31 | 59.226.000,00 | 2026-03-31 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| MAHLE METAL LEVE S.A. | 155377 / 2025-12-31 | 604.667.000,00 | 2026-09-30 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| BARDELLA S.A. INDUSTRIAS MECANICAS EM RECUPERAÇÃO JUDICIAL | 155860 / 2025-12-31 | -196.000,00 | 2026-09-30 | 2026-11-12 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| ALPARGATAS S.A. | 155116 / 2025-12-31 | 390.630.000,00 | 2026-09-30 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| AZEVEDO E TRAVASSOS S.A. | 155955 / 2025-12-31 | -687.824.000,00 | 2026-06-30 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| REDE ENERGIA PARTICIPAÇÕES S.A. | 155330 / 2025-12-31 | 14.286.000,00 | 2026-09-30 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| RAIA DROGASIL S.A. | 155035 / 2025-12-31 | 1.027.677.000,00 | 2026-09-30 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| CRUZEIRO DO SUL EDUCACIONAL S.A. | 155694 / 2025-12-31 | 732.900.000,00 | 2026-09-30 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| CIA SANEAMENTO DO PARANA - SANEPAR | 154938 / 2025-12-31 | 4.444.966.000,00 | 2026-09-30 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| CIA CATARINENSE DE AGUAS E SANEAM.-CASAN | 157963 / 2025-12-31 | -261.052.000,00 | 2026-09-30 | 2026-11-12 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| WEG S.A. | 154872 / 2025-12-31 | 3.759.712.000,00 | 2026-09-30 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| UNICASA INDÚSTRIA DE MÓVEIS S.A. | 155736 / 2025-12-31 | -10.943.000,00 | 2026-09-30 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| DIMED S.A. DISTRIBUIDORA DE MEDICAMENTOS | 155509 / 2025-12-31 | 313.018.000,00 | 2026-09-30 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| JALLES MACHADO S.A. | 159112 / 2026-03-31 | 144.866.000,00 | 2026-09-30 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |
| BRASILAGRO - CIA BRAS DE PROP AGRICOLAS | 161221 / 2026-06-30 | 56.909.000,00 | 2026-09-30 | 2026-11-13 | eventos_societarios_nao_verificados, posicao_acionaria_nao_comprovada_no_fechamento_atual |

[CSV individual das 37](evidencias/etapa6/latest37_audit.csv) contém classes, emitidas, tesouraria, líquidas, fonte/precisão, preço/moeda/ajustes/coleta e intervalo. A lacuna compartilhada é a ponte documental de eventos/tesouraria entre a posição comprovada e o fechamento usado; nenhuma ausência em API foi tomada como prova de invariância.


## Implementação e evidência

[Auditoria das condições, reproduções e regressões](evidencias/etapa6/audit_code.md). As correções de implementação e os fatos documentais são avaliados separadamente: suporte a um caso sintético não é apresentado como um yield real novo.

[Pesquisa retrospectiva](evidencias/etapa6/historical/findings.json); [pesquisa do último fechamento](evidencias/etapa6/latest/findings.json). Os documentos baixados, recortes e hashes ficam nas mesmas pastas. Dados sobre programas de recompra representam autorização/limites, e não execução diária; saldos de vinculados não representam capital total; cadastro atualizado não substitui data de posição. Dividendos em dinheiro não alteram quantidades por classe.

A posição documental exatamente no pregão dispensa transporte temporal. A Telebras tem posição do escriturador em 30/12; Bardella tem declarações anuais explícitas sobre emitidas e tesouraria. Fontes parciais não foram promovidas por ausência de eventos em API. [Registro das novas evidências e guardas](evidencias/etapa6/registered_evidence.json).

| Cenário | Conclusão documental | Companhias |
| --- | --- | --- |
| current | Suficiente no intervalo | 2 |
| current | Evidência parcial | 17 |
| current | Conflito entre fontes | 2 |
| latest | Evidência parcial | 37 |

Correções de implementação: validação do encerramento da sessão, cache na virada local, desempate pela coleta mais recente e seleção da posição documental que coincide com o pregão. As regressões e consultas reais estão na [auditoria de datas](evidencias/etapa6/quote_dates_audit.md). Os ganhos documentais e as correções preventivas são registrados separadamente.

## Novos yields

| Cenário | Companhia | Yield % |
| --- | --- | --- |
| current | TELEC BRASILEIRAS S.A. TELEBRAS | 2,51 |
| current | BARDELLA S.A. INDUSTRIAS MECANICAS EM RECUPERAÇÃO JUDICIAL | -1,70 |

## Pendências finais

| Cenário | Motivo nas candidatas originais | Companhias |
| --- | --- | --- |
| current | eventos_societarios_nao_verificados | 19 |

| Cenário | Motivo nas candidatas originais | Companhias |
| --- | --- | --- |
| latest | eventos_societarios_nao_verificados | 37 |
| latest | posicao_acionaria_nao_comprovada_no_fechamento_atual | 37 |

Requisito financeiro legítimo: comprovar emitidas e tesouraria, classe e escala compatíveis com o pregão. Limitação da fonte: documento ausente, alcance incompleto ou falta de data efetiva/dados posteriores. Erro de implementação: evidência pertinente rejeitada ou associada à classe/intervalo errado; as correções e testes estão na auditoria. A informação específica faltante por candidata está em `missing_evidence` e nas pesquisas por CNPJ.

## Capitalização completa sem yield

| Companhia | Documento anual | Mercado BRL | Requisito contábil pendente |
| --- | --- | --- | --- |
| TIM S.A. | 154688 | 50.974.181.991,48 | capex_ambiguo:6.02.04 |
| SAO MARTINHO S.A. | 157941 | 6.842.794.015,46 | capex_ambiguo:6.02.03, capex_ambiguo:6.02.09 |

TIM conserva a rubrica Outros de 35.095 MIL sem composição suficiente. São Martinho conserva plantio/tratos (mistura ativos de longo prazo e biológicos correntes) e aquisições Nova Egito (componentes de naturezas diferentes sem conciliação de caixa completa). A devolução de capital de 559 MIL foi analisada separadamente; não resolve as demais contas. [Investigação contábil e fontes](evidencias/etapa6/historical/accounting_findings.json).

## Technos e Dimed

Na Technos, a DFP e o informe de dezembro indicam 18.588 ON em tesouraria; a nota anual indica 3.628 e atribui 272.000 ações ao plano em 31/12. O informe registra 257.040 em 29/12; janeiro abre 18.588 e registra as 14.960 restantes em 08/01. A ponte localiza a divergência temporal, mas não comprova sozinha o efeito jurídico/econômico em 31/12. Não se presumiu retenção fiscal nem se escolheu um saldo por votação de fontes.

Na Dimed, DFP/nota anual indicam 1.692.866 ON; o informe de dezembro V2 fecha 3.214.734, mantidas na abertura de janeiro. A V1 superada declarava 2.854.734 sem operações. O aumento de capital de 31/12 sem emissão não resolve essa diferença de tesouraria. Ambas continuam pendentes de esclarecimento/reapresentação ou livro do escriturador pertinente ao corte. [Documentos, datas e valores por companhia](evidencias/etapa6/historical/findings.json).

## Matrizes e resultados

- current: [matriz CSV](evidencias/etapa6/matrix_after_current.csv), [JSON](evidencias/etapa6/matrix_after_current.json), [resultados e justificativas CSV](evidencias/etapa6/results_current.csv).
- latest: [matriz CSV](evidencias/etapa6/matrix_after_latest.csv), [JSON](evidencias/etapa6/matrix_after_latest.json), [resultados e justificativas CSV](evidencias/etapa6/results_latest.csv).
- [Comparação estruturada](evidencias/etapa6/comparison.json), [interseções por CNPJ](evidencias/etapa6/intersections.json), [memórias](MEMORIAS_REAIS.md), [validação](VALIDACAO.md).

Na aplicação, a página **Auditoria de capital** e `GET /api/audit?scenario=latest` apresentam a coorte original, dados anuais, classes, posições, preços, coleta e pendência específica. A matriz integral mantém todas as 1.219 companhias. O pacote externo chama-se `AUDITORIA_ETAPA6.zip`, com manifesto de hashes e identificação dos snapshots.
