"""Path resolution for task2-image-anomaly (single source of truth for all file paths).

Data root comes from the ``DM_DATA_ROOT`` environment variable; defaults to
``<repo>/data/raw/DM_2026_Dataset``.  Relative values are resolved against the
repository root, never hard-coded absolute paths.
"""
from __future__ import annotations

import os
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent
TASK_DIR = SRC_DIR.parent                    # tasks/task2-image-anomaly
REPO_ROOT = TASK_DIR.parents[1]              # repo root


def _resolve(p: str | Path) -> Path:
    p = Path(p)
    return p if p.is_absolute() else REPO_ROOT / p


def data_root() -> Path:
    env = os.environ.get("DM_DATA_ROOT")
    return _resolve(env) if env else REPO_ROOT / "data" / "raw" / "DM_2026_Dataset"


def anomaly_dir() -> Path:
    return data_root() / "Image_Anomaly_Detection"


def labels_path() -> Path:
    return anomaly_dir() / "image_anomaly_labels.json"


PROCESSED_DIR = REPO_ROOT / "data" / "processed" / "task2"
IMAGE_DIR = PROCESSED_DIR / "images"
FEATURE_DIR = PROCESSED_DIR / "features"
PATCH_DIR = PROCESSED_DIR / "patches"
RESULTS_DIR = TASK_DIR / "results"
CONFIGS_DIR = TASK_DIR / "configs"
FIGURES_DIR = TASK_DIR / "figures"
REPORT_FIG_DIR = REPO_ROOT / "report" / "figures" / "task2"