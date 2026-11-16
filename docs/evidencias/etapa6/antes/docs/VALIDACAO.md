# Validação — etapa 5

Suíte final: **161 testes**, 0 falhas, 0 erros, 0 pulados. [Saída](evidencias/etapa5/tests_final.txt).

As execuções usam os arquivos reais preservados e novas evidências identificadas, sem substituir o numerador anual. Os quatro yields anteriores são comparados automaticamente com o baseline; TIM e Vale conservam as pendências contábeis sem nova prova. Matrizes de antes/depois possuem CNPJs únicos e interseções por conjunto, em vez de somas de coberturas.

A primeira tentativa encontrou `missing_information=null` ao montar a matriz e abortou sem publicar resultado; os snapshots anteriores continuaram consultáveis. O caso foi minimizado, reproduzido em teste e corrigido. [Tentativa preservada](evidencias/etapa5/processing_attempt_error.json), [regressão vermelha](evidencias/etapa5/diagnostics_research_null_red.txt), suíte final acima. O roteiro passou a reconhecer imediatamente o estado de falha, além da conclusão.

## Navegador

- Processamento real current: 1219 companhias, 15 yields, execução anterior consultável durante o job
- current: cobertura CVM/B3, interseções recalculadas, ranking e matriz CSV integral conferidos
- Processamento real latest: 1219 companhias, 0 yields, execução anterior consultável durante o job
- latest: cobertura CVM/B3, interseções recalculadas, ranking e matriz CSV integral conferidos
- Novas entradas conferidas por classe, capitalizacao recalculada e fontes documentais visiveis
- Technos e Dimed continuam pendentes com divergencias documentais explicitas
- 2W com DFC completa e observações de zero; TIM e Vale preservadas com suas pendências
- Móvel sem transbordamento e sem erros JavaScript

Erros JavaScript: 0. [Registro e snapshots verificados](evidencias/etapa5/browser.json).

- [01_process_current.png](evidencias/etapa5/telas/01_process_current.png)
- [01_process_latest.png](evidencias/etapa5/telas/01_process_latest.png)
- [02_coverage_current.png](evidencias/etapa5/telas/02_coverage_current.png)
- [02_coverage_latest.png](evidencias/etapa5/telas/02_coverage_latest.png)
- [03_ranking_current.png](evidencias/etapa5/telas/03_ranking_current.png)
- [03_ranking_latest.png](evidencias/etapa5/telas/03_ranking_latest.png)
- [04_memory_2w.png](evidencias/etapa5/telas/04_memory_2w.png)
- [04_memory_brasilagro.png](evidencias/etapa5/telas/04_memory_brasilagro.png)
- [04_memory_jalles.png](evidencias/etapa5/telas/04_memory_jalles.png)
- [04_memory_tim.png](evidencias/etapa5/telas/04_memory_tim.png)
- [04_memory_vale.png](evidencias/etapa5/telas/04_memory_vale.png)
- [04_new_02193750000152.png](evidencias/etapa5/telas/04_new_02193750000152.png)
- [04_new_07206816000115.png](evidencias/etapa5/telas/04_new_07206816000115.png)
- [04_new_08312229000173.png](evidencias/etapa5/telas/04_new_08312229000173.png)
- [04_new_10807374000177.png](evidencias/etapa5/telas/04_new_10807374000177.png)
- [04_new_12528708000107.png](evidencias/etapa5/telas/04_new_12528708000107.png)
- [04_new_20512706000140.png](evidencias/etapa5/telas/04_new_20512706000140.png)
- [04_new_26659061000159.png](evidencias/etapa5/telas/04_new_26659061000159.png)
- [04_new_35654688000108.png](evidencias/etapa5/telas/04_new_35654688000108.png)
- [04_new_42278291000124.png](evidencias/etapa5/telas/04_new_42278291000124.png)
- [04_new_61079117000105.png](evidencias/etapa5/telas/04_new_61079117000105.png)
- [04_new_61585865000151.png](evidencias/etapa5/telas/04_new_61585865000151.png)
- [05_mobile.png](evidencias/etapa5/telas/05_mobile.png)

Originais e arquivos das execuções anteriores tiveram seus hashes conferidos. [Baseline](evidencias/etapa5/baseline.json). [Resultados anteriores preservados](evidencias/etapa5/antes/docs/RESULTADOS.md). Não houve teste de carga nem certificação integral de todos os documentos do RAD.

Conferência reproduzível das entregas: `python scripts/verify_stage5_artifacts.py`. [Registro](evidencias/etapa5/artifacts_checked.json) e [manifesto SHA-256](evidencias/etapa5/manifest_sha256.json).
