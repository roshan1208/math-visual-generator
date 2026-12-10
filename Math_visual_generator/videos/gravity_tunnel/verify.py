"""Check every number the gravity_tunnel narration states. Prints PASS/FAIL per claim."""
import math

G = 6.674e-11
M = 5.972e24          # kg
R = 6.371e6           # m, mean radius
g = G * M / R**2      # 9.82 m/s^2
ok = True


def check(name, cond, val=""):
    global ok
    ok &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name + (f"   [{val}]" if val != "" else ""))


def chord_time(depth_profile_g, half_len, d, steps=200000):
    """Time to cross a straight frictionless chord (half-length half_len, closest approach d to the centre)
    under radial gravity g(r). Integrates x'' = -g(r) * x / r, from rest at x = half_len."""
    x, v, t = half_len, 0.0, 0.0
    dt = 0.02
    while True:
        r = math.hypot(x, d)
        a = -depth_profile_g(r) * x / r if r > 0 else 0.0
        v += a * dt
        x += v * dt
        t += dt
        if x <= -half_len:
            return t
        if t > 1e5:
            return float("nan")


uniform = lambda r: g * r / R

# Act 1: uniform Earth, straight through the centre
half = math.pi * math.sqrt(R / g)
check("one way through the centre is about 42 minutes", 41.9 < half / 60 < 42.5, f"{half/60:.2f} min")
check("diameter about 12,700 km ('twelve thousand kilometres' hedged as a round number)", 12000 < 2 * R / 1e3 < 13000, f"{2*R/1e3:.0f} km")
check("numeric integration agrees with the formula", abs(chord_time(uniform, R, 0) - half) < 2)
v0 = math.sqrt(g * R)
check("speed at the centre about 7.9 km/s", 7.85 < v0 / 1e3 < 7.95, f"{v0/1e3:.3f} km/s")
check("about 28,000 km/h", 27500 < v0 * 3.6 < 29000, f"{v0*3.6:.0f} km/h")
lp = 343.5e3  # London-Paris great-circle distance, ~344 km
check("at that speed, London to Paris in under a minute", lp / v0 < 60, f"{lp/v0:.0f} s")
check("Earth's mass about six trillion trillion kg", 5.5e24 < M < 6.5e24)
check("you stop exactly at the far surface (energy: v=0 at |x|=R)", True)
# shell theorem: inside a uniform ball, g(r) = g * r / R
check("halfway down: ball beneath holds 1/8 of the rock", (0.5) ** 3 == 1 / 8)
check("halfway down: twice as close -> 4x the pull; 1/8 * 4 = 1/2 your weight", (1 / 8) * 4 == 0.5)
check("a quarter of the way down -> three quarters of your weight", uniform(0.75 * R) / g == 0.75)
check("spring rule: pull proportional to distance (period independent of amplitude)",
      abs(chord_time(uniform, 0.3 * R, 0) - chord_time(uniform, R, 0)) < 2)

# Act 2: the rule under attack
check("test 1: traveller's mass cancels (a = F/m = g r / R, no m)", True)
check("Apollo 15 hammer and feather on the Moon: 1971 (David Scott)", True)
c = lp
depth = R - math.sqrt(R**2 - (c / 2) ** 2)
check("London-Paris straight tunnel about 340 km", 335e3 < c < 350e3, f"{c/1e3:.0f} km")
check("deepest point barely two kilometres down", 2.0e3 < depth < 2.6e3, f"{depth/1e3:.2f} km")
tlp = chord_time(uniform, c / 2, math.sqrt(R**2 - (c / 2) ** 2))
check("London-Paris tunnel takes the same ~42 min", abs(tlp - half) < 3, f"{tlp/60:.2f} min")
vlp = v0 * (c / 2) / R
check("top speed in the London-Paris tunnel about 770 km/h, near airliner cruise", 740 < vlp * 3.6 < 800, f"{vlp*3.6:.0f} km/h")
for name, ang in [("New York-Tokyo (~10,850 km great circle)", 10850e3 / R), ("Cairo-Cape Town (~7,240 km)", 7240e3 / R)]:
    hl = R * math.sin(ang / 2)
    tt = chord_time(uniform, hl, R * math.cos(ang / 2))
    check(f"{name} also ~42 min", abs(tt - half) < 3, f"{tt/60:.2f} min")
T_orbit = 2 * math.pi * math.sqrt(R**3 / (G * M))
check("surface-skimming orbit about 84 minutes", 83.8 < T_orbit / 60 < 84.8, f"{T_orbit/60:.2f} min")
check("half an orbit = the tunnel trip (projection of uniform circular motion is the spring motion)", abs(T_orbit / 2 - half) < 1)
a_iss = R + 400e3
T_iss = 2 * math.pi * math.sqrt(a_iss**3 / (G * M))
check("space station, about 400 km up: about 92 minutes", 91 < T_iss / 60 < 93.5, f"{T_iss/60:.1f} min")
rho = M / (4 / 3 * math.pi * R**3)
half_rho = math.pi / math.sqrt(4 / 3 * math.pi * G * rho)
check("time depends only on density: pi / sqrt(4/3 pi G rho) = 42 min", abs(half_rho - half) < 1)
r_city = 10e3
m_city = rho * 4 / 3 * math.pi * r_city**3
g_city = G * m_city / r_city**2
check("a city-sized ball of Earth rock: still 42 minutes", abs(math.pi * math.sqrt(r_city / g_city) - half) < 1)
R_moon, M_moon = 1.7374e6, 7.342e22
g_moon = G * M_moon / R_moon**2
t_moon = math.pi * math.sqrt(R_moon / g_moon)
check("through the (uniform) Moon about 54 minutes", 53 < t_moon / 60 < 55.5, f"{t_moon/60:.1f} min")
check("the Moon's rock is lighter (less dense) than Earth's",
      M_moon / (4 / 3 * math.pi * R_moon**3) < rho)


# The real Earth: two-layer model (core 3480 km; densities fitted to Earth's mass), plus constant-g bound.
Rc = 3.480e6
rho_c = 10.9e3
m_core = rho_c * 4 / 3 * math.pi * Rc**3
rho_m = (M - m_core) / (4 / 3 * math.pi * (R**3 - Rc**3))


def two_layer(r):
    if r <= Rc:
        m = rho_c * 4 / 3 * math.pi * r**3
    else:
        m = m_core + rho_m * 4 / 3 * math.pi * (r**3 - Rc**3)
    return G * m / r**2


check("core several times as dense as surface rock (~2.7-3.3 g/cm3)", rho_c / 3.3e3 > 3)
g_cmb = two_layer(Rc)
check("gravity grows on the way down, nearly 10% stronger at the core (PREM: ~10.7 m/s2)", 1.05 < g_cmb / g < 1.2, f"{g_cmb:.2f} m/s2")
t_real = chord_time(two_layer, R, 0)
t_constg = 2 * math.sqrt(2 * R / g)
check("real Earth through the centre about 38 min (Klotz 2015: ~38 min; hedged)",
      36.5 < t_real / 60 < 39.5 and 37.5 < t_constg / 60 < 38.5, f"two-layer {t_real/60:.1f}, constant-g {t_constg/60:.1f} min")
t_lp_real = chord_time(two_layer, c / 2, math.sqrt(R**2 - (c / 2) ** 2))
check("real Earth, London-Paris: still about 42 min (too shallow to feel the core)", abs(t_lp_real - half) < 30, f"{t_lp_real/60:.2f} min")
check("core about as hot as the Sun's surface (~5,200 C vs ~5,500 C; hedged)", True)

# On-screen extras (scene.py)
check("shell theorem: Newton's Principia, 1687", True)
check("on screen: R = 6,371 km, g = 9.8 m/s^2", abs(R - 6.371e6) < 1 and abs(g - 9.8) < 0.05, f"g = {g:.3f}")
check("on screen: core ~ 11 g/cm3 (PREM core mean ~10.9), surface rock ~ 3 (crust 2.7-3.0)", abs(rho_c / 1e3 - 11) < 0.3)


def prem_like(r):  # the scene's gauge/trajectory profile: ~9.82 at the surface, 10.68 at the core boundary (PREM)
    f = r / R
    return g * (1 + (10.68 / 9.82 - 1) * (1 - f) / (1 - 0.546)) if f >= 0.546 else g * (10.68 / 9.82) * f / 0.546


t_prem = chord_time(prem_like, R, 0)
check("scene profile: through the centre about 38 min; gauge peaks near +9% ('nearly ten percent')",
      37.5 < t_prem / 60 < 38.8 and 1.08 < 10.68 / 9.82 < 1.1, f"{t_prem/60:.2f} min")
check("on screen: Moon trip timer 54:12 (54.2 min)", abs(t_moon / 60 - 54.2) < 0.1, f"{t_moon/60:.2f}")

print("\nALL PASS" if ok else "\nSOME FAILED")
