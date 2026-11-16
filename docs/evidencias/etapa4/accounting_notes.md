# Auditoria contábil da etapa 4

Data: 13/11/2026. Escopo: `src/fcf/accounting.py`, testes contábeis da etapa 4 e duas revisões documentais novas em `config/accounting_reviews.json`. Não foram alterados dados brutos, números declarados, o notebook acadêmico ou o PDF do TCC.

## Hipóteses e diagnóstico

1. **Hierarquia podia ocultar compensação de sinais. Confirmado por reprodução.** Pai zero e filhos −10/+10, todos classificados como aquisição, produziam CAPEX zero e FCF aprovado. A cobertura dos descendentes ocorria antes da verificação dos sinais. Também foi reproduzido pai −30 → filho −30 → netos −40/+10. Agora cada nó incluído é validado antes de ser marcado `covered`; compensação ou inconsistência bloqueia o CAPEX bruto.
2. **Ausência podia contaminar o registro JSON. Confirmado.** Pandas converte `None` em `NaN` em coluna numérica. O cálculo não o tratava como zero, mas `raw_value=NaN` tornava a auditoria incompatível com JSON estrito. Agora o valor ausente permanece `None`, com representação original quando aplicável. Campo necessário ausente bloqueia; fluxo explicitamente excluído não contribui para a soma, sem receber valor financeiro zero.
3. **Zero declarado estava pouco explicado. Confirmado na apresentação do registro, sem bug numérico no exemplo real.** A classificação econômica permanece registrada; zero isolado tem contribuição zero e observação. Uma rubrica explicitamente mista de aquisição e alienação continua exigindo abertura do desembolso bruto, mesmo com saldo líquido zero. A mera palavra “líquido” em um adiantamento zero não cria esse veto.
4. **A palavra “Investimentos” em alienação pura simulava aquisição. Confirmado.** “Recebimento por Venda de Investimentos / Imobilizado” era `ambiguous` porque o vocabulário de aquisição incluía INVESTIMENTO. Agora alienação pura não passa por aquisição por essa única palavra; fluxos efetivamente mistos continuam ambíguos.
5. **Overflow podia escapar quando outra pendência já existia. Confirmado.** Duas parcelas individualmente finitas podiam somar `Inf`; a checagem anterior só ocorria ao aprovar FCF. A soma agora é validada imediatamente, preservando CAPEX nulo e motivo `fluxo_nao_finito`.

## Estados e decisões

Os registros preservam `raw_value`, `scale`, `currency`, `value_brl` e `decision`. Acrescentam `value_state` (`declared_zero`, `normalized`, `missing` ou `invalid`); nas rubricas de investimento, `capex_contribution` e `observation`. `raw_representation` registra conversões de representações Pandas ou não diretamente serializáveis. `capex_contribution=0` em fluxo excluído indica contribuição à medida, não que um dado ausente foi convertido em zero.

O total 6.02 não é usado como CAPEX nem como substituto de valores detalhados. Sua ausência não impede somar detalhes válidos. Ausência em aquisição necessária impede a soma parcial. Pai e descendentes não são contados duas vezes. Zero de pai não elimina filhos não nulos; abertura explícita operacional/financeira é avaliada pelos componentes.

## Exemplo real do usuário

O exemplo FCO 5.997 MIL e CAPEX 1.038 MIL foi localizado em **2W Ecobank S.A. em Recuperação Judicial**, CNPJ 08773135000100, CVM 025224, DFP 162083, referência 31/12/2025, versão 1, recebida em 05/11/2026. A DFC consolidada completa já era aprovada antes desta etapa.

| Elemento | MIL reais | Tratamento |
|---|---:|---|
| FCO 6.01 | 5.997 | Numerador operacional |
| Aquisição de imobilizado | −1.038 | CAPEX de desembolso 1.038 |
| Resgate de aplicação 6.02.14 | 2.068 | Excluído de CAPEX |
| Investimento total 6.02 | 1.030 | −1.038 + 2.068, não substitui CAPEX |
| FCF | 4.959 | R$ 4.959.000 |

As rubricas individuais zero não o bloqueavam. O teste usa a DFC completa selecionada do ZIP público, incluindo o resgate. O caso não justifica aprovar todo emissor que contenha zeros. Evidência anterior: `accounting_2w_before.json`.

## Novos fatos documentais

### Jalles Machado — DFP 159112

[Central de resultados oficial](https://ri.jalles.com/pt/market-information/results-center), ano 2026, coluna 4T, vincula o [PDF anual de 31/03/2026, versão 1](https://d169uzu5o4xu1k.cloudfront.net/7b06dc18-6b82-48a9-9389-7996b9988cc7/2026/77c43cb8-1934-4497-8a5a-ce99b6f67863.pdf). O arquivo local `accounting_jalles_dfp_3.pdf` tem 174 páginas físicas, incluindo capa/índice adicionais; não confundir com a paginação CVM de 172.

Na página física 59, a DFC separa caixa de plantio de lavouras (314.660 MIL), imobilizado (340.507 MIL) e intangível (19.301 MIL). A nota 9, física 99, classifica lavouras no imobilizado. A nota 26, física 155, concilia **658.120 − 2.953 − 314.660 = 340.507 MIL**: o plantio foi retirado da outra rubrica de caixa do imobilizado. A soma de 314.660 uma única vez não duplica o gasto. CAPEX documentado: **674.468 MIL**; FCO preservado: **819.334 MIL**; FCF: **144.866 MIL**.

Revisão vinculada exclusivamente a CNPJ 02635522000195, documento 159112, referência 31/03/2026, versão 1, DFC_MI_con e conta 6.02.07 com descrição e valor exatos. Não foi criada regra genérica que trate cultivo corrente, produto agrícola, toda plantação ou toda adição patrimonial como CAPEX de caixa. Extrações verificáveis: `accounting_jalles_dfp_3.matches.json`.

### BrasilAgro — DFP 161221

O [20-F de 30/06/2026 na SEC](https://www.sec.gov/Archives/edgar/data/1499849/000121390026114187/ea0309497-20f_brasilagro.htm), item 5.B, identifica os 55,4 milhões como obras, benfeitorias e preparo de terras. Exclui expressamente reincorporação sem caixa de 47,1 milhões. Esses fatos sustentam a natureza física e o desembolso, separados de aplicações financeiras. A revisão limita-se à conta CVM 6.02.02, −55.398 MIL, deste documento.

A [DFC SEC em milhares de reais](https://www.sec.gov/Archives/edgar/data/1499849/000121390026114187/R7.htm) classifica os 55.398 nas operações. Conciliação preservando a origem: **FCO CVM 176.219 − 55.398 = FCO SEC 120.821 MIL**. CAPEX CVM: **63.912 + 55.398 = 119.310 MIL**; FCF: **56.909 MIL**. Equivale a 120.821 − 63.912. Substituir o FCO CVM pelo SEC e deduzir ambos os itens duplicaria a saída.

As duas revisões expiram em 13/11/2027 e exigem revalidação se documento, versão, conta, descrição ou valor mudar. A arquitetura de revisão vinculada é reutilizável; o julgamento não foi aplicado a outras empresas por semelhança de palavra.

O [CPC 03 (R2), item 16](https://www.cpc.org.br/Arquivos/Documentos/183_CPC_03_R2_rev%2024.pdf) distingue desembolsos por ativos de longo prazo de instrumentos financeiros. O [CPC 29, itens 2 e 5](https://www.cpc.org.br/Arquivos/Documentos/324_CPC_29_rev%2019.pdf) distingue plantas portadoras dos produtos agrícolas. As normas orientam a distinção; as notas das próprias companhias demonstram os valores e a ausência de dupla contagem nestes casos.

## Evidência de testes e reprodução

- `accounting_red.txt/json`: primeiro ciclo, 9 testes, 2 falhas e 2 erros; o código anterior está preservado em `accounting_before.py.txt`.
- `accounting_zero_refinement_red.txt`: duas falhas da implementação intermediária excessivamente ampla; refinada para preservar zero genérico e excluir alienação pura.
- `accounting_documented_reviews_red.txt`: dois casos reais falhando antes das novas revisões; CAPEX incompleto de Jalles e BrasilAgro.
- `accounting_nested_hierarchy_red.txt`: pai de terceiro nível escondendo sinais compensados.
- `accounting_overflow_red.txt`: soma infinita enquanto outra ambiguidade bloqueava FCF.
- `accounting_green.txt/json`: regressões da etapa 4, core, TIM e fontes reais após a correção final.
- `accounting_replay.py` e `accounting_numeric_changes.json`: comparação isolada antes/depois sobre as mesmas DFCs selecionadas dos dois cenários; não envolve obtenção de capitalização nem altera resultados processados.

O replay percorre 1.214 DFCs selecionadas por cenário, inclusive companhias que não integram a interseção elegível de mercado. Não deve ser lido como contagem de emissores elegíveis ou yields aprovados. Além das duas revisões documentais, a correção de alienação pura resolve a pendência contábil de cinco casos: Sansuy (DFP 154981, FCF −19.009.000), Bardella (155860, −196.000), Tigre (155594, 344.770.000), e os históricos Magnesita Mineração (72460, 187.577.000) e Cosan Limited (71923, 1.630.643.000), em reais. FCO e CAPEX numéricos permanecem iguais nesses cinco. `accounting_disposal_evidence.json` guarda as rubricas originais. A correção também elimina motivos redundantes em algumas companhias ainda bloqueadas; não aprova suas demais pendências.

Validação final deste módulo: **18 testes da etapa 4, 42 core, 4 TIM e 4 de fontes reais, todos aprovados**. Os logs registram a soma infinita, NaN, ausência necessária, ausência excluída, pai/filho e terceiro nível. `accounting_primary_sources.json` registra hash e tamanho do PDF anual da Jalles; os três PDFs trimestrais usados somente na descoberta foram removidos das evidências.

TIM permanece bloqueada por “Outros”, e Vale por composição não identificada de outras atividades. Na revisão da Vale corrigiu-se apenas a redação da unidade para **605.000 MIL = R$ 605 milhões**, preservando o número original e a decisão. WEG conserva a revisão de caixa documentada. As novas revisões não dispensam nenhum requisito de mercado, data, classe de ações ou fonte externa exigido para FCF yield.
