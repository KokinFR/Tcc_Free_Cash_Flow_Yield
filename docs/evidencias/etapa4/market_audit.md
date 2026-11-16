# Auditoria de mercado: associação, capital e intervalo

Verificação sobre fontes preservadas da etapa3, sem nova coleta de preços e sem alterações em bundle/config/runs. Os arquivos de origem foram usados no processamento normal e no replay específico `market_replay_frozen.py`. As entradas congeladas são os runs `20261113T143446_359db4b7` e `20261113T143824_23bdb628`.

## Resultado das interseções antes das correções contábeis

Retrospectivo: 33 companhias têm simultaneamente FCF validado, identidade, quantidades e preços. Duas têm yield completo; 31 têm exclusivamente `eventos_societarios_nao_verificados`, com quantidade anual de 31/12/2025 e preço de 30/12/2025. Não é legítimo transformar a diferença de um dia em prova de ausência de cancelamento, emissão ou mudança de tesouraria. O calendário sem pregão não demonstra que o capital não mudou fora da bolsa.

Último fechamento: 34 têm os mesmos quatro requisitos, porém todas possuem apenas posição anual 31/12/2025 para os preços de 12/11/2026. As datas de vigência não abrangem o fechamento e não há revisão explícita do intervalo. Não foi projetada posição anual nem usada capitalização Yahoo para suprir isso.

## Erros comprovados e corrigidos

Os testes em `tests/test_stage4_market.py` foram escritos antes das respectivas correções. Os logs `market_tests_red.txt`, `market_optional_date_red.txt`, `market_same_position_red.txt` e `market_legacy_position_red.txt` registram as falhas. A suíte relevante final, incluindo regressões anteriores, passou com 97 testes (11 novos de mercado), sem falhas/erros/pulados, em `market_tests_green.txt`.

| Falha | Condição anterior | Correção e limite |
| --- | --- | --- |
| REVEE duplicada no latest | Dois registros do mesmo FCA ID156215, mesma ON/RVEE3, com inícios01/01 e02/04/2026, eram duas classes porque os intervalos diferiam | Agrupa a identidade econômica vigente, preservando os dois registros. Não agrupa tickers/espécies/subclasses diferentes nem apaga conflitos. Recorte real: `market_identity_revee.json` |
| Revisão até o dia solicitado | Uma revisão posição10/11–pregão12/11 era rejeitada ao solicitar13/11 | Exige apenas todo o intervalo entre posições e pregões efetivamente utilizados; registra `events_required_interval` |
| Revisão que não cobre a posição | O início da revisão era comparado só ao preço, podendo ignorar a posição anterior | A revisão precisa cobrir o mínimo e o máximo de posições/pregões, impedindo esse falso positivo |
| Revisão de outro intervalo | `len(events)==1` rejeitava uma revisão aplicável quando também havia outra irrelevante | Seleciona revisões explicitamente verificadas que cobrem integralmente o intervalo necessário; não infere inexistência de eventos de API vazia |
| Classe integralmente em tesouraria | A ausência de seu preço impedia reconhecer intervalo vazio, mesmo com quantidade líquida comprovadamente zero | Uma classe emitida=tesouraria contribui zero e não exige preço. Quantidade ausente continua desconhecida |
| Preço inválido mascarando alternativa | Importação BRL/unadjusted de valor zero tinha prioridade sobre Yahoo válido no mesmo pregão | Prioridade entre candidatos também verifica finitude, positividade e fonte; conserva o inválido como alternativa auditável |
| Data global escondendo classe futura | O retrospectivo verificava somente a data global | Verifica também datas explícitas por classe; fonte futura permanece rejeitada |
| Datas opcionais vazias | CSV com `position_date=''`/`valid_to=''` não recebia o default anual aplicado quando a chave estava ausente | Vazio usa referência/posição pontual, nunca vigência indefinida |
| Posição e preço no mesmo pregão anterior | Mesmo com ambos documentados em30/12, o balanço31/12 obrigava `position_date==DT_REFER` | A referência é o alvo; posição não posterior e pregão compatível podem ser usados. Datas diferentes continuam exigindo a revisão completa; posição futura não é usada |
| Composição legacy apagava data fornecida | `compose_evidence` sobrescrevia posição global e da classe com DT_REFER, mascarando fonte futura | Defaults apenas quando ausentes. Datas explicitamente fornecidas são preservadas e validadas. Petrobras sem data adicional conserva a regra anterior |

O replay sobre os mesmos insumos reais isola o efeito das mudanças: mercado completo continua6/0 e identidade latest passa312→313 pela correção REVEE. Quantidades, preços e eventos das demais companhias não foram aprovados artificialmente. As correções de casos sintéticos cobrem erros reais de integração possíveis nos importadores; não são novas companhias reais aprovadas.

## Fontes de capital atuais investigadas

O exame incluiu também `Data_Ultima_Alteracao` do FRE, além de `Data_Composicao_Capital_Social`. O artefato `market_fre_position_dates.json` contém URLs oficiais e hashes dos ZIPs já preservados.

- FRE2025: 712 raízes com rótulo explícito `Ações Tesouraria`; 708 sem data da posição. As quatro datas preenchidas são2012/2023, não30/12/2025 nem12/11/2026.
- FRE2026: 658 raízes de tesouraria; 654 sem data, e as quatro preenchidas continuam2012/2023.
- Na janela01–13/11/2026, o FRE2025 contém uma atualização em12/11, da participação de Polo Capital na Neogrid (467.924ON). É um acionista individual, não a emissão total nem a tesouraria da Neogrid. O FRE2026 contém somente uma atualização em04/11 de um acionista da Caramuru. Nenhuma comprova uma posição global de capital no fechamento12/11.

As datas de referência nominais2025/2026 do FRE não substituem data-base da posição. Uma data de última alteração de determinado acionista também não revalida automaticamente as demais posições do formulário. A presença de quantidade em tesouraria, sem data pertinente, é evidência parcial, e não prova atual que foi descartada por nomenclatura.

Nas 31 candidatas retrospectivas bloqueadas só por eventos, as linhas de tesouraria do FRE foram localizadas: trinta têm data vazia e uma é de2023. Não há posição documental em30/12 que permita automatizar o intervalo vazio dessas companhias sem nova evidência. O código agora aceita esse caso quando realmente documentado, mas não o fabrica para os dados existentes.
