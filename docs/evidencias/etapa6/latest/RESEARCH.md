# Etapa 6 — capital independente do numerador anual

Foram comprovadas posições integrais de emitidas e tesouraria de **36 das 37 companhias**, em **47 classes**: 32 por XML nativo CVM corroborado pelo PDF em unidades, duas por PDF ITR do RI oficial, uma por notas e quadros do PDF nativo explicitamente em unidades e uma por tabela oficial datada do RI. Essas posições são pontuais. **Nenhum yield do último fechamento foi comprovado por esta pesquisa**, porque falta conciliar a vigência das quantidades até os pregões efetivos. Não foi substituído FCO, CAPEX ou FCF anual por ITR ou TTM.

O corte das cotações é 13/11/2026, coletadas já em 14/11 UTC (ainda 13/11 em São Paulo). Banpará, Bardella e Casan conservam cinco ativos com último preço em 12/11. Os intervalos abaixo terminam na data efetiva de cada preço, não na data da coleta.

## Fontes e recuperação em lote

O [ZIP oficial ITR2026](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/ITR/DADOS/itr_cia_aberta_2026.zip) foi preservado integralmente, assim como o [dicionário oficial](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/ITR/META/meta_itr_cia_aberta_txt.zip). O CSV completo de composição de capital, sem recorte ou transformação, está em `itr_capital_complete_2026.csv`. A cópia semanal já baixada só alcançava entregas até 07/11 e tinha muitas referências de junho; ela não foi tratada como o conjunto mais recente disponível em 13/11.

Uma nova rota oficial B3, `GetListStructuredReports` (a rota pública utilizada pelo próprio site, documentada no JS preservado da etapa5), foi consultada uma vez por CNPJ/CVM. O índice identifica documento, referência, versão e URL CVM, e trouxe 35 documentos em 30/09/2026, Azevedo em 30/06 e Monark em 31/03. `deliveryDateTime` foi preservado sem atribuir um fuso não declarado. A data de entrega jamais virou data-base das quantidades.

Dos 37 pacotes Empresas.NET, 33 foram recuperados. A primeira rota B3/CVM recuperou15; a rota canônica do índice CVM recuperou mais 11; uma nova tentativa controlada recuperou mais 7. Quatro permaneceram indisponíveis no serviço CVM, com respostas originais e tentativas preservadas. Algumas respostas HTTP200 são HTML de erro (inclusive a mensagem de indisponibilidade do backend CVM em 127.0.0.1:8182), e não ZIP válido. Nenhuma foi interpretada como ausência de posição ou quantidade zero.

Entre os 33 pacotes, **32 satisfazem unidade explícita no quadro de composição**, seis contagens, identidade, documento, versão, data, somas e limite de tesouraria. O quadro inicial EZTEC foi rejeitado por escala; notas e dois quadros posteriores do mesmo PDF resolvem a posição por evidência explícita, sem alterar o parser. Os pacotes completos incluem XML, PDF e planilha nativa. O parser usa somente a composição acionária; não lê nem calcula demonstrações de caixa trimestrais.

Os quatro downloads indisponíveis receberam pesquisa adicional no próprio RI:

| Companhia | Fonte primária alternativa | Decisão |
| --- | --- | --- |
| Azzas | [PDF ITR3T26](https://filemanager-cdn.mziq.com/published/2edfd667-eaa1-4187-9777-1528284720de/fd3ee755-07fb-4152-afc8-99581fe18678), capa física 1 e composição física 9 | 206.489.813 ON e4.312.870 emtesouraria, PN0, em 30/09, unidades. ID 162339v1 vinculado pelo índice oficial. |
| Unicasa | [PDF ITR3T26](https://ri.unicasamoveis.com.br/downloader.php?arquivo=ITR_3T26.pdf), capa física 1 e composição física 9 | 66.086.364 ON e0 emtesouraria, PN0, em 30/09, unidades. ID 162429v1 vinculado pelo índice oficial. |
| Automob | [Composição oficial](https://ri.automob.com.br/governanca-corporativa/composicao-acionaria/) | 37.886.057 ON e0 emtesouraria, **data-base30/10/2026 no HTML original coletado**. O texto do buscador estava em 30/09; prevalece o documento preservado. ID próprioRI-AUTOMOB-CAPITAL-20261030; ITR161955 de30/09 é apenas referência auxiliar. |
| Ourofino | [DF3T26](https://ri.ourofino.com/Download.aspx?Arquivo=kCVhTPaJwUnrLcbn2svPig==), nota16(a), física 29 | Prova53.949.006 ON integralizadas em 30/09. Não prova número de tesouraria nessa data: R$5.125 mil no balanço é valor monetário, enquanto181.400 ações na [tabelaRI](https://ri.ourofino.com/show.aspx?idCanal=jFaOEN9UYDWUCpultSya8A==) não têm data-base. Sem override integral. |

## Regras verificadas e limites

`src/fcf/cvm_capital.py` contém uma fronteira pura, sem rede ou IO. O adaptador entrega os bytes originais e os textos extraídos do mesmo PDF. A versão nativa exige o nome exato do XML, PDF do mesmo protocolo, CNPJ/CVM e versão únicos, referência única, `EscalaQtdAcoes=1`, composição única e seis inteiros não negativos. O PDF deve declarar unidades e a mesma data-base; seus seis números devem coincidir exatamente com o XML. ON+PN deve ser total, e tesouraria não pode superar emitidas. Valores vazios não viram zero; zero só é aceito quando explícito.

O fallback PDF verifica o nome na capa, ano/versão, quadro em unidades, data da coluna, seis contagens e consistência financeira; a associação a protocolo/CNPJ/CVM vem do índice estruturado e do domínio oficial. Ele não inventa um XML ausente. Automob é somenteON na tabela integral; sua proposta usa as duas quantidades ON explicitamente publicadas. Não se desagrega PN agregada entre classes arbitrariamente; o mapeamento só é aceito para espécie com classe única.

Quantidades permanecem strings inteiras com escala1 e precisão `exact_override`, inclusive acima de2**53. `position_date`, `valid_from` e `valid_to` são a data da posição, sem prolongamento. A proposta mantém o vínculo ao documento **anual** selecionado e adiciona identidade própria do documento de capital, sua referência e proveniência. A referência anual de Jalles é31/03/2026 e a de BrasilAgro30/06/2026; as demais constam por companhia na matriz abaixo.

Os 12 testes de `test_stage6_capital.py` passaram; `capital_tests_green.txt` é o resultado final. Há ciclos de falha/correção preservados, rejeições de identidade/versão/escala/data/somas/duplicações/HTML, precisão além de float e regressões com os PDFs reais de WEG, Azzas, Unicasa e o conflito do quadro inicial EZTEC. Sete páginas foram renderizadas e inspecionadas em `review_pages/`: Jalles, Telebras(ON/PN), EZTEC(quadro inicial, nota16 e quadros em unidades), Azzas e Unicasa. A inspeção confirma os valores e unidades registrados.

**EZTEC:** o PDF nativo físico2 declara `Número de Ações(Mil)` e277.359.027 ON, com XML`EscalaQtdAcoes=2`. O parser continua rejeitando esse quadro; não se escolheu escala por magnitude nem se dividiu por 1000. A leitura adicional encontrou **fonte explícita suficiente no mesmo PDF**: física 35, nota16(a), declara277.359.027 ações ordinárias representando todo o capital em 30/09; nota16(f) informa cancelamento das3.640.973 ações emtesouraria em 11/06 e nenhuma recompra até o fechamento das informações intermediárias. A física 43 contém **dois quadros com o rótulo `(em unidades de ações)`**, ON=total277.359.027 e tesouraria0, ambos sob o cabeçalho30/09/2026v1. A posição é registrada pelo método documental `official_pdf_notes_position`; o erro de escala original e a rejeição nativa permanecem preservados. Isso resolve a quantidade de30/09 e não a ponte até 13/11.

**Jalles:** o novo ITR30/09 prova303.541.864 ON/1.994.200 tesouraria. A composição no ZIP semanal de junho traz3.035.418.640 ON (dez vezes), que não foi corrigida por palpite. A posição nativa posterior resolve essa aquisição de quantidade para30/09, sem reescrever o raw anterior. O fato relevante12/11 já preservado na etapa5 declara1.940.850 ações emtesouraria naquela data; evidencia movimento posterior a setembro. O fato relevante e a aprovação matinal do novo programa não provam execução/saldo de fechamento13/11 nem total emitido nessa data. A liberação do yield continua dependente da ponte pertinente.

Dividendos/JCP em dinheiro não alteram por si as quantidades acionárias; pagamentos futuros2027/28 não são eventos de capital do corte. Aprovação de recompra e limite autorizado não são compras executadas. O estoque anterior de111 respostas B3, recompras, IPE e documentos Jalles fica preservado em `docs/evidencias/etapa5/latest/`; não foi repetido para supor completude. Resposta API vazia, igualdade de saldos em duas pontas e timestamp cadastral`lastDate` continuam sem provar ausência de movimentos intermediários.

A nova posição integral elimina a necessidade de transportar as quantidades desde o encerramento anual até ela. Para o cálculo com preço não ajustado, a ponte necessária começa na nova data-base e termina no pregão efetivo. Eventos de períodos sem efeito nesse transporte não exigem histórico completo. Atos com efeito após o corte são excluídos; aprovação, divulgação, data-com, crédito e vigência são conceitos distintos. Com a evidência disponível, a ponte remanescente não foi demonstrada para nenhuma candidata: é requisito financeiro legítimo ainda sem fonte suficiente, não razão para retirar uma validação.

## Matriz individual

Emitidas/tesouraria em ações inteiras; a unidade é1. Cada linha indica documento anual efetivamente associado, documento de capital independente, posição e pregão das classes. As fontes, hashes e faltas específicas estão em `findings.json`, `registered_capital_sources.json`, `fallback_positions.json` e `proposed_capital_rows.json`. Todos os 36 casos integrais ainda têm intervalo aberto; Ourofino tem também a pendência quantitativa específica descrita acima.

| CNPJ / companhia | Anual IDv/ref. | Capital IDv/data-base | Classe:emitidas/tesouraria | Preços:pregão efetivo | Pendência |
| --- | --- | --- | --- | --- | --- |
| 00336701000104 TELEC BRASILEIRAS S.A. TELEBRAS | 155551v1/2025-12-31 | 162592v1/2026-09-30 | ON:83575912/193; PNA:18407491/0 | TELB3:2026-11-13; TELB4:2026-11-13 | ponte posição→pregão |
| 00864214000106 ENERGISA S.A. | 155361v3/2025-12-31 | 162254v1/2026-09-30 | ON:975954372/607987; PN:1542412758/2427758 | ENGI3:2026-11-13; ENGI4:2026-11-13 | ponte posição→pregão |
| 02193750000152 DEXXOS PARTICIPAÇÕES S.A. | 155652v1/2025-12-31 | 162246v1/2026-09-30 | ON:116481187/2493439; PNA:6493280/758622 | DEXP3:2026-11-13; DEXP4:2026-11-13 | ponte posição→pregão |
| 03342704000130 PETRORECÔNCAVO S.A. | 155475v1/2025-12-31 | 162067v1/2026-09-30 | ON:293482126/0 | RECV3:2026-11-13 | ponte posição→pregão |
| 03378521000175 LIGHT S.A. | 155559v1/2025-12-31 | 162438v1/2026-09-30 | ON:1610682667/0 | LIGT3:2026-11-13 | ponte posição→pregão |
| 03467321000199 ENERGISA MATO GROSSO-DISTRIBUIDORA DE ENERGIA S/A | 155319v1/2025-12-31 | 162222v1/2026-09-30 | ON:75529774/0; PN:143412165/0 | ENMT3:2026-11-13; ENMT4:2026-11-13 | ponte posição→pregão |
| 04913711000108 BCO ESTADO DO PARA S.A. | 155558v1/2025-12-31 | 162611v1/2026-09-30 | ON:9521649/0 | BPAR3:2026-11-12 | ponte posição→pregão |
| 07206816000115 M.DIAS BRANCO S.A. IND COM DE ALIMENTOS | 154936v1/2025-12-31 | 162435v1/2026-09-30 | ON:339000000/3416506 | MDIA3:2026-11-13 | ponte posição→pregão |
| 08312229000173 EZ TEC EMPREEND. E PARTICIPACOES S.A. | 155329v1/2025-12-31 | 162069v1/2026-09-30 | ON:277359027/0 | EZTC3:2026-11-13 | ponte posição→pregão |
| 08534605000174 RENOVA ENERGIA S.A. | 155951v1/2025-12-31 | 162486v1/2026-09-30 | ON:310744441/0; PNA:62370987/0 | RNEW3:2026-11-13; RNEW4:2026-11-13 | ponte posição→pregão |
| 09295063000197 TECHNOS S.A. | 155198v1/2025-12-31 | 162184v1/2026-09-30 | ON:60176215/790428 | TECN3:2026-11-13 | ponte posição→pregão |
| 10807374000177 BOA SAFRA SEMENTES S.A. | 155657v2/2025-12-31 | 162363v1/2026-09-30 | ON:141902688/840790 | SOJA3:2026-11-13 | ponte posição→pregão |
| 12528708000107 AERIS IND. E COM. DE EQUIP. PARA GER. DE ENG. S.A. | 155464v1/2025-12-31 | 162247v1/2026-09-30 | ON:62120196/657772 | AERI3:2026-11-13 | ponte posição→pregão |
| 14127813000151 ARANDU INVESTIMENTOS S.A. | 158493v1/2025-12-31 | 162601v1/2026-09-30 | ON:140991806/191719 | ARND3:2026-11-13 | ponte posição→pregão |
| 16590234000176 AZZAS 2154 S.A. | 155271v1/2025-12-31 | 162339v1/2026-09-30 | ON:206489813/4312870 | AZZA3:2026-11-13 | ponte posição→pregão |
| 20258278000170 OUROFINO S.A. | 155090v1/2025-12-31 | parcial | ON53949006/tesouraria semdata | OFSA3:2026-11-13 | tesouraria datada+ponte |
| 20512706000140 VITRU EDUCAÇÃO S.A. | 156065v3/2025-12-31 | 162345v1/2026-09-30 | ON:149829337/519900 | VTRU3:2026-11-13 | ponte posição→pregão |
| 26659061000159 MPM CORPÓREOS S.A. | 155269v1/2025-12-31 | 162326v1/2026-09-30 | ON:35718466/423840 | ESPA3:2026-11-13 | ponte posição→pregão |
| 33000167000101 PETROLEO BRASILEIRO S.A. PETROBRAS | 155122v1/2025-12-31 | 162255v1/2026-09-30 | ON:7442231382/0; PN:5446501379/0 | PETR3:2026-11-13; PETR4:2026-11-13 | ponte posição→pregão |
| 35654688000108 AUTOMOB PARTICIPAÇÕES S.A. | 155654v1/2025-12-31 | RI-AUTOMOB-CAPITAL-20261030vsnapshot_20261114T022428Z/2026-10-30 | ON:37886057/0 | AMOB3:2026-11-13 | ponte posição→pregão |
| 42278291000124 LOG-IN LOGISTICA INTERMODAL S.A. | 155261v1/2025-12-31 | 162324v1/2026-09-30 | ON:107306486/1218772 | LOGN3:2026-11-13 | ponte posição→pregão |
| 45987245000192 BIOMA EDUCAÇÃO S.A. | 155970v1/2025-12-31 | 162594v1/2026-09-30 | ON:26633197/0 | BIED3:2026-11-13 | ponte posição→pregão |
| 56992423000190 BICICLETAS MONARK S.A. | 155759v1/2025-12-31 | 157527v1/2026-03-31 | ON:454750/0 | BMKS3:2026-11-13 | ponte posição→pregão |
| 60476884000187 MAHLE METAL LEVE S.A. | 155377v1/2025-12-31 | 162288v1/2026-09-30 | ON:135539000/0 | LEVE3:2026-11-13 | ponte posição→pregão |
| 60851615000153 BARDELLA S.A. INDUSTRIAS MECANICAS EM RECUPERAÇÃO JUDICIAL | 155860v1/2025-12-31 | 162624v1/2026-09-30 | ON:607192/0; PNA:992808/0 | BDLL3:2026-11-12; BDLL4:2026-11-12 | ponte posição→pregão |
| 61079117000105 ALPARGATAS S.A. | 155116v1/2025-12-31 | 162098v1/2026-09-30 | ON:339510689/32; PN:343551533/3730690 | ALPA3:2026-11-13; ALPA4:2026-11-13 | ponte posição→pregão |
| 61351532000168 AZEVEDO E TRAVASSOS S.A. | 155955v1/2025-12-31 | 160868v1/2026-06-30 | ON:37899458/0; PN:73325687/0 | AZEV3:2026-11-13; AZEV4:2026-11-13 | ponte posição→pregão |
| 61584140000149 REDE ENERGIA PARTICIPAÇÕES S.A. | 155330v1/2025-12-31 | 162230v1/2026-09-30 | ON:2568204239/0 | REDE3:2026-11-13 | ponte posição→pregão |
| 61585865000151 RAIA DROGASIL S.A. | 155035v1/2025-12-31 | 161943v1/2026-09-30 | ON:1752367344/3831107 | RADL3:2026-11-13 | ponte posição→pregão |
| 62984091000102 CRUZEIRO DO SUL EDUCACIONAL S.A. | 155694v1/2025-12-31 | 162240v1/2026-09-30 | ON:364542552/0 | CSED3:2026-11-13 | ponte posição→pregão |
| 76484013000145 CIA SANEAMENTO DO PARANA - SANEPAR | 154938v1/2025-12-31 | 162447v1/2026-09-30 | ON:503735259/0; PN:1007470260/0 | SAPR3:2026-11-13; SAPR4:2026-11-13 | ponte posição→pregão |
| 82508433000117 CIA CATARINENSE DE AGUAS E SANEAM.-CASAN | 157963v2/2025-12-31 | 162229v1/2026-09-30 | ON:592975802/0; PN:601851675/0 | CASN3:2026-11-12; CASN4:2026-11-12 | ponte posição→pregão |
| 84429695000111 WEG S.A. | 154872v1/2025-12-31 | 161774v1/2026-09-30 | ON:4197317998/1488307 | WEGE3:2026-11-13 | ponte posição→pregão |
| 90441460000148 UNICASA INDÚSTRIA DE MÓVEIS S.A. | 155736v1/2025-12-31 | 162429v1/2026-09-30 | ON:66086364/0 | UCAS3:2026-11-13 | ponte posição→pregão |
| 92665611000177 DIMED S.A. DISTRIBUIDORA DE MEDICAMENTOS | 155509v1/2025-12-31 | 162073v1/2026-09-30 | ON:150377481/1166855 | PNVL3:2026-11-13 | ponte posição→pregão |
| 02635522000195 JALLES MACHADO S.A. | 159112v1/2026-03-31 | 162410v1/2026-09-30 | ON:303541864/1994200 | JALL3:2026-11-13 | ponte posição→pregão |
| 07628528000159 BRASILAGRO - CIA BRAS DE PROP AGRICOLAS | 161221v1/2026-06-30 | 161952v1/2026-09-30 | ON:102683444/3067987 | AGRO3:2026-11-13 | ponte posição→pregão |

## Reprodução e integridade

Scripts de coleta públicos: `collect_itr_index.py`, `collect_itr_native.py`, `collect_issuer_sources.py`. A validação é reproduzida por `register_capital_positions.py` seguido, após seu término, de `register_issuer_fallbacks.py`; o segundo unifica os quatro fallbacks sem alterar o numerador. `write_research.py` gera este documento a partir dos JSONs.

Arquivos de proveniência: `itr_sources.json`, `itr_index_sources.json`, `native/meta_*.json` com tentativas anteriores encadeadas e `issuer/sources.json`. Os caminhos e hashes de PDF/XML/pacote/textos estão nos registros. `evidence_manifest.json` contém hash e tamanho de todos os artefatos locais desta pesquisa (sem incluir o próprio manifesto). Não há autenticação nem credenciais coletadas.
