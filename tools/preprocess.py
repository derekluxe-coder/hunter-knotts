"""Preprocessing variants for historical manuscript images.

Rule (RESUME 24 + plan B2): a processed variant is a SEPARATE WITNESS, never a
replacement. Every output file is labeled with its method and parameters so a
reading can name exactly which pixels it came from. The 2 Sep 2026 failure —
a hard-binarized control page whose hairlines were destroyed — is the standing
caution: methods that threshold aggressively are last resorts, and any variant
used for a reading must pass its own known-answer control in the same run.

Methods:
  clahe     — Contrast Limited Adaptive Histogram Equalization (local contrast;
              good for uneven illumination, keeps tonality)
  bilateral — edge-preserving smoothing (suppresses speckle/background noise
              without blurring stroke edges)
  sauvola   — ADAPTIVE local binarization (windowed mean/std). Gentler than
              global Otsu on uneven pages, but still destroys hairlines where
              ink is faint — witness-rules apply.
  otsu      — global binarization; provided only as a documented contrast
              (what the bad 0009 scan looks like), not recommended.

All functions take and return PIL Images (grayscale where relevant).
"""
from __future__ import annotations

import numpy as np
from PIL import Image

import cv2


def _to_gray(im: Image.Image) -> Image.Image:
    return im if im.mode == "L" else im.convert("L")


def clahe(im: Image.Image, clip: float = 2.0, tile: int = 8) -> Image.Image:
    """Local contrast equalization; preserves tonality (no thresholding)."""
    g = np.asarray(_to_gray(im))
    eq = cv2.createCLAHE(clipLimit=clip, tileGridSize=(tile, tile)).apply(g)
    return Image.fromarray(eq)


def bilateral(im: Image.Image, d: int = 5, sigma: float = 50) -> Image.Image:
    """Edge-preserving denoise; keeps stroke boundaries sharp."""
    g = np.asarray(_to_gray(im))
    fl = cv2.bilateralFilter(g, d, sigma, sigma)
    return Image.fromarray(fl)


def _integral(img: np.ndarray) -> np.ndarray:
    return cv2.integral(img)


def sauvola(im: Image.Image, window: int = 25, k: float = 0.34, r: float = 128) -> Image.Image:
    """Sauvola adaptive threshold via integral images.

    T(x,y) = mean * (1 + k * (std/r - 1)); pixel < T => ink (0).
    Gentler than Otsu on uneven illumination, destructive on very faint ink.
    """
    g = np.asarray(_to_gray(im), dtype=np.float64)
    ii = _integral(g.astype(np.float64))
    ii2 = _integral(g * g)
    h, w = g.shape
    half = window // 2
    ys, xs = np.mgrid[0:h, 0:w]
    y0, y1 = np.maximum(ys - half, 0), np.minimum(ys + half + 1, h)
    x0, x1 = np.maximum(xs - half, 0), np.minimum(xs + half + 1, w)
    n = (y1 - y0) * (x1 - x0)
    s = ii[y1, x1] - ii[y0, x1] - ii[y1, x0] + ii[y0, x0]
    s2 = ii2[y1, x1] - ii2[y0, x1] - ii2[y1, x0] + ii2[y0, x0]
    mean = s / n
    var = np.maximum(s2 / n - mean * mean, 0)
    std = np.sqrt(var)
    t = mean * (1 + k * ((std / r) - 1))
    out = np.where(g < t, 0, 255).astype(np.uint8)
    return Image.fromarray(out)


def otsu(im: Image.Image) -> Image.Image:
    """Global binarization — the method that ruined the 0009 control. Kept for
    comparison/diagnosis only."""
    g = np.asarray(_to_gray(im))
    _, out = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return Image.fromarray(out)


METHODS = {
    "clahe": clahe,
    "bilateral": bilateral,
    "sauvola": sauvola,
    "otsu": otsu,
}


def apply(im: Image.Image, method: str, **params) -> tuple[Image.Image, str]:
    """Apply a named method; returns (image, label). The label encodes the
    method + params so any reading can cite exactly which witness it used."""
    if method not in METHODS:
        raise ValueError(f"unknown method {method!r}; known: {sorted(METHODS)}")
    out = METHODS[method](im, **params)
    ps = ",".join(f"{k}={v}" for k, v in params.items())
    label = method + (f"({ps})" if ps else "")
    return out, label
