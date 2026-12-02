# Auditoria documental final dos oito casos financeiros

Data: 17/11/2026. Escopo: leitura de dados, memórias, documentos e fontes; nenhum código, configuração, evidência anterior ou número foi alterado. Este é o único arquivo criado por esta pesquisa. A pesquisa foi delegada como agente de fundo conforme a skill `research`.

## Resultado e limites

Os yields retrospectivos extremos de Allied e Magazine Luiza são reproduzíveis com os valores que as próprias DFPs publicam: não foi comprovado erro de fator mil, de sinal do CAPEX ou de associação de classe no cálculo retrospectivo desses dois casos. A DFC integral das mesmas DFPs mostra pagamentos expressivos de fornecedores-convênio em financiamento, fora do FCO 6.01. A existência, natureza e apresentação desses acordos estão documentadas, inclusive nas notas explicativas. Isso é uma limitação econômica material de comparabilidade da proxy; não constitui prova de que o indicador seja caixa distribuível, recorrente ou equivalente a FCFE/FCFF, nem prova de que o risco sacado seja a causa exclusiva do yield. O FCO gerencial não foi usado para substituir o numerador publicado.

Nenhum bug novo foi comprovado nesta leitura. O conflito cadastral histórico MGLU ON versus FCA PN/PNA já possui correção documental delimitada a 30–31/12/2025, utilizada pelo run retrospectivo. O cenário `latest` preserva a pendência de identidade fora desse intervalo. Teste aprovado e hash coincidente provam reprodução/integridade, não certificação econômica.

## Runs efetivamente auditados

- `data/latest_current.json` aponta `20261117T145319_76eb3201`: `scenario=current`, `valuation_mode=retrospective`, `as_of=2026-11-17`.
- `data/latest_latest.json` aponta `20261117T145359_7f76ae6e`: `scenario=latest`, `valuation_mode=latest`, `as_of=2026-11-17`.
- As memórias consultadas são os objetos das oito companhias em `data/runs/<id>/results.json`, acompanhados de `selected_documents.csv`, `accounting_reviews.json`, `statement_reviews.json` e `market_bundle.json` do run. Os nomes dos ponteiros não significam que o FCO seja de 2026: os oito numeradores são do exercício anual 01/01/2025–31/12/2025, sem anualização.
- Em `latest`, os oito casos estão pendentes, todos com `market_cap=null` e `yield_percent=null`. Permanecem os FCFs disponíveis; o valor parcial de uma classe não foi promovido a denominador completo.

## Quadro financeiro preservado

Valores em BRL, sem arredondar milhares para milhões. `Provisório` é cálculo aritmético bloqueado e não entra como FCF validado/ranking. Fonte: objetos `document`, `statement`, `flow`, `market`, `issues` e `yield_percent` dos dois `results.json` acima.

| Caso / CNPJ | DFP, versão, recebimento | DFC | FCO | CAPEX selecionado | FCF publicado na memória | Situação retrospectiva |
|---|---|---|---:|---:|---:|---|
| Petrobras / 33000167000101 | 155122 v1; 05/03/2026 | MI consolidada | 200.333.000.000 | 108.714.000.000 | 91.619.000.000 | calculado; 22,332227144739296% |
| WEG / 84429695000111 | 154872 v1; 25/02/2026 | MI consolidada | 6.451.033.000 | 2.691.321.000 | 3.759.712.000 | calculado; 1,8472228534677826% |
| TIM / 02421421000111 | 154688 v1; 10/02/2026 | MI individual, revisão documental | 13.440.069.000 | 4.541.495.000 | nulo; provisório 8.898.574.000 | pendente: `6.02.04` |
| Vale / 33592510000154 | 155313 **v2**; 12/03/2026 | MI consolidada | 48.765.000.000 | 33.390.000.000 | nulo; provisório 15.375.000.000 | pendente: `6.02.10` e golden shares sem preço |
| Magazine Luiza / 47960950000121 | 155314 v1; 12/03/2026 | MI consolidada | 15.719.373.000 | 891.615.000 | 14.827.758.000 | calculado; 214,12117757006484% |
| Allied / 20247322000147 | 155691 v1; 25/03/2026 | MI consolidada | 2.179.430.000 | 8.380.000 | 2.171.050.000 | calculado; 280,2669983409483% |
| Unifique / 02255187000108 | 155459 v1; 18/03/2026 | MI consolidada | 553.791.000 | 352.751.000 | 201.040.000 | calculado; 10,413538947329783% |
| Suzano / 16404287000155 | 154674 v1; 10/02/2026 | MI consolidada | 18.152.175.000 | 12.574.801.000 | nulo; provisório 5.577.374.000 | pendente: `6.02.07` e eventos |

O arquivo primário comum é [DFP CVM 2025](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_2025.zip), snapshot local `data/raw/snapshots/a0aaf1ed8be9f7a644d1ec7eb6c17f2d0860f40416c0e3151c2c690329eeb343.zip`. O CSV `dfp_cia_aberta_DFC_MI_con_2025.csv` foi lido diretamente do ZIP, filtrado por CNPJ, referência, versão e exercício corrente. Os sete FCOs consolidados reconciliam com as memórias. TIM apresenta zero nesse quadro e exige o tratamento individual documentado abaixo; zero consolidado não é FCO econômico zero da TIM.

## Denominadores retrospectivos e classes

Quantidade líquida é emitidas menos tesouraria, em unidades de ações, não free float. Todos os preços abaixo são do pregão selecionado 30/12/2025; as posições anuais são de 31/12/2025. Preços de provedor são reproduções do snapshot do run, sem certificação independente do COTAHIST nesta pesquisa.

| Classe | Emitidas | Tesouraria | Líquidas | Preço usado, BRL | Valor da classe, BRL |
|---|---:|---:|---:|---:|---:|
| Petrobras ON PETR3 | 7.442.231.382 | 0 | 7.442.231.382 | 32,57 | 242.393.476.111,74 |
| Petrobras PN PETR4 | 5.446.501.379 | 0 | 5.446.501.379 | 30,82 | 167.861.172.500,78 |
| WEG ON WEGE3 | 4.197.317.998 | 1.622.025 | 4.195.695.973 | 48,51 | 203.533.211.650,23 |
| TIM ON TIMS3 | 2.392.125.889 | 3.457.567 | 2.388.668.322 | 21,34 | 50.974.181.991,48 |
| Vale ON VALE3 | 4.539.007.568 | 270.227.427 | 4.268.780.141 | 71,96 | 307.181.418.946,36, parcial |
| Vale PNE_GOLDEN | 12 | 0 | 12 | ausente | ausente; denominador bloqueado |
| MGLU ON MGLU3 | 775.945.010 | 1.343.449 | 774.601.561 | 8,9399995803833 | 6.924.937.630,3042491583313 |
| Allied ON ALLD3 | 94.930.925 | 0 | 94.930.925 | 8,15999984741211 | 774.636.333,51469045850175 |
| Unifique ON FIQE3 | 399.086.646 | 9.860.102 | 389.226.544 | 4,960000038146973 | 1.930.563.673,087814464851312 |
| Suzano ON SUZB3 | 1.264.117.615 | 28.208.827 | 1.235.908.788 | 51,45000076293945 | 63.587.508.085,52357, parcial |

Petrobras soma as duas espécies: valor de mercado R$410.254.648.612,52. As casas decimais de MGLU, ALLD, FIQE e SUZB vêm do provedor; mantê-las aqui explica a reprodução exata do run. Elas não demonstram cotação economicamente significativa abaixo de centavo. MGLU tem confirmação primária de preço anual R$8,94 na nota 25(c), física 59 do IPE descrito abaixo; usar R$8,94 exato resultaria em diferença ínfima de precisão, não eliminaria o yield extremo. Não foi realizada alteração.

## Allied: DFP integral e fornecedores-convênio

Fonte estrita: [DFP CVM 155691 v1](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&numSequencia=155691&numVersao=1&numProtocolo=025330DFP311220250100155691-76&descTipo=Demonstra%C3%A7%C3%B5es%20Financeiras%20Padronizadas&CodigoInstituicao=1). Pacote local original `../Test/docs/evidencias/etapa8/capital/annual/dfp_20247322000147_155691_v1.zip`, SHA256 `6e31ec87144f6d88c45d0405b9e7a0a2188c5bda67bf93ab3cc5f528878d711a`. PDF interno `155691_025330_14112026230445.pdf`, 105 páginas físicas, SHA256 `b98ffd8343fc57325eed8b7611debac95780590babd593094cf00551004192db`. XML e cabeçalhos identificam companhia, referência e versão; nome de arquivo contendo data de download não é período contábil. A leitura foi feita diretamente no pacote sem extração/gravação.

1. **Confirmado, física 22:** DFC consolidada, Reais Mil, exercício 01/01/2025–31/12/2025. `6.01=2.179.430`; `6.01.01=559.066`; `6.01.02=1.628.059`, incluindo `6.01.02.06 Fornecedores=1.685.658`; física 23 completa `6.01.03=-7.695`. A soma `559.066+1.628.059-7.695=2.179.430` fecha.
2. **Confirmado, física 23:** `6.02.01=-8.380 MIL` de aquisição de imobilizado/intangível; `6.02.02=+9.581 MIL` de baixas; total investimento `6.02=+1.201 MIL`. O CAPEX do projeto é o desembolso de 8.380 MIL; nem o total positivo de investimento nem a receita de baixa o substituem. `2.179.430-8.380=2.171.050 MIL` reproduz o numerador.
3. **Confirmado, física 23:** financiamento `6.03=-2.224.856 MIL`, contendo fornecedores-convênio `6.03.16=-1.666.251 MIL`, arrendamentos `6.03.06=-34.779 MIL`, juros `-56.815 MIL`, capital `-176.388 MIL` e proventos `-182.180 MIL`. Câmbio `6.04=-7.865 MIL`; `2.179.430+1.201-2.224.856-7.865=-52.090 MIL`, reconciliando caixa inicial 427.961 e final 375.871. A DFC das notas, físicas 59–60, corrobora os valores.
4. **Confirmado, nota 13, física 81:** convênios com bancos antecipam recebíveis e prorrogam vencimentos; a administração descreve substância financeira, alteração de vencimentos e juros. O quadro informa taxa 1,01% a.a. e prazo médio de 27 dias, apesar de rotular o saldo como “sem custo financeiro”; o texto afirma que a maioria dos juros é reembolsada pelo fornecedor. Não apagar essa nuance da fonte. A movimentação em MIL fecha `240.072+1.425.040-1.666.251+1.513=374`. O principal pago é exatamente o montante em financiamento da DFC.
5. **Confirmado, relatório da administração, física 43:** a própria companhia apresenta DFC gerencial ajustada, informa que difere da DFC contábil e explica reclassificação gerencial de parte das operações sem custo para operacional, mantendo operações com custo em financiamento. FCO gerencial anual divulgado é R$514,7 milhões, não R$2.179,430 milhões. Não são definições intercambiáveis. A subtração meramente algébrica `2.179.430-1.666.251=513.179 MIL` é próxima, mas não igual; portanto não foi usada como reconciliação completa nem como novo FCF.
6. **Confirmado, física 87, nota 18(a):** 94.058.972 ações iniciais mais emissões de 2025 fecham 94.930.925 ON, todas ordinárias; última emissão indicada em 03/12/2025. A composição física 2 expressa 94.931 **mil**, arredondados. O run usa a quantidade exata da nota, não 94.931 ações nem uma escala inferida por tamanho. A composição informa tesouraria zero; essa prova é preservada junto à DMPL e à revisão de capital, não convertida automaticamente de um zero arredondado em outro documento.

**Conclusão restrita:** o yield de 280,2669983409483% é a razão definida pelo projeto com FCO contábil e denominador preservado. Há evidência primária de fluxos relevantes de fornecedores-convênio fora do numerador; o número não autoriza interpretar retorno recorrente ou distribuível de 280%. A confirmação independente da cotação de R$8,16 em fonte de bolsa não foi repetida aqui; o preço efetivamente usado e seus parâmetros estão em `market.classes[0].price_evidence`, origem [Yahoo ALLD3](https://finance.yahoo.com/quote/ALLD3.SA/history/), `auto_adjust=false`, `back_adjust=false`, fator de split posterior 1.

## Magazine Luiza: DFP integral, classe e financiamento de fornecedores

Fonte estrita: [DFP CVM 155314 v1](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=155314). Pacote local `../Test/docs/evidencias/etapa8/capital/annual/dfp_47960950000121_155314_v1.zip`, SHA256 `8a073ad7a490489c4c4ae5b80f51cc25e019091d053e5482acb5940f8da742e5`. PDF interno `155314_022470_14112026230608.pdf`, 64 páginas físicas, SHA256 `f0549e288baa12ed1b17b20efc2a0b66a92065a5497878abf8de079d1607f90e`. As páginas 22–23 conferidas são da DFP selecionada, não de outro exercício.

Complemento primário distinto, identificado como tal: [IPE 1014511 v1, demonstrações anuais completas de 31/12/2025](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1489805&numSequencia=1014511&numVersao=1), local `../Test/docs/evidencias/etapa8/accounting/capital_notes/ipe/47960950000121_ipev1.pdf`, 118 páginas, SHA256 `31a04340bb07b6537c81d86f77e899df3417f24e37cddb9e1826b8ce931673ed`. O manifesto `../Test/docs/evidencias/etapa8/capital/annual_pdf/meta_47960950000121_155314.json` preserva categoria, referência, entrega, versão e ligação dos documentos. Não se afirma que ID IPE e ID DFP são o mesmo documento: os valores de DFC foram reconciliados em ambos.

1. **Confirmado, DFP física 22:** FCO `6.01=15.719.373 MIL`; caixa gerado `2.596.902 MIL`; variações em ativos/passivos `13.057.027 MIL`, incluindo fornecedores `14.685.986 MIL`. Física 23 adiciona `Outros=65.444 MIL` (IR/CS pagos -26.506 e dividendos recebidos +91.950). `2.596.902+13.057.027+65.444=15.719.373 MIL` fecha.
2. **Confirmado, DFP física 23:** imobilizado `6.02.01=-330.687 MIL`; intangível `6.02.02=-560.928 MIL`; CAPEX `891.615 MIL`; aquisição de controlada -16.451 e aporte -92.750 ficam fora do CAPEX operacional adotado. FCI total -1.000.816 MIL não é CAPEX. FCF da proxy `15.719.373-891.615=14.827.758 MIL`.
3. **Confirmado, mesma página:** financiamento `6.03=-14.969.917 MIL`, incluindo `6.03.05 Pagamento de fornecedores - convênio=-13.469.289 MIL`; juros de dívida -783.632 MIL; principal de arrendamento -460.642 MIL; juros de arrendamento -343.404 MIL. `15.719.373-1.000.816-14.969.917=-251.360 MIL`, fechando caixa inicial 1.827.197 e final 1.575.837. Não há necessidade de fabricar fluxo ou mexer em escala para fechar a DFC. IPE física 16 corrobora a DFC integral.
4. **Confirmado, IPE física 51, nota 19:** fornecedores-convênio são descritos expressamente como risco sacado; bancos antecipam títulos e passam a credores. Saldo consolidado 2025: 2.984.111 MIL de convênio e 372.277 MIL de importação, total 3.356.388 MIL (3.100.213 MIL em 2024). A fonte distingue liquidação na mesma data originalmente acordada e extensão de prazo no Kabum. Não confundir variação de estoque de passivo de 256.175 MIL com o pagamento bruto anual de 13.469.289 MIL.
5. **Confirmado, IPE física 100:** FCO gerencial 2025 de 2.655,1 milhões e FCI -1.000,8 milhões. A nota da tabela identifica mudanças de conceito de caixa/TVM, recebíveis de cartão e fornecedores-convênio. A simples subtração `15.719.373-13.469.289=2.250.084 MIL` **não** reconcilia integralmente a métrica gerencial. Ela apenas dimensiona um fluxo apresentado fora do FCO; não mede efeito causal isolado, nem fundamenta substituir o numerador.
6. **Confirmado, IPE físicas 58–59, nota 25:** 442.591.064 controladores + 332.010.497 em circulação + 1.343.449 em tesouraria = 775.945.010 ações, todas ON. A quantidade líquida para capitalização é 774.601.561, incluindo controladores; usar somente 332.010.497 de free float seria outra métrica. A nota 25(c) identifica MGLU3 e informa R$8,94 no fim de 2025.
7. **Confirmado, aviso [IPE 985391 v1](https://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?Tela=99&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1460685&numSequencia=985391&numVersao=1), físicas 1–2:** 36.949.762 novas ON, bonificação de 5%; data de corte 29/12/2025, negociação ex em 30/12/2025, crédito em 05/01/2026. Fonte local `../Test/docs/evidencias/etapa8/accounting/capital_notes/mglu_bonus/47960950000121_985391_v1.pdf`, SHA256 `deff718904db5e9b3d514b615e7b8fa5b7805d72b60c08519e31069fb439435a`. Isso sustenta a compatibilidade da posição pós-bonificação com o preço ex selecionado, sem deduzir espécie pelo sufixo do ticker e sem transportar a prova até novembro de 2026.

**Conclusão restrita:** o yield de 214,12117757006484% reproduz a proxy. A apresentação de pagamentos de fornecedores-convênio em financiamento é documentada e material; a hipótese de simples erro de fator mil ou de PN usada como ON no run retrospectivo não se confirmou. O preço provém de [Yahoo MGLU3](https://finance.yahoo.com/quote/MGLU3.SA/history/), com corroboração primária R$8,94; a divergência de classe FCA versus nota anual permanece preservada no histórico da revisão, não foi apagada.

## Os demais seis casos

### Petrobras

`6.01=200.333.000 MIL`; aquisição de imobilizado/intangível `6.02.01=-108.714.000 MIL`, produzindo 91.619.000 MIL. FCI total é -86.114.000 MIL e contém aplicações financeiras, desinvestimentos, dividendos e compensações; não deve substituir a linha de CAPEX. A soma por espécies e preços documentados está no quadro acima. Fonte primária: [DFP 155122 v1](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=155122), linhas preservadas em `../Test/docs/evidencias/etapa6/external_inputs/33000167000101_155122_dfc.csv`, além do snapshot CVM comum. Documentos de composição/preço estão em `../Test/docs/evidencias/petrobras_composicao.html`, `petrobras_precos_2025.html` e `petrobras_capital_historico.xlsx`; não se usou somente PETR4 como representação de todas as ações. Limite: mesmo com cálculo consistente, arrendamentos/financiamentos e capital de giro exigem cuidado para interpretação de caixa disponível.

### WEG

FCO 6.451.033 MIL; `6.02.02 Imobilizado=-2.563.450 MIL` mais `6.02.03 Intangível=-127.871 MIL`, CAPEX 2.691.321 MIL, FCF 3.759.712 MIL. FCI total -2.910.810 MIL não é a soma operacional selecionada. Fontes: [DFP 154872 v1](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=154872), snapshot CVM e `../Test/docs/evidencias/etapa2/weg_dfp2025_ri.pdf`/`.pdf.txt`, `weg_df2025_notas_ri.pdf`, recorte `../Test/docs/evidencias/etapa6/external_inputs/84429695000111_154872_dfc.csv`. A tesouraria atual usada no cenário `latest` é outra posição (1.488.307 em 30/09/2026 versus 1.622.025 anual); isto não comprova invariância até 13/11/2026. O diagnóstico de arrendamento sem rubrica correspondente permanece ausente, não zero.

### TIM

O run usa `DFC_MI_ind`, por revisão vinculada a 154688 v1: consolidado e BPA consolidado são integralmente zerados, individual reconcilia com a DF anual. Fonte primária [DF 2025 TIM](https://api.mziq.com/mzfilemanager/v2/d/4c4aa51f-1235-4aa1-8b83-adc92e8dacc3/197553f9-c229-4f09-b201-bcf48f2026d6?origin=2), local `../Test/docs/evidencias/etapa6/historical/tim_annual.pdf` (ou `docs/evidencias/etapa6/historical/tim_annual.pdf`), físicas 14–15 DFC, 30/51–52 estrutura societária, 110 evento subsequente; revisão em `statement_reviews.json` do run. O fundamento é I-Systems coligada a 49%, Cozani incorporada e V8.Tech concluída em janeiro/2026, não uma regra automática de substituir consolidado zero.

FCO 13.440.069 MIL, adições de caixa a imobilizado/intangível -4.541.495 MIL. `6.02.04 Outros=+35.095 MIL` continua ambíguo: sinal positivo isolado não prova natureza, não libera FCF de 8.898.574 MIL. Títulos, aporte ao fundo Upload 5G -84.984 MIL e acordo com C6 +520.000 MIL não viraram CAPEX. O numerador gerencial FCOL e pagamentos de leasing não foram incorporados à proxy. A DF física 110 separa adições sem caixa; usar o pagamento da DFC evita misturá-las com CAPEX. `../Test/docs/PESQUISA_TIM_ETAPA2.md` oferece os localizadores documentais, mas a proposta antiga de excluir “Outros” por sinal não prevalece sobre a pendência efetiva do run.

### Vale

A identidade efetiva é DFP **155313 v2**, não v1. FCO 48.765.000 MIL, adições ao imobilizado -33.390.000 MIL; `6.02.10 Outras atividades de investimentos=-605.000 MIL` bloqueia FCF. Pagamentos Samarco -12.726.000 MIL não foram automaticamente tratados como CAPEX. Fonte: [DFP 155313](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=155313), versão provada no catálogo/snapshot CVM; `../Test/docs/evidencias/etapa6_zero/external_inputs/33592510000154_155313_dfc.csv`. A DF RI `../Test/docs/evidencias/etapa2/vale_df2025_brgaap_ri.pdf` é apoio: não se presume sua identidade com a reapresentação v2 sem confrontação documental.

As 12 ações preferenciais especiais são mantidas como classe distinta, sem ticker/preço negociado comprovado; não lhes foi atribuído VALE3 nem preço zero para fechar denominador. Fontes complementares `../Test/docs/evidencias/etapa3/fontes/vale_golden_remuneracao.pdf`, `../Test/docs/evidencias/etapa2/vale_composicao_20251230.pdf` e respectivas memórias; o valor das ON é parcial. FCF provisório e “yield de diagnóstico” não certificam indicador completo.

### Unifique

Fonte primária [DFP 155459 v1](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&numSequencia=155459&numVersao=1&numProtocolo=026050DFP311220250100155459-78&descTipo=Demonstra%C3%A7%C3%B5es%20Financeiras%20Padronizadas&CodigoInstituicao=1), local `docs/evidencias/etapa9/coverage/pdf/02255187000108_155459_v1.pdf`, SHA256 `79618157cb01da597fe4938c5a6337246566ebf0edbf30b9f2a596ce3f9177e8`. Foram relidas físicas 24, 50 e 127–128, além do dossiê/revisão `docs/evidencias/etapa9/coverage/unifique_component_{dossier,verification,review}.json`.

O CAPEX não inclui cegamente o total de `6.02.01=-178.498 MIL`: a nota 19, física 127, fecha principal 143.929 + juros 34.569 = total pago 178.498 MIL. Carteiras/ativos operacionais identificados: Conexão Serra 133, 3SNET 10.566 e SerraNet 2.219, total 12.918 MIL; os restantes 131.011 de principal societário e 34.569 de juros são excluídos dessa medida. Páginas 50/128 distinguem compra de ativos/carteira e operação sem transferência de controle da compra de participações. CAPEX `287.882+51.951+12.918=352.751 MIL`; FCF `553.791-352.751=201.040 MIL`. O valor nominal do contrato não substitui o caixa pago anual; não há dupla soma do pai com componentes. A validação documental é circunscrita a esse agregado e exercício, não regra para qualquer carteira.

### Suzano

Fonte primária [DFP 154674 v1](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&numSequencia=154674&numVersao=1&numProtocolo=013986DFP311220250100154674-71&descTipo=Demonstra%C3%A7%C3%B5es%20Financeiras%20Padronizadas&CodigoInstituicao=1), local `docs/evidencias/etapa10/coverage/pdf/16404287000155_154674_v1.pdf`, SHA256 `deaef73629c318997660e352fceaa9e7dba1771394f99dcf675989bb1ec478b0`. Relidas físicas 27, 138, 148–149; revisão delimitada em `docs/evidencias/estabilizacao/suzano_partial_registered.json`.

O CAPEX parcial selecionado é `4.578.826+82.492+7.913.483=12.574.801 MIL`, incluindo a formação florestal de longo prazo declarada como caixa em `6.02.03`. Nota 13 física 148 separa adições de exaustão, valor justo, alienação e aquisição de controladas; não se usou ganho de valor justo como saída de caixa. `6.02.07=-300.040 MIL`, adiantamento/recebimento de madeira em fomento/parcerias, permanece ambíguo: nota 10 física 138 descreve adiantamentos liquidados em madeira, oferta de compra e possibilidade de quitação por terceiros. A descrição não decompõe todo o fluxo em aquisição de longo prazo versus objeto mercantil/retornos. Não liberar o provisório R$5.577.374.000. O CAPEX selecionado e a pendência residual coexistem, sem certificação de cobertura integral.

## Comparabilidade, norma e interpretação

[CPC 03 (R2), revisão 24](https://www.cpc.org.br/Arquivos/Documentos/183_CPC_03_R2_rev%2024.pdf), consultado em fonte oficial e na cópia local `../Test/docs/evidencias/etapa9/smartfit/cpc03_r2_rev24.pdf` (SHA256 `0aa75f14f80cf45e0c9de00e1d5e52f52e368c0d73ffa41ea9d67e37d277571c`): itens 6/10–17 distinguem atividades; 16 trata aquisição de ativos duradouros e investimentos; 17 inclui financiamento e principal de leasing; 31–34A permitem diferenças documentadas de classificação de juros; 39 separa obtenção/perda de controle; 43 separa transações sem caixa. Itens 44F–44H, física 13, pedem divulgação de acordos de financiamento de fornecedores e seus efeitos nos passivos/fluxos. Não determinam que todo risco sacado de qualquer companhia seja automaticamente CAPEX ou imponha um ajuste gerencial idêntico. A classificação publicada e a medida analítica são perguntas distintas.

`FCO - CAPEX_OPERACIONAL_DE_CAIXA` é a proxy operacional definida pelo projeto. Ela não ajusta automaticamente juros, impostos normalizados, dívida líquida nova, pagamentos de leasing ou fornecedores-convênio em financiamento. FCFE exige considerar a estrutura de financiamento e fluxos para acionistas; FCFF exige coerência com fluxos operacionais antes da remuneração dos financiadores e com o denominador. Logo não se deve chamar a razão sobre valor de mercado de ações de FCFF yield sem reconciliação, nem assumir FCFE pelo simples uso de capitalização. Isso é uma conclusão sobre a fórmula efetiva, não um juízo sobre retorno futuro.

Os pagamentos de fornecedores-convênio equivalem, por magnitude, a cerca de 76,45% do FCO contábil da Allied e 85,69% da MGLU. Essa comparação algébrica dimensiona a exposição da medida à apresentação da DFC. Não estima quanto do FCO foi “causado” por convênios, não identifica todo o capital de giro e não sugere novo ranking ajustado.

## Temporalidade e pendências que devem permanecer explícitas

As oito DFPs foram recebidas entre fevereiro e março de 2026, depois da data do preço retrospectivo 30/12/2025. O snapshot anual CVM foi coletado em novembro de 2026 e contém versão 2 da Vale. O cenário retrospectivo combina demonstração conhecida posteriormente e preço anterior: há informação futura em relação à negociação e eventual reapresentação posterior. Portanto representa comparação retrospectiva, não estratégia executável naquele pregão, backtest sem look-ahead, nem informação disponível ao investidor em 31/12/2025.

Em `latest`, os fechamentos selecionados são 12 ou 13/11/2026 conforme a ação; o uso da última DFP anual não implica último FCO trimestral ou TTM. A posição acionária anual não é prova de quantidade atual, e a posição de setembro/2026 de Petrobras/WEG tampouco prova invariância até novembro. Os bloqueios `eventos_societarios_nao_verificados` e `posicao_acionaria_nao_comprovada_no_fechamento_atual` preservam essa limitação. MGLU acumula conflito PN/PNA versus ON sem correção documental válida em novembro; Vale acumula preço ausente de golden shares. Não preencher lacunas por ticker, proximidade de datas ou preço disponível.

## Verificação executada

Leitura somente dos dois runs apontados; reprodução das somas da proxy, classes e capitalizações; confronto do FCO com CSV primário do snapshot; leitura integral das duas páginas de DFC das mesmas DFPs Allied/MGLU e das notas explicitadas; rechecagem das aberturas Unifique/Suzano; consulta da norma primária. Os pacotes DFP e IPE foram lidos sem alteração e sem coleta em massa. Nenhum teste de software foi interpretado como validação econômica; não houve execução de produção, reclassificação de conta, correção de fonte, nova aprovação documental ou alteração de número.
