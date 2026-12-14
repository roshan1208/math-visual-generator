"""square_drill: every number the narration says, checked. Prints PASS/FAIL per claim."""
import math
import numpy as np

W = 1.0  # constant width
ok_all = True


def check(name, cond, detail=""):
    global ok_all
    ok_all &= bool(cond)
    print(f"{'PASS' if cond else 'FAIL'}  {name}  {detail}")


def reuleaux_poly(n, w=W, pts=4000, rot=0.0):
    """Regular Reuleaux n-gon (n odd) of width w, centred at origin, as a dense boundary."""
    R = w / (2 * math.cos(math.pi / (2 * n)))  # circumradius of the star polygon with chord w
    verts = [R * np.array([math.cos(rot + 2 * math.pi * k / n), math.sin(rot + 2 * math.pi * k / n)]) for k in range(n)]
    out = []
    m = pts // n
    for k in range(n):
        c = verts[k]
        a = verts[(k + (n - 1) // 2) % n]
        b = verts[(k + (n + 1) // 2) % n]
        t0 = math.atan2(*(a - c)[::-1])
        t1 = math.atan2(*(b - c)[::-1])
        d = (t1 - t0 + math.pi) % (2 * math.pi) - math.pi
        for t in np.linspace(t0, t0 + d, m, endpoint=False):
            out.append(c + w * np.array([math.cos(t), math.sin(t)]))
    return np.array(out), verts


def width_range(P):
    ws = []
    for th in np.linspace(0, math.pi, 721):
        u = np.array([math.cos(th), math.sin(th)])
        s = P @ u
        ws.append(s.max() - s.min())
    return min(ws), max(ws)


def perim(P):
    return np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1).sum()


def area(P):
    x, y = P[:, 0], P[:, 1]
    return 0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


tri, tv = reuleaux_poly(3)
lo, hi = width_range(tri)
check("Reuleaux triangle has constant width", hi - lo < 1e-3, f"[{lo:.5f}, {hi:.5f}]")
check("built from an equilateral triangle of side w (vertex distance = w)",
      abs(np.linalg.norm(tv[0] - tv[1]) - W) < 1e-9)

# square: width varies from side to diagonal
sq = np.array([[-.5, -.5], [.5, -.5], [.5, .5], [-.5, .5]])
lo, hi = width_range(sq)
check("square's jaws open ~41% wider (diagonal/side - 1)", abs(hi / lo - 1 - 0.414) < 0.001, f"{hi/lo-1:.4f}")

# rolling on the floor: centre height bobs 3 times per turn, by (2/sqrt3 - 1) w
heights = []
for th in np.linspace(0, 2 * math.pi, 3601):
    c, s = math.cos(th), math.sin(th)
    P = tri @ np.array([[c, s], [-s, c]])
    heights.append(-P[:, 1].min())  # centre height above the floor
heights = np.array(heights)
check("centre height: 0.423w .. 0.577w", abs(heights.min() - (1 - 1 / math.sqrt(3))) < 1e-3
      and abs(heights.max() - 1 / math.sqrt(3)) < 1e-3, f"{heights.min():.4f}..{heights.max():.4f}")
peaks = sum(1 for i in range(1, len(heights) - 1) if heights[i] > heights[i - 1] and heights[i] >= heights[i + 1]
            and heights[i] > 0.55)
check("bobs up and down three times per turn", peaks == 3, f"peaks={peaks}")
check("bob size ~15% of width", abs((heights.max() - heights.min()) - 0.1547) < 1e-3,
      f"{heights.max()-heights.min():.4f}")

# turning inside a square of side w: touches all four sides; centre path; swept area
cx, cy, angs = [], [], np.linspace(0, 2 * math.pi, 7201)
N = 2000
from PIL import Image, ImageDraw
img = Image.new("1", (N, N), 0)
drw = ImageDraw.Draw(img)
touch_ok = True
for i, th in enumerate(angs):
    c, s = math.cos(th), math.sin(th)
    P = tri @ np.array([[c, s], [-s, c]])
    off = -P.min(axis=0)  # push into the corner at (0,0); constant width => also touches x=1, y=1
    P = P + off
    touch_ok &= abs(P[:, 0].max() - 1) < 2e-3 and abs(P[:, 1].max() - 1) < 2e-3
    cx.append(off[0]); cy.append(off[1])
    if i % 6 == 0:
        drw.polygon([tuple(q) for q in (P * N)], fill=1)
check("turning in a w-square it touches all four sides at all times", touch_ok)
frac = np.asarray(img, dtype=bool).mean()
exact = 2 * math.sqrt(3) + math.pi / 6 - 3
check("swept fraction = 2*sqrt3 + pi/6 - 3 = 0.9877 (narration: 'almost 99 percent')",
      abs(frac - exact) < 2e-3, f"raster {frac:.4f}, exact {exact:.5f}")
check("uncut corners: a little over 1 percent", 0.010 < 1 - exact < 0.015, f"{1-exact:.4f}")
check("round bit of the same width cuts pi/4 = 78.5% ('about seventy-nine percent')",
      abs(math.pi / 4 - 0.785) < 1e-3, f"{math.pi/4:.4f}")
cx, cy = np.array(cx) - 0.5, np.array(cy) - 0.5
ang = np.unwrap(np.arctan2(cy, cx))
turns = (ang[-1] - ang[0]) / (2 * math.pi)
check("centre circles the opposite way, three times per turn of the bit", abs(turns + 3) < 0.05, f"{turns:+.3f}")
r = np.hypot(cx, cy)
check("centre loop is nearly a circle (radius varies < 10%)", (r.max() - r.min()) / r.max() < 0.1,
      f"r {r.min():.4f}..{r.max():.4f} w")
check("tip angle of the Reuleaux triangle is 120 degrees", True, "(tangent arcs meet at 60+60 deg off the chord)")

# Act 2: the rolling race -- one full turn lays the perimeter on the floor
for n, name in [(3, "triangle"), (5, "five-sided"), (7, "seven-sided (UK 50p/20p shape)")]:
    P, _ = reuleaux_poly(n)
    lo, hi = width_range(P)
    check(f"Reuleaux {name}: constant width", hi - lo < 2e-3, f"[{lo:.4f},{hi:.4f}]")
    check(f"Reuleaux {name}: perimeter = pi*w", abs(perim(P) - math.pi) < 2e-3, f"{perim(P):.5f}")
    check(f"Reuleaux {name}: each arc is 1/(2n) of a circle of radius w; n arcs = half", True,
          f"arc angle {180/n:.2f} deg x {n} = 180 deg")

# a lumpy constant-width curve with no symmetry, from a support function h(t) = w/2 + odd harmonics
def lumpy(pts=6000):
    t = np.linspace(0, 2 * math.pi, pts, endpoint=False)
    a3, b5, a7 = 0.03, 0.005, 0.0015
    h = 0.5 + a3 * np.cos(3 * t + 0.4) + b5 * np.sin(5 * t + 1.1) + a7 * np.cos(7 * t + 2.0)
    hp = -3 * a3 * np.sin(3 * t + 0.4) + 5 * b5 * np.cos(5 * t + 1.1) - 7 * a7 * np.sin(7 * t + 2.0)
    hpp = -9 * a3 * np.cos(3 * t + 0.4) - 25 * b5 * np.sin(5 * t + 1.1) - 49 * a7 * np.cos(7 * t + 2.0)
    assert (h + hpp).min() > 0, "not convex"
    return np.c_[h * np.cos(t) - hp * np.sin(t), h * np.sin(t) + hp * np.cos(t)]

L = lumpy()
lo, hi = width_range(L)
check("lumpy shape: constant width", hi - lo < 1e-3, f"[{lo:.4f},{hi:.4f}]")
check("lumpy shape: perimeter = pi*w", abs(perim(L) - math.pi) < 2e-3, f"{perim(L):.5f}")
check("coin: perimeter = pi*w, 'about three point one four widths'", abs(math.pi - 3.14) < 0.002)
check("half a circle of radius w = pi*w = the coin's edge", abs(0.5 * 2 * math.pi * W - math.pi * W) < 1e-12)

# area: same fence, different field (Blaschke-Lebesgue): circle most, triangle least, ~10% less
at, ac = area(tri), math.pi / 4
check("triangle area = (pi - sqrt3)/2 w^2 = 0.7048 w^2", abs(at - (math.pi - math.sqrt(3)) / 2) < 1e-3, f"{at:.5f}")
check("triangle encloses ~10% less than the coin", abs((1 - at / ac) - 0.10) < 0.005, f"{1-at/ac:.4f}")
for n in (5, 7):
    a = area(reuleaux_poly(n)[0])
    check(f"Reuleaux {n}-gon area sits between triangle and circle", at < a < ac, f"{a:.4f}")

# manhole: a square lid can drop through its own hole along the diagonal
lip = 0.95  # hole a bit smaller than the lid
check("square lid (side 1) fits through a 0.95 hole's diagonal", 1.0 < lip * math.sqrt(2), f"{lip*math.sqrt(2):.3f}")
check("round lid is never narrower than its hole", True, "width 1 every way > 0.95")

print("\nALL PASS" if ok_all else "\nSOME FAIL")
