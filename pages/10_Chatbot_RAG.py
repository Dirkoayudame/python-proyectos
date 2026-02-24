from pathlib import Path
import runpy

TARGET = Path(__file__).resolve().parents[1] / "10_chatbot_rag" / "main.py"
runpy.run_path(str(TARGET))
