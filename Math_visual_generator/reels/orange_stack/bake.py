"""orange_stack: bake build/pack.npz into what the 3D hero plays back.

three/public/os_pour.bin   float32 x, y, z, i, c for every poured Earth whose centre is behind the cut (z <= 0), in pour
                           order (i = its global pour index, so "the first n Earths" is a test on i; c = the index of the
                           first later Earth that lands on top of it, i.e. when it stops being part of the pile's surface).
three/public/os_stack.bin  float32 x, y, z, src for the stacked Earths in the front slab (z > -SLAB): src = the row in
                           os_pour.bin of the poured Earth that moves there when they are stacked, or -1 (a new one).
three/src/shots/data/orange_stack.json   counts, the pile's top level after n Earths, the liquid level for any
                           volume, the first Earth's landing spot.
"""
import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import brentq
from scipy.spatial import cKDTree

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
SLAB = 4.0          # stacked Earths shown in the front slab only (the rest are hidden behind them)...
RIM_R, RIM_Z = 97.0, -16.0   # ...plus a deeper ring at the rim, seen past the slab's edge when the camera is off-axis


def cap_fraction(h, R):
    """Volume fraction of a sphere of radius R below height h (centre at 0)."""
    d = h + R
    return (math.pi * d * d * (3 * R - d) / 3) / (4 / 3 * math.pi * R ** 3)


def main():
    z = np.load(HERE / 'build' / 'pack.npz')
    res = json.loads((HERE / 'build' / 'pack.json').read_text())
    pour, stack = z['pour'].astype(np.float64), z['stack'].astype(np.float64)
    RS = res['RS_earth_radii']
    n = len(pour)
    idx = np.arange(n)

    # the pile's top level after k Earths: the 90th percentile height of the last ~2,500 that landed
    K = 400
    level = []
    for j in range(K + 1):
        k = max(1, int(round(n * j / K)))
        win = pour[max(0, k - 2500):k, 1]
        level.append(float(np.percentile(win, 90)) + 1.0)
    level[0] = -RS

    back = pour[:, 2] <= 0.0
    # covered: the first later Earth whose centre lands above this one (higher by > 0.6, within 1.9 sideways)
    tree_all = cKDTree(pour)
    cover = np.full(n, 2 ** 24 - 1, np.int64)
    rows = np.nonzero(back)[0]
    for a in range(0, len(rows), 50000):
        part = rows[a:a + 50000]
        for i, nb in zip(part, tree_all.query_ball_point(pour[part], 3.2)):
            nb = np.asarray(nb)
            d = pour[nb] - pour[i]
            ok = (nb > i) & (d[:, 1] > 0.6) & (d[:, 0] ** 2 + d[:, 2] ** 2 < 1.9 ** 2)
            if ok.any():
                cover[i] = nb[ok].min()
    P = np.column_stack([pour[back], idx[back], cover[back]]).astype(np.float32)
    (ROOT / 'three' / 'public' / 'os_pour.bin').write_bytes(P.tobytes())

    # stack: front slab, each site takes the nearest unused poured Earth within 3 radii (greedy, nearest pairs first)
    rim = lambda a, z0: np.hypot(a[:, 0], a[:, 1]) > z0
    s = stack[((stack[:, 2] > -SLAB) | (rim(stack, RIM_R) & (stack[:, 2] > RIM_Z))) & (stack[:, 2] <= 0.0)]
    front_rows = np.nonzero((P[:, 2] > -SLAB - 1.5) | (rim(P, RIM_R - 2) & (P[:, 2] > RIM_Z - 1.5)))[0]
    tree = cKDTree(P[front_rows, :3])
    dist, nn = tree.query(s, k=6, distance_upper_bound=3.0)
    order = np.argsort(dist[:, 0])
    used = np.zeros(len(front_rows), bool)
    src = -np.ones(len(s), np.int64)
    for a in order:
        for d, b in zip(dist[a], nn[a]):
            if not np.isfinite(d):
                break
            if not used[b]:
                used[b] = True
                src[a] = front_rows[b]
                break
    S = np.column_stack([s, src]).astype(np.float32)
    (ROOT / 'three' / 'public' / 'os_stack.bin').write_bytes(S.tobytes())

    # the pile's surface height by distance from the axis, after k Earths (rain lands on it): [k bin][r bin]
    rr = np.hypot(pour[:, 0], pour[:, 2])
    RB = np.linspace(0, RS, 13)
    surf = []
    for j in range(41):
        k = max(1, int(round(n * j / 40)))
        row = []
        for a, b in zip(RB[:-1], RB[1:]):
            m = (rr[:k] >= a) & (rr[:k] < b)
            row.append(round(float(pour[:k][m, 1].max()) + 1.0, 2) if m.any() else -RS)
        surf.append(row)

    # the first Earth the viewer follows: the earliest poured Earth behind the cut, near the middle
    first = int(np.nonzero(back & (np.abs(pour[:, 0]) < 20))[0][0])
    vol = RS ** 3
    meta = {
        'RS': RS, 'RC': RS - 1, 'pour_count': n, 'stack_count': res['stack_count'], 'melt_count': int(round(vol)),
        'volume_ratio': vol, 'pour_rows': int(len(P)), 'stack_rows': int(len(S)), 'slab': SLAB, 'rim_r': RIM_R, 'rim_z': RIM_Z,
        'stack_front_z': float(s[:, 2].max()),
        'level': [round(v, 3) for v in level], 'surf': surf, 'surf_rbin': float(RB[1]),
        # liquid level when the Sun holds k Earth-volumes (k = 0..vol), sampled at 200 even steps of k/vol
        'liquid': [round(brentq(lambda h: cap_fraction(h, RS) - f, -RS, RS), 3) if 0 < f < 1 else (-RS if f <= 0 else RS)
                   for f in np.linspace(0, 1, 201)],
        'first': {'row': int(np.nonzero(P[:, 3] == first)[0][0]), 'pos': pour[first].round(3).tolist()},
        'stack_new_in_slab': int((src < 0).sum()),
    }
    out = ROOT / 'three' / 'src' / 'shots' / 'data' / 'orange_stack.json'
    out.write_text(json.dumps(meta))
    print(json.dumps({k: v for k, v in meta.items() if k not in ('level', 'liquid', 'surf')}, indent=1))
    print('liquid level at the stack volume:', brentq(lambda h: cap_fraction(h, RS) - res['stack_count'] / vol, -RS, RS))


if __name__ == '__main__':
    main()
