"""Generate the final report figures for task1-cluster (vector PDF).

Usage (from task dir):
    python -m src.make_figures [--final-config e2_dinov2_vitb14_kmeans]

Reads results/*/metrics.json and the cached features under data/processed/task1/,
writes PDFs into report/figures/task1/:
  fig_feature_comparison.pdf    E0/E1/E2 feature representations (KMeans)
  fig_algorithm_comparison.pdf  E3 clustering algorithms on DINOv2 ViT-B/14
  fig_ablation.pdf              E4 ablations / fusion
  fig_confusion_matrix.pdf      confusion matrix of the final experiment
  fig_tsne.pdf                  2-panel t-SNE (predicted clusters vs true classes)
"""
from __future__ import annotations

import argparse
import csv
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from .paths import REPORT_FIG_DIR, RESULTS_DIR  # noqa: E402
from .summarize import load_results, short_algo, short_feature, short_preprocess  # noqa: E402

plt.rcParams.update({
    "font.size": 8,
    "axes.titlesize": 8.5,
    "axes.labelsize": 8,
    "xtick.labelsize": 7.5,
    "ytick.labelsize": 7.5,
    "legend.fontsize": 7,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.03,
})

# display labels for the feature-comparison figure (ordered top to bottom)
FEATURE_ORDER = [
    ("e0_pixel32_l2_kmeans", "Pixel 32×32, L2 (E0)"),
    ("e0_pixel32_pca50_kmeans", "Pixel 32×32, PCA50 (E0)"),
    ("e1_colorhist_kmeans", "Color hist (E1)"),
    ("e1_hog_kmeans", "HOG (E1)"),
    ("e1_lbp_kmeans", "LBP (E1)"),
    ("e1_glcm_kmeans", "GLCM (E1)"),
    ("e1_gabor_kmeans", "Gabor (E1)"),
    ("e1_handcrafted_kmeans", "Handcrafted concat (E1)"),
    ("e2_resnet50_kmeans", "ResNet-50 (E2)"),
    ("e2_convnext_tiny_kmeans", "ConvNeXt-Tiny (E2)"),
    ("e2_vit_b16_kmeans", "ViT-B/16 (E2)"),
    ("e2_clip_vitb16_kmeans", "CLIP ViT-B/16 (E2)"),
    ("e2_dinov2_vits14_kmeans", "DINOv2 ViT-S/14 (E2)"),
    ("e2_dinov2_vitb14_kmeans", "DINOv2 ViT-B/14 (E2)"),
]

ALGO_ORDER = [
    ("e2_dinov2_vitb14_kmeans", "KMeans"),
    ("e3_dinov2_gmm_diag", "GMM (diag, 768d)"),
    ("e3_dinov2_gmm_full_pca64_nowhiten", "GMM (full, PCA64)"),
    ("e3_dinov2_gmm_full_pca64", "GMM (full, PCAW64)"),
    ("e3_dinov2_agglomerative_ward", "Agglom. ward"),
    ("e3_dinov2_agglomerative_average_cosine", "Agglom. average/cos"),
    ("e3_dinov2_spectral_rbf", "Spectral RBF"),
    ("e3_dinov2_spectral_nn", "Spectral kNN15"),
    ("e3_dinov2_overcluster18_ward_merge", "OverKMeans18+Ward"),
]

ABLATION_ORDER = [
    ("e2_dinov2_vitb14_kmeans", "Baseline: L2+KMeans"),
    ("e4_dinov2_nol2_kmeans", "No L2"),
    ("e4_dinov2_center_l2_kmeans", "Center+L2"),
    ("e4_dinov2_pca64_l2_kmeans", "PCA64+L2"),
    ("e4_dinov2_pca128_l2_kmeans", "PCA128+L2"),
    ("e4_dinov2_pca64_whiten_kmeans", "PCAW64"),
    ("e4_dinov2_pca128_whiten_kmeans", "PCAW128"),
    ("e4_fusion_dinov2_clip_l2_kmeans", "+CLIP (L2 concat)"),
    ("e4_fusion_dinov2_clip_pca128_whiten_kmeans", "+CLIP, PCAW128"),
    ("e4_fusion_dinov2_resnet50_l2_kmeans", "+ResNet-50 (L2 concat)"),
]

FAMILY_COLORS = {"e0": "#9e9e9e", "e1": "#4c72b0", "e2": "#dd8452"}


def _by_name(results: list[dict]) -> dict[str, dict]:
    return {d["config"].get("name", d["exp_id"]): d for d in results}


def _bar_panels(ax_list, rows, metrics: tuple[str, ...], title_extra: str = ""):
    """rows: list of (display_label, metrics_dict, color). One horizontal bar panel per metric."""
    labels = [r[0] for r in rows]
    y = np.arange(len(rows))[::-1]
    for ax, m in zip(ax_list, metrics):
        vals = np.array([r[1]["metrics"][m] for r in rows], dtype=float)
        stds = np.array([r[1]["metrics"].get(f"{m}_std", 0.0) or 0.0 for r in rows], dtype=float)
        colors = [r[2] for r in rows]
        ax.barh(y, vals, xerr=stds, color=colors, height=0.72,
                error_kw={"elinewidth": 0.8, "capsize": 1.5, "ecolor": "#333333"})
        ax.set_yticks(y)
        ax.set_yticklabels(labels)
        ax.set_title(m.upper() if m in ("acc", "nmi", "ari") else m.replace("_", " ").title())
        ax.grid(axis="x", color="#e0e0e0", linewidth=0.6)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    return y


def fig_feature_comparison(res: dict[str, dict], out_path):
    rows = []
    for name, lab in FEATURE_ORDER:
        if name in res:
            rows.append((lab, res[name], FAMILY_COLORS[name[:2]]))
    fig, axes = plt.subplots(1, 3, figsize=(7.05, 3.6), sharey=True,
                             gridspec_kw={"width_ratios": [2.3, 1.25, 1.25]})
    _bar_panels(axes, rows, ("acc", "nmi", "ari"))
    lo = min(r[1]["metrics"]["acc"] for r in rows)
    axes[0].set_xlim(max(0.0, min(0.8, round(lo - 0.05, 2))), 1.005)
    for ax in axes[1:]:
        ax.set_xlim(0, 1.005)
    axes[0].set_xlabel("ACC (Hungarian)")
    axes[1].set_xlabel("NMI")
    axes[2].set_xlabel("ARI")
    from matplotlib.patches import Patch
    handles = [Patch(color=FAMILY_COLORS["e0"], label="E0 pixel"),
               Patch(color=FAMILY_COLORS["e1"], label="E1 classical"),
               Patch(color=FAMILY_COLORS["e2"], label="E2 pretrained deep")]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False,
               bbox_to_anchor=(0.5, -0.02))
    fig.tight_layout(w_pad=0.6, rect=(0, 0.04, 1, 1))
    fig.savefig(out_path)
    plt.close(fig)


def fig_algo_comparison(res: dict[str, dict], out_path):
    rows = []
    for name, lab in ALGO_ORDER:
        if name in res:
            rows.append((lab, res[name], "#4c72b0" if name == "e2_dinov2_vitb14_kmeans" else "#dd8452"))
    fig, axes = plt.subplots(1, 3, figsize=(7.05, 2.6), sharey=True,
                             gridspec_kw={"width_ratios": [1.9, 1.15, 1.15]})
    _bar_panels(axes, rows, ("acc", "nmi", "ari"))
    lo = min(r[1]["metrics"]["acc"] for r in rows)
    axes[0].set_xlim(max(0.0, min(0.8, round(lo - 0.05, 2))), 1.005)
    for ax in axes[1:]:
        ax.set_xlim(0, 1.005)
    axes[0].set_xlabel("ACC (Hungarian)")
    axes[1].set_xlabel("NMI")
    axes[2].set_xlabel("ARI")
    fig.tight_layout(w_pad=0.6)
    fig.savefig(out_path)
    plt.close(fig)


def fig_ablation(res: dict[str, dict], out_path):
    rows = []
    for name, lab in ABLATION_ORDER:
        if name in res:
            rows.append((lab, res[name], "#4c72b0" if name == "e2_dinov2_vitb14_kmeans" else "#55a868"))
    fig, axes = plt.subplots(1, 2, figsize=(7.05, 2.6), sharey=True,
                             gridspec_kw={"width_ratios": [2.1, 1.3]})
    _bar_panels(axes, rows, ("acc", "silhouette"))
    lo = min(r[1]["metrics"]["acc"] for r in rows)
    axes[0].set_xlim(max(0.0, min(0.8, round(lo - 0.05, 2))), 1.005)
    axes[0].set_xlabel("ACC (Hungarian)")
    axes[1].set_xlabel("Silhouette (cosine)")
    fig.tight_layout(w_pad=0.6)
    fig.savefig(out_path)
    plt.close(fig)


def fig_confusion(res: dict[str, dict], final_name: str, out_path):
    d = res[final_name]
    conf = np.array(d["confusion_matrix"], dtype=float)
    clusters = d["confusion_matrix_rows_clusters"]
    classes = d["confusion_matrix_cols_classes"]
    mapping = d["label_mapping"]  # str(cluster) -> class
    # reorder rows so that row i is the class assigned to that cluster (diagonal = correct)
    order = sorted(range(len(clusters)), key=lambda i: classes.index(mapping[str(clusters[i])]))
    M = conf[order]
    row_labels = [f"{mapping[str(clusters[i])]}\n(cluster {clusters[i]})" for i in order]
    fig, ax = plt.subplots(figsize=(3.7, 3.2))
    im = ax.imshow(M, cmap="Blues", vmin=0, vmax=max(M.max(), 1))
    ax.set_xticks(range(len(classes)))
    ax.set_xticklabels(classes, rotation=30, ha="right")
    ax.set_yticks(range(len(row_labels)))
    ax.set_yticklabels(row_labels, fontsize=6.8)
    ax.set_xlabel("True class")
    ax.set_ylabel("Assigned class (Hungarian mapping)")
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            v = int(M[i, j])
            ax.text(j, i, str(v), ha="center", va="center", fontsize=7,
                    color="white" if v > M.max() * 0.6 else "black")
    for spine in ax.spines.values():
        spine.set_visible(False)
    cb = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.03)
    cb.ax.tick_params(labelsize=7)
    cb.outline.set_visible(False)
    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)


def fig_tsne(res: dict[str, dict], final_name: str, out_path, feature="dinov2_vitb14"):
    from sklearn.manifold import TSNE

    from . import data
    from .features import get_feature

    d = res[final_name]
    X, _ = get_feature(feature, verbose=False)
    X = X / (np.linalg.norm(X, axis=1, keepdims=True) + 1e-12)
    emb = TSNE(n_components=2, perplexity=30, init="pca", learning_rate="auto",
               random_state=0).fit_transform(X)
    # representative-seed cluster assignment saved by src.run
    with open(RESULTS_DIR / d["exp_id"] / "cluster_assignments.csv", encoding="utf-8") as f:
        pred = np.array([int(row["cluster"]) for row in csv.DictReader(f)])
    y_true = np.array(data.load_labels())
    mapping = d["label_mapping"]
    classes = sorted(set(y_true))
    cmap = plt.get_cmap("tab10")

    fig, axes = plt.subplots(1, 2, figsize=(7.05, 3.3), sharex=True, sharey=True)
    ax = axes[0]
    for k in sorted(set(pred)):
        m = pred == k
        col = cmap(classes.index(mapping[str(k)]))
        ax.scatter(emb[m, 0], emb[m, 1], s=9, color=col, alpha=0.85,
                   label=f"C{k}→{mapping[str(k)]}", linewidths=0)
    ax.set_title("(a) Predicted clusters (KMeans)")
    ax.legend(loc="center left", bbox_to_anchor=(1.0, 0.5), frameon=False, fontsize=6.2,
              handletextpad=0.2, markerscale=1.4)
    ax = axes[1]
    for i, c in enumerate(classes):
        m = y_true == c
        ax.scatter(emb[m, 0], emb[m, 1], s=9, color=cmap(i), alpha=0.85, label=c, linewidths=0)
    ax.set_title("(b) True classes (post-hoc, eval only)")
    ax.legend(loc="center left", bbox_to_anchor=(1.0, 0.5), frameon=False, fontsize=6.2,
              handletextpad=0.2, markerscale=1.4)
    for ax in axes:
        ax.set_xticks([])
        ax.set_yticks([])
        for s in ax.spines.values():
            s.set_visible(False)
    fig.tight_layout(w_pad=0.6)
    fig.savefig(out_path)
    plt.close(fig)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Generate task1 report figures")
    ap.add_argument("--final-config", default="e2_dinov2_vitb14_kmeans")
    args = ap.parse_args(argv)

    REPORT_FIG_DIR.mkdir(parents=True, exist_ok=True)
    results = load_results()
    res = _by_name(results)
    if args.final_config not in res:
        raise SystemExit(f"final config {args.final_config!r} not found in results")

    fig_feature_comparison(res, REPORT_FIG_DIR / "fig_feature_comparison.pdf")
    fig_algo_comparison(res, REPORT_FIG_DIR / "fig_algorithm_comparison.pdf")
    fig_ablation(res, REPORT_FIG_DIR / "fig_ablation.pdf")
    fig_confusion(res, args.final_config, REPORT_FIG_DIR / "fig_confusion_matrix.pdf")
    fig_tsne(res, args.final_config, REPORT_FIG_DIR / "fig_tsne.pdf")
    print("figures written to", REPORT_FIG_DIR)
    for p in sorted(REPORT_FIG_DIR.glob("fig_*.pdf")):
        print(" -", p.name, f"{p.stat().st_size/1024:.1f} KB")


if __name__ == "__main__":
    main()