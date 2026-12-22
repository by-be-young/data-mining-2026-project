"""Patch-level single-class anomaly detectors (PaDiM / PatchCore-lite), fit on GOOD only.

Both models operate on the cached patch-token array ``P`` of shape (602, 256, 768)
(DINOv2 ViT-B/14 last-layer tokens, 16x16 grid).  A category model is fitted on the
train-part GOOD images of that category; an image-level anomaly score is produced
by aggregating per-patch anomaly scores over the 256 positions (max or top-k mean).
"""
from __future__ import annotations

import numpy as np


def fit_score_patch(model: str, params: dict | None, P: np.ndarray,
                    fit_idx: np.ndarray, score_idx_list: list[np.ndarray], seed: int = 0):
    params = dict(params or {})
    if model == "padim":
        return _fit_score_padim(params, P, fit_idx, score_idx_list, seed)
    if model == "patch_knn":
        return _fit_score_patchknn(params, P, fit_idx, score_idx_list, seed)
    raise ValueError(f"Unknown patch model: {model!r}")


def _agg(dist: np.ndarray, agg: str, topk: int) -> float:
    if agg == "max":
        return float(dist.max())
    if agg == "topk_mean":
        k = min(topk, dist.shape[0])
        return float(np.sort(dist)[-k:].mean())
    if agg == "mean":
        return float(dist.mean())
    raise ValueError(f"Unknown aggregation: {agg!r}")


def _fit_score_padim(params, P, fit_idx, score_idx_list, seed):
    """PaDiM (Defard et al., 2021): position-wise Gaussian on randomly selected dims."""
    d_sel = int(params.get("d_sel", 64))
    reg = float(params.get("cov_reg", 0.01))
    agg = params.get("agg", "max")
    topk = int(params.get("topk", 5))
    standardize = bool(params.get("standardize", True))

    Xg = P[fit_idx].astype(np.float32)                     # (n, Pn, D)
    n, Pn, D = Xg.shape
    if standardize:
        mu_all = Xg.mean(axis=(0, 1), keepdims=True)
        sd_all = Xg.std(axis=(0, 1), keepdims=True) + 1e-6
        Xg = (Xg - mu_all) / sd_all
    else:
        mu_all = sd_all = None

    rng = np.random.RandomState(seed)
    dims = np.sort(rng.choice(D, size=min(d_sel, D), replace=False))
    Xg = Xg[..., dims]                                     # (n, Pn, d)

    mu = Xg.mean(axis=0)                                   # (Pn, d)
    Xc = Xg - mu[None]
    cov = np.einsum("npi,npj->pij", Xc, Xc, optimize=True) / max(n - 1, 1)   # (Pn, d, d)
    eye = np.eye(len(dims), dtype=np.float32)
    cov = cov + reg * eye
    prec = np.linalg.inv(cov.astype(np.float64)).astype(np.float32)          # (Pn, d, d)

    def score_idx(idx):
        Xq = P[idx].astype(np.float32)
        if standardize:
            Xq = (Xq - mu_all) / sd_all
        Xq = Xq[..., dims]                                 # (m, Pn, d)
        out = np.empty(Xq.shape[0], dtype=np.float64)
        for i in range(Xq.shape[0]):
            diff = Xq[i] - mu                              # (Pn, d)
            t = np.einsum("pij,pj->pi", prec, diff)
            dist = (diff * t).sum(axis=-1)                 # squared Mahalanobis per patch
            out[i] = _agg(dist, agg, topk)
        return out

    scores = [score_idx(np.asarray(idx)) for idx in score_idx_list]
    info = {
        "model": "padim", "d_sel": int(len(dims)), "cov_reg": reg, "agg": agg,
        "topk": topk if agg == "topk_mean" else None, "standardize": standardize,
        "n_fit": int(n), "n_patches": int(Pn), "orig_dim": int(D),
        "dim_selection": "random dims (seeded), PaDiM-style",
    }
    return scores, info


def _fit_score_patchknn(params, P, fit_idx, score_idx_list, seed):
    """PatchCore-lite: image score = max patch distance to a random-core-subset memory bank."""
    bank_size = int(params.get("bank_size", 8192))
    d_sel = int(params.get("d_sel", 128))
    agg = params.get("agg", "max")
    topk = int(params.get("topk", 3))
    normalize = bool(params.get("normalize", True))

    Xg = P[fit_idx].reshape(-1, P.shape[-1]).astype(np.float32)     # (n*Pn, D)
    rng = np.random.RandomState(seed)
    if 0 < d_sel < Xg.shape[1]:
        dims = np.sort(rng.choice(Xg.shape[1], size=d_sel, replace=False))
    else:
        dims = np.arange(Xg.shape[1])
    Xg = Xg[:, dims]
    if normalize:
        Xg = Xg / (np.linalg.norm(Xg, axis=1, keepdims=True) + 1e-12)
    bank_size = min(bank_size, Xg.shape[0])
    sel = rng.choice(Xg.shape[0], size=bank_size, replace=False)
    bank = np.ascontiguousarray(Xg[sel].T.astype(np.float32))       # (d, B)

    def score_idx(idx):
        out = np.empty(len(idx), dtype=np.float64)
        for j, i in enumerate(idx):
            q = P[i].astype(np.float32)[:, dims]                    # (Pn, d)
            if normalize:
                q = q / (np.linalg.norm(q, axis=1, keepdims=True) + 1e-12)
            sim = q @ bank                                          # (Pn, B) cosine similarity
            dist = 1.0 - sim.max(axis=1)                            # nearest-bank-patch cosine distance
            out[j] = _agg(dist, agg, topk)
        return out

    scores = [score_idx(np.asarray(idx)) for idx in score_idx_list]
    info = {
        "model": "patch_knn", "bank_size": int(bank_size), "d_sel": int(len(dims)),
        "agg": agg, "topk": topk if agg == "topk_mean" else None, "normalize": normalize,
        "n_fit": int(len(fit_idx)), "n_patches": int(P.shape[1]),
        "coreset": "random subset of train-good patches (seeded) - PatchCore-lite",
    }
    return scores, info