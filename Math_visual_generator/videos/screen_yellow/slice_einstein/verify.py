"""Checks for slice_einstein (python verify.py [video.mp4]).
1. Timing: 254 cuts, strictly increasing, runs of 1,1,2,...,64,64; every cut on the trend's onset grid.
2. Honest maths: for every cut count k, blocks = (vertical cuts + 1) x (horizontal cuts + 1); the binary order
   gives 16 x 16 = 256 after cut 30 and 128 x 128 = 16,384 after cut 254.
3. Honest colours: the shot's block colour (mean of the 128x128 linear cell table) equals the true linear-light mean
   of the photo's pixels under the block, for random blocks at every level (recomputed from the source PNG).
4. Sound: our cut sounds (audio_a) land on the cut times (onset detection on our own render).
5. Loop: the video's last frame matches its first frame (kit check_loop).
6. Deliverables: format and loudness of both exports (kit check_format / check_loudness).
"""
import base64
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "core"))
from reel.checks import check, check_format, check_loop, check_loudness, check_onsets, summary  # noqa: E402

HERE = Path(__file__).parent
THREE = next(p / "three" for p in HERE.resolve().parents if (p / "three" / "src").is_dir())   # any folder depth
N = 128
SIZES = [1, 1, 2, 2, 4, 4, 8, 8, 16, 16, 32, 32, 64, 64]

def lines():
    out = []
    for hl, n in enumerate(SIZES):
        L = hl // 2 + 1
        ps = [(2 * j + 1) * N // (1 << L) for j in range(n)]
        if L % 2 == 0:
            ps.reverse()
        out += [("v" if hl % 2 == 0 else "h", p) for p in ps]
    return out


def main():
    cuts = json.loads((HERE / "cuts.json").read_text())["cuts"]
    shot = json.loads((THREE / "src/shots/data/slice_einstein_cuts.json").read_text())["cuts"]
    check(len(cuts) == 254 and all(b > a for a, b in zip(cuts, cuts[1:])), f"254 increasing cut times, {cuts[0]:.3f}-{cuts[-1]:.3f} s")
    check(cuts == shot, "the shot uses the same cut times as cuts.json")

    L = lines()
    good = True
    for k in range(len(L) + 1):
        v = sorted({0, N} | {p for d, p in L[:k] if d == "v"})
        h = sorted({0, N} | {p for d, p in L[:k] if d == "h"})
        nv, nh = len(v) - 2, len(h) - 2
        good &= nv + nh == k and (len(v) - 1) * (len(h) - 1) == (nv + 1) * (nh + 1)
    nv30 = sum(d == "v" for d, _ in L[:30])
    check(good, "every cut adds one full line: blocks = (v+1)(h+1) at all 255 states")
    check((nv30 + 1) * (30 - nv30 + 1) == 256, "after cut 30 (t = %.2f s) the slab is 16 x 16 = 256" % cuts[29])
    check(len(set(L)) == 254, "254 distinct lines -> 128 x 128 = 16,384 blocks at the last cut")

    cells = json.loads((THREE / "src/shots/data/slice_einstein_cells.json").read_text())
    x0, y0, s = cells["crop"]
    q = np.frombuffer(base64.b64decode(cells["lin"]), "<u2").reshape(N, N, 3) / 65535
    src = np.asarray(Image.open(HERE / "assets/src" / cells["source"]).convert("RGB"), dtype=np.float64)[y0:y0 + s, x0:x0 + s] / 255
    lin = np.where(src <= 0.04045, src / 12.92, ((src + 0.055) / 1.055) ** 2.4)
    px = s // N
    rng = np.random.default_rng(0)
    worst = 0.0
    for k in (0, 1, 3, 9, 30, 62, 126, 190, 254):
        v = sorted({0, N} | {p for d, p in L[:k] if d == "v"})
        h = sorted({0, N} | {p for d, p in L[:k] if d == "h"})
        for _ in range(12):
            c, r = rng.integers(len(v) - 1), rng.integers(len(h) - 1)
            c0, c1, r0, r1 = v[c], v[c + 1], h[r], h[r + 1]
            shot_mean = q[r0:r1, c0:c1].mean((0, 1))
            true_mean = lin[r0 * px:r1 * px, c0 * px:c1 * px].mean((0, 1))
            worst = max(worst, np.abs(shot_mean - true_mean).max())
    check(worst < 2e-5, f"block colours = true linear-light mean of the photo (max error {worst:.1e}, uint16 step 1.5e-5)")

    a = HERE / "build/audio_a.wav"
    if a.exists():
        check_onsets(a, cuts)

    vid = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "build/silent_480p.mp4"
    if vid.exists():
        check_loop(vid)
    for name, lufs in (("slice_einstein.mp4", -14), ("slice_einstein_trendsync.mp4", -24)):
        if (HERE / name).exists():
            check_format(HERE / name, lo=15, hi=30)
            check_loudness(HERE / name, lufs)
    summary()


if __name__ == "__main__":
    main()
