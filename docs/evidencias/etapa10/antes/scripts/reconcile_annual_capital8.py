"""Valida em lote os pacotes anuais coletados, com saída/propostas isoladas."""
from pathlib import Path
import json,sys,argparse
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import read_json,write_json,latest_run
from fcf.capital import collect_document_capital
OUT=ROOT/'docs/evidencias/etapa8/capital'


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--label',default='annual_all');parser.add_argument('--inputs');args=parser.parse_args()
    if args.inputs:sources=read_json(OUT/args.inputs)
    else:
        records=[read_json(p) for p in sorted((OUT/'annual').glob('meta*.json'))]
        sources=[{k:r[k] for k in ['path','source','sha256','expected']} for r in records if r.get('status')=='package_obtained']
    bundle=read_json(ROOT/'data/market/bundle.json');documents=[c['document'] for c in latest_run('current')['companies']]
    # O extrator padrão preserva a ordem visual do cabeçalho da tabela.
    # PDFium pode serializar a data depois de "Último Exercício Social" e o
    # cabeçalho ao fim da página; não se deve alterar a validação por isso.
    target=OUT/args.label;report=collect_document_capital(target,sources,documents,bundle)
    write_json(OUT/f'{args.label}_report.json',report)
    processed={p['expected']['document_id'] for p in report['processed']};result=read_json(target/'bundle.json')
    generated=[r for r in result['capital'] if r.get('capital_document_id') in processed and r.get('capital_document_type')=='DFP'
               and r.get('unit_evidence',{}).get('method')=='native_cvm_xml_pdf_units']
    # Não reapresenta a mesma prova física só porque outro extrator gerou texto.
    def physical(r):
        p=(r.get('unit_evidence')or{}).get('provenance',{})
        return (r['cnpj'],r['document_id'],r['class_id'],r.get('position_date'),p.get('package_sha256'))
    existing={physical(r) for r in bundle['capital']}
    new=[r for r in generated if physical(r) not in existing]
    write_json(OUT/f'{args.label}_proposals.json',{'capital':new,'all_extracted':generated,
        'validation_report':f'docs/evidencias/etapa8/capital/{args.label}_report.json',
        'temporal_transport_proven':False,'numerator_changed':False})
    print(json.dumps({'sources':len(sources),'processed':len(report['processed']),'diagnostics':len(report['diagnostics']),
                      'class_positions_generated':report['class_positions_generated'],'new_primary_facts':len(new)},ensure_ascii=True))


if __name__=='__main__':main()
