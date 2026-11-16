# Conciliação documental de eventos — etapa8

Pesquisa vinculada à fila retrospectiva da execução preservada `20261114T013733_4f361a0d`. Este diretório fornece evidências e propostas; não altera, por si só, uma execução financeira.

## Conclusões utilizáveis

`proposals.json` contém9 revisões por classe para8 companhias: CSU, ALLOS, Ânima, Vivara, Fleury, RedeD’Or, Cogna e Metalúrgica Gerdau (ON/PN). Cada revisão identifica CNPJ/CVM, DFP selecionada, referência/versão, ticker/classe, intervalo, quantidades esperadas e fontes com hash e páginas. A revisão cobre somente o fechamento de30/12 até31/12/2025. Não transporta automaticamente o capital até novembro2026.

| Companhia | Emitidas: fundamento | Tesouraria própria em dezembro | Fechamento conciliado |
|---|---|---|---|
| CSU | Nota20.1 declara invariância da quantidade no contexto do movimento anual de capital;41.800.000ON | Informe próprio990519v1 marca nenhuma operação;451.325ON inicial/final |41.800.000−451.325=41.348.675ON |
| ALLOS | Nota17 concilia542.936.909−38.745.962=504.190.947ON; cancelamento consumado em16/09 | Próprio989265v1: somente299+754 ações retornadas em08/12;5.010.167ON final |499.180.780ON líquidas |
| Ânima | DMPL completa+nota17a:403.868.805ON; capital sem movimento em2025; transações com não controladores são subsidiárias | Próprio991182v1: nenhuma operação;26.008.863ON inicial/final |377.859.942ON líquidas |
| Vivara | DMPL+nota18.1/18.2: único movimento monetário do capital é capitalização de reservas explicitamente sem emissão;236.197.769ON | Próprio989916v1: nenhuma operação;1.125.955ON inicial/final |235.071.814ON líquidas |
| Fleury | DMPL+nota24:547.191.026ON; movimento de ações ILP é transferência de tesouraria, não emissão | Próprio990603v1: nenhuma operação;2.175.555ON inicial/final |545.015.471ON líquidas |
| RedeD’Or | DMPL+nota16:2.289.292.590ON; capital sem movimento em2025; movimentação própria conciliada na nota de tesouraria | Próprio990777v1: somente127.531ON retornadas em29/12;82.882.567ON final |2.206.410.023ON líquidas |
| Cogna | Nota28.1:1.876.606.210+187.660.621=2.064.266.831ON. Aviso RI separa aprovação18/12, data-base23/12, ex26/12 e crédito30/12 | Próprio retificadov2,995835p25:62.435.142+6.243.514=68.678.656ON; única operação é bonificação |1.995.588.175ON líquidas, compatíveis com a baseEX do preço desde26/12 |
| Metalúrgica Gerdau | Anual informa crédito da bonificação efetivamente ocorrido22/12; rollforward exato por ON/PN na nota de capital | Próprio990561v1: somente frações22/12,959ON/1.724PN |486.801.805ON e838.103.460PN líquidas |

Nas propostas Ânima/Fleury/RedeD’Or, não se alega existir declaração literal de inexistência de emissões. A conclusão utiliza o alcance conjunto da DMPL completa, das notas de capital/classes e dos movimentos próprios; a limitação permanece explícita. Igualdade de duas pontas, sozinha, não é tratada como rollforward.

Para Cogna, o campo `dia23` do informe mensal coincide com a data-base da bonificação. A [comunicação do RI, página3](https://api.mziq.com/mzfilemanager/v2/d/e1110a12-6e58-4cb0-be24-ed1d5f18049a/ea5244fb-41f1-641e-0a53-1ad4c944bfe1?origin=2) fixa o crédito em30/12, sem horário. Não se afirma um horário de crédito anterior ao fechamento. A compatibilidade do preço30/12 com as quantidades pós-bonificação decorre da negociaçãoex vigente desde26/12. A nota anual confirma que a emissão foi efetivada. O download CVM específico do aviso retornou erro do serviço de documentos; essa resposta foi preservada e a cópia primária do RI foi coletada.

Na Metalúrgica Gerdau, a [comunicação primária](https://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&Tela=99&descTipo=IPE&numProtocolo=1457673&numSequencia=982385&numVersao=1) distingue15/12,18/12 e22/12. A página física18 da anual confirma o crédito consumado em22/12; não se usa apenas a intenção do aviso. Frações vendidas em2026 não são retroativamente usadas como operação em30–31/12/2025.

As fontes completas das quatro primeiras conciliações contábeis estão também em `../accounting/issued_note_findings.json`. Os21 localizadores/arquivos auxiliares das9 propostas passaram na verificação de PDF, hashSHA256 e página com texto (`proposal_assets_validation.json`). Isso verifica integridade e localização; não substitui a fundamentação financeira.

## Fila original de20 companhias

`findings_current20.json` e `.csv` conservam documento/versão, FCF, classes, emitidas/tesouraria/líquidas, escala, posição, preços/moeda/ajuste, coleta, intervalo, pendência concreta e fonte. Todas as20 anuais tiveram excertos preservados; PetroRecôncavo e Banpará exigiram fallback do leitorPDF. Não se declarou truncamento do arquivo a partir de uma falha do parser.

O índice IPE2026 preservado contém formulário individual de dezembro para6das20. Em Energisa e Light, o documento localizado contém posições de outras pessoas jurídicas; seus saldos não são somados à emissora. Para14 companhias, o índice não contém formulário individual nessa categoria/período. Os consolidados localizados tratam de administradores/controladores; isso é limitação documental, não prova de ausência de movimentação própria.

| Companhia | Requisito residual específico |
|---|---|
| Energisa | Livro/posição própria por classe após bonificação de novembro; o individual disponível contém controladas/coligadas. Units não são somadas novamente às ações subjacentes. |
| Tegma | Proposta adicional de alcance anual separada, descrita abaixo. |
| PetroRecôncavo | Datas de recompras/entregas próprias dentro de30–31/12 ou posição própria no pregão; anual apenas concilia o total de movimentos. |
| Light | Livro próprio da LightS.A.; o formulário localizado tem outras pessoas jurídicas. |
| EnergisaMT | Tesouraria própria datada; capitalização de abril sem novas ações já está documentada. |
| Banpará | Ponte temporal própria;9.521.649ON no fechamento anual já estão comprovadas em imagem. |
| Renova | Eficácia das emissões e movimentos próprios, por espécie, no intervalo exigido. |
| Technos | Reconciliação do conflito descrito abaixo. |
| Arandu | Vigência das quantidades da homologação parcial e tesouraria no intervalo do pregão. |
| Azzas | Emitidas exatas no intervalo:206.489mil na nota não exclui pequena alteração; o mensal já resolve a tesouraria. |
| Ourofino | Datas de transferências/incentivos ou declaração própria pertinente; autorização de plano não prova execução. |
| Bioma | Datas efetivas das alterações de ON e da tesouraria. |
| Monark | Evidência própria do intervalo; posição final com tesouraria zero não exclui movimentos compensatórios. |
| Mahle | Ponte temporal própria por classe;135.539.000ON no fechamento não bastam como livro de movimentos. |
| AzevedoTravassos | Datas efetivas das alterações de ON/PN e tesouraria. |
| RedeEnergia | Eficácia da emissão de457.880.865ON e movimentos próprios;19/12 é aprovação documentada, não vigência presumida. |
| CruzeirodoSul | Capital sem alteração em2025 já é afirmado; falta cobertura própria de tesouraria no corte. |
| Sanepar | Datas efetivas por ON/PN e tesouraria; preservar decomposição das units. |
| Unicasa | Livro/declaração própria em30–31/12; zeros anuais não são prova da trajetória. |
| Dimed | Reconciliação do conflito descrito abaixo; capitalização31/12 sem emissão não é a causa. |

### Tegma: alcance documental adicional

A [anual primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1487447&numSequencia=1012153&numVersao=1) foi lida além da nota de capital: DMPLp12 identifica uma única alteração monetária do capital em2025, de21.161MIL; nota19ap64 liga essa operação a22/11 e declara ausência de novas ações; nota19cp65 mantém65.143ON em tesouraria; nota25p72 mostra média ponderada65.937.772ON em2024/2025 e ausência de fator diluidor. O informe próprio992212v1 afirma não ter operações em dezembro e mantém65.143ON inicial/final.

`tegma_scope_review_proposal.json` deixa explícito o julgamento de completude anual necessário. A frase de ausência de emissão é da operação22/11; não foi reescrita como uma declaração literal de inexistência em todo o intervalo30–31/12. A proposta fica separada e sem status`verified`, para não converter o silêncio de uma API ou somente médias iguais em invariância automática.

## Divergências mantidas

| Companhia | Valores conflitantes | Informação concreta necessária |
|---|---|---|
| B3 | Anual/DFP2025:231.938.708ON próprias; dezembro e abertura de janeiro:231.938.709ON | Retificação ou livro/certidão do escriturador explicando1ON e a posição efetiva do corte. A continuidade mensal confirma o conflito; não o resolve. |
| Banco do Brasil | Anual/DFP2025:22.370.399ON próprias; próprio de dezembro990546v1:22.370.417ON sem operações | Conciliação oficial das18ON, com abrangência e vigência. Posições de subsidiárias nos outros formulários não são somadas. |
| Technos | Anual3.628ON próprias; DFP/mensal18.588ON. Diferença14.960ON equivale a272.000−257.040 | Efeito jurídico/titularidade em31/12 do matching registrado08/01; não presumir que registro operacional é vigência. |
| Dimed | Anual/DFP1.692.866ON próprias; mensal retificadov2 e abertura de janeiro3.214.734ON; diferença1.521.868 | Livro/certidão ou retificação que identifique a composição e as datas da diferença. As360.000 compras de dezembro não conciliam o total. |

O [informe próprio da B3 em janeiro](https://api.mziq.com/mzfilemanager/v2/d/5fd7b7d8-54a1-472d-8426-eb896ad8a3c4/1f38428a-e34c-7d6a-b76b-4a1e72c091a3?origin=2) foi preservado comSHA256 em `b3_issuer_monthly_jan_manifest.json`. Confirma abertura231.938.709. Não há proposta positiva para B3, BB, Technos ou Dimed neste lote.

## Rotas adicionais e limites

Cinco FRE2026 nativos foram coletados para Tegma/Monark/Mahle/CruzeirodoSul/Unicasa. Os ZIPs possuem XMLs e nenhum PDF; não surgiu posição acionária comprovada em30/12. O ano nominal e a data de aprovação/última alteração monetária não foram convertidos em data de quantidade. O XML declaraUTF8 mas contém bytes que impedem essa leitura estrita; o diagnóstico preserva os originais e registra extração lexicalLatin1. A busca de datas ASCII não depende da interpretação dos acentos; narrativas com codificação ambígua não fundamentam revisão positiva.

O [mapeamento oficial BVBG.028/UP2DATA](https://www.b3.com.br/data/files/1A/45/CC/29/4C11881036DB3088AC094EA8/BVBG.028%20para%20UP2DATA.xlsx) foi preservado. Os campos de instrumentos de ações ali descritos não fornecem o par emitidas/tesouraria com posição econômica. `MarketCapitalisation` é descrito nesse esquema como capital social monetário; não foi usado como capitalização de mercado. O serviço público de cadastros B3 também exige confirmação de data/escopo; seu`lastDate` não foi assumido como vigência das quantidades.

Erros de implementação localizados nesta pesquisa: interpretação de total de páginas como lista de localizadores corrigida nas4 fontes auxiliares; parsingPDFium dos coletores separado dos downloads concorrentes. São correções dos scripts de evidência; os módulos financeiros permanecem sob revisão do orquestrador. Falhas de download/metadata, conflitos entre documentos e requisitos financeiros restantes são registrados separadamente.

## Lote adicional: seis companhias da ampliação de capital

`proposals_extra_batch3.json` acrescenta4 conciliações, sem alterar o arquivo do primeiro lote. O verificador passa a cobrir29 localizadores/arquivos de13 propostas por classe para12 companhias. As propostas são entradas de revisão; os resultados financeiros efetivamente aceitos pertencem às novas execuções do projeto.

| Companhia | QuantidadesON no fechamento | Ponte comprovada |
|---|---|---|
| Desktop |115.965.768 emitidas;12.471 próprias | Nota17 apresenta rollforward exato com5 aumentos e saldos após cada movimento, último13/11. Próprio988993v1 registra somente transferência248ON em08/12:12.719→12.471. |
| SerEducacional |128.721.560 emitidas;1.106.923 próprias | DMPL completa sem mudança na coluna capital; nota17 concilia entregas de fevereiro/agosto a partir de2.100.900 próprias. Próprio990127v1 marca nenhuma operação de dezembro. |
| JSL |286.431.078 emitidas;1.986.132 próprias | DMPL+notas25.1/25.3 e próprio990030v1 sem operações de dezembro. A reorganização aprovada30/12 tem eficácia01/01/2026 expressa na notap32 e não muda o capital. Não antecipada ao corte. |
| MaterDei |333.548.825 emitidas;1.422.400 próprias | Nota21 concilia345.157.525−5.729.500−5.879.200=333.548.825ON. Próprio989362v1 declara somente recompra50.000ON no pregão30/12, fechando1.372.400→1.422.400, igual à anual. A revisão cobre o fechamento depois dos negócios do dia; não declara ausência de operação no dia30. |

As datas de aprovação dos cancelamentos da MaterDei não foram rebatizadas como datas de eficácia. O fundamento da ponte é a conciliação quantitativa da nota anual e o livro próprio completo de dezembro, que inclui a única operação desse mês. Na JSL, ações da controladoraSimpar usadas em plano não são convertidas em emissãoJSL; os1.000CRA declarados no próprio mensal são outro instrumento e não integram o capital das ações.

Blau e Lupatech permanecem em `pending_extra_batch3.json`, com fontes e motivos concretos. Lupatech não tem informe próprio de dezembro no índice; o consolidado é de administradores, e a nota de capital emMIL não fornece todas as vigências exatas necessárias.

### Blau: conflito de escopo e bonificação posterior ao corte

A cópia IPE da anual Blau é imagem sem camada textual. Reaproveitou-se o PDF do pacote nativoDFP157378v2, preservando ambos os arquivos. O quadro padronizado da página física3 declara230.984.962ON como capital integralizado e2.227.160ON próprias. A nota27.2 da mesmaDFP, página94, declara total233.212.121ON e2.227.160ON próprias. O líquido da nota é230.984.961, diferença de1ON frente ao campo padronizado, indicando provável mistura de escopos. O render da própria fonte também exibe`#Error`; a divergência não foi criada pelo parser. IgualdadeXML/PDF do quadro padronizado não elimina a contradição com a nota.

O [aviso oficial986758, página2](https://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?Tela=99&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1462052&numSequencia=986758&numVersao=1) separa aprovação29/12/2025, data-base05/01/2026, ex06/01 e crédito08/01. São53.818.182 novas ações, total pós-bonificação233.212.121, fator30%. O [fato relevante986762](https://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?Tela=99&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1462056&numSequencia=986762&numVersao=1) também afirma que próprias serão bonificadas.

O informe próprio de dezembro989701p2, que identifica o CNPJ da emissora, registra1.713.200ON próprias sem operações; multiplicar por1,3 produz exatamente2.227.160. O preço30/12 ainda está na base anterior à negociaçãoex. A base econômica anterior tem gross179.393.939(233.212.121−53.818.182), mas não foi apresentada como posição legal direta em30/12. Uma reconstrução precisa registrar explicitamente a transformação de base, sem substituir a quantidade anual nem apagar o conflito intraDFP. Nenhuma revisão de invariância foi produzida para Blau neste lote.

### Releitura adicional da Azzas

`azzas_scope_review_proposal.json` acrescenta à nota23.1 a DMPL completa2025, física59, e o livro próprio de dezembro. A tabela de ações possui emissão apenas2024; os saldos impressos2024/2025 são206.489MIL. Não existe nela linha explícita`movimento2025=0`; os traços estão na coluna monetária capital da DMPL. A posição exata206.489.813 permanece vinculada ao quadroCVM já comprovado e não é obtida convertendo o valor arredondado da nota. O livro próprio mostra somente entregas09/12 e11/12, saldo4.568.585−3.309−885=4.564.391. O julgamento de completude do instrumento anual está separado e não foi automaticamente promovido a`verified`.

### Revisão do requisito de outro livro nas posições próprias zeradas

`proposals_old_zero_scope.json` contém4 propostas adicionais para CruzeirodoSul,Monark,Mahle eUnicasa. Foram lidas as DMPL/DFC e notas completas, conferidas as imagens das4DMPLs e reconciliados os subtotais financeiros, sem resíduos e sem rubrica financeira`Outros` não identificada. As propostas pedem julgamento explícito de suficiência do instrumento anual; não afirmam existir uma frase literal ausente.

| Companhia | Páginas físicas centrais | Subtotal de financiamento consolidado/único, emMIL |
|---|---|---:|
| CruzeirodoSul |50DMPL,51DFC,108nota23.1 |−252.055 |
| Monark |4DMPL,5DFC,15nota11 |−61.941 |
| Mahle |40DMPL,41DFC,116nota23 |187.302 |
| Unicasa |26DMPL,27DFC,45nota20 |41.306 |

As quatro fontes mantêm capital em2025 e o quadroCVM fornece a quantidade própria0 em unidades. Na CruzeirodoSul, a nota afirma ausência de alteração do capital ao longo do exercício. Na Unicasa, a nota tem linha específica de próprias zerada. Nas quatro, os movimentos anuais e todos os fluxos financeiros se reconciliam sem operação própria identificada. O fundamento proposto é o conjunto documental completo; o zero final ou a ausência de respostaAPI isolados não o substituem. Escala monetáriaMIL não é convertida em prova isolada de contagem unitária. Um conflito positivo ou movimento próprio ambíguo impede a aplicação.

Também foi entregue revisão independente BAZA/GPS em `independent_baza_gps_scope_review.json`, a pedido da frente contábil. Na BAZA, a DFC inteira de financiamento éJCP, e a DMPL/nota15 compõem integralmente as reservas, sem movimento próprio declarado. Na GPS, DFC/DMPL e nota33 reconciliam emissões/bonificação, reservas e dividendos; a data de crédito da bonificação permanece vinculada ao aviso próprio coletado pela frente contábil. São avaliações documentais de alcance, sem exigir um mensal adicional por rotina nem inventar uma declaração literal do emissor. Os novos julgamentos de aceitação/rejeição e os resultados financeiros finais são preservados pelo orquestrador, fora da matriz de baseline deste diretório.
