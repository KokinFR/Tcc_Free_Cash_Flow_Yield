# Validação — etapa 4

Suíte final: **142 testes**, 0 falhas, 0 erros e 0 pulados. A suíte anterior de 104 testes permanece incluída. [Saída final](evidencias/etapa4/tests_final.txt).

Regressões sintéticas cobrem hierarquia e compensação de zero, valor ausente pertinente versus excluído, serialização de NaN, pertinência de DFC, interseções de conjuntos distintos, denominador B3, intervalo real de eventos, classe sem ações fora da tesouraria, cotação alternativa e posição futura. A 2W é conferência real de DFC completa. A deduplicação REVEE utiliza registros FCA preservados. Não foram fabricados dados nas telas.

Reproduções vermelhas/verdes e dados de entrada estão em `evidencias/etapa4/`. O cenário de ausência financeira é reproduzível por `probe_pipeline.py`. Os testes novos ficam em `tests/test_stage4_*.py`. Ambos os cenários foram processados com os arquivos reais/cache preservados, sem introduzir ITR/TTM.

## Navegador

- Processamento real current: 1219 companhias, 4 yields, execução anterior consultável durante o job
- current: cobertura CVM/B3, interseções recalculadas, ranking e matriz CSV integral conferidos
- Processamento real latest: 1219 companhias, 0 yields, execução anterior consultável durante o job
- latest: cobertura CVM/B3, interseções recalculadas, ranking e matriz CSV integral conferidos
- 2W com DFC completa e observações de zero; TIM e Vale preservadas com suas pendências
- Móvel sem transbordamento e sem erros JavaScript

Erros JavaScript: 0. [Registro](evidencias/etapa4/browser.json).

Uma tentativa de validação atingiu o prazo de 240 segundos enquanto o catálogo era lido. O job retrospectivo concluiu e seu resultado foi conferido; o roteiro foi retomado sem repetir esse processamento, com prazo maior para o cenário seguinte. O registro final identifica os dois snapshots efetivamente verificados.

- [01_process_current.png](evidencias/etapa4/telas/01_process_current.png)
- [01_process_latest.png](evidencias/etapa4/telas/01_process_latest.png)
- [02_coverage_current.png](evidencias/etapa4/telas/02_coverage_current.png)
- [02_coverage_latest.png](evidencias/etapa4/telas/02_coverage_latest.png)
- [03_ranking_current.png](evidencias/etapa4/telas/03_ranking_current.png)
- [03_ranking_latest.png](evidencias/etapa4/telas/03_ranking_latest.png)
- [04_memory_2w.png](evidencias/etapa4/telas/04_memory_2w.png)
- [04_memory_tim.png](evidencias/etapa4/telas/04_memory_tim.png)
- [04_memory_vale.png](evidencias/etapa4/telas/04_memory_vale.png)
- [05_mobile.png](evidencias/etapa4/telas/05_mobile.png)

Conferência das entregas: `python scripts/verify_stage4_artifacts.py` recalcula as 63 interseções de cada universo/cenário/fase, verifica os 1.219 CNPJs únicos, compara os CSVs exportados pelo navegador com os snapshots e confere os links locais. [Registro da conferência](evidencias/etapa4/artifacts_checked.json) e [manifesto SHA-256](evidencias/etapa4/manifest_sha256.json).

Originais e resultados anteriores preservados, com hashes conferidos. Não houve teste de carga, backtest ou certificação integral do RAD. [Validação anterior preservada](evidencias/etapa4/antes/docs/VALIDACAO.md).
