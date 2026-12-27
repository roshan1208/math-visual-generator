"""Checks for the pizza_size reel v2 "Two 12-inch or one 18-inch?": every number on screen (24 in, 18 in, 18-INCH
FILLED 0 -> 44 -> 89%, the free quarter), the fill maths (three/src/shots/data/pizza_size_reel.json, baked by bake.py from the long
video's 1-inch cells), the ending rules and the kit checks. The loop is an answer -> bet hard cut (the held answer ->
frame 0's question), so the seamless-loop check is not run.
Area = pi r^2: 12-inch 113.10, two 226.19, 18-inch 254.47, difference 9 pi = 28.27 = a quarter of a 12-inch (36 pi / 4).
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
from reel.checks import check, check_format, check_loudness, check_onsets, check_safe, summary, thumb  # noqa: E402

SPEC = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))
FRAME = json.loads((HERE / "frame.json").read_text(encoding="utf-8"))
NAME = json.loads((HERE / "reel.json").read_text())["name"]
D = json.loads((ROOT / "three/src/shots/data/pizza_size_reel.json").read_text())
G = json.loads((HERE.parent / "build/pizza_geom.json").read_text())
EV = {k: t for t, k in SPEC["events"]}
DUR = SPEC["dur"]


def maths():
    a12, a18 = math.pi * 6 ** 2, math.pi * 9 ** 2
    check(round(a12) == 113 and round(2 * a12) == 226 and round(a18) == 254, f"areas: 12-inch {a12:.2f}, two {2 * a12:.2f}, 18-inch {a18:.2f}")
    check(abs((a18 - 2 * a12) - a12 / 4) < 1e-9, f"left over {a18 - 2 * a12:.4f} = exactly a quarter of a 12-inch ({a12 / 4:.4f}): 81 - 72 = 9 = 36 / 4")
    check(12 + 12 == 24 and 24 > 18, "the tapes: two 12s are 24 in wide, the 18 is 18 in (width says two small, area says one big)")
    # the baked cells add up to the true areas
    for d in ("12", "18"):
        tot = sum(c[2] for c in G["cells"][d])
        check(abs(tot - math.pi * (int(d) / 2) ** 2) < 0.01, f"{d}-inch cells add up to pi r^2 ({tot:.3f})")
    tiles = D["tiles"]
    check(len(tiles) == 2 * len(G["cells"]["12"]) == 264, f"every piece of both 12s is poured: {len(tiles)} pieces (2 x {len(G['cells']['12'])})")
    poured = sum(t["a"] for t in tiles)
    check(abs(poured - 2 * a12) < 0.01, f"poured area {poured:.3f} = two 12-inch pizzas")
    cells = D["cells"]
    lit = [c for c in cells if c["lit"] is not None]
    a_cell = {(c[0], c[1]): c[2] for c in G["cells"]["18"]}
    a_lit = sum(a_cell[(c["i"], c["j"])] for c in lit)
    check(len(cells) == len(G["cells"]["18"]) and 0 <= a_lit - poured < 1.0,
          f"lit cells ({len(lit)}) hold {a_lit:.2f} sq in: the poured {poured:.2f} plus the uncovered share of the cell the pour ends in")
    check(abs(D["counts"]["left_area"] - (a18 - 2 * a12)) < 0.01 and D["counts"]["left"] == len(cells) - len(lit),
          f"the gold ring: {D['counts']['left']} unlit cells; what the two 12s cannot cover = {D['counts']['left_area']:.3f} sq in (9 pi)")
    order = sorted(lit, key=lambda c: c["lit"])
    r = [math.hypot(c["i"] + 0.5, c["j"] + 0.5) for c in order]
    check(all(b >= a - 1e-9 or abs(order[k]["lit"] - order[k + 1]["lit"]) < 1e-9 for k, (a, b) in enumerate(zip(r, r[1:]))),
          "the 18-inch lights centre-out (a cell never lights before a nearer one)")
    q = [c for c in G["cells"]["12"] if c[0] >= 0 and c[1] >= 0]
    check(len(q) == len(D["quarter"]) and abs(sum(c[2] for c in q) - a12 / 4) < 0.01, f"the free quarter: {len(q)} cells of a 12-inch, {sum(c[2] for c in q):.3f} sq in")
    # the counter: 18-INCH FILLED = round(100 x area landed / 254.47) after each landing slot: 0 -> 44 (one 12) -> 89 (two)
    ks = FRAME["counter"]["keys"]
    ok = True
    for t, v in ks[1:]:
        ok &= v == round(100 * sum(x["a"] for x in tiles if x["t"] <= t + 1e-9) / a18)
    vals = [k[1] for k in ks]
    endA = max(x["t"] for x in tiles if x["s"] == 0)
    afterA = [v for t, v in ks if t <= endA + 1e-9][-1]
    check(vals[0] == 0 and vals[-1] == 89 and afterA == 44 and ok and all(a < b for a, b in zip(vals, vals[1:])),
          f"18-INCH FILLED: 0 -> {afterA}% after one 12 -> {vals[-1]}% after both, {len(vals) - 1} strict steps, each = round(100 x landed / 254.47)")
    check(round(100 * a12 / a18) == 44 and round(100 * 2 * a12 / a18) == 89, f"44% = 113.1 / 254.5, 89% = 226.2 / 254.5 ({200 * a12 / a18:.1f}%)")
    check(abs(ks[-1][0] - EV["payoff"]) < 1e-9 and max(x["t"] for x in tiles) == EV["payoff"], "the last piece lands and the counter stops at 89% on the payoff")


def ending():
    pay, held = EV["payoff"], EV["twist"] - EV["payoff"]
    check(0.6 <= pay / DUR <= 0.8 and held >= 2.0, f"payoff at {pay} s ({pay / DUR:.0%}), answer held {held:.1f} s before the open loop")
    check(FRAME["header"][2][0] == EV["twist"] and EV["full"] > EV["twist"], "the open loop comes after the answer: 'But sometimes two win...' then 'When? -> full video'")
    q, a = FRAME["header"][0][1], FRAME["header"][1][1]
    check(len(q.split()) <= 6 and "18-inch" in a and "18-inch" in q, f"header '{q.replace(chr(10), ' ')}' -> '{a.replace(chr(10), ' ').replace('*', '')}' (answer reuses the question's words)")
    import soundfile as sf
    x, sr = sf.read(HERE / "build/audio_b.wav")
    x = x.mean(1) if x.ndim > 1 else x
    db = lambda a, b: 20 * math.log10(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-12)
    body, last = db(2, 10), db(DUR - 1, DUR)
    peak = max(db(t, t + 0.5) for t in np.arange(0, DUR - 0.5, 0.25))
    check(abs(db(pay, pay + 0.5) - peak) < 1.5, f"the payoff at {pay} s is the loudest moment ({db(pay, pay + 0.5):.1f} vs peak {peak:.1f} dB)")
    check(last >= body - 1.0, f"the last second ({last:.1f} dB) does not fade away from the build-up ({body:.1f} dB)")


def kit():
    cuts = json.loads((HERE / "cuts.json").read_text())
    check(cuts["cuts"] == [t for t, _ in SPEC["events"]], f"cuts.json = the spec's {len(cuts['cuts'])} beat events")
    check_onsets(HERE / "build/audio_a.wav", cuts["cuts"], roll=0.5)
    check_onsets(HERE / "build/audio_b.wav", cuts["cuts"], roll=0.5)
    f = HERE / f"{NAME}.mp4"
    if f.exists():
        check_format(f, hi=35.0)
    else:
        f = HERE / "build/preview_480p.mp4"
        print(f"INFO no HD export yet; checking the draft {f.name}")
        check_format(f, w=540, h=960, hi=35.0)
    check_loudness(f, -14)
    print("INFO loop: hard cut from the open-loop frame (the three pizzas again, near frame 0's layout) to frame 0's question")
    check_safe(f)
    print("     frame 0 at feed size:", thumb(f, HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    maths()
    ending()
    if "--maths" not in sys.argv:
        kit()
    sys.exit(0 if summary() else 1)
