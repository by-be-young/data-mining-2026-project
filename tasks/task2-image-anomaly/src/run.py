"""Run one task2-image-anomaly experiment end-to-end.

    python -m src.run --config configs/<name>.yaml [--exp-id <exp_id>]

Pipeline (per seed, per category; models are fitted per category):
  1. stratified train/val holdout inside the 250 training images of the category
     (good 200 + bad 50 -> 80/20 = train-part 160+40, val 40+10);
  2. fit detector on train-part (single-class models see GOOD only; supervised see
     both classes); optional param_grid selected on validation AUROC;
  3. choose threshold on validation scores per `threshold_rule` (frozen before test);
  4. final evaluation: score test images, compute AUROC / AP / F1 / P / R / Acc +
     confusion matrix per category and macro; test labels are read ONLY here.
Results are written to results/<exp_id>/{config.json, metrics.json, run.log, predictions.csv}.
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
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.model_selection import train_test_split

from . import data
from .evaluate import (
    METRIC_KEYS,
    binary_metrics,
    bootstrap_ci,
    macro_average,
    select_threshold,
)
from .features import get_feature, is_patch_feature
from .models import PATCH_MODELS, SINGLE_CLASS_MODELS, SUPERVISED_MODELS, fit_score_model
from . import finetune as _finetune
from . import patch_models as _patch_models
from .paths import CONFIGS_DIR, REPO_ROOT, RESULTS_DIR, TASK_DIR

TZ = timezone(timedelta(hours=8))
CATS = data.CATEGORIES

_FEAT_CACHE: dict = {}


def now_iso() -> str:
    return datetime.now(TZ).isoformat(timespec="seconds")


def git_commit() -> str:
    try:
        sha = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=str(REPO_ROOT), stderr=subprocess.DEVNULL
        ).decode().strip()
        dirty = subprocess.check_output(
            ["git", "status", "--porcelain", "--untracked-files=no"], cwd=str(REPO_ROOT), stderr=subprocess.DEVNULL
        ).decode().strip()
        return sha + ("-dirty" if dirty else "")
    except Exception:
        return "unknown"


def env_info() -> dict:
    info = {"python": sys.version.split()[0], "platform": platform.platform()}
    for mod, key in [("numpy", "numpy"), ("scipy", "scipy"), ("sklearn", "scikit-learn"),
                     ("PIL", "pillow"), ("cv2", "opencv"), ("skimage", "scikit-image"),
                     ("torch", "torch"), ("torchvision", "torchvision"), ("timm", "timm"),
                     ("matplotlib", "matplotlib")]:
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


def _mean_std(vals) -> tuple[float, float]:
    a = np.asarray(vals, dtype=float)
    return round(float(a.mean()), 6), round(float(a.std(ddof=0)), 6)


def _extract_feature_blocks(spec, transform: str, log) -> tuple[np.ndarray, list[dict]]:
    """Resolve a feature spec to a (602, d) matrix for a given image transform (in-process cache)."""
    key = (json.dumps(spec, sort_keys=True, ensure_ascii=False), transform)
    if key in _FEAT_CACHE:
        return _FEAT_CACHE[key]

    t0 = time.time()
    if isinstance(spec, str):
        params = {"transform": transform} if transform not in ("none", None) else {}
        X, meta = get_feature(spec, params, verbose=False)
        out = (X, [meta])
    elif isinstance(spec, dict) and "name" in spec:
        params = dict(spec.get("params") or {})
        if transform not in ("none", None):
            params["transform"] = transform
        X, meta = get_feature(spec["name"], params, verbose=False)
        out = (X, [meta])
    elif isinstance(spec, dict) and "fusion" in spec:
        blocks = spec["fusion"]
        mode = spec.get("mode", "l2_concat")
        mats, metas = [], []
        for b in blocks:
            Xb, mb = _extract_feature_blocks(b, transform, log)
            Xb = Xb.astype(np.float64)
            if mode == "l2_concat":
                Xb = Xb / (np.linalg.norm(Xb, axis=1, keepdims=True) + 1e-12)
            elif mode != "concat":
                raise ValueError(f"Unknown fusion mode: {mode!r}")
            mats.append(Xb)
            metas.extend(mb)
        out = (np.concatenate(mats, axis=1).astype(np.float32), metas)
    else:
        raise ValueError(f"Unsupported feature spec: {spec!r}")

    X, metas = out
    desc = " | ".join(
        f"{m.get('feature', m.get('model_tag', '?'))} dim={m.get('dim', X.shape[-1])}"
        + (f" tag={m['model_tag']}" if "model_tag" in m else "")
        + (f" src={m['weights_source']}" if "weights_source" in m else "")
        for m in metas
    )
    log(f"[feature] transform={transform} shape={X.shape} ({time.time() - t0:.1f}s) :: {desc}")
    _FEAT_CACHE[key] = out
    return out


def _split_category(category, split, label, seed: int, val_fraction: float):
    splits = {}
    for cat in CATS:
        cat_tr = np.where((category == cat) & (split == "train"))[0]
        y_tr = label[cat_tr]
        tr_local, va_local = train_test_split(
            np.arange(len(cat_tr)), test_size=val_fraction, random_state=seed, stratify=y_tr
        )
        splits[cat] = {
            "train_idx": np.sort(cat_tr[tr_local]),
            "val_idx": np.sort(cat_tr[va_local]),
            "test_idx": np.where((category == cat) & (split == "test"))[0],
        }
    return splits


def _standard_branch(cfg, model, splits, label, seed, log):
    """Frozen-feature models: single-class, supervised, with optional grid / aug / TTA."""
    augment = list(cfg.get("augment") or [])
    tta = list(cfg.get("tta") or ["none"])
    transforms = sorted(set(augment) | set(tta) | {"none"})
    fit_transforms = augment if augment else ["none"]
    preprocess = cfg.get("preprocess") or []
    grid = cfg.get("param_grid") or [cfg.get("model_params") or {}]

    X_by_t = {}
    for t in transforms:
        X_by_t[t], _ = _extract_feature_blocks(cfg["feature"], t, log)

    out = {}
    for cat in CATS:
        sp = splits[cat]
        tr, va, te = sp["train_idx"], sp["val_idx"], sp["test_idx"]
        val_y = label[va]
        train_good_idx = tr[label[tr] == 0]

        X_fit = np.concatenate([X_by_t[t][tr] for t in fit_transforms], axis=0).astype(np.float32)
        y_fit = np.concatenate([label[tr] for _ in fit_transforms], axis=0)

        # ---- phase 1: hyper-parameter selection on validation AUROC (per category) ----
        t0 = time.time()
        if len(grid) > 1:
            best = None
            for combo in grid:
                mats_val = [X_by_t[t][va] for t in tta]
                sc, _ = fit_score_model(model, combo, preprocess, X_fit, y_fit, mats_val, seed)
                vs = np.mean(sc, axis=0)
                auroc = float(roc_auc_score(val_y, vs))
                ap = float(average_precision_score(val_y, vs))
                log(f"[grid] cat={cat} params={json.dumps(combo, ensure_ascii=False)} val_auroc={auroc:.4f} val_ap={ap:.4f}")
                if best is None or (auroc, ap) > (best["auroc"], best["ap"]):
                    best = {"params": combo, "auroc": auroc, "ap": ap}
            chosen_params = best["params"]
            log(f"[grid] cat={cat} -> chosen={json.dumps(chosen_params, ensure_ascii=False)}")
        else:
            chosen_params = grid[0]

        # ---- phase 2: refit chosen params; score val (TTA), test (TTA), train-good ----
        mats = ([X_by_t[t][va] for t in tta] + [X_by_t[t][te] for t in tta]
                + [X_by_t["none"][train_good_idx]])
        sc, info = fit_score_model(model, chosen_params, preprocess, X_fit, y_fit, mats, seed)
        n = len(tta)
        val_scores = np.mean(sc[:n], axis=0)
        test_scores = np.mean(sc[n:2 * n], axis=0)
        good_scores = sc[-1]
        info["chosen_params"] = chosen_params
        out[cat] = {
            "val_scores": val_scores, "test_scores": test_scores, "good_scores": good_scores,
            "val_idx": va, "test_idx": te, "info": info, "fit_sec": time.time() - t0,
        }
    return out


def _patch_branch(cfg, model, splits, label, seed, log):
    """PaDiM / PatchCore-lite on cached patch tokens (fit on train-part GOOD only)."""
    P, pmetas = _extract_feature_blocks(cfg["feature"], "none", log)
    pmeta = pmetas[0]
    log(f"[patch] feature={cfg['feature']} shape={P.shape} tag={pmeta.get('model_tag')} grid={pmeta.get('grid')}")
    grid = cfg.get("param_grid") or [cfg.get("model_params") or {}]

    out = {}
    for cat in CATS:
        sp = splits[cat]
        tr, va, te = sp["train_idx"], sp["val_idx"], sp["test_idx"]
        val_y = label[va]
        fit_good_idx = tr[label[tr] == 0]
        t0 = time.time()
        if len(grid) > 1:
            best = None
            for combo in grid:
                sc, _ = _patch_models.fit_score_patch(model, combo, P, fit_good_idx, [va], seed)
                vs = sc[0]
                auroc = float(roc_auc_score(val_y, vs))
                ap = float(average_precision_score(val_y, vs))
                log(f"[grid] cat={cat} params={json.dumps(combo, ensure_ascii=False)} val_auroc={auroc:.4f} val_ap={ap:.4f}")
                if best is None or (auroc, ap) > (best["auroc"], best["ap"]):
                    best = {"params": combo, "auroc": auroc, "ap": ap}
            chosen_params = best["params"]
            log(f"[grid] cat={cat} -> chosen={json.dumps(chosen_params, ensure_ascii=False)}")
        else:
            chosen_params = grid[0]
        sc, info = _patch_models.fit_score_patch(model, chosen_params, P, fit_good_idx, [va, te, fit_good_idx], seed)
        val_scores, test_scores, good_scores = sc
        info["chosen_params"] = chosen_params
        out[cat] = {
            "val_scores": val_scores, "test_scores": test_scores, "good_scores": good_scores,
            "val_idx": va, "test_idx": te, "info": info, "fit_sec": time.time() - t0,
        }
    return out


def _finetune_branch(cfg, splits, label, manifest, seed, log):
    """Fine-tuned ResNet-18. scope: per_category (default) | joint."""
    params = cfg.get("model_params") or {}
    scope = cfg.get("scope", "per_category")
    imgs = data.load_all_rgb_cached(224)
    out = {}
    t0 = time.time()
    if scope == "per_category":
        for cat in CATS:
            sp = splits[cat]
            tr, va, te = sp["train_idx"], sp["val_idx"], sp["test_idx"]
            vs, ts, info = _finetune.fit_predict(params, imgs, tr, label[tr], va, label[va], te, seed, log)
            out[cat] = {"val_scores": vs, "test_scores": ts, "good_scores": None,
                        "val_idx": va, "test_idx": te, "info": info, "fit_sec": time.time() - t0}
            log(f"[finetune] cat={cat} best_epoch={info['best_epoch']} best_val_auroc={info['best_val_auroc']}")
    elif scope == "joint":
        tr = np.concatenate([splits[c]["train_idx"] for c in CATS])
        va = np.concatenate([splits[c]["val_idx"] for c in CATS])
        te = np.concatenate([splits[c]["test_idx"] for c in CATS])
        vs, ts, info = _finetune.fit_predict(params, imgs, tr, label[tr], va, label[va], te, seed, log)
        log(f"[finetune] joint best_epoch={info['best_epoch']} best_val_auroc={info['best_val_auroc']}")
        # split joint scores back per category (val/test idx concatenation order is CATS order)
        for c in CATS:
            nv = len(splits[c]["val_idx"])
            nt = len(splits[c]["test_idx"])
            out[c] = {"val_scores": None, "test_scores": None, "good_scores": None,
                      "val_idx": splits[c]["val_idx"], "test_idx": splits[c]["test_idx"],
                      "info": dict(info), "fit_sec": time.time() - t0}
        # distribute scores using cumulative offsets
        v_off = 0
        t_off = 0
        for c in CATS:
            nv = len(splits[c]["val_idx"])
            nt = len(splits[c]["test_idx"])
            out[c]["val_scores"] = vs[v_off:v_off + nv]
            out[c]["test_scores"] = ts[t_off:t_off + nt]
            v_off += nv
            t_off += nt
    else:
        raise ValueError(f"Unknown finetune scope: {scope!r}")
    return out


def _fusion_branch(cfg, splits, label, seed, log):
    """Score-level fusion of two components: combined z-score = w*z1 + (1-w)*z2.

    Each component is fitted on the category's train-part; score standardization
    uses train-part scores; the weight w is selected on validation AUROC.
    """
    fusion = cfg["fusion"]
    comps = fusion["components"]
    if len(comps) != 2:
        raise ValueError("fusion expects exactly 2 components")
    weights = fusion.get("weight_grid") or [0.0, 0.25, 0.5, 0.75, 1.0]
    out = {}
    for cat in CATS:
        sp = splits[cat]
        tr, va, te = sp["train_idx"], sp["val_idx"], sp["test_idx"]
        val_y = label[va]
        tr_y = label[tr]
        good_mask = tr_y == 0
        comp_data = []
        for ci, comp in enumerate(comps):
            Xc, _ = _extract_feature_blocks(comp["feature"], "none", log)
            X_tr = Xc[tr]
            sc, info = fit_score_model(comp["model"], comp.get("model_params") or {},
                                       comp.get("preprocess") or [], X_tr, tr_y,
                                       [X_tr, Xc[va], Xc[te]], seed)
            s_tr, s_val, s_test = sc
            mu, sd = float(s_tr.mean()), float(s_tr.std() + 1e-12)
            z_tr = (s_tr - mu) / sd
            comp_data.append({
                "z_val": (s_val - mu) / sd, "z_test": (s_test - mu) / sd,
                "info": info, "z_good": z_tr[good_mask],
            })
            log(f"[fusion] cat={cat} comp{ci} {comp['model']} fitted (z-score mean={mu:.4f} sd={sd:.4f})")
        z1v, z2v = comp_data[0]["z_val"], comp_data[1]["z_val"]
        z1t, z2t = comp_data[0]["z_test"], comp_data[1]["z_test"]
        z1g, z2g = comp_data[0]["z_good"], comp_data[1]["z_good"]
        best = None
        for w in weights:
            vs = w * z1v + (1 - w) * z2v
            auroc = float(roc_auc_score(val_y, vs))
            ap = float(average_precision_score(val_y, vs))
            log(f"[grid] cat={cat} w={w:.2f} val_auroc={auroc:.4f} val_ap={ap:.4f}")
            if best is None or (auroc, ap) > (best["auroc"], best["ap"]):
                best = {"w": float(w), "auroc": auroc, "ap": ap}
        w = best["w"]
        log(f"[grid] cat={cat} -> chosen w={w:.2f}")
        out[cat] = {
            "val_scores": w * z1v + (1 - w) * z2v,
            "test_scores": w * z1t + (1 - w) * z2t,
            "good_scores": w * z1g + (1 - w) * z2g,
            "val_idx": va, "test_idx": te,
            "info": {"model": "fusion", "weight_w_on_comp0": w,
                     "components": [c["info"] for c in comp_data]},
            "fit_sec": 0.0,
        }
    return out


def run_seed(cfg, seed: int, arr: dict, test_labels: dict, log) -> dict:
    category, split, label, manifest = arr["category"], arr["split"], arr["label"], arr["manifest"]
    model = cfg["model"]
    val_fraction = float(cfg.get("val_fraction", 0.2))
    rule = cfg.get("threshold_rule", "val_f1")

    splits = _split_category(category, split, label, seed, val_fraction)
    log(f"[seed {seed}] split (val_fraction={val_fraction}): " + ", ".join(
        f"{c}: train={len(splits[c]['train_idx'])} val={len(splits[c]['val_idx'])} test={len(splits[c]['test_idx'])}"
        for c in CATS))

    t0 = time.time()
    if model in PATCH_MODELS:
        branch = _patch_branch(cfg, model, splits, label, seed, log)
    elif model == "finetune_resnet18":
        branch = _finetune_branch(cfg, splits, label, manifest, seed, log)
    elif model == "fusion":
        branch = _fusion_branch(cfg, splits, label, seed, log)
    else:
        branch = _standard_branch(cfg, model, splits, label, seed, log)
    fit_sec = time.time() - t0

    per_cat = {}
    all_test_scores, all_test_labels = [], []
    for cat in CATS:
        d = branch[cat]
        va, te = d["val_idx"], d["test_idx"]
        val_y = label[va]
        test_y = np.array([test_labels[manifest[i]["path"]] for i in te], dtype=int)
        if d["val_scores"] is None:
            raise RuntimeError("branch produced no val scores")

        thr = select_threshold(d["val_scores"], val_y, rule, good_ref_scores=d["good_scores"])
        vm = binary_metrics(d["val_scores"], val_y, thr)
        tm = binary_metrics(d["test_scores"], test_y, thr)
        per_cat[cat] = {
            "threshold": float(thr),
            "val": vm, "test": tm,
            "info": d["info"], "fit_sec": round(float(d["fit_sec"]), 2),
            "val_scores": d["val_scores"], "test_scores": d["test_scores"],
            "val_labels": val_y, "test_labels": test_y,
            "val_idx": va, "test_idx": te,
        }
        all_test_scores.append(d["test_scores"])
        all_test_labels.append(test_y)
        log(f"[seed {seed}] cat={cat} threshold={thr:.6g} rule={rule} | "
            f"VAL auroc={vm['auroc']:.4f} ap={vm['ap']:.4f} f1={vm['f1']:.4f} | "
            f"TEST auroc={tm['auroc']:.4f} ap={tm['ap']:.4f} f1={tm['f1']:.4f} "
            f"P={tm['precision']:.4f} R={tm['recall']:.4f} Acc={tm['accuracy']:.4f} "
            f"conf={tm['confusion']}")
        log(f"[seed {seed}] cat={cat} info={json.dumps(_trim_info(d['info']), ensure_ascii=False)}")

    macro_test = macro_average({c: per_cat[c]["test"] for c in CATS}, CATS)
    macro_val = macro_average({c: per_cat[c]["val"] for c in CATS}, CATS)
    # pooled (micro) over all 102 test images using per-category thresholds
    y_all = np.concatenate(all_test_labels)
    p_all = np.concatenate([(per_cat[c]["test_scores"] >= per_cat[c]["threshold"]).astype(int) for c in CATS])
    tp = int(((p_all == 1) & (y_all == 1)).sum()); fp = int(((p_all == 1) & (y_all == 0)).sum())
    fn = int(((p_all == 0) & (y_all == 1)).sum()); tn = int(((p_all == 0) & (y_all == 0)).sum())
    pooled = {
        "f1": float(2 * tp / max(2 * tp + fp + fn, 1)),
        "precision": float(tp / max(tp + fp, 1)), "recall": float(tp / max(tp + fn, 1)),
        "accuracy": float((tp + tn) / len(y_all)),
        "confusion": {"tn": tn, "fp": fp, "fn": fn, "tp": tp},
    }
    return {"seed": seed, "per_category": per_cat, "macro": {"val": macro_val, "test": macro_test},
            "pooled_test": pooled, "fit_sec": round(float(fit_sec), 2)}


def _trim_info(info: dict) -> dict:
    """Drop bulky history from finetune info when logging/aggregating."""
    if not isinstance(info, dict):
        return info
    out = {}
    for k, v in info.items():
        if k == "history" and isinstance(v, list) and len(v) > 0 and isinstance(v[0], dict) and "epoch" in v[0]:
            out["history"] = v
        else:
            out[k] = v
    return out


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description="Run one task2-image-anomaly experiment")
    ap.add_argument("--config", required=True)
    ap.add_argument("--exp-id", default=None)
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
    model = cfg["model"]
    if model == "finetune_resnet18":
        paradigm = "supervised"
    elif model == "fusion":
        paradigm = "fusion(single_class+supervised)"
    elif model in PATCH_MODELS:
        paradigm = "single_class"
    elif model in SINGLE_CLASS_MODELS:
        paradigm = "single_class"
    elif model in SUPERVISED_MODELS:
        paradigm = "supervised"
    else:
        raise SystemExit(f"unknown model {model!r}")
    if cfg.get("paradigm") and cfg["paradigm"] != paradigm:
        raise SystemExit(f"config paradigm {cfg['paradigm']!r} disagrees with model {model!r} ({paradigm})")

    seeds = [int(s) for s in (cfg.get("seeds") or [0])]
    rule = cfg.get("threshold_rule", "val_f1")

    exp_id = args.exp_id or f"{datetime.now(TZ):%Y%m%d-%H%M}_{name}"
    out_dir = RESULTS_DIR / exp_id
    if out_dir.exists():
        raise SystemExit(f"results dir already exists: {out_dir} -- protocol forbids overwriting an evaluated exp_id.")
    out_dir.mkdir(parents=True)

    log, fh = _make_logger(out_dir / "run.log")
    t_start = time.time()
    try:
        log("=" * 78)
        log(f"[run] exp_id={exp_id}  name={name}  group={cfg.get('group', '')}  paradigm={paradigm}")
        log(f"[run] config={cfg_path}")
        cmd = f"python -m src.run --config {args.config}" + (f" --exp-id {exp_id}" if args.exp_id else "")
        log(f"[run] command={cmd}")
        log(f"[run] started_at={now_iso()}")
        log(f"[run] git_commit={git_commit()}")
        log(f"[run] env={json.dumps(env_info(), ensure_ascii=False)}")
        log(f"[run] description={cfg.get('description', '')}")

        # dataset audit ----------------------------------------------------------------
        arr = data.manifest_arrays()
        manifest = arr["manifest"]
        test_labels = data.load_test_labels()      # ONLY used for final evaluation below
        n_train = int((arr["split"] == "train").sum())
        n_test = int((arr["split"] == "test").sum())
        log(f"[data] n_train={n_train} n_test={n_test} categories={CATS} "
            f"test_counts={ {c: int((arr['category'][arr['split'] == 'test'] == c).sum()) for c in CATS} }")

        # run all seeds ----------------------------------------------------------------
        seed_results = []
        for seed in seeds:
            r = run_seed(cfg, seed, arr, test_labels, log)
            seed_results.append(r)
            log(f"[seed {seed}] done in {r['fit_sec']}s")

        # aggregate ---------------------------------------------------------------------
        per_cat_agg = {}
        for c in CATS:
            d = {
                "threshold_mean": float(np.mean([r["per_category"][c]["threshold"] for r in seed_results])),
                "threshold_per_seed": [float(r["per_category"][c]["threshold"]) for r in seed_results],
            }
            for k in METRIC_KEYS:
                m, s = _mean_std([r["per_category"][c]["test"][k] for r in seed_results])
                d[k], d[f"{k}_std"] = m, s
            per_cat_agg[c] = d
        macro_agg = {}
        macro_val_agg = {}
        for k in METRIC_KEYS:
            m, s = _mean_std([r["macro"]["test"][k] for r in seed_results])
            macro_agg[k], macro_agg[f"{k}_std"] = m, s
            mv, sv = _mean_std([r["macro"]["val"][k] for r in seed_results])
            macro_val_agg[k], macro_val_agg[f"{k}_std"] = mv, sv
        val_per_cat_agg = {}
        for c in CATS:
            d = {}
            for k in METRIC_KEYS:
                mv, sv = _mean_std([r["per_category"][c]["val"][k] for r in seed_results])
                d[k], d[f"{k}_std"] = mv, sv
            val_per_cat_agg[c] = d
        pooled_agg = {}
        for k in ("f1", "precision", "recall", "accuracy"):
            m, s = _mean_std([r["pooled_test"][k] for r in seed_results])
            pooled_agg[k], pooled_agg[f"{k}_std"] = m, s

        rep = seed_results[0]          # representative seed = seeds[0]
        rep_seed = rep["seed"]
        # Raw (unrounded) thresholds are shared by test classification, bootstrap CI and predictions.csv.
        # Rounding is for display only (reported threshold fields / logs); rounding here would change
        # decisions when scores are dense (e.g. One-Class SVM decision values near 0).
        thresholds_rep = {c: float(rep["per_category"][c]["threshold"]) for c in CATS}
        per_cat_rep = {}
        for c in CATS:
            tm = rep["per_category"][c]["test"]
            cm = tm["confusion"]
            per_cat_rep[c] = {
                "auroc": tm["auroc"], "ap": tm["ap"], "f1": tm["f1"],
                "precision": tm["precision"], "recall": tm["recall"], "accuracy": tm["accuracy"],
                "threshold": rep["per_category"][c]["threshold"],
                "confusion": cm,
                "confusion_matrix": [[cm["tn"], cm["fp"]], [cm["fn"], cm["tp"]]],
                "confusion_matrix_labels": ["good", "bad"],
            }

        # post-hoc stratified bootstrap 95% CI on representative-seed test predictions
        ci = bootstrap_ci(
            {c: rep["per_category"][c]["test_scores"] for c in CATS},
            {c: rep["per_category"][c]["test_labels"] for c in CATS},
            thresholds_rep, CATS, n_boot=1000, seed=0)

        # predictions.csv (representative seed, 102 test rows in manifest order) ---------
        score_lookup = {}
        for c in CATS:
            for i, s in zip(rep["per_category"][c]["test_idx"], rep["per_category"][c]["test_scores"]):
                score_lookup[int(i)] = (float(s), float(thresholds_rep[c]))
        with open(out_dir / "predictions.csv", "w", encoding="utf-8") as f:
            f.write("path,score,pred,label,category\n")
            for i, r in enumerate(manifest):
                if r["split"] != "test":
                    continue
                s, t = score_lookup[i]
                y = test_labels[r["path"]]
                # .17g round-trips IEEE-754 doubles exactly, so score/threshold can be re-read
                # from this CSV to reproduce pred/metrics (8 decimals caused ties for dense scores).
                f.write(f"{r['path']},{s:.17g},{int(s >= t)},{int(y)},{r['category']}\n")

        timing = {"feature_and_fit": round(sum(r["fit_sec"] for r in seed_results), 2),
                  "total": round(time.time() - t_start, 2)}
        realized_predictions = int(sum(1 for r in manifest if r["split"] == "test"))

        metrics = {
            "task": "task2-image-anomaly",
            "exp_id": exp_id,
            "created_at": now_iso(),
            "seed": rep_seed,
            "seeds": seeds,
            "git_commit": git_commit(),
            "paradigm": paradigm,
            "threshold_rule": rule,
            "config": {
                "name": name,
                "group": cfg.get("group", ""),
                "feature": cfg.get("feature"),
                "augment": cfg.get("augment", []),
                "tta": cfg.get("tta", ["none"]),
                "preprocess": cfg.get("preprocess", []),
                "model": model,
                "model_params": cfg.get("model_params", {}),
                "param_grid": cfg.get("param_grid"),
                "val_fraction": float(cfg.get("val_fraction", 0.2)),
                "scope": cfg.get("scope", "per_category"),
                "fusion": cfg.get("fusion"),
            },
            "data": {
                "dataset": "Image_Anomaly_Detection",
                "n_train": n_train, "n_test": n_test, "n_test_labeled": realized_predictions,
                "val_fraction": float(cfg.get("val_fraction", 0.2)),
                "split": "per-category stratified holdout inside train pool (good/bad 80/20), split seeds = seeds",
                "test_counts": {"hazelnut": {"good": 40, "bad": 15}, "zipper": {"good": 32, "bad": 15}},
            },
            # top-level convenience fields (macro over categories, mean over seeds)
            "auroc": macro_agg["auroc"], "ap": macro_agg["ap"], "f1": macro_agg["f1"],
            "precision": macro_agg["precision"], "recall": macro_agg["recall"],
            "accuracy": macro_agg["accuracy"],
            "threshold": thresholds_rep,
            "per_category": per_cat_rep,
            "confusion_matrix": {c: per_cat_rep[c]["confusion"] for c in CATS},
            # full mean±std detail
            "metrics": {
                "macro": macro_agg,
                "per_category": per_cat_agg,
                "pooled_overall": pooled_agg,
            },
            "val": {"macro": macro_val_agg, "per_category": val_per_cat_agg},
            "test_per_seed": {
                str(r["seed"]): {
                    "threshold": {c: float(r["per_category"][c]["threshold"]) for c in CATS},
                    "per_category": {c: r["per_category"][c]["test"] for c in CATS},
                    "macro": r["macro"]["test"],
                    "pooled": r["pooled_test"],
                } for r in seed_results
            },
            "ci95_test_posthoc": ci,
            "chosen_per_seed": {
                str(r["seed"]): {c: r["per_category"][c]["info"] for c in CATS} for r in seed_results
            },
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
            "environment": env_info(),
            "timing_sec": timing,
        }
        (out_dir / "config.json").write_text(json.dumps(config_out, ensure_ascii=False, indent=2), encoding="utf-8")
        (out_dir / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")

        log("[summary] TEST macro (mean±std over %d seeds): AUROC=%.4f±%.4f  AP=%.4f±%.4f  F1=%.4f±%.4f  "
            "P=%.4f  R=%.4f  Acc=%.4f"
            % (len(seeds), macro_agg["auroc"], macro_agg["auroc_std"], macro_agg["ap"], macro_agg["ap_std"],
               macro_agg["f1"], macro_agg["f1_std"], macro_agg["precision"], macro_agg["recall"], macro_agg["accuracy"]))
        for c in CATS:
            d = per_cat_agg[c]
            log("[summary] %-8s AUROC=%.4f±%.4f AP=%.4f±%.4f F1=%.4f±%.4f (threshold_mean=%.6g)"
                % (c, d["auroc"], d["auroc_std"], d["ap"], d["ap_std"], d["f1"], d["f1_std"], d["threshold_mean"]))
        log(f"[done] results -> {out_dir}  ({timing['total']}s)")
    finally:
        fh.close()


if __name__ == "__main__":
    main()