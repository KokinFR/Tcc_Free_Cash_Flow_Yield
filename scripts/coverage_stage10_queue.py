"""Fila deduplicada por CNPJ, com os cenários e lacunas preservados."""
from pathlib import Path
from collections import defaultdict
import json,csv,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import latest_run,write_json,now


def build(label='current'):
    grouped=defaultdict(list);runs={}
    for s in ['current','latest']:
        run=latest_run(s);runs[s]=run['id']
        audit=json.loads((ROOT/'data/runs'/run['id']/'requirements_matrix.json').read_text(encoding='utf-8'))
        for r in audit['rows']:
            if r['yield_percent'] is not None:continue
            if not r['requirements']['fcf'] and not r['market_cap'] and r['trading_status']!='equity_identified':continue
            flags=r['requirements'];quartet=all(flags[k] for k in ['fcf','identity','quantities','prices'])
            priority=0 if quartet else 1 if flags['fcf'] and flags['identity'] else 2 if r['market_cap'] is not None else 3
            needed=r['missing_evidence']
            next_action=('Comprovar emitidas e tesouraria por classe no intervalo efetivo, ou obter posição documental do próprio pregão.' if quartet else
                         'Extrair posição oficial com identidade, unidade, classe, emitidas, tesouraria e data; conciliar conflitos e depois preços/intervalo.' if flags['fcf'] and flags['identity'] and not flags['quantities'] else
                         'Consultar preço de todas as classes e diagnosticar fonte/câmbio/ajustes, preservando quantidades históricas.' if flags['fcf'] and flags['identity'] and not flags['prices'] else
                         'Abrir a rubrica anual pendente nas notas/DFC, separando desembolso operacional dos fluxos societários/financeiros.' if r['market_cap'] is not None else
                         'Resolver a causa principal documentada antes dos requisitos dependentes.')
            grouped[r['cnpj']].append({'scenario':s,'run_id':run['id'],'priority':priority,'document':r['document'],
                'requirements':flags,'annual_period':r['annual_period'],'fcf':r['fcf'],'market_cap':r['market_cap'],
                'classes':r['classes'],'intervals':r['events']['class_intervals'],'pending':r['issues'],
                'available_evidence':r.get('source_research',[]),'missing_information':needed,'next_action':next_action})
    rows=[]
    for company,cases in grouped.items():
        rows.append({'cnpj':company,'priority':min(c['priority'] for c in cases),'scenarios':[c['scenario'] for c in cases],
                     'cases':cases})
    rows.sort(key=lambda r:(r['priority'],r['cnpj']))
    out=ROOT/'docs/evidencias/etapa10';write_json(out/f'queue_{label}.json',{'created_at':now(),'runs':runs,'unique_companies':len(rows),'rows':rows})
    with (out/f'queue_{label}.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        w=csv.DictWriter(stream,fieldnames=['cnpj','priority','scenarios','cases'],delimiter=';');w.writeheader()
        for r in rows:w.writerow({k:json.dumps(v,ensure_ascii=False,allow_nan=False) if isinstance(v,(dict,list)) else v for k,v in r.items()})
    return {'runs':runs,'companies':len(rows),'quartet_unique_companies':sum(r['priority']==0 for r in rows)}


if __name__=='__main__':print(json.dumps(build(sys.argv[1] if len(sys.argv)>1 else 'current')))
