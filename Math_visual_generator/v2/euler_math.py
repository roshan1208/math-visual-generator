"""Every number the Euler video shows comes from here, so verify_math.py
checks exactly what ends up on screen."""
from __future__ import annotations

import cmath
import math

# The discrete n the video walks through one by one, then the continuous
# sweep up to N_MAX.
DISCRETE_N = (1, 2, 3, 4, 6, 8)
N_MAX = 2000


def step_factor(n: int) -> complex:
    return 1 + 1j * math.pi / n


def path_points(n: int) -> list[complex]:
    """z^0, z^1, ..., z^n with z = 1 + iπ/n: the vertices of the walk."""
    z = step_factor(n)
    pts = [1 + 0j]
    for _ in range(n):
        pts.append(pts[-1] * z)
    return pts


def endpoint(m: float) -> complex:
    """(1 + iπ/m)^m for real m ≥ 1, via the principal log. At integer m this
    equals the repeated product; at real m it traces the smooth curve the
    landing spots lie on."""
    return cmath.exp(m * cmath.log(1 + 1j * math.pi / m))


def fmt_num(x: float) -> str:
    s = f"{abs(x):.3f}"
    # Avoid a signed zero like "−0.000" on screen.
    return ("−" + s) if x < 0 and s != "0.000" else s


def fmt_complex(z: complex) -> str:
    re = fmt_num(z.real)
    im = f"{abs(z.imag):.3f}"
    sign = "−" if z.imag < 0 and im != "0.000" else "+"
    return f"{re} {sign} {im}i"


def unit_point(theta: float) -> complex:
    return cmath.exp(1j * theta)
