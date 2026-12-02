# Fontes acadêmicas conferidas

Consulta: 17 nov. 2026. Escopo: confronto das 17 páginas de `tmp/pdfs/tcc_original_pages.json` com fontes primárias e páginas institucionais responsáveis pela orientação de normalização. Não houve alteração do texto principal nem do código. Catálogo comprova existência/metadados; não comprova as afirmações atribuídas ao conteúdo de um livro.

## Instituição e modalidade

A [página oficial de documentos normativos](https://catolicapb.com.br/documentos-normativos/) atualmente liga o **Manual de TCC, 2022**, o regulamento de TCC hospedado em `/2025/02/` e o PPC de Bacharelado em Ciência da Computação. Isso comprova a versão publicamente oferecida na consulta; não garante ausência de orientação interna posterior. Não foi encontrado modelo público específico de Ciência da Computação.

No [manual, seção de artigo, pp. 17–21](https://catolicapb.com.br/v2/wp-content/uploads/2023/02/MANUAL_DE_TCC_DA_CATOLICA_-_atualizado.pdf#page=18):

- Obrigatórios: capa, rosto, aprovação, título/autoria/resumo em português, referências; título/resumo estrangeiros opcionais. Sumário não figura na relação de obrigatórios do artigo, embora receba regra tipográfica quando usado.
- Limite: 12–20 páginas **da introdução às considerações finais**; referências/apêndices não integram esse intervalo.
- A4; Arial/Times 12; exceções 10; margens superior/esquerda 3 cm, inferior/direita 2 cm; parágrafo 1,25 cm; espaçamento simples; títulos separados por dois simples.
- Conta-se desde o rosto; número aparece desde o texto, superior direito a 2 cm; apêndices/anexos continuam a paginação. Resumo até 250 palavras; 3–5 palavras-chave.

O [regulamento publicado](https://catolicapb.com.br/v2/wp-content/uploads/2025/02/Regulamento-TCC-CATOLICA__COM_DEPOSITO_VIA_REPOSITORIO_-_atualizado-1-1-mesclado.pdf), arts. 3–4, permite monografia, artigo ou projeto técnico conforme PPC e remete à ABNT e ao manual. O [PPC de Computação](https://catolicapb.com.br/v2/wp-content/uploads/2023/04/PPC-Ciencia-da-Computacao.pdf), seção 17, confirma o TCC obrigatório do bacharelado. A folha de rosto original aponta artigo; preservar essa modalidade e corrigir a capa “Licenciatura em XXXXX”.

## Normas de referência disponíveis em fontes institucionais

A [UFABC](https://portal.biblioteca.ufabc.edu.br/servicos/normalizacao) lista conjuntamente as seis edições abaixo. A [UFES](https://sib.ufes.br/normalizacao) também assinala as atualizações de referências, citações e apresentação. São comprovações institucionais das edições adotadas, sem acesso integral autenticado ao catálogo ABNT nesta pesquisa.

| Norma | Edição identificada | Aplicação |
|---|---|---|
| ABNT NBR 14724 | 2024 | Apresentação de trabalhos acadêmicos |
| ABNT NBR 10520 | 2023 | Citações em documentos |
| ABNT NBR 6023 | 2025 | Referências |
| ABNT NBR 6027 | 2012 | Sumário |
| ABNT NBR 6028 | 2021 | Resumo, resenha e recensão |
| ABNT NBR 6024 | 2012 | Numeração progressiva das seções |

O manual local contém exemplos anteriores às atualizações. Sua seção de artigo remete a atualizações da ABNT; não reproduzir automaticamente os exemplos antigos de chamadas em caixa alta, referências ou palavras-chave. Para artigo, considerar ainda a NBR 6022:2018, também listada pela UFABC. O original mistura projeto de pesquisa com TCC concluído: decidir a natureza declarada conforme o estágio efetivamente entregue, sem inventar regra institucional.

## Fontes regulatórias e técnicas: o que sustentam

| Fonte primária | Evidência conferida e limite |
|---|---|
| [CVM — DFP](https://dados.cvm.gov.br/dataset/cia_aberta-doc-dfp) | DFC direta/indireta, composição do capital, contas fixas/não fixas; atualização semanal com reapresentações, janela dos últimos cinco anos e histórico desde 2010 fora da mesma política. Sustenta essas descrições. Seleção da última entrega recebida, travas e números de cobertura são decisões/resultados do projeto, não prescrições da CVM. |
| [CVM — FCA](https://dados.cvm.gov.br/dataset/cia_aberta-doc-fca) | Inclui arquivo estruturado de valores mobiliários; atualização semanal. Citar para cadastro e identificação; não presumir que um cadastro sozinho comprova quantidade líquida vigente. |
| [CVM — FRE](https://dados.cvm.gov.br/dataset/cia_aberta-doc-fre) | Informa estrutura de capital e arquivos de capital por classe, posições acionárias, aumentos, reduções, desdobramentos e recompras. Cada posição deve ser vinculada à respectiva data/documento. Corrigir “202c” na p. 7 original. |
| [CPC 03 (R2), página e PDF atualizado](https://www.cpc.org.br/CPC/Documentos-Emitidos/Pronunciamentos/Pronunciamento?Id=34) | Aprovação 03/09/2010, divulgação 07/10/2010. [PDF rev. 24](https://www.cpc.org.br/Arquivos/Documentos/183_CPC_03_R2_rev%2024.pdf), itens 16 e 18–20: investimento reúne categorias distintas; método indireto ajusta o lucro. Não confundir fluxo líquido de investimento com CAPEX. Delimitar CAPEX, usar saídas brutas e bloquear contas genéricas são escolhas metodológicas do projeto apoiadas na leitura documental. |
| [CPC 06 (R2), página](https://www.cpc.org.br/CPC/Documentos-Emitidos/Pronunciamentos/Pronunciamento?Id=37) | Aprovação 06/10/2017, divulgação 21/12/2017. [PDF rev. 23](https://www.cpc.org.br/Arquivos/Documentos/533_CPC_06_R2_rev%2023.pdf), item 50: principal do passivo em financiamento; juros seguem CPC 03; curto prazo, baixo valor e certos variáveis em operações. Corrigir a atribuição genérica dos arrendamentos a CPC 03/2010. Excluir principal do CAPEX é regra do indicador adotado e deve ser apresentada assim. |
| [FastAPI — Features](https://fastapi.tiangolo.com/features/) | OpenAPI/JSON Schema, documentação interativa e validação por tipos/Pydantic. Preferir “validação conforme os modelos declarados” a garantia absoluta de rigor/consistência econômica. Não comprova que Flask seja usado. |
| [HTTPX](https://www.python-httpx.org/) | Cliente HTTP Python, interfaces síncrona/assíncrona, timeouts e downloads. Se o código usa HTTPX, corrigir “Request/Urllib” no inventário do texto. |
| [pandas — valores ausentes](https://pandas.pydata.org/docs/user_guide/missing_data.html) | Documenta sentinelas de ausência e sua detecção. Sustenta a distinção ausência/zero, sem justificar automaticamente todas as decisões de catálogo e domínio financeiro. |
| [yfinance — documentação](https://ranaroussi.github.io/yfinance/) e [download](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html) | Projeto independente de Yahoo; `download` documenta `auto_adjust=True`, ajuste OHLC e `keepna=False`. Registrar versão/parâmetros efetivos do projeto. Rodapé copyright não é data de publicação: “Aroussi, 2026” não se justifica apenas pelo acesso em 2026. |

## Auditoria das citações sem entrada bibliográfica

| Chamada original | Verificação e ação recomendada |
|---|---|
| Koller; Goedhart; Wessels, 2025 | **Metadados confirmados**: *Valuation*, 8. ed., Wiley, 2025; [Wiley](https://www.wiley.com/en-us/valuation-measuring-and-managing-the-value-of-companies-8th-edition-p-9781394279418), [McKinsey](https://www.mckinsey.com/capabilities/strategy-and-corporate-finance/our-insights/valuation-measuring-and-managing-the-value-of-companies). Pode integrar bibliografia se consultado. Ainda conferir trechos sobre balanço/CAPEX e FCF negativo; não validar essas atribuições só pela sinopse. A referência Copeland/Koller/Murrin 2002 não substitui esta obra. |
| Damodaran, 2024 | Existe *The Little Book of Valuation*, edição atualizada de 2024: [editora](https://www.wiley-vch.de/en/areas-interest/finance-economics-law/the-little-book-of-valuation-978-1-394-24440-9), [site do autor](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/littlebook2ed.htm). **Não é** a referência brasileira *Avaliação de investimentos*, 2012, presente no original. Identificar qual fonte foi lida. Não transplantar para o livro de 2024 alegações sobre classes brasileiras/tickers sem trecho localizado; apresentar essas validações como regras do projeto. |
| CFA Institute, 2026 | **Fonte e conteúdo parcialmente confirmados**: [*Free Cash Flow Valuation*, currículo 2026](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/free-cash-flow-valuation). Parte pública distingue FCFF/FCFE, avaliação descontada e necessidade de calcular fluxos. Manter nessa função; remover atribuição de protocolo de datas/cotações do primeiro capítulo sem localizar o trecho correspondente. |
| S&P Dow Jones Indices, 2026/2021 | [Metodologia consultada](https://www.spglobal.com/spdji/en/documents/methodologies/methodology-sp-dividend-and-free-cash-flow-yield-index.pdf) tem capa **fev. 2026**, apêndice A p. 12: FCF por ação/preço; FCF operacional menos CAPEX de ativos fixos. Índice usa FCF de 12 meses e filtros próprios: não equivale integralmente ao método anual do TCC. **Uniformizar em 2026** se esta é a versão consultada. A data janeiro 2021 no PDF é do apêndice ESG, não da metodologia inteira; edição 2021 não foi comprovada. |
| McKinney, 2022 | **Metadados e parte do conteúdo confirmados**: [edição aberta do autor](https://wesmckinney.com/book/), [cap. 7](https://wesmckinney.com/book/data-cleaning). Manter para limpeza/ausência de dados. Regras de sinal contábil, ajuste de ações e preservação de todas as empresas são decisões do projeto; remover atribuições específicas ao autor sem localização. |
| Reis; Housley, 2022 | **Metadados confirmados** pela [editora](https://www.oreilly.com/library/view/fundamentals-of-data/9781098108298/) e [copyright](https://www.oreilly.com/library/view/fundamentals-of-data/9781098108298/copyright-page01.html). A apresentação descreve ciclo de engenharia de dados. Manter contexto geral condicionado à leitura; CVM/versionamento/hash e regras exatas do pipeline devem vir das fontes primárias e registros locais. |
| Sommerville, 2020/2019 | [Pearson](https://www.pearson.com/en-us/subject-catalog/p/Sommerville-Engineering-Software-Products-An-Introduction-to-Modern-Software-Engineering/P200000003243?view=educator) identifica *Engineering Software Products*, publicado 2019, copyright 2020. Os dois anos não comprovam duas obras. O [site do autor](https://iansommerville.com/engineering-software-products/software-architecture/) oferece material de arquitetura. Escolher a edição efetivamente consultada; não usar copyright 2019 do site *Software Engineering* como ano da 10ª edição. Remover a suposta advertência específica sobre “sistemas intensivos em dados” sem trecho comprovado. |
| Gil, 2026 | **Livro existe**: [GEN/Atlas](https://www.grupogen.com.br/e-book-como-elaborar-projetos-de-pesquisa-antonio-carlos-gil-editora-atlas-9786559777877), 8. ed., 2026, ISBN 9786559777877, publicação 10/02/2026. Catálogo/sumário confirmam capítulos de classificação/bibliográfica/documental; não provam definições exatas. Pode manter se edição consultada e passagens conferidas. Remover a atribuição sobre recomendação de investimento da justificativa: não demonstrada. |
| Tanenbaum; Van Steen, 2017 | **Metadados confirmados**, mas autoria de referência indicada pelo [site dos autores](https://www.distributed-systems.net/index.php/books/ds3/) é **Van Steen; Tanenbaum**: *Distributed Systems*, 3. ed., 2017. Há capítulo de arquiteturas; consultar antes de atribuir causalidade sobre navegador não travar. Separação em camadas por si só não garante execução não bloqueante. |

Os cinco livros atualmente na lista final não correspondem à maioria das chamadas do corpo. Na extração, Assaf Neto, Copeland/Murrin, Fortuna e Gitman/Zutter não aparecem citados no desenvolvimento. Remover itens não utilizados ou inserir somente as citações que resultem de consulta real. Não preencher automaticamente referências de livros apenas para aumentar a lista.

## Entradas bibliográficas verificáveis para uso após conferência de conteúdo

As entradas abaixo identificam documentos reais; sua inclusão final depende de utilização no texto. `[S. l.]` sinaliza local não confirmado, sem inventar cidade editorial. Para páginas atualizáveis, distinguir a data da versão/data editorial da data de acesso. Os três conjuntos CVM exibiam atualização 16/11/2026; isso permite registrar explicitamente uma versão consultada de 2026 e chamadas 2026a (FCA), 2026b (DFP), 2026c (FRE), sem alegar que foram criados nesse ano.

- FACULDADE CATÓLICA DA PARAÍBA. **Manual de trabalho de conclusão de curso (Manual de TCC)**. Cajazeiras: Faculdade Católica da Paraíba, 2022. Disponível em: [PDF institucional](https://catolicapb.com.br/v2/wp-content/uploads/2023/02/MANUAL_DE_TCC_DA_CATOLICA_-_atualizado.pdf). Acesso em: 17 nov. 2026.
- COMISSÃO DE VALORES MOBILIÁRIOS. **Cias Abertas: documentos: Formulário Cadastral (FCA)**. Portal Dados Abertos CVM. Versão consultada atualizada em 16 nov. 2026. Disponível em: [FCA](https://dados.cvm.gov.br/dataset/cia_aberta-doc-fca). Acesso em: 17 nov. 2026.
- COMISSÃO DE VALORES MOBILIÁRIOS. **Cias Abertas: documentos: Formulário de Demonstrações Financeiras Padronizadas (DFP)**. Portal Dados Abertos CVM. Versão consultada atualizada em 16 nov. 2026. Disponível em: [DFP](https://dados.cvm.gov.br/dataset/cia_aberta-doc-dfp). Acesso em: 17 nov. 2026.
- COMISSÃO DE VALORES MOBILIÁRIOS. **Cias Abertas: documentos: Formulário de Referência (FRE)**. Portal Dados Abertos CVM. Versão consultada atualizada em 16 nov. 2026. Disponível em: [FRE](https://dados.cvm.gov.br/dataset/cia_aberta-doc-fre). Acesso em: 17 nov. 2026.
- COMITÊ DE PRONUNCIAMENTOS CONTÁBEIS. **CPC 03 (R2): Demonstração dos Fluxos de Caixa**. 2010. Texto atualizado, rev. 24. Disponível em: [PDF oficial](https://www.cpc.org.br/Arquivos/Documentos/183_CPC_03_R2_rev%2024.pdf). Acesso em: 17 nov. 2026.
- COMITÊ DE PRONUNCIAMENTOS CONTÁBEIS. **CPC 06 (R2): Arrendamentos**. 2017. Texto atualizado, rev. 23. Disponível em: [PDF oficial](https://www.cpc.org.br/Arquivos/Documentos/533_CPC_06_R2_rev%2023.pdf). Acesso em: 17 nov. 2026.
- CFA INSTITUTE. **Free Cash Flow Valuation**. 2026 Curriculum, CFA Program, Level II, Equity Valuation. 2026. Disponível em: [leitura oficial](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/free-cash-flow-valuation). Acesso em: 17 nov. 2026.
- S&P DOW JONES INDICES. **S&P Dividend and Free Cash Flow Yield Index Series: methodology**. [S. l.]: S&P Dow Jones Indices, fev. 2026. Disponível em: [PDF oficial](https://www.spglobal.com/spdji/en/documents/methodologies/methodology-sp-dividend-and-free-cash-flow-yield-index.pdf). Acesso em: 17 nov. 2026.
- KOLLER, Tim; GOEDHART, Marc; WESSELS, David. **Valuation: measuring and managing the value of companies**. 8. ed. [S. l.]: Wiley, 2025. ISBN 9781394279418. [Metadados primários](https://www.mckinsey.com/capabilities/strategy-and-corporate-finance/our-insights/valuation-measuring-and-managing-the-value-of-companies).
- DAMODARAN, Aswath. **The little book of valuation: how to value a company, pick a stock, and profit**. 2. ed. atualizada. [S. l.]: John Wiley & Sons, 2024. ISBN 9781394244409. [Metadados da editora](https://www.wiley-vch.de/en/areas-interest/finance-economics-law/the-little-book-of-valuation-978-1-394-24440-9).
- MCKINNEY, Wes. **Python for data analysis: data wrangling with pandas, NumPy, and Jupyter**. 3. ed. [S. l.]: O'Reilly Media, 2022. Disponível em: [edição aberta](https://wesmckinney.com/book/). Acesso em: 17 nov. 2026.
- REIS, Joe; HOUSLEY, Matt. **Fundamentals of data engineering: plan and build robust data systems**. 1. ed. Sebastopol: O'Reilly Media, 2022. [Editora](https://www.oreilly.com/library/view/fundamentals-of-data/9781098108298/).
- GIL, Antonio Carlos. **Como elaborar projetos de pesquisa**. 8. ed. [S. l.]: Atlas, 2026. E-book. ISBN 9786559777877. [Editora](https://www.grupogen.com.br/e-book-como-elaborar-projetos-de-pesquisa-antonio-carlos-gil-editora-atlas-9786559777877).
- VAN STEEN, Maarten; TANENBAUM, Andrew S. **Distributed systems**. 3. ed. [S. l.]: distributed-systems.net, 2017. Disponível em: [site dos autores](https://www.distributed-systems.net/index.php/books/ds3/). Acesso em: 17 nov. 2026.

Pendências: conferir folha de direitos da edição Sommerville efetivamente utilizada e trechos dos livros; registrar versões das bibliotecas em uso; confirmar com a orientação a modalidade/artigo e eventual orientação interna posterior ao manual público; conferir texto integral das normas pelo acesso institucional antes do depósito. Os sites oficiais das bibliotecas e frameworks acima podem ser referenciados como documentação técnica na revisão, com data de acesso e versão, sem fabricar ano editorial 2026.



