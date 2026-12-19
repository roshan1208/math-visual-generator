"""water_ball reel: bake the real numbers for the 3D hero (REELS_PLANS #28).

Source: NOAA NCEI ETOPO 2022 (60 arc-second surface elevation, public domain),
  https://www.ngdc.noaa.gov/mgg/global/relief/ETOPO2022/data/60s/60s_surface_elev_gtif/ETOPO_2022_v1_60s_N90W180_surface.tif
  -> assets/src/etopo2022_60s_surface.tif (not committed; re-fetch from the URL).

Writes
  three/public/wb_elev.bin   4096 x 2048 float16 elevation (m), equirectangular, row 0 = 90 N, col 0 = 180 W.
                             Cells below 0 m that are not ocean (Caspian, Dead Sea, Qattara...) are lifted to +1 m so the
                             sea-level shader treats them as land (their own water stays in the Blue Marble colour).
  three/src/shots/data/water_ball.json   hypsometry, ball sizes per sea level, beat levels, particle sources.
  build/hypsometry.png       a check plot.

Physics: the sea level falls uniformly (every ocean cell keeps water only below the new level). Drained volume at
level s = sum over ocean cells of A * (min(0, h) - min(s, h)) clipped at 0; the ball holding it has
d = 2 (3V / 4 pi)^(1/3). Cell areas on a sphere of the authalic radius 6371.007 km.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

Image.MAX_IMAGE_PIXELS = None
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TIF = HERE / "assets/src/etopo2022_60s_surface.tif"
R_KM = 6371.007
OUT_W, OUT_H = 4096, 2048

# USGS "How much water is there on Earth?" (Shiklomanov 1993), km^3
USGS = {"oceans": 1_338_000_000, "total": 1_386_000_000, "fresh": 10_633_450, "lakes_rivers": 93_113}
LEVELS = [-100.0, -1000.0, -3000.0]          # the beats; then the last basins empty


def load() -> np.ndarray:
    im = Image.open(TIF)
    a = np.asarray(im, dtype=np.float32)
    print("ETOPO", a.shape, float(a.min()), float(a.max()))
    return a


def cell_area(h: int, w: int) -> np.ndarray:
    """km^2 per cell for each row (equal-angle grid, rows from 90 N)."""
    lat_edges = np.radians(np.linspace(90, -90, h + 1))
    return (R_KM ** 2) * (2 * math.pi / w) * (np.sin(lat_edges[:-1]) - np.sin(lat_edges[1:]))


def ocean_mask(e: np.ndarray) -> np.ndarray:
    """Cells below 0 m joined to the world ocean (8-connected, wrapping at the date line). Built at 4' then upsampled
    with the 60" detail kept (a cell is ocean if it is below 0 and its 4' parent block belongs to the ocean)."""
    f = 4
    h, w = e.shape
    low = e.reshape(h // f, f, w // f, f).min(axis=(1, 3)) < 0          # any sub-cell below 0 keeps straits open
    lab, n = ndimage.label(low, structure=np.ones((3, 3)))
    # merge labels across the date line
    parent = np.arange(n + 1)

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for r in range(lab.shape[0]):
        for dr in (-1, 0, 1):
            rr = r + dr
            if 0 <= rr < lab.shape[0]:
                a, b = lab[r, 0], lab[rr, -1]
                if a and b:
                    parent[find(a)] = find(b)
    roots = np.array([find(i) for i in range(n + 1)])
    lab = roots[lab]
    # the world ocean = the label at a central-Pacific point (0 N, 160 W)
    seed = lab[(90 * 60) // f, (20 * 60) // f]
    big = np.repeat(np.repeat(lab == seed, f, axis=0), f, axis=1)
    return big & (e < 0)


def main():
    e = load()
    h, w = e.shape
    area_row = cell_area(h, w)
    ocean = ocean_mask(e)
    A = np.broadcast_to(area_row[:, None], e.shape)
    oa = float(A[ocean].sum())
    depth = np.where(ocean, -e, 0.0)
    v0 = float((A * depth).sum()) / 1000.0                   # km^3 (m -> km)
    print(f"ocean area {oa / 1e6:.2f} M km^2, volume {v0 / 1e9:.4f} B km^3, mean depth {v0 / oa * 1000:.0f} m")

    # hypsometry: area of ocean below each 10 m bin
    bins = np.arange(-11100, 10, 10.0)
    hist, _ = np.histogram(e[ocean], bins=bins, weights=A[ocean])
    centers = 0.5 * (bins[:-1] + bins[1:])

    def remaining(s):     # km^3 of water left when the level is s (m, <= 0)
        return float((hist * np.clip(s - centers, 0, None)).sum()) / 1000.0

    def dia(vol):
        return 2 * (3 * vol / (4 * math.pi)) ** (1 / 3) if vol > 0 else 0.0

    s_tab = np.concatenate([np.arange(0, -1000, -10.0), np.arange(-1000, -11100, -50.0)])
    drained = [v0 - remaining(s) for s in s_tab]
    exposed = [float(hist[centers > s].sum()) for s in s_tab]
    ball_d = [dia(v) for v in drained]
    lv = {int(s): {"drained_km3": v0 - remaining(s), "ball_km": dia(v0 - remaining(s)),
                   "exposed_km2": float(hist[centers > s].sum()), "frac": (v0 - remaining(s)) / v0} for s in LEVELS}
    for s, d in lv.items():
        print(f"  level {s:6d} m: drained {d['drained_km3'] / 1e6:8.1f} M km^3 ({d['frac'] * 100:4.1f}%), ball {d['ball_km']:6.0f} km, "
              f"seafloor exposed {d['exposed_km2'] / 1e6:6.1f} M km^2")
    usgs_d = {k: dia(v) for k, v in USGS.items()}
    print("  USGS balls (km):", {k: round(v, 1) for k, v in usgs_d.items()})
    print(f"  ETOPO ocean ball {dia(v0):.0f} km")

    # ---- elevation for the shader ----
    lifted = np.where((e < 0) & ~ocean, 1.0, e)
    fy, fx = h // OUT_H, w // OUT_W if w % OUT_W == 0 else None
    if fx is None:     # 21600 -> 4096 is not an integer ratio: area-resample with PIL
        img = Image.fromarray(lifted.astype(np.float32), mode="F").resize((OUT_W, OUT_H), Image.BOX)
        small = np.asarray(img, dtype=np.float32)
        oimg = Image.fromarray(ocean.astype(np.float32), mode="F").resize((OUT_W, OUT_H), Image.BOX)
        ofrac = np.asarray(oimg, dtype=np.float32)
    else:
        small = lifted.reshape(OUT_H, fy, OUT_W, fx).mean(axis=(1, 3))
        ofrac = ocean.reshape(OUT_H, fy, OUT_W, fx).mean(axis=(1, 3))
    # coast cells that are mostly land stay land; mostly-ocean cells keep a negative mean
    small = np.where((ofrac < 0.5) & (small < 0), 1.0, small)
    small = np.where((ofrac >= 0.5) & (small >= 0), -1.0, small)
    (ROOT / "three/public/wb_elev.bin").write_bytes(small.astype("<f2").tobytes())

    # particle sources: ocean points (lat, lon, h) for the streams rising to the ball, area-uniform
    rng = np.random.default_rng(7)
    src = []
    while len(src) < 6000:
        lat = math.degrees(math.asin(rng.uniform(-1, 1)))
        lon = rng.uniform(-180, 180)
        r = min(OUT_H - 1, int((90 - lat) / 180 * OUT_H)); c = min(OUT_W - 1, int((lon + 180) / 360 * OUT_W))
        if small[r, c] < -20:
            src.append([round(lat, 3), round(lon, 3), round(float(small[r, c]))])

    data = {
        "source": "NOAA NCEI ETOPO 2022 60 arc-second surface elevation; volumes: USGS (Shiklomanov 1993)",
        "R_km": R_KM, "ocean_area_km2": oa, "ocean_km3": v0, "mean_depth_m": v0 / oa * 1000,
        "usgs": USGS, "usgs_ball_km": usgs_d, "etopo_ocean_ball_km": dia(v0),
        "levels": lv, "min_elev_m": float(e[ocean].min()),
        "s_tab": [float(s) for s in s_tab], "ball_tab_km": [round(d, 2) for d in ball_d],
        "exposed_tab_km2": [round(x) for x in exposed],
        "elev": {"file": "wb_elev.bin", "w": OUT_W, "h": OUT_H, "dtype": "float16"},
        "moon_km": 3474.8, "earth_km": 2 * 6371.0,
        "src": src,
    }
    out = ROOT / "three/src/shots/data/water_ball.json"
    out.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    print("wrote", out, out.stat().st_size // 1024, "KB")

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        (HERE / "build").mkdir(exist_ok=True)
        fig, ax = plt.subplots(1, 2, figsize=(11, 4))
        ax[0].plot(-s_tab, np.array(drained) / v0 * 100); ax[0].set_xlabel("sea level drop (m)"); ax[0].set_ylabel("% of ocean drained")
        ax[1].plot(-s_tab, ball_d); ax[1].axhline(3474.8, ls="--", c="gray"); ax[1].set_xlabel("sea level drop (m)"); ax[1].set_ylabel("ball diameter (km)")
        fig.tight_layout(); fig.savefig(HERE / "build/hypsometry.png", dpi=90)
    except ImportError:
        pass


if __name__ == "__main__":
    main()
