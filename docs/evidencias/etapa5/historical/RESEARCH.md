# Capital e eventos no corte retrospectivo

Pesquisa encerrada em 13/11/2026. Escopo: as 32 candidatas do cenário `current`, com posição anual em 31/12/2025 e preços em 30/12/2025. Nenhum dado financeiro ou execução anterior foi alterado por estes scripts.

## Resultado documental

[findings.json](findings.json) cobre os 32 CNPJs, com documento selecionado, páginas efetivamente examinadas, URLs, protocolos, hashes, decisão e informação faltante. [proposed_events.json](proposed_events.json) contém **11 propostas suficientes** para o intervalo de 30 a 31/12/2025: Dexxos, M. Dias Branco, EZTEC, Aeris, MPM Corpóreos, Log-In, Alpargatas, Raia Drogasil, Automob, Boa Safra e Vitru. Cada proposta exige identidade documental e quantidades emitidas/tesouraria por classe iguais aos valores examinados. Não se aplica ao cenário `latest`.

As demais são **19 evidências parciais e dois conflitos**. Não foi interpretada igualdade de dois saldos, autorização de programa ou resposta vazia como prova isolada de ausência de eventos. Os gaps por companhia estão no JSON, com páginas das notas anuais. Os conflitos merecem destaque:

- Technos: DFP e informe mensal mostram 18.588 ON em tesouraria; a nota anual 15.2, página física 53, traz 3.628. Não foi escolhida uma quantidade silenciosamente.
- Dimed: a composição DFP e a nota anual mostram 1.692.866 ON. O informe mensal V2 mostra 3.214.734 ON e compras até 30/12; a V1, superada, mostrava 2.854.734 e nenhuma operação. A ata e o aviso de 31/12 provam aumento de capital sem emissão de ações, mas não resolvem o conflito de tesouraria.

## Fontes e regra de conciliação

O [catálogo IPE da CVM](https://dados.cvm.gov.br/dataset/cia_aberta-doc-ipe) fornece metadados e links de documentos não estruturados. Foram preservados índices de 2025/2026 e dicionário, com os hashes em [sources.json](sources.json). O índice não é um livro de eventos por data efetiva: referência, recebimento e aprovação não são convertidos em eficácia.

Foram baixadas as **32 demonstrações anuais completas** e examinadas suas seções de capital/tesouraria; [annual_downloads.json](annual_downloads.json) conserva a proveniência. O relato anual da Aeris e as notas do Banpará contêm páginas em imagem. Foram renderizadas e conferidas (`aeris_page_93.png`, `aeris_page_96.png`, `banpara_page_87.png`); extração textual vazia não foi tratada como inexistência documental.

Os informes IPE **individuais da própria companhia** contêm, em alguns casos, saldos e operações mensais de tesouraria que não estão na tabela estruturada consolidada VLMO. São 16 registros para 15 emissores em dezembro, após considerar reapresentações. A declaração explícita de nenhuma operação ou a enumeração completa das operações do mês é cruzada com a conciliação anual de emitidas e as classes da DFP. Informes de controladas com outro CNPJ não são somados como tesouraria da emissora.

Quando a nota anual completa já cobre capital e tesouraria, o mensal não é uma exigência artificial. Vitru é o caso: DMPL, quantidades exatas, ausência expressa de recompras e reconciliação integral das opções sem exercícios, nas páginas 20 e 61 a 63, sustentam o intervalo. Outorgar/cancelar opções não equivale a emitir/cancelar ações.

As datas foram preservadas separadamente. Na Raia, o ato é de 22/12, a data ex é 23/12 e o crédito na depositária é 26/12, visível em 29/12. Na Automob, a aprovação é de 25/04, mas a negociação grupada começa em 29/05. Na Boa Safra, o aviso formal de 15/12 determina ex em 19/12 e crédito em 23/12. A data anual de 31/12 e a redação genérica sobre emissões não substituem o aviso específico; os dados originais da DFP são preservados. Os dias 9/23 nos informes de EZTEC/Dexxos são movimentos de tesouraria, sem serem promovidos automaticamente a data ex global.

## Correções de coleta e suas regressões

O primeiro recorte exploratório procurou entregas de janeiro para localizar a competência dezembro. Isso omitiu a primeira entrega de Boa Safra em fevereiro e a reapresentação V2 da Dimed em fevereiro. O seletor [ipe_selection.py](ipe_selection.py) agora usa competência, CNPJ/CVM, tipo e corte de conhecimento, escolhendo a maior versão disponível até 13/11/2026. A V1 da Dimed e os metadados anteriores permanecem preservados. [Dois testes reais](test_ipe_selection.py) falharam antes e passaram após a correção: [vermelho](ipe_selection_red.txt), [verde](ipe_selection_green.txt).

Seis links oficiais `/ENET/` devolveram HTTP 200 com um envelope HTML sem o PDF. Os mesmos parâmetros no endereço oficial `/ENETCONSULTA/` retornaram o documento. O coletor verifica a assinatura `%PDF`, registra a rota efetiva em `url` e mantém a original em `requested_url`. [Resolução dos seis endereços](official_endpoint_resolution.json). Não foi confundido HTTP 200 com documento válido.

## Limites externos

O [canal B3 de eventos corporativos e empresas listadas](https://www.b3.com.br/pt_br/market-data-e-indices/servicos-de-dados/up2data/dados-disponiveis/) descreve arquivos de ciclos de eventos, atos confirmados e composição acionária. O [acesso UP2DATA](https://www.b3.com.br/pt_br/market-data-e-indices/servicos-de-dados/up2data/contratacao-e-acesso/) requer contratação e kit de acesso. O ambiente não disponibilizou esse histórico contratado; amostras públicas não provam a cobertura das 32 emissoras no corte. Nenhuma conta foi contratada e nenhuma mensagem foi enviada.

O [calendário oficial da B3 para o fim de 2025](https://www.b3.com.br/pt_br/noticias/como-sera-o-funcionamento-da-b3-no-natal-e-no-ano-novo.htm) confirma ausência de pregão em 31/12. Isso explica o preço de 30/12, mas não prova sozinho ausência de deliberação ou mudança patrimonial. A própria Dimed deliberou em 31/12; foi necessário examinar o efeito do ato sobre a quantidade.

Não houve alteração de FCO, CAPEX, numerador anual, preços, escala ou precisão das quantidades. Propostas não são resultados processados: a importação pelo pipeline exige os guardas documentais e a validação de cada cenário.
