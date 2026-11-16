"""Anuais próprias das malhas, versões preservadas, usando o mesmo coletor."""
from pathlib import Path
import csv,io,json,re,sys,zipfile
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
import collect_coverage9_supplementary as collector
OUT=ROOT/'docs/evidencias/etapa9/coverage/malhas/supplementary';OUT.mkdir(exist_ok=True)
collector.OUT=OUT
targets={'01258944000126','24962466000136','33572408000197','39115514000128'}
with zipfile.ZipFile(ROOT/'docs/evidencias/etapa7/research/ipe_2026_recheck.zip') as z:
    member=next(n for n in z.namelist() if n.endswith('.csv'))
    rows=[r for r in csv.DictReader(io.TextIOWrapper(z.open(member),encoding='latin-1'),delimiter=';') if
          re.sub(r'\D','',r['CNPJ_Companhia']) in targets and r['Data_Referencia']=='2025-12-31' and 'Anuais Completas' in r['Tipo']]
collector.save(OUT.parent/'supplementary_index.json',rows);collector.rows=rows;collector.main()
