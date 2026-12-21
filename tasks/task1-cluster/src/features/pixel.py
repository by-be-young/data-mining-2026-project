"""Raw-pixel baseline features (E0): downsampled RGB image flattened to a vector."""
from __future__ import annotations

import numpy as np

from .. import data


def pixel_feature(size: int = 32) -> tuple[np.ndarray, dict]:
    """All images resized to size x size (bicubic) -> flatten (size*size*3) in [0, 1]."""
    imgs = data.load_all_rgb(size=size)                      # (600, size, size, 3) uint8
    X = imgs.reshape(imgs.shape[0], -1).astype(np.float32) / 255.0
    meta = {"feature": "pixel", "size": size, "dim": int(X.shape[1])}
    return X, meta