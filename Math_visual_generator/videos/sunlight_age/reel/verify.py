"""Checks for the sunlight_age reel: the on-screen numbers (clear road, square-root rule, the clock stops against the
seeded walk, 8 minutes), the ending rules (payoff place and hold, loudest moment, no fade), and the kit checks
(cuts, onsets, format, loudness, seamless loop, safe zones, frame 0 at feed size).
   python verify.py [--maths]
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "core"))
from reel.checks import check, check_format, check_loop, check_loudness, check_onsets, check_safe, summary, thumb  # noqa: E402

SPEC = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))
NAME = json.loads((HERE / "reel.json").read_text())["name"]
EV = {k: t for t, k in SPEC["events"]}
DUR = SPEC["dur"]
C = 2.99792458e10          # cm/s
R_SUN = 6.957e10           # cm (IAU nominal solar radius)
AU = 1.495978707e13        # cm
YEAR = 3.15576e7           # s (Julian year, as in the hero's clock)


def maths():
    road = R_SUN / C
    check(2.0 <= road <= 2.5, f"clear road centre -> surface: {road:.2f} s (on screen the clock reads {road:.1f} s, headline '2 SECONDS?')")
    n = (R_SUN / 1.0) ** 2
    t = n * 1.0 / C / YEAR
    check(4000 <= t <= 6000, f"generous 1 cm hops: N = (R/l)^2 = {n:.2e} hops, t = N l / c = {t:,.0f} years (the long video's ~5,000)")
    check(10000 > t, "the clock's 10,000 years is the published models' floor (10,000-170,000), above the generous estimate: 'AT LEAST'")
    w = json.loads((ROOT / "three/src/shots/data/sunlight_walk.json").read_text())
    p = np.array(w["p"]).reshape(-1, 3)
    d = np.linalg.norm(p, axis=1) / 0.01          # in hops
    steps = np.linalg.norm(np.diff(p, axis=0), axis=1) / 0.01
    first = int(np.argmax(d >= 100))
    check(abs(steps.mean() - 1) < 0.01, f"walk: {len(steps)} hops of {steps.mean():.4f} drawn units (Sun radius = 100 hops)")
    check(first == w["hops"] and 0.5 <= first / 100 ** 2 <= 2, f"first passage at hop {first} (~100^2 = 10,000): the square-root rule")
    check(8 <= d[100] <= 12, f"after 100 hops the light is {d[100]:.1f} hops from the start (on screen '10'); pulled straight, the same "
          "100 hops reach the surface (the 'pulled straight' rope)")
    # the clock: drawn hops proportional to time, first passage = 10,000 years
    hop_at = lambda yrs: first * yrs / 10000
    stops = {"1 DAY": 1 / 365.25, "1 YEAR": 1, "1,000 YEARS": 1000, "10,000 YEARS": 10000}
    for label, yrs in stops.items():
        k = hop_at(yrs)
        r = d[min(int(k), len(d) - 1)]
        print(f"     clock {label:>13s}: {k:8.1f} drawn hops, {r / 100:5.1%} of the way out")
    check(d[int(hop_at(1000))] / 100 < 0.5, f"'not even halfway' at 1,000 years: {d[int(hop_at(1000))] / 100:.0%} of the radius")
    check(d[int(hop_at(1))] / 100 < 0.05, "1 year: still at the core (< 5 % of the radius)")
    m = AU / C / 60
    check(8 <= m < 8.5, f"surface -> Earth: {m:.2f} minutes ('8 MIN')")


def ending():
    pay, held = EV["out"], EV["cta"] - EV["out"]
    check(0.6 <= pay / DUR <= 0.8 and held >= 2.0, f"payoff at {pay} s ({pay / DUR:.0%}), its answer held {held:.1f} s before the quiet CTA")
    words = "THOUSANDS OF YEARS OLD.".split()
    check(len(words) <= 5, f"answer caption is {len(words)} words; frame 0's bet 'IS SUNLIGHT 8 MINUTES OLD?' is 5")
    import soundfile as sf
    x, sr = sf.read(HERE / "build/audio_b.wav")
    x = x.mean(1) if x.ndim > 1 else x
    db = lambda a, b: 20 * math.log10(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-12)
    body, last = db(3, 12), db(DUR - 1, DUR)
    peak = max(db(t, t + 0.5) for t in np.arange(0, DUR - 0.5, 0.25))
    check(abs(db(pay, pay + 0.5) - peak) < 1.0, f"the flare at {pay} s is the loudest moment ({db(pay, pay + 0.5):.1f} vs peak {peak:.1f} dB)")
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
    check_loop(f)
    check_safe(f)
    print("     frame 0 at feed size:", thumb(f, HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    maths()
    ending()
    if "--maths" not in sys.argv:
        kit()
    sys.exit(0 if summary() else 1)
