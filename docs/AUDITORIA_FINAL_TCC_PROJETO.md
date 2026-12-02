# Auditoria final do TCC e do Observatório FCF

Revisão de 17/11/2026, horário de São Paulo. O trabalho examina o aplicativo na base `af59093`, os insumos preservados, o PDF de Francisco Rafael Batista Vieira e as correções de apresentação desta revisão. O [artigo editável](TCC_TEXTO_REVISADO.md) e o [PDF revisado](<../output/pdf/Francisco Rafael Batista Vieira - TCC revisado.pdf>) acompanham esta auditoria.

## Resultado da auditoria

O software reproduziu **530 FCFs validados, 90 capitalizações retrospectivas e 79 yields completos e elegíveis**. O último fechamento permaneceu com **zero capitalizações completas e zero yields**, pois ainda faltam provas temporais. Os 79 yields foram recalculados a partir das fontes estruturadas e das memórias, com diferença máxima de **3,19293 × 10⁻¹⁴ ponto percentual**. A nova leitura dos oito casos documentais confirmou a pertinência de manter as pendências e os percentuais extremos examinados. A alteração funcional desta revisão foi visual. O estado **Valor utilizado no cálculo** aparece em verde e **Zero declarado — sem impacto no cálculo** aparece em cinza.

| Indicador | Antes da integração | Após integração | Após estabilização | Reprocessamento final |
|---|---:|---:|---:|---:|
| FCFs disponíveis, retrospectivo | 526 | 520 | 530 | 530 |
| Capitalizações completas, retrospectivo | 90 | 90 | 90 | 90 |
| Yields publicados, retrospectivo | 88 | 78 | 79 | 79 |
| Yields, último fechamento | 0 | 0 | 0 | 0 |

Os critérios públicos foram reforçados na integração. Assim, a diferença de 88 para 78 combina mudanças de cobertura e elegibilidade, com identidades e motivos preservados. Os 78 yields da base integrada foram mantidos exatamente na estabilização. Unifique foi recuperada com a fonte correta. Entre os 131 impedimentos contábeis iniciais, houve uma recuperação integral e uma revisão parcial, Suzano. Nesta revisão final foram recuperados **zero impedimentos adicionais**. Os [resultados da integração](evidencias/integracao_metodologia/report_20261117T172125967175/RESULTADOS.md) e a [estabilização](ESTABILIZACAO_VALIDACAO_FINAL.md) preservam os recortes e a comparação individual.

## Diagnóstico do software

A coleta e o índice cobrem todos os exercícios anuais locais disponíveis, de 2010 a 2026. O seletor aplica corte às datas de referência e recebimento, escolhe a última entrega recebida por CNPJ e preserva a versão e o ID. Uma reapresentação pode ser de exercício anterior. Conflitos de identidade ou referências distintas na mesma data de recebimento são registrados. `match_document` liga o resultado à versão exata. `statements.py` conserva a diferença de escopo e exige comprovação para mudar de quadro quando o consolidado está integralmente zerado. ITR pode sustentar a posição acionária sem mudar a DFC anual usada no numerador.

O motor normaliza moeda e escala por linha. O FCO vem de `6.01`. O CAPEX é a soma dos desembolsos de ativos operacionais de longo prazo, distinguindo 6.02 total, outros investimentos, agregados, alienações e aquisições. As aberturas vinculadas a documentos preservam os dados originais. A hierarquia evita somar a mesma aquisição em pai e filho. Valores ausentes, escala desconhecida e compensações que deixam saldo zero sem abertura mantêm seus diagnósticos. A amortização de arrendamento em financiamento permanece fora da medida principal. A comparação algébrica com o notebook conserva seu papel diagnóstico.

O denominador exige as ações de cada classe menos a tesouraria, escala comprovada, preço bruto em BRL temporalmente compatível e eventos reconciliados. A soma de valores de ações de todas as classes considera controladores e demais acionistas. Controladores não são excluídos como se a medida fosse free float. Units e BDRs não substituem classes automaticamente. A avaliação temporal de registro e negociação é independente do cálculo financeiro. Instituições financeiras, seguradoras e previdência estão fora do escopo. Holdings com natureza operacional comprovada podem ser elegíveis. Registros suspensos ou cancelados na data-alvo e casos sem evidência suficiente não ingressam no ranking.

O FastAPI serve a interface HTML/CSS/JavaScript e os resultados JSON/CSV. O processamento é explícito, em operação separada da navegação. O gate `is_rankable` exige estados contábil, de mercado e elegibilidade completos, campos essenciais e identidades financeiras coerentes. O resumo, ranking e detalhe público utilizam essa condição. O catálogo e as pendências ficam disponíveis na consulta técnica. Os três cenários conservam dados e mensagens próprios. A validação percorreu o produto real com Chrome e Playwright.

## Matriz de alinhamento e correções

| Objetivo ou requisito | Método descrito no artigo revisado | Implementação | Teste ou evidência | Resultado observado | Situação |
|---|---|---|---|---|---|
| Fundamentar o indicador | §§2.2–2.4, FCO e CAPEX de caixa com denominador de patrimônio acionário | `accounting.py`, `market.py`, `calculations.py` | CPC 03, CPC 06, CFA Institute, S&P e dossiês | Medida observada e fórmula reproduzida | Implementado e validado no recorte |
| Automatizar a ingestão anual | §§3.2–3.3, índice de todos os ZIPs locais e entrega por CNPJ | `collection.py`, `selection.py`, `pipeline.py` | `test_core.py`, `selected_documents.csv`, manifestos | 1.219 CNPJs únicos em cada cenário | Implementado e validado |
| Distinguir entregas e escopos | §§2.1, 3.3, corte, versão, consolidação e aplicabilidade | `selection.py`, `statements.py`, `config/statement_reviews.json` | `test_stage4_statements.py`, DFP TIM 154688 v1 | TIM individual por revisão documentada, CAPEX ainda pendente | Implementado com limitações |
| Normalizar e classificar | §§2.2, 3.3–3.4, valor bruto, escala e hierarquia | `normalization.py`, `accounting.py`, `reviews.py` | `test_zero_impact.py`, `test_accounting10.py`, auditoria individual | 895 linhas de DFC conciliadas nos yields, 530 FCFs disponíveis | Implementado com limitações de evidência |
| Calcular FCF | §§2.3, 3.4, FCO menos desembolso operacional | `accounting.py`, `calculations.py` | DFPs e recálculo decimal de 79 resultados | CAPEX positivo, FCF negativo permitido, resultado ausente mantido quando incompleto | Implementado e validado |
| Controlar arrendamentos e comparação | §§2.3, 4.5, medida principal e cenário algébrico | `methodology.py`, `accounting.py`, `web/app.js` | `test_methodology_integration.py`, Petrobras | R$ 91,619 bi na medida principal e R$ 61,782 bi na comparação | Implementado e validado |
| Conciliar classes e mercado | §§2.4–2.5, 3.5, emitidas menos tesouraria, preço e eventos | `capital.py`, `market.py`, `market_selection.py`, `market_batch.py` | `test_stage4_market.py`, `test_stage5_events.py`, reconciliação decimal | 90 denominadores completos, 91 classes nos 79 yields | Implementado com limitações temporais |
| Aplicar elegibilidade | §3.5, cadastro, negociação e natureza da atividade na data | `eligibility.py`, `official_identity.py`, `calculations.py` | `test_eligibility7.py`, `test_activity_sources11.py` | 268 elegíveis no retrospectivo, 79 publicáveis | Implementado e validado |
| Expor memória e cobertura | §§4.2–4.3, catálogo técnico separado do ranking | `api.py`, `diagnostics.py`, `web/app.js` | Verificação no navegador e chamadas à API | Busca, ordenação, setor, paginação, detalhe e estados contábeis | Implementado e validado |
| Diferenciar cenários | §§2.5, 4.5, data de balanço e vigência no último pregão | `market_clock.py`, `market.py`, `api.py` | `latest_class_audit.csv`, navegador | Retrospectivo com 79, último fechamento vazio | Implementado com limitação de cobertura |
| Descrever tecnologias reais | §§4.1–4.2, Python/pandas/HTTPX/FastAPI e HTML/CSS/JS | `pyproject.toml`, `src/fcf/`, `web/` | Inventário de módulos e navegador | Trechos de Flask, gráficos e benchmark removidos | Descrito incorretamente no original, corrigido |
| Medir desempenho e uso com participantes | §4.6, limites da validação | Fora das funcionalidades demonstradas | Verificação funcional sem participantes | Sem medição de desempenho, acessibilidade completa ou estudo com investidores | Não implementado |
| Garantir reprodução | §3.6, cache, manifestos e histórias de execução | `storage.py`, `pipeline.py`, scripts de auditoria | Hashes e comparação antes/depois | Registros financeiros idênticos nos dois cenários | Implementado com dependência dos insumos locais |

## Reconciliação de todos os yields e capitalizações

Foram usados os runs congelados `20261117T145319_76eb3201` (`current`) e `20261117T145359_7f76ae6e` (`latest`), confrontados com os reprocessamentos `20261117T153350_ded91264` e `20261117T153420_a1e40c3d`, respectivamente. A comparação incluiu documentos selecionados, DFCs, memórias de cálculo, mercado, elegibilidade, percentuais, posições e impedimentos de cada CNPJ. Os arquivos congelados mantiveram a assinatura e os módulos Python coincidiram com o manifesto. Os dois ponteiros `data/latest_*.json` passaram a apontar para as novas execuções. A [evidência de reprocessamento](evidencias/estabilizacao/auditoria_final_20261117T183424874324.json) registra os resultados e hashes.

A auditoria conferiu os 90 denominadores completos com aritmética decimal. Destes, 9 não ingressaram no ranking por elegibilidade e 2 por FCF pendente. Para os 79 yields publicados, o script confrontou **cada conta registrada** com a linha do arquivo DFP do mesmo exercício, CNPJ, código CVM e versão. Em seguida, recalculou as escalas e o CAPEX conforme as classificações registradas, verificando os sinais, a reconciliação das três aberturas de componentes e a ausência de sobreposição entre pais e filhos incluídos. No denominador, refez emitidas menos tesouraria, verificou escala e quantidades das posições anuais quando aplicáveis, preço, fonte, janela e data comum entre classes. Em seguida, recalculou todos os percentuais e conferiu a ordem publicada. Há 61 positivos e 18 negativos. O [CSV dos 79 yields](evidencias/estabilizacao/auditoria_79_yields.csv) registra período de referência, pregão, códigos, valores e diferença numérica por companhia.

Nenhuma divergência aritmética material foi detectada. As classificações de natureza econômica e as provas temporais são verificáveis pelos dossiês registrados e tiveram inspeção primária aprofundada nos oito casos abaixo. O CSV cobre todas as memórias e linhas DFC dos resultados. A revisão primária das notas e dos eventos foi feita por amostragem intencional, com alcance diferente da reconciliação aritmética integral.

| Companhia | DFP | FCF (R$ milhões) | Yield retrospectivo | Decisão e fundamento |
|---|---|---:|---:|---|
| Petrobras | 155122 v1 | 91.619,000 | 22,3322% | FCO menos aquisição de imobilizado e intangível, capital com ON e PN |
| WEG | 154872 v1 | 3.759,712 | 1,8472% | CAPEX com imobilizado e intangível. Tesouraria por posição |
| TIM | 154688 v1 | — | — | Individual documentada. Outros `6.02.04` de R$ 35,095 mi sem abertura integral |
| Vale | 155313 v2 | — | — | `6.02.10` de R$ 605 mi e preferenciais especiais sem preço comprovado |
| Magazine Luiza | 155314 v1 | 14.827,758 | 214,1212% | DFC primária conciliada. Classe ON, tesouraria e bonificação compatíveis com o preço ex |
| Allied | 155691 v1 | 2.171,050 | 280,2670% | DFC primária conciliada. Quantidade ON e preço do pregão preservados |
| Unifique | 155459 v1 | 201,040 | 10,4135% | Recuperação do PDF com SHA válido. Carteiras operacionais abertas em nota |
| Suzano | 154674 v1 | — | — | Formação florestal comprovada. Fomento `6.02.07` de R$ 300,040 mi permanece ambíguo |

As DFCs de Allied e Magazine Luiza mostram pagamentos a fornecedores conveniados de R$ 1.666,251 milhões e R$ 13.469,289 milhões em financiamento. Essas apresentações explicam a exposição do indicador à classificação da DFC. A magnitude equivale a 76,45% e 85,69% dos respectivos FCOs e não mede, isoladamente, efeito causal. Os fluxos gerenciais têm ajustes próprios. Os numeradores da aplicação usam a conta 6.01 e o CAPEX conforme a metodologia documentada. Os valores, PDFs, páginas, hashes, quantidades, bonificação da Magazine Luiza e regras do CPC 03 estão no [dossiê dos oito casos](evidencias/estabilizacao/casos_financeiros_auditoria_final.md).

Automob (155,2465%) é o terceiro yield acima de 100%. Sua memória parte de FCO de R$ 1.089,712 milhões, CAPEX de R$ 357,443 milhões, 37.886.057 ON líquidas e cotação preservada de aproximadamente R$ 12,45 em 30/12/2025. O denominador é R$ 471,681 milhões. A quantidade registrada coincide com a composição anual. A memória associa o evento societário ao IPE 1019803 e a quantidade à DFP/FRE. Na TPI (99,7937%), a composição anual de 44 milhões de ações e as 623.350 em tesouraria são usadas com o fechamento de aproximadamente R$ 5,37. Esses exames sustentam a conciliação do recorte. A comparabilidade de geração recorrente nessas companhias continua dependente da leitura de suas notas.

## Último fechamento e pendências

A investigação complementar de 18/11/2026 cruzou as 106 classes com os índices oficiais e leu os atos de novembro priorizados. Encontrou três avanços quantitativos parciais, em Technos, Cogna e Jalles Machado, sem comprovação completa para o pregão. A [auditoria complementar](evidencias/estabilizacao/latest_20261117/README.md) detalha as 270 companhias elegíveis pendentes e a prova a obter por classe.

As cotações observadas no cache incluem 12 e 13/11/2026. As posições de muitas classes têm referência em 31/12/2025 ou 30/09/2026. Posições mensais de 31/10/2026 também exigem prova de vigência posterior. Há 88 companhias e 106 classes com FCF, identidade, quantidades e preços que ainda dependem de evidência de eventos e data de capital. Exemplo: as quantidades de Petrobras no ITR de setembro estão identificadas. Para utilizá-las em novembro, falta comprovação de vigência ou invariância das emitidas e da tesouraria no intervalo. Retorno vazio do provedor não comprova ausência de eventos.

| Causa principal | Retrospectivo | Último fechamento |
|---|---:|---:|
| Elegibilidade | 951 | 949 |
| FCF | 130 | 128 |
| Preços | 10 | 9 |
| Eventos | 8 | 88 |
| Quantidades | 39 | 43 |
| Documento anual | 2 | 2 |
| Publicados | 79 | 0 |

Os [requisitos por classe](evidencias/estabilizacao/report_20261117T180453085529/latest_class_audit.csv) preservam os intervalos e causas sobrepostas. A [fila dos 131 casos iniciais](evidencias/estabilizacao/report_20261117T180453085529/accounting_131.csv) registra uma recuperação integral, 19 com PDF e lacuna específica, 2 com PDF ainda dependentes de abertura, 1 com lacuna descrita sem PDF anual vinculado e 108 sem fonte primária explicativa suficiente nos manifests revisados. Os 108 têm linhas de DFP estruturada. O detalhamento de Suzano acrescentou informação verificável sem fechar a conta residual.

## Comparação de notebooks

Foram comparadas estaticamente as 58 células do notebook raiz e a variante de 60 células localizada em `../Valuation_and_FCF`. A versão com sufixo `(4)` não foi encontrada. Os [dossiês da integração](INTEGRACAO_METODOLOGIA_PROFESSOR.md) e da [estabilização](ESTABILIZACAO_VALIDACAO_FINAL.md) registram os hashes, a diferença por células e as saídas preservadas. O notebook raiz usa FCO mais FCI total e arrendamentos com sinal. A variante retira os arrendamentos da expressão, mantém investimento total, adiciona conversão por escala que pode ser aplicada duas vezes e introduz correção de capitalização por magnitude. A variante inclui ainda valuation por crescimento constante. O projeto preserva a comparação diagnóstica e usa contas operacionais de longo prazo comprovadas para o CAPEX. Ajustes do denominador ou yield por magnitude carecem de prova de unidade e não integram o ranking.

## Revisão acadêmica e referências

| Local no original de 17 páginas | Correção implementada |
|---|---|
| Capa e rosto, pp. 1–2 | Substituído o marcador de curso pelo bacharelado já identificado. Preservados autor, orientador, local, ano e tema. Título ajustado para “com base no”. Natureza converteu-se de projeto de pesquisa para artigo de TCC em revisão. |
| Sumário, p. 3 | Sumário com números reais e links. Acrescentados resumo e folha de aprovação a preencher após a defesa. |
| Problema e objetivos, pp. 4–5 | Preservada a questão de automação. Ranking público, catálogo técnico e escopo de validação passaram a corresponder ao produto. |
| Fundamentação, pp. 6–11 | Corrigidos trechos truncados e chamada `202c`. Definidos CAPEX operacional, zero versus ausência, capitalização e arrendamentos. Distinção entre proxy anual, FCFF, FCFE e fluxo livre gerencial. |
| Método, pp. 11–14 | Aplicação, fontes, escolha documental, checagem por classes e estratégia de verificação vinculadas ao código e aos runs. Retiradas atribuições metodológicas específicas sem trechos verificáveis. |
| Arquitetura e conclusão, pp. 15–16 | Seções preenchidas com fluxo, módulos, interface, tabelas, casos, resultados e limites. Corrigidas afirmações sobre Flask, gráficos, ingestão de apenas um exercício e vetorização como desempenho demonstrado. Redigidas três considerações finais. |
| Referências, p. 17 | Entradas do texto revisado conferidas com fontes primárias, datas e acesso. Livros originais sem uso verificável no corpo foram retirados da bibliografia da revisão. O original e a auditoria registram o histórico. |

O PDF usa A4, Times New Roman 12 no corpo, espaçamento simples, margens de 3 cm superior/esquerda e 2 cm inferior/direita, sumário navegável, paginação textual, quadros e tabelas com fontes. São 18 páginas físicas e 12 páginas da introdução às considerações finais. O manual publicamente vinculado indica esse intervalo para artigo, com resumo em português. A banca e a data de aprovação permanecem em branco. Cabe à orientação confirmar o modelo interno aplicável em 2026 e as versões da ABNT exigidas. [Manual de TCC da Faculdade Católica da Paraíba](https://catolicapb.com.br/v2/wp-content/uploads/2023/02/MANUAL_DE_TCC_DA_CATOLICA_-_atualizado.pdf) · [Regulamento institucional](https://catolicapb.com.br/documentos-normativos/).

O [quadro de fontes acadêmicas](evidencias/estabilizacao/fontes_academicas_conferidas.md) traz URLs, edições e limites. Koller/Goedhart/Wessels 2025, Damodaran 2024, Gil 2026, Reis/Housley 2022, Van Steen/Tanenbaum 2017 e Sommerville têm metadados localizados com graus distintos de confirmação. Para reinserir as chamadas, é necessário identificar as páginas efetivamente consultadas, em especial a edição de Sommerville e a obra de Damodaran. A referência S&P consultada é de fevereiro de 2026. A edição S&P 2021 citada no original carece de comprovação. As referências de livros da página final original (Assaf Neto, Copeland/Koller/Murrin, Damodaran 2012, Fortuna, Gitman/Zutter) precisam de conferência de edição e de uso efetivo se forem reincorporadas.

## Testes, interface e reprodução

- **Suíte final**: 396 testes e 272 subtestes aprovados, zero falhas, erros e ignorados. Permanece um aviso Starlette/httpx. [JUnit](evidencias/estabilizacao/auditoria_final_suite.xml).
- **Falhas preexistentes**: 30 falhas e 14 erros reproduzidos pelos mesmos identificadores na versão pré-integração. A estabilização restaurou fixtures de 43 casos e a dependência de um caso. [Causas individuais e resultados](evidencias/estabilizacao/report_20261117T180453085529/TESTES_INDIVIDUAIS.md).
- **Navegador**: 79 resultados públicos, ordenação, busca por CNPJ, filtro setorial, paginação, memória Petrobras, etiquetas cinza e verde, cenário vazio, largura móvel e navegação exclusivamente GET. [Registros e capturas](evidencias/integracao_metodologia/browser_20261118T022755390318/result.json).
- **Cache da interface**: a versão anterior do JavaScript reproduziu o fundo verde no zero declarado. As URLs de JavaScript e CSS foram versionadas. O ensaio com os arquivos antigos disponíveis nos endereços anteriores confirmou os fundos cinza `#e5e7eb` e verde `#e9f5ee` após o carregamento da página atualizada. [Cores computadas no Chrome](evidencias/estabilizacao/latest_20261117/cores_cache.json).
- **Preservação**: SHA-256 do PDF original `08a84025448891fabce8d4d8fe99711c6c48014114fe8ebfbec2a47a539dbe65`. SHA-256 do PDF revisado `84193631c29be727395e607c61ec77f7c43b1b90f9fff991497b3411279fe27a`. As 18 páginas foram renderizadas e inspecionadas. Mantidos os arquivos de evidência e os runs anteriores. Os ponteiros correntes registram o reprocessamento com conteúdo financeiro equivalente.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts/audit_final_alignment.py
.\.venv\Scripts\python.exe scripts/audit_ranked_yields.py --run 20261117T153350_ded91264 --output tmp/auditoria_79_reproducao.csv
.\.venv\Scripts\python.exe -m fcf.cli serve --port 8766
```

Com o servidor em execução, rode `scripts/validate_integration_browser.py --url http://127.0.0.1:8766` com o Python do ambiente virtual. A opção `--reprocess` de `audit_final_alignment.py` cria runs atuais com cache, usando o corte corrente do pipeline. Para comparar com o recorte congelado, prefira a execução sem essa opção após restaurar os ponteiros e insumos datados. Para gerar o PDF neste ambiente, instale `requirements-tcc.txt` e execute `scripts/build_revised_tcc.py`. O gerador requer Times New Roman e o run auditado indicado no JSON, além da captura preservada.

## Organização e entregáveis

- `README.md` orienta instalação, uso, limites e os caminhos existentes das evidências. As seções anteriores permanecem como registros históricos.
- `web/app.js`, `web/style.css` e `scripts/validate_integration_browser.py` registram a troca das cores na memória contábil e a verificação de navegador.
- `scripts/audit_final_alignment.py`, `scripts/audit_ranked_yields.py` e as evidências de estabilização documentam reprocessamento, conciliação e resultados por companhia. Os PDFs e os manifestos históricos preservam os bytes exigidos pelas validações.
- `docs/TCC_TEXTO_REVISADO.md`, `scripts/build_revised_tcc.py` e `requirements-tcc.txt` compõem a fonte reproduzível do PDF. O artefato final está em `output/pdf/`. A área `tmp/pdfs/` foi usada para extração e renderização de revisão.
- Os arquivos maiores em `docs/evidencias/` dão suporte às validações por hash e aos testes. Sua migração exigiria pacote e revisão dos caminhos. `data/raw/` e `data/runs/` contêm insumos e runs locais ignorados pelo Git. Para reprodutibilidade em outra máquina, preserve também os arquivos locais, o pacote de mercado e os ponteiros das execuções. A dependência de evidências históricas impede reconstruir o mesmo lote com mera instalação do pacote.

## Avaliação para orientação e banca

**Projeto de software.** Funcional e testado no ambiente local. Os dois cenários são reproduzíveis com o pacote preservado. A principal limitação operacional é a ausência de indicadores no último fechamento por cobertura de capital e eventos. As 130 pendências contábeis acompanhadas permanecem identificadas. A troca visual dos estados foi testada. A revisão dos cálculos não demonstrou defeito no motor que justificasse mudar fórmula ou liberar registros.

**Documento do TCC.** O artigo revisado demonstra os objetivos por referências, descrição do pipeline, resultados e testes. A conclusão corresponde ao alcance empírico. A versão é adequada para revisão do orientador. A modalidade, a folha oficial de aprovação, o formato final e eventual exigência de resumo em outro idioma precisam de confirmação institucional antes do depósito.

**Alinhamento.** Os resultados do artigo correspondem ao software, aos runs e à política de publicação. As diferenças da fórmula do notebook, de arrendamentos e de medidas gerenciais estão documentadas. O material está preparado para revisão do orientador, com decisões acadêmicas explícitas e evidências para demonstração.

Decisões para orientação:

1. Confirmar a modalidade artigo e eventual modelo de Ciência da Computação adotado para 2026. Validar forma final do título e dos elementos pré-textuais.
2. Confirmar a denominação de indicador de FCF operacional de caixa e o tratamento de arrendamentos. Qualquer alternativa deve demonstrar comparabilidade e reconciliação documental.
3. Definir se uma análise adicional de comparabilidade de operações com fornecedores será exigida. O recorte atual demonstra a classificação publicada e a limitação, com as medidas gerenciais separadas.
4. Validar com a biblioteca a lista de normas indicada no dossiê e os trechos de livros que o autor queira reintegrar. Registrar banca e data reais após a defesa.

Checklist para apresentação:

- [ ] Confirmar capa, título, sumário e formato institucional com o orientador.
- [ ] Guardar o PDF original, PDF revisado, código e pacote dos runs com hashes.
- [ ] Demonstrar Petrobras no ranking e a memória contábil com estados verde e cinza.
- [ ] Demonstrar o último fechamento vazio e explicar a necessidade de prova por classe e pregão.
- [ ] Apresentar Unifique como recuperação integral e Suzano como revisão parcial.
- [ ] Explicar os resultados de Allied e Magazine Luiza, a classificação de fornecedores e o alcance da validação econômica.
- [ ] Levar o CSV dos 79 yields, a matriz de rastreabilidade, os comandos e o resultado da suíte.
