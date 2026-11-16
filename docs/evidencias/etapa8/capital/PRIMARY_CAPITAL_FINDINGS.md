# Conciliação documental de capital — etapa 8

A coleta separa o documento anual que fornece FCO/CAPEX, o documento que fornece a posição acionária e o intervalo até o pregão. Nenhuma posição nova foi estendida automaticamente até uma cotação. Os arquivos de propostas são lotes de fatos documentais para registro; não são contagens de yields aprovados.

## Escopo e aquisição

Foram investigadas as 77 companhias da fila retrospectiva com FCF validado, ação identificada e quantidades incompletas, acrescidas de SmartFit, Gerdau e Inepar após os novos FCFs. Os 80 documentos anuais foram tentados individualmente: 70 pacotes nativos foram obtidos e dez permaneceram indisponíveis nas respostas registradas. Em paralelo, foram preservados 60 PDFs de demonstrações anuais completas entre as 77 companhias iniciais.

Para as 39 candidatas do cenário recente, a consulta oficial B3 selecionou o ITR de maior referência, versão e entrega elegível ao corte solicitado. Vinte e seis pacotes foram obtidos pela primeira rota. Uma segunda rota canônica da CVM recuperou oito dos treze inicialmente indisponíveis, restando cinco respostas sem pacote válido. PDFs oficiais dos RIs de M. Dias Branco, Azzas e Aeris foram obtidos depois, superando a limitação de aquisição nativa para essas três companhias. As contagens trimestrais dessas companhias já constavam em outras provas preservadas no projeto: não são novos resultados. A falha de um endpoint não foi generalizada para a família documental. Os ITRs servem exclusivamente à posição de capital; nenhum FCO trimestral substituiu o anual.

As datas de coleta são instantes UTC nos manifestos. O corte solicitado da fila preservada é 14/11/2026; isso não converte esse sábado em pregão nem transforma a referência do ITR em cotação atual. O pregão efetivo e a data de coleta dos preços continuam na auditoria de preços do cenário.

## Correções implementadas

O adaptador nativo agora aceita DFP anual, além de ITR, verificando CNPJ, código CVM, tipo, versão, referência, membros do pacote e unidade. Os seis campos de emitidas/tesouraria devem conciliar, incluindo os totais, sem conversão para ponto flutuante. A presença de XMLs auxiliares de cadastro no ZIP não invalida um pacote que contém o XML principal e o PDF inequivocamente identificados.

Um PDF oficial completo, em unidades e com identidade e referência verificáveis, pode constituir a fonte primária suficiente. Não se impõe FRE como segunda representação obrigatória. O identificador e a versão da fonte de capital permanecem independentes do documento anual selecionado para o numerador.

Foi corrigida uma associação indevida de agregado em subclasse: o total de preferenciais não pode ser atribuído automaticamente ao único ticker PNA conhecido. O teste de regressão reproduz esse problema. A nota anual da Coelce separa PNA e PNB, embora o mapeamento de ativos então vigente não incluísse a PNB na posição de 2025.

O extrator em lote inicialmente usou a ordem textual de PDFium, que posicionou o título da coluna entre a unidade e a data; os diagnósticos desse ensaio ficaram preservados no lote 2. O lote seguinte usa o extrator visual já existente para pacotes nativos. A fonte MDIA real demonstrou depois dois formatos legítimos adicionais: `(Unidade)` no singular e composição na página física 9, após capas e sumários do RI. O adaptador agora reconhece Unidade/Unidades e os títulos explícitos da coluna antes da data, com limite de busca de 16 páginas. PDFs unitários diagramados pelo RI usam PDFium, que preserva separadamente rodapés sobrepostos; a intercalação visual corrompia o nome da companhia no PDFplumber. Identidade, versão, data e seis contagens continuam obrigatórias. Nenhuma exigência documental foi removida para acomodar a ordem do extrator.

## Fontes anuais que resolvem precisão

| Companhia | Posição | Emitidas ON | Tesouraria ON | Evidência |
|---|---|---:|---:|---|
| CSU Digital | 31/12/2025 | 41.800.000 | 451.325 | DFP oficial do RI, notas 20.1/20.2, página física 106; confirmação na nota 23 |
| Gafisa | 31/12/2025 | 11.162.216 | 1.646 | CVM/IPE, demonstrações anuais completas, versão 2, nota 14.1, página física 77 |
| Porto Seguro | 31/12/2025 | 646.586.060 | 6.226.051 | CVM/IPE, demonstrações anuais completas, versão 1, nota 27(a), página física 121 |
| Ecorodovias | 31/12/2025 | 696.334.224 | 712.998 | CVM/IPE, nota 24.1, página física 113; soma de acionistas e tesouraria conciliada |

Na Gafisa, o quadro inicial traz emitidas 11.162 e tesouraria 1.646 sob rótulo MIL, enquanto a nota informa 11.162.216 emitidas e 1.646 em tesouraria. Um fator uniforme aplicado aos campos produziria um erro. A precisão foi resolvida pelas contagens explícitas da nota, sem regra por magnitude.

Os pacotes nativos anuais em unidades acrescentam outros pontos documentais. O lote 4 contém o conjunto validado por XML/PDF; os lotes 3 e 4 se sobrepõem. Pacotes CVM gerados em downloads diferentes podem ter hashes diferentes por timestamp do arquivo renderizado, mantendo as mesmas contagens e referência. Portanto, novas provas físicas não equivalem a novos pontos de cobertura. Deduplicar os fatos por CNPJ, documento anual vinculado, classe, data da posição, emitidas, tesouraria e escala, preservando as diferentes representações como proveniência. As retiradas documentais abaixo têm precedência sobre suas propostas originais preservadas.

## Conflitos e retiradas de propostas

O arquivo `proposal_withdrawals_v2.json` identifica os fatos que não devem ser promovidos como quantidade resolvida:

- **Coelce:** PN agregado 32.899.995 corresponde a PNA 31.210.514 e PNB 1.689.481. Não usar 32.899.995 como PNA. O ponto ON 53.402.024 é uma informação separada.
- **Hercules:** o ponto PN 338.801 está documentado, mas a associação ao identificador PNA existente para HETA4 exige prova da classe ou correção do cadastro. A existência de um único ticker conhecido não basta.
- **Rossi:** o quadro nativo informa 20.272.198 ON; a nota 19(a) e a composição de acionistas apresentam 20.272.204. Uma nota adicional informa que a emissão completa ocorreu em fevereiro de 2026. A divergência de seis ações e a vigência não foram arbitradas.
- **Blau:** o quadro nativo informa emitidas 230.984.962, enquanto a nota 27.2 apresenta total 233.212.121, ambos com tesouraria 2.227.160. O informe de dezembro apresenta tesouraria 1.713.200; a bonificação de 30% tem data-base de janeiro de 2026. A consistência entre duas representações do quadro inicial não resolve a divergência de escopo e de data com as notas.

## Limites da B3 e dos arquivos FRE

O JavaScript publicado pela B3 foi preservado com hashes. `GetListedSupplementCompany` não forneceu tesouraria e data efetiva suficientes. `GetListedFinancial` apresenta composição de capital, posição de acionistas e free float com datas e semânticas diferentes. Para CSU, o título da composição é 16/12/2025, a informação de acionistas foi recebida em 24/09/2026 e a tesouraria aparece somente como percentual arredondado de 1,08%. A data cadastral de atualização em `GetDetail` não é data da quantidade. Esses campos não comprovaram posição exata no último pregão.

Os arquivos estruturados FRE consultados têm `Data_Composicao_Capital_Social` vazia nos registros da coorte retrospectiva examinada. Ano do arquivo, data de aprovação e uma data de última alteração genérica não foram promovidos como data efetiva da posição. Ausência de evento em uma API não foi tratada como prova de invariância.

## Arquivos consultáveis e validação

`capital_coverage_audit.json` e `.csv` indexam as companhias, o documento anual, a aquisição, o diagnóstico, as notas exatas e as retiradas. `capital_sources_manifest.json` preserva URLs, caminhos, hashes e identificadores das fontes. Os grandes ZIPs e PDFs podem ficar fora do pacote compacto, mantendo esses manifestos e os extratos relevantes.

`tests_green.txt` e `tests_green.json` preservam os 35 testes pertinentes da primeira revisão. **`tests_green_v2.txt` e `.json` registram 38 testes aprovados**, incluindo os formatos reais do RI. A amostra ALLOS DFP 155236 v1 foi validada em unidades: emitidas 504.190.947 ON, tesouraria 5.010.167 ON e PN zero; SHA256 do pacote `7fac55ae53e42baa6079740e8e153e9dbdccb3c95449222b14ff350743c570dc`. A amostra MDIA3T26, página física 9, declara 339.000.000 ON e 3.416.506 em tesouraria em 30/09/2026; SHA256 do PDF `de2e6e68e51a7accaa4f8558f6f252583ab026e2f21f00f40c57a82afbfcd247`. A validação de escala e identidade não afirma ausência de eventos entre essa posição e um pregão.

As matrizes finais dos cenários e seus registros de execução determinam quais desses pontos se converteram em capitalização e yield completos. Esta pesquisa não fixa uma meta de resultados e não altera os requisitos de identidade, preço, eventos ou exercício anual.
