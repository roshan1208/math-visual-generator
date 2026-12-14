"""antipodes: the one made-up weather every picture in the video uses (3D shots, Manim drum, verify.py).

Both fields are smooth closed-form functions of the unit vector p on the sphere, so the 3D shader, the Manim
scene and verify.py evaluate exactly the same numbers:
    F(p) = base(lat) + sum_i amp_i * exp(kappa_i * (p . c_i - 1))
Convention: lat/lon in degrees, p = (cos lat cos lon, cos lat sin lon, sin lat). On screen: "ILLUSTRATIVE WEATHER".

python videos/antipodes/field.py   -> prints the key points and writes three/src/shots/data/antipodes_field.json
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.optimize import brentq, fsolve

D2R = np.pi / 180

# (lat, lon, amp, kappa): a December day (southern summer)
T_BUMPS = [
    (22, 12, 6.0, 9), (25, 45, 4.0, 12), (-25, 133, 9.0, 12), (-24, 22, 5.0, 14), (-12, -55, 2.5, 10),
    (63, 105, -20.0, 7), (60, -100, -15.0, 7), (73, -40, -10.0, 14), (-82, 60, -16.0, 8), (52, -25, 6.0, 9),
    (14, 78, 3.5, 14), (-5, 115, 1.5, 16), (-41, 173, 7.0, 22), (-36, -64, 4.0, 14),
    # weather systems (these drift east in the "catch" shot)
    (8, -150, -3.2, 18), (-30, -15, 3.0, 16), (40, 165, -4.0, 14), (-40, -110, 3.0, 14), (2, 30, -2.5, 20),
]
P_BUMPS = [
    (52, 100, 24.0, 9), (35, -35, 10.0, 12), (-30, -100, 9.0, 12), (-32, 75, 9.0, 12), (-30, -15, 7.0, 12),
    (55, -170, -16.0, 9), (62, -30, -15.0, 9), (-60, 30, -12.0, 8), (-60, 150, -12.0, 8), (-62, -90, -10.0, 8),
    (12, 100, -4.0, 14), (-10, -60, -3.0, 14), (20, -140, 5.0, 12),
]
WEATHER_T = range(14, len(T_BUMPS))   # indices that drift
T_OFFSET = 0.0                        # set by tune(); keeps the narrated 27 / 22 exact
P_BASE = 1012.0


def unit(lat, lon):
    lat, lon = np.asarray(lat, float) * D2R, np.asarray(lon, float) * D2R
    return np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], -1)


def _bumps(p, bumps, drift=0.0, moving=()):
    out = np.zeros(p.shape[:-1])
    for i, (la, lo, a, k) in enumerate(bumps):
        c = unit(la, lo + (drift if i in moving else 0.0))
        out += a * np.exp(k * (p @ c - 1.0))
    return out


def T(lat, lon, drift=0.0, offset=None):
    """Air temperature, deg C. drift (deg of longitude) moves the weather systems east."""
    p = unit(lat, lon)
    s = np.sin(np.asarray(lat, float) * D2R)
    base = 27.0 - 47.0 * s ** 2 - 6.0 * s
    return base + _bumps(p, T_BUMPS, drift, WEATHER_T) + (T_OFFSET if offset is None else offset)


def P(lat, lon):
    """Sea-level pressure, hPa: subtropical highs near +-30, subpolar lows near +-60, plus systems."""
    la = np.asarray(lat, float)
    base = P_BASE + 6.0 * np.exp(-((np.abs(la) - 30) / 12) ** 2) - 9.0 * np.exp(-((np.abs(la) - 62) / 10) ** 2)
    return base + _bumps(unit(lat, lon), P_BUMPS)


def anti(lat, lon):
    return -np.asarray(lat, float), (np.asarray(lon, float) + 360.0) % 360.0 - 180.0


def gT(lat, lon, **kw):
    a, b = anti(lat, lon)
    return T(lat, lon, **kw) - T(a, b, **kw)


def gP(lat, lon):
    a, b = anti(lat, lon)
    return P(lat, lon) - P(a, b)


# ---------- the equator turn ----------
def equator_start():
    """Longitude lon0 on the equator where T(lon0) - T(opposite) = +5 exactly (the 27 / 22 start).
    Picks the root whose half-turn (eastward) has exactly one crossing, nearest a 100 deg turn."""
    lons = np.arange(-180, 180, 0.05)
    g = gT(0 * lons, lons)
    best = None
    for i in np.nonzero(np.diff(np.sign(g - 5.0)))[0]:
        l0 = brentq(lambda x: gT(0.0, x) - 5.0, lons[i], lons[i + 1])
        th = np.arange(0.0, 180.0, 0.05)
        gg = gT(0 * th, l0 + th)
        z = np.nonzero(np.diff(np.sign(gg)))[0]
        if len(z) == 1:
            score = abs(th[z[0]] - 100)
            if best is None or score < best[0]:
                best = (score, l0)
    return best[1]


def equator_cross(l0):
    th = brentq(lambda t: gT(0.0, l0 + t), 0.0, 179.99)
    return th


# ---------- the matching line (zero set of gT) ----------
def contours(F, lats, lons, level=0.0):
    """Marching squares on a lat/lon grid -> list of polylines [(lat, lon), ...], joined across the seam."""
    segs = []
    ny, nx = F.shape
    for j in range(ny - 1):
        for i in range(nx - 1):
            q = [F[j, i], F[j, i + 1], F[j + 1, i + 1], F[j + 1, i]]
            c = [(lats[j], lons[i]), (lats[j], lons[i + 1]), (lats[j + 1], lons[i + 1]), (lats[j + 1], lons[i])]
            pts = []
            for e in range(4):
                a, b = q[e] - level, q[(e + 1) % 4] - level
                if (a < 0) != (b < 0):
                    f = a / (a - b)
                    pts.append((c[e][0] + f * (c[(e + 1) % 4][0] - c[e][0]), c[e][1] + f * (c[(e + 1) % 4][1] - c[e][1])))
            if len(pts) == 2:
                segs.append(tuple(pts))
            elif len(pts) == 4:
                segs += [(pts[0], pts[1]), (pts[2], pts[3])]
    key = lambda p: (round(p[0], 6), round((p[1] + 180) % 360 - 180, 6) if abs(abs(p[1]) - 180) > 1e-9 else 180.0)
    adj = {}
    for a, b in segs:
        adj.setdefault(key(a), []).append(key(b))
        adj.setdefault(key(b), []).append(key(a))
    seen, lines = set(), []
    for s in adj:
        if s in seen:
            continue
        line, cur, prev = [s], s, None
        seen.add(s)
        while True:
            nxt = [n for n in adj[cur] if n != prev and n not in seen]
            if not nxt:
                break
            prev, cur = cur, nxt[0]
            seen.add(cur)
            line.append(cur)
        lines.append(line)
    return lines


def seam():
    """The longest zero-line of gT: the loop that carries every point and its antipode."""
    lats, lons = np.linspace(-89.75, 89.75, 360), np.linspace(-180, 180, 721)
    LA, LO = np.meshgrid(lats, lons, indexing="ij")
    lines = contours(gT(LA, LO), lats, lons)
    lines.sort(key=len, reverse=True)
    return lines


def refine(lat, lon):
    """Polish one seam point onto gT = 0 along the latitude direction."""
    f = lambda d: gT(lat + d, lon)
    try:
        return lat + brentq(f, -0.6, 0.6), lon
    except ValueError:
        return lat, lon


def double_point(guess):
    sol = fsolve(lambda v: [gT(v[0], v[1]), gP(v[0], v[1])], guess, xtol=1e-12)
    return float(sol[0]), float((sol[1] + 180) % 360 - 180)


def walk(loop):
    """Start where the pressure mismatch is largest; walk the loop to the start's antipode.
    Returns (path, index of the first sign change of gP along it)."""
    L = np.array(loop)
    gp = gP(L[:, 0], L[:, 1])
    s = int(np.argmax(gp))
    L = np.roll(L, -s, axis=0)
    a = np.array(anti(L[0, 0], L[0, 1]))
    d = np.hypot(L[:, 0] - a[0], ((L[:, 1] - a[1] + 180) % 360) - 180)
    e = int(np.argmin(d))
    path = L[: e + 1]
    gp = gP(path[:, 0], path[:, 1])
    k = int(np.nonzero(np.diff(np.sign(gp)))[0][0])
    return path, k, float(d[e])


def tune():
    """Shift the whole temperature field so the narrated start reads exactly 27.0 / 22.0."""
    global T_OFFSET
    l0 = equator_start()
    T_OFFSET = 27.0 - float(T(0.0, l0, offset=0.0))
    return l0


def build():
    l0 = tune()
    th = equator_cross(l0)
    loops = seam()
    loop = [refine(*q) for q in loops[0]]
    path, k, gap = walk(loop)
    dp = double_point(path[k])
    return dict(l0=l0, th=th, loops=loops, loop=loop, path=path, k=k, gap=gap, dp=dp)


def export(r):
    l0, th = r["l0"], r["th"]
    turn = np.linspace(0, 180, 361)
    out = {
        "convention": "p = (cos lat cos lon, cos lat sin lon, sin lat); F = base(lat) + sum amp*exp(kappa*(p.c-1))",
        "T_bumps": T_BUMPS, "T_weather_idx": list(WEATHER_T), "T_offset": T_OFFSET,
        "T_base": "27 - 47 s^2 - 6 s, s = sin lat",
        "P_bumps": P_BUMPS, "P_base": "1012 + 6 exp(-((|lat|-30)/12)^2) - 9 exp(-((|lat|-62)/10)^2)",
        "equator": {"lon0": l0, "cross_turn": th,
                    "turn": turn.tolist(),
                    "near": T(0 * turn, l0 + turn).round(3).tolist(),
                    "far": T(0 * turn, l0 + 180 + turn).round(3).tolist(),
                    "cross_T": float(T(0.0, l0 + th))},
        "seam_loops": [[[round(a, 3), round(b, 3)] for a, b in ln] for ln in r["loops"]],
        "walk": {"path": [[round(float(a), 3), round(float(b), 3)] for a, b in r["path"]],
                 "cross_index": r["k"]},
        "double_point": {"lat": r["dp"][0], "lon": r["dp"][1], "T": float(T(*r["dp"])), "P": float(P(*r["dp"])),
                         "anti": list(map(float, anti(*r["dp"])))},
        "cities": {"madrid": [40.4168, -3.7038], "kansas_center": [39.8283, -98.5795]},
    }
    path = r["path"]
    a = np.array(anti(path[:, 0], path[:, 1])).T
    out["walk"]["near_T"] = T(path[:, 0], path[:, 1]).round(3).tolist()
    out["walk"]["far_T"] = T(a[:, 0], a[:, 1]).round(3).tolist()
    out["walk"]["near_P"] = P(path[:, 0], path[:, 1]).round(3).tolist()
    out["walk"]["far_P"] = P(a[:, 0], a[:, 1]).round(3).tolist()
    dst = Path(__file__).parents[2] / "three" / "src" / "shots" / "data" / "antipodes_field.json"
    dst.write_text(json.dumps(out))
    (Path(__file__).parent / "build").mkdir(exist_ok=True)
    (Path(__file__).parent / "build" / "field.json").write_text(json.dumps(out))
    return dst


if __name__ == "__main__":
    r = build()
    l0, th = r["l0"], r["th"]
    print(f"offset {T_OFFSET:+.3f}  lon0 {l0:.2f}  T {T(0, l0):.3f} / {T(0, l0 + 180):.3f}")
    print(f"cross after {th:.2f} deg turn, T = {T(0, l0 + th):.3f} at lon {l0 + th:.2f} / {l0 + th - 180:.2f}")
    print("zero-lines:", [len(x) for x in r["loops"]][:8])
    print(f"walk {len(r['path'])} pts, end gap {r['gap']:.3f} deg, pressure cross at {r['k']}")
    dp = r["dp"]
    print(f"double point {dp[0]:.3f},{dp[1]:.3f}  T {T(*dp):.4f}/{T(*anti(*dp)):.4f}  P {P(*dp):.4f}/{P(*anti(*dp)):.4f}")
    lats = np.linspace(-90, 90, 7)
    print("equator T range", T(0 * np.arange(360), np.arange(360)).min().round(1), T(0 * np.arange(360), np.arange(360)).max().round(1))
    print("T range", T(*np.meshgrid(np.linspace(-90, 90, 181), np.linspace(-180, 180, 361))).min().round(1),
          T(*np.meshgrid(np.linspace(-90, 90, 181), np.linspace(-180, 180, 361))).max().round(1))
    print("P range", P(*np.meshgrid(np.linspace(-90, 90, 181), np.linspace(-180, 180, 361))).min().round(1),
          P(*np.meshgrid(np.linspace(-90, 90, 181), np.linspace(-180, 180, 361))).max().round(1))
    print("wrote", export(r))
