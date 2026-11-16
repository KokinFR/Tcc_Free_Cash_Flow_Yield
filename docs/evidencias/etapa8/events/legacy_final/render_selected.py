from pathlib import Path
import json,pypdfium2 as f
B=Path(__file__).resolve().parent
specs={'03467321000199':[16,45,62],'76484013000145':[71,72],'45987245000192':[28,68,70], '04913711000108':[46,47,48,49,50,87]}
for c,nums in specs.items():
    d=json.loads((B/(c+'_annual_pages.json')).read_text(encoding='utf8'))
    with f.PdfDocument(d['source']['source_file']) as pdf:
        for p in nums:pdf[p-1].render(scale=1.2).to_pil().save(B/(c+'_p'+str(p)+'.png'))
print([(x['page'],len(x['text'])) for x in json.loads((B/'04913711000108_annual_pages.json').read_text(encoding='utf8'))['pages'] if 30<=x['page']<=65])
