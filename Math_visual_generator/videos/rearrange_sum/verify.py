"""Check every number the rearrange_sum narration states. Prints PASS/FAIL per claim."""
import math
from fractions import Fraction as F

import numpy as np

ok_all = True
LN2 = math.log(2)


def check(name, cond):
    global ok_all
    ok_all &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name)


def racer_one(n):
    """Positions after each of the first n moves: +1, -1/2, +1/3, -1/4, ..."""
    s, out = 0.0, []
    for k in range(1, n + 1):
        s += (1 if k % 2 else -1) / k
        out.append(s)
    return out


def racer_two(blocks):
    """One forward (odd), two back (even): +1 -1/2 -1/4 +1/3 -1/6 -1/8 ..."""
    s, out = 0.0, []
    for k in range(1, blocks + 1):
        for m in (1 / (2 * k - 1), -1 / (4 * k - 2), -1 / (4 * k)):
            s += m
            out.append(s)
    return out


def greedy(target, n_moves):
    """Riemann's recipe: forward (odd) moves while at or below target, backward (even) moves while above."""
    s, o, e, out = 0.0, 1, 2, []
    for _ in range(n_moves):
        if s <= target:
            s += 1 / o; o += 2
        else:
            s -= 1 / e; e += 2
        out.append(s)
    return out, o, e


# "Three plus five is eight. Five plus three is eight."
check("3 + 5 = 5 + 3 = 8", 3 + 5 == 5 + 3 == 8)
# Racer one slowed down: 1, 0.5, 0.83, 0.58
p = racer_one(4)
check("racer one: 1, .5, .83, .58", [round(x, 2) for x in p] == [1.0, 0.5, 0.83, 0.58])
# "closes in on point six nine three" / "just short of seven tenths"
r1 = racer_one(2_000_000)
check(f"racer one -> {r1[-1]:.6f} (ln 2 = {LN2:.6f}), rounds to 0.693, < 0.7",
      abs(r1[-1] - LN2) < 1e-6 and round(LN2, 3) == 0.693 and LN2 < 0.7)
# "Racer two settles at exactly half that" / "Point three four seven"
r2 = racer_two(1_000_000)
check(f"racer two -> {r2[-1]:.6f} (ln2/2 = {LN2 / 2:.6f}), rounds to 0.347",
      abs(r2[-1] - LN2 / 2) < 1e-5 and round(LN2 / 2, 3) == 0.347)
# Exact proof: (1/(2k-1) - 1/(4k-2)) = 1/(4k-2), so each block = (1/2)(1/(2k-1) - 1/(2k))
check("each forward move loses exactly half to the next: 1/(2k-1) - 1/(4k-2) = 1/(4k-2) (k = 1..1000)",
      all(F(1, 2 * k - 1) - F(1, 4 * k - 2) == F(1, 4 * k - 2) for k in range(1, 1001)))
check("block k of racer two = half of racer one's moves 2k-1, 2k (exact, k = 1..1000)",
      all(F(1, 2 * k - 1) - F(1, 4 * k - 2) - F(1, 4 * k) == F(1, 2) * (F(1, 2 * k - 1) - F(1, 2 * k))
          for k in range(1, 1001)))
check("examples: 1 - 1/2 = 1/2, 1/3 - 1/6 = 1/6, 1/5 - 1/10 = 1/10",
      (F(1) - F(1, 2), F(1, 3) - F(1, 6), F(1, 5) - F(1, 10)) == (F(1, 2), F(1, 6), F(1, 10)))
# "No move left out, none used twice": after 3k moves racer two used odds 1..2k-1 and evens 2..4k, each once
check("racer two uses every move once (odd 1/(2k-1) once, even 1/(2j) once)",
      sorted([2 * k - 1 for k in range(1, 501)] + [4 * k - 2 for k in range(1, 501)] + [4 * k for k in range(1, 501)])
      [:1000] == list(range(1, 1001)))
# "It reaches the backward moves twice as fast"
order = [d for k in range(1, 101) for d in (2 * k - 1, 4 * k - 2, 4 * k)]  # denominators in racer two's order
check("after 3k moves: k forward (odd), 2k backward (even)",
      all(sum(d % 2 for d in order[:3 * k]) == k for k in range(1, 101)))
# Riemann's recipe: closes in on 2, -1, pi
for tgt in (2.0, -1.0, math.pi):
    path, o, e = greedy(tgt, 3_000_000 if tgt != math.pi else 6_000_000)
    check(f"recipe -> {tgt:.4f}: ends at {path[-1]:.5f} (miss < 0.001)", abs(path[-1] - tgt) < 1e-3)
# "Even a million... more moves than there are atoms in the universe."
# Forward pile after n moves: sum_{k<=n} 1/(2k-1) = H_{2n} - H_n/2 ~ ln(2) + ln(n)/2 + gamma/2. Reaching 1e6 needs
# ln n ~ 2e6, i.e. n ~ e^(2e6) ~ 10^868000; atoms in the observable universe ~ 10^80.
g = 0.5772156649
log10_n = (2 * (1e6 - LN2 - g / 2)) / math.log(10)
check(f"forward moves to pass a million ~ 10^{log10_n:,.0f} >> 10^80 atoms", log10_n > 80)


# Forward pile: "passes two after eight pieces. Three after fifty-seven. Ten takes about sixty-eight million."
def first_pass(level, limit):
    s = 0.0
    for k in range(1, limit + 1):
        s += 1 / (2 * k - 1)
        if s > level:
            return k
    return None


check(f"forward pile passes 2 at piece {first_pass(2, 100)} (said 8)", first_pass(2, 100) == 8)
check(f"forward pile passes 3 at piece {first_pass(3, 1000)} (said 57)", first_pass(3, 1000) == 57)
n10 = math.exp(2 * (10 - LN2 - g / 2))  # asymptotic, error ~1/n^2: exact enough at this size
check(f"forward pile passes 10 at about {n10:,.0f} pieces (said about 68 million)", 67.5e6 < n10 < 68.5e6)
check("backward pile = half the harmonic sum: passes 3 too (never stops)",
      sum(1 / (2 * k) for k in range(1, 300_000)) > 3)
# point_nine link: 9/10 + 9/100 + ... all forward, stacks to exactly 1 (finite pile, any order same)
check("0.999...: 9/10^k sums to 1 exactly (finite pile)", F(9, 10) / (1 - F(1, 10)) == 1)

# Salt (rock salt lattice, unit spacing, charges alternate by parity; nearest neighbours attract = +)
check("shells around one atom: 6 nearest (opposite), 12 next (same), 8 next (opposite)",
      sum(1 for i in range(-1, 2) for j in range(-1, 2) for k in range(-1, 2) if i * i + j * j + k * k == 1) == 6 and
      sum(1 for i in range(-1, 2) for j in range(-1, 2) for k in range(-1, 2) if i * i + j * j + k * k == 2) == 12 and
      sum(1 for i in range(-1, 2) for j in range(-1, 2) for k in range(-1, 2) if i * i + j * j + k * k == 3) == 8)
L = 40
r = np.arange(-L, L + 1)
I, J, K = np.meshgrid(r, r, r, indexing="ij")
d2 = I * I + J * J + K * K
term = np.zeros(d2.shape)
m = d2 > 0
term[m] = np.where((I + J + K) % 2 == 0, -1.0, 1.0)[m] / np.sqrt(d2[m])
cheb = np.maximum(np.maximum(abs(I), abs(J)), abs(K))
cubes = [term[cheb <= n].sum() for n in (10, 20, 30, 40)]
balls = [term[d2 <= R * R].sum() for R in range(10, 41)]
MADELUNG = 1.747565  # NaCl, literature value
check(f"cube totals creep toward 1.748: {[round(c, 3) for c in cubes]} (rounded 1.75)",
      all(abs(cubes[i + 1] - MADELUNG) < abs(cubes[i] - MADELUNG) for i in range(3)) and round(MADELUNG, 2) == 1.75)
check(f"ball totals swing wildly: min {min(balls):.1f}, max {max(balls):.1f} (never settles: Borwein, Borwein & Taylor 1985)",
      max(balls) - min(balls) > 10)
# Hedged: "about a billion billion atoms" in a grain (0.3 mm cube, 2.165 g/cm3, 58.44 g/mol, 2 atoms per unit)
atoms = (0.03 ** 3) * 2.165 / 58.44 * 6.022e23 * 2
check(f"0.3 mm salt grain ~ {atoms:.1e} atoms (about 1e18)", 3e17 < atoms < 3e18)
# "Since 1921, a careful method": Ewald summation, Ann. Phys. 64 (1921) 253. Riemann: rearrangement theorem in his
# 1853-54 Habilitationsschrift (published 1867/68): "in the 1850s". Salt crystals grow as cubes (rock-salt habit).

print("\nALL PASS" if ok_all else "\nSOME FAIL")
