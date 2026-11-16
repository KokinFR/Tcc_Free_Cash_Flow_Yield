"""Decisão documental do escopo emitido, sem presumir capital diluído futuro."""
from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import read_json,write_json,digest,now
OUT=ROOT/'docs/evidencias/etapa9/capital'

def main():
    proposal=read_json(OUT/'pgmn_price_quantity_proposal.json')
    decision={'reviewed_at':now(),'status':'verified','scope':'issued_and_paid_ordinary_share_market_value',
        'cnpj':'06626253000151','reference':'2025-12-31','quote_date':'2025-12-30',
        'reason':'O denominador principal usa as ações emitidas/integralizadas comprovadas, não capital potencial. O aviso985813v2, físico7, distingue recibos negociáveis e ações cuja negociação/crédito só começa após homologação. O aviso1005931 data essa homologação em24/02/2026. A anual e a evolução de ações comprovam662673160ON existentes; a tesouraria é conciliada pelo próprio. O preço30/12 é EX-JCP/EX-direitos, sem fator de split. Não há outra classe de ação emitida omitida por esta decisão.',
        'limitations':'Não é valor totalmente diluído nem soma de ações e recibos condicionais. Não se atribui valor aos direitos/recibos como se já fossem novas ações; eventual emissão em outro pregão exige nova posição e conciliação.',
        'supporting_sources':proposal['events'][0]['supporting_sources']}
    path=OUT/'pgmn_scope_decision.json'
    if path.exists():raise ValueError('Decisão já preservada')
    write_json(path,decision)
    for event in proposal['events']:
        event['scope_limitation']=decision['limitations']
        event['scope_decision']={'file':path.relative_to(ROOT).as_posix(),'sha256':digest(path)}
    write_json(OUT/'pgmn_price_quantity_accepted.json',proposal)
    print(json.dumps({'status':'verified','proposal':'pgmn_price_quantity_accepted.json'}))

if __name__=='__main__':main()
