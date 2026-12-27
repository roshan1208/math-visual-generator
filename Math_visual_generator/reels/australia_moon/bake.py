"""australia_moon (REELS_PLANS #62, standalone): the geography, from public-domain sources in real/ (git-ignored):
  real/ne10_ind.geojson   Natural Earth 1:10m Admin 0 countries, India point of view (public domain)
  real/world.topo.bathy.200407.3x21600x10800.jpg   NASA Blue Marble Next Generation with topography and bathymetry,
                          July 2004, 21600 x 10800 (public domain)
Writes:
  three/src/shots/data/australia_moon.json   outlines (lat, lon), W-E extremes, widths, Moon site, view crops
  three/public/australia_moon/am_<c>.jpg      regional Blue Marble crops at 500 m/px (the 8k globe is too soft at this zoom)
  three/public/australia_moon/am_base.jpg     the same map at 8192 x 4096 for the rest of the globe
Widths: WGS84 geodesics (Vincenty) between the W-E extremes; the picture uses a sphere of 6,371 km (its chord is what the
camera sees). Australia: Steep Point and Cape Byron (Geoscience Australia's named extremes). India and the UK: the
westernmost and easternmost vertices of their Natural Earth outlines (islands under 1,000 km^2 left out).
Run: python bake.py"""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
OUT = ROOT / 'three/src/shots/data/australia_moon.json'
PUB = ROOT / 'three/public/australia_moon'
R_SPHERE = 6371.0             # the globe in the picture (mean radius)
MOON_KM = 3474.8              # NASA Moon fact sheet: volumetric mean radius 1,737.4 km
CAPES = {'steep_point': (-26.1514, 113.1550), 'cape_byron': (-28.6375, 153.6372)}   # 26 09'05"S 113 09'18"E; 28 38'15"S 153 38'14"E
GOI_INDIA_EW = 2933.0         # Government of India (Know India): "2,933 km from east to west"
# crops [lon0, lon1, lat0, lat1] and the reel's country keys
CROPS = {'uk': (-24.0, 16.0, 38.0, 70.0), 'india': (56.0, 110.0, -6.0, 46.0), 'australia': (96.0, 172.0, -58.0, 4.0)}
A3 = {'uk': 'GBR', 'india': 'IND', 'australia': 'AUS'}
LABEL = {'uk': 'THE UK', 'india': 'INDIA', 'australia': 'AUSTRALIA'}


def vincenty(p1, p2):
    """WGS84 inverse geodesic distance in km (Vincenty 1975)."""
    a, f = 6378137.0, 1 / 298.257223563
    b = (1 - f) * a
    (la1, lo1), (la2, lo2) = p1, p2
    L = math.radians(lo2 - lo1)
    U1, U2 = math.atan((1 - f) * math.tan(math.radians(la1))), math.atan((1 - f) * math.tan(math.radians(la2)))
    sU1, cU1, sU2, cU2 = math.sin(U1), math.cos(U1), math.sin(U2), math.cos(U2)
    lam = L
    for _ in range(200):
        sl, cl = math.sin(lam), math.cos(lam)
        ss = math.hypot(cU2 * sl, cU1 * sU2 - sU1 * cU2 * cl)
        cs = sU1 * sU2 + cU1 * cU2 * cl
        sig = math.atan2(ss, cs)
        sa = cU1 * cU2 * sl / ss
        c2a = 1 - sa * sa
        c2m = cs - 2 * sU1 * sU2 / c2a if c2a else 0.0
        C = f / 16 * c2a * (4 + f * (4 - 3 * c2a))
        lp = lam
        lam = L + (1 - C) * f * sa * (sig + C * ss * (c2m + C * cs * (-1 + 2 * c2m * c2m)))
        if abs(lam - lp) < 1e-13:
            break
    u2 = c2a * (a * a - b * b) / (b * b)
    A = 1 + u2 / 16384 * (4096 + u2 * (-768 + u2 * (320 - 175 * u2)))
    B = u2 / 1024 * (256 + u2 * (-128 + u2 * (74 - 47 * u2)))
    ds = B * ss * (c2m + B / 4 * (cs * (-1 + 2 * c2m * c2m) - B / 6 * c2m * (-3 + 4 * ss * ss) * (-3 + 4 * c2m * c2m)))
    return b * A * (sig - ds) / 1000.0


def unit(lat, lon):
    la, lo = math.radians(lat), math.radians(lon)
    return np.array([math.cos(la) * math.cos(lo), math.sin(la), -math.cos(la) * math.sin(lo)])   # the hero's frame: +y north, east = -z at lon 90


def chord(p1, p2, R=R_SPHERE):
    return float(np.linalg.norm(unit(*p1) - unit(*p2)) * R)


def ring_area_km2(ring):
    lon, lat = np.array(ring).T
    x = np.radians(lon) * R_SPHERE * np.cos(np.radians(lat.mean()))
    y = np.radians(lat) * R_SPHERE
    return 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))


def simplify(pts, tol):
    """Douglas-Peucker on (lon, lat) degrees."""
    pts = np.asarray(pts, float)
    if len(pts) < 4:
        return pts
    if np.allclose(pts[0], pts[-1]):            # a closed ring: split at the vertex farthest from the start
        k = int(np.argmax(np.hypot(*(pts - pts[0]).T)))
        return np.concatenate([simplify(pts[:k + 1], tol), simplify(pts[k:], tol)[1:]])
    keep = np.zeros(len(pts), bool); keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        i, j = stack.pop()
        if j <= i + 1:
            continue
        a, b = pts[i], pts[j]
        ab = b - a
        n = np.hypot(*ab) or 1e-12
        d = np.abs(ab[0] * (pts[i + 1:j, 1] - a[1]) - ab[1] * (pts[i + 1:j, 0] - a[0])) / n
        k = int(np.argmax(d))
        if d[k] > tol:
            m = i + 1 + k
            keep[m] = True
            stack += [(i, m), (m, j)]
    return pts[keep]


def main():
    geo = json.loads((HERE / 'real/ne10_ind.geojson').read_text(encoding='utf-8'))
    feats = {f['properties']['ADM0_A3']: f for f in geo['features']}
    data = {'R': R_SPHERE, 'moon_km': MOON_KM, 'countries': {}, 'source': 'Natural Earth 10m admin-0 (India POV); NASA Blue Marble NG topo-bathy July 2004'}
    Image.MAX_IMAGE_PIXELS = None
    bm = Image.open(HERE / 'real/world.topo.bathy.200407.3x21600x10800.jpg')
    PUB.mkdir(parents=True, exist_ok=True)
    bm.resize((8192, 4096), Image.LANCZOS).save(PUB / 'am_base.jpg', quality=92)
    for key, a3 in A3.items():
        g = feats[a3]['geometry']
        polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        rings = [p[0] for p in polys if ring_area_km2(p[0]) >= 1000.0]
        allpts = np.concatenate([np.array(r) for r in rings])
        w = allpts[np.argmin(allpts[:, 0])]; e = allpts[np.argmax(allpts[:, 0])]
        west, east = (float(w[1]), float(w[0])), (float(e[1]), float(e[0]))
        if key == 'australia':
            outline_w, outline_e = west, east
            west, east = CAPES['steep_point'], CAPES['cape_byron']
        width = vincenty(west, east)
        mid = unit(*west) + unit(*east); mid /= np.linalg.norm(mid)
        mlat, mlon = math.degrees(math.asin(mid[1])), math.degrees(math.atan2(-mid[2], mid[0]))
        c = {'label': LABEL[key], 'west': west, 'east': east, 'width_km': round(width, 1), 'chord_km': round(chord(west, east), 1),
             'site': [round(mlat, 4), round(mlon, 4)],
             'rings': [[[round(lat, 3), round(lon, 3)] for lon, lat in simplify(r, 0.02)] for r in rings],
             'crop': {'file': f'australia_moon/am_{key}.jpg', 'box': CROPS[key]}}
        if key == 'australia':
            c['outline_west'], c['outline_east'] = outline_w, outline_e
            c['outline_width_km'] = round(vincenty(outline_w, outline_e), 1)
        data['countries'][key] = c
        lon0, lon1, lat0, lat1 = CROPS[key]
        px = lambda lon: int(round((lon + 180) / 360 * bm.width))
        py = lambda lat: int(round((90 - lat) / 180 * bm.height))
        crop = bm.crop((px(lon0), py(lat1), px(lon1), py(lat0)))
        crop.save(PUB / f'am_{key}.jpg', quality=92)
        print(f"{key:9s} W {west} E {east}: {width:,.1f} km geodesic, chord {c['chord_km']:,.1f} km, site {c['site']}, "
              f"{len(rings)} rings / {sum(len(r) for r in c['rings'])} pts, crop {crop.size}")
    OUT.write_text(json.dumps(data, separators=(',', ':')))
    print('wrote', OUT, OUT.stat().st_size // 1024, 'kB')


if __name__ == '__main__':
    main()
