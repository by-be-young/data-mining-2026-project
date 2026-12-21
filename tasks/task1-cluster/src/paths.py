"""Path resolution for task1-cluster (single source of truth for all file paths).

Data root comes from the ``DM_DATA_ROOT`` environment variable; defaults to
``<repo>/data/raw/DM_2026_Dataset``.  Relative values are resolved against the
repository root, never hard-coded absolute paths.
"""
from __future__ import annotations

import os
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent
TASK_DIR = SRC_DIR.parent                    # tasks/task1-cluster
REPO_ROOT = TASK_DIR.parents[1]              # repo root


def _resolve(p: str | Path) -> Path:
    p = Path(p)
    return p if p.is_absolute() else REPO_ROOT / p


def data_root() -> Path:
    env = os.environ.get("DM_DATA_ROOT")
    return _resolve(env) if env else REPO_ROOT / "data" / "raw" / "DM_2026_Dataset"


def cluster_dir() -> Path:
    return data_root() / "Cluster"


def images_dir() -> Path:
    return cluster_dir() / "dataset"


def labels_path() -> Path:
    return cluster_dir() / "cluster_labels.json"


PROCESSED_DIR = REPO_ROOT / "data" / "processed" / "task1"
FEATURE_DIR = PROCESSED_DIR / "features"
RESULTS_DIR = TASK_DIR / "results"
CONFIGS_DIR = TASK_DIR / "configs"
FIGURES_DIR = TASK_DIR / "figures"
REPORT_FIG_DIR = REPO_ROOT / "report" / "figures" / "task1"