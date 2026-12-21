"""Evaluation metrics for task1-cluster.

The true labels (cluster_labels.json) are loaded and used ONLY here, after the
clustering labels have already been produced.  ACC uses the Hungarian optimal
one-to-one mapping between clusters and classes; NMI / ARI are permutation
invariant.
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import linear_sum_assignment
from sklearn.metrics import (
    adjusted_rand_score,
    calinski_harabasz_score,
    davies_bouldin_score,
    normalized_mutual_info_score,
    silhouette_score,
)


def hungarian_match(y_true, y_pred) -> tuple[float, dict[int, str], np.ndarray, list[str], list[int]]:
    """Optimal cluster->class matching; returns (accuracy, mapping, confusion, classes, clusters).

    confusion[i, j] = number of samples with predicted cluster ``clusters[i]``
    and true class ``classes[j]`` (rows = clusters, cols = classes).
    """
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    classes = sorted(set(y_true.tolist()))
    clusters = sorted(set(y_pred.tolist()))
    cls_idx = {c: j for j, c in enumerate(classes)}
    clu_idx = {c: i for i, c in enumerate(clusters)}
    conf = np.zeros((len(clusters), len(classes)), dtype=np.int64)
    for t, p in zip(y_true, y_pred):
        conf[clu_idx[p], cls_idx[t]] += 1
    row, col = linear_sum_assignment(-conf)
    acc = float(conf[row, col].sum() / len(y_true))
    mapping = {int(clusters[r]): classes[c] for r, c in zip(row, col)}
    return acc, mapping, conf, classes, clusters


def evaluate_single(y_true, y_pred, X: np.ndarray, silhouette_metric: str = "cosine") -> dict:
    """All per-seed metrics for one clustering labelling."""
    acc, mapping, conf, classes, clusters = hungarian_match(y_true, y_pred)
    n_unique = len(np.unique(y_pred))
    out = {
        "acc": acc,
        "nmi": float(normalized_mutual_info_score(y_true, y_pred, average_method="arithmetic")),
        "ari": float(adjusted_rand_score(y_true, y_pred)),
        "silhouette": float("nan"),
        "calinski_harabasz": float("nan"),
        "davies_bouldin": float("nan"),
    }
    if 1 < n_unique < len(y_pred):
        X64 = np.asarray(X, dtype=np.float64)
        out["silhouette"] = float(silhouette_score(X64, y_pred, metric=silhouette_metric))
        out["calinski_harabasz"] = float(calinski_harabasz_score(X64, y_pred))
        out["davies_bouldin"] = float(davies_bouldin_score(X64, y_pred))
    return {"metrics": out, "mapping": mapping, "confusion": conf,
            "classes": classes, "clusters": clusters}


def pairwise_stability(labelings: list[np.ndarray]) -> float | None:
    """Mean pairwise ARI between clusterings from different seeds (unsupervised stability)."""
    if len(labelings) < 2:
        return None
    vals = []
    for i in range(len(labelings)):
        for j in range(i + 1, len(labelings)):
            vals.append(adjusted_rand_score(labelings[i], labelings[j]))
    return float(np.mean(vals))