"""Run one task1-cluster experiment end-to-end.

    python -m src.run --config configs/<name>.yaml [--exp-id <exp_id>]

Pipeline: feature (cached) -> unsupervised preprocessing -> clustering over seeds
-> evaluation against cluster_labels.json (only at the very end) -> results/<exp_id>/
{config.json, metrics.json, run.log, cluster_assignments.csv, label_mapping.json}.
"""
from __future__ import annotations

import argparse
import json
import platform
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import yaml

from . import data
from .clustering import cluster, is_deterministic
from .evaluate import evaluate_single, pairwise_stability
from .features import get_feature
from .paths import CONFIGS_DIR, REPO_ROOT, RESULTS_DIR, TASK_DIR

TZ = timezone(timedelta(hours=8))
METRIC_NAMES = ["acc", "nmi", "ari", "silhouette", "calinski_harabasz", "davies_bouldin"]


def now_iso() -> str:
    return datetime.now(TZ).isoformat(timespec="seconds")


def git_commit() -> str:
    try:
        sha = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=str(REPO_ROOT), stderr=subprocess.DEVNULL
        ).decode().strip()
        # untracked-files=no: result files written by this run are untracked until
        # committed and must not flip the flag; only edits to tracked files count.
        dirty = subprocess.check_output(
            ["git", "status", "--porcelain", "--untracked-files=no"], cwd=str(REPO_ROOT), stderr=subprocess.DEVNULL
        ).decode().strip()
        return sha + ("-dirty" if dirty else "")
    except Exception:
        return "unknown"


def env_info() -> dict:
    info = {
        "python": sys.version.split()[0],
        "platform": platform.platform(),
    }
    for mod, key in [("numpy", "numpy"), ("scipy", "scipy"), ("sklearn", "scikit-learn"),
                     ("PIL", "pillow"), ("cv2", "opencv"), ("skimage", "scikit-image"),
                     ("torch", "torch"), ("torchvision", "torchvision"), ("timm", "timm"),
                     ("umap", "umap-learn"), ("matplotlib", "matplotlib")]:
        try:
            m = __import__(mod)
            info[key] = getattr(m, "__version__", "?")
        except Exception:
            pass
    try:
        import torch
        info["cuda_available"] = bool(torch.cuda.is_available())
        info["device"] = torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu"
    except Exception:
        pass
    return info


def _make_logger(logfile: Path):
    fh = open(logfile, "a", encoding="utf-8")

    def log(msg: str = "") -> None:
        print(msg, flush=True)
        fh.write(str(msg) + "\n")
        fh.flush()

    return log, fh


def resolve_feature(feature_spec, log) -> tuple[np.ndarray, list[dict]]:
    """Load (or build) the raw feature matrix described by config['feature'].

    Accepted forms:
      - "dinov2_vitb14"                              (feature name, default params)
      - {"name": "pixel", "params": {"size": 32}}    (feature name + params)
      - {"fusion": ["dinov2_vitb14", "clip_vitb16"], "mode": "l2_concat"}
    """
    if isinstance(feature_spec, str):
        X, meta = get_feature(feature_spec)
        log(f"[feature] {feature_spec}: shape={X.shape} | {json.dumps(meta, ensure_ascii=False)}")
        return X.astype(np.float64), [meta]
    if isinstance(feature_spec, dict) and "name" in feature_spec:
        X, meta = get_feature(feature_spec["name"], feature_spec.get("params"))
        log(f"[feature] {feature_spec['name']}: shape={X.shape} | {json.dumps(meta, ensure_ascii=False)}")
        return X.astype(np.float64), [meta]
    if isinstance(feature_spec, dict) and "fusion" in feature_spec:
        names = list(feature_spec["fusion"])
        mode = feature_spec.get("mode", "l2_concat")
        params_map = feature_spec.get("params", {}) or {}
        blocks, metas = [], []
        for n in names:
            Xb, mb = get_feature(n, params_map.get(n))
            log(f"[feature] fusion block {n}: shape={Xb.shape} | {json.dumps(mb, ensure_ascii=False)}")
            Xb = Xb.astype(np.float64)
            if mode == "l2_concat":
                Xb = Xb / (np.linalg.norm(Xb, axis=1, keepdims=True) + 1e-12)
            blocks.append(Xb)
            metas.append(mb)
        X = np.concatenate(blocks, axis=1)
        log(f"[feature] fusion mode={mode}: concat dim={X.shape[1]}")
        return X, metas
    raise ValueError(f"Unsupported feature spec: {feature_spec!r}")


def apply_preprocess(X: np.ndarray, steps, log) -> np.ndarray:
    """Unsupervised preprocessing steps (fit on all 600 images, no labels):
    'l2' | 'standardize' | 'center' | {'pca': n} | {'pca_whiten': n}
    """
    from sklearn.decomposition import PCA
    from sklearn.preprocessing import StandardScaler

    X = np.asarray(X, dtype=np.float64)
    log(f"[preprocess] input dim={X.shape[1]}")
    for step in (steps or []):
        if step == "l2":
            X = X / (np.linalg.norm(X, axis=1, keepdims=True) + 1e-12)
        elif step == "standardize":
            X = StandardScaler().fit_transform(X)
        elif step == "center":
            X = X - X.mean(axis=0, keepdims=True)
        elif isinstance(step, dict) and "pca" in step:
            p = PCA(n_components=int(step["pca"]), random_state=0)
            X = p.fit_transform(X)
            log(f"[preprocess] pca -> {X.shape[1]} (explained var={p.explained_variance_ratio_.sum():.4f})")
        elif isinstance(step, dict) and "pca_whiten" in step:
            p = PCA(n_components=int(step["pca_whiten"]), whiten=True, random_state=0)
            X = p.fit_transform(X)
            log(f"[preprocess] pca_whiten -> {X.shape[1]} (explained var={p.explained_variance_ratio_.sum():.4f})")
        else:
            raise ValueError(f"Unknown preprocess step: {step!r}")
        log(f"[preprocess] after {step}: dim={X.shape[1]}")
    return X


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description="Run one task1-cluster experiment")
    ap.add_argument("--config", required=True, help="path to config yaml (relative to task dir or configs/)")
    ap.add_argument("--exp-id", default=None, help="optional explicit exp_id (default: <timestamp>_<name>)")
    args = ap.parse_args(argv)

    cfg_path = Path(args.config)
    if not cfg_path.is_absolute():
        for cand in (Path.cwd() / cfg_path, TASK_DIR / cfg_path, CONFIGS_DIR / cfg_path.name):
            if cand.exists():
                cfg_path = cand.resolve()
                break
    if not cfg_path.exists():
        raise SystemExit(f"config not found: {args.config}")
    cfg = yaml.safe_load(cfg_path.read_text(encoding="utf-8"))
    name = cfg.get("name") or cfg_path.stem

    exp_id = args.exp_id or f"{datetime.now(TZ):%Y%m%d-%H%M}_{name}"
    out_dir = RESULTS_DIR / exp_id
    if out_dir.exists():
        raise SystemExit(f"results dir already exists: {out_dir} -- protocol forbids overwriting an evaluated exp_id.")
    out_dir.mkdir(parents=True)

    log, fh = _make_logger(out_dir / "run.log")
    t_start = time.time()
    try:
        log("=" * 72)
        log(f"[run] exp_id={exp_id}  name={name}")
        log(f"[run] config={cfg_path}")
        cmd = f"python -m src.run --config {args.config}" + (f" --exp-id {exp_id}" if args.exp_id else "")
        log(f"[run] command={cmd}")
        log(f"[run] started_at={now_iso()}")
        log(f"[run] git_commit={git_commit()}")
        log(f"[run] env={json.dumps(env_info(), ensure_ascii=False)}")
        log(f"[run] description={cfg.get('description', '')}")

        n_clusters = int(cfg.get("n_clusters", 6))
        seeds = [int(s) for s in cfg.get("seeds", [0])]
        algo = cfg["clustering"]
        cparams = cfg.get("clustering_params", {}) or {}
        if is_deterministic(algo, cparams) and len(seeds) > 1:
            log(f"[warn] {algo} is deterministic; all {len(seeds)} seeds give identical labels")

        # 1) feature -----------------------------------------------------------------
        t0 = time.time()
        X_raw, block_metas = resolve_feature(cfg["feature"], log)
        t_feat = time.time() - t0

        # 2) unsupervised preprocessing ------------------------------------------------
        t0 = time.time()
        Xc = apply_preprocess(X_raw, cfg.get("preprocess", []), log)
        t_pre = time.time() - t0

        # 3) clustering (no labels involved) -------------------------------------------
        t0 = time.time()
        labelings = []
        for s in seeds:
            lab = cluster(Xc, algo, cparams, s, n_clusters)
            labelings.append(lab)
            log(f"[cluster] {algo} seed={s} params={json.dumps(cparams)} cluster_sizes={np.bincount(lab, minlength=n_clusters).tolist()}")
        t_clu = time.time() - t0

        # 4) evaluation (true labels used only from here on) ---------------------------
        y_true = data.load_labels()
        pre = cfg.get("preprocess", []) or []
        sil_metric = cfg.get("silhouette_metric") or ("cosine" if any(s == "l2" for s in pre) else "euclidean")

        results = []
        for s, lab in zip(seeds, labelings):
            r = evaluate_single(y_true, lab, Xc, silhouette_metric=sil_metric)
            results.append(r)
            log("[eval] seed=%d %s" % (s, json.dumps({k: round(v, 4) for k, v in r["metrics"].items()})))

        agg = {}
        for m in METRIC_NAMES:
            vals = np.array([r["metrics"][m] for r in results], dtype=float)
            agg[m] = float(vals.mean())
            agg[f"{m}_std"] = float(vals.std(ddof=0))
        agg["per_seed"] = {m: [float(r["metrics"][m]) for r in results] for m in METRIC_NAMES}
        agg["stability_ari"] = pairwise_stability(labelings)
        agg["silhouette_metric"] = sil_metric
        agg["n_seeds"] = len(seeds)

        rep = results[0]
        rep_seed = seeds[0]
        rep_clusters = rep["clusters"]
        rep_classes = rep["classes"]

        # 5) persist -------------------------------------------------------------------
        files = data.list_image_files()
        with open(out_dir / "cluster_assignments.csv", "w", encoding="utf-8") as f:
            f.write("filename,cluster\n")
            for fn, c in zip(files, labelings[0]):
                f.write(f"{fn},{int(c)}\n")
        with open(out_dir / "label_mapping.json", "w", encoding="utf-8") as f:
            json.dump({
                "representative_seed": rep_seed,
                "clusters": rep_clusters,
                "classes": rep_classes,
                "cluster_to_class": {str(k): v for k, v in rep["mapping"].items()},
                "note": "Hungarian optimal one-to-one matching between predicted clusters and true classes (evaluation only).",
            }, f, ensure_ascii=False, indent=2)

        timing = {"feature": round(t_feat, 2), "preprocess": round(t_pre, 2),
                  "clustering": round(t_clu, 2), "total": round(time.time() - t_start, 2)}
        metrics = {
            "task": "task1-cluster",
            "exp_id": exp_id,
            "created_at": now_iso(),
            "seed": rep_seed,
            "seeds": seeds,
            "git_commit": git_commit(),
            "data": {"dataset": "Cluster", "n_samples": int(Xc.shape[0]), "n_clusters": n_clusters},
            "config": {
                "name": name,
                "feature": cfg["feature"],
                "preprocess": cfg.get("preprocess", []),
                "model": algo,
                "key_hyperparams": cparams,
                "feature_dim_clustered": int(Xc.shape[1]),
            },
            "metrics": agg,
            "representative_seed": rep_seed,
            "confusion_matrix": rep["confusion"].tolist(),
            "confusion_matrix_rows_clusters": [int(c) for c in rep_clusters],
            "confusion_matrix_cols_classes": rep_classes,
            "label_mapping": {str(k): v for k, v in rep["mapping"].items()},
            "runtime_sec": timing["total"],
            "timing_sec": timing,
            "notes": cfg.get("notes", ""),
        }
        config_out = {
            "exp_id": exp_id,
            "name": name,
            "description": cfg.get("description", ""),
            "run": {"config_path": str(cfg_path), "command": cmd,
                    "created_at": metrics["created_at"], "git_commit": metrics["git_commit"]},
            "experiment": cfg,
            "resolved": {
                "feature_blocks": block_metas,
                "feature_dim_clustered": int(Xc.shape[1]),
                "n_clusters": n_clusters,
                "seeds": seeds,
                "deterministic": is_deterministic(algo, cparams),
                "silhouette_metric": sil_metric,
                "clustering_params": cparams,
            },
            "environment": env_info(),
            "timing_sec": timing,
        }
        (out_dir / "config.json").write_text(json.dumps(config_out, ensure_ascii=False, indent=2), encoding="utf-8")
        (out_dir / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")

        log("[summary] ACC=%.4f±%.4f  NMI=%.4f±%.4f  ARI=%.4f±%.4f  Sil=%.4f (%.4f±%.4f)  CH=%.1f  DB=%.4f  stability=%s"
            % (agg["acc"], agg["acc_std"], agg["nmi"], agg["nmi_std"], agg["ari"], agg["ari_std"],
               agg["silhouette"], agg["silhouette"], agg["silhouette_std"],
               agg["calinski_harabasz"], agg["davies_bouldin"],
               "n/a" if agg["stability_ari"] is None else round(agg["stability_ari"], 4)))
        log(f"[done] results -> {out_dir}  ({timing['total']}s)")
    finally:
        fh.close()


if __name__ == "__main__":
    main()