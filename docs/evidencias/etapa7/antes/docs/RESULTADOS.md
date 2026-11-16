# Revisão dos zeros declarados — etapa 6

Baseline: `current: 20261113T233440_0f5e1133`, `latest: 20261113T233951_5ad8ad63`. Novas execuções: `current: 20261114T002355_69c56deb`, `latest: 20261114T002438_a3819538`.

| Cenário | Medida | Antes | Depois |
| --- | --- | --- | --- |
| current | Companhias | 1219 | 1219 |
| current | FCFs validados | 433 | 478 |
| current | Capitalizações completas | 19 | 19 |
| current | Yields completos | 17 | 17 |
| current | Companhias com bloqueio do indicador | 1202 | 1202 |
| latest | Companhias | 1219 | 1219 |
| latest | FCFs validados | 433 | 478 |
| latest | Capitalizações completas | 0 | 0 |
| latest | Yields completos | 0 | 0 |
| latest | Companhias com bloqueio do indicador | 1219 | 1219 |

Os 17 yields retrospectivos do baseline mantêm documento, FCO, CAPEX, FCF, capitalização, preços, quantidades e posição no ranking. Não há novos yields. A regra foi definida pelas condições documentais, sem limite ou meta de resultados.

## Bloqueios corrigidos e classificação preservada

45 companhias por cenário tinham CAPEX não identificado como único bloqueio contábil, apesar de subtotal 6.02 e todos os detalhes declararem zero. A DFC selecionada tem conteúdo não zero e período válido; os recortes oficiais e hashes foram conferidos. Agora CAPEX = 0 e FCF = FCO, na precisão da fonte. A natureza econômica continua pendente onde a descrição é ambígua. [Diferenças individuais e bloqueios restantes](evidencias/etapa6_zero/financial_changes.csv); [memórias integrais das alterações](evidencias/etapa6_zero/financial_changes.json); [CSV original e manifesto das fontes](evidencias/etapa6_zero/external_inputs/manifest.json).

Advanced Digital Health (`10345009000198`, DFP81946 v2, referência 2018-12-31), exemplo “Variação do imobilizado e intangivel”, já tinha FCF R$ 159.000,00 validado. Seu zero de escala MIL contribuía com zero; “Dúvida” era um rótulo visual genérico, sem bloqueio financeiro. [Diagnóstico por companhia e fonte](evidencias/etapa6_zero/auditoria_diagnostico.json).

| Cenário | Zeros declarados | Zeros ambíguos | Ambíguos zero sem bloqueio próprio | Zeros com bloqueio próprio | Observações contábeis |
| --- | --- | --- | --- | --- | --- |
| current | 3273 | 990 | 985 | 5 | 3268 |
| latest | 3273 | 990 | 985 | 5 | 3268 |

[Matriz retrospectiva](evidencias/etapa6_zero/matrix_after_current.csv), [matriz último fechamento](evidencias/etapa6_zero/matrix_after_latest.csv), [observações e bloqueios por rubrica](evidencias/etapa6_zero/observations_and_blockers.csv).

As observações são itens de rubrica, não pendências financeiras da companhia. Uma rubrica sem bloqueio próprio não certifica a demonstração inteira nem libera os requisitos de mercado. A matriz mantém `issues` (bloqueios do indicador), `accounting_issues`, `accounting_observations` e os campos por conta `economic_decision`, `calculation_status`, `blocks_fcf`, `blocking_issues`, `zero_treatment` e `capex_contribution`. Não foram encontradas flags financeiras antigas derivadas apenas de `decision=ambiguous`; a apresentação de `zero_treatment` em pai com hierarquia inválida foi corrigida para priorizar o bloqueio real.

Erros de implementação corrigidos: bloqueio agregado por falta de rubrica incluída quando todo o detalhe e subtotal comprovam zero; rótulo “Dúvida” sem distinguir impacto; omissão de `zero_treatment` na matriz; indicação de zero sem impacto em pai inconsistente; contador de observações em memórias legadas sem o campo `blocks_fcf`. A revisão também impede perder a exigência de abertura bruta quando um pai líquido vira subtotal, e reconhece a classificação econômica de folhas cobertas para não criar um novo bloqueio em abertura válida. [Regressão do pai líquido antes da correção](evidencias/etapa6_zero/tests_net_parent_red.txt).

## Requisitos que permanecem

Zeros líquidos de aquisições e alienações continuam exigindo desembolsos brutos separados; compensações de sinais, hierarquias inconsistentes, valores necessários ausentes, revisão inválida e DFC inteiramente zerada sem comprovação continuam bloqueados. Um subtotal zero isolado não basta. Petróleo Lubrificantes do Nordeste (`07275159000168`, DFP155252) tem subtotal −R$ 25.000,00 com detalhes zero: permanece CAPEX não identificado. Zero é lido na escala declarada; não se supõe precisão maior que a fonte nem se aceitam compensações para demonstrar desembolso bruto.

TIM e Vale conservam seus requisitos anteriores. Technos e Dimed mantêm os conflitos documentais. As 37 candidatas anteriores do último fechamento continuam sem yield, sujeitas à conciliação do capital e dos eventos até o pregão. As novas liberações de FCF não completam esses requisitos. Identidade, capital, quantidades, preços e eventos tiveram seus componentes e verificações comparados e permanecem iguais. [Auditoria documental da etapa anterior](evidencias/etapa6/candidate_resolution.csv).

Limitações das fontes: o zero tem a precisão declarada (inclusive MIL), sem inferência de casas adicionais; rubricas líquidas não informam componentes brutos; um quadro sem detalhe não comprova CAPEX zero. O ajuste não resolve essas lacunas, conflitos documentais de capital nem a ausência de vigência/eventos nos provedores. Os requisitos específicos por companhia permanecem em `missing_evidence`, `source_research`, `issues` e nas memórias; exigem a informação documental descrita, não revisão manual genérica.

Pedido do reprocessamento: **2026-11-14**. Modo: **cached**, sem nova coleta de mercado. Pregões preservados: ['2026-11-12', '2026-11-13']. Coletas originais: 2026-11-14T01:57:43.398003+00:00 a 2026-11-14T01:58:17.460522+00:00. A data de execução não torna a cotação atual; pedido, pregão e coleta permanecem separados no JSON da execução e na matriz.

## Evidências e revisão externa

[Memórias dos yields completos](evidencias/etapa6_zero/complete_yield_memories.json), [memórias de todos os FCFs validados](evidencias/etapa6_zero/validated_fcf_memories.json), [comparação verificável](evidencias/etapa6_zero/revision.json), [diagnóstico inicial](evidencias/etapa6_zero/auditoria_diagnostico.md).

O pacote `AUDITORIA_ETAPA6_COMPACTA.zip` contém código, testes, interface, relatórios, matrizes e memórias; downloads grandes são referenciados por caminho, URLs disponíveis e SHA-256. Os arquivos continuam no projeto e o pacote integral da etapa anterior é preservado. O compacto permite conferir a revisão e executar testes sintéticos; reprocessar todo o universo requer os downloads referenciados.
