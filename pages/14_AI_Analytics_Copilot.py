from pathlib import Path
import runpy

TARGET = Path(__file__).resolve().parents[1] / "14_ai_analytics_copilot" / "main.py"
runpy.run_path(str(TARGET))
