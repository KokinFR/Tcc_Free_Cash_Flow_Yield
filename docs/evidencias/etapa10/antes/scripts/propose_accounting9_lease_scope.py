"""Segundo lote documental de arrendamentos; preserva as propostas do primeiro."""
from propose_accounting9_documented import ROOT,OUT,load,save,proposal,account,primary,companies

def main():
    rows=[]
    enauta='11669021000110';source=primary(enauta,[22,50,85,86,87,111,112]);r=proposal(enauta)
    r['accounts']['6.02.06']=account(enauta,'6.02.06','include',
        'A DFC anual declara 87.748 MIL de caixa adiantado para aquisição de projetos. A nota 28 identifica os objetos físicos/operacionais: participação direta em campos de petróleo Parque das Conchas e aquisição dos campos Uruguá/Tambaú e infraestrutura de escoamento de gás. Não é participação no capital de outra sociedade nem aplicação financeira genérica. O caixa pago é o da DFP; não se inclui preço futuro, aprovação da ANP, parcelas condicionais ou plataforma cujo depósito só ocorreu em janeiro de 2024.',
        source,'PDF físico 22, DFC estruturada; 50, DFC consolidada anual; 111–112, nota 28: adiantamentos e objetos dos contratos de projetos/ativos')
    r['accounts']['6.02.09']=account(enauta,'6.02.09','exclude',
        'A DFC completa vincula a adição de arrendamento de 51.817 MIL exclusivamente à nota 15, Arrendamento – Direito de Uso; separa pagamentos de imobilizado e de intangível nas notas 13/14 e os pagamentos do passivo de arrendamento em financiamento. A nota 15 identifica direito de uso de FPSO, subsea, embarcações e imóvel e sua mensuração com passivo/ajustes contratuais. Mantém-se a política principal sem incorporação do custo de direito de uso, sem descartar um agregado misto de imobilizado próprio por palavra-chave. Não se usa o rollforward patrimonial como se fosse pagamento de caixa.',
        source,'PDF físico 50, linhas da DFC e referências 13/14/15; 85–87, nota 15, direito de uso e passivo, políticas e rollforwards')
    rows.append(r)
    virgo='08769451000108';source=primary(virgo,[21,35,44]);r=proposal(virgo)
    r['accounts']['6.02.03']=account(virgo,'6.02.03','exclude',
        'A nota 3.5 define os contratos como direito de uso de imóveis alugados e a nota 14 identifica a sede e o respectivo passivo de aluguel. A DFC consolidada separa a adição/ apropriação dos contratos de arrendamento dos 15 MIL de imobilizado próprio. A exclusão da medida principal decorre dessa natureza documental de direito de uso, e não de tratar a rubrica como compra de equipamento ou imobilizado próprio.',
        source,'PDF físico 21, DFC consolidada; 35, nota 3.5; 44, nota 14')
    rows.append(r)
    bv='01858774000110';r=proposal(bv)
    source=next(s for s in load(OUT/'additional_sources.json') if s['cnpj']==bv)
    source={k:source[k] for k in ['file','sha256','url']}|{'pages':[1,2]}
    r['source_binding_note']='Publicação anual do próprio emissor no jornal Valor, CNPJ e exercício idênticos; FCO -1.571.848 MIL e as duas rubricas 253.767/-277.859 MIL coincidem com a DFP 90807 v2 selecionada. O endpoint nativo CVM retornou HTML de indisponibilidade, preservado no manifesto. Fonte complementar, sem substituição da DFP.'
    for code in ['6.02.01','6.02.02']:
        r['accounts'][code]=account(bv,code,'exclude',
            'O emissor é arrendador financeiro: a nota 7(c) reconcilia o imobilizado de arrendamento aos contratos de arrendamento financeiro e outros créditos de concessão de crédito; a nota 11 abre a carteira e seu valor presente. Trata-se de originação/realização da carteira financeira sob COSIF, não compra de bem para uso operacional próprio nem passivo de leasing do arrendatário. A DFC anual de 2019 identifica separadamente alienação 253.767 MIL e aquisição 277.859 MIL. Esta prova mantém a exclusão, sem transformar ausência de CAPEX próprio em zero.',
            source,'Publicação física 1: CNPJ, período, DFC e política 3(h)/(j); física 2: notas 7(c) e 11, carteira de crédito/arrendamento financeiro')
    rows.append(r)
    save('lease_scope_account_reviews.json',rows)
    print('proposals',len(rows),'accounts',sum(len(r['accounts']) for r in rows))

if __name__=='__main__':main()
