# Cobertura contábil documentada - etapa 11

## População e preservação

O ponto de partida é o retrospectivo `20261115T083709_7327e5f0` da etapa 10. A fila [baseline anterior à atualização de atividade](queue_baseline_pre_activity.json), também em [CSV](queue_baseline_pre_activity.csv), reproduz 37 elegíveis com identidade, quantidades e preços, mas sem FCF. Ela ainda **não é a fila corrente após o filtro oficial de atividade**: a pesquisa de novos documentos aguarda o recorte atualizado do processamento central. Os snapshots, configurações, revisões ativas e fontes das etapas anteriores não são alterados por esta frente.

A exportação contém CNPJ, documento/versão, demonstração, período, cada conta bloqueante com valor/moeda/escala, demais linhas de investimento, fontes preservadas, tentativas e informação específica ausente. `capex_global_unknown=true` identifica os 18 casos de CAPEX global não identificado no baseline. Zero rubricas bloqueantes não é CAPEX zero nem ausência de impedimento. Uma companhia tem, adicionalmente, bloqueio de aplicabilidade da demonstração anual.

Os grupos de pesquisa são não exclusivos e não decidem natureza econômica. O script exclusivo [coverage_stage11_research_queue.py](../../../../scripts/coverage_stage11_research_queue.py) recebe o run e, após a atualização oficial, uma lista de CNPJs visíveis para recalcular a interseção. O [coletor exclusivo](../../../../scripts/collect_accounting_coverage11.py) conserva os novos bytes, tentativas, identidade XML, versão do PDF, CRC, SHA-256, texto integral por página e localizadores sem registrar revisões na aplicação.

## Reutilização dos dossiês anteriores

Foram relidos os dossiês [cobertura 10](../../etapa10/coverage/RESEARCH.md), [contábil 10](../../etapa10/accounting/RESEARCH.md), [cobertura 9](../../etapa9/coverage/RESEARCH.md) e suas revisões remanescentes. As lacunas específicas registradas foram transportadas para a fila. Fontes já obtidas não serão classificadas como não coletadas. TIM e AZTE permanecem vinculadas às últimas tentativas novas da etapa 10; não se repetem os mesmos URLs sem informação adicional.

## Achados da releitura em cache

### Rio Paranapanema: aplicabilidade, não inexistência de todas as DFCs

CNPJ `02998301000181`, DFP `156115 v2`, referência 31/12/2025. O snapshot CVM `data/raw/snapshots/a0aaf1ed8be9f7a644d1ec7eb6c17f2d0860f40416c0e3151c2c690329eeb343.zip` contém a DFC individual do mesmo documento e versão, além de DFC consolidada e BPA consolidado inteiramente zerados. A seleção conserva o impedimento `consolidado_sem_conteudo_aplicabilidade_nao_comprovada`; o fluxo passa depois a informar `dfc_documento_selecionado_ausente`. É necessário provar documentalmente o escopo individual, não trocar automaticamente pelo maior fluxo.

Replay isolado, sem decisão de escopo: FCO individual 547.697 MIL, compra de imobilizado/intangível 977.298 MIL e FCF aritmético -429.601 MIL. Este cálculo **não é novo FCF disponível**. A nota de estrutura societária e a anual própria da versão selecionada devem comprovar a ausência de controle/consolidação aplicável. Será prioridade de coleta quando o filtro oficial confirmar a companhia na população corrente.

### Suzano: novos localizadores úteis e um agregado que exige cautela

CNPJ `16404287000155`, DFP `154674 v1`, anual consolidada REAL/MIL. Reutiliza-se o PDF primário [preservado](../../etapa10/coverage/pdf/16404287000155_154674_v1.pdf), SHA-256 `deaef73629c318997660e352fceaa9e7dba1771394f99dcf675989bb1ec478b0`, pacote SHA-256 `02d55f4da160601e231a2080b21a3e6cf0721de87b904659c2d85ad1f9b8a036`.

A política 3.2.6.1.2, físico 104, e a nota 14.1, físico 149, qualificam Outros investimentos como instrumentos patrimoniais mensurados ao valor justo por outros resultados abrangentes, com Lenzing identificada. A nota 13, físico 148, mostra florestas de ciclo médio 6 a 7 anos e adições consolidadas de 7.913.483 MIL, distintas de exaustão, valor justo, baixas e aquisições de controle; o balanço, físico 87, classifica os ativos biológicos no não circulante. Esses localizadores acrescentam informação de natureza em relação ao dossiê sucinto anterior.

Contudo, 6.02.07 apresenta -300.040 MIL como Adiantamento para aquisição (recebimento) de madeira de operações com fomento e parcerias. A nota 10, físico 138, descreve adiantamentos a produtores independentes, liquidados por madeira em pé/cortada, com direito de oferta de compra da floresta ou madeira e possibilidade de terceiros pagarem integralmente os incentivos. O classificador atual exclui a linha pela palavra Recebimento, sem esse exame de escopo. Não se interpreta o título como comprovação de alienação, não se transforma o saldo do fomento em caixa e não se libera o FCF apenas resolvendo as outras duas contas. O agregado exige distinguir o objeto adquirido e eventual compensação de fluxos.

A [proposta parcial V1](documented_account_reviews_partial_v1.json) inclui 6.02.03 pela natureza florestal de longo prazo, exclui 6.02.13 como instrumento financeiro/societário e mantém 6.02.07 ambígua. O [replay](review_verification_partial_v1.json) preserva FCO de 18.152.175.000 BRL, calcula CAPEX parcial conhecido de 12.574.801.000 BRL e conserva FCF indisponível pelo agregado de fomento. Não representa uma companhia resolvida. Foram renderizados e inspecionados os nove físicos 19, 20, 27, 87, 104, 115, 138, 148 e 149; [índice PNG/SHA-256](rendered_pages_partial_v1.json). O físico 19 fornece o enquadramento não circulante na demonstração padronizada; o físico 87 apenas corrobora essa classificação.

## Verificação realizada até aqui

Foram executados `py_compile` dos scripts exclusivos, a reprodução estrutural da fila de 37 a partir da matriz baseline e o validador existente de revisão para as três decisões parciais Suzano. O script de replay verifica hashes do pacote/PDF/snapshot, identidade de documento/versão/período/escopo, valor/descrição/moeda/escala de cada conta, FCO preservado e FCF mantido pendente. Isso verifica execução, vínculos e aritmética, sem certificar economicamente os numeradores. Ainda não há proposta de nova FCF registrada por esta frente. O conflito Wiz 0 versus 137 ON e a correção Smart Fit de FCF -246.440.000 BRL permanecem fora do escopo de alteração desta pesquisa.
