from pathlib import Path
p=Path('README.md');s=p.read_text(encoding='utf-8').replace('final72','final73').replace('final 72','final 73');p.write_text(s,encoding='utf-8')
p=Path('scripts/report_stage2.py');s=p.read_text(encoding='utf-8');s=s.replace('zero legítimo em quadro preenchido,','zero legítimo em quadro preenchido (incluindo FCO zero real da Cobrasma no CSV CVM),');p.write_text(s,encoding='utf-8')
