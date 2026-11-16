"""Entrada de compatibilidade para a auditoria atual da etapa 9."""
import runpy
from pathlib import Path
runpy.run_path(str(Path(__file__).with_name('report_stage9.py')),run_name='__main__')
