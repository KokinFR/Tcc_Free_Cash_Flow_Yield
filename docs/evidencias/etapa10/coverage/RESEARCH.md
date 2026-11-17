# Cobertura contábil documentada - etapa 10

Fila de origem congelada: retrospectivo `20261115T033937_36481ffc`, com 163 elegíveis cuja causa principal é FCO/CAPEX. O processamento central é responsável pelos ponteiros atuais e pela comparação oficial. Todos os 163 foram percorridos estruturalmente na [fila priorizada](queue_prioritization.json) e [agrupada](queue_grouped.json); isso não significa revisão econômica individual dos 163.

## Coortes e prioridade

A seleção de 25 companhias usa quantidades e preços já documentados, seguida pelo número de bloqueios. TIM e AZTE foram pesquisadas em dossiê paralelo. Os agrupamentos abaixo são hipóteses para pesquisa, não regras de decisão econômica. Há 45 companhias com quantidades e preços na fila de origem. [Contagens, descrições e alertas](group_summary.json).

| Coorte principal de pesquisa | Companhias |
| --- | ---: |
| outra_abertura_documental_especifica | 9 |
| rotulo_operacional_abreviado_ou_misto | 21 |
| capex_ausente_sem_rubrica_detalhada | 17 |
| societario_financeiro_ou_investimento_generico | 42 |
| perimetro_ou_operacoes_descontinuadas | 7 |
| fluxo_liquido_ou_compensacao_a_conciliar | 32 |
| operacoes_com_partes_relacionadas | 11 |
| biologicos_formacao_ou_produto_a_distinguir | 9 |
| arrendamento_ou_uso_caixa_nao_caixa | 4 |
| infraestrutura_e_concessoes | 10 |
| conflito_documental_de_fco | 1 |

## Lotes com natureza comprovada

As [propostas V5](documented_account_reviews_v5.json) vinculam nove companhias e 15 contas ao CNPJ, documento/versão, referência, demonstração, moeda e escala originais. São replays documentados, sem liberação automática de capital/eventos ou promessa de yields. [Verificação por companhia e fixtures](review_verification_v5.json). As V1-V4 são etapas preservadas; V5 acrescenta os localizadores corretos da DFC da Wiz, físicos 21-22, mantendo os valores de 2025.

| Companhia / CNPJ | DFP v | FCO BRL | CAPEX BRL | FCF BRL |
| --- | --- | ---: | ---: | ---: |
| CIA FERRO LIGAS DA BAHIA - FERBASA / 15141799000103 | 155153 v1 | 403186000 | 300116000 | 103070000 |
| BAUMER S.A. / 61374161000130 | 155939 v1 | 54887000 | 12874000 | 42013000 |
| CM HOSPITALAR S.A / 12420164000157 | 155992 v2 | 276580000 | 151317000 | 125263000 |
| CIA FIACAO TECIDOS CEDRO CACHOEIRA / 17245234000100 | 155716 v1 | 18395000 | 20642000 | -2247000 |
| INTELBRAS S.A. IND. DE TELECOMUNICAÇÃO ELETRÔNICA BRASILEIRA / 82901000000127 | 154903 v1 | 920024000 | 100149000 | 819875000 |
| DIAGNOSTICOS DA AMERICA S.A. / 61486650000183 | 155752 v1 | -36349000 | 290297000 | -326646000 |
| OCEANPACT SERVIÇOS MARITIMOS S.A. / 09114805000130 | 155072 v1 | 401422000 | 480119000 | -78697000 |
| WIZ CO PARTICIPAÇÕES E CORRETAGEM DE SEGUROS S.A. / 42278473000103 | 155497 v1 | 518243000 | 19309000 | 498934000 |
| CPFL ENERGIA S.A. / 02429144000193 | 155108 v1 | 7162797000 | 5354352000 | 1808445000 |

Ferbasa inclui exclusivamente os 68.265 MIL de formação/manutenção de floresta de ciclo aproximado de sete anos, como outro ativo operacional de longo prazo. BPA não circulante, política 6.4, nota 18 e transações sem caixa foram lidos nos físicos 16, 61, 73, 86 e 106. A floresta não é chamada de planta portadora; madeira colhida/estoque e produto biológico circulante comprado conservam escopo próprio. Exaustão e valor justo não substituem o pagamento.

Baumer e CM Hospitalar: as DFCs separam PPE/intangível dos investimentos; suas notas definem estes últimos como participações societárias. A revisão comprova natureza da rubrica, sem inventar evento exato ou tomar variação de saldos por pagamento. Cedro: caixa incorporado 169 MIL confere exatamente com o balanço da Santo Antonio em 30/09/2025. Intelbras: cotas de FIP e participação Gruvi são distintas de software comprado para uso próprio; 7.400 e 5.849 MIL são os totais consolidados de 2025 e 2024, não parcelas por investida.

Dasa: as quatro saídas são expressamente desconsolidação de caixa de investidas, separadas das aquisições operacionais; a nota de Ímpar confirma 93.498 MIL. Oceanpact: 5.890 MIL pagos em 02/01/2025 pela compra de 95% da Aiuká e caixa adquirido de 411 MIL conferem com a nota 12.2; os 950 MIL futuros não foram antecipados. Wiz: 615 MIL referem-se à saída de não controlador da Conseg BSB sem perda de controle, conforme nota III à DMPL; o preço líquido de aquisição está separado de PPE/intangível. CPFL: 4.963.868 MIL são o caixa em infraestrutura contratual; 5.990.727 MIL de adições patrimoniais e 111.696 MIL de transações sem caixa não foram substituídos ao fluxo. Os 757.746 MIL de infraestrutura de transmissão já incluídos no FCO não são deduzidos outra vez.

Na Wiz, o comparativo 2024 de FCO é 512.456 MIL na DFC padronizada e 506.884 MIL na DFC integral; o exercício utilizado aqui é 2025, em que ambas declaram 518.243 MIL. A diferença histórica foi identificada e não corrigida por substituição silenciosa. Nenhuma revisão altera o FCO de 2025.

## Contraprovas e revisões que mantêm pendência

As [três revisões parciais](documented_pending_reviews_v1.json) classificam as parcelas com natureza comprovada e preservam os líquidos/agregados pendentes. [Replays](pending_verification_v1.json), [páginas](pending_rendered_v1.json). Even e Melnick demonstram que o rótulo padronizado pode omitir baixas ou até atribuir Partes relacionadas a uma compra/baixa de PPE. TOTVS demonstra que Participações no nome de uma entidade não prova natureza financeira dos fluxos de sua DFC. A correção geral do classificador e os testes pertencem à integração central; este trabalho não altera o core.

## Reutilização técnica e limites

A identidade interna e o CRC são verificações reaproveitáveis implementadas no extrator exclusivo desta etapa. A sequência do documento é vinculada pelo índice oficial, URL e membro PDF; CNPJ/CVM/tipo/referência/versão são confrontados com o XML. As retentativas recuperam fonte, nunca completam ZIP truncado por inferência. PDFs cujo cabeçalho divergir da versão selecionada falham antes do julgamento.

As fontes fundamentam guardas gerais para impedir que o nome de uma investida classifique o agregado de sua DFC (TOTVS) e demonstram por que não se deve promover automaticamente um rótulo abreviado para aquisição bruta (Even/Melnick). A abertura de 6.02 sem descendentes nativos, como Nutriplant/Allpark, exige documento com componentes de caixa; só haveria fundamento para ampliar o mecanismo de componentes quando essa abertura completa e conciliada existir. Não foi criada regra por companhia nem uma regra geral de exclusão de Outros/Partes relacionadas/biológicos.

## Lacunas das 16 fontes restantes

**HAPVIDA PARTICIPAÇÕES E INVESTIMENTOS S.A. / 05197443000138 (DFP 155457 v1, físicos 24, 152):** A DFC declara 16.249 MIL de CFI de operações descontinuadas. A nota da operação repete o total por atividade, sem separar pagamentos de PPE/intangível, alienações, aplicações e preço de saída. Falta abertura bruta da parcela operacional; o total de CFI não é CAPEX.

**JHSF PARTICIPACOES S.A. / 08294224000165 (DFP 155875 v1, físicos 24):** 6.02.06 informa 50.747 MIL de Partes relacionadas, líquidas. O sinal positivo não comprova ausência de compras operacionais, e o título não distingue mútuos de transações com ativos. Falta ponte do fluxo de 50.747 MIL aos contratos/recebimentos e eventuais pagamentos brutos.

**GENERAL SHOPPING E OUTLETS DO BRASIL BRASIL S.A. / 08764621000153 (DFP 155857 v1, físicos 19, 20):** 6.02.11 contém 15.791 MIL de Partes Relacionadas; a DFC separa outro fluxo de 14.567 MIL em financiamento. Falta identificar a natureza e o escopo do primeiro fluxo por contratos/movimentação, sem inferir ambos como mútuos pela contraparte.

**ONCOCLÍNICAS DO BRASIL SERVIÇOS MÉDICOS S.A. / 12104241000402 (DFP 156113 v1, físicos 15, 16):** 6.02.07 contém 5.764 MIL de Partes relacionadas. A DFP foi obtida, com identidade/versão verificadas; falta vincular o fluxo anual consolidado às operações financeiras ou compras efetivas de ativos. Não excluir pelo nome ou pela entrada líquida.

**MELNICK DESENVOLVIMENTO IMOBILIÁRIO S.A. / 12181987000177 (DFP 155461 v1, físicos 23, 56):** Contraprova: o mesmo -8.282 MIL rotulado Partes relacionadas na DFC padronizada é Aquisição (baixas) de PPE/intangível na DFC integral. Exige abertura bruta; -11.057 MIL rotulado venda é AFAC em investidas. Revisão parcial preserva FCF pendente.

**ALPHAVILLE S.A. / 16811931000100 (DFP 155927 v1, físicos 21, 54):** O recebimento de 2.343 MIL rotulado (Acréscimo) deságio de investimentos aparece na nota 7(c) como Outros Investimentos, cuja explicação diz preponderantemente reversão de dividendos propostos. Preponderantemente não abre integralmente a rubrica; falta identificar o restante e o efeito de caixa da reversão.

**FERTILIZANTES HERINGER S.A. / 22266175000188 (DFP 155801 v1, físicos 10, 51):** A conta de 13.570 MIL é Aquisição de Bens de Direito de uso. A nota 13 informa que a amortização do principal de arrendamento é classificada em investimento, mas não concilia o pagamento de 13.570 MIL com principal, custos iniciais, aquisições ou adições sem caixa. Não classificar a conta inteira por conter direito de uso.

**CAMBUCI S.A. / 61088894000108 (DFP 155323 v1, físicos 23, 48, 60):** Adições outros investimentos é entrada de 1.992 MIL. A DFC e a política de investimentos não fornecem ponte completa do fluxo a aplicações, participações, alienações ou ajustes; a queda de saldos não equivale a recebimento. Falta abertura da movimentação de caixa.

**TOTVS S.A. / 53113791000122 (DFP 154722 v1, físicos 25, 26, 74, 75, 76, 78):** O nome RJ Participações é entidade, não prova de natureza. 6.02.17 agrega -578.823 MIL; a nota 5 apresenta CFI das operações descontinuadas de -240.844 MIL. Falta conciliar 337.979 MIL e abrir o CAPEX bruto. Revisão parcial exclui apenas pagamentos societários/fundo CVC identificados e mantém o agregado pendente.

**EVEN CONSTRUTORA E INCORPORADORA S.A. / 43470988000165 (DFP 155582 v1, físicos 22, 35, 55):** A DFC integral documenta o líquido Aquisição (baixas) de ativos +12.618 MIL, embora a linha padronizada diga apenas aquisição. Falta desembolso bruto. AFAC -80.367 MIL e lucros recebidos 1.357 MIL são classificados documentalmente, mas a revisão mantém o FCF pendente.

**NUTRIPLANT INDUSTRIA E COMERCIO S.A. / 51128999000190 (DFP 155761 v1, físicos 19, 35):** A DFC consolidada nativa só informa CFI -2.548 MIL, sem descendentes. Não é rubrica de aquisição identificada. As notas patrimoniais não substituem pagamentos; falta DFC completa com os componentes de caixa e natureza do CFI.

**BELORA RDVC CITY DESENVOLVIMENTO IMOBILIÁRIO S.A. / 52805925000103 (DFP 157276 v1, físicos 7):** A DFC individual pelo método direto em REAL/UNIDADE não contém 6.02 e declara FCO -1.437.000, CFF +1.437.000 e caixa final zero. A ausência da conta não é declaração de CAPEX zero; falta prova documental de abrangência/ausência de pagamentos operacionais de longo prazo, sem converter omissão em zero.

**ALLPARK EMPREENDIMENTOS, PARTICIPAÇÕES E SERVIÇOS S.A. / 60537263000166 (DFP 155071 v1, físicos 22, 43, 59):** A DFC consolidada nativa contém somente os totais FCO 545.220 MIL e CFI -184.568 MIL. A nota 2.24 informa a política da DFC, porém não abre o CFI em pagamentos e naturezas. Falta DFC integral ou nota de fluxos com aquisições operacionais de caixa, preço de negócios e aplicações separados.

**SUZANO S.A. / 16404287000155 (DFP 154674 v1, físicos 27, 87):** A DFC contém adições de ativos biológicos -7.913.483 MIL e aquisição de outros investimentos -9.392 MIL. Mesmo comprovando o cultivo florestal, a parcela outros investimentos exige sua própria abertura; não generalizar a formação de longo prazo para todo ativo biológico ou ignorar o segundo bloqueio.

**METISA METALURGICA TIMBOENSE S.A. / 86375425000109 (DFP 155519 v1, físicos 21, 41, 43, 44):** DFC consolidada em REAL/UNIDADE: realizável longo prazo +272.692, imobilizado -22.742.035 e intangível -159.662. A nota 8 abre depósitos judiciais, ICMS de imobilizado e despesas antecipadas; a variação de saldos concilia 272.692, mas não comprova por si pagamentos/recebimentos brutos nem ausência de compensações. Falta ponte de caixa da rubrica longa; não corrigir escala por magnitude.

**TAURUS ARMAS S.A. / 92781335000102 (DFP 155647 v1, físicos 17, 59, 71, 72):** DFC: créditos com empresas ligadas -671 MIL, No Imobilizado -66.897 MIL e No Intangível -26.541 MIL. A nota 12 distingue mútuos financeiros das contas comerciais; os rótulos No não abrem pagamentos/alienações. Falta ponte das compras de caixa brutas e da linha de créditos ao contrato efetivo, sem usar as adições patrimoniais como pagamento.

Os demais 138 CNPJs da fila não tiveram fonte individual coletada neste lote e estão marcados como `not_collected_in_this_lot`, não como indisponíveis. Smart Fit, São Martinho, Lupatech e os conflitos anteriores não foram removidos nem reclassificados por esta pesquisa.

## Fontes, tentativas e validação

Foram obtidos 25 pacotes nativos anuais CVM por URLs da B3/CVM correspondentes ao documento selecionado. O [manifesto](source_manifest.json) preserva URLs, bytes, SHA-256 do pacote/PDF/XML, membro PDF, versões do cabeçalho e identidade interna do XML. Todos os 25 passaram CRC do ZIP, identidade CNPJ/CVM/DFP/referência/versão e conferência da versão do PDF. Os textos completos por página estão em `pages/`; recortes renderizados e inspecionados para as decisões estão em `screens/`. [PNGs usados nos nove FCFs](rendered_pages_v5.json).

A primeira coleta obteve 22 pacotes íntegros. Allpark, Hapvida e CPFL retornaram conexão encerrada, HTML ou ZIP truncado; novas tentativas obtiveram os três pacotes íntegros. Não foram reparados arquivos truncados nem aceitas apenas assinaturas PK. [Respostas iniciais](source_collection.json), [retentativas](source_collection_retry.json), [estado final](source_collection_final.json), [resumo de tentativas](collection_attempts_summary.json). As tentativas via navegador de pesquisa às URLs canônicas Ferbasa/Baumer/CM retornaram cache miss ou mensagem do serviço CVM; o caminho B3 com a sequência/versão exata forneceu os pacotes primários.

As propostas foram também confrontadas pelo [validador de registro existente](registration_validation.json), em modo de leitura, sem escrita ativa. A [auditoria independente dos nove casos](../accounting/primary_audit10_v4.json) avalia natureza econômica e localizadores; V5 somente acrescenta os físicos 21-22 da DFC padronizada da Wiz à evidência já auditada na V4.

Os replays validam vínculo, integridade e aritmética das propostas, sem certificar economicamente todo o ranking. As nove revisões resolvem o numerador segundo os escopos documentados; capital, preços e ponte temporal continuam exigindo conferência própria. A fila deve ser recalculada pelo processamento central após cada registro, conservando os snapshots de origem.
