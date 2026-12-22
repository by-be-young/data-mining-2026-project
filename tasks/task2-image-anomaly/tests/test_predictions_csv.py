"""CSV readback consistency tests for task2-image-anomaly.

Every canonical ``results/<exp_id>/predictions.csv`` (representative seed 0, 102 test rows)
must reproduce the representative-seed metrics recorded in ``metrics.json``:

  * per-category confusion matrix [TN, FP, FN, TP] and binary metrics;
  * macro-averaged metrics over the two categories;
  * ``pred`` must equal ``score >= per_category[<cat>].threshold`` at the raw
    (unrounded) threshold stored in metrics.json.

Legacy records listed in ``results/superseded.json`` are kept untouched for audit
and are skipped here (their fixed re-exports are validated instead).

Run from ``tasks/task2-image-anomaly``::

    .\\.venv\\Scripts\\python.exe -m unittest discover -s tests -v
"""
from __future__ import annotations

import csv
import sys
import unittest
from pathlib import Path

import numpy as np
from sklearn.metrics import average_precision_score, roc_auc_score

TASK_DIR = Path(__file__).resolve().parents[1]
if str(TASK_DIR) not in sys.path:
    sys.path.insert(0, str(TASK_DIR))

from src.paths import CONFIGS_DIR, RESULTS_DIR  # noqa: E402
from src.summarize import load_results, load_superseded  # noqa: E402

CATS = ("hazelnut", "zipper")
METRIC_KEYS = ("auroc", "ap", "f1", "precision", "recall", "accuracy")
# expected test-set composition: hazelnut 40 good + 15 bad = 55; zipper 32 good + 15 bad = 47
TEST_COUNTS = {"hazelnut": (40, 15), "zipper": (32, 15)}


def _f1(tp: int, fp: int, fn: int) -> float:
    denom = 2 * tp + fp + fn
    return (2.0 * tp / denom) if denom else 0.0


def _read_predictions(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _recompute(rows: list[dict]) -> dict:
    y = np.asarray([int(r["label"]) for r in rows], dtype=int)
    p = np.asarray([int(r["pred"]) for r in rows], dtype=int)
    s = np.asarray([float(r["score"]) for r in rows], dtype=np.float64)
    tp = int(((p == 1) & (y == 1)).sum())
    fp = int(((p == 1) & (y == 0)).sum())
    fn = int(((p == 0) & (y == 1)).sum())
    tn = int(((p == 0) & (y == 0)).sum())
    n = len(y)
    return {
        "auroc": float(roc_auc_score(y, s)),
        "ap": float(average_precision_score(y, s)),
        "f1": _f1(tp, fp, fn),
        "precision": tp / (tp + fp) if (tp + fp) else 0.0,
        "recall": tp / (tp + fn) if (tp + fn) else 0.0,
        "accuracy": (tp + tn) / n if n else 0.0,
        "confusion": {"tn": tn, "fp": fp, "fn": fn, "tp": tp},
        "n": n,
    }


class PredictionsCsvConsistencyTest(unittest.TestCase):
    def test_canonical_result_count_matches_configs(self):
        results = load_results()
        configs = sorted(CONFIGS_DIR.glob("*.yaml"))
        self.assertEqual(len(configs), 45)
        self.assertEqual(len(results), len(configs))
        names = sorted(r["config"]["name"] for r in results)
        self.assertEqual(len(set(names)), len(configs), "canonical results must have one row per config")
        self.assertEqual(names, sorted(p.stem for p in configs))

    def test_superseded_records_are_kept_and_replaced(self):
        superseded = load_superseded()
        self.assertTrue(superseded, "expected superseded.json to document re-exported OCSVM records")
        canonical = {r["exp_id"]: r for r in load_results()}
        for old_id, meta in superseded.items():
            old_dir = RESULTS_DIR / old_id
            self.assertTrue((old_dir / "metrics.json").exists(), f"legacy record missing: {old_id}")
            self.assertTrue((old_dir / "predictions.csv").exists(), f"legacy csv missing: {old_id}")
            new_id = meta.get("replaced_by")
            self.assertIn(new_id, canonical, f"replacement record missing: {new_id}")
            old_name = _read_metrics(old_dir)["config"]["name"]
            self.assertEqual(old_name, canonical[new_id]["config"]["name"])
            self.assertNotIn(old_id, canonical)

    def test_every_canonical_csv_reproduces_metrics_json(self):
        results = load_results()
        self.assertEqual(len(results), 45)
        for m in results:
            exp_id = m["exp_id"]
            rows = _read_predictions(RESULTS_DIR / exp_id / "predictions.csv")
            with self.subTest(exp_id=exp_id):
                self.assertEqual(len(rows), 102)
                self.assertEqual(set(rows[0].keys()), {"path", "score", "pred", "label", "category"})
                ref_seed = m["test_per_seed"]["0"]
                macro = {}
                for c in CATS:
                    sub = [r for r in rows if r["category"] == c]
                    n_good, n_bad = TEST_COUNTS[c]
                    self.assertEqual(len(sub), n_good + n_bad)
                    self.assertEqual(sum(int(r["label"]) for r in sub), n_bad)
                    got = _recompute(sub)
                    ref = ref_seed["per_category"][c]
                    self.assertEqual(got["confusion"], ref["confusion"], f"{exp_id}/{c} confusion mismatch")
                    for k in METRIC_KEYS:
                        self.assertAlmostEqual(got[k], ref[k], places=12, msg=f"{exp_id}/{c}/{k}")
                        self.assertAlmostEqual(got[k], m["per_category"][c][k], places=12,
                                               msg=f"{exp_id}/{c}/{k} (top-level)")
                        macro[k] = macro.get(k, 0.0) + got[k] / len(CATS)
                    # pred column must be produced by the raw threshold recorded in metrics.json
                    thr = float(m["per_category"][c]["threshold"])
                    self.assertEqual(thr, float(ref["threshold"]))
                    for r in sub:
                        self.assertEqual(int(r["pred"]), int(float(r["score"]) >= thr),
                                         f"{exp_id}/{c}: pred != (score >= raw threshold) at {r['path']}")
                for k in METRIC_KEYS:
                    self.assertAlmostEqual(macro[k], ref_seed["macro"][k], places=12,
                                           msg=f"{exp_id}/macro/{k}")
                # top-level representative thresholds are stored raw (not display-rounded)
                self.assertEqual(m["threshold"], m["test_per_seed"]["0"]["threshold"])


def _read_metrics(result_dir: Path) -> dict:
    import json

    return json.loads((result_dir / "metrics.json").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main(verbosity=2)