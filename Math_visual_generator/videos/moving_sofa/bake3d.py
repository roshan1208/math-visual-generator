"""build/sofa_geom.json -> three/src/shots/data/moving_sofa.json: the furniture pieces of the 3D Gerver sofa.

Sofa frame as in sofa_geom.py (strip 0 <= y <= 1, flat side + bite on y = 0, the front). The upholstery is split
from the exact plan: a back band along the outer edge, three seat cushions (cut at x = +-SPLIT), a base under both.
Pieces are pre-shrunk by their bevel size, because three's ExtrudeGeometry bevel grows the outline back out.
Run after sofa_geom.py; writes a preview PNG next to the geometry.
"""
import json
import math
from pathlib import Path

import numpy as np
from shapely.geometry import LineString, MultiPolygon, Polygon, box

HERE = Path(__file__).parent
OUT = HERE.parents[1] / "three" / "src" / "shots" / "data" / "moving_sofa.json"
BACK, SPLIT, GAP = 0.17, 0.98, 0.018
BEV_CUSH, BEV_BACK, BEV_BASE = 0.04, 0.045, 0.015


def soft(g, bev, r=0.035):
    """Shrink by the bevel, rounding convex plan corners (radius r + bev once the bevel grows back)."""
    return g.buffer(-bev - r).buffer(r, quad_segs=6)


def ring(g, nd=4):
    if isinstance(g, MultiPolygon):
        g = max(g.geoms, key=lambda q: q.area)
    q = g.simplify(0.002)
    return [[round(x, nd), round(y, nd)] for x, y in list(q.exterior.coords)[:-1]]


def main():
    geo = json.loads((HERE / "build" / "sofa_geom.json").read_text(encoding="utf-8"))
    G = geo["gerver"]
    P = np.array(G["poly"])
    sofa = Polygon(P).buffer(0)

    # the outer edge: every outline point off the front (y > 0) that isn't in the bite, above the front corners
    bite = [(x, y) for x, y in P if abs(x) < 0.75 and 1e-4 < y < 0.72]
    bite.sort(key=lambda q: q[0])
    outer = [(x, y) for x, y in P if y > 0.015 and not (abs(x) < 0.75 and y < 0.72)]
    outer.sort(key=lambda q: math.atan2(q[1] - 0.0, q[0]))
    back = sofa.intersection(LineString(outer).buffer(BACK, cap_style=2))
    seat = sofa.difference(back.buffer(GAP / 2))
    cushions = [seat.intersection(box(a, -1, b, 2)) for a, b in ((-9, -SPLIT - GAP / 2), (-SPLIT + GAP / 2, SPLIT - GAP / 2),
                                                                  (SPLIT + GAP / 2, 9))]
    inner = sofa.buffer(-0.085).exterior
    legs = [inner.interpolate(k / 10, normalized=True) for k in range(10)]

    a = [0.0] + [q["a"] for q in G["poses"]] + [math.pi / 2]
    c0 = 2 * np.array(G["poses"][0]["c"]) - np.array(G["poses"][1]["c"])
    c = [[float(c0[0]), 0.0]] + [q["c"] for q in G["poses"]] + [[-float(c0[0]), 0.0]]
    data = {
        "about": "baked by videos/moving_sofa/bake3d.py from build/sofa_geom.json (Gerver N=120 plan; display 2.219)",
        "outline": ring(sofa),
        "base": ring(soft(sofa.buffer(-0.03), BEV_BASE)),
        "piping": ring(sofa.buffer(-0.03)),
        "back": ring(soft(back, BEV_BACK, 0.015)),
        "cushions": [ring(soft(q, BEV_CUSH)) for q in cushions],
        "bite": [[round(x, 4), round(y, 4)] for x, y in bite],
        "piece": ring(soft(Polygon(bite).buffer(0).intersection(box(-2, 0, 2, 1)), 0.025, 0.01)),
        "legs": [[round(q.x, 4), round(q.y, 4)] for q in legs],
        "poses": [[round(ai, 6), round(ci[0], 5), round(ci[1], 5)] for ai, ci in zip(a, c)],
        "corner_path": [[round(x, 4), round(y, 4)] for x, y in G["corner_path"]],
        "bev": {"cushion": BEV_CUSH, "back": BEV_BACK, "base": BEV_BASE},
    }
    OUT.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    print("wrote", OUT, {k: len(v) for k, v in data.items() if isinstance(v, list)}, [len(q) for q in data["cushions"]])

    from PIL import Image, ImageDraw
    im = Image.new("RGB", (900, 330), "white"); d = ImageDraw.Draw(im)
    f = lambda q: [(450 + 260 * x, 300 - 260 * y) for x, y in q]
    for q in data["cushions"]:
        d.polygon(f(q), fill=(190, 220, 110))
    for k, col in (("outline", "black"), ("base", "gray"), ("back", "brown")):
        d.polygon(f(data[k]), outline=col)
    d.line(f(data["bite"]), fill="cyan", width=3)
    for x, y in f(data["legs"]):
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill="black")
    im.save(HERE / "build" / "sofa3d_plan.png")

if __name__ == "__main__":
    main()
