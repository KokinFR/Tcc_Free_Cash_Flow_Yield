# Validação da revisão de zeros — etapa 6

| Medida | Resultado |
| --- | --- |
| Testes executados | 202 |
| Falhas | 0 |
| Erros | 0 |
| Ignorados | 0 |
| Chromium | True |
| Execuções anteriores e originais | SHA-256 preservados |
| Componentes de mercado | Iguais ao baseline |

[Registro integral dos testes](evidencias/etapa6_zero/tests_after.txt), [resultado estruturado](evidencias/etapa6_zero/tests_after.json), [navegador e telas](evidencias/etapa6_zero/browser.json), [reprodução visual anterior à correção](evidencias/etapa6_zero/browser_red.json), [regressão financeira antes da correção](evidencias/etapa6_zero/tests_rule_red.txt).

A regressão `tests/test_zero_impact.py` passa pela leitura de ZIP CSV, seleção anual, validade da demonstração, cálculo, ranking, API, filtros e exportações. Abrange zero ambíguo válido; valor relevante ambíguo; informação necessária ausente sem converter null em zero; DFC inteiramente zerada sem prova; aquisições/alienações líquidas zero; compensação entre filhos; FCF efetivamente zero no ranking; detalhe inteiro zero reconciliado; subtotal não zero incompatível. `tests/test_account_audit.py` verifica mensagens, classificação separada e precedência dos bloqueios. As condições usam os dados, sem fixar contagens reais no código.

Comandos: `.venv/Scripts/python.exe -m unittest discover -s tests`; incluir também `test_ipe_selection` em `docs/evidencias/etapa5/historical` para reproduzir a contagem integral. `node --check web/app.js`; `.venv/Scripts/python.exe scripts/validate_zero_browser.py`; `.venv/Scripts/python.exe scripts/report_zero.py`. A atualização dos relatórios é idempotente e não reescreve as execuções anteriores.

O navegador verifica o exemplo real em ambos os cenários, mensagens e classificação preservada, TIM não zero ainda bloqueada, CSV/JSON, ranking, metodologia e largura móvel. A leitura dos componentes anteriores compara documentos, FCO, FCFs anteriores, capitalização, classes/preços, capital original, checks e posições do ranking. Nenhum download foi atualizado para este ajuste contábil.
