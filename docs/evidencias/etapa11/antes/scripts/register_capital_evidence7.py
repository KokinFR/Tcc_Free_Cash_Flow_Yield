"""Registra pontos documentais e conflitos comprovados, sem inventar eventos."""
from pathlib import Path
import json
import sys
from urllib.parse import urlparse,parse_qs

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from fcf.capital import merge_capital_positions,capital_record_id,select_capital_positions
from fcf.collection import read_indices,read_csv_member
from fcf.selection import select_documents,match_document
from fcf.storage import read_json,write_json,digest,now
from fcf.normalization import cnpj
from datetime import datetime
from zoneinfo import ZoneInfo
import zipfile

OUT=ROOT/'docs/evidencias/etapa7/capital'
RESEARCH=ROOT/'docs/evidencias/etapa7/research'


def proposals(documents):
    rows=[];research=[]
    for label in ['tegma','b3']:
        proof=read_json(RESEARCH/f'{label}_capital_proposal.json')
        position=proof['capital_position']
        matched=[d for d in documents if d['CNPJ_CIA']==proof['cnpj'] and str(d['CD_CVM']).zfill(6)==proof['cvm']
                 and d['ID_DOC']==proof['document_id'] and d['DT_REFER']==proof['reference'] and d['VERSAO']==proof['version']]
        assert len(matched)==1,f'{label}: proposta não corresponde à seleção anual'
        annual=matched[0];meta=position['quantity_document']
        assert cnpj(meta['CNPJ_Companhia'])==proof['cnpj'] and str(meta['Codigo_CVM']).zfill(6)==proof['cvm']
        assert meta['Data_Referencia']==proof['reference'] and str(meta['Versao'])==proof['version']
        assert meta['Data_Entrega']==annual['DT_RECEB']
        pdf=RESEARCH/f'{label}_annual_2025.pdf'
        assert digest(pdf)==position['source_sha256']
        with zipfile.ZipFile(ROOT/'data/raw'/annual['archive']) as archive:
            frame=read_csv_member(archive,f"dfp_cia_aberta_composicao_capital_{annual['exercise']}.csv")
        raw=match_document(frame,annual)
        assert len(raw)==1
        expected=proof.get('exact_capital_override',{}).get('raw_values') or position['dfp_raw_values']
        assert {k:v for k,v in raw.iloc[0].to_dict().items() if k.startswith('QT_ACAO_')}==expected
        row={k:proof[k] for k in ['cnpj','cvm','document_id','reference','version']}
        row.update({k:position[k] for k in ['class_id','kind','issued','treasury','precision','source','location','position_date','position_basis']})
        row.update(scale='1',valid_from=position['position_date'],valid_to=position['position_date'],
                   source_sha256=position['source_sha256'],quantity_document=meta,
                   source_reference=meta['Data_Referencia'],capital_document_type='IPE_ANNUAL',
                   capital_document_id=meta['Protocolo_Entrega'],capital_document_version=meta['Versao'],
                   ingestion_mode='documented_stage7_capital',
                   component_sources={'issued':{'source':position['source'],'sha256':position['source_sha256'],'date':position['position_date']},
                                      'treasury':{'source':position['source'],'sha256':position['source_sha256'],'date':position['position_date']}},
                   unit_evidence={'method':'official_annual_exact_share_note','source_document':meta,
                                  'source_path':pdf.relative_to(ROOT).as_posix(),'source_sha256':position['source_sha256'],
                                  'raw_values':expected,'role':'market_capital_position_only','numerator_changed':False})
        if label=='tegma':
            row['reconciliation_reason']=proof['exact_capital_override']['reason']
            row['component_proofs']=proof['component_proofs']
            for item in proof['component_proofs']:
                assert digest(RESEARCH/'tegma_monthly_dec2025_2.pdf')==item['source_sha256']
            status='partial'
            missing=[{'requirement':'events',**gap} for gap in proof['unresolved']]
            reason='Quantidade anual exata corrigida documentalmente; mensal comprova tesouraria, não a invariância de emitidas até o pregão.'
        else:
            row['reconciliation_reason']='Nota anual comprova contagens exatas em unidades e corrobora o CSV; a divergência de uma ação com o informe mensal permanece registrada.'
            conflict=proof['treasury_conflict']
            monthly=RESEARCH/'b3_monthly_dec2025_2.pdf'
            assert digest(monthly)==conflict['monthly_sha256']
            assert int(conflict['monthly_opening'])+int(conflict['purchases'])-int(conflict['transfers_out'])==int(conflict['monthly_treasury'])
            assert int(conflict['monthly_treasury'])-int(position['treasury'])==int(conflict['difference_shares'])
            index=read_json(RESEARCH/'b3_dec2025_ipe_index.json')
            documents_monthly=[m for m in index['rows'] if m['Link_Download']==conflict['monthly_source']]
            assert len(documents_monthly)==1 and cnpj(documents_monthly[0]['CNPJ_Companhia'])==proof['cnpj']
            monthly_meta=documents_monthly[0]
            # O índice IPE identifica o mês por seu primeiro dia. A posição
            # vem do saldo FINAL do formulário Em12/2025, não da entrega nem
            # da data nominal 01/12 do catálogo.
            assert monthly_meta['Data_Referencia'][:7]==proof['reference'][:7]
            monthly_text=(RESEARCH/'b3_monthly_dec2025_2.txt').read_text(encoding='utf-8')
            assert 'Em 12/2025' in monthly_text and 'Saldo Final' in monthly_text
            assert '231.938.709' in monthly_text.split('Saldo Final')[-1]
            monthly_row=dict(row,treasury=conflict['monthly_treasury'],source=conflict['monthly_source'],
                source_sha256=conflict['monthly_sha256'],location=conflict['location'],
                capital_document_type='IPE_OWN_SHARES_MONTHLY',capital_document_id=monthly_meta['Protocolo_Entrega'],
                capital_document_version=monthly_meta['Versao'],quantity_document=monthly_meta,
                source_reference=monthly_meta['Data_Referencia'],position_basis='month_end_closing_balance',
                reconciliation_reason='Fato composto na mesma data: emitidas da nota anual e tesouraria do informe próprio de dezembro. O informe não comprova emitidas. A diferença de uma ação em relação à tesouraria anual não foi resolvida.',
                component_sources={'issued':row['component_sources']['issued'],
                                   'treasury':{'source':conflict['monthly_source'],'sha256':conflict['monthly_sha256'],'date':proof['reference']}},
                unit_evidence={'method':'independent_component_sources_same_date','annual_issued_document':meta,
                               'monthly_treasury_document':monthly_meta,'monthly_source_path':monthly.relative_to(ROOT).as_posix(),
                               'monthly_source_sha256':conflict['monthly_sha256'],'reported_movements':conflict,
                               'position_date_basis':'Saldo final do formulário Em12/2025: fechamento do mês em31/12; data de referência nominal IPE01/12 e entrega09/01 preservadas na identidade documental.',
                               'role':'market_capital_position_only','numerator_changed':False})
            rows.append(monthly_row)
            status='conflict'
            missing=[{'requirement':'quantities',**gap} for gap in proof['unresolved']]
            reason='Conflito exato de uma ação em tesouraria entre anual e mensal próprio. As duas fontes são preservadas; não há tolerância nem precedência por publicação.'
        rows.append(row)
        research.append({**{k:proof[k] for k in ['cnpj','document_id','reference','version']},'scenario':'current',
                         'status':status,'reason':reason,'conclusion':reason,'missing_information':missing,
                         'sources':[{'file':pdf.relative_to(ROOT).as_posix(),'url':position['source'],'sha256':position['source_sha256']}],
                         'proposal_file':(RESEARCH/f'{label}_capital_proposal.json').relative_to(ROOT).as_posix(),
                         'review_group':'stage7_capital','temporal_transport_proven':False})
    return rows,research


def main():
    documents=select_documents(read_indices(ROOT/'data/raw'),datetime.now(ZoneInfo('America/Sao_Paulo')).date().isoformat())
    rows,research=proposals(documents)
    write_json(OUT/'documented_proposals.json',{'capital':rows,'research':research})
    path=ROOT/'data/market/bundle.json';bundle=read_json(path)
    write_json(OUT/'bundle_before_documented_merge.json',bundle)
    before={capital_record_id(p) for p in bundle.get('capital',[])}
    native=read_json(OUT/'native/reprocessado/bundle.json',{})
    native_rows=[p for p in native.get('capital',[]) if p.get('ingestion_mode')=='automatic_native_cvm_capital']
    bundle['capital']=merge_capital_positions(bundle.get('capital',[]),native_rows,rows)
    bundle['capital_document_collection']=read_json(OUT/'native/report.json',{})
    old=[r for r in bundle.get('capital_event_research',[]) if r.get('review_group')!='stage7_capital']
    bundle['capital_event_research']=old+research
    assert before<={capital_record_id(p) for p in bundle['capital']}
    write_json(path,bundle)
    checks=[]
    for company in {r['cnpj'] for r in rows}:
        document=next(d for d in documents if d['CNPJ_CIA']==company)
        positions,audit,conflicts=select_capital_positions(bundle['capital'],document,document['DT_REFER'])
        checks.append({'cnpj':company,'selected_positions':positions,'position_audit':audit,'conflicts':conflicts})
        if company=='09346601000125':assert len(conflicts)==1 and not positions
        else:assert len(positions)==1 and positions[0]['issued']=='66002915' and positions[0]['treasury']=='65143'
    result={'applied_at':now(),'before_sha256':digest(OUT/'bundle_before_documented_merge.json'),
            'after_sha256':digest(path),'rows_after':len(bundle['capital']),'native_rows_added_or_reused':len(native_rows),
            'documented_capital_rows':len(rows),'all_previous_facts_retained':True,'event_invariance_registered':False,'checks':checks}
    write_json(OUT/'documented_merge_applied.json',result)
    print(json.dumps({k:result[k] for k in ['rows_after','native_rows_added_or_reused','documented_capital_rows','all_previous_facts_retained','event_invariance_registered']},ensure_ascii=True))


if __name__=='__main__':main()
