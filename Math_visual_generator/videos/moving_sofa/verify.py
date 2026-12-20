"""Check every claim the moving_sofa narration states. Prints PASS/FAIL per claim.

Sources (fact-checked 2026-12-20):
- Moser 1966 posed the problem; Hammersley 1968 sofa = pi/2 + 2/pi, upper bound 2*sqrt(2).
- Gerver 1992, "On moving a sofa around a corner": 18 boundary sections, area 2.21953166...
- Kallus & Romik 2018 (Adv. Math.), computer-assisted upper bound 2.37.
- Baek, "Optimality of Gerver's sofa", arXiv:2411.19826 (Nov 2024), 119 pages. Status: a KIAS interview (May 2026)
  says not yet through peer review, broad consensus it's correct. Narration hedges: "experts are still checking".
Hallway width 1 m, so areas read in square metres.
"""
import math

import numpy as np

ok = True


def check(name, cond, detail=""):
    global ok
    ok &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name + (f"  ({detail})" if detail else ""))


GERVER = 2.21953166
HALF = math.pi / 2


def hamm(g):  # half circle split by a gap g, gap filled by a 1-high block, minus a half-disc bite of radius g/2
    return HALF + g * 1 - math.pi * (g / 2) ** 2 / 2


G_BEST = 4 / math.pi
HAMM = hamm(G_BEST)

check("square = one square metre", 1 * 1 == 1)
check("Gerver ~ 'about two point two'", round(GERVER, 1) == 2.2, f"{GERVER}")
check("Gerver > twice the square", GERVER > 2)
check("half circle ~ 1.57", round(HALF, 2) == 1.57, f"{HALF:.4f}")
check("half circle > square", HALF > 1)
check("best gap = 4/pi maximises the bitten sofa",
      all(hamm(G_BEST) >= hamm(G_BEST + d) for d in (-0.3, -0.05, 0.05, 0.3)), f"gap {G_BEST:.3f} m")
check("bitten sofa = pi/2 + 2/pi ~ 'about two point two one'",
      abs(HAMM - (HALF + 2 / math.pi)) < 1e-12 and round(HAMM, 2) == 2.21, f"{HAMM:.4f}")
check("bite grows faster than block (quadratic vs linear): wider gap past 4/pi loses area",
      hamm(G_BEST * 1.5) < HAMM)
check("bitten sofa keeps 'half the block' (best bite = exactly half the block)",
      abs(math.pi * (G_BEST / 2) ** 2 / 2 - 0.5 * G_BEST) < 1e-12, f"bite {math.pi*(G_BEST/2)**2/2:.3f} of block {G_BEST:.3f}")
check("Gerver = 'two point two one nine'", math.floor(GERVER * 1000) / 1000 == 2.219)
gain_cm2 = (GERVER - HAMM) * 1e4
check("Gerver beats it by about a phone (7.5 x 16 cm = 120 cm2, within 25%)",
      abs(gain_cm2 - 120) / 120 < 0.25, f"{gain_cm2:.0f} cm2")
check("upper bound 2018 = 2.37 > Gerver (gap open before Baek)", 2.37 > GERVER)
check("1966 to 2024 = 58 years (description only)", 2024 - 1966 == 58)


# Half circle (radius 1) turns by pivoting on the inside corner. Hallway: outer walls y=0 and x=1, inner corner (0,1).
def in_hall(x, y, eps=1e-9):
    return (x <= 1 + eps) & (y >= -eps) & ((y <= 1 + eps) | (x >= -eps))


r = np.sqrt(np.random.default_rng(0).random(20000))
a = np.random.default_rng(1).random(20000) * math.pi
good = True
for phi in np.linspace(0, math.pi / 2, 91):          # flat side on the inner wall, rotating about (0,1)
    ang = -a + phi                                     # half disc below the flat side, turning toward x>0
    good &= bool(in_hall(r * np.cos(ang), 1 + r * np.sin(ang)).all())
check("half circle pivots around the inside corner and stays in the hallway", good)

# A 1 x L box with L > 1 jams: no tilted placement (1..89 deg) fits inside the hallway (dense points of the box,
# so the inner corner can't poke in), and untilted it can't enter the 1 m wide second leg lengthwise. Grid search.
L = 1.05
u, v = np.meshgrid(np.linspace(0, L, 25), np.linspace(0, 1, 25))
pts = np.stack([u.ravel(), v.ravel()], 1)
fits = None
for th in np.radians(np.linspace(1, 89, 177)):
    c, s = math.cos(th), math.sin(th)
    q = pts @ np.array([[c, s], [-s, c]])
    for x0 in np.linspace(-3, 2, 251):
        for y0 in np.linspace(-1, 3, 201):
            if in_hall(q[:, 0] + x0, q[:, 1] + y0).all():
                fits = (round(math.degrees(th), 1), round(x0, 2), round(y0, 2))
                break
        if fits:
            break
    if fits:
        break
check(f"a 1 x {L} box can't tilt anywhere in the hallway (jams)", not fits, str(fits))

print("ALL PASS" if ok else "SOME FAIL")
