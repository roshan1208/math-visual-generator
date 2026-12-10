"""Check every claim fourier_draw's narration makes. Prints PASS/FAIL per claim."""
import numpy as np

ok = True
def check(name, cond, info=""):
    global ok
    ok &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name + (f"  ({info})" if info else ""))

N = 20000
t = np.arange(N) / N                      # one drawing = one unit of time
E = lambda k: np.exp(2j * np.pi * k * t)

def coeffs(z, ks):                        # c_k = mean of z(t)·e^{-2πikt}
    return {k: np.mean(z * E(-k)) for k in ks}

def partial(c, n):                        # n biggest circles
    ks = sorted(c, key=lambda k: -abs(c[k]))[:n]
    return sum(c[k] * E(k) for k in ks)

# 1. one circle alone draws a circle
z = 2 * E(1)
check("one spinning circle traces a circle", np.ptp(abs(z)) < 1e-9)

# 2. small circle spinning backwards at the same speed -> an oval, long at the sides, short at the top
a, b = 2.0, 0.8
z = a * E(1) + b * E(-1)
check("big + small backwards (same speed) = oval",
      np.isclose(np.ptp(z.real) / 2, a + b) and np.isclose(np.ptp(z.imag) / 2, a - b),
      f"half-width {np.ptp(z.real)/2:.2f} = a+b, half-height {np.ptp(z.imag)/2:.2f} = a-b")

# 3. square: one circle = round blob, sides flatten, 50 circles = a square
corners = np.array([1 + 1j, -1 + 1j, -1 - 1j, 1 - 1j, 1 + 1j])
s = 4 * t; i = np.minimum(s.astype(int), 3); f = s - i
sq = corners[i] + (corners[i + 1] - corners[i]) * f
ks = range(-400, 401)
c = coeffs(sq, ks)
big = [k for k in ks if abs(c[k]) > 1e-6]
check("square uses only speeds 1, -3, 5, -7, ... (k = 1 mod 4)", all(k % 4 == 1 for k in big))
err = {n: np.max(abs(partial(c, n) - sq)) for n in (1, 2, 5, 50)}
check("errors shrink 1 -> 2 -> 5 -> 50 circles", err[1] > err[2] > err[5] > err[50],
      ", ".join(f"{n}: {e:.3f}" for n, e in err.items()))
check("50 circles: within ~1% of the square's side", err[50] / 2 < 0.012, f"{err[50]/2*100:.2f}%")
r = sorted(c, key=lambda k: -abs(c[k]))[:6]
check("each new circle is smaller and faster", all(abs(c[r[j]]) > abs(c[r[j + 1]]) and abs(r[j]) < abs(r[j + 1]) for j in range(5)), str(r))

# 4. spin-art trick: trace the drawing on paper turning along at speed k; the swirl (drawing wound back on the paper) has its balance point at circle k
rng = np.random.default_rng(1)
true = {k: complex(*rng.normal(size=2)) / (1 + abs(k)) for k in range(-6, 7)}
draw = sum(v * E(k) for k, v in true.items())
swirl = draw * E(-2)                      # paper turning along at 2 turns per drawing: marks land at z·e^{-2πi2t}
check("swirl's balance point = the speed-2 circle (size and start)", abs(swirl.mean() - true[2]) < 1e-9)
sq1 = sq * E(-1)
check("square, speed one: swirl balance point = biggest circle", abs(sq1.mean() - c[1]) < 1e-9, f"|c1| = {abs(c[1]):.3f}")
check("other circles average out to nothing", all(abs(np.mean(true[k] * E(k) * E(-2))) < 1e-9 for k in true if k != 2))

# 5. lifting the pen: a jump. Overshoot ~9% of the leap, never shorter; spike gets thinner
def jump_path(n_t):                       # pen at -1 for half the time, then leaps to +1 (a jump of 2)
    return np.where(t < 0.5, -1.0, 1.0) + 0j
J = jump_path(N); cj = coeffs(J, range(-2001, 2002))
over, width = [], []
for n in (51, 151, 301, 1001):
    p = sum(cj[k] * E(k) for k in range(-n, n + 1)).real
    seg = p[(t > 0.5) & (t < 0.75)]
    over.append((seg.max() - 1) / 2)
    above = np.where(seg > 1)[0]
    width.append(above[np.argmax(np.diff(above) > 1)] if np.any(np.diff(above) > 1) else above[-1])
check("overshoot about 9% of the leap, for 50 ... 1000 circles", all(0.085 < o < 0.093 for o in over),
      ", ".join(f"{o*100:.2f}%" for o in over))
check("spike gets thinner with more circles", all(width[j] > width[j + 1] for j in range(3)), str(width))

# 6. dates (recorded facts): Fourier's heat memoir 1807; overshoot first described by Wilbraham 1848 (later Gibbs, 1899)
check("Fourier: over 200 years ago (1807 -> 2026)", 2026 - 1807 > 200)
check("spike spotted over 150 years ago (Wilbraham 1848)", 2026 - 1848 > 150)
# 7. 'cousins' in phones: JPEG uses the discrete cosine transform, MP3/AAC the modified DCT (sums of waves). Recorded fact.
# 8. the cat: 10 circles lumpy, 50 has ears, 300 matches the drawing. Checked against the actual doodle in scene_check below.
try:
    from cat import cat_path              # written with the scene
    z = cat_path(N); cc = coeffs(z, range(-400, 401)); size = np.ptp(z.real)
    e = {n: np.max(abs(partial(cc, n) - z)) / size for n in (10, 50, 300)}
    check("cat: 300 circles within 1% of the drawing's width", e[300] < 0.01, ", ".join(f"{n}: {v*100:.1f}%" for n, v in e.items()))
except ImportError:
    print("SKIP cat check (cat.py not written yet)")

# 9. the scene's close-up: the cat's real leap (top of head -> eye), standard partial sums
from cat import cat_with_eyes
zh = cat_with_eyes(65536); Nh = len(zh)
j = int(np.argmax(np.abs(np.diff(zh)) > 0.05)); A, B = zh[j], zh[j + 1]; d = (B - A) / abs(B - A)
cf = np.fft.fft(zh) / Nh; kk = np.fft.fftfreq(Nh, 1 / Nh)
ov = []
for m in (500, 1500, 4000):
    s = (j + 1) / Nh + np.linspace(-0.003, 0.006, 6000)
    zz = (cf[np.abs(kk) <= m, None] * np.exp(2j * np.pi * kk[np.abs(kk) <= m, None] * s)).sum(0)
    ov.append(np.real((zz - B) * np.conj(d)).max() / abs(B - A))
check("cat leap overshoot: never shorter, about 9% (1000/3000/8000 circles)", ov[0] <= ov[1] <= ov[2] and 0.08 < ov[0] and ov[2] < 0.093,
      ", ".join(f"{o*100:.1f}%" for o in ov))

print("ALL PASS" if ok else "SOME FAIL")
