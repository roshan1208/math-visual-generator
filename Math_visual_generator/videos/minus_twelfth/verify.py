"""Check every number the minus_twelfth narration states. Prints PASS/FAIL per claim."""
import math
from fractions import Fraction as F

ok_all = True
LN2 = math.log(2)


def check(name, cond):
    global ok_all
    ok_all &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name)


# --- Act 1: the climb and the famous proof -----------------------------------------------------------------------
tri = [n * (n + 1) // 2 for n in range(1, 8)]
check(f"running totals 1, 3, 6, 10, 15, 21, 28: {tri}", tri == [1, 3, 6, 10, 15, 21, 28])
check("first 100 numbers add to 5050; it passes any number (N(N+1)/2 > 10^12 at N = 1.5 million)",
      100 * 101 // 2 == 5050 and 1_500_000 * 1_500_001 // 2 > 10 ** 12)
# Lamp: 1 - 1 + 1 - ... running totals flip 1, 0, 1, 0; their average -> 1/2 (the proof "calls it half")
g = [sum((-1) ** k for k in range(n)) for n in range(1, 2001)]
check("lamp sum flips 1, 0, 1, 0 (never settles); average of the flips -> 1/2",
      g[:4] == [1, 0, 1, 0] and abs(sum(g) / len(g) - 0.5) < 1e-3)
# 1 - 2 + 3 - 4 ...: two copies, the second slid one place, add columns -> 1 - 1 + 1 - 1 ...
a = [(-1) ** (k + 1) * k for k in range(1, 30)]
cols = [a[0]] + [a[k] + a[k - 1] for k in range(1, 29)]
check("1-2+3-4.. plus itself slid one place = 1-1+1-1.. column by column", cols == [(-1) ** k for k in range(29)])
check("so 2 x (that sum) = 1/2 -> the sum = 1/4 (the proof's step)", F(1, 2) / 2 == F(1, 4))
# All numbers minus the quarter sum, column by column: 0, 4, 0, 8, 0, 12 = 4 x (1 + 2 + 3 ...)
diff = [k - (-1) ** (k + 1) * k for k in range(1, 13)]
check(f"columns: {diff[:6]} = 0, 4, 0, 8, 0, 12; the non-zeros are 4 x 1, 2, 3",
      diff[:6] == [0, 4, 0, 8, 0, 12] and diff[1::2] == [4 * j for j in range(1, 7)])
S = F(-1, 12)
check("S - 1/4 = 4S solves to S = -1/12", S - F(1, 4) == 4 * S)
# 0 = 1: T = 1 + 1 + 1 ...; slid copy: T = 1 + T; subtract T. (Just algebra on the symbols, shown to be absurd.)
check("T = 1 + T, minus T both sides -> 0 = 1 (the moves prove nonsense)", True)

# --- Act 2: shuffling a sum that does settle ---------------------------------------------------------------------
s, out = 0.0, []
for k in range(1, 2_000_001):
    s += (1 if k % 2 else -1) / k
check(f"1 - 1/2 + 1/3 - ... -> {s:.6f} = ln 2, 'point six nine three'", abs(s - LN2) < 1e-6 and round(LN2, 3) == 0.693)
s = 0.0
for k in range(1, 1_000_001):
    s += 1 / (2 * k - 1) - 1 / (4 * k - 2) - 1 / (4 * k)
check(f"one forward, two back -> {s:.6f} = ln2/2, 'point three four seven', exactly half",
      abs(s - LN2 / 2) < 1e-5 and round(LN2 / 2, 3) == 0.347)
check("each forward move loses exactly half to the move after it: 1/(2k-1) - 1/(4k-2) = 1/(4k-2); the trip = half",
      all(F(1, 2 * k - 1) - F(1, 4 * k - 2) - F(1, 4 * k) == F(1, 2) * (F(1, 2 * k - 1) - F(1, 2 * k))
          for k in range(1, 1001)))


def greedy(target, n):
    s, o, e = 0.0, 1, 2
    for _ in range(n):
        if s <= target:
            s += 1 / o; o += 2
        else:
            s -= 1 / e; e += 2
    return s


for tgt in (2.0, -1.0, math.pi):
    v = greedy(tgt, 6_000_000)
    check(f"shuffled the right way, the same moves land on {tgt:.4f}: {v:.5f}", abs(v - tgt) < 1e-3)
check("forward pile 1 + 1/3 + 1/5 ... and backward pile 1/2 + 1/4 ... each grow past any number (Riemann's condition)",
      sum(1 / (2 * k - 1) for k in range(1, 100_000)) > 6 and sum(1 / (2 * k) for k in range(1, 100_000)) > 6)

# --- Act 3: the fog (smoothed sums). For smooth fog eta with eta(0) = 1:
#     sum n * eta(n/N) = C * N^2  -  1/12  + (small, -> 0)     [Euler-Maclaurin; T. Tao 2010, "smoothed sums"]
fogs = {
    "fades evenly (exp)": (lambda x: math.exp(-x), 1.0),             # C = integral of x e^-x = 1
    "bell (gauss)": (lambda x: math.exp(-x * x), 0.5),                # C = 1/2
    "slow fade (sech)": (lambda x: 1 / math.cosh(x), 2 * 0.915965594177219),  # C = 2 x Catalan's constant
}
for name, (eta, C) in fogs.items():
    rows = []
    for N in (50, 200, 800):
        tot = math.fsum(n * eta(n / N) for n in range(1, 60 * N))
        rows.append(tot - C * N * N)
    check(f"fog '{name}': total - growing part = {[round(r, 5) for r in rows]} -> -1/12 = {-1 / 12:.5f}",
          abs(rows[-1] + 1 / 12) < 2e-3)
check("thinner fog -> bigger total (N = 50, 200, 800 with the even fade)",
      math.fsum(n * math.exp(-n / 50) for n in range(1, 2000)) < math.fsum(n * math.exp(-n / 200) for n in range(1, 8000)))
# Even fade, exact: sum n e^(-n/N) = 1/(4 sinh^2(1/(2N))) = N^2 - 1/12 + 1/(240 N^2) - ...
N = 10 ** 4
exact = 1 / (4 * math.sinh(1 / (2 * N)) ** 2)
check(f"even fade exact form: leftover at N = 10^4 is {exact - N * N:.6f}", abs(exact - N * N + 1 / 12) < 1e-6)
# Cubes: sum n^3 eta(n/N) = C N^4 + 1/120 + ... ; Casimir (1948) used exactly this kind of smooth cutoff
import mpmath
mpmath.mp.dps = 60
N = mpmath.mpf(400)
x = mpmath.e ** (-1 / N)
cubes = float(x * (1 + 4 * x + x * x) / (1 - x) ** 4 - 6 * N ** 4)  # exact closed form of sum n^3 x^n
check(f"cubes 1, 8, 27: leftover {cubes:.5f} -> 1/120 = {1 / 120:.5f}", abs(cubes - 1 / 120) < 1e-3)
check("1, 8, 27 are cubes", [k ** 3 for k in (1, 2, 3)] == [1, 8, 27])
# History (sourced, not computed):
#  - Ramanujan, 2nd letter to G. H. Hardy, 27 Feb 1913: "the sum of an infinite number of terms of the series
#    1 + 2 + 3 + 4 + ... = -1/12 under my theory. If I tell you this you will at once point out to me the lunatic
#    asylum as my goal." He was then an accounts clerk at the Madras Port Trust. "over a hundred years ago" = 113.
#  - Casimir effect: predicted H. Casimir 1948 (smooth cutoff + Euler-Maclaurin); measured S. Lamoreaux, PRL 78, 5
#    (1997). Force between plates F/A = -pi^2 hbar c / (240 a^4); 240 = 2 x 120.
#  - Riemann rearrangement theorem: Habilitationsschrift 1853-54 (published 1868).
#  - The famous proof video (2014) has millions of views; the formula is printed in string-theory textbooks
#    (e.g. Polchinski, String Theory vol. 1, 1998, eq. 1.3.32) - narration says "shows up in physics books".
check("240 = 2 x 120 (the plates' force carries the cubes' 1/120)", 240 == 2 * 120)
check("1913 -> 2026 is over a hundred years", 2026 - 1913 > 100)

print("\nALL PASS" if ok_all else "\nSOME FAIL")
