"""Checks for the point_nine reel v2 "Is 0.999… less than 1?": every number on screen (the FILLED counter's nines), the
gap maths (each nine leaves a gap 10x smaller: 10^-n of the 1 m rack), every object shown in a gap really fits it (sizes
from the sources in UPLOAD.md, read from the hero's OBJECTS table so the two can't drift), "not even an atom fits" at
ten nines, the ending rules and the kit checks. The loop is an answer -> bet hard cut (the solid bar -> frame 0's
plate landing), so the seamless-loop check is not run.
   python verify.py [--maths]
"""
import json
import math
import re
import sys
from fractions import Fraction as F
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "core"))
from reel.checks import check, check_format, check_loudness, check_onsets, check_safe, summary, thumb  # noqa: E402

SPEC = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))
FRAME = json.loads((HERE / "frame.json").read_text(encoding="utf-8"))
NAME = json.loads((HERE / "reel.json").read_text())["name"]
EV = {k: t for t, k in SPEC["events"]}
DUR = SPEC["dur"]
HERO = (ROOT / "three/src/shots/point_nine_reel.tsx").read_text(encoding="utf-8")
OBJ = {int(n): (float(s), lab) for n, s, lab in re.findall(r"\{n: (\d+), size: ([\d.e-]+), label: '([^']+)'", HERO)}

# Published size ranges (m) for what each label claims; sources in UPLOAD.md.
RANGES = {
    "PENCIL": (6.5e-3, 8.0e-3),        # standard hexagonal wood pencil, ~7 mm across
    "SAND": (0.5e-3, 1.0e-3),          # coarse sand, Wentworth scale 0.5-1 mm
    "HAIR": (0.017e-3, 0.181e-3),      # human hair diameter 17-181 um (typical 50-80 um)
    "BLOOD CELL": (6.2e-6, 8.2e-6),    # red blood cell diameter
    "BACTERIUM": (0.25e-6, 1.0e-6),    # E. coli width ~0.5 um (length ~2 um runs along the gap)
    "VIRUS": (20e-9, 300e-9),          # most viruses; the one drawn is 70 nm (e.g. rotavirus ~70 nm)
}
VDW_DIAMETER = {"H": 2 * 0.120e-9, "He": 2 * 0.140e-9, "Au": 2 * 0.166e-9}   # Bondi 1964 van der Waals radii
BOHR_H = 2 * 0.0529e-9                                                     # even the bare H atom's Bohr diameter


def maths():
    gap = lambda n: 1 - sum(F(9, 10 ** k) for k in range(1, n + 1))
    check(all(gap(n) == F(1, 10 ** n) for n in range(1, 40)), "after n nines the gap left in the 1 m rack is exactly 10^-n m (n = 1..39)")
    check(all(F(9, 10 ** (n + 1)) == 9 * F(1, 10 ** (n + 1)) and gap(n) - 9 * F(1, 10 ** (n + 1)) == gap(n + 1) for n in range(1, 30)),
          "each cascade = 9 plates of 10^-(n+1) m into the 10^-n gap, leaving 10^-(n+1)")
    check(F(9, 10) / (1 - F(1, 10)) == 1, "0.999... = sum 9/10^k = 1 exactly (no gap left)")
    # the counter: one more nine after each cascade lands
    keys = FRAME["counter"]["keys"]
    vals = [k[1] for k in keys]
    check(vals[0] == "0.9" and all(vals[i] == "0." + "9" * (i + 1) for i in range(13)), "counter 0.9 -> 0.99 -> ... -> 13 nines, one nine per cascade")
    check(vals[-2] == "0." + "9" * 12 + "…" and vals[-1] == "0.999…", "counter ends on 0.999… (the nines go on forever)")
    check(all(len(v) <= 15 for v in vals), "counter text fits the safe band (<= 15 characters)")
    for L in range(2, 11):
        t_land = EV[f"c{L}"] + 8 * 0.055
        check(any(abs(k[0] - (t_land + 0.06)) < 1e-6 and k[1] == "0." + "9" * L for k in keys), f"counter shows {L} nines just after cascade {L} lands ({t_land:.2f} s)")
    # every object really fits its gap, and its drawn size is inside the published range
    words = {"PENCIL": 2, "SAND": 3, "HAIR": 4, "BLOOD CELL": 5, "BACTERIUM": 6, "VIRUS": 7}
    check(len(OBJ) == 6, f"6 objects read from the hero: {', '.join(v[1] for v in OBJ.values())}")
    for w, n in words.items():
        size, lab = OBJ[n]
        lo, hi = RANGES[w]
        check(w in lab and lo <= size <= hi and size < 10.0 ** -n,
              f"'{lab}': drawn {size * 1e6:g} um, real {lo * 1e6:g}-{hi * 1e6:g} um, gap {10.0 ** -n * 1e6:g} um")
    # sand: even the biggest coarse grain (1 mm) fits a 1 mm gap only edge-on; we draw 0.7 mm
    check(OBJ[3][0] <= 0.8e-3, "sand grain drawn at 0.7 mm, inside a 1 mm gap")
    g10 = 1e-10
    check(min(VDW_DIAMETER.values()) > g10 and BOHR_H > g10,
          f"ten nines: gap 0.1 nm < every atom (H {VDW_DIAMETER['H'] * 1e9:.2f} nm, He {VDW_DIAMETER['He'] * 1e9:.2f} nm, Au {VDW_DIAMETER['Au'] * 1e9:.2f} nm; bare H {BOHR_H * 1e9:.3f} nm)")
    a_au = float(re.search(r"A_AU = ([\d.e-]+)", HERO).group(1))
    check(abs(a_au - 0.288e-9) < 1e-12, "gold atoms drawn 0.288 nm apart (Au nearest-neighbour distance, FCC a = 0.408 nm / sqrt 2)")
    check(abs(0.408e-9 / math.sqrt(2) - 0.288e-9) < 0.002e-9, "FCC gold: 0.408 / sqrt(2) = 0.288 nm")


def ending():
    pay = EV["payoff"]
    check(0.6 <= pay / DUR <= 0.8 and DUR - pay >= 2.0, f"payoff at {pay} s ({pay / DUR:.0%}), answer held {DUR - pay:.1f} s")
    q, a = FRAME["header"][0][1], FRAME["header"][1][1]
    check(len(q.split()) <= 6 and "0.999" in a and "0.999" in q and "1" in a.replace("*", ""),
          f"header '{q.replace(chr(10), ' ')}' -> '{a.replace(chr(10), ' ').replace('*', '')}' (answer reuses the question's words)")
    check(FRAME["chips"]["win"] == 1 and FRAME["chips"]["items"][1] == "NO" and FRAME["chips"]["win_at"] == pay, "chip NO lights at the payoff")
    import soundfile as sf
    x, sr = sf.read(HERE / "build/audio_b.wav")
    x = x.mean(1) if x.ndim > 1 else x
    db = lambda a, b: 20 * math.log10(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-12)
    body, last = db(2, 12), db(DUR - 1, DUR)
    peak = max(db(t, t + 0.5) for t in np.arange(0, DUR - 0.5, 0.25))
    check(abs(db(pay, pay + 0.5) - peak) < 1.5, f"the payoff at {pay} s is the loudest moment ({db(pay, pay + 0.5):.1f} vs peak {peak:.1f} dB)")
    check(last >= body - 3.0, f"the last second ({last:.1f} dB) does not fade away from the build-up ({body:.1f} dB)")


def kit():
    cuts = json.loads((HERE / "cuts.json").read_text())
    check(cuts["cuts"] == [t for t, _ in SPEC["events"]], f"cuts.json = the spec's {len(cuts['cuts'])} beat events")
    check_onsets(HERE / "build/audio_a.wav", cuts["cuts"], roll=0.5)   # roll: lets the cut at 0:00 be measured
    f = HERE / f"{NAME}.mp4"
    if f.exists():
        check_format(f, hi=35.0)
    else:
        f = HERE / "build/preview_480p.mp4"
        print(f"INFO no HD export yet; checking the draft {f.name}")
        check_format(f, w=540, h=960, hi=35.0)
    check_loudness(f, -14)
    print("INFO loop: hard cut from the held solid bar to frame 0's plate landing (answer -> bet)")
    # scenery: the wall of steel atoms (10-12.5 s) is meant to run off the right edge; text never enters the strip
    check_safe(f, scenery=[(950, 1330)])
    print("     frame 0 at feed size:", thumb(f, HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    maths()
    if (HERE / "build/audio_b.wav").exists():
        ending()
    if "--maths" not in sys.argv:
        kit()
    sys.exit(0 if summary() else 1)
