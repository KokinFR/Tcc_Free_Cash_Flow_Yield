from pathlib import Path
import json,hashlib,re,pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent/'multiclass'
specs={
'03847461000192':dict(note_page=32,issued={'ON':'137989898','PN':'255106712'},status='treasury_source_conflict',monthly_seq='990867',treasury={'ON':'1000','PN':'18382'},reason='O informe próprio identifica BRADESPAR como titular e tesouraria1000ON+18382PN, sem operações durante dezembro. Não se presumezero a partir do quadroMIL0/0 nem da tabela de demais acionistas30/12. Requer retificação/explicação formal do emissor que concilie as próprias com o balanço e o quadro de titulares.'),
'17161241000115':dict(note_page=51,issued={'ON':'19997','PN':'16727'},status='exact_issued_and_own_zero_supported',monthly_seq='987733',treasury={'ON':'0','PN':'0'},reason='Nota18a em reaisUNIDADE fixa19997ON+16727PN, total36724, sem multiplicação por1000. EPS físicos51–52 também emUNIDADE e próprias em traços. Informe próprio987733v1 tem zeros iniciais/finais por classe e linhas específicas NÃOHOUVE no dia30, quantidade0. Checkbox de operações está marcado, mas as duas operações textuais são nulas; não é interpretado como operação positiva ou dado ausente.'),
'33467572000134':dict(note_page=72,issued={'ON':'1587101','PN':'1360709'},status='exact_issued_treasury_not_yet_exact',reason='Nota20a declara quantidades de ações exatas e aumento monetário2025 sem emissão. O único mensal coletado991092v1 é de administradores, não prova tesouraria própria. QuadroMIL0 exige nota negativa própria/posição exata ou julgamento de alcance anual que também comprove própriazero; não foi automaticamente promovido.'),
'82640558000104':dict(note_page=80,issued={'ON':'2878404','PN':'3326971'},status='exact_issued_treasury_not_yet_exact',reason='Nota20a fixa6205375ações de duas classes. Mensal990393v1 é de administradores; não é livro próprio. Falta prova própria suficiente para sair doMIL0, sem inferir exatidão por arredondamento.'),
'84683671000194':dict(note_page=71,issued=None,status='issued_and_treasury_precision_missing',reason='Nota19 também informa apenas686MILON+1372MILPN, não unidades exatas; mensal988225v1 é de administradores. Faltam quantidade emitida e tesouraria exatas por classe, com posição efetiva e fonte primária.'),
'92693019000189':dict(note_page=56,issued={'ON':'22907083','PN':'1025286'},status='exact_issued_treasury_not_yet_exact',reason='Nota15a apresenta22907083ON+1025286PN exatas, total23932369. Mensal988228v1 é de administradores. Título genérico da nota de reservas engloba tesouraria, mas não é declaração de própriazero; falta fundamento específico suficiente além deMIL0.'),
}
monthly=json.loads((OUT/'monthly_manifest.json').read_text(encoding='utf8'));findings=[]
for c,s in specs.items():
    annual=json.loads((OUT/(c+'_pages.json')).read_text(encoding='utf8'));file=ROOT/annual['pdf_file'];assert hashlib.sha256(file.read_bytes()).hexdigest()==annual['pdf_sha256']
    r=dict(cnpj=c,document=annual['selected_document'],status=s['status'],reference='2025-12-31',position_date='2025-12-31',issued_exact=s['issued'],treasury_exact=s.get('treasury'),reason=s['reason'],numerator_changed=False,
           annual_source={k:annual[k] for k in ['url','zip_file','zip_sha256','pdf_member','pdf_file','pdf_sha256']},annual_pages=[2,s['note_page']],native_quantity_scale='MIL',native_treasury_declared={'ON':'0','PN':'0','TOTAL':'0'},native_zero_alone_accepted=False,
           monthly_sources=[r for r in monthly if r['cnpj']==c])
    if s.get('monthly_seq'):r['primary_own_monthly']=next(m for m in monthly if s['monthly_seq'] in m['file'])
    findings.append(r)
    with pdfium.PdfDocument(file) as pdf:
        for page in [2,s['note_page']]:pdf[page-1].render(scale=1.2).to_pil().save(OUT/f'{c}_annual_p{page}.png')
    if s.get('monthly_seq'):
        m=ROOT/r['primary_own_monthly']['file']
        with pdfium.PdfDocument(m) as pdf:pdf[0].render(scale=1.2).to_pil().save(OUT/f'{c}_own_monthly_p1.png')
(OUT/'findings.json').write_text(json.dumps(findings,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'companies':len(findings),'issued_exact':sum(r['issued_exact'] is not None for r in findings),'own_zero_primary':sum(r['status']=='exact_issued_and_own_zero_supported' for r in findings),'conflicts':sum(r['status']=='treasury_source_conflict' for r in findings)}))
