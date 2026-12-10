"""The drawings the circles trace: closed one-line paths as complex samples, uniform in arc length.
Pure numpy (verify.py imports it without Manim)."""
import numpy as np

# Sitting cat, front view, one line: (x, y, sharp). Sharp vertices keep their corner when smoothed.
CAT = [
    (0.00, -2.00, 0), (0.70, -2.02, 0), (1.25, -1.98, 1),
    # tail: out to the right, curling up to a sharp little tip, back along the inside
    (1.75, -2.00, 0), (2.25, -1.80, 0), (2.50, -1.35, 0), (2.42, -0.80, 1),
    (2.22, -1.25, 0), (2.00, -1.62, 0), (1.62, -1.78, 0), (1.42, -1.70, 1),
    # body right side up to the neck
    (1.55, -1.20, 0), (1.45, -0.55, 0), (1.05, -0.05, 1),
    # right cheek, two whiskers (out and back), up to the right ear
    (1.20, 0.22, 1), (2.05, 0.10, 1), (1.22, 0.30, 1), (2.10, 0.50, 1), (1.22, 0.38, 1),
    (1.25, 0.70, 0), (1.12, 1.10, 1), (1.00, 1.95, 1), (0.50, 1.38, 1),
    (0.00, 1.46, 0),
    (-0.50, 1.38, 1), (-1.00, 1.95, 1), (-1.12, 1.10, 1), (-1.25, 0.70, 0),
    (-1.22, 0.38, 1), (-2.10, 0.50, 1), (-1.22, 0.30, 1), (-2.05, 0.10, 1), (-1.20, 0.22, 1),
    (-1.05, -0.05, 1), (-1.45, -0.55, 0), (-1.55, -1.20, 0), (-1.25, -1.98, 1), (-0.70, -2.02, 0),
]


def _smooth(pts, sharp, iters=4):
    """Chaikin corner cutting on a closed polygon, keeping the sharp vertices fixed."""
    p, s = np.asarray(pts, float), np.asarray(sharp, bool)
    for _ in range(iters):
        q, qs = [], []
        n = len(p)
        for i in range(n):
            a, b = p[i], p[(i + 1) % n]
            if s[i]:
                q.append(a); qs.append(True)
            q += [0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b]
            qs += [False, False]
        p, s = np.array(q), np.array(qs)
    return p


def _resample(p, n, closed=True):
    """n points evenly spaced along the polyline (the pen moves at a steady speed)."""
    if closed:
        p = np.vstack([p, p[:1]])
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    u = np.arange(n) / n * d[-1] if closed else np.linspace(0, d[-1], n)
    return np.interp(u, d, p[:, 0]) + 1j * np.interp(u, d, p[:, 1])


def cat_outline(n=4096) -> np.ndarray:
    pts = [(x, y) for x, y, _ in CAT]
    return _resample(_smooth(pts, [s for *_, s in CAT]), n)


def cat_path(n=4096) -> np.ndarray:
    """The hook's cat: the outline, scaled to about 4.3 units tall, centred."""
    return cat_outline(n) * 1.05


def eye(cx, cy, w=0.32, h=0.2, n=256):
    a = np.arange(n) / n * 2 * np.pi
    return cx + w * np.cos(a) + 1j * (cy + h * np.sin(a) * np.abs(np.sin(a)) ** 0.3)


def cat_with_eyes(n=4096) -> np.ndarray:
    """Lift the pen: outline, leap to the left eye, leap to the right eye, leap back. Arc-length uniform for each
    piece; the leaps are instant (that is what lifting the pen means for a chain that must keep moving)."""
    out = cat_path(int(n * 0.84))
    k = int(np.argmin(abs(out - (0 + 1.4j))))  # leave the outline at the top of the head
    out = np.roll(out, -k)
    e1, e2 = eye(-0.52, 0.72, n=int(n * 0.08)) * 1.05, eye(0.52, 0.72, n=n - len(out) - int(n * 0.08)) * 1.05
    return np.concatenate([out, e1, e2])


def square(n=4096, s=1.0) -> np.ndarray:
    c = np.array([1 + 1j, -1 + 1j, -1 - 1j, 1 - 1j, 1 + 1j]) * s
    t = 4 * np.arange(n) / n
    i = np.minimum(t.astype(int), 3)
    return c[i] + (c[i + 1] - c[i]) * (t - i)


# ---- the claim montage: a name, a map, a dinosaur (all original, made up here) ----
def name_path(n=2048) -> np.ndarray:
    """A looping cursive scribble, there and back (a closed line, like a signature underlined)."""
    u = np.linspace(0, 1, n // 2)
    x = -1.6 + 3.2 * u + 0.28 * np.sin(2 * np.pi * 5 * u)
    y = 0.35 * np.cos(2 * np.pi * 5 * u) * (0.6 + 0.4 * np.sin(np.pi * u))
    fwd = x + 1j * y
    back = (1.6 - 3.2 * u) + 1j * (-0.7 + 0.08 * np.sin(2 * np.pi * 2 * u))
    return _resample(np.c_[np.r_[fwd.real, back.real], np.r_[fwd.imag, back.imag]], n)


def map_path(n=2048) -> np.ndarray:
    """A made-up island coastline."""
    a = np.linspace(0, 2 * np.pi, 400, endpoint=False)
    rng = np.random.default_rng(4)
    r = 1.0 + sum(rng.normal(0, 0.16 / k ** 0.9) * np.cos(k * a + rng.uniform(0, 6.3)) for k in range(2, 24))
    return _resample(np.c_[1.35 * r * np.cos(a), r * np.sin(a)], n)


DINO = [(-1.9, -0.2), (-1.2, 0.05), (-0.6, 0.45), (0.0, 0.5), (0.45, 0.4), (0.8, 0.9), (1.0, 1.45), (1.25, 1.62),
        (1.62, 1.55), (1.58, 1.38), (1.2, 1.32), (1.0, 0.85), (0.9, 0.2), (0.7, -0.15), (0.72, -0.8), (0.5, -0.8),
        (0.45, -0.3), (0.0, -0.3), (-0.15, -0.8), (-0.37, -0.8), (-0.4, -0.25), (-1.0, -0.2)]


def dino_path(n=2048) -> np.ndarray:
    return _resample(_smooth(DINO, [0] * len(DINO), 3) * 0.9, n)


def coeffs(z: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Circles of a closed path: speeds k and complex arms c_k (z(t) = sum c_k e^{2 pi i k t}), biggest first."""
    n = len(z)
    c = np.fft.fft(z) / n
    k = np.fft.fftfreq(n, 1 / n).astype(int)
    o = np.argsort(-np.abs(c), kind="stable")
    return k[o], c[o]
