"""moon_orbit_sun: the Sun's face texture from a real SDO/HMI flattened continuum image (sunlight_age's copy, 2026-12-15).
Fits the solar limb (least-squares circle through edge points on 720 rays), crops the disc to a square and stores the
flattened intensity relative to the disc's median (1.0 -> 160/255): sunspot, faculae and the fine mottle are real data.
Limb darkening is applied in the hero's shader (per-channel quadratic law), not baked.
   python bake.py
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
SRC = ROOT / "videos/sunlight_age/real/sdo_latest_4096_HMIIF.jpg"
OUT = ROOT / "three/public/moon_orbit_sun"
N = 4096


def fit_limb(a):
    """edge points: on each ray from the rough centre, where the profile first drops below half the disc level"""
    m = a > 0.25 * np.median(a[1500:2500, 1500:2500])
    ys, xs = np.nonzero(m[200:3900, 200:3900])
    cx0, cy0 = xs.mean() + 200, ys.mean() + 200
    lvl = 0.5 * np.median(a[int(cy0) - 400:int(cy0) + 400, int(cx0) - 400:int(cx0) + 400])
    pts = []
    for th in np.linspace(0, 2 * np.pi, 720, endpoint=False):
        rr = np.arange(1700, 2050, 0.5)
        x, y = cx0 + rr * np.cos(th), cy0 + rr * np.sin(th)
        ok = (x > 0) & (x < a.shape[1] - 1) & (y > 0) & (y < a.shape[0] - 1)
        v = a[y[ok].astype(int), x[ok].astype(int)]
        below = np.nonzero(v < lvl)[0]
        if len(below):
            j = below[0]
            pts.append((x[ok][j], y[ok][j]))
    p = np.array(pts)
    A = np.c_[2 * p[:, 0], 2 * p[:, 1], np.ones(len(p))]
    b = (p ** 2).sum(1)
    cx, cy, c = np.linalg.lstsq(A, b, rcond=None)[0]
    r = np.sqrt(c + cx * cx + cy * cy)
    res = np.hypot(p[:, 0] - cx, p[:, 1] - cy) - r
    keep = np.abs(res) < 3 * res.std()                         # drop rays that hit the burnt-in label
    cx, cy, c = np.linalg.lstsq(A[keep], b[keep], rcond=None)[0]
    r = np.sqrt(c + cx * cx + cy * cy)
    return cx, cy, r, float(np.abs(np.hypot(p[keep, 0] - cx, p[keep, 1] - cy) - r).std())


def sphere(src, n, lon0, lat0, light, clouds=None, atmo=False):
    """an orthographic view of an equirectangular map on a sphere (centre at lon0/lat0, north up), lit by `light`
    (x right, y up, z toward the viewer): Lambert with a soft terminator, RGBA with an anti-aliased edge"""
    tex = np.asarray(Image.open(src).convert("RGB")).astype(np.float64) / 255
    H, W = tex.shape[:2]
    yy, xx = (np.mgrid[0:n, 0:n] + 0.5) / n * 2 - 1
    yy = -yy
    rr = np.hypot(xx, yy)
    z = np.sqrt(np.clip(1 - rr * rr, 0, 1))
    la0, lo0 = np.radians(lat0), np.radians(lon0)
    # rotate view coords (x, y, z) to world: tilt by lat0 about x, then longitude
    yw = yy * np.cos(la0) + z * np.sin(la0)
    zw = -yy * np.sin(la0) + z * np.cos(la0)
    lat = np.arcsin(np.clip(yw, -1, 1))
    lon = lo0 + np.arctan2(xx, zw)
    u = ((lon / (2 * np.pi) + 0.5) % 1.0) * (W - 1)
    v = (0.5 - lat / np.pi) * (H - 1)
    col = tex[v.astype(int).clip(0, H - 1), u.astype(int).clip(0, W - 1)]
    if clouds is not None:
        c = np.asarray(Image.open(clouds).convert("L")).astype(np.float64) / 255
        ch, cw = c.shape
        cv = c[(v / (H - 1) * (ch - 1)).astype(int).clip(0, ch - 1), (u / (W - 1) * (cw - 1)).astype(int).clip(0, cw - 1)]
        col = col * (1 - 0.85 * cv[..., None]) + 0.95 * cv[..., None]
    L = np.array(light, float); L /= np.linalg.norm(L)
    ndl = xx * L[0] + yy * L[1] + z * L[2]
    shade = np.clip(ndl, 0, 1) ** 0.8 * 1.05 + 0.02
    out = col * shade[..., None]
    if atmo:                                                   # a thin blue limb (Rayleigh) on the lit side
        out += np.array([0.25, 0.45, 1.0]) * (1 - z)[..., None] ** 3 * np.clip(ndl + 0.3, 0, 1)[..., None] * 0.9
    a = np.clip((1 - rr) * n / 2, 0, 1)
    rgba = np.dstack([np.clip(out, 0, 1) ** (1 / 1.0), a])
    return Image.fromarray((rgba * 255).astype(np.uint8))


def main():
    # the loupe heroes: a real Blue Marble Earth (NASA, July 2004, with Solar System Scope clouds) and the LRO Moon,
    # lit from below the frame (the Sun is there) and a little from the front
    light = (0.15, -0.75, 0.62)
    OUT.mkdir(parents=True, exist_ok=True)
    sphere(ROOT / "reels/australia_moon/real/world.topo.bathy.200407.3x5400x2700.jpg", 512, 10.0, 22.0, light,
           clouds=ROOT / "three/public/sf_clouds.jpg", atmo=True).save(OUT / "mo_earth.png")
    sphere(ROOT / "three/public/pf_moon.jpg", 256, 0.0, 0.0, light).save(OUT / "mo_moon.png")
    im = Image.open(SRC).convert("RGB")
    a = np.asarray(im).astype(np.float64) @ np.array([0.2126, 0.7152, 0.0722])
    cx, cy, r, sd = fit_limb(a)
    box = (cx - r, cy - r, cx + r, cy + r)
    disc = np.asarray(im.convert("L").crop(tuple(int(round(v)) for v in box)).resize((N, N), Image.LANCZOS)).astype(np.float64)
    yy, xx = (np.mgrid[0:N, 0:N] + 0.5) / N * 2 - 1
    rr = np.hypot(xx, yy)
    med = np.median(disc[rr < 0.9])
    d = np.where(rr < 1.0, disc / med, 1.0)                    # outside the limb: neutral (the shader masks it)
    d = np.where(rr > 0.985, np.clip(d, 0.85, 1.25), d)        # the last 1.5% of the radius: the jpg's limb ring, softened
    enc = np.clip(d * 160, 0, 255).astype(np.uint8)
    OUT.mkdir(parents=True, exist_ok=True)
    Image.fromarray(enc).save(OUT / "mo_sun.jpg", quality=94)
    info = {"src": SRC.name, "cx": cx, "cy": cy, "r_px": r, "fit_sd_px": sd, "median": med, "spot_min": float(d[rr < 0.95].min()),
            "p99": float(np.percentile(d[rr < 0.95], 99.5))}
    (HERE / "build").mkdir(exist_ok=True)
    (HERE / "build/bake.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    print(json.dumps(info, indent=1))


if __name__ == "__main__":
    main()
