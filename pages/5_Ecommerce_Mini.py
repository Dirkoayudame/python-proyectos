from pathlib import Path
import runpy

TARGET = Path(__file__).resolve().parents[1] / "05_ecommerce_mini" / "main.py"
runpy.run_path(str(TARGET))
