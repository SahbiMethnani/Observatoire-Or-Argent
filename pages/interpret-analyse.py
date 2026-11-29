from pathlib import Path
import runpy


analysis_script = Path(__file__).resolve().parents[1] / "interpret-analyse.py"
runpy.run_path(str(analysis_script), run_name="__main__")
