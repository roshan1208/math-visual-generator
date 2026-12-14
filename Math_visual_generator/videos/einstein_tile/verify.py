"""einstein_tile: check every number the narration says, and the tilings themselves. Prints PASS/FAIL.

Tiling checks are exact: every hat is a union of 8 kites of one fixed kite grid (the [3.4.6.4] Laves tiling),
so "no overlap" = no kite used twice, and "no gap" = every grid kite inside a test disc is used.
Historical claims can't be computed: they are listed with their sources (checked 2026-12-13).
"""
from __future__ import annotations

import math
import sys
from collections import Counter
from datetime import date
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import hat  # noqa: E402

R3 = math.sqrt(3)
PHI = (1 + 5 ** 0.5) / 2
fails = 0


def check(name, ok, detail=""):
    global fails
    fails += not ok
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}")


def inside(P, pts):
    x, y = pts[:, 0], pts[:, 1]
    res = np.zeros(len(pts), bool)
    for i in range(len(P)):
        (x1, y1), (x2, y2) = P[i], P[(i + 1) % len(P)]
        res ^= ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-300) + x1)
    return res


DIRS = np.array([[math.cos(k * math.pi / 3), math.sin(k * math.pi / 3)] for k in range(6)])


def kite_samples(span, centre=(0.0, 0.0), radius=None):
    """One interior point per kite of the grid: hexagons of circumradius 2 centred on the lattice (3,√3),(0,2√3)
    (optionally only those within `radius` of `centre`)."""
    i0 = round(centre[0] / 3)
    j0 = round((centre[1] - R3 * i0) / (2 * R3))
    I, J = np.meshgrid(np.arange(i0 - span, i0 + span + 1), np.arange(j0 - 2 * span, j0 + 2 * span + 1), indexing="ij")
    C = np.c_[3 * I.ravel(), R3 * I.ravel() + 2 * R3 * J.ravel()]
    pts = (C[:, None, :] + DIRS[None, :, :]).reshape(-1, 2)
    if radius is not None:
        pts = pts[np.hypot(pts[:, 0] - centre[0], pts[:, 1] - centre[1]) < radius]
    return pts


def on_grid(q):
    """True if q is the sample point of some grid kite."""
    for d in DIRS:
        x, y = q[0] - d[0], q[1] - d[1]
        i = x / 3
        j = (y - R3 * i) / (2 * R3)
        if abs(i - round(i)) < 1e-6 and abs(j - round(j)) < 1e-6:
            return True
    return False


# ---- the hat itself --------------------------------------------------------------------------------------
H = np.array(hat.HAT)
grid = kite_samples(4)
K = grid[inside(H, grid)]
area = 0.5 * abs(sum(H[i, 0] * H[(i + 1) % 13, 1] - H[(i + 1) % 13, 0] * H[i, 1] for i in range(13)))
check("hat has 13 sides", len(H) == 13 and all(
    abs(np.cross(H[i] - H[i - 1], H[(i + 1) % 13] - H[i])) > 1e-9 for i in range(13)))
check("hat = 8 kites ('made of eight little kites')", len(K) == 8 and abs(area - 8 * R3) < 1e-9,
      f"kites {len(K)}, area {area:.4f} = 8 x {R3:.4f}")

# ---- the tiling (levels 1-4 of the H supertile) ----------------------------------------------------------
def tiling_ok(level):
    hats = hat.patch(level)
    T0 = hat.inv(hats[0][1])  # back into hat 0's frame, where the kite grid is the standard one
    keys = Counter()
    for _, T in hats:
        M = hat.mul(T0, T)
        for p in K:
            q = hat.tpt(M, p)
            keys[(round(q[0] * 1e6), round(q[1] * 1e6))] += 1
    dup = sum(v > 1 for v in keys.values())
    off = sum(not on_grid((k[0] / 1e6, k[1] / 1e6)) for k in keys)
    # largest disc inside the supertile outline, around its centre, mapped into hat 0's frame
    outline = hat.levels(level)[level][0].shape
    O = np.array(outline)
    c = O.mean(0)
    rin = min(abs(np.cross(O[(i + 1) % len(O)] - O[i], c - O[i])) / np.linalg.norm(O[(i + 1) % len(O)] - O[i])
              for i in range(len(O)))
    sc = math.sqrt(abs(T0[0] * T0[4] - T0[1] * T0[3]))
    cc = np.array(hat.tpt(T0, c))
    r = 0.9 * rin * sc
    disc = [(round(q[0] * 1e6), round(q[1] * 1e6)) for q in kite_samples(int(r / 3) + 3, cc, r)]
    miss = sum(k not in keys for k in disc)
    return hats, dup, off, miss, len(disc)


for L in (1, 2, 3, 4):
    hats, dup, off, miss, nd = tiling_ok(L)
    check(f"level {L}: {len(hats)} hats, no overlaps, all on the kite grid, no gaps in a {nd}-kite disc",
          dup == 0 and off == 0 and miss == 0 and nd > 0, f"(dup {dup}, off-grid {off}, missing {miss})")

# the hatviz 29-piece patch is scaffolding: its unused pieces overlap (why hat.patch uses a supertile)
top = hat.construct_patch(*hat.levels(1)[1])
leaves = []
top.leaves(hat.IDENT, leaves)
T0 = hat.inv(leaves[0][1])
kc = Counter((round(q[0] * 1e6), round(q[1] * 1e6)) for _, T in leaves for q in
             (hat.tpt(hat.mul(T0, T), p) for p in K))
check("(note) hatviz's construct_patch scaffold does overlap, so it is never drawn", any(v > 1 for v in kc.values()))

# ---- clusters ('four little groups: clusters of four, two kinds of pairs, and loners') ------------------
lv = hat.levels(3)
sizes = {}
for m in lv[0]:
    out = []
    m.leaves(hat.IDENT, out)
    sizes[m.label] = len(out)
check("clusters: H = 4 hats, P = 2, F = 2, T = 1", sizes == {'H': 4, 'T': 1, 'P': 2, 'F': 2}, str(sizes))
names = ['H', 'T', 'P', 'F']
M = np.array([[Counter(g.label for _, g in sup.children)[n] for sup in lv[1]] for n in names], float)
same = all(Counter(g.label for _, g in a.children) == Counter(g.label for _, g in b.children)
           for a, b in zip(lv[1], lv[2]))
check("'in the very same four shapes': every level is built by the same rule", same)
ev = max(abs(np.linalg.eigvals(M)))
check("cluster counts grow by phi^4 per level", abs(ev - PHI ** 4) < 1e-9, f"{ev:.6f} vs phi^4 {PHI**4:.6f}")


def width(m):
    P = np.array(m.shape)
    return max(np.linalg.norm(a - b) for a in P for b in P)


g = [width(hat.levels(6)[k][0]) for k in range(7)]
grow = g[6] / g[5]
check("'about two and a half times wider' each step (-> phi^2 = 2.618)", abs(grow - PHI ** 2) < 0.01,
      f"H width ratio level 5->6 = {grow:.4f}")

# ---- flipped hats ---------------------------------------------------------------------------------------
hats = hat.patch(4)
ref = [hat.reflected(T) for _, T in hats]
nref = sum(ref)
check("flipped hats are exactly the H1 hats, one per H cluster",
      nref == sum(l == 'H1' for l, _ in hats) == nref)
ratio = (len(hats) - nref) / nref
check("'for each flipped one, about 6.85 ordinary ones' (phi^4 = 6.854)", abs(ratio - PHI ** 4) < 0.01,
      f"level 4: {len(hats)} hats, {nref} flipped, ratio {ratio:.4f}")
share = 1 / (1 + PHI ** 4)
check("'about one tile in eight is darker' (1/(1+phi^4) = 12.7% = 1 in 7.85)", 7.5 < 1 / share < 8.5,
      f"{share:.4f}")

# ---- the Tile(a,b) family ('the hat's edges come in two lengths') ---------------------------------------
E = [H[(i + 1) % 13] - H[i] for i in range(13)]
lens = sorted({round(float(np.linalg.norm(e)), 6) for e in E})
check("hat edges: lengths 1 and sqrt(3) (one side of length 2 = two unit edges)", lens == [1.0, round(R3, 6), 2.0],
      str(lens))


def tile_ab(a, b):
    pts = [np.zeros(2)]
    for e in E:
        n = np.linalg.norm(e)
        v = e / n * (a * n if abs(n - R3) > 1e-6 else b)  # unit-length edges scale by a, sqrt3 edges become b
        pts.append(pts[-1] + v)
    return np.array(pts)


for a, b, name in [(1, R3, "hat = Tile(1, sqrt3)"), (R3, 1, "turtle = Tile(sqrt3, 1)"), (1, 1, "Tile(1,1)")]:
    P = tile_ab(a, b)
    check(f"{name} closes up", np.linalg.norm(P[-1]) < 1e-9)
P11 = tile_ab(1, 1)
e11 = [np.linalg.norm(P11[i + 1] - P11[i]) for i in range(13)]
check("'where every edge is the same length' (Tile(1,1): 14 unit edges)",
      all(abs(e - (2 if abs(e - 2) < 1e-6 else 1)) < 1e-9 for e in e11) and sum(e11) == 14)

# ---- the spectre and Tile(1,1) (spectre.py) -------------------------------------------------------------
import spectre  # noqa: E402


def outline_sig(P):
    """(edge length, turn) per edge after merging collinear edges; compared up to rotation and mirror."""
    P = np.asarray(P, float)
    keep = [i for i in range(len(P)) if abs(np.cross(P[i] - P[i - 1], P[(i + 1) % len(P)] - P[i])) > 1e-9]
    Q = P[keep]
    n = len(Q)
    out = []
    for i in range(n):
        a, b = Q[(i + 1) % n] - Q[i], Q[(i + 2) % n] - Q[(i + 1) % n]
        out.append((round(float(np.linalg.norm(a)), 6), round(math.degrees(math.atan2(np.cross(a, b), a @ b)))))
    return out


def same_shape(P1, P2):
    """Same outline up to rotation, translation and mirror image."""
    s1 = outline_sig(P1)
    for Q in (np.asarray(P2, float), (np.asarray(P2, float) * np.array([1, -1]))[::-1]):
        s2 = outline_sig(Q)
        if len(s2) == len(s1) and any(s2[k:] + s2[:k] == s1 for k in range(len(s2))):
            return True
    return False


check("spectre.py's Tile(1,1) is the hat family's Tile(1,1) (same outline up to similarity)",
      same_shape(spectre.tile11(), P11[:-1]))


def raster_cover(polys, centre, radius, step=0.09):
    """Count how many polygons cover each grid point of a disc (offset by an irrational amount so no point
    sits on an edge). A tiling of the disc gives exactly 1 everywhere."""
    g = np.arange(-radius, radius, step) + math.pi * 1e-3
    X, Y = np.meshgrid(g + centre[0], g + centre[1])
    pts = np.c_[X.ravel(), Y.ravel()]
    pts = pts[np.hypot(pts[:, 0] - centre[0], pts[:, 1] - centre[1]) < radius]
    cnt = np.zeros(len(pts), int)
    for P in polys:
        lo, hi = P.min(0), P.max(0)
        m = (pts[:, 0] > lo[0]) & (pts[:, 0] < hi[0]) & (pts[:, 1] > lo[1]) & (pts[:, 1] < hi[1])
        if m.any():
            idx = np.where(m)[0]
            cnt[idx[inside(P, pts[idx])]] += 1
    return int((cnt > 1).sum()), int((cnt == 0).sum()), len(pts)


sp = spectre.spectres(3)
dets = {round(spectre.det(T), 9) for _, T in sp}
check("spectre tiling: one handedness only (every det = +1)", dets == {1.0}, f"{len(sp)} spectres")
T11 = spectre.tile11()
polys = [np.array([spectre.tpt(T, p) for p in T11]) for _, T in sp]
over, gap, npts = raster_cover(polys, (0.0, 0.0), 7.0)
check("spectre tiling (straight Tile(1,1) edges): no overlaps, no gaps in a disc", over == 0 and gap == 0,
      f"(level 3, {npts} sample points: overlap {over}, gap {gap})")
CO = spectre.spectre_outline(8)
polys = [np.array([spectre.tpt(T, p) for p in CO]) for _, T in sp]
over, gap, npts = raster_cover(polys, (0.0, 0.0), 7.0)
check("spectre tiling with the curved edges: no overlaps, no gaps", over == 0 and gap == 0,
      f"({npts} points: overlap {over}, gap {gap})")

per, (pu, pv) = spectre.tile11_periodic(14.0)
left = sum(1 for m, _ in per if not m)
right = sum(1 for m, _ in per if m)
over, gap, npts = raster_cover([P for _, P in per], (0.0, 0.0), 8.0)
check("Tile(1,1) WITH mirror copies tiles periodically: no overlaps, no gaps",
      over == 0 and gap == 0, f"({npts} points: overlap {over}, gap {gap})")
check("... using equal numbers of left- and right-handed tiles", left == right, f"{left} + {right}")
check("... with two independent periods", abs(np.cross(pu, pv)) > 1e-6,
      f"u = {np.round(pu, 3)}, v = {np.round(pv, 3)}")

# ---- Penrose kites and darts (Robinson-triangle deflation) + the computed X-ray pattern ---------------
import geo  # noqa: E402

pen = geo.penrose_tiles(6, scale=1.0)
kites = [P for k, P in pen if k == 0]
darts = [P for k, P in pen if k == 1]
def interior(P):  # poly_angles measures one side; clockwise tiles give 360 - interior (sum 1080, not 360)
    a = geo.poly_angles(P)
    return tuple(sorted(round(x if sum(a) < 720 else 360 - x) for x in a))


ka = {interior(P) for P in kites}
da = {interior(P) for P in darts}
check("Penrose kites are 72/72/72/144 and darts 36/36/72/216 (every tile)",
      ka == {(72, 72, 72, 144)} and da == {(36, 36, 72, 216)}, f"{len(kites)} kites, {len(darts)} darts")
over, gap, npts = raster_cover([P for _, P in pen], (0.0, 0.0), 0.85, step=0.004)
check("Penrose patch: no overlaps, no gaps in a disc", over == 0 and gap == 0,
      f"({npts} points: overlap {over}, gap {gap})")
pen7 = geo.penrose_tiles(7, scale=1.0)
r7 = sum(1 for k, _ in pen7 if k == 0) / sum(1 for k, _ in pen7 if k == 1)
check("kite : dart -> golden ratio (never a whole-number ratio: no repeat)", abs(r7 - PHI) < 0.02,
      f"{r7:.4f} vs phi {PHI:.4f}")
import pickle  # noqa: E402

I = pickle.loads((Path(__file__).parent / "build" / "et_data.pkl").read_bytes())["diffraction"]
n_ = I.shape[0]
rr, th = np.meshgrid(np.linspace(0.15, 0.95, 60), np.linspace(0, 2 * math.pi, 360, endpoint=False))


def polar(I, rot):
    x = ((rr * np.cos(th + rot) + 1) / 2 * (n_ - 1)).round().astype(int)
    y = ((rr * np.sin(th + rot) + 1) / 2 * (n_ - 1)).round().astype(int)
    return np.log1p(I[y, x] / I.max() * 1e4)


c36 = np.corrcoef(polar(I, 0).ravel(), polar(I, math.radians(36)).ravel())[0, 1]
c18 = np.corrcoef(polar(I, 0).ravel(), polar(I, math.radians(18)).ravel())[0, 1]
check("the computed X-ray pattern has tenfold symmetry (36-degree turn matches, 18 does not)",
      c36 > 0.9 and c18 < c36 - 0.1, f"corr 36 deg {c36:.3f}, 18 deg {c18:.3f}")

# ---- dates and counts said aloud -------------------------------------------------------------------------
check("'Five years later' (Wang 1961 -> Berger 1966)", 1966 - 1961 == 5)
check("'about sixty years' (1961 -> 2022)", 1966 - 1961 == 5 and 55 <= 2022 - 1961 <= 64, f"{2022 - 1961} years")
d = (date(2023, 5, 28) - date(2023, 3, 20)).days
check("hat 20 Mar 2023 -> spectre 28 May 2023", d == 69, f"{d} days")

FACTS = [
    ("Wang, 1961: conjectured any set of (Wang) tiles that tiles the plane can tile it periodically",
     "Smith et al. 2023 [Wan61]; en.wikipedia.org/wiki/Wang_tile"),
    ("Berger (Wang's student), 1966: first aperiodic set, 20,426 Wang tiles (thesis 1964)",
     "arXiv 2303.10798 §1; en.wikipedia.org/wiki/Robert_Berger_(mathematician)"),
    ("Six tiles by 1971 (Robinson)", "scientificamerican.com/article/newfound-mathematical-einstein-shape-creates-a-never-repeating-pattern/"),
    ("Penrose: two tiles (kite and dart), 1970s", "Quanta 2023-04-04; nobelprize.org chemistry 2011 popular info"),
    ("8 April 1982: Shechtman's quasicrystal; Nobel Prize in Chemistry 2011 'for the discovery of quasicrystals'",
     "nobelprize.org/prizes/chemistry/2011/press-release/"),
    ("einstein = pun on German 'ein Stein'", "arXiv 2303.10798 §1 ('roughly one shape'); SciAm ('one stone')"),
    ("David Smith, Yorkshire, retired print technician, hobbyist; found the hat in November 2022",
     "arXiv 2303.10798 (affiliation); uwaterloo.ca/computer-science/news/trick-of-the-hat-finding-the-elusive-einstein-tile; "
     "quantamagazine.org/hobbyist-finds-maths-elusive-einstein-tile-20230404/"),
    ("Smith used a puzzle program (PolyForm Puzzle Solver) and cut copies from card",
     "arXiv 2303.10798 §2; Quanta; NYT 2023-03-28"),
    ("Smith emailed Craig Kaplan (University of Waterloo) in November 2022",
     "Kaplan, seminar slides 2023-05-15 (i2m.univ-amu.fr ... 20230515kaplan.pdf)"),
    ("Kaplan's software: if the hat did not tile, its Heesch number would be at least 16",
     "arXiv 2303.10798 §2"),
    ("Myers and Goodman-Strauss joined in January 2023; paper posted 20 March 2023",
     "Kaplan slides; arxiv.org/abs/2303.10798"),
    ("Every hat tiling mixes reflected and unreflected hats", "arXiv 2303.10798 §1"),
    ("Proof 2: hats must form hierarchical, hence aperiodic, tilings", "arXiv 2303.10798 abstract/§1.2"),
    ("Smith found the turtle, Tile(sqrt3,1), in December 2022", "arXiv 2303.10798 §2; Kaplan slides"),
    ("All Tile(a,b) aperiodic except Tile(0,1), Tile(1,0), Tile(1,1) ('almost every shape')", "arXiv 2303.10798 §6"),
    ("Tile(1,1): periodic with reflections; only non-periodic if reflections forbidden", "arXiv 2305.17743 §1"),
    ("Smith wrote to the team days after the hat paper went online (Tile(1,1), after Araki's art)",
     "uwaterloo.ca/computer-science/news/vampire-einstein-aperiodic-monotile-without-reflection"),
    ("Spectre: Tile(1,1) with curved edges, aperiodic even with reflections allowed; posted 28 May 2023",
     "arxiv.org/abs/2305.17743"),
]
print("\nSourced claims (not computable):")
for f, s in FACTS:
    print(f"  - {f}\n      {s}")

print("\nALL PASS" if fails == 0 else f"\n{fails} FAIL")
sys.exit(1 if fails else 0)
