# Pesquisa de mercado — etapa 2

Verificação em **13/11/2026**, entre 15:20 e 15:24 UTC. Pesquisa em documentação e respostas dos próprios responsáveis pelas fontes. Os arquivos originais e metadados HTTP estão em [evidencias/etapa2](evidencias/etapa2/), com [manifesto SHA256](evidencias/etapa2/MANIFESTO_MERCADO_SHA256.json) dos arquivos presentes na conferência final desta pesquisa. Não houve coleta automatizada da página B3 Cotações Históricas, autenticação, CAPTCHA ou contorno de bloqueios. Esta nota registra pesquisa e exemplos; não modifica o código nem configurações da aplicação.

## Resultado utilizável

Há uma rota concreta em lote: **FCA da CVM para CNPJ/CVM/ticker/espécie/classe/composição de units**, DFP para posição histórica de capital, e uma API contratada ou arquivo legítimo para preços e eventos. Não é necessário manter um JSON manual por companhia. O FCA é a fonte de valores mobiliários negociados; procurar esse mapeamento apenas no FRE perde a fonte correta. O [conjunto FCA](https://dados.cvm.gov.br/dataset/cia_aberta-doc-fca) disponibiliza os CSV estruturados e licença ODbL.

Também foi possível obter **preços brutos explícitos de três ativos sem token**, com a brapi, nos tickers de demonstração. Isso é uma observação técnica reproduzida nesta sessão, não uma garantia de que todo o mercado seja gratuito. WEGE3 sem token retornou 401.

| Necessidade | Fonte observada | Resultado / limitação |
| --- | --- | --- |
| Identidade em lote | CVM FCA anual | Centenas de companhias; CNPJ, CVM, ticker, ON/PN/classe e composição de units; sem ISIN |
| ISIN | B3 GetDetail / eventos brapi | WEG corroborada na B3; ISIN de PETR4, VALE3 e ITUB4 nos eventos; cobertura histórica precisa de vigência |
| Quantidade histórica | DFP ComposiçãoCapital, corroborada por FRE e RI | FRE atual pode incorporar alteração de 2026 em documento rotulado 2025; não transportar automaticamente |
| Preço bruto 30/12/2025 | brapi `includeRaw=true` | PETR4, VALE3, ITUB4 retornaram `rawClose`; WEGE3 requer token |
| Eventos | brapi v2 dividendos e renomes | Lote real com bonificações, dividendos, JCP e mudanças de ticker; datas ex podem ser nulas |
| Arquivo de preços amplo | Importação de CSV/ZIP legitimamente obtido | COTAHIST pode ser importado sem automatizar a página restrita; conservar autorização/proveniência |
| Provedor alternativo | Fintz | Documenta JSON e Parquet de todos os tickers; exige chave; URLs testadas retornaram 404 nesta sessão |

## 1. CVM FCA: identidade de centenas de companhias

Downloads reais HTTP 200, sem credenciais:

- [FCA 2025 oficial](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FCA/DADOS/fca_cia_aberta_2025.zip): 383.613 bytes; cópia [cvm_fca2025.zip](evidencias/etapa2/cvm_fca2025.zip).
- [FCA 2026 oficial](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FCA/DADOS/fca_cia_aberta_2026.zip): 363.925 bytes; cópia [cvm_fca2026.zip](evidencias/etapa2/cvm_fca2026.zip).
- [Dicionário FCA oficial](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FCA/META/fca_cia_aberta.zip): cópia [cvm_fca_dictionary.zip](evidencias/etapa2/cvm_fca_dictionary.zip). A tentativa com nome `meta_fca_cia_aberta.zip` retornou 404; o nome correto é `fca_cia_aberta.zip`.

Os CSV internos são delimitados por `;`, codificados em Latin-1. Não usar float para CNPJ ou código CVM; preservar zeros à esquerda. Os três membros necessários são:

1. `fca_cia_aberta_valor_mobiliario_2025.csv`: ativo, espécie/classe e negociação.
2. `fca_cia_aberta_geral_2025.csv`: código CVM, cadastro e situação do emissor.
3. `fca_cia_aberta_2025.csv`: índice de documentos, recebimento e link do documento.

Cabeçalho real do membro de valores mobiliários:

```text
CNPJ_Companhia;Data_Referencia;Versao;ID_Documento;Nome_Empresarial;Valor_Mobiliario;Sigla_Classe_Acao_Preferencial;Classe_Acao_Preferencial;Codigo_Negociacao;Composicao_BDR_Unit;Mercado;Sigla_Entidade_Administradora;Entidade_Administradora;Data_Inicio_Negociacao;Data_Fim_Negociacao;Segmento;Data_Inicio_Listagem;Data_Fim_Listagem
```

O `geral` contém `Codigo_CVM` e compartilha a chave **CNPJ_Companhia + Data_Referencia + Versao + ID_Documento**. O índice principal usa nomes diferentes:

```text
CNPJ_CIA;DT_REFER;VERSAO;DENOM_CIA;CD_CVM;CATEG_DOC;ID_DOC;DT_RECEB;LINK_DOC
```

Relacionar `ID_Documento` a `ID_DOC` e conferir CNPJ, referência e versão. `DT_RECEB` é a data de disponibilidade documental, distinta da vigência de negociação e da data de referência. Na amostra, todos os registros selecionados encontraram CVM e recebimento.

Contagens próprias sobre os ZIP baixados, antes de validar ticker, vigência e ambiguidades:

| Arquivo | Valores mobiliários totais | Ações ON/PN e units, Bolsa/B3, código preenchido | CNPJs | Códigos distintos |
| --- | ---: | ---: | ---: | ---: |
| 2025 | 995 | 503 (364 ON, 127 PN, 12 units) | 376 | 490 |
| 2026 | 968 | 484 (348 ON, 125 PN, 11 units) | 354 | 469 |

As contagens **não equivalem a ativos válidos no corte**. Saídas de pesquisa já geradas, com os campos originais acrescidos de `Codigo_CVM`, `DT_RECEB` e `Fonte_URL`: [fca_acoes_units_b3_2025.csv](evidencias/etapa2/fca_acoes_units_b3_2025.csv), [2026](evidencias/etapa2/fca_acoes_units_b3_2026.csv). As contagens estão em [fca_contagens.json](evidencias/etapa2/fca_contagens.json). São evidências derivadas da pesquisa, não cadastros aprovados.

Exemplos reais completos em [fca_exemplos_2025.json](evidencias/etapa2/fca_exemplos_2025.json) e [2026](evidencias/etapa2/fca_exemplos_2026.json):

| CNPJ | CVM | Ticker | Espécie / classe | Composição |
| --- | --- | --- | --- | --- |
| 33.000.167/0001-01 | 009512 | PETR3 | Ações Ordinárias | — |
| 33.000.167/0001-01 | 009512 | PETR4 | Ações Preferenciais; classe específica vazia | — |
| 84.429.695/0001-11 | 005410 | WEGE3 | Ações Ordinárias | — |
| 33.592.510/0001-54 | 004170 | VALE3 | Ações Ordinárias | — |
| 02.421.421/0001-11 | 024929 | TIMS3 | Ações Ordinárias | — |
| 60.872.504/0001-23 | 019348 | ITUB4 | Ações Preferenciais | — |
| 07.859.971/0001-30 | 020257 | TAEE11 | Units | `1 ON / 2 PN` |
| 00.001.180/0001-26 | 002437 | ELET6, FCA 2025 | PNB / Preferencial Classe B | — |
| 00.001.180/0001-26 | 002437 | AXIA7, FCA 2026 | PNC / Preferencial Classe C | — |

A classe deve vir de `Valor_Mobiliario` e dos campos de classe; o último dígito do ticker serve apenas como validação auxiliar. Units representam cestas: não somar seu valor de mercado ao das ações subjacentes, nem multiplicar sua cotação por todo o capital ON/PN.

### Exemplo mínimo de extração em lote

Este exemplo lê um ZIP já obtido e preserva as linhas de origem. Não certifica as identidades nem faz requisições de rede:

```python
import csv
import io
from zipfile import ZipFile

year = 2025
with ZipFile(f"docs/evidencias/etapa2/cvm_fca{year}.zip") as archive:
    def rows(member):
        return list(csv.DictReader(
            io.TextIOWrapper(archive.open(member), encoding="latin-1"),
            delimiter=";",
        ))

    securities = rows(f"fca_cia_aberta_valor_mobiliario_{year}.csv")
    general = rows(f"fca_cia_aberta_geral_{year}.csv")
    documents = rows(f"fca_cia_aberta_{year}.csv")

key = ("CNPJ_Companhia", "Data_Referencia", "Versao", "ID_Documento")
general_by_key = {tuple(row[column] for column in key): row for row in general}
document_by_id = {row["ID_DOC"]: row for row in documents}
for row in securities:
    if row["Mercado"] != "Bolsa" or row["Sigla_Entidade_Administradora"] != "B3":
        continue
    if row["Valor_Mobiliario"] not in {"Ações Ordinárias", "Ações Preferenciais", "Units"}:
        continue
    issuer = general_by_key[tuple(row[column] for column in key)]
    document = document_by_id[row["ID_Documento"]]
    # Emitir CSV com os campos de origem + Codigo_CVM + DT_RECEB.
```

### Ambiguidades observadas e tratamento necessário

- Códigos como `000000`, `0000`, `8192`, `713854` e `SJOS` aparecem no arquivo; não são tickers completos automaticamente aprováveis. Validar sintaxe e cobertura.
- Há intervalos repetidos para PDTC3, NEXP3 e outros; selecionar pela vigência no dia alvo, mantendo o histórico. Duplicatas equivalentes podem ser consolidadas com proveniência; conflitos não.
- CRTE3 aparece simultaneamente como ON e como PN com texto de classe `Ordinária Classe A`. Esse conflito requer revisão; não resolver silenciosamente pelo sufixo 3.
- FCA 2025 ELET6 foi recebido em 11/08/2025, sem data final informada. FCA 2026 contém novos códigos AXIA. Uma data final vazia não comprova vigência eterna; cruzar renomes e avisos do emissor antes de cotar 30/12/2025.
- Os arquivos estruturados não são um arquivo completo de todas as versões antigas: o índice 2025 contém 1.301 documentos, mas `geral` tem 715 linhas. Reconstrução estritamente ponto no tempo precisa das versões documentais arquivadas e do corte de recebimento.
- Não há coluna ISIN no FCA observado. Não inventar ISIN nem tratá-lo como obrigatório para impedir todo uso do mapeamento; registrar ausência e corroborar quando necessário.

## 2. Capital: escala e limites da posição histórica

O [FRE estruturado](https://dados.cvm.gov.br/dataset/cia_aberta-doc-fre) oferece capital por espécie e classe e posição acionária. Downloads HTTP 200: [FRE 2025](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FRE/DADOS/fre_cia_aberta_2025.zip), [FRE 2026](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FRE/DADOS/fre_cia_aberta_2026.zip), [dicionário oficial](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FRE/META/meta_fre_cia_aberta.zip). Cópias locais `cvm_fre2025.zip`, `cvm_fre2026.zip`, `cvm_fre_meta.zip`.

`fre_cia_aberta_capital_social_2025.csv` tem `Tipo_Capital`, `Data_Autorizacao_Aprovacao`, `Quantidade_Acoes_Ordinarias`, `Quantidade_Acoes_Preferenciais` e `Quantidade_Total_Acoes`. O dicionário define quantidades como **numeric, precisão 18, escala decimal 0**, e `Valor_Capital` como precisão 18, escala 2. São contagens inteiras; não aplicar a escala monetária `MIL` das demonstrações a elas. O dicionário de capital possui algumas descrições vazias: a precisão SQL sozinha não comprova a unidade econômica de um documento diferente. A escala do DFP deve ser investigada no seu próprio leiaute.

Exemplos `Capital Emitido` no arquivo rotulado 2025, preservados em [fre_capital_2025_amostra.json](evidencias/etapa2/fre_capital_2025_amostra.json):

| Emissor | ON | PN | Versão / documento | Data de autorização informada |
| --- | ---: | ---: | --- | --- |
| Petrobras | 7.442.231.382 | 5.446.501.379 | 27 / 157150 | 02/04/2014 |
| WEG | 4.197.317.998 | 0 | 7 / 156519 | 29/04/2025 |
| TIM | 2.392.125.889 | 0 | 7 / 155986 | 11/02/1998 |
| Vale | 4.439.159.752 | 12 | 17 / 157225 | **30/04/2026** |

O exemplo Vale demonstra por que **Data_Referencia=2025-12-31 não certifica capital em 31/12/2025**. A última versão contém aprovação posterior. A posição em tesouraria também varia. Para o cálculo do valor de mercado em 2025, partir do DFP do exercício e de sua composição do capital, conferir escala e tesouraria, e reconciliar eventos entre a data da posição e a cotação.

`distribuicao_capital` apresenta free float; ele não equivale ao total emitido menos tesouraria. `posicao_acionaria` contém acionistas e relações hierárquicas; somar todas as linhas gera dupla contagem. O ZIP 2025/2026 observado não contém os membros estruturados de desdobramento/aumento/redução mencionados para versões antigas no catálogo; a presença de seus dicionários não demonstra dados atuais disponíveis.

## 3. Preços brutos e eventos em lote: brapi

O [contrato OpenAPI do provedor](https://api.brapi.dev/openapi.json) e a [documentação de histórico](https://brapi.dev/docs/acoes/historico) distinguem `rawClose` de `adjustedClose`. Os campos OHLC comuns podem estar ajustados. Para valor de mercado histórico, **não aceitar `close` como bruto só porque difere de `adjustedClose`**. Solicitar `includeRaw=true` e exigir `rawClose` finito, positivo, na data e classe corretas.

Chamada v2 real, sem header de autenticação, HTTP **200**, snapshot [brapi_v2_raw_demo.json](evidencias/etapa2/brapi_v2_raw_demo.json):

```text
GET https://brapi.dev/api/v2/stocks/historical?symbols=PETR4,VALE3,ITUB4&startDate=2025-12-30&endDate=2025-12-30&interval=1d&includeRaw=true
```

| Ativo | Data convertida em America/Sao_Paulo | rawClose | adjustedClose | Moeda |
| --- | --- | ---: | ---: | --- |
| PETR4 | 30/12/2025 | 30,82 | 29,24 | BRL, corroborada no endpoint quote |
| VALE3 | 30/12/2025 | 71,96 | 70,2614 | BRL, corroborada no endpoint quote |
| ITUB4 | 30/12/2025 | 39,23 | 38,5265 | BRL, corroborada no endpoint quote |

Todos os pontos têm Unix timestamp `1767063600` = 30/12/2025 03:00 UTC = meia-noite de São Paulo. O v2 histórico não traz moeda no próprio ponto; preservar o vínculo com cadastro do instrumento e com o quote. A consulta v1 equivalente também retornou campos `raw*`: [brapi_raw_without_pro.json](evidencias/etapa2/brapi_raw_without_pro.json). O preço PETR4 30,82 coincide com a evidência RI Petrobras já documentada neste repositório.

Formato real da resposta v2:

```json
{"results":[{"requestedSymbol":"PETR4","symbol":"PETR4","changed":false,"data":{"usedInterval":"1d","usedRange":"custom","historicalDataPrice":[{"date":1767063600,"open":30.8,"high":30.96,"low":30.65,"close":30.82,"volume":16880600,"adjustedClose":29.24,"rawOpen":30.8,"rawHigh":30.96,"rawLow":30.65,"rawClose":30.82}]}}]}
```

A [documentação geral do quote](https://brapi.dev/docs/acoes) identifica PETR4, MGLU3, VALE3 e ITUB4 como demonstração sem token. A documentação diz que `includeRaw` exige Pro em geral; o acesso de demonstração observado retornou o bruto mesmo sem token. Guardar a resposta e não presumir extensão dessa exceção. Consulta WEGE3 v2, mesmos parâmetros, respondeu:

```json
{"error":true,"message":"Token de autenticação não fornecido","code":"MISSING_TOKEN"}
```

Evidência: [brapi_v2_weg_no_token.json](evidencias/etapa2/brapi_v2_weg_no_token.json), metadado HTTP **401** no arquivo `.meta.json`. Não houve resposta 403 nessa verificação; não registrar um status suposto. Requisições simultâneas no primeiro teste também causaram **429** `RATE_LIMITED`, `concurrencyLimit:1`; usar lotes e serializar chamadas deste provedor, sem tentar exceder o limite.

### Eventos e renomes

A [API de dividendos](https://brapi.dev/docs/acoes/dividendos) informa que o filtro por datas usa pagamento para dinheiro e data-com para eventos em ações. `exDate` pode ser nulo. Teste em lote HTTP 200, sem token:

```text
GET https://brapi.dev/api/v2/stocks/dividends?symbols=PETR4,VALE3,ITUB4&startDate=2025-01-01&endDate=2026-01-31&includeRaw=true
```

Snapshot [brapi_v2_events_demo.json](evidencias/etapa2/brapi_v2_events_demo.json): PETR4 15 eventos em dinheiro; VALE3 4; ITUB4 20 em dinheiro e 2 em ações. ITUB4 tem bonificação fator `1.03`, aprovada 18/12/2025, data-com 23/12/2025, `exDate:null`; outra fator `1.1`, data-com 17/03/2025. Esses registros não permitem inventar a data efetiva ausente. ISINs retornados: PETR4 `BRPETRACNPR6`, VALE3 `BRVALEACNOR0`, ITUB4 `BRITUBACNPR1`. Distinguir `rate` de `rawRate`: há JCP ITUB4 com `rate=0.01713592233` e `rawRate=0.01765`.

Os [renomes](https://brapi.dev/docs/tickers/renomes) não exigem token, incluem data efetiva e podem incluir `conversionRatio`. Teste HTTP 200 e snapshot [brapi_renames.json](evidencias/etapa2/brapi_renames.json):

```text
GET https://brapi.dev/api/v2/tickers/renames?startDate=2024-01-01&endDate=2026-11-13
```

Não unir automaticamente séries de classes convertidas: o próprio provedor mantém históricos separados em conversões. Guardar `requestedSymbol`, `symbol`, `changed` e a evidência da conversão. O endpoint de [listagem de tickers](https://brapi.dev/docs/tickers) também respondeu 200 sem token (`type=stock&limit=2000`), 777 registros, mas não retornou CNPJ/CVM/ISIN; não substitui o FCA.

## 4. B3, Yahoo e Fintz: observações precisas

**B3 Empresas Listadas** é uma fonte distinta da página Cotações Históricas. O [GetDetail WEG testado](https://sistemaswebb3-listados.b3.com.br/listedCompaniesProxy/CompanyCall/GetDetail/eyJjb2RlQ1ZNIjo1NDEwLCJsYW5ndWFnZSI6InB0LWJyIn0=) respondeu HTTP 200 e vinculou CNPJ `84429695000111`, CVM `5410`, código `WEGE3`, ISIN `BRWEGEACNOR0`; snapshot [b3_weg_detail.txt](evidencias/etapa2/b3_weg_detail.txt). O parâmetro final é Base64 de `{"codeCVM":5410,"language":"pt-br"}`. Não representa uma posição histórica de capital. A tentativa de rota `GetCapital` respondeu **404, corpo vazio**; não é um endpoint confirmado. A leitura do bundle público do aplicativo foi guardada para rastreabilidade, não revelou uma rota `GetCapital`.

**Yahoo chart**: o teste direto `https://query1.finance.yahoo.com/v8/finance/chart/PETR4.SA?period1=1767052800&period2=1767139200&interval=1d&events=div%2Csplits` retornou **429**, corpo literal `Edge: Too Many Requests`, guardado em [yahoo_petr4_chart.txt](evidencias/etapa2/yahoo_petr4_chart.txt). Não houve 401/403, nem preços obtidos desta fonte. Não usar o erro como evidência de preço ou ajuste. Não foi tentado contornar o limite.

**Fintz**: a [documentação oficial](https://docs.fintz.com.br/endpoints/bolsa/) apresenta `/bolsa/b3/avista/cotacoes/historico` e `/bolsa/b3/avista/cotacoes/historico/arquivos`, este último como arquivo Parquet de todos os tickers, com fator de ajuste. O acesso normal requer `X-API-Key`. Sem chave, as duas URLs documentadas testadas no host `https://api.fintz.com.br` retornaram **404 `{"detail":"Not Found"}`**, não 401. Evidências `fintz_correct_unauth.json` e `fintz_batch_unauth.json`. O teste não demonstra se a causa é versão/rota/autorização; a integração permanece candidata dependente de credencial válida e confirmação do provedor. Não usamos a chave pública de teste nem credenciais do usuário.

## 5. Contrato recomendado para o adaptador

1. **Identidade**: importar ZIP FCA em lote e produzir uma tabela de ativos com CNPJ, CVM, ticker, espécie, classe, composição, início/fim de negociação, versão, documento, recebimento e fonte. Separar validade declarada e qualidade da evidência. Manter conflitos como pendências.
2. **Capital**: importar DFP de todos os emissores; armazenar emitidas e tesouraria separadamente, unidade/escala explícitas e data da posição. Registrar divergências com FRE/RI e eventos. Nunca trocar a quantidade histórica por `sharesOutstanding` atual de uma API.
3. **Preço**: adaptador de CSV/ZIP legítimo e adaptador de provedor em lote. API com `includeRaw=true`, `rawClose` obrigatório; arquivo COTAHIST preserva PREULT e FATCOT e normaliza preço unitário conforme leiaute. Decimal desde o texto original, sem arredondar cotações ou contagens cedo.
4. **Eventos**: tabela própria com classe/ISIN, tipo, data-com, data ex, aprovação, pagamento, fator e fonte; mudanças de ticker e conversões com vigência. Data ausente mantém pendência quando material para o cálculo.
5. **Estados verificáveis**: sem token para WEGE3 → `fornecedor_bloqueado` com HTTP401/código MISSING_TOKEN; sem `rawClose` → `preco_bruto_indisponivel`; resposta429 → `limite_provedor`; divergência de classe → `identidade_pendente`. Não fabricar cotação zero nem preencher do preço atual.
6. **Saída**: CSV/Parquet/SQLite único para várias companhias, com status e motivo por emissor/ativo e URLs/arquivos/SHA256 por evidência. Cada companhia pode ter diversas classes; valor de mercado completo exige cobertura de todas as classes relevantes e tratamento de units sem duplicação.

O formato v2 real em `brapi_v2_raw_demo.json`, o erro 401 real e o lote FCA permitem implementar e testar o adaptador com fixtures auditáveis. Dados de demonstração da API continuam dados reais: documentar a cobertura limitada e não apresentá-los como universo brasileiro completo.
