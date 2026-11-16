"""Registra identidades oficiais pontuais para a fila contábil, sem retroagir."""
from pathlib import Path
import argparse,json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import read_json,write_json,digest,now,latest_run
from fcf.pipeline import execution_lock
from fcf.official_identity import b3_snapshot_assets


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--label',default='initial');parser.add_argument('--manifest',default='manifest.json');args=parser.parse_args()
    out=ROOT/'docs/evidencias/etapa8/identity';run=latest_run('current')
    report_path=out/('registered.json' if args.label=='initial' else f'registered_{args.label}.json')
    if report_path.exists():raise ValueError('Registro anterior preservado; use outro label.')
    matrix=read_json(ROOT/'data/runs'/run['id']/'requirements_matrix.json')
    pending={r['cnpj'] for r in matrix['rows'] if r['requirements']['fcf'] and not r['requirements']['identity']}
    docs={c['cnpj']:c['document'] for c in run['companies']};accepted=[];diagnostics=[]
    legend={'source':'https://sistemaswebb3-listados.b3.com.br/listedCompaniesPage/main/21610/B3SA/corporate-actions?language=pt-BR',
        'accessed_at':now(),'representation':'Paráfrase da explicação oficial B3 consultada na web, não download do HTML/PDF original.',
        'interpretation':'Espécie e classe constam nas posições10 e11 doISIN:OR=ordinária,PR=preferencial,PA=preferencialA. Não se infere classe pelo sufixo do ticker.'}
    write_json(out/'b3_isin_legend_reference.json',legend)
    for source in read_json(out/args.manifest):
        path=out/source['file'];assert digest(path)==source['sha256']
        payload=read_json(path);company=payload.get('cnpj')
        if company not in pending:
            diagnostics.append({'file':source['file'],'action':'not_applied','reason':'outside_documented_identity_queue','response_cnpj':company});continue
        doc=docs[company]
        # Uma espécie documental conflitante exige revisão explícita própria.
        bundle=read_json(ROOT/'data/market/bundle.json')
        if any(a.get('identity_conflict') for a in bundle['assets'] if a['cnpj']==company):
            diagnostics.append({'file':source['file'],'action':'not_applied','reason':'existing_class_conflict_requires_documented_resolution','response_cnpj':company});continue
        rows=b3_snapshot_assets(payload,{'cnpj':company,'cvm':doc['CD_CVM']},source['url'],source['sha256'],source['collected_at'],legend['source'])
        accepted.extend(rows)
        diagnostics.append({'file':source['file'],'action':'verified_snapshot','cnpj':company,'tickers':[r['ticker'] for r in rows],
                            'valid_from':rows[0]['valid_from'] if rows else None,'valid_to':rows[0]['valid_to'] if rows else None})
    # A eficácia anterior só é registrada quando expressa no comunicado oficial.
    notice=read_json(out/'wdc_ticker_cvm_manifest.json',{})
    if notice:
        assert digest(ROOT/notice['file'])==notice['sha256']
        review=read_json(out/'wdc_explicit_period_review.json')
        base=next(r for r in accepted if r['cnpj']==review['cnpj'] and r['ticker']==review['new_ticker'])
        accepted.append(dict(base,valid_from=review['effective_date'],valid_to=min(base['valid_to'],review['scope_to']),source=review['source'],
            identity_sha256=review['sha256'],identity_period_basis='explicit_effective_period',
            source_reference=review['disclosure_date'],source_document_id=review['source_document_id'],location=review['location'],
            note=review['reason']))
    else:review=None
    with execution_lock():
        path=ROOT/'data/market/bundle.json';bundle=read_json(path);write_json(out/f'bundle_before_identity_registration_{args.label}.json',bundle)
        old=len(bundle['assets']);bundle['assets']=list({json.dumps(a,sort_keys=True,ensure_ascii=False):a for a in bundle['assets']+accepted}.values())
        if review:
            bundle['identity_period_reviews']=list({json.dumps(a,sort_keys=True,ensure_ascii=False):a for a in bundle.get('identity_period_reviews',[])+[review]}.values())
        write_json(path,bundle)
        report={'registered_at':now(),'input_run':run['id'],'queued_cnpjs':sorted(pending),'assets_added':len(bundle['assets'])-old,
            'accepted':accepted,'diagnostics':diagnostics,'policy':'Snapshot atual não retroage; datas de capital não são derivadas do cadastro. Fontes de outroCNPJ ficam preservadas sem aplicação.'}
        write_json(report_path,report)
    print(json.dumps({'assets_added':report['assets_added'],'diagnostics':diagnostics},ensure_ascii=True))


if __name__=='__main__':main()
