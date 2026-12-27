"""Checks for the penny_double reel ("$1 million now, or 1 cent doubled for 30 days?"): every counter value re-derived in
exact cents, the four quoted days, the lead flip, the 816 km column, each day's pile drawn at its true volume (coin counts,
stack heights, the block on the table, the kitchen level re-integrated independently with a fine step), the briefcase's
$1,000,000, the Watch list (REELS_PLANS #64), the text test, the ending rules (payoff place, loudest moment, no fade) and
the kit checks (cuts, onsets, format, loudness, frame 0, safe zones). The loop is an answer -> bet cut (the coin in orbit
cuts back to the one coin on the table), so the seamless-loop check does not apply.
   python verify.py [--maths]
"""
import json
import math
import re
import sys
from decimal import Decimal
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "core"))
from reel.checks import check, check_format, check_loudness, check_onsets, check_safe, summary, thumb  # noqa: E402

SPEC = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))
FRAME = json.loads((HERE / "frame.json").read_text(encoding="utf-8"))
NAME = json.loads((HERE / "reel.json").read_text())["name"]
EV = {k: t for t, k in SPEC["events"]}
DUR = SPEC["dur"]
TL = json.loads((ROOT / "three/src/shots/data/penny_double_tl.json").read_text(encoding="utf-8"))
HERO = (ROOT / "three/src/shots/penny_double_reel.tsx").read_text(encoding="utf-8")
UPLOAD = (HERE / "UPLOAD.md").read_text(encoding="utf-8") if (HERE / "UPLOAD.md").exists() else ""
KEYS = FRAME["counter"]["keys"]
COIN_D, COIN_T = 0.01905, 0.00152          # US Mint: cent diameter 0.750 in = 19.05 mm, thickness 1.52 mm
DAYS = {d["n"]: d for d in TL["days"]}


def dollars(n):
    """day n's pile in dollars, exact: 2^(n-1) cents"""
    return Decimal(2 ** (n - 1)) / 100


def show(x):
    return f"${x:,.2f}"


def key_at(t):
    return [k for k in KEYS if k[0] <= t + 1e-9][-1]


def maths():
    # the counter: one key per day, exact cents, the right label
    check(len(KEYS) == 30 and all(k[2] == f"DAY {i + 1}" and k[1] == show(dollars(i + 1)) for i, k in enumerate(KEYS)),
          "counter: 30 keys, 'DAY n' = 2^(n-1) cents exactly (day 1 = $0.01)")
    check(all(abs(k[0] - DAYS[i + 1]["t"]) < 1e-9 for i, k in enumerate(KEYS)), "each counter key ticks on its day's beat (the calendar flips on the same frame)")
    for n, s in ((20, "$5,242.88"), (27, "$671,088.64"), (28, "$1,342,177.28"), (30, "$5,368,709.12")):
        check(show(dollars(n)) == s and KEYS[n - 1][1] == s, f"day {n}: {s}")
    first = min(n for n in range(1, 31) if dollars(n) > 1_000_000)
    check(first == 28 and dollars(27) < 1_000_000, f"the lead flips on day {first}: day 27 {show(dollars(27))} < $1,000,000 < day 28 {show(dollars(28))}")
    check(key_at(EV["payoff"])[1] == "$5,368,709.12", "at the payoff the counter shows day 30")
    run = sum(dollars(n) for n in range(1, 31))
    print(f"     (running total by day 30 would be {show(run)}; the counter never shows it)")
    # the column: day 30's pile stacked in one column
    h = 2 ** 29 * COIN_T
    check(round(h / 1000) == 816 and TL["top_km"] == "816 km" and abs(DAYS[30]["height"] - h) < 0.01,
          f"day 30 stacked: 2^29 x 1.52 mm = {h / 1000:,.2f} km ('816 km')")
    # each day's pile at its true volume
    for n in range(1, 22):
        d = DAYS[n]
        count = d["nx"] * d["nz"] * d["per"]
        if count != 2 ** (n - 1):
            check(False, f"day {n}: layout holds {count} coins, not {2 ** (n - 1)}")
            break
    else:
        check(True, "days 1-21: every drawn layout holds exactly 2^(n-1) coins (stacks x coins per stack)")
    check(abs(DAYS[8]["per"] * COIN_T - 0.1946) < 1e-3, f"day 8: one stack of 128 coins, {DAYS[8]['per'] * COIN_T * 100:.1f} cm")
    blk = DAYS[21]
    w, tall = blk["nx"] * COIN_D, blk["per"] * COIN_T
    # the hero: table x -0.65..0.65, z -0.58..0.58; day 1's coin at (-0.02, -0.06), copies go +x and +z; briefcase at (-0.24, -0.30)
    x0, z0 = -0.02 - COIN_D / 2, -0.06 - COIN_D / 2
    case = (-0.24 - 0.18, -0.24 + 0.18, -0.30 - 0.17, -0.30 + 0.17)
    check("TABLE = {x0: -0.65, x1: 0.65, z0: -0.58, z1: 0.58" in HERO and "P0 = new THREE.Vector3(-0.02, TABLE_Y, -0.06)" in HERO
          and "const CASE = {x: -0.24, z: -0.30, w: 0.36, d: 0.34" in HERO
          and -0.65 <= x0 and x0 + w <= 0.65 and -0.58 <= z0 and z0 + w <= 0.58 and (case[1] < x0 or case[3] < z0),
          f"day 21's block ({w:.2f} m square) sits inside the table top, clear of the briefcase")
    check(TL["room"]["table_h"] + tall < TL["room"]["h"], f"day 21's block is {tall:.2f} m tall: it stands under the {TL['room']['h']} m ceiling")
    # the kitchen: re-integrate the free area with a 0.1 mm step (independent of make_spec's piecewise sum)
    R = TL["room"]
    ys = np.arange(0, 6, 1e-4) + 5e-5
    area = np.full_like(ys, R["w"] * R["d"])
    area[ys < R["cab_h"]] -= R["w"] * R["cab_d"]
    area[(ys >= R["up_y0"]) & (ys < R["up_y1"])] -= (R["up_x1"] - R["up_x0"]) * R["up_d"]
    cum = np.cumsum(area * 1e-4)
    cell = COIN_D * COIN_D * COIN_T
    for n in range(22, 28):
        v = 2 ** (n - 1) * cell
        lv = float(np.interp(v, cum, ys + 5e-5))
        if abs(lv - DAYS[n]["level"]) > 0.001 or abs(v - DAYS[n]["vol"]) > 1e-6:
            check(False, f"day {n}: level {DAYS[n]['level']:.4f} m vs re-integrated {lv:.4f} m")
            break
    else:
        check(True, "days 22-27: the kitchen level matches a fine re-integration of volume / free floor area (< 1 mm)")
    cap = float(np.interp(R["h"], ys + 5e-5, cum))
    l27 = DAYS[27]["level"]
    check(R["h"] - 0.05 < l27 < R["h"], f"day 27 fills the kitchen to {l27:.3f} m, {100 * (R['h'] - l27):.1f} cm under the {R['h']} m ceiling (capacity {cap:.1f} m^3)")
    check(2 ** 27 * cell > cap, f"day 28's pile ({2 ** 27 * cell:.0f} m^3) can't fit in the kitchen ({cap:.1f} m^3): the house bursts")
    check("RM.cab_d" in HERO and "RM.up_x0" in HERO and "0.86" in HERO and "0.04" in HERO and R["cab_h"] == 0.9,
          "the cabinets drawn are the ones in the volume sum (base 0.86 + 0.04 counter = 0.9 m; wall cabinets from the data)")
    check("table top (0.05 m^3) is ignored" in (HERE / "make_spec.py").read_text(encoding="utf-8") and 1.3 * 0.85 * 0.045 < 0.06,
          "the table top's 0.05 m^3 (3.5 mm of level) is ignored and said so")
    # the briefcase: 100 bundles x 100 bills x $100
    check("new THREE.InstancedMesh(g, mats, 100)" in HERO and "layer < 10" in HERO and "ix < 5" in HERO and "iz < 2" in HERO and 2 * 5 * 10 * 100 * 100 == 1_000_000,
          "briefcase: 2 x 5 x 10 = 100 bundles of 100 $100 bills = $1,000,000")
    # ---- Watch list (REELS_PLANS #64) ----
    check(not re.search(r"everest|\biss\b|\bmoon\b|eiffel|space station|k[aá]rm[aá]n|burj|landmark", HERO, re.I),
          "Watch: no landmark ladder (no Everest / ISS / Moon or any landmark named in the hero)")
    check(all(s in HERO for s in ("const Briefcase", "useCalendar", "const House", "map={tx.cab}", "map={tx.floor}")),
          "Watch: money world on screen (wall calendar, briefcase of cash, kitchen cabinets and floor)")
    check("no real coin's design" in HERO and not re.search(r"staticFile\('[^']*(cent|penny|lincoln|coin)", HERO, re.I),
          "Watch: a generic copper coin (procedural face: rim, dots, plain star; no real coin image)")
    check(HERO.count("each day's pile alone,<br />not a running total") == 1 and TL["note"] == [3.0, 6.0],
          "Watch: 'each day's pile alone, not a running total' stated once (3.0-6.0 s)")
    lines = [k[1] for k in KEYS] + FRAME["chips"]["items"] + ["DAY 30, STACKED: 816 km"] + [h[1].replace("\n", " ") for h in FRAME["header"]]
    worst = max(len(re.findall(r"\S+", s)) for s in lines)
    check(worst <= 6 and "DAY 30, STACKED: " in HERO, f"Watch: every on-screen number line <= 6 words (longest: {worst})")
    # ---- text test ----
    hd = [h[1].replace("\n", " ").replace("*", "") for h in FRAME["header"]]
    check(hd[0] == "$1 MILLION NOW, OR 1¢ DOUBLED?" and "1¢ DOUBLED" in hd[-1] and hd[-1].endswith("WINS!"),
          f"text test: bet names both offers '{hd[0]}' -> answer reuses them '{hd[-1]}'")
    check(all(len(h.split()) <= 6 and not re.search(r"→|≈|km|%", h) for h in hd), f"text test: headers <= 6 words, no arrows/units: {hd}")
    ch = FRAME["chips"]
    check(ch["items"] == ["$1,000,000", "1¢ DOUBLED"] and ch["in"] <= 0 and ch["hide"][0][0] >= 2.0 and ch["win"] == 1 and ch["win_at"] == EV["payoff"],
          "chips '$1,000,000' / '1¢ DOUBLED' from frame 0 for 2.5 s (commit), back for the win; '1¢ DOUBLED' lights at the payoff")
    check(ch["hide"][0][0] <= TL["note"][0] and TL["note"][1] <= ch["hide"][0][1] and ch["out"] <= EV["why"],
          "<= 3 text items: the small print shows only while the chips hide; the why line replaces the chips")
    # pacing
    ts = sorted(t for t, _ in SPEC["events"]) + [DUR]
    gap = max(b - a for a, b in zip(ts, ts[1:]))
    check(15 <= DUR <= 22 and gap <= 3.0, f"length {DUR} s (15-22); an event at least every {gap:.1f} s (<= 3)")
    if UPLOAD:
        for s_ in ("$5,242.88", "$671,088.64", "$1,342,177.28", "$5,368,709.12", "816 km", "1.52 mm", "19.05 mm", "running total", "US Mint"):
            check(s_ in UPLOAD, f"UPLOAD.md quotes {s_}")


def ending():
    pay = EV["payoff"]
    check(0.6 <= pay / DUR <= 0.8 and EV["why"] - pay >= 2.0, f"payoff at {pay} s ({pay / DUR:.0%}), held {EV['why'] - pay:.1f} s before the why line")
    import soundfile as sf
    x, sr = sf.read(HERE / "build/audio_b.wav")
    x = x.mean(1) if x.ndim > 1 else x
    db = lambda a, b: 20 * math.log10(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-12)
    peak = max(db(t, t + 0.5) for t in np.arange(0, DUR - 0.5, 0.25))
    check(abs(db(pay, pay + 0.5) - peak) < 1.5, f"the payoff is the loudest moment ({db(pay, pay + 0.5):.1f} vs peak {peak:.1f} dB)")
    body, last = db(2.0, 13.0), db(DUR - 1, DUR)
    check(last >= body - 8.0, f"the last second ({last:.1f} dB) still plays the stride vamp (build-up {body:.1f} dB): no fade-out")


def kit():
    cuts = json.loads((HERE / "cuts.json").read_text())
    check(cuts["cuts"] == [t for t, _ in SPEC["events"]], f"cuts.json = the spec's {len(cuts['cuts'])} beat events")
    check_onsets(HERE / "build/audio_a.wav", cuts["cuts"], roll=0.5)
    f = HERE / f"{NAME}.mp4"
    if not f.exists():
        f = HERE / "build/preview_480p.mp4"
        print(f"INFO no HD export yet; checking the draft {f.name}")
    check_format(f, hi=35.0)
    check_loudness(f, -14)
    # scenery meant to run off the frame, never text (the signature frame and the hero's two text lines sit inside the band,
    # checked on the peek and draft sheets): the right strip y 980-1200 holds the hedge, trees and house edge outside
    # (10-14 s) and the Earth's horizon in orbit (16.5 s on); the top/bottom bands hold only the table and the block's base
    # (7.25-8.75 s), the pull-out through the open wall (10.0-10.5 s) and the Earth's surface below the stack (16.25 s on)
    # (+ y 560-610: the side wall's edge sweeps the right strip as the camera pulls out at 10.0-10.25 s; no text is ever at x > 940)
    # (+ y 700-980: the kitchen window frame and tiles at the right edge as the camera rises over the block, 8.25-8.5 s)
    # (+ y 220-300 and 1200-1300, found on the HD export: the window frame's top edge at 8.5 s and the table/floor edge
    #  at 8.0 s run off the right edge, 72-73/255; the 480p draft's softer edges stayed under 70)
    check_safe(f, scenery=((220, 300), (560, 1300)), floor=((7.25, 8.75), (10.0, 10.5), (16.25, 20.0)))
    print("     loop: answer -> bet cut (the coin in orbit cuts to frame 0's coin on the table), REEL_CARD loop types")
    print("     frame 0 at feed size:", thumb(f, HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    maths()
    if "--maths" not in sys.argv:
        ending()
        kit()
    summary()
