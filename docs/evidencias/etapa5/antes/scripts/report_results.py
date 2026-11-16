"""Entrada de compatibilidade para o relatório atual da etapa 4."""
import runpy
from pathlib import Path
runpy.run_path(str(Path(__file__).with_name('report_stage4.py')),run_name='__main__')
