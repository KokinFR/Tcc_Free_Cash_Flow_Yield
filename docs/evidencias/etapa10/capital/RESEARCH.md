# Capital e eventos - etapa 10

Base retrospectiva preservada: `20261115T033937_36481ffc`. Pesquisa isolada; propostas pendentes de registro central. Nenhuma execução/bundle/config foi alterada por estes scripts.

## Conclusões propostas

`temporal_proposals.json` contém quatro eventos para três companhias: Unifique ON, Ferbasa ON/PN e CM Hospitalar ON. Apenas a Unifique pertence às sete prioridades originais. Ferbasa/CM completam a ponte de capital das novas revisões contábeis da etapa 10; a revisão do FCF é independente.

Os eventos abrangem cada intervalo real entre o fechamento de 30/12/2025 e a posição de 31/12/2025. Todos os preços, quantidades, classes e documentos da comparação estão em `research_updates.json`. O aviso Unifique preserva separadamente posição de direito29/12, ex-bonificação30/12 e crédito operacional02/01/2026. O próprio mensal registra a bonificação em30/12 e comprova o saldo na base econômica do preço; o crédito posterior não é omitido.

`verification.json` registra checagens de CNPJ do titular, mês, quantidades exatas, conciliação da bonificação e resíduo166 doILP2023, XML nativo daITR, hashes físicos e simulação isolada de mercado. Essas verificações não certificam economicamente todo o ranking.

## Casos e fontes primárias

### ENERGISA S.A. - 00864214000106

Documento selecionado: 155361 v3, referência 2025-12-31. Estado: **specific_treasury_ownership_unresolved**.

| Classe/ativo | Emitidas | Próprias | Posição | Preço BRL | Pregão |
|---|---:|---:|---|---:|---|
| ON/ENGI3 | 975954372 | 829922 | 2025-12-31 | 12.350000381469727 | 2025-12-30 |
| PN/ENGI4 | 1542412758 | 3319688 | 2025-12-31 | 8.680000305175781 | 2025-12-30 |

A nota27.2(1),físico152, diz que42.280MIL de tributos sobre mais-valia de ações próprias foram revertidos em dezembro após alienação. Os atos981692/984507 documentam EPM/EMT/Denerge e outras investidas; não vinculam aquela reversão a um lote/titular inequívoco. O próprio990232 tem cinco páginas e todos os titulares são controladas/coligadas; nenhum quadro identifica a própria Energisa/CNPJ00.864.214/0001-06 como titular. A bonificação10% já explica emitidas e o próprio saldo829.922units, mas não exclui outra alienação com escopo ambíguo.

**Informação exata ainda necessária:** Identificar o emissor e titular do lote associado à reversão42.280MIL e a data efetiva de alienação; se foremENGI próprias, obter quantidadesON/PN e transferência até o fechamento30/12. Se forem de investida, demonstrar essa ligação por documento, não pela semelhança com transações de dezembro.

- [Fonte primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1490448&numSequencia=1015154&numVersao=3): `docs/evidencias/etapa5/historical/annual_00864214000106_202512.pdf`, 5625210 bytes, SHA-256 `dd11937a7e93ca0023beb682dccb42de79b63e7972113e6ab73ee0787902964f`, páginas físicas 60, 105, 106, 107, 108, 118, 119, 152.
- [Fonte primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1465526&numSequencia=990232&numVersao=1): `docs/evidencias/etapa10/capital/sources/00864214000106_990232_v1_0c02c8215811.pdf`, 89521 bytes, SHA-256 `0c02c8215811a6a0d8fcbfe26738445241b750c7ff1ca95d76cd84239561f249`, páginas físicas 1, 2, 3, 4, 5.
- [Fonte primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1456980&numSequencia=981692&numVersao=1): `docs/evidencias/etapa10/capital/sources/00864214000106_981692_v1_0843909a1ae1.pdf`, 79170 bytes, SHA-256 `0843909a1ae1be74172b9d384c012787968ed48aec9ac2927a35f2dba47506ce`, páginas físicas 1, 2.
- [Fonte primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1459801&numSequencia=984507&numVersao=1): `docs/evidencias/etapa10/capital/sources/00864214000106_984507_v1_0d1b6b62e7dc.pdf`, 177441 bytes, SHA-256 `0d1b6b62e7dc3362d13c93c1db356c2f99200d5e742bf11afa580744339c8542`, páginas físicas 2, 3.
- [Fonte primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1447539&numSequencia=972251&numVersao=1): `docs/evidencias/etapa10/capital/sources/00864214000106_972251_v1_ef0038f4f9c3.pdf`, 234457 bytes, SHA-256 `ef0038f4f9c3e89e6bda84e0fb9aa84d7dcc8ef68ffbb1ca969ffaab567aae33`, páginas físicas 3, 4.

### UNIFIQUE TELECOMUNICAÇÕES S.A. - 02255187000108

Documento selecionado: 155459 v1, referência 2025-12-31. Estado: **proposed_temporal**.

| Classe/ativo | Emitidas | Próprias | Posição | Preço BRL | Pregão |
|---|---:|---:|---|---:|---|
| ON/FIQE3 | 399086646 | 9860102 | 2025-12-31 | 4.960000038146973 | 2025-12-30 |

A nota21 e o aviso986783v2 conciliam362.049.609+37.037.037=399.086.646ON. O próprio990180v1 identifica a emissora pelo CNPJ e declara exclusivamente bonificação de915.061ON no dia30/12, passando8.945.041 para9.860.102ON próprias. O registro cobre todo dezembro e não apresenta operação31/12. A DMPL anual integral separa a capitalização de reservas200.000MIL dos55.000 títulos entregues no ano e dos custos de custódia1MIL, conciliados na nota21.

- [Fonte primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&numSequencia=155459&numVersao=1&numProtocolo=026050DFP311220250100155459-78&descTipo=Demonstrações Financeiras Padronizadas&CodigoInstituicao=1): `docs/evidencias/etapa9/coverage/pdf/02255187000108_155459_v1.pdf`, 8388608 bytes, SHA-256 `79618157cb01da597fe4938c5a6337246566ebf0edbf30b9f2a596ce3f9177e8`, páginas físicas 3, 12, 25, 130, 131.
- [Fonte primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1465474&numSequencia=990180&numVersao=1): `docs/evidencias/etapa10/capital/sources/02255187000108_990180_v1_51365f031ed5.pdf`, 80383 bytes, SHA-256 `51365f031ed512078ca0046c02007e0a5ac161c94ed81f7b6ad546533846ed5f`, páginas físicas 1.
- [Fonte primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1462077&numSequencia=986783&numVersao=2): `docs/evidencias/etapa10/capital/sources/02255187000108_986783_v2_3ddf8d60b933.pdf`, 163440 bytes, SHA-256 `3ddf8d60b9338f4a3742e2f2a31cac5c70e6b49c58f67064eaab35c2d3097050`, páginas físicas 1, 2, 4, 5.
- [Fonte primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1462003&numSequencia=986709&numVersao=1): `docs/evidencias/etapa10/capital/sources/02255187000108_986709_v1_6fb6a8fc5f8e.pdf`, 163317 bytes, SHA-256 `6fb6a8fc5f8e22751ed54bd92913d6516db62593664199bf5257a35928121a2a`, páginas físicas 1, 4.

### PETRORECÔNCAVO S.A. - 03342704000130

Documento selecionado: 155475 v1, referência 2025-12-31. Estado: **specific_delivery_166_shares_unresolved**.

| Classe/ativo | Emitidas | Próprias | Posição | Preço BRL | Pregão |
|---|---:|---:|---|---:|---|
| ON/RECV3 | 293472126 | 494198 | 2025-12-31 | 11.319999694824219 | 2025-12-30 |

A ITR152784v1,nota14,físicos57/59, comprova498.000ON recompradas e356.572 entregues até30/09. A anual,nota15,físico86 e plano,físico89, declara as mesmas498.000 compras mas356.738 entregas. Portanto não há compra residual no4T nos totais brutos publicados; restam166ON entregues doILP2023 (118.567 anual menos118.401 em9M), levando494.364 a494.198 próprias. Os informes967746/979520 são de conselho/diretoria e suas compras/vendas pessoais não documentam esse lote. A anual discrimina única emissão20.000ON em30/01/2025.

**Informação exata ainda necessária:** Data efetiva de transferência das166ON residuais doILP2023 no4T2025 ou livro próprio completo de dezembro que exclua31/12 e reconcilie494.198ON. Não voltar a exigir datas de todas498.000 compras: os totais brutos anuais e9M já as situam antes do intervalo, sem usar simples igualdade de saldos finais.

- [Fonte primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1492224&numSequencia=1016930&numVersao=1): `docs/evidencias/etapa5/historical/annual_03342704000130_202512.pdf`, 17672418 bytes, SHA-256 `9f03032c5059d9f58b89f05448b42881168146db87a9b79fe48731c8a45f053a`, páginas físicas 86, 89.
- [Fonte primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&numSequencia=152784&numVersao=1&numProtocolo=025780ITR300920250100152784-71&descTipo=Informações Trimestrais&CodigoInstituicao=1): `docs/evidencias/etapa10/capital/native/03342704000130_itr_152784_v1.pdf`, 8388608 bytes, SHA-256 `33e80da5ddd80adf94583d2559bc388237c310ca13ac350edab1eae1a68c8533`, páginas físicas 57, 59.
- [Fonte primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1443034&numSequencia=967746&numVersao=1): `docs/evidencias/etapa10/capital/sources/03342704000130_967746_v1_6ab4c98daa55.pdf`, 85436 bytes, SHA-256 `6ab4c98daa55168e7306642b398ca258bcf75c5c3fc6d9e286ce5adb0c04832c`, páginas físicas 1, 2.
- [Fonte primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1454808&numSequencia=979520&numVersao=1): `docs/evidencias/etapa10/capital/sources/03342704000130_979520_v1_eb6cae0175e1.pdf`, 83550 bytes, SHA-256 `eb6cae0175e15256f5633a20275f083c7cacf1d3aa9bf1f6401a9a26249d4b45`, páginas físicas 1, 2.
- [Fonte primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1465258&numSequencia=989964&numVersao=1): `docs/evidencias/etapa6/historical/consolidated_03342704000130_20251201.pdf`, 83398 bytes, SHA-256 `e528c16cf3eac13bb237f7479641eac70bbbf9a9a03db185a7c8294cf2c189eb`, páginas físicas 1, 2.

### AZEVEDO E TRAVASSOS S.A. - 61351532000168

Documento selecionado: 155955 v1, referência 2025-12-31. Estado: **issuance_effective_date_unresolved**.

| Classe/ativo | Emitidas | Próprias | Posição | Preço BRL | Pregão |
|---|---:|---:|---|---:|---|
| ON/AZEV3 | 201978758 | 0 | 2025-12-31 | 0.25 | 2025-12-30 |
| PN/AZEV4 | 390776842 | 0 | 2025-12-31 | 0.20999999046325685 | 2025-12-30 |

A ata975542v2,físico2, é de homologação do exercícioAZEV11 de04–26/09/2025 e afirma foram emitidas1ON+2PN; logo não é uma mera autorização inicial. O mesmo texto mantém a serem emitidas/passará e autorização de implementação, sem data de crédito/registro ou boletim quitado. A nota25 anual declara as quantidades finais integralizadas, sem resolver o dia dessa última emissão. A dúvida residual é de eficácia, não de magnitude:1ON+2PN continuam relevantes.

**Informação exata ainda necessária:** Documento de liquidação, subscrição/integralização ou registro das1ON+2PN do exercício04–26/09, com eficácia até30/12, ou posição exata de30/12. Não substituir a evidência pelo simples carimbo da aprovação/homologação14/11. CNPJ61.351.532/0001-68/AZEV, distinto deAZTE.

- [Fonte primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1532313&numSequencia=1057019&numVersao=1): `docs/evidencias/etapa5/historical/annual_61351532000168_202512.pdf`, 3660103 bytes, SHA-256 `eb661c1813ced78d4f5cd6819ba70069a4869029a7cfdb3bfe334242eaa61328`, páginas físicas 24, 25, 58.
- [Fonte primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1450830&numSequencia=975542&numVersao=2): `docs/evidencias/etapa10/capital/sources/61351532000168_975542_v2_18dd89c8ed76.pdf`, 89924 bytes, SHA-256 `18dd89c8ed7694aa690d115de2ded7c6b3fc1d53af5256bade6b9e639836e7a9`, páginas físicas 1, 2, 3.

### REDE ENERGIA PARTICIPAÇÕES S.A. - 61584140000149

Documento selecionado: 155330 v1, referência 2025-12-31. Estado: **subscription_receipts_and_effective_shares_unresolved**.

| Classe/ativo | Emitidas | Próprias | Posição | Preço BRL | Pregão |
|---|---:|---:|---|---:|---|
| ON/REDE3 | 2568204239 | 0 | 2025-12-31 | 6.25 | 2025-12-30 |

O aviso984407,7.4,físico5, explicita recibos meramente comprobatórios até o crédito e não negociáveisB3, substituídos após liquidação operacional. O item8.1 impede homologação parcial e prevê coberturaEPM, mas não fixa a data efetiva da subscrição/crédito de todo o lote457.880.865. O aviso996389 de30/01 confirma subscrição durante22/12–21/01; não informa a fração já existente no fechamento30/12. A incorporaçãoRedePower,por sua vez,não emite novas açõesREDE,conforme ata984374,7.4.2.

**Informação exata ainda necessária:** Identificar quantidade efetivamente subscrita/integralizada/creditada até30/12 e seu lote/titularEPM/minoritários, ou ato inequívoco de que a existência de todas457.880.865 só ocorreu depois do intervalo. Conciliar a base do preçoREDE3 jáex-direitos22/12 com os recibos não negociáveis; não multiplicar automaticamente pelo aumento integral.

- [Fonte primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1489870&numSequencia=1014576&numVersao=1): `docs/evidencias/etapa5/historical/annual_61584140000149_202512.pdf`, 4641661 bytes, SHA-256 `3d99d4b28a03e20795345210dca910f146b944e69408bc4dc9195a56282409da`, páginas físicas 84.
- [Fonte primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1459701&numSequencia=984407&numVersao=1): `docs/evidencias/etapa10/capital/sources/61584140000149_984407_v1_96fcb6fe7332.pdf`, 347454 bytes, SHA-256 `96fcb6fe73321d0e96326483028d348065de6f78e5f1a5238b11f725326f5165`, páginas físicas 1, 3, 5, 6.
- [Fonte primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1459668&numSequencia=984374&numVersao=1): `docs/evidencias/etapa8/events/legacy_final/61584140000149_ipe_984374_v1.pdf`, 273115 bytes, SHA-256 `3d577dcbc681de416f83ea1657be2268510524bc25fce5c0b8458677edd7c616`, páginas físicas 3, 4, 5, 6.
- [Fonte primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1471683&numSequencia=996389&numVersao=1): `docs/evidencias/etapa8/events/legacy_final/61584140000149_ipe_996389_v1.pdf`, 163341 bytes, SHA-256 `3da02bbf9e4d0f19937fd73ed5e2d7ada910c2f09912c001c6276d25d6f270cb`, páginas físicas 1.

### DOHLER S.A. - 84683408000103

Documento selecionado: 155660 v1, referência 2025-12-31. Estado: **preferred_treasury_purchases_dates_unresolved**.

| Classe/ativo | Emitidas | Próprias | Posição | Preço BRL | Pregão |
|---|---:|---:|---|---:|---|
| ON/DOHL3 | 54467820 | 0 | 2025-12-31 | 6.510000228881836 | 2025-12-30 |
| PN/DOHL4 | 21177465 | 443193 | 2025-12-31 | 3.7100000381469727 | 2025-12-30 |

A composição anual separaON54.467.820/próprias0 ePN21.177.465/próprias443.193; DMPL2025 registra814MIL de próprias adquiridas, sem dias. O informe990191 de dezembro é consolidado de controladores/conselho/diretoria/fiscal; não identifica a tesouraria da emissora. Sem um próprio datado, a recompraPN real não pode ser transportada do31/12 para30/12 somente pela ausência de pregão31/12.

**Informação exata ainda necessária:** Livro próprio ou relação datada das comprasPN que compõem443.193 até30/12 e cobertura das demais transferências no intervalo30–31/12. AON pode ter prova de emitidas/zero pela anual, mas não libera a companhia comPN pendente; compras do conselho fiscal não equivalem a compras da emissora.

- [Fonte primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&numSequencia=155660&numVersao=1&numProtocolo=005207DFP311220250100155660-73&descTipo=Demonstrações Financeiras Padronizadas&CodigoInstituicao=1): `docs/evidencias/etapa9/coverage/pdf/84683408000103_155660_v1.pdf`, 6082752 bytes, SHA-256 `4f638ffbf83756420e1b5086d5c26bdba27223476f542a9599cf399766937611`, páginas físicas 2, 8, 10, 37, 38.
- [Fonte primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1465485&numSequencia=990191&numVersao=1): `docs/evidencias/etapa9/coverage/monthly/84683408000103_990191_v1.pdf`, 91870 bytes, SHA-256 `96ec0783c77dec7f510eaa2bd6ee1bc0c0995a1d6b2bdb4256cabb8baac65824`, páginas físicas 1, 2, 3, 4.

### MUNDIAL S.A. - PRODUTOS DE CONSUMO - 88610191000154

Documento selecionado: 155555 v1, referência 2025-12-31. Estado: **issuer_own_stock_movement_unresolved**.

| Classe/ativo | Emitidas | Próprias | Posição | Preço BRL | Pregão |
|---|---:|---:|---|---:|---|
| ON/MNDL3 | 9921040 | 3064 | 2025-12-31 | 16.0 | 2025-12-30 |

A composição3.064 próprias e nota20/21 com9.921.040 emitidas e9.917.976 ações usadas noEPS são consistentes. A DMPL e saldo monetário−36MIL não discriminam datas/quantidades de compras e transferências eventualmente compensadas. A retificação1033419v2 segue sendo de pessoas do conselho/diretoria e troca de escriturador; não retifica o capital próprio.

**Informação exata ainda necessária:** Confirmação explícita de inexistência de operações próprias em dezembro ou livro com saldos e movimentos datados até30/12 de3.064ON. A constância do custo−36MIL e médiaEPS igual ao saldo final não eliminam, sozinhas, possível movimentação compensada.

- [Fonte primária](https://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=155555): `docs/evidencias/etapa9/coverage/pdf/88610191000154_155555_v1.pdf`, 8388608 bytes, SHA-256 `2f309866e1b5843c8c751cd708c1cbdf48e5b2c26cf951ce26a391ebc8ca0746`, páginas físicas 2, 13, 22, 80, 81, 82.
- [Fonte primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1508713&numSequencia=1033419&numVersao=2): `docs/evidencias/etapa9/coverage/monthly/88610191000154_1033419_v2.pdf`, 84692 bytes, SHA-256 `48a26c37036b0d9e69b2a5a175aef19269cafa3b7e16a99ed5a66ac772cbf630`, páginas físicas 1, 2.

### CM HOSPITALAR S.A - 12420164000157

Documento selecionado: 155992 v2, referência 2025-12-31. Estado: **proposed_temporal**.

| Classe/ativo | Emitidas | Próprias | Posição | Preço BRL | Pregão |
|---|---:|---:|---|---:|---|
| ON/VVEO3 | 322820608 | 7012300 | 2025-12-31 | 1.4199999570846558 | 2025-12-30 |

Nota23(a) identifica322.820.608ON; a DMPL anual integral não contém emissão/cancelamento na coluna capital. A nota23(b)(iv) apresenta7.012.300ON adquiridas e o próprio989984v1 identifica expressamente CMHospitalar/CNPJ12.420.164/0001-57 e qualificaçãoTesouraria, com declaração de nenhuma operação em todo dezembro e7.012.300ON na abertura/fechamento.

- [Fonte primária](https://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=155992): `docs/evidencias/etapa10/coverage/pdf/12420164000157_155992_v2.pdf`, 8388608 bytes, SHA-256 `4eaf30eabbb3e35a09470f80d96ce77026c0e8d21c1fd7816de10e311e3fa106`, páginas físicas 3, 13, 28, 129, 130.
- [Fonte primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1465278&numSequencia=989984&numVersao=1): `docs/evidencias/etapa10/capital/sources/12420164000157_989984_v1_b558d7de0e54.pdf`, 79663 bytes, SHA-256 `b558d7de0e54c973518aea1e069302fc463a3ec7cfeb6242de722abfd9b59c3f`, páginas físicas 1.

### CIA FERRO LIGAS DA BAHIA - FERBASA - 15141799000103

Documento selecionado: 155153 v1, referência 2025-12-31. Estado: **proposed_temporal**.

| Classe/ativo | Emitidas | Próprias | Posição | Preço BRL | Pregão |
|---|---:|---:|---|---:|---|
| ON/FESA3 | 117725000 | 125000 | 2025-12-31 | 11.180000305175781 | 2025-12-30 |
| PN/FESA4 | 235450000 | 14182400 | 2025-12-31 | 6.929999828338623 | 2025-12-30 |

Nota29 identifica117.725.000ON e235.450.000PN integralizadas. A DMPL2025 integral tem coluna capital sem emissão/cancelamento e abre somente recompraPN1.519.200 no ano, conciliando12.663.200+1.519.200=14.182.400PN. O próprio990185v1 identifica CNPJ15.141.799/0001-03, qualificação emissoraFESA3/FESA4, e afirma não realizadas operações em todo dezembro:125.000ON e14.182.400PN na abertura e no fechamento.

- [Fonte primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&numSequencia=155153&numVersao=1&numProtocolo=003069DFP311220250100155153-75&descTipo=Demonstrações Financeiras Padronizadas&CodigoInstituicao=1): `docs/evidencias/etapa10/coverage/pdf/15141799000103_155153_v1.pdf`, 8388608 bytes, SHA-256 `cdb4d888c88b65d75aa2c67f6af57ca5f67f27a358e6e92e85f2311344c73e30`, páginas físicas 2, 11, 25, 99, 100.
- [Fonte primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1465479&numSequencia=990185&numVersao=1): `docs/evidencias/etapa10/capital/sources/15141799000103_990185_v1_814a28357193.pdf`, 80986 bytes, SHA-256 `814a283571933de20d34be4e9049f910b0d0db093bb80d5b5dac5a8fbd5dc284`, páginas físicas 1.

### BAUMER S.A. - 61374161000130

Documento selecionado: 155939 v1, referência 2025-12-31. Estado: **issuer_own_stock_movement_unresolved**.

| Classe/ativo | Emitidas | Próprias | Posição | Preço BRL | Pregão |
|---|---:|---:|---|---:|---|
| ON/BALM3 | 4900000 | 11890 | 2025-12-31 | 28.0 | 2025-12-30 |
| PN/BALM4 | 4900000 | 3600 | 2025-12-31 | 18.18000030517578 | 2025-12-30 |

Nota11,physical74, informa4.900.000ON e4.900.000PN. As próprias11.890ON/3.600PN vêm da composição. O informe1057117 entregue09/06/2026 refere-se ao mês12/2025, mas seus dois quadros são de conselho/diretoria, com1.901.020ON/1.861.784PN e16.100PN pessoais; não é tesourariaBaumer.

**Informação exata ainda necessária:** Obter próprioBaumer com posições11.890ON/3.600PN e movimentos/invariância em30–31/12, ou nota anual explícita que detalhe quantidades/datas próprias. A data de entrega09/06/2026 não transforma o informe de dezembro em capital de junho.

- [Fonte primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&numSequencia=155939&numVersao=1&numProtocolo=001562DFP311220250100155939-70&descTipo=Demonstrações Financeiras Padronizadas&CodigoInstituicao=1): `docs/evidencias/etapa10/coverage/pdf/61374161000130_155939_v1.pdf`, 8388608 bytes, SHA-256 `54cc398e4ba796dfddf4af0a5078fb5a2924be5aac7bd4865a9fe99410cc4590`, páginas físicas 3, 13, 74.
- [Fonte primária](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1532411&numSequencia=1057117&numVersao=1): `docs/evidencias/etapa10/capital/sources/61374161000130_1057117_v1_cff897be8b5e.pdf`, 81710 bytes, SHA-256 `cff897be8b5e5c7a4d06f14894ee68fac5195aec58bcd869a9ed87fdc13c85da`, páginas físicas 1, 2.

## Tentativas e limites

`sources/*.json` preserva cada resposta/erro com URL, horário, bytes e hash. `native/*.json` contém o índice B3, a referência/versão selecionada e os XMLs/pacote obtidos. A DFP Energisa2019/91629 retornou respostas sem pacote válido nas duas rotas; não foi substituída por cópia secundária. O boletim Energisa984425 também não entregou PDF nas duas rotas. Essas falhas não sustentam invariância. A ITR PetroRecôncavo152784v1 foi obtida e vincula CNPJ/CVM/versão internamente; tem escopo exclusivo de capital e não altera o numerador anual.

Foram consultadas buscas na web para localizar fontes oficiais Energisa, PetroRecôncavo, Unifique, Döhler, Mundial e AZEV. Fontes secundárias foram usadas somente para descoberta; as decisões usam CVM/emissores preservados. A página pública B3 sobre funcionamento31/12 confirma ausência de pregão, mas não foi usada para excluir transferências de próprias. Nenhuma consulta vazia ou ausência de split emAPI foi promovida a prova.

## Entrega para integração

- `temporal_proposals.json`: eventos no formato do registrador central, quatro classes/trêsCNPJs.
- `research_updates.json`: dez notas específicas, sem remover histórico; seis prioridades originais eBaumer continuam pendentes.
- `physical_sources_manifest.json` e `pages/manifest.json`: bytes, SHA-256, localizador e PNG dos recortes usados.
- `verification.json`: simulações e assertivas executadas, sem modificar produção.
- Scripts exclusivos: `scripts/collect_capital_stage10.py`, `scripts/collect_capital_native_stage10.py`, `scripts/build_capital_stage10.py`.
