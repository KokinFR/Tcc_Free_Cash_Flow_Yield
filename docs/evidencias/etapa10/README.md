# Auditoria da etapa 10

Baseline: `current: 20261115T033937_36481ffc`, `latest: 20261115T034006_58923370`. Par final: `current: 20261115T083709_7327e5f0`, `latest: 20261115T083740_ebceb69b`.

[Comparação](comparison.json), [financeiro por CNPJ](financial_by_company.csv), [novas entradas](new_complete_yields.csv), [novos FCFs](new_fcfs.csv), [alterações](changes.json), [coorte anterior](old81_comparison.csv), [coorte original](original17_comparison.csv), [memórias](memory_index.csv), [pendências](pending_by_company.md), [fila final](queue_final.csv).

As quatro matrizes `matrix_before/after_current/latest.csv` e suas cópias JSON vêm dos arquivos das execuções identificadas. Nenhuma matriz foi recomposta com o estado ativo posterior. O baseline, originais e intermediários permanecem preservados. As verificações de integridade, transporte e aritmética não certificam economicamente todas as DFCs.

Fontes: [capital](capital/RESEARCH.md), [cobertura contábil](coverage/RESEARCH.md), [TIM/AZTE](accounting/RESEARCH.md), [último fechamento](latest/RESEARCH.md). As páginas decisivas e seus PNGs possuem localizadores/hashes nos manifestos. Fontes maiores podem ficar inventariadas fora do pacote compacto, que terá seu manifesto próprio.
