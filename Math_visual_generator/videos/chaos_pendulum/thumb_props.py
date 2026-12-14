"""Poses and trails for the v2 thumbnails, sampled from the video's own simulation (sim.py)."""
import colorsys
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import sim  # noqa: E402

ARM = 0.62


def bobs(a1, a2, arm=ARM):
    x1, y1 = arm * np.sin(a1), -arm * np.cos(a1)
    return [x1, y1], [x1 + arm * np.sin(a2), y1 - arm * np.cos(a2)]


def props(name, p):
    twins, _, crowd = sim.load()
    if name == "A":
        t, tail = p.pop("t", 19.0), p.pop("tail", 1.6)
        pends = []
        for body, x, col in [(0, -1.35, "#18B8F0"), (1, 1.35, "#FF7A1A")]:
            i = int(t * sim.HZ)
            a, b = bobs(twins[i, 0, body], twins[i, 1, body])
            tr = [bobs(twins[j, 0, body], twins[j, 1, body])[1] for j in range(int((t - tail) * sim.HZ), i + 1, 4)]
            pends.append({"pivot": [x, 2.05, 0], "a": a, "b": b, "color": col, "trail": tr})
        p.update(pends=pends, frame={"x": [-2.5, 2.5], "y": 2.05, "z": -0.08})
        return p
    t, tail, k = p.pop("t", 14.0), p.pop("tail", 0.35), p.pop("k", 36)
    i = int(t * sim.CHZ)
    pends = []
    for n, j in enumerate(np.linspace(0, 999, k).astype(int)):
        col = "#%02X%02X%02X" % tuple(int(255 * c) for c in colorsys.hsv_to_rgb(n / k * 0.85, 0.75, 1.0))
        a, b = bobs(crowd[i, 0, j], crowd[i, 1, j], 0.9)
        tr = [bobs(crowd[m, 0, j], crowd[m, 1, j], 0.9)[1] for m in range(int((t - tail) * sim.CHZ), i + 1)]
        pends.append({"pivot": [0, 2.3, n * 0.002], "a": a, "b": b, "color": col, "trail": tr, "o": 0.75, "arm": 0.012})
    p.update(pends=pends, trailR=0.012)
    return p
