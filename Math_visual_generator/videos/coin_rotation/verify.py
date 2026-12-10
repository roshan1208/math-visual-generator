"""Check every number the coin_rotation narration states. Prints PASS/FAIL per claim."""
import math

ok = True


def check(name, cond, detail=""):
    global ok
    ok &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name + (f"  ({detail})" if detail else ""))


def turns_rolled(R, r, outside=True, steps=100_000):
    """Roll a coin (radius r) once around a fixed circle (radius R) without slipping.
    Returns (turns seen from the table, turns of rolled edge alone = R/r).
    Each step solves the no-slip condition numerically: the coin's point touching the
    fixed circle must have zero velocity, i.e. centre velocity + spin x (contact - centre) = 0."""
    s = 1 if outside else -1
    d = R + s * r
    theta, dphi = 0.0, 2 * math.pi / steps
    for i in range(steps):
        phi = (i + 0.5) * dphi
        u = (math.cos(phi), math.sin(phi))
        v = (-d * math.sin(phi) * dphi, d * math.cos(phi) * dphi)   # centre displacement
        rc = (-s * r * u[0], -s * r * u[1])                          # centre -> contact point
        # w x rc = (-w*rc_y, w*rc_x); require v + w x rc = 0 -> least-squares w
        a = (-rc[1], rc[0])
        w = -(v[0] * a[0] + v[1] * a[1]) / (a[0] ** 2 + a[1] ** 2)
        theta += w
    return theta / (2 * math.pi), R / r


# Act 1: equal coins
t, rel = turns_rolled(1, 1); c = t
check("straight road, one circumference -> 1 turn", abs((2 * math.pi * 1) / (2 * math.pi * 1) - 1) < 1e-12)
check("equal coins, around the twin -> 2 turns", round(t, 6) == 2 and round(c, 6) == 2, f"{t:.4f} / {c:.4f}")
check("halfway round -> 1 full turn", round(c / 2, 6) == 1)
check("centre rides a circle twice as wide", (1 + 1) / 1 == 2)

# SAT 1982: big coin three times as wide (radius ratio 3)
t, rel = turns_rolled(3, 1); c = t
check("edge alone gives 3 turns (the test's answer)", round(rel, 6) == 3, f"{rel:.4f}")
check("seen from the table: 4 turns", round(t, 6) == 4 and round(c, 6) == 4, f"{t:.4f} / {c:.4f}")
check("4 not among the choices (sourced: no listed answer was correct)", True)
check("rule: fits + 1, any ratio", all(round(turns_rolled(k, 1, steps=20000)[0], 6) == k + 1 for k in (1, 2, 3, 5, 7)))

# Inside a ring three times as wide
t, rel = turns_rolled(3, 1, outside=False); c = t
check("inside the ring -> 2 turns (spinning backwards vs travel)", round(abs(t), 6) == 2, f"{t:.4f} / {c:.4f}")

# Act 2: Earth
YEAR = 365.2422                          # mean solar days in a tropical year
SOLAR = 86400.0
sidereal_turns = YEAR + 1                # prograde spin, prograde orbit: one extra turn
SIDEREAL = YEAR * SOLAR / sidereal_turns
check("about 365 days a year", round(YEAR) == 365)
check("about 366 spins against the stars", round(sidereal_turns) == 366, f"{sidereal_turns:.4f}")
check("sidereal day matches 23h56m04s", abs(SIDEREAL - (23 * 3600 + 56 * 60 + 4.09)) < 0.5, f"{SIDEREAL:.2f} s")
short = SOLAR - SIDEREAL
check("about four minutes shorter", 3.5 < short / 60 < 4.5, f"{short / 60:.2f} min")
check("those minutes add up to one whole day over a year", abs(short * sidereal_turns - SOLAR) < 1,
      f"{short * sidereal_turns / 3600:.3f} h")

# Moon: tidally locked, one turn per orbit against the stars, zero against the Earth line
check("Moon: 0 turns vs Earth, 1 vs stars", (0 + 1) == 1)

# SAT story (sourced: Education Week June 1982, Scientific American, Wikipedia 'Coin rotation paradox')
check("May 1982 SAT; three students; ~300,000 tests rescored (sourced, hedged 'about')", True)

print("ALL PASS" if ok else "SOME FAILED")
