"""Run multiple task2-image-anomaly configs sequentially, skipping already-evaluated ones.

From task dir:
    python -m src.run_batch e0_*.yaml e1_*.yaml
    python -m src.run_batch "e2_*.yaml" --force
"""
from __future__ import annotations

import argparse
import json

import yaml

from .paths import CONFIGS_DIR, RESULTS_DIR
from .run import main as run_main


def evaluated_names() -> set[str]:
    names = set()
    for m in RESULTS_DIR.glob("*/metrics.json"):
        try:
            names.add(json.loads(m.read_text(encoding="utf-8"))["config"]["name"])
        except Exception:
            pass
    return names


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description="Run task2-image-anomaly configs sequentially")
    ap.add_argument("patterns", nargs="*", default=["*.yaml"], help="glob patterns over configs/ (e.g. 'e1_*.yaml')")
    ap.add_argument("--force", action="store_true", help="re-run even if a result with the same config name exists")
    args = ap.parse_args(argv)
    files = sorted({p for pat in (args.patterns or ["*.yaml"]) for p in CONFIGS_DIR.glob(pat)})
    if not files:
        raise SystemExit(f"No config matched: {args.patterns}")
    done = set() if args.force else evaluated_names()
    for f in files:
        cfg = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
        name = cfg.get("name") or f.stem
        if name in done:
            print(f"[skip] {name} (already evaluated; use --force to re-run)")
            continue
        print(f"\n=== [batch] {name} ({f.name}) ===", flush=True)
        run_main(["--config", str(f)])


if __name__ == "__main__":
    main()