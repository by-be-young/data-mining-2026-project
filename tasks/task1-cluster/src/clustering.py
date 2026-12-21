"""Unsupervised clustering algorithms for task1-cluster.

Every algorithm receives only the feature matrix and K (=6); no labels involved.
"""
from __future__ import annotations

import numpy as np


def is_deterministic(algo: str, params: dict | None = None) -> bool:
    params = params or {}
    if algo == "agglomerative":
        return True
    if algo == "spectral" and params.get("assign_labels", "kmeans") in ("cluster_qr", "discretize"):
        return True
    return False


def make_clusterer(algo: str, n_clusters: int, params: dict, seed: int):
    params = dict(params or {})
    if algo == "kmeans":
        from sklearn.cluster import KMeans
        return KMeans(
            n_clusters=n_clusters,
            init=params.get("init", "k-means++"),
            n_init=params.get("n_init", 20),
            max_iter=params.get("max_iter", 300),
            tol=params.get("tol", 1e-4),
            random_state=seed,
        )
    if algo == "gmm":
        from sklearn.mixture import GaussianMixture
        return GaussianMixture(
            n_components=n_clusters,
            covariance_type=params.get("covariance_type", "full"),
            n_init=params.get("n_init", 5),
            max_iter=params.get("max_iter", 200),
            reg_covar=params.get("reg_covar", 1e-6),
            random_state=seed,
        )
    if algo == "agglomerative":
        from sklearn.cluster import AgglomerativeClustering
        return AgglomerativeClustering(
            n_clusters=n_clusters,
            linkage=params.get("linkage", "ward"),
            metric=params.get("metric", "euclidean"),
        )
    if algo == "spectral":
        from sklearn.cluster import SpectralClustering
        extra = {}
        if params.get("affinity", "rbf") == "nearest_neighbors":
            extra["n_neighbors"] = params.get("n_neighbors", 10)
        gamma = params.get("gamma")
        if gamma is not None:
            extra["gamma"] = gamma
        return SpectralClustering(
            n_clusters=n_clusters,
            affinity=params.get("affinity", "rbf"),
            assign_labels=params.get("assign_labels", "kmeans"),
            eigen_solver=params.get("eigen_solver", "arpack"),
            n_init=params.get("n_init", 10),
            random_state=seed,
            **extra,
        )
    raise KeyError(f"Unknown clustering algorithm: {algo!r}")


def cluster(X: np.ndarray, algo: str, params: dict, seed: int, n_clusters: int = 6) -> np.ndarray:
    """Fit the clusterer on X and return integer labels in [0, n_clusters)."""
    params = dict(params or {})

    if algo == "kmeans_overcluster_merge":
        # optional E3 variant: over-cluster with KMeans (k_over), then Ward-merge centroids to K
        from sklearn.cluster import AgglomerativeClustering, KMeans
        k_over = int(params.get("k_over", 18))
        km = KMeans(n_clusters=k_over, n_init=params.get("n_init", 20),
                    max_iter=params.get("max_iter", 300), random_state=seed).fit(X)
        agg = AgglomerativeClustering(n_clusters=n_clusters, linkage="ward",
                                      metric="euclidean").fit(km.cluster_centers_)
        labels = np.asarray(agg.labels_, dtype=np.int64)[km.labels_]
        uniq = np.unique(labels)
        remap = {int(u): i for i, u in enumerate(uniq)}
        return np.array([remap[int(v)] for v in labels], dtype=np.int64)

    if algo == "spectral" and params.get("gamma") == "median":
        # median heuristic on squared euclidean distances (unsupervised, deterministic)
        norms = np.sum(X ** 2, axis=1)
        d2 = norms[:, None] + norms[None, :] - 2.0 * (X @ X.T)
        med = float(np.median(d2[np.triu_indices_from(d2, k=1)]))
        params["gamma"] = 1.0 / (2.0 * max(med, 1e-12))
    model = make_clusterer(algo, n_clusters, params, seed)
    labels = model.fit_predict(X)
    labels = np.asarray(labels, dtype=np.int64)
    # normalise label ids to 0..K-1 (some algorithms may skip an id)
    uniq = np.unique(labels)
    remap = {int(u): i for i, u in enumerate(uniq)}
    return np.array([remap[int(v)] for v in labels], dtype=np.int64)