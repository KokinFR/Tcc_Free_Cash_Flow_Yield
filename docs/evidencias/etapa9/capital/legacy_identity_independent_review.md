# Revisao independente de identidade do capital XML legado - etapa 9

Concluida em 2026-11-15T06:27:12.266742+00:00. Modulo congelado: `25b8c855806913f569eec1420249832ba1b6e312e3a7d3c44aa2f5712fb51cd7`.

Red: 14 testes, 20 falhas de subtestes e 1 erro, antes da correcao. Green: 52 testes dirigidos, zero falhas/erros/ignorados (XML9, capital6, capital8 e posicoes7). Logs e hashes constam de [red](legacy_identity_review_red.json), [green](legacy_identity_review_green.json) e [registro integral](legacy_identity_independent_review.json).

## LEGACY9-01

Antes: Documento.xml e formulario podiam ter ambos ID local vazio/zero/nao numerico.

Depois: Identificadores publicos e locais sao positivos; os dois locais precisam coincidir. ID de autoria nao substitui ID publico.

## LEGACY9-02

Antes: A identidade preenchida dentro do membro ComposicaoCapitalSocial... era ignorada, mesmo quando CNPJ, CVM, nome, ID, escala, versao, tipo, registro ou referencia contradiziam o envelope/autoria.

Depois: Campos preenchidos sao conferidos contra envelope completo e contexto de autoria. Somente esqueletos zero/vazios do proprio membro sao tratados como placeholders, sem provar identidade.

## LEGACY9-03

Antes: Periodo interno explicitamente errado ou duplicado nao era validado.

Depois: Exige periodo corrente1 univoco. Fim preenchido tem de igualar a referencia; inicio preenchido nao pode suceder o fim/referencia. Datas preenchidas invalidas ou duplicadas falham.

## Distincao comprovada entre as chaves publicas e de autoria

Nao implementar essa igualdade: a fonte real71923 comprova envelope1349 e autoria3379, com CNPJ/CVM/nome/ref/versao/tipo/escala iguais. Ambos os registros positivos sao preservados separadamente; Documento.xml e formulario precisam concordar no registro de autoria. Qualquer registro preenchido do proprio membro de capital deve corresponder a esse registro de autoria.

NumeroSequencialRegistroCvm e chave de base; nao se confunde com CodigoCvm, cuja igualdade continua obrigatoria.

| Documento publico | Autoria | Registro publico | Registro autoria | Emitidas ON | Tesouraria ON |
|---|---|---|---|---|---|
| 91019 | 1227 | 2317 | 2317 | 463224241 | 172343 |
| 71923 | 1234 | 1349 | 3379 | 270687385 | 27488204 |

As seis contagens (ON/PN/total emitidas e ON/PN/total em tesouraria) foram reconferidas com o texto da pagina fisica2 e com os hashes do pacote/PDF original. PN e tesouraria PN sao zero nos dois documentos; totais coincidem com ON. IDs publicos91019/71923 e IDs de autoria1227/1234 permanecem separados. Nenhuma vigencia foi prolongada.

## Limites

- A fronteira do parser recebe texto que o adaptador deve extrair do mesmo PDF preservado; os hashes de PDF/pacote/texto sao distintos e preservados.
- Concordancia de quantidades e identidade na referencia nao comprova invariancia posterior: valid_to continua na propria data e latest_validity_proven continua false.
- Nenhuma URL, companhia, vigencia, preco ou quantidade foi criada ou substituida. Nenhuma nova fonte foi consultada.
- Placeholders nao sao datas efetivas e nunca substituem o envelope publico nem Documento.xml completo. O formulario parcial sem CNPJ/nome continua exigindo CVM/registro/ID local/per?odo/versao/tipo/escala coincidentes com Documento.xml completo.
