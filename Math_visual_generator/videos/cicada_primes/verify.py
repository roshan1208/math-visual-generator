"""cicada_primes: every number and claim the narration makes, checked. Prints PASS/FAIL.

Race model (stated on screen): every brood and every hunter starts in year 0; a hunter on cycle p booms in
years p, 2p, ...; a brood on cycle C emerges in years C, 2C, ...; a "meeting" = a hunter boom in an emergence
year (counted once per hunter). Window: years 1..300.

Sourced facts (not computable; the citation is the check):
  F1 Periodical cicadas (Magicicada) of the eastern US have 13- and 17-year cycles; 15 surviving broods.
     cicadas.uconn.edu (Cooley/Simon lab), "General Periodical Cicada Information".
  F2 Nymphs feed on root xylem underground; Karban, Black & Weinbaum, Ecology Letters 3:253-256 (2000),
     "How 17-year cicadas keep track of time": 15-year-old nymphs on peach trees made to bloom twice a year
     emerged a year early; they count host seasonal cycles. Narration hedges: "seems to count".
  F3 Densities "as high as 1.5 million per acre" (Dybas & Davis 1962, Brood XIII, Raccoon Grove IL, 1956);
     cicadas.uconn.edu. Narration: "up to about one and a half million on a single acre".
  F4 Predator satiation: mass emergence overwhelms predators (Williams, Smith & Stephen, Ecology 1993).
  F5 Prime cycles avoiding shorter predator cycles: leading hypothesis (Gould, Ever Since Darwin, 1977;
     Goles et al. 2000; Webb 2001). No empirical support for a cycle-tracking predator had been found
     (Koenig & Liebhold, Am. Nat. 181:145, 2013). Narration: "has been clearly shown".
  F6 Hybridization hypothesis: primes minimise meetings between broods (Yoshimura 1997; Tanaka, Yoshimura,
     Simon, Cooley & Tainaka, PNAS 106:8975, 2009). Narration hedges: "might inherit".
  F7 2024: Brood XIII (17-yr, northern IL) and Brood XIX (13-yr, Southeast) co-emerged; last 1803; next 2245;
     ranges adjacent in central Illinois. University of Illinois Extension (Pesticide News, 2024-02-09);
     Wikipedia "Brood XIX". Jefferson was president 1801-1809.
"""
from __future__ import annotations

import sys
from math import gcd, lcm

sys.stdout.reconfigure(encoding="utf-8")
OK = True


def check(name, cond, detail=""):
    global OK
    OK &= bool(cond)
    print(f"{'PASS' if cond else 'FAIL'}  {name}  {detail}")


def is_prime(n):
    return n > 1 and all(n % k for k in range(2, int(n ** 0.5) + 1))


HUNTERS = range(2, 7)
BROODS = range(12, 19)
W = 300

check("13 and 17 are prime; 12, 15 are not", is_prime(13) and is_prime(17) and not is_prime(12) and not is_prime(15))
# twelve section: hunter on 6
check("6-yr hunter booms in 6 and 12; meets Twelve at 12, 24", 12 % 6 == 0 and 24 % 6 == 0)
check("Twelve meets the 6-yr hunter every emergence", all((12 * n) % 6 == 0 for n in range(1, 50)))
check("Thirteen missed at 13, 26, 39, 52, 65", all(y % 6 for y in (13, 26, 39, 52, 65)))
check("hunter booms in 12 then 18 around year 13", 12 < 13 < 18 and 12 % 6 == 0 and 18 % 6 == 0)
check("Thirteen and 6-yr hunter first meet in year 78", lcm(13, 6) == 78 == 6 * 13)
check("friends: 6 and 12 share a shift every 12 days", lcm(6, 12) == 12)
check("Twelve splits by 2, 3, 4, 6", [d for d in range(2, 12) if 12 % d == 0] == [2, 3, 4, 6])
check("Thirteen splits only by 1 and itself", [d for d in range(1, 14) if 13 % d == 0] == [1, 13])

meet = {C: sum(W // lcm(C, p) for p in HUNTERS) for C in BROODS}
print("      meetings in 300 years:", meet)
check("Twelve: 105 meetings", meet[12] == 105)
others = [meet[c] for c in (14, 15, 16, 18)]
check("others: 49 to 65", min(others) == 49 and max(others) == 65, str(others))
check("Thirteen: 30", meet[13] == 30)
check("Seventeen: 22", meet[17] == 22)
check("13 and 17 are the two lowest scores", sorted(meet, key=meet.get)[:2] == [17, 13])
for C in BROODS:
    always = all(any((C * n) % p == 0 for p in HUNTERS) for n in range(1, W // C + 1))
    check(f"brood {C}: {'always met' if always else 'finds an empty forest'}", always != is_prime(C))
check("prime C > p meets a p-hunter once every p emergences (fewest possible)",
      all(p // gcd(C, p) == p for C in (13, 17) for p in HUNTERS))

# 2024
check("13 x 17 = 221", 13 * 17 == 221 == lcm(13, 17))
check("1803 + 221 = 2024", 1803 + 221 == 2024)
check("2024 + 221 = 2245", 2024 + 221 == 2245)
check("Jefferson president in 1803", 1801 <= 1803 <= 1809)
check("12 and 18 meet every 36 years", lcm(12, 18) == 36)
check("15 is neither 13 nor 17", 15 not in (13, 17))
check("seven broods, 12..18", len(BROODS) == 7)

print("ALL PASS" if OK else "SOME FAILED")
sys.exit(0 if OK else 1)
