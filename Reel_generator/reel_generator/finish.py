"""Final-look pass: colour grade + film grain on the composited frame.

Clean vector animation reads as "generated"; a touch of grain and a gentle
contrast curve unify every layer (animation, photos, captions) into one image.
Grain frames come from a small pre-built pool so cost stays negligible.
"""
from __future__ import annotations

import numpy as np

# (contrast, saturation, shadow_tint RGB offset, highlight_tint RGB offset)
GRADES = {
    "clean":     (1.00, 1.00, (0, 0, 0), (0, 0, 0)),
    "cinematic": (1.10, 1.06, (-3, 1, 6), (5, 2, -4)),   # teal shadows, warm highlights
    "warm":      (1.06, 1.04, (2, 0, -2), (8, 3, -6)),
}
GRAIN_POOL = 8


def _grade_lut(name: str) -> np.ndarray:
    contrast, _sat, shadow, high = GRADES[name]
    x = np.linspace(0, 1, 256)
    curve = np.clip(0.5 + (x - 0.5) * contrast, 0, 1)
    lut = np.stack([curve * 255] * 3, axis=1)
    weight_s = (1 - x)[:, None]
    weight_h = x[:, None]
    lut += weight_s * np.array(shadow) + weight_h * np.array(high)
    return np.clip(lut, 0, 255).astype(np.uint8)


def make_finisher(frame_size: tuple[int, int], fps: int, grade: str = "cinematic",
                  grain: float = 0.035, vignette: float = 0.45, seed: int = 11):
    """Return fn(get_frame, t) -> frame for moviepy's `transform`.

    Grade, vignette and grain are folded into one pass: compositing a
    full-frame vignette layer per frame was the single biggest render cost.
    """
    width, height = frame_size
    if grade not in GRADES:
        raise ValueError(f"unknown grade {grade!r}; choose from {sorted(GRADES)}")
    lut = _grade_lut(grade).T.astype(np.float32).copy()   # (3, 256), float: take() yields float directly
    yy, xx = np.mgrid[0:height, 0:width]
    dist = np.sqrt(((xx - width / 2) / (width / 2)) ** 2 + ((yy - height / 2) / (height / 2)) ** 2)
    shade = (1.0 - np.clip((dist - 0.75) / 0.65, 0.0, 1.0) * vignette).astype(np.float32)
    rng = np.random.default_rng(seed)
    # Luma-only grain (monochrome noise) looks like film, coloured noise like a bad webcam.
    pool = [(rng.standard_normal((height, width)) * grain * 255).astype(np.float32)
            for _ in range(GRAIN_POOL)]

    tmp = np.empty((height, width), dtype=np.float32)

    def finish(get_frame, t):
        frame = get_frame(t)
        out = np.empty((height, width, 3), dtype=np.uint8)
        noise = pool[int(t * fps) % GRAIN_POOL]
        for c in range(3):  # per-channel 2-D ops are ~2x faster than broadcasting (H,W,1)
            np.take(lut[c], frame[..., c], out=tmp)
            np.multiply(tmp, shade, out=tmp)
            if grain > 0:
                np.add(tmp, noise, out=tmp)
            np.clip(tmp, 0, 255, out=tmp)
            out[..., c] = tmp
        return out

    return finish
