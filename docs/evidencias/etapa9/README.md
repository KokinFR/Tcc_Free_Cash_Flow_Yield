# Auditoria da etapa 9

Antes: `current: 20261115T012614_c081c348`, `latest: 20261115T012742_2ccf3310`. Depois: `current: 20261115T033937_36481ffc`, `latest: 20261115T034006_58923370`.

[Comparação estruturada](comparison.json), [resultados completos](complete_results.csv), [memórias](memory_index.csv), [novos FCFs](new_fcfs.csv), [alterações](changes.json), [coorte anterior](old72_comparison.csv), [coorte original](original17_comparison.csv), [pendências consultáveis](pending_by_company.md), [fila final](queue_final.csv).

As quatro matrizes `matrix_before/after_current/latest.csv` e suas cópias JSON vêm dos arquivos imutáveis das execuções identificadas. Nenhuma matriz foi recomposta com o estado ativo posterior. `before` e `after` em `comparison.json` identificam o par usado; lotes intermediários ficam separados.

A integridade e a aritmética são verificações distintas da interpretação econômica. A revisão de uma companhia ou a preservação de assinatura não certifica todas as rubricas das demais. Preços históricos mantêm pedido, pregão e coleta próprios; posições não recebem vigência pela data da coleta.

Fontes grandes podem ser inventariadas por URL e hash fora do pacote compacto. O projeto e as execuções anteriores não são apagados para gerar o ZIP. O pacote será identificado pelo seu manifesto e hash após as verificações finais.
