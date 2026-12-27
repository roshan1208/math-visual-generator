"""Bake the tile-pile geometry (inches, pizza centred at the origin) -> build/pizza_geom.json.

cells[d]: every 1-inch grid cell that touches a d-inch disc: [i, j, area, poly] (poly = the cell clipped to the disc,
None when the cell is fully inside). Counting the areas in sweep order makes the counter land on round(pi r^2) honestly.
pile: the 226 cells of the two 12-inch pizzas poured onto the 18-inch, centre-out by cumulative area; dst[k] = the big
cell the k-th small cell lands on; filled = big cells covered; left = the big cells left over (the 28 sq in rim).
quarter: the cells of one quarter of a 12-inch (x, y > 0), and for each the leftover big cell it is regrouped from.
"""
import json
import math
from pathlib import Path

N_POLY = 720  # circle polygon resolution; cell areas agree with exact integration to ~1e-4 sq in


def circle(r):
    return [(r * math.cos(2 * math.pi * k / N_POLY), r * math.sin(2 * math.pi * k / N_POLY)) for k in range(N_POLY)]


def clip(poly, x0, y0, x1, y1):
    """Sutherland-Hodgman: a convex polygon clipped to an axis-aligned box."""
    def side(pts, inside, cut):
        out = []
        for a, b in zip(pts, pts[1:] + pts[:1]):
            ia, ib = inside(a), inside(b)
            if ia:
                out.append(a)
            if ia != ib:
                out.append(cut(a, b))
        return out
    lerp = lambda a, b, k: (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
    for inside, cut in (
        (lambda p: p[0] >= x0, lambda a, b: lerp(a, b, (x0 - a[0]) / (b[0] - a[0]))),
        (lambda p: p[0] <= x1, lambda a, b: lerp(a, b, (x1 - a[0]) / (b[0] - a[0]))),
        (lambda p: p[1] >= y0, lambda a, b: lerp(a, b, (y0 - a[1]) / (b[1] - a[1]))),
        (lambda p: p[1] <= y1, lambda a, b: lerp(a, b, (y1 - a[1]) / (b[1] - a[1]))),
    ):
        poly = side(poly, inside, cut)
        if not poly:
            return []
    return poly


def area(poly):
    return 0.5 * abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])))


def cells(d):
    r, C, out = d / 2, circle(d / 2), []
    n = math.ceil(r)
    for i in range(-n, n):
        for j in range(-n, n):
            corners = [(i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)]
            if all(x * x + y * y <= r * r for x, y in corners):
                out.append([i, j, 1.0, None])
                continue
            p = clip(C, i, j, i + 1, j + 1)
            a = area(p) if len(p) >= 3 else 0.0
            if a > 1e-4:
                out.append([i, j, round(a, 5), [[round(x, 4), round(y, 4)] for x, y in p[::max(1, len(p) // 24)]]])
    return out


def dist(c):
    return math.hypot(c[0] + 0.5, c[1] + 0.5)


def main():
    vd = Path(__file__).parent
    D = {d: cells(d) for d in (8, 10, 11, 12, 14, 16, 18)}
    for d, cs in D.items():
        tot = sum(c[2] for c in cs)
        assert abs(tot - math.pi * d * d / 4) < 0.01, (d, tot)
    # pile: small cells (pizza A then B, centre-out) poured onto the big cells centre-out by cumulative area
    small = sorted(range(len(D[12])), key=lambda k: dist(D[12][k]))
    big = sorted(range(len(D[18])), key=lambda k: (dist(D[18][k]), math.atan2(D[18][k][1] + .5, D[18][k][0] + .5)))
    cum_big, acc = [], 0.0
    for k in big:
        acc += D[18][k][2]
        cum_big.append(acc)
    dst, acc, j = [], 0.0, 0
    for src in (0, 1):
        for k in small:
            acc += D[12][k][2]
            while j < len(big) - 1 and cum_big[j] < acc - 1e-6:
                j += 1
            dst.append([src, k, big[j]])
    filled = big[:j + 1]
    left = big[j + 1:]
    left_area = sum(D[18][k][2] for k in left)
    # the big cell where the pour ends is part-covered: its uncovered share joins the leftover count
    spill = cum_big[j] - acc
    # quarter of a 12-inch: cells with i, j >= 0; each regrouped from a leftover cell (matched by angle order)
    q = sorted([k for k, c in enumerate(D[12]) if c[0] >= 0 and c[1] >= 0], key=lambda k: dist(D[12][k]))
    la = sorted(left, key=lambda k: math.atan2(D[18][k][1] + .5, D[18][k][0] + .5))
    quarter = [[k, la[int(n * len(la) / len(q))]] for n, k in enumerate(q)]
    out = {"cells": {str(d): cs for d, cs in D.items()},
           "pile": {"dst": dst, "filled": filled, "left": left, "left_area": round(left_area + spill, 3)},
           "quarter": quarter}
    (vd / "build").mkdir(exist_ok=True)
    (vd / "build" / "pizza_geom.json").write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    print({d: (len(cs), sum(1 for c in cs if c[3] is None), round(sum(c[2] for c in cs), 2)) for d, cs in D.items()})
    print(f"pile: {len(dst)} small cells -> {len(filled)} big cells, {len(left)} left over "
          f"({left_area + spill:.2f} sq in; quarter of a 12-inch = {math.pi * 9:.2f}); quarter cells {len(q)}")


if __name__ == "__main__":
    main()
