# Pesquisa contábil — etapa8

Data local da pesquisa:14/11/2026. A coleta pode ter marca UTC15/11. Baseline retrospectivo `20261114T013733_4f361a0d`; o replay não altera suas linhas ou fontes. Nenhum número trimestral ou TTM foi usado no numerador.

## Classificações reconhecíveis e proteção contra misturas

O [CPC03(R2), itens16(c)–(f),17(b),39/42](https://www.cpc.org.br/Arquivos/Documentos/183_CPC_03_R2_rev%2024.pdf) distingue aquisição de ativos, instrumentos financeiros, empréstimos, ações próprias e obtenção de controle. Essa norma fundamenta as naturezas; o indicador alternativo segue a definição de FCF já documentada pelo projeto. O PDF oficial, URL, data de coleta e SHA256 estão em `primary_standard_source.json`.

`classify` passa a reconhecer descrições explícitas equivalentes: mútuos, cotasFIDC, fundos/CDB, ações em tesouraria/próprias, aporte ou integralização de capital e aquisições de controle/negócios/empresas/investidas. A mera localização sob6.02 não transforma esses fluxos em CAPEX. Descrição contendo também imobilizado/intangível/ativo operacional permanece ambígua. “Partes relacionadas”, “Outros” e “aquisição de investimentos” não são automaticamente excluídos. A contribuição zero não define natureza econômica; a regra existente de zero declarado foi preservada.

## Replay anual e resultado

Foram reprocessados1214 documentos selecionados usando o mesmo CSV de cada ZIP CVM, documento, versão, período, moeda, escala e revisões documentais do baseline. O arquivo `semantic_replay_summary.json` conserva os hashes do código antes/depois. `annual_inputs/manifest.json` guarda URL/hash do ZIP oficial e hash dos recortes originais das24 empresas; não existe associação por simples nome. `semantic_changes.json` discrimina cada rubrica e valor antes/depois.

O replay produz24 FCFs novos; os478 FCFs previamente válidos permanecem numericamente idênticos. Sete casos passam a ter FCF, identidade, quantidades e preços, ainda exigindo conciliação de eventos. Isto não equivale a novos yields completos.

Valores em reais; separador de milhar das células numéricas abaixo é a vírgula. A escala original de cada linha está nos CSVs/JSONs. Vivara usaUNIDADE, e nãoMIL.

| Companhia | CNPJ | Documento | FCO(R$) | CAPEX(R$) | FCF(R$) | Mercado com identidade/quantidades/preços |
|---|---|---|---:|---:|---:|---|
| BCO BRASIL S.A. | 00000000000191 | 154715v1 | 159,254,089,000 | 7,366,486,000 | 151,887,603,000 | Sim; eventos pendentes |
| INEPAR EQUIPAMENTOS E MONTAGENS S/A - EM RECUPERACAO JUDICIA | 02258422000197 | 155904v1 | 4,481,000 | 1,360,000 | 3,121,000 | Não |
| COGNA EDUCAÇÃO S.A. | 02800026000140 | 155805v2 | 1,285,616,000 | 515,606,000 | 770,010,000 | Sim; eventos pendentes |
| ORIZON MEIO AMBIENTE S.A. | 03279285000130 | 155711v1 | 73,304,000 | 194,286,000 | -120,982,000 | Não |
| VOKE S.A. | 04212396000191 | 155852v1 | 139,908,000 | 11,212,000 | 128,696,000 | Não |
| GRUPO FARTURA DE HORTIFRUT S.A. | 04972092000122 | 155847v1 | 195,378,000 | 82,240,000 | 113,138,000 | Não |
| REDE D'OR SÃO LUIZ S.A. | 06047087000139 | 154910v1 | 538,367,000 | 3,287,466,000 | -2,749,099,000 | Sim; eventos pendentes |
| SMARTFIT ESCOLA DE GINÁSTICA E DANÇA S.A. | 07594978000178 | 155246v1 | 2,092,680,000 | 16,208,000 | 2,076,472,000 | Não |
| ANIMA HOLDING S.A. | 09288252000132 | 155312v2 | 631,870,000 | 217,325,000 | 414,545,000 | Sim; eventos pendentes |
| TURBI COMPARTILHAMENTO DE VEÍCULOS S.A. | 26982634000180 | 156232v1 | -374,773,000 | 12,816,000 | -387,589,000 | Não |
| GERDAU S.A. | 33611500000119 | 154830v1 | 7,987,454,000 | 6,852,841,000 | 1,134,613,000 | Não |
| VIVARA PARTICIPAÇÕES S.A. | 33839910000111 | 155474v1 | 468,874,311 | 80,443,288 | 388,431,023 | Sim; eventos pendentes |
| FLEURY S.A. | 60840055000131 | 155089v1 | 2,133,775,000 | 506,070,000 | 1,627,705,000 | Sim; eventos pendentes |
| INEPAR S.A. INDUSTRIA E CONSTRUCOES EM RECUPERACAO JUDICIAL | 76627504000106 | 156100v1 | 46,912,000 | 2,506,000 | 44,406,000 | Não |
| SENIOR SISTEMAS S.A. | 80680093000181 | 154858v1 | 346,691,000 | 48,196,000 | 298,495,000 | Não |
| METALURGICA GERDAU S.A. | 92690783000109 | 154833v1 | 7,983,723,000 | 6,852,841,000 | 1,130,882,000 | Sim; eventos pendentes |
| ENVIRONMENTAL ESG PARTICIPAÇÕES S.A.-EM RECUPERAÇÃO JUDICIAL | 09527023000123 | 146052v1 | 1,424,111,000 | 145,695,000 | 1,278,416,000 | Não |
| AMBIPAR PARTICIP. E EMPREEND. S.A. - EM RECUPERAÇÃO JUDICIAL | 12648266000124 | 154596v2 | 1,132,253,000 | 242,844,000 | 889,409,000 | Não |
| INTERNATIONAL MEAL COMPANY HOLDINGS S/A | 08936792000112 | 34929v1 | 96,774,000 | 101,437,000 | -4,663,000 | Não |
| AMIL PARTICIPAÇÕES S/A | 36461242000120 | 25577v1 | 516,072,000 | 338,470,000 | 177,602,000 | Não |
| EMPRESA BRASILEIRA DE ENGENHARIA E COMÉRCIO S.A. EBEC | 17162280000137 | 124863v1 | 186,150,000 | 304,511,000 | -118,361,000 | Não |
| RUMO LOGÍSTICA OPERADORA MULTIMODAL S.A. | 71550388000142 | 53657v1 | 1,503,356,000 | 1,405,478,000 | 97,878,000 | Não |
| CONFAB INDUSTRIAL SA | 60882628000190 | 14355v1 | -6,504,000 | 99,170,000 | -105,674,000 | Não |
| AES TIETE ENERGIA SA | 04128563000110 | 100848v3 | 992,740,000 | 236,172,000 | 756,568,000 | Não |

## ALLOS: revisão individual com abertura primária

A [DFP155236v1](https://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=155236), anual31/12/2025, traz em6.02.02 pagamentos por propriedades para investimento (shopping centers), −386081MIL. A DFC completa na página física44 separa compras físicas, participações, alienações e aplicações financeiras. A nota2.16 na página física57 descreve shopping centers físicos em operação/desenvolvimento, mantidos para receita de aluguel e contabilizados ao custo com depreciação. Não se trata de compra de títulos ou de participações. O arrendamento operacional citado é o da propriedade mantida pela locadora, sem incorporação de passivo/pagamento de leasing ao CAPEX.

A revisão proposta em `documented_account_reviews.json` inclui a conta uma vez, vinculada a CNPJ/DFP/versão/período/demonstração/descrição/valor/escala/moeda/fonte/hash/páginas. O CAPEX é26310MIL imobilizado +101827MIL intangível +386081MIL propriedades físicas =514218MIL. FCO1726228MIL − CAPEX514218MIL = **FCF1212010MIL (R$1.212.010.000)**. O CAPEX gerencial483,3milhões é de outro escopo e não substitui a DFC. O arquivo `allos_review_verification.json` compara antes/depois e `propose_allos_review.py` reproduz a proposta. O ZIP HTTP temSHA256 `7fac55ae53e42baa6079740e8e153e9dbdccb3c95449222b14ff350743c570dc`; o PDF incorporado temSHA256 `33aeef595d3172f6918d219486eece491b8be84220ec6177e074a71f94601199`. As imagens físicas23/44/57 preservam a leitura.

ALLOS é uma proposta documental adicional às24 novas classificações, sem regra genérica que inclua toda propriedade ou todo “investimento”. Seu FCF, identidade, quantidades e preços existem; eventos dependem da revisão própria.

## TIM e São Martinho: abertura consultada e informação que falta

TIM mantémDFP154688v1, anual31/12/2025 individual. FCO R$13.440.069.000; CAPEX identificado R$4.541.495.000. A conta6.02.04 “Outros”, +35095MIL, aparece sem composição na anual, [6-K10/02/2026](https://www.sec.gov/Archives/edgar/data/1826168/000129281426000307/timbfs4q25_6k.htm) e [20-F2025](https://www.sec.gov/Archives/edgar/data/1826168/000129281426001915/timbform20f_2025.htm). A marcaçãoXBRL `OtherInvestmentActivities` também não abre o conteúdo. Falta separar a natureza e os fluxos brutos da linha para afastar compensação com pagamentos operacionais. Não se exclui pelo sinal positivo nem pelo nome genérico.

São Martinho mantémDFP157941v1, anual01/04/2025–31/03/2026; FCO R$3.224.879.000, CAPEX identificado R$1.106.204.000. A [anual completa oficial](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1526656&numSequencia=1051362&numVersao=1), notas7/11, abre plantio e tratos: a conta6.02.03 de−1411892MIL não é reconciliada pelas adições patrimoniais ajustadas1438548MIL, diferença26656MIL. Os encargos capitalizados51187MIL não são uma ponte de caixa. Falta reconciliação caixa/competência e segregação de bioativo corrente/plantas portadoras. A conta6.02.09 NovaEgito de−175966MIL é aberta patrimonialmente em67864MIL bioativo corrente +94655MIL plantas portadoras +13447MIL intangível; falta a conciliação da parcela corrente e do caixa com as outras rubricas. Direito de uso155061MIL é adicional sem caixa e não é somado ao desembolso. A devolução de capital559MIL já resolvida no baseline foi preservada.

Fontes do emissor, notas, páginas renderizadas e hashes de TIM/SMTO encontram-se em `../../etapa7/research/RESEARCH.md` e respectivos manifestos. A releitura nesta etapa não encontrou nova abertura que eliminasse esses resíduos. Nenhum review numérico foi fabricado para essas duas companhias.

## Conciliação auxiliar de ações emitidas

`issued_note_findings.json` registra notas de capital, DMPL completas e rollforwards de tesouraria de Ânima, Vivara, Fleury e RedeD’Or, com fonteCVM própria/hash/página. Notas de subsidiárias não foram confundidas com capital da controladora; capital monetário e quantidade de ações permanecem campos distintos. A documentação explicita quando inexiste frase literal de invariância e quando a conclusão depende do conjunto nota+DMPL+movimentação mensal própria. Não se estende a conclusão anual até novembro2026.

## Verificação

O registroRED `tests_red.txt` preserva13 falhas das descrições não reconhecidas antes da correção. `tests_green.txt`/`tests_green.json` registram61 testes aprovados, sem falhas/erros, abrangendo classificações explícitas, misturas, nulos, zeros e regras anteriores. O teste documentalALLOS reproduz os valores reais e rejeita versão/valor divergentes. `semantic_prior_valid_changes.json` está vazio, comprovando ausência de alteração dos478 FCFs válidos no replay. A execução integrada dos dois cenários e o navegador pertencem à validação principal da etapa8.
