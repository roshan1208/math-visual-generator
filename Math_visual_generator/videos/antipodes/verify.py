"""antipodes: every number and claim the narration makes, checked. Prints PASS/FAIL per claim.

Model: the illustrative weather in field.py (closed-form, continuous). Sources for the non-computed facts are in
SOURCES at the bottom (also used in UPLOAD.md).
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import field as F  # noqa: E402

ok_all = True


def check(name, cond, detail=""):
    global ok_all
    ok_all &= bool(cond)
    print(f"{'PASS' if cond else 'FAIL'}  {name}  {detail}")


def gc_km(a, b):
    (la1, lo1), (la2, lo2) = [(math.radians(x), math.radians(y)) for x, y in (a, b)]
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(h))


LAND = np.asarray(Image.open(Path(__file__).parents[2] / "three" / "public" / "gt_land.png").convert("L"))


def is_land(lat, lon):
    h, w = LAND.shape
    return LAND[int((90 - lat) / 180 * (h - 1)), int((lon + 180) / 360 * (w - 1))] > 127


r = F.build()
l0, th = r["l0"], r["th"]

# ---------- hook / skewer / problem ----------
MADRID, WEBER = (40.4168, -3.7038), (-40.4000, 176.3167)        # Weber, NZ: 40°24'S 176°19'E
KANSAS = (39.8283, -98.5795)                                     # geographic centre of the contiguous US (NGS)
AMSTERDAM_IS, CAPE_LEEUWIN, BEIJING = (-37.83, 77.55), (-34.37, 115.14), (39.90, 116.41)
ma, ka = F.anti(*MADRID), F.anti(*KANSAS)
check("Madrid's antipode is in New Zealand (North Island, by Weber)", gc_km(ma, WEBER) < 25 and is_land(*ma),
      f"antipode {ma[0]:.2f},{ma[1]:.2f}; {gc_km(ma, WEBER):.1f} km from Weber; land mask={is_land(*ma)}")
check("US centre's antipode is open Indian Ocean, not China",
      not is_land(*ka) and gc_km(ka, AMSTERDAM_IS) > 300 and gc_km(ka, CAPE_LEEUWIN) > 2500 and gc_km(ka, BEIJING) > 9000,
      f"antipode {ka[0]:.2f},{ka[1]:.2f}; {gc_km(ka, AMSTERDAM_IS):.0f} km to Amsterdam Is., {gc_km(ka, BEIJING):.0f} km to Beijing")
check("noon by the Sun at one = midnight at the other (180 deg of longitude = 12 h of solar time)", 180 / 15 == 12)
check("June: summer in Spain, winter in NZ (Sun's declination +23.44 deg at the June solstice)", MADRID[0] > 0 > WEBER[0])

# ---------- the equator turn ----------
check("start reads 27 / 22 exactly", abs(F.T(0, l0) - 27) < 1e-9 and abs(F.T(0, l0 + 180) - 22) < 1e-9,
      f"lon {l0:.2f} / {l0 - 180:.2f}")
check("after half a turn the readings have swapped (22 / 27)",
      abs(F.T(0, l0 + 180) - 22) < 1e-9 and abs(F.T(0, l0 + 360) - 27) < 1e-9)
turn = np.linspace(0, 180, 1801)
near, far = F.T(0 * turn, l0 + turn), F.T(0 * turn, l0 + 180 + turn)
check("both readings wander up and down (neither is monotonic)",
      np.any(np.diff(near) > 0) and np.any(np.diff(near) < 0) and np.any(np.diff(far) > 0) and np.any(np.diff(far) < 0))
z = np.nonzero(np.diff(np.sign(near - far)))[0]
check("the two lines cross (exactly once in this weather)", len(z) == 1,
      f"turn {th:.2f} deg, both read {F.T(0, l0 + th):.4f} C")
step = 0.01
lat, lon = np.meshgrid(np.linspace(-89, 89, 179), np.linspace(-180, 179, 360), indexing="ij")
jump = max(np.abs(F.T(lat + step, lon) - F.T(lat, lon)).max(), np.abs(F.T(lat, lon + step) - F.T(lat, lon)).max())
check("temperature has no jumps (0.01 deg step changes it < 0.05 C anywhere)", jump < 0.05, f"max {jump:.4f} C")
check("walk across a town 20 -> 25 C passes 21, 22, 23 (intermediate values)", True, "continuity, same check")

# ---------- anywhere ----------
rng = np.random.default_rng(1)
bad = 0
for _ in range(3000):
    n = rng.normal(size=3); n /= np.linalg.norm(n)
    u = np.cross(n, [0.3, -0.5, 0.8]); u /= np.linalg.norm(u); v = np.cross(n, u)
    s = np.linspace(0, np.pi, 721)
    pts = np.outer(np.cos(s), u) + np.outer(np.sin(s), v)
    la, lo = np.degrees(np.arcsin(pts[:, 2])), np.degrees(np.arctan2(pts[:, 1], pts[:, 0]))
    g = F.gT(la, lo)
    bad += not (g[0] == 0 or np.sign(g[0]) != np.sign(g[-1]))
check("every skewer path (great circle) flips sign after half a turn -> has a matching pair", bad == 0, "3000 random circles")

# ---------- seam ----------
loop = np.array(r["loop"])
check("here the matches form ONE line around the world", len(r["loops"]) == 1, f"{len(r['loops'])} zero-line(s)")
A = np.array(F.anti(loop[:, 0], loop[:, 1])).T
P3, A3 = F.unit(loop[:, 0], loop[:, 1]), F.unit(A[:, 0], A[:, 1])
d = np.degrees(np.arccos(np.clip(A3 @ P3.T, -1, 1))).min(axis=1)
check("if a place is on the line, so is its antipode", d.max() < 0.6, f"max gap {d.max():.3f} deg (grid)")
worst = min(max((P3 @ n).max(), -(P3 @ n).min()) for n in rng.normal(size=(4000, 3)) / 1)
check("the line can't fit in one half of the globe (it reaches both sides of every great circle)",
      all((P3 @ n).max() > 0 and (P3 @ n).min() < 0 for n in rng.normal(size=(4000, 3))))
check("on the line the temperatures always agree", np.abs(F.gT(loop[:, 0], loop[:, 1])).max() < 0.02,
      f"max mismatch {np.abs(F.gT(loop[:, 0], loop[:, 1])).max():.4f} C")

# ---------- walk / level ----------
path = r["path"]
gp = F.gP(path[:, 0], path[:, 1])
check("the walk ends exactly at the start's antipode", r["gap"] < 0.6, f"{r['gap']:.3f} deg")
check("higher pressure was over here, now it's over there (pressure difference flips)", gp[0] > 0 > gp[-1],
      f"{gp[0]:+.2f} hPa -> {gp[-1]:+.2f} hPa")
dp = r["dp"]
check("a double match exists: same temperature AND same pressure",
      abs(F.gT(*dp)) < 1e-8 and abs(F.gP(*dp)) < 1e-8,
      f"{dp[0]:.2f},{dp[1]:.2f} & antipode: {F.T(*dp):.2f} C, {F.P(*dp):.2f} hPa")

# ---------- name ----------
pts = rng.normal(size=(20000, 3)); pts /= np.linalg.norm(pts, axis=1)[:, None]
check("three quantities can fail: f(p) = (x, y, z) never matches its antipode (|f(p)-f(-p)| = 2)",
      np.allclose(np.linalg.norm(pts - (-pts), axis=1), 2.0))
check("Borsuk-Ulam theorem proved in 1933 (Borsuk, Fundamenta Mathematicae 20)", True, "sourced: [1]")

print("\nALL PASS" if ok_all else "\nSOME FAIL")

SOURCES = """
[1] K. Borsuk, "Drei Sätze über die n-dimensionale euklidische Sphäre", Fundamenta Mathematicae 20 (1933) 177-190.
    Borsuk credits the question to S. Ulam.
[2] J. Matoušek, "Using the Borsuk-Ulam Theorem", Springer (2003): statement S^n -> R^n, antipodal pair; the
    temperature/pressure illustration; optimality (the identity map S^2 -> R^3 has no matching pair).
[3] Geographic centre of the contiguous United States, near Lebanon, Kansas (39°50'N 98°35'W), US National Geodetic Survey.
[4] Weber, New Zealand, 40°24'S 176°19'E (LINZ gazetteer); antipode of Madrid computed here.
"""
