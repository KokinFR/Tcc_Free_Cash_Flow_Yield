# Pesquisa aplicada à integração yfinance e ao capital

Verificação em 13/11/2026. Esta nota distingue regra implementada, observação real e informação ainda não comprovada. [Fontes primárias e URLs](FONTES.md), [acessos/hash](evidencias/etapa3/fontes/acessos.json), [resultados](RESULTADOS.md). As pesquisas anteriores de [mercado](PESQUISA_MERCADO_ETAPA2.md), [TIM](PESQUISA_TIM_ETAPA2.md) e [CAPEX WEG/Vale](PESQUISA_CAPEX_ETAPA2.md) permanecem preservadas.

## Biblioteca e histórico de preços

Foi instalada yfinance **1.8.0**, fixada em `pyproject.toml` e `requirements.txt`. A assinatura e o código do SDK instalado foram conferidos, além da documentação oficial. O adaptador efetivamente chama `Ticker.history`; o tratamento de DataFrames também aceita resultados planos ou MultiIndex em ambas as ordens de níveis. `yf.download` não é usado para disparar centenas de threads.

Os parâmetros de ajuste são explícitos. Conforme a [documentação de ajuste](https://ranaroussi.github.io/yfinance/advanced/price_adjustment.html), desligar auto_adjust mantém OHLC já ajustado por splits; Adj Close incorpora também dividendos. Portanto, o código não classifica automaticamente Close como bruto apenas pelo parâmetro. Reconstrói o preço na base do pregão com os fatores posteriores observados, preservando Close original, fator e eventos. Se faltam a coluna de eventos ou cobertura até a coleta, a cotação fica não comprovada. Não é garantia de completude da informação do Yahoo.

O histórico usa início inclusivo e fim exclusivo. Uma consulta que termina em 01/01 não contém o pregão dessa data. O coletor consulta até o dia seguinte à coleta para observar eventos posteriores às referências antigas. Desconsidera eventos futuros e barras em formação. O fim da sessão vem dos metadados da bolsa; sem confirmação de encerramento, a barra do próprio dia não é usada. O cache obtido durante uma sessão expira quando um fechamento novo se conclui, mesmo antes das seis horas usuais.

O lote funciona sequencialmente, em grupos moderados, com timeout e tentativas limitadas. HTTP 429 abre um circuito que impede novas consultas, inclusive diagnósticos, preservando a possibilidade de ler cache. Erros de moeda, identidade e ajuste permanecem distintos de ausência de histórico. A observação ADMF3 revelou um HTTP 404 classificado inicialmente como transporte; o tratamento foi corrigido para ausência de histórico, com uma tentativa e preservação da observação anterior. Essa foi uma correção de implementação, não ampliação artificial de cobertura.

## Coletas reais e cache

O teste direto WEGE3 funcionou pela biblioteca, ao contrário do HTTP 429 do teste Yahoo anterior. [Resposta direta](evidencias/etapa3/direct_yfinance.json). A coleta ampla consultou 431 ativos identificados, com 363 atendidos e 68 malsucedidos, sem novo 429. A repetição controlada recuperou todos os 431 resultados do cache, sem rede. [Lote de rede](evidencias/etapa3/coleta_rede.json), [cache](evidencias/etapa3/coleta_cache.json), [log](evidencias/etapa3/coleta_cache.log).

Na validação da tela, o cache de dez falhas iniciais já havia expirado: houve dez consultas à rede e 421 leituras de cache. Os sucessos não foram reconsultados. As estatísticas se referem a consultas lógicas/tentativas do adaptador; cada chamada do SDK pode realizar mais de um HTTP interno. O diagnóstico de cinco símbolos é identificado separadamente.

PETR3/PETR4, WEG, TIM e Vale têm alternativas Yahoo para o mesmo pregão anual das evidências RI. As diferenças são de representação numérica, não motivo para alterar o cálculo anterior. As fontes documentadas continuam com precedência no mesmo pregão. Para o último fechamento, esses ativos retornaram 12/11/2026, pois a coleta ocorreu durante o pregão de 13/11.

## Contagens, unidade e vigência

O dicionário DFP identifica campos `QT_ACAO_*` como contagens bigint, mas não exporta a escala acionária escolhida pelo emissor. O [ofício CVM de 2011](https://sistemas.cvm.gov.br/port/atos/oficios/Of%C3%ADcio%20Circular%20CVM%20SEP%2002-11.pdf) separa a escolha de escala das ações da escala monetária. O dicionário FRE também diferencia contagens de `Valor_Capital`; escala decimal SQL 0 não equivale a uma certificação econômica universal de unidade. [Dicionário DFP preservado](evidencias/etapa3/fontes/dfp_capital_dictionary.txt).

A regra adotada é corroboração por **igualdade exata de contagens**, e não busca de fator: emissão ON, PN e total da DFP precisam coincidir com emissão/integralização FRE da mesma referência, com data de autorização/aprovação não posterior. Totais e tesouraria da DFP precisam ser inteiros não negativos e consistentes. Capital autorizado não é usado como emitido; subclasses PN múltiplas e ativos não unívocos continuam pendentes. As duas linhas originais, a interpretação e o hash ficam na memória. O FRE é corroborador da unidade, não substituto da data/tesouraria anual.

O [ofício anual CVM 2026, item 10.2.12.1](https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/oficios-circulares/sep/anexos/oc-anual-sep-2026.pdf#page=279) relaciona a autorização/aprovação de emitido/integralizado à última alteração e distingue os tipos de capital. Essa data não demonstra todas as movimentações de tesouraria até um preço posterior. Por isso, a validade automática termina na própria referência DFP. Não são projetadas quantidades até novembro de 2026.

Foram geradas 129 companhias candidatas com concordância estruturada, antes da precedência das revisões/importações. O conjunto final possui 130 com quantidades e precisão conciliadas. [Coleta de capital](evidencias/etapa3/capital_automatico.json). Quantidades permanecem inteiras; o resultado também fornece representações textuais exatas para o navegador não perder precisão acima do limite numérico do JavaScript.

No FRE, todas as 4.753 raízes de 2025 e 4.512 de 2026 examinadas têm `Data_Composicao_Capital_Social` vazia. Os arquivos não contêm os membros atuais de eventos que permitiriam transformar a posição anual em posição diária completa. A árvore acionária contém participações indiretas; não somar todas as linhas. [Conferência reproduzível](evidencias/etapa3/fontes/fre_date_coverage.json).

Uma posição posterior legitimamente documentada pode ser importada com contagens exatas, fonte/localização, justificativa e vigência. O mecanismo `exact_override` mantém a composição anual como comparação e admite contagens novas no cenário latest, sem atribuir a diferença a erro de precisão. Esse caminho foi validado com caso sintético de mudança de capital; não foi usado para fabricar posição atual no lote real.

## Semântica das estimativas Yahoo

[get_shares_full](https://ranaroussi.github.io/yfinance/reference/api/yfinance.Ticker.get_shares_full.html) documenta a consulta, mas não comprova classe, tesouraria ou abrangência temporal. A inspeção do SDK confirmou a obtenção da série shares_out, sem uma conciliação automática ao capital CVM. Os diagnósticos ficam com `used_in_valuation=false`.

Na resposta real, PETR3 sharesOutstanding=7.442.231.382 e PETR4=5.446.501.379, enquanto ambos têm floatShares=7.883.522.281. As séries completas exibem totais e datas distintos. Os marketCap informados foram R$ 661.449.736.192 e R$ 613.353.848.832; não podem ser somados como classes independentes. Esses fatos evidenciam abrangência não certificada; não permitem formular uma regra universal sobre cada campo. [Observações originais](evidencias/etapa3/diagnosticos_fornecedor.json).

WEG e TIM também mostram alterações temporais de shares; na Vale há diferença de 12 entre algumas observações de total e ON, compatível com a necessidade de considerar a classe especial, mas insuficiente para precificá-la. Nenhuma observação do fornecedor substitui posição histórica nem prova capital no último fechamento.

## CAPEX em lote e casos preservados

A inspeção comparou decisões de todas as companhias antes/depois. As regras novas reconhecem aquisições/aplicações explicitamente em imobilizado/intangível, software e ativo fixo; excluem fluxos descritos como sem caixa, transferências de caixa restrito e movimentos de capital em investidas/recompra de ações. Misturas de aquisição operacional com participação financeira, alienações líquidas e descrições genéricas permanecem ambíguas. Não se utiliza o total 6.02.

O ganho de 44 FCFs deriva de descrições estruturadas verificáveis, por exemplo “Aplicações no imobilizado, intangível e ativo contratual”, “Aquisição e Desenvolvimento de Softwares” e “Caixa restrito”. Inclui emissores sem ações identificadas: a regra não foi escolhida para alcançar uma quantidade de yields. Cada mudança conserva conta e valor bruto em [capex_changes.json](evidencias/etapa3/capex_changes.json).

TIM: o PDF completo e a DF 2025 da SEC mantêm Outros +35.095 MIL sem abertura identificada. A escolha da individual e FCO R$ 13.440.069.000 permanecem; FCF R$ 8.898.574.000 é provisório. O 403 do download direto SEC foi registrado, sem contorno. A consulta web não forneceu composição adicional.

WEG: preservadas as revisões da DFC e as aquisições R$ 2.691.321.000. FCF R$ 3.759.712.000; preço RI 48,51 no pregão anual, com alternativa Yahoo 48,5099983215332. A diferença não altera a seleção da fonte documentada.

Vale: outras atividades de investimento são -605.000 MIL (R$ 605 milhões), não 605 MIL. Não foi localizada abertura suficiente. A [nova evidência de remuneração](https://api.mziq.com/mzfilemanager/v2/d/53207d1c-63b4-48f1-96b7-19869fae19fe/a8670b10-227c-44c6-9c3e-e90775bd7051?origin=1) confirma remuneração das golden shares, mas não preço negociado. Mantêm-se ON 4.539.007.568, tesouraria 270.227.427 e 12 especiais, junto do CSV divergente. Não se atribui zero nem VALE3 às especiais.

Jalles, BrasilAgro e São Martinho passaram a ter mercado retrospectivo completo, mas permanecem com CAPEX pendente. Os registros anuais de 2026 contêm, respectivamente, plantações/aquisições de lavoura; adições a propriedades para investimento; e plantio/tratos, devolução de capital e aquisição de ativos Nova Egito. As descrições foram examinadas e não ampliadas indiscriminadamente para uma nova regra de aquisição operacional. Os documentos/fontes completos e o escopo econômico precisam resolver esses componentes. A existência de preço e capital não autoriza validar o numerador.

## Classificação dos bloqueios

| Natureza | Exemplo | Tratamento |
| --- | --- | --- |
| Implementação | Tratar auto_adjust=False como prova universal; HTTP 404 como falha temporária | Reconstrução de splits, nova classificação de 404 e testes |
| Informação ausente | Composição de Outros; data de posição FRE; preço das golden shares | Pendência explícita, sem zero/fator inferido |
| Conflito documental | Contagens sem precisão da Vale versus nota exata | Preserva original e substituição exata justificada |
| Limitação do fornecedor | Símbolos sem histórico, série sem cobertura de eventos, 401 brapi e 429 anterior | Estados separados, cache, circuito e fontes alternativas |
| Escopo do cadastro | Emissor sem ação B3 na data ou identidade histórica fora da cobertura FCA | Situação de mercado distinta de erro contábil |

O catálogo DFP seleciona a última entrega entre os arquivos disponíveis, sem certificar exaustividade do RAD. O [ofício 3/2026](https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/oficios-circulares/sep/anexos/oc-sep-0326.pdf) informa migração do acesso de envio para ENETWEB; não foi usado como prova universal de indisponibilidade pública. Não houve recuperação do binário Vale v2 nem acesso autenticado ao envio. O original do TCC e o notebook não foram alterados.
