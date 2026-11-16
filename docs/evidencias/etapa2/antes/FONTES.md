# Fontes primárias para DFP, histórico de entregas e FCF Yield

Verificação realizada em 13/11/2026. Este documento distingue a documentação oficial, as observações feitas diretamente nos arquivos públicos e as propostas de tratamento da aplicação. Não foi feita coleta automatizada de cotações da B3, autenticação no Download Múltiplo nem tentativa de contornar CAPTCHA.

## Conclusões que afetam a implementação

- O CSV `dfp_cia_aberta_ANO.csv` é um índice de entregas e pode conter várias versões do mesmo exercício. As tabelas contábeis e de composição de capital do mesmo ZIP podem conter apenas a versão mais recente. Isso foi confirmado nas amostras abaixo.
- Os ZIPs históricos permitem iniciar o catálogo desde 2010, mas a política oficial não garante atualização de exercícios antigos. Rebaixar somente os cinco anos recentes não captura necessariamente uma reapresentação recebida hoje para um exercício anterior.
- Não foi identificada nem validada nesta pesquisa uma API anônima oficial que garanta um índice completo, atualizado e imutável de todas as entregas DFP. A consulta externa atual tem filtros úteis e CAPTCHA; o Download Múltiplo exige cadastro e tem semântica de última ação.
- A composição DFP fornece valores ON/PN e tesouraria, mas não expõe sua escala nesse CSV. Petrobras e WEG foram confirmadas em unidades; a Vale apresenta evidência de escala de milhares. Também faltam separação PNA/PNB, ticker, ISIN e composição de units. Escala e correspondências precisam de validação própria.
- Preço e balanço precisam de datas explícitas. Um yield de fim de 2025 calculado com DFP recebida em março de 2026 é uma análise retrospectiva e não pode ser usado como sinal conhecido em dezembro de 2025.

## 1. CVM: arquivos DFP e dicionário

A [página oficial do conjunto DFP](https://dados.cvm.gov.br/dataset/cia_aberta-doc-dfp) informa atualização semanal com reapresentações, cobertura das demonstrações e das seções de capital e pareceres. Expõe histórico desde 2010, incluindo arquivos fora da política de atualização, e identifica licença ODbL. A política descreve demonstrações entregues nos últimos cinco anos; não equivale a uma garantia de atualização perpétua de todos os arquivos históricos.

URLs operacionais:

| Recurso | Endereço oficial |
| --- | --- |
| Listagem de ZIPs anuais | [DFP/DADOS](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/) |
| Dicionário | [meta_dfp_cia_aberta_txt.zip](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/META/meta_dfp_cia_aberta_txt.zip) |
| Exemplo anual recente | [dfp_cia_aberta_2025.zip](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_2025.zip) |
| Primeiro ano disponível na listagem | [dfp_cia_aberta_2010.zip](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_2010.zip) |

Observação direta da listagem em 13/11/2026: anos disponíveis de 2010 a 2026. Arquivos 2010–2019 tinham modificação em 05/08/2024; 2020 em 29/12/2024; 2021 em 28/12/2025; 2022–2026 em 08/11/2026. São datas de publicação dos arquivos, não datas dos documentos. Isso materializa a diferença entre disponibilidade histórica e atualização histórica. [Listagem CVM](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/).

### Índice de documentos versus contas

No ZIP anual, o arquivo sem sufixo de demonstração, `dfp_cia_aberta_ANO.csv`, tem o cabeçalho:

```text
CNPJ_CIA;DT_REFER;VERSAO;DENOM_CIA;CD_CVM;CATEG_DOC;ID_DOC;DT_RECEB;LINK_DOC
```

O [dicionário oficial](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/META/meta_dfp_cia_aberta_txt.zip), arquivo interno `meta_dfp_cia_aberta.txt`, define `DT_RECEB` como data de recebimento, `DT_REFER` como referência, `ID_DOC` como identificador, `VERSAO` como versão e `LINK_DOC` como endereço para baixar o documento. `DT_RECEB` é `date` no domínio `AAAA-MM-DD`: não há horário nesse CSV. Uma versão contábil deve ser ligada ao índice por companhia, referência e versão; não basta a companhia e o ano.

Prova observada no [ZIP 2010](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_2010.zip), Banco do Brasil, CNPJ `00.000.000/0001-91`, referência `2010-12-31`:

| Versão no índice | ID_DOC | DT_RECEB |
| --- | --- | --- |
| 1 | 4822 | 2011-02-17 |
| 2 | 4823 | 2011-02-17 |
| 3 | 6945 | 2011-04-30 |

Para essa identidade, `dfp_cia_aberta_DFC_MI_con_2010.csv` continha somente versão 3. O ZIP não continha arquivo de composição de capital.

Prova mais recente no [ZIP 2025](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_2025.zip), Energisa, CNPJ `00.864.214/0001-06`, referência `2025-12-31`:

| Versão no índice | ID_DOC | DT_RECEB |
| --- | --- | --- |
| 1 | 155325 | 2026-03-12 |
| 2 | 155355 | 2026-03-13 |
| 3 | 155361 | 2026-03-13 |

As tabelas `DFC_MI_con` e `composicao_capital` continham apenas versão 3 para essa identidade. Logo, escolher a versão 1 no índice e usar os números da versão 3 cria uma mistura temporal. Para reconstruir o passado, é necessário recuperar e interpretar o documento daquela versão ou declarar os valores indisponíveis.

O sufixo anual dos ZIPs acompanha a referência das amostras, não o ano de recebimento: a DFP Petrobras de referência 2025, recebida em 2026, está no ZIP 2025. Portanto, uma nova entrega relativa a 2014 não pode ser presumida no ZIP do ano corrente.

## 2. Como detectar reapresentações de exercícios antigos

### Consulta externa atual

O [endereço antigo ENET](https://www.rad.cvm.gov.br/ENET/frmConsultaExternaCVM.aspx) informa descontinuação em 06/07/2026 e aponta para a [Consulta de Documentos ENETWeb](https://www.rad.cvm.gov.br/ENETWeb/frmConsultaExternaCVM.aspx). A página atual permite todas as companhias quando Empresa fica em branco; separa Data de Entrega, Data de Referência, Status, Tipo de entrega e Categoria, e exibe versão e data de entrega na grade. Para procurar novas entregas de exercícios antigos, o período deve ser aplicado a **Data de Entrega**, sem restringir a referência a anos recentes e sem selecionar apenas a última referência.

Inspeção do [JavaScript oficial da consulta](https://www.rad.cvm.gov.br/ENETWeb/js/forms/frmConsultaExternaCVM.js) confirmou método `ListarDocumentos` com integração reCAPTCHA v3/v2. Não foi executada consulta POST nem validada a cobertura integral da grade. Esse endereço de interface não deve ser anunciado como API pública estável.

### Download Múltiplo

A [página oficial de cadastro](https://www.gov.br/cvm/pt-br/assuntos/regulados/consultas-por-participante/companhias/download-multiplo-de-documentos-periodicos-e-eventuais) documenta a funcionalidade para ITR/DFP/IAN desde 02/01/2006 e exige cadastro junto à CVM para obtenção de login e senha. Não foram solicitadas credenciais nem realizado teste autenticado.

A [nota técnica oficial](https://www.gov.br/cvm/pt-br/assuntos/regulados/consultas-por-participante/companhias/download-multiplo-de-documentos-periodicos-e-eventuais/nota-tecnica-sobre-o-download-multiplo-de-informacoes-sobre-companhias) descreve POST para `https://seguro.bmfbovespa.com.br/rad/download/SolicitaDownload.asp`, com `txtLogin`, `txtSenha`, `txtData`, `txtHora` e `txtDocumento=DFP`. A janela máxima é 24 horas. O XML retorna links, código CVM, referência e situação; o esquema mostrado não fornece explicitamente os campos equivalentes a `DT_RECEB`, `VERSAO` e `ID_DOC`, que exigem enriquecimento.

**Limitação crítica da seção 4.3:** a seleção depende da última ação sobre o documento, não do seu recebimento. A nota mostra que ações posteriores podem fazer uma consulta histórica omitir o documento. Assim, o serviço ajuda a acompanhar alterações, mas não é, por si só, um diário imutável para reconstruir tudo que estava disponível em cada data. [Nota técnica, seção 4.3](https://www.gov.br/cvm/pt-br/assuntos/regulados/consultas-por-participante/companhias/download-multiplo-de-documentos-periodicos-e-eventuais/nota-tecnica-sobre-o-download-multiplo-de-informacoes-sobre-companhias).

### Tratamento proposto para o projeto

Estas são decisões de engenharia sugeridas, não garantias oferecidas pela CVM:

1. Iniciar o catálogo com o índice de **todos** os ZIPs históricos e manter cada entrega por identificador, companhia, referência e versão, preservando origem, data de coleta e hash.
2. Manter o catálogo de entregas separado dos fatos contábeis. A ausência do conteúdo de uma versão precisa ser explícita.
3. Monitorar novas entregas/ações em períodos contínuos, sem corte por exercício. Uma entrega antiga deve colocar a identidade correspondente na fila de atualização.
4. Recuperar o documento indicado por `LINK_DOC` e validar seus metadados e conteúdo. Só republicar o indicador depois de concluir a ingestão da versão correta.
5. Reconciliar periodicamente com consulta oficial e índices, incluir documentos cancelados/inativos no catálogo e decidir separadamente quais podem alimentar indicadores.
6. Manter pontos de controle e intervalos sobrepostos, guardar evidência de períodos consultados, falhas e cobertura. Sem fonte adicional validada, apresentar a cobertura como verificada até uma data, sem chamar o catálogo de completo.
7. Para estudos no tempo, usar apenas versões recebidas até a data de decisão. Como o índice não tem hora, adotar o próximo pregão após `DT_RECEB` como regra conservadora, registrada na metodologia, ou obter horário por documento antes de permitir o mesmo dia.

Uma garantia forte de completude ainda depende de validar operacionalmente uma fonte oficial para todas as entregas e reconciliar seus resultados. Ela **não está demonstrada** apenas pelo download dos ZIPs, pelo formulário público ou pela existência da nota técnica.

## 3. Composição do capital: unidades, classes e tesouraria

O [dicionário CVM](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/META/meta_dfp_cia_aberta_txt.zip), em `meta_dfp_cia_aberta_composicao_capital.txt`, e o [CSV de capital do ZIP 2025](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_2025.zip) apresentam:

| Campos | Tratamento |
| --- | --- |
| `QT_ACAO_ORDIN_CAP_INTEGR`, `QT_ACAO_PREF_CAP_INTEGR`, `QT_ACAO_TOTAL_CAP_INTEGR` | Quantidades do capital integralizado |
| `QT_ACAO_ORDIN_TESOURO`, `QT_ACAO_PREF_TESOURO`, `QT_ACAO_TOTAL_TESOURO` | Quantidades mantidas em tesouraria |
| `CNPJ_CIA`, `DT_REFER`, `VERSAO` | Identidade para vínculo ao documento |

O tipo das quantidades é `bigint`, escala decimal zero. **Isso não define a unidade econômica da quantidade.** Esse CSV não tem `ESCALA_MOEDA` nem campo equivalente de escala de ações, e as descrições dos seis campos de quantidade estão vazias no dicionário consultado. Não aplicar automaticamente a escala monetária nem assumir universalmente unidades. A seção da [DFP WEG 2025 disponibilizada pelo RI](https://api.mziq.com/mzfilemanager/v2/d/50c1bd3e-8ac6-42d9-884f-b9d69f690602/04c048b4-e203-06a7-4f36-7c894db628dd?origin=2) identifica expressamente o número de ações em unidades.

**Contraexemplo Vale:** no [ZIP CVM 2025](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_2025.zip), CNPJ `33.592.510/0001-54`, versão 2, ID `155313`, recebido em `2026-03-12`, o CSV de capital contém `4539007` ON e `270228` em tesouraria. A [composição acionária oficial Vale de 30/12/2025](https://vale.com/documents/44618/454961/December_Shareholder%2BStructure_p.pdf/a9fc39ad-229a-3ad1-ea78-ba36e2bf22c2?download=false&t=1768586150002&version=2.0) informa capital total `4.539.007.580`, tesouraria `270.227.427` e total excluída tesouraria `4.268.780.153`, incluindo 12 golden shares. Comparar os dois demonstra que o CSV não está em unidades para essa companhia; os números são compatíveis com milhares e perda de precisão. A multiplicação por mil não recupera a contagem exata do RI. A diferença na tesouraria também exige reconciliação da seção original e de sua data de posição, e não uma substituição silenciosa.

Portanto, guardar escala de ações, fonte que a comprova, data de posição, valores brutos e grau de precisão por documento. Se a escala não for comprovada, bloquear o cálculo automático do valor de mercado ou solicitar preenchimento fundamentado. Não escolher escala somente pela magnitude do número. Não foi concluído o download individual da DFP Vale nesta sessão, portanto a designação literal da escala na capa desse formulário permanece pendente; a incompatibilidade com unidades está comprovada pela comparação entre duas fontes primárias.

Proposta de valor de mercado: somar `preço da classe × (capital integralizado da classe − tesouraria da classe)`. Isso não é free float: ações do controlador continuam compondo o patrimônio de mercado. Não multiplicar todas as ações pelo preço de um único ticker se ON e PN têm preços distintos. Não somar units e suas ações subjacentes, pois geraria dupla contagem. Se há várias classes PN, é necessário obter a separação e o preço de cada classe ou marcar o valor de mercado como estimado/incompleto.

Cobertura observada: os ZIPs 2010 e 2011 não contêm `composicao_capital`; 2021 e 2025 contêm. Não foi determinado aqui o primeiro ano de cobertura dessa seção. Para anos sem capital, recuperar o formulário original, outra divulgação oficial ou aceitar entrada manual documentada; não preencher por quantidade atual.

## 4. Preços e identificação dos ativos na B3

A [página oficial Cotações Históricas](https://www.b3.com.br/pt_br/market-data-e-indices/servicos-de-dados/market-data/historico/mercado-a-vista/cotacoes-historicas/) informa série desde 1986, na moeda e forma de cotação da época, sem ajustes por inflação ou proventos. Na verificação, a página também proíbe expressamente coleta automatizada, inclusive por ferramentas de IA. Por isso, disponibilização para consulta não deve ser interpretada como autorização para montar um coletor. Para o produto, usar arquivo fornecido pelo usuário ou fonte com autorização de uso apropriada; não prometer integração automática aberta da B3.

O [layout oficial COTAHIST](https://www.b3.com.br/data/files/33/67/B9/50/D84057102C784E47AC094EA8/SeriesHistoricas_Layout.pdf) define registros de 245 bytes, `TIPREG=01`, `CODNEG`, `TPMERC`, `ESPECI`, `MODREF`, `PREULT`, `FATCOT` e ISIN. `PREULT` ocupa posições 109–121, com duas casas decimais implícitas; `FATCOT` ocupa 211–217. O fator distingue cotação unitária e por mil ações. A proposta é normalizar o preço por ação, preservar o bruto e selecionar mercado à vista (`TPMERC=010`), evitando misturar ações, opções, termo e fracionário. Essa regra de seleção deve ser validada para cada universo histórico.

Para resolver companhia/ativo, a [ficha oficial B3 da WEG](https://sistemaswebb3-listados.b3.com.br/listedCompaniesPage/main/5410/WEGE/overview?language=pt-br) relaciona CNPJ `84.429.695/0001-11`, CVM 5410, ticker `WEGE3` e ISIN `BRWEGEACNOR0`. Uma ficha atual não comprova o vínculo em todas as datas passadas: mudanças de ticker, classe e reorganizações precisam de vigência histórica.

## 5. Exemplo real reproduzível: Petrobras, exercício 2025

O [ZIP oficial DFP 2025](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_2025.zip) fornece a identidade:

| Campo | Valor |
| --- | --- |
| CNPJ / Código CVM | `33.000.167/0001-01` / `009512` |
| DT_REFER / VERSAO | `2025-12-31` / `1` |
| ID_DOC / DT_RECEB | `155122` / `2026-03-05` |
| Arquivo contábil | `dfp_cia_aberta_DFC_MI_con_2025.csv` |
| Período / moeda / escala | `2025-01-01` a `2025-12-31` / `REAL` / `MIL` |
| Caixa operacional `6.01` | `200333000` milhares de reais |
| Aquisições de imobilizado e intangíveis `6.02.01` | `-108714000` milhares de reais |
| Ações ON / PN integralizadas | `7442231382` / `5446501379` unidades |
| Tesouraria ON / PN | `0` / `0` |

O `LINK_DOC` no índice é [formulário CVM 155122](http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=155122). A presença desse endereço no índice foi confirmada; o download individual não foi testado nesta pesquisa.

O [RI oficial Petrobras, Informes de Rendimento](https://www.investidorpetrobras.com.br/servicos-ao-investidor/investidor-individual/informes-de-rendimento/), relaciona o mesmo CNPJ a PETR3 ON e PETR4 PN e informa cotação final de 2025: **R$ 32,57** e **R$ 30,82**, respectivamente. A página rotula a referência como 31/12/2025. A [publicação da própria B3 em 30/12/2025](https://borainvestir.b3.com.br/noticias/mercado/mercados-hoje-caged-e-ata-do-fed-estao-no-radar-dos-investidores-no-ultimo-pregao-do-ano/) confirma que aquele dia foi o último pregão do ano. Por evidência composta e inferência explícita, esses preços finais anuais são associados ao último pregão, **30/12/2025**. Não houve conferência linha a linha com COTAHIST; registrar origem do preço como RI Petrobras e origem do calendário como B3.

Com a convenção explícita de FCF simplificado = caixa operacional menos aquisições de imobilizado e intangíveis, os cálculos são:

```text
FCF = (200.333.000 − 108.714.000) × 1.000
    = R$ 91.619.000.000

Valor de mercado = 7.442.231.382 × 32,57 + 5.446.501.379 × 30,82
                 = R$ 410.254.648.612,52

FCF Yield retrospectivo = 91.619.000.000 / 410.254.648.612,52
                       = 22,332227% ≈ 22,33%
```

O cálculo é próprio, sobre dados oficiais identificados acima. Não é um indicador publicado ou endossado pela CVM/B3. Essa definição não ajusta arrendamentos, minoritários ou outras diferenças entre caixa operacional menos CapEx e FCFE/FCFF. Usar `6.02` inteiro como CapEx produziria outro número, pois inclui investimentos financeiros, desinvestimentos e dividendos recebidos. Os códigos de subcontas não fixas variam entre companhias; o mapeamento precisa preservar descrição e revisão humana.

Este exemplo verifica a aritmética retrospectiva. Não comprova uma estratégia sem antecipação de informação: a DFP só foi recebida em 05/03/2026. Para um sinal investível, obter os preços na data metodológica após o recebimento e verificar se quantidades de ações continuavam vigentes nessa data.

### Segunda conferência de capital e mapeamento: WEG

No mesmo [ZIP 2025](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_2025.zip): CNPJ `84.429.695/0001-11`, CVM `005410`, ID `154872`, versão 1, referência `2025-12-31`, recebimento `2026-02-25`. Capital: `4197317998` ON, zero PN, `1622025` ON em tesouraria, resultando em `4195695973` ações excluída tesouraria. A DFC consolidada usa `MIL`: CFO `6451033`, rubrica **Imobilizado** `6.02.02 = -2563450` e **Intangível** `6.02.03 = -127871`. As descrições isoladas dessas duas rubricas não dizem explicitamente “aquisição”; o classificador conservador implementado as mantém pendentes até revisão documental. Sua posição entre os fluxos de investimento e a apresentação separada de recebimentos por venda são evidências úteis para essa revisão, mas não se publicou um FCF completo para a WEG nesta entrega. A companhia ilustra que o CAPEX não deve ser fixado universalmente no código `6.02.01`. A correspondência a WEGE3 é documentada na [ficha oficial B3](https://sistemaswebb3-listados.b3.com.br/listedCompaniesPage/main/5410/WEGE/overview?language=pt-br).

## 6. Pendências antes de afirmar cobertura completa

- Validar uma consulta real do fluxo oficial de entregas, com credenciais próprias no Download Múltiplo quando aplicável, e medir lacunas contra o índice de versões.
- Verificar documentos reapresentados após a saída do exercício da política de atualização dos ZIPs.
- Recuperar e interpretar versões antigas para demonstrar cálculo no tempo; índice com data não substitui o conteúdo daquela versão.
- Definir uma origem autorizada de preços e seu calendário de pregões, registrar se são brutos ou ajustados e normalizar o fator de cotação.
- Completar o histórico de classes, units e eventos de capital entre a referência do balanço e a data do preço.

Até essas verificações, a aplicação pode apresentar os cálculos e a rastreabilidade das amostras verificadas, mas deve mostrar as limitações de cobertura e de temporalidade.
