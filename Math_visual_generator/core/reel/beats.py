"""Cut timing for reels. Two sources:
  (a) a trend sound's measured onsets (timing only; its audio is never used): fit periodic runs by grid search on
      high-band spectral flux, then snap each hit to its own flux peak (beats plain peak-picking under loud music);
  (b) no trend: our own BPM grid (default 120), with beats, bars and named markers.
Measure, never estimate: a run's hit count comes from the data (slice_einstein: 254 hits, not the ~71 guessed).
"""
import json
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d
from scipy.signal import stft


def hf_flux(wav, lo=2500, hi=12000, hop_s=0.001, nperseg=512):
    """(times, flux) of the positive spectral flux in [lo, hi] Hz."""
    x, sr = sf.read(wav)
    if x.ndim > 1:
        x = x.mean(1)
    hop = int(sr * hop_s)
    f, t, Z = stft(x, sr, nperseg=nperseg, noverlap=nperseg - hop, boundary=None)
    S = np.log1p(200 * np.abs(Z[(f >= lo) & (f <= hi)]))
    return t[1:], np.maximum(0, np.diff(S, axis=1)).sum(0)


def fit_run(tt, d, n, start, period, search=0.04, ptol=0.05, pstep=0.0002, snap=0.012, tol_frames=7):
    """Fit n evenly spaced hits near (start, period): grid search maximising flux (tolerant to +-tol_frames/2 ms),
    then snap each hit to the flux peak within +-snap s. Returns (hits, info)."""
    dm = maximum_filter1d(d, tol_frames)
    at = lambda s: dm[np.clip(np.searchsorted(tt, s), 0, len(dm) - 1)]
    best = None
    for s in np.arange(start - search, start + search, 0.001):
        for p in np.arange(period * (1 - ptol), period * (1 + ptol), pstep):
            sc = at(s + p * np.arange(n)).sum()
            if best is None or sc > best[0]:
                best = (sc, s, p)
    _, s, p = best
    grid = s + p * np.arange(n)
    hits = []
    for g in grid:
        m = (tt > g - snap) & (tt < g + snap)
        hits.append(float(tt[m][np.argmax(d[m])]) if m.any() else float(g))
    info = {"n": n, "start": round(float(s), 4), "period": round(float(p), 5),
            "mean_snap_ms": round(float(np.mean(np.abs(np.array(hits) - grid))) * 1000, 2)}
    return hits, info


def grid(bpm=120.0, dur=30.0, offset=0.0, beats_per_bar=4):
    """Our own beat grid: {'bpm', 'beat', 'bar', 'beats': [...], 'bars': [...]} for 0 <= t < dur."""
    beat = 60.0 / bpm
    beats = [round(offset + i * beat, 4) for i in range(int((dur - offset) / beat) + 1) if offset + i * beat < dur]
    return {"bpm": bpm, "beat": beat, "bar": beat * beats_per_bar, "beats": beats, "bars": beats[::beats_per_bar]}


def subdivide(t0, t1, n):
    """n evenly spaced hits from t0 (inclusive) to t1 (exclusive): 8ths, 16ths, rolls."""
    return [round(t0 + (t1 - t0) * i / n, 4) for i in range(n)]


def accel(t0, t1, n, power=2.0):
    """n hits from t0 to t1 that speed up (gaps shrink): power > 1 accelerates."""
    u = 1 - (1 - np.arange(n) / n) ** power
    return [round(t0 + (t1 - t0) * float(v), 4) for v in u]


def write_cuts(path, cuts, source, copies=(), **extra):
    """Write the reel's timing source (cuts.json) and any copies the picture reads (e.g. three/src/shots/data/)."""
    cuts = [round(float(c), 4) for c in cuts]
    assert all(b > a for a, b in zip(cuts, cuts[1:])), "cut times must strictly increase"
    data = json.dumps({"source": source, **extra, "cuts": cuts}, indent=1)
    for p in (path, *copies):
        Path(p).write_text(data)
    return cuts
