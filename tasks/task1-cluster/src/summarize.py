"""Aggregate all task1-cluster experiment results into markdown + CSV tables.

Usage (from task dir):  python -m src.summarize
Outputs: figures/summary_table.md, figures/summary_table.csv
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

from .paths import FIGURES_DIR, RESULTS_DIR


def _feature_label(spec) -> str:
    if isinstance(spec, str):
        return spec
    if isinstance(spec, dict) and "name" in spec:
        p = spec.get("params") or {}
        if spec["name"] == "pixel":
            return f"pixel{ p.get('size', 32) }"
        return spec["name"] + (f"[{','.join(f'{k}={v}' for k, v in p.items())}]" if p else "")
    if isinstance(spec, dict) and "fusion" in spec:
        return "+".join(spec["fusion"]) + f"({spec.get('mode', 'l2_concat')})"
    return str(spec)


def _preprocess_label(steps) -> str:
    if not steps:
        return "-"
    out = []
    for s in steps:
        if isinstance(s, str):
            out.append({"l2": "L2", "standardize": "Std", "center": "Center"}.get(s, s))
        elif isinstance(s, dict) and "pca" in s:
            out.append(f"PCA{int(s['pca'])}")
        elif isinstance(s, dict) and "pca_whiten" in s:
            out.append(f"PCAW{int(s['pca_whiten'])}")
        else:
            out.append(str(s))
    return "->".join(out)


def _algo_label(model: str, params: dict) -> str:
    params = params or {}
    if model == "kmeans":
        return f"KMeans(n_init={params.get('n_init', 20)})"
    if model == "gmm":
        return f"GMM-{params.get('covariance_type', 'full')}"
    if model == "agglomerative":
        return f"Agglom({params.get('linkage', 'ward')},{params.get('metric', 'euclidean')})"
    if model == "spectral":
        aff = params.get("affinity", "rbf")
        if aff == "nearest_neighbors":
            return f"Spectral-kNN({params.get('n_neighbors', 10)})"
        return "Spectral-RBF"
    if model == "kmeans_overcluster_merge":
        return f"OverKMeans(k={params.get('k_over', 18)})+WardMerge"
    return model


def short_feature(d: dict) -> str:
    return _feature_label(d["config"]["feature"])


def short_preprocess(d: dict) -> str:
    return _preprocess_label(d["config"].get("preprocess", []))


def short_algo(d: dict) -> str:
    return _algo_label(d["config"]["model"], d["config"].get("key_hyperparams", {}))


def load_results() -> list[dict]:
    rows = []
    for m in RESULTS_DIR.glob("*/metrics.json"):
        try:
            rows.append(json.loads(m.read_text(encoding="utf-8")))
        except Exception as e:  # pragma: no cover
            print(f"[warn] skip {m}: {e}")
    rows.sort(key=lambda r: (r.get("created_at", ""), r["exp_id"]))
    return rows


def to_rows(results: list[dict]) -> list[dict]:
    out = []
    for d in results:
        m = d["metrics"]
        out.append({
            "exp_id": d["exp_id"],
            "config_name": d["config"].get("name", ""),
            "feature": short_feature(d),
            "preprocess": short_preprocess(d),
            "algorithm": short_algo(d),
            "dim": d["config"].get("feature_dim_clustered", ""),
            "n_seeds": m.get("n_seeds", 1),
            "acc": m["acc"], "acc_std": m["acc_std"],
            "nmi": m["nmi"], "nmi_std": m["nmi_std"],
            "ari": m["ari"], "ari_std": m["ari_std"],
            "silhouette": m["silhouette"], "silhouette_std": m["silhouette_std"],
            "calinski_harabasz": m["calinski_harabasz"], "calinski_harabasz_std": m["calinski_harabasz_std"],
            "davies_bouldin": m["davies_bouldin"], "davies_bouldin_std": m["davies_bouldin_std"],
            "stability_ari": m.get("stability_ari"),
            "runtime_sec": d.get("runtime_sec", ""),
        })
    return out


def fmt(v, nd=4):
    return "" if v is None else f"{v:.{nd}f}"


def markdown_table(rows: list[dict]) -> str:
    head = ("| exp_id | config | feature | preprocess | algorithm | dim | ACC | NMI | ARI | Silhouette | CH | DB | stability |\n"
            "|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    lines = [head]
    for r in rows:
        lines.append("| {exp_id} | {config_name} | {feature} | {preprocess} | {algorithm} | {dim} | "
                     "{acc} | {nmi} | {ari} | {sil} | {ch} | {db} | {stab} |".format(
                         exp_id=r["exp_id"], config_name=r["config_name"], feature=r["feature"],
                         preprocess=r["preprocess"], algorithm=r["algorithm"], dim=r["dim"],
                         acc=fmt(r["acc"]), nmi=fmt(r["nmi"]), ari=fmt(r["ari"]),
                         sil=fmt(r["silhouette"]), ch=f"{r['calinski_harabasz']:.1f}",
                         db=fmt(r["davies_bouldin"]),
                         stab="" if r["stability_ari"] is None else fmt(r["stability_ari"])))
    return "\n".join(lines)


def main() -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    results = load_results()
    rows = to_rows(results)
    md = markdown_table(rows)
    (FIGURES_DIR / "summary_table.md").write_text(md + "\n", encoding="utf-8")
    with open(FIGURES_DIR / "summary_table.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(md)
    print(f"\n[summarize] {len(rows)} experiments -> {FIGURES_DIR / 'summary_table.md'}")


if __name__ == "__main__":
    main()