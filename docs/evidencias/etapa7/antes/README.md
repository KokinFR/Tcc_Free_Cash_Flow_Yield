# Conciliação de capital e eventos — etapa 6

Esta etapa documenta as 21 candidatas retrospectivas e as 37 do último fechamento, novas fontes oficiais e correções de escopo, data e união de revisões por classe. [Resultados atuais](docs/RESULTADOS.md), [memórias](docs/MEMORIAS_REAIS.md) e [validação](docs/VALIDACAO.md). Os resultados de etapas anteriores abaixo são históricos.

A memória na aplicação apresenta o intervalo por classe e a informação faltante nas fontes. A matriz exportada inclui o período anual efetivo, datas, posições, revisões e pesquisa documental. `python scripts/report_results.py` gera os documentos a partir dos snapshots finais; `python scripts/verify_stage6_artifacts.py` confere as entregas.

# Conciliação de capital e eventos — etapa 5

Esta etapa documenta as 32 candidatas retrospectivas e as 37 do último fechamento, novas fontes oficiais e correções de escopo, data e união de revisões por classe. [Resultados atuais](docs/RESULTADOS.md), [memórias](docs/MEMORIAS_REAIS.md) e [validação](docs/VALIDACAO.md). Os resultados de etapas anteriores abaixo são históricos.

A memória na aplicação apresenta o intervalo por classe e a informação faltante nas fontes. A matriz exportada inclui o período anual efetivo, datas, posições, revisões e pesquisa documental. `python scripts/report_results.py` gera os documentos a partir dos snapshots finais; `python scripts/verify_stage5_artifacts.py` confere as entregas.

# Auditoria de bloqueios — etapa 4

Esta revisão acrescenta matriz por companhia/cenário, interseções reais, cobertura sobre CVM e ações B3 vigentes, correções comprovadas de zero/null, identidade e intervalo de eventos. [Resultados](docs/RESULTADOS.md) e [validação](docs/VALIDACAO.md). Os resultados da etapa 3 abaixo são históricos, preservados como contexto das fontes e do método.

A matriz está disponível na visão geral e na exportação: `GET /api/requirements?scenario=current&format=csv`; use `scenario=latest` para o último fechamento e `format=json` para as estruturas completas. Cada execução guarda `requirements_matrix.csv/json`. Para repetir o processamento use `python -m fcf.cli process` e `python -m fcf.cli process --scenario latest` no ambiente do projeto.

# Observatório FCF

Aplicação local Python/Pandas/FastAPI e HTML/CSS/JavaScript para o TCC sobre Free Cash Flow Yield. O numerador usa exclusivamente a **DFP anual CVM**, selecionada pela última entrega de cada companhia, incluindo reapresentações. O universo histórico permanece consultável, com cálculo validado, prévia aritmética e pendências separados.

A etapa 3 integra **yfinance 1.8.0**, conciliação estruturada DFP/FRE e dois cenários de preços. Originais do notebook e do TCC e execuções anteriores foram preservados. [Resultados antes/depois](docs/RESULTADOS.md) · [memórias](docs/MEMORIAS_REAIS.md) · [fontes](docs/FONTES.md) · [validação e telas](docs/VALIDACAO.md) · [pesquisa da etapa 3](docs/PESQUISA_ETAPA3.md).

## Executar no Windows / PowerShell

Na pasta do projeto, com Python 3.11 ou superior:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e "."
.\.venv\Scripts\python.exe -m fcf.cli serve
```

Aplicação: **http://127.0.0.1:8000**. API: **http://127.0.0.1:8000/docs**. Outra porta: `serve --port 8001`. A instalação editável utiliza `config/`, `web/` e `data/` desta pasta. Não é necessário ativar o ambiente nem alterar a política do PowerShell. A versão efetivamente testada do ambiente está nas evidências.

## Coletar com yfinance e processar

```powershell
# Coleta preços, concilia capital CVM e processa o retrospectivo:
.\.venv\Scripts\python.exe -m fcf.cli process --market-provider yfinance
# Mesmo numerador anual, preços no último fechamento; usa evidências coletadas:
.\.venv\Scripts\python.exe -m fcf.cli process --scenario latest

# Coleta separada, com diagnóstico que não alimenta a valoração:
.\.venv\Scripts\python.exe -m fcf.cli market-yfinance --batch-size 5 --diagnostics PETR3 PETR4 WEGE3 TIMS3 VALE3
.\.venv\Scripts\python.exe -m fcf.cli market-capital
.\.venv\Scripts\python.exe -m fcf.cli process
```

Na tela **Atualização de dados**, selecione o cenário e **Coletar com yfinance e conciliar capital CVM**. A API inicia o trabalho em segundo plano e mantém a execução anterior consultável. Para repetir somente os cálculos locais, selecione **Reprocessar evidências e cache locais** e desmarque a atualização da CVM. Também é possível conciliar novamente o capital sem coletar preços.

O coletor usa os tickers do FCA com `.SA`, sem inferir identidade por nome/sufixo. Descobre os cadastros do ano da coleta e do ano anterior. Uma série por símbolo atende às referências anuais compatíveis e ao último fechamento. Não consulta `cashflow`, `freeCashflow`, ITR ou TTM para substituir FCO/CAPEX.

Parâmetros explícitos: `interval=1d`, `auto_adjust=False`, `back_adjust=False`, `actions=True`, `repair=False`, `keepna=True`, `rounding=False`, `prepost=False`, timeout de 15 segundos. O início é inclusivo e o fim exclusivo. Barras em formação são descartadas até o fim da sessão mais 15 minutos. Data solicitada e pregão encontrado ficam registrados.

`auto_adjust=False` ainda retorna OHLC ajustado por splits. O adaptador reconstrói a base histórica com os fatores dos splits posteriores ao pregão, observados na série até a coleta. Guarda preço original, fator, eventos e base de ajuste. Cobertura incompleta mantém o preço não comprovado. Isso não demonstra ausência de emissões, cancelamentos ou mudanças de tesouraria.

Concorrência de uma consulta; lotes de 1 a 20 ativos (padrão 5); até duas tentativas por série, com espera progressiva; novas consultas param após 429. Cache de sucesso até 6 horas e de falha até 30 minutos, com invalidação quando uma nova sessão termina após a coleta. Lotes só em cache não esperam entre grupos. Snapshots gzip, hashes, respostas, parâmetros e versão ficam em `data/yfinance/`, excluído do versionamento. As estatísticas contam consultas lógicas por ativo e tentativas do adaptador, não cada chamada HTTP interna da biblioteca.

## Cenários e datas

| API/CLI | Tela | Numerador | Denominador |
| --- | --- | --- | --- |
| `current` (padrão existente) | Retrospectivo · referência do balanço | Última DFP anual recebida por companhia | Capital anual e fechamento compatível, até sete dias antes, com eventos revisados |
| `latest` | Última DFP / último fechamento | A mesma última DFP anual | Último fechamento diário concluído, com posição acionária válida nesse pregão |
| `historical` | Histórico · corte de entregas | DFP selecionada no corte/exercício informado | Valoração retrospectiva da referência selecionada |

Cada cenário conserva seu ponteiro `data/latest_<scenario>.json` e uma execução própria. `current` conserva o comportamento anterior; não significa cotação atual. O histórico não é backtest: os ZIPs podem não preservar o conteúdo de versões antigas. Exercício, documento, recebimento, posição acionária, pregão, fonte e pendências aparecem na memória e no CSV/JSON.

## DFP, cadastro e fontes alternativas

```powershell
.\.venv\Scripts\python.exe -m fcf.cli collect
.\.venv\Scripts\python.exe -m fcf.cli update
.\.venv\Scripts\python.exe -m fcf.cli process --scenario historical --as-of 2026-03-12 --reference-year 2025
# Também aceita arquivos oficiais já obtidos:
.\.venv\Scripts\python.exe -m fcf.cli market-identities --year 2025 --archive docs/evidencias/etapa2/cvm_fca2025.zip
.\.venv\Scripts\python.exe -m fcf.cli market-capital --fre-archive 2025=docs/evidencias/etapa2/cvm_fre2025.zip --fre-archive 2026=docs/evidencias/etapa2/cvm_fre2026.zip
.\.venv\Scripts\python.exe -m fcf.cli market-import config/market_import_2025
.\.venv\Scripts\python.exe -m fcf.cli market-prices
.\.venv\Scripts\python.exe -m fcf.cli market-prices --symbols PETR4 VALE3 ITUB4 --reference 2025-12-31
```

Os anos dos exemplos são escolhas de reprodução, não fixações do processamento. A brapi continua disponível, com `BRAPI_TOKEN` opcional conforme o plano. Só aceita `rawClose`; não o substitui por `close`/`adjustedClose`. Falhas de credencial e snapshots reais da etapa 2 permanecem preservados.

Preços documentados/importados têm precedência sobre coleta do mesmo pregão; fonte escolhida e alternativas são guardadas. Os campos Yahoo `marketCap`, `sharesOutstanding` e `get_shares_full` são diagnósticos com datas e abrangência não certificadas. Não entram no valor por classes; PETR3/PETR4 não são somados por `marketCap`.

## Capital e importação

O CSV DFP não fornece escala acionária explícita. A regra automática compara contagens inteiras ON, PN e total à emissão/integralização do FRE da mesma referência, exigindo igualdade exata, aprovação não posterior e classes unívocas. Não testa fatores por magnitude. O FRE corrobora a unidade; tesouraria e posição permanecem da DFP, com validade limitada à referência anual. Data de composição vazia no FRE não autoriza quantidades no último fechamento.

CSVs UTF-8, separados por vírgula; identificadores como texto e datas ISO. Tabelas ausentes são preservadas; cada tabela presente substitui sua seção. Fonte e localização são obrigatórias. O lote só é publicado após validar todas as entradas.

| Arquivo | Colunas obrigatórias |
| --- | --- |
| `assets.csv` | `cnpj,cvm,class_id,kind,ticker,valid_from,valid_to,source,location` |
| `capital.csv` | `cnpj,document_id,reference,version,class_id,issued,treasury,scale,precision,source,location` |
| `quotes.csv` | `ticker,date,price,currency,adjusted,source,location` |
| `events.csv` | `cnpj,document_id,reference,from_date,to_date,status,source,location,reason` |

`issued` e `treasury` são unidades inteiras exatas. `scale` é a conversão comprovada do CSV CVM, independente de `ESCALA_MOEDA`. ON/PN e subclasses precisam de separação. Não somar units/ADRs às ações subjacentes nem ratear tesouraria de PN por proporção.

Campos opcionais `position_date` e `valid_to` documentam posição e limite comprovado; ausência de `valid_to` não significa vigência indefinida. `precision=exact_override`, `kind` e `reconciliation_reason` permitem revisão contra a representação anual original: contagens exatas que substituem um CSV sem precisão ou uma posição posterior com fonte própria. Todas as classes, tesouraria, unidade e vigência precisam estar comprovadas. No cenário `latest`, a posição pode diferir da anual; a memória preserva ambas e distingue mudança de posição de correção de precisão. A URL informada não é auditada automaticamente.

`adjusted` deve ser `true` ou `false`. O preço validado precisa ser positivo, BRL e compatível com o capital. `events.status=verified` exige fonte, motivo e intervalo. Posição e todos os preços na mesma data dispensam transporte temporal; fora disso, ausência de splits no Yahoo não aprova o intervalo de capital. JSON individual e sua importação pela tela permanecem como revisão complementar.

## Regras contábeis e cobertura

```text
FCF = FCO da conta 6.01 − CAPEX de aquisições operacionais, como desembolso positivo
Valor de mercado = soma por classe [preço × (emitidas − tesouraria)]
FCF Yield (%) = 100 × FCF / valor de mercado
```

O total 6.02 não é CAPEX. Consolidado com conteúdo útil tem preferência; quadros integralmente zerados exigem evidência de aplicabilidade. A individual da TIM é revisão específica do documento 154688. Ausente, zero comprovado, ambíguo e conflitante são estados distintos. Arrendamentos, aplicações, participações e alienações não entram automaticamente. Revisões vinculam documento, versão, conta, descrição, valor, escala/moeda, fonte/localização e validade.

As regras da etapa 3 reconhecem aplicações em imobilizado/intangível, software, ativo fixo e movimentos explícitos de caixa restrito/capital societário. “Outros” continua exigindo composição. TIM mantém FCO R$ 13.440.069.000 e FCF provisório; WEG mantém FCF R$ 3.759.712.000; Vale preserva contagens exatas e 12 golden shares sem preço inventado. Yields negativos, zero ou elevados não recebem ajuste por magnitude. Triagem opcional permanece separada do ranking.

O universo distingue ações identificadas, ausência de ação B3 no cadastro da data, identidade não resolvida e somente units. Falta de mercado nesses emissores não é erro contábil. FCF, quantidades, preços, eventos e yield completo são requisitos independentes. [Contagens observadas por cenário](docs/RESULTADOS.md).

## API, armazenamento e validação

`GET /api/summary`, `/api/companies`, `/api/company/{cnpj}`, `/api/sectors`, `/api/job`, `/api/export?format=csv|json`. Use `scenario=current|latest|historical`. Exemplos: `/api/companies?trading=no_equity_identified`, `?registry=active`, `?status=calculado`. CSV e JSON exportam todo o universo do cenário.

`POST /api/run`, com cabeçalho `X-FCF-Client: web`:

```json
{"refresh": false, "scenario": "current", "market_provider": "yfinance", "reconcile_capital": true}
```

`as_of` e `reference_year` são exclusivos de `historical`. A resposta é 202 e o trabalho roda em uma thread, acompanhado por `/api/job`. CLI e API compartilham `data/execution.lock`. Se houver encerramento abrupto, confira o PID antes de remover um bloqueio residual. O servidor escuta somente 127.0.0.1.

Execuções guardam resultados, catálogo, seleção, configurações, revisões e lote integral em `data/runs/<id>/`. As fontes DFP e os snapshots têm hashes. `yahoo.py`, `capital.py`, `market_service.py` e `market_selection.py` complementam os módulos existentes.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
# Para repetir o navegador, se necessário:
.\.venv\Scripts\python.exe -m pip install -e ".[test]"
.\.venv\Scripts\python.exe -m playwright install chromium
# Com servidor ativo; inicia execução real e salva capturas:
.\.venv\Scripts\python.exe scripts/validate_stage3_browser.py
.\.venv\Scripts\python.exe scripts/report_results.py
```

Casos sintéticos são distinguidos das respostas reais preservadas. O primeiro lote de 431 ativos teve 363 atendidos e 68 malsucedidos; uma repetição recuperou todos do cache sem rede. A cobertura de yields ainda é limitada por capital/eventos e CAPEX residual. ZIPs antigos da CVM não certificam a última entrega global. Não foram feitos backtest, teste de carga ou avaliação com usuários.
