"""Compila achados contabeis sem modificar configuracoes ou execucoes."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent
sources = json.loads((ROOT/'docs/evidencias/etapa8/events/new_annual/manifest.json').read_text(encoding='utf-8'))
facts = [
    {'cnpj':'09288252000132','company':'Ânima','pages':{'dmpl':[29],'capital':[82]},
     'issued_on':403868805,'treasury_on':26008863,'monetary_capital_mil':2569625,
     'findings':['Nota17a informa 403868805ON em31/12/2025 e2024; capital subscrito integralizado 2569625MIL.',
       'DMPL anual2025 mantém capital2569625MIL; nenhuma linha movimenta a coluna capital. Aportes e compras de não controladores são participações de subsidiárias, não emissão da controladora.',
       'Tesouraria anual26008863; saldo líquido377859942 não é o total emitido.'],
     'limitation':'Não se encontrou afirmação literal de inexistência de emissões. Usar em conjunto com a DMPL completa, composição por classe e informe próprio de movimentações; não inferir invariância apenas de saldos iguais.'},
    {'cnpj':'33839910000111','company':'Vivara','pages':{'dmpl':[22],'capital':[45],'treasury':[45,46]},
     'issued_on':236197769,'treasury_on':1125955,'monetary_capital_mil':2572025,
     'findings':['Nota18.1: capital1705381MIL em2024, única variação866644MIL de reservas, total2572025MIL em2025. Deliberação15/12/2025 explicitamente sem emissão de ações; não se inventa outra data efetiva.',
       'DMPL: integralização com reservas866644MIL é o único movimento da coluna capital em2025.',
       'Nota18.2:236197769ON; nota18.3:tesouraria1134590−108135cedidas+99500recompradas=1125955. Autorização de recompra07/05 prevê cancelamento ou revenda, mas não demonstra execução de cancelamento.'],
     'limitation':'Data de aprovação do programa não equivale a execução. A operação15/12 não muda quantidade emitida; intervalos da tesouraria dependem do informe próprio datado.'},
    {'cnpj':'60840055000131','company':'Fleury','pages':{'dmpl':[58],'capital':[102,103],'treasury':[103]},
     'issued_on':547191026,'treasury_on':2175555,'monetary_capital_mil':2762950,
     'findings':['Nota24a:547191026ON, capital bruto2762950MIL e custos de emissão26921MIL; capital líquido2736029MIL não é número de ações.',
       'DMPL completo2025: traços nas colunas capital bruto/custos; 2762950MIL e26921MIL inalterados. ILP somente movimenta tesouraria12506MIL.',
       'Nota24d:2911287ON em31/12/2024, alienação para plano−735732ON, saldo2175555ON em31/12/2025; trata de entrega de ações em tesouraria, não confundir com novas emissões.'],
     'limitation':'Não se encontrou frase literal de inexistência de emissões. Nota de composição, DMPL e rollforward identificam separadamente emitidas/tesouraria; o informe mensal próprio é necessário para datar o intervalo do pregão.'},
    {'cnpj':'06047087000139','company':'Rede D’Or','pages':{'dmpl':[15],'capital':[122,123],'treasury':[125]},
     'issued_on':2289292590,'treasury_on':82882567,'monetary_capital_mil':15711360,
     'findings':['Nota16a:2289292590ON em2023/2024/2025, capital15711360MIL; narrativa de emissões da nota refere2020/2021/2022.',
       'DMPL2025: sem movimento em capital15711360MIL ou custos253031MIL. Transações em subsidiárias/RSU alteram reservas ou tesouraria; recompra só tesouraria.',
       'Tesouraria anual:69172994+13393000recompras+354273devoluções−37700alienações=82882567ON.'],
     'limitation':'Não equiparar movimentos de participações em controladas a novas ações da controladora. O informe próprio data o retorno127531ON em29/12; a anual sozinha não data todos os movimentos.'},
]
for item in facts:
    s = next(s for s in sources if s['cnpj']==item['cnpj'])
    item['source'] = {k:s.get(k) for k in ['url','file','sha256','collected_at','pages','annual_document','ipe']}
    item['source']['file'] = 'docs/evidencias/etapa8/events/new_annual/' + s['file']
    item['scope'] = 'Capital da controladora por espécie, anual2025. Evidência auxiliar para conciliar o intervalo31/12→30/12/2025, sem extensão a novembro2026.'
(OUT/'issued_note_findings.json').write_text(json.dumps(facts,ensure_ascii=False,indent=2),encoding='utf-8')

gains = json.loads((OUT/'semantic_fcf_gains.json').read_text(encoding='utf-8'))
rows = '\n'.join('| {name} | {cnpj} | {doc}v{version} | {fco:,.0f} | {capex:,.0f} | {fcf:,.0f} | {ready} |'.format(
    name=c['name'],cnpj=c['cnpj'],doc=c['document']['ID_DOC'],version=c['document']['VERSAO'],
    fco=c['after_fco'],capex=c['after_capex'],fcf=c['after_fcf'],
    ready='Sim; eventos pendentes' if all(c['market_checks'].get(k) for k in ['identity','quantities','prices']) else 'Não') for c in gains)
report = '''# Pesquisa contábil — etapa8

Data local da pesquisa:14/11/2026. A coleta pode ter marca UTC15/11. Baseline retrospectivo `20261114T013733_4f361a0d`; o replay não altera suas linhas ou fontes. Nenhum número trimestral ou TTM foi usado no numerador.

## Classificações reconhecíveis e proteção contra misturas

O [CPC03(R2), itens16(c)–(f),17(b),39/42](https://www.cpc.org.br/Arquivos/Documentos/183_CPC_03_R2_rev%2024.pdf) distingue aquisição de ativos, instrumentos financeiros, empréstimos, ações próprias e obtenção de controle. Essa norma fundamenta as naturezas; o indicador alternativo segue a definição de FCF já documentada pelo projeto. O PDF oficial, URL, data de coleta e SHA256 estão em `primary_standard_source.json`.

`classify` passa a reconhecer descrições explícitas equivalentes: mútuos, cotasFIDC, fundos/CDB, ações em tesouraria/próprias, aporte ou integralização de capital e aquisições de controle/negócios/empresas/investidas. A mera localização sob6.02 não transforma esses fluxos em CAPEX. Descrição contendo também imobilizado/intangível/ativo operacional permanece ambígua. “Partes relacionadas”, “Outros” e “aquisição de investimentos” não são automaticamente excluídos. A contribuição zero não define natureza econômica; a regra existente de zero declarado foi preservada.

## Replay anual e resultado

Foram reprocessados1214 documentos selecionados usando o mesmo CSV de cada ZIP CVM, documento, versão, período, moeda, escala e revisões documentais do baseline. O arquivo `semantic_replay_summary.json` conserva os hashes do código antes/depois. `annual_inputs/manifest.json` guarda URL/hash do ZIP oficial e hash dos recortes originais das24 empresas; não existe associação por simples nome. `semantic_changes.json` discrimina cada rubrica e valor antes/depois.

O replay produz24 FCFs novos; os478 FCFs previamente válidos permanecem numericamente idênticos. Sete casos passam a ter FCF, identidade, quantidades e preços, ainda exigindo conciliação de eventos. Isto não equivale a novos yields completos.

Valores em reais; separador de milhar das células numéricas abaixo é a vírgula. A escala original de cada linha está nos CSVs/JSONs. Vivara usaUNIDADE, e nãoMIL.

| Companhia | CNPJ | Documento | FCO(R$) | CAPEX(R$) | FCF(R$) | Mercado com identidade/quantidades/preços |
|---|---|---|---:|---:|---:|---|
''' + rows + '''

## ALLOS: revisão individual com abertura primária

A [DFP155236v1](https://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento=155236), anual31/12/2025, traz em6.02.02 pagamentos por propriedades para investimento (shopping centers), −386081MIL. A DFC completa na página física44 separa compras físicas, participações, alienações e aplicações financeiras. A nota2.16 na página física57 descreve shopping centers físicos em operação/desenvolvimento, mantidos para receita de aluguel e contabilizados ao custo com depreciação. Não se trata de compra de títulos ou de participações. O arrendamento operacional citado é o da propriedade mantida pela locadora, sem incorporação de passivo/pagamento de leasing ao CAPEX.

A revisão proposta em `documented_account_reviews.json` inclui a conta uma vez, vinculada a CNPJ/DFP/versão/período/demonstração/descrição/valor/escala/moeda/fonte/hash/páginas. O CAPEX é26310MIL imobilizado +101827MIL intangível +386081MIL propriedades físicas =514218MIL. FCO1726228MIL − CAPEX514218MIL = **FCF1212010MIL (R$1.212.010.000)**. O CAPEX gerencial483,3milhões é de outro escopo e não substitui a DFC. O arquivo `allos_review_verification.json` compara antes/depois e `propose_allos_review.py` reproduz a proposta. O ZIP HTTP temSHA256 `7fac55ae53e42baa6079740e8e153e9dbdccb3c95449222b14ff350743c570dc`; o PDF incorporado temSHA256 `33aeef595d3172f6918d219486eece491b8be84220ec6177e074a71f94601199`. As imagens físicas23/44/57 preservam a leitura.

ALLOS é uma proposta documental adicional às24 novas classificações, sem regra genérica que inclua toda propriedade ou todo “investimento”. Seu FCF, identidade, quantidades e preços existem; eventos dependem da revisão própria.

## TIM e São Martinho: abertura consultada e informação que falta

TIM mantémDFP154688v1, anual31/12/2025 individual. FCO R$13.440.069.000; CAPEX identificado R$4.541.495.000. A conta6.02.04 “Outros”, +35095MIL, aparece sem composição na anual, [6-K10/02/2026](https://www.sec.gov/Archives/edgar/data/1826168/000129281426000307/timbfs4q25_6k.htm) e [20-F2025](https://www.sec.gov/Archives/edgar/data/1826168/000129281426001915/timbform20f_2025.htm). A marcaçãoXBRL `OtherInvestmentActivities` também não abre o conteúdo. Falta separar a natureza e os fluxos brutos da linha para afastar compensação com pagamentos operacionais. Não se exclui pelo sinal positivo nem pelo nome genérico.

São Martinho mantémDFP157941v1, anual01/04/2025–31/03/2026; FCO R$3.224.879.000, CAPEX identificado R$1.106.204.000. A [anual completa oficial](https://www.rad.cvm.gov.br/ENET/frmDownloadDocumento.aspx?Tela=ext&descTipo=IPE&CodigoInstituicao=1&numProtocolo=1526656&numSequencia=1051362&numVersao=1), notas7/11, abre plantio e tratos: a conta6.02.03 de−1411892MIL não é reconciliada pelas adições patrimoniais ajustadas1438548MIL, diferença26656MIL. Os encargos capitalizados51187MIL não são uma ponte de caixa. Falta reconciliação caixa/competência e segregação de bioativo corrente/plantas portadoras. A conta6.02.09 NovaEgito de−175966MIL é aberta patrimonialmente em67864MIL bioativo corrente +94655MIL plantas portadoras +13447MIL intangível; falta a conciliação da parcela corrente e do caixa com as outras rubricas. Direito de uso155061MIL é adicional sem caixa e não é somado ao desembolso. A devolução de capital559MIL já resolvida no baseline foi preservada.

Fontes do emissor, notas, páginas renderizadas e hashes de TIM/SMTO encontram-se em `../../etapa7/research/RESEARCH.md` e respectivos manifestos. A releitura nesta etapa não encontrou nova abertura que eliminasse esses resíduos. Nenhum review numérico foi fabricado para essas duas companhias.

## Conciliação auxiliar de ações emitidas

`issued_note_findings.json` registra notas de capital, DMPL completas e rollforwards de tesouraria de Ânima, Vivara, Fleury e RedeD’Or, com fonteCVM própria/hash/página. Notas de subsidiárias não foram confundidas com capital da controladora; capital monetário e quantidade de ações permanecem campos distintos. A documentação explicita quando inexiste frase literal de invariância e quando a conclusão depende do conjunto nota+DMPL+movimentação mensal própria. Não se estende a conclusão anual até novembro2026.

## Verificação

O registroRED `tests_red.txt` preserva13 falhas das descrições não reconhecidas antes da correção. `tests_green.txt`/`tests_green.json` registram61 testes aprovados, sem falhas/erros, abrangendo classificações explícitas, misturas, nulos, zeros e regras anteriores. O teste documentalALLOS reproduz os valores reais e rejeita versão/valor divergentes. `semantic_prior_valid_changes.json` está vazio, comprovando ausência de alteração dos478 FCFs válidos no replay. A execução integrada dos dois cenários e o navegador pertencem à validação principal da etapa8.
'''
(OUT/'RESEARCH.md').write_text(report,encoding='utf-8')
print(json.dumps({'findings':len(facts),'replay_gains':len(gains)},ensure_ascii=True))
