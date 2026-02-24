from pathlib import Path
import runpy

TARGET = Path(__file__).resolve().parents[1] / "01_todo_moderno" / "main.py"
runpy.run_path(str(TARGET))
