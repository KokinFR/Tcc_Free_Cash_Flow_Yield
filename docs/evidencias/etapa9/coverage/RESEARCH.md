# Pesquisa contábil adicional — etapa 9

Baseline preservada: `20261115T012614_c081c348`. Esta pesquisa produziu propostas documentais e replays locais, sem alterar configuração ativa ou executar cenários oficiais. As decisões finais de registro e os resultados de mercado pertencem ao processamento central. [Manifesto de entrega](coverage_handoff.json).

A [fila consultada](queue_prioritization.csv) contém 178 elegíveis sem FCF: 176 com causa principal contábil e duas com documento/demonstração. A prioridade considera requisitos comprovados e quantidade de rubricas bloqueantes. Foram obtidas 16 DFPs nativas selecionadas, preservando documento, versão, URL, pacote, PDF, SHA-256 e páginas. [Manifesto](source_manifest.json), [tentativas](source_collection.json). Não se substituiu documento ou versão silenciosamente.

## Novos FCFs documentados e conflito encontrado

As [propostas V3](documented_account_reviews_v3.json) sustentam 11 FCFs adicionais e mantêm a Armac bloqueada; a [abertura de componentes da Unifique](unifique_component_review.json) acrescenta um FCF, totalizando 12 replays documentados. A revisão inicial V2 foi preservada, mas seu resultado Armac foi superado pela contraprova documental. [Memória consolidada](accounting_handoff_verification.json), [memória CSV](additional_fcf_memories.csv).

| Companhia | Documento / versão | Referência | FCO BRL | CAPEX BRL | FCF BRL |
| --- | --- | --- | --- | --- | --- |
| ARMAC LOCAÇÃO, LOGÍSTICA E SERVIÇOS S.A. | 155869 v1 | 2025-12-31 | 450644000.0 | 7000.0 | Pendente — conflito documental |
| METALFRIO SOLUTIONS S.A. | 155550 v1 | 2025-12-31 | 165581000.0 | 78489000.0 | 87092000.0 |
| EMPREENDIMENTOS PAGUE MENOS S.A. | 154977 v1 | 2025-12-31 | 200372000.0 | 261428000.0 | -61056000.0 |
| CIA ESTADUAL DE DISTRIB ENER ELET-CEEE-D | 155697 v1 | 2025-12-31 | -672526000.0 | 1250016000.0 | -1922542000.0 |
| BEMOBI MOBILE TECH S.A. | 155508 v1 | 2025-12-31 | 117609000.0 | 56611000.0 | 60998000.0 |
| QUALICORP CONSULTORIA E CORRETORA DE SEGUROS S.A. | 154937 v1 | 2025-12-31 | 286480000.0 | 182187000.0 | 104293000.0 |
| CVC BRASIL OPERADORA E AGÊNCIA DE VIAGENS S.A. | 155466 v1 | 2025-12-31 | 351411000.0 | 121775000.0 | 229636000.0 |
| VALID SOLUÇÕES S.A. | 155901 v3 | 2025-12-31 | 440704000.0 | 127547000.0 | 313157000.0 |
| ROMI S.A. | 154585 v2 | 2025-12-31 | 178239000.0 | 186005000.0 | -7766000.0 |
| CIA GAS DE SAO PAULO - COMGAS | 155069 v1 | 2025-12-31 | 3514036000.0 | 1452748000.0 | 2061288000.0 |
| DOHLER S.A. | 155660 v1 | 2025-12-31 | 63032000.0 | 27669000.0 | 35363000.0 |
| MUNDIAL S.A. - PRODUTOS DE CONSUMO | 155555 v1 | 2025-12-31 | -9654000.0 | 27897000.0 | -37551000.0 |
| UNIFIQUE TELECOMUNICAÇÕES S.A. | 155459 v1 | 2025-12-31 | 553791000.0 | 352751000.0 | 201040000.0 |

O replay confere vínculo documental, componentes e aritmética; a natureza econômica depende das páginas indicadas em cada proposta. Ele não dispensa identidade, classes, capital, preços, eventos ou vigência para produzir yield. Os dados brutos de FCO foram preservados. Não se usa CAPEX gerencial ou adição patrimonial como substituto automático do desembolso.

Na **Armac**, a DFP155869v1 e seu quadro padronizado declaram FCO450.644 MIL, enquanto as duas anuais completas IPE1023259v1 e IPE1023264v2 declaram450.645 MIL no mesmo escopo consolidado2025. A divergência é real, não apenas erro de transcrição. A justificativa inicial tinha copiado o valor do release; V3 corrige a justificativa e registra a contraprova. A guardagem genérica preserva FCO450.644.000 e CAPEX7.000 e impede FCF até conciliação. A frota adquirida/vendida já consta no FCO da emissora e não foi novamente deduzida no CAPEX. [Dossiê](armac_fco_conflict_dossier.json), [revisão isolada](armac_fco_conflict_review.json), [verificação](armac_fco_conflict_verification.json), [fontes físicas](supplementary/manifest.json). A revisão isolada é uma alternativa de registro à mesma conta6.01 já contida na V3, não outra decisão independente.

Na **Unifique**, a nota19, físicos127–128, reconcilia exatamente178.498 MIL:143.929 principal+34.569 juros. O principal contém12.918 MIL de carteiras/ativos operacionais diretamente adquiridos e131.011 MIL de transações societárias. A nota13 identifica a natureza e a amortização das carteiras; as operações SerraNet/3SNET explicam o escopo dos ativos. O preço total e o saldo a pagar não substituem a parcela paga. CAPEX339.833+12.918=352.751 MIL; FCF553.791−352.751=201.040 MIL. [Dossiê](unifique_component_dossier.json), [componentes vinculados](unifique_component_review.json), [verificação](unifique_component_verification.json). Não se exclui o agregado inteiro só porque seu título diz Investimentos.

CEEE-D usa o desembolso em infraestrutura da nota11, separado das adições sem caixa. Pague Menos exclui o recibo de dividendos da e-Pharma comprovado na nota9.3, sem regra por sinal ou pela palavra genérica Investimentos. Qualicorp, Metalfrio, Bemobi e Valid têm rubricas societárias documentadas; Romi, CVC, Dohler, Mundial e Comgás têm aquisições operacionais identificadas nos respectivos instrumentos, com seus valores e escopos exatos. [Revisões V3 e localizadores](documented_account_reviews_v3.json), [PDFs e hashes](source_manifest.json), [replay inicial preservado](review_verification_v2.json).

## Sete FCFs anteriores preservados por prova individual

**Rumo:** a anual completa CVM IPE1010388v1, físico29, identifica6.096.341 MIL somente como PPE/intangível e separa15.000 MIL de aportes societários. A revisão vinculada à DFP155068v1 preserva FCO7.141.811 MIL, CAPEX6.096.341 MIL e FCF1.045.470 MIL. [Proposta](rumo_guard_review.json), [verificação](rumo_guard_verification.json).

**Malhas Sul, Norte, Central e Oeste:** foram obtidas anuais completas próprias, sem extrapolar o documento da controladora. Sul:737.021 MIL de PPE/intangível; Norte:909.599 MIL; Central:450.107 MIL de PPE. Na Oeste, a DFP declara zero e a DFC completa válida confirma que a totalidade do CFI3.665 MIL é a única linha Títulos e valores mobiliários, sem desembolso operacional ou compensação dentro do CFI. O FCO−65.070 MIL e o CFF59.094 MIL demonstram que a DFC não está integralmente zerada. A confirmação usa a abrangência da demonstração e sua aritmética, além do zero declarado; não converte nulo ou dúvida em zero. [Propostas](malhas_guard_reviews.json), [replays](malhas_guard_verification.json), [fontes próprias](malhas/supplementary/manifest.json). A DFP nativa da Oeste não foi obtida, mas sua anual completa IPE1024182v1 foi validada em61 páginas.

**Cosans históricas:** Cosan Limited usa sua própria DFP71923v1, exercício2017, físico58/fólio57, nota de segmentos, coluna Consolidado:2.457.458 MIL de PPE/intangível em caixa. As colunas Cosan S.A.408.489 e Cosan Logística2.045.390 MIL não foram confundidas com o Consolidado. Cosan Logística usa sua DFC consolidada2019 publicada no Diário Oficial Empresarial de20/02/2020,página52:1.943.063 MIL; FCO3.522.242 e CFI−797.879 MIL conferem. O parecer da mesma publicação está na página60. As aquisições não caixa53.621 MIL e os novos direitos de uso2.916.632 MIL foram apresentados separadamente e não foram somados ao CAPEX em caixa. [Propostas](cosan_guard_reviews.json), [replays](cosan_guard_verification.json), [pacotes CVM](cosan_historical/validated_manifest.json), [publicação e hashes](cosan_historical/gazette/windows_manifest.json).

Os dois pacotes históricos oficiais eram válidos, mas o coletor esperava nomes de XML mais recentes e retornou indisponibilidade. A recuperação verificou no XML interno CNPJ, CVM, ID, tipo DFP, referência e versão. O erro de expectativa de nome foi documentado, sem substituição de companhia ou exercício. O portal do Diário Oficial exigiu a pilha TLS nativa do Windows para construir a cadeia de confiança; a validação permaneceu habilitada e as falhas do Python foram preservadas. O release arredondado em MM não foi usado como prova do valor exato.

## Capital dos novos FCFs e pendências específicas

A [ponte Romi](bridge_proposals.json) utiliza o instrumento anual completo: composição, DFC/DMPL, nota de capital e de instrumentos diluidores, com julgamento documental de suficiência delimitado a30–31/12/2025. [Verificação isolada](bridge_verification.json). Não se usa igualdade isolada de saldos, informe de administradores ou consulta vazia como prova. **Dohler e Mundial** continuam exigindo informação de movimentação da própria emissora no intervalo, com quantidades/classes e datas. Os informes de dezembro encontrados são de administradores/controladores; a retificação da Mundial corrige posições da diretoria, não ações emitidas. [Lacunas](bridge_remaining.json), [informes e versões](monthly/manifest.json). O [VLMO2025](vlmo/source.json) também foi consultado: Tipo_Empresa=Companhia pode vir associado a cargo pessoal, e cargo em branco não foi automaticamente interpretado como ação própria.

**Padtec:** a natureza da aquisição é clara, mas há conflito UNIDADE/MIL entre cabeçalho padronizado/CSV e corpo anual. Não corrigir escala por magnitude. **Mitre:** falta associar o fluxo−94 MIL de6.02.11 aos eventos de caixa e conciliar o escopo da nota. **TOTVS:** falta abrir o agregado6.02.17 de operações descontinuadas, sem presumir natureza pela palavra Participações. [Dossiês específicos](remaining_case_reviews.json).

**AZTE:** a DFC própria mantém o agregado−65.768 MIL de investimentos/PPE/intangível, enquanto as adições patrimoniais somam67.747 MIL; a diferença1.979 MIL não foi conciliada e não deve ser preenchida por inferência. A nota de capital descreve18.376 MIL em dinheiro e84.926 MIL em créditos, enquanto a DFC lista103.302 MIL, exigindo também conciliação de caixa/não caixa. A dívida Phoenix/Drake22.417 MIL foi convertida em capital. IPE1024146v1 foi validada; a IPE1024867v2 retornou HTML, sem substituição silenciosa pela v1. [Dossiê](azte_mixed_scope_dossier.json), [tentativas](supplementary/manifest.json).

As páginas relevantes foram renderizadas e inspecionadas em [screens](screens/). Fontes brutas e respostas permaneceram no projeto. Os arquivos deste diretório contêm propostas e evidências; contagens oficiais e yields dependem das execuções centrais identificadas nos relatórios globais.
