# Observatório FCF — ampliação documentada da cobertura

## Auditoria final do TCC

Aplicação local para consultar FCF Yield anual de companhias com cálculo e elegibilidade comprovados. O [relatório de alinhamento](docs/AUDITORIA_FINAL_TCC_PROJETO.md) relaciona o texto acadêmico às regras do software. A [versão revisada em PDF](<output/pdf/Francisco Rafael Batista Vieira - TCC revisado.pdf>) usa a [fonte editável](docs/TCC_TEXTO_REVISADO.md) e mantém o original preservado. A [reconciliação individual dos 79 yields](docs/evidencias/estabilizacao/auditoria_79_yields.csv) confrontou 895 linhas de DFC e 91 classes. A maior diferença foi de 3,19 × 10⁻¹⁴ ponto percentual. Na memória contábil, valor usado no cálculo aparece em verde e zero declarado sem impacto aparece em cinza.

## Etapa 2 estabilizada — 17/11/2026

**Suíte integral: 396 testes e 272 subtestes aprovados, sem falhas, erros ou ignorados.** As 30 falhas e 14 preparações com erro foram reproduzidas no commit pré-integração e corrigidas por restauração das fixtures originais e declaração/instalação de PDFium, sem enfraquecer asserções.

Resultado atual: **530 FCFs, 90 capitalizações e 79 yields retrospectivos elegíveis**. Os 78 yields da integração foram preservados exatamente; Unifique voltou após a recuperação do PDF com hash correto. Último fechamento continua com zero yields por insuficiência de prova temporal. Das 131 pendências contábeis retrospectivas iniciais, uma foi resolvida integralmente; 130 permanecem documentadas. Há uma revisão parcial Suzano, sem liberação de FCF/yield.

[Relatório técnico final e limitações](docs/ESTABILIZACAO_VALIDACAO_FINAL.md) · [causa individual dos 44 testes](docs/evidencias/estabilizacao/report_20261117T180453085529/TESTES_INDIVIDUAIS.md) · [suíte final](docs/evidencias/estabilizacao/full_final_suite.xml) · [fila das 131 companhias](docs/evidencias/estabilizacao/report_20261117T180453085529/accounting_131.csv) · [último fechamento por classe](docs/evidencias/estabilizacao/report_20261117T180453085529/latest_class_audit.csv).

Executar: `.venv/Scripts/python.exe -m pytest -q`; servidor: `.venv/Scripts/python.exe -m fcf.cli serve --port 8765`. A interface continua restrita a resultados completos/elegíveis e sem coleta ao navegar. Os registros de etapas abaixo conservam suas contagens históricas.

## Integração da metodologia do notebook — 17/11/2026

A interface principal mostra somente cálculos completos e elegíveis: `status=calculado&eligibility=eligible`. Universo e pendências permanecem na API e nas exportações de auditoria; não integram a navegação principal. O último fechamento vazio não reutiliza o retrospectivo.

Auditoria e integração: [metodologia, decisões, casos e limitações](docs/INTEGRACAO_METODOLOGIA_PROFESSOR.md), [resultados reproduzíveis](docs/evidencias/integracao_metodologia/report_20261117T172125967175/RESULTADOS.md). Baseline confirmada: 526 FCFs, 90 capitalizações, 88 yields. Após recuperação de cinco FCFs e retirada de onze sem comprovação suficiente: **520 FCFs, 90 capitalizações e 78 yields retrospectivos elegíveis**; último fechamento: **zero yields**. Redução do ranking inclui exclusão de atividades financeiras, holdings sem natureza comprovada e documento de abertura ausente. Não representa alteração artificial de fórmulas.

O notebook disponível não tem o sufixo `(4)` solicitado. Todas as 58 células foram examinadas; a referência e suas saídas estão preservadas por hash. `FCO + FCI total + arrendamentos` permanece diagnóstico separado; o ranking usa `FCO − CAPEX operacional`. Não há divisão do yield por mil por magnitude.

Testes finais: 349 aprovados, 30 falhas, 14 erros e um ignorado; as falhas/erros já existiam, ligados a evidências/fixtures e dependência opcional ausentes. Bateria focal: 123 aprovados. Chrome/Playwright verificou desktop, móvel, filtros e ausência de coletas ao navegar. Consulte as evidências e comandos no relatório. As seções das etapas anteriores abaixo são registros históricos, não contagens atuais garantidas.

Reproduzir a integração sem rede: `.venv/Scripts/python.exe scripts/report_methodology_integration.py --reprocess`. Validar a interface: `.venv/Scripts/python.exe scripts/validate_integration_browser.py --url http://127.0.0.1:8765`. Servidor: `.venv/Scripts/python.exe -m fcf.cli serve --port 8765`.

Aplicação local do TCC: DFP anual CVM e capitalização conciliada por classe. `current` é o retrospectivo; `latest` combina a última DFP anual com os pregões efetivamente retornados. O catálogo histórico consultável permanece separado das companhias elegíveis ao ranking.

[Resultados e comparação](docs/ESTABILIZACAO_VALIDACAO_FINAL.md) · [Validação e fontes](docs/AUDITORIA_FINAL_TCC_PROJETO.md) · [Memórias documentais](docs/evidencias/estabilizacao/casos_financeiros_auditoria_final.md).

## Executar

Instale Python 3.11 ou superior. No PowerShell, a partir da pasta do projeto:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e '.[test,documents]'
.\.venv\Scripts\python.exe -m fcf.cli serve
```

A interface abre em http://127.0.0.1:8000. O servidor lê a execução indicada pelo ponteiro de cada cenário. O pacote local `data/raw/`, `data/market/` e `data/runs/` com os insumos e runs datados permite reproduzir o lote descrito no TCC. Em outro terminal, reprocese com cache ou execute os testes:

```powershell
.\.venv\Scripts\python.exe -m fcf.cli process
.\.venv\Scripts\python.exe -m fcf.cli process --scenario latest
.\.venv\Scripts\python.exe -m pytest -q
```

A coleta é explícita. `python -m fcf.cli update` atualiza as fontes CVM. `python -m fcf.cli process --market-provider yfinance` solicita coleta de preços e conciliação de capital. Consultas no navegador leem os resultados persistidos. `python scripts/audit_final_alignment.py` confere os runs preservados e os comparativos desta auditoria. Use o Python do ambiente virtual para esses comandos.

- `src/fcf/` contém a seleção da DFP, validação contábil, mercado, elegibilidade e API. `web/` contém os arquivos da interface.
- `config/` e `data/market/` concentram políticas e registros estruturados. `data/raw/` e `data/runs/` são insumos e execuções locais. `tests/` e `scripts/` reúnem verificações e rotinas de auditoria.
- `docs/evidencias/` mantém documentos referenciados pelos testes e hashes. `docs/` contém os relatórios e o texto acadêmico. A geração do PDF usa `requirements-tcc.txt` e `scripts/build_revised_tcc.py`.
- `current` relaciona a DFP anual à data do balanço ou pregão anterior compatível. `latest` exige prova temporal no pregão mais recente retornado e está sem resultados completos. `historical` restringe o recorte por corte de recebimento ou exercício, nos limites das versões preservadas.

## Políticas e consulta

- Última entrega anual por companhia, incluindo reapresentações; ITR/TTM não substituem o numerador.
- Ticker documental normalizado, classe comprovada; FCA parser3 e atualização controlada, sem inferência de espécie pelo sufixo.
- Posições múltiplas preservadas por data/documento/fonte; conflitos não usam último registro como decisão.
- Cadastro ativo não basta para elegibilidade. Estado atual não veta um passado anterior à sua vigência. Desconhecido permanece revisão.
- Requisitos de quantidade, preço bruto BRL, eventos e vigência continuam necessários. marketCap/sharesOutstanding do fornecedor ficam em diagnóstico separado.
- Zero declarado válido não é nulo nem classificação automaticamente excluída; compensações e DFC vazia conservam bloqueios.

API: `/api/companies?scenario=current&eligibility=eligible`; filtros independentes `registry` e `trading`; `/api/requirements?scenario=current&format=csv`; `/api/export?scenario=latest&format=json`. JSON/CSV mantêm causa principal, causas agrupadas, consequências e diagnóstico integral.

O arquivo histórico local da etapa 8 está em `../Test/docs/evidencias/etapa8/`, com `baseline.json`, `queue_final.csv`, os dossiês `events/RESEARCH.md`, `capital/PRIMARY_CAPITAL_FINDINGS.md`, `accounting/RESEARCH.md` e a cópia `antes/README.md`. A pasta vizinha pertence ao pacote local de evidências. Este checkout conserva os arquivos exigidos pelos testes e a [auditoria consolidada](docs/ESTABILIZACAO_VALIDACAO_FINAL.md).

## Extração documental de capital

Instale `pip install -e ".[documents]"` para o adaptador XML/PDF (pdfplumber0.11.10 testado). `python scripts/reconcile_native_capital7.py --manifest CAMINHO.json` recebe fontes registradas por URL, hash e identidade documental. O padrão descobre pacotes preservados e produz saída isolada; a ausência de unidade/identidade ou dependência é diagnóstico, sem liberar quantidades.

O adaptador aceita DFP/ITR nativos e PDF primário com prova de identidade, unidade e contagens. Um agregado PN não comprova a distribuição entre subclasses. Revisões rejeitadas permanecem arquivadas e não retornam ao cálculo em nova coleta do mesmo fato econômico. Datas de aprovação, divulgação, posição, ex e crédito são fatos distintos.

Para reproduzir a etapa 8, use o ambiente virtual do projeto. `scripts/run_stage8_batch.py --label NOVO_LOTE` processa os dois cenários e atualiza a fila. `scripts/test_stage8.py` executa a suíte. `scripts/report_stage8.py` gera relatórios a partir das execuções preservadas. A coleta de preços é explícita em `scripts/collect_stage8_prices.py --label NOVA_COLETA`. O histórico identifica os lotes em `../Test/docs/evidencias/etapa8/comparison.json`.

<!-- ETAPA9:START -->
## Auditoria da etapa 9

Execuções: `current: 20261115T033937_36481ffc`, `latest: 20261115T034006_58923370`. Retrospectivo: 517 FCFs, 83 capitalizações e 81 yields. Último fechamento: 0 yields completos.

O pacote histórico local `../Test/docs/evidencias/etapa9/` conserva `README.md`, `comparison.json` e `pending_by_company.md` com a correção de Smart Fit, as aberturas documentais e as contraprovas. O [relatório de alinhamento](docs/AUDITORIA_FINAL_TCC_PROJETO.md) descreve o alcance da validação econômica desta revisão.

Reprodução da auditoria: `.venv/Scripts/python.exe scripts/report_stage9.py` lê os runs atuais preservados; opções `--current-run ID --latest-run ID` fixam o par atual a publicar. Testes: `scripts/test_stage9.py`; processamento autorizado em lote: `scripts/run_stage9_batch.py --label NOVO_LOTE`. A documentação da etapa anterior permanece preservada.
<!-- ETAPA9:END -->

<!-- ETAPA10:START -->
## Auditoria da etapa 10

Par final: `current: 20261115T083709_7327e5f0`, `latest: 20261115T083740_ebceb69b`. Retrospectivo: 526 FCFs, 90 capitalizações e 88 yields. Último fechamento: 0 yields.

O pacote histórico local `../Test/docs/evidencias/etapa10/` conserva `README.md`, `financial_by_company.csv` e `pending_by_company.md` com a cobertura, a comparação por CNPJ e as pendências. Consulte também a [comparação de recortes](docs/AUDITORIA_FINAL_TCC_PROJETO.md).

Reproduzir relatório: `.venv/Scripts/python.exe scripts/report_stage10.py --current-run ID --latest-run ID`. Processar novo lote autorizado: `scripts/run_stage10_batch.py --label NOVO_LOTE`. A seção anterior da etapa 9 permanece como registro histórico.
<!-- ETAPA10:END -->
