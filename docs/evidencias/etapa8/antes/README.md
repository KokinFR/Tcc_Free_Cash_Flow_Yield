# Observatório FCF — auditoria de identidade, capital e elegibilidade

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

[Baseline e snapshots da revisão](docs/evidencias/etapa7/baseline.json), [pesquisa documental](docs/evidencias/etapa7/research/RESEARCH.md). Originais, runs e pacotes anteriores são preservados. A documentação anterior está arquivada em [README anterior](docs/evidencias/etapa7/antes/README.md).

## Extração documental de capital

Instale `pip install -e ".[documents]"` para o adaptador XML/PDF (pdfplumber0.11.10 testado). `python scripts/reconcile_native_capital7.py --manifest CAMINHO.json` recebe fontes registradas por URL, hash e identidade documental. O padrão descobre pacotes preservados e produz saída isolada; a ausência de unidade/identidade ou dependência é diagnóstico, sem liberar quantidades.
