# Observatório FCF

Aplicação local Python/Pandas/FastAPI, com HTML/CSS/JavaScript nativo. Seleciona DFP anual pela última entrega de cada CNPJ, preserva todo o universo histórico e separa cálculo validado, prévia aritmética e pendências. Os originais do notebook e do TCC permanecem intactos.

A etapa 2 corrige os quadros zerados da TIM, adiciona revisões documentais de CAPEX e integra mercado em lote. [Comparação real antes/depois](docs/RESULTADOS.md), [memórias](docs/MEMORIAS_REAIS.md), [fontes](docs/FONTES.md) e [testes/capturas](docs/VALIDACAO.md).

## Iniciar no Windows / PowerShell

Python 3.11 ou superior, na pasta do projeto:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e "."
.\.venv\Scripts\python.exe -m fcf.cli serve
```

Abra **http://127.0.0.1:8000**; API documentada em **http://127.0.0.1:8000/docs**. Outra porta: `serve --port 8001`. Não é necessário ativar o ambiente nem mudar a política do PowerShell. A instalação é editável porque a aplicação utiliza `config/`, `web/` e `data/` da pasta do projeto.

Alternativa com Python e dependências já instalados:

```powershell
$env:PYTHONPATH = "src"
python -m fcf.cli serve
```

## DFP: coletar, atualizar e processar

```powershell
.\.venv\Scripts\python.exe -m fcf.cli collect
.\.venv\Scripts\python.exe -m fcf.cli process
# Coleta e processamento juntos:
.\.venv\Scripts\python.exe -m fcf.cli update
# Histórico separado, sem substituir a execução atual:
.\.venv\Scripts\python.exe -m fcf.cli process --scenario historical --as-of 2026-03-12 --reference-year 2025
```

A interface executa essas etapas em segundo plano e mantém a última execução concluída acessível. Um bloqueio compartilhado impede atualização simultânea por CLI/API. Se houver queda abrupta, confira o PID de `data/execution.lock` antes de remover o bloqueio residual.

## Mercado em lote: caminho executado nesta entrega

Há três fontes distintas: **coleta automática do FCA**, **consulta automática à brapi** e **importação de tabelas documentadas** de capital, preços e eventos. A importação não é apresentada como coleta automática de PDFs.

```powershell
# Identificação oficial CNPJ/CVM/ativo/classe em lote:
.\.venv\Scripts\python.exe -m fcf.cli market-identities --year 2025
# Também aceita ZIP legitimamente obtido, sem baixar novamente:
.\.venv\Scripts\python.exe -m fcf.cli market-identities --year 2025 --archive docs/evidencias/etapa2/cvm_fca2025.zip

# Importa tabelas com múltiplas companhias; não precisa de JSON completo por empresa:
.\.venv\Scripts\python.exe -m fcf.cli market-import config/market_import_2025
# Consulta preços brutos dos ativos das posições importadas:
.\.venv\Scripts\python.exe -m fcf.cli market-prices
# Consulta seletiva, apenas para ativos identificados no FCA da referência:
.\.venv\Scripts\python.exe -m fcf.cli market-prices --symbols PETR4 VALE3 ITUB4 --reference 2025-12-31
# Reprocessa a aplicação com as evidências novas:
.\.venv\Scripts\python.exe -m fcf.cli process
```

O FCA usa junção completa entre seções por CNPJ, referência, versão e identificador. A classe vem do campo explícito; não é inferida pelo sufixo. Vigência é limitada ao ano do cadastro e ao início/fim de negociação informados. Instrumentos inválidos e units são registrados separadamente, sem somá-los às ações subjacentes. Conflitos de classe, alias e preços de símbolo renomeado exigem reconciliação. Uma identidade no FCA não prova negociação atual, quantidade ou preço.

Na brapi, somente `rawClose` é aceito. `close` ou `adjustedClose` não o substituem. O endpoint retorna 401 para alguns ativos sem token e permite alguns de demonstração. Nesta execução TIMS3/WEGE3/PETR3 retornaram 401; PETR4/VALE3/ITUB4 retornaram preços brutos. Para ampliar conforme seu plano, configure uma credencial própria **sem gravá-la nos arquivos**:

```powershell
$env:BRAPI_TOKEN = "SUA_CREDENCIAL"
.\.venv\Scripts\python.exe -m fcf.cli market-prices
```

401/403 são registrados como credencial;429/5 xx ou erro de rede como falha temporária;404 como ausência de histórico; falta de `rawClose` como preço bruto indisponível. Snapshots e tentativas ficam em `data/market/`. Ausência não vira zero. Preço importado de relatório oficial tem precedência explícita sobre uma cotação coletada para o mesmo ativo/data; preços coletados podem ser atualizados.

## Formato dos arquivos de importação

CSVs **UTF-8**, separador **vírgula**, números com ponto decimal, identificadores como texto, datas ISO `YYYY-MM-DD`. Fonte e localização são obrigatórias. Tabelas ausentes são preservadas; uma tabela presente substitui aquela seção do lote. O comando valida todas as entradas antes de publicar `bundle.json`.

| Arquivo | Colunas obrigatórias |
| --- | --- |
| `assets.csv` | `cnpj,cvm,class_id,kind,ticker,valid_from,valid_to,source,location` |
| `capital.csv` | `cnpj,document_id,reference,version,class_id,issued,treasury,scale,precision,source,location` |
| `quotes.csv` | `ticker,date,price,currency,adjusted,source,location` |
| `events.csv` | `cnpj,document_id,reference,from_date,to_date,status,source,location,reason` |

Quantidades `issued` e `treasury` devem estar em **unidades exatas**, para todas as classes. `kind` é ON/PN; classes PNA/PNB permanecem separadas. `scale` informa a conversão **comprovada** do CSV CVM para unidades, não a escala monetária. `precision=exact_override`, `kind` e `reconciliation_reason` opcionais suportam a reconciliação explícita de contagens exatas contra CSV sem precisão. O caso Vale mantém os dois conjuntos e12 golden shares; o preço dessas ações não é inventado. Não usar essa opção para corrigir escalas por magnitude.

`adjusted` aceita apenas `true` ou `false`; só preço bruto BRL válido pode alimentar o total. `events.status=verified` exige revisão com fonte, motivo e intervalo cobrindo posição/preço. O importador não audita a veracidade da URL: a revisão documental é uma atividade explícita, com responsável operacional pelo lote. Alteração de classe, desdobramento, grupamento, cancelamento e tesouraria devem estar refletidos nas quantidades da referência. A ausência de uma classe necessária impede o total de mercado.

Os CSVs fornecidos em `config/market_import_2025/` derivam das divulgações oficiais pesquisadas e contêm WEG, TIM e Vale. `scripts/prepare_stage2_evidence.py` materializa esses fatos e revisões já conferidos; **não é extrator genérico nem coletor automático de PDFs**. A evidência individual da Petrobras continua preservada como referência de duas classes. Os demais emissores não exigem JSON individual: basta importar as linhas documentadas nas mesmas tabelas.

## Política contábil e temporal

- Presença de linhas não comprova preenchimento. Consolidado com conteúdo útil tem preferência; consolidado aplicável sem DFC útil gera pendência. Quadros integralmente zerados exigem evidência; não há troca automática para individual.
- A individual da TIM foi aprovada especificamente para documento 154688, referência 2025-12-31 v1, pelas notas societárias. Um FCO zero em quadro com outros fluxos preenchidos permanece válido. Zero de quadro inteiro só é aprovado com revisão explícita de sua legitimidade.
- FCO é6.01; CAPEX inclui somente aquisições operacionais de caixa identificadas em 6.02. Arrendamentos, aplicações e participações não entram automaticamente. Revisões WEG/Vale/TIM ficam em `config/accounting_reviews.json`.
- Cada revisão vincula CNPJ, referência, versão, ID, conta, descrição, valor/sinal, escala/moeda, fonte/localização e validade. Mudança ou vencimento impede seu uso silencioso. A memória mostra revisões consumidas e a revalidação.
- `FCF = FCO − CAPEX` e `Yield = 100 × FCF / valor de mercado`. Prévia aritmética com pendência não é FCF validado. Valores completos negativos e zero continuam no ranking.
- Política retrospectiva: preço bruto no balanço ou pregão anterior em até 7 dias, classes na mesma data e eventos revisados. Não usa quantidades atuais para preço antigo nem realiza backtest. A associação dos preços anuais RI ao pregão 30/12/2025 é inferência declarada do calendário B3.

## Universo, API e persistência

O universo histórico de 1.219 CNPJs foi preservado, inclusive emissores cancelados e sem ações negociadas. O cadastro CVM atual é conciliado com o código da entrega; não representa situação histórica em todas as datas. A interface/API possuem filtros para ativas, canceladas, suspensas e sem situação informada, além de busca, setor, triagem opcional e paginação.

`GET /api/summary`, `/api/companies`, `/api/company/{cnpj}`, `/api/sectors`, `/api/job` e `/api/export?format=csv|json`. Exemplo de filtro: `/api/companies?registry=active`. Atualização: `POST /api/run`. O JSON exportado contém a memória integral; CSV exporta todo o universo, independente da página exibida. Escritas exigem `X-FCF-Client: web`; servidor local em 127.0.0.1.

`src/fcf/collection.py` coleta DFPs; `selection.py` seleciona entregas; `statements.py` avalia preenchimento/aplicabilidade; `accounting.py` e `reviews.py` calculam/classificam; `market_batch.py` integra as fontes; `market.py` valida requisitos; `calculations.py` ordena; `pipeline.py` reconcilia; `api.py` serve a interface em `web/`.

Brutos/snapshots/hashes ficam em `data/raw/`; lotes de mercado em `data/market/`; resultados e configurações por execução em `data/runs/`. Execução anterior e ponteiro de comparação: `docs/evidencias/etapa2/baseline_pointer.json`. Não se apagam execuções anteriores nem os originais.

## Testar e repetir a validação

```powershell
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m pip install -e ".[test]"
.\.venv\Scripts\python.exe -m playwright install chromium
# Com servidor ativo; executa processamento real e captura telas:
.\.venv\Scripts\python.exe scripts/validate_stage2_browser.py
.\.venv\Scripts\python.exe scripts/report_stage2.py
```

A suíte inicial teve 56 testes aprovados; a final 73, sem falhas/erros/pulados. Casos sintéticos estão distinguidos dos testes com documentos reais. O script de navegador anterior pertence à etapa 1 e espera apenas um indicador; use o script da etapa 2 acima. Capturas atuais e saídas em [VALIDACAO.md](docs/VALIDACAO.md).

O ranking ainda **não tem cobertura ampla**: há 308 companhias com identidade resolvida, quatro com quantidades/precisão conciliadas, três valores de mercado completos e dois yields. TIM e Vale continuam com pendências contábeis fundamentadas. Faltam credenciais e reconciliações documentais para ampliar esse conjunto. A coleta DFP aberta também não certifica toda reapresentação de exercícios antigos fora da atualização contínua da CVM. Consulte [resultados e limitações](docs/RESULTADOS.md) antes de interpretar a cobertura.
