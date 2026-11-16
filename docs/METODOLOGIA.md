# Metodologia do indicador e das revisões documentais

O indicador principal é uma aproximação operacional: **FCF = FCO − CAPEX de caixa de ativos operacionais de longo prazo**. O FCO é o total 6.01 da DFC anual CVM selecionada. A referência, versão e demonstração são individuais por companhia; não há incorporação de ITR ou TTM ao numerador. O documento trimestral pode comprovar capital, com identificação própria.

CAPEX é o desembolso positivo por imobilizado, intangível e outros ativos operacionais de longo prazo identificados. O subtotal 6.02 não é somado. Receitas de alienação não compensam automaticamente compras; aplicações financeiras, aquisições de participações e caixa recebido de adquiridas são naturezas distintas. Uma compra de ativos físicos ou carteira contratual diretamente adquirida exige prova de sua natureza, em vez de ser tratada automaticamente como aquisição de ações.

Uma aquisição já registrada dentro de 6.01 não é deduzida novamente. O projeto não desloca silenciosamente a classificação da DFC escolhida nem usa adições patrimoniais ou CAPEX gerencial como substitutos de pagamentos. Divergências entre a DFC formal, notas e materiais gerenciais são identificadas e investigadas segundo seus escopos.

## Arrendamentos e outros componentes mistos

A palavra “arrendamento” não exclui uma rubrica inteira que contenha aquisição operacional. O [CPC 03 (R2), itens 16(a), 17(e), 43–44](https://www.cpc.org.br/Arquivos/Documentos/183_CPC_03_R2_rev%2024.pdf) distingue aquisições com caixa, redução de passivo e transações sem caixa. O pronunciamento disciplina a DFC; a escolha da medida de FCF permanece uma política explícita deste projeto.

| Componente comprovado | Tratamento na medida principal |
| --- | --- |
| Imobilizado/intangível operacional pago em caixa | Incluído uma vez |
| Pagamento de passivo de arrendamento | Fora do CAPEX; sem ajuste automático do FCO |
| Custos diretos iniciais de ativos de direito de uso | Preservados separadamente e fora do CAPEX principal, mantendo a política de componentes de arrendamento |
| Adição de ativo sem caixa | Fora do desembolso; não é pagamento |
| Estoque ou produto biológico consumível comprado | Fora do CAPEX de longo prazo; distinto de planta portadora/lavoura imobilizada |
| Formação florestal operacional de ciclo longo, não circulante, com pagamento anual identificado | Incluída como outro ativo operacional de longo prazo; não equivale a estoque colhido ou produto biológico circulante comprado |
| Componente desconhecido ou mistura sem abertura suficiente | FCF pendente |

A política de abertura é identificada por `operating_cash_assets_v1` nas memórias estruturadas. Cada componente conserva valor original, unidade, moeda, efeito de caixa, natureza, decisão, fonte e localizador. A soma assinada deve conciliar **exatamente** com o agregado original, sem rateio ou resíduo inventado. A revisão é vinculada a CNPJ/CVM, documento, versão, exercício, período e escopo, além de descrição e valor da rubrica. Mudanças nesses fatos exigem nova revisão. A existência de descendentes nativos impede aplicar uma abertura adicional que possa duplicá-los.

Smart Fit: a abertura de 6.02.01 separa imobilizado de custos iniciais de direito de uso; intangível, passivo e adições sem caixa permanecem distintos. A memória mostra também a alternativa numérica de incluir os custos iniciais, sem misturá-la com o indicador principal. São Martinho: planta portadora e direitos contratuais são separados da cana em pé adquirida, classificada no circulante; pagamentos de plantio/tratos identificados na DFC não são substituídos pelo movimento patrimonial.

Ferbasa: a formação e manutenção de florestas de ciclo aproximado de sete anos está identificada no ativo não circulante, separada da madeira já colhida em estoque. O desembolso anual da DFC por essa formação integra os outros ativos operacionais de longo prazo. A floresta não é apresentada como planta portadora. Exaustão, valor justo e baixas não são pagamentos nem entram novamente na soma. A decisão exige essas evidências e não transforma qualquer rubrica “ativo biológico” em inclusão automática. A compra de cana em pé circulante da Nova Egito conserva seu tratamento anterior.

O caixa agregado de uma sociedade ou operação descontinuada exige prova de sua composição. “Participações”, “controladas” e “coligadas” podem identificar o nome ou o escopo da entidade; esses termos, isoladamente, não demonstram que todo o caixa seja aquisição societária. Fluxos explicitamente identificados como compra de controle, dividendos, empréstimos ou instrumentos financeiros conservam suas naturezas próprias. A ambiguidade de agregados não é resolvida pelo nome da entidade.

## Zero, ausência e alcance da validação

Zero declarado é diferente de valor ausente. Uma classificação econômica pendente de linha comprovadamente zerada não bloqueia isoladamente o FCF. Saldo líquido zero com desembolsos e recebimentos não comprova aquisição bruta zero; abertura comprovada pode produzir contribuição positiva mesmo com agregado zero. Demonstração inteiramente zerada sem comprovação, compensações, valores desconhecidos e hierarquias inconsistentes conservam suas verificações.

São conferências distintas: integridade dos arquivos; identidade/escopo da fonte; interpretação econômica das rubricas; e recálculo numérico. Testes e igualdades aritméticas não certificam, por si, todas as decisões econômicas do universo. Os relatórios distinguem regras automáticas, revisões documentais específicas, decisões ainda pendentes e conflitos entre fontes.

O denominador é reconstruído por classe: soma de preço compatível × (emitidas − tesouraria). Todas as classes, unidades, moeda, ajustes e intervalos temporais precisam estar comprovados. Aprovação, divulgação, data da posição e vigência de evento não são intercambiáveis. Valor informado pelo fornecedor permanece separado da reconstrução. FCF/yield negativo permanece no ranking bruto; avisos setoriais de comparabilidade e filtros de triagem não alteram automaticamente o universo histórico.

Esse denominador representa o capital de ações efetivamente emitidas e integralizadas. Em aumentos em curso, direitos e recibos condicionais são identificados separadamente; não se antecipam novas ações pela data da aprovação. O preço EX-direitos, a homologação e o crédito precisam ser distinguidos documentalmente. A medida principal não é uma capitalização totalmente diluída.
