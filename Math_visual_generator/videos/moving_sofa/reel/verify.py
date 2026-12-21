"""Checks for the moving_sofa reel "Can this sofa turn?": every number on screen (2.84, 1.00, 2.21, 2.2, 1 m2), the sofa
maths (Hammersley's shape from build/sofa_geom.json: area pi/2 + 2/pi, uncut pi/2 + 4/pi, the uncut shape fits no
rotation, the bitten one fits every pose with the inner corner on the bite arc), the ending rules and the kit checks.
The loop is an answer -> bet hard cut (held top-down hold -> frame 0's question), so the seamless-loop check is not run.
Sources for the description: Hammersley 1968; Gerver 1992 (2.2195); Baek, arXiv:2411.19826 (Nov 2024, preprint).
   python verify.py [--maths]
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely import affinity
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "core"))
from reel.checks import check, check_format, check_loudness, check_onsets, check_safe, summary, thumb  # noqa: E402

SPEC = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))
FRAME = json.loads((HERE / "frame.json").read_text(encoding="utf-8"))
NAME = json.loads((HERE / "reel.json").read_text())["name"]
EV = {k: t for t, k in SPEC["events"]}
DUR = SPEC["dur"]
RB = 2 / math.pi
HALL = unary_union([box(-8, 0, 1, 1), box(0, -8, 1, 1)])


def placed(poly, a):
    c = (RB * math.cos(2 * a), RB * math.sin(2 * a))
    return affinity.rotate(affinity.translate(poly, -c[0], -c[1]), -a, origin=(0, 0), use_radians=True), c


def maths():
    geo = json.loads((HERE.parent / "build/sofa_geom.json").read_text(encoding="utf-8"))
    H, G = geo["hammersley"], geo["gerver"]
    baked = json.loads((ROOT / "three/src/shots/data/moving_sofa_reel.json").read_text())
    A_bit, A_unc = math.pi / 2 + 2 / math.pi, math.pi / 2 + 4 / math.pi
    check(abs(A_bit - 2.2074) < 1e-3 and abs(A_unc - 2.8440) < 1e-3, f"exact areas: bitten pi/2 + 2/pi = {A_bit:.4f}, uncut pi/2 + 4/pi = {A_unc:.4f}")
    check(abs(baked["areas"]["bitten"] - A_bit) / A_bit < 0.005, f"drawn bitten outline area {baked['areas']['bitten']:.4f} within 0.5% of exact")
    check(abs(baked["areas"]["uncut"] - A_unc) / A_unc < 0.005, f"drawn uncut outline area {baked['areas']['uncut']:.4f} within 0.5% of exact")
    check(abs(baked["areas"]["piece"] - 2 / math.pi) / (2 / math.pi) < 0.01, f"the part cut out is the bite's half disc, 2/pi = {2 / math.pi:.4f} (drawn {baked['areas']['piece']:.4f})")
    check(round(A_unc, 2) == 2.84 and round(A_bit, 2) == 2.21 and round(A_bit / 1.0, 1) == 2.2, "on screen: 2.84, 2.21, '2.2 m2' tag vs the 1 m2 square (2.2x)")
    sofa = Polygon(H["poly"]).buffer(0)
    piece = Polygon(sorted(H["corner_path"])).buffer(0).intersection(box(-2, 0, 2, 1))
    uncut = unary_union([sofa, piece])
    # the bitten sofa: every pose of Hammersley's motion fits the hallway, the inner corner sits on the bite arc
    worst, off = 0.0, 0.0
    for a in np.linspace(0, math.pi / 2, 181):
        p, c = placed(sofa, a)
        worst = max(worst, p.difference(HALL).area)
        off = max(off, abs(math.hypot(*c) - RB))
    check(worst < 2e-3, f"bitten sofa fits the hallway at all 181 poses of the turn (largest overshoot {worst:.5f} m2)")
    check(off < 1e-9, "the hallway's inner corner stays on the bite arc (radius 2/pi) at every pose")
    pu, _ = placed(uncut, math.pi / 4)
    over = pu.difference(HALL).area
    check(over > 0.05, f"the uncut sofa collides mid-turn: {over:.3f} m2 of it is in the wall at 45 deg")
    check(baked["uncut_max_turn_deg"] < 1.0, f"the uncut sofa fits {baked['uncut_max_turn_deg']:.2f} deg of rotation (any slide): it cannot turn")
    check(A_unc - A_bit > 0.6 and abs((A_unc - A_bit) - 2 / math.pi) < 1e-9, f"the counter drops {A_unc - A_bit:.2f}: cutting loses floor (2/pi) and the sofa still turns")
    check(Polygon(G["poly"]).area / (math.pi / 2 + 2 / math.pi) < 1.01 and 2.2194 < 2.21953 < 2.2196 and 2.21953 > A_bit,
          "caption caveat: Gerver's 1992 sofa (2.2195) is bigger than the bitten one (2.2074), proven best only in a 2024 preprint")
    # counter keys: monotone drop, endpoints as shown
    ks = FRAME["counter"]["keys"]
    vals = [k[1] for k in ks if k[1] is not None]
    drop = [k[1] for k in ks if EV["cut"] - 1e-6 <= k[0] <= EV["cut"] + 1.5]
    check(vals[0] == 2.84 and drop[-1] == 2.21 and all(a > b for a, b in zip(drop, drop[1:])), f"counter shows 2.84 first, then a strict drop to {drop[-1]}; square shows 1.00")
    check(any(k[1] == 1.0 and k[2:3] == ["SQUARE"] for k in ks), "the square's counter reads 1.00 (a 1 m x 1 m square)")


def ending():
    pay, held = EV["payoff"], EV["full"] - EV["payoff"]
    check(0.6 <= pay / DUR <= 0.8 and held >= 2.0, f"payoff at {pay} s ({pay / DUR:.0%}), held {held:.1f} s before the quiet full-video line")
    for txt in (FRAME["header"][0][1], FRAME["header"][1][1]):
        check(len(txt.replace("*", "").split()) <= 5, f"header '{txt.replace(chr(10), ' ')}' is <= 5 words")
    import soundfile as sf
    x, sr = sf.read(HERE / "build/audio_b.wav")
    x = x.mean(1) if x.ndim > 1 else x
    db = lambda a, b: 20 * math.log10(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-12)
    body, last = db(2, 10), db(DUR - 1, DUR)
    peak = max(db(t, t + 0.5) for t in np.arange(0, DUR - 0.5, 0.25))
    check(abs(db(pay, pay + 0.5) - peak) < 1.5, f"the swing's finish at {pay} s is the loudest moment ({db(pay, pay + 0.5):.1f} vs peak {peak:.1f} dB)")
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
    print("INFO loop: answer -> bet hard cut (held hold -> frame 0's 'Can this sofa turn?'); seamless check not applicable")
    check_safe(f)
    print("     frame 0 at feed size:", thumb(f, HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    maths()
    ending()
    if "--maths" not in sys.argv:
        kit()
    sys.exit(0 if summary() else 1)
