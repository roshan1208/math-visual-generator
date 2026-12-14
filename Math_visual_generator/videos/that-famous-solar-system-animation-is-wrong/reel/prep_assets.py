"""Assets for the solar_motion reel -> assets/ (linear-light float16 .npy, loaded by scene.py).
  earth_day.npy    NASA Blue Marble Next Generation (cloud-free true colour), from three/public/gtr_earth.jpg, 4096x2048
  earth_night.npy  NASA Earth Observatory "Black Marble 2016" city lights, from three/public/pf_night.jpg, 4096x2048
  galaxy.npy       our own procedural Milky Way, face-on, 2048x2048 over +-56,000 ly round the centre, in galactic
                   axes (x to the centre from the Sun, y the way the Sun orbits). A bar 27 deg from the Sun-centre
                   line, two major and two minor trailing arms (the disk turns clockwise seen from galactic north),
                   dust lanes on the arms' inner edges, star clouds, pink star-forming knots.
   python prep_assets.py
"""
import math
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

HERE = Path(__file__).parent
OUT = HERE / "assets"
PUB = HERE.parents[2] / "three" / "public"
Image.MAX_IMAGE_PIXELS = None
GAL_N, GAL_HALF = 2048, 56_000.0                      # px, ly
R0 = 27_000.0


def lin(a):
    a = np.asarray(a, np.float32) / 255
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4).astype(np.float32)


def earth():
    day = Image.open(PUB / "gtr_earth.jpg").convert("RGB").resize((4096, 2048), Image.LANCZOS)
    np.save(OUT / "earth_day.npy", lin(np.asarray(day)).astype(np.float16))
    night = lin(np.asarray(Image.open(PUB / "pf_night.jpg").convert("RGB").resize((4096, 2048), Image.LANCZOS)))
    lum = night.mean(2, keepdims=True)
    lights = np.clip(lum - 0.012, 0, None) / np.maximum(lum, 1e-5) * night       # drop the faint blue land/ocean floor
    np.save(OUT / "earth_night.npy", lights.astype(np.float16))
    print("earth_day.npy, earth_night.npy")


def noise(shape, sigma, seed):
    r = np.random.default_rng(seed).normal(0, 1, shape).astype(np.float32)
    n = gaussian_filter(r, sigma, mode="wrap")
    return n / (n.std() + 1e-6)


def galaxy():
    n = GAL_N
    ly = (np.arange(n, dtype=np.float32) + 0.5) / n * 2 * GAL_HALF - GAL_HALF
    Y, X = np.meshgrid(ly, ly, indexing="ij")          # X along galactic x (from GC: the Sun is at X = -R0), Y along y
    r = np.hypot(X, Y) + 1.0
    phi = np.arctan2(Y, X)

    def arm(m, pitch_deg, phase, width, r_in):
        k = 1 / math.tan(math.radians(pitch_deg))
        a = m * (phi - k * np.log(r / 10_000.0) - phase)          # phi grows with r: trailing for clockwise turning
        d = np.angle(np.exp(1j * a))                                # -pi..pi
        prof = np.exp(-(d / width) ** 2)
        lane = np.exp(-((d + 0.9 * width) / (0.22 * width)) ** 2)   # dust just inside the arm
        start = 1 / (1 + np.exp(-(r - r_in) / 1500))
        return prof * start, lane * start

    major, lane_a = arm(2, 17.0, 0.45, 0.75, 10_000)
    minor, lane_b = arm(2, 17.0, 0.45 + math.pi / 2, 0.45, 14_000)
    arms = major + 0.35 * minor
    arms = arms + 0.45 * gaussian_filter(arms, 18)
    lanes = np.clip(lane_a + 0.6 * lane_b, 0, 1)
    disk = np.exp(-r / 11_500) * (1 / (1 + np.exp((r - 47_000) / 2500)))
    clouds = np.clip(1 + 0.45 * noise((n, n), 4, 1) + 0.45 * noise((n, n), 14, 2), 0.05, None)
    fine = np.clip(1 + 0.3 * noise((n, n), 1.5, 3), 0.0, None)
    blue = np.array([0.62, 0.78, 1.0], np.float32)
    warm = np.array([1.0, 0.80, 0.56], np.float32)
    img = (disk * (0.16 + 1.35 * arms * clouds * fine))[..., None] * blue
    img *= (1 - 0.75 * (lanes * disk / disk.max() ** 0 * (r < 46_000)))[..., None]

    # the bar and the bulge (bar axis 27 deg from the Sun-centre line, near end towards the Sun's side)
    th = math.radians(180 - 27)
    bx = X * math.cos(th) + Y * math.sin(th)
    by = -X * math.sin(th) + Y * math.cos(th)
    bar = np.exp(-np.hypot(bx / 1.0, by / 0.36) / 4200)
    bulge = np.exp(-r / 2000)
    img += (2.2 * bar + 3.0 * bulge)[..., None] * warm * (0.85 + 0.15 * fine[..., None])

    # pink star-forming knots on the arms
    rng = np.random.default_rng(7)
    knots = np.zeros((n, n), np.float32)
    cand = np.argwhere((arms > 0.75) & (r > 9000) & (r < 42_000))
    for iy, ix in cand[rng.choice(len(cand), 900, replace=False)]:
        knots[iy, ix] += rng.uniform(0.6, 2.2)
    knots = gaussian_filter(knots, 1.1)
    img += knots[..., None] * np.array([1.0, 0.45, 0.62], np.float32) * 0.9

    # resolved field stars
    stars = np.zeros((n, n), np.float32)
    m = rng.random((n, n)) < 0.012 * (0.3 + disk / disk.max())
    stars[m] = rng.uniform(0.1, 0.9, m.sum()) ** 2
    img += gaussian_filter(stars, 0.6)[..., None] * 0.9
    img = gaussian_filter(img, (0.7, 0.7, 0))
    np.save(OUT / "galaxy.npy", (img * 0.85).astype(np.float16))
    prev = np.clip(img / (1 + img), 0, 1) ** (1 / 2.2)
    Image.fromarray((prev * 255).astype(np.uint8)).resize((768, 768), Image.LANCZOS).save(OUT / "galaxy_preview.png")
    sx, sy = (-R0 + GAL_HALF) / (2 * GAL_HALF) * n, n / 2
    print(f"galaxy.npy (the Sun at px {sx:.0f}, {sy:.0f})")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    import sys
    if 'galaxy' not in sys.argv:
        earth()
    galaxy()
