"""Frozen pretrained deep image embeddings via timm (weights from Hugging Face Hub).

Every model is used strictly as a frozen feature extractor for the 602 task2 images:
ImageNet / self-supervised pretrained weights only, no task labels are involved.
An optional deterministic image transform (``hflip`` / ``vflip`` / ``rot180``) is
applied before the forward pass for TTA / train-time augmentation features.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from .. import data


@dataclass
class DeepSpec:
    candidates: list[str]
    input_size: int = 224
    extra_kwargs: dict = field(default_factory=dict)
    note: str = ""


DEEP_SPECS: dict[str, DeepSpec] = {
    "resnet50": DeepSpec(
        candidates=["resnet50.a1_in1k", "resnet50"],
        note="ResNet-50, ImageNet-1k supervised (timm / HF Hub)",
    ),
    "convnext_tiny": DeepSpec(
        candidates=["convnext_tiny.in12k_ft_in1k", "convnext_tiny.fb_in1k", "convnext_tiny"],
        note="ConvNeXt-Tiny, ImageNet-1k supervised (timm / HF Hub)",
    ),
    "vit_b16": DeepSpec(
        candidates=["vit_base_patch16_224.augreg_in21k_ft_in1k", "vit_base_patch16_224"],
        note="ViT-B/16, ImageNet-21k pretrain + ImageNet-1k finetune (timm / HF Hub)",
    ),
    "clip_vitb16": DeepSpec(
        candidates=["vit_base_patch16_clip_224.openai", "vit_base_patch16_clip_224.laion2b"],
        note="CLIP ViT-B/16 image encoder, OpenAI weights (timm / HF Hub)",
    ),
    "dinov2_vits14": DeepSpec(
        candidates=["vit_small_patch14_dinov2.lvd142m"],
        input_size=224,
        extra_kwargs={"img_size": 224, "dynamic_img_size": True},
        note="DINOv2 ViT-S/14 self-supervised (LVD-142M), 384-d (timm / HF Hub)",
    ),
    "dinov2_vitb14": DeepSpec(
        candidates=["vit_base_patch14_dinov2.lvd142m"],
        input_size=224,
        extra_kwargs={"img_size": 224, "dynamic_img_size": True},
        note="DINOv2 ViT-B/14 self-supervised (LVD-142M), 768-d (timm / HF Hub)",
    ),
}


def _hf_cache_snapshot(tag: str) -> Path | None:
    """Locate a timm model snapshot already present in the local Hugging Face hub cache."""
    hub = Path.home() / ".cache" / "huggingface" / "hub"
    repo = hub / f"models--timm--{tag}"
    cands = sorted(repo.glob("snapshots/*/model.safetensors"))
    return cands[0] if cands else None


def create_model_with_weights(tag: str, num_classes: int = 0, kwargs: dict | None = None):
    """Create a timm model with pretrained weights; fall back to the local HF cache snapshot
    when the Hub cannot be reached (e.g. offline / TLS interception)."""
    import timm

    kwargs = dict(kwargs or {})
    try:
        return timm.create_model(tag, pretrained=True, num_classes=num_classes, **kwargs), "hub"
    except Exception as hub_err:
        snap = _hf_cache_snapshot(tag)
        if snap is None:
            raise hub_err
        from safetensors.torch import load_file

        model = timm.create_model(tag, pretrained=False, num_classes=num_classes, **kwargs)
        sd = load_file(str(snap))
        res = model.load_state_dict(sd, strict=False)
        if len(res.unexpected_keys) and num_classes == 0:
            raise RuntimeError(f"Unexpected keys loading {tag} from cache: {res.unexpected_keys[:5]}")
        return model, "local_cache"


def _create_model(name: str, spec: DeepSpec, input_size: int | None):
    """Try candidate model tags until one loads (records the resolved tag)."""
    errs = []
    for cand in spec.candidates:
        kwargs = dict(spec.extra_kwargs)
        if "img_size" in kwargs and input_size is not None:
            kwargs["img_size"] = input_size
        try:
            model, source = create_model_with_weights(cand, num_classes=0, kwargs=kwargs)
            return model, cand, source
        except Exception as e:  # try next candidate / surface error at the end
            errs.append(f"{cand}: {type(e).__name__}: {e}")
    raise RuntimeError("Could not create any candidate model:\n" + "\n".join(errs))


def make_transforms(mean, std, input_size: int):
    """Return (pixel_mean, pixel_std) as float32 arrays (3,) (kept tiny; tensor ops in extract)."""
    return (np.asarray(mean, dtype=np.float32), np.asarray(std, dtype=np.float32))


def extract_deep(name: str, input_size: int | None = None,
                 batch_size: int = 64, device: str | None = None,
                 transform: str = "none",
                 verbose: bool = True) -> tuple[np.ndarray, dict]:
    """Extract frozen pretrained embeddings for all 602 images -> (X float32 (602, d), meta)."""
    import torch
    import timm

    spec = DEEP_SPECS[name]
    size = int(input_size or spec.input_size)
    if device is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"

    torch.manual_seed(0)
    np.random.seed(0)

    model, resolved, source = _create_model(name, spec, size)
    model.eval().to(device)

    cfg = model.pretrained_cfg
    mean = np.asarray(cfg.get("mean", (0.485, 0.456, 0.406)), dtype=np.float32)
    std = np.asarray(cfg.get("std", (0.229, 0.224, 0.225)), dtype=np.float32)
    hf_hub_id = cfg.get("hf_hub_id", "")

    if transform in ("none", None):
        imgs = data.load_all_rgb_cached(size=size)             # (602, size, size, 3) uint8
    else:  # transformed views are cheap derived arrays; not cached separately by data.py
        base = data.load_all_rgb_cached(size=size)
        imgs = data._apply_transform(base, transform)
    n = imgs.shape[0]
    feats = []
    t0 = time.time()
    mean_t = torch.from_numpy(mean).view(1, 3, 1, 1)
    std_t = torch.from_numpy(std).view(1, 3, 1, 1)
    with torch.inference_mode():
        for start in range(0, n, batch_size):
            batch = imgs[start:start + batch_size]
            x = torch.from_numpy(batch).permute(0, 3, 1, 2).float().div_(255.0)
            x = (x - mean_t) / std_t
            x = x.to(device, non_blocking=True)
            out = model(x)
            if out.ndim > 2:                                  # safety: pool token maps
                out = out.mean(dim=1)
            feats.append(out.float().cpu().numpy())
            if verbose and (start // batch_size) % 5 == 0:
                print(f"  [{name}] {min(start + batch_size, n)}/{n} images", flush=True)
    X = np.concatenate(feats, axis=0).astype(np.float32)
    elapsed = time.time() - t0
    meta = {
        "feature": name,
        "transform": transform,
        "model_tag": resolved,
        "weights_source": source,
        "hf_hub_id": str(hf_hub_id),
        "input_size": size,
        "mean": [float(v) for v in mean],
        "std": [float(v) for v in std],
        "dim": int(X.shape[1]),
        "n_params_m": round(sum(p.numel() for p in model.parameters()) / 1e6, 1),
        "device": device,
        "batch_size": batch_size,
        "torch_version": torch.__version__,
        "timm_version": timm.__version__,
        "extract_sec": round(elapsed, 1),
        "note": spec.note,
    }
    return X, meta