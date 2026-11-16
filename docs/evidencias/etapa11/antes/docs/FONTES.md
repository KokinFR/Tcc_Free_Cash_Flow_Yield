# Conciliação de capital e eventos — etapa 6

Esta etapa documenta as 21 candidatas retrospectivas e as 37 do último fechamento, novas fontes oficiais e correções de escopo, data e união de revisões por classe. [Resultados atuais](RESULTADOS.md), [memórias](MEMORIAS_REAIS.md) e [validação](VALIDACAO.md). Os resultados de etapas anteriores abaixo são históricos.

Fontes adicionais: [IPE CVM](https://dados.cvm.gov.br/dataset/cia_aberta-doc-ipe), com informes individuais da própria companhia e notas anuais; [programas de recompra CVM](https://dados.cvm.gov.br/dataset/cia_aberta-eventos-recompra_acoes); serviços públicos B3 e comunicados oficiais dos emissores. Autorização, recebimento, crédito e eficácia são mantidos separados. Os documentos, URLs, versões e hashes estão em [evidências retrospectivas](evidencias/etapa6/historical/findings.json) e [pesquisa atual](evidencias/etapa6/latest/RESEARCH.md).

# Conciliação de capital e eventos — etapa 5

Esta etapa documenta as 32 candidatas retrospectivas e as 37 do último fechamento, novas fontes oficiais e correções de escopo, data e união de revisões por classe. [Resultados atuais](RESULTADOS.md), [memórias](MEMORIAS_REAIS.md) e [validação](VALIDACAO.md). Os resultados de etapas anteriores abaixo são históricos.

Fontes adicionais: [IPE CVM](https://dados.cvm.gov.br/dataset/cia_aberta-doc-ipe), com informes individuais da própria companhia e notas anuais; [programas de recompra CVM](https://dados.cvm.gov.br/dataset/cia_aberta-eventos-recompra_acoes); serviços públicos B3 e comunicados oficiais dos emissores. Autorização, recebimento, crédito e eficácia são mantidos separados. Os documentos, URLs, versões e hashes estão em [evidências retrospectivas](evidencias/etapa5/historical/findings.json) e [pesquisa atual](evidencias/etapa5/latest/RESEARCH.md).

# Auditoria de bloqueios — etapa 4

Esta revisão acrescenta matriz por companhia/cenário, interseções reais, cobertura sobre CVM e ações B3 vigentes, correções comprovadas de zero/null, identidade e intervalo de eventos. [Resultados](RESULTADOS.md) e [validação](VALIDACAO.md). Os resultados da etapa 3 abaixo são históricos, preservados como contexto das fontes e do método.

Novas evidências primárias: [demonstrações anuais Jalles de 31/03/2026](https://d169uzu5o4xu1k.cloudfront.net/7b06dc18-6b82-48a9-9389-7996b9988cc7/2026/77c43cb8-1934-4497-8a5a-ce99b6f67863.pdf), notas 9 e 26, e [20-F BrasilAgro de 30/06/2026 na SEC](https://www.sec.gov/Archives/edgar/data/1499849/000121390026114187/ea0309497-20f_brasilagro.htm), item 5.B. Sustentam duas revisões exatas de CAPEX; o FCO continua sendo o da DFP CVM. [Conciliações e ausência de dupla contagem](evidencias/etapa4/accounting_notes.md).

Fonte de capital adicional examinada: [CVM VLMO](https://dados.cvm.gov.br/dataset/cia_aberta-doc-vlmo), com alcance insuficiente para capital total no último fechamento. [Pesquisa e evidências](evidencias/etapa4/latest_sources.md).

# Fontes e política de evidências — etapa 3

Verificação em 13/11/2026. [Versão anterior](evidencias/etapa3/antes/FONTES.md) · [pesquisa detalhada](PESQUISA_ETAPA3.md) · [acessos e hashes](evidencias/etapa3/fontes/acessos.json).

| Fonte primária | Uso efetivo | Limite |
| --- | --- | --- |
| [DFP CVM](https://dados.cvm.gov.br/dataset/cia_aberta-doc-dfp) | Índices de entregas, DFC e capital; arquivos 2010–2026 | Atualização dos últimos cinco anos; histórico fora da política não certifica todo o RAD |
| [Dicionário DFP](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/META/meta_dfp_cia_aberta_txt.zip) | Capital e identidade | bigint/escala decimal 0 não revelam escala econômica; sem coluna de escala acionária |
| [FCA CVM](https://dados.cvm.gov.br/dataset/cia_aberta-doc-fca) e [dicionário](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FCA/META/fca_cia_aberta.zip) | CNPJ/CVM, ticker, espécie/subclasse, negociação e units | Identidade limitada ao ano cadastral e datas informadas |
| [FRE CVM](https://dados.cvm.gov.br/dataset/cia_aberta-doc-fre) e [dicionário](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FRE/META/meta_fre_cia_aberta.zip) | Corroboração inteira das emissões/integralizações DFP | Referência e autorização não substituem data da posição; não transporta tesouraria atual para o passado |
| [CVM, capital na DFP](https://sistemas.cvm.gov.br/port/atos/oficios/Of%C3%ADcio%20Circular%20CVM%20SEP%2002-11.pdf) | Escala de ações independente da moeda e posição no encerramento | Orientação histórica combinada com leiautes/fatos atuais; sem unidade universal |
| [CVM, ofício anual 2026](https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/oficios-circulares/sep/anexos/oc-anual-sep-2026.pdf#page=279) | Última alteração de capital; distinção emitido/integralizado | Não comprova tesouraria diária até o preço |
| [yfinance](https://ranaroussi.github.io/yfinance/), [download](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html), [ajustes](https://ranaroussi.github.io/yfinance/advanced/price_adjustment.html) | Biblioteca 1.8.0 instalada e consultada de fato; preços/splits | OHLC com auto_adjust=False já contém splits; cobertura de eventos depende do fornecedor |
| [get_shares_full](https://ranaroussi.github.io/yfinance/reference/api/yfinance.Ticker.get_shares_full.html) | Diagnóstico por símbolo/data | A API não certifica abrangência companhia versus classe; não alimenta a valoração |
| [brapi histórico](https://brapi.dev/docs/acoes/historico) | Alternativa preservada, somente rawClose | Acesso por ativo/plano; preços e 401 reais da etapa 2 preservados |
| RI TIM, WEG, Vale e Petrobras | DFC, quantidades exatas, eventos e preços importados | Localizadores específicos; não é extrator genérico de PDFs |

## Preços e fornecedores

O adaptador usa Close diário e desfaz fatores de splits posteriores ao pregão quando a série cobre os eventos até a coleta. Não usa Adj Close/dividendos para reconstruir preço bruto. Guarda símbolo, moeda, pregão, coleta, parâmetros, versão, fator, snapshot e hash. Cobertura incompleta mantém ajuste não comprovado; ausência de splits não certifica todo o capital societário.

O [primeiro lote real](evidencias/etapa3/coleta_rede.json) teve 431 consultas lógicas, 432 tentativas, 363 atendidas, 68 malsucedidas e nenhum novo 429. A [repetição controlada](evidencias/etapa3/coleta_cache.json) recuperou 431 resultados do cache, sem rede. A validação pela interface recuperou 421 e consultou novamente dez falhas com cache expirado; não reconsultou os 363 sucessos. Relatórios completos: `data/market/collections/`.

Os 68 insucessos iniciais: 62 sem histórico, quatro sem cobertura de ajuste, um conflito de identidade e um HTTP 404 classificado inicialmente como transporte. A implementação passou a tratar esse 404 como ausência de histórico, sem repetição; a observação antiga continua preservada. Falha não vira zero nem sucesso. O 429 da etapa 2 não foi contornado.

Nos [diagnósticos reais](evidencias/etapa3/diagnosticos_fornecedor.json), PETR3/PETR4 têm sharesOutstanding distintos e floatShares iguais; get_shares_full contém totais e datas que não conciliam às classes. Os marketCap têm abrangência não certificada e possivelmente sobreposta. Nenhum entra na soma. A memória mantém cada estimativa e sua comparação identificada com o total reconstruído, sem equiparar datas.

Preços RI/importados continuam escolhidos para os casos documentados. As alternativas Yahoo em 30/12/2025 conciliam PETR3 32,57; PETR4 30,82; WEGE3 48,51; TIMS3 21,34; VALE3 71,96, com diferenças de representação inferiores a R$ 0,00001. O bruto da biblioteca não foi arredondado silenciosamente. Para esses exemplos, o último fechamento coletado foi 12/11/2026; o pregão de 13/11 estava em curso.

## Capital e revisões documentais

A regra automática exige emissão DFP/FRE coincidente na mesma referência, aprovação não posterior, totais/tesouraria consistentes e classes unívocas. O valor monetário do capital não participa da regra. Escala decimal 0, isoladamente, não prova unidade econômica. As linhas originais, a interpretação e o hash FRE ficam na memória; data e tesouraria permanecem da DFP, com validade limitada à referência.

O [exame do FRE](evidencias/etapa3/fontes/fre_date_coverage.json) encontrou data de composição vazia em todas as 4.753 raízes de 2025 e 4.512 de 2026. Esses ZIPs não contêm os membros atuais de aumento/redução/desdobramento citados para versões antigas no catálogo. Não constituem livro diário completo. Controladores indiretos não são somados, e free float não substitui emitidas menos tesouraria.

- [TIM](PESQUISA_TIM_ETAPA2.md): [PDF RI](https://api.mziq.com/mzfilemanager/v2/d/4c4aa51f-1235-4aa1-8b83-adc92e8dacc3/197553f9-c229-4f09-b201-bcf48f2026d6?origin=2) e [DF 2025 na SEC](https://www.sec.gov/Archives/edgar/data/1826168/000129281426000307/timbfs4q25_6k.htm). A SEC confirma Outros de 35.095 MIL, sem abertura vinculada. Consulta web disponível; download direto retornou 403, registrado. FCF continua provisório.
- [WEG/Vale](PESQUISA_CAPEX_ETAPA2.md): WEG mantém CAPEX R$ 2.691.321.000 e FCF R$ 3.759.712.000. Vale mantém FCO R$ 48.765.000.000, CAPEX identificado R$ 33.390.000.000 e pendência de Outras atividades de investimento de **605.000 MIL = R$ 605 milhões**. Corrige-se a abreviação “605 MIL” do relatório anterior.
- [Vale, remuneração de 27/11/2025](https://api.mziq.com/mzfilemanager/v2/d/53207d1c-63b4-48f1-96b7-19869fae19fe/a8670b10-227c-44c6-9c3e-e90775bd7051?origin=1): a remuneração das golden shares não cria cotação igual à ON. Mantêm-se 12 ações especiais sem preço zero/VALE3 e sem total de mercado aprovado.
- Petrobras: [preços anuais RI](https://www.investidorpetrobras.com.br/servicos-ao-investidor/investidor-individual/informes-de-rendimento/) e [capital histórico](https://filemanager-cdn.mziq.com/published/25fdf098-34f5-4608-b7fa-17d60b2de47d/1ed1c84c-5cdf-488c-b45c-851f89f0ce1b). Mesma base preservada: FCF R$ 91.619.000.000; mercado R$ 410.254.648.612,52; yield 22,332227%.

A [publicação B3 do último pregão de 2025](https://borainvestir.b3.com.br/noticias/mercado/mercados-hoje-caged-e-ata-do-fed-estao-no-radar-dos-investidores-no-ultimo-pregao-do-ano/) sustenta a inferência de calendário dos preços anuais RI. Não houve coleta da página B3 restrita, contorno de autenticação ou CAPTCHA. APIs e importação permanecem disponíveis.

O [ofício CVM 3/2026](https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/oficios-circulares/sep/anexos/oc-sep-0326.pdf) trata da migração do acesso de envio para ENETWEB; não prova indisponibilidade universal das consultas antigas. O binário DFP v2 da Vale continua não recuperado. As rubricas foram conciliadas ao CSV v2 e ao PDF RI com os limites já declarados.
