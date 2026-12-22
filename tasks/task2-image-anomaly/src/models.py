"""Anomaly detectors for task2-image-anomaly.

Single-class / unsupervised (fit on train-part GOOD only):
    ocsvm, iforest, lof, pca_recon, mahalanobis, knn
Supervised (fit on train-part GOOD + BAD):
    logreg, svm, hgb, rf, mlp
All models output a continuous anomaly score (higher = more anomalous).
Preprocessing (``preprocess`` list) is fitted inside :func:`fit_score_model` on the
same samples the estimator sees (good-only for single-class, all for supervised),
so no validation/test statistics leak into scaling / PCA.
"""
from __future__ import annotations

import numpy as np

SINGLE_CLASS_MODELS = {"ocsvm", "iforest", "lof", "pca_recon", "mahalanobis", "knn"}
SUPERVISED_MODELS = {"logreg", "svm", "hgb", "rf", "mlp"}
PATCH_MODELS = {"padim", "patch_knn"}


def build_preprocessor(steps, seed: int = 0):
    """Build an sklearn transformer from a YAML preprocess list:
    ['standardize'] | ['l2'] | [{'pca': 64}] | ['standardize', {'pca': 64}] | [] / ['none']."""
    from sklearn.decomposition import PCA
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import Normalizer, StandardScaler

    out = []
    for i, s in enumerate(steps or []):
        if s in ("none", None):
            continue
        if s == "standardize":
            out.append((f"std{i}", StandardScaler()))
        elif s == "l2":
            out.append((f"l2_{i}", Normalizer(norm="l2")))
        elif isinstance(s, dict) and "pca" in s:
            out.append((f"pca{i}", PCA(n_components=int(s["pca"]), random_state=seed)))
        else:
            raise ValueError(f"Unknown preprocess step: {s!r}")
    if not out:
        return None
    return Pipeline(out) if len(out) > 1 else out[0][1]


def fit_score_model(model: str, params: dict | None, preprocess,
                    X_fit: np.ndarray, y_fit: np.ndarray,
                    score_mats: list[np.ndarray], seed: int = 0):
    """Fit one detector on a category's train split and score the given matrices.

    Returns (scores_list, info) where scores_list[i] corresponds to score_mats[i]
    (higher = more anomalous) and info records the resolved hyper-parameters.
    """
    params = dict(params or {})
    y_fit = np.asarray(y_fit, dtype=int)
    X_fit = np.asarray(X_fit, dtype=np.float64)

    if model in SINGLE_CLASS_MODELS:
        Xf_raw = X_fit[y_fit == 0]                             # fit on GOOD only
    elif model in SUPERVISED_MODELS:
        Xf_raw = X_fit
    else:
        raise ValueError(f"Unknown model: {model!r}")

    prep = build_preprocessor(preprocess, seed)
    if prep is not None:
        prep.fit(Xf_raw)
        Xf = prep.transform(Xf_raw)
        mats = [prep.transform(np.asarray(X, dtype=np.float64)) for X in score_mats]
    else:
        Xf = Xf_raw
        mats = [np.asarray(X, dtype=np.float64) for X in score_mats]

    info: dict = {"model": model, "params": params, "preprocess": preprocess,
                  "n_fit": int(Xf.shape[0]), "fit_dim": int(Xf.shape[1])}

    if model == "ocsvm":
        from sklearn.svm import OneClassSVM

        nu = float(params.get("nu", 0.05))
        gamma = params.get("gamma", "scale")
        gamma = "scale" if gamma == "scale" else float(gamma)
        est = OneClassSVM(kernel="rbf", nu=nu, gamma=gamma)
        est.fit(Xf)
        score = lambda X: -est.decision_function(X)
        info["resolved"] = {"nu": nu, "gamma": gamma, "kernel": "rbf"}
    elif model == "iforest":
        from sklearn.ensemble import IsolationForest

        ms = params.get("max_samples", "auto")
        if isinstance(ms, str) and ms != "auto":
            ms = float(ms) if "." in ms else int(ms)
        est = IsolationForest(n_estimators=int(params.get("n_estimators", 300)),
                              max_samples=ms, contamination="auto",
                              random_state=seed, n_jobs=1)
        est.fit(Xf)
        score = lambda X: -est.score_samples(X)
        info["resolved"] = {"n_estimators": int(params.get("n_estimators", 300)), "max_samples": ms}
    elif model == "lof":
        from sklearn.neighbors import LocalOutlierFactor

        k = int(params.get("n_neighbors", 10))
        metric = params.get("metric", "euclidean")
        est = LocalOutlierFactor(n_neighbors=k, novelty=True, metric=metric, contamination="auto")
        est.fit(Xf)
        score = lambda X: -est.decision_function(X)
        info["resolved"] = {"n_neighbors": k, "metric": metric}
    elif model == "pca_recon":
        from sklearn.decomposition import PCA

        k = int(params.get("n_components", 32))
        k = min(k, Xf.shape[0] - 1, Xf.shape[1])
        pca = PCA(n_components=k, random_state=seed).fit(Xf)
        evr = float(pca.explained_variance_ratio_.sum())

        def score(X):
            rec = pca.inverse_transform(pca.transform(X))
            return np.mean((X - rec) ** 2, axis=1)

        info["resolved"] = {"n_components": k, "explained_var": round(evr, 4)}
    elif model == "mahalanobis":
        from sklearn.covariance import LedoitWolf

        lw = LedoitWolf().fit(Xf)
        shrinkage = float(lw.shrinkage_)
        score = lambda X: lw.mahalanobis(X)
        info["resolved"] = {"cov": "LedoitWolf(shrinkage)", "shrinkage": round(shrinkage, 4)}
    elif model == "knn":
        from sklearn.neighbors import NearestNeighbors

        k = int(params.get("k", 5))
        metric = params.get("metric", "euclidean")
        agg = params.get("agg", "mean")
        nn = NearestNeighbors(n_neighbors=k, metric=metric, n_jobs=-1).fit(Xf)

        def score(X):
            dist, _ = nn.kneighbors(X, n_neighbors=k)
            return dist.mean(axis=1) if agg == "mean" else dist.max(axis=1)

        info["resolved"] = {"k": k, "metric": metric, "agg": agg}
    elif model == "logreg":
        from sklearn.linear_model import LogisticRegression

        C = float(params.get("C", 1.0))
        cw = params.get("class_weight", None)
        # sklearn 1.10 renamed the inverse-strength parameter C -> alpha (= 1/C)
        try:
            est = LogisticRegression(alpha=1.0 / C, class_weight=cw, max_iter=2000, solver="lbfgs",
                                     random_state=seed)
        except TypeError:  # older sklearn
            est = LogisticRegression(C=C, class_weight=cw, max_iter=2000, solver="lbfgs",
                                     random_state=seed)
        est.fit(Xf, y_fit)
        score = lambda X: est.predict_proba(X)[:, 1]
        info["resolved"] = {"C": C, "alpha": 1.0 / C, "class_weight": cw, "solver": "lbfgs"}
    elif model == "svm":
        from sklearn.svm import SVC

        C = float(params.get("C", 1.0))
        gamma = params.get("gamma", "scale")
        gamma = "scale" if gamma == "scale" else float(gamma)
        cw = params.get("class_weight", None)
        est = SVC(C=C, kernel="rbf", gamma=gamma, class_weight=cw, random_state=seed)
        est.fit(Xf, y_fit)
        score = lambda X: est.decision_function(X)
        info["resolved"] = {"C": C, "gamma": gamma, "kernel": "rbf", "class_weight": cw}
    elif model == "hgb":
        from sklearn.ensemble import HistGradientBoostingClassifier

        lr = float(params.get("learning_rate", 0.05))
        mi = int(params.get("max_iter", 200))
        ml = int(params.get("max_leaf_nodes", 31))
        msl = int(params.get("min_samples_leaf", 10))
        est = HistGradientBoostingClassifier(learning_rate=lr, max_iter=mi, max_leaf_nodes=ml,
                                              min_samples_leaf=msl, early_stopping=False,
                                              random_state=seed)
        est.fit(Xf, y_fit)
        score = lambda X: est.predict_proba(X)[:, 1]
        info["resolved"] = {"learning_rate": lr, "max_iter": mi, "max_leaf_nodes": ml, "min_samples_leaf": msl}
    elif model == "rf":
        from sklearn.ensemble import RandomForestClassifier

        ne = int(params.get("n_estimators", 300))
        mf = params.get("max_features", "sqrt")
        mf = "sqrt" if mf == "sqrt" else (float(mf) if isinstance(mf, float) else mf)
        cw = params.get("class_weight", None)
        est = RandomForestClassifier(n_estimators=ne, max_features=mf, class_weight=cw,
                                     random_state=seed, n_jobs=-1)
        est.fit(Xf, y_fit)
        score = lambda X: est.predict_proba(X)[:, 1]
        info["resolved"] = {"n_estimators": ne, "max_features": mf, "class_weight": cw}
    elif model == "mlp":
        from sklearn.neural_network import MLPClassifier

        hidden = tuple(int(h) for h in params.get("hidden", [128]))
        alpha = float(params.get("alpha", 1e-4))
        mi = int(params.get("max_iter", 500))
        est = MLPClassifier(hidden_layer_sizes=hidden, alpha=alpha, max_iter=mi,
                            random_state=seed, early_stopping=False)
        est.fit(Xf, y_fit)
        score = lambda X: est.predict_proba(X)[:, 1]
        info["resolved"] = {"hidden": list(hidden), "alpha": alpha, "max_iter": mi}
    else:  # pragma: no cover
        raise ValueError(f"Unknown model: {model!r}")

    scores = [np.asarray(score(X), dtype=np.float64).reshape(-1) for X in mats]
    return scores, info