# Datas e frescura de cotações — etapa 6

Escopo: `yahoo.py`, `market_service.py`, desempate em `market_batch.py`, novo `market_clock.py` e `tests/test_stage6_dates.py`. Não foram alterados pipeline, API, interface, cálculo contábil ou fontes de capital por esta auditoria.

## Reprodução e correções

O primeiro loop novo teve quatro testes: dois falharam e um gerou erro (`dates_red.txt`). Confirmou-se que o fim de uma sessão anterior podia aprovar indevidamente a barra diária ainda em formação do dia corrente; a normalização agora exige o fim da sessão do mesmo dia e a margem já existente de 15 minutos. Também se confirmou que cache de janela ainda aberta podia atravessar a virada do dia local, mantendo cobertura antiga; a mudança do dia local força nova consulta quando a janela inclui o presente.

A normalização usa `America/Sao_Paulo`: 14/11/2026 às 01:49 UTC ainda corresponde a 13/11 às 22:49. O fim exclusivo `2026-11-14` inclui o dia local 13/11 e não é interpretado como falta de cobertura só porque o relógio UTC já virou. Essa regressão de fronteira passou antes e depois; não se atribui a ela bug inexistente.

Outro erro confirmado (`dates_quote_priority_red.txt`): duas cotações do mesmo fornecedor/pregão, mas de consultas feitas em dias diferentes, empatavam e a primeira observação permanecia selecionada. Após data e prioridade documental, o desempate agora usa o instante de coleta com fuso. Isso preserva o preço documentado prioritário e escolhe a proveniência mais recente entre observações equivalentes do mesmo fornecedor.

`collect_yfinance(..., modes=('latest',))` permite atualizar apenas o cenário solicitado. O default continua atendendo retrospectivo e latest. Há regressão de preservação literal dos quotes retrospectivos e dos demais campos do bundle. A nova versão de política gera chaves de cache diferentes; os arquivos antigos não são apagados.

Também foi reproduzido o caso de duas posições comprovadas, uma na referência anual e outra exatamente no pregão utilizado: selecionar automaticamente a data mais recente criava um transporte desnecessário. A seleção agora prefere, por classe, a posição exata do pregão quando possui precisão exata, fonte/local e contagens válidas. Caso contrário, mantém a última posição elegível. O recorte real da Telebras usa a tabela da página física 25 do relatório anual: o banco escriturador Bradesco identifica expressamente a posição de 30/12/2025, 83.575.912 ON, 193 ON em tesouraria, 18.407.491 PN e zero PN em tesouraria. Essas quantidades conciliam com a DFP selecionada. `dates_quote_position_red.txt` registra dois testes falhando antes; `telebras_same_quote_position_fixture.json` preserva o recorte. Não foi criada exceção por nome/CNPJ. Uma posição posterior ao pregão no latest continua rejeitada.

`market_date_audit` separa data solicitada, início UTC/local da execução, pregão efetivo, coleta UTC/local e modo da execução. `provider='cached'` é rotulado como `cached_snapshot`, mesmo se um snapshot novo estiver disponível. A auditoria é por CNPJ/classe/ticker: atualizar um subconjunto não torna as outras cotações atuais. Classes com quantidade líquida exatamente zero não exigem cotação. Não se certifica calendário B3 por dia da semana nem se declara que todo pregão anterior é inadequado.

O teste intermediário `dates_inside_run_refinement_red.txt` impediu que uma coleta realizada normalmente depois do início do job fosse confundida com cotação inválida. O instante continua visível em `collected_after_run_started`, sem criar bloqueio financeiro.

## Consulta real restrita

Uma consulta preliminar PETR3 confirmou fechamento de **13/11/2026** em vez do snapshot antigo de 12/11. A resposta e o snapshot estão registrados em `quotes_probe_petr3.json`. Ela é separada da estatística do lote abaixo.

`refresh_latest37.py` consultou as **37 candidatas e 48 ativos**, uma tentativa por símbolo, concorrência 1, pausas curtas e circuito de rate limit. O lote ocorreu em 14/11/2026, 01:57–01:58 UTC, correspondente a 13/11, 22:57–22:58 em São Paulo. Houve **48 consultas de rede, 48 tentativas, 48 atendidas, zero falhas e zero respostas de cache**.

- 43 classes retornaram fechamento de 13/11.
- BPAR3, BDLL3, BDLL4, CASN3 e CASN4 retornaram 12/11 mesmo depois da consulta recente.
- As 37 companhias continuam com preços de todas as classes e pregões coincidentes dentro de cada companhia.

Os cinco casos de pregão anterior são identificados como `prior_close_after_refresh`; não foram inventados preços para 13/11 e a resposta não certifica, sozinha, calendário ou ausência de negociação. As outras classes do universo que não foram consultadas no lote continuam identificadas individualmente como snapshots anteriores.

A coleta ocorreu em bundle de trabalho isolado. No final, somente `yfinance_quotes`, `yfinance_events`, `yfinance_collection` e `yfinance_last_network` foram transferidos para o bundle operacional, relendo sua versão mais recente. Assim, pesquisas de capital/eventos adicionadas durante a rede foram preservadas. O SHA dos quotes retrospectivos permaneceu igual (`quote_refresh_checks.json`); nenhum cenário global foi processado por este script.

## Evidências e teste final

- `quote_refresh_report.json`: consultas, parâmetros, símbolos, horários e estatísticas.
- `quote_refresh_checks.json`: integridade e escopo preservado.
- `quotes_latest37_after.json`: cotações selecionadas do lote.
- `quote_dates_candidates_after.json`: replay de mercado e auditoria por classe das 37 candidatas; não é nova execução integral.
- `data/yfinance/snapshots`, `responses` e `cache`: snapshots reais e envelopes com hashes, sem apagar observações antigas.
- `dates_green.txt/json`: **66 testes relevantes**, incluindo nove novos, aprovados sem falhas/erros/pulados.

A atualização de preços não fornece posição acionária nem livro de eventos. Os intervalos de capital precisam alcançar o pregão efetivo selecionado, agora 13/11 para a maioria das candidatas. Nenhum requisito de capital foi dispensado em razão do sucesso da coleta.
