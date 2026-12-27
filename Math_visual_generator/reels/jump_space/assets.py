"""jump_space assets: one terrain mesh per world, built as a polar grid around the jump site (cm-dense under the
jumper's boots, coarse at the horizon, all the way round for the small bodies so they can be seen whole when we rise).
Local frame: the jump site at the origin, +y up, x east, z south (right-handed). Heights:
  Moon, Ceres   sphere of the mean radius + a crater field (N(>D) ~ D^-2) + band-limited gradient noise
  Deimos        a sphere of its 6.2 km mean radius (as in bake.py) + soft, filled craters;
                albedo from NASA's Deimos map (real/deimos.jpg)
  Bennu         the real OSIRIS-REx shape model (real/bennu.stl, NASA 3D Resources) as a radius map + boulders
Rocks/boulders are instances (position, normal, size, yaw, variant, albedo) with power-law sizes, only where a rock of
that size can be seen. Writes three/public/js_<world>_pos.bin (float32 xyz), js_<world>_alb.bin (uint8),
three/public/js_detail_n.png (tileable regolith normal map, 1.6 m tile) and three/src/shots/data/jump_space_worlds.json.
Run: python assets.py"""
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
PUB = ROOT / 'three' / 'public'
DATA = ROOT / 'three' / 'src' / 'shots' / 'data' / 'jump_space_worlds.json'
NR, NA = 340, 720


# ---------------- noise ----------------
_rng = np.random.default_rng(7)
_PERM = np.concatenate([_rng.permutation(256)] * 2)
_G = _rng.normal(size=(256, 3)); _G /= np.linalg.norm(_G, axis=1, keepdims=True)


def perlin3(p):
    p = np.asarray(p, float)
    i0 = np.floor(p).astype(np.int64); f = p - i0
    u = f * f * f * (f * (f * 6 - 15) + 10)
    out = 0.0
    res = np.zeros(len(p))
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                ix = (i0[:, 0] + dx) & 255; iy = (i0[:, 1] + dy) & 255; iz = (i0[:, 2] + dz) & 255
                h = _PERM[_PERM[_PERM[ix] + iy] + iz]
                g = _G[h]
                d = f - np.array([dx, dy, dz])
                w = (u[:, 0] if dx else 1 - u[:, 0]) * (u[:, 1] if dy else 1 - u[:, 1]) * (u[:, 2] if dz else 1 - u[:, 2])
                res += w * np.einsum('ij,ij->i', g, d)
    return res + out


def fbm(P, spacing, lam0, lam1, amp, beta, seed=0):
    """sum of octaves from wavelength lam0 down to lam1; amplitude amp * lam^beta; each octave fades out where the
    mesh is too coarse to carry it (wavelength < 3 vertex spacings), so far terrain doesn't alias into spikes"""
    h = np.zeros(len(P)); lam = lam0; o = 0
    off = np.array([17.3, 91.1, 43.7]) * (seed + 1)
    while lam >= lam1:
        fade = np.clip(lam / (3 * spacing) - 1, 0, 1)
        if fade.any():
            h += amp * lam ** beta * fade * perlin3(P / lam + off * (o + 1))
        lam *= 0.5; o += 1
    return h


# ---------------- the polar grid ----------------
def grid(s_max, s_min=0.012):
    s = np.concatenate([[0.0], np.geomspace(s_min, s_max, NR)])
    phi = np.linspace(0, 2 * np.pi, NA + 1)
    S, PH = np.meshgrid(s, phi, indexing='ij')
    ds = np.gradient(s)
    spacing = np.maximum(ds[:, None], S * 2 * np.pi / NA) + 1e-4
    return S, PH, spacing


def basis(u, north=np.array([0.0, 0.0, 1.0])):
    u = u / np.linalg.norm(u)
    e = np.cross(north, u)
    if np.linalg.norm(e) < 1e-6:
        e = np.array([1.0, 0, 0])
    e /= np.linalg.norm(e)
    n = np.cross(u, e)
    return np.stack([e, u, -n], axis=1)            # columns: local x (east), y (up), z (south) in body coords


def dirs_from_grid(S, PH, Rref, M):
    th = S / Rref
    loc = np.stack([np.sin(th) * np.cos(PH), np.cos(th), np.sin(th) * np.sin(PH)], -1)
    return loc @ M.T                               # unit directions in body coords


# ---------------- craters, rocks ----------------
def crater_field(rng, C, d_min, d_max, vis, r_max, keep_clear=2.0):
    """craters (x, z, D, depth ratio) in the local tangent plane: N(>D) = C D^-2 per m^2, each placed only within
    vis * D of the site (smaller ones can't be seen farther out)"""
    out = []
    D = d_min
    while D < d_max:
        D2 = D * 1.6
        dens = C * (D ** -2 - D2 ** -2)
        R = min(r_max, vis * D)
        n = rng.poisson(dens * np.pi * R * R)
        r = R * np.sqrt(rng.random(n)); a = rng.random(n) * 2 * np.pi
        dd = D * (D2 / D) ** rng.random(n)
        for ri, ai, Di in zip(r, a, dd):
            if ri < Di / 2 + keep_clear:
                continue
            out.append((ri * np.cos(ai), ri * np.sin(ai), Di, rng.uniform(0.08, 0.2)))
        D = D2
    return np.array(out) if out else np.zeros((0, 4))


def crater_height(xz, craters, soft=1.0):
    h = np.zeros(len(xz))
    if not len(craters):
        return h
    tree = cKDTree(xz)
    for x, z, D, dr in craters:
        R = D / 2
        idx = tree.query_ball_point((x, z), 2.6 * R)
        if not idx:
            continue
        idx = np.array(idx)
        rho = np.hypot(xz[idx, 0] - x, xz[idx, 1] - z) / R
        depth, rim = dr * D, 0.035 * D * soft
        inner = (depth + rim) * rho ** 2 - depth
        outer = rim * np.clip(rho, 1, None) ** -3 * np.clip((2.6 - rho) / 1.6, 0, 1)
        prof = np.where(rho < 1, inner, outer)
        w = np.clip((rho - 0.85) / 0.3, 0, 1); w = w * w * (3 - 2 * w)          # smooth the rim crest
        prof = np.where((rho > 0.85) & (rho < 1.15), inner * (1 - w) + outer * w, prof)
        h[idx] += prof * soft
    return h


def rocks_field(rng, C, a, d_min, d_max, vis, r_max, keep_clear=0.9, cap=4000):
    out = []
    D = d_min
    while D < d_max and len(out) < cap:
        D2 = D * 1.6
        dens = C * (D ** -a - D2 ** -a)
        R = min(r_max, vis * D)
        n = rng.poisson(dens * np.pi * R * R)
        r = R * np.sqrt(rng.random(n)); ang = rng.random(n) * 2 * np.pi
        dd = D * (D2 / D) ** rng.random(n)
        for ri, ai, Di in zip(r, ang, dd):
            if ri < keep_clear + Di / 2:
                continue
            out.append((ri * np.cos(ai), ri * np.sin(ai), Di))
        D = D2
    return np.array(out[:cap])


# ---------------- worlds ----------------
def flat_world(name, R, s_max, crater_C, rock_C, rock_a, amp, beta, alb0, alb_var, seed, soft=1.0):
    rng = np.random.default_rng(seed)
    S, PH, sp = grid(s_max)
    X, Z = S * np.cos(PH), S * np.sin(PH)
    xz = np.stack([X.ravel(), Z.ravel()], 1)
    craters = crater_field(rng, crater_C, 0.35, 900, 70, s_max)
    hc = crater_height(xz, craters, soft)
    P3 = np.stack([X.ravel(), np.zeros(X.size), Z.ravel()], 1)
    hn = fbm(P3 + [0, 13.1, 0], sp.ravel(), 1600, 0.05, amp, beta, seed)
    h = hc + hn
    h -= h[0]                                       # the site at y = 0
    # sphere drop (true curvature) + heights
    th = S.ravel() / R
    x = (R + h) * np.sin(th) * np.cos(PH.ravel()); z = (R + h) * np.sin(th) * np.sin(PH.ravel())
    y = (R + h) * np.cos(th) - R
    # albedo: fbm patches, brighter fresh crater interiors (small, deep ones), darker old ground
    alb = alb0 + alb_var * fbm(P3 + [0, 71.0, 0], sp.ravel(), 400, 2.0, 1.0, 0.0, seed + 5)
    fresh = np.zeros(len(xz))
    tree = cKDTree(xz)
    for cx, cz, D, dr in craters:
        if dr > 0.15 and D < 40:
            idx = tree.query_ball_point((cx, cz), 1.8 * D)
            if idx:
                idx = np.array(idx); rho = np.hypot(xz[idx, 0] - cx, xz[idx, 1] - cz) / (D / 2)
                fresh[idx] = np.maximum(fresh[idx], np.clip(1.6 - rho * 0.45, 0, 1) * 0.6)
    alb = np.clip(alb + 0.12 * fresh, 0.02, 1)
    pos = np.stack([x, y, z], 1).astype(np.float32)
    # rocks
    rk = rocks_field(rng, rock_C, rock_a, 0.06, 3.0, 45, min(s_max, 260))
    rocks = place_rocks_flat(rk, rng, R, craters, soft, seed, amp, beta, alb0)
    return pos, alb, rocks, dict(R=R, centre=[0, -R, 0], kind='flat')


def place_rocks_flat(rk, rng, R, craters, soft, seed, amp, beta, alb0):
    if not len(rk):
        return []
    xz = rk[:, :2]
    P3 = np.stack([xz[:, 0], np.zeros(len(xz)), xz[:, 1]], 1)
    sp = np.full(len(xz), 0.01)
    # same height function as the mesh (site-relative offset handled by sampling the site too)
    h = crater_height(np.vstack([[0, 0], xz]), craters, soft) + fbm(np.vstack([[0, 13.1, 0], P3 + [0, 13.1, 0]]), np.concatenate([[0.01], sp]), 1600, 0.05, amp, beta, seed)
    h = h[1:] - h[0]
    r = np.hypot(xz[:, 0], xz[:, 1]); th = r / R; ph = np.arctan2(xz[:, 1], xz[:, 0])
    x = (R + h) * np.sin(th) * np.cos(ph); z = (R + h) * np.sin(th) * np.sin(ph); y = (R + h) * np.cos(th) - R
    n = np.stack([np.sin(th) * np.cos(ph), np.cos(th), np.sin(th) * np.sin(ph)], 1)
    out = []
    for i in range(len(rk)):
        s = rk[i, 2]
        out.append([round(float(x[i]), 3), round(float(y[i] - 0.28 * s), 3), round(float(z[i]), 3),
                    round(float(n[i, 0]), 4), round(float(n[i, 1]), 4), round(float(n[i, 2]), 4),
                    round(float(s), 3), round(float(rng.random() * 6.283), 3), int(rng.integers(4)),
                    round(float(np.clip(alb0 * rng.uniform(0.8, 1.5), 0.03, 1)), 3)])
    return out


def body_world(name, radius_fn, site_u, north, s_max, crater_C, rock_list_fn, amp, beta, alb_fn, seed, soft):
    """a small body seen whole: the polar grid covers it all; site_u = jump site direction in body coords"""
    rng = np.random.default_rng(seed)
    u = site_u / np.linalg.norm(site_u)
    M = basis(u, north)
    R_site = float(radius_fn(u[None])[0])
    S, PH, sp = grid(s_max)
    D = dirs_from_grid(S, PH, R_site, M).reshape(-1, 3)
    Rd = radius_fn(D)
    P = D * Rd[:, None]                               # body coords on the base shape
    # craters / local roughness in the tangent plane near the site, noise on the 3D body everywhere
    loc = (P - u * R_site) @ M
    craters = crater_field(rng, crater_C, 0.35, 0.25 * s_max, 70, s_max)
    hc = crater_height(loc[:, [0, 2]], craters, soft) * np.clip(1 - np.linalg.norm(loc[:, [0, 2]], axis=1) / (0.4 * s_max), 0, 1)
    hn = fbm(P, sp.ravel(), 0.25 * R_site, 0.05, amp, beta, seed)
    h = hc + hn
    h -= h[0]
    P = D * (Rd + h)[:, None]
    loc = (P - u * R_site) @ M
    # level the frame: on a non-spherical body the ground at the site is tilted to the radial direction, so +y becomes
    # the normal of the ground plane fitted within ~2% of the radius (the jumper stands, and jumps, square to the ground)
    near = loc[np.linalg.norm(loc, axis=1) < 0.02 * R_site]
    c0 = near.mean(0)
    n = np.linalg.svd(near - c0, full_matrices=False)[2][2]
    n = n if n[1] > 0 else -n
    ax = np.cross(n, [0, 1.0, 0]); sa = np.linalg.norm(ax); ca = n[1]
    if sa > 1e-9:
        ax /= sa
        K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
        Rm = np.eye(3) + sa * K + (1 - ca) * K @ K
    else:
        Rm = np.eye(3)
    print(f'{name}: ground tilt at the site {np.degrees(np.arccos(np.clip(ca, -1, 1))):.1f} deg (levelled)')
    M = M @ Rm.T
    loc = loc @ Rm.T
    alb = alb_fn(D, P, sp.ravel())
    rocks = rock_list_fn(rng, M, u, R_site, radius_fn, craters, soft, amp, beta, seed)
    return loc.astype(np.float32), alb, rocks, dict(R=R_site, centre=list(map(float, (-u * R_site) @ M)), M=M.tolist(), kind='body')


def deimos():
    a, b, c = 7500.0, 6100.0, 5200.0                # Hill frame: x away from Mars (long axis), y along the orbit, z normal
    def radius(D):   # drawn as a sphere of the 6.2 km mean radius, the same body the physics uses (no public shape model here)
        return np.full(len(D), 6200.0) + 0 * (a + b + c)
    site = np.array([-0.259, 0.0, 0.966])            # the same site as bake.py: Mars 15 deg above the horizon
    img = np.asarray(Image.open(HERE / 'real' / 'deimos.jpg').convert('L'), float) / 255
    H, W = img.shape
    def alb(D, P, sp):
        bx, by, bz = -D[:, 0], -D[:, 1], D[:, 2]       # IAU body frame: +x toward Mars (prime meridian), z = spin = orbit normal
        lon = np.mod(np.arctan2(by, bx), 2 * np.pi); lat = np.arcsin(np.clip(bz, -1, 1))
        px = np.clip((lon / (2 * np.pi) * W).astype(int), 0, W - 1); py = np.clip(((0.5 - lat / np.pi) * H).astype(int), 0, H - 1)
        m = img[py, px]
        m = (m - m.mean()) / (m.std() + 1e-6)
        return np.clip(0.30 + 0.05 * m + 0.04 * fbm(P, sp, 600, 1.0, 1.0, 0.0, 3), 0.05, 1)
    def rocks(rng, M, u, R_site, radius_fn, craters, soft, amp, beta, seed):
        rk = rocks_field(rng, 0.0009, 2.6, 0.08, 6.0, 40, 400)
        return place_on_body(rk, rng, M, u, R_site, radius_fn, craters, soft, amp, beta, seed, 0.3)
    return body_world('deimos', radius, site, np.array([0, 0, 1.0]), np.pi * 6200, 0.004, rocks, 0.02, 0.9, alb, 31, 0.45)


def place_on_body(rk, rng, M, u, R_site, radius_fn, craters, soft, amp, beta, seed, alb0, extra=None):
    if not len(rk) and extra is None:
        return []
    pts = []
    if len(rk):
        th = np.hypot(rk[:, 0], rk[:, 1]) / R_site; ph = np.arctan2(rk[:, 1], rk[:, 0])
        loc = np.stack([np.sin(th) * np.cos(ph), np.cos(th), np.sin(th) * np.sin(ph)], 1)
        pts.append((loc @ M.T, rk[:, 2]))
    if extra is not None:
        pts.append(extra)
    D = np.vstack([p[0] for p in pts]); S = np.concatenate([p[1] for p in pts])
    D /= np.linalg.norm(D, axis=1, keepdims=True)
    Dall = np.vstack([u[None], D])
    Rd = radius_fn(Dall)
    P = Dall * Rd[:, None]
    loc = (P - u * R_site) @ M
    hc = crater_height(loc[:, [0, 2]], craters, soft)
    hn = fbm(P, np.full(len(P), 0.02), 0.25 * R_site, 0.05, amp, beta, seed)
    h = hc + hn; h = h[1:] - h[0]
    P = D * (Rd[1:] + h)[:, None]
    loc = (P - u * R_site) @ M
    nrm = D @ M
    out = []
    for i in range(len(D)):
        s = S[i]
        p = loc[i] - nrm[i] * 0.3 * s
        out.append([round(float(p[0]), 3), round(float(p[1]), 3), round(float(p[2]), 3),
                    round(float(nrm[i, 0]), 4), round(float(nrm[i, 1]), 4), round(float(nrm[i, 2]), 4),
                    round(float(s), 3), round(float(rng.random() * 6.283), 3), int(rng.integers(4)),
                    round(float(np.clip(alb0 * rng.uniform(0.6, 1.7), 0.03, 1)), 3)])
    return out


def bennu():
    b = (HERE / 'real' / 'bennu.stl').read_bytes()
    n = int(np.frombuffer(b[80:84], '<u4')[0])
    dt = np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
    V = np.frombuffer(b[84:84 + n * 50], dt)['v'].reshape(-1, 3).astype(float) * 1000.0   # km -> m
    V = np.unique(np.round(V, 3), axis=0)
    V -= V.mean(0)
    r = np.linalg.norm(V, axis=1); Vu = V / r[:, None]
    tree = cKDTree(Vu)
    def radius(D):
        d, i = tree.query(D, k=6)
        w = 1 / (d + 1e-5) ** 2
        return (r[i] * w).sum(1) / w.sum(1)
    # jump site: 15-35 deg latitude (spin axis = model z), local radius closest to the 245 m bake.py uses
    lat = np.degrees(np.arcsin(Vu[:, 2]))
    cand = np.where((lat > 15) & (lat < 35))[0]
    k = cand[np.argmin(np.abs(radius(Vu[cand]) - 245.0))]
    site = Vu[k]
    print(f'bennu site lat {lat[k]:.1f} lon {np.degrees(np.arctan2(site[1], site[0])):.1f}  r {radius(site[None])[0]:.1f} m; model mean radius {r.mean():.1f} m')
    def alb(D, P, sp):
        return np.clip(0.22 + 0.05 * fbm(P, sp, 60, 0.5, 1.0, 0.0, 9), 0.04, 1)
    def rocks(rng, M, u, R_site, radius_fn, craters, soft, amp, beta, seed):
        # near the site: N(>D) = 0.108 D^-2.9 per m^2 (Bennu's boulder counts), seen within 26 D; plus every boulder > 6 m on the body
        rk = rocks_field(rng, 0.3, 2.6, 0.2, 6.0, 30, 600, keep_clear=0.9, cap=5000)   # denser than the global count: the ground shot sits in a boulder field, as OSIRIS-REx saw most of Bennu
        area = 4 * np.pi * 250.0 ** 2
        sizes = []
        Dd = 6.0
        while Dd < 60:
            D2 = Dd * 1.5; nn = rng.poisson(area * 0.108 * (Dd ** -2.9 - D2 ** -2.9)); sizes += list(Dd * (D2 / Dd) ** rng.random(nn)); Dd = D2
        G = rng.normal(size=(len(sizes), 3))
        G /= np.linalg.norm(G, axis=1, keepdims=True)
        keep = (G @ u) < np.cos(np.radians(10))          # leave the site's own sky clear of giant ones
        return place_on_body(rk, rng, M, u, R_site, radius_fn, craters, soft, amp, beta, seed, 0.2, (G[keep], np.array(sizes)[keep]))
    return body_world('bennu', radius, site, np.array([0, 0, 1.0]), np.pi * 260, 0.0006, rocks, 0.03, 0.9, alb, 41, 0.6)


def detail_normal(n=1024, tile=1.6, seed=3):
    rng = np.random.default_rng(seed)
    f = np.fft.fftfreq(n)[:, None] ** 2 + np.fft.fftfreq(n)[None, :] ** 2
    f[0, 0] = 1
    spec = (rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n))) * f ** -0.95
    spec[0, 0] = 0
    h = np.real(np.fft.ifft2(spec)); h = h / h.std() * 0.004                       # ~4 mm rms regolith roughness
    yy, xx = np.mgrid[0:n, 0:n]
    for _ in range(900):                                                            # pebbles and tiny pits (wrapped)
        cx, cy, rr = rng.random() * n, rng.random() * n, rng.uniform(2, 14)
        dx = (xx - cx + n / 2) % n - n / 2; dy = (yy - cy + n / 2) % n - n / 2
        d2 = (dx * dx + dy * dy) / (rr * rr)
        m = d2 < 1
        if rng.random() < 0.7:
            h[m] += np.sqrt(1 - d2[m]) * rr * tile / n * 0.7
        else:
            h[m] -= (1 - d2[m]) * rr * tile / n * 0.4
    px = tile / n
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * px); gz = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * px)
    nn = np.stack([-gx, -gz, np.ones_like(h)], -1); nn /= np.linalg.norm(nn, axis=-1, keepdims=True)
    Image.fromarray(((nn * 0.5 + 0.5) * 255).astype(np.uint8)).save(PUB / 'js_detail_n.png')
    return tile


def main():
    out = {'NR': NR, 'NA': NA}
    worlds = {
        'moon': lambda: flat_world('moon', 1.7374e6, 5000, 0.03, 0.004, 2.5, 0.006, 0.85, 0.30, 0.05, 11),
        'ceres': lambda: flat_world('ceres', 4.697e5, 4000, 0.018, 0.002, 2.5, 0.009, 0.85, 0.24, 0.04, 21, 0.7),
        'deimos': deimos,
        'bennu': bennu,
    }
    for name, fn in worlds.items():
        pos, alb, rocks, meta = fn()
        (PUB / f'js_{name}_pos.bin').write_bytes(pos.astype('<f4').tobytes())
        (PUB / f'js_{name}_alb.bin').write_bytes((np.clip(alb, 0, 1) * 255).astype(np.uint8).tobytes())
        meta['rocks'] = rocks
        out[name] = meta
        print(f'{name:7s} verts {len(pos):,}  rocks {len(rocks):,}  y range {pos[:, 1].min():.1f}..{pos[:, 1].max():.1f}  near-site y {pos[1:NA, 1].min():.3f}..{pos[1:NA, 1].max():.3f}')
    out['detail_tile'] = detail_normal()
    DATA.write_text(json.dumps(out, separators=(',', ':')))
    print('wrote', DATA, DATA.stat().st_size // 1024, 'kB')


if __name__ == '__main__':
    main()
