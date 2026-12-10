"""Every number the birthday narration says, checked. 365 equally likely days, no Feb 29 (stated on screen)."""
from math import comb, prod

D = 365
ok = True


def no_match(n: int, d: int = D) -> float:
    return prod((d - k) / d for k in range(n))


def check(label: str, cond: bool, detail: str = ""):
    global ok
    ok &= cond
    print(f"{'PASS' if cond else 'FAIL'}  {label}  {detail}")


check("football: 11 + 11 + 1 referee = 23", 11 + 11 + 1 == 23)
check("23 people leave most of the calendar empty (>= 342 days)", D - 23 == 342)
you = 1 - (364 / 365) ** 22
check("you vs 22 others: about 6%", round(you * 100) == 6, f"{you:.4f}")
check("pairs: 23*22/2 = 253", comb(23, 2) == 23 * 22 // 2 == 253)
check("handshakes 22+21+...+1 = 253", sum(range(1, 23)) == 253)
check("pairs without you: 253 - 22 = 231", 253 - 22 == 231)
check("naive 253/365 about 70%", round(253 / 365 * 100) == 69 or round(253 / 365 * 100) == 70, f"{253/365:.3f}")
check("naive with 30 people > 100%", comb(30, 2) / D > 1, f"{comb(30, 2)}/{D} = {comb(30, 2)/D:.2f}")
check("second guest: 364 safe days", D - 1 == 364)
for n, said in [(10, 88), (15, 75), (20, 59), (22, 52), (23, 49)]:
    p = no_match(n)
    check(f"no match, {n} people: {said}%", round(p * 100) == said, f"{p:.4f}")
p23 = 1 - no_match(23)
check("23 people: match more likely than not (just over 50%)", 0.5 < p23 < 0.51, f"{p23:.4f}")
check("22 people: match still less likely", 1 - no_match(22) < 0.5)
check("30 people: about 70% match", round((1 - no_match(30)) * 100) == 71 or round((1 - no_match(30)) * 100) == 70,
      f"{1 - no_match(30):.4f}")
check("50 people: 97% match", round((1 - no_match(50)) * 100) == 97, f"{1 - no_match(50):.4f}")
p70 = 1 - no_match(70)
check("70 people: 99.9% match", round(p70 * 100, 1) == 99.9, f"{p70:.5f}")
check("certainty needs 366 (pigeonhole, no Feb 29)", no_match(366) == 0 and no_match(365) > 0)

# Uneven birthdays only raise the match chance (uniform minimises collisions). Test with a real-ish seasonal skew.
import math
w = [1 + 0.08 * math.cos(2 * math.pi * (d - 260) / 365) for d in range(D)]
s = sum(w)
w = [x / s for x in w]


def no_match_w(n: int) -> float:
    # exact via elementary symmetric polynomial e_n of the day weights, times n!
    e = [1.0] + [0.0] * n
    for x in w:
        for k in range(n, 0, -1):
            e[k] += e[k - 1] * x
    return e[n] * math.factorial(n)


check("seasonal skew raises the 23-person match chance", 1 - no_match_w(23) > p23, f"{1 - no_match_w(23):.4f}")

# Your own twin: smallest n others with >= 50% chance one shares YOUR birthday.
n = next(n for n in range(1, 2000) if 1 - (364 / 365) ** n >= 0.5)
check("even odds of sharing YOUR birthday: 253 others", n == 253, f"n={n}, p={1 - (364/365)**n:.4f}")



# die analogy (multiply section): each roll avoids the six 5/6 of the time; ten in a row is unlikely
check("die: one roll safe 5/6 (> half)", 5 / 6 > 0.5)
check("die: ten safe rolls in a row about 16%", round((5 / 6) ** 10 * 100) == 16, f"{(5/6)**10:.3f}")
check("dice on screen: 8 safe rolls in a row about 23%", round((5 / 6) ** 8 * 100) == 23)
print("ALL PASS" if ok else "SOME FAILED")
