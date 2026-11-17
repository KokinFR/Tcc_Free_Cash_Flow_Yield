# Estabilização e validação final do TCC FCF Yield

Auditoria de 17/11/2026, America/Sao_Paulo. Continuação da integração na branch `auditoria-etapa11`, sem push, merge ou remoção de históricos.

## 1. Resultado verificado

**396 testes aprovados, zero falhas, zero erros e zero ignorados; 272 subtestes aprovados.** A suíte mantém um aviso de depreciação de Starlette/httpx; não é falha de teste. Os 78 yields iniciais conservam exatamente FCF, capitalização e percentual. A recuperação documental permitiu acrescentar Unifique: **79 yields retrospectivos**, sem relaxar elegibilidade, quantidades, preços ou eventos.

| Métrica | Início desta etapa | Final retrospectivo | Final último fechamento |
|---|---:|---:|---:|
| Catálogo técnico | 1.219 | 1.219 | 1.219 |
| FCF validado pelo motor | 520 | **530** | **530** |
| Capitalização completa | 90 | **90** | **0** |
| FCF Yield completo/elegível | 78 | **79** | **0** |
| Sem yield | 1.141 | **1.140** | **1.219** |

Runs finais: `current=20261117T145319_76eb3201`, `latest=20261117T145359_7f76ae6e`. São reprocessamentos de dados preservados, não coletas novas. Os resultados anteriores permanecem em seus diretórios.

Evidências consolidadas: [resumo e verificações](evidencias/estabilizacao/report_20261117T180453085529/summary.json), [JUnit final](evidencias/estabilizacao/full_final_suite.xml), [baseline desta etapa](evidencias/estabilizacao/baseline.json).

## 2. Prova de preexistência dos 30 testes com falha e 14 com erro

Antes de restaurar arquivos ou instalar dependências, a execução do projeto integrado reproduziu **349 aprovados, 30 falhas, 14 erros e um ignorado**, com 209 subtestes aprovados. [JUnit inicial](evidencias/estabilizacao/baseline_suite.xml).

Foi preparado um checkout isolado do commit `00a301b` em `.audit/preintegration`, sem reset, checkout ou alterações na árvore de trabalho principal. Os 27 módulos originais foram comparados aos hashes congelados antes da integração, admitindo exclusivamente a representação LF/CRLF do checkout. [Prova da implementação anterior](evidencias/estabilizacao/preintegration_source_proof.json).

Essa cópia, ainda sem as fixtures restauradas e antes da instalação de PDFium, produziu **319 aprovados, as mesmas 30 falhas, os mesmos 14 erros e um ignorado**. A comparação não ficou restrita à contagem: os **44 identificadores individuais são iguais**. [JUnit pré-integração](evidencias/estabilizacao/preintegration_suite.xml), [comparação de mensagens e tracebacks](evidencias/estabilizacao/individual_test_failures_baseline.json).

Dos 44 problemas, **43 decorriam de evidências/fixtures ausentes** e **um de dependência ausente**. Os `TypeError` tinham como origem `read_json(...)=None` após a falta do arquivo; não foram corrigidos substituindo dados por objetos vazios. Os 14 erros ocorreram na preparação de classes de testes que compartilhavam arquivos ausentes.

A [tabela individual dos 44 testes](evidencias/estabilizacao/report_20261117T180453085529/TESTES_INDIVIDUAIS.md) apresenta, para cada identificador: tipo inicial, causa, arquivo/dependência exigido, correção e resultado final. Também estão disponíveis [JSON com as mensagens originais](evidencias/estabilizacao/report_20261117T180453085529/individual_test_causes.json) e [CSV](evidencias/estabilizacao/report_20261117T180453085529/individual_test_causes.csv).

Nenhum dos testes problemáticos foi removido, marcado como ignorado ou teve asserções enfraquecidas. Dois testes de estabilização foram acrescentados. O teste de estatísticas da coleta real da etapa 3, inicialmente ignorado pela falta de seus relatórios, passou após restaurar os registros originais de rede/cache: é reprodução offline, sem nova coleta de preços.

## 3. Restauração documental e dependências

A inspeção local encontrou `Rene\Test`, com 8.413 arquivos documentais e aproximadamente 9,15 GB. Não se copiou esse acervo inteiro. Foram restaurados **452 arquivos necessários, totalizando 341.946.199 bytes**, a partir dos originais locais. Cada registro conserva origem, tamanho, SHA-256, eventual confirmação em pacote histórico e situação do destino. Arquivos já existentes não foram substituídos.

Os manifests imutáveis estão em `docs/evidencias/estabilizacao/restored_evidence_*.json`. Fontes contábeis consumidas foram confrontadas também com os hashes exigidos pelas revisões ativas. Foram restaurados os insumos dos testes de Smart Fit, Allos, capital nativo, composição acionária, fontes cadastrais, informes mensais, replays da etapa 10 e outros casos vinculados individualmente no relatório.

**Divergência de pacote preservada:** `AUDITORIA_ETAPA10_COMPACTA.zip` em `Rene\Test` tem SHA-256 `bfc3c0e20361d5a11f63c13378faf5a31360da68fe4bb2b023e6027ed1b45e7f`, enquanto seu sidecar declara `8759a36e75dcbf38d9b378d9073c49ffd4b7f23db07cc6a98742e360463d3808`. Esse ZIP não foi usado como certificação de integridade. A divergência foi registrada, sem reescrever o ZIP ou seu hash. Os arquivos vieram da pasta original; hashes independentes, vínculos das revisões e pacotes históricos válidos foram conferidos quando disponíveis. Procedência local e confirmação externa de integridade são fatos distintos.

`pypdfium2==5.13.0` já constava de `requirements-audit.txt`, mas faltava no ambiente virtual e nas declarações de instalação usuais. Foi instalado com autorização de rede e incluído em `requirements.txt` e no extra `documents` de `pyproject.toml`. O teste que faz `patch('pypdfium2.PdfDocument')` passou sem alterar sua expectativa. `pip check` passou. O ambiente observado, inclusive Python e versões instaladas, está no [resumo](evidencias/estabilizacao/report_20261117T180453085529/summary.json) e em [requirements do ambiente testado](evidencias/estabilizacao/report_20261117T180453085529/tested_environment_requirements.txt).

## 4. Comparação dos notebooks: identidade antes da metodologia

O arquivo **`DRE DFP analise - dados CVM - FCF yield(4).ipynb` não foi localizado** no workspace nem nas áreas de projetos vizinhas inspecionadas. Não se atribuiu esse nome a outro arquivo.

Foram comparadas integralmente duas cópias efetivamente disponíveis:

| Identificação | Origem | Células | SHA-256 |
|---|---|---:|---|
| Referência usada na integração | Raiz deste projeto | 58 | `e1ec04594b5cc81b9c45a7fa7f088ba5b0c54259c00cebd341fd7abfe7cb9bd9` |
| Variante adicional, sem sufixo `(4)` | `Rene\Valuation_and_FCF` | 60 | `a0e292c45190b9071b08aef4b70e45b7c7c4e070304fbe0ca2501f5b585b6bf9` |

As cópias integrais, fontes, saídas armazenadas e [diff das células](evidencias/estabilizacao/report_20261117T180453085529/notebook_source.diff) foram preservados no diretório do relatório. [Identidade e contraprova de escala](evidencias/estabilizacao/report_20261117T180453085529/notebooks.json). Nenhum notebook foi executado e nenhum teve o conteúdo alterado. Autoria e relação entre a variante e a versão `(4)` permanecem não comprovadas.

| Regra | Notebook local, 58 células | Variante, 60 células | Decisão no TCC |
|---|---|---|---|
| Numerador | FCO + FCI total + arrendamentos com sinal | FCO + FCI total; arrendamentos calculados deixam de compor o FCF final | Manter FCO − CAPEX operacional; comparativo separado |
| CAPEX | Renomeia 6.02 como FCI_CAPEX | Mantém essa interpretação do total 6.02 | Rejeitar equivalência automática FCI/CAPEX |
| Escala monetária | Multiplicações posteriores por mil | Adiciona conversão por `ESCALA_MOEDA` para MIL e conserva as multiplicações posteriores | A variante pode converter MIL duas vezes; não integrar |
| Capitalização | Preços atuais e inferência de ON/PN por sufixos | Mantém inferências e multiplica por mil quando o total está entre zero e R$1 bilhão | Rejeitar correção por magnitude; usar quantidades/classes documentadas |
| Yield extremo | Divide por mil quando maior que 30% | Remove esse corte no yield, deslocando a heurística para o denominador | Nenhuma das duas heurísticas comprova escala |
| Zero | Parte do laço exige FCF diferente de zero | Aceita FCF zero e usa nulo para yield indisponível em parte do laço | Preservar a política já integrada: zero declarado válido; ausência não é zero |
| Ausências/duplicidades | Preenchimentos com zero; pivot sem identidade documental completa | Mantém esses riscos | Manter o seletor e as validações existentes |
| Escopo adicional | Ranking de carteira/tickers | Acrescenta valuation de crescimento constante e parâmetros fixos | Não ampliar o tema do TCC nem tratar parâmetros como evidência |
| Fluxo destrutivo legado | Ativado por padrão | Desativado e protegido por exceção | Não executar essas células |

**Contraprova reproduzível:** um valor CVM de 100 em MIL representa R$100.000. Na variante, a nova coluna `VL_CONTA_REAL` converte para 100.000; a multiplicação posterior conservada converte novamente para 100.000.000. Isso é um erro de fator mil na sequência do código, não uma divergência econômica. Milhão também não está plenamente coberto pelo simples teste `== 'MIL'`.

Esse exemplo considera `VL_CONTA` numérico. Se a leitura produzir texto, multiplicá-lo por inteiro repete a cadeia antes das extrações por regex, acrescentando um risco distinto de coerção. Os notebooks não foram executados para atribuir qualquer dessas situações a todos os seus resultados salvos.

Multiplicar uma capitalização abaixo de R$1 bilhão por mil cria uma descontinuidade: R$999.999.999 vira R$999.999.999.000, enquanto R$1.000.000.000 fica inalterado. A magnitude não comprova unidade acionária. Saídas aparentemente razoáveis após compensações de erros não validam a metodologia.

## 5. Investigação das 131 pendências de FCO, CAPEX e fontes

A população foi congelada pelo critério `blockers.primary.requirement == 'fcf'` do run inicial desta etapa. Não foi substituída por uma lista nova após as recuperações. As **131 linhas** contêm companhia/CNPJ, documento, versão, demonstração, fontes, hashes, rubricas bloqueantes, valores originais, escala, motivos específicos, decisão e comparação antes/depois: [JSON completo](evidencias/estabilizacao/report_20261117T180453085529/accounting_131.json), [CSV](evidencias/estabilizacao/report_20261117T180453085529/accounting_131.csv).

| Situação das 131 companhias originais | Quantidade |
|---|---:|
| FCF recuperado integralmente por fonte restaurada: Unifique | 1 |
| PDF primário verificado e lacuna específica documentada nos dossiês | 19 |
| PDF primário presente, mas abertura/reconciliação ainda necessária | 2 |
| Lacuna específica documentada em dossiê, sem PDF DFP vinculado no catálogo utilizado | 1 |
| Não cobertas pelos manifests de PDFs/notas primários revisados | 108 |
| **Total** | **131** |

As 108 últimas **não estão sem DFP estruturada**: suas linhas CVM e os impedimentos foram examinados e constam da fila. Falta nota/PDF primário suficiente, vinculado ao documento e à rubrica, no recorte documental auditado. A varredura dos 805 PDFs locais fora das pastas `antes`, com correspondência de CNPJ/ID e inspeção de dossiês complementares, não autoriza presumir aberturas inexistentes. Essa limitação de cobertura não é um erro de fórmula e não significa que a companhia nunca possa ser recuperada. A fila indica a informação de caixa/natureza que ainda precisa ser obtida; não houve coleta externa em massa para fabricar completude.

Exemplos de impedimentos reais mantidos:

- **Padtec:** DFC padronizada/CSV em UNIDADE versus corpo anual em milhares; não liberar FCF por suposição de fator mil.
- **TIM:** R$35,095 milhões de Outros sem abertura integral. O resíduo de movimentação de arrendamento de R$35,096 milhões não coincide e não comprova os componentes brutos; a aproximação foi rejeitada.
- **Azevedo & Travassos Energia:** agregado de aquisições de R$65,768 milhões mistura naturezas e caixa/não caixa; adições patrimoniais de R$67,747 milhões não o substituem. Conversão de créditos em capital não comprova a distribuição desse agregado.
- **Even/Melnick:** contraprovas anuais revelam aquisições/baixas líquidas ou rótulos padronizados insuficientes. A revisão não transforma entradas líquidas em CAPEX zero nem usa líquido como compra bruta.
- **TOTVS/Hapvida/Hidrovias e operações descontinuadas:** FCI agregado não discrimina aquisições operacionais, alienações, aplicações e negócios; nome da entidade não prova natureza societária de todo o fluxo.
- **NutriPlant/Allpark/Belora:** ausência de descendentes de investimento ou da própria conta não é declaração explícita de CAPEX zero.
- **Metisa/Taurus:** rótulos curtos de imobilizado/intangível, realizável longo prazo ou crédito a ligadas ainda exigem ponte de caixa e natureza. Não se inferiu desembolso bruto a partir de saldos.

### Correção parcial documentada da Suzano

A revisão anterior de pesquisa estava em `etapa11/coverage`, sem registro ativo. O PDF primário foi conferido por SHA-256 e renderizado; páginas físicas 27, 138, 148 e 149 foram inspecionadas visualmente, com políticas complementares nos físicos 104/115.

Foram registrados, exclusivamente para DFP 154674 v1, CNPJ/escopo/período/valor/unidade comprovados:

1. Inclusão dos R$7,913483 bilhões de formação florestal declarados como caixa na DFC: a nota descreve florestas de ciclo de 6–7 anos e separa adições de valor justo, exaustões, compras de controle, alienações e baixas. Não se generaliza a qualquer ativo biológico nem a estoques agrícolas.
2. Exclusão de R$9,392 milhões de outros investimentos, identificados como instrumentos financeiros/participações separados dos ativos operacionais.
3. **Reabertura como ambíguo** do adiantamento de R$300,040 milhões a fomento/parcerias. O classificador o excluía pela palavra “recebimento”, mas a nota 10 distingue adiantamentos, madeira/floresta e possível quitação por terceiros; não há abertura suficiente para incluir ou excluir tudo.

O FCO permaneceu R$18,152175 bilhões. O CAPEX parcial conhecido passou a R$12,574801 bilhões, mas **FCF e yield continuam nulos**, bloqueados por `capex_ambiguo:6.02.07`. Não se divulgou o FCO menos esse CAPEX parcial como numerador validado. Duas classificações foram resolvidas e uma exclusão indevida foi corrigida; isso não conta como companhia recuperada.

A configuração ativa recebeu somente uma revisão nova. Os **47 registros anteriores foram conservados integralmente** e seus bytes anteriores foram arquivados. [Transição e hashes](evidencias/estabilizacao/configuration_transition_suzano.json), [revisão, fonte e replay](evidencias/estabilizacao/suzano_partial_registered.json). O teste novo reproduziu primeiro `exclude` indevido e depois passou com a rubrica ambígua e bloqueante.

## 6. Bloqueios recuperados e preservação dos indicadores

As faltas de fonte física atingiam **14 companhias**; após a restauração dos arquivos corretos, esse bloqueio passou a **zero**. Dez delas passaram de FCF nulo para FCF validado. As demais continuam bloqueadas por outras causas, sem ignorá-las.

| Companhia | FCF recuperado (R$) | Resultado de elegibilidade/mercado |
|---|---:|---|
| Rumo Malha Sul | -7.194.000 | Fora do ranking |
| Unifique | 201.040.000 | Yield elegível recuperado: **10,413538947329783%** |
| Rumo Malha Norte | 1.872.516.000 | Fora do ranking |
| Banestes | -292.256.000 | Atividade financeira excluída |
| Rumo Malha Central | 800.238.000 | Fora do ranking |
| Rumo Malha Oeste | -65.070.000 | Fora do ranking |
| Virgo Securitização | 35.966.000 | Atividade financeira excluída |
| Enauta Participações | -943.697.000 | Elegibilidade/cobertura pendente |
| Cosan Logística | 1.579.179.000 | Elegibilidade/cobertura pendente |
| Cosan Limited | 1.630.643.000 | Elegibilidade/cobertura pendente |

[Memórias e hashes das recuperações](evidencias/estabilizacao/report_20261117T180453085529/recovered_fcf.json). Apenas **Unifique** pertencia à população inicial dos 131 impedimentos contábeis de companhias elegíveis; não se apresentam as outras nove como recuperação dessa fila. A aritmética do catálogo é `520 + 10 = 530`; a do ranking é `78 + 1 = 79`.

Os 78 CNPJs preservados e a comparação exata de seus componentes constam do resumo automatizado. Não houve alteração de preço, quantidade ou escala para obter o novo yield; o denominador já estava completo, mas o numerador estava bloqueado pela falta do PDF.

## 7. Diagnóstico específico do último fechamento

O cenário continua com **zero capitalizações completas e zero yields**. Não é defeito do filtro público nem consequência da exclusão de yields negativos. É falta de comprovação das quantidades na data de preço e dos eventos entre as posições disponíveis e o pregão selecionado.

A coorte que já possui simultaneamente FCF, identidade, quantidades e preços passou de 87 para **88 companhias**, após recuperar o FCF da Unifique. São **106 classes**. Cada linha registra quantidades, tesouraria, posição, validade, preço/pregão, prova de eventos por classe, alcance de informes mensais e documento necessário: [JSON por classe](evidencias/estabilizacao/report_20261117T180453085529/latest_class_audit.json), [CSV](evidencias/estabilizacao/report_20261117T180453085529/latest_class_audit.csv).

| Fato observado nas 106 classes | Distribuição |
|---|---|
| Pregões dos snapshots preservados | 83 classes em 13/11/2026; 23 em 12/11/2026 |
| Posição utilizada | 60 em 31/12/2025; 40 em 30/09/2026; duas em 31/03/2026; duas em 30/06/2026; uma em 30/10/2026; uma em 28/02/2026 |
| Informe mensal próprio identificado na pesquisa anterior | 56 classes com ponto em 31/10/2026; 50 sem ponto pertinente |
| Prova de eventos no intervalo requerido | Nenhuma das 106 classes tem prova completa |
| Informes mensais cobrindo o intervalo original até o preço | Zero |

O pedido de processamento é 17/11/2026, mas os preços são snapshots anteriores; não se afirma ter coletado o fechamento mais recente dessa data. Mesmo os pontos de outubro não autorizam estender capital/tesouraria até 12–13 de novembro. Informes de ações próprias não comprovam emitidas; posição de controlada/administrador não é tesouraria da emissora; ausência de operação no índice não é prova de invariância. No caso Telebras, a autorização de aumento em 13/11 não demonstra por si a emissão/subscrição efetiva ou a quantidade no fechamento.

Uma solução verificável exige posição exata no pregão, ou cadeia documental de eventos/invariância cobrindo **emitidas e tesouraria de cada classe** até esse pregão. Os dados disponíveis não satisfazem esse requisito para essa coorte; não foram inventadas pontes temporais. Os replays existentes de posição e tesouraria passam, confirmando que a insuficiência documental é distinta de falha do parser.

### Causas principais, mutuamente exclusivas

| Causa | Retrospectivo | Último fechamento |
|---|---:|---:|
| Elegibilidade | 951 | 949 |
| Documento/demonstração anual | 2 | 2 |
| FCO/CAPEX/fontes | 130 | 128 |
| Quantidades/classes/escala | 39 | 43 |
| Preços | 10 | 9 |
| Eventos/vigência | 8 | 88 |
| **Sem yield** | **1.140** | **1.219** |

Outros bloqueios coexistem: por exemplo, 317 companhias no catálogo `latest` têm ausência de prova temporal de eventos/capital, mas muitas são classificadas antes por outra causa. Não se somam todas as mensagens para contar companhias.

## 8. Interface e validações finais

Chrome/Playwright validou a aplicação real em `http://127.0.0.1:8765`: **79 resultados completos**, ordenação, busca por CNPJ, paginação, filtro setorial, memória de cálculo, layout móvel e redirecionamento da antiga listagem pública. Os cenários vazios não reutilizam retrospectivos. As chamadas da interface mantêm `status=calculado&eligibility=eligible`, e o teste de rede registrou somente GETs, nenhum disparo de coleta. [Resultado do navegador](evidencias/integracao_metodologia/browser_20261117T175716631058/result.json), com imagens no mesmo diretório.

Validações executadas:

- Suíte completa: `396 passed`, `272 subtests passed`, nenhuma falha/erro/ignorado.
- Regressões novas: correção documental Suzano e integridade dos bytes de todas as fixtures restauradas.
- `pip check`, compilação dos scripts e `git diff --check`: aprovados; avisos de conversão LF/CRLF do Git não indicam erro de conteúdo.
- Relatório automatizado: os 44 problemas preexistentes agora passam; os 78 yields antigos são economicamente idênticos; o gate público corresponde exatamente aos yields completos.
- Arquivos de código do motor/interface e demais insumos congelados nesta etapa permanecem iguais; única mudança entre os arquivos congelados é a configuração contábil com transição append-only auditada. Os preços e o bundle de mercado não foram modificados.
- O relatório anterior da integração foi adaptado para reconhecer **somente** transições documentadas de configuração com cópia anterior, hashes e registros conservados. Continua rejeitando alterações não justificadas e não reescreve relatórios anteriores.

## 9. Arquivos alterados e reprodução

Nesta etapa: `requirements.txt`, `pyproject.toml`, `config/accounting_reviews.json`, `scripts/report_methodology_integration.py` e documentação/README. Novos scripts: `prepare_stabilization.py`, `restore_stabilization_evidence.py`, `register_stabilization_review.py`, `report_stabilization.py`; novo teste `tests/test_stabilization.py`. O motor principal e os filtros da interface da integração foram preservados.

```powershell
# Instalação reprodutível do projeto e extras necessários
.\.venv\Scripts\python.exe -m pip install -e ".[test,documents]"
# Suíte integral, sem acessar provedores externos
.\.venv\Scripts\python.exe -m pytest -q
# Servidor local
.\.venv\Scripts\python.exe -m fcf.cli serve --port 8765
# Verificação no navegador, somente leitura
.\.venv\Scripts\python.exe scripts/validate_integration_browser.py
# Novo relatório imutável dos runs/testes preservados desta etapa
.\.venv\Scripts\python.exe scripts/report_stabilization.py
# Reprocessamento explícito somente dos dados locais, quando necessário
.\.venv\Scripts\python.exe -m fcf.cli process
.\.venv\Scripts\python.exe -m fcf.cli process --scenario latest
```

`prepare_stabilization.py` conserva a baseline e prepara a reprodução pré-integração; não deve ser confundido com uma baseline regenerada após correções. `restore_stabilization_evidence.py --source CAMINHO` depende do acervo local `Rene\Test` ou de cópia equivalente e nunca substitui arquivos existentes. `register_stabilization_review.py` recusa duplicidade: não deve ser repetido para sobrescrever a revisão já registrada. Os logs pré-integração foram produzidos antes de instalar PDFium; reproduzi-los exige considerar essa diferença de ambiente, explicitada nos tracebacks.

Limitações remanescentes: versão `(4)` do notebook não disponível; conflito de hash do ZIP compacto 10 sem explicação comprovada; 130 pendências contábeis retrospectivas, das quais muitas exigem novas fontes primárias; falta de prova temporal no último fechamento; cobertura cadastral e de preços históricos incompleta em parte do catálogo. Suíte verde comprova as verificações implementadas e seus casos, não certifica economicamente todas as demonstrações nem elimina limitações documentais reais.
