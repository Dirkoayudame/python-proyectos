from pathlib import Path
import runpy

TARGET = Path(__file__).resolve().parents[1] / "13_recomendador" / "main.py"
runpy.run_path(str(TARGET))
