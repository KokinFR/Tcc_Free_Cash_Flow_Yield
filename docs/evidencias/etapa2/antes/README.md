# Observatório FCF

Aplicação local para selecionar DFPs anuais da CVM, calcular FCO menos CAPEX e apresentar FCF Yield com memória de cálculo. Python, Pandas, FastAPI e frontend em HTML/CSS/JavaScript nativo. Os dois documentos recebidos permanecem intactos na raiz; nenhuma célula do notebook é executada.

## Iniciar no Windows / PowerShell

Na pasta do projeto, com Python 3.11 ou superior e acesso à internet para instalar dependências:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e "."
.\.venv\Scripts\python.exe -m fcf.cli serve
```

Abra **http://127.0.0.1:8000**. A documentação da API fica em **http://127.0.0.1:8000/docs**. Não é necessário ativar o ambiente virtual nem alterar a política de execução do PowerShell. Se a porta estiver ocupada, acrescente `--port 8001`.

Os resultados reais desta entrega já estão em `data/`. Em uma cópia nova sem esses dados, execute:

```powershell
# Descobre os anos disponíveis, coleta e processa a última entrega por companhia.
.\.venv\Scripts\python.exe -m fcf.cli update

# As duas etapas também podem ser executadas separadamente.
.\.venv\Scripts\python.exe -m fcf.cli collect
.\.venv\Scripts\python.exe -m fcf.cli process

# Histórico separado: exercício opcional, com corte da data de recebimento.
.\.venv\Scripts\python.exe -m fcf.cli process --scenario historical --as-of 2026-03-12 --reference-year 2025
```

Alternativa usando as dependências já instaladas no Python local, como na validação desta entrega:

```powershell
$env:PYTHONPATH = "src"
python -m fcf.cli serve
```

A tela **Atualização de dados** executa coleta/processamento em segundo plano e mostra etapas, conclusão ou falha. Desmarque a coleta para reprocessar o cache. O cenário histórico tem um ponteiro próprio e não substitui o atual.

## Como interpretar a cobertura

O universo nasce do catálogo de **todos os ZIPs DFP disponíveis desde 2010**, antes de exigir ticker, preços ou CAPEX. Cada CNPJ aparece uma vez, mesmo quando recebeu códigos CVM diferentes no histórico; o código da entrega selecionada é preservado nas junções. Inclui emissores históricos, cancelados, bancos, seguradoras, holdings e companhias sem ações negociadas. Não é uma lista apenas das ações atualmente listadas na B3. A situação e o setor provêm do cadastro CVM atual, conciliado ao CNPJ e código do documento; não reconstituem automaticamente o cadastro histórico.

O indicador principal inclui todos os valores completos e finitos, inclusive negativos e zero. `limit`, paginação e perfis opcionais atuam só na apresentação. Ausência de informação é `null`, nunca percentual zero. A reconciliação é `universo = calculados + pendentes`; os motivos de pendência se sobrepõem.

**Limite documental:** a coleta automática implementada usa os índices abertos da CVM. Arquivos antigos deixam a política de atualização contínua. Assim, não se certifica que toda reapresentação recente de exercícios antigos esteja no catálogo. A consulta RAD e o Download Múltiplo ainda precisam de integração e reconciliação operacional; veja [fontes verificadas](docs/FONTES.md). A aplicação informa esse limite na interface.

**Limite de mercado:** não há coletor automático B3 nem preenchimento por nome/sufixo. Nesta entrega há evidência completa da Petrobras e validações contábeis de outras empresas. A cobertura do ranking deriva das evidências disponíveis. Quantidades, escalas ou preços desconhecidos bloqueiam o total de mercado e mantêm a companhia pendente.

Os preços são brutos no fechamento do balanço ou no pregão anterior, em até sete dias, com revisão documental de eventos. O yield é **retrospectivo na referência do balanço**, não uma cotação atual nem um backtest: a DFP pode ter sido recebida depois do preço. Diferentes referências e setores limitam a comparação. FCO menos CAPEX é uma medida simplificada, sem ajustes automáticos de arrendamentos, minoritários ou financiamento.

## Estrutura

| Caminho | Responsabilidade |
| --- | --- |
| `src/fcf/collection.py` | Descoberta dos anos, HTTP, cache condicional, ZIPs, cadastro e hashes |
| `src/fcf/selection.py` | Última entrega DFP por companhia e junção da identidade documental |
| `src/fcf/normalization.py` | Números finitos, moeda e escala por linha |
| `src/fcf/accounting.py` | Escolha da demonstração, período, FCO, classificação de CAPEX e hierarquia |
| `src/fcf/market.py` | Classes, quantidades, tesouraria, escala, preços e política temporal |
| `src/fcf/calculations.py` | Yield e ordenação dos indicadores completos |
| `src/fcf/pipeline.py` | Orquestração, reconciliação, bloqueio de execução e persistência |
| `src/fcf/api.py` | Consultas, filtros, exportação, importação de evidências e atualização |
| `web/` | Interface responsiva sem framework nem dependências de CDN |
| `config/` | Configuração e revisões explícitas, vinculadas a documentos |
| `data/raw/` | Arquivos brutos, manifesto e snapshots por SHA-256 |
| `data/runs/` | Resultados, índice, documentos selecionados e configurações por execução |
| `docs/` | Metodologia, alinhamento acadêmico, pesquisa, resultados e evidências |

Snapshots usam hard links quando disponíveis e cópia quando necessário. Ao atualizar um bruto, a cópia anterior é preservada por hash. Resultados de execuções anteriores e suas configurações não são sobrescritos. `latest_current.json` e `latest_historical.json` apenas apontam para as respectivas execuções mais recentes. Mantenha `data/` junto do projeto para conservar a reprodução local.

## Evidências e revisões

`config/settings.json` define fontes, primeiro ano e distância máxima do preço. `config/accounting_reviews.json` contém revisões por `document_id`, demonstração e conta, com decisão, motivo e URL. Não há regras por nome de companhia.

`config/market_evidence.json` é também um exemplo real do formato aceito pela tela de importação. Cada registro precisa de:

- CNPJ sem pontuação, identificador documental e referência exatos.
- Fator da quantidade e fonte que comprova a escala; não usar a escala monetária da DFC.
- Confirmação documentada do conjunto de classes e revisão temporal de eventos.
- Para cada classe: identificador explícito, tipo ON/PN, ticker comprovado, quantidade integralizada e tesouraria em unidades.
- Preço positivo, BRL, bruto (`adjusted: false`), data efetiva e fonte. Todas as classes com ações fora da tesouraria precisam de preços do mesmo pregão.

As quantidades das classes devem reconciliar ON, PN e totais do CSV. PNA e PNB exigem separação explícita; units não entram adicionalmente às ações subjacentes. Escala por magnitude, preenchimento de tesouraria ausente com zero e valor de mercado parcial são recusados. Salvar uma evidência não valida sua fonte automaticamente: o motor aplica verificações estruturais/numéricas, enquanto a comprovação documental permanece uma atividade de revisão, rastreada no registro.

Após mudar evidências ou revisões:

```powershell
.\.venv\Scripts\python.exe -m fcf.cli process
```

## API e exportação

- `GET /api/summary?scenario=current`: cobertura, fontes, avisos e motivos agregados.
- `GET /api/companies`: busca, situação, setor, perfil, ordenação e paginação.
- `GET /api/company/{cnpj}`: documento, contas e mercado completos.
- `GET /api/sectors`, `GET /api/job`: filtros e andamento.
- `POST /api/run`: atualização; JSON com `refresh`, `scenario`, `as_of` e `reference_year` opcionais no histórico.
- `POST /api/market-evidence`: lista de evidências documentadas, com histórico anterior preservado.
- `GET /api/export?format=csv` e `format=json`: universo completo, independente da página/triagem exibida. O JSON contém toda a memória; CSV usa separador `;`, BOM UTF-8, números com ponto decimal e campos vazios para valores ausentes.

POSTs requerem `X-FCF-Client: web`, enviado pela interface. O servidor é iniciado apenas em `127.0.0.1`. Execute uma instância local por pasta. CLI e API compartilham `data/execution.lock`; após queda abrupta, confira o PID gravado no arquivo antes de remover um bloqueio remanescente. Erros de atualização mantêm acessível a última execução concluída.

## Testes e navegador

Os testes de domínio e integração usam `unittest`, incluído no Python:

```powershell
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Há casos sintéticos explicitamente separados das conferências de dados reais. As conferências CVM são puladas se o ZIP 2025 não existir; execute a coleta para incluí-las. Os resultados e as limitações observados estão em [VALIDACAO.md](docs/VALIDACAO.md).

Para repetir os fluxos de navegador, com servidor ativo e acesso à CVM:

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[test]"
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe scripts/validate_browser.py
```

O script usa Chromium real, navega pelas telas, exporta CSV, reimporta as evidências reais já existentes, atualiza a CVM, cria um cenário histórico e salva capturas em `docs/evidencias/`. Ele pressupõe o exemplo Petrobras desta entrega e o corte atual de 13/11/2026; adapte as expectativas ao repetir em outra data/base.

As versões verificadas estão em `docs/evidencias/ambiente.json`. As faixas de dependências ficam em `pyproject.toml`; não é necessário instalar ferramentas de leitura de PDF para executar a aplicação.

## Entrega acadêmica

- [Alinhamento com o TCC e textos 4.3.1–4.3.4](docs/ALINHAMENTO_TCC.md).
- [Fontes oficiais e limitações documentais/temporais](docs/FONTES.md).
- [Reconciliação e resultados realmente observados](docs/RESULTADOS.md).
- [Memórias de cálculo de exemplos reais](docs/MEMORIAS_REAIS.md).
- [Testes, navegador e evidências](docs/VALIDACAO.md).

O conteúdo do PDF não foi alterado. As propostas de correção distinguem a DFC, conta `6.01` e subcontas operacionais de `6.02`, das referências incorretas a `3.01` e `3.02` no texto original. Não foram criadas citações bibliográficas para preencher lacunas do manuscrito.
