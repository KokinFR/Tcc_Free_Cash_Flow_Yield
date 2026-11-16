# Resultados e comparação da etapa 2

Base anterior preservada: `20261113T115618_5d8058e2`. Nova execução: `20261113T125633_2493435b`, finalizada em `2026-11-13T15:56:33.581887+00:00`. Os números anteriores descrevem preenchimento e não constituem prova de correção. Notebook e TCC tiveram seus hashes conferidos: originais intactos.

| Medida | Antes | Depois |
| --- | --- | --- |
| Universo por CNPJ | 1219 | 1219 |
| FCFs preenchidos antes / validados depois | 386 | 382 |
| Companhias com ativos identificados | 1 | 308 |
| Quantidades conciliadas e escala/precisão comprovada | 1 | 4 |
| Preços para todas as classes necessárias | 1 | 3 |
| Valores de mercado completos | 1 | 3 |
| Yields completos | 1 | 2 |
| Companhias pendentes | 1218 | 1217 |

As métricas de mercado são independentes: preço disponível não comprova quantidade. “Ativos identificados” exige classes sem conflito, identificação CNPJ/CVM e evidência de vigência; o lote bruto FCA contém outros candidatos que permanecem não resolvidos. “Preços” exige todas as classes com quantidade fora da tesouraria e datas compatíveis, não apenas uma cotação.

## O que mudou e por quê

- **Correção:** TIM não utiliza mais o consolidado integralmente zerado. DFC individual da mesma identidade reconciliada ao PDF: FCO R$ 13.440.069.000. FCF aritmético R$ 8.898.574.000 permanece provisório, por falta da composição de Outros.
- **Revisão documental:** WEG inclui aquisições de imobilizado e intangível comprovadas na DFC completa; FCF R$ 3.759.712.000, yield aproximadamente 1,847223%.
- **Precisão:** Vale usa contagens exatas por classe da nota 29(a), preserva os valores sem precisão do CSV e bloqueia o total por 12 golden shares sem preço. Outras atividades de investimento 605 MIL continuam pendentes; Samarco é identificado separadamente como reparação.
- **Nova fonte automática:** FCA CVM gera identidades em lote. Não há associação por nome nem inferência de classe pelo sufixo. Candidatos com classe conflitante, ticker inválido, units ou vigência incompatível não geram total aprovado.
- **Nova integração de preços:** brapi v2, somente rawClose, snapshots e falhas registrados. Preços RI importados permanecem identificados como importação, com precedência explícita por data.

## FCFs anteriormente preenchidos agora bloqueados

| Companhia | FCF anterior (R$) | FCF novo | Pendências |
| --- | --- | --- | --- |
| TIM S.A. | 0,00 | pendente | capex_ambiguo:6.02.04 |
| RIO PARANAPANEMA ENERGIA S.A. | 0,00 | pendente | classe:ON:preco_ausente, classe:PN:preco_ausente, classes_capital_nao_reconciliadas, consolidado_sem_conteudo_aplicabilidade_nao_comprovada, dfc_documento_selecionado_ausente, escala_quantidade_nao_verificada, eventos_societarios_nao_verificados, quantidade:ON:valor_ausente, quantidade:PN:valor_ausente, valor_mercado_incompleto_precos, valor_mercado_incompleto_quantidades, valor_mercado_nao_positivo_finito |
| CIA CELG DE PARTICIPACOES - CELGPAR | 0,00 | pendente | classe:ON:preco_ausente, classes_capital_nao_reconciliadas, dfc_documento_selecionado_ausente, dfc_individual_incompleta, dfc_integralmente_zerada_exige_comprovacao, escala_quantidade_nao_verificada, eventos_societarios_nao_verificados, quantidade:ON:valor_ausente, valor_mercado_incompleto_precos, valor_mercado_incompleto_quantidades, valor_mercado_nao_positivo_finito |
| CLI SUL S.A. | 0,00 | pendente | consolidado_sem_conteudo_aplicabilidade_nao_comprovada, cotacoes_compativeis_ausentes, dfc_documento_selecionado_ausente, escala_quantidade_nao_verificada, identidade_ativo_classe_nao_verificada |
| SOLAR BEBIDAS S.A. | 1.640.494.000,00 | pendente | cotacoes_compativeis_ausentes, entregas_mesmo_dia_referencias_distintas, escala_quantidade_nao_verificada, identidade_ativo_classe_nao_verificada |

A queda da contagem não representa perda de companhias. Ela resulta da invalidação de campos anteriormente preenchidos e da separação entre aritmética provisória e FCF validado. O universo integral continua acessível.

## Pendências por motivo

Cada categoria conta companhias distintas; categorias se sobrepõem. A categoria `classe` é detalhada por companhia, incluindo ausência de preço, credencial, temporalidade e classe não negociada.

| Categoria | Antes | Depois |
| --- | --- | --- |
| capex_ambiguo | 502 | 502 |
| capex_conflito_de_sinal | 1 | 1 |
| capex_nao_identificado | 476 | 473 |
| classe | 0 | 306 |
| classes_capital_nao_reconciliadas | 0 | 305 |
| classes_duplicadas_ou_ausentes | 0 | 1 |
| composicao_capital_ausente | 338 | 338 |
| consolidado_sem_conteudo_aplicabilidade_nao_comprovada | 0 | 2 |
| conta_duplicada_mesmo_documento | 3 | 3 |
| cotacoes_compativeis_ausentes | 1218 | 910 |
| dfc_documento_selecionado_ausente | 0 | 5 |
| dfc_individual_incompleta | 0 | 3 |
| dfc_integralmente_zerada_exige_comprovacao | 0 | 3 |
| entregas_mesmo_dia_referencias_distintas | 4 | 4 |
| escala_quantidade_nao_verificada | 1218 | 1215 |
| eventos_societarios_nao_verificados | 0 | 305 |
| identidade_ativo_classe_nao_verificada | 1218 | 911 |
| quantidade | 0 | 305 |
| valor_mercado_incompleto_precos | 0 | 306 |
| valor_mercado_incompleto_quantidades | 0 | 305 |
| valor_mercado_nao_positivo_finito | 0 | 305 |

## Ranking real

| Companhia | FCF (R$) | Valor de mercado (R$) | Yield (%) |
| --- | --- | --- | --- |
| PETROLEO BRASILEIRO S.A. PETROBRAS | 91.619.000.000,00 | 410.254.648.612,52 | 22.332227 |
| WEG S.A. | 3.759.712.000,00 | 203.533.211.650,23 | 1.847223 |

## Limites externos e cobertura ainda não concluída

O ranking ainda não tem cobertura ampla do mercado. A integração em lote está implementada e executada, mas a maioria das companhias identificadas ainda não tem capital/classes/eventos históricos reconciliados e preços autorizados. O token `BRAPI_TOKEN` não está disponível. Chamadas reais TIMS3, WEGE3 e PETR3 retornaram 401 no endpoint v2; PETR4, VALE3 e ITUB4 retornaram rawClose. Acesso depende de ativo, plano e endpoint; não se promete acesso irrestrito. TIM/WEG usam preços anuais do RI importados de forma explícita. Não houve coleta da página B3 proibida.

Os quadros consolidados sem conteúdo exigem revisão; zero não significa automaticamente individual. Os arquivos DFP antigos fora da política de atualização não certificam completude global do RAD. Não foram realizados backtest, avaliação com usuários ou teste de carga.

[CSV completo depois](evidencias/etapa2/universo_depois.csv) · [Comparação estruturada](evidencias/etapa2/comparacao.json) · [Memórias reais](MEMORIAS_REAIS.md) · [Validação](VALIDACAO.md).
