# Fontes para capital e eventos no último fechamento

Verificação em 13/11/2026. Esta nota documenta pesquisa e insuficiência de evidência; não altera posições, datas de validade nem números do lote. O numerador continua exclusivamente na DFP anual.

## Nova fonte examinada: VLMO CVM

O [conjunto oficial Valores Mobiliários Negociados e Detidos](https://dados.cvm.gov.br/dataset/cia_aberta-doc-vlmo) disponibiliza informes do art. 11 da Resolução CVM 44, com atualização semanal e cinco anos de entregas. A [comunicação da CVM sobre a abertura dos dados](https://www.gov.br/cvm/pt-br/assuntos/noticias/2023/portal-dados-abertos-cvm-disponibiliza-informacoes-sobre-valores-mobiliarios-negociados-e-detidos-das-companhias-abertas) identifica a fonte e a ampliação das tabelas FRE. A consulta do catálogo serviu para localizar os recursos oficiais, sem usar fontes de terceiros como evidência financeira.

Foram baixados com HTTP 200 o [ZIP VLMO 2026](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/VLMO/DADOS/vlmo_cia_aberta_2026.zip) e seu [dicionário](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/VLMO/META/meta_vlmo_cia_aberta.zip). Cópias, URLs, tamanhos e hashes: [vlmo_sources.json](vlmo_sources.json). Há somente dois membros de dados:

- `vlmo_cia_aberta_2026.csv`: 4.181 entregas; todas com `Tipo=Posição Consolidada`.
- `vlmo_cia_aberta_con_2026.csv`: 44.251 linhas, com cargo do titular, ativo/classe, movimento, quantidade, preço e data da movimentação.

A análise própria dos arquivos está em [vlmo_analysis.json](vlmo_analysis.json). Os cargos são administrador/conselho/controlador/vinculados; o campo `Tipo_Empresa=Companhia` descreve o emissor do valor mobiliário, não prova que o titular seja a própria companhia. Portanto, essas quantidades não são emitidas totais, nem um quadro integral de tesouraria. Somá-las criaria uma base acionária parcial e potencialmente sobreposta.

O maior `Data_Referencia` observado foi `2026-10-01`, em um conjunto de referências mensais. Não foi convertido em posição diária nem confundido com o encerramento do mês. As movimentações explícitas chegam a `2026-10-30`; as entregas, a `2026-11-07`. Petrobras, WEG, TIM e Vale têm os últimos registros do arquivo referidos a setembro. Isso não cobre o pregão `2026-11-12` usado pelo cenário latest dos exemplos. Não há neste recurso prova de inexistência de eventos entre a posição mensal e esse fechamento.

## Fontes existentes reaproveitadas, sem nova coleta desnecessária

- [DFP CVM](https://dados.cvm.gov.br/dataset/cia_aberta-doc-dfp): composição por espécie e tesouraria ligada à identidade anual. As posições anuais foram reconciliadas numericamente, mas sua data não foi estendida até o fechamento recente. Os ZIPs e as revisões permanecem nos arquivos operacionais e nas execuções preservadas.
- [FRE CVM](https://dados.cvm.gov.br/dataset/cia_aberta-doc-fre): nos ZIPs 2025/2026 já coletados, o exame anterior encontrou `Data_Composicao_Capital_Social` vazia em todas as 4.753 e 4.512 raízes, respectivamente. O [artefato da etapa 3](../etapa3/fontes/fre_date_coverage.json) registra contagem e hashes. A referência nominal do FRE e sua última autorização de capital não equivalem a uma posição de tesouraria em 12/11.
- [Ofício anual CVM 2026, item 10.2.12.1](https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/oficios-circulares/sep/anexos/oc-anual-sep-2026.pdf#page=279): a data de autorização/aprovação ajuda a interpretar capital emitido/integralizado. Ela não demonstra, sozinha, todas as transferências de tesouraria, classes e eventos até o preço escolhido. A fonte já havia sido preservada na etapa 3.
- [yfinance get_shares_full](https://ranaroussi.github.io/yfinance/reference/api/yfinance.Ticker.get_shares_full.html): os cinco diagnósticos reais já existentes não certificam classe, tesouraria ou abrangência por companhia. PETR3/PETR4 têm estimativas sobrepostas/incompatíveis com uma soma de classes. O campo `used_in_valuation=false` permanece. Não houve repetição dessas consultas nem uso de marketCap/shares para liberar o ranking.
- [Ajustes yfinance](https://ranaroussi.github.io/yfinance/advanced/price_adjustment.html): a cobertura de splits usada para reconstruir o preço não certifica um livro completo de capital. Não foi tratada como prova automática de inexistência de cancelamentos, emissões ou movimentos de tesouraria.

## Consequência para o cenário

Na base auditada, 126 companhias possuíam data de posição acionária documentada, mas nenhuma posição tinha validade comprovada até todos os pregões recentes utilizados. A interseção FCF + identidade + quantidade conciliada + preços válidos tinha 34 companhias: todas estavam bloqueadas exatamente por eventos não verificados e posição não comprovada no fechamento. O restante do universo também pode ter ausência de negociação, identidade, capital, preço ou numerador; não se resume toda companhia a um erro de coleta.

Não foi encontrada nesta pesquisa uma fonte estruturada suficiente para promover essas posições anuais a atuais sem ressalva. VLMO pode auxiliar uma pesquisa futura de movimentos dos titulares e localizar documentos; o recurso examinado não deve substituir a posição total da companhia. Uma posição posterior com fonte própria e período de validade comprovado continua admitida pelo modelo, mas nenhum dado foi inventado para preenchê-la.

Os motivos e sua origem no código estão em [reason_origins.json](reason_origins.json). As interseções e identidades auditadas estão em [pipeline_audit.json](pipeline_audit.json). As frequências desses artefatos são as da base reproduzida, anterior às correções desta etapa; o relatório principal deve comparar com as novas execuções.
