"""moving_sofa reel: Hammersley's sofa (exact, build/sofa_geom.json) as furniture pieces for the 3D hero, plus the honest
jam pose of the UNCUT shape (bite filled): the largest rotation at which it still fits the 1 m hallway.
Writes three/src/shots/data/moving_sofa_reel.json (same layout as moving_sofa.json; verify.py re-checks every number).
Sofa frame as sofa_geom.py: strip 0 <= y <= 1, flat side + bite on y = 0. Pose = p -> R(-a)(p - c) + d, hallway local
(inner corner at the origin, first arm x <= 1 with 0 <= y <= 1, second arm 0 <= x <= 1 with y <= 1)."""
import json, math, sys
from pathlib import Path
import numpy as np
from shapely import affinity
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from bake3d import BACK, BEV_BACK, BEV_BASE, BEV_CUSH, GAP, SPLIT, ring, soft  # noqa: E402
from shapely.geometry import LineString, MultiPolygon  # noqa: E402

OUT = HERE.parents[2] / "three" / "src" / "shots" / "data" / "moving_sofa_reel.json"
RB = 2 / math.pi
ARM = 8.0
HALL = unary_union([box(-ARM, 0, 1, 1), box(0, -ARM, 1, 1)])


def c_of(a):  # the inner corner in the sofa frame (Hammersley's motion)
    return np.array([RB * math.cos(2 * a), RB * math.sin(2 * a)])


def placed(poly, a, c, d=(0.0, 0.0)):
    p = affinity.rotate(affinity.translate(poly, -c[0], -c[1]), -a, origin=(0, 0), use_radians=True)
    return affinity.translate(p, d[0], d[1])


def fits(poly, a, c, d=(0, 0), tol=1e-6):
    return HALL.buffer(tol).contains(placed(poly, a, c, d))


def main():
    geo = json.loads((HERE.parent / "build" / "sofa_geom.json").read_text(encoding="utf-8"))
    H = geo["hammersley"]
    sofa = Polygon(H["poly"]).buffer(0)
    arc = sorted(H["corner_path"])                                   # the bite arc, left to right
    piece_full = Polygon(arc).buffer(0).intersection(box(-2, 0, 2, 1))
    uncut = unary_union([sofa, piece_full]).buffer(1e-9)
    # ---- honest jam of the uncut shape: largest a with ANY translation that fits (grid, then refine)
    def feasible(a, step=0.01):
        r = affinity.rotate(uncut, -a, origin=(0, 0), use_radians=True)
        best = None
        for tx in np.arange(-3.0, 1.2, step):
            for ty in np.arange(-3.0, 1.2, step):
                if HALL.buffer(2e-3).contains(affinity.translate(r, tx, ty)):
                    best = (tx, ty); break
            if best: break
        return best
    lo, hi = 0.0, math.pi / 2
    for _ in range(14):
        mid = (lo + hi) / 2
        if feasible(mid, 0.02): lo = mid
        else: hi = mid
    print("uncut: largest rotation that fits the hallway (any slide):", round(math.degrees(lo), 2), "deg")
    # ---- furniture of the bitten sofa
    P = np.array(H["poly"])
    bite = [(x, y) for x, y in arc]
    outer = [(x, y) for x, y in P if y > 0.015 and not (abs(x) < 0.75 and y < 0.72)]
    outer.sort(key=lambda q: math.atan2(q[1], q[0]))
    back = sofa.intersection(LineString(outer).buffer(BACK, cap_style=2))
    seat = sofa.difference(back.buffer(GAP / 2))
    cushions = [seat.intersection(box(a, -1, b, 2)) for a, b in ((-9, -SPLIT - GAP / 2), (-SPLIT + GAP / 2, SPLIT - GAP / 2), (SPLIT + GAP / 2, 9))]
    inner = sofa.buffer(-0.085).exterior
    legs = [inner.interpolate(k / 10, normalized=True) for k in range(10)]
    data = {
        "about": "baked by videos/moving_sofa/reel/bake.py: Hammersley sofa (exact)",
        "areas": {"bitten": sofa.area, "uncut": uncut.area, "piece": piece_full.area},
        "outline": ring(sofa), "piece_plan": ring(piece_full),
        "base": ring(soft(sofa.buffer(-0.03), BEV_BASE)), "piping": ring(sofa.buffer(-0.03)),
        "back": ring(soft(back, BEV_BACK, 0.015)),
        "cushions": [ring(soft(q, BEV_CUSH)) for q in cushions],
        "bite": [[round(x, 4), round(y, 4)] for x, y in bite],
        "piece": ring(soft(piece_full, 0.025, 0.01)),
        "legs": [[round(q.x, 4), round(q.y, 4)] for q in legs],
        "corner_path": [[round(x, 4), round(y, 4)] for x, y in H["corner_path"]],
        "uncut_max_turn_deg": math.degrees(lo),
        "bev": {"cushion": BEV_CUSH, "back": BEV_BACK, "base": BEV_BASE},
    }
    OUT.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    print("areas", data["areas"], "wrote", OUT)


if __name__ == "__main__":
    main()
