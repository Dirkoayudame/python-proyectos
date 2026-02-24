from pathlib import Path
import runpy

TARGET = Path(__file__).resolve().parents[1] / "04_api_rest_tareas_fastapi" / "main.py"
runpy.run_path(str(TARGET))
