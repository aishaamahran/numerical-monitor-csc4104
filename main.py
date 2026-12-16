"""Run the complete CSC4104 numerical monitor from this directory."""
from pathlib import Path
import json

from numerical_monitor.pipeline import run_pipeline


if __name__ == "__main__":
    project = Path(__file__).resolve().parent
    results = run_pipeline(project)
    print(results["decision_memo"])
    print(f"Saved complete results to {project / 'outputs' / 'results.json'}")
