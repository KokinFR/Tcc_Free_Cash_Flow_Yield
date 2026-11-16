# Auditoria de implementação: capital, classes e intervalos — etapa 5

Escopo: `market_batch.py`, `market.py`, `market_selection.py` e regressões em `tests/test_stage5_events.py`. Dados, configurações, fontes e snapshots anteriores não foram alterados por esta auditoria. As cópias anteriores dos três módulos estão em `events_code_*_before.py.txt`.

## Loop e hipóteses

O loop inicial `PYTHONPATH=src;tests .venv\Scripts\python.exe -m unittest tests.test_stage4_market -v` passou os 11 casos anteriores em 0,006 s. O novo loop usa o caminho real `build_evidence → validate_market`, com duas classes de ações e dados mínimos determinísticos. O primeiro ciclo novo teve quatro falhas e um erro, registrados em `events_code_red.txt`.

Antes das alterações, foram formuladas quatro hipóteses: seleção global da maior data eliminando outra classe; revisão ON aprovando PN; união de revisões consecutivas sendo recusada; posição posterior contaminando o corte histórico. Os quatro padrões foram confirmados. A investigação acrescentou os casos de fallback anual legacy, vigência por classe e posição intradiária.

## Condições e correções comprovadas

| Condição anterior | Correção | Limite preservado |
| --- | --- | --- |
| Maior `position_date` global conservava somente posições dessa data no latest | Seleciona a última posição não posterior ao alvo **para cada classe** | Duas posições da mesma classe/data continuam ambíguas; quantidades precisam reconciliar |
| Retrospectivo considerava todas as posições do documento, inclusive posteriores ao corte | Mesmo filtro por classe/data no retrospectivo | Posição corrente não substitui a posição histórica |
| Existência de posição futura em bundle impedia acrescentar quantidade anual legacy | O teste de existência também respeita o corte | A quantidade anual pode continuar conhecida, mas não passa a ser vigente no pregão recente |
| Evento era agregado por CNPJ/documento sem consultar `class_id`/ticker | Revisão explicitamente ON só cobre ON; ticker opcional também precisa corresponder | Classe sem revisão não herda a prova de outra |
| Uma única revisão precisava conter todo o intervalo global | Une revisões positivas e contíguas, por classe e no intervalo posição–pregão utilizado | Buraco na cobertura, resposta API vazia e revisão sem fonte/local/razão não são provas |
| Importador considerava todo segundo evento do mesmo documento duplicado | Chave inclui classe, ticker e limites do intervalo; posições também incluem data | Duplicatas do mesmo fato continuam rejeitadas |
| Vigência global ocultava posição futura explícita de uma classe no latest | Confere posição e limite de validade de cada classe | Classe futura não é usada retrospectivamente |
| Posição intradiária e preço de fechamento no mesmo dia eram tratados como simultâneos | `position_basis=intraday` ou `start_of_day` impede a dispensa automática | DFP anual de encerramento mantém a convenção documentada anterior; nenhum horário é inventado |

A união opera em dias civis porque as evidências de entrada usam posições e intervalos documentais diários. As extremidades são incluídas. Não são criados dias sem eventos por calendário de pregão. Uma revisão integral de todas as classes pode continuar resolvendo eventos mesmo que uma classe não tenha cotação: usa-se o pregão comum **somente como alvo da revisão**, e o bloqueio de preço permanece. Esse refinamento foi reproduzido em `events_no_quote_refinement_red.txt`; preserva o caso Vale e não fabrica preço para suas golden shares.

## Contrato documental reutilizável

Continua sendo utilizada a tabela `events`, com `cnpj`, `document_id`, `reference`, `from_date`, `to_date`, `status`, `source`, `location` e `reason`. `class_id` é opcional: ausente ou `*` significa revisão da companhia inteira; preenchido limita a prova à classe indicada. `ticker`, quando preenchido, restringe adicionalmente a correspondência.

Uma revisão genérica `status=verified` comprova apenas o gate de eventos; não prorroga, isoladamente, uma posição antiga. Para transportar quantidades sem alteração é necessário um registro explicitamente tipado `evidence_kind=capital_invariance`, com `quantities=["issued","treasury"]`, status verificado, fonte, localização e razão documental, cobrindo integralmente o intervalo daquela classe. Uma evidência somente de tesouraria é preservada, mas não resolve emitidas; aprovação de programa de recompra não comprova sua execução ou inexistência de movimentos.

O transporte por invariância não altera a quantidade, sua escala, precisão, data original ou o limite de validade originalmente informado. A decisão é recalculada a partir dos registros positivos. A posição precisa ser não posterior ao pregão no latest. `position_basis`, `position_time` e `position_timezone`, quando explícitos, são preservados por classe; posição intradiária no mesmo dia do fechamento exige prova do período restante. Nenhum campo de aprovação/divulgação é convertido automaticamente em vigência.

Campos novos na evidência gerada:

- `events_required_interval`: envelope dos intervalos efetivos utilizados, para compatibilidade.
- `events_required_intervals`: lista com `class_id`, `ticker`, `from_date`, `to_date` e `quote_date_basis`.
- `events_class_checks`: os mesmos identificadores/limites, `verified`, `mode` (`same_position`, `documented_review` ou `missing`), `reviews`, `capital_invariance_verified` e `capital_invariance_reviews`.
- `classes[].position_valid_to`: limite próprio de cada posição; metadata intradiária aparece somente quando fornecida.

`quote_date_basis=common_valuation_date_without_class_price` significa que a classe continua sem preço. Não entra valor zero e sua ausência de cotação continua bloqueando a capitalização.

## Regressões e replay real

Casos adicionais vermelhos estão em `events_future_class_red.txt`, `events_invariance_red.txt`, `events_legacy_future_red.txt` e `events_intraday_red.txt`. A suíte final relevante passou **112 testes**, zero falhas/erros/pulados; registro em `events_code_green.txt/json`. Os 15 casos novos cobrem os falsos positivos e falsos negativos, lacuna de cobertura, revisão genérica insuficiente, prova parcial de tesouraria e invariância completa.

`events_code_replay.py` reexecuta exclusivamente a composição/validação de mercado sobre os mesmos documentos, capital bruto, bundle e revisões congelados nos dois snapshots da etapa 4. Não coleta, não muda numerador e não grava novas execuções. `events_code_replay.json` inclui as contagens, diferenças por CNPJ, quatro yields preservados e os hashes finais dos módulos.

O replay abrange **1.219 companhias por cenário**. Sobre esses insumos antigos, as contagens e decisões permanecem iguais: current com sete gates de eventos, seis capitalizações e quatro yields; latest com zero capitalizações/yields. Nenhuma das 32 ou 37 candidatas recebe aprovação artificial por estas correções preventivas. Ganhos posteriores dependem de novas evidências documentais suficientes e devem ser atribuídos separadamente no processamento integral.

TIM e Vale conservam suas pendências anteriores; os valores de Petrobras, WEG, Jalles e BrasilAgro permanecem exatamente iguais. O código não procura eventos posteriores ao pregão para transportá-los ao passado, nem exige prova até a data de solicitação quando o último pregão ocorreu antes.
