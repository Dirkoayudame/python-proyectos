from pathlib import Path
import runpy

TARGET = Path(__file__).resolve().parents[1] / "16_document_intelligence_suite" / "main.py"
runpy.run_path(str(TARGET))
