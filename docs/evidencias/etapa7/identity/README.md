# Cadastro FCA: parser e atualização

Foram reprocessados os ZIPs FCA 2025 e 2026 preservados, sem rede. A operação e a comprovação dos hashes estão em [migration_local.json](migration_local.json). Os arquivos de diagnóstico rejeitados pelo parser anterior foram copiados em `excluded_before_2025.json` e `excluded_before_2026.json`.

O cadastro passou de 868 para 873 registros de ativos, cobrindo 341 CNPJs distintos no conjunto dos dois anos, antes 339. Isso não é uma contagem de ações negociáveis nem de companhias elegíveis no ranking. Capital e preços ficaram iguais na migração.

| Companhia / CNPJ | Fonte 2025 | Fonte 2026 | Original / consulta | Espécie documental |
| --- | --- | --- | --- | --- |
| B3 / 09346601000125 | FCA144895 v1, referência 2025-01-01 | FCA158175 v2, referência 2026-01-01 | B3SA3 / B3SA3 | ON |
| Tegma / 02351144000118 | FCA148769 v1, referência 2025-01-01 | FCA156431 v1, referência 2026-01-01 | tgma3 / TGMA3 | ON |
| 52270350000171 | identidade anterior já existente no ano 2025 | FCA157788 v6, referência 2026-01-01 | B1003 / B1003 | ON |

A regra admite prefixo de quatro posições alfanuméricas com ao menos uma letra e um ou dois dígitos finais. A espécie e a classe vêm de `Valor_Mobiliario` e `Sigla_Classe_Acao_Preferencial`; o sufixo do ticker não as determina. `N/A`, `ADR`, números avulsos, valores vazios e sintaxe inválida não geram consultas. O campo original permanece em `ticker_original`, inclusive quando convertido para maiúsculas. Os rejeitados preservam documento, referência, versão, fonte, hash e causa.

As referências originais dos ZIPs são:

- [CVM FCA 2025](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FCA/DADOS/fca_cia_aberta_2025.zip), SHA-256 `62877519e3543a568b64f8bd5ea8c956327ae9b21bb0cb0e7af901e94aa1f926`.
- [CVM FCA 2026](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FCA/DADOS/fca_cia_aberta_2026.zip), SHA-256 `b24da0981f891532bb7d3068bf714f93d76c3a0cdf0ecb16badbab52b7081917`.

`coverage_policy=3` e `parser_version=fca-identity-v3` são independentes da coleta. `parsed_at` registra o processamento; `collected_at` só é informado quando há coleta remota conhecida. No legado, `retrieved_at` misturava processamento e coleta: seu conteúdo permanece em `legacy_retrieved_at` e não foi promovido a uma data de coleta comprovada. `source_reference`, `source_version`, `source_document_id` e `source_trading_from/to` preservam a abrangência documental. O limite anual de cobertura continua intersectado com as datas declaradas de negociação; ele não é a data da posição acionária.

`ensure_identity_registry` migra políticas antigas usando snapshots locais. Uma atualização explícita permite conferir o arquivo remoto quando estiver vencido, por padrão após sete dias; tem uma tentativa por ano, HTTP condicional quando existem ETag/Last-Modified e intervalo de seis horas entre falhas, com opção explícita de forçar nova tentativa. Uma resposta 304 atualiza a data de conferência, sem inventar uma nova coleta de bytes. Falha preserva o cadastro e registra erro. A função não é chamada ao abrir telas; `collect_yfinance` a utiliza na ação de atualização e retorna `identity_registry` com a ação de cada ano (`reused`, `reprocessed`, `refreshed` ou `unavailable`), tentativa de rede e resultado da atualização.

Reprocessar um ano substitui apenas seus registros FCA gerenciados; revisões oficiais e importações externas do mesmo período não são apagadas. Os ZIPs anteriores, o histórico de manifestos e os resultados do parser por SHA/versão permanecem preservados.

[RED anterior](tests_red.txt) e [GREEN direcionado](tests_green.txt): dez testes novos cobrem a coleta pública com ZIP sintético, a espécie independente do sufixo, o original minúsculo, rejeições, idempotência, preservação de fonte externa, migração offline, atualização no mesmo ano, 304, falha, controle de tentativas, hash corrompido e integração com `collect_yfinance`. O conjunto dirigido incluindo regressões anteriores executou 63 testes, sem falhas, erros ou ignorados.

## Eficácia documental do ticker B1003

Uma revisão posterior encontrou que o FCA2026 preserva a data de listagem de 28/02/2025 na linha B1003. Essa data não prova a vigência do novo código. O fato relevante de 31/03/2026 declara expressamente a eficácia de **B1003 em 08/04/2026**, para ações ordinárias. A aprovação em 31/03 e a AGOE convocada para 30/04 são mantidas separadas. [Revisão registrada e testes de fronteira](b100_period_review_registered.json); [PDF oficial e metadados](../research/b100_ticker_evidence.json).

O adaptador reutilizável `identity_period_reviews` é aplicado por `assets_at` e pelo planejador de consultas yfinance. Ele conserva os ativos FCA originais, acrescenta `original_identity` e as provas da revisão nas cópias selecionadas, exige data de eficácia documental e não resolve revisões conflitantes por ordem de entrada. A migração cadastral preserva essas revisões. Períodos anteriores com outro código só são aceitos quando possuem sua própria prova delimitada; classe e espécie não são deduzidas do sufixo.

No caso real, o FCA2025 ADMF3 continua disponível para 31/12/2025; B1003 é selecionado desde 08/04/2026. Para 07/04/2026 o cadastro declara ação, mas este conjunto de provas não resolve a identidade vigente: o comunicado de 04/02 imprime ADMF3 nessa data, sem declarar literalmente todo o período até 07/04, e o ato de 31/03 não imprime o código anterior. Nenhum período anual de ADMF3 foi fabricado para 2026. Uma fonte que delimite o período anterior poderá complementar a revisão.

Seis regressões adicionais cobrem 07/04 versus 08/04, período anterior documental sintético, ausência de eficácia sem usar aprovação como substituta, conflito entre revisões, preservação durante migração e planejamento temporal das consultas. [RED do adaptador](tests_period_red.txt). O conjunto dirigido atualizado executou **69 testes**, sem falhas, erros ou ignorados; o módulo novo tem **16 testes**.

Recuperar uma identidade não comprova quantidade, preço, eventos nem yield. Não foi alterado nenhum FCO ou CAPEX nessa frente.
