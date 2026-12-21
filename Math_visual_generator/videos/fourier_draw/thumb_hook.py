"""thumbs_v2.json hook (core/thumb_make.py): the real circle chain and trace for a thumbnail, from the video's own
drawings in cat.py, so the picture is what the circles actually draw.

props in:  shape ("cat" | "square"), n (circles summed for the trace), t (pen time, 0..1 of one drawing),
           t0 (where the drawn trace starts), show (rings drawn as objects), scale, roll (shift the path's start)
props out: rings [[cx, cy, r], ...] biggest first, chain [[x, y], ...] joints from centre to pen, trace [[x, y], ...]
Several machines side by side: props.machines = [{shape, n, t, ..., at: [x, y], neon}], each gets its own rings/chain/trace.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from cat import cat_path, coeffs, square  # noqa: E402


def props(variant, p):
    if "machines" in p:
        p["machines"] = [machine(dict(m)) for m in p["machines"]]
        return p
    return machine(p)


def machine(p):
    at = complex(*p.pop("at", [0, 0]))
    shape = p.pop("shape", "cat")
    n, t, t0 = p.pop("n", 300), p.pop("t", 0.85), p.pop("t0", 0.0)
    show, scale, roll = p.pop("show", 30), p.pop("scale", 1.0), p.pop("roll", 0.0)
    z = cat_path(4096) if shape == "cat" else square(4096, 1.9)
    z = np.roll(z, -int(roll * len(z))) * scale
    k, c = coeffs(z)
    base = c[k == 0][0] + at
    keep = k != 0
    k, c = k[keep][:n], c[keep][:n]
    arm = c * np.exp(2j * np.pi * k * t)
    chain = base + np.r_[0, np.cumsum(arm)]
    ts = np.linspace(t0, t, max(200, int(2400 * (t - t0))))
    tr = base + (c[None, :] * np.exp(2j * np.pi * np.outer(ts, k))).sum(1)
    p["rings"] = [[float(chain[i].real), float(chain[i].imag), float(abs(c[i]))] for i in range(min(show, n))]
    p["chain"] = [[float(q.real), float(q.imag)] for q in chain[:min(show, n) + 1]] + [[float(chain[-1].real), float(chain[-1].imag)]]
    p["trace"] = [[float(q.real), float(q.imag)] for q in tr]
    return p


if __name__ == "__main__":
    q = props("A", {"shape": "cat", "t": 0.85})
    print(len(q["rings"]), q["rings"][:6], q["chain"][-1], len(q["trace"]))
