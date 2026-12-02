# Comprovação acionária no último fechamento

Auditoria concluída em 18/11/2026, horário de São Paulo. Execução examinada `20261117T153420_a1e40c3d`, com corte de informação em 17/11/2026. A análise preserva os preços efetivamente utilizados no run. Não houve reprocessamento com cotações novas.

## O que pode ser recuperado

Há **270 companhias elegíveis sem yield** no último fechamento. Em **88 companhias, abrangendo 106 classes**, FCF, identidade, quantidade de referência e cotação já estão presentes. Nessas 88, a evidência ainda precisa demonstrar o número de ações emitidas e em tesouraria **no pregão** ou sustentar uma sequência de posições e movimentos que cubra esse dia. As 182 restantes têm como primeira causa FCF (128), quantidades (43), preços (9) ou documento anual (2). Esses grupos são disjuntos pela precedência da causa principal. Um caso pode ter mais de uma lacuna.

| Verificação no grupo temporal | Resultado |
|---|---:|
| Classes com cotação de 12/11 | 23 |
| Classes com cotação de 13/11 | 83 |
| Classes com posição de 31/12/2025 | 60 |
| Classes com posição de 30/09/2026 | 40 |
| Classes com outras datas de posição | 6 |
| Classes com formulário próprio mensal previamente identificado | 56 |
| Companhias cujo último informe consolidado VLMO é de outubro | 85 |
| Companhias cujo último informe consolidado VLMO é de março | 2 |
| Companhia sem informe consolidado VLMO no recorte | 1 |
| Classes para as quais o índice VLMO já alcança o mês do pregão | 0 |
| Yields liberados pela nova pesquisa | **0** |

A [fila das 270 companhias](companhias_elegiveis_pendentes.csv) registra os bloqueios simultâneos. A [fila das 106 classes](classes_e_prova_necessaria.csv) indica posição, pregão, último informe, URL e prova necessária. Os vínculos foram conferidos contra a memória do run pela chave CNPJ/classe e pelas datas de posição e preço.

## Fontes conferidas

- [VLMO 2026, conjunto de dados oficial](https://dados.cvm.gov.br/dataset/cia_aberta-doc-vlmo). O [ZIP preservado](vlmo_cia_aberta_2026.zip) contém 4.512 documentos, todos com tipo `Posição Consolidada` e referências de janeiro a outubro. A tabela de movimentações tem 48.454 linhas. CNPJ da companhia e `Tipo_Empresa=Companhia` identificam a companhia a que o instrumento se refere. Esses campos não identificam o próprio emissor como titular daquele saldo. No exemplo de Petrobras `1111325`, o informe consolidado de outubro não comprova a tesouraria própria em 13/11.
- [IPE 2026, conjunto de dados oficial](https://dados.cvm.gov.br/dataset/cia_aberta-doc-ipe). O [ZIP obtido na pesquisa](ipe_cia_aberta_2026.zip) tem o mesmo SHA-256 da cópia indicada na [pesquisa anterior](../../etapa10/latest/ipe_2026_source.json). A triagem encontrou 253 documentos com referência em novembro até o corte para os 88 emissores. Sete atos cujo assunto indicava capital ou recompra foram priorizados e lidos. O VLMO de Petrobras foi lido em complemento. A triagem por assunto localiza candidatos. Índice sem ocorrência explícita não prova ausência de movimentação.
- [Capital social por espécie, B3](https://sistemaswebb3-listados.b3.com.br/shareCapitalPage/). A consulta é uma pista para quantidades emitidas, com data de aprovação. Para este estudo, a posição precisa cobrir a data do pregão e a tesouraria precisa de fonte própria. O [valor de mercado publicado pela B3](https://sistemaswebb3-listados.b3.com.br/marketValuePage/stockExchangeDaily) informa uma regra que pode usar preço de uma classe negociada para classe sem negociação. Por essa diferença metodológica, o agregado serve como comparação, sem substituir a conciliação exigida por este ranking.
- [Resolução CVM 44, art. 11](https://conteudo.cvm.gov.br/legislacao/resolucoes/resol044.html) e [Ofício Circular Anual SEP 2026, seção de negociação](https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/oficios-circulares/sep/anexos/oc-anual-sep-2026.pdf). As informações abrangidas pelo art. 11 seguem comunicação mensal, com prazo de até dez dias após o término do mês nas hipóteses do § 6º. O portal atualiza a base semanalmente. Para fechar o pregão de novembro, o informe próprio do mês inteiro pode só estar disponível depois do período. Ele ainda precisa identificar titular, classe e movimentos aplicáveis. A publicação posterior constitui evidência para revisão retrospectiva do mesmo pregão, com data de disponibilidade registrada.

## Leitura dirigida dos atos

| Companhia | Prova localizada | Limite e próxima prova necessária |
|---|---|---|
| Technos (TECN3) | [Ata 1111335 v1](ipe_1111335.pdf), pp. 2 e 4, e [comunicado 1111339 v2](ipe_1111339.pdf), p. 1. A ata de 09/11 informa 846.928 em tesouraria e cancela 500.000 ON, indicando 59.676.215 emitidas após o cancelamento. | Se a baixa for efetivada integralmente, o efeito isolado em emitidas e tesouraria é de −500.000 em cada e preserva o saldo líquido. A referência de setembro registrava 790.428 em tesouraria, diferente da posição informada em 09/11. O novo programa vai de 10/11 em diante. Confirmar efetivação e movimentos entre a posição informada e o fechamento de 13/11. A quantidade em circulação do comunicado segue a definição de seu anexo e não substitui emitidas descontada tesouraria. |
| Cogna (COGN3) | [Comunicado 1112697 v1](ipe_1112697.pdf), p. 1, e [ata 1112691 v1](ipe_1112691.pdf), p. 5. Posição de 06/11 com 58.758.632 ON em tesouraria. | A posição de 31/12/2025 no run tinha 68.678.656 ON em tesouraria. O programa novo começa em 12/11. Confirmar emitidas e saldo de tesouraria em 13/11, ou provar as operações entre 06/11 e o pregão. |
| Jalles Machado (JALL3) | [Ata 1113281 v1](ipe_1113281.pdf), pp. 4–5. Anexo da deliberação de 12/11 informa 1.940.850 ações em tesouraria e programa com início em 12/11. | A posição de 30/09 no run tinha 1.994.200 em tesouraria. Confirmar a data efetiva do saldo anunciado, as emitidas e a tesouraria de 13/11, incluindo eventuais aquisições já realizadas. O total em circulação informado para o programa requer conciliação com o capital emitido. |
| Telebras (TELB3, TELB4) | [Fato relevante 1114044 v1](ipe_1114044.pdf), p. 1. Divulgação do decreto autorizando aumento com novas ON e PN em 13/11. | A autorização não fixa a entrega das ações, as quantidades eficazes na data do fechamento nem a tesouraria de cada classe. Buscar deliberação, homologação/efetivação e composição compatível com o pregão, documentando se o evento ocorreu depois. |
| Cruzeiro do Sul Educacional (CSED3) | [Ata 1111940 v1](ipe_1111940.pdf), p. 2. Os aumentos de capital explicitamente identificados são de subsidiárias. | O evento não altera por si a quantidade de ações da emissora no pregão. Continua necessária a comprovação do capital e da tesouraria próprios em 13/11. |
| Petrobras (PETR3, PETR4) | [VLMO 1111325 v1](ipe_1111325.pdf), consolidado de outubro. As quantidades exatas de 30/09 estão no ITR indicado pelo run. | O consolidado mostra posições de categorias de titulares e não fornece a comprovação da própria emissora em novembro. Buscar posição de escriturador/RI por classe em 13/11 ou encadeamento de documentos cobrindo o intervalo. |

Em Technos, Cogna e Jalles há **três avanços quantitativos parciais**. Todos têm limite de data, titular ou vigência. As quantidades do bundle e os yields publicados foram preservados. Os links originais CVM e as versões estão no [índice dos atos](ipe_assuntos_priorizados.csv) e na [lista de URLs consultadas](documentos_para_conferir.txt). Os arquivos foram baixados como fonte primária e abertos como PDFs. O [manifesto dos documentos](manifesto_documentos.json) registra URL, versão e SHA-256.

## Caminho de solução por tipo de caso

1. **Posição de fechamento.** Obter informe de composição acionária, posição de escriturador ou declaração datada do RI com emitidas e ações em tesouraria por classe, na data do pregão. Conciliar o preço bruto do mesmo dia e os eventos que afetem classe ou quantidade.
2. **Ponte de capital e de tesouraria.** Quando a melhor posição é anterior, vincular os documentos de eficácia de eventos e o extrato de operações próprias que cubra o intervalo, incluindo compras, entregas de planos, alienações e cancelamentos. Para recompra, obter execução real e data de efeito. Aprovação, prazo, limite e saldo anterior registram fatos diferentes. A eventual ausência de operações requer fonte de escopo e período suficientes.
3. **Disponibilidade com atraso.** Quando o informe próprio de novembro estiver disponível, revisar os movimentos datados até 12 ou 13/11. Conferir emitidas com posição de capital e efeitos efetivos. O saldo final mensal isolado não determina o saldo no meio do mês. Registrar data de divulgação e rodar a validação sob um novo identificador, preservando o corte desta auditoria.
4. **Demais causas.** Para as 182 elegíveis restantes, usar a fila por companhia. Os 128 casos contábeis exigem as respectivas DFPs, notas e aberturas de FCO/CAPEX. Os 43 de quantidade exigem composição por classe e unidade. Os 9 de preços precisam de fechamento bruto e data compatível. Os 2 de documento anual precisam resolver a identidade ou o escopo da entrega. A recuperação dessa primeira causa pode revelar outra trava documentada.

Os resultados de último fechamento continuam vazios no recorte. Uma futura atualização de preços exigirá nova prova para o novo pregão. A [triagem](triagem.json) registra os hashes dos principais insumos. Reproduza com `.venv\Scripts\python.exe scripts\audit_latest_proofs.py --output tmp\revisao_latest`, mantendo as fontes e o run preservados.
