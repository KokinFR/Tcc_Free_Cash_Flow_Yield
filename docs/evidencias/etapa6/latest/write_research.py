"""Relatório legível derivado dos mesmos fatos preservados em JSON."""
from pathlib import Path
import hashlib,json,re

P=Path(__file__).parent
def write_atomic(path,text):
    temporary=path.with_suffix(path.suffix+'.tmp')
    temporary.write_text(text,encoding='utf-8');temporary.replace(path)
F=json.loads((P/'findings.json').read_text(encoding='utf-8'))
R={r['cnpj']:r for r in json.loads((P/'registered_capital_sources.json').read_text(encoding='utf-8'))}
S=json.loads((P/'summary.json').read_text(encoding='utf-8'))

text='''# Etapa 6 — capital independente do numerador anual

Foram comprovadas posições integrais de emitidas e tesouraria de **36 das 37 companhias**, em **47 classes**: 32 por XML nativo CVM corroborado pelo PDF em unidades, duas por PDF ITR do RI oficial, uma por notas e quadros do PDF nativo explicitamente em unidades e uma por tabela oficial datada do RI. Essas posições são pontuais. **Nenhum yield do último fechamento foi comprovado por esta pesquisa**, porque falta conciliar a vigência das quantidades até os pregões efetivos. Não foi substituído FCO, CAPEX ou FCF anual por ITR ou TTM.

O corte das cotações é 13/11/2026, coletadas já em 14/11 UTC (ainda 13/11 em São Paulo). Banpará, Bardella e Casan conservam cinco ativos com último preço em 12/11. Os intervalos abaixo terminam na data efetiva de cada preço, não na data da coleta.

## Fontes e recuperação em lote

O [ZIP oficial ITR2026](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/ITR/DADOS/itr_cia_aberta_2026.zip) foi preservado integralmente, assim como o [dicionário oficial](https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/ITR/META/meta_itr_cia_aberta_txt.zip). O CSV completo de composição de capital, sem recorte ou transformação, está em `itr_capital_complete_2026.csv`. A cópia semanal já baixada só alcançava entregas até 07/11 e tinha muitas referências de junho; ela não foi tratada como o conjunto mais recente disponível em 13/11.

Uma nova rota oficial B3, `GetListStructuredReports` (a rota pública utilizada pelo próprio site, documentada no JS preservado da etapa5), foi consultada uma vez por CNPJ/CVM. O índice identifica documento, referência, versão e URL CVM, e trouxe 35 documentos em30/09/2026, Azevedo em30/06 e Monark em31/03. `deliveryDateTime` foi preservado sem atribuir um fuso não declarado. A data de entrega jamais virou data-base das quantidades.

Dos 37 pacotes Empresas.NET, 33 foram recuperados. A primeira rota B3/CVM recuperou15; a rota canônica do índice CVM recuperou mais11; uma nova tentativa controlada recuperou mais7. Quatro permaneceram indisponíveis no serviço CVM, com respostas originais e tentativas preservadas. Algumas respostas HTTP200 são HTML de erro (inclusive a mensagem de indisponibilidade do backend CVM em127.0.0.1:8182), e não ZIP válido. Nenhuma foi interpretada como ausência de posição ou quantidade zero.

Entre os33 pacotes, **32 satisfazem unidade explícita no quadro de composição**, seis contagens, identidade, documento, versão, data, somas e limite de tesouraria. O quadro inicial EZTEC foi rejeitado por escala; notas e dois quadros posteriores do mesmo PDF resolvem a posição por evidência explícita, sem alterar o parser. Os pacotes completos incluem XML, PDF e planilha nativa. O parser usa somente a composição acionária; não lê nem calcula demonstrações de caixa trimestrais.

Os quatro downloads indisponíveis receberam pesquisa adicional no próprio RI:

| Companhia | Fonte primária alternativa | Decisão |
| --- | --- | --- |
| Azzas | [PDF ITR3T26](https://filemanager-cdn.mziq.com/published/2edfd667-eaa1-4187-9777-1528284720de/fd3ee755-07fb-4152-afc8-99581fe18678), capa física1 e composição física9 | 206.489.813ON e4.312.870 emtesouraria, PN0, em30/09, unidades. ID162339v1 vinculado pelo índice oficial. |
| Unicasa | [PDF ITR3T26](https://ri.unicasamoveis.com.br/downloader.php?arquivo=ITR_3T26.pdf), capa física1 e composição física9 | 66.086.364ON e0 emtesouraria, PN0, em30/09, unidades. ID162429v1 vinculado pelo índice oficial. |
| Automob | [Composição oficial](https://ri.automob.com.br/governanca-corporativa/composicao-acionaria/) | 37.886.057ON e0 emtesouraria, **data-base30/10/2026 no HTML original coletado**. O texto do buscador estava em30/09; prevalece o documento preservado. ID próprioRI-AUTOMOB-CAPITAL-20261030; ITR161955 de30/09 é apenas referência auxiliar. |
| Ourofino | [DF3T26](https://ri.ourofino.com/Download.aspx?Arquivo=kCVhTPaJwUnrLcbn2svPig==), nota16(a), física29 | Prova53.949.006ON integralizadas em30/09. Não prova número de tesouraria nessa data: R$5.125mil no balanço é valor monetário, enquanto181.400ações na [tabelaRI](https://ri.ourofino.com/show.aspx?idCanal=jFaOEN9UYDWUCpultSya8A==) não têm data-base. Sem override integral. |

## Regras verificadas e limites

`src/fcf/cvm_capital.py` contém uma fronteira pura, sem rede ou IO. O adaptador entrega os bytes originais e os textos extraídos do mesmo PDF. A versão nativa exige o nome exato do XML, PDF do mesmo protocolo, CNPJ/CVM e versão únicos, referência única, `EscalaQtdAcoes=1`, composição única e seis inteiros não negativos. O PDF deve declarar unidades e a mesma data-base; seus seis números devem coincidir exatamente com o XML. ON+PN deve ser total, e tesouraria não pode superar emitidas. Valores vazios não viram zero; zero só é aceito quando explícito.

O fallback PDF verifica o nome na capa, ano/versão, quadro em unidades, data da coluna, seis contagens e consistência financeira; a associação a protocolo/CNPJ/CVM vem do índice estruturado e do domínio oficial. Ele não inventa um XML ausente. Automob é somenteON na tabela integral; sua proposta usa as duas quantidades ON explicitamente publicadas. Não se desagrega PN agregada entre classes arbitrariamente; o mapeamento só é aceito para espécie com classe única.

Quantidades permanecem strings inteiras com escala1 e precisão `exact_override`, inclusive acima de2**53. `position_date`, `valid_from` e `valid_to` são a data da posição, sem prolongamento. A proposta mantém o vínculo ao documento **anual** selecionado e adiciona identidade própria do documento de capital, sua referência e proveniência. A referência anual de Jalles é31/03/2026 e a de BrasilAgro30/06/2026; as demais constam por companhia na matriz abaixo.

Os12 testes de `test_stage6_capital.py` passaram; `capital_tests_green.txt` é o resultado final. Há ciclos de falha/correção preservados, rejeições de identidade/versão/escala/data/somas/duplicações/HTML, precisão além de float e regressões com os PDFs reais de WEG, Azzas, Unicasa e o conflito do quadro inicial EZTEC. Sete páginas foram renderizadas e inspecionadas em `review_pages/`: Jalles, Telebras(ON/PN), EZTEC(quadro inicial, nota16 e quadros em unidades), Azzas e Unicasa. A inspeção confirma os valores e unidades registrados.

**EZTEC:** o PDF nativo físico2 declara `Número de Ações(Mil)` e277.359.027ON, com XML`EscalaQtdAcoes=2`. O parser continua rejeitando esse quadro; não se escolheu escala por magnitude nem se dividiu por1000. A leitura adicional encontrou **fonte explícita suficiente no mesmo PDF**: física35, nota16(a), declara277.359.027ações ordinárias representando todo o capital em30/09; nota16(f) informa cancelamento das3.640.973ações emtesouraria em11/06 e nenhuma recompra até o fechamento das informações intermediárias. A física43 contém **dois quadros com o rótulo `(em unidades de ações)`**, ON=total277.359.027 e tesouraria0, ambos sob o cabeçalho30/09/2026v1. A posição é registrada pelo método documental `official_pdf_notes_position`; o erro de escala original e a rejeição nativa permanecem preservados. Isso resolve a quantidade de30/09 e não a ponte até13/11.

**Jalles:** o novo ITR30/09 prova303.541.864ON/1.994.200tesouraria. A composição no ZIP semanal de junho traz3.035.418.640ON (dez vezes), que não foi corrigida por palpite. A posição nativa posterior resolve essa aquisição de quantidade para30/09, sem reescrever o raw anterior. O fato relevante12/11 já preservado na etapa5 declara1.940.850ações emtesouraria naquela data; evidencia movimento posterior a setembro. O fato relevante e a aprovação matinal do novo programa não provam execução/saldo de fechamento13/11 nem total emitido nessa data. A liberação do yield continua dependente da ponte pertinente.

Dividendos/JCP em dinheiro não alteram por si as quantidades acionárias; pagamentos futuros2027/28 não são eventos de capital do corte. Aprovação de recompra e limite autorizado não são compras executadas. O estoque anterior de111 respostas B3, recompras, IPE e documentos Jalles fica preservado em `docs/evidencias/etapa5/latest/`; não foi repetido para supor completude. Resposta API vazia, igualdade de saldos em duas pontas e timestamp cadastral`lastDate` continuam sem provar ausência de movimentos intermediários.

A nova posição integral elimina a necessidade de transportar as quantidades desde o encerramento anual até ela. Para o cálculo com preço não ajustado, a ponte necessária começa na nova data-base e termina no pregão efetivo. Eventos de períodos sem efeito nesse transporte não exigem histórico completo. Atos com efeito após o corte são excluídos; aprovação, divulgação, data-com, crédito e vigência são conceitos distintos. Com a evidência disponível, a ponte remanescente não foi demonstrada para nenhuma candidata: é requisito financeiro legítimo ainda sem fonte suficiente, não razão para retirar uma validação.

## Matriz individual

Emitidas/tesouraria em ações inteiras; a unidade é1. Cada linha indica documento anual efetivamente associado, documento de capital independente, posição e pregão das classes. As fontes, hashes e faltas específicas estão em `findings.json`, `registered_capital_sources.json`, `fallback_positions.json` e `proposed_capital_rows.json`. Todos os36 casos integrais ainda têm intervalo aberto; Ourofino tem também a pendência quantitativa específica descrita acima.

| CNPJ / companhia | Anual IDv/ref. | Capital IDv/data-base | Classe:emitidas/tesouraria | Preços:pregão efetivo | Pendência |
| --- | --- | --- | --- | --- | --- |
'''

for f in F:
    annual=f['annual_document'];reg=R[f['cnpj']];facts=reg.get('facts')
    cap=f"{facts['source_document']['document_id']}v{facts['source_document']['version']}/{facts['position_date']}" if facts else 'parcial'
    quantities='; '.join(f"{key}:{val['issued']}/{val['treasury']}" for key,val in f.get('proposed_position_quantities',{}).items())
    if f['cnpj']=='08312229000173' and not facts:quantities='raw277359027ON/0; escalaMil não validada'
    if f['cnpj']=='20258278000170':quantities='ON53949006/tesouraria semdata'
    prices='; '.join(f"{q['ticker']}:{q.get('date')}" for q in f.get('quotes_used',[]))
    pending='ponte posição→pregão' if facts else ('conflito escala+ponte' if f['status']=='conflict' else 'tesouraria datada+ponte')
    text+=f"| {f['cnpj']} {f['name']} | {annual['document_id']}v{annual['version']}/{annual['reference']} | {cap} | {quantities} | {prices} | {pending} |\n"

text+='''
## Reprodução e integridade

Scripts de coleta públicos: `collect_itr_index.py`, `collect_itr_native.py`, `collect_issuer_sources.py`. A validação é reproduzida por `register_capital_positions.py` seguido, após seu término, de `register_issuer_fallbacks.py`; o segundo unifica os quatro fallbacks sem alterar o numerador. `write_research.py` gera este documento a partir dos JSONs.

Arquivos de proveniência: `itr_sources.json`, `itr_index_sources.json`, `native/meta_*.json` com tentativas anteriores encadeadas e `issuer/sources.json`. Os caminhos e hashes de PDF/XML/pacote/textos estão nos registros. `evidence_manifest.json` contém hash e tamanho de todos os artefatos locais desta pesquisa (sem incluir o próprio manifesto). Não há autenticação nem credenciais coletadas.
'''
text=re.sub(r'\b(em|até|mais|entre|os|Os|dos|Dos|por|pelo|página|física|físicas|ID)(?=\d)',r'\1 ',text)
text=re.sub(r'(?<=\d)(ON|PN|mil|ações|companhias|pacotes|classes|tesouraria)\b',r' \1',text)
text=text.replace('R$5.125mil','R$ 5.125 mil')
write_atomic(P/'RESEARCH.md',text)
manifest=[]
for file in sorted(P.rglob('*')):
    if file.is_file() and file.name!='evidence_manifest.json' and '__pycache__' not in file.parts:
        data=file.read_bytes();manifest.append({'file':str(file.relative_to(P)).replace('\\','/'),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
write_atomic(P/'evidence_manifest.json',json.dumps(manifest,ensure_ascii=False,indent=2))
print(json.dumps({'files':len(manifest),'bytes':sum(r['bytes'] for r in manifest),'summary':S},ensure_ascii=True))
