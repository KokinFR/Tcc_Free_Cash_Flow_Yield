"""Confere transcrição visual da DFC primária com as linhas CVM selecionadas.

Os valores abaixo são transcrições documentais localizadas nas páginas, não
resultados extraídos do replay. O script impede aceitar uma coluna divergente;
a justificativa econômica e a leitura visual são preservadas separadamente.
"""
from pathlib import Path
from datetime import datetime,timezone
from decimal import Decimal
import hashlib,json
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/evidencias/etapa9/accounting'
def load(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    sources=load(OUT/'new_sources.json')
    source=lambda c:next(s for s in sources if s['cnpj']==c and s.get('pdf_members'))
    checks=[
        {'cnpj':'28127603000178','document_id':'158790','version':'2','reference':'2025-12-31',
         'statement':'DFC_MI_con','framework':'IFRS consolidado, nota 2(a), físico 127, mesmo pacote nativo da DFP',
         'currency':'REAL','scale':'MIL','period_start':'2025-01-01','period_end':'2025-12-31',
         'structured_pages':[17,22,23],'primary_pages':[121,125,126,127,138,139,140,174],
         'source_file':source('28127603000178')['pdf_members'][0]['file'],
         'source_sha256':source('28127603000178')['pdf_members'][0]['sha256'],
         'url':source('28127603000178')['url'],
         'primary_visual_values_mil':{'6.01':'-87486','6.02':'2041299','6.02.07':'-101994','6.02.09':'-102776',
                                      '6.02.11':'-50151','6.02.12':'-2712','6.03':'-235778',
                                      '6.05.01':'4394363','6.05.02':'6112398'},
         'independent_scope_controls':{'total_assets_mil':'39684811','ppe_and_rou_net_mil':'219409',
                                       'intangible_net_mil':'404959','annual_profit_mil':'339919'},
         'scope_reason':'A DFC estruturada consolidada física 22/23 é a mesma DFC anual IFRS física 125/126: coincidem FCO, blocos e cada componente de caixa usado, além dos saldos inicial/final. O balanço estruturado físico 17 e o IFRS físico 121 coincidem em ativo total e nos grupos PPE/ROU/intangível. Não se transportou FCO da demonstração individual BRGAAP.',
         'economic_reason':'PPE de uso próprio e intangível têm aquisições e baixas separadas na DFC, sem somar receitas de alienação. Nota 15 separa bens próprios de ROU; nota 3(h.1) é arrendatário, enquanto 3(h.2) leva operações do arrendador à carteira financeira. As cinco rubricas financeiras revistas aparecem nominalmente como ativos financeiros na mesma DFC anual.',
         'cash_capex_components_mil':['101994','102776'],
         'not_used_as_cash_adjustment':'O saldo de direito de uso no balanço estruturado 130.619 difere da coluna da nota 15, 130.618 MIL; as aquisições patrimoniais da nota também não são o pagamento da DFC. Nenhuma dessas diferenças é usada para ajustar FCO ou CAPEX. Os componentes de caixa selecionados coincidem exatamente entre a DFC estruturada e a DFC completa.'},
        {'cnpj':'51466860000156','document_id':'157941','version':'1','reference':'2026-03-31',
         'statement':'DFC_MI_con','framework':'CPC/BRGAAP e IFRS Accounting Standards, nota 2.1, físico 17',
         'currency':'REAL','scale':'MIL','period_start':'2025-04-01','period_end':'2026-03-31',
         'primary_pages':[9,13,16,17,28,30,40,42,44],
         'source_file':'docs/evidencias/etapa7/research/saomartinho_financial_4t26.pdf',
         'source_sha256':sha(ROOT/'docs/evidencias/etapa7/research/saomartinho_financial_4t26.pdf'),
         'url':'https://ri.saomartinho.com.br/Download.aspx?Arquivo=paPTq6vp7Lk6GQe4qrmPbA==',
         'primary_visual_values_mil':{'6.01':'3224879','6.02':'-4215626','6.02.02':'-1106204',
                                      '6.02.03':'-1411892','6.02.09':'-175966','6.03':'200964','6.03.01':'-696232'},
         'rejected_other_columns':{'controller_2026_fco_mil':'3037568','controller_2026_ppe_intangible_cash_mil':'-1065082',
                                   'consolidated_2025_fco_mil':'2689537'},
         'scope_reason':'Na DFC física 13 foram lidas exclusivamente as colunas Consolidado/2026; o FCO impresso é 3.224.879 MIL, diferente da controladora e do comparativo. A nota 2.1 apresenta a base das demonstrações individuais e consolidadas; moeda e unidade estão no cabeçalho. O período é a safra anual abril de 2025 a março de 2026.',
         'economic_reason':'A nota 7 associa os pagamentos de tratos à produtividade/vida útil da lavoura imobilizada. A DFC separa esses pagamentos, PPE/intangível e aquisição Nova Egito. A cana em pé adquirida da Nova Egito é bioativo circulante no balanço/nota 7, distinto das plantas portadoras na nota 11 e dos direitos contratuais da nota 12. Direito de uso e passivo sem caixa são separados na nota 13.',
         'cash_capex_components_mil':['1106204','1411892','94655','13447'],
         'cash_amount_outside_long_lived_capex_mil':'67864',
         'not_used_as_cash_adjustment':'Adições e transferências patrimoniais, diferença caixa/competência e os 155.061 MIL de novos contratos IFRS16 não substituem nem acrescem aos pagamentos da DFC.'},
        {'cnpj':'11669021000110','document_id':'134554','version':'1','reference':'2023-12-31',
         'statement':'DFC_MI_con','framework':'IFRS e BRGAAP/CPC, nota 2.1, físico 54, mesmo pacote nativo da DFP',
         'currency':'REAL','scale':'MIL','period_start':'2023-01-01','period_end':'2023-12-31',
         'structured_pages':[21,22,23],'primary_pages':[50,53,54,85,86,87,111,112],
         'source_file':source('11669021000110')['pdf_members'][0]['file'],
         'source_sha256':source('11669021000110')['pdf_members'][0]['sha256'],
         'url':source('11669021000110')['url'],
         'primary_visual_values_mil':{'6.01':'476628','6.02':'-571274','6.02.02':'-1332577',
                                      '6.02.04':'0','6.02.06':'-87748','6.02.09':'-51817'},
         'rejected_other_columns':{'controller_2023_fco_mil':'-20135','consolidated_2022_fco_mil':'1450365'},
         'scope_reason':'A DFC completa física 50 tem colunas Controladora e Consolidado para 2023/2022; FCO 476.628 MIL e os pagamentos são da coluna Consolidado/2023. O valor da controladora é negativo e não foi usado. A nota 2.1 comprova IFRS/BRGAAP e 2.3 comprova apresentação em reais; o cabeçalho define milhares de reais.',
         'economic_reason':'O pagamento de PPE de 1.332.577 MIL está em linha própria, separado do direito de uso 51.817 MIL remetido à nota 15. Os 87.748 MIL são adiantamentos de caixa por projetos de campos petrolíferos/infraestrutura, cujos objetos são descritos na nota 28; não se usou a participação societária da holding ou um valor contábil de ativos como pagamento.',
         'cash_capex_components_mil':['1332577','87748'],
         'not_used_as_cash_adjustment':'Não se somam parcelas de aquisição futuras ou condicionais, nem depósito da plataforma de janeiro de 2024. Os valores são os pagamentos consolidados de 2023 já declarados na DFC.'}
    ]
    for check in checks:
        fixture=OUT/'annual_inputs'/f'{check["cnpj"]}_{check["document_id"]}_{check["statement"]}.csv'
        frame=pd.read_csv(fixture,sep=';',dtype=str,keep_default_na=False)
        frame=frame[frame.ORDEM_EXERC.eq('ÚLTIMO')]
        assert set(frame.DT_INI_EXERC)=={check['period_start']} and set(frame.DT_FIM_EXERC)=={check['period_end']}
        assert set(frame.ESCALA_MOEDA)=={check['scale']} and set(frame.MOEDA)=={check['currency']}
        assert sha(ROOT/check['source_file'])==check['source_sha256']
        matched=[]
        for code,value in check['primary_visual_values_mil'].items():
            rows=frame[frame.CD_CONTA.eq(code)];assert len(rows)==1
            raw=rows.iloc[0].VL_CONTA
            assert Decimal(raw)==Decimal(value),(check['cnpj'],code,raw,value)
            matched.append({'code':code,'source_visual_mil':value,'cvm_original_raw':raw,'equal':True})
        check.update(csv_file=fixture.relative_to(ROOT).as_posix(),csv_sha256=sha(fixture),
                     exact_matches=matched,passed=True,
                     proposed_capex_mil=str(sum(Decimal(v) for v in check['cash_capex_components_mil'])),
                     proposed_fcf_mil=str(Decimal(check['primary_visual_values_mil']['6.01'])-sum(Decimal(v) for v in check['cash_capex_components_mil'])))
    result={'checked_at':datetime.now(timezone.utc).isoformat(),'kind':'Primary-page visual interpretation plus exact selected-CVM binding; not global certification',
            'passed':True,'companies':checks}
    (OUT/'primary_scope_verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps([{k:c[k] for k in ['cnpj','passed','proposed_capex_mil','proposed_fcf_mil']} for c in checks]))

if __name__=='__main__':main()
