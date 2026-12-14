"""Textures for the paper_fold reel -> three/public/pf_*.{jpg,png}. All public domain (NASA) or made here.

  from assets/src/ (NASA, public domain)
    pf_night.jpg   NASA Earth Observatory "Black Marble 2016" (3 km), city lights at night, equirectangular
    pf_paris.jpg   the same at 500 m (tiles B1 + C1), cropped to 8 W-12 E, 40-56 N: crisp lights from 100-1,000 km up
    pf_day.jpg     NASA GSFC "Cloudy Earth" (Blue Marble with clouds): the thin sunlit crescent and night-side clouds
    pf_moon.jpg    NASA SVS CGI Moon Kit, LRO LROC colour map (4k)
  made here (seeded noise)
    pf_desk.jpg    dark walnut desk top          pf_paper.jpg   paper fibre (tileable)
    pf_cloud.png   4 soft cloud puffs (2x2 atlas, alpha)
   python prep_assets.py
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import gaussian_filter

Image.MAX_IMAGE_PIXELS = None
HERE = Path(__file__).parent
SRC = HERE / "assets/src"
OUT = HERE.parents[2] / "three/public"
rng = np.random.default_rng(42)


def save_jpg(a, name, q=92):
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(OUT / name, quality=q)
    print(name)


def fbm(h, w, octaves=6, base=4, seed=0, wrap=True):
    """Tileable fractal noise in [0, 1] (sum of blurred white noise at doubling frequencies)."""
    r = np.random.default_rng(seed)
    out = np.zeros((h, w))
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        s = max(1, int(min(h, w) / (base * 2 ** o)))
        n = gaussian_filter(r.normal(0, 1, (h, w)), s / 2, mode="wrap" if wrap else "reflect")
        n /= n.std() + 1e-9
        out += amp * n
        tot += amp
        amp *= 0.55
    out /= tot
    return (out - out.min()) / (out.max() - out.min())


def earth():
    Image.open(SRC / "BlackMarble_2016_3km.jpg").convert("RGB").resize((8192, 4096), Image.LANCZOS).save(OUT / "pf_night.jpg", quality=93)
    print("pf_night.jpg")
    Image.open(SRC / "cloudy_earth.jpg").convert("RGB").save(OUT / "pf_day.jpg", quality=93)
    print("pf_day.jpg")
    Image.open(SRC / "lroc_color_poles_4k.tif").convert("RGB").save(OUT / "pf_moon.jpg", quality=93)
    print("pf_moon.jpg")


PATCH = (-8.0, 12.0, 40.0, 56.0)          # lon0, lon1, lat0, lat1 (the shot reads the same numbers)


def paris_patch():
    """500 m Black Marble around Paris. Tiles are 90 x 90 deg, 21600 px: B1 = 90W-0, C1 = 0-90E, both 0-90N."""
    ppd = 21600 / 90
    lon0, lon1, lat0, lat1 = PATCH
    y0, y1 = int((90 - lat1) * ppd), int((90 - lat0) * ppd)
    b1 = Image.open(SRC / "BlackMarble_2016_B1.jpg").crop((int((90 + lon0) * ppd), y0, 21600, y1))
    c1 = Image.open(SRC / "BlackMarble_2016_C1.jpg").crop((0, y0, int(lon1 * ppd), y1))
    out = Image.new("RGB", (b1.width + c1.width, y1 - y0))
    out.paste(b1.convert("RGB"), (0, 0)); out.paste(c1.convert("RGB"), (b1.width, 0))
    # the 500 m product is resampled from ~740 m VIIRS pixels: soften the stair-steps before it is magnified
    out = out.filter(ImageFilter.GaussianBlur(1.3))
    out.save(OUT / "pf_paris.jpg", quality=93)
    print("pf_paris.jpg", out.size)


def desk():
    h, w = 1024, 2048
    y, x = np.mgrid[0:h, 0:w] / h
    warp = fbm(h, w, 5, 2, 1) * 1.2
    grain = np.sin((y * 90 + warp + 0.15 * np.sin(x * 3.1)) * np.pi * 2) * 0.5 + 0.5
    fine = fbm(h, w, 4, 64, 2)
    streak = gaussian_filter(rng.normal(0, 1, (h, w)), (0.5, 60), mode="wrap")
    streak = (streak - streak.min()) / np.ptp(streak)
    v = 0.18 * grain ** 3 + 0.22 * fine + 0.6 * streak
    base = np.array([34, 22, 15], float)
    hi = np.array([70, 46, 30], float)
    a = base + (hi - base) * np.clip(v, 0, 1)[..., None]
    save_jpg(a, "pf_desk.jpg")


def paper():
    n = 1024
    fib = np.zeros((n, n))
    r = np.random.default_rng(7)
    # short fibres: blurred random strokes
    for _ in range(9000):
        x0, y0 = r.integers(0, n, 2)
        ang = r.uniform(0, np.pi)
        L = r.integers(6, 28)
        k = np.arange(L)
        xs = (x0 + k * np.cos(ang)).astype(int) % n
        ys = (y0 + k * np.sin(ang)).astype(int) % n
        fib[ys, xs] += r.uniform(0.3, 1)
    fib = gaussian_filter(fib, 0.7, mode="wrap")
    cloud = fbm(n, n, 5, 8, 3)
    v = 0.6 * cloud + 0.4 * fib / (fib.max() + 1e-9)
    v = (v - v.mean()) / v.std()
    a = 243 + 5 * v
    col = np.stack([a, a - 1.5, a - 5], -1)
    save_jpg(col, "pf_paper.jpg")


def clouds():
    n = 512
    atlas = np.zeros((2 * n, 2 * n, 4))
    yy, xx = (np.mgrid[0:n, 0:n] - n / 2 + 0.5) / (n / 2)
    for i in range(4):
        r = np.random.default_rng(100 + i)
        m = np.zeros((n, n))
        for _ in range(14):           # a puff = a cluster of soft blobs, flatter at the bottom
            cx, cy = r.normal(0, 0.28), r.normal(-0.05, 0.16)
            rad = r.uniform(0.18, 0.42)
            m = np.maximum(m, np.clip(1 - ((xx - cx) ** 2 + ((yy - cy) * 1.25) ** 2) / rad ** 2, 0, 1))
        detail = fbm(n, n, 5, 6, 200 + i, wrap=False)
        m = np.clip(m * (0.55 + 0.9 * detail) - 0.12, 0, 1)
        m = gaussian_filter(m, 3) * np.clip(1.15 - np.hypot(xx, yy), 0, 1)
        a = np.clip(m * 1.6, 0, 1) ** 1.2
        # shading: lit from above (moonlight), darker underneath
        shade = np.clip(0.62 - 0.45 * yy + 0.25 * detail, 0.25, 1.0)
        rgb = np.stack([shade * 0.93, shade * 0.97, shade], -1) * 255
        oy, ox = (i // 2) * n, (i % 2) * n
        atlas[oy:oy + n, ox:ox + n, :3] = rgb
        atlas[oy:oy + n, ox:ox + n, 3] = a * 255
    Image.fromarray(atlas.astype(np.uint8), "RGBA").save(OUT / "pf_cloud.png")
    print("pf_cloud.png")


if __name__ == "__main__":
    import sys
    if "paris" in sys.argv:
        paris_patch(); sys.exit()
    if "desk" not in sys.argv:
        earth()
        paris_patch()
    desk()
    paper()
    clouds()
