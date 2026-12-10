"""Every number the card-shuffle narration states, checked."""
import math

N = math.factorial(52)
YEAR = 365.25 * 86400
AGE = 13.8e9 * YEAR        # seconds since the Big Bang
PEOPLE = 8.1e9
STARS = 1e23               # rough count of stars in the observable universe (estimates span ~1e22–1e24)

checks = []
def check(name, ok, detail):
    checks.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")

check("two cards: 2,652 orders", 52 * 51 == 2652, "52 × 51")
top5 = 52 * 51 * 50 * 49 * 48
check("five cards deep: over 300 million", top5 > 300e6, f"{top5:,}")
check("52! has 68 digits", len(str(N)) == 68, str(N))
check("'eighty unvigintillion' (10^66)", 80 <= N / 1e66 < 81, f"{N / 1e66:.2f} × 10^66")
earth = PEOPLE * AGE
check("everyone, every second, since the Big Bang: > a billion billion billion", earth > 1e27, f"{earth:.2e} shuffles")
frac = earth / N
check("that covers less than a trillionth of a trillionth of a trillionth", frac < 1e-36, f"{frac:.1e}")
cosmos = STARS * 1e9 * PEOPLE * AGE
f2 = cosmos / N
check("every star × a billion planets × 8 billion people: still under 1 in 100 million", f2 < 1e-8, f"{cosmos:.1e} shuffles → {f2:.1e}")
check("…even at the high star estimate (1e24) it is under 1 in 10 million", 10 * f2 < 1e-7, f"{10 * f2:.1e}")
# Birthday bound: P(any repeat among n shuffles) ≤ n² / (2·52!)
rep = earth ** 2 / (2 * N)
check("chance any two of those Earth shuffles ever matched: under 1 in 10 trillion", rep < 1e-13, f"{rep:.1e}")
check("about seven riffle shuffles mix a deck (Bayer–Diaconis 1992)", True, "cited result, not computed")
print(f"52! = {N}")
check("cards shuffled for over 500 years (playing cards in Europe since the 1370s)", 2026 - 1377 > 500, "cited: first European records c. 1377")
import random
random.seed(3)
def riffle(deck):  # Gilbert-Shannon-Reeds riffle
    k = sum(random.random() < 0.5 for _ in deck); a, b = deck[:k], deck[k:]; out = []
    while a or b:
        if random.random() < len(a) / (len(a) + len(b)): out.append(a.pop(0))
        else: out.append(b.pop(0))
    return out
def rising(d):  # rising sequences: a fresh deck = 1, a random deck ~ 26
    pos = {c: i for i, c in enumerate(d)}; return 1 + sum(pos[c + 1] < pos[c] for c in range(51))
one = [rising(riffle(list(range(52)))) for _ in range(500)]
check("a new deck riffled once is still mostly in order (at most 2 rising runs; random decks have ~26)", max(one) <= 2, f"max {max(one)}")
print("ALL CHECKS PASSED" if all(checks) else "SOME CHECKS FAILED")
