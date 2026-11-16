"""Suíte integral e verificações estáticas, sem contagem esperada fixa."""
from pathlib import Path
from contextlib import redirect_stdout,redirect_stderr
import json,platform,subprocess,sys,unittest,shutil
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'tests'),str(ROOT/'docs/evidencias/etapa5/historical')]
from fcf.storage import write_json,now,digest
out=ROOT/'docs/evidencias/etapa10';started=now()
stamp=started.replace(':','-').replace('+','_')
log_path=out/f'tests_{stamp}.txt';report_path=out/f'tests_{stamp}.json'
suite=unittest.defaultTestLoader.discover(str(ROOT/'tests'))
suite.addTests(unittest.defaultTestLoader.loadTestsFromName('test_ipe_selection'))
with log_path.open('w',encoding='utf-8') as log,redirect_stdout(log),redirect_stderr(log):
    result=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
static=subprocess.run(['node','--check',str(ROOT/'web/app.js')],capture_output=True,text=True)
(out/'node_check.txt').write_text(static.stdout+static.stderr,encoding='utf-8')
report={'started_at':started,'finished_at':now(),'python':sys.executable,'python_version':platform.python_version(),
    'tests_run':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'skipped':len(result.skipped),
    'passed':result.wasSuccessful() and static.returncode==0,'node_check_exit_code':static.returncode,
    'implementation':{p.relative_to(ROOT).as_posix():digest(p) for folder in ['src/fcf','tests','web'] for p in (ROOT/folder).glob('*') if p.is_file() and p.suffix in {'.py','.js','.html','.css'}}}
write_json(report_path,report);shutil.copyfile(report_path,out/'tests_after.json');shutil.copyfile(log_path,out/'tests_after.txt')
print(json.dumps({k:v for k,v in report.items() if k!='implementation'},ensure_ascii=True))
sys.exit(0 if report['passed'] else 1)
