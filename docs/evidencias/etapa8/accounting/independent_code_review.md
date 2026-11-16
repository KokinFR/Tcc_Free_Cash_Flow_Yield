# Revisão técnica de código e preservação dos resultados

A revisão encontrou uma regressão material de classificação, corrigida antes da liberação. Depois da correção, o replay preserva os478FCFs válidos, os24ganhos reais permanecem idênticos ao primeiro replay e os17yields anteriores são reproduzidos com os mesmos componentes. O conjunto pertinente de101testes passou, sem falhas ou erros.

O ponto de comparação é o snapshot `docs/evidencias/etapa8/antes/`, vinculado aos runs `20261114T013733_4f361a0d` e `20261114T013800_17da6c6b`. A pasta não é repositórioGit: não existe intervalo de commits a relatar. Foram usados diff de arquivos, hashes, comparaçãoAST das funções financeiras e replays isolados. Produção foi alterada exclusivamente na correção contábil expressamente autorizada; bundle e execuções não foram modificados por esta revisão.

## Standards

Foram considerados `README.md` e `pyproject.toml`, além dos limites financeiros do pedido da etapa8. Não foram encontradosAGENTS.md,CONTRIBUTING.md ouCODING_STANDARDS.md aplicáveis. Não há violação documental de padrão nem heurística de organização que justifique alteração adicional neste diff. O formato de dicionários e validações explícitas acompanha os módulos existentes.

Os hashes dos arquivos das duas execuções anteriores continuam iguais ao manifesto do baseline. O módulo de serviço de mercado, inclusive seus limites de rede/cache, não mudou. As funções `analyze_cashflow`, `account_audit`, `accounting_observations` e `choose_statement` têmAST idêntica à versão inicial: a correção fica em `classify`.

## Spec

**A8-ACCOUNTING-MIX — P1, corrigido e verificado.** O pedido exige preservar revisão documental para descrições que misturem fluxos. Antes desta revisão, “Aquisição de equipamentos e mútuos”, “Aquisição de direitos de concessão e mútuos” e “Aquisição de concessões e cotas deFIDC” eram indevidamente excluídas: os novos termos financeiros eram reconhecidos, mas esses nomes de ativos não pertenciam à lista operacional. A reproduçãoRED registrou três falhas.

A guarda `explicit_operating_mix` mantém essas compras mistas ambíguas. Ela não inclui equipamentos/concessões automaticamente no CAPEX. “Mútuos(concessões)” e “Concessão de mútuos” continuam identificados como concessão de empréstimos. O teste correspondente integra `test_accounting8.py`. A validaçãoGREEN posterior está em `independent_review/targeted_green.json` e no log completo.

As24novas validações reais foram examinadas por CNPJ/documento/rubrica/valor/escala. Seus fluxos novos são empréstimos/mútuos, instrumentos financeiros, ações próprias, aportes ou aquisições de negócios/controle explicitamente identificados. Nenhuma das três misturas reproduzidas ocorre nesses24ganhos. A lista detalhada consta de `independent_code_review.json`.

O novo replay usa1214DFCs selecionadas dos mesmos snapshotsCVM, com as revisões iniciais preservadas. Resultados:24novosFCFs;478numeradores anteriores sem alteração; nenhuma perda;48mudanças de número ou pendência, iguais ao replay original. Esses números são constatações de auditoria, sem condição de quantidade de resultados no processamento financeiro.

ALLOS permanece uma revisão individual:DFP155236v1, anual01/01–31/12/2025, conta6.02.02. Documento/versão/demonstração/descrição/valor/escala/moeda são vinculados à fonte; outra versão e outro valor bruto foram rejeitados. FCO1726228000−CAPEX514218000=FCF1212010000. O teste usa a DFC anual real; não houve TTM/ITR, CAPEX gerencial ou quantidade contemporânea incorporada ao numerador.

## Identidade e mercado

`official_identity.py` exige CNPJ/CVM compatíveis, status ativo, origemB3 com hash e data de coleta com fuso. A espécie vem doISIN, sem inferência pelo sufixo do ticker; tipos não suportados continuam não resolvidos. O snapshot declara `quantity_evidence=False`: identidade cadastral não vira prova de quantidade.

A alteração em `market_batch.py` propaga a compatibilidade entre o pregão e o intervalo documental da identidade. `market.py` bloqueia quando essa compatibilidade é falsa. Além do teste unitário, `independent_review/identity_wiring_check.json` exercita a rota inteira: preço12/11 rejeitado para identidade com início13/11; preço13/11 aceito, mantendo os outros requisitos financeiros. Os dez snapshots reais de identidade tiveram hashes e emissor conferidos.

Não foram removidas as verificações de quantidade, escala, preços brutosBRL, eventos ou vigência. Os17resultados anteriores foram reconstruídos com o bundle, revisões, posições, preços e documentos congelados: capitalizações e yields idênticos, linha a linha, em `independent_review/prior_yields_same_input_replay.json`. O reprocessamento integrado da etapa deve explicar qualquer mudança de componente documental que efetivamente introduzir.

## Fonte adicional WDC

O [fato relevante oficialCVM949490v1](https://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?Tela=99&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1424778&numSequencia=949490&numVersao=1), CNPJ05.917.486/0001-40 eCVM25895, separa divulgação18/09/2025 da vigência do novo ticker:WDCN3 substituiLVTC3 a partir do pregão01/10/2025, inclusive. PDF de duas páginas, português/inglês, hash `97f39e4351ff94e52f0e519e99a94058a212064d5c7e0c41dab87f5fc396624f`. O índice e o manifesto estão em `independent_review/wdc_ipe_candidates.json` e `wdc_ticker_source.json`. A espécie continua dependendo da provaFCA/ISIN; o documento de ticker não foi convertido em quantidade.

Os artefatos anteriores de replay foram preservados. A nova execução de auditoria está em `independent_review/replay/`. Esta revisão cobre o diff e as entradas examinadas; descrições novas exigem o mesmo cuidado documental. Reprocessamento final, integração do ranking e validação no navegador continuam a cargo da execução principal.
