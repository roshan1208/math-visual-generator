"""saturn_float bake: planet maps -> three/public/sf_*.{jpg,png}, and the computed motion -> three/src/shots/data/saturn_float.json.

Physics (VISUAL_STANDARD §4): each planet is a rigid sphere (Jupiter and Saturn: oblate spheroids, polar axis vertical)
of its NASA mean density, dropped from rest into one imaginary uniform ocean (density 1.000 g/cm^3). One gravity g and
one drag coefficient Cd for every planet (both stylised, so the reel's clock is a time-lapse); per unit of water mass:
    (s + phi/2) dz''  =  (phi - s) g  -  3 Cd w / (8 c) * z'|z'|  -  beta (3 / 4c) sqrt(g c) wp z'
s = planet/water density, phi = submerged volume fraction (spheroid cap), c = polar semi-axis, w = wetted share of
the frontal area, phi/2 = added mass, wp = waterplane share (wave-radiation damping, zero once fully under). Fully under, this gives the terminal speed v = sqrt(8 c (s - 1) g / (3 Cd)):
speed ~ sqrt(density excess x diameter), the same ranking for any g and Cd. Saturn (s = 0.687) comes back up and
settles where phi = 0.687: waterline 0.255 of its polar radius above its centre.
   python bake.py [--tex]
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
PUB = ROOT / "three/public"
OUT = ROOT / "three/src/shots/data/saturn_float.json"

# NASA Planetary Fact Sheet (metric): mean density g/cm^3; equatorial / polar radius km (Earth-likes: mean radius both)
FACT = {
    "mercury": dict(rho=5.429, a=2439.7, c=2439.7),
    "venus": dict(rho=5.243, a=6051.8, c=6051.8),
    "earth": dict(rho=5.514, a=6371.0, c=6371.0),
    "mars": dict(rho=3.934, a=3389.5, c=3389.5),
    "jupiter": dict(rho=1.326, a=71492.0, c=66854.0),
    "saturn": dict(rho=0.687, a=60268.0, c=54364.0),
    "uranus": dict(rho=1.270, a=25559.0, c=24973.0),
    "neptune": dict(rho=1.638, a=24764.0, c=24341.0),
}
RING_KM = (74658.0, 136775.0)          # C ring inner edge .. A ring outer edge (NASA Saturnian Rings Fact Sheet)
G, CD = 200.0, 2.5                     # world units (1,000 km) / s^2; drag coefficient. Stylised, shared by all.
BETA = 0.35                            # wave-radiation damping (dimensionless), shared by all
KM = 1000.0                            # km per world unit
HZ = 120

# drop plan: hit = when the planet's lowest point meets the water (s, reel clock); gap = release height of that point
# above the water, in polar radii (Earth-likes) -- giants fall from higher so they enter the frame from the top
PLAN = {
    "earth": dict(hit=0.5, gap=2.75, x=0.0, cam="close"),
    "venus": dict(hit=2.0, gap=2.6, x=-3.0, cam="close"),
    "mars": dict(hit=3.0, gap=5.5, x=5.0, cam="close"),
    "mercury": dict(hit=3.5, gap=7.5, x=-7.0, cam="close"),
    "jupiter": dict(hit=6.0, gap=3.0, x=-62.0, cam="wide"),
    "neptune": dict(hit=7.5, gap=4.4, x=82.0, cam="wide"),
    "uranus": dict(hit=8.0, gap=4.4, x=-76.0, cam="wide"),
    "saturn": dict(hit=12.0, gap=None, x=0.0, cam="wide"),   # gap solved so it breaks back out on the 14.5 s beat
}
SATURN_POP = 14.5


def cap_frac(depth, c):
    """Submerged volume fraction of a spheroid (vertical semi-axis c) whose lowest point is `depth` below the water."""
    h = min(max(depth, 0.0), 2 * c) / c
    return h * h * (3 - h) / 4


def simulate(p, gap_c, T=11.0):
    rho, c = p["rho"], p["c"] / KM
    s = rho / 1.0
    z = c * (1 + gap_c)          # centre height above the water
    v, dt, out = 0.0, 1.0 / (HZ * 40), []
    n = int(T * HZ * 40)
    for i in range(n):
        if i % 40 == 0:
            out.append((z, v))
        depth = c - z
        phi = cap_frac(depth, c)
        w = min(1.0, phi * 1.6)
        # wave-radiation damping: a body heaving at the surface loses energy to the waves it makes (~ waterplane area)
        wp = max(0.0, 1.0 - ((depth - c) / c) ** 2)
        rad = BETA * 0.75 / c * math.sqrt(G * c) * wp * v
        acc = ((phi - s) * G - 3 * CD * w / (8 * c) * v * abs(v) - rad) / (s + 0.5 * phi)
        v += acc * dt
        z += v * dt
    return np.array(out)


def events(tr, c):
    z = tr[:, 0]
    t = np.arange(len(z)) / HZ
    hit = t[np.argmax(z < c)]
    under = t[np.argmax(z < -c)] if (z < -c).any() else None
    return hit, under, t


def solve_saturn():
    p = FACT["saturn"]
    c = p["c"] / KM
    want = SATURN_POP - PLAN["saturn"]["hit"]

    def err(gap):
        tr = simulate(p, gap, T=6)
        hit, _, t = events(tr, c)
        z = tr[:, 0]
        i_min = np.argmin(z)
        rise = np.argmax((t > t[i_min]) & (z > -c))       # top breaks back out
        return abs(t[rise] - hit - want)

    coarse = min(np.arange(0.4, 4.0, 0.1), key=err)
    return round(float(min(np.arange(coarse - 0.1, coarse + 0.1, 0.01), key=err)), 2)


def bake():
    PLAN["saturn"]["gap"] = solve_saturn()
    data = {"g": G, "cd": CD, "km_per_unit": KM, "hz": HZ, "ring_km": RING_KM, "planets": {}}
    for name, p in FACT.items():
        pl = PLAN[name]
        c = p["c"] / KM
        tr = simulate(p, pl["gap"])
        hit, under, t = events(tr, c)
        release = pl["hit"] - hit
        z = tr[:, 0]
        rec = dict(rho=p["rho"], a=p["a"] / KM, c=c, x=pl["x"], cam=pl["cam"], gap=pl["gap"], release=round(release, 4),
                   hit=pl["hit"], under=None if under is None else round(release + under, 3),
                   v_hit=round(float(-tr[np.argmax(z < c), 1]), 2),
                   v_term=round(float(np.sqrt(8 * c * (p["rho"] - 1) * G / (3 * CD))), 3) if p["rho"] > 1 else 0.0,
                   z=[round(float(q), 4) for q in z])
        if name == "saturn":
            i_min = int(np.argmin(z))
            rise = int(np.argmax((t > t[i_min]) & (z > -c)))
            rec.update(turn=round(release + t[i_min], 3), pop=round(release + t[rise], 3), z_min=round(float(z[i_min] / c), 3),
                       z_end=round(float(z[-1] / c), 4), z_eq=round(float(-equilibrium_offset()), 4))
        data["planets"][name] = rec
    OUT.write_text(json.dumps(data, separators=(",", ":")))
    for n, r in data["planets"].items():
        extra = f" turn {r['turn']} pop {r['pop']} zmin {r['z_min']}c end {r['z_end']}c" if n == "saturn" else ""
        print(f"{n:8s} release {r['release']:6.3f} hit {r['hit']:5.2f} under {r['under']} v_hit {r['v_hit']:6.1f} "
              f"v_term {r['v_term']:5.1f} u/s{extra}")
    print("wrote", OUT.relative_to(ROOT))


def equilibrium_offset():
    """Saturn's centre sits this many polar radii below the water (phi = 0.687): 0.255."""
    lo, hi = 0.0, 2.0
    for _ in range(60):
        m = (lo + hi) / 2
        if cap_frac(m, 1.0) < FACT["saturn"]["rho"]:
            lo = m
        else:
            hi = m
    return lo - 1.0


def textures():
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    S = HERE / "assets/src"
    jobs = [("8k_jupiter.jpg", "sf_jupiter.jpg", 4096), ("8k_saturn.jpg", "sf_saturn.jpg", 4096),
            ("4k_venus_atmosphere.jpg", "sf_venus.jpg", 2048), ("8k_mars.jpg", "sf_mars.jpg", 2048),
            ("8k_mercury.jpg", "sf_mercury.jpg", 2048), ("2k_uranus.jpg", "sf_uranus.jpg", 2048),
            ("2k_neptune.jpg", "sf_neptune.jpg", 2048), ("8k_earth_clouds.jpg", "sf_clouds.jpg", 2048)]
    for src, dst, w in jobs:
        im = Image.open(S / src).convert("RGB")
        im.resize((w, w // 2), Image.LANCZOS).save(PUB / dst, quality=92)
    Image.open(PUB / "gtr_earth.jpg").convert("RGB").resize((4096, 2048), Image.LANCZOS).save(PUB / "sf_earth.jpg", quality=92)
    ring = Image.open(S / "8k_saturn_ring_alpha.png").convert("RGBA").resize((4096, 8), Image.LANCZOS)
    ring.save(PUB / "sf_ring.png")
    print("textures ->", ", ".join(d for _, d, _ in jobs), "sf_earth.jpg sf_ring.png")


if __name__ == "__main__":
    if "--tex" in sys.argv:
        textures()
    bake()
