"""Check every number and claim the line_universe narration makes. Prints PASS/FAIL per line."""
import math
from fractions import Fraction as F

ok = True


def check(name, cond, detail=""):
    global ok
    ok &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name + (f"   [{detail}]" if detail else ""))


# --- hook: the observable universe vs one centimetre -------------------------------------------
# Observable universe: comoving diameter about 93 billion light-years (radius ~46.5 Gly; Planck 2018 cosmology).
LY = 9.4607e15                      # m
diam_m = 93e9 * LY
ratio = diam_m / 0.01                # how many centimetres across
check("universe is ~8.8e26 m across", 8.5e26 < diam_m < 9.0e26, f"{diam_m:.3e} m")
check("count of centimetres across it is a 29-digit number", len(str(int(ratio))) == 29, f"{ratio:.3e}")

# --- shadow pairing: short stick -> long stick (central projection), bijective ------------------
# lamp at (0, h); short stick y = 1 for x in [0, 1]; long stick y = 0. Ray through (x,1) hits y=0 at x*h/(h-1).
def shadow(x, h, L):  # choose h so the short stick [0,1] maps exactly onto [0, L]
    return x * h / (h - 1)
L = 1000.0
h = L / (L - 1)                      # x*h/(h-1) = L at x=1  =>  h/(h-1) = L
pts = [i / 997 for i in range(998)]
imgs = [shadow(x, h, L) for x in pts]
check("shadow map is order-preserving (one point -> one shadow)", all(a < b for a, b in zip(imgs, imgs[1:])))
check("shadow of the stick's far end is the long stick's far end", abs(imgs[-1] - L) < 1e-9)
check("inverse exists: every shadow point comes from x = s/L", all(abs(s / L - x) < 1e-12 for s, x in zip(imgs, pts)))

# --- bowl: lower semicircle centred at the lamp (0,1), radius 1 -> the line y = 0 -----------------
# a point at angle th from straight down projects to x = tan(th): (-90°, 90°) -> all reals, rim tips -> nowhere.
ths = [math.radians(a) for a in (-89.999, -60, 0, 60, 89.999)]
xs = [math.tan(t) for t in ths]
check("bowl shadows run off toward infinity near the rim", xs[0] < -5e4 and xs[-1] > 5e4, f"{xs[0]:.0f}, {xs[-1]:.0f}")
check("bowl map is one-to-one and onto the line (tan is a bijection (-90,90)->R)",
      all(a < b for a, b in zip(xs, xs[1:])) and abs(math.atan(1e9) - math.pi / 2) < 1e-8)
# the two rim tips have no shadow: hotel trick absorbs them. [0,1] -> (0,1): 0->1/2, 1->1/3, 1/n->1/(n+2), else fixed.
def absorb(x):
    if x == 0: return F(1, 2)
    if x == 1: return F(1, 3)
    if x.numerator == 1: return F(1, x.denominator + 2)
    return x
sample = [F(0), F(1)] + [F(1, n) for n in range(2, 40)] + [F(2, 7), F(3, 5)]
img = [absorb(x) for x in sample]
check("hotel trick: closed cm -> open cm is one-to-one on a sample", len(set(img)) == len(img) and all(0 < y < 1 for y in img))

# --- zipper: interleave digits of (across, up) -----------------------------------------------------
across, up = "2514", "7396"
z = "".join(a + b for a, b in zip(across, up))
check("zip(0.2514..., 0.7396...) = 0.27531946...", z == "27531946", "0." + z)
check("narrated pairs: 'two, seven. five, three' -> 0.2753", z[:4] == "2753")
check("unzip: odd places give across, even places give up", z[0::2] == across and z[1::2] == up)
# 3-D: three digits at a time
a3, b3, c3 = "251", "739", "468"
z3 = "".join(x + y + w for x, y, w in zip(a3, b3, c3))
check("space: zip three at a time and unzip back", z3[0::3] == a3 and z3[1::3] == b3 and z3[2::3] == c3, "0." + z3)

# --- the snag: two spellings, 0.4999... = 0.5 ---------------------------------------------------
check("0.4999... = 0.5 exactly (geometric series)", F(4, 10) + F(9, 100) / (1 - F(1, 10)) == F(1, 2))

# --- the tear: neighbours 0.49990000 and 0.50010000 land far apart --------------------------------
def unzip(s):
    return float("0." + s[0::2]), float("0." + s[1::2])
p, q = "49990000", "50010000"
pa, pb = unzip(p), unzip(q)
gap_line = abs(float("0." + q) - float("0." + p))
gap_sq = math.dist(pa, pb)
check("neighbours 0.4999 and 0.5001 are 0.0002 apart on the line", abs(gap_line - 0.0002) < 1e-12)
check("...but unzip far apart in the square (up: 0.99 vs 0.01)", pa[1] == 0.99 and pb[1] == 0.01 and gap_sq > 0.98,
      f"{pa} -> {pb}, distance {gap_sq:.3f}")

# --- Hilbert curve, step n: 4^n cells, path through cell centres ---------------------------------
def hilbert(n):
    """Classic d2xy: index -> cell (x, y) on a 2^n grid."""
    N = 1 << n; out = []
    for d in range(N * N):
        x = y = 0; t = d; s = 1
        while s < N:
            rx = 1 & (t // 2); ry = 1 & (t ^ rx)
            if ry == 0:
                if rx == 1: x, y = s - 1 - x, s - 1 - y
                x, y = y, x
            x += s * rx; y += s * ry; t //= 4; s *= 2
        out.append((x, y))
    return out
for n in (1, 2, 3, 5):
    c = hilbert(n)
    unit = all(abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1 for a, b in zip(c, c[1:]))
    check(f"step {n}: {4**n} cells, each visited once, unbroken unit steps", len(set(c)) == 4 ** n and unit)
c1 = hilbert(1)
check("step 1 is a horseshoe: up, across, down", c1 == [(0, 0), (0, 1), (1, 1), (1, 0)], str(c1))
lens = [(4 ** n - 1) / 2 ** n for n in range(1, 8)]
check("path length roughly doubles each step (after the first)", all(1.95 < b / a < 2.15 for a, b in zip(lens[1:], lens[2:])),
      ", ".join(f"{v:.2f}" for v in lens))
n = 20
length_cm = (4 ** n - 1) / 2 ** n
check("20 steps on a 1 cm square: path about 10 km", 10.0e5 < length_cm < 10.6e5, f"{length_cm / 1e5:.2f} km")
far_mm = (1 / 2 ** n) * math.sqrt(2) / 2 * 10   # half a cell diagonal, in mm
check("no spot farther than a few millionths of a millimetre", 1e-6 < far_mm < 1e-5, f"{far_mm * 1e6:.1f} millionths of a mm")

# --- the limit curve hits every point; it must repeat some (Netto 1879) ---------------------------
# Hilbert's limit map: t's base-4 digits pick nested quarter-cells. Check: (1/2, 1/2) is hit by more than one t.
def hilbert_point(digits):
    """Limit point for t = 0.d1 d2 d3 ... (base 4), digits given as a list, via nested step-n cells."""
    n = len(digits); N = 1 << n
    d = 0
    for k in digits: d = d * 4 + k
    x, y = hilbert(n)[d]
    return ((x + 0.5) / N, (y + 0.5) / N)
# t = 1/4 = 0.1000.. and t = 0.0333..: two spellings of one t, same point (sanity on continuity)
pa = hilbert_point([1] + [0] * 7); pb = hilbert_point([0] + [3] * 7)
check("t = 0.1000... and 0.0333... (base 4) land on the same point", math.dist(pa, pb) < 2 ** -6, f"{pa} vs {pb}")
# a point visited twice: the first quarter of time [0,1/4] fills the whole closed bottom-left quarter-square and the
# last quarter [3/4,1] the whole bottom-right one (checked at every step n); both contain the shared edge x = 1/2,
# y in [0, 1/2], so each point of that edge is visited at a moment t <= 1/4 and again at a moment t >= 3/4.
good = True
for n in range(2, 8):
    c = hilbert(n); N = 1 << n; q = len(c) // 4
    good &= set(c[:q]) == {(x, y) for x in range(N // 2) for y in range(N // 2)}
    good &= set(c[3 * q:]) == {(x, y) for x in range(N // 2, N) for y in range(N // 2)}
check("the limit curve visits the edge x=1/2 (bottom half) at t<=1/4 AND at t>=3/4: not one-to-one", good)
print("\nALL PASS" if ok else "\nSOME FAILED")
