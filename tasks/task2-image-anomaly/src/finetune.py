"""Fine-tuned CNN baseline for task2-image-anomaly: timm ResNet-18 (ImageNet-1k weights).

Supervised binary classification (good vs bad, BCE-with-logits on 1 logit); early
stopping and epoch selection use the train-internal VALIDATION split only (AUROC),
the test split is only scored with the selected best checkpoint at the end.
Data augmentation: random horizontal / vertical flip and random 90-degree rotations
(applied on the cached 224x224 uint8 tensors).  Runs on CPU (torch 2.16.0+cpu).
"""
from __future__ import annotations

import copy
import time

import numpy as np

from .features.deep import create_model_with_weights

BACKBONE = "resnet18.a1_in1k"


def _predict(model, imgs: np.ndarray, idx: np.ndarray, mean, std, batch_size: int = 64) -> np.ndarray:
    import torch

    model.eval()
    out = []
    with torch.inference_mode():
        for s in range(0, len(idx), batch_size):
            b = idx[s:s + batch_size]
            x = torch.from_numpy(imgs[b]).permute(0, 3, 1, 2).float().div_(255.0)
            x = (x - mean) / std
            logits = model(x).squeeze(1)
            out.append(torch.sigmoid(logits).numpy())
    return np.concatenate(out).astype(np.float64) if out else np.zeros(0)


def _augment(x, rng):
    """Random hflip / vflip / rot90 per sample (x: (B,3,H,W) float tensor)."""
    import torch

    b = x.shape[0]
    m = torch.from_numpy(rng.rand(b) < 0.5)
    if m.any():
        x[m] = torch.flip(x[m], dims=[3])
    m = torch.from_numpy(rng.rand(b) < 0.5)
    if m.any():
        x[m] = torch.flip(x[m], dims=[2])
    ks = rng.randint(0, 4, size=b)
    if (ks > 0).any():
        x = x.clone()
        for i in range(b):
            if ks[i]:
                x[i] = torch.rot90(x[i], int(ks[i]), dims=[1, 2])
    return x


def fit_predict(params: dict | None, imgs: np.ndarray,
                train_idx: np.ndarray, y_train: np.ndarray,
                val_idx: np.ndarray, y_val: np.ndarray,
                test_idx: np.ndarray, seed: int = 0, log=print):
    """Fine-tune ResNet-18 on train_idx, early-stop on val AUROC, score val & test."""
    import torch
    import torch.nn.functional as F
    from sklearn.metrics import roc_auc_score

    params = dict(params or {})
    max_epochs = int(params.get("max_epochs", 12))
    patience = int(params.get("patience", 3))
    lr = float(params.get("lr", 1e-4))
    weight_decay = float(params.get("weight_decay", 1e-4))
    batch_size = int(params.get("batch_size", 16))
    augment = params.get("augment", ["hflip", "vflip", "rot90"])
    if augment in (None, "none", False):
        augment = []
    pos_weight = params.get("pos_weight", None)
    pos_weight = None if pos_weight is None else float(pos_weight)

    torch.manual_seed(seed)
    np.random.seed(seed)
    rng = np.random.RandomState(seed)
    torch.set_num_threads(max(1, torch.get_num_threads()))

    model, source = create_model_with_weights(BACKBONE, num_classes=1)
    cfg = model.pretrained_cfg
    mean = torch.tensor(cfg.get("mean", (0.485, 0.456, 0.406)), dtype=torch.float32).view(1, 3, 1, 1)
    std = torch.tensor(cfg.get("std", (0.229, 0.224, 0.225)), dtype=torch.float32).view(1, 3, 1, 1)

    train_idx = np.asarray(train_idx)
    val_idx = np.asarray(val_idx)
    test_idx = np.asarray(test_idx)
    y_train = np.asarray(y_train, dtype=np.float32)
    y_val = np.asarray(y_val, dtype=int)
    pw = None if pos_weight is None else torch.tensor([pos_weight])

    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=weight_decay)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=max_epochs)

    best_auroc = -1.0
    best_epoch = 0
    best_state = None
    history = []
    t0 = time.time()
    for epoch in range(1, max_epochs + 1):
        model.train()
        perm = rng.permutation(len(train_idx))
        losses = []
        for s in range(0, len(perm), batch_size):
            sel = perm[s:s + batch_size]
            b = train_idx[sel]
            x = torch.from_numpy(imgs[b]).permute(0, 3, 1, 2).float().div_(255.0)
            x = (x - mean) / std
            if augment:
                x = _augment(x, rng)
            yb = torch.from_numpy(y_train[sel])
            logits = model(x).squeeze(1)
            loss = F.binary_cross_entropy_with_logits(logits, yb, pos_weight=pw)
            opt.zero_grad()
            loss.backward()
            opt.step()
            losses.append(float(loss.detach()))
        sched.step()

        val_scores = _predict(model, imgs, val_idx, mean, std)
        val_auroc = float(roc_auc_score(y_val, val_scores))
        history.append({"epoch": epoch, "train_loss": round(float(np.mean(losses)), 5), "val_auroc": round(val_auroc, 4)})
        log(f"  [finetune] epoch {epoch}/{max_epochs} loss={np.mean(losses):.4f} val_auroc={val_auroc:.4f}")
        if val_auroc > best_auroc + 1e-9:
            best_auroc = val_auroc
            best_epoch = epoch
            best_state = copy.deepcopy(model.state_dict())
        elif epoch - best_epoch >= patience:
            log(f"  [finetune] early stop at epoch {epoch} (best epoch {best_epoch}, val_auroc={best_auroc:.4f})")
            break

    model.load_state_dict(best_state)
    val_scores = _predict(model, imgs, val_idx, mean, std)
    test_scores = _predict(model, imgs, test_idx, mean, std)
    info = {
        "model": "finetune_resnet18", "backbone": BACKBONE, "weights_source": source,
        "augment": augment, "max_epochs": max_epochs, "patience": patience, "lr": lr,
        "weight_decay": weight_decay, "batch_size": batch_size, "pos_weight": pos_weight,
        "best_epoch": best_epoch, "best_val_auroc": round(float(best_auroc), 4),
        "history": history, "train_sec": round(time.time() - t0, 1),
    }
    return val_scores, test_scores, info