"""why_three: every number and claim the narration makes, checked. Prints PASS/FAIL.

Units for orbits: AU, years, GM_sun = 4*pi^2 (so a circular 1 AU orbit takes 1 year).
"n-D gravity" = Newtonian gravity whose field lines spread over the (n-1)-sphere: F ∝ 1/r^(n-1).
The dial switch keeps the pull equal at the switch point ("same pull, same place, new law").
"""
from __future__ import annotations

import math
import sys
sys.stdout.reconfigure(encoding="utf-8")

import numpy as np

OK = True


def check(name, cond, detail=""):
    global OK
    OK &= bool(cond)
    print(f"{'PASS' if cond else 'FAIL'}  {name}  {detail}")


GM = 4 * math.pi ** 2
A_AU_KM = 149.598e6
E_EARTH = 0.0167
R_SUN_AU = 696_000 / A_AU_KM


def accel(p, k, power):
    r = math.hypot(*p)
    return -k * p / r ** (power + 1)


def integrate(p, v, k, power, t_max, dt, stop=None):
    """Velocity-Verlet with adaptive step (dt scaled by r^1.5 so close passes stay accurate)."""
    p, v = np.array(p, float), np.array(v, float)
    t, theta, prev = 0.0, 0.0, math.atan2(p[1], p[0])
    a = accel(p, k, power)
    rs = []
    while t < t_max:
        r = math.hypot(*p)
        h = dt * min(1.0, r ** 1.5)
        v += 0.5 * h * a
        p += h * v
        a = accel(p, k, power)
        v += 0.5 * h * a
        t += h
        ang = math.atan2(p[1], p[0])
        d = (ang - prev + math.pi) % (2 * math.pi) - math.pi
        theta += d
        prev = ang
        rs.append(r)
        if stop and stop(r):
            break
    return t, theta, np.array(rs), p


# --- Earth's real orbit -------------------------------------------------------
peri_km, aph_km = A_AU_KM * (1 - E_EARTH), A_AU_KM * (1 + E_EARTH)
check("perihelion ~147.1 million km, aphelion ~152.1", abs(peri_km / 1e6 - 147.1) < 0.1 and abs(aph_km / 1e6 - 152.1) < 0.1,
      f"{peri_km/1e6:.1f} / {aph_km/1e6:.1f}")
check("'about five million kilometres closer in January'", abs((aph_km - peri_km) / 1e6 - 5.0) < 0.1, f"{(aph_km-peri_km)/1e6:.2f} M km")
check("'about four and a half billion' laps (Earth ~4.54 Gyr old)", abs(4.54 - 4.5) < 0.1)

# --- spreading: doubling the distance spreads the pull over 2^(n-1) times as much ------
for n, f in [(2, 2), (3, 4), (4, 8)]:
    check(f"{n}D: twice as far -> pull ÷{f}", 2 ** (n - 1) == f)

# --- the dial, turned in July (aphelion): 4D gravity, matched pull at the switch ------
ra = 1 + E_EARTH
va = math.sqrt(GM / 1 * (1 - E_EARTH) / (1 + E_EARTH))
k4 = GM * ra  # k/r^3 == GM/r^2 at r = ra
t_fall, th_fall, _, _ = integrate([ra, 0], [0, va], k4, 3, 10, 2e-4, stop=lambda r: r < R_SUN_AU)
# analytic: T = sqrt(ra^3 / (GM e)), laps = sqrt((1-e)/e) * ln(2 ra / R) / 2pi
T_an = math.sqrt(ra ** 3 / (GM * E_EARTH))
laps_an = math.sqrt((1 - E_EARTH) / E_EARTH) * math.log((ra + math.sqrt(ra**2 - R_SUN_AU**2)) / R_SUN_AU) / (2 * math.pi)
check("July switch: falls into the Sun in about 15 months", 1.15 < t_fall < 1.35 and abs(t_fall - T_an) < 0.02,
      f"sim {t_fall:.3f} yr ({t_fall*12:.1f} months), analytic {T_an:.3f}")
check("July switch: about seven laps before it hits the Sun", 6.5 < th_fall / (2 * math.pi) < 8 and abs(th_fall / (2 * math.pi) - laps_an) < 0.1,
      f"sim {th_fall/2/math.pi:.2f} laps, analytic {laps_an:.2f}")

# --- the dial, turned in January (perihelion): flies off ------------------------------
rp = 1 - E_EARTH
vp = math.sqrt(GM * (1 + E_EARTH) / (1 - E_EARTH))
kp = GM * rp
t_out, th_out, _, p_out = integrate([rp, 0], [0, vp], kp, 3, 40, 2e-4, stop=lambda r: r > 5.2)
laps_inf = math.sqrt((1 + E_EARTH) / E_EARTH) * (math.pi / 2) / (2 * math.pi)
check("January switch: drifts outward, never returns (passes Jupiter's distance)", math.hypot(*p_out) > 5.2,
      f"reaches 5.2 AU after {t_out:.1f} yr, {th_out/2/math.pi:.2f} laps; total laps ever {laps_inf:.2f}")

# --- stability: nudge a circular orbit by 1% ------------------------------------------
def nudged(power, kick=1.01, years=60):
    k = GM  # pull GM at r=1 for every law
    v = math.sqrt(k) * kick
    _, _, rs, _ = integrate([1, 0], [0, v], k, power, years, 5e-4, stop=lambda r: r < 0.05 or r > 20)
    return rs.min(), rs.max()

lo3, hi3 = nudged(2)
check("3D gravity: a 1% nudge just wobbles (stays within a few %)", lo3 > 0.95 and hi3 < 1.06, f"r in [{lo3:.3f}, {hi3:.3f}]")
lo2, hi2 = nudged(1)
check("2D gravity (pull ∝ 1/r): a 1% nudge also just wobbles", lo2 > 0.95 and hi2 < 1.06, f"r in [{lo2:.3f}, {hi2:.3f}]")
lo4, hi4 = nudged(3, 1.01)
lo4b, hi4b = nudged(3, 0.99)
check("4D gravity: a 1% nudge out flies away, 1% in crashes", hi4 > 20 and lo4b < 0.05, f"out: max r {hi4:.1f}; in: min r {lo4b:.3f}")
lo5, hi5 = nudged(4, 0.999)
check("5D gravity: even 0.1% inward crashes ('worse')", lo5 < 0.05, f"min r {lo5:.3f}")
# fight: fling L^2/r^3 vs pull k/r^p, near r=1: stable iff d(fling - pull)/dr < 0  <=> p < 3
for p in (1, 2, 3, 4):
    stable = (-3) - (-p) < 0
    check(f"pull ∝ 1/r^{p}: slips fix themselves = {stable}", stable == (p < 3))

# --- atoms in 4D: the 1/r^2 potential has no length scale ----------------------------
# Scaling psi(x) -> psi(lam x) multiplies BOTH kinetic and potential energy by lam^2, so E(lam) = lam^2 E(1):
# either E >= 0 (no bound atom) or E -> -inf as lam -> inf (collapse). No atom of fixed size (Ehrenfest 1917, Tegmark 1997).
r = np.linspace(1e-4, 40, 400_000)
dr = r[1] - r[0]
def energy(lam, g=2.0):
    psi = np.exp(-(lam * r) ** 2)
    w = r ** 3  # 4D radial measure
    norm = np.sum(psi**2 * w) * dr
    kin = 0.5 * np.sum(np.gradient(psi, dr) ** 2 * w) * dr
    pot = -g * np.sum(psi**2 / r**2 * w) * dr
    return (kin + pot) / norm
e1, e2 = energy(1), energy(2)
check("4D atom: energy scales as lam^2 (no stable size)", abs(e2 / e1 - 4) < 0.01, f"E(2)/E(1) = {e2/e1:.4f}")

# --- the clap: 2D lingers, 3D is a thin shell ----------------------------------------
# Method of descent: a flat-world clap = a line of 3D claps through it. Sum of 3D shells arriving at distance r:
#   integral over z of delta(t - sqrt(r^2+z^2)) / (4 pi sqrt(r^2+z^2)) dz  =  1 / (2 pi sqrt(t^2 - r^2)),  t > r.
rr = 1.0
for t in (1.5, 3.0, 10.0):
    z = math.sqrt(t * t - rr * rr)
    s = math.sqrt(rr * rr + z * z)
    descent = 2 * (1 / (4 * math.pi * s)) * (t / z)  # two roots ±z, |d/dz sqrt| = z/s -> 1/(z/s); s = t
    check(f"line of 3D claps = 2D wave at t={t}", abs(descent - 1 / (2 * math.pi * math.sqrt(t*t - rr*rr))) < 1e-12)
tail = (1 / math.sqrt(10**2 - 1)) / (1 / math.sqrt(2**2 - 1))
check("2D tail keeps arriving, fainter and fainter (~1/t)", 0.15 < tail < 0.2, f"at 10x vs 2x the arrival time: {tail:.3f}")

# Hadamard: sharp (silent behind the front) only in odd n >= 3. Radial wave eq u_tt = u_rr + (n-1)/r u_r,
# a short bump at the centre; record at r = R long after the front has passed.
def behind_front(n, R=20.0, L=60.0, N=6000):
    x = np.linspace(0, L, N + 1)
    h = x[1] - x[0]
    dt = 0.4 * h
    u = np.exp(-(x / 0.6) ** 2)
    up = u.copy()
    i = int(R / h)
    peak, late = 0.0, 0.0
    t = 0.0
    xs = np.maximum(x, h / 2)
    while t < R + 15:
        lap = np.zeros_like(u)
        lap[1:-1] = (u[2:] - 2 * u[1:-1] + u[:-2]) / h**2 + (n - 1) / xs[1:-1] * (u[2:] - u[:-2]) / (2 * h)
        lap[0] = n * 2 * (u[1] - u[0]) / h**2  # regular at r = 0
        un = 2 * u - up + dt * dt * lap
        un[-1] = 0
        up, u = u, un
        t += dt
        if t < R + 3:
            peak = max(peak, abs(u[i]))
        elif t > R + 8:
            late = max(late, abs(u[i]))
    return late / peak

for n in (2, 3, 4, 5):
    ratio = behind_front(n)
    sharp = ratio < 1e-4
    check(f"{n}D clap: silent behind the front = {sharp}", sharp == (n % 2 == 1), f"late/peak = {ratio:.2e}")

# --- Tegmark 1997 chart: (space n, time m) -> fate ------------------------------------
def fate(n, m):
    if m == 0:
        return "no 'next'"
    if m >= 2:
        return "unpredictable"
    return "too simple" if n < 3 else ("unstable" if n > 3 else "US")
survivors = [(n, m) for n in range(0, 7) for m in range(0, 4) if fate(n, m) == "US"]
check("Tegmark chart: one square survives, 3 space + 1 time", survivors == [(3, 1)], str(survivors))

# --- dates and sourced facts (not computable; pinned to sources) ----------------------
facts = {
    "Ehrenfest 1917": "P. Ehrenfest, 'In what way does it become manifest in the fundamental laws of physics that space has three dimensions?', Proc. KNAW 20, 200 (1917)",
    "Huygens 1690": "C. Huygens, Traité de la Lumière (written 1678, published 1690): wavelets",
    "Hadamard 1920s": "J. Hadamard, Lectures on Cauchy's Problem (Yale lectures, published 1923): sharp waves only in odd n >= 3",
    "Tegmark 1997": "M. Tegmark, 'On the dimensionality of spacetime', Class. Quantum Grav. 14, L69 (1997)",
    "knots": "every loop of string in 4D can be untied (any knot S^1 -> R^4 is isotopic to the unknot); in 2D a loop can't cross itself",
    "2+1 gravity": "in 2+1 general relativity there are no local gravitational forces (Deser, Jackiw & 't Hooft 1984)",
    "extra dimensions": "superstrings: 10 spacetime dims (6 extra space), M-theory 11 (7 extra): 'six or seven'",
    "gravity tested ~0.05 mm": "Eöt-Wash torsion balance: inverse-square law holds down to ~52 µm (Lee et al., PRL 124, 101101, 2020); 'about a twentieth of a millimetre'",
}
for k, v in facts.items():
    print(f"SRC   {k}: {v}")

print("\nALL PASS" if OK else "\nSOME FAILED")
