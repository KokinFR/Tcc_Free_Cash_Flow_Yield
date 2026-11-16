# Revisão independente das evidências retrospectivas

Escopo read-only: comparação das notas anuais completas, informes individuais de dezembro/2025, metadados IPE, matriz anterior e páginas renderizadas. Não alterei propostas, fontes, código, configurações ou execuções. Os documentos integrais continuam em `../historical/`; novas renderizações da revisão estão em `review_images/`.

## Critério da conferência

O informe deve ser do próprio emissor, identificado por CNPJ do titular, e não de administrador ou controlada. Seu mês é o que está escrito no documento (`Em 12/2025`); `Data_Referencia=2025-12-01` no índice não foi usada como data pontual da posição. Todos os movimentos do mês e os saldos precisam ser coerentes com as classes e com a DFP. As notas anuais complementam a parte de emitidas; o informe da companhia, sozinho, não comprova emissões para outros acionistas.

A conclusão é limitada à invariância entre o fechamento de 30/12 e a posição de 31/12/2025. Não estende capital para 2026. Aprovação, data-com, crédito no livro do titular e eficácia global não são sinônimos.

## Casos inicialmente conferidos

| CNPJ | Conciliação documental | Conclusão restrita |
| --- | --- | --- |
| 07206816000115 — M. Dias Branco | Nota 25(a), página física 105: 339.000.000 ON; p. 106 e informe próprio: 3.616.747 ON de tesouraria. Informe de dezembro declara expressamente ausência de operações e saldo inicial igual ao final. | Fontes conjuntas sustentam o intervalo curto; quantidade de ações não recebe fator monetário MIL. A igualdade das duas datas anuais isolada não constitui regra geral. |
| 08312229000173 — EZ Tec | Nota 17(a), p. 35, detalha a bonificação que leva a 281.000.000 ON; nota 17(g), p. 36: 3.640.973 de tesouraria. Informe próprio: 2.863.400 + 777.573 = 3.640.973, crédito dia 09. | Quantidades e classe conferem. Dia 09 é movimento documentado no livro do titular, não deve ser chamado automaticamente de eficácia global. Está anterior ao intervalo 30–31. |
| 02193750000152 — Dexxos | Nota 2.4(a)/(c), p. 59: 116.481.187 ON e 6.493.280 PN; tesouraria 1.868.940 ON e 406.438 PN. Informe próprio enumera compra dia 02 e créditos de bonificação dia 23; todos os saldos finais coincidem. | ON/PNA da matriz corresponde a ON/PN documental neste caso. Dia 23 é crédito observado, não substituto automático de data ex. Não há operação posterior enumerada no informe completo do mês. |
| 12528708000107 — Aeris | Páginas físicas 93/96 conferidas visualmente: 62.120.196 ON, expressamente em unidades; 732.772 ON de tesouraria. Informe próprio declara nenhuma operação em dezembro, inicial=final. | Grupamento 20:1 foi aprovado em 11/04/2024 e passou a negociar ex em 14/05/2024, fora do corte. Transferência anual de 25.000 aos colaboradores não deve ser atribuída a dezembro contra o informe mensal. |

O relatório B3 preservado em `b3_<cnpj>_supplement.json` mostra que `lastDatePrior` é data-com: EZ Tec tem 09/12/2025 e Dexxos 19/12/2025, diferentes das datas de aprovação/crédito. Isso confirma a necessidade de manter os campos separados. Essas divergências de rótulo temporal não impedem concluir que as operações registradas terminaram antes de 30/12; impedem inventar uma data global precisa de emissão.

## Casos complementares

- **MPM Corpóreos, CNPJ 26659061000159:** p. 72 declara expressamente ausência de movimentações do capital e da quantidade de ON no exercício, total de 361.423.066; informe próprio concilia 290.681 + 2.053.000 = 2.343.681 ON de tesouraria, com última compra dia 19. Evidência forte para a invariância curta. O cabeçalho da página contém “30 de setembro”, porém o corpo, quadros e declaração fazem referência expressa a 31/12/2025; não se extrai a data do cabeçalho isolado.
- **Alpargatas, CNPJ 61079117000105:** p. 72/73 explicita 339.510.689 ON e 343.551.533 PN, tesouraria 32 ON e 5.209.466 PN. A redução de capital aprovada em setembro é expressamente sem cancelamento e sem alteração de quantidades. Informe próprio de dezembro sem operações nas duas classes, valores exatos coincidentes. A data de eficácia da redução monetária permanece desconhecida; ela não é necessária para o efeito quantitativo nulo documentado.
- **Log-In, CNPJ 42278291000124:** p. 40 informa 107.306.486 ON, 1.218.772 de tesouraria adquiridas em 2008, e capital subscrito/integralizado com contexto completo. Informe próprio de dezembro sem operações e saldos coincidentes. O limite autorizado de 135 milhões não foi tratado como emissão efetiva.
- **Raia Drogasil, CNPJ 61585865000151:** p. 86/87: total 1.752.367.344 ON e 5.103.450 de tesouraria; informe próprio da matriz (mesmo CNPJ, nome antigo Drogasil) registra crédito de 100.067 em 22/12 e saldo final coincidente. As outras páginas do informe são de controlada/filial e não devem ser somadas. Dia 22 é a data observada de crédito, não uma eficácia global presumida.
- **Azzas, CNPJ 16590234000176:** p. 113 apresenta emitidas arredondadas em milhares, 206.489 em 2024/2025; p. 115 e informe próprio corroboram tesouraria exata 4.564.391. A identidade do titular usa nome antigo Arezzo, porém o mesmo CNPJ. A igualdade arredondada, sem declaração explícita que exclua movimentação de emitidas no exercício/intervalo, não basta para descartar pequena emissão em 31/12. Recomendo manter parcial até encontrar essa abertura. Não converter 206.489 mil em novo número exato.

## DIMED: reapresentação localizada, conflito permanece

Metadados e corpo identificam a mesma companhia, ON e dezembro/2025. DFP selecionada `155509`, referência 31/12/2025, versão 1; a nota 22.2 na página física 84 também é de 2025 e separa corretamente a coluna comparativa 2024. São **1.692.866 ON** na data final; o comparativo é 1.584.230. A tabela é contagem de ações, distinta da coluna monetária.

O informe individual inicialmente baixado era versão 1, entregue em 15/01/2026: declarava nenhuma operação e saldo final **2.854.734**. Ao examinar o IPE completo, encontrei versão 2 entregue em **09/02/2026**: protocolo `009342IPE011220250288753136-90`, sequência 999462. A versão 2 foi baixada em `dimed_individual_202512_v2.pdf`, com URL e hash em seu arquivo `_meta.json`. Ela enumera compras até 30/12 e informa saldo final **3.214.734**, não 1.692.866. A reapresentação corrige a falsa ausência de operações da versão antiga, mas não resolve a divergência de posição com a DFP/nota anual.

Não encontrei erro de unidade, outro titular, outra classe ou ano que explique o conflito. O aumento de capital de 31/12 é documentado sem novas ações, mas isso não resolve a tesouraria. Não há base para escolher o valor mais conveniente ou para aprovar a invariância da quantidade da DFP.

## Technos: datas e quantidades contraditórias

DFP selecionada `155198`, referência 31/12/2025, versão 1, e informe individual próprio de dezembro concordam em **18.588 ON** de tesouraria. O índice IPE disponível tem uma única versão do informe individual desse mês, entregue em 12/01/2026; não localizei reapresentação que o substitua.

As notas anuais completas da mesma referência, entregues em 09/03/2026, página física 53, informam **3.628 ON**; p. 56 afirma transferência de **272.000 ON em 31/12/2025** por Matching. O informe mensal registra **257.040 ON em 29/12**, não 272.000 em 31/12. A diferença de 14.960 entre os saldos equivale à diferença entre as transferências; isso localiza a divergência, mas não prova sua causa. Não foi atribuída a tributo, arredondamento ou liquidação sem documento.

Além disso, o mensal registra o cancelamento em dia 09 e a nota anual menciona deliberação dia 10. Não basta trocar rótulos de aprovação e eficácia: existe também divergência de montante e um movimento da própria nota no intervalo 30–31. Deve permanecer pendente até posição/ponte consistente ou esclarecimento do emissor.

## Auditoria de versões e impedimento de acesso

`individual_version_audit.json` confronta os 14 informes individuais já baixados com os índices IPE 2025 e 2026 completos. Somente DIMED estava com versão antiga; as demais coletas correspondiam à última versão disponível nesse índice. A versão 2 DIMED foi preservada sem substituir o arquivo antigo.

Tentei também o link HTTPS direto do documento DFP selecionado da Technos, com `NumeroSequencialDocumento=155198`; a chamada atingiu timeout de leitura de 45 segundos. Esse impedimento não transforma uma fonte em inválida nem resolve a contradição. Os PDFs anuais IPE e os dados brutos DFP preservados continuam utilizáveis para documentar o conflito, mas não oferecem justificativa para eliminar a pendência.

## Parecer final dos sete casos propostos

M. Dias Branco, EZ Tec, Dexxos, Aeris, MPM Corpóreos, Alpargatas e Log-In têm, nas fontes conjuntas examinadas, suporte para uma revisão documental restrita à invariância de emitidas e tesouraria entre 30 e 31/12/2025, condicionada à coincidência exata dos valores/classes que a implementação verificará. Não há conflito de escala ou titular nesses sete casos. A revisão não declara ausência de todos os eventos do exercício; declara ausência de efeito quantitativo adicional no intervalo específico.

Azzas permanece parcial por arredondamento/abertura de emitidas insuficiente. Raia permanece uma constatação adicional de saldos e crédito anterior ao corte, a ser completada pela abertura própria do aumento de emitidas antes de ingressar na proposta. DIMED e Technos têm contradições materiais ainda não resolvidas. Não se elimina a pendência desses casos por comparação de maioria de fontes, nome ou quantidade pretendida de aprovações.

## Conferência adicional: Boa Safra

Foram lidas e conferidas visualmente as páginas físicas 186/187 do PDF anual versão 2, mais o informe individual próprio de dezembro/2025. A nota 23(a) apresenta o número de emitidas como `141.903` no contexto da apresentação anual, sem nova precisão que permita substituí-lo pelo inteiro exato. Também descreve capitalização de reservas deliberada em 31/12 por R$ 65.279 mil. O quadro é monetário e não discrimina o efeito exato dessa deliberação no número de ações.

O título que antecede a frase da página 187 é **Emissões de ações ordinárias**, não plano de opções. A frase não restringe expressamente a ausência de emissões a opções; a menção ao programa de opções aparece depois, no item de tesouraria. Entretanto, a comparação com emissão de 2024 a preço de R$16,50 permite que o trecho esteja se referindo implicitamente a emissões onerosas. Sem esclarecer esse alcance, não é rigoroso classificá-lo como contradição quantitativa comprovada com uma bonificação.

O informe individual comprova saldo de tesouraria 801.800 + crédito de 38.990 no dia 23 = 840.790 ON, por titular/CNPJ próprio. Esse crédito não fornece sozinho o total emitido exato, a data global de eficácia da bonificação ou o efeito quantitativo da capitalização aprovada em 31/12. Recomendo status parcial: falta abertura exata de emitidas e datas/efeitos pertinentes à operação de 31/12. A justificativa deve registrar ambiguidade de escopo e insuficiência de precisão temporal/quantitativa, sem declarar inexistência de ações novas a partir de uma leitura isolada da frase.

**Atualização após localização de fonte específica:** também li e conferi visualmente as páginas 3/4 de `boasafra_notice_20251215.pdf`. O aviso oficial de 15/12 apresenta 135.322.144 ON anteriores, emissão de 6.580.544 ON e novo total **141.902.688 ON**; separa aprovação em 15/12, posição de direito em 18/12, negociação ex em **19/12** e crédito em **23/12**. Esse novo documento resolve a insuficiência de precisão/data que motivou o parecer parcial anterior. Com o informe mensal completo, que encerra os movimentos em 23/12 e coincide na tesouraria de 840.790, sustenta a revisão restrita a 30–31/12, condicionada à igualdade exata com os valores da DFP.

O aumento monetário do aviso é R$65.279 mil, igual ao item anual; R$834.113 mil de capital bruto menos R$49.414 mil de custos equivale à apresentação líquida de R$784.699 mil. Não se extrai daí uma segunda emissão em 31/12. O texto ambíguo da nota anual foi preservado como ressalva de apresentação; ele não foi usado como prova de invariância, nem a data da aprovação foi usada como eficácia. Não foi atribuído ao capital nenhum número derivado do valor monetário ou do total anual arredondado.

## Conferência adicional: Vitru sem informe mensal

Lidas e conferidas visualmente as páginas físicas 20, 61, 62 e 63 do relatório anual `annual_20512706000140_202512.pdf`. O conjunto é suficiente para uma revisão documental restrita a 30–31/12/2025, sem impor informe mensal adicional:

1. A DMPL da página 20 fornece a movimentação completa do exercício 2025, sem movimento nas colunas de capital social e ações em tesouraria. O saldo monetário da tesouraria permanece R$3.825 mil; remuneração em ações gera reserva, sem transferência da tesouraria nessa demonstração.
2. A nota 19, página 61, fornece contagens inteiras exatas em 2024 e 2025: 134.172.428 ON emitidas e 519.900 ON de tesouraria. Não foi usada a apresentação arredondada `134.172 mil` do parágrafo como nova precisão.
3. A página 62 declara expressamente que a companhia não recomprou ações durante 2025. A autorização de recompra até fevereiro/2026 não foi tratada como execução.
4. A movimentação completa das opções na página 63 concilia 4.008.396 + 679.608 − 1.063.020 = 3.624.984, sem resíduo de exercício. As novas emissões/cancelamentos desse quadro são de **opções**, não novas ações/cancelamentos de ações emitidas. Com a DMPL sem movimento de tesouraria, esse quadro complementa a ausência de saída para exercício de opções.

Portanto, a conclusão decorre da abertura anual completa de movimentos, da declaração de ausência de recompras e dos saldos exatos por classe, não apenas da igualdade das pontas. A média ponderada de 133.653 mil ações na nota de lucro por ação é consistente com 134.172.428 − 519.900 = 133.652.528, mas é somente conferência auxiliar arredondada e não substitui as contagens exatas.

A revisão deve conservar o documento anual, a espécie ON, as quantidades esperadas e o intervalo 30–31/12/2025 como condições de associação. Não prova estabilidade até 12/11/2026 nem confunde data de aprovação do programa com data da posição.
