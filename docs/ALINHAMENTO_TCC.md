# Conciliação de capital e eventos — etapa 6

Esta etapa documenta as 21 candidatas retrospectivas e as 37 do último fechamento, novas fontes oficiais e correções de escopo, data e união de revisões por classe. [Resultados atuais](RESULTADOS.md), [memórias](MEMORIAS_REAIS.md) e [validação](VALIDACAO.md). Os resultados de etapas anteriores abaixo são históricos.

Invariância de capital requer comprovação de emitidas e tesouraria, com intervalo e classe explícitos. Uma posição intradiária não equivale ao fechamento. Correções preventivas são demonstradas por regressão e replay; ganhos reais são atribuídos às novas evidências. O FCF continua anual CVM e as 15 entradas anteriores conservam seus valores e períodos efetivos.

# Conciliação de capital e eventos — etapa 5

Esta etapa documenta as 32 candidatas retrospectivas e as 37 do último fechamento, novas fontes oficiais e correções de escopo, data e união de revisões por classe. [Resultados atuais](RESULTADOS.md), [memórias](MEMORIAS_REAIS.md) e [validação](VALIDACAO.md). Os resultados de etapas anteriores abaixo são históricos.

Invariância de capital requer comprovação de emitidas e tesouraria, com intervalo e classe explícitos. Uma posição intradiária não equivale ao fechamento. Correções preventivas são demonstradas por regressão e replay; ganhos reais são atribuídos às novas evidências. O FCF continua anual CVM e as quatro entradas anteriores conservam seus valores e períodos efetivos.

# Auditoria de bloqueios — etapa 4

Esta revisão acrescenta matriz por companhia/cenário, interseções reais, cobertura sobre CVM e ações B3 vigentes, correções comprovadas de zero/null, identidade e intervalo de eventos. [Resultados](RESULTADOS.md) e [validação](VALIDACAO.md). Os resultados da etapa 3 abaixo são históricos, preservados como contexto das fontes e do método.

A validade do numerador, a cobertura das classes e a pertinência temporal são verificações independentes. Zero em rubrica individual preenchida contribui zero com observação; ausência necessária e compensações sem abertura continuam pendentes. O sistema mede a interseção dos requisitos e fornece seus CNPJs, distinguindo o denominador do catálogo CVM do conjunto com ações B3 vigentes. A comparação antes/depois e os testes não são inferidos de uma quantidade desejada de aprovações.

# Alinhamento da aplicação ao TCC — revisão da etapa 3

Este documento acompanha a implementação realizada a partir do notebook e das 14 páginas do PDF fornecidos. O notebook foi lido como JSON, incluindo todas as células e saídas salvas; suas rotinas de exclusão não foram executadas. O PDF foi extraído integralmente para `tcc_extraido.txt` e preservado. Os textos abaixo são propostas de redação sobre o sistema efetivamente implementado, sujeitas à revisão acadêmica do autor e do orientador.

## Divergências identificadas e correções

| Material inicial | Problema | Tratamento implementado |
| --- | --- | --- |
| PDF, seções 2.3 e 3.4 | Identifica FCO e CAPEX como 3.01 e 3.02 da DFC | A DFC dos arquivos utilizados traz FCO em 6.01; aquisições operacionais são identificadas nas subcontas de 6.02. Os códigos 3.01/3.02 pertencem à estrutura da DRE, não às rubricas de DFC usadas aqui. |
| PDF, seções 3.3 e 4.1 | Propõe apenas o lote de maior ano | O catálogo combina todos os anos e seleciona por data de recebimento de cada companhia. A limitação de atualização dos arquivos antigos é declarada. |
| Notebook | Fixa início e fim em 2025 | O modo atual descobre os ZIPs disponíveis; exercício fixo é opção do cenário histórico separado. |
| Notebook | Considera ORDEM_EXERC=ÚLTIMO como filtro suficiente | A seleção documental ocorre antes; ÚLTIMO escolhe a coluna do exercício dentro da versão selecionada. |
| Notebook | Usa 6.02 integral como CAPEX | Classificação de contas operacionais com decisões, valores e justificativas; aplicações financeiras, participações e alienações não viram CAPEX por posição no plano de contas. |
| Notebook | Soma antes de converter, extrai números por regex e multiplica tudo por mil | Conversão estrita por valor e verificação de moeda/escala por linha antes do uso; números inválidos permanecem pendentes. |
| Notebook | Adiciona arrendamentos automaticamente | Arrendamentos são registrados e excluídos da medida principal; ajustes exigem metodologia própria. |
| Notebook | Preenche ausência com zero | Zero declarado, ausência, ambiguidade e conflito são estados distintos. |
| Notebook | Une nomes por similaridade e escolhe iloc[0] | CNPJ, código CVM quando disponível, referência e versão comprovam a identidade; ID_DOC e DT_RECEB vêm do índice. Uma escolha posicional só ocorre após unicidade ou com pendência explícita. |
| Notebook | Inventa classes a partir de sufixos 3/4/5/6 | Tickers e classes são evidências explícitas; não há inferência por nome ou sufixo. |
| Notebook | Escala de ações não é validada | O CSV de capital não contém escala. Cada documento exige comprovação externa e conciliação de classes e tesouraria. |
| Notebook | Aceita preço de uma PN e valor de mercado parcial | Todas as classes necessárias devem ter quantidades e preços compatíveis; PNA e PNB precisam de separação. |
| Notebook | Mistura quantidades anuais e preços atuais | Retrospectivo padrão conserva capital e preço da referência; o cenário separado de último fechamento exige posição válida no pregão e revisão de eventos. |
| Notebook | Divide yields maiores que 30 por mil | A fórmula é aplicada sem correções por magnitude. Resultados completos negativos, zero e elevados são preservados. |
| Notebook | Universo limitado a dicionário de ações e filtros prévios | Universo construído antes dos requisitos de mercado; paginação é apenas apresentação. |

## Arquitetura implementada

A solução possui três camadas: processamento Python/Pandas, API FastAPI e interface HTML/CSS/JavaScript. `collection.py` acessa as fontes oficiais e preserva arquivos/metadados; `selection.py` resolve as entregas; `normalization.py` valida valores e escalas; `accounting.py` avalia DFC e CAPEX; `market.py` verifica capital e preços; `calculations.py` calcula e ordena; `pipeline.py` reconcilia e grava execuções; `api.py` fornece consulta, importação, atualização e exportação. O frontend apresenta cobertura, ranking, universo, memória, andamento e fontes.

Na etapa 3, `yahoo.py` integra yfinance 1.8.0 com snapshots/cache e semântica explícita de ajustes; `capital.py` corrobora contagens inteiras DFP/FRE; `market_service.py` coordena a coleta em segundo plano; `market_selection.py` separa os cenários e a situação de negociação. Provedores brapi e importação permanecem disponíveis. O numerador não utiliza demonstrações Yahoo, ITR ou TTM.

```mermaid
flowchart LR
  A[ZIPs DFP e cadastro CVM] --> B[Catálogo de entregas]
  B --> C[Última data de recebimento por companhia]
  C --> D[Documento e período exatos]
  D --> E[FCO e CAPEX de caixa]
  F[Evidências de capital, classes e preços] --> G[Valor de mercado validado]
  E --> H[FCF Yield ou pendências]
  G --> H
  H --> I[Execução local com hashes]
  I --> J[FastAPI e interface web]
```

O armazenamento é local, em arquivos JSON, CSV e ZIP. Cada execução possui identificador, datas, índices consultados, documentos selecionados, resultados e cópias das configurações. Arquivos brutos têm hash SHA-256 e snapshots. A referência do cenário atual é separada da referência histórica. Um bloqueio compartilhado impede duas escritas de execução simultâneas na mesma pasta.

## Seleção anual e identidade

O coletor descobre os anos em `DFP/DADOS`, sem acessar ITR. O índice `dfp_cia_aberta_ANO.csv` é lido separadamente das tabelas contábeis. Para cada CNPJ, escolhe-se a maior `DT_RECEB` admissível, e não a maior referência. Assim, uma reapresentação recebida depois pode pertencer a exercício anterior. Mudanças de código CVM ao longo do histórico não duplicam o mesmo CNPJ: os códigos observados são preservados nos metadados, e a junção das contas mantém o código da entrega selecionada. O documento registra CNPJ, CD_CVM, DT_REFER, VERSAO, ID_DOC, DT_RECEB, link e arquivo de origem.

Dentro da mesma referência e data, a versão mais alta desempata; versões não fornecem cronologia entre exercícios distintos. Como o índice tem precisão diária, referências diferentes entregues no mesmo dia geram pendência de ordem documental; a identidade mostrada é provisória e não produz yield. DFC e capital só são utilizados se correspondem a CNPJ, referência e versão, além do CD_CVM quando disponível. Uma versão ausente não é substituída por outra.

Essa regra é aplicada ao catálogo disponível. A CVM não mantém todos os ZIPs históricos em atualização contínua. Não está implementada uma ingestão autenticada e reconciliada do fluxo RAD que assegure capturar todas as entregas recentes de exercícios fora dessa política. Essa é uma limitação da cobertura automática, expressa nas telas e nos resultados. A existência do algoritmo de seleção não elimina a necessidade de completude da fonte.

## Demonstração, período e normalização (revisão da etapa 2)

O seletor separa existência de linhas, conteúdo útil e aplicabilidade. Quadros ausentes, inválidos, integralmente zerados e preenchidos são registrados. Consolidado com evidência útil é preferido; se aplicável mas incompleto, a companhia permanece pendente. A existência de BPA ou DFC inteiramente zerados não comprova consolidação. Na ausência de conteúdo consolidado, a pertinência da individual exige revisão documental específica. Não se usa a demonstração com maior fluxo.

A TIM fornece a regressão real: na identidade 154688/2025/v1, o quadro consolidado está integralmente zerado; as notas societárias sustentam a individual, cujo FCO corresponde a13.440.069 MIL. Um FCO zero em quadro com outros fluxos úteis continua legítimo. Um quadro todo zero exige prova explícita de sua validade. A decisão é vinculada a CNPJ, referência, versão, identificador, fonte/localização e vigência, com revalidação em reapresentações.

Períodos misturados ou inválidos continuam recusados; durações incomuns são sinalizadas sem anualização. Valores monetários são convertidos por linha, respeitando moeda e escala. FCF aritmético com pendência é exposto como provisório e nunca alimenta o ranking.

## Cálculo e convenções

Adota-se a medida simplificada solicitada:

```text
CAPEX = soma dos desembolsos identificados de aquisição de ativos operacionais
FCF = FCO da conta 6.01 − CAPEX
Valor de mercado = soma por classe [preço bruto × (ações integralizadas − tesouraria)]
FCF Yield (%) = 100 × FCF / valor de mercado
```

CAPEX é sempre um desembolso positivo na expressão, seja apresentado negativa ou positivamente na fonte. Sinais opostos em rubricas incluídas produzem conflito e exigem revisão, em vez de compensação silenciosa. Aquisições líquidas de alienações ou rubricas que misturam componentes operacionais e financeiros são ambíguas. O total 6.02 nunca substitui CAPEX.

As contas de investimento são classificadas com regras conservadoras baseadas na descrição, seguidas de revisões específicas por documento quando disponíveis. Guardam-se código, descrição, valor bruto, escala, moeda, valor normalizado, decisão e motivo. Um zero declarado em conta identificada é utilizável; a ausência da conta não vale zero. Contas desconhecidas com valores relevantes impedem a conclusão. Valores zero de rubricas ambíguas permanecem identificados na memória e não alteram o total.

Para evitar dupla contagem, uma conta-pai operacional incluída cobre seus descendentes, com conferência dos subtotais disponíveis. Descendentes incompatíveis ou soma imediata divergente do pai geram pendência. Pais genéricos detalhados em descendentes não entram adicionalmente no cálculo.

Aplicações/resgates financeiros, participações, vendas de ativos e fluxos de financiamento não entram em CAPEX operacional. Arrendamentos são apresentados na memória quando identificados e não são incorporados à medida principal. O resultado não equivale automaticamente a FCFE nem FCFF: juros, minoritários, dívida e políticas contábeis podem prejudicar a comparação.

## Fontes e política temporal

As fontes e URLs verificadas estão em [FONTES.md](FONTES.md). O cadastro CVM fornece o setor e a situação cadastral observados na coleta. O exemplo completo de mercado usa RI Petrobras para CNPJ, classes, preços finais de 2025 e histórico de capital, e publicação da B3 para a identificação do último pregão de 2025. A associação do preço final rotulado em 31/12 ao pregão de 30/12 é uma inferência documental declarada; não houve leitura automatizada do COTAHIST.

Não se coleta automaticamente a página B3 de cotações históricas, que contém restrição expressa a essa coleta. A ampliação exige arquivos fornecidos legitimamente ou provedor com autorização adequada, além de evidências de identidade e classes.

Quantidade e preço são conciliados à referência do balanço. O preço pode ser o último pregão anterior, em até sete dias, se houver revisão de eventos. Não se atualizam quantidades usando fator inferido, nem se mistura preço ajustado com quantidade bruta. A revisão da Petrobras compara o capital da DFP ao histórico do RI e aos meses adjacentes; não representa auditoria independente de todos os eventos intradiários.

A DFP é divulgada depois do encerramento. Por isso, o cenário padrão é retrospectivo na referência contábil, não um sinal disponível naquele pregão. O cenário adicional calcula FCF da última DFP anual sobre o valor no último fechamento diário concluído, com quantidade válida nesse fechamento. Histórico com data de corte não é backtest: versões anteriores podem continuar no índice com conteúdo substituído nos CSVs; nesse caso, o cálculo permanece pendente.

O histórico yfinance com auto_adjust=False já contém ajuste por splits. A reconstrução implementada utiliza os fatores posteriores ao pregão, preserva a série original e mantém pendência quando não há cobertura. O fechamento em formação não é utilizado. As estimativas sharesOutstanding, get_shares_full e marketCap são diagnósticos separados: não comprovam por si classe, tesouraria ou abrangência; não se somam marketCap de PETR3 e PETR4.

A conciliação estruturada valida igualdade exata de emissão ON/PN/total entre DFP e FRE da mesma referência, aprovação não posterior e classes sem ambiguidade. Não aplica escala monetária às ações nem escolhe fatores por magnitude. Tesouraria/data permanecem da DFP; a validade automática termina nessa referência. Uma posição posterior revisada pode usar fonte própria, preservando o capital anual como comparação. A ausência de data no FRE impede projetar sua posição até o preço atual.

## Critérios de cálculo e pendência

O universo é formado antes da validação dos componentes. Uma companhia só entra no ranking se a identidade documental, período, FCO, CAPEX, composição de capital, escala das quantidades, classes, preços e coerência temporal estiverem satisfeitos, e o yield for finito. Há motivos específicos e cumulativos para cada requisito não atendido.

O ranking principal contém todos os resultados completos, inclusive zero e negativos. Um perfil opcional de triagem pode retirar setores com limitações de comparação; não altera o universo nem a persistência. Bancos, seguradoras e holdings são classificados por setor informado no cadastro CVM, com alerta de comparação, sem inferência apenas pelo nome.

## Textos propostos para as subseções 4.3.1 a 4.3.4

As subseções abaixo são propostas de redação sobre a implementação observada, incluindo as revisões contábeis da etapa 2 e os provedores, capital e cenários da etapa 3. Elas não alteram o manuscrito original.

### 4.3.1 Ingestão da DFP Mais Recente

A ingestão inicia-se pela consulta ao diretório de Demonstrações Financeiras Padronizadas do Portal de Dados Abertos da CVM. O sistema identifica os arquivos anuais disponíveis e lê seus índices de entregas, formando um catálogo por companhia. Relatórios ITR são excluídos. A seleção utiliza a data de recebimento documental, de modo que a última entrega pode corresponder à reapresentação de exercício anterior. São preservados a referência, a versão, o identificador, o código CVM, o CNPJ e a origem do documento. A preferência pelo arquivo de maior ano não é empregada como regra global.

A integração das contas é realizada somente após a seleção, utilizando CNPJ, referência e versão, além do código CVM quando disponível. O campo ORDEM_EXERC identifica o período apresentado dentro do documento e não determina sua ordem de publicação. Quando o conteúdo da versão selecionada não está disponível nas tabelas contábeis, a companhia permanece consultável com pendência. Como a atualização dos arquivos históricos é limitada pela política da CVM, o catálogo obtido pelos ZIPs não é apresentado como garantia de exaustividade de todas as entregas recentes no RAD.

### 4.3.2 Regra de Cálculo e Exemplo de Código Python

As revisões específicas vinculam companhia, referência, versão, identificador, conta, descrição, valor e sinal, escala/moeda, fonte/localização e vigência. A descrição abreviada “Imobilizado” da WEG foi resolvida pela DFC completa e suas notas. Na Vale, aplicações financeiras, aquisição operacional, Samarco e outras atividades foram examinadas separadamente; a rubrica residual sem composição permaneceu pendente. Um resultado aritmético com pendência não é tratado como FCF validado.

O fluxo de caixa operacional é extraído da conta 6.01 da DFC. O CAPEX corresponde aos desembolsos de aquisição de imobilizado, intangível e outros ativos operacionais identificados nas rubricas apropriadas do grupo 6.02. O total das atividades de investimento não é utilizado como aproximação automática de CAPEX, pois pode incluir aplicações financeiras, alienações e operações societárias. Cada valor é convertido segundo a moeda e a escala declaradas na respectiva linha, antes de qualquer cálculo.

As contas examinadas recebem uma decisão de inclusão, exclusão, subtotal ou dúvida. Contas-pai e descendentes são tratadas de forma a evitar dupla contagem. Ausência de conta, valor zero declarado, descrição ambígua e conflito de sinal são registrados separadamente. O exemplo a seguir mostra a função efetivamente utilizada para o percentual, após a validação dos componentes:

```python
def yield_percent(fcf, market_cap):
    if fcf is None or market_cap is None:
        return None
    if not math.isfinite(fcf) or not math.isfinite(market_cap) or market_cap <= 0:
        return None
    value = 100 * fcf / market_cap
    return value if math.isfinite(value) else None
```

O módulo importa `math`. O tratamento contábil anterior define CAPEX como desembolso positivo e calcula `FCF = FCO - CAPEX`. Não há ajuste do percentual baseado em limiar de magnitude.

### 4.3.3 Algoritmo de Cálculo do FCF e do FCF Yield

Na etapa 2, a identidade de ativos é coletada automaticamente do FCA oficial, com junção completa entre seções e limites de vigência. A consulta brapi usa exclusivamente preços brutos `rawClose`; acesso sem credencial varia por ativo. Tabelas CSV de capital, preços e revisões de eventos permitem importar múltiplas companhias sem um JSON completo por empresa. Essa importação é explícita e não é denominada coleta automática de PDFs. A reconciliação da Vale conserva as contagens exatas e o CSV original sem precisão, e mantém o valor de mercado total pendente pelas golden shares sem preço.

A etapa 3 acrescenta consulta real pela biblioteca yfinance, sequencialmente em lotes moderados, com timeout, tentativas limitadas, espera progressiva e circuito após limite do fornecedor. Resultados e falhas são armazenados em cache identificado pelos parâmetros e pela versão. O mesmo histórico pode atender às referências anuais e ao último fechamento; os resultados dos cenários continuam separados. A execução mantém preços solicitados, pregões encontrados e fontes alternativas para comparação.

O algoritmo preserva todas as companhias selecionadas no universo, independentemente da existência de ticker ou de dados suficientes para avaliação. Inicialmente, verifica a demonstração aplicável e o período reportado. Em seguida, identifica o FCO e classifica as contas de CAPEX, mantendo os valores brutos e as justificativas de cada decisão. Quando essa etapa está completa, calcula o fluxo de caixa livre sem incorporar automaticamente arrendamentos ou outros ajustes.

O valor de mercado do capital próprio é calculado pela soma do produto entre preço e quantidade de ações fora da tesouraria de cada classe. As classes e os ativos são vinculados por evidências documentais, e a escala das quantidades é comprovada separadamente da escala monetária. A ausência de preço de qualquer classe necessária impede que um valor parcial seja apresentado como total. Quantidades e preços devem corresponder à política temporal definida, incluindo a revisão dos eventos societários pertinentes.

Concluídas as validações, aplica-se a razão percentual entre FCF e valor de mercado e ordenam-se os indicadores completos em ordem decrescente. Resultados negativos e zero permanecem no ranking. As demais companhias recebem todos os motivos de pendência identificados. A execução conserva a igualdade entre o universo e a soma das companhias calculadas e pendentes, permitindo medir a cobertura sem definir previamente uma quantidade desejada de indicadores.

### 4.3.4 Disponibilização via API e Interface Web

A cobertura é apresentada por requisitos independentes: identidade do ativo, escala/precisão, quantidades, preços, eventos e total de mercado. A consulta permite filtrar situação cadastral atual como ativa, cancelada, suspensa ou sem situação informada. A memória apresenta a decisão de demonstração, os quadros sem conteúdo, revisões e prazos de revalidação; o FCF provisório permanece separado do validado. Os comandos de mercado em lote e as falhas de acesso do fornecedor são documentados de forma distinta da importação manual.

Os resultados são persistidos localmente por execução e disponibilizados por uma API FastAPI. Os endpoints permitem consultar cobertura, companhias, setores, documentos, memória de cálculo e andamento das atualizações. A busca, a ordenação, os filtros e a paginação operam sobre o conjunto processado, enquanto as exportações CSV e JSON preservam o universo completo. A interface foi desenvolvida com HTML, CSS e JavaScript nativo e apresenta telas de visão geral, ranking, universo e pendências, detalhamento, atualização e metodologia.

As atualizações são executadas em segundo plano, mantendo a consulta à última execução concluída. Os cenários retrospectivo (`current`), último fechamento (`latest`) e histórico (`historical`) têm execuções separadas. A memória e a exportação apresentam exercício/documento do FCF, recebimento, posição acionária, pregão, fonte, cenário e pendências. A interface distingue emissor sem ação B3 na data, identidade não resolvida, FCF pendente e requisitos de mercado incompletos. Exibe consultas à rede, atendimento, cache e falhas, sem tratar ausência de negociação como erro contábil.

## Resultados efetivamente observados e limitações

Os números da execução, os motivos sobrepostos de pendência e os exemplos reais estão em [RESULTADOS.md](RESULTADOS.md) e [MEMORIAS_REAIS.md](MEMORIAS_REAIS.md). Os testes executados e as capturas de tela estão em [VALIDACAO.md](VALIDACAO.md). Esses arquivos distinguem resultados observados de testes sintéticos.

O protótipo de software foi implementado e validado localmente. A cobertura ampla de mercado e a certificação da última entrega global ainda dependem de fontes adicionais e reconciliação operacional. Não foram realizados testes de estratégia de investimento, comparação estatística de retorno, avaliação com usuários ou experimento de desempenho em produção. Esses resultados não devem ser atribuídos ao trabalho.

Não foram inventadas referências bibliográficas. O manuscrito contém chamadas sem correspondência explícita na lista final de referências; cabe ao autor conferir as obras efetivamente consultadas, completar as referências e revisar as afirmações teóricas. As fontes técnicas primárias utilizadas nesta implementação estão identificadas no documento de pesquisa.
