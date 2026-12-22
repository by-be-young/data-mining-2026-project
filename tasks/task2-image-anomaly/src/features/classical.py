"""Classical hand-crafted image features (single image, uint8 RGB in, 1-D float32 out).

Same definitions as task1-cluster (so the two tasks share a feature vocabulary):
color histogram RGB+HSV+Lab (288d), HOG (1296d), uniform LBP 2x2 grid (40d),
GLCM stats (18d), Gabor responses (48d), plus edge density (1d, Canny).
"""
from __future__ import annotations

import cv2
import numpy as np
from skimage.color import rgb2gray
from skimage.feature import graycomatrix, graycoprops, hog, local_binary_pattern


def _gray01(rgb: np.ndarray) -> np.ndarray:
    return rgb2gray(rgb).astype(np.float32)  # float in [0, 1]


def color_hist(rgb: np.ndarray, bins: int = 32) -> np.ndarray:
    """Per-channel histograms in RGB / HSV / Lab (32 bins each) -> 3*3*32 = 288 dims."""
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)   # H in [0, 180), S/V in [0, 256)
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)   # 8-bit Lab
    specs = [
        (rgb, [(0, 256)] * 3),
        (hsv, [(0, 180), (0, 256), (0, 256)]),
        (lab, [(0, 256)] * 3),
    ]
    feats = []
    for arr, ranges in specs:
        for c in range(3):
            h, _ = np.histogram(arr[..., c], bins=bins, range=ranges[c])
            h = h.astype(np.float32)
            h /= h.sum() + 1e-12
            feats.append(h)
    return np.concatenate(feats)


def hog_feature(rgb: np.ndarray, orientations: int = 9,
                pixels_per_cell: int = 32, cells_per_block: int = 2) -> np.ndarray:
    """HOG descriptor on 224x224 grayscale -> (7x7 cells, 6x6 blocks x 2x2 x 9) = 1296 dims."""
    g = _gray01(rgb)
    return hog(
        g,
        orientations=orientations,
        pixels_per_cell=(pixels_per_cell, pixels_per_cell),
        cells_per_block=(cells_per_block, cells_per_block),
        block_norm="L2-Hys",
        feature_vector=True,
    ).astype(np.float32)


def lbp_feature(rgb: np.ndarray, P: int = 8, R: int = 1, grid: int = 2) -> np.ndarray:
    """Uniform LBP histogram on a 2x2 spatial grid -> 4 * (P+2) = 40 dims."""
    g = (_gray01(rgb) * 255).astype(np.uint8)
    lbp = local_binary_pattern(g, P, R, method="uniform")
    n_bins = P + 2
    H, W = lbp.shape
    feats = []
    for i in range(grid):
        for j in range(grid):
            patch = lbp[i * H // grid:(i + 1) * H // grid, j * W // grid:(j + 1) * W // grid]
            h, _ = np.histogram(patch, bins=n_bins, range=(0, n_bins))
            h = h.astype(np.float32)
            h /= h.sum() + 1e-12
            feats.append(h)
    return np.concatenate(feats)


def glcm_feature(rgb: np.ndarray, levels: int = 32,
                 distances: tuple[int, ...] = (1, 2, 4),
                 angles: tuple[float, ...] = (0.0, np.pi / 4, np.pi / 2, 3 * np.pi / 4)) -> np.ndarray:
    """Gray-level co-occurrence statistics averaged over angles -> 3 distances x 6 props = 18 dims."""
    g = (_gray01(rgb) * 255).astype(np.uint8)
    q = (g.astype(np.float32) / 256.0 * levels).astype(np.uint8)
    m = graycomatrix(q, distances=list(distances), angles=list(angles),
                     levels=levels, symmetric=True, normed=True)
    props = ["contrast", "dissimilarity", "homogeneity", "energy", "correlation", "ASM"]
    feats = [graycoprops(m, p).mean(axis=1) for p in props]
    return np.concatenate(feats).astype(np.float32)


def gabor_feature(rgb: np.ndarray, wavelengths: tuple[float, ...] = (4.0, 8.0, 16.0),
                  orientations: int = 8, gamma: float = 0.5) -> np.ndarray:
    """Gabor filter-bank response statistics: 3 wavelengths x 8 orientations x (mean, std) = 48 dims."""
    g = _gray01(rgb)
    feats = []
    for lam in wavelengths:
        sigma = 0.56 * lam
        ksize = int(np.ceil(3 * sigma)) * 2 + 1
        for t in range(orientations):
            theta = t * np.pi / orientations
            kernel = cv2.getGaborKernel((ksize, ksize), sigma, theta, lam, gamma, 0, ktype=cv2.CV_32F)
            kernel -= kernel.mean()
            resp = cv2.filter2D(g, cv2.CV_32F, kernel)
            mag = np.abs(resp)
            feats.extend([float(mag.mean()), float(mag.std())])
    return np.asarray(feats, dtype=np.float32)


def edge_density(rgb: np.ndarray, t1: int = 60, t2: int = 150) -> np.ndarray:
    """Canny edge density: fraction of edge pixels + gradient magnitude stats -> 3 dims."""
    g = (_gray01(rgb) * 255).astype(np.uint8)
    edges = cv2.Canny(g, t1, t2)
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3)
    mag = np.sqrt(gx * gx + gy * gy)
    return np.array([edges.mean() / 255.0, mag.mean() / 255.0, mag.std() / 255.0], dtype=np.float32)


BUILDERS = {
    "colorhist": color_hist,
    "hog": hog_feature,
    "lbp": lbp_feature,
    "glcm": glcm_feature,
    "gabor": gabor_feature,
    "edge": edge_density,
}

DIMS = {
    "colorhist": 288,
    "hog": 1296,
    "lbp": 40,
    "glcm": 18,
    "gabor": 48,
    "edge": 3,
}

ALL_NAMES = ["colorhist", "hog", "lbp", "glcm", "gabor", "edge"]


def extract_array(feature_name: str, imgs: np.ndarray, verbose: bool = True) -> np.ndarray:
    """Apply one classical builder to a stacked uint8 array (N, H, W, 3) -> float32 (N, d)."""
    if feature_name == "classical":
        blocks = [extract_array(n, imgs, verbose=False) for n in ALL_NAMES]
        return np.concatenate(blocks, axis=1).astype(np.float32)
    fn = BUILDERS[feature_name]
    out = []
    for i in range(imgs.shape[0]):
        out.append(fn(imgs[i]))
        if verbose and (i + 1) % 100 == 0:
            print(f"  [{feature_name}] {i + 1}/{imgs.shape[0]} images", flush=True)
    return np.stack(out, axis=0).astype(np.float32)