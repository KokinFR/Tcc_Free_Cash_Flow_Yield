# Validação - etapa 10

Par final: `current: 20261115T083709_7327e5f0`, `latest: 20261115T083740_ebceb69b`.

| Verificação | Estado para este par |
| --- | --- |
| Suíte e análise estática | Aprovado para as execuções usadas |
| API, exportações e navegador | Aprovado para as execuções usadas |
| Integridade e recálculo financeiro | Aprovado para as execuções usadas |

| Campo do registro da suíte | Valor observado |
| --- | --- |
| tests_run | 354 |
| failures | 0 |
| errors | 0 |
| skipped | 0 |
| passed | True |
| started_at | 2026-11-15T11:36:33.500732+00:00 |
| finished_at | 2026-11-15T11:36:41.619339+00:00 |

`passed` somente é exibido como aprovado com IDs finais compatíveis, ou, para suíte sem IDs, quando seus hashes de implementação correspondem aos manifestos dos dois runs. Artefato ausente, reprovado ou vinculado a outro par permanece pendente. O gerador não executa os testes nem navega.

[Testes estruturados](evidencias/etapa10/tests_after.json), [log](evidencias/etapa10/tests_after.txt), [API/CSV/JSON/ranking/detalhes e telas](evidencias/etapa10/browser.json), [verificação financeira](evidencias/etapa10/financial_verification.json), [integridade do baseline e matrizes](evidencias/etapa10/artifacts_checked.json).

A validação aritmética usa os componentes registrados. Fontes anuais CVM e evidência documental continuam necessárias para natureza e caixa. A preservação de assinaturas dos yields anteriores não certifica todas as suas rubricas. Hash do snapshot yfinance descomprimido é diferente do hash físico do gzip. Zero e nulo, conta-pai e descendente, valores de caixa e adições patrimoniais permanecem distintos.

## Implementação e alcance

O classificador exige abertura de natureza e caixa para agregados de uma entidade; nomes como “Participações” ou “Investimentos, imobilizados” não bastam para incluir ou excluir o valor inteiro. A comparação dirigida examinou 9395 contas, encontrou 11 decisões alteradas e 0 companhias com FCF disponível no baseline afetadas. [Escopo da comparação](evidencias/etapa10/classifier/scope.json), [regressões antes](evidencias/etapa10/classifier/red.txt) e [depois](evidencias/etapa10/classifier/green_final.txt).

O extrator de formulários mensais separa titulares e páginas de continuação, preserva conflitos entre saldos e declarações de operações, distingue zero de ausência e usa o mês declarado em vez da data de entrega. Foram reconhecidas posições próprias em 60 companhias; esses registros não comprovam ações emitidas nem estendem uma posição de outubro ao pregão de novembro. [Fatos extraídos](evidencias/etapa10/latest/monthly_facts.json), [auditoria por companhia](evidencias/etapa10/latest/individual_audit.json).

O registrador distingue o SHA-256 do JSON descompactado da cotação do hash físico do arquivo gzip, preservando ambos sem alterar a cotação original. Há 2 regressões específicas de integridade da fonte na suíte registrada. [Registro da suíte e hashes de implementação](evidencias/etapa10/tests_after.json).

A primeira tentativa do verificador falhou ao comparar o cabeçalho CSV por causa do BOM. A correção ajustou somente essa leitura; nenhum dado financeiro ou run foi alterado. [Tentativa preservada e diagnóstico](evidencias/etapa10/verifier_attempt1.json).

Pesquisa dirigida: [capital e verificação isolada](evidencias/etapa10/capital/verification.json), [cobertura contábil](evidencias/etapa10/coverage/RESEARCH.md), [TIM/AZTE](evidencias/etapa10/accounting/RESEARCH.md), [último fechamento](evidencias/etapa10/latest/RESEARCH.md). Cada dossiê delimita as fontes/páginas e o que ainda falta; tentativas sem documento útil são preservadas e não viram prova de invariância.

Reprodução após coleta/registro: `.venv/Scripts/python.exe scripts/run_stage10_batch.py --label NOVO_LOTE`; depois testes e verificações dirigidos, seguidos de `scripts/report_stage10.py --current-run ID --latest-run ID`. Os IDs explicitados precisam corresponder aos ponteiros atuais. O gerador só lê runs preservados e escreve relatórios; não coleta nem modifica capital, preços ou revisões ativas.

Os coletores e renderizadores desta etapa usam as dependências de auditoria registradas em [requirements-audit.txt](../requirements-audit.txt). As versões efetivamente utilizadas, inclusive PyMuPDF, PDFium e Playwright, estão em [runtime_environment.json](evidencias/etapa10/runtime_environment.json). O compacto não embute o ambiente nem o navegador.
