"""Onsets of a sound (timing only: a trend's audio is never used in our exports).

Spectral flux on a 2 ms hop in one band (transients sit above the music), rolling median/MAD threshold, peak picking,
then each onset is refined to where the band envelope first crosses half its local peak. Writes onsets.json and
onsets.png next to the wav.
   python core/reel/onsets.py build/trend/trend.wav [--lo 2500 --hi 12000 --thresh 6 --gap 0.06]
"""
import argparse
import json
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfiltfilt, stft


def flux(x, sr, lo, hi, hop):
    f, t, Z = stft(x, sr, nperseg=1024, noverlap=1024 - hop, boundary=None)
    S = np.log1p(200 * np.abs(Z[(f >= lo) & (f <= hi)]))
    return t[1:], np.maximum(0, np.diff(S, axis=1)).sum(0)


def detect(wav, lo=2500, hi=12000, thresh=6.0, min_gap=0.06, window=0.6, plot=True):
    x, sr = sf.read(wav)
    if x.ndim > 1:
        x = x.mean(1)
    hop = int(sr * 0.002)
    t, hf = flux(x, sr, lo, hi, hop)
    w = int(window / (hop / sr))
    pad = np.pad(hf, w // 2, mode="edge")
    med = np.array([np.median(pad[i:i + w]) for i in range(len(hf))])
    mad = np.array([np.median(np.abs(pad[i:i + w] - med[i])) for i in range(len(hf))])
    score = (hf - med) / (mad + 1e-9)
    peaks = []
    for i in range(1, len(score) - 1):
        if score[i] > thresh and score[i] >= score[i - 1] and score[i] >= score[i + 1]:
            if peaks and t[i] - t[peaks[-1]] < min_gap:
                if score[i] > score[peaks[-1]]:
                    peaks[-1] = i
                continue
            peaks.append(i)
    env = np.abs(sosfiltfilt(butter(4, [lo, hi], "bandpass", fs=sr, output="sos"), x))
    refined = []
    for i in peaks:
        c = int(t[i] * sr)
        a, b = max(0, c - int(0.025 * sr)), c + int(0.015 * sr)
        seg = env[a:b]
        refined.append((a + int(np.argmax(seg >= 0.5 * seg.max()))) / sr)
    rms = np.sqrt(np.convolve(x ** 2, np.ones(int(0.1 * sr)) / int(0.1 * sr), "same"))
    loud = [float(20 * np.log10(rms[int(s * sr)] + 1e-9)) for s in np.arange(0, len(x) / sr, 0.5)]
    out = {"onsets": [round(v, 4) for v in refined], "score": [round(float(score[i]), 1) for i in peaks],
           "rms_db_per_0.5s": [round(v, 1) for v in loud]}
    Path(wav).with_name("onsets.json").write_text(json.dumps(out, indent=1))
    on = np.array(refined)
    print(len(on), "onsets", on[:3], "...", on[-3:])
    print("intervals:", np.round(np.diff(on), 3).tolist())
    print("loudness dB per 0.5 s:", [round(v) for v in loud])
    if plot:
        try:
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt
            fig, ax = plt.subplots(2, 1, figsize=(18, 6))
            ax[0].plot(t, score, lw=0.5); ax[0].set_ylim(-2, 40)
            ax[1].plot(np.arange(len(x))[::50] / sr, x[::50], lw=0.3)
            for v in refined:
                ax[0].axvline(v, color="r", lw=0.4); ax[1].axvline(v, color="r", lw=0.4)
            fig.savefig(Path(wav).with_name("onsets.png"), dpi=90)
        except ImportError:
            pass
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("wav")
    ap.add_argument("--lo", type=float, default=2500)
    ap.add_argument("--hi", type=float, default=12000)
    ap.add_argument("--thresh", type=float, default=6.0)
    ap.add_argument("--gap", type=float, default=0.06)
    a = ap.parse_args()
    detect(a.wav, a.lo, a.hi, a.thresh, a.gap)
