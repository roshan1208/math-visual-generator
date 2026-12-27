"""Bake the pizza_size reel's fill (REELS_PLANS #56, v2) -> three/src/shots/data/pizza_size_reel.json + frame.json.

Geometry is the long video's (../build/pizza_geom.json, from ../pizza_geom.py): every 1-inch grid cell touching a disc,
clipped to it; the cell areas add up to pi r^2. v2 (2026-12-22, after the user found v1 busy): the 18-inch stays a real
pizza, dimmed where it is not yet filled. Pizza A's pieces leave row by row (nearest row first) and fly onto it, then
B's; each landing lights the 18-inch's cells centre-out by cumulative area, and the pieces vanish into the light (no
mosaic). The counter is 18-INCH FILLED = area landed / 254.47 (0 -> 44% -> 89%). The cells never lit are the ring that
glows gold at the payoff: 9 pi = 28.27 sq in, exactly a quarter of a 12-inch (36 pi / 4). The end opens a loop only
the full video closes (the user, 2026-12-22: a reel makes people curious about the full video): "But sometimes two win…"
   python bake.py
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
G = json.loads((HERE.parent / "build/pizza_geom.json").read_text(encoding="utf-8"))
SPEC = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))
EV = {k: t for t, k in SPEC["events"]}

# layout (inches; three X = x, Z = -y): the 18-inch in front, the two 12s side by side behind it
BIG = (0.0, 0.0)
SMALL = [(-6.4, 15.6), (6.4, 15.6)]
FLIGHT = 0.5
STEP = 0.125                                          # landings on the 16th-note grid (120 BPM)


def ctr(c):
    return (c[0] + 0.5, c[1] + 0.5)


def rel_poly(c):
    if c[3] is None:
        return None
    cx, cy = ctr(c)
    return [[round(x - cx, 4), round(y - cy, 4)] for x, y in c[3]]


def slots(n, t0, t1):
    k = round((t1 - t0) / STEP) + 1
    return [round(t0 + STEP * min(k - 1, int(i * k / n)), 4) for i in range(n)]


def main():
    c12, c18 = G["cells"]["12"], G["cells"]["18"]
    a12, a18 = math.pi * 36, math.pi * 81
    rows = sorted(range(len(c12)), key=lambda k: (c12[k][1], c12[k][0]))          # nearest row first, left to right
    order = [(0, k) for k in rows] + [(1, k) for k in rows]
    when = slots(len(rows), EV["pourA"] + 0.5, EV["pourB"]) + slots(len(rows), EV["pourB"] + 0.5, EV["payoff"])
    big = sorted(range(len(c18)), key=lambda k: (math.hypot(*ctr(c18[k])), math.atan2(ctr(c18[k])[1], ctr(c18[k])[0])))
    cum, acc = [], 0.0
    for k in big:
        acc += c18[k][2]
        cum.append(acc)
    lit, tiles, acc, j = {}, [], 0.0, 0
    for (src, k), tl in zip(order, when):
        c = c12[k]
        acc += c[2]
        while j < len(big) - 1 and cum[j] < acc - 1e-6:
            lit.setdefault(big[j], tl)
            j += 1
        if cum[j] <= acc + 1e-6:
            lit.setdefault(big[j], tl)
        b = c18[big[j]]
        tiles.append({"s": src, "i": c[0], "j": c[1], "a": round(c[2], 5), "poly": rel_poly(c), "bi": b[0], "bj": b[1], "t": tl})
    lit.setdefault(big[j], when[-1])                                              # the cell the pour ends in (part-covered)
    assert abs(acc - 2 * a12) < 0.01
    cells = [{"i": c[0], "j": c[1], "poly": rel_poly(c), "lit": lit.get(k)} for k, c in enumerate(c18)]
    left = [k for k in range(len(c18)) if k not in lit]
    left_area = a18 - acc                                                         # what the two small pizzas could not cover
    assert abs(left_area - 9 * math.pi) < 0.01, left_area

    keys, shown, landed = [], None, 0.0
    for tl in sorted(set(t["t"] for t in tiles)):
        landed += sum(t["a"] for t in tiles if t["t"] == tl)
        v = round(100 * landed / a18)
        if v != shown:
            keys.append([tl, v])
            shown = v

    q = sorted([k for k, c in enumerate(c12) if c[0] >= 0 and c[1] >= 0], key=lambda k: math.hypot(*ctr(c12[k])))
    quarter = [{"i": c12[k][0], "j": c12[k][1], "poly": rel_poly(c12[k]), "n": n} for n, k in enumerate(q)]
    assert abs(sum(c12[k][2] for k in q) - a12 / 4) < 0.01

    data = {"big": BIG, "small": SMALL, "flight": FLIGHT, "tiles": tiles, "cells": cells, "quarter": quarter,
            "counts": {"tiles": len(tiles), "left": len(left), "left_area": round(left_area, 4)}}
    (ROOT / "three/src/shots/data/pizza_size_reel.json").write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")

    frame = {
        "header": [[0.0, "Two 12-inch or\none 18-inch?"], [EV["payoff"], "One 18-inch\nis *more!*"],
                   [EV["twist"], "But sometimes\n*two* win…"]],
        "counter": {"label": "18-INCH FILLED", "unit": "%", "decimals": 0, "in": EV["cut"], "out": EV["twist"] - 0.2,
                    "keys": [[EV["cut"], 0], *keys]},
        "mark": True,
    }
    (HERE / "frame.json").write_text(json.dumps(frame, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    for it in SPEC["sound"]["bed"]:
        if it.get("id") == "taps":
            it["each"] = sorted(set(t["t"] for t in tiles))
    (HERE / "shots.json").write_text(json.dumps(SPEC, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{len(tiles)} pieces, lands A {when[0]}-{when[131]}, B {when[132]}-{when[-1]}; lit {len(lit)} cells, "
          f"left {len(left)} = {left_area:.3f} sq in (9 pi {9 * math.pi:.3f})")
    print(f"counter {len(keys)} steps: {keys[:3]} ... {keys[-3:]}; after A: {[k for k in keys if k[0] <= when[131]][-1]}")


if __name__ == "__main__":
    main()
