"""Find a track's tempo, bar grid and loud/quiet sections, to choose the
musical anchors (first bass, drop, breakdown) for a video's script.json.

Usage: python music_grid.py "<track.mp3>"
"""
import subprocess
import sys

import imageio_ffmpeg
import numpy as np

SR = 22050


def load(path):
    raw = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "quiet", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    x = load(sys.argv[1])
    hop = 128
    fps = SR / hop
    n = len(x) // hop
    fr = (x[: n * hop].reshape(n, hop) ** 2).sum(1)
    on = np.maximum(np.diff(np.log(fr + 1e-7)), 0)

    def score(bpm):
        p = 60 / bpm * fps
        best = (0, 0)
        for ph in np.arange(0, p, 1.0):
            idx = (ph + np.arange(0, (len(on) - ph) / p) * p).astype(int)
            s = on[idx].mean()
            best = max(best, (s, ph / fps))
        return best

    coarse = max((score(b)[0], b) for b in np.arange(70, 165, 0.5))[1]
    s, bpm, ph = max((score(b) + (b,))[0:1] + (b,) + (score(b)[1],) for b in np.arange(coarse - 0.6, coarse + 0.6, 0.02))
    beat = 60 / bpm
    bar = 4 * beat
    lo = np.convolve(x, np.ones(220) / 220, "same")  # crude <100 Hz band: bass/kick presence
    # Downbeat phase: the beat offset whose bars change loudness most sharply at 8-bar boundaries.
    def bars(off):
        k = int((len(x) / SR - off) / bar)
        seg = lambda a, i: a[int((off + i * bar) * SR): int((off + (i + 1) * bar) * SR)]
        return (np.array([20 * np.log10(np.sqrt((seg(x, i) ** 2).mean()) + 1e-9) for i in range(k)]),
                np.array([20 * np.log10(np.sqrt((seg(lo, i) ** 2).mean()) + 1e-9) for i in range(k)]))
    off = ph
    while off - bar > 0:
        off -= bar
    best = max(range(4), key=lambda d: np.sort(np.abs(np.diff(bars(off + d * beat)[1])))[-6:].sum())
    off += best * beat
    while off - bar > 0:
        off -= bar
    rms, low = bars(off)
    print(f"bpm {bpm:.2f}  bar {bar:.4f}s  grid offset {off:.3f}s  length {len(x) / SR:.1f}s")
    for i, (a, b) in enumerate(zip(rms, low)):
        mark = "  <== change" if i and abs(b - low[i - 1]) > 4 else ""
        print(f"bar {i:3d} t={off + i * bar:7.2f}  rms {a:6.1f}  low {b:6.1f} {'#' * int(max(0, 40 + b))}{mark}")


main()
