"""Registro idempotente de propostas documentais verificadas, sem apagar fatos."""
from pathlib import Path
import argparse,json,sys,hashlib,copy,zipfile,gzip
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import read_json,write_json,digest,latest_run,now
from fcf.capital import merge_capital_positions,select_capital_positions,quantity,economic_capital_fact,reject_withdrawn_capital
from fcf.pipeline import execution_lock
from fcf.reviews import review_matches,validate_account_review
from fcf.collection import read_csv_member
from fcf.selection import match_document
from fcf.normalization import text


def validate_review_proposals(data,companies,base):
    """Valida cada revisão e sua própria fonte antes de qualquer escrita ativa."""
    if not isinstance(data,list):raise ValueError('Revisões devem ser uma lista')
    cache={};checked=[]
    for review in data:
        company=companies[review['cnpj']];doc=company['document'];statement=company['statement']
        if not review_matches(review,doc,statement):raise ValueError('Revisão de outro documento/escopo selecionado')
        key=(doc['archive'],statement)
        if key not in cache:
            year=doc['archive'][-8:-4]
            with zipfile.ZipFile(ROOT/'data/raw'/doc['archive']) as z:
                cache[key]=read_csv_member(z,f'dfp_cia_aberta_{statement}_{year}.csv')
        frame=match_document(cache[key],doc)
        current=frame[frame.ORDEM_EXERC.map(text).eq('ULTIMO')]
        own_checked=source_files(review,base)
        if not own_checked:raise ValueError('Revisão sem fonte física própria')
        source_hashes={s['sha256'] for s in own_checked}
        for code,override in review['accounts'].items():
            rows=current[current.CD_CONTA.eq(code)]
            if len(rows)!=1 or not validate_account_review(override,rows.iloc[0].to_dict(),review):
                raise ValueError('Revisão não corresponde à rubrica-fonte: '+review['cnpj']+' '+code)
            if override.get('source_sha256') not in source_hashes:
                raise ValueError('Hash primário da rubrica não está nas fontes físicas da própria revisão')
            if override.get('decision')=='components':
                point=Path(override['source_file']);point=point if point.is_absolute() else ROOT/point
                if not point.is_file() or digest(point)!=override['source_sha256']:
                    raise ValueError('Fonte física da abertura ausente ou alterada')
        checked.extend(own_checked)
    return checked


def same_review_financial_facts(before,after):
    protected=['decision','description','raw_value','scale','currency','sign','policy',
               'source_outflow_sign','binding','source_document','components','documentary_conflict','counterevidence',
               'source_sha256','source_pdf_sha256']
    return all(before.get(k)==after.get(k) for k in protected)


def source_files(obj,base):
    checked=[]
    if isinstance(obj,dict):
        for name,sha_key in [('file','sha256'),('path','sha256'),('pdf_path','pdf_sha256'),('pdf_file','pdf_sha256'),('package_path','package_sha256'),('snapshot','snapshot_sha256')]:
            if obj.get(name) and obj.get(sha_key):
                value=Path(obj[name]);candidates=[value] if value.is_absolute() else [ROOT/value,base/value]
                p=next((p for p in candidates if p.is_file()),None)
                if p is None:raise ValueError('Fonte local ausente: '+str(value))
                physical=digest(p)
                logical=hashlib.sha256(gzip.decompress(p.read_bytes())).hexdigest() if name=='snapshot' and p.suffix=='.gz' else physical
                if logical!=obj[sha_key]:raise ValueError('SHA divergente: '+str(p))
                entry={'file':p.resolve().relative_to(ROOT.resolve()).as_posix(),'sha256':physical}
                if name=='snapshot' and p.suffix=='.gz':
                    entry.update(payload_sha256=logical,hash_basis='physical_bytes_with_decompressed_payload_verified')
                checked.append(entry)
        if isinstance(obj.get('validation_report'),str):
            report=Path(obj['validation_report']);report=report if report.is_absolute() else ROOT/report
            checked.extend(source_files(read_json(report),report.parent))
        for value in obj.values():
            if isinstance(value,(dict,list)):checked.extend(source_files(value,base))
    elif isinstance(obj,list):
        for value in obj:checked.extend(source_files(value,base))
    return checked


def unique(rows):
    return list({json.dumps(r,sort_keys=True,ensure_ascii=False):r for r in rows}.values())


def conflict_fingerprint(conflict):
    raw=json.dumps(conflict,sort_keys=True,ensure_ascii=False,allow_nan=False)
    return hashlib.sha256(raw.encode('utf-8')).hexdigest()


def validate_conflict_resolution(event,conflicts):
    """Conflito prévio requer revisão física vinculada, não texto livre."""
    if not conflicts:return []
    resolution=event.get('conflict_resolution')
    if not isinstance(resolution,dict) or not resolution.get('review_file') or not resolution.get('review_sha256'):
        raise ValueError('Conflito documental prévio requer revisão documental verificável: '+event['cnpj'])
    path=Path(resolution['review_file']);path=path if path.is_absolute() else ROOT/path
    if not path.is_file() or digest(path)!=resolution['review_sha256']:
        raise ValueError('Revisão de conflito ausente ou com SHA divergente: '+event['cnpj'])
    review=read_json(path)
    if (not isinstance(review,dict) or review.get('status')!='verified'
            or review.get('review_kind')!='documentary_conflict_resolution'
            or not review.get('reason') or not review.get('supporting_sources')):
        raise ValueError('Revisão de conflito sem conclusão documental e fontes: '+event['cnpj'])
    fields=['cnpj','document_id','reference','version','class_id','from_date','to_date']
    if any(str(review.get(k,''))!=str(event.get(k,'')) for k in fields):
        raise ValueError('Revisão de conflito de outro emissor/documento/classe/intervalo: '+event['cnpj'])
    required={conflict_fingerprint(c) for c in conflicts}
    if not required<=set(review.get('resolved_conflict_sha256',[])):
        raise ValueError('Revisão não identifica todos os conflitos documentais prévios: '+event['cnpj'])
    checked=source_files(review['supporting_sources'],path.parent)
    if not checked:raise ValueError('Revisão de conflito sem fonte física verificável: '+event['cnpj'])
    return checked+[{'file':path.resolve().relative_to(ROOT.resolve()).as_posix(),'sha256':digest(path)}]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for flag in ['capital','events','reviews']:parser.add_argument('--'+flag,type=Path,action='append',default=[])
    parser.add_argument('--update-metadata',action='store_true',help='Corrige localizadores de provas com os mesmos fatos e hashes, preservando histórico.')
    parser.add_argument('--label',required=True);args=parser.parse_args()
    paths=args.capital+args.events+args.reviews;verified=[]
    for p in paths:
        checked=source_files(read_json(p),p.parent)
        if not checked:raise ValueError('Proposta sem fonte física verificável: '+str(p))
        verified.extend(checked)
    companies={c['cnpj']:c for c in latest_run('current')['companies']}
    docs={key:c['document'] for key,c in companies.items()}
    for path in args.reviews:
        verified.extend(validate_review_proposals(read_json(path),companies,path.parent))
    def bound(r):
        d=docs[r['cnpj']]
        if (str(r['document_id']),r['reference'],str(r['version']))!=(d['ID_DOC'],d['DT_REFER'],d['VERSAO']):
            raise ValueError('Proposta vinculada a outro documento anual: '+r['cnpj'])
    with execution_lock():
        path=ROOT/'data/market/bundle.json';bundle=read_json(path);before=digest(path)
        before_capital=len(bundle.get('capital',[]));before_events=len(bundle.get('events',[]))
        capital=[];events=[];reviews=[]
        for p in args.capital:
            data=read_json(p)
            rows=data.get('capital',[]) if isinstance(data,dict) else [r for item in data for r in (item.get('capital',[]) if 'capital' in item else [item])]
            for r in rows:bound(r)
            capital.extend(rows)
        # Valida antes de gravar snapshot ou bundle: repetir um lote antigo
        # não pode reintroduzir contagens refutadas, mesmo com novo ZIP/PDF.
        reject_withdrawn_capital(capital,bundle)
        write_json(ROOT/'docs/evidencias/etapa10'/f'bundle_before_{args.label}.json',bundle)
        bundle['capital']=merge_capital_positions(bundle.get('capital',[]),capital)
        for p in args.events:
            data=read_json(p);rows=data.get('events',[]) if isinstance(data,dict) else data
            for r in rows:
                bound(r)
                assert r.get('status')=='verified' and r.get('source') and r.get('location') and r.get('reason')
                if r.get('evidence_kind')=='capital_invariance':assert {'issued','treasury'}<=set(r.get('quantities',[]))
                conflicts=[x for x in bundle.get('capital_event_research',[]) if x.get('cnpj')==r['cnpj'] and x.get('document_id')==r['document_id'] and x.get('scenario')=='current' and x.get('status')=='conflict']
                verified.extend(validate_conflict_resolution(r,conflicts))
                if r.get('expected_position'):
                    expected=r['expected_position'];point=expected.get('position_date') or r['reference']
                    positions,_,conflicts=select_capital_positions(bundle['capital'],docs[r['cnpj']],point,{r['class_id']:{point}})
                    candidates=[p for p in positions if p['class_id']==r['class_id'] and (p.get('position_date') or p['reference'])==point]
                    if conflicts or len(candidates)!=1 or any(quantity(candidates[0].get(k))!=quantity(expected.get(k)) for k in ['issued','treasury']):
                        raise ValueError('Prova temporal não reconcilia a posição esperada: '+r['cnpj']+' '+r['class_id'])
            events.extend(rows)
        if args.update_metadata:
            fields=['cnpj','cvm','document_id','reference','version','class_id','ticker','from_date','to_date',
                    'status','evidence_kind','quantities','source','source_sha256','expected_position']
            def proof_key(r):return json.dumps({k:r.get(k) for k in fields},sort_keys=True,ensure_ascii=False)
            current=list(bundle.get('events',[]))
            for event in events:
                matches=[r for r in current if proof_key(r)==proof_key(event)]
                if matches:
                    for old in matches:
                        if old!=event:bundle.setdefault('event_metadata_history',[]).append({'previous':old,'replacement':event,'registered_at':now(),'reason':'Correção de localizadores/metadata, mesmos escopo, quantidades, fontes e hashes.'})
                    current=[r for r in current if proof_key(r)!=proof_key(event)]
                current.append(event)
            bundle['events']=unique(current)
        else:bundle['events']=unique(bundle.get('events',[])+events)
        review_path=ROOT/'config/accounting_reviews.json';prior=read_json(review_path,[])
        prior_before=copy.deepcopy(prior)
        for p in args.reviews:
            for row in read_json(p):
                bound(row)
                same=[r for r in prior if all(r.get(k)==row.get(k) for k in ['cnpj','document_id','reference','version','statement'])]
                if same:
                    if len(same)!=1:raise ValueError('Revisão contábil anterior ambígua: '+row['cnpj'])
                    for code,value in row['accounts'].items():
                        if code in same[0]['accounts'] and same[0]['accounts'][code]!=value:
                            old=same[0]['accounts'][code]
                            if not args.update_metadata or not same_review_financial_facts(old,value):
                                raise ValueError('Revisão conflitante: '+code)
                            history={'registered_at':now(),'cnpj':row['cnpj'],'document_id':row['document_id'],
                                     'code':code,'previous':old,'replacement':value,'financial_facts_unchanged':True}
                            history_path=ROOT/'docs/evidencias/etapa10'/f'review_metadata_{args.label}_{row["cnpj"]}_{code}.json'
                            if history_path.exists():raise ValueError('Histórico já existe; use outro label')
                            write_json(history_path,history)
                        same[0]['accounts'][code]=value
                else:prior.append(row)
                reviews.append(row)
        # Todas as propostas, vínculos e conflitos foram validados em memória.
        # Nenhum arquivo ativo é gravado antes de concluir esta fase.
        if args.reviews:
            write_json(ROOT/'docs/evidencias/etapa10'/f'accounting_reviews_before_{args.label}.json',prior_before)
        write_json(path,bundle)
        if args.reviews:
            write_json(review_path,prior)
        result={'registered_at':now(),'label':args.label,'proposal_files':[str(p) for p in paths],
                'source_files_verified':unique(verified),'capital_proposed':len(capital),'events_proposed':len(events),
                'capital_added':len(bundle['capital'])-before_capital,'events_added':len(bundle['events'])-before_events,
                'accounting_reviews':len(reviews),'bundle_before_sha256':before,'bundle_after_sha256':digest(path),
                'capital_positions_after':len(bundle['capital']),'events_after':len(bundle['events'])}
        write_json(ROOT/'docs/evidencias/etapa10'/f'registered_{args.label}.json',result)
    print(json.dumps(result,ensure_ascii=True)[:2500])


if __name__=='__main__':main()
