from pathlib import Path
import runpy

TARGET = Path(__file__).resolve().parents[1] / "06_kanban_trello" / "main.py"
runpy.run_path(str(TARGET))
