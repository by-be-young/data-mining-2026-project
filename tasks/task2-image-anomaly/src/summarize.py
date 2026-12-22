"""Aggregate all task2-image-anomaly experiment results into markdown + CSV tables.

Usage (from task dir):  python -m src.summarize
Outputs: figures/summary_table.md, figures/summary_table.csv
"""
from __future__ import annotations

import csv
import json

from .paths import FIGURES_DIR, RESULTS_DIR


def _feature_label(spec) -> str:
    if spec is None:
        return "-"
    if isinstance(spec, str):
        return spec
    if isinstance(spec, dict) and "name" in spec:
        p = spec.get("params") or {}
        return spec["name"] + (f"[{','.join(f'{k}={v}' for k, v in p.items())}]" if p else "")
    if isinstance(spec, dict) and "fusion" in spec:
        return "+".join(_feature_label(b) for b in spec["fusion"]) + f"({spec.get('mode', 'l2_concat')})"
    return str(spec)


def _preprocess_label(steps) -> str:
    if not steps:
        return "-"
    out = []
    for s in steps:
        if isinstance(s, str):
            out.append({"standardize": "Std", "l2": "L2", "none": "-"}.get(s, s))
        elif isinstance(s, dict) and "pca" in s:
            out.append(f"PCA{int(s['pca'])}")
        else:
            out.append(str(s))
    return "→".join(out)


def _model_label(model: str, params: dict, fusion: dict | None = None) -> str:
    params = params or {}
    if model == "ocsvm":
        return f"OCSVM(rbf,nu={params.get('nu', 0.05)})"
    if model == "iforest":
        return "IForest"
    if model == "lof":
        return f"LOF(k={params.get('n_neighbors', 10)})"
    if model == "pca_recon":
        return "PCA-recon"
    if model == "mahalanobis":
        return "Mahalanobis(LW)"
    if model == "knn":
        return f"kNN(k={params.get('k', 5)})"
    if model == "logreg":
        return f"LogReg(C={params.get('C', 1.0)})"
    if model == "svm":
        return f"SVC(C={params.get('C', 1.0)})"
    if model == "hgb":
        return "HistGB"
    if model == "rf":
        return "RF"
    if model == "mlp":
        return "MLP"
    if model == "padim":
        return f"PaDiM(d={params.get('d_sel', 64)})"
    if model == "patch_knn":
        return f"PatchKNN(B={params.get('bank_size', 8192)})"
    if model == "finetune_resnet18":
        return "FT-ResNet18"
    if model == "fusion":
        return "Fusion(score)"
    return model


def short_feature(d: dict) -> str:
    c = d.get("config", d)
    return _feature_label(c.get("feature"))


def load_superseded() -> dict[str, dict]:
    """Legacy exp_ids kept on disk for audit but excluded from canonical summaries.

    ``results/superseded.json`` lists old records whose predictions.csv could not
    reproduce their metrics (written before the threshold/CSV precision fix);
    the fixed re-exports keep the same config name under a new exp_id.
    """
    p = RESULTS_DIR / "superseded.json"
    if not p.exists():
        return {}
    data = json.loads(p.read_text(encoding="utf-8"))
    return {x["exp_id"]: x for x in data.get("superseded", [])}


def load_results(include_superseded: bool = False) -> list[dict]:
    superseded = {} if include_superseded else load_superseded()
    rows = []
    for m in RESULTS_DIR.glob("*/metrics.json"):
        try:
            r = json.loads(m.read_text(encoding="utf-8"))
            if r["exp_id"] in superseded:
                continue
            rows.append(r)
        except Exception as e:  # pragma: no cover
            print(f"[warn] skip {m}: {e}")
    rows.sort(key=lambda r: (r.get("created_at", ""), r["exp_id"]))
    return rows


def to_rows(results: list[dict]) -> list[dict]:
    out = []
    for d in results:
        m = d["metrics"]["macro"]
        pc = d["metrics"]["per_category"]
        c = d["config"]
        out.append({
            "exp_id": d["exp_id"],
            "config_name": c.get("name", ""),
            "group": c.get("group", ""),
            "paradigm": d.get("paradigm", ""),
            "feature": _feature_label(c.get("feature")),
            "preprocess": _preprocess_label(c.get("preprocess", [])),
            "model": _model_label(c.get("model", ""), c.get("model_params") or {}, c.get("fusion")),
            "threshold_rule": d.get("threshold_rule", ""),
            "n_seeds": len(d.get("seeds", [1])),
            "val_auroc": d["val"]["macro"]["auroc"],
            "val_ap": d["val"]["macro"]["ap"],
            "auroc": m["auroc"], "auroc_std": m["auroc_std"],
            "ap": m["ap"], "ap_std": m["ap_std"],
            "f1": m["f1"], "f1_std": m["f1_std"],
            "precision": m["precision"], "recall": m["recall"], "accuracy": m["accuracy"],
            "auroc_hazelnut": pc["hazelnut"]["auroc"], "auroc_zipper": pc["zipper"]["auroc"],
            "ap_hazelnut": pc["hazelnut"]["ap"], "ap_zipper": pc["zipper"]["ap"],
            "f1_hazelnut": pc["hazelnut"]["f1"], "f1_zipper": pc["zipper"]["f1"],
            "runtime_sec": d.get("runtime_sec", ""),
        })
    return out


def md_cell(v, nd=4):
    if v is None or v == "":
        return ""
    return f"{v:.{nd}f}"


def markdown_table(rows: list[dict]) -> str:
    head = ("| exp_id | config | group | paradigm | feature | preprocess | model | rule | "
            "val AUROC | val AP | AUROC | AP | F1 | P | R | Acc | AUROC h/z | AP h/z | F1 h/z |\n"
            "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    lines = [head]
    for r in rows:
        lines.append(
            f"| {r['exp_id']} | {r['config_name']} | {r['group']} | {r['paradigm']} | {r['feature']} | "
            f"{r['preprocess']} | {r['model']} | {r['threshold_rule']} | "
            f"{md_cell(r['val_auroc'])} | {md_cell(r['val_ap'])} | "
            f"{md_cell(r['auroc'])}±{md_cell(r['auroc_std'])} | {md_cell(r['ap'])}±{md_cell(r['ap_std'])} | "
            f"{md_cell(r['f1'])}±{md_cell(r['f1_std'])} | {md_cell(r['precision'])} | {md_cell(r['recall'])} | "
            f"{md_cell(r['accuracy'])} | {md_cell(r['auroc_hazelnut'])}/{md_cell(r['auroc_zipper'])} | "
            f"{md_cell(r['ap_hazelnut'])}/{md_cell(r['ap_zipper'])} | {md_cell(r['f1_hazelnut'])}/{md_cell(r['f1_zipper'])} |"
        )
    return "\n".join(lines)


def main() -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    results = load_results()
    if not results:
        raise SystemExit("no results found under results/*/metrics.json")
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