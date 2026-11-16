"""Final local research handoff; does not alter configuration or execute scenarios."""
from pathlib import Path
import json,csv,hashlib
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidencias/etapa9/coverage'
def read(n):return json.loads((OUT/n).read_text(encoding='utf-8'))
def save(n,o):(OUT/n).write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf-8')
rows=read('review_verification_v2.json')
next(r for r in rows if r['cnpj']=='00242184000104')['after']=read('armac_fco_conflict_verification.json')['after']
u=read('unifique_component_verification.json');u['name']='UNIFIQUE TELECOMUNICAÇÕES S.A.';rows.append(u)
resolved=[r for r in rows if r['after']['fcf'] is not None]
restored=read('rumo_guard_verification.json');restored=[restored]+read('malhas_guard_verification.json')+read('cosan_guard_verification.json')
save('accounting_handoff_verification.json',rows)
with (OUT/'additional_fcf_memories.csv').open('w',encoding='utf-8-sig',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=['cnpj','name','annual_document','version','reference','fco_brl','capex_brl','fcf_brl','status','baseline_execution'])
 writer.writeheader()
 for r in rows:
  d=r['document'];writer.writerow({'cnpj':r['cnpj'],'name':r['name'],'annual_document':d['ID_DOC'],'version':d['VERSAO'],'reference':d['DT_REFER'],
   'fco_brl':r['after']['fco'],'capex_brl':r['after']['capex'],'fcf_brl':r['after']['fcf'],'status':'documented_local_replay' if r['after']['fcf'] is not None else 'documentary_fco_conflict','baseline_execution':'20261115T012614_c081c348'})
proposals=['documented_account_reviews_v3.json','unifique_component_review.json','armac_fco_conflict_review.json','rumo_guard_review.json','malhas_guard_reviews.json','cosan_guard_reviews.json','bridge_proposals.json']
save('coverage_handoff.json',{'baseline_execution':'20261115T012614_c081c348','official_scenarios_executed_by_this_research':False,
 'additional_fcf_documented_local_replays':len(resolved),'fco_documentary_conflicts':1,'baseline_fcf_components_preserved_by_individual_documentary_proof':len(restored),
 'proposals':[{'file':(OUT/n).relative_to(ROOT).as_posix(),'sha256':hashlib.sha256((OUT/n).read_bytes()).hexdigest()} for n in proposals],
 'verification':['accounting_handoff_verification.json','unifique_component_verification.json','armac_fco_conflict_verification.json','rumo_guard_verification.json','malhas_guard_verification.json','cosan_guard_verification.json','bridge_verification.json'],
 'remaining':['armac_fco_conflict_dossier.json','remaining_case_reviews.json','azte_mixed_scope_dossier.json','bridge_remaining.json'],
 'registration_and_official_scenarios':'Responsabilidade do agente central; propostas não equivalem a novos yields oficiais. A mesma rubrica Armac6.01 está presente na revisão V3 e no arquivo isolado, que é uma alternativa de registro, não uma segunda revisão independente.'})
text='''# Pesquisa contábil adicional — etapa 9

Baseline preservada: `20261115T012614_c081c348`. Esta pesquisa produziu propostas documentais e replays locais, sem alterar configuração ativa ou executar cenários oficiais. As decisões finais de registro e os resultados de mercado pertencem ao processamento central. [Manifesto de entrega](coverage_handoff.json).

A [fila consultada](queue_prioritization.csv) contém 178 elegíveis sem FCF: 176 com causa principal contábil e duas com documento/demonstração. A prioridade considera requisitos comprovados e quantidade de rubricas bloqueantes. Foram obtidas 16 DFPs nativas selecionadas, preservando documento, versão, URL, pacote, PDF, SHA-256 e páginas. [Manifesto](source_manifest.json), [tentativas](source_collection.json). Não se substituiu documento ou versão silenciosamente.

## Novos FCFs documentados e conflito encontrado

As [propostas V3](documented_account_reviews_v3.json) sustentam 11 FCFs adicionais e mantêm a Armac bloqueada; a [abertura de componentes da Unifique](unifique_component_review.json) acrescenta um FCF, totalizando 12 replays documentados. A revisão inicial V2 foi preservada, mas seu resultado Armac foi superado pela contraprova documental. [Memória consolidada](accounting_handoff_verification.json), [memória CSV](additional_fcf_memories.csv).

| Companhia | Documento / versão | Referência | FCO BRL | CAPEX BRL | FCF BRL |
| --- | --- | --- | --- | --- | --- |
'''
for r in rows:
 d=r['document'];v=r['after'];text+='| '+' | '.join(str(x) for x in [r['name'],d['ID_DOC']+' v'+d['VERSAO'],d['DT_REFER'],v['fco'],v['capex'],v['fcf'] if v['fcf'] is not None else 'Pendente — conflito documental'])+' |\n'
text+='''
O replay confere vínculo documental, componentes e aritmética; a natureza econômica depende das páginas indicadas em cada proposta. Ele não dispensa identidade, classes, capital, preços, eventos ou vigência para produzir yield. Os dados brutos de FCO foram preservados. Não se usa CAPEX gerencial ou adição patrimonial como substituto automático do desembolso.

Na **Armac**, a DFP155869v1 e seu quadro padronizado declaram FCO450.644 MIL, enquanto as duas anuais completas IPE1023259v1 e IPE1023264v2 declaram450.645 MIL no mesmo escopo consolidado2025. A divergência é real, não apenas erro de transcrição. A justificativa inicial tinha copiado o valor do release; V3 corrige a justificativa e registra a contraprova. A guardagem genérica preserva FCO450.644.000 e CAPEX7.000 e impede FCF até conciliação. A frota adquirida/vendida já consta no FCO da emissora e não foi novamente deduzida no CAPEX. [Dossiê](armac_fco_conflict_dossier.json), [revisão isolada](armac_fco_conflict_review.json), [verificação](armac_fco_conflict_verification.json), [fontes físicas](supplementary/manifest.json). A revisão isolada é uma alternativa de registro à mesma conta6.01 já contida na V3, não outra decisão independente.

Na **Unifique**, a nota19, físicos127–128, reconcilia exatamente178.498 MIL:143.929 principal+34.569 juros. O principal contém12.918 MIL de carteiras/ativos operacionais diretamente adquiridos e131.011 MIL de transações societárias. A nota13 identifica a natureza e a amortização das carteiras; as operações SerraNet/3SNET explicam o escopo dos ativos. O preço total e o saldo a pagar não substituem a parcela paga. CAPEX339.833+12.918=352.751 MIL; FCF553.791−352.751=201.040 MIL. [Dossiê](unifique_component_dossier.json), [componentes vinculados](unifique_component_review.json), [verificação](unifique_component_verification.json). Não se exclui o agregado inteiro só porque seu título diz Investimentos.

CEEE-D usa o desembolso em infraestrutura da nota11, separado das adições sem caixa. Pague Menos exclui o recibo de dividendos da e-Pharma comprovado na nota9.3, sem regra por sinal ou pela palavra genérica Investimentos. Qualicorp, Metalfrio, Bemobi e Valid têm rubricas societárias documentadas; Romi, CVC, Dohler, Mundial e Comgás têm aquisições operacionais identificadas nos respectivos instrumentos, com seus valores e escopos exatos. [Revisões V3 e localizadores](documented_account_reviews_v3.json), [PDFs e hashes](source_manifest.json), [replay inicial preservado](review_verification_v2.json).

## Sete FCFs anteriores preservados por prova individual

**Rumo:** a anual completa CVM IPE1010388v1, físico29, identifica6.096.341 MIL somente como PPE/intangível e separa15.000 MIL de aportes societários. A revisão vinculada à DFP155068v1 preserva FCO7.141.811 MIL, CAPEX6.096.341 MIL e FCF1.045.470 MIL. [Proposta](rumo_guard_review.json), [verificação](rumo_guard_verification.json).

**Malhas Sul, Norte, Central e Oeste:** foram obtidas anuais completas próprias, sem extrapolar o documento da controladora. Sul:737.021 MIL de PPE/intangível; Norte:909.599 MIL; Central:450.107 MIL de PPE. Na Oeste, a DFP declara zero e a DFC completa válida confirma que a totalidade do CFI3.665 MIL é a única linha Títulos e valores mobiliários, sem desembolso operacional ou compensação dentro do CFI. O FCO−65.070 MIL e o CFF59.094 MIL demonstram que a DFC não está integralmente zerada. A confirmação usa a abrangência da demonstração e sua aritmética, além do zero declarado; não converte nulo ou dúvida em zero. [Propostas](malhas_guard_reviews.json), [replays](malhas_guard_verification.json), [fontes próprias](malhas/supplementary/manifest.json). A DFP nativa da Oeste não foi obtida, mas sua anual completa IPE1024182v1 foi validada em61 páginas.

**Cosans históricas:** Cosan Limited usa sua própria DFP71923v1, exercício2017, físico58/fólio57, nota de segmentos, coluna Consolidado:2.457.458 MIL de PPE/intangível em caixa. As colunas Cosan S.A.408.489 e Cosan Logística2.045.390 MIL não foram confundidas com o Consolidado. Cosan Logística usa sua DFC consolidada2019 publicada no Diário Oficial Empresarial de20/02/2020,página52:1.943.063 MIL; FCO3.522.242 e CFI−797.879 MIL conferem. O parecer da mesma publicação está na página60. As aquisições não caixa53.621 MIL e os novos direitos de uso2.916.632 MIL foram apresentados separadamente e não foram somados ao CAPEX em caixa. [Propostas](cosan_guard_reviews.json), [replays](cosan_guard_verification.json), [pacotes CVM](cosan_historical/validated_manifest.json), [publicação e hashes](cosan_historical/gazette/windows_manifest.json).

Os dois pacotes históricos oficiais eram válidos, mas o coletor esperava nomes de XML mais recentes e retornou indisponibilidade. A recuperação verificou no XML interno CNPJ, CVM, ID, tipo DFP, referência e versão. O erro de expectativa de nome foi documentado, sem substituição de companhia ou exercício. O portal do Diário Oficial exigiu a pilha TLS nativa do Windows para construir a cadeia de confiança; a validação permaneceu habilitada e as falhas do Python foram preservadas. O release arredondado em MM não foi usado como prova do valor exato.

## Capital dos novos FCFs e pendências específicas

A [ponte Romi](bridge_proposals.json) utiliza o instrumento anual completo: composição, DFC/DMPL, nota de capital e de instrumentos diluidores, com julgamento documental de suficiência delimitado a30–31/12/2025. [Verificação isolada](bridge_verification.json). Não se usa igualdade isolada de saldos, informe de administradores ou consulta vazia como prova. **Dohler e Mundial** continuam exigindo informação de movimentação da própria emissora no intervalo, com quantidades/classes e datas. Os informes de dezembro encontrados são de administradores/controladores; a retificação da Mundial corrige posições da diretoria, não ações emitidas. [Lacunas](bridge_remaining.json), [informes e versões](monthly/manifest.json). O [VLMO2025](vlmo/source.json) também foi consultado: Tipo_Empresa=Companhia pode vir associado a cargo pessoal, e cargo em branco não foi automaticamente interpretado como ação própria.

**Padtec:** a natureza da aquisição é clara, mas há conflito UNIDADE/MIL entre cabeçalho padronizado/CSV e corpo anual. Não corrigir escala por magnitude. **Mitre:** falta associar o fluxo−94 MIL de6.02.11 aos eventos de caixa e conciliar o escopo da nota. **TOTVS:** falta abrir o agregado6.02.17 de operações descontinuadas, sem presumir natureza pela palavra Participações. [Dossiês específicos](remaining_case_reviews.json).

**AZTE:** a DFC própria mantém o agregado−65.768 MIL de investimentos/PPE/intangível, enquanto as adições patrimoniais somam67.747 MIL; a diferença1.979 MIL não foi conciliada e não deve ser preenchida por inferência. A nota de capital descreve18.376 MIL em dinheiro e84.926 MIL em créditos, enquanto a DFC lista103.302 MIL, exigindo também conciliação de caixa/não caixa. A dívida Phoenix/Drake22.417 MIL foi convertida em capital. IPE1024146v1 foi validada; a IPE1024867v2 retornou HTML, sem substituição silenciosa pela v1. [Dossiê](azte_mixed_scope_dossier.json), [tentativas](supplementary/manifest.json).

As páginas relevantes foram renderizadas e inspecionadas em [screens](screens/). Fontes brutas e respostas permaneceram no projeto. Os arquivos deste diretório contêm propostas e evidências; contagens oficiais e yields dependem das execuções centrais identificadas nos relatórios globais.
'''
(OUT/'RESEARCH.md').write_text(text,encoding='utf-8')
print(json.dumps({'additional_fcf_local_replays':len(resolved),'documentary_fco_conflicts':1,'baseline_fcf_preserved_by_proof':len(restored),'active_configuration_modified':False}))
