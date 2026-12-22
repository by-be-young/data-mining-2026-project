"""Feature registry + disk cache for task2-image-anomaly.

``get_feature(name, params)`` returns ``(X float32, meta dict)`` in the fixed 602-row
manifest order of :func:`src.data.list_manifest`.  Every feature is cached as
``data/processed/task2/features/<key>.npy`` + ``.json`` (derived, gitignored);
delete the files to force recomputation.

Accepted names:
  - classical block: ``colorhist`` | ``hog`` | ``lbp`` | ``glcm`` | ``gabor`` | ``edge``
  - ``classical``: concat of the six blocks above (1690 + 3 = 1693 dims)
  - deep frozen embedding: any key of ``deep.DEEP_SPECS``
  - patch tokens: any key of ``patch.PATCH_SPECS`` (3-D array (602, 256, 768))
Optional params: ``{"transform": "none" | "hflip" | "vflip" | "rot180"}``.
"""
from __future__ import annotations

import json

import numpy as np

from ..paths import FEATURE_DIR, PATCH_DIR
from . import classical as _classical
from . import deep as _deep
from . import patch as _patch

CLASSICAL_NAMES = _classical.ALL_NAMES + ["classical"]
DEEP_NAMES = list(_deep.DEEP_SPECS)
PATCH_NAMES = list(_patch.PATCH_SPECS)


def _cache_key(name: str, params: dict) -> str:
    transform = (params or {}).get("transform", "none")
    key = name
    if transform not in ("none", None):
        key += f"__{transform}"
    return key


def is_patch_feature(name: str) -> bool:
    return name in PATCH_NAMES


def get_feature(name: str, params: dict | None = None, verbose: bool = False):
    params = dict(params or {})
    transform = params.get("transform", "none")
    key = _cache_key(name, params)

    if name in CLASSICAL_NAMES:
        cache = FEATURE_DIR / f"{key}.npy"
        meta_path = FEATURE_DIR / f"{key}.json"
        if cache.exists() and meta_path.exists():
            return np.load(cache), json.loads(meta_path.read_text(encoding="utf-8"))
        imgs = _load_imgs(transform)
        X = _classical.extract_array(name, imgs, verbose=verbose)
        meta = {
            "feature": name, "transform": transform, "dim": int(X.shape[1]),
            "input_size": 224, "note": f"classical hand-crafted feature '{name}' on 224x224 RGB",
        }
        if name == "classical":
            meta["blocks"] = {b: _classical.DIMS[b] for b in _classical.ALL_NAMES}
        _save(cache, meta_path, X, meta)
        return X, meta

    if name in DEEP_NAMES:
        cache = FEATURE_DIR / f"{key}.npy"
        meta_path = FEATURE_DIR / f"{key}.json"
        if cache.exists() and meta_path.exists():
            return np.load(cache), json.loads(meta_path.read_text(encoding="utf-8"))
        X, meta = _deep.extract_deep(name, transform=transform, verbose=verbose)
        _save(cache, meta_path, X.astype(np.float32), meta)
        return X.astype(np.float32), meta

    if name in PATCH_NAMES:
        cache = PATCH_DIR / f"{key}.npy"
        meta_path = PATCH_DIR / f"{key}.json"
        if cache.exists() and meta_path.exists():
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            return np.load(cache).astype(np.float32), meta
        P, meta = _patch.extract_patches(name, transform=transform, verbose=verbose)
        _save(cache, meta_path, P.astype(np.float16), meta)
        return P.astype(np.float32), meta

    raise ValueError(f"Unknown feature: {name!r} (classical={CLASSICAL_NAMES}, deep={DEEP_NAMES}, patch={PATCH_NAMES})")


def _load_imgs(transform: str) -> np.ndarray:
    from .. import data

    base = data.load_all_rgb_cached(size=224)
    if transform in ("none", None):
        return base
    return data._apply_transform(base, transform)


def _save(cache, meta_path, X: np.ndarray, meta: dict) -> None:
    cache.parent.mkdir(parents=True, exist_ok=True)
    np.save(cache, X)
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")