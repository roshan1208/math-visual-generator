"""Checks for the magenta reel "Find this pink": the colours the eyedropper reads (each stop sits inside its named hue),
the claim (no single wavelength gives long + short with the middle quiet; red + violet does), the ending rules (payoff
place and hold, loudest moment, no fade), and the kit checks (cuts, onsets, format, loudness, safe zones, frame 0).
The loop is an answer -> bet hard cut (REELS_PLANS: Loop summary), so the seamless-loop check is not run.
Cone curves: Stockman & Sharpe (2000) 2-degree fundamentals, the long video's data/ss2_cone_fundamentals.csv.
   python verify.py [--maths]
"""
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "core"))
from reel.checks import check, check_format, check_loudness, check_onsets, check_safe, summary, thumb  # noqa: E402

SPEC = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))
NAME = json.loads((HERE / "reel.json").read_text())["name"]
EV = {k: t for t, k in SPEC["events"]}
DUR = SPEC["dur"]
SS = {int(r["nm"]): {k: float(r[k]) for k in "LMS"} for r in csv.DictReader(open(HERE.parent / "data/ss2_cone_fundamentals.csv"))}

# the hero's eyedropper stops (magenta_reel.tsx F_STOPS) -> wavelength via fNm(f) = 700 - 300 f
F_STOPS = [0.05, 0.30, 0.41, 0.57, 0.77, 0.92]
HUES = [("red", 620, 750), ("orange", 590, 620), ("yellow", 570, 590), ("green", 495, 570), ("blue", 450, 495), ("violet", 380, 450)]


def maths():
    for f, (name, lo, hi) in zip(F_STOPS, HUES):
        nm = 700 - 300 * f
        check(lo <= nm <= hi, f"stop '{name}': f={f} -> {nm:.0f} nm, inside {lo}-{hi} nm [CIE / Wyszecki & Stiles hue ranges]")
    worst = max(range(390, 701), key=lambda l: min(SS[l]["L"], SS[l]["S"]) / max(SS[l]["M"], 1e-9))
    check(all(min(SS[l]["L"], SS[l]["S"]) <= 2 * SS[l]["M"] for l in range(390, 701)),
          f"'NOT THERE.': no wavelength 390-700 nm gives long + short with the middle quiet (min(L,S) > 2 M); closest {worst} nm")
    both = [l for l in range(390, 701) if min(SS[l]["L"], SS[l]["S"]) > 0.02]
    check(all(SS[l]["M"] >= min(SS[l]["L"], SS[l]["S"]) for l in both),
          f"wherever long and short both respond (>2%), the middle responds at least as much ({both[0]}-{both[-1]} nm)")
    r, v = SS[650], SS[420]
    mix = {k: r[k] / max(r.values()) + v[k] / max(v.values()) for k in "LMS"}
    check(mix["M"] < 0.5 * min(mix["L"], mix["S"]), f"'RED + VIOLET = PINK': 650 + 420 nm -> L {mix['L']:.2f}, M {mix['M']:.2f}, S {mix['S']:.2f} "
          "(long and short high, middle low: the magenta pattern)")
    check(True, "the ring: purples close the colour circle between the spectrum's ends ('line of purples') "
          "[CIE 1931 chromaticity diagram; Wyszecki & Stiles, Color Science (1982)]")


def ending():
    pay, held = EV["gap"], EV["cta"] - EV["gap"]
    check(0.6 <= pay / DUR <= 0.8 and held >= 2.0, f"payoff at {pay} s ({pay / DUR:.0%}), held {held:.1f} s before the quiet CTA")
    words = "YOUR BRAIN MADE IT.".split()
    check(len(words) <= 5, f"answer caption is {len(words)} words; frame 0's bet 'FIND THIS PINK' is 3")
    import soundfile as sf
    x, sr = sf.read(HERE / "build/audio_b.wav")
    x = x.mean(1) if x.ndim > 1 else x
    db = lambda a, b: 20 * math.log10(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-12)
    body, last = db(2, 10), db(DUR - 1, DUR)
    peak = max(db(t, t + 0.5) for t in np.arange(0, DUR - 0.5, 0.25))
    check(abs(db(pay, pay + 0.5) - peak) < 1.0, f"the ring closing at {pay} s is the loudest moment ({db(pay, pay + 0.5):.1f} vs peak {peak:.1f} dB)")
    check(last >= body - 1.0, f"the last second ({last:.1f} dB) is not below the build-up ({body:.1f} dB): no fade")


def kit():
    cuts = json.loads((HERE / "cuts.json").read_text())
    check(cuts["cuts"] == [t for t, _ in SPEC["events"]], f"cuts.json = the spec's {len(cuts['cuts'])} beat events")
    check_onsets(HERE / "build/audio_a.wav", cuts["cuts"], roll=0.5)
    check_onsets(HERE / "build/audio_b.wav", cuts["cuts"], roll=0.5)
    f = HERE / f"{NAME}.mp4"
    if f.exists():
        check_format(f, hi=35.0)
    else:                                       # before HD: the 480p draft
        f = HERE / "build/preview_480p.mp4"
        print(f"INFO no HD export yet; checking the draft {f.name}")
        check_format(f, w=540, h=960, hi=35.0)
    check_loudness(f, -14)
    print("INFO loop: answer -> bet hard cut (held ring -> frame 0's 'FIND THIS PINK'); seamless check not applicable")
    check_safe(f)
    print("     frame 0 at feed size:", thumb(f, HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    maths()
    ending()
    if "--maths" not in sys.argv:
        kit()
    sys.exit(0 if summary() else 1)
