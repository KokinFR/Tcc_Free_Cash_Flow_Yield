# Fontes e política de evidências

Verificações de 13/11/2026. A etapa 2 acrescenta fontes executáveis em lote, revisões de demonstração/CAPEX e reconciliação de precisão. O levantamento anterior permanece em [cópia preservada](evidencias/etapa2/antes/FONTES.md); seus resultados não são tratados como necessariamente corretos.

## Fontes operacionais e alcance

| Fonte | Uso implementado | Acesso observado e limite |
| --- | --- | --- |
| [CVM DFP](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/) | Índices anuais, recebimento, ID, referência, versão, DFC, capital |17 ZIPs 2010–2026 já preservados; seleção por última entrega. Arquivos antigos fora da política de atualização não certificam completude do RAD. |
| [CVM FCA 2025](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FCA/DADOS/fca_cia_aberta_2025.zip) | Coleta automática de correspondência CNPJ/CVM/ativo/classe e vigência |HTTP 200;445 linhas de ações normalizadas,337 CNPJs candidatos;308 identidades resolvidas na execução DFP. Outros instrumentos/units e conflitos são separados. |
| [Dicionário FCA](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FCA/META/fca_cia_aberta.zip) | Semântica dos identificadores, classe e negociação |Classe vem dos campos do cadastro, nunca do sufixo do ticker. |
| [brapi histórico v2](https://brapi.dev/docs/acoes/historico) | Adaptador de preços diários brutos, snapshots e estados de acesso |Somente `rawClose`. Sem token, chamadas reais PETR4/VALE3/ITUB4 funcionaram; TIMS3/WEGE3/PETR3 retornaram 401 neste endpoint. `BRAPI_TOKEN` não estava disponível. |
| RI TIM, WEG, Vale e Petrobras | Revisão de DFC, capital, tesouraria, preços anuais e eventos |PDFs e páginas preservados; importação CSV de fatos revisados. Não se afirma coleta automática genérica de notas ou preços dos PDFs. |
| [B3, último pregão 2025](https://borainvestir.b3.com.br/noticias/mercado/mercados-hoje-caged-e-ata-do-fed-estao-no-radar-dos-investidores-no-ultimo-pregao-do-ano/) | Calendário para associar preço anual do RI ao pregão 30/12/2025 |Inferência composta expressa. Não substitui conferência linha a linha do COTAHIST. |

O FCA é cadastral, não documento contábil. Suas seções são unidas por CNPJ, referência, versão e ID; os fatos de mercado são ligados à DFP por CNPJ/CVM e vigência. O ano cadastral limita o intervalo de uso da identidade. Uma identidade de 2025 não é retrocedida automaticamente até 2010 nem prova negociação atual. Há códigos inválidos, classes conflitantes e símbolos antigos no arquivo; os gates não os transformam em total de mercado certificado.

A coleta da página B3 de Cotações Históricas não foi realizada, respeitando sua restrição expressa. Essa restrição não foi usada para descartar o FCA ou as alternativas de API. Não se tentou contornar 401, CAPTCHA ou outros controles. O adaptador recebe credencial do ambiente, sem gravá-la em snapshots. Limites efetivos dependem do plano e das condições do fornecedor.

## Preços e eventos

O endpoint utilizado é `https://brapi.dev/api/v2/stocks/historical`, parâmetros `symbols`, `startDate`, `endDate`, `interval=1d`, `includeRaw=true`. Testes contra snapshots reais comprovaram `rawClose` PETR4=30,82,VALE3=71,96,ITUB4=39,23 em 30/12/2025. A documentação alerta que `close` pode estar ajustado; por isso ele não é fallback. Os preços são brutos emBRL e precisam reconciliar a quantidade histórica.

O serviço de eventos foi pesquisado, mas não foi promovido automaticamente a aprovação de eventos: há registros com data de aprovação/data-com e `exDate` nulo. Não se inventa a data efetiva do desdobramento ou bonificação. A etapa executada usa revisão documental nos CSVs de eventos, limitada ao intervalo da referência. As notas de capital dos relatórios são a evidência; ausência de revisão continua pendência. A fonte não é um livro intradiário auditado.

## Revisões reais

- [TIM](PESQUISA_TIM_ETAPA2.md): PDF oficial, DFC físicas 14–15; notas 1.1,12,14,25,39–40. Individual pertinente, FCO 13.440.069 MIL, aquisições 4.541.495 MIL. Fundo 5G é ativo financeiro. Outros+35.095 MIL não tem composição localizada e permanece ambíguo.
- [WEG e Vale](PESQUISA_CAPEX_ETAPA2.md): WEG DFC física 18 explicita aquisição de imobilizado/intangível, notas 12/13 físicas 36/38. Vale DFC física 5 e nota 26(a) distinguem investimento financeiro, aquisição operacional e reparação Samarco. Outros 605 MIL permanece ambíguo.
- Vale nota 29(a), física 81: ON 4.539.007.568, tesouraria 270.227.427,12 golden PN. O CSV original perde precisão e agrega classes de forma incompatível. A reconciliação preserva ambos; não infere fator por magnitude. As golden não recebem preçoON nem zero: o mercado total continua pendente.
- [Petrobras RI](https://www.investidorpetrobras.com.br/servicos-ao-investidor/investidor-individual/informes-de-rendimento/): preços finais 2025 ON 32,57 ePN 30,82. [Histórico oficial de capital](https://filemanager-cdn.mziq.com/published/25fdf098-34f5-4608-b7fa-17d60b2de47d/1ed1c84c-5cdf-488c-b45c-851f89f0ce1b) e CSV da DFP conciliam ações e tesouraria. Aritmética anterior preservada.

As pesquisas contêm URLs diretas e localizadores físicos/impressos conferidos. Não se atribuiu natureza econômica desconhecida a Outros, nem se aprovou CAPEX para aumentar a contagem de empresas. Os PDFs monetários de Vale publicados no RI foram conciliados ao CSV v2; não foi recuperado o binário individual da versão 2.

## Artefatos e reprodução

[Pesquisa de fontes em lote](PESQUISA_MERCADO_ETAPA2.md), PDFs/CSVs/snapshots em `docs/evidencias/etapa2/`, snapshots operacionais em `data/market/`, cópia integral do lote e das revisões em `data/runs/<id>/`. O manifesto operacional registra hashes; a comparação aponta a execução anterior preservada. [Comandos e esquema dos CSVs](../README.md).

FRE foi investigado, mas suas quantidades não são aplicadas automaticamente pela referência nominal do arquivo: a Vale FRE 2025 observada inclui aprovação de capital de 2026. Isso não comprova a quantidade existente em 31/12/2025. São necessárias data do fato, classe, precisão e reconciliação documental.
