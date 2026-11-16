"""Probe consolidated monthly filings for issuer-owned books omitted from individual filings."""
from pathlib import Path
import json
import concurrent.futures
import pypdfium2 as pdfium
from collect_conflict_context import collect

OUT = Path(__file__).parent
if __name__ == '__main__':
    rows = json.loads((OUT / 'december_ipe_additional_index.json').read_text(encoding='utf-8'))
    candidates = {}
    for r in rows:
        if r['Tipo'] != 'Posição Consolidada' or not r['Data_Referencia'].startswith('2025-12'):
            continue
        key = (r['cnpj'], r['Data_Referencia'])
        if key not in candidates or (int(r['Versao']), r['Data_Entrega']) > (int(candidates[key]['Versao']), candidates[key]['Data_Entrega']):
            candidates[key] = r
    items = [dict(file=f"consolidated_{r['cnpj']}_{r['Data_Referencia'][:10].replace('-', '')}.pdf",url=r['Link_Download'],source=r) for r in candidates.values()]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(collect, items))
    for r in results:
        p=OUT/r['file']; doc=pdfium.PdfDocument(p)
        texts=[page.get_textpage().get_text_range() for page in doc]
        r['pages']=len(texts)
        p.with_suffix('.txt').write_text('\n\n'.join(f'PAGE {i+1}\n{t}' for i,t in enumerate(texts)),encoding='utf-8')
        print(r['source']['cnpj'],len(texts),r['bytes'],flush=True)
    (OUT/'additional_monthly_sources.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
