"""Check every number the Monty Hall narration states. Prints PASS/FAIL per claim."""
import random
from fractions import Fraction as F

ok = True


def check(name, cond, detail=""):
    global ok
    ok &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name + (f"  ({detail})" if detail else ""))


def exact(n_doors: int, host_knows: bool):
    """Exact P(win | stay), P(win | switch), conditioned on the host showing only goats.
    The host opens n-2 of the doors you didn't pick; a knowing host never opens the car."""
    stay = switch = shown_goat = F(0)
    for car in range(n_doors):
        p = F(1, n_doors)  # you pick door 0; car is uniform
        if host_knows:
            shown_goat += p
            stay += p if car == 0 else 0
            switch += p if car != 0 else 0
        else:
            # random host leaves one random other door shut; all opened doors are goats only if
            # the car is yours or is the one left shut
            others = n_doors - 1
            if car == 0:
                shown_goat += p
                stay += p
            else:
                q = p * F(1, others)  # the car is the door he happened to leave shut
                shown_goat += q
                switch += q
    return stay / shown_goat, switch / shown_goat


s, w = exact(3, True)
check("3 doors, knowing host: stay wins 1/3", s == F(1, 3), s)
check("3 doors, knowing host: switch wins 2/3", w == F(2, 3), w)
s, w = exact(3, False)
check("3 doors, random host that happens to show a goat: 50/50", s == w == F(1, 2), (s, w))
check("random host reveals the car 1 time in 3", F(2, 3) * F(1, 2) == F(1, 3))
s, w = exact(100, True)
check("100 doors: host opens 98", 100 - 1 - 1 == 98)
check("100 doors: stay 1/100, switch 99/100", s == F(1, 100) and w == F(99, 100), (s, w))

# the three starting picks walk: car behind door 1; you pick 1, 2 or 3
wins = 0
for pick in (1, 2, 3):
    goats = [d for d in (1, 2, 3) if d not in (pick, 1)]
    other = [d for d in (1, 2, 3) if d != pick and d != goats[0]][0]
    wins += other == 1
    if pick != 1:
        check(f"pick door {pick} (goat): host has exactly one door he can open", len(goats) == 1)
check("walk: switching wins in 2 of the 3 starting picks", wins == 2)


def play(rng, n=3):
    car, pick = rng.randrange(n), rng.randrange(n)
    shut = pick if pick != car else rng.choice([d for d in range(n) if d != pick])
    other = car if pick != car else shut
    return pick == car, other == car


rng = random.Random(29)
games = [play(rng) for _ in range(1000)]
stay_w, sw_w = sum(g[0] for g in games), sum(g[1] for g in games)
check("1,000 games: stay + switch = 1,000 (exactly one wins each game)", stay_w + sw_w == 1000)
check("1,000 games: switcher wins about two in three (640-700)", 640 <= sw_w <= 700, f"seed 29 -> {sw_w}")
print(f"     seed 29 tallies for the scene: stay {stay_w}, switch {sw_w}")

# Historical claims (sourced, not computable; hedged in the narration):
# - 1990, Parade magazine "Ask Marilyn" column, Marilyn vos Savant answered "switch".
# - About 10,000 letters disagreed, nearly 1,000 from people with PhDs (vos Savant's own count,
#   reported by the NYT, 21 Jul 1991). Narration says "thousands", "hundreds signed with PhD".
# - Paul Erdos was unconvinced until shown a computer simulation (Hoffman, "The Man Who Loved Only
#   Numbers", 1998; told by Andrew Vazsonyi). Narration says "the story goes".
print("ALL PASS" if ok else "SOME FAILED")
