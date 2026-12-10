"""Every number the time-dilation narration states, checked."""
import math

c = 299_792_458.0
tau = 2.197e-6            # muon mean lifetime at rest (s)
g = lambda b: 1 / math.sqrt(1 - b * b)

checks = []
def check(name, ok, detail):
    checks.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")

d0 = c * tau
check("light-speed range of a muon is under 1 km", d0 < 1000, f"c·τ = {d0:.0f} m")
check("'two millionths of a second'", abs(tau - 2e-6) < 0.25e-6, f"τ = {tau * 1e6:.3f} µs")
check("half light speed: barely slower", 1.1 < g(0.5) < 1.2, f"γ(0.5) = {g(0.5):.3f}")
check("90%: about twice as slow", 2.2 < g(0.9) < 2.35, f"γ(0.9) = {g(0.9):.3f}")
check("99%: seven times", 6.9 < g(0.99) < 7.2, f"γ(0.99) = {g(0.99):.3f}")
check("99.9%: ~22", 22 < g(0.999) < 23, f"γ(0.999) = {g(0.999):.2f}")
gm = g(0.998)
check("muon at 99.8%: about sixteen", 15.5 < gm < 16.2, f"γ(0.998) = {gm:.2f}")
check("dilated lifetime about 35 µs", 34 < gm * tau * 1e6 < 36, f"{gm * tau * 1e6:.1f} µs")
dist = 0.998 * c * gm * tau
check("travels more than 10 km", dist > 10_000, f"{dist / 1000:.2f} km")
p_no, p_yes = math.exp(-15_000 / (0.998 * c * tau)), math.exp(-15_000 / dist)
check("survival over 15 km: tiny without, ~1/4 with", p_no < 1e-9 and 0.2 < p_yes < 0.3, f"{p_no:.1e} vs {p_yes:.2f}")
v_gps = 3874.0           # GPS orbital speed (m/s)
sr = v_gps ** 2 / (2 * c * c) * 86400
check("GPS: ~7 µs/day from speed alone", 7.0e-6 < sr < 7.4e-6, f"{sr * 1e6:.2f} µs/day")
# Pythagoras: (c t)^2 = (c t0)^2 + (v t)^2  =>  t = t0 / sqrt(1 - v²/c²)
for b in (0.3, 0.8, 0.95):
    t0 = 1.0; t = t0 * g(b)
    check(f"light-clock triangle closes at v={b}c", abs((t) ** 2 - (t0 ** 2 + (b * t) ** 2)) < 1e-12, "(ct)² = (ct₀)² + (vt)²")
# --- v2 script facts ---
flux = 1 / 1e-4 / 60     # ~1 muon per cm² per minute at sea level -> per m² per second
lo, hi = flux * 0.1, flux * 0.2   # top-down body area 0.1–0.2 m²
check("'dozens' of muons per second through a body", 10 < lo and hi < 60, f"{lo:.0f}–{hi:.0f} /s")
L = 15.0 / gm
check("15 km squashed to under one km for the muon", L < 1.0, f"15 km / γ = {L:.2f} km")
check("half light speed: 'fifteen percent slow'", 0.14 < g(0.5) - 1 < 0.16, f"γ(0.5) = {g(0.5):.3f}")
check("GPS error 'about two kilometers a day'", 1.8e3 < c * sr < 2.5e3, f"c × {sr * 1e6:.2f} µs = {c * sr / 1000:.2f} km")
check("6 hundred and sixty metres at light speed", 640 < d0 < 680, f"c·τ = {d0:.0f} m")
check("'over twice as slow' at 90%", g(0.9) > 2, f"γ(0.9) = {g(0.9):.3f}")
print("ALL CHECKS PASSED" if all(checks) else "SOME CHECKS FAILED")
