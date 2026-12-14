"""Sound kit for reels: filters, envelopes, stereo placement and a few synthesized voices (all ours, nothing sampled).
Every reel keeps its own sound design (audio.py) and builds it from these. Stereo buffers are (n, 2) float arrays at SR.
"""
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], "bandpass", fs=SR, output="sos"), x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, "lowpass", fs=SR, output="sos"), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, "highpass", fs=SR, output="sos"), x)


def hz(midi):
    return 440 * 2 ** ((midi - 69) / 12)


def env(n, a, d):
    """Attack a seconds (linear), then exponential decay with time constant d seconds."""
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)


def buffer(dur):
    return np.zeros((int(SR * dur), 2))


def place(buf, x, t, gain=1.0, pan=0.0, wrap=False):
    """Add mono x into stereo buf at t seconds (equal-power pan -1..1). wrap=True carries anything past the end
    round to the start, so a seamless loop's tails continue across the seam."""
    i = int(round(t * SR))
    N = buf.shape[0]
    if i >= N and not wrap:
        return
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    if not wrap:
        n = min(len(x), N - i)
        buf[i:i + n, 0] += x[:n] * gain * l * 1.414
        buf[i:i + n, 1] += x[:n] * gain * r * 1.414
        return
    idx = (i + np.arange(len(x))) % N
    np.add.at(buf[:, 0], idx, x * gain * l * 1.414)
    np.add.at(buf[:, 1], idx, x * gain * r * 1.414)


def loop_wrap(long_buf, dur):
    """Fold a buffer rendered longer than the loop (to let tails ring out) back onto [0, dur): seamless audio loop."""
    N = int(SR * dur)
    out = long_buf[:N].copy()
    tail = long_buf[N:]
    for k in range(0, len(tail), N):
        seg = tail[k:k + N]
        out[:len(seg)] += seg
    return out


# ---- voices -------------------------------------------------------------------------------------------------

def knife(dt, seed):
    """A chop: a bright steel 'shk' (band noise), a short pitch-dropping thock, a faint ring. dt = time since the
    previous hit: faster runs get shorter, softer chops so 20 hits/s stays a texture, not noise."""
    r = np.random.default_rng(seed)
    k = np.clip((dt - 0.045) / 0.45, 0, 1)
    n = int(SR * (0.09 + 0.25 * k))
    t = np.arange(n) / SR
    shk = bp(r.normal(0, 1, n), 2800 + 900 * r.random(), 9500, 2) * env(n, 0.0015, 0.010 + 0.016 * k)
    f = 150 + 30 * r.random() - 70 * np.minimum(1, t / 0.05)
    thock = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.022 + 0.02 * k)
    ring = sum(np.sin(2 * np.pi * fr * (1 + 0.01 * r.normal()) * t) * a for fr, a in ((2140, 0.5), (3470, 0.35), (5230, 0.25))) * env(n, 0.002, 0.03 + 0.08 * k)
    x = 0.9 * shk + 0.55 * thock + 0.10 * ring
    return x * (0.45 + 0.55 * k)


def tick(seed, bright=1.0):
    """A short, dry click (clock tick, door rattle, counter step)."""
    r = np.random.default_rng(seed)
    n = int(SR * 0.04)
    return bp(r.normal(0, 1, n), 1800 * bright, 7000, 2) * env(n, 0.0005, 0.004)


def kick(seed, power=1.0):
    n = int(SR * 0.45)
    t = np.arange(n) / SR
    f = 46 + 110 * np.exp(-t / 0.035)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.16)
    x += 0.25 * bp(np.random.default_rng(seed).normal(0, 1, n), 1500, 5000) * env(n, 0.0005, 0.004)
    return np.tanh(1.6 * x * power) / np.tanh(1.6)


def snare(seed, dur=0.25):
    r = np.random.default_rng(seed)
    n = int(SR * dur)
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * np.cumsum(190 - 40 * np.minimum(1, t / 0.03)) / SR) * env(n, 0.001, 0.05)
    noise = bp(r.normal(0, 1, n), 1200, 9000) * env(n, 0.001, 0.07)
    return 0.5 * body + 0.8 * noise


def pluck(freq, dur=0.5, bright=1.0):
    n = int(SR * dur)
    t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * freq * h * t) / h ** 1.25 * np.exp(-t * (6 + 3.5 * h / bright)) for h in range(1, 8))
    return x * np.minimum(1, t / 0.003)


def bell(freq, dur=2.6):
    n = int(SR * dur)
    t = np.arange(n) / SR
    parts = ((1, 1, 1.2), (2.0, 0.45, 1.8), (2.76, 0.30, 2.6), (5.4, 0.12, 4.0), (8.93, 0.05, 6.0))
    return sum(a * np.sin(2 * np.pi * freq * m * t) * np.exp(-t * d) for m, a, d in parts) * np.minimum(1, t / 0.002)


def pad(notes, t0, t1, dur, cutoff=900, gain=0.035):
    """A soft chord pad (mono) of MIDI notes between t0 and t1 seconds, in a buffer dur seconds long."""
    tt = np.arange(int(SR * dur)) / SR
    m = (tt >= t0) & (tt < t1)
    x = np.zeros(len(tt))
    for nn in notes:
        f0 = hz(nn)
        x[m] += np.sin(2 * np.pi * f0 * tt[m] + np.sin(2 * np.pi * 0.3 * tt[m])) + 0.4 * np.sin(2 * np.pi * f0 * 2.003 * tt[m])
    return lp(x, cutoff) * gain


def riser(secs, seed=0, gain=1.0):
    """Noise + rising tone over secs seconds, peaking at the end (place it to end on the drop)."""
    n = int(SR * secs)
    k = np.arange(n) / n
    r = np.random.default_rng(seed)
    x = hp(r.normal(0, 1, n), 3000) * k ** 2.2 * 0.05 + np.sin(2 * np.pi * np.cumsum(220 + 660 * k ** 2) / SR) * k ** 3 * 0.03
    return x * gain


def sub_drop(secs=4.0):
    n = int(SR * secs)
    t = np.arange(n) / SR
    return np.tanh(1.4 * np.sin(2 * np.pi * np.cumsum(38 + 60 * np.exp(-t / 0.08)) / SR) * env(n, 0.003, 0.9))


def air(secs=4.0, seed=0):
    n = int(SR * secs)
    return hp(np.random.default_rng(seed).normal(0, 1, n), 2500) * env(n, 0.001, 0.35)


def whoosh(secs, seed=0, rising=True):
    """Band noise sweeping up (or down): swipes, scrolls, wipes."""
    n = int(SR * secs)
    k = np.linspace(0, 1, n)
    r = np.random.default_rng(seed)
    x = r.normal(0, 1, n)
    lo = bp(x, 400, 2000)
    hi = bp(x, 2000, 9000)
    mix = k if rising else 1 - k
    shape = np.sin(np.pi * k) ** 1.5
    return (lo * (1 - mix) + hi * mix) * shape * 0.3


def reverb(x, secs=2.2, wet=0.25, seed=5):
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    t = np.arange(n) / SR
    out = np.zeros_like(x)
    for ch in range(2):
        ir = r.normal(0, 1, n) * np.exp(-t * 6.9 / secs)
        ir = lp(ir, 6500)
        ir[: int(0.012 * SR)] = 0
        ir /= np.sqrt((ir ** 2).sum())
        out[:, ch] = fftconvolve(x[:, ch], ir)[: len(x)]
    return x * (1 - wet) + out * wet * 2.2


def write(path, x, drive=1.2, peak=0.89):
    """Soft-clip, peak-normalise and write 32-bit float (loudness is set later, in mux)."""
    x = np.tanh(x * drive) / drive
    x /= max(1e-9, np.abs(x).max()) / peak
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    sf.write(path, x.astype(np.float32), SR, subtype="FLOAT")
    print(Path(path).name, f"{len(x) / SR:.2f}s")
