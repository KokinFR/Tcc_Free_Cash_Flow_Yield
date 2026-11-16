# Auditoria dos zeros declarados — diagnóstico de partida

Foram auditadas, sem reprocessar ou alterar resultados, as execuções `current` **20261113T233440_0f5e1133** e `latest` **20261113T233951_5ad8ad63**. A contabilidade das duas é idêntica: 1.219 companhias, 9.395 contas examinadas e 433 FCFs disponíveis. Há 17 yields retrospectivos e nenhum no último fechamento. O JSON [auditoria_diagnostico.json](auditoria_diagnostico.json) contém contagens por CNPJ, todas as linhas zero, contas, documentos, versões, períodos, issues, perfis das fontes e hashes dos arquivos de partida.

O exemplo “Variação do imobilizado e intangível” **já não bloqueia o FCF no baseline**. Existem, porém, 45 casos em que a regra agregada exige uma conta lexicalmente incluída no CAPEX mesmo quando todo o detalhamento de investimentos está declarado zero, reconciliado com total zero, em DFC aplicável e preenchida. Esses casos sustentam uma correção restrita da implementação. A classificação econômica ambígua pode permanecer; seu impacto numérico e seu efeito bloqueante precisam ser campos distintos.

## Contagens reproduzidas

Os números abaixo valem separadamente para cada cenário. As duas execuções usam os mesmos documentos anuais; somar as duas tabelas duplicaria os fatos contábeis.

| Decisão da conta | Linhas zero | Companhias com esse zero | Linhas em companhias com FCF válido | Linhas em companhias com FCF pendente |
|---|---:|---:|---:|---:|
| Excluída | 1.903 | 665 | 891 | 1.012 |
| Ambígua | 990 | 542 | 437 | 553 |
| Subtotal | 226 | 226 | 20 | 206 |
| Incluída no CAPEX | 127 | 111 | 77 | 50 |
| FCO | 27 | 27 | 1 | 26 |
| **Total** | **3.273** | **956 distintas** | **1.426** | **1.847** |

As companhias das categorias se sobrepõem. Das 956 com zeros, 355 têm FCF válido e 601 têm FCF pendente por algum requisito contábil ou documental. Das 542 com zeros classificados como ambíguos, 242 têm FCF válido e 300 têm FCF pendente. Uma companhia conter zero ambíguo e FCF pendente não comprova que esse zero causou o bloqueio.

Entre as 990 linhas zero ambíguas, **985** têm `zero_treatment=no_impact`, contribuição numérica zero e **nenhum issue bloqueante ligado à própria conta**. As outras cinco são rubricas que explicitam aquisições/adições e baixas/alienações na mesma linha e recebem `gross_components_required`; uma delas envolve arrendamento e merece revisão de escopo, descrita adiante. Não foram encontrados estados incoerentes entre `declared_zero`, `value_state` e o valor normalizado dos zeros armazenados.

## Exemplo real solicitado

**Advanced Digital Health Medicina Preventiva S.A.**, CNPJ **10345009000198**, DFP **81946 V2**, referência **31/12/2018**, recebida em **01/04/2019**, `DFC_MI_ind`:

- Conta **6.02.05**, “Variação do imobilizado e intangivel”: valor bruto **0.0000000000**, moeda REAL, escala MIL, valor normalizado R$0, decisão `ambiguous`, contribuição zero, tratamento `no_impact`.
- As contas próprias de aquisição de imobilizado e intangível também estão declaradas zero. O CAPEX já é R$0, o FCO e o FCF são **R$159.000**, `flow.issues=[]` e status contábil validado.
- As pendências da companhia são de mercado: composição de capital, quantidades/escala, correspondência de ativos e cotações. A dúvida econômica da conta zero não é a causa dessas pendências.

Fonte estruturada: [DFP CVM 2018](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_2018.zip), membro `dfp_cia_aberta_DFC_MI_ind_2018.csv`, CNPJ, referência, versão e coluna ÚLTIMO acima. O JSON preserva todas as contas relevantes desse caso e os dois cenários.

## Bloqueio agregado indevido sob regra restrita

Há **67** companhias com detalhamento `6.02.*` presente e todas essas linhas numericamente zero:

- **20** já têm CAPEX zero e FCF válido, pois alguma descrição permite decisão `include`.
- **46** têm como único issue do fluxo `capex_nao_identificado`, pois não há tal âncora lexical. Em **45**, o total 6.02 também é zero e concilia com o detalhe. A outra tem total não zero e fica fora da correção.
- **1** contém zero líquido explícito de adições/baixas e permanece fora da regra: Virgo II.

As **45 candidatas restritas** foram verificadas independentemente nas DFCs originais dos snapshots CVM usados pelo baseline. Todos os SHA256 foram conferidos. Todas têm período único, valores numéricos finitos, moeda REAL, DFC selecionada e sem pendência de aplicabilidade, detalhamento não vazio com zeros declarados e total 6.02 zero. Nenhuma apresenta conflito de hierarquia ou outra ambiguidade de fluxo não zero. O arquivo JSON fornece a relação completa, membro CSV, snapshot, URL, hash e FCF esperado de cada uma.

Em 43 candidatas o FCO é não zero. Nas outras duas, **Futuretel**, DFP **82505 V2**, e **Harpia Ômega**, DFP **54770 V1**, o FCO é zero, mas a DFC completa está efetivamente preenchida: respectivamente **24 linhas com 8 não zero** e **15 linhas com 7 não zero**. Não são quadros inteiramente zerados. Olhar apenas as contas filtradas para FCO/CAPEX esconderia os movimentos existentes nas demais linhas da DFC.

Exemplos de regressão:

| Companhia / CNPJ | Documento | Situação de partida | Resultado contábil esperado com a regra restrita |
|---|---|---|---|
| Concessionária Rio–Teresópolis / 00938574000105 | 155162 V1, 31/12/2025, DFC_MI_ind | Única linha “Imobilizado e Intangível” zero; total 6.02 zero; CAPEX não identificado | CAPEX R$0; FCF **−R$2.887.000** |
| Hercules / 92749225000163 | 155554 V1, 31/12/2025, DFC_MI_ind | “Intangível” e “Investimentos” zero; total zero | CAPEX R$0; FCF **−R$2.000** |
| Futuretel / 02465783000104 | 82505 V2, 31/12/2018, DFC_MI_ind | FCO zero; investimentos zero; outras linhas da DFC não zero | CAPEX R$0; FCF **R$0** |
| Harpia Ômega / 13407573000186 | 54770 V1, 31/12/2015, DFC_MI_ind | FCO zero; investimentos zero; outras linhas da DFC não zero | CAPEX R$0; FCF **R$0** |

O impacto potencial, sem execução nesta auditoria, é **433 → 478 FCFs disponíveis em ambos os cenários**. Nenhuma dessas 45 companhias tem capitalização completa nos baselines; portanto, mantida a evidência de mercado, **não há novo yield**. Os 17 yields existentes não dependem dessa alteração.

A correção deve ser aplicada apenas com todas as condições acima. Não se deve declarar ausência de investimento operacional a partir de total genérico zero, quadro vazio ou valor ausente. O bloqueio identificado decorre da exigência de uma palavra de aquisição para reconhecer o zero agregado; não exige reclassificar a natureza econômica de todas as rubricas zero.

## Exceções que precisam continuar protegidas

**Petróleo Lubrificantes do Nordeste**, CNPJ **07275159000168**, DFP **155252 V1**, referência 31/12/2025, tem detalhamento zero, mas total 6.02 de **−R$25.000**, com FCO **R$9.000**. Falta conciliação; não deve receber CAPEX zero pela nova regra. Este é um caso real para testar a guarda de consistência entre subtotal e detalhes.

**Virgo II Companhia de Securitização**, CNPJ **02105040000123**, DFP **113281 V1**, referência 31/12/2021, tem “Baixas (Adições) ao imobilizado” zero. O zero é de rubrica líquida explícita; pode haver desembolso e ingresso compensados. Mesmo com total de investimentos zero, o CAPEX bruto não está comprovado. Preserve `capex_zero_liquido_sem_abertura:6.02.01` e FCF pendente.

Os cinco zeros líquidos bloqueantes armazenados são:

| Companhia / CNPJ | Documento | Conta |
|---|---|---|
| OSX Brasil / 09112685000132 | 155923 | 6.02.01, aquisições/baixas de intangível |
| Tarpon Investimentos / 05341549000163 | 81146 | 6.02.03, aquisições/baixas de imobilizado |
| LAEP Investments / 08904552000136 | 26473 | 6.02.09, adição e baixa do intangível |
| Banco Industrial do Brasil / 31895683000116 | 71182 | 6.02.07, aquisição/alienação de imobilizado de arrendamento |
| Virgo II / 02105040000123 | 113281 | 6.02.01, baixas/adições ao imobilizado |

No **Banco Industrial do Brasil**, a verificação de rubrica líquida ocorre no classificador antes da exclusão de arrendamento. Isso pode criar uma exigência fora da medida principal, que exclui arrendamento. Requer conferência do escopo e da política; não é autorização para incluir CAPEX ou liberar o FCF. Mesmo que apenas esse issue fosse retirado, a conta **6.02.04**, aquisição/alienação de imobilizado de uso, **−R$19.000**, continuaria ambígua e bloqueante. As fontes permanecem preservadas.

Há ainda **160** companhias com subtotal 6.02 zero e **nenhum detalhe de investimento**. Elas não integram as 45. Exemplo real: Santa Catarina Participações, CNPJ **00897864000158**, DFP **155492**, FCO −R$115.000. Total zero sem abertura não satisfaz a regra restrita. Tampouco se deve liberar DFC integralmente zerada sem prova de pertinência: CELGPAR, DFP155891; Companhia Securitizadora Cartões Consignados I, DFP155255; Banco Besa, DFP124946, continuam exemplos negativos apropriados.

Compensação de sinais entre pai e filhos exige tratamento próprio. Os testes existentes já exercitam pai zero com filhos −10/+10, discrepância hierárquica e detalhe separado de aquisição operacional e resgate financeiro. A nova guarda não pode converter esses padrões em CAPEX zero. Não há issue de hierarquia desse tipo nas 45 candidatas verificadas.

## Rastreio no código e na apresentação

As referências abaixo dizem respeito ao código preservado em `docs/evidencias/etapa6_zero/antes`, com hashes no JSON:

- `src/fcf/accounting.py`: normalização distingue zero declarado, ausência e inválido; `classify` preserva a dúvida econômica; tratamento de zero líquido exige abertura; zero simples recebe contribuição zero; a condição `if not included` gera `capex_nao_identificado` mesmo nos 45 conjuntos conciliados. Essa última condição precisa distinguir ausência de evidência de um conjunto completo declarado zero.
- `src/fcf/statements.py`: `content_profile` examina a DFC inteira, não apenas o recorte FCO/investimento. DFC totalmente zero continua exigindo prova de aplicabilidade e validação explícita. Essa regra deve permanecer.
- `src/fcf/pipeline.py`: FCF é validado somente sem issues contábeis/documentais. Valores provisórios não são apresentados como FCF completo.
- `src/fcf/diagnostics.py`: flags usam valor de FCF, issues e pertinência documental, sem bloquear simplesmente por `decision=ambiguous`. As linhas exportadas não carregam `zero_treatment`, embora preservem observação e contribuição; vale explicitar também o impacto e a pendência real.
- `web/app.js`: toda decisão `ambiguous` recebe o rótulo âmbar **“Dúvida”**. Esse rótulo também aparece nos 985 zeros sem impacto. A observação explica o zero, mas o destaque ainda pode sugerir necessidade de revisão bloqueante. Recomenda-se apresentar natureza econômica e efeito no cálculo separadamente.

Foram comparadas as matrizes armazenadas e os resultados dos dois baselines: **nenhuma flag de FCF, status contábil ou CAPEX válido está obsoleta ou incoerente** nos critérios auditados. O exemplo solicitado tem FCF válido também na matriz. Não há evidência para apagar issues indiscriminadamente ou “corrigir caches” de resultados anteriores. Uma reexecução deve produzir novas flags a partir das evidências atuais e guardar a comparação antes/depois.

## Recomendações e limites

Manter `decision=ambiguous` quando o significado econômico não estiver resolvido. Acrescentar estado independente de contribuição/impacto e de bloqueio, com mensagem explícita para zero declarado sem impacto. A classificação econômica não deve ser silenciosamente transformada em `include` só para permitir a soma.

Reconhecer CAPEX agregado zero somente no conjunto restrito comprovado: DFC anual selecionada e aplicável, período/escala/moeda válidos, detalhe presente e todo declarado zero, total 6.02 zero conciliado, sem rubrica líquida explícita de aquisição/alienação, sem inconsistência hierárquica e sem valor ausente ou inválido. Conservar as exceções reais e os testes de compensação.

Zero em escala MIL é zero **na precisão de divulgação da fonte**, não prova de ausência de desembolso de centavos. Os demais valores CVM seguem essa mesma precisão; não se inventam montantes inferiores à escala, nem se impõe precisão adicional seletivamente. Não se presume compensação oculta apenas porque uma descrição genérica é ambígua; já uma descrição que explicita aquisições e baixas líquidas demanda abertura para medir CAPEX bruto.

Esta auditoria gravou o JSON, este Markdown e, por solicitação posterior, o CSV conciso das 45 candidatas. Baselines, fontes, código e configurações permaneceram intactos; os hashes dos arquivos de partida foram conferidos novamente ao finalizar. Os resultados potenciais acima são recomendações para implementação e regressão, não novas execuções.

## Relação das 45 candidatas documentais

O [CSV conciso](candidatas_capex_zero_45.csv) inclui subtotal/detalhe, valores brutos e escala, URL, SHA256 integral, snapshot, membro CSV e os issues de mercado remanescentes exatos nos dois cenários. O FCF desta tabela é o esperado com a correção restrita; os resultados de partida continuam imutáveis.

| CNPJ / companhia | DFP / referência / versão | FCO = FCF esperado (R$) | Detalhes 6.02 zero | SHA256 da fonte (prefixo) |
|---|---|---:|---:|---|
| 00938574000105 / CONC RIO-TERESOPOLIS S.A. | 155162 / 2025-12-31 / V1 | -2887000.0 | 1 | `a0aaf1ed8be9f7a6` |
| 01548981000179 / INVESTIMENTOS BEMGE S.A. | 154628 / 2025-12-31 / V1 | 108000.0 | 1 | `a0aaf1ed8be9f7a6` |
| 02796775000140 / GAMA PARTICIPACOES S.A. | 154889 / 2025-12-31 / V1 | -42000.0 | 1 | `a0aaf1ed8be9f7a6` |
| 02992449000109 / PROMPT PARTICIPACOES S.A. | 154878 / 2025-12-31 / V1 | -136000.0 | 1 | `a0aaf1ed8be9f7a6` |
| 03820456000196 / BSB ENERGÉTICA S.A. | 154736 / 2025-12-31 / V1 | 76695000.0 | 1 | `a0aaf1ed8be9f7a6` |
| 07253321000147 / CARBOMIL SA MINER. E INDUSTRIA | 155826 / 2025-12-31 / V1 | -4098000.0 | 3 | `a0aaf1ed8be9f7a6` |
| 08424178000171 / TECBLU TECELAGEM BLUMENAU S.A. | 155212 / 2025-12-31 / V2 | -20988000.0 | 1 | `a0aaf1ed8be9f7a6` |
| 17162082000173 / MENDES JUNIOR ENGENHARIA S.A. | 155616 / 2025-12-31 / V1 | -13476000.0 | 1 | `a0aaf1ed8be9f7a6` |
| 38042694000100 / TRAVESSIA SECURITIZADORA DE CRÉDITOS FINANCEIROS S.A. | 155751 / 2025-12-31 / V1 | -358000.0 | 1 | `a0aaf1ed8be9f7a6` |
| 40997635000120 / TRV XLIII SECURITIZADORA DE CREDITOS MERCANTIS S.A. | 155911 / 2025-12-31 / V1 | -65000.0 | 1 | `a0aaf1ed8be9f7a6` |
| 43335774000186 / TRAVESSIA SECURITIZADORA DE CRÉDITOS MERCANTIS VI S.A. | 155926 / 2025-12-31 / V1 | -79000.0 | 1 | `a0aaf1ed8be9f7a6` |
| 65654303000173 / DIBENS LEASING S.A. - ARREND.MERCANTIL | 154627 / 2025-12-31 / V1 | 17045000.0 | 7 | `a0aaf1ed8be9f7a6` |
| 92749225000163 / HERCULES S.A. FABRICA DE TALHERES | 155554 / 2025-12-31 / V1 | -2000.0 | 2 | `a0aaf1ed8be9f7a6` |
| 01319044000141 / WTC AMAZONAS SUITE HOTEL S.A. | 155881 / 2025-12-31 / V1 | -50000.0 | 1 | `a0aaf1ed8be9f7a6` |
| 01989044000159 / WTC RIO EMPREEND. E PARTICIPAÇÕES S.A. | 155882 / 2025-12-31 / V1 | -52000.0 | 1 | `a0aaf1ed8be9f7a6` |
| 01957772000189 / SUL 116 PARTICIPAÇÕES S.A. - EM LIQUIDAÇÃO | 155932 / 2025-12-31 / V1 | -833000.0 | 1 | `a0aaf1ed8be9f7a6` |
| 02217319000107 / YBYRÁ CAPITAL S.A. | 156260 / 2025-12-31 / V2 | -289469.0 | 1 | `a0aaf1ed8be9f7a6` |
| 02291077000193 / PRODUTORES ENERGET.DE MANSO S.A.- PROMAN | 155230 / 2025-12-31 / V2 | 5558000.0 | 1 | `a0aaf1ed8be9f7a6` |
| 11616840000108 / SAAG INVESTIMENTOS S.A. | 34117 / 2013-12-31 / V1 | -167000.0 | 2 | `ef379ac9aab95674` |
| 00115890000187 / SHOPPING CENTER TACARUNA SA | 81672 / 2018-12-31 / V1 | 8000.0 | 1 | `280dcf5acd7bdb52` |
| 00514998000142 / ELETRON S.A. | 81584 / 2018-12-31 / V1 | 1472441000.0 | 3 | `280dcf5acd7bdb52` |
| 01258945000170 / GRUCAI PARTICIPACOES S.A. | 81715 / 2018-12-31 / V1 | -91000.0 | 1 | `280dcf5acd7bdb52` |
| 02465783000104 / FUTURETEL S.A. - EM LIQUIDAÇÃO | 82505 / 2018-12-31 / V2 | 0.0 | 3 | `280dcf5acd7bdb52` |
| 02604997000114 / NEWTEL PARTICIPACOES S.A. | 82503 / 2018-12-31 / V2 | -222000.0 | 1 | `280dcf5acd7bdb52` |
| 03559006000191 / RB CAPITAL SECURITIZADORA S.A. | 81528 / 2018-12-31 / V1 | -268000.0 | 5 | `280dcf5acd7bdb52` |
| 14200586000142 / NAOMI PARTICIPAÇÕES S.A. | 81335 / 2018-12-31 / V1 | -18000.0 | 1 | `280dcf5acd7bdb52` |
| 00185475000108 / PARCOM PARTICIPACOES S.A. - EM LIQUIDAÇÃO | 25723 / 2012-12-31 / V1 | 2746000.0 | 2 | `3aff7a726d324d29` |
| 09191251000175 / MONTICIANO PARTICIPAÇÕES S/A | 31393 / 2012-12-31 / V2 | -524000.0 | 1 | `3aff7a726d324d29` |
| 00192769000159 / NEUMARKT TRADE AND FINANCIAL CENTER S/A | 135234 / 2023-12-31 / V1 | -11000.0 | 1 | `344e37b704a588b3` |
| 08773191000136 / BRASILIANA PARTICIPAÇÕES S/A | 135202 / 2023-12-31 / V1 | -14211000.0 | 4 | `344e37b704a588b3` |
| 07950674000104 / CCX CARVÃO DA COLÔMBIA S.A. - EM LIQUIDAÇÃO | 137545 / 2022-12-31 / V1 | 3382000.0 | 5 | `151d605dc4c2bbe3` |
| 14200618000100 / BELEZA PARTICIPAÇÕES S.A. | 73588 / 2017-12-31 / V1 | -154000.0 | 2 | `1ff8185d61759e49` |
| 00649881000176 / GTD PARTICIPACOES SA | 45628 / 2014-12-31 / V1 | 1142000.0 | 1 | `b8795dba13475447` |
| 01772313000120 / VALETRON SA | 44986 / 2014-12-31 / V1 | -111000.0 | 2 | `b8795dba13475447` |
| 10894123000177 / BOLERO PARTICIPAÇÕES S/A | 46873 / 2014-12-31 / V1 | -147000.0 | 1 | `b8795dba13475447` |
| 56994924000105 / PRÓ METALURGIA SA | 45386 / 2014-12-31 / V1 | -6238000.0 | 1 | `b8795dba13475447` |
| 01608571000176 / BELAPART SA | 63136 / 2016-12-31 / V1 | -2313000.0 | 3 | `772f06a73c5fe805` |
| 02363918000120 / ZAIN PARTICIPACOES S.A. | 63817 / 2016-12-31 / V1 | -343000.0 | 2 | `772f06a73c5fe805` |
| 26386169000115 / MERCANTIL DO BRASIL LEASING SA | 63042 / 2016-12-31 / V1 | 2633000.0 | 2 | `772f06a73c5fe805` |
| 04370082000117 / BRPR 53 SECURITIZADORA DE CRÉDITOS IMOBILIÁRIOS S.A. | 53423 / 2015-12-31 / V1 | 26333000.0 | 1 | `39a7001be9eaa91a` |
| 05918309000189 / PIPA CIA SECURITIZADORA DE CRÉDITOS IMOBILIÁRIOS | 54497 / 2015-12-31 / V1 | -3000.0 | 1 | `39a7001be9eaa91a` |
| 13407573000186 / HARPIA ÔMEGA PARTICIPAÇÕES S.A. | 54770 / 2015-12-31 / V1 | 0.0 | 2 | `39a7001be9eaa91a` |
| 02318346000168 / OPPORTUNITY ENERGIA E PARTICIPACOES S.A. - EM LIQUIDAÇÃO | 100783 / 2020-12-31 / V1 | -183000.0 | 2 | `8fb97d1887aed1e1` |
| 06137677000152 / BRPR 56 SECURITIZADORA CRED IMOB S.A. | 100000 / 2020-12-31 / V1 | 36483000.0 | 1 | `8fb97d1887aed1e1` |
| 02762115000149 / MASSA FALIDA DA MMX MINERACAO E METALICOS S.A. | 102721 / 2020-12-31 / V2 | -1173000.0 | 2 | `8fb97d1887aed1e1` |

As fontes distintas abaixo foram abertas a partir dos snapshots com hash validado. A seleção em cada CSV foi feita por CNPJ, referência, versão e coluna ÚLTIMO. Todos os períodos observados são únicos, com moeda/escala e números finitos. O nome e o membro CSV específico constam por candidata no CSV acima.

| Arquivo CVM | SHA256 integral |
|---|---|
| [dfp_cia_aberta_2012.zip](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_2012.zip) | `3aff7a726d324d29924887eed45bbc58bc30b66cd9079bafe701d55efdfe0849` |
| [dfp_cia_aberta_2013.zip](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_2013.zip) | `ef379ac9aab9567434ca6d36053d8bd1f0a2a47a0c65a2e1d218259da530e224` |
| [dfp_cia_aberta_2014.zip](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_2014.zip) | `b8795dba134754475a485c0f88b6542face6613bb418d261caa011d90e032f28` |
| [dfp_cia_aberta_2015.zip](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_2015.zip) | `39a7001be9eaa91a6acc83831c816794df4f92441d7702b80da6c4b234352b4e` |
| [dfp_cia_aberta_2016.zip](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_2016.zip) | `772f06a73c5fe80534b61365ea5d03f9d8fcce21b87823bd5c9d48699bcf71d5` |
| [dfp_cia_aberta_2017.zip](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_2017.zip) | `1ff8185d61759e49b406c55c5d0b593587c2e76e9032c95f836f7fea02fc9d58` |
| [dfp_cia_aberta_2018.zip](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_2018.zip) | `280dcf5acd7bdb529acc186c9a1195092a1e06cf1e33ddcdca0b11c31261296f` |
| [dfp_cia_aberta_2020.zip](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_2020.zip) | `8fb97d1887aed1e1e2d85e54cb133baf9f65b9f46f60fa8720f09c1f7a74362e` |
| [dfp_cia_aberta_2022.zip](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_2022.zip) | `151d605dc4c2bbe324ecbcfda29730017a6891314382ee3ebd9554df765c2f2a` |
| [dfp_cia_aberta_2023.zip](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_2023.zip) | `344e37b704a588b3863c5dd4ad6ee54b3dc9a2ee18cf88e0e4e35f5a641cdc2d` |
| [dfp_cia_aberta_2025.zip](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_2025.zip) | `a0aaf1ed8be9f7a644d1ec7eb6c17f2d0860f40416c0e3151c2c690329eeb343` |
