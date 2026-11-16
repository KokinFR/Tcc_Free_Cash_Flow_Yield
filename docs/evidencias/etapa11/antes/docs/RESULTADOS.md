# Ampliação documentada do FCF Yield - etapa 10

O retrospectivo passou de **517 FCFs, 83 capitalizações e 81 yields** para **526 FCFs, 90 capitalizações e 88 yields**. O último fechamento contém **0 yields completos**. As contagens vêm dos runs preservados; não são metas.

Baseline: `current: 20261115T033937_36481ffc`, `latest: 20261115T034006_58923370`. Par final: `current: 20261115T083709_7327e5f0`, `latest: 20261115T083740_ebceb69b`. [Lotes e comparação estruturada](evidencias/etapa10/comparison.json). O retrospectivo usa a referência anual para preço/capital; não alega que o documento já era conhecido naquela data.

| Cenário | Medida no universo CVM consultável | Antes | Depois |
| --- | --- | --- | --- |
| current | FCF anual disponível | 517 | 526 |
| current | Identidade | 316 | 316 |
| current | Quantidades | 167 | 166 |
| current | Preços | 259 | 259 |
| current | Eventos | 84 | 91 |
| current | Vigência do capital | 167 | 166 |
| current | Companhias no escopo | 1219 | 1219 |
| current | FCF + identidade + quantidades + preços | 88 | 96 |
| current | Yields completos | 81 | 88 |
| current | Capitalizações completas | 83 | 90 |
| latest | FCF anual disponível | 517 | 526 |
| latest | Identidade | 323 | 323 |
| latest | Quantidades | 169 | 168 |
| latest | Preços | 277 | 277 |
| latest | Eventos | 0 | 0 |
| latest | Vigência do capital | 0 | 0 |
| latest | Companhias no escopo | 1219 | 1219 |
| latest | FCF + identidade + quantidades + preços | 92 | 100 |
| latest | Yields completos | 0 | 0 |
| latest | Capitalizações completas | 0 | 0 |

| Cenário | Universo | Antes: yields / denominador | Antes: cobertura | Depois: yields / denominador | Depois: cobertura |
| --- | --- | --- | --- | --- | --- |
| current | cvm | 81 / 1219 | 6.64479081% | 88 / 1219 | 7.21903199% |
| current | b3 | 81 / 316 | 25.63291139% | 88 / 316 | 27.84810127% |
| current | eligible | 81 / 309 | 26.21359223% | 88 / 309 | 28.47896440% |
| latest | cvm | 0 / 1219 | 0.00000000% | 0 / 1219 | 0.00000000% |
| latest | b3 | 0 / 323 | 0.00000000% | 0 / 323 | 0.00000000% |
| latest | eligible | 0 / 319 | 0.00000000% | 0 / 319 | 0.00000000% |

O universo histórico consultável, ações com identidade e companhias elegíveis têm denominadores próprios. [Contagens e taxas por requisito](evidencias/etapa10/coverage_comparison.csv), [matriz retrospectiva](evidencias/etapa10/matrix_after_current.csv), [matriz do último fechamento](evidencias/etapa10/matrix_after_latest.csv).

## Entradas, correções e preservação

| Coorte | Preservadas por assinatura | Corrigidas | Retiradas |
| --- | --- | --- | --- |
| Yields retrospectivos do baseline da etapa 10 | 81 | 0 | 0 |
| Coorte original da etapa 8 | 17 | 0 | 0 |

[Coorte anterior](evidencias/etapa10/old81_comparison.csv), [coorte original](evidencias/etapa10/original17_comparison.csv), [comparação financeira de todos os CNPJs](evidencias/etapa10/financial_by_company.csv), [alterações](evidencias/etapa10/changes.json). Assinaturas incluem documento, demonstração, período, FCO/CAPEX/FCF, classes, quantidades, posições, preços, capitalização e yield; igualdade comprova preservação desses fatos.

| Nova entrada / cenário | Ativos / documento anual | FCO BRL | CAPEX BRL | FCF BRL | Capitalização BRL | Yield / memória |
| --- | --- | --- | --- | --- | --- | --- |
| UNIFIQUE TELECOMUNICAÇÕES S.A. / current | FIQE3 / 155459 v1 / 2025-12-31 | R$ 553.791.000,00 | R$ 352.751.000,00 | R$ 201.040.000,00 | R$ 1.930.563.673,09 | [10.41353895%](evidencias/etapa10/memorias/current_02255187000108.md) |
| CPFL ENERGIA S.A. / current | CPFE3 / 155108 v1 / 2025-12-31 | R$ 7.162.797.000,00 | R$ 5.354.352.000,00 | R$ 1.808.445.000,00 | R$ 61.403.640.162,52 | [2.94517556%](evidencias/etapa10/memorias/current_02429144000193.md) |
| OCEANPACT SERVIÇOS MARITIMOS S.A. / current | OPCT3 / 155072 v1 / 2025-12-31 | R$ 401.422.000,00 | R$ 480.119.000,00 | R$ -78.697.000,00 | R$ 1.684.485.094,83 | [-4.67187274%](evidencias/etapa10/memorias/current_09114805000130.md) |
| CM HOSPITALAR S.A / current | VVEO3 / 155992 v2 / 2025-12-31 | R$ 276.580.000,00 | R$ 151.317.000,00 | R$ 125.263.000,00 | R$ 448.447.783,81 | [27.93257198%](evidencias/etapa10/memorias/current_12420164000157.md) |
| CIA FERRO LIGAS DA BAHIA - FERBASA / current | FESA3, FESA4 / 155153 v1 / 2025-12-31 | R$ 403.186.000,00 | R$ 300.116.000,00 | R$ 103.070.000,00 | R$ 2.848.152.465,91 | [3.61883717%](evidencias/etapa10/memorias/current_15141799000103.md) |
| DIAGNOSTICOS DA AMERICA S.A. / current | DASA3 / 155752 v1 / 2025-12-31 | R$ -36.349.000,00 | R$ 290.297.000,00 | R$ -326.646.000,00 | R$ 5.673.976.373,00 | [-5.75691505%](evidencias/etapa10/memorias/current_61486650000183.md) |
| INTELBRAS S.A. IND. DE TELECOMUNICAÇÃO ELETRÔNICA BRASILEIRA / current | INTB3 / 154903 v1 / 2025-12-31 | R$ 920.024.000,00 | R$ 100.149.000,00 | R$ 819.875.000,00 | R$ 3.799.739.379,74 | [21.57713775%](evidencias/etapa10/memorias/current_82901000000127.md) |

Novas entradas completas: **7 contextos/cenários**; novos FCFs: **9 companhias / 18 contextos**; FCFs retirados: **0 contextos**. A mesma companhia pode ocorrer nos dois cenários. [Novos FCFs](evidencias/etapa10/new_fcfs.csv), [retiradas e seus impedimentos](evidencias/etapa10/withdrawn_fcfs.csv), [resultados completos](evidencias/etapa10/complete_results.csv). FCF negativo permanece no ranking bruto.

## Smart Fit e política preservada

| Cenário | Fase | FCO BRL | CAPEX BRL | FCF BRL | Capitalização BRL | Yield |
| --- | --- | --- | --- | --- | --- | --- |
| current | antes | R$ 2.092.680.000,00 | R$ 2.339.120.000,00 | R$ -246.440.000,00 | R$ 13.915.860.818,84 | -1.77092889% |
| current | depois | R$ 2.092.680.000,00 | R$ 2.339.120.000,00 | R$ -246.440.000,00 | R$ 13.915.860.818,84 | -1.77092889% |
| latest | antes | R$ 2.092.680.000,00 | R$ 2.339.120.000,00 | R$ -246.440.000,00 | pendente | pendente |
| latest | depois | R$ 2.092.680.000,00 | R$ 2.339.120.000,00 | R$ -246.440.000,00 | pendente | pendente |

A rubrica original da Smart Fit permanece preservada e a abertura documental separa o imobilizado de caixa dos custos diretos iniciais de direito de uso. A política principal inclui o intangível uma vez. [Memória e alternativa de política](evidencias/etapa10/memorias/current_07594978000178.md), [metodologia](METODOLOGIA.md). Adição patrimonial, pagamento do passivo de arrendamento e desembolso de CAPEX têm escopos distintos.

## Prioridades documentais

| Companhia / CNPJ | Cenário | FCF BRL | Capitalização BRL | Yield | Informação específica ainda necessária |
| --- | --- | --- | --- | --- | --- |
| ENERGISA S.A. / 00864214000106 | current | R$ 421.394.000,00 | pendente | pendente | Identificar o emissor e titular do lote associado à reversão42.280MIL e a data efetiva de alienação; se foremENGI próprias, obter quantidadesON/PN e transferência até o fechamento30/12. Se forem de investida, demonstrar essa ligação por documento, não pela semelhança com transações de dezembro.; Evidência das alterações ou invariância de emitidas e tesouraria, por classe, somente entre a posição e o pregão utilizados; aprovação ou divulgação não substitui vigência efetiva. |
| UNIFIQUE TELECOMUNICAÇÕES S.A. / 02255187000108 | current | R$ 201.040.000,00 | R$ 1.930.563.673,09 | 10.41353895% | Requisitos completos nesta execução. |
| TIM S.A. / 02421421000111 | current | pendente | R$ 50.974.181.991,48 | pendente | Abertura da emissora que vincule todos os componentes brutos de caixa, com seus sinais, à rubrica6.02.04 da DFC individual anual2025, emREAL/MIL.; Obter abertura documental de natureza e caixa da rubrica anual, com coluna, período e unidade compatíveis. |
| PETRORECÔNCAVO S.A. / 03342704000130 | current | R$ -134.914.000,00 | pendente | pendente | Data efetiva de transferência das166ON residuais doILP2023 no4T2025 ou livro próprio completo de dezembro que exclua31/12 e reconcilie494.198ON. Não voltar a exigir datas de todas498.000 compras: os totais brutos anuais e9M já as situam antes do intervalo, sem usar simples igualdade de saldos finais.; Evidência das alterações ou invariância de emitidas e tesouraria, por classe, somente entre a posição e o pregão utilizados; aprovação ou divulgação não substitui vigência efetiva. |
| AZEVEDO & TRAVASSOS ENERGIA S.A. / 52017473000103 | current | pendente | R$ 139.028.856,16 | pendente | Conciliação anual completa entre caixa e transações sem caixa, abertura da rubrica mista de investimentos por natureza econômica e vínculo dos passivos convertidos às rubricas originais da DFC.; A rubrica6.02.01 agrega investimentos, imobilizado e intangível65.768MIL e requer revisão contábil independente; ponte de capital não libera por si só oFCF/yield. Aviso933641 teve duas respostas nãoPDF, preservadas.; Obter abertura documental de natureza e caixa da rubrica anual, com coluna, período e unidade compatíveis. |
| AZEVEDO E TRAVASSOS S.A. / 61351532000168 | current | R$ -687.824.000,00 | pendente | pendente | Documento de liquidação, subscrição/integralização ou registro das1ON+2PN do exercício04–26/09, com eficácia até30/12, ou posição exata de30/12. Não substituir a evidência pelo simples carimbo da aprovação/homologação14/11. CNPJ61.351.532/0001-68/AZEV, distinto deAZTE.; Integralizacao ou registro efetivo ate30/12/2025 das1ON+2PN do exercicioAZEV11 de04-26/09, ou posicao propria de30/12 porclasse; o aviso975146v2 nao fecha essa data.; Evidência das alterações ou invariância de emitidas e tesouraria, por classe, somente entre a posição e o pregão utilizados; aprovação ou divulgação não substitui vigência efetiva. |
| REDE ENERGIA PARTICIPAÇÕES S.A. / 61584140000149 | current | R$ 14.286.000,00 | pendente | pendente | Identificar quantidade efetivamente subscrita/integralizada/creditada até30/12 e seu lote/titularEPM/minoritários, ou ato inequívoco de que a existência de todas457.880.865 só ocorreu depois do intervalo. Conciliar a base do preçoREDE3 jáex-direitos22/12 com os recibos não negociáveis; não multiplicar automaticamente pelo aumento integral.; Evidência das alterações ou invariância de emitidas e tesouraria, por classe, somente entre a posição e o pregão utilizados; aprovação ou divulgação não substitui vigência efetiva. |
| DOHLER S.A. / 84683408000103 | current | R$ 35.363.000,00 | pendente | pendente | Livro próprio ou relação datada das comprasPN que compõem443.193 até30/12 e cobertura das demais transferências no intervalo30–31/12. AON pode ter prova de emitidas/zero pela anual, mas não libera a companhia comPN pendente; compras do conselho fiscal não equivalem a compras da emissora.; Evidência das alterações ou invariância de emitidas e tesouraria, por classe, somente entre a posição e o pregão utilizados; aprovação ou divulgação não substitui vigência efetiva. |
| MUNDIAL S.A. - PRODUTOS DE CONSUMO / 88610191000154 | current | R$ -37.551.000,00 | pendente | pendente | Confirmação explícita de inexistência de operações próprias em dezembro ou livro com saldos e movimentos datados até30/12 de3.064ON. A constância do custo−36MIL e médiaEPS igual ao saldo final não eliminam, sozinhas, possível movimentação compensada.; Evidência das alterações ou invariância de emitidas e tesouraria, por classe, somente entre a posição e o pregão utilizados; aprovação ou divulgação não substitui vigência efetiva. |
| ENERGISA S.A. / 00864214000106 | latest | R$ 421.394.000,00 | pendente | pendente | Emitidas exatas de ON com vigência compatível ao pregão 2026-11-13; o formulário de próprias não comprova emitidas.; Formulário/livro da própria emissora e quantidades exatas ON entre 2026-09-30 e 2026-11-13; os titulares diferentes e consolidado sem escopo próprio não são tesouraria da emissora.; Emitidas exatas de PN com vigência compatível ao pregão 2026-11-13; o formulário de próprias não comprova emitidas.; Formulário/livro da própria emissora e quantidades exatas PN entre 2026-09-30 e 2026-11-13; os titulares diferentes e consolidado sem escopo próprio não são tesouraria da emissora.; Evidência das alterações ou invariância de emitidas e tesouraria, por classe, somente entre a posição… |
| UNIFIQUE TELECOMUNICAÇÕES S.A. / 02255187000108 | latest | R$ 201.040.000,00 | pendente | pendente | Emitidas exatas de ON com vigência compatível ao pregão 2026-11-12; o formulário de próprias não comprova emitidas.; Evolução completa de próprias ON entre 2026-11-01 e 2026-11-12, partindo de 9642952 no fechamento de 2026-10-31. O mês anterior não cobre esse intervalo.; Evidência das alterações ou invariância de emitidas e tesouraria, por classe, somente entre a posição e o pregão utilizados; aprovação ou divulgação não substitui vigência efetiva.; Posição total emitida e em tesouraria por classe no pregão, ou posição anterior conciliada até ele com quantidades exatas e fontes próprias. |
| TIM S.A. / 02421421000111 | latest | pendente | pendente | pendente | Abertura da emissora que vincule todos os componentes brutos de caixa, com seus sinais, à rubrica6.02.04 da DFC individual anual2025, emREAL/MIL.; Evidência das alterações ou invariância de emitidas e tesouraria, por classe, somente entre a posição e o pregão utilizados; aprovação ou divulgação não substitui vigência efetiva.; Posição total emitida e em tesouraria por classe no pregão, ou posição anterior conciliada até ele com quantidades exatas e fontes próprias.; Obter abertura documental de natureza e caixa da rubrica anual, com coluna, período e unidade compatíveis. |
| PETRORECÔNCAVO S.A. / 03342704000130 | latest | R$ -134.914.000,00 | pendente | pendente | Emitidas exatas de ON com vigência compatível ao pregão 2026-11-13; o formulário de próprias não comprova emitidas.; Formulário/livro da própria emissora e quantidades exatas ON entre 2026-09-30 e 2026-11-13; os titulares diferentes e consolidado sem escopo próprio não são tesouraria da emissora.; Evidência das alterações ou invariância de emitidas e tesouraria, por classe, somente entre a posição e o pregão utilizados; aprovação ou divulgação não substitui vigência efetiva.; Posição total emitida e em tesouraria por classe no pregão, ou posição anterior conciliada até ele com quantidades exatas e fontes próprias. |
| AZEVEDO & TRAVASSOS ENERGIA S.A. / 52017473000103 | latest | pendente | pendente | pendente | Conciliação anual completa entre caixa e transações sem caixa, abertura da rubrica mista de investimentos por natureza econômica e vínculo dos passivos convertidos às rubricas originais da DFC.; Evidência das alterações ou invariância de emitidas e tesouraria, por classe, somente entre a posição e o pregão utilizados; aprovação ou divulgação não substitui vigência efetiva.; Posição total emitida e em tesouraria por classe no pregão, ou posição anterior conciliada até ele com quantidades exatas e fontes próprias.; Conciliar emitidas e próprias deON/AZTE3 entre posição2025-12-31 (339094779emitidas/0próprias) e fechamento2026-11-13, com atos efetivos e livro próprio/movimentação datada de todo… |
| AZEVEDO E TRAVASSOS S.A. / 61351532000168 | latest | R$ -687.824.000,00 | pendente | pendente | Emitidas exatas de ON com vigência compatível ao pregão 2026-11-13; o formulário de próprias não comprova emitidas.; Formulário/livro da própria emissora e quantidades exatas ON entre 2026-06-30 e 2026-11-13; os titulares diferentes e consolidado sem escopo próprio não são tesouraria da emissora.; Emitidas exatas de PN com vigência compatível ao pregão 2026-11-13; o formulário de próprias não comprova emitidas.; Formulário/livro da própria emissora e quantidades exatas PN entre 2026-06-30 e 2026-11-13; os titulares diferentes e consolidado sem escopo próprio não são tesouraria da emissora.; Evidência das alterações ou invariância de emitidas e tesouraria, por classe, somente entre a posição… |
| REDE ENERGIA PARTICIPAÇÕES S.A. / 61584140000149 | latest | R$ 14.286.000,00 | pendente | pendente | Emitidas exatas de ON com vigência compatível ao pregão 2026-11-13; o formulário de próprias não comprova emitidas.; Formulário/livro da própria emissora e quantidades exatas ON entre 2026-09-30 e 2026-11-13; os titulares diferentes e consolidado sem escopo próprio não são tesouraria da emissora.; Evidência das alterações ou invariância de emitidas e tesouraria, por classe, somente entre a posição e o pregão utilizados; aprovação ou divulgação não substitui vigência efetiva.; Posição total emitida e em tesouraria por classe no pregão, ou posição anterior conciliada até ele com quantidades exatas e fontes próprias. |
| DOHLER S.A. / 84683408000103 | latest | R$ 35.363.000,00 | pendente | pendente | Emitidas exatas de ON com vigência compatível ao pregão 2026-11-12; o formulário de próprias não comprova emitidas.; Formulário/livro da própria emissora e quantidades exatas ON entre 2025-12-31 e 2026-11-12; os titulares diferentes e consolidado sem escopo próprio não são tesouraria da emissora.; Emitidas exatas de PN com vigência compatível ao pregão 2026-11-12; o formulário de próprias não comprova emitidas.; Formulário/livro da própria emissora e quantidades exatas PN entre 2025-12-31 e 2026-11-12; os titulares diferentes e consolidado sem escopo próprio não são tesouraria da emissora.; Evidência das alterações ou invariância de emitidas e tesouraria, por classe, somente entre a posição… |
| MUNDIAL S.A. - PRODUTOS DE CONSUMO / 88610191000154 | latest | R$ -37.551.000,00 | pendente | pendente | Emitidas exatas de ON com vigência compatível ao pregão 2026-11-12; o formulário de próprias não comprova emitidas.; Formulário/livro da própria emissora e quantidades exatas ON entre 2025-12-31 e 2026-11-12; os titulares diferentes e consolidado sem escopo próprio não são tesouraria da emissora.; Evidência das alterações ou invariância de emitidas e tesouraria, por classe, somente entre a posição e o pregão utilizados; aprovação ou divulgação não substitui vigência efetiva.; Posição total emitida e em tesouraria por classe no pregão, ou posição anterior conciliada até ele com quantidades exatas e fontes próprias. |

AZEV/CNPJ61.351.532/0001-68 e AZTE/CNPJ52.017.473/0001-03 permanecem contextos distintos. A ponte de capital não resolve uma rubrica mista do numerador. [Sete retrospectivas e capital adicional](evidencias/etapa10/capital/RESEARCH.md), [TIM e AZTE](evidencias/etapa10/accounting/RESEARCH.md), [novas revisões contábeis](evidencias/etapa10/coverage/RESEARCH.md), [casos estruturados](evidencias/etapa10/priority_cases.json).

A classificação de Ferbasa distingue pagamentos de caixa para investimentos operacionais de ciclo longo da simples adição contábil de ativo biológico; a descrição isolada não dispensa abertura de natureza e caixa. Conflitos documentais continuam visíveis até conciliação, inclusive Armac, Equatorial, Bemobi, Technos, CVC, Gerdau e Dimed. A diferença de uma ação ou de uma unidade monetária não recebe tolerância para ampliar contagens.

A Wiz tem FCF anual disponível de R$ 498.934.000,00, mas sua capitalização permanece bloqueada pela divergência de próprias: **0 ON na DFP155497 v1 contra 137 ON no formulário próprio990545 v1**, ambos relativos à posição de 2025-12-31. O titular do formulário tem o mesmo CNPJ 42.278.473/0001-03 da emissora; o nome antigo não o transforma em uma investida. [Contraprova e fontes](evidencias/etapa10/capital/RESEARCH_v2.md).

Esse conflito de quantidades é separado dos arrendamentos: a rubrica 6.03.14 de R$ 5.588.000,00 foi mantida fora do CAPEX operacional, sem bloquear o FCF. O ponto pendente é conciliar ou retificar as quantidades próprias; a classificação de arrendamento não resolve o denominador. [Memória da Wiz](evidencias/etapa10/memorias/current_42278473000103.md).

## Último fechamento e pregões efetivos

Data solicitada: **2026-11-15**; execução de `2026-11-15T11:37:13.489939+00:00` a `2026-11-15T11:37:41.332879+00:00`.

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

| Coorte com FCF + identidade + quantidades + preços no baseline | Candidatas | Com yield no par final |
| --- | --- | --- |
| current | 7 | 1 |
| latest | 92 | 0 |

| Candidatas no par final com quatro requisitos | Sem yield | Novas fora da coorte baseline |
| --- | --- | --- |
| current | 8 | 2 |
| latest | 100 | 8 |

O dossiê individual do último fechamento examinou **92 companhias** do run `20261115T034006_58923370`, com 154 fontes mensais e 60 companhias com formulário próprio reconhecido. Esse é o escopo do conjunto documental coletado. O par final tem **8 candidatas fora desse conjunto**, identificadas na [coorte final](evidencias/etapa10/final_candidates_after.csv); a revisão individual anterior não se estende automaticamente às novas companhias comFCF.

[Datas, pedido, coleta, moeda, ajustes e fontes por classe](evidencias/etapa10/market_dates.csv), [coortes completas](evidencias/etapa10/original_candidates_after.csv), [pesquisa do último fechamento](evidencias/etapa10/latest/RESEARCH.md). Entrega, aprovação, posição, negociação, crédito e vigência são datas diferentes. Resposta vazia, ausência de split ou rótulo cadastral não comprovam invariância.

## Pendências e alcance da validação

| Causa principal entre elegíveis | Retrospectivo | Último fechamento |
| --- | --- | --- |
| Documento e demonstração anual | 2 | 2 |
| FCO e CAPEX anuais | 154 | 154 |
| Quantidades, classes e escala | 44 | 49 |
| Preços compatíveis | 13 | 14 |
| Eventos no intervalo efetivo | 8 | 100 |
| Indicador completo | 88 | 0 |

[Pendências específicas](evidencias/etapa10/pending_by_company.md), [resumo CSV](evidencias/etapa10/pending_summary.csv), [diagnóstico integral](evidencias/etapa10/pending_by_company.json), [fila final](evidencias/etapa10/queue_final.csv). Testes, hashes e recálculo aritmético têm alcance diferente da interpretação econômica de cada documento. [Validação e limites](VALIDACAO.md). Nenhuma aprovação desses controles é apresentada como certificação econômica universal do ranking.

## Implementação e alcance

O classificador exige abertura de natureza e caixa para agregados de uma entidade; nomes como “Participações” ou “Investimentos, imobilizados” não bastam para incluir ou excluir o valor inteiro. A comparação dirigida examinou 9395 contas, encontrou 11 decisões alteradas e 0 companhias com FCF disponível no baseline afetadas. [Escopo da comparação](evidencias/etapa10/classifier/scope.json), [regressões antes](evidencias/etapa10/classifier/red.txt) e [depois](evidencias/etapa10/classifier/green_final.txt).

O extrator de formulários mensais separa titulares e páginas de continuação, preserva conflitos entre saldos e declarações de operações, distingue zero de ausência e usa o mês declarado em vez da data de entrega. Foram reconhecidas posições próprias em 60 companhias; esses registros não comprovam ações emitidas nem estendem uma posição de outubro ao pregão de novembro. [Fatos extraídos](evidencias/etapa10/latest/monthly_facts.json), [auditoria por companhia](evidencias/etapa10/latest/individual_audit.json).

O registrador distingue o SHA-256 do JSON descompactado da cotação do hash físico do arquivo gzip, preservando ambos sem alterar a cotação original. Há 2 regressões específicas de integridade da fonte na suíte registrada. [Registro da suíte e hashes de implementação](evidencias/etapa10/tests_after.json).

A primeira tentativa do verificador falhou ao comparar o cabeçalho CSV por causa do BOM. A correção ajustou somente essa leitura; nenhum dado financeiro ou run foi alterado. [Tentativa preservada e diagnóstico](evidencias/etapa10/verifier_attempt1.json).

