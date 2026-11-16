# Alinhamento da aplicação ao TCC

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
| Notebook | Mistura quantidades anuais e preços atuais | Nesta implementação usa-se fechamento bruto na referência do balanço ou pregão anterior dentro do limite temporal, com revisão de eventos e aviso retrospectivo. |
| Notebook | Divide yields maiores que 30 por mil | A fórmula é aplicada sem correções por magnitude. Resultados completos negativos, zero e elevados são preservados. |
| Notebook | Universo limitado a dicionário de ações e filtros prévios | Universo construído antes dos requisitos de mercado; paginação é apenas apresentação. |

## Arquitetura implementada

A solução possui três camadas: processamento Python/Pandas, API FastAPI e interface HTML/CSS/JavaScript. `collection.py` acessa as fontes oficiais e preserva arquivos/metadados; `selection.py` resolve as entregas; `normalization.py` valida valores e escalas; `accounting.py` avalia DFC e CAPEX; `market.py` verifica capital e preços; `calculations.py` calcula e ordena; `pipeline.py` reconcilia e grava execuções; `api.py` fornece consulta, importação, atualização e exportação. O frontend apresenta cobertura, ranking, universo, memória, andamento e fontes.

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

## Demonstração, período e normalização

O sistema prioriza a DFC consolidada quando há demonstração consolidada aplicável no documento. A presença de DFC consolidada ou BPA consolidado indica aplicabilidade nesta implementação. Se o consolidado é aplicável, mas a DFC está ausente, registra-se pendência; não se usa individual para preencher silenciosamente o fluxo. Sem evidência de consolidado no documento disponível, usa-se a individual, com alerta. A comprovação jurídica de inexistência de obrigação de consolidar não é automatizada; a política se apoia no preenchimento observado.

Métodos indireto e direto são considerados separadamente, com preferência determinística pelo indireto quando ambos existem. Divergência entre os valores analisados gera pendência. Não se somam métodos, demonstrações individuais e consolidadas, nem se escolhe a alternativa que maximize o fluxo.

O campo ÚLTIMO delimita o exercício corrente da DFC já selecionada. Verificam-se início, fim e duração; períodos misturados, inválidos ou cujo encerramento difira da referência são recusados. Durações fora de 350 a 380 dias são identificadas como incomuns e preservadas sem anualização; isso é um alerta de comparabilidade, não uma conversão automática para doze meses.

Valores são convertidos estritamente antes do cálculo. A moeda precisa ser real e cada linha deve informar escala reconhecida. A conta de FCO não é somada com descendentes. Contas duplicadas na mesma identidade e no mesmo período são recusadas.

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

A DFP é divulgada depois do encerramento. Por isso, o yield exibido é retrospectivo na referência contábil, não um sinal que já estaria disponível naquele pregão. Histórico com data de corte não é apresentado como backtest: versões anteriores podem continuar no índice, mas seu conteúdo ter sido substituído nos CSVs. Nessa situação, o cálculo é pendente.

## Critérios de cálculo e pendência

O universo é formado antes da validação dos componentes. Uma companhia só entra no ranking se a identidade documental, período, FCO, CAPEX, composição de capital, escala das quantidades, classes, preços e coerência temporal estiverem satisfeitos, e o yield for finito. Há motivos específicos e cumulativos para cada requisito não atendido.

O ranking principal contém todos os resultados completos, inclusive zero e negativos. Um perfil opcional de triagem pode retirar setores com limitações de comparação; não altera o universo nem a persistência. Bancos, seguradoras e holdings são classificados por setor informado no cadastro CVM, com alerta de comparação, sem inferência apenas pelo nome.

## Textos propostos para as subseções 4.3.1 a 4.3.4

### 4.3.1 Ingestão da DFP Mais Recente

A ingestão inicia-se pela consulta ao diretório de Demonstrações Financeiras Padronizadas do Portal de Dados Abertos da CVM. O sistema identifica os arquivos anuais disponíveis e lê seus índices de entregas, formando um catálogo por companhia. Relatórios ITR são excluídos. A seleção utiliza a data de recebimento documental, de modo que a última entrega pode corresponder à reapresentação de exercício anterior. São preservados a referência, a versão, o identificador, o código CVM, o CNPJ e a origem do documento. A preferência pelo arquivo de maior ano não é empregada como regra global.

A integração das contas é realizada somente após a seleção, utilizando CNPJ, referência e versão, além do código CVM quando disponível. O campo ORDEM_EXERC identifica o período apresentado dentro do documento e não determina sua ordem de publicação. Quando o conteúdo da versão selecionada não está disponível nas tabelas contábeis, a companhia permanece consultável com pendência. Como a atualização dos arquivos históricos é limitada pela política da CVM, o catálogo obtido pelos ZIPs não é apresentado como garantia de exaustividade de todas as entregas recentes no RAD.

### 4.3.2 Regra de Cálculo e Exemplo de Código Python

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

O algoritmo preserva todas as companhias selecionadas no universo, independentemente da existência de ticker ou de dados suficientes para avaliação. Inicialmente, verifica a demonstração aplicável e o período reportado. Em seguida, identifica o FCO e classifica as contas de CAPEX, mantendo os valores brutos e as justificativas de cada decisão. Quando essa etapa está completa, calcula o fluxo de caixa livre sem incorporar automaticamente arrendamentos ou outros ajustes.

O valor de mercado do capital próprio é calculado pela soma do produto entre preço e quantidade de ações fora da tesouraria de cada classe. As classes e os ativos são vinculados por evidências documentais, e a escala das quantidades é comprovada separadamente da escala monetária. A ausência de preço de qualquer classe necessária impede que um valor parcial seja apresentado como total. Quantidades e preços devem corresponder à política temporal definida, incluindo a revisão dos eventos societários pertinentes.

Concluídas as validações, aplica-se a razão percentual entre FCF e valor de mercado e ordenam-se os indicadores completos em ordem decrescente. Resultados negativos e zero permanecem no ranking. As demais companhias recebem todos os motivos de pendência identificados. A execução conserva a igualdade entre o universo e a soma das companhias calculadas e pendentes, permitindo medir a cobertura sem definir previamente uma quantidade desejada de indicadores.

### 4.3.4 Disponibilização via API e Interface Web

Os resultados são persistidos localmente por execução e disponibilizados por uma API FastAPI. Os endpoints permitem consultar cobertura, companhias, setores, documentos, memória de cálculo e andamento das atualizações. A busca, a ordenação, os filtros e a paginação operam sobre o conjunto processado, enquanto as exportações CSV e JSON preservam o universo completo. A interface foi desenvolvida com HTML, CSS e JavaScript nativo e apresenta telas de visão geral, ranking, universo e pendências, detalhamento, atualização e metodologia.

As atualizações são executadas em segundo plano, com registro das etapas e das falhas, mantendo a consulta à última execução concluída. Os cenários atual e histórico são armazenados separadamente. Na memória de cálculo, exibem-se as contas, os valores originais, as escalas, o documento selecionado, as classes e as datas efetivas dos preços. Os estados vazios e as pendências refletem os dados processados, sem substituição de informação ausente por valores fictícios. A aplicação também informa as limitações de cobertura documental e da análise retrospectiva.

## Resultados efetivamente observados e limitações

Os números da execução, os motivos sobrepostos de pendência e os exemplos reais estão em [RESULTADOS.md](RESULTADOS.md) e [MEMORIAS_REAIS.md](MEMORIAS_REAIS.md). Os testes executados e as capturas de tela estão em [VALIDACAO.md](VALIDACAO.md). Esses arquivos distinguem resultados observados de testes sintéticos.

O protótipo de software foi implementado e validado localmente. A cobertura ampla de mercado e a certificação da última entrega global ainda dependem de fontes adicionais e reconciliação operacional. Não foram realizados testes de estratégia de investimento, comparação estatística de retorno, avaliação com usuários ou experimento de desempenho em produção. Esses resultados não devem ser atribuídos ao trabalho.

Não foram inventadas referências bibliográficas. O manuscrito contém chamadas sem correspondência explícita na lista final de referências; cabe ao autor conferir as obras efetivamente consultadas, completar as referências e revisar as afirmações teóricas. As fontes técnicas primárias utilizadas nesta implementação estão identificadas no documento de pesquisa.
