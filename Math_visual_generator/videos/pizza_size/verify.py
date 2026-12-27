"""Check every number the pizza_size narration states. Prints PASS/FAIL per claim.

Sources (checked 2026-12-21):
- Area of a circle = pi r^2; pizzas sold by diameter in inches.
- Krider, Raghubir & Krishna (2001), "Pizzas: pi or Square? Psychophysical Biases in Area Comparisons",
  Marketing Science 20(4):405-425: people compare areas on one salient dimension, then adjust insufficiently
  for the second. Narration: "judge mostly by one direction ... don't adjust enough for the other".
- Menu prices are made up and labelled "EXAMPLE PRICES" on screen; no real menu is quoted.
- 1-inch crust rim is an assumption ("Say every pizza has...").
"""
import math

ok = True


def check(name, cond, detail=""):
    global ok
    ok &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name + (f"  ({detail})" if detail else ""))


def area(d):
    return math.pi * (d / 2) ** 2


A12, A18 = area(12), area(18)
check("12-inch ~ 113 sq in", round(A12) == 113, f"{A12:.2f}")
check("two 12-inch ~ 226 sq in", round(2 * A12) == 226, f"{2*A12:.2f}")
check("18-inch ~ 254 sq in", round(A18) == 254, f"{A18:.2f}")
check("18 > two 12s", A18 > 2 * A12)
check("leftover ~ 28 sq in", round(A18 - 2 * A12) == 28, f"{A18-2*A12:.2f}")
check("leftover = exactly a quarter of a 12-inch", abs((A18 - 2 * A12) - A12 / 4) < 1e-9)
check("12+12 = 24 > 18 (width)", 12 + 12 == 24 > 18)
check("twice as wide square: 4 fit", 2 * 2 == 4)
check("three times as wide: 9 fit", 3 * 3 == 9)
check("16-inch = four 8-inch", abs(area(16) - 4 * area(8)) < 1e-9)
share = math.pi / 4
check("circle fills same share of square box, 'just over three quarters'", 0.75 < share < 0.8, f"{share:.4f}")
check("12-inch box = 2 six-inch steps, 18 = 3 steps", 12 / 6 == 2 and 18 / 6 == 3)
check("two small boxes 8 blocks < big box 9 blocks", 2 * 2 ** 2 == 8 < 3 ** 2 == 9)
check("12^2=144, x2=288, 18^2=324", 12 ** 2 == 144 and 2 * 144 == 288 and 18 ** 2 == 324)
check("10^2=100, 14^2=196: 14-inch 'almost two' 10-inch (2% short)",
      14 ** 2 == 196 and abs(area(14) / (2 * area(10)) - 1) <= 0.021, f"{area(14)/(2*area(10)):.3f}")

crust12 = 1 - area(10) / A12
crust18 = 1 - area(16) / A18
check("1-inch rim is 'about thirty percent' of a 12-inch", round(crust12 * 100 / 5) * 5 == 30, f"{crust12:.3f}")
check("1-inch rim is 'about a fifth' of an 18-inch", abs(crust18 - 0.2) < 0.015, f"{crust18:.3f}")
top_ratio = area(16) / (2 * area(10))
check("toppings: big has 'more than a quarter more'", top_ratio > 1.25, f"{top_ratio:.3f}")
check("toppings gap bigger than total gap (8 vs 9)", top_ratio > A18 / (2 * A12), f"{A18/(2*A12):.3f}")

w_drop = 1 - 11 / 12
a_drop = 1 - area(11) / A12
check("12 -> 11 inch: width ~8% smaller", round(w_drop * 100) == 8, f"{w_drop:.3f}")
check("12 -> 11 inch: pizza ~16% smaller", round(a_drop * 100) == 16, f"{a_drop:.3f}")

p_small = 16 / (2 * A12)
p_big = 20 / A18
check("example menu: two 12s for $16 ~10% cheaper per sq in than one 18 for $20",
      abs((1 - p_small / p_big) - 0.10) < 0.015, f"{p_small*100:.2f} vs {p_big*100:.2f} cents/sq in")
check("ending names published 'fold paper 42 times reaches the Moon' (0.1 mm x 2^42 > 384,400 km)",
      0.1e-3 * 2 ** 42 / 1000 > 384400, f"{0.1e-3*2**42/1000:,.0f} km")

print("ALL PASS" if ok else "SOME FAIL")
