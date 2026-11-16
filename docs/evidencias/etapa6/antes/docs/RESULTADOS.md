# Capital e eventos — etapa 5

Baseline: `current: 20261113T155704_72cd0900`, `latest: 20261113T160226_996e638f`. Execuções finais: `current: 20261113T200045_842b7957`, `latest: 20261113T200402_798341cd`.

| Cenário | Requisito | Antes | Depois |
| --- | --- | --- | --- |
| current | Universo | 1219 | 1219 |
| current | FCFs validados | 433 | 433 |
| current | Valor de mercado | 6 | 17 |
| current | Yields completos | 4 | 15 |
| current | Identidade | 313 | 313 |
| current | Quantidades conciliadas | 130 | 130 |
| current | Escala e precisão | 130 | 130 |
| current | Preços completos | 257 | 257 |
| current | Eventos comprovados | 7 | 18 |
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

## Candidatas e intervalos reais

Foram reproduzidos por CNPJ os 1.219 registros de cada matriz da etapa 4, com 32 candidatas retrospectivas e 37 no último fechamento. No retrospectivo, as 32 posições são de 31/12/2025 e o pregão é 30/12/2025; o transporte é para trás. O último fechamento usa pregão de 12/11/2026: 35 posições de 31/12/2025, Jalles de 31/03/2026 e BrasilAgro de 30/06/2026. A aprovação de um evento não foi convertida em data efetiva.

[Resolução por candidata, com documento, exercício, classes, quantidades exatas, datas, intervalo e lacuna específica](evidencias/etapa5/candidate_resolution.csv); [JSON integral](evidencias/etapa5/candidate_resolution.json).

| Cenário | CVM | Ações B3 identificadas | Yields / CVM | Yields / B3 |
| --- | --- | --- | --- | --- |
| current | 1219 | 313 | 15 (1,23%) | 15 (4,79%) |
| latest | 1219 | 313 | 0 (0,00%) | 0 (0,00%) |

## Implementação e evidência

[Auditoria das condições, reproduções e regressões](evidencias/etapa5/audit_code.md). As correções de implementação e os fatos documentais são avaliados separadamente: suporte a um caso sintético não é apresentado como um yield real novo.

[Pesquisa retrospectiva](evidencias/etapa5/historical/findings.json); [pesquisa do último fechamento](evidencias/etapa5/latest/findings.json). Os documentos baixados, recortes e hashes ficam nas mesmas pastas. Dados sobre programas de recompra representam autorização/limites, e não execução diária; saldos de vinculados não representam capital total; cadastro atualizado não substitui data de posição. Dividendos em dinheiro não alteram quantidades por classe.

A pesquisa retrospectiva combina as notas anuais de capital com informes individuais da **própria emissora** e, quando necessário, avisos oficiais. Esses informes não são a base consolidada de administradores/controladores usada na etapa anterior. A revisão é positiva e limitada a 30–31/12: não se usa ausência em uma API como prova. [Revisões registradas, fontes, páginas e hashes](evidencias/etapa5/registered_evidence.json); [revisão independente](evidencias/etapa5/latest/independent_review.md).

| Cenário | Conclusão documental | Companhias |
| --- | --- | --- |
| current | Evidência parcial | 19 |
| current | Suficiente no intervalo | 11 |
| current | Conflito entre fontes | 2 |
| latest | Evidência parcial | 37 |

A coleta passou a validar a assinatura PDF, além do status HTTP, e a selecionar a última reapresentação da competência correta. Uma rota oficial alternativa resolveu respostas HTML vazias; os arquivos e versões anteriores foram preservados. O informe Dimed reapresentado em fevereiro altera o movimento de dezembro, mas ainda diverge da posição anual. Isso impede tratar o conflito como resolvido pela mera troca de versão. [Investigação e limites atuais](evidencias/etapa5/latest/RESEARCH.md).

A integração da pesquisa também recebeu uma regressão para `missing_information=null`: ausência de lacuna documental não pode interromper a montagem da matriz. O campo é normalizado como lista vazia, sem tocar em valores financeiros ausentes ou convertê-los em zero.

## Novos yields

| Cenário | Companhia | Yield % |
| --- | --- | --- |
| current | DEXXOS PARTICIPAÇÕES S.A. | 17,15 |
| current | M.DIAS BRANCO S.A. IND COM DE ALIMENTOS | 14,08 |
| current | EZ TEC EMPREEND. E PARTICIPACOES S.A. | 12,66 |
| current | BOA SAFRA SEMENTES S.A. | -13,49 |
| current | AERIS IND. E COM. DE EQUIP. PARA GER. DE ENG. S.A. | -137,42 |
| current | VITRU EDUCAÇÃO S.A. | 12,98 |
| current | MPM CORPÓREOS S.A. | 16,83 |
| current | AUTOMOB PARTICIPAÇÕES S.A. | 155,25 |
| current | LOG-IN LOGISTICA INTERMODAL S.A. | 11,10 |
| current | ALPARGATAS S.A. | 5,16 |
| current | RAIA DROGASIL S.A. | 2,51 |

## Pendências finais

| Cenário | Motivo nas candidatas originais | Companhias |
| --- | --- | --- |
| current | eventos_societarios_nao_verificados | 21 |

| Cenário | Motivo nas candidatas originais | Companhias |
| --- | --- | --- |
| latest | eventos_societarios_nao_verificados | 37 |
| latest | posicao_acionaria_nao_comprovada_no_fechamento_atual | 37 |

Requisito financeiro legítimo: comprovar emitidas e tesouraria, classe e escala compatíveis com o pregão. Limitação da fonte: documento ausente, alcance incompleto ou falta de data efetiva/dados posteriores. Erro de implementação: evidência pertinente rejeitada ou associada à classe/intervalo errado; as correções e testes estão na auditoria. A informação específica faltante por candidata está em `missing_evidence` e nas pesquisas por CNPJ.

## Matrizes e resultados

- current: [matriz CSV](evidencias/etapa5/matrix_after_current.csv), [JSON](evidencias/etapa5/matrix_after_current.json), [resultados e justificativas CSV](evidencias/etapa5/results_current.csv).
- latest: [matriz CSV](evidencias/etapa5/matrix_after_latest.csv), [JSON](evidencias/etapa5/matrix_after_latest.json), [resultados e justificativas CSV](evidencias/etapa5/results_latest.csv).
- [Comparação estruturada](evidencias/etapa5/comparison.json), [interseções por CNPJ](evidencias/etapa5/intersections.json), [memórias](MEMORIAS_REAIS.md), [validação](VALIDACAO.md).
