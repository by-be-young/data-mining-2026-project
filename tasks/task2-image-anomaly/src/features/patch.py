"""Patch-level deep features for PaDiM / PatchCore-style image anomaly detection.

For DINOv2 ViT-B/14 at 224x224 the last-layer patch tokens form a 16x16 grid of
768-d vectors (256 patches per image, 602 images total).  Cached as float16
``data/processed/task2/patches/patch_dinov2_vitb14__<transform>.npy`` shaped
(602, 256, 768); float32 is restored on load.
"""
from __future__ import annotations

import time

import numpy as np

from .. import data
from .deep import DEEP_SPECS, create_model_with_weights

PATCH_SPECS = {
    "patch_dinov2_vitb14": {
        "backbone": "dinov2_vitb14",
        "candidates": DEEP_SPECS["dinov2_vitb14"].candidates,
        "input_size": 224,
        "extra_kwargs": {"img_size": 224, "dynamic_img_size": True},
        "note": "DINOv2 ViT-B/14 last-layer patch tokens (16x16 grid x 768-d) at 224x224",
    },
}


def extract_patches(name: str = "patch_dinov2_vitb14", input_size: int | None = None,
                    batch_size: int = 32, device: str | None = None,
                    transform: str = "none", verbose: bool = True) -> tuple[np.ndarray, dict]:
    """Extract patch tokens for the 602 images -> (array float16? no: float32 (602, 256, 768), meta)."""
    import torch

    spec = PATCH_SPECS[name]
    size = int(input_size or spec["input_size"])
    if device is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"
    torch.manual_seed(0)
    np.random.seed(0)

    errs = []
    model = None
    resolved = None
    source = None
    for cand in spec["candidates"]:
        kwargs = dict(spec["extra_kwargs"])
        kwargs["img_size"] = size
        try:
            model, source = create_model_with_weights(cand, num_classes=0, kwargs=kwargs)
            resolved = cand
            break
        except Exception as e:
            errs.append(f"{cand}: {type(e).__name__}: {e}")
    if model is None:
        raise RuntimeError("Could not create patch backbone:\n" + "\n".join(errs))
    model.eval().to(device)

    cfg = model.pretrained_cfg
    mean = np.asarray(cfg.get("mean", (0.485, 0.456, 0.406)), dtype=np.float32)
    std = np.asarray(cfg.get("std", (0.229, 0.224, 0.225)), dtype=np.float32)
    prefix = int(getattr(model, "num_prefix_tokens", 1))

    base = data.load_all_rgb_cached(size=size)
    imgs = base if transform in ("none", None) else data._apply_transform(base, transform)
    n = imgs.shape[0]
    mean_t = torch.from_numpy(mean).view(1, 3, 1, 1)
    std_t = torch.from_numpy(std).view(1, 3, 1, 1)

    feats = []
    t0 = time.time()
    with torch.inference_mode():
        for start in range(0, n, batch_size):
            batch = imgs[start:start + batch_size]
            x = torch.from_numpy(batch).permute(0, 3, 1, 2).float().div_(255.0)
            x = (x - mean_t) / std_t
            x = x.to(device, non_blocking=True)
            tokens = model.forward_features(x)             # (B, prefix + P, D)
            p = tokens[:, prefix:, :]
            b, npatch, d = p.shape
            g = int(round(npatch ** 0.5))
            if g * g != npatch:
                raise RuntimeError(f"Non-square patch grid: {npatch} patches")
            feats.append(p.reshape(b, npatch, d).float().cpu().numpy())
            if verbose and (start // batch_size) % 5 == 0:
                print(f"  [{name}] {min(start + batch_size, n)}/{n} images", flush=True)

    P = np.concatenate(feats, axis=0).astype(np.float32)   # (602, 256, 768)
    elapsed = time.time() - t0
    meta = {
        "feature": name,
        "transform": transform,
        "model_tag": resolved,
        "weights_source": source,
        "input_size": size,
        "grid": g,
        "n_patches": int(npatch),
        "dim": int(d),
        "dtype_stored": "float16",
        "device": device,
        "torch_version": torch.__version__,
        "extract_sec": round(elapsed, 1),
        "note": spec["note"],
    }
    return P, meta