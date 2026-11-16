"""Extrai registros CVM originais para conferir memórias sem depender da rede."""
from pathlib import Path
import csv
import io
import json
import re
import sys
import zipfile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import latest_run,write_json,digest


def main():
    run=latest_run('current');out=ROOT/'docs/evidencias/etapa6/external_inputs';out.mkdir(exist_ok=True)
    companies=[c for c in run['companies'] if c['market']['market_cap'] is not None or c['cnpj'] in {'09295063000197','92665611000177'}]
    groups={}
    for c in companies:
        year=c['document']['archive'][-8:-4]
        for member,role in [(f"dfp_cia_aberta_{c['statement']}_{year}.csv",'dfc'),(f'dfp_cia_aberta_composicao_capital_{year}.csv','capital')]:
            groups.setdefault((c['document']['archive'],member,role),[]).append(c)
    manifest=[]
    for (archive_name,member,role),selected in groups.items():
        lookup={(c['cnpj'],c['document']['DT_REFER'],str(c['document']['VERSAO'])):c for c in selected};records={c['cnpj']:[] for c in selected}
        with zipfile.ZipFile(ROOT/'data/raw'/archive_name) as z:
            with z.open(member) as raw:
                reader=csv.DictReader(io.TextIOWrapper(raw,encoding='latin-1'),delimiter=';');fields=reader.fieldnames
                for row in reader:
                    key=(re.sub(r'\D','',row['CNPJ_CIA']),row['DT_REFER'],row['VERSAO'])
                    if key in lookup:records[key[0]].append(row)
        for c in selected:
            d=c['document'];rows=records[c['cnpj']];assert rows,(c['name'],member)
            path=out/f"{c['cnpj']}_{d['ID_DOC']}_{role}.csv"
            with path.open('w',encoding='utf-8-sig',newline='') as stream:
                writer=csv.DictWriter(stream,fieldnames=fields,delimiter=';');writer.writeheader();writer.writerows(rows)
            manifest.append({'run_id':run['id'],'cnpj':c['cnpj'],'name':c['name'],'document_id':d['ID_DOC'],'reference':d['DT_REFER'],
                'version':d['VERSAO'],'statement':c['statement'],'archive':archive_name,'archive_sha256':digest(ROOT/'data/raw'/archive_name),
                'source_url':'https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/'+archive_name,
                'member':member,'export':path.name,'sha256':digest(path),'rows':len(rows),'treatment':'Registros originais completos, incluindo colunas ÚLTIMO/PENÚLTIMO; sem normalização financeira.'})
    write_json(out/'manifest.json',manifest)
    print(json.dumps({'companies':len(companies),'exports':len(manifest),'source_run':run['id']}))


if __name__=='__main__':main()
