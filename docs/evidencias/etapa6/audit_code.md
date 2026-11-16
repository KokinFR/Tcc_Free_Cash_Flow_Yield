# Auditoria de implementação — etapa 6

Baseline: `current=20261113T200045_842b7957`, `latest=20261113T200402_798341cd`. O baseline reproduz 433 FCFs, 17 capitalizações/15 yields retrospectivos e zero yields no cenário atual. `baseline.json` preserva hashes e identificação das execuções.

## Erros e correções comprovados

- **Sessão de outra data:** o normalizador não pode usar um horário de encerramento de outro dia para certificar a barra diária atual. A referência da sessão e seu fuso agora são conferidos. A prova real e os testes estão em `quote_dates_audit.md` e nos logs de datas.
- **Cache na virada local:** uma janela ainda aberta não conserva automaticamente uma resposta de outra data de São Paulo. Os snapshots anteriores permanecem em disco; uma nova coleta recebe sua própria proveniência.
- **Duas coletas do mesmo pregão:** após data e prioridade documental, o desempate considera `collected_at`. Isso evita esconder uma consulta nova atrás de um snapshot antigo.
- **Posição exatamente no pregão:** a seleção por classe agora prefere um snapshot documental exato da data do preço, com unidade, fonte e unicidade válidas. O caso real Telebras prova posição de 30/12; escolher a posição anual de 31/12 criava um transporte desnecessário. As duas fontes continuam preservadas. Posições futuras e duplicatas não são aprovadas.

Os testes novos foram executados vermelhos antes das correções e verdes depois. Não se atribui ganho fictício aos casos preventivos: os dois novos yields retrospectivos dependem dos documentos Telebras/Bardella registrados nesta etapa.

## Integrações e auditoria consultável

`cvm_capital.py` valida pacotes nativos ITR por identidade, documento, versão, referência, escala declarada, seis contagens, somas e limites; o PDF do próprio pacote deve corroborar os números em unidades. O parser rejeita ausência, escala incompatível e tesouraria superior às emitidas. As alternativas oficiais em PDF/HTML têm proveniência e datas próprias. O numerador continua exclusivamente na DFP anual.

O quadro resumido EZTEC marcado “Mil” permanece rejeitado. A posição é sustentada separadamente pelas notas e pelo quadro explicitamente em unidades, não por um fator inferido da magnitude. Ourofino conserva a falta de tesouraria exata datada.

`market_clock.py` separa pedido, execução UTC/local, pregão, coleta, escopo da atualização e snapshot. Uma consulta parcial não torna atual o restante do universo. A API `/api/audit` e a página “Auditoria de capital” preservam a coorte inicial, inclusive casos resolvidos; as matrizes completas continuam contendo todas as companhias.

## Decisões financeiras preservadas

As 15 entradas anteriores conservam FCF, capitalização e yield quando usados os mesmos componentes. A exclusão específica da entrada “Devolução de capital”, 559 MIL da São Martinho, não resolve suas outras duas ambiguidades; um teste real garante que o FCF continua pendente. Não foi alterado FCO, CAPEX numérico, escala ou preço retrospectivo.

Technos e Dimed mantêm divergências documentais. A ponte de janeiro da Technos localiza a diferença, mas não prova o efeito jurídico/econômico em 31/12. Nenhuma fonte foi escolhida por simples maioria.

Validação final: 184 testes aprovados, incluindo as regressões de seleção IPE da etapa anterior. Logs completos e resultados do navegador estão nesta pasta; `artifacts_checked.json` confere conjuntos, CSVs, fontes e preservação dos snapshots.
