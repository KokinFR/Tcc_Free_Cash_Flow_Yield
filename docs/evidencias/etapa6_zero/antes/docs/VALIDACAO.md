# Validação — etapa 6

Suíte final: **184 testes**, 0 falhas, 0 erros, 0 pulados. [Saída](evidencias/etapa6/tests_final.txt).

As execuções usam os arquivos reais preservados e novas evidências identificadas, sem substituir o numerador anual. Os 15 yields anteriores são comparados automaticamente com o baseline; TIM e Vale conservam as pendências contábeis sem nova prova. Matrizes de antes/depois possuem CNPJs únicos e interseções por conjunto, em vez de somas de coberturas.

As regressões de datas e seleção por pregão têm logs vermelhos e verdes em `evidencias/etapa6/`. O teste da auditoria garante que um caso resolvido continua na coorte original. A coleta real das 37 candidatas está preservada com snapshots e hashes.

## Navegador

- Processamento real current: 1219 companhias, 17 yields, execução anterior consultável durante o job
- current: cobertura CVM/B3, interseções recalculadas, ranking e matriz CSV integral conferidos
- current: auditoria consultavel da coorte original e datas separadas conferidas
- Processamento real latest: 1219 companhias, 0 yields, execução anterior consultável durante o job
- latest: cobertura CVM/B3, interseções recalculadas, ranking e matriz CSV integral conferidos
- latest: auditoria consultavel da coorte original e datas separadas conferidas
- Novas entradas conferidas por classe, capitalizacao recalculada e fontes documentais visiveis
- Technos e Dimed continuam pendentes com divergencias documentais explicitas
- 2W com DFC completa e observações de zero; TIM e Vale preservadas com suas pendências
- Móvel sem transbordamento e sem erros JavaScript

Erros JavaScript: 0. [Registro e snapshots verificados](evidencias/etapa6/browser.json).

- [01_process_current.png](evidencias/etapa6/telas/01_process_current.png)
- [01_process_latest.png](evidencias/etapa6/telas/01_process_latest.png)
- [02_coverage_current.png](evidencias/etapa6/telas/02_coverage_current.png)
- [02_coverage_latest.png](evidencias/etapa6/telas/02_coverage_latest.png)
- [03_audit_current.png](evidencias/etapa6/telas/03_audit_current.png)
- [03_audit_latest.png](evidencias/etapa6/telas/03_audit_latest.png)
- [03_ranking_current.png](evidencias/etapa6/telas/03_ranking_current.png)
- [03_ranking_latest.png](evidencias/etapa6/telas/03_ranking_latest.png)
- [04_memory_2w.png](evidencias/etapa6/telas/04_memory_2w.png)
- [04_memory_brasilagro.png](evidencias/etapa6/telas/04_memory_brasilagro.png)
- [04_memory_jalles.png](evidencias/etapa6/telas/04_memory_jalles.png)
- [04_memory_tim.png](evidencias/etapa6/telas/04_memory_tim.png)
- [04_memory_vale.png](evidencias/etapa6/telas/04_memory_vale.png)
- [04_new_00336701000104.png](evidencias/etapa6/telas/04_new_00336701000104.png)
- [04_new_60851615000153.png](evidencias/etapa6/telas/04_new_60851615000153.png)
- [05_mobile.png](evidencias/etapa6/telas/05_mobile.png)

Originais e arquivos das execuções anteriores tiveram seus hashes conferidos. [Baseline](evidencias/etapa6/baseline.json). [Resultados anteriores preservados](evidencias/etapa6/antes/docs/RESULTADOS.md). Não houve teste de carga nem certificação integral de todos os documentos do RAD.

Conferência reproduzível das entregas: `python scripts/verify_stage6_artifacts.py`. [Registro](evidencias/etapa6/artifacts_checked.json) e [manifesto SHA-256](evidencias/etapa6/manifest_sha256.json).
