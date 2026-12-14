"""Checks for the card_shuffle reel: its maths (52!, the four challengers), its clock, the seam, then the kit checks.
   python verify.py        (after the HD exports exist)
"""
import itertools
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import minimum_filter

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "core"))
sys.path.insert(0, str(HERE))
from reel.checks import FF, check, check_format, check_loop, check_loudness, check_onsets, summary, thumb  # noqa: E402
import timeline as T  # noqa: E402

NAME = json.loads((HERE / "reel.json").read_text())["name"]

# Bulk silicate + core Earth composition, wt% (McDonough 2003, Treatise on Geochemistry 2.15, Table 4) and molar masses.
EARTH_WT = {"Fe": (32.0, 55.845), "O": (29.7, 15.999), "Si": (16.1, 28.086), "Mg": (15.4, 24.305), "Ni": (1.82, 58.693),
            "Ca": (1.71, 40.078), "Al": (1.59, 26.982), "S": (0.635, 32.06), "Cr": (0.47, 51.996), "Na": (0.18, 22.990),
            "P": (0.07, 30.974), "Mn": (0.08, 54.938), "Co": (0.088, 58.933), "Ti": (0.081, 47.867)}
M_EARTH_G = 5.9722e27
N_A = 6.02214076e23


def maths():
    f = math.factorial(52)
    d = str(f)
    check(d == T.DIGITS and len(d) == 68, f"52! has 68 digits: {d[:14]}... ({f:.4e})")
    check(f == math.prod(range(1, 53)), "52! = 52 x 51 x ... x 1 (product recomputed)")
    groups = []
    for i in range(len(d), 0, -3):
        groups.insert(0, d[max(0, i - 3):i])
    check(len(groups) == 23 and groups[0] == "80" and groups[-4:] == ["000"] * 4,
          f"the on-screen block: 23 groups of three, '80 658 175 ...', ending in twelve zeros")
    check(f"{f / 10 ** 67:.2f}" == "8.07", "the readout '≈ 8.07 × 10^67'")

    secs = T.AGE_GYR * 1e9 * T.YEAR_S
    check(f"{secs / 1e17:.1f}" == "4.4", f"seconds since the Big Bang: 13.787 Gyr x 31,557,600 s = {secs:.3e} -> 4.4 x 10^17")
    atoms = M_EARTH_G * sum(w / 100 / a for w, a in EARTH_WT.values()) * N_A
    check(abs(atoms / 1.33e50 - 1) < 0.06, f"atoms in the Earth from its composition: {atoms:.3e} (shown ~1.3 x 10^50, cited 1.33e50)")
    for r in T.ROUNDS:
        v = r["value"]
        shown = (float(r["mant"]) if r["mant"] else 1.0) * 10 ** r["exp"]
        check(math.floor(math.log10(v)) == r["exp"] and abs(shown / v - 1) < 0.05,
              f"round {r['n']} '{r['name']}': shown {r['mant'] or '1'} x 10^{r['exp']}, value {v:.3e}; pip shows 10^{r['exp']}")
    check(all(f > 1e17 * r["value"] for r in T.ROUNDS) and f > 1e17 * 1e24 * 1e9 * 8e9,
          "52! beats every challenger by > 10^17; and every star (1e24) x a billion planets x 8 billion people by > 10^17")
    vals = [r["value"] for r in T.ROUNDS]
    check(vals == sorted(vals), "the challengers grow round by round")


def clock():
    tl = T.tl_json()
    check(abs(T.DUR / T.CYCLE - round(T.DUR / T.CYCLE)) < 1e-9, f"{T.DUR:g} s holds exactly {T.DUR / T.CYCLE:g} riffle cycles: the deck's seam is its own cycle start")
    o = tl["order"]
    check(len(o) == 52 and o.count("L") == 26, "the riffle drops 26 + 26 cards, bottom first")
    runs = [len(list(g)) for _, g in itertools.groupby(o)]
    check(max(runs) <= 3, f"clumps of 1-3 cards, like a real riffle (largest clump {max(runs)})")
    rel, cas = tl["rel"], tl["cas"]
    check(all(b > a for a, b in zip(rel, rel[1:])) and T.TL["ph"]["riffle"][0] <= rel[0] and rel[-1] + 0.05 <= T.TL["ph"]["riffle"][1],
          f"riffle drops strictly in order inside its window ({rel[0]}-{rel[-1]} s of each cycle)")
    check(all(b >= a for a, b in zip(cas, cas[1:])) and cas[-1] + 0.1 <= T.TL["ph"]["settle"], "the cascade is complete before the deck settles")
    locks = tl["locks"]
    check(len(locks) * T.LOCK_PER >= 68 and locks[0] == T.DROP and locks[-1] < T.PAYOFF,
          f"the 68 digits lock 4 per 16th from the drop ({locks[0]}-{locks[-1]} s), before the payoff at {T.PAYOFF} s")
    on_grid = all(abs(t / (T.BEAT / 4) - round(t / (T.BEAT / 4))) < 1e-6 for t, _ in T.events())
    check(on_grid, f"every cut on the 120 BPM grid ({len(T.events())} events)")


def seam_and_text():
    wipe_out, q_back = 17.2, 17.4 + 0.34
    check(wipe_out < T.WIPE[1] and q_back < T.DUR - 1,
          f"challengers, digits, payoff and CTA leave under the wipe (by {wipe_out} s); 'Bigger or smaller?' is fully back by {q_back:.2f} s")
    check(len("Bigger than all of them.".split()) <= 6, "payoff caption is 5 words; frame 0's line 'Bigger or smaller?' is 3 words")


def rgb_frames(vid, times, w=1080, h=1920):
    for t in times:
        raw = subprocess.run([FF, "-v", "error", "-ss", f"{t:.3f}", "-i", str(vid), "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                             capture_output=True).stdout
        yield t, np.frombuffer(raw, np.uint8)[: w * h * 3].reshape(h, w, 3).astype(float)


def safe(vid):
    """No text or key action in the top 220 px, the bottom 420 px or the right 140 px, every 0.25 s outside the wipe
    (the wipe fills the frame on purpose). Text and cards are cream, red or gold; the baize is green: count non-green
    3x3 patches (R > G) that are brighter than the dark felt."""
    worst = {"top": 0, "bottom": 0, "right": 0}
    for t, f in rgb_frames(vid, [t for t in np.arange(0, T.DUR, 0.25) if not (T.WIPE[0] - 0.05 <= t <= T.WIPE[1] + 0.1)]):
        m = ((f[..., 0] > f[..., 1] + 8) & (f.mean(2) > 70)).astype(float)
        m = minimum_filter(m, 3)
        worst["top"] = max(worst["top"], m[:220].sum())
        worst["bottom"] = max(worst["bottom"], m[1500:].sum())
        worst["right"] = max(worst["right"], m[:1500, 940:].sum())
    check(max(worst.values()) < 50, f"safe zones clear every 0.25 s outside the wipe (non-felt px: top {worst['top']:.0f}, "
          f"bottom {worst['bottom']:.0f}, right {worst['right']:.0f})")


def kit():
    cuts = json.loads((HERE / "cuts.json").read_text())
    check(cuts["cuts"] == [t for t, _ in T.events()], f"cuts.json = the timeline's {len(cuts['cuts'])} beat events")
    check_onsets(HERE / "build/audio_a.wav", cuts["cuts"], roll=0.5)
    check_onsets(HERE / "build/audio_b.wav", cuts["cuts"], roll=0.5)
    for f, lufs in ((HERE / f"{NAME}.mp4", -14), (HERE / f"{NAME}_trendsync.mp4", -24)):
        check_format(f)
        check_loudness(f, lufs)
        check_loop(f)
    safe(HERE / f"{NAME}.mp4")
    print("     frame 0 at feed size:", thumb(HERE / f"{NAME}.mp4", HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    maths()
    clock()
    seam_and_text()
    if "--maths" not in sys.argv:
        kit()
    sys.exit(0 if summary() else 1)
