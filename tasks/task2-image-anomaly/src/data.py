"""Dataset access for task2-image-anomaly (read-only raw data, cached derived arrays).

Manifest order (602 rows, fixed):
  for category in [hazelnut, zipper]:
      train/good/001.png .. 200.png   label 0
      train/bad/001.png  .. 050.png   label 1
      test/001.png       .. N.png     label None (read ONLY by load_test_labels at eval)

Nothing in feature extraction or model fitting calls :func:`load_test_labels`.
"""
from __future__ import annotations

import json
from collections import Counter

import numpy as np
from PIL import Image

from .paths import FEATURE_DIR, IMAGE_DIR, PATCH_DIR, anomaly_dir, labels_path

CATEGORIES = ["hazelnut", "zipper"]
N_TRAIN_PER_CAT = {"good": 200, "bad": 50}
N_TEST_PER_CAT = {"hazelnut": 55, "zipper": 47}
N_TOTAL = 602
N_TEST = 102
DEFAULT_SIZE = 224


def list_manifest() -> list[dict]:
    """Fixed-order manifest of all 602 images with train labels (test label = None)."""
    root = anomaly_dir()
    rows: list[dict] = []
    for cat in CATEGORIES:
        for sub, label in (("good", 0), ("bad", 1)):
            files = sorted((root / cat / "train" / sub).glob("*.png"))
            if len(files) != N_TRAIN_PER_CAT[sub]:
                raise RuntimeError(
                    f"Expected {N_TRAIN_PER_CAT[sub]} images under {root / cat / 'train' / sub}, found {len(files)}. "
                    "Check that DM_2026_Dataset/Image_Anomaly_Detection has been extracted (docs/data.md)."
                )
            for p in files:
                rows.append({
                    "path": f"{cat}/train/{sub}/{p.name}",
                    "category": cat, "split": "train", "label": int(label),
                })
        files = sorted((root / cat / "test").glob("*.png"))
        if len(files) != N_TEST_PER_CAT[cat]:
            raise RuntimeError(
                f"Expected {N_TEST_PER_CAT[cat]} test images under {root / cat / 'test'}, found {len(files)}."
            )
        for p in files:
            rows.append({
                "path": f"{cat}/test/{p.name}",
                "category": cat, "split": "test", "label": None,
            })
    if len(rows) != N_TOTAL:
        raise RuntimeError(f"Expected {N_TOTAL} images, manifest has {len(rows)}")
    return rows


def manifest_arrays() -> dict:
    """Numpy-friendly view of the manifest: index arrays per category / split / label."""
    man = list_manifest()
    category = np.array([r["category"] for r in man])
    split = np.array([r["split"] for r in man])
    label = np.array([-1 if r["label"] is None else r["label"] for r in man], dtype=int)
    return {"manifest": man, "category": category, "split": split, "label": label}


def _apply_transform(arr: np.ndarray, transform: str) -> np.ndarray:
    """Array-level image transforms used for augmentation / TTA (deterministic)."""
    if transform in ("none", None, ""):
        return arr
    if transform == "hflip":
        return np.ascontiguousarray(arr[:, :, ::-1])
    if transform == "vflip":
        return np.ascontiguousarray(arr[:, ::-1, :])
    if transform == "rot180":
        return np.ascontiguousarray(arr[:, ::-1, ::-1])
    raise ValueError(f"Unknown transform: {transform!r}")


def load_all_rgb(size: int = DEFAULT_SIZE, transform: str = "none") -> np.ndarray:
    """Decode all 602 images in manifest order as uint8 RGB (602, size, size, 3)."""
    root = anomaly_dir()
    man = list_manifest()
    out = np.empty((len(man), size, size, 3), dtype=np.uint8)
    for i, r in enumerate(man):
        with Image.open(root / r["path"]) as im:
            im = im.convert("RGB")
            if im.size != (size, size):
                im = im.resize((size, size), Image.Resampling.BICUBIC)
            out[i] = np.asarray(im, dtype=np.uint8)
    return _apply_transform(out, transform)


def load_all_rgb_cached(size: int = DEFAULT_SIZE, transform: str = "none") -> np.ndarray:
    """Cached uint8 RGB array under data/processed/task2/images/ (derived, gitignored)."""
    tag = f"rgb_{size}" + ("" if transform in ("none", None) else f"_{transform}")
    cache = IMAGE_DIR / f"{tag}.npy"
    if cache.exists():
        return np.load(cache)
    arr = load_all_rgb(size=size)
    if transform not in ("none", None):
        arr = _apply_transform(arr, transform)
    cache.parent.mkdir(parents=True, exist_ok=True)
    np.save(cache, arr)
    return arr


def load_test_labels() -> dict[str, int]:
    """Test labels from image_anomaly_labels.json -> {rel_path: 1=bad/0=good}.

    ONLY for the final evaluation stage (never model selection / threshold tuning).
    """
    with open(labels_path(), "r", encoding="utf-8") as f:
        raw = json.load(f)
    if len(raw) != N_TEST:
        raise RuntimeError(f"Expected {N_TEST} test label entries, found {len(raw)}")
    out = {}
    for k, v in raw.items():
        lab = v["label"] if isinstance(v, dict) else v
        if lab not in ("good", "bad"):
            raise RuntimeError(f"Unexpected test label {lab!r} for {k}")
        out[str(k).replace("\\", "/")] = 0 if lab == "good" else 1
    test_paths = [r["path"] for r in list_manifest() if r["split"] == "test"]
    missing = set(test_paths) - set(out)
    if missing:
        raise RuntimeError(f"Test label json missing {len(missing)} paths, e.g. {sorted(missing)[:3]}")
    return out


def verify_dataset() -> dict:
    """Audit data facts (counts, sizes, test labels) against docs/data.md."""
    root = anomaly_dir()
    man = list_manifest()
    counts = Counter((r["category"], r["split"], r["label"]) for r in man)
    sizes = Counter()
    for r in man:
        with Image.open(root / r["path"]) as im:
            sizes[im.size] += 1
    tl = load_test_labels()
    label_counts = Counter((r["category"], tl[r["path"]]) for r in man if r["split"] == "test")
    return {
        "n_images": len(man),
        "sizes": {f"{w}x{h}": c for (w, h), c in sorted(sizes.items())},
        "counts": {
            f"{cat}/{'train' if split == 'train' else 'test'}/{'good' if lab == 0 else ('bad' if lab == 1 else '?')}": c
            for (cat, split, lab), c in sorted(counts.items(), key=lambda kv: str(kv[0]))
        },
        "test_label_entries": len(tl),
        "test_labels": {
            f"{cat}/{'good' if lab == 0 else 'bad'}": c
            for (cat, lab), c in sorted(label_counts.items())
        },
        "train_label_counts": dict(sorted(Counter(
            f"{r['category']}/{'good' if r['label'] == 0 else 'bad'}"
            for r in man if r["split"] == "train").items())),
    }