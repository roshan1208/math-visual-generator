"""orange_stack: the real packing counts for "Do 1.3 million Earths fit in the Sun?"

Units: Earth radius = 1. The Sun's radius is RS = 695,700 km / 6,371 km = 109.198 Earth radii (IAU nominal solar
radius, Earth's mean radius), so an Earth's centre must stay within RC = RS - 1 of the Sun's centre.

1. POUR (random): sequential gravitational deposition ("drop and roll", Visscher & Bolsterli 1972). Earths are
   dropped one at a time at random points over the opening and fall (-y); on contact they roll, frictionless and
   quasi-static, along the steepest feasible downhill direction until 3 supports (Earths or the Sun's wall) hold them.
   The pour stops when the top is full: no drop point leaves room for one more Earth.
2. STACK (lattice): the grocer's orange pyramid = face-centred cubic, the densest possible (Kepler, Hales). Count
   lattice sites inside the sphere, best of many offsets. Hex layers face the camera (normal z), so the cut face
   shows the perfect honeycomb.
3. MELT: no gaps, so the count is the volume ratio RS^3 = 1,302,083.

Writes reels/orange_stack/build/pack.npz (all positions) and pack.json (counts), read by bake.py and verify.py.
"""
import json
import math
import sys
import time
from pathlib import Path

import numba as nb
import numpy as np

HERE = Path(__file__).parent
RS = 695700.0 / 6371.0
CELL = 2.0
CAP = 8


def grid_dims(rs):
    g = int(math.ceil(2 * rs / CELL)) + 6
    return g, g // 2


@nb.njit(cache=True)
def _cell(v, off):
    return int(math.floor(v / CELL)) + off


@nb.njit(cache=True)
def _gather(P, pos, grid, cnt, off, rad, ids, ds):
    """Earths within `rad` cells of P: indices and centre distances. Returns how many."""
    cx, cy, cz = _cell(P[0], off), _cell(P[1], off), _cell(P[2], off)
    k = 0
    for i in range(cx - rad, cx + rad + 1):
        for j in range(cy - rad, cy + rad + 1):
            for l in range(cz - rad, cz + rad + 1):
                c = cnt[i, j, l]
                for m in range(c):
                    q = grid[i, j, l, m]
                    dx, dy, dz = P[0] - pos[q, 0], P[1] - pos[q, 1], P[2] - pos[q, 2]
                    ids[k] = q
                    ds[k] = math.sqrt(dx * dx + dy * dy + dz * dz)
                    k += 1
    return k


@nb.njit(cache=True)
def _solve(g, N, M, best_d, best_S):
    """min |d - g|^2 s.t. N_i . d >= 0 (i < M), by enumerating binding sets of size <= 3 (KKT).
    best_S gets the binding set (-1 padded). Returns |d|."""
    bestv = 1e30
    d = np.empty(3)
    for size in range(0, 4):
        if size > M:
            break
        # iterate combinations
        idx = np.arange(size)
        while True:
            ok = True
            if size == 0:
                d[:] = g
            else:
                # Gram system  (N_S N_S^T) lam = -N_S g
                Gm = np.empty((size, size))
                rhs = np.empty(size)
                for p in range(size):
                    rhs[p] = -(N[idx[p], 0] * g[0] + N[idx[p], 1] * g[1] + N[idx[p], 2] * g[2])
                    for q in range(size):
                        Gm[p, q] = N[idx[p], 0] * N[idx[q], 0] + N[idx[p], 1] * N[idx[q], 1] + N[idx[p], 2] * N[idx[q], 2]
                det = np.linalg.det(Gm)
                if abs(det) < 1e-10:
                    ok = False
                else:
                    lam = np.linalg.solve(Gm, rhs)
                    for p in range(size):
                        if lam[p] < -1e-12:
                            ok = False
                    if ok:
                        d[:] = g
                        for p in range(size):
                            for e in range(3):
                                d[e] += lam[p] * N[idx[p], e]
            if ok:
                for j in range(M):
                    if N[j, 0] * d[0] + N[j, 1] * d[1] + N[j, 2] * d[2] < -1e-9:
                        ok = False
                        break
            if ok:
                v = (d[0] - g[0]) ** 2 + (d[1] - g[1]) ** 2 + (d[2] - g[2]) ** 2
                if v < bestv:
                    bestv = v
                    best_d[:] = d
                    for p in range(3):
                        best_S[p] = idx[p] if p < size else -1
            # next combination
            if size == 0:
                break
            p = size - 1
            while p >= 0 and idx[p] == M - size + p:
                p -= 1
            if p < 0:
                break
            idx[p] += 1
            for q in range(p + 1, size):
                idx[q] = idx[q - 1] + 1
    return math.sqrt(best_d[0] ** 2 + best_d[1] ** 2 + best_d[2] ** 2)


@nb.njit(cache=True)
def pour(rs, nmax, seed, max_fail, max_steps):
    np.random.seed(seed)
    rc = rs - 1.0
    G = int(math.ceil(2 * rs / CELL)) + 6
    off = G // 2
    grid = np.empty((G, G, G, CAP), np.int32)
    cnt = np.zeros((G, G, G), np.int32)
    pos = np.empty((nmax, 3))
    ids = np.empty(1024, np.int64)
    ds = np.empty(1024)
    N = np.empty((16, 3))
    owner = np.empty(16, np.int64)   # neighbour index, or -1 for the wall
    g = np.array([0.0, -1.0, 0.0])
    dvec = np.empty(3)
    S = np.empty(3, np.int64)
    P = np.empty(3)
    n = 0
    ymax = -rc
    fails = 0
    stuck = 0
    attempts = 0
    tol = 2e-3                       # near-contacts count as contacts (and bound the smallest step)
    while n < nmax and fails < max_fail:
        attempts += 1
        rho = rc * math.sqrt(np.random.random())
        th = 2 * math.pi * np.random.random()
        x, z = rho * math.cos(th), rho * math.sin(th)
        s = math.sqrt(max(rc * rc - rho * rho, 0.0))
        y0 = min(ymax + 2.5, s)
        if y0 < -s:
            y0 = -s
        P[0], P[1], P[2] = x, y0, z
        # blocked at the start: no room in this column's top
        k = _gather(P, pos, grid, cnt, off, 1, ids, ds)
        blocked = False
        for m in range(k):
            if ds[m] < 2.0 - 1e-9:
                blocked = True
                break
        if blocked:
            fails += 1
            continue
        steps = 0
        ok = False
        while steps < max_steps:
            steps += 1
            k = _gather(P, pos, grid, cnt, off, 2, ids, ds)
            # resolve overlaps (pushes out along normals; wall pulls in)
            for it in range(30):
                moved = False
                for m in range(k):
                    q = ids[m]
                    dx, dy, dz = P[0] - pos[q, 0], P[1] - pos[q, 1], P[2] - pos[q, 2]
                    dd = math.sqrt(dx * dx + dy * dy + dz * dz)
                    if dd < 2.0 - 1e-9:
                        f = (2.0 - dd) / max(dd, 1e-12)
                        P[0] += dx * f; P[1] += dy * f; P[2] += dz * f
                        moved = True
                r = math.sqrt(P[0] ** 2 + P[1] ** 2 + P[2] ** 2)
                if r > rc:
                    P[0] *= rc / r; P[1] *= rc / r; P[2] *= rc / r
                    moved = True
                if not moved:
                    break
            # active contacts and clearance
            M = 0
            clear = 2.0
            for m in range(k):
                q = ids[m]
                dx, dy, dz = P[0] - pos[q, 0], P[1] - pos[q, 1], P[2] - pos[q, 2]
                dd = math.sqrt(dx * dx + dy * dy + dz * dz)
                if dd < 2.0 + tol and M < 15:
                    N[M, 0], N[M, 1], N[M, 2] = dx / dd, dy / dd, dz / dd
                    owner[M] = q
                    M += 1
                else:
                    clear = min(clear, dd - 2.0)
            r = math.sqrt(P[0] ** 2 + P[1] ** 2 + P[2] ** 2)
            if r > rc - tol:
                N[M, 0], N[M, 1], N[M, 2] = -P[0] / r, -P[1] / r, -P[2] / r
                owner[M] = -1
                M += 1
            else:
                clear = min(clear, rc - r)
            dn = _solve(g, N, M, dvec, S)
            if dn < 1e-7:
                ok = True
                break
            h = min(2.0, max(tol, clear))
            for e in range(3):
                P[e] += h * dvec[e] / dn
            # keep the binding contacts touching (roll, don't hop off)
            for it in range(4):
                for p in range(3):
                    j = S[p]
                    if j < 0:
                        continue
                    if owner[j] < 0:
                        r = math.sqrt(P[0] ** 2 + P[1] ** 2 + P[2] ** 2)
                        P[0] *= rc / r; P[1] *= rc / r; P[2] *= rc / r
                    else:
                        q = owner[j]
                        dx, dy, dz = P[0] - pos[q, 0], P[1] - pos[q, 1], P[2] - pos[q, 2]
                        dd = math.sqrt(dx * dx + dy * dy + dz * dz)
                        f = 2.0 / dd
                        P[0] = pos[q, 0] + dx * f; P[1] = pos[q, 1] + dy * f; P[2] = pos[q, 2] + dz * f
        if not ok:
            stuck += 1
        # place it (a ball that ran out of steps is still a valid non-overlapping placement)
        overl = False
        k = _gather(P, pos, grid, cnt, off, 1, ids, ds)
        for m in range(k):
            if ds[m] < 2.0 - 1e-5:
                overl = True
        if overl or math.sqrt(P[0] ** 2 + P[1] ** 2 + P[2] ** 2) > rc + 1e-5:
            fails += 1
            continue
        cx, cy, cz = _cell(P[0], off), _cell(P[1], off), _cell(P[2], off)
        if cnt[cx, cy, cz] >= CAP:
            fails += 1
            continue
        grid[cx, cy, cz, cnt[cx, cy, cz]] = n
        cnt[cx, cy, cz] += 1
        pos[n, 0], pos[n, 1], pos[n, 2] = P[0], P[1], P[2]
        n += 1
        if P[1] > ymax:
            ymax = P[1]
        fails = 0
    return pos[:n].copy(), stuck, attempts


def fcc_count(rs, tries=600, seed=1):
    """Best count of face-centred-cubic sites within rc, hex layers normal to z. Returns (count, offset, sites)."""
    rc = rs - 1.0
    s3 = math.sqrt(3.0)
    dz = 2.0 * math.sqrt(2.0 / 3.0)
    L = int(rc / dz) + 3
    J = int(rc / s3) + 4
    I = int((rc + J + 2) / 2.0) + 4      # x = 2i + j + m: i must cover |x| <= rc for every row j (not a parallelogram)
    ii, jj, kk = np.meshgrid(np.arange(-I, I + 1), np.arange(-J, J + 1), np.arange(-L, L + 1), indexing='ij')
    ii, jj, kk = ii.ravel(), jj.ravel(), kk.ravel()
    m = np.mod(kk, 3)
    x = 2.0 * ii + jj + m * 1.0
    y = s3 * jj + m / s3
    z = dz * kk
    base = np.stack([x, y, z], 1)
    rng = np.random.default_rng(seed)
    best = (-1, None)
    for t in range(tries):
        o = np.zeros(3) if t == 0 else rng.random(3) * np.array([2.0, s3, dz])
        c = int(np.count_nonzero(np.einsum('ij,ij->i', base + o, base + o) <= rc * rc + 1e-9))
        if c > best[0]:
            best = (c, o)
    c, o = best
    p = base + o
    sites = p[np.einsum('ij,ij->i', p, p) <= rc * rc + 1e-9]
    return c, o, sites


def main():
    rs = float(sys.argv[1]) if len(sys.argv) > 1 else RS
    tag = sys.argv[2] if len(sys.argv) > 2 else 'pack'
    out = HERE / 'build'
    out.mkdir(exist_ok=True)
    vol = rs ** 3
    nmax = int(vol * 0.70) + 1000
    t0 = time.time()
    pos, stuck, attempts = pour(rs, nmax, 7, 400000, 200000)
    t1 = time.time()
    n = len(pos)
    # sanity: no overlaps, all inside
    from scipy.spatial import cKDTree
    tree = cKDTree(pos)
    pairs = tree.query_pairs(2.0 - 1e-4)
    rmax = float(np.sqrt((pos ** 2).sum(1)).max())
    fc, fo, sites = fcc_count(rs)
    t2 = time.time()
    res = {
        'RS_earth_radii': rs, 'volume_ratio': vol, 'pour_count': n, 'pour_fraction': n / vol,
        'pour_stuck_balls': int(stuck), 'pour_attempts': int(attempts), 'pour_overlaps': len(pairs),
        'pour_max_centre_r': rmax, 'stack_count': fc, 'stack_fraction': fc / vol, 'stack_offset': fo.tolist(),
        'kepler_bulk_fraction': math.pi / math.sqrt(18.0), 'secs_pour': t1 - t0, 'secs_stack': t2 - t1,
    }
    print(json.dumps(res, indent=1))
    np.savez_compressed(out / f'{tag}.npz', pour=pos.astype(np.float32), stack=sites.astype(np.float32))
    (out / f'{tag}.json').write_text(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
