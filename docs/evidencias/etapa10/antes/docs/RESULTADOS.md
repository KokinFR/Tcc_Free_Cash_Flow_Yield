# Revisão econômica e ampliação documentada — etapa 9

O retrospectivo passou de **503 FCFs, 74 capitalizações e 72 yields** para **517 FCFs, 83 capitalizações e 81 yields**. O último fechamento contém **0 yields completos**. As contagens são lidas das execuções; não são metas nem constantes do processamento.

Antes: `current: 20261115T012614_c081c348`, `latest: 20261115T012742_2ccf3310`. Depois: `current: 20261115T033937_36481ffc`, `latest: 20261115T034006_58923370`. Os lotes intermediários ficam identificados em [comparison.json](evidencias/etapa9/comparison.json); o par acima é o utilizado neste relatório. `current` é retrospectivo na referência anual, sem alegar disponibilidade documental naquela época.

| Cenário | Medida — universo CVM consultável | Antes | Depois |
| --- | --- | --- | --- |
| current | FCF anual disponível | 503 | 517 |
| current | Identidade | 316 | 316 |
| current | Quantidades | 174 | 167 |
| current | Preços | 259 | 259 |
| current | Eventos | 75 | 84 |
| current | Vigência do capital | 174 | 167 |
| current | Companhias no escopo | 1219 | 1219 |
| current | FCF + identidade + quantidades + preços | 82 | 88 |
| current | Yields completos | 72 | 81 |
| current | Capitalizações completas | 74 | 83 |
| latest | FCF anual disponível | 503 | 517 |
| latest | Identidade | 323 | 323 |
| latest | Quantidades | 174 | 169 |
| latest | Preços | 277 | 277 |
| latest | Eventos | 0 | 0 |
| latest | Vigência do capital | 0 | 0 |
| latest | Companhias no escopo | 1219 | 1219 |
| latest | FCF + identidade + quantidades + preços | 84 | 92 |
| latest | Yields completos | 0 | 0 |
| latest | Capitalizações completas | 0 | 0 |

[Comparação por universo CVM, ações identificadas e elegíveis](evidencias/etapa9/coverage_comparison.csv). A [matriz completa](evidencias/etapa9/matrix_after_current.csv) conserva observações separadas de bloqueios e não trata todo item de classificação como pendência financeira.

## Correção de Smart Fit e alcance da política

| Cenário | Fase | FCO BRL | CAPEX BRL | FCF BRL | Capitalização BRL | Yield |
| --- | --- | --- | --- | --- | --- | --- |
| current | antes | R$ 2.092.680.000,00 | R$ 16.208.000,00 | R$ 2.076.472.000,00 | R$ 13.915.860.818,84 | 14.92162093% |
| current | depois | R$ 2.092.680.000,00 | R$ 2.339.120.000,00 | R$ -246.440.000,00 | R$ 13.915.860.818,84 | -1.77092889% |

| Cenário | Fase | FCO BRL | CAPEX BRL | FCF BRL | Capitalização BRL | Yield |
| --- | --- | --- | --- | --- | --- | --- |
| latest | antes | R$ 2.092.680.000,00 | R$ 16.208.000,00 | R$ 2.076.472.000,00 | pendente | pendente |
| latest | depois | R$ 2.092.680.000,00 | R$ 2.339.120.000,00 | R$ -246.440.000,00 | pendente | pendente |

A conta 6.02.01 foi aberta em imobilizado de caixa e custos diretos iniciais de direito de uso, sem alterar o valor bruto CVM. O CAPEX principal inclui imobilizado e intangível de caixa; custos iniciais ROU continuam identificados e fora dessa política. A alternativa que os inclui soma R$ 41.307.000,00 ao CAPEX e está explicitada na [memória](evidencias/etapa9/memorias/current_07594978000178.md). Preservação da capitalização retrospectiva e seus componentes: **Sim**. Pagamento do passivo de arrendamento e adição ROU sem caixa são fatos diferentes, sem dupla dedução. [Conciliação anual e fontes](evidencias/etapa9/smartfit/reference_reconciliation.json), [metodologia](METODOLOGIA.md).

A correção reutilizável impede excluir integralmente uma rubrica mista apenas por conter “arrendamento” ou “investimentos”. As aberturas exigem documento, versão, coluna, período, unidade e soma exata dos componentes. Unifique inclui R$ 12.918.000,00 pagos por carteiras e ativos operacionais, preservando juros e principal societário separados; o saldo ou preço total de uma transação não substitui seu pagamento anual. [Memória Unifique](evidencias/etapa9/memorias/current_02255187000108.md).

Rumo, suas quatro malhas e as duas Cosan tiveram revisões vinculadas às fontes preservadas. Quando os mesmos componentes de caixa continuaram comprovados, os valores foram mantidos; a mudança de método não foi contada como novo FCF. O parser legado distingue o envelope público do ZIP interno e exige as provas de identidade, escala e seis quantidades: reconhecer o formato não dispensa esses requisitos. [Pesquisa contábil](evidencias/etapa9/accounting/RESEARCH.md), [pesquisa de cobertura](evidencias/etapa9/coverage/RESEARCH.md), [diagnóstico do formato legado](evidencias/etapa9/capital/LEGACY_XML.md).

## Resultados anteriores e novos

| Coorte | Preservados por assinatura financeira | Corrigidos | Retirados |
| --- | --- | --- | --- |
| Yields da base da etapa 9 | 71 | 1 | 0 |
| Coorte original da base da etapa 8 | 17 | 0 | 0 |

As assinaturas comparam documento, demonstração, período, FCO, CAPEX, FCF, classes, quantidades, posições, preços, capitalização e yield. Igualdade desses componentes comprova preservação do resultado, sem certificar independentemente a natureza econômica de todas as contas das companhias. [Coorte da etapa 9](evidencias/etapa9/old72_comparison.csv), [coorte original](evidencias/etapa9/original17_comparison.csv), [alterações por CNPJ](evidencias/etapa9/changes.json).

| Nova entrada / ativos | Referência / DFP | FCO BRL | CAPEX BRL | FCF BRL | Capitalização BRL | Yield / memória |
| --- | --- | --- | --- | --- | --- | --- |
| METALFRIO SOLUTIONS S.A. / FRIO3 | 2025-12-31 / 155550 v1 | R$ 165.581.000,00 | R$ 78.489.000,00 | R$ 87.092.000,00 | R$ 1.340.171.495,19 | [6.49857129%](evidencias/etapa9/memorias/current_04821041000108.md) |
| EMPREENDIMENTOS PAGUE MENOS S.A. / PGMN3 | 2025-12-31 / 154977 v1 | R$ 200.372.000,00 | R$ 261.428.000,00 | R$ -61.056.000,00 | R$ 4.017.013.356,57 | [-1.51993520%](evidencias/etapa9/memorias/current_06626253000151.md) |
| CIA ESTADUAL DE DISTRIB ENER ELET-CEEE-D / CEED3, CEED4 | 2025-12-31 / 155697 v1 | R$ -672.526.000,00 | R$ 1.250.016.000,00 | R$ -1.922.542.000,00 | R$ 612.693.965,21 | [-313.78503938%](evidencias/etapa9/memorias/current_08467115000100.md) |
| QUALICORP CONSULTORIA E CORRETORA DE SEGUROS S.A. / QUAL3 | 2025-12-31 / 154937 v1 | R$ 286.480.000,00 | R$ 182.187.000,00 | R$ 104.293.000,00 | R$ 645.519.196,14 | [16.15645214%](evidencias/etapa9/memorias/current_11992680000193.md) |
| VALID SOLUÇÕES S.A. / VLID3 | 2025-12-31 / 155901 v3 | R$ 440.704.000,00 | R$ 127.547.000,00 | R$ 313.157.000,00 | R$ 1.679.042.793,07 | [18.65092428%](evidencias/etapa9/memorias/current_33113309000147.md) |
| SAO MARTINHO S.A. / SMTO3 | 2026-03-31 / 157941 v1 | R$ 3.224.879.000,00 | R$ 2.626.198.000,00 | R$ 598.681.000,00 | R$ 6.842.794.015,46 | [8.74907236%](evidencias/etapa9/memorias/current_51466860000156.md) |
| ROMI S.A. / ROMI3 | 2025-12-31 / 154585 v2 | R$ 178.239.000,00 | R$ 186.005.000,00 | R$ -7.766.000,00 | R$ 747.229.433,59 | [-1.03930595%](evidencias/etapa9/memorias/current_56720428000163.md) |
| CIA GAS DE SAO PAULO - COMGAS / CGAS3, CGAS5 | 2025-12-31 / 155069 v1 | R$ 3.514.036.000,00 | R$ 1.452.748.000,00 | R$ 2.061.288.000,00 | R$ 16.210.680.566,22 | [12.71561667%](evidencias/etapa9/memorias/current_61856571000117.md) |
| LUPATECH S.A / LUPA3 | 2025-12-31 / 156474 v1 | R$ 11.549.000,00 | R$ 5.041.000,00 | R$ 6.508.000,00 | R$ 46.687.694,00 | [13.93943338%](evidencias/etapa9/memorias/current_89463822000112.md) |

Novas entradas completas: **9**. Novos FCFs: **15 companhias**, **30 contextos/cenários**; FCFs anteriormente disponíveis que ficaram bloqueados: **2 contextos/cenários**. A contagem bruta dos dois cenários pode conter a mesma companhia duas vezes; os arquivos registram cenário e documento. [Novos FCFs](evidencias/etapa9/new_fcfs.csv), [FCFs retirados](evidencias/etapa9/withdrawn_fcfs.csv), [todas as memórias](MEMORIAS_REAIS.md). FCF negativo permanece negativo.

## Capital, eventos e impedimentos específicos

| Companhia / CNPJ | FCF | Capitalização | Yield | Informação que ainda falta |
| --- | --- | --- | --- | --- |
| ENERGISA S.A. / 00864214000106 | R$ 421.394.000,00 | pendente | pendente | Evidência das alterações ou invariância de emitidas e tesouraria, por classe, somente entre a posição e o pregão utilizados; aprovação ou divulgação não substitui vigência efetiva.; Distinguir documentalmente quais ações foram alienadas na nota27.2(1), sua titularidade e data efetiva; se foremENGI, conciliar quantidades por classe até30/12. O individual990232p1–5 é de controladas, não livro de próprias da emissora. Sem isso não se afirma que toda alteração anual foi só bonif… |
| EQUATORIAL S.A. / 03220438000173 | R$ -4.121.515.000,00 | pendente | pendente | Evidência das alterações ou invariância de emitidas e tesouraria, por classe, somente entre a posição e o pregão utilizados; aprovação ou divulgação não substitui vigência efetiva.; Conciliação ou retificação que explique a diferença116.693 por titularidade/competência e eventuais transferências, com quantidade e dia efetivo. Não substituir a nota por ledger sem resolver o conflito.; Quantidades exatas emitidas/próprias por classe e data; retificação ou conciliação específic… |
| PETRORECÔNCAVO S.A. / 03342704000130 | R$ -134.914.000,00 | pendente | pendente | Evidência das alterações ou invariância de emitidas e tesouraria, por classe, somente entre a posição e o pregão utilizados; aprovação ou divulgação não substitui vigência efetiva.; Datas efetivas e escopo das compras/entregas de próprias que determinem o saldo no fechamento30/12, ou livro próprio da emissora para dezembro com evolução completa. |
| TECHNOS S.A. / 09295063000197 | R$ 14.496.000,00 | pendente | pendente | Evidência das alterações ou invariância de emitidas e tesouraria, por classe, somente entre a posição e o pregão utilizados; aprovação ou divulgação não substitui vigência efetiva.; Retificação ou reconciliação da propriedade/competência das14.960 ações, com data de transferência e relação com o matching de janeiro. Não é diferença aceitável por materialidade.; Quantidades exatas emitidas/próprias por classe e data; retificação ou conciliação específica de fontes conflitante… |
| GERDAU S.A. / 33611500000119 | R$ 1.134.613.000,00 | pendente | pendente | Evidência das alterações ou invariância de emitidas e tesouraria, por classe, somente entre a posição e o pregão utilizados; aprovação ou divulgação não substitui vigência efetiva.; Conciliar a diferença exata1PN e a titularidade da entrega41.945 em31/12. A posição no fechamento30/12 depende de reverter apenas eventos comprovados, sem escolher arbitrariamente uma das fontes finais.; Quantidades exatas emitidas/próprias por classe e data; retificação ou conciliação específica… |
| AZEVEDO & TRAVASSOS ENERGIA S.A. / 52017473000103 | pendente | R$ 139.028.856,16 | pendente | A rubrica6.02.01 agrega investimentos, imobilizado e intangível65.768MIL e requer revisão contábil independente; ponte de capital não libera por si só oFCF/yield. Aviso933641 teve duas respostas nãoPDF, preservadas.; Obter abertura documental de natureza e caixa da rubrica anual, com coluna, período e unidade compatíveis. |
| AZEVEDO E TRAVASSOS S.A. / 61351532000168 | R$ -687.824.000,00 | pendente | pendente | Evidência das alterações ou invariância de emitidas e tesouraria, por classe, somente entre a posição e o pregão utilizados; aprovação ou divulgação não substitui vigência efetiva.; Comprovação de subscrição/integralização/registro efetivos das1ON+2PN antes do fechamento30/12, ou posição exata de30/12/retificação. Não substituir pela data de aprovação14/11. |
| REDE ENERGIA PARTICIPAÇÕES S.A. / 61584140000149 | R$ 14.286.000,00 | pendente | pendente | Evidência das alterações ou invariância de emitidas e tesouraria, por classe, somente entre a posição e o pregão utilizados; aprovação ou divulgação não substitui vigência efetiva.; Quantidade de novas ações subscritas/integralizadas/creditadas até o pregão30/12 e vigência, ou documento que condicione a existência das ações à homologação posterior e reconcilie recibos/direitos com o preço. Não usar capital pós-aumento inteiro pela aprovação. |
| LUPATECH S.A / 89463822000112 | R$ 6.508.000,00 | R$ 46.687.694,00 | 13.93943338% |  |
| DIMED S.A. DISTRIBUIDORA DE MEDICAMENTOS / 92665611000177 | R$ 313.018.000,00 | pendente | pendente | Evidência das alterações ou invariância de emitidas e tesouraria, por classe, somente entre a posição e o pregão utilizados; aprovação ou divulgação não substitui vigência efetiva.; Reconciliação da diferença1.521.868, escopo de ações custodiadas/beneficiários e datas efetivas, ou retificação formal de uma das fontes. Preservar ambas como contraprovas.; Quantidades exatas emitidas/próprias por classe e data; retificação ou conciliação específica de fontes conflitantes, sem t… |

Lupatech e AZTE receberam pontes de capital documentadas com atos já efetivos e demonstrações anuais completas. Isso não resolve automaticamente o numerador: na AZTE, os R$ 65.768.000,00 de aquisições agregadas a investimentos continuam sem abertura suficiente. São Martinho tem revisão dos pagamentos de plantio/tratos e Nova Egito; TIM conserva as rubricas ainda não conciliadas, conforme a execução e sua memória. [Coorte original por cenário](evidencias/etapa9/original_candidates_after.csv), [pesquisa individual de capital](evidencias/etapa9/capital/RESEARCH.md).

| Capitalização completa sem yield | Documento / referência | FCO BRL | CAPEX BRL | Requisitos que faltam |
| --- | --- | --- | --- | --- |
| TIM S.A. | 154688 / 2025-12-31 | R$ 13.440.069.000,00 | R$ 4.541.495.000,00 | capex_ambiguo:6.02.04 |
| AZEVEDO & TRAVASSOS ENERGIA S.A. | 155963 / 2025-12-31 | R$ -37.807.000,00 | pendente | A rubrica6.02.01 agrega investimentos, imobilizado e intangível65.768MIL e requer revisão contábil independente; ponte de capital não libera por si só oFCF/yield. Aviso933641 teve duas respostas nãoPDF, preservadas. |

Pague Menos usa somente ações emitidas/integralizadas: os recibos condicionais são instrumentos separados, e a homologação de 24/02/2026 não foi antecipada ao fechamento de 30/12/2025. O preço EX-JCP/EX-direitos é preservado; não se somam as novas ações futuras nem se apresenta capital totalmente diluído. [Decisão de escopo e fontes](evidencias/etapa9/capital/pgmn_scope_decision.json).

Foram registrados oito pontos quantitativos de contraprova para sete companhias, com as fontes simultâneas preservadas. Technos, Dimed, Equatorial, Gerdau, Armac, Bemobi e CVC conservam os conflitos efetivamente existentes; a diferença de uma ação não recebe tolerância. B3, Banco do Brasil, Gafisa e outros conflitos já conhecidos permanecem expostos na matriz. [Contraprovas originais](evidencias/etapa9/capital/quantity_counterevidence.json), [novas contraprovas](evidencias/etapa9/capital/new_quantity_counterevidence.json).

Armac permanece bloqueada: FCO de 450.644 MIL no CSV e na DFC padronizada versus 450.645 MIL nas duas versões anuais completas do mesmo escopo. O valor bruto de 450.644 MIL não foi substituído nem tolerado; CAPEX de 7 MIL e a decisão sobre o caixa da Termov não eliminam essa divergência. Há também conflito de próprias e uma transferência em 31/12. [Memória e contraprovas](evidencias/etapa9/memorias/current_00242184000104.md). Padtec conserva o conflito UNIDADE/MIL; Mitre precisa vincular o caixa de sua rubrica ao evento e escopo; TOTVS precisa reconciliar o caixa de operações descontinuadas, sem excluir um agregado pelo nome da sociedade. [Casos contábeis restantes](evidencias/etapa9/coverage/remaining_case_reviews.json).

## Último fechamento e datas efetivamente utilizadas

Data solicitada: **2026-11-15**. Execução de `2026-11-15T06:39:41.262009+00:00` a `2026-11-15T06:40:06.767073+00:00`. O pregão e a coleta são registrados individualmente, sem corte fixo em 12/11.

| Cenário | Pregão observado | Classes |
| --- | --- | --- |
| current | 2025-12-30 | 341 |
| current | 2026-02-27 | 1 |
| current | 2026-03-31 | 2 |
| current | 2026-06-30 | 1 |
| current | ausente | 75 |
| latest | 2026-11-12 | 207 |
| latest | 2026-11-13 | 164 |
| latest | ausente | 60 |

[Pedido, pregão, coleta, moeda, ajustes, posição e fonte por classe](evidencias/etapa9/market_dates.csv). Um snapshot histórico reutilizado mantém sua coleta original. As 84 candidatas da investigação de capital do último fechamento foram examinadas em [registros individuais](evidencias/etapa9/capital/latest_b3/review.json); suas 99 classes usam o pregão efetivamente preservado na base investigada. Esses números identificam a coorte de pesquisa, sem substituir a cobertura da execução final. Título B3 de capital, recebimento cadastral, percentual de tesouraria e resposta vazia não viraram prova de quantidade/vigência. As diferenças auxiliares de emitidas são pistas datadas, não conflitos simultâneos presumidos nem saldos automaticamente aplicáveis.

## Pendências e validação

| Causa principal entre elegíveis | Retrospectivo | Último fechamento |
| --- | --- | --- |
| Documento e demonstração anual | 2 | 2 |
| FCO e CAPEX anuais | 163 | 163 |
| Quantidades, classes e escala | 43 | 48 |
| Preços compatíveis | 13 | 14 |
| Eventos no intervalo efetivo | 7 | 92 |
| Indicador completo | 81 | 0 |

[Resumo consultável das pendências](evidencias/etapa9/pending_by_company.md), [resumo CSV](evidencias/etapa9/pending_summary.csv), [diagnóstico integral por companhia/cenário](evidencias/etapa9/pending_by_company.csv), [fila deduplicada final](evidencias/etapa9/queue_final.csv). Requisito financeiro legítimo, limitação de fonte/fornecedor e erro de implementação corrigido são tratados separadamente; nenhuma validação foi removida para produzir resultados.

[Validação e seus limites](VALIDACAO.md). A integridade de arquivos e o recálculo aritmético têm alcance diferente da interpretação econômica das fontes. A revisão dirigida tem companhias, documentos e páginas próprios; nenhum total de testes certifica todas as DFCs. Baselines, originais, fontes e execuções intermediárias foram preservados e são identificados por hash.
