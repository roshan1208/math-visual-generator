"""Check every number the benford narration states. Prints PASS/FAIL per claim.
Sourced (not computable here, hedged in the narration): Newcomb 1881; Benford 1938, 20,229 numbers incl. rivers,
addresses, baseball; Nigrini popularised forensic use (1990s); Rauch, Goettsche, Braehler & Engel (2011, German
Economic Review 12(3)): Greece's 1999-2009 deficit-related data deviate most from Benford of all EU states;
Eurostat had reported Greek misreporting of deficit/debt data (2004, 2010)."""
import math
from collections import Counter
from decimal import Decimal, getcontext

getcontext().prec = 420
ok = True


def check(name, cond, val=""):
    global ok
    ok &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name + (f"   [{val}]" if val != "" else ""))


def lead(x):
    return int(format(Decimal(x), "E").lstrip("0.")[0])


def tally(xs):
    c = Counter(lead(x) for x in xs)
    return [c[d] for d in range(1, 10)]


P = {d: math.log10(1 + 1 / d) for d in range(1, 10)}
check("fair share is one in nine (about 11%)", abs(1 / 9 - 0.111) < 0.001)
check("Benford: 30.1% start with 1", round(100 * P[1], 1) == 30.1, f"{100*P[1]:.2f}")
check("Benford: a 9 is fewer than one in twenty (4.6%)", P[9] < 0.05 and round(100 * P[9], 1) == 4.6, f"{100*P[9]:.2f}")
check("slices sum to the whole wheel", abs(sum(P.values()) - 1) < 1e-12)

pow2 = [2 ** n for n in range(1000)]
t = tally(pow2)
check("doubling list 1, 2, 4 ... 1024 shown (11 numbers, 1024 = 2^10)", pow2[10] == 1024)
check("each time doubling adds a digit, the new number starts with 1",
      all(lead(pow2[n + 1]) == 1 for n in range(999) if len(str(pow2[n + 1])) > len(str(pow2[n]))))
check("first 1000 doublings: 301 start with 1 (30.1%)", t[0] == 301, t)
check("first 1000 doublings: 45 start with 9 (under 5%)", t[8] == 45)
check("doublings: every digit within 0.25 points of Benford (bars match the slices on screen)",
      max(abs(t[d - 1] / 1000 - P[d]) for d in range(1, 10)) < 0.0025)

yrs = lambda a, b, r=1.10: math.log(b / a) / math.log(r)
check("town at 10%/yr: 1000 -> 2000 takes about 7 years", 6.5 < yrs(1000, 2000) < 7.5, f"{yrs(1000,2000):.2f}")
check("town at 10%/yr: 9000 -> 10000 takes about 1 year", 0.9 < yrs(9000, 10000) < 1.2, f"{yrs(9000,10000):.2f}")
check("10000 -> 20000 again about 7 years", abs(yrs(10000, 20000) - yrs(1000, 2000)) < 1e-9)
check("time-share wearing a 1 = 30.1% of a decade", abs(yrs(1, 2) / yrs(1, 10) - P[1]) < 1e-12)
check("adding 100/yr: 1000->2000 and 9000->10000 both 10 years", (2000 - 1000) / 100 == 10 and (10000 - 9000) / 100 == 10)
check("ruler: 1 to 2 is 30% of the way to 10; 9 to 10 under 5%", round(math.log10(2), 2) == 0.30 and math.log10(10 / 9) < 0.05)

c = Counter(int(str(n)[0]) for n in range(1, 1000))
check("raffle 1..999: every first digit exactly one ninth", all(c[d] == 111 for d in range(1, 10)))
check("adult heights 100-199 cm start with 1 (most adults are 140-199 cm)", all(str(h)[0] == "1" for h in range(140, 200)))

for name, k in [("yen (150 per dollar)", Decimal(150)), ("miles (0.621371 per km)", Decimal("0.621371"))]:
    tk = tally(Decimal(x) * k for x in pow2)
    check(f"convert the 1000 doublings to {name}: still 301 ones", tk[0] == 301, tk)

a, b, fib = 1, 1, []
for _ in range(1000):
    fib.append(a)
    a, b = b, a + b
check("first 1000 Fibonacci numbers: 301 start with 1", tally(fib)[0] == 301, tally(fib))

check("Newcomb 1881 to Benford 1938 is 57 years", 1938 - 1881 == 57)
check("Benford's sample: over twenty thousand (20,229)", 20229 > 20000)
check("Greece study: a decade of data (1999-2009)", 2009 - 1999 >= 10)

print("ALL PASS" if ok else "SOME FAILED")
