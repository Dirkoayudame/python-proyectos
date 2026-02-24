from pathlib import Path
import runpy

TARGET = Path(__file__).resolve().parents[1] / "11_monitor_precios" / "main.py"
runpy.run_path(str(TARGET))
