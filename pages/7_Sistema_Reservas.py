from pathlib import Path
import runpy

TARGET = Path(__file__).resolve().parents[1] / "07_sistema_reservas" / "main.py"
runpy.run_path(str(TARGET))
