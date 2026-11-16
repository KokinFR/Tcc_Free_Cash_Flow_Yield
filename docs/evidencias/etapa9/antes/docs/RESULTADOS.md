# Ampliação da cobertura FCF Yield — etapa 8

Baseline confirmado: 478 FCFs válidos, 17 yields retrospectivos, 37 companhias retrospectivas com os quatro requisitos e 39 no último fechamento. As 20 pendentes retrospectivas estão contidas nas 39 últimas: **39 CNPJs únicos** na fila inicial.

Execuções antes: `current: 20261114T013733_4f361a0d`, `latest: 20261114T013800_17da6c6b`. Finais: `current: 20261115T012614_c081c348`, `latest: 20261115T012742_2ccf3310`. `current` significa retrospectivo na referência anual, não cotação atual nem backtest com disponibilidade da época.

| Cenário | Medida (universo consultável) | Antes | Depois |
| --- | --- | --- | --- |
| current | FCF anual válido | 478 | 503 |
| current | Identidade | 315 | 316 |
| current | Quantidades | 131 | 174 |
| current | Preços | 259 | 259 |
| current | Eventos | 20 | 75 |
| current | Vigência do capital | 131 | 174 |
| current | Companhias no escopo | 1219 | 1219 |
| current | FCF + identidade + quantidades + preços | 37 | 82 |
| current | Yields completos | 17 | 72 |
| current | Capitalizações completas | 19 | 74 |
| latest | FCF anual válido | 478 | 503 |
| latest | Identidade | 316 | 323 |
| latest | Quantidades | 129 | 174 |
| latest | Preços | 275 | 277 |
| latest | Eventos | 0 | 0 |
| latest | Vigência do capital | 0 | 0 |
| latest | Companhias no escopo | 1219 | 1219 |
| latest | FCF + identidade + quantidades + preços | 39 | 84 |
| latest | Yields completos | 0 | 0 |
| latest | Capitalizações completas | 0 | 0 |

As contagens entre elegíveis estão separadas na [comparação CSV](evidencias/etapa8/coverage_comparison.csv); o catálogo histórico permanece consultável. A fonte pode corroborar um fato conhecido sem ampliar a cobertura. Não se contam downloads como novas companhias resolvidas.

## Novos resultados completos

| Companhia / ativo | Referência / DFP | FCO BRL | CAPEX BRL | FCF BRL | Capitalização BRL | Yield % / memória |
| --- | --- | --- | --- | --- | --- | --- |
| CSU DIGITAL S.A. / CSUD3 | 2025-12-31 / 155277v1 | 132.593.000,00 | 81.597.000,00 | 50.996.000,00 | 700.860.072,80 | [7.276203](evidencias/etapa8/memorias/current_01896779000138.md) |
| PORTO SEGURO S.A. / PSSA3 | 2025-12-31 / 154597v1 | 1.368.371.000,00 | 542.567.000,00 | 825.804.000,00 | 30.967.810.426,08 | [2.666653](evidencias/etapa8/memorias/current_02149205000169.md) |
| TEGMA GESTAO LOGISTICA S.A. / TGMA3 | 2025-12-31 / 155185v1 | 243.240.000,00 | 83.735.000,00 | 159.505.000,00 | 2.439.038.296,95 | [6.539668](evidencias/etapa8/memorias/current_02351144000118.md) |
| LWSA S/A / LWSA3 | 2025-12-31 / 155030v1 | 347.654.000,00 | 122.855.000,00 | 224.799.000,00 | 2.344.839.666,40 | [9.586967](evidencias/etapa8/memorias/current_02351877000152.md) |
| RUMO S.A. / RAIL3 | 2025-12-31 / 155068v1 | 7.141.811.000,00 | 6.096.341.000,00 | 1.045.470.000,00 | 27.391.403.378,84 | [3.816781](evidencias/etapa8/memorias/current_02387241000160.md) |
| COGNA EDUCAÇÃO S.A. / COGN3 | 2025-12-31 / 155805v2 | 1.285.616.000,00 | 515.606.000,00 | 770.010.000,00 | 6.306.058.804,28 | [12.210638](evidencias/etapa8/memorias/current_02800026000140.md) |
| HYPERA S.A. / HYPE3 | 2025-12-31 / 155321v1 | 2.574.431.000,00 | 799.362.000,00 | 1.775.069.000,00 | 14.912.384.404,69 | [11.903321](evidencias/etapa8/memorias/current_02932074000191.md) |
| TPI - TRIUNFO PARTICIP. E INVEST. S.A. / TPIS3 | 2025-12-31 / 155158v1 | 351.168.000,00 | 118.716.000,00 | 232.452.000,00 | 232.932.605,54 | [99.793672](evidencias/etapa8/memorias/current_03014553000191.md) |
| LIGHT S.A. / LIGT3 | 2025-12-31 / 155559v1 | 375.542.000,00 | 1.409.501.000,00 | -1.033.959.000,00 | 1.762.186.689,63 | [-58.674771](evidencias/etapa8/memorias/current_03378521000175.md) |
| ENERGISA MATO GROSSO-DISTRIBUIDORA DE ENERGIA S/A / ENMT3, ENMT4 | 2025-12-31 / 155319v1 | 1.429.260.000,00 | 1.803.396.000,00 | -374.136.000,00 | 11.813.783.442,06 | [-3.166945](evidencias/etapa8/memorias/current_03467321000199.md) |
| ECORODOVIAS INFRAESTRUTURA E LOGÍSTICA S.A. / ECOR3 | 2025-12-31 / 155429v1 | 4.808.677.000,00 | 6.884.496.000,00 | -2.075.819.000,00 | 7.373.585.260,96 | [-28.152099](evidencias/etapa8/memorias/current_04149454000180.md) |
| BCO AMAZONIA S.A. / BAZA3 | 2025-12-31 / 156293v1 | 991.730.000,00 | 148.708.000,00 | 843.022.000,00 | 4.360.776.375,17 | [19.331925](evidencias/etapa8/memorias/current_04902979000144.md) |
| BCO ESTADO DO PARA S.A. / BPAR3 | 2025-12-31 / 155558v1 | 419.302.000,00 | 109.467.000,00 | 309.835.000,00 | 1.733.606.703,17 | [17.872277](evidencias/etapa8/memorias/current_04913711000108.md) |
| SER EDUCACIONAL S.A. / SEER3 | 2025-12-31 / 155688v1 | 381.118.000,00 | 92.083.000,00 | 289.035.000,00 | 1.253.175.696,40 | [23.064204](evidencias/etapa8/memorias/current_04986320000113.md) |
| ALLOS S.A. / ALOS3 | 2025-12-31 / 155236v1 | 1.726.228.000,00 | 514.218.000,00 | 1.212.010.000,00 | 14.161.759.147,53 | [8.558329](evidencias/etapa8/memorias/current_05878397000132.md) |
| LIVETECH DA BAHIA INDÚSTRIA E COMÉRCIO S.A. / WDCN3 | 2025-12-31 / 155859v1 | 143.790.000,00 | 82.744.000,00 | 61.046.000,00 | 166.903.654,95 | [36.575592](evidencias/etapa8/memorias/current_05917486000140.md) |
| REDE D'OR SÃO LUIZ S.A. / RDOR3 | 2025-12-31 / 154910v1 | 538.367.000,00 | 3.287.466.000,00 | -2.749.099.000,00 | 89.602.312.380,72 | [-3.068112](evidencias/etapa8/memorias/current_06047087000139.md) |
| SIMPAR S.A. / SIMH3 | 2025-12-31 / 155854v1 | -781.548.000,00 | 1.162.645.000,00 | -1.944.193.000,00 | 4.430.160.776,88 | [-43.885382](evidencias/etapa8/memorias/current_07415333000120.md) |
| SMARTFIT ESCOLA DE GINÁSTICA E DANÇA S.A. / SMFT3 | 2025-12-31 / 155246v1 | 2.092.680.000,00 | 16.208.000,00 | 2.076.472.000,00 | 13.915.860.818,84 | [14.921621](evidencias/etapa8/memorias/current_07594978000178.md) |
| DESKTOP S.A. / DESK3 | 2025-12-31 / 155444v1 | 392.678.000,00 | 373.904.000,00 | 18.774.000,00 | 1.981.641.863,42 | [0.947396](evidencias/etapa8/memorias/current_08170849000115.md) |
| RENOVA ENERGIA S.A. / RNEW3, RNEW4 | 2025-12-31 / 155951v1 | 30.496.000,00 | 106.010.000,00 | -75.514.000,00 | 347.609.173,02 | [-21.723823](evidencias/etapa8/memorias/current_08534605000174.md) |
| GPS PARTICIPAÇÕES E EMPREENDIMENTOS S.A. / GGPS3 | 2025-12-31 / 155121v1 | 786.118.000,00 | 261.823.000,00 | 524.295.000,00 | 12.120.161.146,20 | [4.325809](evidencias/etapa8/memorias/current_09229201000130.md) |
| ANIMA HOLDING S.A. / ANIM3 | 2025-12-31 / 155312v2 | 631.870.000,00 | 217.325.000,00 | 414.545.000,00 | 1.250.716.386,40 | [33.144605](evidencias/etapa8/memorias/current_09288252000132.md) |
| AFLUENTE TRANSMISSÃO DE ENERGIA ELÉTRICA S/A / AFLT3 | 2025-12-31 / 154731v1 | 47.094.000,00 | 110.000,00 | 46.984.000,00 | 452.948.135,17 | [10.372932](evidencias/etapa8/memorias/current_10338320000100.md) |
| D1000 VAREJO FARMA PARTICIPAÇÕES S.A. / DMVF3 | 2025-12-31 / 155683v2 | 165.212.000,00 | 92.445.000,00 | 72.767.000,00 | 349.159.614,63 | [20.840612](evidencias/etapa8/memorias/current_12108897000150.md) |
| MÉLIUZ S.A. / CASH3 | 2025-12-31 / 155473v1 | 40.682.000,00 | 360.159.000,00 | -319.477.000,00 | 441.567.971,40 | [-72.350583](evidencias/etapa8/memorias/current_14110585000107.md) |
| ARANDU INVESTIMENTOS S.A. / ARND3 | 2025-12-31 / 158493v1 | 38.349.000,00 | 708.000,00 | 37.641.000,00 | 130.944.081,92 | [28.745858](evidencias/etapa8/memorias/current_14127813000151.md) |
| AZZAS 2154 S.A. / AZZA3 | 2025-12-31 / 155271v1 | 1.074.977.000,00 | 383.747.000,00 | 691.230.000,00 | 5.080.443.586,71 | [13.605702](evidencias/etapa8/memorias/current_16590234000176.md) |
| HOSPITAL MATER DEI S.A. / MATD3 | 2025-12-31 / 155569v2 | 224.333.000,00 | 60.920.000,00 | 163.413.000,00 | 1.746.985.071,52 | [9.354001](evidencias/etapa8/memorias/current_16676520000159.md) |
| ENJOEI S.A. / ENJU3 | 2025-12-31 / 155646v1 | 23.165.000,00 | 22.809.000,00 | 356.000,00 | 219.369.245,39 | [0.162283](evidencias/etapa8/memorias/current_16922038000151.md) |
| MINASMAQUINAS S.A. / MMAQ3, MMAQ4 | 2025-12-31 / 155528v1 | -9.974.000,00 | 33.787.000,00 | -43.761.000,00 | 93.646.567,60 | [-46.729956](evidencias/etapa8/memorias/current_17161241000115.md) |
| ALLIED TECNOLOGIA S.A. / ALLD3 | 2025-12-31 / 155691v1 | 2.179.430.000,00 | 8.380.000,00 | 2.171.050.000,00 | 774.636.333,51 | [280.266998](evidencias/etapa8/memorias/current_20247322000147.md) |
| OUROFINO S.A. / OFSA3 | 2025-12-31 / 155090v1 | 99.914.000,00 | 47.317.000,00 | 52.597.000,00 | 1.236.654.938,00 | [4.253167](evidencias/etapa8/memorias/current_20258278000170.md) |
| MILLS LOCAÇÃO, SERVIÇOS E LOGÍSTICA S.A. / MILS3 | 2025-12-31 / 155467v1 | 305.942.000,00 | 52.359.000,00 | 253.583.000,00 | 3.173.459.254,00 | [7.990744](evidencias/etapa8/memorias/current_27093558000115.md) |
| VIVARA PARTICIPAÇÕES S.A. / VIVA3 | 2025-12-31 / 155474v1 | 468.874.311,00 | 80.443.288,00 | 388.431.023,00 | 7.813.787.491,92 | [4.971098](evidencias/etapa8/memorias/current_33839910000111.md) |
| TERRA SANTA PROPRIEDADES AGRÍCOLAS S.A. / LAND3 | 2025-12-31 / 155400v1 | 36.017.000,00 | 1.497.000,00 | 34.520.000,00 | 808.139.393,30 | [4.271540](evidencias/etapa8/memorias/current_40337136000106.md) |
| PROFARMA DISTRIB PROD FARMACEUTICOS S.A. / PFRM3 | 2025-12-31 / 155768v2 | 459.716.000,00 | 176.140.000,00 | 283.576.000,00 | 1.119.434.545,52 | [25.332075](evidencias/etapa8/memorias/current_45453214000151.md) |
| BIOMA EDUCAÇÃO S.A. / BIED3 | 2025-12-31 / 155970v1 | 57.270.000,00 | 12.301.000,00 | 44.969.000,00 | 109.196.105,16 | [41.181872](evidencias/etapa8/memorias/current_45987245000192.md) |
| MAGAZINE LUIZA S.A. / MGLU3 | 2025-12-31 / 155314v1 | 15.719.373.000,00 | 891.615.000,00 | 14.827.758.000,00 | 6.924.937.630,30 | [214.121178](evidencias/etapa8/memorias/current_47960950000121.md) |
| VULCABRAS S.A. / VULC3 | 2025-12-31 / 155033v1 | 541.593.000,00 | 241.397.000,00 | 300.196.000,00 | 6.268.289.927,78 | [4.789121](evidencias/etapa8/memorias/current_50926955000142.md) |
| JSL S.A. / JSLG3 | 2025-12-31 / 155651v1 | 1.210.204.000,00 | 143.189.000,00 | 1.067.015.000,00 | 1.726.580.871,05 | [61.799306](evidencias/etapa8/memorias/current_52548435000179.md) |
| BICICLETAS MONARK S.A. / BMKS3 | 2025-12-31 / 155759v1 | 59.374.000,00 | 148.000,00 | 59.226.000,00 | 176.897.750,00 | [33.480358](evidencias/etapa8/memorias/current_56992423000190.md) |
| MAHLE METAL LEVE S.A. / LEVE3 | 2025-12-31 / 155377v1 | 757.782.000,00 | 153.115.000,00 | 604.667.000,00 | 4.623.235.372,73 | [13.078871](evidencias/etapa8/memorias/current_60476884000187.md) |
| BCO BRADESCO S.A. / BBDC3, BBDC4 | 2025-12-31 / 155703v2 | -62.534.000.000,00 | 11.630.468.000,00 | -74.164.468.000,00 | 178.678.253.307,10 | [-41.507272](evidencias/etapa8/memorias/current_60746948000112.md) |
| FLEURY S.A. / FLRY3 | 2025-12-31 / 155089v1 | 2.133.775.000,00 | 506.070.000,00 | 1.627.705.000,00 | 8.175.232.065,00 | [19.910199](evidencias/etapa8/memorias/current_60840055000131.md) |
| CRUZEIRO DO SUL EDUCACIONAL S.A. / CSED3 | 2025-12-31 / 155694v1 | 851.605.000,00 | 118.705.000,00 | 732.900.000,00 | 2.267.454.596,96 | [32.322588](evidencias/etapa8/memorias/current_62984091000102.md) |
| CIA SANEAMENTO DO PARANA - SANEPAR / SAPR3, SAPR4 | 2025-12-31 / 154938v1 | 7.060.384.000,00 | 2.615.418.000,00 | 4.444.966.000,00 | 12.422.109.389,94 | [35.782699](evidencias/etapa8/memorias/current_76484013000145.md) |
| TUPY S.A. / TUPY3 | 2025-12-31 / 155493v1 | 915.137.000,00 | 447.934.000,00 | 467.203.000,00 | 1.610.945.616,24 | [29.001786](evidencias/etapa8/memorias/current_84683374000149.md) |
| FRASLE MOBILITY S.A. / FRAS3 | 2025-12-31 / 155265v1 | 1.530.042.000,00 | 190.491.000,00 | 1.339.551.000,00 | 6.697.642.341,86 | [20.000336](evidencias/etapa8/memorias/current_88610126000129.md) |
| UNICASA INDÚSTRIA DE MÓVEIS S.A. / UCAS3 | 2025-12-31 / 155736v1 | 26.734.000,00 | 37.677.000,00 | -10.943.000,00 | 93.181.771,03 | [-11.743713](evidencias/etapa8/memorias/current_90441460000148.md) |
| KEPLER WEBER S.A. / KEPL3 | 2025-12-31 / 154901v1 | 120.350.000,00 | 69.242.000,00 | 51.108.000,00 | 1.705.585.430,45 | [2.996508](evidencias/etapa8/memorias/current_91983056000169.md) |
| METALURGICA GERDAU S.A. / GOAU3, GOAU4 | 2025-12-31 / 154833v1 | 7.983.723.000,00 | 6.852.841.000,00 | 1.130.882.000,00 | 11.792.710.674,81 | [9.589670](evidencias/etapa8/memorias/current_92690783000109.md) |
| LOJAS RENNER S.A. / LREN3 | 2025-12-31 / 155117v2 | 2.801.957.000,00 | 799.970.000,00 | 2.001.987.000,00 | 13.210.579.805,86 | [15.154422](evidencias/etapa8/memorias/current_92754738000162.md) |
| LOJAS QUERO QUERO S.A. / LJQQ3 | 2025-12-31 / 155058v1 | 158.389.000,00 | 48.426.000,00 | 109.963.000,00 | 457.287.159,12 | [24.046816](evidencias/etapa8/memorias/current_96418264021802.md) |
| CAMIL ALIMENTOS S.A. / CAML3 | 2026-02-28 / 156875v1 | 491.236.000,00 | 463.433.000,00 | 27.803.000,00 | 2.346.570.115,19 | [1.184836](evidencias/etapa8/memorias/current_64904295000103.md) |

São 55 novas entradas, derivadas das execuções, sem meta codificada. FCF negativo permanece negativo. [Tabela CSV com datas e fontes](evidencias/etapa8/new_complete_yields.csv); [todas as memórias](MEMORIAS_REAIS.md).

## Correções e conciliações

O reconhecimento reutilizável distingue mútuos, aplicações e transações societárias explicitamente identificadas dos desembolsos operacionais. Misturas com equipamentos, direitos de concessão, imobilizado ou intangível permanecem ambíguas. Outros e Partes relacionadas não são excluídos por rotina. A revisão independente corrigiu uma proteção insuficiente para duas dessas misturas; o replay de 1.214 DFCs preserva 478 FCFs e acrescenta 24. A revisão específica ALLOS adiciona a aquisição de propriedades operacionais de shopping centers ao CAPEX de caixa, vinculada à DFP 155236 v1 / 6.02.02, sem usar CAPEX gerencial de outro escopo. [Pesquisa contábil](evidencias/etapa8/accounting/RESEARCH.md), [revisão independente](evidencias/etapa8/accounting/independent_code_review.md).

O adaptador primário agora lê DFP e ITR, seleciona o XML principal em pacotes com múltiplos XMLs e reconhece a composição em Unidade mesmo após capas/índice. PDFium corrige a leitura de identidade intercalada no PDF MDIA. XML/PDF precisam concordar em identidade, referência, unidade e seis contagens; uma fonte primária suficiente dispensa concordância universal com FRE. Agregado PN não é atribuído à subclasse PNA. Contagens em MIL com precisão perdida exigem nota exata; não há fator por magnitude. ITR entra exclusivamente como capital, sem fluxo trimestral/TTM. [Coleta e limites](evidencias/etapa8/capital/PRIMARY_CAPITAL_FINDINGS.md), [auditoria por companhia](evidencias/etapa8/capital/capital_coverage_audit.csv).

As revisões documentais separam aprovação, divulgação, ex e crédito. Cogna: o pregão 30/12 já era EX desde 26/12; não se inventa horário de crédito. Camil usa o exercício encerrado em 28/02/2026 e a ponte 27–28/02. Mater Dei tem compra própria em 30/12 refletida no fechamento. JSL tem operação divulgada em 30/12 com vigência em 01/01/2026, separada do corte. Tegma: a DMPL anual e a nota de capital comprovam que a capitalização de reservas não emitiu ações; o mensal próprio comprova 65.143 em tesouraria.

Tegma, Azzas, BAZA, GPS, Cruzeiro do Sul, Monark, Mahle e Unicasa têm julgamento de suficiência do instrumento anual completo explicitado, conciliando DMPL/DFC/notas e, quando pertinente, livro mensal próprio. A decisão não é teste genérico de igualdade de saldos, arredondamento monetário ou ausência de resposta da API. O alcance é limitado à classe, versão e intervalo documentados. [Decisões de alcance](evidencias/etapa8/events/scope_decisions_lote6.json), [eventos](evidencias/etapa8/events/RESEARCH.md), [lote complementar](evidencias/etapa8/accounting/EXTRA_EVENTS.md).

Foram retiradas quatro propostas novas antes do processamento: Coelce PNA confundia agregado PNA + PNB, Hercules PNA não comprovava subclasse, Rossi divergia em 6 ações e Blau apresentava conflito de escopo/data. Os fatos e fontes continuam arquivados, sem substituir os 260 fatos do baseline. O importador e os coletores impedem reentrada do mesmo fato econômico rejeitado, ainda que outro hash/ID/fonte seja usado. Revisão de conflito exige prova estruturada e hash verificável; texto livre não libera o bloqueio. Todas as validações ocorrem antes da gravação ativa para evitar aplicação parcial após erro. [Retiradas](evidencias/etapa8/capital/proposal_withdrawals_v2.json), [revisão do registro](evidencias/etapa8/events/REGISTRATION_REVIEW.md).

Identidades novas usam CNPJ/CVM e espécie/classe pelo ISIN oficial ACN, sem inferência de sufixo. Snapshot atual é limitado ao período documentado. WDCN3 tem eficácia explícita em 01/10/2025, diferente da divulgação em 18/09. CRTE mantém conflito entre espécie/ticker no FCA, e respostas de outro CNPJ não foram aplicadas. [Registro e diagnósticos](evidencias/etapa8/identity/registered.json), [comunicado CVM](evidencias/etapa8/identity/wdc_explicit_period_review.json).

## Datas de mercado e limitações do último fechamento

Data solicitada final `2026-11-15`; início da execução `2026-11-15T04:26:25.177819+00:00`; fim `2026-11-15T04:27:43.406680+00:00`. Pedido da coleta yfinance `2026-11-15`, realizada `2026-11-15T03:01:37.936924+00:00` a `2026-11-15T03:04:14.037541+00:00`. A data é resolvida pelo relógio da execução, sem corte fixo no código. Pregão e coleta são individuais e podem diferir, inclusive em papéis sem negócios recentes.

| Cenário | Pregão | Classes |
| --- | --- | --- |
| current | 2025-12-30 | 341 |
| current | 2026-02-27 | 1 |
| current | 2026-03-31 | 2 |
| current | 2026-06-30 | 1 |
| current | ausente | 75 |
| latest | 2026-11-12 | 207 |
| latest | 2026-11-13 | 164 |
| latest | ausente | 60 |

[Pedido, pregão, coleta, moeda e ajuste por classe](evidencias/etapa8/market_dates.csv). Um snapshot antigo preservado não é apresentado como coleta atual. Preços usam Close sem dividendos reinvestidos e reconstrução da base de splits com eventos posteriores observados; moeda BRL e compatibilidade de todas as classes continuam exigidas. Ausência de negociação e erro de transporte têm diagnósticos distintos. [Coleta yfinance](evidencias/etapa8/prices_lote2_retry/report.json); a tentativa inicial com Python fora do ambiente virtual falhou por dependência ausente e foi refeita no ambiente já instalado, sem alterar dados.

As posições ITR recentes são em geral de 30/09/2026. Sua publicação em novembro não torna essa a data da quantidade. Recolher as mesmas contagens comprova a fonte e não reconcilia automaticamente o período até o pregão de novembro. Faltam registros emitidas/tesouraria ou evento/ledger com eficácia nesse intervalo; API de eventos vazia, lastDate cadastral, aprovação de programa ou freefloat não bastam. Valores marketCap de fornecedores ficam como observações fora da capitalização reconstruída. As 37/39 candidatas anteriores e cada lacuna estão na coorte comparável abaixo.

A coleta complementar das duas capitalizações com FCF pendente terminou em `2026-11-15T03:12:17.123182+00:00`: `{'logical_queries': 191, 'network_queries': 2, 'attempts': 2, 'cache_hits': 189, 'succeeded': 165, 'failed': 26, 'not_attempted': 0}`. A série já coletada foi reutilizada em cache; não houve nova consulta para cada tela. Os preços de companhias ainda sem FCF válido podem continuar em snapshots anteriores, sempre identificados como tal.

## Leituras finais: precisão, classes e vigência

Os [pontos e pontes adicionais V3](evidencias/etapa8/accounting/capital_notes_extra_v3.md) recuperam quantidades nas notas em vez de multiplicar o quadro MIL. Frasle declara 280.335.091 emitidas e 3.000.000 próprias: 277.335.091 é a posição líquida, não emitidas. Renner tem cancelamento próprio de 52.991.847 em 08/12, anterior ao corte; uma nota de rodapé com mês divergente foi conciliada com o livro próprio e o texto principal. Tupy 2025 foi corroborada no próprio, sem usar o comparativo 2024 conflitante. Triunfo: 623.350 foi inicialmente retida por falta da ponte histórica desde 2019 e depois resolvida pelo próprio 990621 de dezembro de 2025; nenhuma lacuna 2019–2024 foi presumida inexistente.

WDC: o estatuto/ata de 17/12 comprova 63.461.463 ON; a proposta 63.461.000, derivada da representação em milhares, foi rejeitada antes de qualquer execução. O ponto permanece explicitamente intradiário em 17/12 às 16h; a ponte documental própria vai até 30/31, sem inventar uma posição no fechamento de 31/12. A capitalização de reservas não emite ações, independentemente da eficácia monetária. [Prova de precisão](evidencias/etapa8/capital/wdc_precision_corrected_proposal.json), [ponte](evidencias/etapa8/capital/wdc_bridge_proposal.json).

MGLU: o FCA bruto classifica PN/PNA. A anual e o próprio identificam ON; a revisão preserva o cadastro original e corrige apenas o registro/versão/período comprovados. O aviso 985391 separa cum 29/12, EX 30/12 e crédito em 05/01/2026. O preço de 30/12 é EX e é compatível com a base pós-bônus anual; não se antecipa crédito para 30/12 nem se trata a compatibilidade econômica como invariância legal presumida. O yfinance também localiza o fator 1,05 em 30/12. A correção atual tem prova B3 separada de 13–15/11/2026. A rota de importação exige arquivo/hash/URL da própria revisão, sem aproveitar a fonte de outra do lote. [Revisão histórica](evidencias/etapa8/identity/mglu_historical_class_review.json), [verificação por fonte](evidencias/etapa8/identity/per_review_source_verification.json).

Porto: o próprio data as últimas compras em 19/12 e reconcilia 5.602.651 + 623.400 = 6.226.051. Ecorodovias: o aumento de 25.200 MIL da DMPL pertence aos não controladores; capital da emissora e tesouraria permanecem separados, com próprio de 712.998 sem operações em dezembro. Minas: 19.997 ON + 16.727 PN são unidades, não milhares; as linhas NÃO HOUVE/quantidade 0 do próprio foram lidas com seus saldos, apesar do checkbox de operações assinalado. [Últimas leituras documentadas](evidencias/etapa8/final_review/last_documented_proposals.json), [livros próprios e novo conflito](evidencias/etapa8/final_review/last_ledger_proposals.json).

## Pendências concretas

[Coorte original, inclusive resolvidas](evidencias/etapa8/original_candidates_after.csv); [todas as pendências por CNPJ/cenário, com classes, intervalos, fontes e informação faltante](evidencias/etapa8/pending_by_company.csv); [fila deduplicada atualizada](evidencias/etapa8/queue_final.csv). A causa principal conta cada companhia uma vez por cenário; a mesma companhia pode ter outros requisitos dependentes no diagnóstico integral.

| Causa principal entre elegíveis | Retrospectivo | Último fechamento |
| --- | --- | --- |
| Documento e demonstração anual | 2 | 2 |
| FCO e CAPEX anuais | 176 | 176 |
| Quantidades, classes e escala | 36 | 43 |
| Preços compatíveis | 13 | 14 |
| Eventos no intervalo efetivo | 10 | 84 |
| Indicador completo | 72 | 0 |

B3: tesouraria anual de 231.938.708 ON versus mensal próprio de 231.938.709; a diferença de uma ação não é tolerada. Technos: anual 18.588 versus mensal 3.628; a diferença 14.960 coincide com plano de 08/01, mas vigência em 31/12 não comprovada. Dimed: anual 1.692.866 versus mensal próprio retificado 3.214.734, exigindo conciliação das entregas e da revisão. Equatorial: anual 895.716 versus mensal 779.023; retificação do aviso de JCP confirma mudança de base, sem datar suficientemente a operação própria. Gerdau S.A.: entrega de 41.945 PN em 31/12 e diferença residual de uma ação entre mensal/DFP impedem transportar a tesouraria a 30/12; não confundir GGBR com Metalúrgica Gerdau/GOAU.

Blau: quadro 230.984.962 emitidas versus nota 233.212.121; próprias anuais 2.227.160 versus dezembro 1.713.200. Bonificação aprovada em 29/12 tem registro em 05/01/2026, EX em 06/01 e crédito em 08/01; não se usa capital pós-bônus com preço de 30/12 COM. Rossi: 20.272.198 no quadro versus 20.272.204 na nota. Coelce: PN 32.899.995 = PNA 31.210.514 + PNB 1.689.481; os três pontos corretos foram registrados, mas falta comprovar ativo/preço histórico de PNB, sem distribuição proporcional. Hercules: 338.801 preferenciais sem comprovação de classe A. Vale conserva suas exigências documentais.

BB: 22.370.399 próprias na posição anual versus 22.370.417 no próprio 990546 v1, p. 2; diferença 18, preservada como conflito, sem precedência de override. Gafisa: 1.646 na anual IPE 1026212 v2 versus 1.642 no próprio 990214 v1; diferença 4. Bradespar: próprio 1.000 ON + 18.382 PN versus quadro MIL 0/0, sem promoção de zero ou escolha arbitrária. São contraprovas documentais, não falhas de coleta. [Últimas fontes próprias](evidencias/etapa8/final_review/remaining_ledgers/manifest.json), [contraprova BB](evidencias/etapa8/final_review/bb_counterevidence_v2.json), [pesquisa multiclasse](evidencias/etapa8/events/multiclass/findings.json).

REDE: a anual reconhece 457.880.865 novas ON e total 2.568.204.239; a preferência de 22/12 a 21/01 e o aviso de 30/01/2026 não delimitam quanto já estava emitido/integralizado no pregão 30/12. AZEV: a ata de 14/11 coincide com o total anual, mas usa foram emitidas/serão emitidas para 1 ON + 2 PN; falta confirmação de eficácia/crédito antes do pregão. Energisa: o informe individual encontrado cobre outras pessoas jurídicas e suas próprias classes, não as units próprias da emissora. PetroRecôncavo tem recompras/entregas anuais sem datas suficientes para 30–31; o relatório de administradores não substitui o da própria companhia. AZTE/Lupatech também precisam da vigência dos movimentos, não de histórico genérico de períodos alheios. [Estados de pesquisa atualizados, com histórico preservado](evidencias/etapa8/final_review/research_status_update.json).

Localiza tem PN/RENT4 e evento de dezembro a conciliar; Embraer possui ação ordinária especial; OranjeBTC tem PNA/PNB não negociadas e 40 PNB do fundador; TFCO PN tem direitos econômicos diferentes da ON. Nenhuma classe adicional foi omitida ou precificada pelo ticker de outra. Os pontos físicos extraídos continuam consultáveis, mesmo quando falta uma identidade histórica para usá-los: [todos os fatos de capital](evidencias/etapa8/capital_positions_after.csv), [posições novas e impedimentos](evidencias/etapa8/capital/new_identity_points_proposals_v2.json).

As duas companhias com capitalização retrospectiva completa e sem yield são **TIM e São Martinho**. Na TIM, falta a abertura de 6.02.04 — Outros, 35.095 MIL. Em São Martinho, faltam caixa operacional de plantio/tratos em 6.02.03 e decomposição de 6.02.09 — Nova Egito; adição patrimonial não prova desembolso. A devolução de capital em 6.02.08 já foi resolvida. Esses são requisitos financeiros/documentais legítimos, distintos dos erros de parser/associação corrigidos. [Pesquisa contábil e limitações primárias](evidencias/etapa8/accounting/RESEARCH.md).

## Preservação e verificação

Dos 17 yields completos anteriores, 17 permanecem idênticos em documento, FCO, CAPEX, FCF, classes, quantidades, preços, capitalização e yield. Qualquer diferença consta explicitamente em [comparação por componentes](evidencias/etapa8/previous_yield_comparison.csv), sem fixar o número de resultados no processamento. [Todas as alterações financeiras](evidencias/etapa8/changes.json).

Todos os arquivos das execuções baseline e os dois originais têm SHA-256 conferido; os 260 fatos de capital anteriores permanecem. [Integridade](evidencias/etapa8/artifacts_checked.json), [verificação numérica e de fontes](evidencias/etapa8/financial_verification.json), [identificação dos lotes](evidencias/etapa8/comparison.json), [validação](VALIDACAO.md). As execuções intermediárias não foram apagadas.
