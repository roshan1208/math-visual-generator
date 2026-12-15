"""Checks for the black_hole reel: the on-screen numbers, the timeline rules (payoff place and hold, no fade), the safe
zones measured on the export's pixels, and the kit checks. The loop is a deliberate hard cut (the held answer ->
frame 0's bet), so the seamless-loop check is skipped.
   python verify.py
"""
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import minimum_filter, uniform_filter

HERE = Path(__file__).parent
PROOF = HERE.parent / "proof"
sys.path.insert(0, str(HERE.parents[2] / "core"))
sys.path.insert(0, str(HERE))
from reel.checks import FF, check, check_format, check_loudness, check_onsets, summary, thumb  # noqa: E402
import timeline as T  # noqa: E402

NAME = json.loads((HERE / "reel.json").read_text())["name"]


def maths():
    # "gas at half the speed of light": circular orbit at the ISCO (r = 6M), speed measured by a static observer:
    # v = sqrt(M / (r - 2M))
    v = math.sqrt(1 / (6 - 2))
    check(abs(v - 0.5) < 1e-12, f"Keplerian gas at the ISCO moves at {v:.3f} c for a static observer: 'half the speed of light'")
    # "40x BRIGHTER": the proof shot's renderer at r ~ 7, cross-checked by the independent float64 tracer (proof/tools/checks.py)
    d = json.loads((PROOF / "checks/doppler_t9.json").read_text())
    ratio = d["r7_ratio_I"]
    check(abs(ratio - d["r7_ratio_g4"]) < 1e-6 and 38 <= ratio <= 48,
          f"approaching / receding brightness at r ~ 7: {ratio:.1f}x (= g^4 x F ratio {d['r7_ratio_g4']:.1f}); on screen '40x'")
    diag = (PROOF / "checks/diag_t9.txt").read_text()
    pr = json.loads(diag[diag.index("{"):])["probes"]
    shader = pr[0][2] / pr[1][2]
    check(abs(shader / ratio - 1) < 0.01, f"the shader's own pixels agree: {shader:.1f}x (numpy {ratio:.1f}x)")
    sh = json.loads((PROOF / "checks/shadow_t9.json").read_text())
    check(abs(sh["err_pct"]) < 1.0, f"shadow edge b = {sh['b_measured']:.5f} vs sqrt(27) = {sh['b_c']:.5f} ({sh['err_pct']:+.4f} %)")


def ending():
    tl = T.TL
    held = tl["why"] - T.PAYOFF
    check(0.5 <= T.PAYOFF / T.DUR <= 0.8 and held >= 2.0,
          f"payoff at {T.PAYOFF / T.DUR:.0%} of the reel, held {held:.1f} s with only its own caption")
    words = "THE REAL ONE.".split()
    check(len(words) <= 5, f"payoff caption is {len(words)} words; frame 0's bet 'IS THIS A BLACK HOLE?' is 5")
    import soundfile as sf
    x, sr = sf.read(HERE / "build/audio_b.wav")
    x = x.mean(1) if x.ndim > 1 else x
    db = lambda a, b: 20 * math.log10(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-12)
    body, last = db(3, 12), db(T.DUR - 1, T.DUR)
    peak = max(db(t, t + 0.5) for t in np.arange(0, T.DUR - 0.5, 0.25))
    check(last >= body - 1.0 and abs(db(T.PAYOFF, T.PAYOFF + 0.5) - peak) < 0.5,
          f"the drop at {T.PAYOFF} s is the loudest moment ({db(T.PAYOFF, T.PAYOFF + 0.5):.1f} vs peak {peak:.1f} dB); "
          f"the last second ({last:.1f} dB) is not below the build-up ({body:.1f} dB): no fade")


def frames(vid, times, w=1080, h=1920):
    out = []
    for t in times:
        raw = subprocess.run([FF, "-v", "error", "-ss", f"{t:.3f}", "-i", str(vid), "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                             capture_output=True).stdout
        out.append(np.frombuffer(raw, np.uint8)[: w * h].reshape(h, w).astype(float))
    return out


def safe(vid):
    """Text and the hero stay out of the top 220 px, the bottom 420 px and the right 140 px. The disk is meant to run
    off both sides (it is the scenery, not text), so the right strip is checked only above and below the disk band. A 7x7
    minimum filter drops point stars (and their lensed glints), and subtracting the local mean (81 px) drops the diffuse
    Milky Way glow: what is left is sharp, wide, bright shapes on dark, i.e. text or the hero."""
    worst = {"top": 0, "bottom": 0, "right": 0}
    for f in frames(vid, np.arange(0, T.DUR, 0.25)):
        g = minimum_filter(f, 7) - uniform_filter(f, 81)
        worst["top"] = max(worst["top"], g[:220].max())
        worst["bottom"] = max(worst["bottom"], g[1500:].max())
        worst["right"] = max(worst["right"], g[220:700, 940:].max(), g[1250:1500, 940:].max())
    check(max(worst.values()) < 70, f"safe zones clear every 0.25 s (sharpest 7x7 patch above its surroundings: top {worst['top']:.0f}, "
          f"bottom {worst['bottom']:.0f}, right {worst['right']:.0f} /255)")


def kit():
    cuts = json.loads((HERE / "cuts.json").read_text())
    check(cuts["cuts"] == [t for t, _ in T.events()], f"cuts.json = the timeline's {len(cuts['cuts'])} beat events")
    check_onsets(HERE / "build/audio_a.wav", cuts["cuts"], roll=0.5)
    check_onsets(HERE / "build/audio_b.wav", cuts["cuts"], roll=0.5)
    f = HERE / f"{NAME}.mp4"
    check_format(f)
    check_loudness(f, -14)
    print("INFO loop: a deliberate hard cut (the held answer -> frame 0's bet), so the seamless-loop check is skipped")
    safe(f)
    print("     frame 0 at feed size:", thumb(f, HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    maths()
    ending()
    if "--maths" not in sys.argv:
        kit()
    sys.exit(0 if summary() else 1)
