"""Extração sequencial de anuais preservadas para revisão documental final."""
from pathlib import Path
import json,hashlib,re
import pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent/'legacy_final';OUT.mkdir(exist_ok=True)
ids=['03467321000199','04913711000108','08534605000174','61584140000149','76484013000145','45987245000192','03378521000175','61351532000168','00864214000106','03342704000130','14127813000151','20258278000170']
manifest=json.loads((OUT.parent/'source_excerpt_manifest.json').read_text(encoding='utf8'))
run=json.loads((ROOT/'data/runs/20261115T000750_1f41cca5/results.json').read_text(encoding='utf8'))
companies={r['cnpj']:r for r in run['companies']}
for c in ids:
    source=next(r for r in manifest if r['cnpj']==c);file=ROOT/source['source_file'];assert hashlib.sha256(file.read_bytes()).hexdigest()==source['sha256']
    target=OUT/f'{c}_annual_pages.json'
    if not target.exists():
        with pdfium.PdfDocument(file) as doc:
            pages=[dict(page=i+1,text=doc[i].get_textpage().get_text_range()) for i in range(len(doc))]
        target.write_text(json.dumps(dict(source=source,pages=pages),ensure_ascii=False,indent=2),encoding='utf8')
    pages=json.loads(target.read_text(encoding='utf8'))['pages']
    groups={}
    for name,pattern in dict(dmpl=r'muta.{0,20}patrim.{0,10}l.quid',dfc=r'fluxos? de caixa',own=r'tesouraria|a.{1,4}es pr.prias',incentive=r'pagamento baseado|incentivo de longo|a.{1,3}es da controladora',issue=r'sem.{0,25}emiss|n.o houve.{0,35}a.{1,4}es|capital.{0,35}a.{1,4}es|homologa|bonifica').items():
        hits=[]
        for p in pages:
            matches=list(re.finditer(pattern,p['text'],re.I))
            if matches:hits.append(dict(page=p['page'],snippets=[' '.join(p['text'][max(0,m.start()-90):m.end()+150].split()) for m in matches[:3]]))
        groups[name]=hits
    summary=dict(cnpj=c,document=companies[c]['document'],classes=companies[c]['market']['classes'],groups=groups)
    (OUT/f'{c}_index.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(dict(cnpj=c,pages=len(pages),hits={k:[p['page'] for p in v] for k,v in groups.items()})),flush=True)
