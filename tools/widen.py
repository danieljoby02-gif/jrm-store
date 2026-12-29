"""Makes a full width hero picture from a square product photo: the photo stays whole on the right, and its own left edge is stretched and softened to fill the rest."""
import os
import numpy as np
from PIL import Image, ImageFilter
def widen(src, out, W=2400, S=1080, R=300):
    if os.path.exists(out): return
    im = Image.open(src).convert('RGB').resize((S, S), Image.LANCZOS); a = np.asarray(im).astype(float); L = W - S
    d = np.arange(L, 0, -1) - 1.0                       # distance from the photo's edge
    u = R * (1 - np.exp(-d / R)); i = np.floor(u).astype(int); f = (u - i)[None, :, None]
    left = a[:, i] * (1 - f) + a[:, np.minimum(i + 1, S - 1)] * f
    full = np.concatenate([left, a], 1); base = Image.fromarray(full.astype('uint8')); res = full.copy()
    dist = np.maximum(L + 40 - np.arange(W), 0)[None, :, None]
    for r, start in ((4, 0), (12, 90), (30, 260), (60, 520)):
        b = np.asarray(base.filter(ImageFilter.GaussianBlur(r))).astype(float); t = np.clip((dist - start) / 220, 0, 1); res = res * (1 - t) + b * t
    res += np.random.default_rng(1).normal(0, 1.6, res.shape[:2])[..., None]      # a little grain hides banding
    Image.fromarray(np.clip(res, 0, 255).astype('uint8')).save(out, quality=86, optimize=True, progressive=True)
