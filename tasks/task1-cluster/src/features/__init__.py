"""Feature registry with on-disk caching under data/processed/task1/features/."""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np

from .. import data
from ..paths import FEATURE_DIR
from .classical import CLASSICAL_BUILDERS
from .deep import DEEP_SPECS, extract_deep
from .pixel import pixel_feature

# composite classical feature: concat of the individual blocks (in this order)
COMPOSITES = {"handcrafted": ["colorhist", "hog", "lbp", "glcm", "gabor"]}


def _cache_paths(key: str) -> tuple[Path, Path]:
    FEATURE_DIR.mkdir(parents=True, exist_ok=True)
    return FEATURE_DIR / f"{key}.npy", FEATURE_DIR / f"{key}.json"


def feature_key(name: str, params: dict | None = None) -> str:
    params = params or {}
    if name == "pixel":
        return f"pixel_{params.get('size', 32)}"
    if name in DEEP_SPECS:
        size = params.get("input_size")
        return f"{name}" if size is None else f"{name}_{size}"
    return name  # classical features have fixed defaults


def _compute(name: str, params: dict, verbose: bool = True) -> tuple[np.ndarray, dict]:
    if name == "pixel":
        return pixel_feature(**params)
    if name in DEEP_SPECS:
        return extract_deep(name, verbose=verbose, **params)
    if name in CLASSICAL_BUILDERS:
        imgs = data.load_all_rgb_cached(224)
        t0 = time.time()
        X = np.stack([CLASSICAL_BUILDERS[name](im) for im in imgs], axis=0).astype(np.float32)
        meta = {"feature": name, "input_size": 224, "dim": int(X.shape[1]),
                "extract_sec": round(time.time() - t0, 1)}
        return X, meta
    if name in COMPOSITES:
        blocks, metas = [], []
        for sub in COMPOSITES[name]:
            Xs, ms = get_feature(sub, verbose=verbose)
            blocks.append(Xs)
            metas.append(ms)
        X = np.concatenate(blocks, axis=1).astype(np.float32)
        meta = {
            "feature": name,
            "components": [m["feature"] for m in metas],
            "component_dims": [int(b.shape[1]) for b in blocks],
            "input_size": 224,
            "dim": int(X.shape[1]),
        }
        return X, meta
    raise KeyError(f"Unknown feature: {name!r}")


def get_feature(name: str, params: dict | None = None,
                verbose: bool = True) -> tuple[np.ndarray, dict]:
    """Return cached features (600, d) float32 + meta; compute and cache on first use."""
    params = dict(params or {})
    key = feature_key(name, params)
    npy, metaj = _cache_paths(key)
    if npy.exists() and metaj.exists():
        X = np.load(npy)
        meta = json.loads(metaj.read_text(encoding="utf-8"))
        return X, meta
    if verbose:
        print(f"[features] building {key} ...", flush=True)
    X, meta = _compute(name, params, verbose=verbose)
    meta = dict(meta)
    meta["cache_key"] = key
    meta["n_samples"] = int(X.shape[0])
    np.save(npy, X.astype(np.float32))
    metaj.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    if verbose:
        print(f"[features] cached {key}: shape={X.shape}", flush=True)
    return X.astype(np.float32), meta