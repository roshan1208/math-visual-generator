"""lagrange_points: every number and physics claim the narration makes, checked. Prints PASS/FAIL per claim.

Model: circular restricted three-body problem (CR3BP), rotating frame, units G = M1 + M2 = a = 1, n = 1.
Effective potential (the "landscape"): Phi = -(1-mu)/r1 - mu/r2 - (x^2 + y^2)/2.
Sources for the non-computed facts are listed in SOURCES at the bottom (also used in UPLOAD.md).
"""
import math
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

ok_all = True


def check(name, cond, detail=""):
    global ok_all
    ok_all &= bool(cond)
    print(f"{'PASS' if cond else 'FAIL'}  {name}  {detail}")


# ---------- constants (IAU / JPL) ----------
AU = 149_597_870.7          # km
GM_SUN = 1.32712440018e20   # m^3/s^2
GM_EARTH = 3.986004418e14
GM_MOON = 4.9048695e12
MOON_DIST = 384_400         # km, mean Earth-Moon distance
YEAR = 365.256              # sidereal year, days
MERCURY_P, MARS_P = 87.969, 686.98  # sidereal periods, days
M_SUN, M_JUP = 1.98847e30, 1.89813e27       # kg
M_PLUTO, M_CHARON = 1.303e22, 1.586e21      # kg (New Horizons, NASA fact sheet)


def lagrange(mu):
    """x positions of L1, L2, L3 (barycentric; Sun at -mu, Earth at 1-mu) and L4 (x, y)."""
    def fx(x):  # d(Omega)/dx on the axis, Omega = -Phi
        r1, r2 = x + mu, x - 1 + mu
        return x - (1 - mu) * r1 / abs(r1) ** 3 - mu * r2 / abs(r2) ** 3
    e = 1 - mu
    L1 = brentq(fx, -mu + 1e-9, e - 1e-12)
    L2 = brentq(fx, e + 1e-12, 2.0)
    L3 = brentq(fx, -2.0, -mu - 1e-9)
    L4 = (0.5 - mu, math.sqrt(3) / 2)
    return L1, L2, L3, L4


def hessian_phi(mu, x, y):
    """Hessian of Phi (the landscape height) at (x, y)."""
    r1 = math.hypot(x + mu, y); r2 = math.hypot(x - 1 + mu, y)
    a1, a2 = (1 - mu) / r1 ** 3, mu / r2 ** 3
    b1, b2 = 3 * (1 - mu) / r1 ** 5, 3 * mu / r2 ** 5
    Oxx = 1 - a1 - a2 + b1 * (x + mu) ** 2 + b2 * (x - 1 + mu) ** 2
    Oyy = 1 - a1 - a2 + b1 * y ** 2 + b2 * y ** 2
    Oxy = b1 * (x + mu) * y + b2 * (x - 1 + mu) * y
    return -np.array([[Oxx, Oxy], [Oxy, Oyy]])  # Phi = -Omega


def linear_eigs(mu, x, y):
    """Eigenvalues of the linearised rotating-frame dynamics (with Coriolis) at an equilibrium."""
    H = hessian_phi(mu, x, y)
    A = np.zeros((4, 4))
    A[0, 2] = A[1, 3] = 1
    A[2:, :2] = -H
    A[2, 3], A[3, 2] = 2, -2      # Coriolis: x'' = 2y' - dPhi/dx, y'' = -2x' - dPhi/dy
    return np.linalg.eigvals(A)


# ---------- the Sun-Earth system ----------
mu_SE = (GM_EARTH + GM_MOON) / (GM_SUN + GM_EARTH + GM_MOON)
L1, L2, L3, L4 = lagrange(mu_SE)
earth = 1 - mu_SE
d1, d2 = (earth - L1) * AU, (L2 - earth) * AU
print(f"mu(Sun, Earth+Moon) = {mu_SE:.4e}; L1 {d1:,.0f} km, L2 {d2:,.0f} km from Earth")
check("L1 'about one and a half million km from Earth'", 1.4e6 < d1 < 1.6e6, f"{d1/1e6:.3f} million km")
check("L2 'about one and a half million km from Earth'", 1.4e6 < d2 < 1.6e6, f"{d2/1e6:.3f} million km")
check("'about four times farther than the Moon'", 3.6 < d2 / MOON_DIST < 4.2, f"{d1/MOON_DIST:.2f}x / {d2/MOON_DIST:.2f}x")
check("on screen: 'to the Sun, 100x farther' than Earth-L1", 95 < AU / d1 < 105, f"{AU/d1:.1f}x")
check("on screen: Sun-Earth ratio ~329,000 (ruler tick)", abs((1 - mu_SE) / mu_SE - 328_900) < 500, f"{(1-mu_SE)/mu_SE:,.0f}")
check("on screen: L1 alone 360 days, L2 alone 371 days", round((L1 + mu_SE) ** 1.5 / math.sqrt(1 - mu_SE) * YEAR) == 360
      and round((L2 + mu_SE) ** 1.5 / math.sqrt(1 - mu_SE) * YEAR) == 371)
check("'Mercury makes about four laps while we make one'", 3.9 < YEAR / MERCURY_P < 4.3, f"{YEAR/MERCURY_P:.2f}")
check("'Mars needs nearly two years'", 1.8 < MARS_P / YEAR < 2.0, f"{MARS_P/YEAR:.2f} years")

# force balance: at L1 Earth's pull points away from the Sun; at L2 it points toward the Sun; both make the
# orbital period exactly one year (that is what an equilibrium of the rotating frame means: n = 1).
for name, x in (("L1", L1), ("L2", L2), ("L3", L3)):
    r_sun, r_e = x + mu_SE, x - earth
    g = -(1 - mu_SE) * r_sun / abs(r_sun) ** 3 - mu_SE * r_e / abs(r_e) ** 3  # total gravity, x-component
    period = 2 * math.pi * math.sqrt(abs(x) / abs(g)) / (2 * math.pi) * YEAR  # circular period needed
    sun_alone = (abs(r_sun) ** 1.5) * YEAR / math.sqrt(1 - mu_SE)
    earth_dir = "outward" if (-r_e) * (1 if x > -mu_SE else -1) > 0 else "inward"
    check(f"{name}: gravity gives exactly a one-year lap", abs(period - YEAR) < 1e-6,
          f"needed {period:.6f} d; Sun alone would give {sun_alone:.2f} d; Earth's pull {earth_dir}")
check("L1 alone would be faster than a year ('race ahead')",
      (L1 + mu_SE) ** 1.5 / math.sqrt(1 - mu_SE) < 1)
check("L2 alone would be slower than a year ('fall behind')",
      (L2 + mu_SE) ** 1.5 / math.sqrt(1 - mu_SE) > 1)
check("L3 is exactly opposite Earth, across the Sun", L3 < -mu_SE)

# L4/L5: equilateral triangle, 60 degrees ahead/behind
ang = math.degrees(math.atan2(L4[1], L4[0] + mu_SE))
check("L4 is 60 degrees ahead of Earth (seen from the Sun)", abs(ang - 60) < 1e-9, f"{ang:.6f} deg")
rs, re_ = math.hypot(L4[0] + mu_SE, L4[1]), math.hypot(L4[0] - earth, L4[1])
check("L4 is equally far from Sun and Earth (triangle)", abs(rs - 1) < 1e-12 and abs(re_ - 1) < 1e-12)

# landscape shape: L1-L3 are saddles (passes), L4/L5 are maxima (hilltops)
for mu in (mu_SE, 0.01, 0.02):
    a, b, c, d = lagrange(mu)
    kinds = []
    for (x, y) in ((a, 0), (b, 0), (c, 0)):
        ev = np.linalg.eigvalsh(hessian_phi(mu, x, y))
        kinds.append("saddle" if ev[0] < 0 < ev[1] else "?")
    ev4 = np.linalg.eigvalsh(hessian_phi(mu, *d))
    kinds.append("hilltop" if ev4[1] < 0 else "?")
    check(f"mu={mu:.3g}: L1, L2, L3 saddles; L4 hilltop", kinds == ["saddle"] * 3 + ["hilltop"], str(kinds))
# at L1 the pass falls away toward the Sun and toward Earth (along the axis) and rises sideways
H = hessian_phi(mu_SE, L1, 0)
check("L1 pass: downhill toward Sun and Earth, uphill sideways", H[0, 0] < 0 < H[1, 1])

# instability of the passes, and the doubling time of a small error near L2
ev = linear_eigs(mu_SE, L2, 0)
lam = max(ev.real)
doubling = math.log(2) / lam * YEAR / (2 * math.pi)
check("L2 is unstable even with Coriolis", lam > 0, f"growth rate {lam:.3f} n")
check("a small error near L2 doubles 'about every two to three weeks'", 14 < doubling < 21, f"{doubling:.1f} days")
for mu in np.linspace(1e-6, 0.49, 60):
    a, b, c, _ = lagrange(mu)
    if not all(max(linear_eigs(mu, x, 0).real) > 1e-9 for x in (a, b, c)):
        check("passes unstable for every mass ratio", False, f"mu={mu}")
        break
else:
    check("passes (L1-L3) unstable for every mass ratio ('spin can never save a pass')", True)

# L4: hilltop, yet stable with Coriolis, iff mu < mu_c (Gascheau 1843 / Routh 1875)
mu_c = (1 - math.sqrt(23 / 27)) / 2
ratio_c = (1 - mu_c) / mu_c
check("critical ratio 24.96 ('about twenty-five')", abs(ratio_c - 24.96) < 0.005, f"{ratio_c:.4f}")
for mu, want in ((mu_c * 0.98, True), (mu_c * 1.02, False), (mu_SE, True)):
    stable = max(linear_eigs(mu, *lagrange(mu)[3]).real) < 1e-9
    check(f"L4 linear stability at mu={mu:.5f} is {want}", stable == want)
# "the more evenly matched, the sharper the hilltop": curvature (det of Hessian) = 27/4 mu(1-mu) / ... grows with mu
dets = [np.linalg.det(hessian_phi(m, *lagrange(m)[3])) for m in (0.001, 0.01, 0.03, 0.1, 0.3)]
check("hilltop gets sharper as the pair gets more even", all(np.diff(dets) > 0), str(np.round(dets, 4)))

pc = M_PLUTO / M_CHARON
sj = M_SUN / M_JUP
check("Pluto : Charon 'only about eight to one'", 7.8 < pc < 8.6, f"{pc:.2f}")
check("Pluto-Charon is below 24.96 -> L4/L5 unstable", pc < ratio_c)
check("Sun : Jupiter 'about a thousand to one'", 1000 < sj < 1100, f"{sj:.1f}")

# a nudged craft at L4 loops around the hilltop (shown with an exaggerated mu, as on screen)
for mu in (0.01, mu_SE):
    x4, y4 = lagrange(mu)[3]

    def f(t, s):
        x, y, vx, vy = s
        r1 = math.hypot(x + mu, y) ** 3; r2 = math.hypot(x - 1 + mu, y) ** 3
        ax = x - (1 - mu) * (x + mu) / r1 - mu * (x - 1 + mu) / r2 + 2 * vy
        ay = y - (1 - mu) * y / r1 - mu * y / r2 - 2 * vx
        return [vx, vy, ax, ay]
    nud = 0.15 * math.sqrt(mu)  # a small nudge (tadpole region scales as sqrt(mu))
    s0 = [x4 + nud, y4 + nud / 2, 0, 0]
    T3 = 3 * 2 * math.pi / math.sqrt(27 * mu / 4)  # three slow loops
    sol = solve_ivp(f, [0, T3], s0, rtol=1e-10, atol=1e-12, max_step=0.5)
    th = np.degrees(np.arctan2(sol.y[1], sol.y[0]))
    r = np.hypot(sol.y[0], sol.y[1])
    crossings = np.sum(np.diff(np.sign(th - 60)) != 0)
    check(f"mu={mu:.3g}: nudged craft loops around L4 (3 slow loops), never leaves", 
          th.min() > 5 and th.max() < 175 and abs(r - 1).max() < 0.2 and crossings >= 5,
          f"angle {th.min():.0f}-{th.max():.0f} deg, r {r.min():.3f}-{r.max():.3f}, {crossings} passes of L4")
    # with the Coriolis term removed it rolls straight off the hill
    def g(t, s):
        x, y, vx, vy = s
        a = f(t, s)
        return [vx, vy, a[2] - 2 * vy, a[3] + 2 * vx]
    sol2 = solve_ivp(g, [0, 2 * math.pi * 10], s0, rtol=1e-10, atol=1e-12)
    dev2 = np.hypot(sol2.y[0] - x4, sol2.y[1] - y4)
    check(f"mu={mu:.3g}: without the spin's sideways push it slides off", dev2.max() > 0.3, f"{dev2.max():.2f} a")

# Jupiter: small-amplitude loop (libration) period ~ T_J / sqrt(27 mu / 4)
T_J = 11.862
mu_J = M_JUP / (M_SUN + M_JUP)
T_lib = T_J / math.sqrt(27 * mu_J / 4)
check("one slow loop takes 'about a hundred and fifty years'", 140 < T_lib < 160, f"{T_lib:.0f} years")

print()
print("Sourced facts (not computed):")
SOURCES = [
    ("Webb (JWST) orbits near Sun-Earth L2, arrived 24 Jan 2022; largest telescope ever launched (6.5 m mirror)",
     "https://science.nasa.gov/mission/webb/orbit/ ; https://www.esa.int/Science_Exploration/Space_Science/Webb/Webb_has_arrived_at_L2"),
    ("Webb station-keeping burns nominally every 42 days ('about every six weeks')",
     "https://jwst-docs.stsci.edu/jwst-observatory-characteristics/jwst-orbit"),
    ("Lagrange's 1772 prize essay (Essai sur le probleme des trois corps) gives all five; Euler had L1-L3 (1767)",
     "https://en.wikipedia.org/wiki/Lagrange_point#History"),
    ("First Trojan: 588 Achilles, 22 Feb 1906 (Max Wolf), ~60 deg ahead of Jupiter (L4); 617 Patroclus at L5, Oct 1906 (Kopff)",
     "https://www.astronomy.com/today-in-the-history-of-astronomy/feb-22-1906-the-first-trojan-found/ ; https://en.wikipedia.org/wiki/588_Achilles"),
    ("More than 15,000 Jupiter Trojans known (MPC, 2025)",
     "https://en.wikipedia.org/wiki/Jupiter_trojan ; https://www.livescience.com/space/asteroids/rubin-observatory-finds-ultra-rare-asteroids-from-the-solar-systems-youth-trailing-neptune-around-the-sun"),
    ("Critical mass ratio 24.96 (mu = 0.0385): Gascheau 1843, Routh 1875 ('Routh's critical ratio')",
     "Routh, Proc. London Math. Soc. 6 (1875) 86-97; Szebehely, Theory of Orbits (1967) sec. 5.5"),
    ("Coriolis effect named after Gaspard-Gustave de Coriolis (1835); it sets the sense of hurricane rotation",
     "https://www.noaa.gov/jetstream/global/global-atmospheric-circulations/coriolis-force (NOAA JetStream)"),
    ("Gyroscopic (Coriolis) forces can stabilise a maximum but never a saddle with one unstable direction (Kelvin-Tait-Chetaev)",
     "Thomson & Tait, Treatise on Natural Philosophy (1879); Chetaev (1961)"),
    ("Trojans were probably captured early in Solar System history ('may have been parked since the planets formed')",
     "Morbidelli et al., Nature 435, 462 (2005)"),
]
for claim, src in SOURCES:
    print(f"  - {claim}\n      {src}")
print("\nALL PASS" if ok_all else "\nSOME FAILED")
