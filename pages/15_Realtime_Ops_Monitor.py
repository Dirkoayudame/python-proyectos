from pathlib import Path
import runpy

TARGET = Path(__file__).resolve().parents[1] / "15_realtime_ops_monitor" / "main.py"
runpy.run_path(str(TARGET))
