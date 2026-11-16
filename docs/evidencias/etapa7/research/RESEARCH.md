# Evidências anuais e de capital — etapa 7

Pesquisa da etapa em 14/11/2026. Baseline consultado: retrospectivo `20261114T002355_69c56deb`, último fechamento `20261114T002438_a3819538`. A coleta deste diretório não modifica FCF, políticas, configurações, bundles ou execuções. Datas de coleta, referência, divulgação e vigência não foram equiparadas.

## TIM: composição ainda não demonstrada

A DFP anual selecionada continua sendo **154688 v1**, referência **31/12/2025**, DFC individual anual. O FCO CVM é **R$ 13.440.069.000** e as aquisições operacionais já identificadas somam **R$ 4.541.495.000**. O valor provisório não valida o FCF.

Os documentos novos do próprio emissor arquivados na SEC — [6-K de 10/02/2026](https://www.sec.gov/Archives/edgar/data/1826168/000129281426000307/timbfs4q25_6k.htm) e [20-F do exercício de 2025](https://www.sec.gov/Archives/edgar/data/1826168/000129281426001915/timbform20f_2025.htm) — repetem **35.095 MIL** como `Other`. A linha permanece separada das adições e do recebimento relacionado ao C6. A nova fonte não abre sua natureza ou os sinais brutos. Não há proposta de excluir a conta **6.02.04**: falta sua composição para afastar compensação com desembolsos operacionais.

Os dois HTMLs foram coletados com HTTP 200 e têm hash no [manifesto](new_source_manifest.json). Não foi utilizado `freeCashflow` de fornecedor nem numerador trimestral/TTM.

## São Martinho: notas abertas, conciliação de caixa ainda incompleta

Documento anual selecionado **157941 v1**, referência **31/03/2026**, período **01/04/2025–31/03/2026**. O FCO CVM é **R$ 3.224.879.000** e o CAPEX já identificado **R$ 1.106.204.000**.

Foram coletados, pelos links reais da [central de resultados do emissor](https://ri.saomartinho.com.br/listresultados.aspx?idCanal=fS+4uUvKjHXkO8cVhhZAlQ%3D%3D), o [release 4T26](https://ri.saomartinho.com.br/Download.aspx?Arquivo=hMBQw4gfJAG/Wct7FnDxYg==), as [DF anuais 4T26](https://ri.saomartinho.com.br/Download.aspx?Arquivo=paPTq6vp7Lk6GQe4qrmPbA==) e a [transcrição](https://ri.saomartinho.com.br/Download.aspx?Arquivo=CWK6OB1ojMmdg+i3TWZa1Q==). As fontes corroboram o período anual e não autorizam usar o CAPEX gerencial do release como substituto da rubrica CVM de caixa.

A conta **6.02.03**, −**1.411.892 MIL**, mistura plantio e tratos. A verificação visual das notas 7 e 11 da [anual CVM completa](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1526656&numSequencia=1051362&numVersao=1), páginas físicas **56** e **66**, mantém o problema: adições patrimoniais ajustadas de Nova Egito somam **1.438.548 MIL**, **26.656 MIL** acima do fluxo de caixa. Esse resíduo não é um ajuste autorizado. A nota 11 informa encargos financeiros capitalizados de **51.187 MIL**, não uma ponte documental do resíduo.

A conta **6.02.09**, −**175.966 MIL**, tem composição patrimonial conhecida: **67.864** de ativo biológico corrente, **94.655** de plantas portadoras e **13.447** de direitos contratuais no intangível. As notas 1, 7, 11 e 12 tratam aquisição de ativos. O direito de uso de **155.061 MIL**, com passivo correspondente, é adicional e não deve ser somado ao desembolso. A identificação patrimonial não resolve sozinha o enquadramento da parcela corrente na definição de CAPEX e a reconciliação de caixa com as outras rubricas.

A exclusão documentada da conta **6.02.08**, devolução de capital de **559 MIL**, já pertence ao baseline e permanece. As contas .03/.09 continuam pendentes. Não há nova revisão numérica proposta para forçar o FCF da companhia.

## Tegma: correção documental de campos comprovada

A identidade recuperada permite investigar o documento anual **155185 v1**, referência **31/12/2025**, CNPJ **02.351.144/0001-18**, CVM **20800**. Seu FCF anual já era válido no baseline (**R$ 159.505.000**); o problema novo aqui é de capital.

O CSV estruturado informa **66.002.915 ON**, **65.143 PN** e tesouraria **zero**. A [anual completa CVM](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1487447&numSequencia=1012153&numVersao=1), entregue na mesma data da DFP, identifica CNPJ/CVM, referência e versão. Nas páginas físicas **64–65**, notas **19(a)/19(c)**, ela comprova **66.002.915 ações exclusivamente ordinárias**, das quais **65.143 ON em tesouraria**, resultando em **65.937.772 líquidas**. Não é fator inferido por magnitude nem quantidade atual aplicada a histórico. As [imagens conferidas](tegma_annual_page65.png) preservam a tabela original.

O [informe individual de dezembro](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1467506&numSequencia=992212&numVersao=1) refere-se expressamente à própria Tegma, com o mesmo CNPJ, e declara ausência de operações e saldo inicial/final de **65.143 ON**. Ele comprova invariância **da tesouraria** no mês. A ausência de negócios próprios não prova automaticamente inexistência de emissão ou cancelamento das ações emitidas.

A nota anual relata aumento de capital em **22/11/2025 sem emissão de novas ações**. A proposta [tegma_capital_proposal.json](tegma_capital_proposal.json) resolve os campos/classes da posição de **31/12** e mantém separada a prova que falta para transportar **emitidas** ao pregão de **30/12**. A fonte de RI com atualização **fev/2026** foi apenas auxiliar; sua data não foi substituída por dezembro.

## B3: quantidade anual exata, divergência de uma ação no informe mensal

A DFP **154935 v1**, referência **31/12/2025**, CNPJ **09.346.601/0001-25**, já tem FCF anual de **R$ 4.071.357.000** no baseline. A [anual completa CVM](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1482619&numSequencia=1007325&numVersao=1), páginas físicas **76–77**, nota **12(a)/(b)**, confirma exatamente os dados estruturados: **5.266.500.000 ON emitidas**, **231.938.708 ON em tesouraria**, **5.034.561.292 líquidas**. A escala é número de ações, explicitada no cabeçalho, e não a escala monetária MIL do documento.

A tabela anual abre a posição inicial de **5.426.500.000** e o único movimento de emitidas em 2025: cancelamento de **160.000.000** em **20/02/2025**, com a posição final conciliada. A tabela permite avaliar a invariância de emitidas no intervalo final de dezembro; a data narrada na demonstração não é substituída por aprovação de um programa de recompra.

O [informe individual próprio de dezembro](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1465894&numSequencia=990600&numVersao=1) apresenta, porém, **231.938.709 ON** ao final. A abertura e os movimentos do relatório conciliam exatamente: `199.563.972 + 32.440.000 − 65.263 = 231.938.709`. Última compra: **29/12**; últimas transferências: **11/12**. O informe declara as operações do mês e não apresenta operação em 30–31/12. Não se deduziu transferência de derivativo/equity swap como se fosse ação emitida ou em tesouraria.

A diferença é **uma ação**, de causa não demonstrada. Não foi descartada como arredondamento ou resolvida por “último registro vence”. O dado exato anual é evidência da posição anual, mas o informe mensal não permite certificar transporte de tesouraria sem registrar o conflito. [Proposta e conflito estruturados](b3_capital_proposal.json).

## Catálogo atualizado e seus limites

O arquivo oficial [IPE 2026](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/IPE/DADOS/ipe_cia_aberta_2026.zip) foi novamente coletado em **14/11/2026**, com HTTP 200. O cabeçalho `Last-Modified` é **08/11/2026 10:00:17 GMT**. No arquivo retornado continuam as versões anuais e mensais acima, sem uma reapresentação que resolva os conflitos. A coleta nova não certifica exaustividade do RAD/RI para 09–13/11. O hash e o resultado da consulta estão em [b3_tegma_new_ipe_index.json](b3_tegma_new_ipe_index.json).

## Posições trimestrais adicionais: capital, sem numerador trimestral

O índice estruturado oficial B3 foi consultado para os três CNPJs com identidades recuperadas, com corte em **14/11/2026**. Os documentos abaixo são os últimos ITRs devolvidos dentro do corte. Seus pacotes oficiais foram preservados e passaram por `parse_native_capital`: CNPJ/CVM, identificador, versão, referência, unidade explícita e seis contagens XML/PDF.

| Companhia | ITR / versão | Referência da posição | Entrega | ON emitidas | ON tesouraria | ON líquidas |
|---|---|---|---|---:|---:|---:|
| B3 | 162472 v2 | 30/09/2026 | 12/11/2026 19:36:46 | 5.046.500.000 | 70.371.597 | 4.976.128.403 |
| Tegma | 161967 v1 | 30/09/2026 | 04/11/2026 18:08:10 | 66.002.915 | 65.143 | 65.937.772 |
| B100 | 162575 v1 | 30/09/2026 | 13/11/2026 17:40:51 | 29.458.065 | 1.918 | 29.456.147 |

Não há PN nesses três quadros; totais e espécie ON estão documentados, sem inferência pelo sufixo do ticker. As fontes são os pacotes oficiais vinculados pelo índice: [B3](https://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=162472), [Tegma](https://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=161967) e [B100](https://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=162575). O [manifesto para o adaptador](quarter_capital_inputs.json) tem caminho local, hash, URL e identidade esperada; o [resultado da validação](quarter_capital_facts.json) preserva membros XML/PDF e hashes.

Essas posições têm `valid_to = 30/09/2026`, **não 12–13/11**. A entrega de novembro não altera a data efetiva da posição. Continuam necessários os movimentos ou invariância por classe até cada pregão. O FCO/CAPEX dos ITRs não foi usado nem proposto para o FCF.

A primeira rota de download teve falhas de conexão e uma resposta ZIP incompleta; a rota canônica preservou os pacotes completos. Meu coletor inicialmente confundiu o XML genérico auxiliar com o XML principal, por um seletor amplo. O seletor foi corrigido e as respostas já preservadas foram reprocessadas localmente, sem repetir rede. Esse erro de coleta foi separado de indisponibilidade da fonte e dos bloqueios financeiros. Os quadros renderizados possuem `#Error` em células auxiliares fora da composição; as seis contagens usadas e o cabeçalho da posição estão legíveis e coincidem com o XML.

## B100: vigência documental da mudança de ticker

O [fato relevante de 31/03/2026](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1499409&numSequencia=1024115&numVersao=1) identifica **CNPJ 52.270.350/0001-71** e informa explicitamente que o ticker das **ações ordinárias** passa a **B1003 a partir de 08/04/2026**. A data de aprovação/divulgação é 31/03; a assembleia agendada para 30/04 trata da denominação social. Não foram usadas como vigência do ticker. Esse fato não imprime o código antigo. Um [fato anterior de 04/02/2026](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1473393&numSequencia=998099&numVersao=1) imprime expressamente **ADMF3**, para o mesmo CNPJ.

O [recorte cadastral original](b100_fca_ticker_history.json) preserva FCA2025 v9/ID153544 com ADMF3 e FCA2026 v6/ID157788 com B1003, ambos associados a ON e ao início de negociação de 28/02/2025. A referência nominal 01/01/2026 não transforma B1003 em ticker válido desde janeiro. Encerrar ADMF3 em 07/04 exigiria conciliar a continuidade do registro antigo com o ato da mudança; esse endpoint não é uma citação literal dos fatos coletados. Os limites usados pela aplicação devem distinguir prova direta de continuidade inferida e conservar desconhecido o intervalo que não conseguir comprovar.

O RI direto retornou HTTP 403, enquanto o espelho CVM do mesmo fato retornou 200. Ambos os resultados estão registrados, com hash do PDF obtido em [b100_ticker_evidence.json](b100_ticker_evidence.json). Não foi inventada uma associação por semelhança de nome, nem uma espécie a partir do código.

## Fila contábil e intervalos restantes

A [fila baseline](accounting_queue_baseline_current.csv), com [detalhe JSON](accounting_queue_baseline_current.json), reúne **741** companhias sem FCF validado, **192** com ações identificadas e **duas** com capitalização retrospectiva completa (TIM e São Martinho). A prioridade é mercado pronto, depois ação identificada, depois os demais registros consultáveis; sem filtro por nome ou setor. As causas contábeis principais são exclusivas por companhia e as rubricas continuam individualizadas.

O script [build_accounting_queue.py](build_accounting_queue.py) aceita `--run`, `--scenario` e `--label` para gerar a fila das novas execuções, sem modificar dados. Fontes, documento/versão, valor, moeda, escala e a informação específica necessária acompanham cada rubrica.

Nas 19 candidatas retrospectivas pendentes do baseline, as posições são **31/12/2025** e os pregões **30/12/2025**; não foi encontrada posição já no mesmo pregão nesses registros. Nas 37 do último fechamento, as posições são anteriores aos pregões de 12–13/11/2026. Não se propõe uma revisão genérica para liberar esses intervalos. Evidências anteriores de terceiros/administradores não foram transformadas em tesouraria própria. Technos e Dimed conservam seus conflitos documentais, detalhados na etapa 6; nenhuma nova fonte desta pesquisa os resolveu.

## Registro de execução

As novas coletas e seus SHA-256 estão em [new_source_manifest.json](new_source_manifest.json). A primeira tentativa da anual B3 sofreu encerramento da conexão; houve uma única repetição bem-sucedida, com ambos os registros preservados. Foram extraídos os textos e renderizadas/conferidas as páginas financeiras relevantes. Não foram enviados e-mails nem alterados documentos de emissores.
