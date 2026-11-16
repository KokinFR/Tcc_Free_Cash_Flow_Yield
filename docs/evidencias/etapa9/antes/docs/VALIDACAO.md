# Validação — etapa 8

| Verificação | Resultado |
| --- | --- |
| tests_run | 293 |
| failures | 0 |
| errors | 0 |
| skipped | 0 |
| Navegador | Aprovado |
| Memórias completas | 72 |
| Fontes físicas e snapshots com hash conferido | 299 |
| Baseline/originais | SHA-256 preservados |
| Fatos de capital anteriores | 260 |

[Log integral dos testes](evidencias/etapa8/tests_after.txt), [resultado estruturado](evidencias/etapa8/tests_after.json), [navegador e telas](evidencias/etapa8/browser.json), [integridade](evidencias/etapa8/artifacts_checked.json).

Regressões: misturas financeiras/operacionais; rubricas zero/nulas/compensadas; fluxo anual e hierarquia; DFP/ITR nativos com múltiplos XMLs; unidade singular/capas; classe PN agregada versus PNA; vinculação CNPJ/CVM/documento e ISIN ACN; identidade fora do pregão; conflito de quantidade e rejeição por fato econômico mesmo sob outro hash/ID; validação sem gravação parcial; posições por data; preço BRL/splits/sessão concluída; preservação de documentos e componentes. Testes IPE preservados também integram a suíte.

Comandos executados e resultados nos logs: `.venv/Scripts/python.exe scripts/test_stage8.py`; `node --check web/app.js`; `.venv/Scripts/python.exe scripts/validate_stage8_browser.py`; `.venv/Scripts/python.exe scripts/verify_stage8_artifacts.py`; `.venv/Scripts/python.exe scripts/report_stage8.py`. A validação do navegador usa Chromium real, compara API/CSV/JSON com os arquivos das execuções, inspeciona ranking/detalhes/observações e verifica layout móvel.

Foram registradas 107 telas. Todas as novas entradas e as anteriores foram conferidas no navegador, incluindo casos com FCF negativo, zero declarado e conflitos documentais que continuam bloqueados. A primeira tentativa revelou uma premissa incorreta do teste: o painel de bloqueios só existe quando há bloqueios reais. O teste foi corrigido e reexecutado; os dois registros foram preservados. Não houve alteração financeira para satisfazer o teste.

A [verificação financeira independente](evidencias/etapa8/financial_verification.json) recalcula FCF, posições líquidas, capitalização e yield das memórias completas; confere os numeradores anteriores, os hashes das fontes e a permanência dos conflitos B3, Banco do Brasil e Gafisa. Os hashes do snapshot yfinance usam o JSON descomprimido; o hash do gzip físico é registrado separadamente.
