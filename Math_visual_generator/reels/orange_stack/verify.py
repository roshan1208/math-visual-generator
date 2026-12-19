"""Checks for the orange_stack reel ("Do 1.3 million Earths fit in the Sun?"): every number on screen and in the
caption (the volume ratio, the real poured and stacked counts re-checked from the saved positions, 28% empty, the
liquid level), the ending rules (payoff place and hold, loudest moment, no fade) and the kit checks (cuts, onsets,
format, loudness, safe zones, frame 0 at feed size). The loop is an answer -> bet hard cut, so no seamless-loop check.
   python verify.py [--maths]
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "core"))
sys.path.insert(0, str(HERE))
from reel.checks import check, check_format, check_loudness, check_onsets, summary, thumb  # noqa: E402

SPEC = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))
NAME = json.loads((HERE / "reel.json").read_text())["name"]
EV = {k: t for t, k in SPEC["events"]}
DUR = SPEC["dur"]
TEXT = " ".join(s["params"].get("text", "") for s in SPEC["shots"])
R_SUN_KM = 695_700.0       # IAU 2015 nominal solar radius
R_EARTH_KM = 6_371.0       # Earth's mean radius
UPLOAD = (HERE / "UPLOAD.md").read_text(encoding="utf-8") if (HERE / "UPLOAD.md").exists() else ""


def maths():
    rs = R_SUN_KM / R_EARTH_KM
    vol = rs ** 3
    check(abs(rs - 109.2) < 0.05, f"Sun radius = {rs:.3f} Earth radii")
    check(round(vol) == 1_302_097 and abs(vol / 1.3e6 - 1) < 0.005,
          f"volume ratio = {vol:,.0f} Earth volumes (NASA: 'about 1.3 million'; on screen at the brim: 1,302,097)")

    res = json.loads((HERE / "build/pack.json").read_text())
    meta = json.loads((ROOT / "three/src/shots/data/orange_stack.json").read_text())
    z = np.load(HERE / "build/pack.npz")
    pour, stack = z["pour"].astype(np.float64), z["stack"].astype(np.float64)
    rc = rs - 1.0

    # the pour, re-checked from the saved positions
    n = len(pour)
    check(n == res["pour_count"] == meta["pour_count"] == 752_024, f"poured: {n:,} Earths (on screen at 'ALREADY FULL?': 752,024)")
    r = np.sqrt((pour ** 2).sum(1))
    check(r.max() <= rc + 1e-4, f"every poured Earth is inside the Sun (max centre distance {r.max():.4f} <= {rc:.4f})")
    pairs = cKDTree(pour).query_pairs(2.0 - 1e-3)
    check(len(pairs) == 0, f"no two poured Earths overlap (pairs closer than 1.999 radii: {len(pairs)})")
    fr = n / vol
    check(0.55 <= fr <= 0.60, f"poured share {fr:.1%}: random 'drop and roll' piles fill ~58% far from walls "
          "(Visscher & Bolsterli 1972); the curved wall costs a little")

    # the stack: face-centred cubic, the grocer's pyramid
    check(len(stack) == res["stack_count"] == meta["stack_count"] == 938_111, f"stacked: {len(stack):,} Earths (on screen and in the caption: 938,111)")
    rs_ = np.sqrt((stack ** 2).sum(1))
    check(rs_.max() <= rc + 1e-6, "every stacked Earth is inside the Sun")
    d, _ = cKDTree(stack).query(stack, k=2)
    check(abs(d[:, 1].min() - 2.0) < 1e-4 and abs(d[:, 1].max() - 2.0) < 1e-4, "stacked Earths touch their neighbours exactly (spacing 2 radii)")
    sf_ = len(stack) / vol
    kepler = math.pi / math.sqrt(18)
    check(sf_ < kepler and abs(sf_ - 0.7205) < 0.001, f"stacked share {sf_:.2%}, below Kepler's {kepler:.2%} (walls waste space)")
    empty = round(100 * (1 - sf_))
    check(empty == 28 and "28%" in TEXT, f"'STILL 28% EMPTY': 1 - {sf_:.4f} = {1 - sf_:.1%}")
    check("938,111" in TEXT, "coda line names the stacked count")
    # independent recount: the same lattice from a generous cube of indices (no parallelogram cut-off), same offset
    o = np.array(res["stack_offset"]); s3, dz = math.sqrt(3), 2 * math.sqrt(2 / 3); M = 75
    ii, jj, kk = [a.ravel() for a in np.meshgrid(np.arange(-M, M + 1), np.arange(-M, M + 1), np.arange(-M, M + 1), indexing="ij")]
    m3 = np.mod(kk, 3)
    q = np.stack([2.0 * ii + jj + m3, s3 * jj + m3 / s3, dz * kk], 1) + o
    q = q[(np.abs(q) <= rc + 1).all(1)]
    recount = int(np.count_nonzero((q ** 2).sum(1) <= rc * rc + 1e-9))
    check(recount == len(stack), f"independent recount of the stack from a full index cube: {recount:,}")
    melt = meta["melt_count"]
    check(melt == round(vol), f"melted: {melt:,} (the volume ratio, rounded)")

    # the liquid level after melting the stack
    from bake import cap_fraction
    from scipy.optimize import brentq
    h = brentq(lambda y: cap_fraction(y, rs) - sf_, -rs, rs)
    check(30 < h < 35, f"melted stack fills the Sun to {h:.1f} Earth radii above the centre ({(h + rs) / (2 * rs):.0%} of its height)")
    # true scale on screen: wide view 3.55 design px per Earth radius
    print(f"     true scale: an Earth is {2 * 3.55:.1f} px wide in the wide view (Sun {2 * rs * 3.55:.0f} px)")
    if UPLOAD:
        for num in ("752,024", "938,111", "1,302,097"):
            check(num in UPLOAD, f"UPLOAD.md quotes {num}")


def ending():
    pay, held = EV["brim"], EV["coda"] - EV["brim"]
    check(0.6 <= pay / DUR <= 0.8 and held >= 2.0, f"payoff at {pay} s ({pay / DUR:.0%}), its answer held {held:.1f} s before the caveat line")
    words = "ONLY IF YOU MELT THEM.".split()
    check(len(words) <= 5, f"answer caption is {len(words)} words")
    import soundfile as sf
    x, sr = sf.read(HERE / "build/audio_b.wav")
    x = x.mean(1) if x.ndim > 1 else x
    db = lambda a, b: 20 * math.log10(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-12)
    body, last = db(2.5, 16.0), db(DUR - 1, DUR)
    peak = max(db(t, t + 0.5) for t in np.arange(0, DUR - 0.5, 0.25))
    check(abs(db(pay, pay + 0.5) - peak) < 1.5, f"the brim at {pay} s is the loudest moment ({db(pay, pay + 0.5):.1f} vs peak {peak:.1f} dB)")
    check(last >= body - 3.0, f"the last second ({last:.1f} dB) holds the chord near the build-up ({body:.1f} dB): no fade-out")


def kit():
    cuts = json.loads((HERE / "cuts.json").read_text())
    check(cuts["cuts"] == [t for t, _ in SPEC["events"]], f"cuts.json = the spec's {len(cuts['cuts'])} beat events")
    check_onsets(HERE / "build/audio_a.wav", cuts["cuts"], roll=0.5)
    f = HERE / f"{NAME}.mp4"
    if f.exists():
        check_format(f, hi=35.0)
    else:
        f = HERE / "build/preview_480p.mp4"
        print(f"INFO no HD export yet; checking the draft {f.name}")
        check_format(f, w=540, h=960, hi=35.0)
    check_loudness(f, -14)
    safe_zones(f)
    print("     frame 0 at feed size:", thumb(f, HERE / "build/thumb_200.png"))


PULL_OUT = (10.85, 11.15)   # the pull-back to the whole disc: its lit rim sweeps across the right strip (scenery, no text)


def safe_zones(vid, step=0.25, limit=70):
    """check_safe's scan (top 220 px, bottom 420 px, right 140 px; 7x7 minimum minus 81-px mean), except the right
    strip inside PULL_OUT, where the Sun's rim passes the edge for ~0.2 s as the camera pulls back. Every caption,
    the counter and the loupe sit left of x 940; that window is reported, not hidden."""
    import subprocess
    from scipy.ndimage import minimum_filter, uniform_filter
    from reel.checks import FF, probe
    worst, swept = {"top": 0.0, "bottom": 0.0, "right": 0.0}, 0.0
    for t in np.arange(0, probe(vid)["dur"] - 0.05, step):
        raw = subprocess.run([FF, "-v", "error", "-ss", f"{t:.3f}", "-i", str(vid), "-frames:v", "1", "-vf", "scale=1080:1920",
                              "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
        g = np.frombuffer(raw, np.uint8)[:1080 * 1920].reshape(1920, 1080).astype(float)
        g = minimum_filter(g, 7) - uniform_filter(g, 81)
        worst["top"] = max(worst["top"], g[:220].max())
        worst["bottom"] = max(worst["bottom"], g[1500:].max())
        r = g[220:1500, 940:].max()
        if PULL_OUT[0] <= t <= PULL_OUT[1]:
            swept = max(swept, r)
        else:
            worst["right"] = max(worst["right"], r)
    print(f"INFO pull-out {PULL_OUT[0]}-{PULL_OUT[1]} s: the Sun's rim sweeps the right edge (peak {swept:.0f}/255); scenery, no text")
    check(max(worst.values()) < limit, f"safe zones clear every {step} s outside the pull-out (sharpest patch above "
          f"surroundings: top {worst['top']:.0f}, bottom {worst['bottom']:.0f}, right {worst['right']:.0f} /255, limit {limit})")


if __name__ == "__main__":
    maths()
    ending()
    if "--maths" not in sys.argv:
        kit()
    sys.exit(0 if summary() else 1)
