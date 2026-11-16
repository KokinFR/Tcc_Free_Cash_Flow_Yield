# Validação — etapa 9

Execuções vinculadas: `current: 20261115T033937_36481ffc`, `latest: 20261115T034006_58923370`.

| Verificação | Estado para este par de execuções |
| --- | --- |
| Suíte e verificação estática | Aprovado para as execuções usadas |
| Navegador real | Aprovado para as execuções usadas |
| Integridade e recálculo financeiro | Aprovado para as execuções usadas |

| Registro da suíte | Valor observado |
| --- | --- |
| tests_run | 331 |
| failures | 0 |
| errors | 0 |
| skipped | 0 |
| passed | True |
| started_at | 2026-11-15T06:26:11.851710+00:00 |
| finished_at | 2026-11-15T06:26:19.382699+00:00 |

Um registro `passed` só é mostrado como aprovado quando corresponde aos IDs finais ou, para a suíte sem IDs, quando os hashes da implementação correspondem aos manifestos dos dois runs. Registros ausentes, reprovados ou de outra execução permanecem pendentes. A publicação não executa testes nem navegação.

[Log dos testes](evidencias/etapa9/tests_after.txt), [registro estruturado](evidencias/etapa9/tests_after.json), [navegador e telas](evidencias/etapa9/browser.json), [verificação financeira](evidencias/etapa9/financial_verification.json), [integridade do baseline e matrizes](evidencias/etapa9/artifacts_checked.json).

Os testes cobrem rubricas mistas, zero/nulo/compensações, identidade/período/coluna, abertura por componentes e contraprova de FCO; os testes de capital cobrem a associação documental, precisão, datas e formatos nativos. O navegador confronta apresentação e exportações com os registros das execuções. Esses controles detectam erros de implementação e transporte, mas não substituem DFC, notas e evidência de caixa.

A revisão primária dirigida está **aprovada** e possui **3 contextos documentais** vinculados às anuais finais em [primary_scope_verification.json](evidencias/etapa9/accounting/primary_scope_verification.json). Ela não certifica os 72 yields anteriores como conjunto. A [comparação de assinaturas](evidencias/etapa9/old72_comparison.json) é prova de preservação/correção/retirada, com alcance distinto.

A verificação financeira usa os componentes efetivamente registrados para conferir aritmética e hashes e as contraprovas explicitamente incluídas em seu escopo. Aprovação desse arquivo não é apresentada como validação econômica universal. Ver os campos e casos do próprio relatório para o alcance exato. Os hashes yfinance do conteúdo descomprimido são distintos dos hashes físicos do gzip.

As tentativas anteriores de navegação foram preservadas. A primeira tentativa do par de conclusão parou em uma comparação de URLs com acentos; o teste passou a comparar a representação normalizada pelo navegador, sem alteração da aplicação nem dos dados financeiros. A execução seguinte aprovou as verificações. A [resolução dos estados de pesquisa](evidencias/etapa9/research_resolution.json) atualizou 35 registros textuais que já tinham requisitos comprovados, preservou o histórico e não alterou as assinaturas financeiras entre os dois últimos pares de execuções.

Reprodução após coleta/registro autorizados: `.venv/Scripts/python.exe scripts/run_stage9_batch.py --label NOVO_LOTE`, `scripts/test_stage9.py`, `scripts/validate_stage9_browser.py` e `scripts/report_stage9.py`. A geração deste documento apenas lê os runs preservados e publica auditoria; não recolhe nem altera capital, preços ou revisões ativas.
