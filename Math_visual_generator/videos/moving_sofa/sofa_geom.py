"""Exact Hammersley sofa + numeric Gerver sofa (carved by optimised hallway poses) -> build/sofa_geom.json.

Sofa frame (Romik's convention): the sofa sits in the strip 0 <= y <= 1 (flat side on the inner wall y = 0).
Hallway L (local): horizontal arm x <= 1, 0 <= y <= 1; vertical arm 0 <= x <= 1, y <= 1; inner corner (0,0).
Pose k = c_k + R(a_k) L: the hallway rotated by a_k (CCW, 0..pi/2) and shifted so its inner corner is c_k.
The sofa carved by a pose set = strip ∩ all poses (largest piece). Gerver = the c_k that maximise that area
(Kallus-Romik). A finite pose set over-estimates a little, so the area lands just above 2.21953 and drops as N grows.
In the world frame the sofa at angle a is p -> R(-a)(p - c): the poses ARE the motion.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from shapely import affinity
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

GERVER = 2.21953166
R = 2 / math.pi
ARM = 8.0
L_LOCAL = Polygon([(-ARM, 0), (0, 0), (0, -ARM), (1, -ARM), (1, 1), (-ARM, 1)])
STRIP = box(-ARM, 0, ARM, 1)
OUT = Path(__file__).parent / "build" / "sofa_geom.json"


def pose(a, c):
    return affinity.translate(affinity.rotate(L_LOCAL, a, origin=(0, 0), use_radians=True), c[0], c[1])


def biggest(g):
    if g.is_empty:
        return g
    parts = list(getattr(g, "geoms", [g]))
    return max((p for p in parts if p.geom_type == "Polygon"), key=lambda p: p.area)


def carve(angles, cs):
    s = STRIP
    for a, c in zip(angles, cs):
        s = s.intersection(pose(a, c))
    return biggest(s)


def area_grad(x, angles):
    cs = x.reshape(-1, 2)
    s = carve(angles, cs)
    g = np.zeros_like(cs)
    if s.is_empty:
        return 0.0, g.ravel()
    pts = np.asarray(s.exterior.coords)
    rot = [np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]) for a in angles]
    for p0, p1 in zip(pts[:-1], pts[1:]):
        ln = float(np.hypot(*(p1 - p0)))
        if ln < 1e-12:
            continue
        m = (p0 + p1) / 2
        for k, (c, Rk) in enumerate(zip(cs, rot)):
            q = Rk.T @ (m - c)
            e = 1e-7
            if abs(q[1] - 1) < e:
                n = (0, 1)
            elif abs(q[0] - 1) < e:
                n = (1, 0)
            elif abs(q[1]) < e and q[0] <= e:
                n = (0, -1)
            elif abs(q[0]) < e and q[1] <= e:
                n = (-1, 0)
            else:
                continue
            g[k] += ln * (Rk @ np.array(n, float))
    return s.area, g.ravel()


def hammersley_c(a):
    # Thales: the inner corner sits on the circle with the two quarter-disc centres (+-r, 0) as diameter.
    return np.array([R * math.cos(2 * a), R * math.sin(2 * a)])


def hammersley_shape():
    left = Point(-R, 0).buffer(1, 256).intersection(box(-R - 1, 0, -R, 1))
    right = Point(R, 0).buffer(1, 256).intersection(box(R, 0, R + 1, 1))
    bite = Point(0, 0).buffer(R, 256)
    return unary_union([left, box(-R, 0, R, 1), right]).difference(bite)


def gerver(n, x0=None):
    angles = np.array([(k + 1) / (n + 1) * math.pi / 2 for k in range(n)])
    if x0 is None:
        x0 = np.concatenate([hammersley_c(a) for a in angles])
    res = minimize(lambda x: tuple(-v for v in area_grad(x, angles)), x0, jac=True, method="L-BFGS-B",
                   options={"maxiter": 3000, "maxfun": 6000, "ftol": 1e-13, "gtol": 1e-10})
    cs = res.x.reshape(-1, 2)
    return angles, cs, carve(angles, cs)


def interp_init(angles_new, angles_old, cs_old):
    a = np.concatenate([[0.0], angles_old, [math.pi / 2]])
    cx = np.concatenate([[hammersley_c(0)[0]], cs_old[:, 0], [hammersley_c(math.pi / 2)[0]]])
    cy = np.concatenate([[0.0], cs_old[:, 1], [0.0]])
    return np.column_stack([np.interp(angles_new, a, cx), np.interp(angles_new, a, cy)]).ravel()


def poly(p, tol=0.0):
    p = p.simplify(tol) if tol else p
    return [[round(x, 5), round(y, 5)] for x, y in p.exterior.coords[:-1]]


def main():
    ham = hammersley_shape()
    exact = math.pi / 2 + 2 / math.pi
    print(f"Hammersley polygon {ham.area:.5f} vs exact {exact:.5f}")
    assert abs(ham.area - exact) < 2e-4
    a60 = np.array([(k + 1) / 61 * math.pi / 2 for k in range(60)])
    ham_carved = carve(a60, np.array([hammersley_c(a) for a in a60]))
    print(f"Hammersley motion carves {ham_carved.area:.5f} (>= {exact:.5f}, 60 poses)")
    assert ham_carved.area >= exact - 2e-4

    results, prev = {}, None
    for n in (15, 30, 60, 120):
        x0 = None if prev is None else interp_init(np.array([(k + 1) / (n + 1) * math.pi / 2 for k in range(n)]), *prev)
        ang, cs, s = gerver(n, x0)
        results[n] = (ang, cs, s)
        prev = (ang, cs)
        print(f"Gerver N={n:3d}: {s.area:.5f}")
        sys.stdout.flush()
    areas = [results[n][2].area for n in (15, 30, 60, 120)]
    assert all(a >= GERVER - 1e-4 for a in areas), "a finite pose set must not under-shoot Gerver"
    assert all(b <= a + 1e-6 for a, b in zip(areas, areas[1:])), "must converge from above"
    # The excess shrinks like 1/N (it halves as N doubles), so Richardson's 2*A(120) - A(60) estimates N -> inf.
    extrap = 2 * areas[-1] - areas[-2]
    print(f"Richardson N->inf: {extrap:.5f} vs Gerver {GERVER:.5f}")
    assert abs(extrap - GERVER) < 5e-4, f"extrapolated area {extrap} is not Gerver's"

    ang60, cs60, s60 = results[60]
    s120 = results[120][2]
    data = {
        "frame": "sofa frame: strip 0<=y<=1, inner wall y=0; pose = inner corner c + hallway rotated CCW by a. "
                 "World sofa at angle a: p -> R(-a)(p - c).",
        "hammersley": {"area": exact, "r_bite": R, "poly": poly(ham, 0.002),
                       "corner_path": [[round(v, 5) for v in hammersley_c(a)] for a in np.linspace(0, math.pi / 2, 61)]},
        "gerver": {"area_exact": GERVER, "area_n60": round(s60.area, 5), "area_n120": round(s120.area, 5),
                   "poly": poly(s120, 0.0015), "poly_n60": poly(s60),
                   "poses": [{"a": round(float(a), 6), "c": [round(float(c[0]), 5), round(float(c[1]), 5)]}
                             for a, c in zip(ang60, cs60)],
                   "corner_path": [[round(float(c[0]), 5), round(float(c[1]), 5)] for c in results[120][1]]},
        "hallway_local": poly(L_LOCAL),
    }
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(data, indent=1))
    print(f"wrote {OUT} | Gerver(120) - exact = {s120.area - GERVER:+.5f}")


if __name__ == "__main__":
    main()
