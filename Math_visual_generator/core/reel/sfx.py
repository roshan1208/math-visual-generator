"""Designed sounds that reels kept re-writing in their audio.py (moved here verbatim from black_hole/reel/audio.py,
whose own copy is left untouched). Each returns a mono array (drone: a stereo buffer). Use them by name in a
shots.json "sound" score (core/reel/score.py) or import them in a custom audio.py.
"""
import numpy as np

from reel.synth import SR, buffer, env, hp, hz, kick, lp, sub_drop, tick


def glass(seed, f0=2400.0, bright=1.0):
    """A small glassy click: a tick plus two short inharmonic partials."""
    n = int(SR * 0.5)
    t = np.arange(n) / SR
    ring = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((f0, 0.35, 14), (f0 * 2.76, 0.18, 22)))
    x = 0.6 * tick(seed, bright)
    x = np.pad(x, (0, max(0, n - len(x))))[:n]
    return x + ring


def hit0():
    """Frame 0: a deep, wide impact (low thump + noise bloom)."""
    n = int(SR * 2.0)
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * np.cumsum(36 + 80 * np.exp(-t / 0.05)) / SR) * env(n, 0.002, 0.9)
    bloom = lp(np.random.default_rng(3).normal(0, 1, n), 900) * env(n, 0.005, 0.6) * 0.5
    return body + bloom


def tape_stop():
    """A dry pitch-falling blip, like a record stopping (the "no" beat)."""
    n = int(SR * 0.35)
    t = np.arange(n) / SR
    f = 520 * np.exp(-t / 0.08) + 60
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.18) * 0.8


def drop_hit():
    """The payoff drop: kick + sub drop + a bright crash."""
    n = int(SR * 3.5)
    x = np.zeros(n)
    x[:int(SR * 0.45)] += kick(77, 1.4)
    sd = sub_drop(3.5)
    x[:len(sd)] += 0.95 * sd
    crash = hp(np.random.default_rng(78).normal(0, 1, n), 4200) * env(n, 0.001, 1.1) * 0.35
    return x + crash


def drone(t0, t1, root=38, bend=None, total=None):
    """A slow, dark drone (detuned saws through a low-pass) from t0 to t1, as a stereo buffer `total` s long;
    bend = (a, b, semitones) glides the pitch down and back."""
    buf = buffer(total)
    tt = np.arange(len(buf)) / SR
    semis = np.zeros_like(tt)
    if bend:
        a, b, s = bend
        x = np.clip((tt - a) / (b - a), 0, 1)
        semis = s * np.sin(np.pi * x)
    f = hz(root) * 2 ** (semis / 12)
    ph = np.cumsum(f) / SR
    saw = sum(((ph * m + o) % 1.0) * 2 - 1 for m, o in ((1.0, 0.0), (1.004, 0.3), (0.996, 0.6), (2.0, 0.1)))
    sig = lp(saw * 0.25, 380)
    gate = np.clip((tt - t0) / 0.6, 0, 1) * np.clip((t1 - tt) / 0.3, 0, 1)
    buf += (sig * gate * 0.18)[:, None]
    return buf
