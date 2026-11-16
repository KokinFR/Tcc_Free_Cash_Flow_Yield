# Revisão independente de capital, identidade e registro

A leitura inicial identificou falhas no registro e nas rotas de recoleta. As correções posteriores foram autorizadas explicitamente pela raiz; este agente não escreveu no bundle principal. Os módulos foram congelados depois de **50 testes pertinentes aprovados**, registrados em `review_tests.txt`.

## Achados corrigidos

- **CR1 — Reintrodução das retiradas:** outro arquivo, hash ou ID podia reativar a mesma quantidade rejeitada. O registrador e os dois coletores agora usam a mesma chave econômica: CNPJ, classe, data e emitidas/tesouraria normalizadas por escala. Os coletores preservam as representações filtradas em `capital_rejection_log` e no relatório; os arquivos e as rejeições originais permanecem guardados. Um fato distinto continua sujeito às verificações documentais normais.
- **CR2 — Importação parcial:** o bundle era escrito antes da validação das revisões contábeis. Todas as propostas agora são validadas em memória antes da primeira gravação ativa. O teste injeta revisão conflitante junto de capital e evento válidos e confirma que os bytes do bundle e da configuração permanecem inalterados.
- **CR3 — Resolução por texto livre:** um valor verdadeiro em `conflict_resolution` liberava conflitos anteriores de eventos. Agora se exige revisão física com hash, escopo exato de companhia/documento/classe/intervalo, identificação dos conflitos resolvidos e fontes físicas verificadas.
- **CR4 — Precisão:** `Decimal.normalize()` e multiplicação sob contexto de 28 dígitos podiam arredondar inteiros longos, fazendo identificadores ou conflitos colidirem. A serialização preserva os dígitos e a multiplicação por escala é inteira. O teste usa dois inteiros de 31 dígitos diferentes por uma unidade.
- **CR5 — Tipo do ISIN:** a revisão demonstrou que conferir somente o sufixo OR/PR/PA podia classificar um instrumento não acionário. A raiz corrigiu o módulo de identidade; a reprodução `BRABCDCTFOR1` passou a retornar zero ativos classificados.

## Preservação observada

O estado identificado em `review_state.json`, SHA256 `26e3cde0057feffa3854d1a503289b356bef0986de3ff16e02aa83f93774620f`, contém os **260 fatos de capital do baseline**, sem perda. Havia 328 registros ativos nesse instante; nenhuma das quatro quantidades econômicas retiradas estava ativa. Os quatro registros rejeitados permaneciam preservados. A verificação dos 25 arquivos das duas execuções anteriores confirmou seus hashes originais.

Os dois registros incompletos de Vale, ON e ação especial, continuam com escala vazia. A revisão os reconhece como incompletos e não converte escala ausente ou null em zero.

## Limites

Os hashes em `review.json` identificam os arquivos efetivamente lidos. Lotes posteriores da raiz podem ampliar o bundle depois do estado observado. A concordância do quadro XML/PDF não resolve, por si só, divergências com notas ou a passagem temporal até o pregão; por isso Rossi e Blau continuam sob suas decisões documentais. As regressões também exercitam a CLI de capital, evitando que uma recoleta de rotina apague essas decisões.
