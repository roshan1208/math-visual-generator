"""Procedural sound design for long-form (numpy synthesis: licence-free, deterministic).

Events come from the studio timeline (scene starts, transition types, element entrances), so every whoosh,
hit and tick lands exactly on the picture.
"""
from __future__ import annotations

import numpy as np

SR = 44100


def _env(n, a=0.01, r=0.2, shape=2.0):
    t = np.linspace(0, 1, n, dtype=np.float32)
    att = np.clip(t / max(a, 1e-4), 0, 1)
    rel = np.clip((1 - t) / max(r, 1e-4), 0, 1) ** shape
    return att * rel


def _norm(x):
    m = float(np.abs(x).max()) or 1.0
    return (x / m).astype(np.float32)


def _onepole(x, coef):
    """Low-pass with a per-sample coefficient array (0..1, higher = brighter)."""
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += coef[i] * (x[i] - acc)
        y[i] = acc
    return y


def whoosh(d=0.55, seed=0):
    rng = np.random.default_rng(seed)
    n = int(SR * d)
    noise = rng.normal(0, 1, n).astype(np.float32)
    t = np.linspace(0, 1, n, dtype=np.float32)
    sweep = 0.02 + 0.35 * np.clip(np.sin(np.pi * t), 0, 1) ** 2          # brightness rises to the cut, then falls
    lp = _onepole(noise, sweep)
    hp = lp - _onepole(lp, np.full(n, 0.02, np.float32))
    env = np.clip(np.sin(np.pi * t), 0, 1) ** 1.6
    return _norm(hp * env)


def hit(d=1.1, seed=1):
    rng = np.random.default_rng(seed)
    n = int(SR * d)
    t = np.arange(n, dtype=np.float32) / SR
    f = 46 + 70 * np.exp(-t * 18)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.2)
    noise = _onepole(rng.normal(0, 1, n).astype(np.float32), np.full(n, 0.18, np.float32)) * np.exp(-t * 26)
    tail = np.zeros(n, np.float32)
    for k, g in ((int(SR * 0.045), 0.35), (int(SR * 0.11), 0.22), (int(SR * 0.19), 0.12)):
        tail[k:] += (sub[:-k] + noise[:-k]) * g
    return _norm(sub + 0.55 * noise + tail)


def riser(d=2.2, seed=2):
    rng = np.random.default_rng(seed)
    n = int(SR * d)
    t = np.linspace(0, 1, n, dtype=np.float32)
    f = 180 * (6 ** t)
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.35
    noise = _onepole(rng.normal(0, 1, n).astype(np.float32), 0.02 + 0.4 * t ** 2)
    env = t ** 2.4
    return _norm((tone + noise) * env)


def pop(d=0.11, f0=880, seed=3):
    n = int(SR * d)
    t = np.arange(n, dtype=np.float32) / SR
    f = f0 * np.exp(-t * 14)
    return _norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 38))


def tick(d=0.035, seed=4):
    rng = np.random.default_rng(seed)
    n = int(SR * d)
    x = rng.normal(0, 1, n).astype(np.float32) * np.exp(-np.arange(n) / (SR * 0.004))
    return _norm(x - _onepole(x, np.full(n, 0.08, np.float32)))


def paper(d=0.5, seed=5):
    rng = np.random.default_rng(seed)
    n = int(SR * d)
    t = np.linspace(0, 1, n, dtype=np.float32)
    x = _onepole(rng.normal(0, 1, n).astype(np.float32), 0.25 + 0.2 * np.clip(np.sin(np.pi * t), 0, 1))
    grit = (rng.random(n) > 0.995).astype(np.float32) * rng.normal(0, 3, n).astype(np.float32)
    return _norm((x + grit) * np.clip(np.sin(np.pi * t), 0, 1) ** 1.2)


def shutter(seed=6):
    a = tick(0.03, seed)
    b = tick(0.04, seed + 1)
    out = np.zeros(int(SR * 0.16), np.float32)
    out[:len(a)] += a
    out[int(SR * 0.09):int(SR * 0.09) + len(b)] += b * 0.8
    return _norm(out)


def blip(seed=7):
    n = int(SR * 0.07)
    t = np.arange(n, dtype=np.float32) / SR
    one = np.sin(2 * np.pi * 1320 * t) * np.exp(-t * 40)
    out = np.zeros(int(SR * 0.19), np.float32)
    out[:n] += one
    out[int(SR * 0.11):int(SR * 0.11) + n] += one * 0.7
    return _norm(out)


def typing(d=2.0, seed=8):
    rng = np.random.default_rng(seed)
    out = np.zeros(int(SR * d), np.float32)
    t = 0.0
    while t < d - 0.05:
        k = tick(0.02 + 0.01 * rng.random(), int(rng.integers(0, 999)))
        i = int(t * SR)
        out[i:i + len(k)] += k[:len(out) - i] * (0.6 + 0.4 * rng.random())
        t += 0.055 + 0.05 * rng.random()
    return _norm(out)


GAIN = {"whoosh": 0.30, "hit": 0.50, "riser": 0.22, "pop": 0.16, "tick": 0.10, "paper": 0.20, "shutter": 0.22, "blip": 0.12, "typing": 0.07}
_CACHE: dict = {}


def _clip(name: str, seed: int = 0, d: float | None = None):
    key = (name, seed % 4, round(d or 0, 2))
    if key not in _CACHE:
        fn = {"whoosh": whoosh, "hit": hit, "riser": riser, "pop": pop, "tick": tick, "paper": paper, "shutter": shutter, "blip": blip,
              "typing": typing}[name]
        _CACHE[key] = fn(d, seed=seed % 4) if d else fn(seed=seed % 4)
    return _CACHE[key]


def build(events: list[tuple[float, str, float]], total: float) -> np.ndarray:
    """events: (time_s, name, duration_or_0). Whooshes/risers are placed so their peak/end lands on `time_s`."""
    track = np.zeros(int(SR * (total + 2)), np.float32)
    for k, (at, name, d) in enumerate(events):
        clip = _clip(name, k, d or None) * GAIN[name]
        if name == "whoosh":
            at -= len(clip) / SR * 0.5
        elif name == "riser":
            at -= len(clip) / SR
        i = int(max(0.0, at) * SR)
        j = min(len(track), i + len(clip))
        if j > i:
            track[i:j] += clip[:j - i]
    return np.nan_to_num(track[: int(SR * total)], nan=0.0, posinf=0.0, neginf=0.0)
