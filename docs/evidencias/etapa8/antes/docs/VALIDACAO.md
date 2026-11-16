# Validação — etapa 7

| Verificação | Resultado |
| --- | --- |
| Testes | 250 |
| Falhas | 0 |
| Erros | 0 |
| Ignorados | 0 |
| Navegador | True |
| Snapshots anteriores e originais | SHA-256 preservados |

[Log dos testes](evidencias/etapa7/tests_after.txt), [resultado estruturado](evidencias/etapa7/tests_after.json), [navegador e telas](evidencias/etapa7/browser.json), [integridade de fontes, matrizes e componentes](evidencias/etapa7/artifacts_checked.json). Regressões RED: [identidade/cache](evidencias/etapa7/identity/tests_red.txt), [capital/importação](evidencias/etapa7/capital/tests_before.txt), [falso zero de mercado](evidencias/etapa7/market_states_red.txt), [associação documental e prova de elegibilidade](evidencias/etapa7/document_binding_red.txt).

Os testes exercitam ZIP FCA real sintético (B3SA3, tgma3, controle e inválidos), migração/TTL/304/falha, coleta de capital anual+posterior, importação/idempotência/revisões/conflitos, falta de quantidade versus zero completo, elegibilidade histórica versus situação atual, causas exclusivas, zeros válidos/nulos/compensações e seleção anual. A suíte inclui os testes IPE preservados em docs/evidencias/etapa5/historical.

Comandos: `python -m unittest discover -s tests`; incluir `test_ipe_selection` no PYTHONPATH para a contagem integral. `node --check web/app.js`; `python scripts/validate_stage7_browser.py`; `python scripts/report_stage7.py`. Coletas e processamentos foram registrados, sem prometer testes ou consultas não executados.
