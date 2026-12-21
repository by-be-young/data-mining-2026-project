"""Dataset access for task1-cluster (read-only).

The label file is only read by :mod:`src.evaluate` *after* clustering, and by
:func:`verify_dataset` for the data-fact audit.  Nothing in feature extraction
or clustering may import :func:`load_labels`.
"""
from __future__ import annotations

import json
from collections import Counter

import numpy as np
from PIL import Image

from .paths import images_dir, labels_path

N_SAMPLES = 600
CLASSES = ["bottle", "cable", "leather", "pill", "tile", "transistor"]


def list_image_files() -> list[str]:
    """Sorted list of the 600 PNG file names (001.png .. 600.png)."""
    files = sorted(p.name for p in images_dir().glob("*.png"))
    if len(files) != N_SAMPLES:
        raise RuntimeError(
            f"Expected {N_SAMPLES} PNG files under {images_dir()}, found {len(files)}. "
            "Check that DM_2026_Dataset/Cluster has been extracted (docs/data.md)."
        )
    return files


def load_rgb(name: str, size: int | None = None) -> np.ndarray:
    """Load one image as uint8 RGB array, optionally resized (bicubic) to size x size."""
    with Image.open(images_dir() / name) as im:
        im = im.convert("RGB")
        if size is not None and im.size != (size, size):
            im = im.resize((size, size), Image.Resampling.BICUBIC)
        return np.asarray(im, dtype=np.uint8)


def load_all_rgb(size: int | None = None) -> np.ndarray:
    """Stack all 600 images: (600, H, W, 3) uint8.  size=None keeps native resolution."""
    files = list_image_files()
    return np.stack([load_rgb(n, size) for n in files], axis=0)


def load_all_rgb_cached(size: int) -> np.ndarray:
    """Same as load_all_rgb(size) but decoded/resized once and cached as .npy under
    data/processed/task1/images/ (derived data, reproducible, gitignored)."""
    from .paths import PROCESSED_DIR

    cache = PROCESSED_DIR / "images" / f"rgb_{size}.npy"
    if cache.exists():
        return np.load(cache)
    arr = load_all_rgb(size=size)
    cache.parent.mkdir(parents=True, exist_ok=True)
    np.save(cache, arr)
    return arr


def load_labels() -> list[str]:
    """Class label per image in file order.  ONLY for evaluation / data audit."""
    with open(labels_path(), "r", encoding="utf-8") as f:
        mapping = json.load(f)
    files = list_image_files()
    return [mapping[n] for n in files]


def verify_dataset() -> dict:
    """Audit data facts (counts, sizes, class counts) against docs/data.md."""
    files = list_image_files()
    sizes = Counter()
    for n in files:
        with Image.open(images_dir() / n) as im:
            sizes[im.size] += 1
    labels = load_labels()
    return {
        "n_images": len(files),
        "first": files[0],
        "last": files[-1],
        "sizes": {f"{w}x{h}": c for (w, h), c in sorted(sizes.items())},
        "label_counts": dict(sorted(Counter(labels).items())),
        "n_labels": len(labels),
    }