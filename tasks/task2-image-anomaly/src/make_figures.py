"""Generate the final report figures for task2-image-anomaly (vector PDF).

Usage (from task dir):
    python -m src.make_figures [--final-config e2_dinov2_vitb14_logreg]

Reads results/*/metrics.json (+ representative-seed predictions.csv) and the raw
images under data/raw/DM_2026_Dataset/Image_Anomaly_Detection/, writes PDFs into
report/figures/task2/:
  fig_method_comparison.pdf     representative methods across E0-E3 (macro AUROC / AP)
  fig_classical_features.pdf    E0 classical features (single blocks + concat) with OCSVM
  fig_backbone_comparison.pdf   6 deep backbones x {Mahalanobis, LogReg} (AUROC / AP)
  fig_ablation.pdf              E4 ablations vs baseline (AUROC / AP / F1)
  fig_confusion_matrix.pdf      final config per-category confusion matrices (rep. seed)
  fig_score_distribution.pdf    final config test score distributions + threshold
  fig_misclassified.pdf         final config misclassified test images (rep. seed)
"""
from __future__ import annotations

import argparse
import csv
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from .paths import REPORT_FIG_DIR, RESULTS_DIR, anomaly_dir  # noqa: E402
from .summarize import load_results  # noqa: E402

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

GROUP_COLORS = {"E0": "#9e9e9e", "E1": "#4c72b0", "E2": "#dd8452", "E3": "#55a868", "E4": "#8172b3"}
CAT_COLORS = {"hazelnut": "#4c72b0", "zipper": "#dd8452"}

# representative methods shown in fig_method_comparison (top to bottom)
METHOD_ORDER = [
    ("e0_classical_ocsvm", "Classical 1693d + OCSVM (E0)"),
    ("e0_classical_iforest", "Classical 1693d + IForest (E0)"),
    ("e0_classical_lof", "Classical 1693d + LOF (E0)"),
    ("e0_classical_pca_recon", "Classical 1693d + PCA recon (E0)"),
    ("e1_dinov2_vitb14_mahalanobis", "DINOv2 ViT-B/14 + Mahalanobis (E1)"),
    ("e1_dinov2_vitb14_knn", "DINOv2 ViT-B/14 + kNN (E1)"),
    ("e1_dinov2_vitb14_pca_recon", "DINOv2 ViT-B/14 + PCA recon (E1)"),
    ("e1_dinov2_vitb14_iforest", "DINOv2 ViT-B/14 + IForest (E1)"),
    ("e2_classical_logreg", "Classical 1693d + LogReg (E2)"),
    ("e2_dinov2_vitb14_logreg", "DINOv2 ViT-B/14 + LogReg (E2)"),
    ("e2_dinov2_vitb14_svm", "DINOv2 ViT-B/14 + RBF-SVC (E2)"),
    ("e2_dinov2_vitb14_hgb", "DINOv2 ViT-B/14 + HistGB (E2)"),
    ("e2_dinov2_vitb14_rf", "DINOv2 ViT-B/14 + RF (E2)"),
    ("e2_dinov2_vitb14_mlp", "DINOv2 ViT-B/14 + MLP (E2)"),
    ("e3_resnet18_finetune", "ResNet-18 fine-tune, per-cat (E3)"),
    ("e3_resnet18_finetune_joint", "ResNet-18 fine-tune, joint (E3)"),
    ("e3_padim_dinov2_vitb14", "PaDiM on DINOv2 patches (E3)"),
    ("e3_patchknn_dinov2_vitb14", "PatchCore-lite on DINOv2 patches (E3)"),
]

CLASSICAL_ORDER = [
    ("e0_colorhist_ocsvm", "colorhist (288d)"),
    ("e0_hog_ocsvm", "HOG (1296d)"),
    ("e0_lbp_ocsvm", "LBP (40d)"),
    ("e0_glcm_ocsvm", "GLCM (18d)"),
    ("e0_gabor_ocsvm", "Gabor (48d)"),
    ("e0_classical_ocsvm", "concat classical (1693d)"),
]

BACKBONES = [
    ("resnet50", "ResNet-50"),
    ("convnext_tiny", "ConvNeXt-Tiny"),
    ("vit_b16", "ViT-B/16"),
    ("clip_vitb16", "CLIP ViT-B/16"),
    ("dinov2_vits14", "DINOv2 ViT-S/14"),
    ("dinov2_vitb14", "DINOv2 ViT-B/14"),
]

ABLATION_ORDER = [
    ("e2_dinov2_vitb14_logreg", "Baseline: DINOv2 + LogReg"),
    ("e4_dinov2_vitb14_logreg_aug", "+ flip augmentation (train)"),
    ("e4_dinov2_vitb14_logreg_tta", "+ TTA (orig/hflip/vflip)"),
    ("e4_dinov2_vitb14_logreg_aug_tta", "+ aug + TTA"),
    ("e4_dinov2_vitb14_logreg_raw", "Raw features (no scaling)"),
    ("e4_dinov2_vitb14_logreg_l2", "L2 norm instead of Std"),
    ("e4_dinov2_vitb14_logreg_thr_youden", "Threshold: val Youden"),
    ("e4_dinov2_vitb14_logreg_thr_goodq95", "Threshold: good q95"),
    ("e4_dinov2_vitb14_logreg_thr_goodq99", "Threshold: good q99"),
    ("e4_fusion_dinov2_resnet50_logreg", "Feature fusion +ResNet-50"),
    ("e4_fusion_score_mahalanobis_logreg", "Score fusion Mahalanobis+LogReg"),
    ("e1_dinov2_vitb14_mahalanobis", "Mahalanobis baseline (E1)"),
    ("e4_dinov2_vitb14_mahalanobis_aug_tta", "Mahalanobis + aug + TTA"),
    ("e3_resnet18_finetune", "ResNet-18 FT baseline (E3)"),
    ("e4_resnet18_finetune_noaug", "ResNet-18 FT, no aug"),
]


def _by_name(results: list[dict]) -> dict[str, dict]:
    return {d["config"].get("name", d["exp_id"]): d for d in results}


def _metric(d: dict, key: str, where: str = "macro") -> tuple[float, float]:
    m = d["metrics"]["macro"] if where == "macro" else d["metrics"]["per_category"][where]
    return float(m[key]), float(m.get(f"{key}_std", 0.0) or 0.0)


def _hbar_panels(ax_list, rows, metrics: tuple[str, ...], xlim=None):
    """rows: list of (display_label, mean, std, color). One horizontal bar panel per metric."""
    labels = [r[0] for r in rows]
    y = np.arange(len(rows))[::-1]
    for ax, (mkey, xlabel) in zip(ax_list, metrics):
        vals = np.array([r[1] for r in rows], dtype=float)
        stds = np.array([r[2] for r in rows], dtype=float)
        colors = [r[3] for r in rows]
        ax.barh(y, vals, xerr=stds, color=colors, height=0.72,
                error_kw={"elinewidth": 0.8, "capsize": 1.5, "ecolor": "#333333"})
        ax.set_yticks(y)
        ax.set_yticklabels(labels)
        ax.set_xlabel(xlabel)
        ax.grid(axis="x", color="#e0e0e0", linewidth=0.6)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        if xlim is not None:
            ax.set_xlim(*xlim)
        else:
            lo = float(np.nanmin(vals - stds))
            ax.set_xlim(max(0.0, min(0.9, np.floor((lo - 0.02) * 50) / 50)), 1.005)
    return y


def fig_method_comparison(res: dict[str, dict], out_path):
    rows_auroc, rows_ap = [], []
    labels = []
    for name, lab in METHOD_ORDER:
        d = res.get(name)
        if d is None:
            continue
        g = d["config"].get("group", "E0")
        col = GROUP_COLORS.get(g, "#888888")
        a, sa = _metric(d, "auroc")
        p, sp = _metric(d, "ap")
        rows_auroc.append((lab, a, sa, col))
        rows_ap.append((lab, p, sp, col))
        labels.append(lab)
    y = np.arange(len(labels))[::-1]
    fig, axes = plt.subplots(1, 2, figsize=(7.05, 0.195 * len(labels) + 0.9), sharey=True,
                             gridspec_kw={"width_ratios": [1.35, 1.0]})
    panels = [("auroc", rows_auroc, "Macro AUROC"), ("ap", rows_ap, "Macro AP (average precision)")]
    for ax, (mkey, rows, xlabel) in zip(axes, panels):
        vals = np.array([r[1] for r in rows], dtype=float)
        stds = np.array([r[2] for r in rows], dtype=float)
        ax.barh(y, vals, xerr=stds, color=[r[3] for r in rows], height=0.72,
                error_kw={"elinewidth": 0.8, "capsize": 1.5, "ecolor": "#333333"})
        for yi, v, s in zip(y, vals, stds):
            ax.text(min(v + s + 0.012, 1.04), yi, f"{v:.3f}", va="center", fontsize=6.2, color="#222222")
        ax.set_xlim(0.0, 1.12)
        ax.set_xlabel(xlabel)
        ax.grid(axis="x", color="#e0e0e0", linewidth=0.6)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    axes[0].set_yticks(y)
    axes[0].set_yticklabels(labels)
    from matplotlib.patches import Patch
    handles = [Patch(color=GROUP_COLORS[g], label=lab) for g, lab in (
        ("E0", "E0 classical, single-class"), ("E1", "E1 deep embedding, single-class"),
        ("E2", "E2 deep embedding, supervised"), ("E3", "E3 fine-tune / patch models"))]
    fig.legend(handles=handles, loc="lower center", ncol=4, frameon=False, fontsize=6.4,
               bbox_to_anchor=(0.5, -0.015), handlelength=1.2, columnspacing=1.0)
    fig.tight_layout(w_pad=0.8, rect=(0, 0.03, 1, 1))
    fig.savefig(out_path)
    plt.close(fig)


def fig_classical_features(res: dict[str, dict], out_path):
    rows_a, rows_p, labels = [], [], []
    for name, lab in CLASSICAL_ORDER:
        d = res.get(name)
        if d is None:
            continue
        a, sa = _metric(d, "auroc")
        p, sp = _metric(d, "ap")
        col = "#4c72b0" if name == "e0_classical_ocsvm" else "#9e9e9e"
        rows_a.append((lab, a, sa, col))
        rows_p.append((lab, p, sp, col))
        labels.append(lab)
    y = np.arange(len(labels))[::-1]
    fig, axes = plt.subplots(1, 2, figsize=(5.0, 1.85), sharey=True,
                             gridspec_kw={"width_ratios": [1.3, 1.0]})
    for ax, rows, xlabel in ((axes[0], rows_a, "Macro AUROC"), (axes[1], rows_p, "Macro AP")):
        vals = np.array([r[1] for r in rows])
        stds = np.array([r[2] for r in rows])
        ax.barh(y, vals, xerr=stds, color=[r[3] for r in rows], height=0.68,
                error_kw={"elinewidth": 0.8, "capsize": 1.5, "ecolor": "#333333"})
        for yi, v, s in zip(y, vals, stds):
            ax.text(min(v + s + 0.015, 1.09), yi, f"{v:.3f}", va="center", fontsize=6.2)
        ax.set_xlim(0, 1.17)
        ax.set_xlabel(xlabel)
        ax.grid(axis="x", color="#e0e0e0", linewidth=0.6)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    axes[0].set_yticks(y)
    axes[0].set_yticklabels(labels)
    fig.tight_layout(w_pad=0.6)
    fig.savefig(out_path)
    plt.close(fig)


def fig_backbone_comparison(res: dict[str, dict], out_path):
    labels = []
    maha_a, maha_p, lr_a, lr_p = [], [], [], []
    lr_sa, lr_sp, ma_sa, ma_sp = [], [], [], []
    for key, lab in BACKBONES:
        dm, dl = res.get(f"e1_{key}_mahalanobis"), res.get(f"e2_{key}_logreg")
        if dm is None or dl is None:
            continue
        labels.append(lab)
        a, s = _metric(dm, "auroc"); maha_a.append(a); ma_sa.append(s)
        p, s = _metric(dm, "ap"); maha_p.append(p); ma_sp.append(s)
        a, s = _metric(dl, "auroc"); lr_a.append(a); lr_sa.append(s)
        p, s = _metric(dl, "ap"); lr_p.append(p); lr_sp.append(s)
    x = np.arange(len(labels))
    w = 0.36
    fig, axes = plt.subplots(1, 2, figsize=(7.05, 2.4), sharey=True)
    for ax, (va, ea, vb, eb, xlabel) in zip(axes, [
        (maha_a, ma_sa, lr_a, lr_sa, "Macro AUROC"),
        (maha_p, ma_sp, lr_p, lr_sp, "Macro AP"),
    ]):
        ax.bar(x - w / 2, va, width=w, yerr=ea, color="#4c72b0", label="Mahalanobis (single-class)",
               error_kw={"elinewidth": 0.8, "capsize": 1.5, "ecolor": "#333333"})
        ax.bar(x + w / 2, vb, width=w, yerr=eb, color="#dd8452", label="LogReg (supervised)",
               error_kw={"elinewidth": 0.8, "capsize": 1.5, "ecolor": "#333333"})
        ax.set_xticks(x)
        ax.set_xticklabels(labels, rotation=25, ha="right")
        ax.set_ylim(0.0, 1.05)
        ax.set_xlabel(xlabel)
        ax.grid(axis="y", color="#e0e0e0", linewidth=0.6)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    axes[0].legend(loc="upper center", bbox_to_anchor=(0.5, 1.12), ncol=2, frameon=False, fontsize=6.6)
    fig.tight_layout(w_pad=0.8, rect=(0, 0, 1, 0.93))
    fig.savefig(out_path)
    plt.close(fig)


def fig_ablation(res: dict[str, dict], out_path):
    rows = {k: [] for k in ("auroc", "ap", "f1")}
    labels = []
    for name, lab in ABLATION_ORDER:
        d = res.get(name)
        if d is None:
            continue
        color = "#4c72b0" if name.startswith("e2_") else ("#9e9e9e" if name.startswith("e1_") else
                  ("#55a868" if name.startswith("e3_") else "#8172b3"))
        labels.append(lab)
        for k in rows:
            v, s = _metric(d, k)
            rows[k].append((lab, v, s, color))
    y = np.arange(len(labels))[::-1]
    fig, axes = plt.subplots(1, 3, figsize=(7.05, 0.2 * len(labels) + 0.75), sharey=True,
                             gridspec_kw={"width_ratios": [1.15, 1.0, 1.0]})
    for ax, (k, xlabel) in zip(axes, (("auroc", "Macro AUROC"), ("ap", "Macro AP"), ("f1", "Macro F1 @ threshold"))):
        vals = np.array([r[1] for r in rows[k]])
        stds = np.array([r[2] for r in rows[k]])
        ax.barh(y, vals, xerr=stds, color=[r[3] for r in rows[k]], height=0.72,
                error_kw={"elinewidth": 0.8, "capsize": 1.5, "ecolor": "#333333"})
        for yi, v, s in zip(y, vals, stds):
            ax.text(min(v + s + 0.015, 1.07), yi, f"{v:.3f}", va="center", fontsize=6.0)
        lo = float(np.nanmin(vals - stds))
        ax.set_xlim(max(0.0, min(0.85, np.floor((lo - 0.03) * 50) / 50)), 1.16)
        ax.set_xlabel(xlabel)
        ax.grid(axis="x", color="#e0e0e0", linewidth=0.6)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    axes[0].set_yticks(y)
    axes[0].set_yticklabels(labels)
    fig.tight_layout(w_pad=0.8)
    fig.savefig(out_path)
    plt.close(fig)


def fig_confusion(res: dict[str, dict], final_name: str, out_path):
    d = res[final_name]
    cats = ["hazelnut", "zipper"]
    fig, axes = plt.subplots(1, 2, figsize=(5.6, 2.6))
    vmax = max(max(d["per_category"][c]["confusion_matrix"][i][j]
                   for i in range(2) for j in range(2)) for c in cats)
    for ax, c in zip(axes, cats):
        M = np.array(d["per_category"][c]["confusion_matrix"], dtype=float)
        im = ax.imshow(M, cmap="Blues", vmin=0, vmax=max(vmax, 1))
        ax.set_xticks([0, 1]); ax.set_xticklabels(["good", "bad"])
        ax.set_yticks([0, 1]); ax.set_yticklabels(["good", "bad"])
        ax.set_xlabel("True label")
        ax.set_ylabel("Predicted label")
        ax.set_title(f"{c} (thr={d['per_category'][c]['threshold']:.4g})")
        for i in range(2):
            for j in range(2):
                v = int(M[i, j])
                ax.text(j, i, str(v), ha="center", va="center", fontsize=8,
                        color="white" if v > M.max() * 0.6 else "black")
        for s in ax.spines.values():
            s.set_visible(False)
        cb = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.03)
        cb.ax.tick_params(labelsize=6.5)
        cb.outline.set_visible(False)
    fig.tight_layout(w_pad=0.8)
    fig.savefig(out_path)
    plt.close(fig)


def _read_predictions(exp_id: str) -> list[dict]:
    with open(RESULTS_DIR / exp_id / "predictions.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def fig_score_distribution(res: dict[str, dict], final_name: str, out_path):
    d = res[final_name]
    rows = _read_predictions(d["exp_id"])
    cats = ["hazelnut", "zipper"]
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.4))
    rng = np.random.RandomState(0)
    for ax, c in zip(axes, cats):
        sub = [r for r in rows if r["category"] == c]
        thr = float(d["per_category"][c]["threshold"])
        for yi, lab in enumerate([0, 1]):
            ss = np.array([float(r["score"]) for r in sub if int(r["label"]) == lab])
            jit = rng.uniform(-0.12, 0.12, size=len(ss))
            ax.scatter(ss, yi + jit, s=12, alpha=0.8, linewidths=0,
                       color=("#4c72b0" if lab == 0 else "#c44e52"),
                       label=("good" if lab == 0 else "bad"))
        ax.axvline(thr, color="#222222", linestyle="--", linewidth=1.0)
        ax.text(thr, 1.47, f"thr={thr:.3g}", ha="center", va="bottom", fontsize=6.5)
        ax.set_yticks([0, 1]); ax.set_yticklabels(["good", "bad"])
        ax.set_ylim(-0.55, 1.75)
        ax.set_title(f"{c} (test, seed {d.get('seed', 0)})")
        ax.set_xlabel("anomaly score")
        ax.grid(axis="x", color="#e0e0e0", linewidth=0.6)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    fig.tight_layout(w_pad=0.8)
    fig.savefig(out_path)
    plt.close(fig)


def fig_misclassified(res: dict[str, dict], final_name: str, out_path, max_items: int = 8):
    from PIL import Image

    d = res[final_name]
    rows = _read_predictions(d["exp_id"])
    wrong = [r for r in rows if int(r["pred"]) != int(r["label"])]
    root = anomaly_dir()
    if not wrong:
        fig, ax = plt.subplots(figsize=(3.6, 1.2))
        ax.text(0.5, 0.5, f"{final_name}: 0 misclassified test images (seed {d.get('seed', 0)})",
                ha="center", va="center", fontsize=8)
        ax.axis("off")
        fig.savefig(out_path)
        plt.close(fig)
        return
    wrong = wrong[:max_items]
    n = len(wrong)
    cols = min(4, n)
    nrows = int(np.ceil(n / cols))
    fig, axes = plt.subplots(nrows, cols, figsize=(7.05, 2.0 * nrows), squeeze=False)
    for i, ax in enumerate(axes.ravel()):
        ax.axis("off")
        if i >= n:
            continue
        r = wrong[i]
        with Image.open(root / r["path"]) as im:
            ax.imshow(im.convert("RGB"))
        c = r["category"]
        thr = float(d["per_category"][c]["threshold"])
        true_lab = "bad" if int(r["label"]) == 1 else "good"
        pred_lab = "bad" if int(r["pred"]) == 1 else "good"
        ax.set_title(f"{r['path'].split('/')[-1]} ({c})\ntrue={true_lab}, pred={pred_lab}\n"
                     f"score={float(r['score']):.3g} (thr={thr:.3g})", fontsize=6.0, pad=2)
    fig.tight_layout(h_pad=0.6, w_pad=0.4)
    fig.savefig(out_path)
    plt.close(fig)


def fig_patch_heatmap(out_path):
    """Qualitative patch-level anomaly maps of PatchCore-lite (DINOv2 ViT-B/14 tokens, seed 0).

    For each category: 1 good (median score) + 2 bad (top scores) test images; overlay the
    16x16 per-patch nearest-neighbour cosine distance to the train-good memory bank.
    Note: the dataset has image-level labels only, so this figure is qualitative (no pixel metric).
    """
    from PIL import Image

    from . import data as D
    from .features import get_feature
    from .run import _split_category

    arr = D.manifest_arrays()
    cat, split, label, manifest = arr["category"], arr["split"], arr["label"], arr["manifest"]
    P, _ = get_feature("patch_dinov2_vitb14")
    splits = _split_category(cat, split, label, 0, 0.2)
    res_all = _by_name(load_results())
    rp = res_all.get("e3_patchknn_dinov2_vitb14")
    if rp is None:
        raise RuntimeError("e3_patchknn_dinov2_vitb14 not found")
    params = dict(rp["config"].get("model_params") or {})
    d_sel = int(params.get("d_sel", 128))
    bank_size = int(params.get("bank_size", 8192))
    rows = _read_predictions(rp["exp_id"])
    root = anomaly_dir()
    path_to_idx = {r["path"]: i for i, r in enumerate(manifest)}
    grid_side = int(round(P.shape[1] ** 0.5))

    panels = []
    for c in ("hazelnut", "zipper"):
        tr = splits[c]["train_idx"]
        fg = tr[label[tr] == 0]
        Xg = P[fg].reshape(-1, P.shape[-1]).astype(np.float32)
        rng = np.random.RandomState(0)
        dims = np.sort(rng.choice(Xg.shape[1], size=d_sel, replace=False))
        Xg = Xg[:, dims]
        Xg = Xg / (np.linalg.norm(Xg, axis=1, keepdims=True) + 1e-12)
        sel = rng.choice(Xg.shape[0], size=min(bank_size, Xg.shape[0]), replace=False)
        bank = np.ascontiguousarray(Xg[sel].T)
        sub = [r for r in rows if r["category"] == c]
        bad = sorted([r for r in sub if int(r["label"]) == 1], key=lambda r: -float(r["score"]))[:2]
        good = sorted([r for r in sub if int(r["label"]) == 0], key=lambda r: float(r["score"]))
        pick = [good[len(good) // 2]] + bad
        for r in pick:
            i = path_to_idx[r["path"]]
            q = P[i].astype(np.float32)[:, dims]
            q = q / (np.linalg.norm(q, axis=1, keepdims=True) + 1e-12)
            dist = 1.0 - (q @ bank).max(axis=1)
            panels.append((c, r["path"], int(r["label"]), float(r["score"]),
                           dist.reshape(grid_side, grid_side)))

    ncols = 3
    nrows = int(np.ceil(len(panels) / ncols))
    fig, axes = plt.subplots(nrows, ncols, figsize=(7.05, 2.45 * nrows))
    for ax, (c, rel, ytrue, sc, grid) in zip(axes.ravel(), panels):
        with Image.open(root / rel) as im:
            img = im.convert("RGB").resize((224, 224))
        ax.imshow(img)
        hm = ax.imshow(grid, cmap="inferno", alpha=0.55, extent=(0, 224, 224, 0),
                       interpolation="bilinear", vmin=0, vmax=float(grid.max()))
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(f"{rel}  true={'bad' if ytrue else 'good'}\nimage score={sc:.3f}",
                     fontsize=6.4, pad=2)
        cb = fig.colorbar(hm, ax=ax, fraction=0.046, pad=0.02)
        cb.ax.tick_params(labelsize=6)
        cb.outline.set_visible(False)
    for ax in axes.ravel()[len(panels):]:
        ax.axis("off")
    fig.tight_layout(h_pad=0.7, w_pad=0.3)
    fig.savefig(out_path)
    plt.close(fig)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Generate task2 report figures")
    ap.add_argument("--final-config", default="e2_dinov2_vits14_logreg")
    ap.add_argument("--no-misclassified", action="store_true")
    ap.add_argument("--no-heatmap", action="store_true")
    args = ap.parse_args(argv)

    REPORT_FIG_DIR.mkdir(parents=True, exist_ok=True)
    results = load_results()
    res = _by_name(results)
    if args.final_config not in res:
        raise SystemExit(f"final config {args.final_config!r} not found in results")

    fig_method_comparison(res, REPORT_FIG_DIR / "fig_method_comparison.pdf")
    fig_classical_features(res, REPORT_FIG_DIR / "fig_classical_features.pdf")
    fig_backbone_comparison(res, REPORT_FIG_DIR / "fig_backbone_comparison.pdf")
    fig_ablation(res, REPORT_FIG_DIR / "fig_ablation.pdf")
    fig_confusion(res, args.final_config, REPORT_FIG_DIR / "fig_confusion_matrix.pdf")
    fig_score_distribution(res, args.final_config, REPORT_FIG_DIR / "fig_score_distribution.pdf")
    if not args.no_misclassified:
        fig_misclassified(res, args.final_config, REPORT_FIG_DIR / "fig_misclassified.pdf")
    if not args.no_heatmap:
        try:
            fig_patch_heatmap(REPORT_FIG_DIR / "fig_patch_heatmap.pdf")
        except Exception as e:  # pragma: no cover - optional qualitative figure
            print(f"[warn] skip patch heatmap: {e}")
    print("figures written to", REPORT_FIG_DIR)
    for p in sorted(REPORT_FIG_DIR.glob("fig_*.pdf")):
        print(" -", p.name, f"{p.stat().st_size/1024:.1f} KB")


if __name__ == "__main__":
    main()