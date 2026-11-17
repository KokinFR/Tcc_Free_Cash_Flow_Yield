# Integração auditável da metodologia de FCF Yield

Atualização posterior: a [etapa de estabilização](ESTABILIZACAO_VALIDACAO_FINAL.md) resolveu as falhas de testes, restaurou evidências e chegou a 530 FCFs e 79 yields retrospectivos, conservando os 78 deste registro. Os números e limitações abaixo descrevem a entrega original da integração e foram preservados como histórico.

Data da auditoria: 17/11/2026, America/Sao_Paulo. Branch de trabalho: `auditoria-etapa11`.

## 1. Identidade da referência e limites de atribuição

O arquivo solicitado, `DRE DFP analise - dados CVM - FCF yield(4).ipynb`, **não está disponível** neste workspace. O arquivo efetivamente encontrado e lido integralmente foi `DRE DFP analise - dados CVM - FCF yield.ipynb`: 58 células, incluindo funções, células vazias e resultados armazenados. Seu SHA-256 e a transcrição integral das células e saídas estão em [summary.json](evidencias/integracao_metodologia/report_20261117T172125967175/summary.json) e [notebook_cells_and_outputs.json](evidencias/integracao_metodologia/report_20261117T172125967175/notebook_cells_and_outputs.json).

Não há comprovação de que essa cópia corresponda à versão `(4)`, nem de autoria individual de cada modificação. Neste relatório, “notebook” significa exclusivamente a cópia local inspecionada. Suas células não foram executadas: contêm rotinas de exclusão de ZIPs/CSVs e dependem de um CSV Status Invest ausente. As saídas salvas, inclusive cotações de 12/03/2026, são evidência histórica de uma execução, não preços atuais nem um oráculo de validação.

## 2. Diagnóstico inicial, antes das alterações

A [baseline imutável](evidencias/integracao_metodologia/baseline.json) registra IDs, contagens e hashes de 123 arquivos: resultados preservados, ZIPs CVM, configurações, notebook e implementação inicial. Nenhuma configuração de mercado ou revisão contábil foi substituída. Os históricos anteriormente ausentes em `docs/evidencias/etapa*` não foram inventados ou considerados disponíveis.

| Cenário e execução da etapa 10 | Universo | FCF disponível | Capitalização completa | Yield completo | Sem yield |
|---|---:|---:|---:|---:|---:|
| Retrospectivo `20261115T083709_7327e5f0` | 1.219 | 526 | 90 | 88 | 1.131 |
| Último fechamento `20261115T083740_ebceb69b` | 1.219 | 526 | 0 | 0 | 1.219 |

Os números do README foram confirmados diretamente nesses runs. São uma referência preservada; “FCF disponível” é o status do motor naquela execução, não uma certificação independente de todas as demonstrações. A primeira suíte, executada antes das correções, teve **319 testes aprovados, 30 falhas, 14 erros de preparação, 1 ignorado e 209 subtestes aprovados**.

### Caminho de processamento auditado

1. `collection.py` consulta o diretório oficial CVM, usa requisições condicionais, manifesto, hashes, snapshots e leitura Latin-1, com números preservados como texto. O reprocessamento usado nesta integração foi offline, sem atualizar ZIPs.
2. `selection.py` reúne índices anuais desde 2010 e exclui ITR. Seleciona a última entrega recebida até o corte, preserva referência, versão, ID, código CVM e eventual reapresentação de exercício anterior. Empates diários entre referências distintas são bloqueados; não se substitui uma versão ausente.
3. `statements.py` distingue quadros ausentes, preenchidos, inválidos e integralmente zerados. Prefere consolidado pertinente e exige prova para a individual quando a aplicabilidade é duvidosa. Métodos direto e indireto não se somam; divergências bloqueiam. A TIM tem revisão documental própria para a individual.
4. `accounting.py` seleciona `ORDEM_EXERC=ÚLTIMO` **dentro do documento**, verifica período, duplicidades, moeda e escala por linha; identifica FCO 6.01 e CAPEX nas subcontas de investimento, com hierarquia e revisões vinculadas.
5. `capital.py`, `cvm_capital.py`, `market_batch.py` e `market_selection.py` preservam posições múltiplas, identidade por classe, precisão inteira, fontes, conflitos e eventos. A composição DFP é ligada ao mesmo documento. Contagens podem ser corroboradas por FRE ou fonte primária específica; proporções não inventam subclasses PN.
6. `market.py` calcula a soma das classes somente com identidade, quantidades, escala, preços, eventos e vigência completos. Tesouraria é subtraída; units não se adicionam às ações subjacentes. Soma parcial permanece diagnóstico.
7. `yahoo.py`, `market_service.py` e `market_clock.py` tratam preços brutos, ajustes por eventos, cache, limites de acesso e pregão efetivo. Estimativas `marketCap`/`sharesOutstanding` ficam fora do denominador validado.
8. `eligibility.py`, `blockers.py` e `diagnostics.py` separam elegibilidade temporal, requisitos financeiros, causas e consequências. Antes, atividade financeira gerava somente aviso em parte do fluxo; seis instituições/atividades financeiras estavam entre os 88 yields.
9. `pipeline.py` salva novas execuções com memória, fontes e implementação; os ponteiros `latest_*` escolhem a execução servida. `api.py` lê resultados preservados; abrir páginas não chama `process` nem provedores externos.
10. A página inicial consultava `/api/companies` sem filtros e apresentava pendências. `ranking()` também aceitava registros sem elegibilidade explícita. Esses comportamentos foram reproduzidos em testes antes da correção.

## 3. Comparação das regras e decisões

As referências normativas distinguem classes de fluxo e apresentação; a escolha de um indicador FCF continua sendo uma decisão metodológica do TCC. O [CPC 03(R2), itens 16, 39 e 43–44](https://www.cpc.org.br/Arquivos/Documentos/183_CPC_03_R2_rev%2024.pdf) inclui no investimento tanto ativos operacionais quanto transações financeiras e societárias, e separa operações sem caixa. Isso sustenta a distinção entre FCI total e CAPEX operacional.

| Regra | Notebook local | Projeto original | Natureza da diferença e decisão implementada | Evidência |
|---|---|---|---|---|
| Fonte anual | DFC_MI_con_2025, ano fixo | Índices de todos os anos e entregas | Diferença de cobertura: preservar seleção anual existente, inclusive reapresentações | Células 4, 15–19; `selection.py`; testes de seleção |
| `ÚLTIMO` | Coluna corrente da DFC | Usada após seleção documental | Regra reaproveitada; não determina última publicação | Célula 17; testes de versão, recebimento e exercício |
| Agregação | Pivot por nome/CNPJ com soma | Documento/versão/período e rejeição de duplicidade | Risco de somar versões ou períodos no notebook: preservar vínculo estrito | Célula 19; `match_document`; teste de conta duplicada |
| FCO | Conta 6.01 | Conta 6.01 | Reaproveitar, após normalização e período | Células 18–20; `analyze_cashflow` |
| CAPEX | Renomeia 6.02 para FCI_CAPEX | Desembolsos operacionais específicos | Escolha metodológica: 6.02 não é automaticamente CAPEX. Preservar classificação principal | CPC03; células 20 e 36; contas nas memórias |
| Arrendamentos | Soma valores de contas 6.03 cujo texto contém arrendamento | Não ajusta automaticamente o FCF | Não transpor ajustes indiscriminados. Manter proxy comparativa separada e com sinal declarado | Células 28–36; CPC06; `methodology.py` |
| Escala monetária | Multiplica por mil | `ESCALA_MOEDA` e moeda por linha | Corrigir a regra geral do notebook: fator 1, 1.000 ou 1.000.000 somente por escala declarada | Células 26–27, 32; `normalization.money`; testes das três escalas |
| Ausências | `fillna(0)` e exceções com zero | Necessário ausente permanece nulo | Rejeitar preenchimento artificial. Zero declarado válido permanece distinto de ausência | Células 22, 35, 40–41, 54; regressões de zero |
| Tesouraria | ON/PN integralizadas menos tesouraria | Mesma regra, com escala e prova próprias | Regra econômica reaproveitada; preservar validações existentes | Células 38–42; testes ON, PN e tesouraria |
| Junção de capital | Somente CNPJ; usa primeira linha | CNPJ, documento, referência, versão, posição | Corrigir riscos de duplicidade e vigência, sem substituir o mecanismo atual | Células 39, 42, 54; testes de posições e conflitos |
| PN/units | Tenta sufixos 4/5/6 e usa primeiro preço positivo | Identidade documental e classe comprovada | Rejeitar inferência por ticker e distribuição arbitrária de PN; não duplicar units | Célula 54; testes de múltiplas classes |
| Identidade | Similaridade TF-IDF de nomes | CNPJ/CVM e cadastro documental | Similaridade não é comprovação de identidade | Células 46, 52–54; módulos de identidade |
| Preços | Preço atual do Yahoo com quantidades históricas | Cenários separados e eventos conciliados | Diferença temporal: preservar separação; não reutilizar retrospectivo em `latest` | Células 48–54; testes de datas e navegador |
| Yield | 100 × FCF / capitalização | Mesma fórmula | Regra reaproveitada; exigir denominador positivo e todos os valores finitos | `calculations.py` |
| Yield acima de 30 | Divide por mil | Sem corte de magnitude | Rejeitar a correção: não comprova erro de escala, trata sinais assimetricamente | Célula 54; testes de valores extremos |
| Exclusões | Carteira fixa e lista `remover` | Avaliação temporal, mas setor só avisava | Não importar listas fixas. Corrigir bloqueio por atividade e situação documentada | Células 3 e 45; `activity_scope`, `assess_eligibility` |
| Ranking público | Resultado do laço de tickers | Catálogo e ranking na navegação | Corrigir: mostrar somente cálculos completos e elegíveis | `is_rankable`; filtros API; testes de navegador |

## 4. Fórmulas, sinais e arrendamentos

```text
CAPEX_OPERACIONAL = soma dos desembolsos comprovados em ativos operacionais de longo prazo
FCF_PRINCIPAL = FCO_6.01 − CAPEX_OPERACIONAL
CAPITALIZACAO = Σclasse [preço_bruto_classe × (integralizadas_classe − tesouraria_classe)]
FCF_YIELD_PERCENTUAL = 100 × FCF_PRINCIPAL / CAPITALIZACAO
```

CAPEX é apresentado como desembolso positivo, respeitando a convenção da demonstração e bloqueando sinais incompatíveis. A classificação principal exclui investimento financeiro, compra de controle, alienações e componentes sem caixa; descrições agregadas ou mistas exigem abertura. Não se confunde o indicador com FCFE/FCFF integral: dívida, juros, minoritários e políticas de classificação da DFC podem afetar comparabilidade. O denominador é o valor do capital próprio, não enterprise value.

O [CPC 06(R2), item 50](https://conteudo.cvm.gov.br/export/sites/cvm/menu/regulados/normascontabeis/cpc/CPC_06_R2_rev_18.pdf) separa principal de arrendamento em financiamento; juros seguem CPC03; pagamentos sujeitos a exceções podem ficar em operações. Portanto, a palavra “arrendamento” não autoriza ajustar todo o FCF. A política principal não altera esses pagamentos automaticamente. Rubricas mistas continuam sujeitas às aberturas e conciliações existentes.

`flow.notebook_comparison` documenta, separadamente:

```text
CAIXA_APOS_INVESTIMENTOS = FCO + FCI_TOTAL
PROXY_AJUSTADA_COMPARATIVA = FCO + FCI_TOTAL + ARRENDAMENTOS_COM_SINAL_DECLARADO
PROXY − FCF_PRINCIPAL = FCI_TOTAL + ARRENDAMENTOS + CAPEX_OPERACIONAL
```

A proxy tem `status=diagnostic_only` e `ranking_eligible=false`. Não gera yield alternativo nem posição no ranking. A ausência de rubrica de arrendamento não se converte em zero. Pais e filhos sobrepostos impedem a soma; montantes inválidos ou estouro numérico deixam o comparativo nulo. A seleção textual dos arrendamentos continua um diagnóstico, não certifica sua natureza econômica. Essa restrição é mais conservadora que o `fillna(0)` do notebook.

## 5. Correções implementadas e recuperações

### 5.1 Motor e API

- `calculations.is_rankable` é o gate comum do ranking e do filtro público da API: exige `calculado`, FCF validado, FCO/CAPEX/FCF finitos, CAPEX não negativo, capitalização positiva e completa, seis verificações de mercado, elegibilidade explícita, cadastro ativo na data, atividade no escopo, ausência de bloqueios/conflitos e reconciliação das duas fórmulas. Zero e negativos passam quando comprovados.
- A fórmula divide FCF pela capitalização antes de multiplicar por cem, evitando overflow intermediário desnecessário. Não há corte arbitrário de yield.
- `activity_scope` exclui bancos, seguros, previdência, intermediação financeira, crédito imobiliário, securitização, factoring, arrendamento mercantil e bolsas. Holdings com ramo operacional explícito permanecem no escopo; “sem setor principal” exige revisão. A política é do projeto e usa atividade CVM, não ticker. A classificação setorial provém do snapshot cadastral disponível, não reconstitui mudanças históricas de atividade.
- `assess_eligibility` não aceita cotação como substituta de situação cadastral comprovada. Situação posterior não retroage; passado não reconstruído permanece revisão. Suspensão/cancelamento na data excluem; reativação exige nova situação e identidade vigentes.
- `review_source_integrity` confere arquivo e SHA-256 quando a abertura consumida declara fonte física. Falta ou divergência bloqueiam o FCF e preservam valor provisório e diagnóstico; metadados sozinhos não equivalem a bytes verificados.
- `/api/companies?status=calculado&eligibility=eligible` revalida o registro preservado antes de expô-lo. Parâmetros existentes e consultas técnicas completas continuam disponíveis. `/api/summary?scope=ranking` e filtros opcionais de `/api/sectors` são adições compatíveis. Nenhum histórico é reescrito durante leitura.

### 5.2 Classificação pontual baseada nas DFCs locais

“Acréscimo de imobilizado/intangível” passou a ser reconhecido como adição operacional de caixa na DFC, conservando bloqueios de mistura, liquidação/alienação e não caixa. Aquisição de subsidiária e caixa que acompanha subsidiária adquirida/alienada são identificados como operação societária; uma descrição mista com ativo operacional permanece ambígua. Essas regras não classificam rubricas genéricas como “outros” ou “investimentos” por seu sinal.

Foram recuperados cinco FCFs no catálogo, sem inventar denominadores:

| Companhia | FCO (R$) | CAPEX (R$) | FCF recuperado (R$) | Limite |
|---|---:|---:|---:|---|
| Sequoia | -10.942.000 | 6.005.000 | -16.947.000 | Mercado ainda incompleto |
| Regenera Rio | 39.289.000 | 103.983.000 | -64.694.000 | Elegibilidade/mercado |
| Veste | 227.774.000 | 129.014.000 | 98.760.000 | Mercado ainda incompleto |
| Redfactor | 2.808.054 | 407.428 | 2.400.626 | Atividade financeira, fora do ranking |
| Getnet | -991.020.000 | 423.972.000 | -1.414.992.000 | Atividade financeira, fora do ranking |

Também foram retirados 11 FCFs anteriormente disponíveis: dez por fonte física explicitamente requerida e ausente, e Bradesco Leasing por insuficiência de evidência para inferir CAPEX global zero após classificar a rubrica societária. Esses registros e valores anteriores permanecem nos runs. Assim, `526 + 5 − 11 = 520`; o aumento bruto de recuperação não mascara as retiradas necessárias.

### 5.3 Recuperação documental limitada

Foram tentados somente os três PDFs explicitamente referenciados por aberturas de companhias então calculadas. A rede exigiu execução autorizada fora do sandbox. Smart Fit e São Martinho foram recuperados com **hash idêntico ao anterior**, restaurando arquivos ausentes, sem substituir nenhum existente. A tentativa da Unifique falhou; sua abertura permanece pendente. Logs de todas as tentativas ficam em `evidencias/integracao_metodologia/source_recovery_*.json`. Não houve coleta externa de cotações, emissores ou DFPs em massa.

## 6. Casos reais e explicação matemática

As memórias completas dos oito casos pedidos estão em [cases.json](evidencias/integracao_metodologia/report_20261117T172125967175/cases.json). A tabela detalhada dos componentes está no [relatório numérico](evidencias/integracao_metodologia/report_20261117T172125967175/RESULTADOS.md).

| Companhia / DFP | FCF principal (R$) | Proxy comparativa (R$) | Yield principal | Decisão |
|---|---:|---:|---:|---|
| Petrobras / 155122 v1 | 91.619.000.000 | 61.782.000.000 | 22,332227% | Calculado por ON e PN |
| WEG / 154872 v1 | 3.759.712.000 | Indisponível | 1,847223% | Holding operacional admitida; ausência textual de leasing não é zero |
| TIM / 154688 v1 | Pendente | 6.747.580.000 | Pendente | Individual pertinente; 6.02.04 ambígua |
| Vale / 155313 v2 | Pendente | 9.331.000.000 | Pendente | CAPEX 6.02.10 e classe PNE_GOLDEN sem preço |
| Klabin / 154693 v1 | Pendente | 4.016.932.000 | Pendente | CAPEX 6.02.04; cobertura somente units na data e mercado incompleto |
| Ferbasa / 155153 v1 | 103.070.000 | 64.453.000 | 3,618837% | Duas classes comprovadas |
| Alupar / 155099 v1 | Pendente | 2.199.506.000 | Pendente | Contas 6.02.01/10 e identidade/units/escala/preços |
| Kepler Weber / 154901 v1 | 51.108.000 | 70.017.000 | 2,996508% | Preço e quantidades retrospectivos próprios |

**Petrobras:** `200,333 − 108,714 = 91,619` bilhões de reais. A proxy usa `200,333 − 86,114 − 52,437 = 61,782` bilhões. A diferença de `−29,837` bilhões decorre de `CAPEX + FCI + arrendamentos`; não é erro a ser ajustado para igualar resultados.

**Ferbasa:** principal `403,186 − 300,116 = 103,070` milhões; notebook/proxy `403,186 − 271,001 − 67,732 = 64,453` milhões. A diferença é `−38,617` milhões. O notebook ainda usa capitalização de aproximadamente R$3,039 bilhões, contra R$2,848 bilhões na referência retrospectiva do projeto. Numerador e data/preços do denominador explicam por que 2,12% e 3,62% não coincidem.

**Kepler Weber:** principal `120,350 − 69,242 = 51,108` milhões; proxy `120,350 − 43,261 − 7,072 = 70,017` milhões, diferença de R$18,909 milhões. A saída do notebook registra denominador de R$1.379.722,72: o quociente bruto é aproximadamente 5.074,72%, depois dividido artificialmente por mil para produzir 5,07%. Esse procedimento não comprova a escala das ações. O projeto usa a posição documental e R$1.705.585.430,45 de capitalização retrospectiva, resultando em 2,996508%.

**Vale:** a saída salva usa `9.331.000.000 / 334.117.332,33 × 100 ≈ 2.792,73%`, que a heurística reduz a 2,79%. A coincidência com uma escala economicamente plausível não valida quantidade nem preço. O projeto mantém o caso bloqueado. **Porto Seguro** ilustra a assimetria: o notebook preserva cerca de −2.880,14%, pois a condição só verifica resultados positivos acima de 30.

**TIM:** o consolidado de entidade mencionada na saída do notebook não pode substituir automaticamente a individual da companhia listada TIM S.A. A escolha de escopo e CNPJ precede qualquer comparação de valores. **Alupar/Klabin:** igualdade das proxies com as saídas salvas não comprova elegibilidade, classes ou capitalização.

Os yields extremos do ranking foram inspecionados na origem, sem reescala: [extreme_yields_origin_audit.json](evidencias/integracao_metodologia/report_20261117T172125967175/extreme_yields_origin_audit.json) guarda DFC integral selecionada, escala, FCO/CAPEX, documento e classes/preços/quantidades. O limiar de 30% serve apenas para selecionar casos para inspeção, reproduzindo a fronteira problemática do notebook; não limita o ranking. Fluxo de capital de giro e eventos não recorrentes requerem interpretação própria e podem tornar o indicador pouco persistente.

## 7. Interface, cenários e auditoria preservada

A navegação principal contém visão geral, ranking e método/fontes. Universo e pendências saiu dessa navegação; `#universe` redireciona ao ranking. Capital/eventos e atualização ficam em “Recursos técnicos”. Os endpoints `/api/companies` sem filtros, `/api/company/{cnpj}`, `/api/audit`, `/api/requirements` e `/api/export` continuam consultando o catálogo técnico completo. CSV/JSON completos são identificados como exportações de auditoria; não apagam pendências.

Visão geral e ranking consultam sempre `status=calculado&eligibility=eligible`. Os indicadores da página inicial têm somente as companhias calculadas como população. O ranking tem busca, filtro setorial, ordenação, paginação de 50 registros e memória de cálculo. Detalhamento público bloqueia registros sem aprovação do gate; o endpoint técnico mantém seu conteúdo.

O cenário `latest` vazio mostra mensagem explícita e nenhuma companhia. O histórico legado sem elegibilidade também permanece fora do ranking público, sem apagar o resultado original. Não há fallback para valores retrospectivos. Abrir páginas realiza somente GETs aos snapshots; coleta exige uma ação explícita na área técnica.

## 8. Resultados finais e pendências

Execuções finais: retrospectivo `20261117T142052_de10b424`; último fechamento `20261117T142122_dd68521d`. Corte de processamento 17/11/2026; não representa nova coleta de mercado. A correspondência entre a implementação final e os manifests dos runs foi verificada.

| Métrica | Retrospectivo antes | Retrospectivo depois | Último fechamento depois |
|---|---:|---:|---:|
| Catálogo técnico | 1.219 | 1.219 | 1.219 |
| FCF validado pelo motor | 526 | 520 | 520 |
| Capitalização completa | 90 | 90 | 0 |
| Yield completo/elegível | 88 | 78 | 0 |
| Sem yield | 1.131 | 1.141 | 1.219 |

Dez saídas do ranking: seis atividades financeiras (Porto Seguro, Banco da Amazônia, Banpará, Qualicorp, Arandu e Bradesco), três holdings de natureza não financeira ainda não comprovada no cadastro disponível (CSU, Dexxos e GPS) e Unifique, pela fonte física ausente. Nenhuma nova empresa entrou artificialmente por proxy de capitalização. Os yields remanescentes mantêm numeradores e denominadores anteriores; a mudança da ordem aritmética pode produzir diferenças finais de ponto flutuante, sem relevância econômica.

| Causa principal, uma por companhia pendente | Retrospectivo | Último fechamento |
|---|---:|---:|
| Elegibilidade/identidade cadastral/atividade | 951 | 949 |
| Documento anual/demonstração | 2 | 2 |
| FCO/CAPEX/documentos de abertura | 131 | 129 |
| Quantidades/classes/escala | 39 | 43 |
| Preços compatíveis | 10 | 9 |
| Eventos e vigência | 8 | 87 |
| **Total sem yield** | **1.141** | **1.219** |

Outros bloqueios podem coexistir. Há 14 companhias com ao menos uma fonte contábil física explicitamente requerida e ausente; algumas já estavam pendentes. No último fechamento, 317 companhias apresentam ausência de comprovação de eventos e de capital no pregão, inclusive empresas bloqueadas antes por outra causa. Entre aquelas com FCF validado mas sem yield: retrospectivo tem 385 por elegibilidade, 39 por quantidades, 10 por preços e 8 por eventos; último fechamento tem 381, 43, 9 e 87, respectivamente.

A [comparação por CNPJ](evidencias/integracao_metodologia/report_20261117T172125967175/comparison_by_company.csv) preserva ambos os valores, posições e causas. A [fila completa](evidencias/integracao_metodologia/report_20261117T172125967175/pending_by_company.csv) contém os dois cenários. Os hashes dos resultados e insumos anteriores permanecem iguais.

## 9. Validação executada e limitações

- Suíte integral final: **349 aprovados, 30 falhas, 14 erros, 1 ignorado; 209 subtestes aprovados**. As mesmas 30 verificações e 14 preparações já falhavam inicialmente. Arquivos históricos/fixtures das etapas 2/4/6/7/8/9/10/11 continuam ausentes; uma falha também envolve a dependência opcional `pypdfium2` ausente. Os testes não foram excluídos nem convertidos em sucesso. [JUnit completo](evidencias/integracao_metodologia/tests_complete_final.xml).
- Bateria focal de integração e regressões existentes: **123 aprovados e 19 subtestes aprovados**, incluindo API, ZIP→pipeline, sinais, escalas, zero, negativos, extremos, consolidado/individual, TIM real, mercado e elegibilidade temporal. [JUnit focal](evidencias/integracao_metodologia/tests_focused.xml). Há 30 casos novos no arquivo de integração em relação à suíte inicial.
- `node --check web/app.js` passou. `pip check` não encontrou dependências instaladas inconsistentes; isso não instala os extras opcionais ausentes.
- Teste real em Chrome headless via Playwright: visão geral filtrada, ranking decrescente, busca por CNPJ, paginação, ordenação, filtro setorial, Petrobras/detalhamento, cenários vazios, layout móvel e antiga rota. Monitoramento confirma somente GETs, consultas de companhias sempre filtradas e nenhum `/api/run`. [Evidências de navegador](evidencias/integracao_metodologia/browser_20261117T171718475368/result.json); imagens desktop e mobile no mesmo diretório. O teste foi repetido sobre os IDs finais, com novo diretório preservado.
- A [repetição do navegador sobre os IDs finais e CSS final](evidencias/integracao_metodologia/browser_20261117T172619931377/result.json) confirmou os mesmos cinco grupos de verificações e os 78 registros públicos. No móvel, tabelas usam rolagem horizontal interna para manter nomes legíveis. As tentativas anteriores e respectivas imagens também foram preservadas.
- O relatório automatizado verifica que os 78 resultados publicados atendem ao mesmo gate, que nenhum dos outros registros passa, que as configurações/notebook/ZIPs/runs anteriores mantêm seus hashes e que os manifests correspondem ao código final.

Limitações: cobertura da CVM histórica não certifica exaustividade de entregas antigas; ausência de classe/preço não é zero; tesouraria não equivale a free float; posição histórica não vale automaticamente para fechamento posterior; cadastro atual não reconstrói a história completa; fontes de revisões legadas somente por URL não recebem certificação física retroativa; extração e conciliação estrutural não certificam economicamente toda demonstração. Não foram produzidas estimativas trimestrais, TTM ou preços novos para contornar pendências.

## 10. Arquivos e reprodução

Implementação alterada: `src/fcf/accounting.py`, `api.py`, `calculations.py`, `eligibility.py`, `pipeline.py`, `reviews.py`; novo `src/fcf/methodology.py`. Interface: `web/index.html`, `app.js`, `style.css`. Testes existentes receberam cadastros sintéticos explícitos e expectativas da política corrigida em `test_api_pipeline.py`, `test_core.py`, `test_eligibility7.py`, `test_zero_impact.py`; novo `test_methodology_integration.py` cobre as regressões adicionais. Os ponteiros dos dois cenários apontam aos novos runs; resultados anteriores continuam intactos.

Scripts adicionados: `report_methodology_integration.py` (relatórios imutáveis e reprocessamento offline opcional), `recover_integration_sources.py` (recuperação restrita por hash) e `validate_integration_browser.py` (navegador somente leitura). Esta documentação, evidências, duas fontes PDF restauradas e complemento do README registram a entrega.

```powershell
# Servidor local
.\.venv\Scripts\python.exe -m fcf.cli serve --port 8765
# Novo lote offline e novo diretório de auditoria; não sobrescreve runs
.\.venv\Scripts\python.exe scripts/report_methodology_integration.py --reprocess
# Relatório dos ponteiros atuais, sem reprocessar ou acessar rede
.\.venv\Scripts\python.exe scripts/report_methodology_integration.py
# Validação web somente leitura
.\.venv\Scripts\python.exe scripts/validate_integration_browser.py --url http://127.0.0.1:8765
# Regressões específicas e suíte integral
.\.venv\Scripts\python.exe -m pytest tests/test_methodology_integration.py -q
.\.venv\Scripts\python.exe -m pytest -q
```

Não houve push, merge, exclusão de histórico, sobrescrita de resultados antigos ou alteração de configuração para aumentar artificialmente a cobertura.
