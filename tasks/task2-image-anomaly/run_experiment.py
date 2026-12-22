"""Repo-root friendly launcher: identical to `python -m src.run` from the task dir.

From repo root:
    python tasks/task2-image-anomaly/run_experiment.py --config tasks/task2-image-anomaly/configs/<name>.yaml
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.run import main  # noqa: E402

if __name__ == "__main__":
    main()