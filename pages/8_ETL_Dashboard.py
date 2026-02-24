from pathlib import Path
import runpy

TARGET = Path(__file__).resolve().parents[1] / "08_etl_dashboard" / "main.py"
runpy.run_path(str(TARGET))
