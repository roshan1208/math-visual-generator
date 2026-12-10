"""Precomputed pendulum trajectories for scene.py (same model as verify.py), cached in build/sim.npz.

Every array is sampled at HZ samples per simulated second; scene.py reads them by sim time, so each render chunk
sees identical motion. Angles in radians from straight down.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np

G, L, START, HZ = 9.81, 1.0, math.radians(120), 240
SHZ, CHZ = 120, 60  # sample rates of the single pair and the crowd
CACHE = Path(__file__).parent / "build" / "sim.npz"


def f_double(s):
    a1, a2, w1, w2 = s
    d = a1 - a2
    den = L * (3 - np.cos(2 * d))
    dw1 = (-3 * G * np.sin(a1) - G * np.sin(a1 - 2 * a2) - 2 * np.sin(d) * L * (w2 * w2 + w1 * w1 * np.cos(d))) / den
    dw2 = 2 * np.sin(d) * (2 * w1 * w1 * L + 2 * G * np.cos(a1) + w2 * w2 * L * np.cos(d)) / den
    return np.array([w1, w2, dw1, dw2])


def f_single(s):
    return np.array([s[1], -G / L * np.sin(s[0])])


def integrate(f, s, T, sub=10, hz=HZ):
    """RK4 with hz*sub steps per second, recording every sub-th; returns (samples, n_state, n_bodies)."""
    h, out = 1 / (hz * sub), [s.copy()]
    for _ in range(int(T * hz)):
        for _ in range(sub):
            k1 = f(s); k2 = f(s + h / 2 * k1); k3 = f(s + h / 2 * k2); k4 = f(s + h * k3)
            s = s + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        out.append(s.copy())
    return np.array(out)


def build():
    # twin doubles: lower arm offsets 0, 1e-9 deg, 1e-12 deg (the "closer" pair)
    offs = np.radians([0.0, 1e-9, 1e-12])
    s = np.array([np.full(3, START), START + offs, np.zeros(3), np.zeros(3)])
    # the first 25 s at verify.py's step (~1e-4 s), so the 1e-12 pair splits on time too; then coarser, to 90 s
    fine = integrate(f_double, s, 25, sub=42)
    rest = integrate(f_double, fine[-1], 65)
    twins = np.concatenate([fine, rest[1:]])[:, :2]           # (n, 2, 3): a1, a2 per body
    # single twins
    s = np.array([[START, START + math.radians(1e-9)], [0.0, 0.0]])
    single = integrate(f_single, s, 215, sub=20, hz=SHZ)[:, :1]  # (n, 1, 2), SHZ samples/s
    # a thousand doubles fanned over a millionth of a degree (coarser steps: illustrative, still the same physics)
    offs = np.radians(np.linspace(0, 1e-6, 1000))
    s = np.array([np.full(1000, START), START + offs, np.zeros(1000), np.zeros(1000)])
    crowd = integrate(f_double, s, 90, sub=16, hz=CHZ)[:, :2].astype(np.float32)  # CHZ samples/s
    CACHE.parent.mkdir(exist_ok=True)
    np.savez_compressed(CACHE, twins=twins, single=single, crowd=crowd)


def load():
    if not CACHE.exists():
        build()
    d = np.load(CACHE)
    return d["twins"], d["single"], d["crowd"]


def sample(arr, s, hz=HZ):
    """Linear interpolation of arr (samples first) at sim time s (clamped)."""
    x = min(max(s * hz, 0.0), len(arr) - 1.001)
    i = int(x)
    return arr[i] + (arr[i + 1] - arr[i]) * (x - i)


if __name__ == "__main__":
    import time
    t = time.time()
    build()
    tw, si, cr = load()
    gap = np.degrees(np.abs(tw[:, 1, 0] - tw[:, 1, 1]))
    print(f"built in {time.time() - t:.1f}s; twins {tw.shape}, crowd {cr.shape}; 1e-9 gap > 1 deg at "
          f"{np.argmax(gap > 1) / HZ:.2f} s")
