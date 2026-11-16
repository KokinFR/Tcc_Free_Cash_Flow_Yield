# Pacotes DFP antigos: diagnóstico e correção

Os pacotes originais Cosan Logística DFP 91019 v1 (2019) e Cosan Limited DFP 71923 v1 (2017), preservados com URL e hash em `../coverage/cosan_historical/validated_manifest.json`, eram rejeitados por `parse_native_capital` com `membro_xml_outro_documento`. O módulo aceitava somente o nome moderno `<CVM>DFP<data>v<versão>.xml`.

Não bastava trocar o nome esperado. O XML externo antigo `FormularioDemonstracaoFinanceiraDFP.xml` contém metadados da entrega, enquanto as seis quantidades estão em `ComposicaoCapitalSocialDemonstracaoFinanceiraNegocios.xml` dentro de outro ZIP, com extensão `.dfp`.

A correção reconhece explicitamente essa estrutura DFP e exige:

- Identidade completa, número público da entrega, referência, versão, tipo e unidade no envelope externo.
- Identidade completa, a mesma companhia/CVM, referência, versão, tipo e unidade no `Documento.xml` interno.
- Associação do formulário interno ao mesmo CVM, registro da companhia e documento local, além de data, versão, tipo e unidade. O CNPJ e a razão social estão vazios nesse formulário nos dois arquivos reais, mas continuam obrigatórios nos dois documentos completos. Um valor presente divergente é rejeitado.
- Uma composição de capital não ambígua, com as seis quantidades inteiras, não negativas, totalizadas e financeiramente possíveis; comparação exata de cada quantidade com a página de composição do PDF do mesmo pacote.
- Cabeçalho, companhia, data da posição, versão e unidade em ações confirmados no PDF.

O número local do sistema autor é 1227/1234, distinto da entrega pública 91019/71923. Ambos ficam identificados na proveniência. O nome do arquivo não substitui a identidade interna. Os hashes do envelope, pacote interno, XML de composição, documentos internos e PDF são preservados. A posição continua pontual e `latest_validity_proven` permanece falso.

O teste foi escrito e executado antes da correção: sete testes, com três erros nos casos que deveriam ser válidos, incluindo os dois arquivos reais. Após a correção e a inclusão das verificações de identidade parcial e impossibilidade financeira, os nove novos testes passaram. Os doze testes existentes de `test_stage6_capital.py` também passaram, inclusive WEG nativa, rejeição do conflito de escala Eztec e PDFs oficiais.

O replay real recuperou somente os fatos documentais existentes:

| Documento | Posição | ON emitidas | ON próprias | ON líquidas |
|---|---|---:|---:|---:|
| Cosan Logística 91019 v1 | 31/12/2019 | 463.224.241 | 172.343 | 463.051.898 |
| Cosan Limited 71923 v1 | 31/12/2017 | 270.687.385 | 27.488.204 | 243.199.181 |

Não houve registro de posições, transporte até outro pregão ou processamento de cenários. Os únicos módulos alterados por essa correção foram `src/fcf/cvm_capital.py` e o novo `tests/test_capital9_xml.py`. O registro de comandos, contagens, hashes e replay está em `legacy_xml_verification.json`. A limitação de obtenção/interpretação do pacote foi corrigida no parser reutilizável; as demais exigências financeiras continuam independentes.
