# Observatório FCF — ampliação documentada da cobertura

Aplicação local do TCC: DFP anual CVM e capitalização conciliada por classe. `current` é o retrospectivo; `latest` combina a última DFP anual com os pregões efetivamente retornados. O catálogo histórico consultável permanece separado das companhias elegíveis ao ranking.

[Resultados e comparação](docs/RESULTADOS.md) · [Validação](docs/VALIDACAO.md) · [Memórias](docs/MEMORIAS_REAIS.md) · [Fontes](docs/FONTES.md).

## Executar

```powershell
.\.venv\Scripts\python.exe -m fcf.cli serve
.\.venv\Scripts\python.exe -m fcf.cli process
.\.venv\Scripts\python.exe -m fcf.cli process --scenario latest
```

Aplicação: http://127.0.0.1:8000. Instalação: Python3.11+, `python -m venv .venv` e `.venv/Scripts/python.exe -m pip install -e .`. Atualização explícita com preços: `python -m fcf.cli process --market-provider yfinance`. Abrir telas não coleta dados. `python scripts/report_results.py` atualiza os relatórios a partir dos runs preservados.

## Políticas e consulta

- Última entrega anual por companhia, incluindo reapresentações; ITR/TTM não substituem o numerador.
- Ticker documental normalizado, classe comprovada; FCA parser3 e atualização controlada, sem inferência de espécie pelo sufixo.
- Posições múltiplas preservadas por data/documento/fonte; conflitos não usam último registro como decisão.
- Cadastro ativo não basta para elegibilidade. Estado atual não veta um passado anterior à sua vigência. Desconhecido permanece revisão.
- Requisitos de quantidade, preço bruto BRL, eventos e vigência continuam necessários. marketCap/sharesOutstanding do fornecedor ficam em diagnóstico separado.
- Zero declarado válido não é nulo nem classificação automaticamente excluída; compensações e DFC vazia conservam bloqueios.

API: `/api/companies?scenario=current&eligibility=eligible`; filtros independentes `registry` e `trading`; `/api/requirements?scenario=current&format=csv`; `/api/export?scenario=latest&format=json`. JSON/CSV mantêm causa principal, causas agrupadas, consequências e diagnóstico integral.

[Baseline e snapshots da etapa8](docs/evidencias/etapa8/baseline.json), [fila deduplicada](docs/evidencias/etapa8/queue_final.csv), [conciliação de eventos](docs/evidencias/etapa8/events/RESEARCH.md), [capital primário](docs/evidencias/etapa8/capital/PRIMARY_CAPITAL_FINDINGS.md), [contabilidade](docs/evidencias/etapa8/accounting/RESEARCH.md). Originais, runs e pacotes anteriores são preservados. A documentação anterior está arquivada em [README anterior](docs/evidencias/etapa8/antes/README.md).

## Extração documental de capital

Instale `pip install -e ".[documents]"` para o adaptador XML/PDF (pdfplumber0.11.10 testado). `python scripts/reconcile_native_capital7.py --manifest CAMINHO.json` recebe fontes registradas por URL, hash e identidade documental. O padrão descobre pacotes preservados e produz saída isolada; a ausência de unidade/identidade ou dependência é diagnóstico, sem liberar quantidades.

O adaptador aceita DFP/ITR nativos e PDF primário com prova de identidade, unidade e contagens. Um agregado PN não comprova a distribuição entre subclasses. Revisões rejeitadas permanecem arquivadas e não retornam ao cálculo em nova coleta do mesmo fato econômico. Datas de aprovação, divulgação, posição, ex e crédito são fatos distintos.

Para reproduzir a etapa8, use o ambiente virtual do projeto: `scripts/run_stage8_batch.py --label NOVO_LOTE` processa os dois cenários e atualiza a fila; `scripts/test_stage8.py` executa a suíte integral; `scripts/report_stage8.py` publica relatórios a partir das execuções preservadas. Coleta de preços é explícita em `scripts/collect_stage8_prices.py --label NOVA_COLETA`. Os identificadores e logs de cada lote estão em [batches](docs/evidencias/etapa8/comparison.json).

<!-- ETAPA9:START -->
## Auditoria da etapa 9

Execuções: `current: 20261115T033937_36481ffc`, `latest: 20261115T034006_58923370`. Retrospectivo: 517 FCFs, 83 capitalizações e 81 yields. Último fechamento: 0 yields completos.

[Auditoria consultável](docs/evidencias/etapa9/README.md), [comparação](docs/evidencias/etapa9/comparison.json), [pendências](docs/evidencias/etapa9/pending_by_company.md). A correção de Smart Fit, as aberturas documentais e as contraprovas estão descritas nos relatórios. A igualdade de assinaturas e a suíte não certificam economicamente todas as demonstrações.

Reprodução da auditoria: `.venv/Scripts/python.exe scripts/report_stage9.py` lê os runs atuais preservados; opções `--current-run ID --latest-run ID` fixam o par atual a publicar. Testes: `scripts/test_stage9.py`; processamento autorizado em lote: `scripts/run_stage9_batch.py --label NOVO_LOTE`. A documentação da etapa anterior permanece preservada.
<!-- ETAPA9:END -->

<!-- ETAPA10:START -->
## Auditoria da etapa 10

Par final: `current: 20261115T083709_7327e5f0`, `latest: 20261115T083740_ebceb69b`. Retrospectivo: 526 FCFs, 90 capitalizações e 88 yields. Último fechamento: 0 yields.

[Resultados e cobertura entre elegíveis](docs/RESULTADOS.md), [auditoria](docs/evidencias/etapa10/README.md), [comparação por CNPJ](docs/evidencias/etapa10/financial_by_company.csv), [validação](docs/VALIDACAO.md), [pendências](docs/evidencias/etapa10/pending_by_company.md). Os dados e as execuções anteriores são preservados. Testes e aritmética não certificam economicamente todo o ranking.

Reproduzir relatório: `.venv/Scripts/python.exe scripts/report_stage10.py --current-run ID --latest-run ID`. Processar novo lote autorizado: `scripts/run_stage10_batch.py --label NOVO_LOTE`. A seção anterior da etapa 9 permanece como registro histórico.
<!-- ETAPA10:END -->
