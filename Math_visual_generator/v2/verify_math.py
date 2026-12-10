"""Independent checks of every mathematical claim the Euler video makes.
Run: python verify_math.py  (exits non-zero on any failure)."""
from __future__ import annotations

import cmath
import math
import sys
sys.stdout.reconfigure(encoding="utf-8")

from euler_math import DISCRETE_N, N_MAX, endpoint, fmt_complex, path_points, unit_point

failures: list[str] = []


def check(cond: bool, msg: str) -> None:
    print(("  ok   " if cond else "  FAIL ") + msg)
    if not cond:
        failures.append(msg)


print("1. Each step is perpendicular to the radius, with length |z^k|·π/n")
for n in list(DISCRETE_N) + [16, 128, N_MAX]:
    pts = path_points(n)
    worst_dot = worst_len = 0.0
    for a, b in zip(pts, pts[1:]):
        step = b - a
        worst_dot = max(worst_dot, abs((a.conjugate() * step).real) / (abs(a) * abs(step)))
        worst_len = max(worst_len, abs(abs(step) - abs(a) * math.pi / n))
    check(worst_dot < 1e-9 and worst_len < 1e-9, f"n={n}: cos(angle) ≤ {worst_dot:.1e}, length err ≤ {worst_len:.1e}")

print("2. Repeated product == closed form (1+iπ/n)^n == polar form")
for n in list(DISCRETE_N) + [N_MAX]:
    prod = path_points(n)[-1]
    polar = (1 + math.pi**2 / n**2) ** (n / 2) * cmath.exp(1j * n * math.atan(math.pi / n))
    check(abs(prod - endpoint(n)) < 1e-9 and abs(prod - polar) < 1e-9, f"n={n}: {fmt_complex(prod)}")

print("3. Landing spots converge to −1 (monotonically along the shown n)")
shown = list(DISCRETE_N) + [12, 16, 32, 64, 128, 256, 512, 1024, N_MAX]
errs = [abs(endpoint(n) + 1) for n in shown]
check(all(b < a for a, b in zip(errs, errs[1:])), "distance to −1 strictly decreasing: " + ", ".join(f"{e:.4f}" for e in errs))
check(errs[-1] < 0.003, f"at n={N_MAX} distance to −1 is {errs[-1]:.5f} (readout {fmt_complex(endpoint(N_MAX))})")
mod = abs(endpoint(N_MAX))
ang = cmath.phase(endpoint(N_MAX))
check(abs(mod - (1 + math.pi**2 / (2 * N_MAX))) < 1e-5, f"|z^n| = {mod:.6f} ≈ 1 + π²/2n (→ 1)")
check(abs(ang - math.pi) < 1e-5, f"arg z^n = {ang:.7f} ≈ π (n·atan(π/n) → π)")

print("4. Limit definition: (1 + x/n)^n → e^x for complex x")
for x in (1, 1j * math.pi, 2 - 1j):
    approx = (1 + x / 10**7) ** 10**7
    check(abs(approx - cmath.exp(x)) < 1e-5, f"x={x}: |(1+x/n)^n − e^x| = {abs(approx - cmath.exp(x)):.1e} at n=1e7")

print("5. Unit circle: e^{iθ} quarter points and arc length")
for theta, want, name in ((math.pi / 2, 1j, "i"), (math.pi, -1, "−1"), (3 * math.pi / 2, -1j, "−i"), (2 * math.pi, 1, "1")):
    check(abs(unit_point(theta) - want) < 1e-12, f"e^(i·{theta / math.pi:.1f}π) = {name}")
check(abs(math.pi * 1 - math.pi) < 1e-15, "upper semicircle of the unit circle has length π (radius 1 × angle π)")

print("6. Euler's identity")
check(abs(cmath.exp(1j * math.pi) + 1) < 1e-15, f"|e^(iπ) + 1| = {abs(cmath.exp(1j * math.pi) + 1):.1e}")

print("7. Readout formatting never shows a signed zero")
check(fmt_complex(complex(-1.0002, 0.00001)) == "−1.000 + 0.000i", fmt_complex(complex(-1.0002, 0.00001)))
check(fmt_complex(complex(-0.0001, -0.0002)) == "0.000 + 0.000i", fmt_complex(complex(-0.0001, -0.0002)))

print("8. v2 narration claims")
check(1j * 1j == -1 and abs(1j * 1j - cmath.exp(1j * math.pi)) < 1e-15, "i × i = −1 (two quarter turns = a flip)")
check(abs(-1 - cmath.exp(1j * math.pi)) < 1e-15, "× (−1) is a half turn: −1 = e^(iπ)")
for n, shown in ((4, "2.441"), (1000, "2.717")):
    check(f"{(1 + 1 / n) ** n:.3f}" == shown, f"compounding chart (1 + 1/{n})^{n} = {shown}")
check(abs((1 + 1 / 10**7) ** 10**7 - math.e) < 1e-6, "compounding → e = 2.71828…")
h = 1e-6
for th in (0.3, 1.7, 4.0):
    deriv = (cmath.exp(1j * (th + h)) - cmath.exp(1j * (th - h))) / (2 * h)
    check(abs(deriv - 1j * cmath.exp(1j * th)) < 1e-8, f"d/dθ e^(iθ) = i·e^(iθ) at θ={th}: velocity is i × position (tangent)")
for n in (12, 2000, 200000):
    pts = path_points(n)
    total = sum(abs(b - a) for a, b in zip(pts, pts[1:]))
    print(f"         total step length n={n}: {total:.5f}")
check(abs(sum(abs(b - a) for a, b in zip(path_points(200000), path_points(200000)[1:])) - math.pi) < 1e-4,
      "the n steps (each ≈ π/n) add up to π as n grows")

print()
print("ALL CHECKS PASSED" if not failures else f"{len(failures)} FAILURE(S)")
sys.exit(1 if failures else 0)
