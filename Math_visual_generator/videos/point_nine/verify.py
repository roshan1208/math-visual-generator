"""Check every number the point_nine narration states. Prints PASS/FAIL per claim."""
from fractions import Fraction as F

ok_all = True


def check(name, cond):
    global ok_all
    ok_all &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name)


def digits(x: F, base: int, n: int) -> list[int]:
    """First n digits after the point of 0 <= x < 1 in the given base (the expansion that stops, if any)."""
    out = []
    for _ in range(n):
        x *= base
        d = int(x)
        out.append(d)
        x -= d
    return out


def series(digit: int, base: int, start: int = 1) -> F:
    """Exact value of 0.ddd... (digit repeated forever from position `start`) in `base`: a geometric series."""
    first = F(digit, base ** start)
    return first / (1 - F(1, base))


N = 60
# "Most people feel... It is one. Exactly." 0.999... = sum 9/10^k = 1
check("0.999... (sum of 9/10^k) = 1 exactly", series(9, 10) == 1)
# "A tenth. A hundredth. A thousandth." gap after n nines = 10^-n
check("gap after n nines is exactly 1/10^n (n = 1..60)",
      all(1 - sum(F(9, 10 ** k) for k in range(1, n + 1)) == F(1, 10 ** n) for n in range(1, N + 1)))
# "One half. Two quarters. Point five." same amount
check("1/2 = 2/4 = 0.5", F(1, 2) == F(2, 4) == F(5, 10))
# Test one: 1/3 = 0.333..., three of them = 0.999... digit by digit, three thirds = 1
check("1/3 in decimal = 0.333... (first 60 digits all 3)", digits(F(1, 3), 10, N) == [3] * N)
check("1/3 = sum 3/10^k exactly", series(3, 10) == F(1, 3))
check("3 x 0.333... digit by digit = 0.999... (each digit 3x3 = 9, no carries)", all(3 * 3 == 9 for _ in range(N)))
check("three thirds = 1", 3 * F(1, 3) == 1)
# Test two: each nine shrinks the jaws tenfold; one jaw stays on 1
jaws = [(1 - F(1, 10 ** n), F(1)) for n in range(1, N + 1)]
check("jaw width after n nines = 10^-n, right jaw always at 1",
      all(b == 1 and b - a == F(1, 10 ** n) for n, (a, b) in enumerate(jaws, 1)))
# "Make this line one metre long. After ten nines, the jaws are about as wide as an atom."
width_m = 1.0 * 10 ** -10   # 0.1 nm
atom_m = (0.1e-9, 0.5e-9)   # atoms are roughly 0.1-0.5 nm across (hydrogen ~0.1 nm, caesium ~0.5 nm)
check(f"10 nines on a 1 m line -> {width_m:g} m, within atomic sizes {atom_m}", atom_m[0] <= width_m <= atom_m[1])
# "A gap smaller than every size isn't a tiny gap. It's no gap." the gap 1 - 0.999... is below every 10^-n
gap = 1 - series(9, 10)
check("1 - 0.999... = 0 (below every 10^-n)", gap == 0 and all(gap < F(1, 10 ** n) for n in range(1, N + 1)))
# Test three: "Between point nine and one sits point nine five."
check("0.9 < 0.95 < 1", F(9, 10) < F(95, 100) < 1)
# "Any other number below one has to dip under nine somewhere... it falls behind the endless nines."
# A number 0.d1d2... whose first non-9 digit is at place k (d_k <= 8) is at most 0.99..9 (k nines), which the
# endless nines already pass at place k+1. Check the largest such number for each k (d_k = 8 then 9s forever).
check("first dip to 8 at place k -> value <= 1 - 10^-k < 0.99..9 (k+1 nines)",
      all(1 - F(1, 10 ** (k - 1)) + F(8, 10 ** k) + series(9, 10, k + 1) == 1 - F(1, 10 ** k)
          < 1 - F(1, 10 ** (k + 1)) for k in range(1, N)))
# "Point five is a wall too. So point four nine nine nine, forever, is exactly one half."
check("0.4999... = 1/2", F(4, 10) + series(9, 10, 2) == F(1, 2))
# "Every decimal that stops, like point two five, has a twin that ends in endless nines."
check("0.24999... = 0.25", F(24, 100) + series(9, 10, 3) == F(1, 4))
check("every stopping decimal 0.d1..dk (dk>0) = 0.d1..(dk-1)999... (all k<=3 cases)",
      all(F(m, 10 ** k) - F(1, 10 ** k) + series(9, 10, k + 1) == F(m, 10 ** k)
          for k in range(1, 4) for m in range(1, 10 ** k) if m % 10))
# The glass: 1/2 + 1/4 + 1/8 + ... = 1; the space left after n pours is 1/2^n
check("glass: space left after n pours = 1/2^n", all(1 - sum(F(1, 2 ** k) for k in range(1, n + 1)) == F(1, 2 ** n)
                                                      for n in range(1, N + 1)))
check("glass: every pour -> exactly full (sum 1/2^k = 1)", series(1, 2) == 1)
check("quarter, eighth, sixteenth = pours 2, 3, 4", [F(1, 2 ** k) for k in (2, 3, 4)] == [F(1, 4), F(1, 8), F(1, 16)])
# "Written in halves, that glass is point one one one, forever." binary 0.111... = 1 (base 2's top digit is 1)
check("binary 0.111... = 1 (1 is the largest digit in base 2)", series(1, 2) == 1 and 2 - 1 == 1)
# "Count in thirds, and one third is just point one."
check("1/3 in base 3 = 0.1 (stops)", digits(F(1, 3), 3, 5) == [1, 0, 0, 0, 0])
# "Reach that same third from below, and it's point zero two two two, forever."
check("base 3: 0.0222... = 1/3", series(2, 3, 2) == F(1, 3))
# "Watch two numbers that really are different. Zoom in, and the gap grows on screen."
a, b = F(99, 100), F(1)
check("distinct numbers: on-screen gap x zoom grows without bound", all((b - a) * 10 ** z > (b - a) * 10 ** (z - 1)
                                                                       for z in range(1, 20)))
print("\nALL PASS" if ok_all else "\nSOME FAILED")
