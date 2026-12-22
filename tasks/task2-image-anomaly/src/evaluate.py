"""Threshold selection, image-level binary metrics and bootstrap CIs for task2.

Conventions:
  - label 1 = bad (anomaly / positive), label 0 = good.
  - prediction = (score >= threshold).
  - Thresholds are chosen ONLY on the train-internal validation split (or from
    train-part GOOD scores for the ``good_qXX`` rule); test labels are only used
    by the final metric computation after the threshold is frozen.
"""
from __future__ import annotations

import numpy as np
from sklearn.metrics import average_precision_score, roc_auc_score

METRIC_KEYS = ["auroc", "ap", "f1", "precision", "recall", "accuracy"]


def _f1_from_counts(tp, fp, fn):
    denom = 2 * tp + fp + fn
    return (2.0 * tp / denom) if denom > 0 else 0.0


def select_threshold(val_scores, val_labels, rule: str, good_ref_scores=None) -> float:
    """Choose a decision threshold according to ``rule``.

    rule:
      - "val_f1"        : maximise F1 on validation (median of the optimal plateau)
      - "val_youden"    : maximise TPR - FPR on validation (Youden's J)
      - "good_q95"/"good_q99"/... : quantile of TRAIN-PART GOOD reference scores
      - "fixed_0.5"     : 0.5
    """
    s = np.asarray(val_scores, dtype=np.float64)
    y = np.asarray(val_labels, dtype=int)
    rule = str(rule)

    if rule == "fixed_0.5":
        return 0.5
    if rule.startswith("good_q"):
        if good_ref_scores is None:
            raise ValueError("good_q rule requires good_ref_scores (train-part GOOD scores)")
        q = float(rule[len("good_q"):]) / 100.0
        return float(np.quantile(np.asarray(good_ref_scores, dtype=np.float64), q))

    cands = np.unique(s)
    if len(cands) == 0:
        raise ValueError("empty validation scores")
    if len(cands) == 1:
        return float(cands[0])

    n_pos = int(y.sum())
    n_neg = int(len(y) - n_pos)

    if rule == "val_f1":
        best = -1.0
        vals = np.empty(len(cands))
        for i, t in enumerate(cands):
            pred = s >= t
            tp = int((pred & (y == 1)).sum())
            fp = int((pred & (y == 0)).sum())
            fn = n_pos - tp
            vals[i] = _f1_from_counts(tp, fp, fn)
        best = float(vals.max())
        plateau = cands[vals >= best - 1e-12]
        return float(np.median(plateau))

    if rule == "val_youden":
        vals = np.empty(len(cands))
        for i, t in enumerate(cands):
            pred = s >= t
            tpr = float((pred & (y == 1)).sum()) / max(n_pos, 1)
            fpr = float((pred & (y == 0)).sum()) / max(n_neg, 1)
            vals[i] = tpr - fpr
        best = float(vals.max())
        plateau = cands[vals >= best - 1e-12]
        return float(np.median(plateau))

    raise ValueError(f"Unknown threshold rule: {rule!r}")


def binary_metrics(scores, labels, threshold: float) -> dict:
    """Image-level binary metrics at a fixed threshold (label 1 = bad = positive)."""
    s = np.asarray(scores, dtype=np.float64)
    y = np.asarray(labels, dtype=int)
    pred = (s >= threshold).astype(int)
    tp = int(((pred == 1) & (y == 1)).sum())
    fp = int(((pred == 1) & (y == 0)).sum())
    fn = int(((pred == 0) & (y == 1)).sum())
    tn = int(((pred == 0) & (y == 0)).sum())
    n = int(len(y))
    both = 0 < int(y.sum()) < n
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = _f1_from_counts(tp, fp, fn)
    return {
        "auroc": float(roc_auc_score(y, s)) if both else float("nan"),
        "ap": float(average_precision_score(y, s)) if int(y.sum()) > 0 else float("nan"),
        "f1": float(f1),
        "precision": float(precision),
        "recall": float(recall),
        "accuracy": float((tp + tn) / n) if n else float("nan"),
        "threshold": float(threshold),
        "n": n,
        "n_pos": int(y.sum()),
        "confusion": {"tn": tn, "fp": fp, "fn": fn, "tp": tp},
    }


def macro_average(per_cat: dict, cats: list[str]) -> dict:
    out = {}
    for k in METRIC_KEYS:
        vals = [per_cat[c][k] for c in cats]
        out[k] = float(np.mean(vals))
    return out


def bootstrap_ci(per_cat_scores: dict, per_cat_labels: dict, thresholds: dict,
                 cats: list[str], n_boot: int = 1000, seed: int = 0) -> dict:
    """Stratified bootstrap 95% CI (post-hoc analysis) of AUROC/AP/F1, per category + macro.

    Within each category, positives and negatives are resampled with replacement
    (counts kept fixed); macro metrics are averaged over categories per resample.
    """
    rng = np.random.RandomState(seed)
    draws = {c: {"auroc": np.empty(n_boot), "ap": np.empty(n_boot), "f1": np.empty(n_boot)} for c in cats}
    macro_draws = {"auroc": np.empty(n_boot), "ap": np.empty(n_boot), "f1": np.empty(n_boot)}

    for c in cats:
        s = np.asarray(per_cat_scores[c], dtype=np.float64)
        y = np.asarray(per_cat_labels[c], dtype=int)
        t = float(thresholds[c])
        pos = np.where(y == 1)[0]
        neg = np.where(y == 0)[0]
        for b in range(n_boot):
            idx = np.concatenate([rng.choice(pos, size=len(pos), replace=True),
                                  rng.choice(neg, size=len(neg), replace=True)])
            sb, yb = s[idx], y[idx]
            pred = (sb >= t).astype(int)
            tp = int(((pred == 1) & (yb == 1)).sum())
            fp = int(((pred == 1) & (yb == 0)).sum())
            fn = int(((pred == 0) & (yb == 1)).sum())
            draws[c]["auroc"][b] = roc_auc_score(yb, sb)
            draws[c]["ap"][b] = average_precision_score(yb, sb)
            draws[c]["f1"][b] = _f1_from_counts(tp, fp, fn)

    for k in ("auroc", "ap", "f1"):
        macro_draws[k] = np.mean([draws[c][k] for c in cats], axis=0)

    def ci(arr):
        return [round(float(np.percentile(arr, 2.5)), 4), round(float(np.percentile(arr, 97.5)), 4)]

    return {
        "n_boot": n_boot,
        "method": "stratified bootstrap within category (pos/neg counts fixed), percentile 95% CI",
        "note": "post-hoc analysis on the frozen test predictions; not used for any tuning",
        "per_category": {c: {k: ci(draws[c][k]) for k in ("auroc", "ap", "f1")} for c in cats},
        "macro": {k: ci(macro_draws[k]) for k in ("auroc", "ap", "f1")},
    }