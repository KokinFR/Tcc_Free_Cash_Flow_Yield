"""Valida posições ITR do cenário recente, sem transportar até o pregão."""
from pathlib import Path
import sys,json,argparse
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import read_json,write_json,latest_run
from fcf.capital import collect_document_capital
OUT=ROOT/'docs/evidencias/etapa8/capital'
parser=argparse.ArgumentParser();parser.add_argument('--inputs',default='latest_itr_inputs.json');parser.add_argument('--label',default='latest_itr');args=parser.parse_args()
bundle=read_json(ROOT/'data/market/bundle.json');sources=read_json(OUT/args.inputs)
documents=[c['document'] for c in latest_run('current')['companies']]
target=OUT/f'{args.label}_reprocessed'
report=collect_document_capital(target,sources,documents,bundle)
write_json(OUT/f'{args.label}_report.json',report)
ids={r['expected']['document_id'] for r in report['processed']}
generated=[r for r in read_json(target/'bundle.json')['capital'] if r.get('capital_document_id') in ids
           and r.get('capital_document_type')=='ITR' and r.get('unit_evidence',{}).get('method') in
           {'native_cvm_xml_pdf_units','official_primary_pdf_units'}]
def physical(r):
    return(r['cnpj'],r['document_id'],r['class_id'],r.get('position_date'),
           r.get('unit_evidence',{}).get('provenance',{}).get('package_sha256')or
           r.get('unit_evidence',{}).get('provenance',{}).get('pdf_sha256'))
existing={physical(r) for r in bundle.get('capital',[])};new=[r for r in generated if physical(r) not in existing]
write_json(OUT/f'{args.label}_proposals.json',{'capital':new,'all_extracted':generated,'numerator_changed':False,
    'temporal_transport_proven':False,'validation_report':f'docs/evidencias/etapa8/capital/{args.label}_report.json'})
print(json.dumps({'sources':len(sources),'processed':len(report['processed']),'diagnostics':len(report['diagnostics']),
                  'new_primary_positions':len(new)}))
