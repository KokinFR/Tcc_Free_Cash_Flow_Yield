# Capital e eventos no último fechamento — pesquisa da etapa 5

Consulta em 13/11/2026. Escopo: os 37 CNPJs com FCF, identidade, quantidades anuais e preços válidos no baseline `20261113T160226_996e638f`. Não houve alteração de fontes operacionais, bundle, configurações, numerador, preços nem snapshots. `findings.json` registra por CNPJ o documento anual, as classes, intervalo necessário, respostas, hashes, datas e informação faltante.

## Pesquisa em lote na B3

Foram examinados o cliente público oficial e os serviços que ele efetivamente chama, sem adivinhar contratos: `GetDetail` (CNPJ/código CVM), `GetListedSupplementCompany` (contagens e proventos) e `GetListedFinancial` (capital e posição acionária). Os 37 CNPJs coincidiram com a resposta de detalhe; as 111 respostas foram HTTP 200 e estão preservadas. `probe_sources.py` reproduz a coleta; `summarize_findings.py` faz a análise sem promover os resultados ao cálculo.

Os nomes das rotas e dos campos vêm dos arquivos JavaScript oficiais `b3_main.js`, `b3_chunk.js`, `b3_runtime.js`. A tradução oficial `b3_i18n_pt-br.json` esclarece a tela: `informationReceived` é **informação recebida em**, `approvedOn` é **deliberado em** e `lastDatePrior` é **negócios com até**. Nenhum foi renomeado para data efetiva de posição ou emissão.

Resultados:

- `GetListedSupplementCompany` fornece contagens inteiras por ON/PN e ISIN de proventos, mas não uma data-base própria dessas contagens. Dez companhias apresentam emitidas diferentes da DFP anual: Dexxos, PetroReconcavo, Light, EZ Tec, Renova, Technos, Vitru, MPM Corpóreos, Azevedo & Travassos e Casan. Isso impede tratar as quantidades anuais como vigentes por mera estabilidade presumida.
- `GetListedFinancial.capitalStockComposition.title` tem datas entre 2001 e 09/11/2026. Não está ligada a um saldo diário de tesouraria. `positionShareholders` oferece percentuais arredondados; em nenhuma das 37 respostas há saldo inteiro exato de tesouraria por classe. Percentual `0,00` não comprova quantidade zero. Não foi multiplicado pelo total para inventar ações.
- O `lastDate` do detalhe WEG é `12/11/2026 23:43:19`. É um timestamp sem semântica documental que o vincule a emitidas ou tesouraria; o cliente inspecionado nem usa esse campo para a posição acionária. Não foi usado para revalidar o capital.
- Cinco companhias têm registros B3 de aprovação de proventos em ativos/subscrições dentro do intervalo do cálculo. Os fatos estão em `events_known_in_interval`, com aprovação, data-com e data efetiva desconhecida separadas. Não foi presumida incorporação na aprovação ou na data-com. As respostas vazias das outras companhias não foram tratadas como prova de inexistência.
- Dividendos/JCP em dinheiro, inclusive os pagamentos WEG de 2027/2028, não alteram por si a contagem de ações e não criam necessidade de transportar capital até suas datas de pagamento. As datas futuras não bloqueiam um fechamento anterior.

A página pública [B3: dados disponíveis](https://www.b3.com.br/main.jsp?lumA=1&lumII=2C9FBE6363B13B3A0163B28EE6C0267F&lumPageId=8A6A922D600EFE0901600F1239093F20) descreve os canais UP2DATA de eventos/companhias, com arquivos de ciclo, eventos e emissores. O canal especializado é comercial; a descrição e uma amostra não equivalem a um histórico contratado de posições e movimentos até 12/11. Nenhuma contratação foi realizada. A API pública examinada não substitui esse conteúdo.

## Nova fonte estruturada CVM: programas de recompra

[Catálogo oficial](https://dados.cvm.gov.br/dataset/cia_aberta-eventos-recompra_acoes). Os ZIPs de dados e dicionários foram baixados com HTTP 200 e hashes em `source_manifest.json`.

O arquivo contém 1.936 programas, 2.401 linhas de quantidades e 4.322 intermediários. Há deliberação, prazo final, situação, espécie/classe e limites de operação. Dez das 37 candidatas têm programas cuja janela se sobrepõe ao intervalo necessário. **Autorização não é execução**: o conjunto não informa compras diárias realizadas nem o saldo de tesouraria em 12/11. Não foi subtraído o limite autorizado do capital, nem usada a deliberação como data da posição.

Essa fonte é reutilizável para localizar programas e os documentos que os explicam. Ausência de programa não prova ausência de emissão, conversão, cancelamento ou transferência de ações para planos de remuneração.

## IPE CVM e cobertura temporal

[Catálogo oficial IPE](https://dados.cvm.gov.br/dataset/cia_aberta-doc-ipe). O ZIP 2026 contém 39.173 documentos e alcança entrega em 07/11/2026 no universo completo. O recorte das 37 candidatas tem 3.003 documentos, com última entrega em 06/11; 391 coincidem com vocabulário de capital/ações/recompra. O filtro de palavras é localização, não certificação econômica. `ipe_candidates_2026.csv` e `ipe_candidates_capital_keywords.csv` preservam os links RAD.

O índice semanal não cobre toda a semana até o pregão de 12/11. Datas de referência futuras podem ser de calendários ou agendas; não provam ocorrência futura de evento. Não foi tomada uma resposta vazia ou um corte de entrega como prova de não evento. Os informes VLMO consolidados já pesquisados na etapa 4 se referem a administradores/controladores/vinculados e não ao capital global; os informes individuais do próprio emissor são uma fonte distinta de tesouraria e estão sendo examinados no ramo histórico desta etapa.

## Nova evidência primária Jalles em 12/11/2026

O RI oficial disponibiliza o [fato relevante](https://d169uzu5o4xu1k.cloudfront.net/7b06dc18-6b82-48a9-9389-7996b9988cc7/2027/409ec709-e4c8-42ca-a68e-d5707bcd6b8c.pdf) e a [ata/Anexo G](https://d169uzu5o4xu1k.cloudfront.net/7b06dc18-6b82-48a9-9389-7996b9988cc7/2026/f13f08b5-883c-401e-8e53-70002c6182a3.pdf), encontrados pelo próprio catálogo público `/v2/files` do RI. Os PDFs, metadados, extrações e renderizações da página relevante foram preservados. A página 1 do fato relevante foi conferida visualmente.

O fato relevante confirma tesouraria de **1.940.850 ON nesta data**, e circulação regulatória de 97.003.583. O total de ações emitidas aparece somente como denominador de um percentual aproximado de 1,32%; circulação regulatória não é o total emitido menos tesouraria. Não foi usada como quantidade da companhia. A B3 apresenta 303.541.864 ON, mas sem comprovar a data-base desse total pela mesma declaração.

A reunião ocorreu às 08h de 12/11; a divulgação no RI ocorreu às 21:45 UTC (18:45 local). O programa autoriza compras desde o próprio dia até 12/05/2028, cabendo à diretoria definir execução. O limite de 4 milhões não é quantidade recomprada. A ata não demonstra se houve execução entre a reunião e o fechamento. O fato relevante descreve a posição na data e reduz a lacuna documental de tesouraria, mas não foi convertido em prova integral do total emitido e do saldo no corte do pregão.

Há uma inconsistência do catálogo RI: `refDate` do fato relevante é 30/06/2027 e a pasta do URL também diz 2027; o PDF assinado e `deliveryDate` dizem 12/11/2026. A data do conteúdo foi lida diretamente. Essa classificação do portal não foi propagada como data efetiva de evento, nem usada para alterar a referência anual da DFP.

## Conclusão e impedimentos externos

São **37 evidências parciais, nenhuma posição integral nova comprovada para o corte de 12/11/2026** com as fontes examinadas. A classificação não afirma que as companhias tiveram eventos; afirma que a ponte temporal ainda não está comprovada.

Falta, para cada classe necessária, uma posição exata de emitidas e tesouraria no fechamento ou uma posição anterior acompanhada dos movimentos relevantes, com datas de eficácia e quantidades até o corte. A política pode ser automatizada quando esses campos estiverem documentados; o material público obtido não deve ser completado por inferência de percentuais, magnitudes, aprovação ou ausência de resposta. Os detalhes por CNPJ em `findings.json` distinguem o que foi obtido da informação específica ainda ausente.
