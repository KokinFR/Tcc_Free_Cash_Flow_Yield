"""Torna links de evidências locais relativos ao Markdown, preservando snapshots."""
from pathlib import Path
import re,os,json
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/evidencias/etapa9'
changed=[]
for path in OUT.rglob('*.md'):
    if 'antes' in path.relative_to(OUT).parts:continue
    original=path.read_text(encoding='utf-8')
    def replace(match):
        value=match.group(1)
        if not value.startswith(('docs/','data/','scripts/')):return match.group(0)
        target=ROOT/value
        if not target.exists():return match.group(0)
        return ']('+Path(os.path.relpath(target,path.parent)).as_posix()+')'
    updated=re.sub(r'\]\(([^)]+)\)',replace,original)
    if original!=updated:
        path.write_text(updated,encoding='utf-8');changed.append(path.relative_to(ROOT).as_posix())
print(json.dumps({'markdown_files_with_links_corrected':changed}))
