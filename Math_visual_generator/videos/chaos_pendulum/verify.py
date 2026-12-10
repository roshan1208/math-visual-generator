"""Check every number the chaos_pendulum narration states. Prints PASS/FAIL per claim.

Model (also what scene.py animates): two equal point masses, two 1 m massless arms, g = 9.81,
no friction, both arms released from rest at 120 deg. The twin's lower arm starts `off` deg higher.
"""
import math

import numpy as np

G, L, START = 9.81, 1.0, math.radians(120)
ok = True


def check(name, cond, detail=""):
    global ok
    ok &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name + (f"  ({detail})" if detail else ""))


def f_double(s):
    a1, a2, w1, w2 = s
    d = a1 - a2
    den = L * (3 - np.cos(2 * d))
    dw1 = (-3 * G * np.sin(a1) - G * np.sin(a1 - 2 * a2) - 2 * np.sin(d) * L * (w2 * w2 + w1 * w1 * np.cos(d))) / den
    dw2 = 2 * np.sin(d) * (2 * w1 * w1 * L + 2 * G * np.cos(a1) + w2 * w2 * L * np.cos(d)) / den
    return np.array([w1, w2, dw1, dw2])


def f_single(s):
    return np.array([s[1], -G / L * np.sin(s[0])])


def rk4(f, s, h):
    k1 = f(s); k2 = f(s + h / 2 * k1); k3 = f(s + h / 2 * k2); k4 = f(s + h * k3)
    return s + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)


def double_gap_times(off_deg, h=1e-4, T=30, marks=(1.0,)):
    """First time the lower arms' angle gap exceeds each mark (deg). Both twins in one array."""
    s = np.array([[START, START], [START, START + math.radians(off_deg)], [0, 0], [0, 0]], float)
    t, out = 0.0, {}
    while t < T and len(out) < len(marks):
        s = rk4(f_double, s, h); t += h
        gap = math.degrees(abs(s[1, 0] - s[1, 1]))
        for m in marks:
            if m not in out and gap > m:
                out[m] = t
    return out


def single_gap_envelope(off_deg, h=1e-4, T=60):
    s = np.array([[START, START + math.radians(off_deg)], [0, 0]], float)
    t, env = 0.0, {}
    for i in range(int(T / h)):
        s = rk4(f_single, s, h); t += h
        sec = int(t)
        env[sec] = max(env.get(sec, 0), math.degrees(abs(s[0, 0] - s[0, 1])))
    return env


# hook/problem: "a billionth of a degree" -> "for fifteen seconds they move as one"
t9 = double_gap_times(1e-9, marks=(1.0, 45.0))
check("1e-9 deg: gap stays under 1 deg for ~15 s", 14.0 <= t9[1.0] <= 16.0, f"{t9[1.0]:.2f} s")
check("1e-9 deg: wildly apart (>45 deg) soon after", t9[45.0] - t9[1.0] < 3.0, f"{t9[45.0]:.2f} s")
t9h = double_gap_times(1e-9, h=5e-5)
check("integration converged (half step agrees)", abs(t9h[1.0] - t9[1.0]) < 0.05, f"{t9h[1.0]:.2f} s")

# clue one: single pendulums, "a minute later still in step ... about a ten-millionth ... a little each swing"
env = single_gap_envelope(1e-9)
g60, g30 = env[59], env[29]
check("single: gap after a minute ~ a ten-millionth of a degree", 5e-8 <= g60 <= 2e-7, f"{g60:.2e} deg")
check("single: gap grows steadily (adds), 60 s vs 30 s ~ 2x", 1.5 <= g60 / g30 <= 2.5, f"{g60 / g30:.2f}x")

# clue three + rule: "doubles about every half second", "thirty doublings ~ a billion", "thirty half-seconds = 15 s"
dbl = t9[1.0] / math.log2(1e9)
check("average doubling time ~ half a second", 0.4 <= dbl <= 0.6, f"{dbl:.3f} s")
check("2^30 is about a billion", 0.95e9 <= 2 ** 30 <= 1.1e9, f"{2 ** 30:,}")
check("thirty half-seconds = fifteen seconds", 30 * 0.5 == 15)

# turn: "a thousand times closer, a trillionth of a degree ... less than four seconds ... about ten doublings"
t12 = double_gap_times(1e-12)
gain = t12[1.0] - t9[1.0]
check("1000x closer buys less than four seconds", 3.0 <= gain < 4.0, f"+{gain:.2f} s")
check("a thousand is about ten doublings", abs(math.log2(1000) - 10) < 0.1, f"{math.log2(1000):.2f}")

# Lorenz: "point five oh six instead of point five oh six one two seven ... about one part in four thousand"
ratio = 0.506127 / (0.506127 - 0.506)
check("0.506 vs 0.506127 is about one part in four thousand", 3500 <= ratio <= 4500, f"1 in {ratio:.0f}")

# Sourced, not computable (stated hedged in the narration):
print("SOURCED 1961, Edward Lorenz re-ran a weather run, typed 0.506 for 0.506127, went for coffee, came back"
      " about an hour later to a different forecast (J. Gleick, Chaos, 1987; Lorenz, The Essence of Chaos, 1993)")
print("SOURCED forecasts fade at about two weeks (Lorenz 1969; Zhang et al. 2019, J. Atmos. Sci., ~2 weeks)")

print("\nALL PASS" if ok else "\nSOME FAILED")
