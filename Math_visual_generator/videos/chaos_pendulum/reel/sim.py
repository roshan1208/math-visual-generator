"""1,000 double pendulums for the reel: the long video's model (sim.py next door: equal masses and arms, L = 1 m,
g = 9.81, both arms released from rest at 120 deg), each lower arm a billionth of a degree (1e-9 deg) more than
the previous one. RK4 at h = 1/4800 s, cached in build/crowd.npz.

Stored as the reference pendulum (k = 0) in float64 plus every pendulum's deviation from it in float32, so the
tiny early differences survive storage (absolute float32 angles would round them away).
   python sim.py      build the cache and print the spread timeline
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np

G, L = 9.81, 1.0
START = math.radians(120)
N = 1000
STEP_DEG = 1e-9                       # neighbouring pendulums differ by this much (lower arm)
HZ, SUB = 600, 8                      # stored samples per sim second; RK4 sub-steps per sample (h = 1/4800 s)
S_END = 23.0
CACHE = Path(__file__).parent / "build" / "crowd.npz"


def offsets():
    return np.radians(STEP_DEG * np.arange(N))


def deriv(a1, a2, w1, w2):
    """The long video's equations (sim.f_double), unrolled for speed."""
    d = a1 - a2
    sd, cd = np.sin(d), np.cos(d)
    den = L * (3 - np.cos(2 * d))
    dw1 = (-3 * G * np.sin(a1) - G * np.sin(a1 - 2 * a2) - 2 * sd * L * (w2 * w2 + w1 * w1 * cd)) / den
    dw2 = 2 * sd * (2 * w1 * w1 * L + 2 * G * np.cos(a1) + w2 * w2 * L * cd) / den
    return w1, w2, dw1, dw2


def integrate(a1, a2, w1, w2, T, hz=HZ, sub=SUB):
    """RK4; returns angles (samples, 2, n) at hz samples per second, including t = 0."""
    h = 1.0 / (hz * sub)
    out = np.empty((int(round(T * hz)) + 1, 2, len(a1)))
    out[0] = a1, a2
    for i in range(1, len(out)):
        for _ in range(sub):
            k1 = deriv(a1, a2, w1, w2)
            k2 = deriv(a1 + h / 2 * k1[0], a2 + h / 2 * k1[1], w1 + h / 2 * k1[2], w2 + h / 2 * k1[3])
            k3 = deriv(a1 + h / 2 * k2[0], a2 + h / 2 * k2[1], w1 + h / 2 * k2[2], w2 + h / 2 * k2[3])
            k4 = deriv(a1 + h * k3[0], a2 + h * k3[1], w1 + h * k3[2], w2 + h * k3[3])
            a1 = a1 + h / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
            a2 = a2 + h / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
            w1 = w1 + h / 6 * (k1[2] + 2 * k2[2] + 2 * k3[2] + k4[2])
            w2 = w2 + h / 6 * (k1[3] + 2 * k2[3] + 2 * k3[3] + k4[3])
        out[i] = a1, a2
    return out


def energy(a1, a2, w1, w2):
    """Total energy per unit mass of the double pendulum (equal point masses m at the joint and the tip)."""
    return (L * L * (w1 * w1 + 0.5 * w2 * w2 + w1 * w2 * np.cos(a1 - a2)) - G * L * (2 * np.cos(a1) + np.cos(a2)))


def build():
    z = np.zeros(N)
    A = integrate(np.full(N, START), START + offsets(), z, z.copy(), S_END)
    ref = A[:, :, 0].copy()
    dev = (A - ref[:, :, None]).astype(np.float32)
    # spread of the lower arm's angle across the crowd, in degrees (float64, before any rounding)
    spread = np.degrees(A[:, 1].max(1) - A[:, 1].min(1))
    CACHE.parent.mkdir(exist_ok=True)
    np.savez(CACHE, ref=ref, dev=dev, spread=spread)


_D = {}


def load():
    if not _D:
        if not CACHE.exists():
            build()
        d = np.load(CACHE)
        _D.update(ref=d["ref"], dev=d["dev"], spread=d["spread"])
    return _D


def angles(s):
    """(a1, a2), each shape (N,), at sim time s (linear interpolation between stored samples)."""
    d = load()
    x = min(max(s * HZ, 0.0), len(d["ref"]) - 1.000001)
    i = int(x)
    f = x - i
    ref = d["ref"][i] * (1 - f) + d["ref"][i + 1] * f
    dev = d["dev"][i].astype(np.float64) * (1 - f) + d["dev"][i + 1].astype(np.float64) * f   # float64: a float64 scalar
    # plus a float32 array would stay float32 and round the 1e-11 rad offsets away
    return ref[0] + dev[0], ref[1] + dev[1]


def spread_deg(s):
    d = load()["spread"]
    return float(np.interp(s * HZ, np.arange(len(d)), d))


def tips(a1, a2):
    """Joint and tip positions (x right, y up) of every pendulum, pivot at the origin."""
    jx, jy = L * np.sin(a1), -L * np.cos(a1)
    return jx, jy, jx + L * np.sin(a2), jy - L * np.cos(a2)


if __name__ == "__main__":
    import time
    t = time.time()
    build()
    print(f"built in {time.time() - t:.0f} s")
    d = load()
    for s in np.arange(0, S_END + 0.01, 0.5):
        a1, a2 = angles(s)
        _, _, tx, ty = tips(a1, a2)
        print(f"{s:5.1f}  lower-arm spread {spread_deg(s):10.3e} deg   tip spread {np.hypot(np.ptp(tx), np.ptp(ty)):9.2e} L")
