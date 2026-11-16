# Validação da etapa 2

Suíte inicial preservada:56 testes,0 falhas/erros. Suíte final: **73 testes; 0 falhas; 0 erros; 0 pulados**.

Comando: `python -m unittest discover -s tests -v`. [Saída inicial](evidencias/etapa2/testes_iniciais.txt) · [Saída final](evidencias/etapa2/testes_finais.txt). A regressão TIM foi executada antes da correção e reproduziu `AssertionError: 0.0 != 13440069000`; a versão final verifica a mesma identidade no seletor documental usado pelo pipeline.

Os testes adicionais verificam zero legítimo em quadro preenchido (incluindo FCO zero real da Cobrasma no CSV CVM), consolidado integralmente zerado sem evidência, identidade/expiração de revisões, valores e sinais vinculados à fonte, lote FCA real com várias classes, rawClose versus preço ajustado,401/404/429, ausência de histórico, mudança de ticker, importação com duplicatas, tabelas ausentes preservadas, precisão exata, conciliação do universo e exemplos reais. Casos de contrato com MockTransport são sintéticos; os snapshots FCA/brapi, revisões e processamento completo são reais.

## Navegador real

- Processamento completo real pelo navegador, usando fontes locais preservadas e lote importado/coletado.
- Cobertura independente por requisito e reconciliação do universo.
- WEG com CAPEX e yield reais, fontes, localizadores e revalidação visíveis.
- TIM: individual pertinente, FCO reconciliado e FCF provisório bloqueado por Outros.
- Vale: precisão exata preservada e total bloqueado por golden shares sem preço.
- Filtros cadastrais e exportação do universo completo.
- Navegação móvel sem transbordamento da página.

Erros JavaScript capturados: 0. [Registro](evidencias/etapa2/browser_stage2.json).

- [01_processamento.png](evidencias/etapa2/telas/01_processamento.png)
- [02_resumo_cobertura.png](evidencias/etapa2/telas/02_resumo_cobertura.png)
- [03_ranking.png](evidencias/etapa2/telas/03_ranking.png)
- [04_weg_revisoes.png](evidencias/etapa2/telas/04_weg_revisoes.png)
- [05_tim_corrigida.png](evidencias/etapa2/telas/05_tim_corrigida.png)
- [06_vale_precisao_pendencias.png](evidencias/etapa2/telas/06_vale_precisao_pendencias.png)
- [07_universo_filtros.png](evidencias/etapa2/telas/07_universo_filtros.png)
- [08_metodo.png](evidencias/etapa2/telas/08_metodo.png)
- [09_mobile.png](evidencias/etapa2/telas/09_mobile.png)

Não foram usados preços ou companhias sintéticos nas telas. Layout e documentos foram inspecionados visualmente. Há aviso de depreciação de httpx no TestClient da versão instalada de Starlette; a suíte passou. Não foram executados carga, backtest ou auditoria integral das fontes. A cópia da validação anterior está em `evidencias/etapa2/antes/VALIDACAO.md`.
