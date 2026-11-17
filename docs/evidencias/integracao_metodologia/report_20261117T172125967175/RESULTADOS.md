# Resultados reproduzíveis da integração

| Cenário | Antes: FCF / capital / yield | Depois: FCF / capital / yield | Pendentes depois |
|---|---:|---:|---:|
| current | 526 / 90 / 88 | 520 / 90 / 78 | 1141 |
| latest | 526 / 0 / 0 | 520 / 0 / 0 | 1219 |

## Pendências por causa principal

| Causa (uma por companhia) | current | latest |
|---|---:|---:|
| eligibility | 951 | 949 |
| annual_document | 2 | 2 |
| fcf | 131 | 129 |
| quantities | 39 | 43 |
| prices | 10 | 9 |
| events | 8 | 87 |
| capital_date | 0 | 0 |

## Oito casos solicitados

| Companhia / DFP | FCO | CAPEX | FCF | Capital | Yield % |
|---|---:|---:|---:|---:|---:|
| PETROLEO BRASILEIRO S.A. PETROBRAS / 155122 | 200333000000.000000 | 108714000000.000000 | 91619000000.000000 | 410254648612.520020 | 22.332227 |
| WEG S.A. / 154872 | 6451033000.000000 | 2691321000.000000 | 3759712000.000000 | 203533211650.230011 | 1.847223 |
| TIM S.A. / 154688 | 13440069000.000000 | 4541495000.000000 | pendente | 50974181991.480003 | pendente |
| VALE S.A. / 155313 | 48765000000.000000 | 33390000000.000000 | pendente | pendente | pendente |
| KLABIN S.A. / 154693 | 6396244000.000000 | 1761866000.000000 | pendente | pendente | pendente |
| CIA FERRO LIGAS DA BAHIA - FERBASA / 155153 | 403186000.000000 | 300116000.000000 | 103070000.000000 | 2848152465.905571 | 3.618837 |
| ALUPAR INVESTIMENTO S/A / 155099 | 2018073000.000000 | 101810000.000000 | pendente | pendente | pendente |
| KEPLER WEBER S.A. / 154901 | 120350000.000000 | 69242000.000000 | 51108000.000000 | 1705585430.448341 | 2.996508 |

## Fontes e preservação

Arquivos brutos, notebook, configurações e resultados iniciais: hashes conferidos sem alteração.
As verificações de implementação dos novos runs correspondem ao código final.
O arquivo cases.json contém os documentos, fórmulas, classes, datas e diagnósticos completos.
comparison_by_company.csv inclui todo o universo antes/depois, sem apagar pendências.
extreme_yields_origin_audit.json conserva a DFC e as classes na origem de cada yield extremo.
