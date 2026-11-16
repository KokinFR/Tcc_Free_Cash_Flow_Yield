# Validação — etapa 3

Suíte inicial reproduzida: **73 testes aprovados**. Suíte final: **104 testes; 0 falhas; 0 erros; 0 pulados**. [Log inicial](evidencias/etapa3/testes_iniciais.txt), [log final](evidencias/etapa3/testes_finais.txt), [ambiente e versões](evidencias/etapa3/environment.json).

Comando: `.\.venv\Scripts\python.exe -m unittest discover -s tests -v`. Código Python também compilado e JavaScript verificado com `node --check web/app.js`.

## Contratos sintéticos e conferências reais

Os testes novos de `test_stage3_yfinance.py` cobrem MultiIndex em ambas as ordens, preço solicitado/pregão, fim exclusivo, barra em formação, metadados de encerramento, splits posteriores/futuros, ausência de eventos, moedas e símbolos incompatíveis, NaN/zero/negativo/vazio, snapshots/hash, cache, expiração ao concluir sessão, timeout/backoff limitado e circuito de 429 que abrange diagnósticos. Casos sintéticos também verificam quantidade inteira acima de 2**53, ausência de fator por magnitude, aprovação futura, subclasses, dupla contagem de marketCap, datas/classes incompatíveis, transporte sem eventos e posição posterior documentada que difere do capital anual.

FakeSDK e MockTransport são testes offline de contrato, não consultas reais. As conferências reais utilizam ZIPs CVM, memórias existentes e respostas preservadas da coleta Yahoo. Verificam igualdade do documento/numerador anual entre cenários, preço WEG na data documentada e reconciliação das estatísticas. Os 73 testes anteriores continuam presentes.

## Execução real do provedor

O lote inicial consultou 431 ativos por yfinance 1.8.0, com 363 atendidos e 68 malsucedidos. Houve 432 tentativas, sem novo 429. A repetição controlada teve 431 leituras de cache e 0 consultas à rede. [Rede](evidencias/etapa3/coleta_rede.json), [cache](evidencias/etapa3/coleta_cache.json), [coleta iniciada na tela](evidencias/etapa3/coleta_navegador.json).

Os diagnósticos reais de PETR3/PETR4/WEG/TIM/Vale foram mantidos separados do valor reconstruído. Nenhum preço ou emissor sintético foi exibido nas telas.

## Navegador real

O roteiro `scripts/validate_stage3_browser.py` foi executado em Chromium contra o servidor local. Iniciou uma execução com yfinance pela tela, recebeu HTTP 202, consultou a execução anterior durante o trabalho e observou conclusão. O processamento desse lote durou aproximadamente 116 segundos, incluindo cache, dez falhas expiradas reconsultadas, conciliação de capital e processamento do universo; isso não é teste de carga. O log do job e sua captura foram preservados. Iniciou também o cenário latest com cache local e confirmou execução separada.

O roteiro inicial precisou corrigir seletores que não incluíam ícones do menu e comparar a quantidade no campo textual exato. A revisão completa passou. As conferências finais de rótulos reutilizaram as execuções concluídas para evitar novas coletas desnecessárias.

- Retomada da navegação após processamento yfinance real já concluído pela tela; log e captura da execução preservados
- Cobertura por requisito, situação de negociação, fontes e estatísticas reais do provedor
- Petrobras preserva denominador e yield documentados; estimativas Yahoo aparecem separadas por símbolo
- WEG, TIM e Vale conferidas contra as memórias: CAPEX, individual, FCF provisório e golden shares
- Filtros de mercado reconciliam ao universo; CSV contém todas as companhias e as datas do indicador
- Cenário último fechamento separado: numerador anual preservado e capital sem vigência bloqueia publicação
- Método atualizado e navegação móvel sem transbordamento da página

Erros JavaScript capturados: **0**. [Registro](evidencias/etapa3/browser_stage3.json), [job yfinance](evidencias/etapa3/browser_yfinance_job.json). Exportações dos dois cenários foram conferidas contra o universo, incluindo documento, recebimento, posição, pregão, fonte e pendências.

- [01_yfinance_segundo_plano.png](evidencias/etapa3/telas/01_yfinance_segundo_plano.png)
- [02_cobertura_retrospectiva.png](evidencias/etapa3/telas/02_cobertura_retrospectiva.png)
- [03_ranking_retrospectivo.png](evidencias/etapa3/telas/03_ranking_retrospectivo.png)
- [04_petrobras_classes_fontes.png](evidencias/etapa3/telas/04_petrobras_classes_fontes.png)
- [05_memoria_tim.png](evidencias/etapa3/telas/05_memoria_tim.png)
- [05_memoria_vale.png](evidencias/etapa3/telas/05_memoria_vale.png)
- [05_memoria_weg.png](evidencias/etapa3/telas/05_memoria_weg.png)
- [06_universo_sem_acao.png](evidencias/etapa3/telas/06_universo_sem_acao.png)
- [07_cobertura_ultimo_fechamento.png](evidencias/etapa3/telas/07_cobertura_ultimo_fechamento.png)
- [08_ranking_ultimo_fechamento.png](evidencias/etapa3/telas/08_ranking_ultimo_fechamento.png)
- [09_petrobras_capital_pendente_atual.png](evidencias/etapa3/telas/09_petrobras_capital_pendente_atual.png)
- [10_metodo_fontes.png](evidencias/etapa3/telas/10_metodo_fontes.png)
- [11_mobile.png](evidencias/etapa3/telas/11_mobile.png)

As telas foram inspecionadas visualmente em desktop e móvel. Há aviso de depreciação do httpx no TestClient da Starlette instalada; não impediu a suíte. Não foram realizados backtest, avaliação com usuários, teste de carga ou auditoria integral de eventos/fontes. [Relatório anterior preservado](evidencias/etapa3/antes/VALIDACAO.md).
