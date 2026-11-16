# Validação executada

Em 13/11/2026 foram executados **56 testes**, com **0 falhas**, **0 erros** e **0 testes pulados**. Resultado: OK.

Comando: `python -m unittest discover -s tests -v`. [Saída integral](evidencias/testes.txt); [resultado estruturado](evidencias/tests_result.json); [ambiente e versões](evidencias/ambiente.json).

## Abrangência dos testes

- Seleção de DFP por recebimento, reapresentação de referência anterior, empate diário, exclusão de ITR, corte temporal e versão indisponível.
- Identidade de companhia/referência/versão, consolidado versus individual, período corrente, duração incomum e períodos misturados.
- Conversão numérica, escalas por linha, moedas, valores ausentes, zero declarado, números não finitos, contas duplicadas, CAPEX operacional, investimentos financeiros, arrendamentos e hierarquia.
- Capital ON/PN/PNA/PNB, tesouraria, preços ausentes, datas diferentes, eventos não revisados, moeda, preço ajustado e recusa de units somadas às ações.
- Ranking com valores negativos, zero e percentuais elevados sem correção arbitrária; API com filtros, paginação, exportação, importação inválida e bloqueio de atualizações concorrentes.
- Integração sintética de um ZIP temporário até o indicador, com cenário histórico e sem dados simulados misturados à base real.
- Conferências reais Petrobras, Energisa, WEG e BIOMM contra os ZIPs CVM locais. Os demais casos são explicitamente identificados como sintéticos.

## Navegador real

O script `scripts/validate_browser.py` utilizou Chromium via Playwright, com servidor FastAPI local, sem injetar respostas de API, companhias ou preços. Etapas aprovadas:

1. Visão geral com dados realmente processados.
2. Ranking, yield real e posição da Petrobras.
3. Ordenação e busca por ticker, incluindo estado sem resultado.
4. Exportação CSV do universo completo pelo navegador.
5. Memória: identidade documental, contas, sinais, classes e data do preço.
6. Companhia pendente preservada e todos os motivos acessíveis.
7. Bancos no universo e paginação além das primeiras 40 companhias.
8. Metodologia, fontes e hashes dos arquivos processados.
9. Falha real de validação HTTP 422 para arquivo inválido, sem alterar evidências.
10. Importação das próprias evidências reais sem dados fictícios.
11. Atualização real CVM, acompanhamento e conclusão sem bloquear navegação.
12. Histórico separado: corte de recebimento e exercício sem sobrescrever atual.
13. Layout móvel 390 × 844 sem transbordamento horizontal.

Erros JavaScript capturados: **0**. [Registro estruturado](evidencias/browser_validation.json). A falha de entrada inválida foi provocada com um arquivo de teste identificado, recebeu HTTP 422 real e não alterou evidências. A atualização consultou a CVM e reutilizou respostas condicionais 304 quando os arquivos não mudaram.

## Capturas das telas reais

- [01_visao_geral.png](evidencias/01_visao_geral.png)
- [02_ranking.png](evidencias/02_ranking.png)
- [03_busca_sem_resultado.png](evidencias/03_busca_sem_resultado.png)
- [04_memoria_petrobras.png](evidencias/04_memoria_petrobras.png)
- [05_universo_pendencias.png](evidencias/05_universo_pendencias.png)
- [06_memoria_vale_pendente.png](evidencias/06_memoria_vale_pendente.png)
- [07_metodo_fontes.png](evidencias/07_metodo_fontes.png)
- [08_atualizacao_em_andamento.png](evidencias/08_atualizacao_em_andamento.png)
- [09_atualizacao_concluida.png](evidencias/09_atualizacao_concluida.png)
- [10_cenario_historico.png](evidencias/10_cenario_historico.png)
- [11_mobile.png](evidencias/11_mobile.png)
- [12_falha_entrada_invalida.png](evidencias/12_falha_entrada_invalida.png)

As capturas foram inspecionadas visualmente em desktop e móvel. Tabelas extensas no móvel usam rolagem horizontal interna; a página foi conferida em 390 × 844 sem transbordamento horizontal. Não foi realizada avaliação com usuários ou teste de carga.

## Limitações e avisos da verificação

Os testes locais confirmam o comportamento implementado e os exemplos indicados; não auditam toda classificação contábil ou todo evento societário do mercado. A dependência Starlette instalada emite aviso de depreciação do uso de httpx no TestClient; os testes passaram e o aviso não afetou as requisições da aplicação. A integração com RAD autenticado, preços de provedor autorizado e reconstrução de versões históricas não foi executada. Consulte [RESULTADOS.md](RESULTADOS.md).
