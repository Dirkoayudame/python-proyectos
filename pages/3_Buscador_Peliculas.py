from pathlib import Path
import runpy

TARGET = Path(__file__).resolve().parents[1] / "03_buscador_peliculas" / "main.py"
runpy.run_path(str(TARGET))
