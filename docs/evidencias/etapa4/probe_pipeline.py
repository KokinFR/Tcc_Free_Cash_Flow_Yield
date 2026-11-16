"""Reprodução pequena de bloqueio na escolha de DFC; nenhuma fonte real é alterada."""
from pathlib import Path
import json,math,sys
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'tests'))
from test_core import cashframe,flow_row,doc
from fcf.statements import select_statement,content_state
from fcf.accounting import analyze_cashflow

def safe(v):
    if isinstance(v,dict):return {k:safe(x) for k,x in v.items()}
    if isinstance(v,list):return [safe(x) for x in v]
    if isinstance(v,float) and not math.isfinite(v):return None
    return v

frame=cashframe(flow_row('6.02.02','Aplicações financeiras',None))
selection=select_statement({'DFC_MI_con':frame},cashframe(),doc())
flow=analyze_cashflow(frame)
observed=safe({'selection':selection,'analysis':flow,'input':frame.to_dict('records')})
(Path(__file__).parent/'pipeline_null_probe.json').write_text(json.dumps(observed,ensure_ascii=False,indent=2),encoding='utf-8')
print('DFC state:',content_state(frame),'chosen:',selection['chosen'],'FCF if analyzed:',flow['fcf'])
assert flow['fcf']==70000
assert selection['chosen']=='DFC_MI_con','DFC útil descartada por null de rubrica financeira excluída'
