from pathlib import Path
import zipfile,csv,io,re,json,hashlib
ROOT=Path(__file__).resolve().parents[5];OUT=Path(__file__).resolve().parent
ids={'03378521000175','08534605000174','61584140000149','61351532000168','45987245000192'}
rows=[]
for archive in [ROOT/'docs/evidencias/etapa5/historical/ipe2025.zip',ROOT/'docs/evidencias/etapa7/research/ipe_2026_recheck.zip']:
    with zipfile.ZipFile(archive) as z:
        member=next(n for n in z.namelist() if n.endswith('.csv'))
        for r in csv.DictReader(io.TextIOWrapper(z.open(member),encoding='latin1'),delimiter=';'):
            c=re.sub(r'\D','',r['CNPJ_Companhia'])
            if c not in ids:continue
            monthly=r['Data_Referencia'].startswith('2025-12') and 'Mobili' in r['Categoria']
            action=(r['Data_Entrega'].startswith('2025') and any(x in (r.get('Assunto','')+' '+r.get('Tipo','')+' '+r['Categoria']).lower() for x in ['capital','homologa','grupamento','subscri','aviso aos acionistas','fato relevante']))
            if monthly or action:
                r.update(source_archive=archive.relative_to(ROOT).as_posix(),source_archive_sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),cnpj=c,purpose='monthly' if monthly else 'action')
                rows.append(r)
(OUT/'remaining_ipe_index.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
for c in sorted(ids):
    print(c)
    for r in rows:
        if r['cnpj']==c:print(json.dumps({k:r[k] for k in ['Data_Referencia','Data_Entrega','Categoria','Tipo','Assunto','Versao','Link_Download','purpose']},ensure_ascii=True))
