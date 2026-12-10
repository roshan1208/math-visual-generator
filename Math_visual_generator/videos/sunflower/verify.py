"""Checks every claim the sunflower narration makes. Prints PASS/FAIL."""
import math
from fractions import Fraction

import numpy as np

ok = True


def check(name, cond):
    global ok
    ok &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name)


PHI = (1 + 5 ** 0.5) / 2
GOLDEN = 360 * (1 - 1 / PHI)  # = 360/phi^2


def vogel(n, turn_frac):
    k = np.arange(n)
    th = 2 * np.pi * turn_frac * k
    r = np.sqrt(k + 0.5)
    return np.c_[r * np.cos(th), r * np.sin(th)]


def nn_index_gaps(pts, lo, hi):
    """Index differences to the 2 nearest neighbours, for seeds in [lo, hi)."""
    gaps = []
    for i in range(lo, hi):
        d = np.hypot(*(pts - pts[i]).T)
        d[i] = np.inf
        for j in np.argsort(d)[:2]:
            gaps.append(abs(int(j) - i))
    return gaps


def spokes(turn_frac, n=400):
    """Number of distinct directions the seeds fall on (rounded to 0.01 deg)."""
    return len({round((turn_frac * k % 1) * 360, 2) % 360 for k in range(n)})


# golden angle
check(f"golden angle = {GOLDEN:.3f} deg, 'about 137 and a half'", abs(GOLDEN - 137.5) < 0.05)
check("0.618 of a turn the other way is the same angle", abs(360 * (1 / PHI) - (360 - GOLDEN)) < 1e-9)

# fractions -> spokes
check("half turn -> 2 lines", spokes(1 / 2) == 2)
check("quarter turn -> 4 spokes, back at start after 4 seeds", spokes(1 / 4) == 4 and (4 * 0.25) % 1 == 0)
check("third -> 3 spokes, tenth -> 10 spokes", spokes(1 / 3) == 3 and spokes(1 / 10) == 10)
check("any p/q (q<=40) -> exactly q spokes", all(spokes(Fraction(p, q)) == q
      for q in range(2, 41) for p in range(1, q) if math.gcd(p, q) == 1))

# pi leftover
pl = math.pi - 3
check(f"pi leftover = {pl:.5f}, starts 'point one four one five nine'", f"{pl:.5f}" == "0.14159")
check(f"pi leftover close to 1/7 (diff {1/7 - pl:.5f} turn)", abs(pl - 1 / 7) < 0.0013)
over = (7 * pl) % 1
check(f"after 7 seeds: lands {(1 - over) * 360:.1f} deg short of the start ('just a little short of it')",
      0 < (1 - over) * 360 < 4)
pts = vogel(400, pl)
g = nn_index_gaps(pts, 150, 300)
check("pi turn: neighbours are 7 seeds apart (7 arms) in the visible flower", max(set(g), key=g.count) == 7)
# 'stays farthest from every fraction': Hurwitz -- phi's convergents miss by ~1/(sqrt5 q^2), the worst possible;
# pi's leftover is caught by 1/7 far more tightly than any fraction catches phi
# score q^2*|x - p/q|: small = a fraction 'catches' x. phi's fractions never beat 1/sqrt5 ~ 0.447 (Hurwitz)
check(f"1/7 catches pi's leftover {(1 / 5 ** 0.5) / (49 * abs(pl - 1 / 7)):.0f}x tighter than any fraction catches phi",
      49 * abs(pl - 1 / 7) < (1 / 5 ** 0.5) / 5)

# fractions chasing phi: 3/5, 5/8, 8/13 each closer, each misses
fr = [Fraction(3, 5), Fraction(5, 8), Fraction(8, 13)]
err = [abs(float(f) - 1 / PHI) for f in fr]
check(f"3/5, 5/8, 8/13 approach 0.618 (errors {[round(e, 4) for e in err]}) and never hit", err[0] > err[1] > err[2] > 0)
def cf(x, k=8):
    out = []
    for _ in range(k):
        out.append(int(x)); x = 1 / (x - int(x))
    return out
check(f"continued fraction of phi {cf(PHI)} is all 1s (slowest-converging: 'most irrational'); pi's {cf(math.pi, 4)}",
      cf(PHI) == [1] * 8 and cf(math.pi, 2) == [3, 7])

# golden: no spokes/arms; nearest neighbours are Fibonacci index gaps; outer rim of ~1000 seeds -> 34 and 55
pts = vogel(500, 1 / PHI ** 2)
g = nn_index_gaps(pts, 425, 500)
top = sorted(set(g), key=g.count, reverse=True)[:2]
check(f"golden, 500 seeds (the scene's count): rim spirals counted as {sorted(top)} (34 and 55)", sorted(top) == [34, 55])
check("golden turn: never lands on an earlier direction (400 seeds)", spokes(1 / PHI ** 2) == 400)
# packing: smallest gap between seeds relative to the ideal, golden vs pi vs 137.0
def mindist(f, n=600):
    p = vogel(n, f)[50:]
    d = np.hypot(*(p[:, None] - p[None]).transpose(2, 0, 1))
    np.fill_diagonal(d, np.inf)
    return d.min(axis=1).mean()
check("golden packs evenly: mean nearest-seed distance beats pi's and 137.0 deg",
      mindist(1 / PHI ** 2) > mindist(pl) and mindist(1 / PHI ** 2) > mindist(137 / 360))

# 'every new seed lands in the biggest gap that's left' (three-gap theorem, golden turn): check seeds 2..300
def lands_in_biggest(f, n=300):
    for k in range(2, n):
        a = sorted((f * j) % 1 for j in range(k))
        gaps = [(a[i + 1] - a[i], a[i]) for i in range(k - 1)] + [(1 - a[-1] + a[0], a[-1])]
        g = max(x[0] for x in gaps)
        x = (f * k) % 1
        inside = [w for w, s0 in gaps if ((x - s0) % 1) < w]
        if inside[0] < g - 1e-12:
            return False
    return True
check("golden: each new seed lands in the biggest angular gap (seeds 2..300)", lands_in_biggest(1 / PHI ** 2))
# cited, not computed: real sunflower heads hold hundreds to ~2000 seeds; spiral counts are usually consecutive
# Fibonacci numbers (34/55 most common, also 55/89, 89/144; Swinton et al. 2016, Royal Soc. Open Sci.);
# 'each seed forms where there's most room' reproduces the golden angle (Douady & Couder 1992, PRL).
print("CITED hundreds of seeds; 'often 34 and 55'; most-room rule -> golden angle (Douady & Couder 1992)")
print("ALL PASS" if ok else "SOME FAIL")
