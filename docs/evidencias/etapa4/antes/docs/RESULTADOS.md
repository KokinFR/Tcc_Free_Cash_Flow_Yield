# Resultados e comparação — etapa 3

Base preservada: `20261113T125633_2493435b`. A reprodução inicial `20261113T132140_900f4a09` confirmou os números da etapa 2 e seus 73 testes. Execução retrospectiva final: `20261113T143446_359db4b7`; último fechamento: `20261113T143824_23bdb628`. Notebook e PDF originais tiveram hashes conferidos e permanecem intactos. Não houve limitação artificial de companhias aprovadas.

| Requisito | Antes | Retrospectivo final | Último fechamento |
| --- | --- | --- | --- |
| Universo por CNPJ | 1219 | 1219 | 1219 |
| FCF anual validado | 382 | 426 | 426 |
| Identidade de todas as classes | 308 | 313 | 312 |
| Quantidades e precisão reconciliadas | 4 | 130 | 126 |
| Escala comprovada | 4 | 130 | 126 |
| Data da posição no critério do cenário | não medido | 130 | 0 |
| Preço de todas as classes necessárias | 3 | 257 | 272 |
| Eventos/intervalo comprovado | 4 | 7 | 0 |
| Valores de mercado completos | 3 | 6 | 0 |
| Yields completos | 2 | 2 | 0 |
| Companhias pendentes | 1217 | 1217 | 1219 |

O numerador dos dois cenários continua na mesma DFP anual selecionada por companhia. `current` mantém o retrospectivo padrão; `latest` usa o último fechamento disponível e exige capital válido nesse pregão. As contagens de quantidade no cenário latest representam conciliação numérica da evidência, não vigência atual: esta é uma verificação independente. Identidade, preço e capital podem estar comprovados sem um yield completo.

No retrospectivo, a verificação da data documenta a posição anual; o transporte até o pregão anterior depende do requisito de eventos. No último fechamento, a data deve cobrir o pregão efetivo. A identificação de uma ação no cadastro também pode coexistir com pendência de identidade de outra classe.

## Melhorias e bloqueios efetivamente observados

Foram resolvidos 44 FCFs por regras reutilizáveis de descrição/contexto da DFC, sem liberar Outros genérico. A comparação por conta, valor bruto e decisão está em [capex_changes.json](evidencias/etapa3/capex_changes.json). Não se substituiu 6.02 por CAPEX nem o numerador por dados Yahoo.

A conciliação automática encontrou 129 companhias com emissão DFP/FRE exatamente coincidente, antes da precedência de revisões/importações. Ao todo, 130 têm quantidades/precisão reconciliadas. As posições automáticas continuam anuais; não foram projetadas até o último fechamento.

Novos valores de mercado retrospectivos não significam novos FCFs validados. Jalles Machado, BrasilAgro e São Martinho têm posição e preço na mesma data anual, mas rubricas de investimento ainda exigem definição documental. TIM continua com mercado completo e FCF provisório por Outros. Vale continua sem preço comprovado das golden shares e sem composição de Outras atividades de investimento.

| Companhia com mercado completo | Referência | FCF validado (R$) | Mercado (R$) | Yield (%) |
| --- | --- | --- | --- | --- |
| TIM S.A. | 2025-12-31 | pendente | 50.974.181.991,48 | pendente |
| PETROLEO BRASILEIRO S.A. PETROBRAS | 2025-12-31 | 91.619.000.000,00 | 410.254.648.612,52 | 22.332227 |
| WEG S.A. | 2025-12-31 | 3.759.712.000,00 | 203.533.211.650,23 | 1.847223 |
| JALLES MACHADO S.A. | 2026-03-31 | pendente | 1.076.525.140,35 | pendente |
| BRASILAGRO - CIA BRAS DE PROP AGRICOLAS | 2026-06-30 | pendente | 1.814.993.558,14 | pendente |
| SAO MARTINHO S.A. | 2026-03-31 | pendente | 6.842.794.015,46 | pendente |

## Coletas reais de preços

| Execução | Solicitadas | Rede | Tentativas | Atendidas | Cache | Malsucedidas | Não tentadas |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Lote inicial real | 431 | 431 | 432 | 363 | 0 | 68 | 0 |
| Repetição controlada | 431 | 0 | 0 | 363 | 431 | 68 | 0 |
| Validação pela tela | 431 | 10 | 10 | 363 | 421 | 68 | 0 |

São consultas lógicas por ativo, não cada HTTP interno do SDK. Atendimento/falha e cache se sobrepõem: uma falha pode ser recuperada do cache. A tela reconsultou dez falhas após expirar o cache de 30 minutos; os sucessos de seis horas não foram reconsultados. A biblioteca foi yfinance 1.8.0, em concorrência 1 e grupos de cinco. Nenhum novo 429 foi observado. Os cinco diagnósticos de marketCap/shares são separados e não alimentam o cálculo.

O primeiro lote teve 62 símbolos sem histórico, quatro séries sem cobertura de ajuste, um conflito de identidade e um HTTP 404 inicialmente classificado como transporte. Esse último tratamento foi corrigido para ausência de histórico sem repetição, conservando a observação inicial. No fechamento recente ainda faltam posições acionárias/eventos válidos: preços disponíveis não autorizam usar o capital anual como atual.

Os exemplos Petrobras, WEG, TIM e Vale tiveram preços Yahoo de 30/12/2025 compatíveis com RI/importações, com pequenas diferenças de representação. O preço usado continua identificado por fonte; os dados documentados mantêm precedência no mesmo pregão. Para esses exemplos, o último fechamento coletado foi 12/11/2026, pois 13/11 estava em curso.

## Universo e negociação

| Situação | Retrospectivo | Último fechamento |
| --- | --- | --- |
| Ações B3 identificadas na data | 313 | 313 |
| Sem ação B3 identificada no cadastro da data | 317 | 332 |
| Identidade ainda não resolvida | 583 | 569 |
| Somente units identificadas | 6 | 5 |

Ausência de mercado não exclui o emissor do universo nem é apresentada como erro contábil. Identidades de anos antigos não são inferidas do FCA recente. As fontes das cotações selecionadas, inclusive em companhias pendentes, foram:

| Provedor | Retrospectivo | Último fechamento |
| --- | --- | --- |
| brapi | 1 | 0 |
| documented_import | 3 | 0 |
| documented_review | 1 | 0 |
| yfinance | 264 | 282 |

## Pendências por requisito

Categorias contam companhias e se sobrepõem; a memória contém o motivo completo por classe/conta.

| Categoria | Antes | Retrospectivo | Último fechamento |
| --- | --- | --- | --- |
| capex_ambiguo | 502 | 458 | 458 |
| capex_conflito_de_sinal | 1 | 1 | 1 |
| capex_nao_identificado | 473 | 443 | 443 |
| classe | 306 | 57 | 42 |
| classes_capital_nao_reconciliadas | 305 | 184 | 188 |
| classes_duplicadas_ou_ausentes | 1 | 1 | 2 |
| composicao_capital_ausente | 338 | 338 | 333 |
| consolidado_sem_conteudo_aplicabilidade_nao_comprovada | 2 | 2 | 2 |
| conta_duplicada_mesmo_documento | 3 | 3 | 3 |
| cotacoes_compativeis_ausentes | 910 | 588 | 573 |
| dfc_documento_selecionado_ausente | 5 | 5 | 5 |
| dfc_individual_incompleta | 3 | 3 | 3 |
| dfc_integralmente_zerada_exige_comprovacao | 3 | 3 | 3 |
| entregas_mesmo_dia_referencias_distintas | 4 | 4 | 4 |
| escala_quantidade_nao_verificada | 1215 | 772 | 761 |
| eventos_societarios_nao_verificados | 305 | 307 | 314 |
| identidade_ativo_classe_nao_verificada | 911 | 589 | 575 |
| posicao_acionaria_nao_comprovada_no_fechamento_atual | 0 | 0 | 314 |
| quantidade | 305 | 184 | 188 |
| sem_acao_b3_identificada_no_cadastro_da_data | 0 | 317 | 332 |
| valor_mercado_incompleto_precos | 306 | 57 | 42 |
| valor_mercado_incompleto_quantidades | 305 | 184 | 188 |
| valor_mercado_nao_positivo_finito | 305 | 206 | 204 |

## Seleção anual e limite documental

Foram usados 17 arquivos DFP; universo 1219 CNPJs. O exercício não é fixo: as referências selecionadas distribuem-se por 17 anos. Há 4 seleções que reapresentam exercício anterior ao maior observado para a companhia. A escolha segue recebimento, com versão comparada dentro da referência.

| Exemplo de reapresentação anterior | Referência | Recebimento | Versão | Documento |
| --- | --- | --- | --- | --- |
| BIOMM S.A. | 2024-12-31 | 2026-04-17 | 2 | 156277 |
| BCO INDUSVAL S.A. | 2018-12-31 | 2020-04-17 | 3 | 92427 |
| AUTOMETAL S.A. | 2012-12-31 | 2014-06-25 | 3 | 39483 |
| SOLAR BEBIDAS S.A. | 2023-12-31 | 2026-03-31 | 2 | 155871 |

A fonte CVM atualiza continuamente os últimos cinco anos; os ZIPs históricos podem ficar fora dessa política. Selecionar corretamente entre os índices coletados não certifica todas as últimas entregas globais no RAD, nem reconstrói conteúdo substituído de versões antigas. Não houve coleta autenticada de envio ou backtest.

## Arquivos alterados e evidências

Novos módulos `src/fcf/yahoo.py`, `capital.py`, `market_service.py` e `market_selection.py`; integração em `market_batch.py`, `market.py`, `pipeline.py`, `api.py`, `cli.py` e `accounting.py`; dependência em `pyproject.toml`/`requirements.txt`; telas em `web/index.html`, `app.js` e `style.css`; testes da etapa 3 e scripts de pesquisa, navegador e relatório. Cache Yahoo foi acrescentado ao `.gitignore`. Os seis documentos solicitados e esta pesquisa foram atualizados; os originais acadêmicos não foram editados.

Validação final: **104 testes**, 0 falhas, 0 erros e 0 pulados. Navegador real com 13 capturas e sem erro JavaScript. [VALIDACAO.md](VALIDACAO.md).

[Comparação estruturada](evidencias/etapa3/comparacao.json) · [CSV retrospectivo completo](evidencias/etapa3/universo_retrospectivo.csv) · [CSV do último fechamento](evidencias/etapa3/universo_ultimo_fechamento.csv) · [Memórias reais](MEMORIAS_REAIS.md) · [Fontes e limites](FONTES.md).
