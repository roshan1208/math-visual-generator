"""The "shapes inside shapes" picture's data: the borders of the long video's hat floor's level-1..4 clusters, over the
whole floor. Same substitution (hat.py, level 5) and centring as et_hats.json.

A border is drawn along tile joints only: a hat edge is on the level-k border when the two hats sharing it belong to
different level-k clusters (the substitution tree says which cluster each hat is in). The metatile skeleton polygons
(et_hats.json's c0..c3) are not used here: they cut through ~25% of the hats, and the reel draws on real tiles.
Borders nest by construction: hats in different level-(k+1) clusters are always in different level-k clusters, so every
level-(k+1) border is also a level-k border.
  three/public/et_reel_clusters.json   {"b1": [x1, y1, x2, y2, ...], ..., "b4": [...]}   joint segments (data coords)
  build/clusters_anc.npy, clusters_pos.npy   per hat (et_hats.json order): level-1..4 cluster index, position (verify.py)
   python export_clusters.py
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
import hat  # noqa: E402

LEVEL, KEEP = 5, (1, 2, 3, 4)
OUT = HERE.parents[2] / "three/public/et_reel_clusters.json"
RMAX = 215.0                       # the reel draws hats within this radius (timeline.RF); borders beyond it are dropped
Q = 0.01                           # edge endpoints are matched on this grid


def floor():
    top = hat.levels(LEVEL)[LEVEL][0]
    Ts, anc, count = [], [], {k: 0 for k in KEEP}

    def walk(node, T, depth, chain):
        if isinstance(node, hat.Hat):
            Ts.append(T)
            anc.append(chain[:])
            return
        if depth in count:
            chain = chain[:]
            chain[KEEP.index(depth)] = count[depth]
            count[depth] += 1
        for cT, g in node.children:
            walk(g, hat.mul(T, cT), depth - 1, chain)

    walk(top, hat.IDENT, LEVEL, [-1] * len(KEEP))
    return np.array(Ts, float), np.array(anc, np.int32)


def borders(Ts, anc, c):
    O = np.array(hat.HAT, float)
    L = np.hypot(*(np.roll(O, -1, 0) - O).T)
    k = int(np.argmax(L))                                  # the hat's one length-2 edge meets two unit edges next door:
    O = np.insert(O, k + 1, 0.5 * (O[k] + O[(k + 1) % len(O)]), 0)   # split it so every joint matches edge for edge
    X = Ts[:, None, 0] * O[None, :, 0] + Ts[:, None, 1] * O[None, :, 1] + Ts[:, None, 2] - c[0]
    Y = Ts[:, None, 3] * O[None, :, 0] + Ts[:, None, 4] * O[None, :, 1] + Ts[:, None, 5] - c[1]
    n, m = X.shape
    A = np.stack([X, Y], -1)                               # (hats, 13, 2)
    B = np.roll(A, -1, axis=1)
    qa, qb = np.round(A / Q).astype(np.int64), np.round(B / Q).astype(np.int64)
    ka = qa[..., 0] * 10_000_000 + qa[..., 1]
    kb = qb[..., 0] * 10_000_000 + qb[..., 1]
    key = np.stack([np.minimum(ka, kb), np.maximum(ka, kb)], -1).reshape(-1, 2)
    owner = np.repeat(np.arange(n), m)
    _, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True)
    inv = inv.ravel()
    assert cnt.max() <= 2, "an edge shared by three hats: the floor overlaps"
    shared = np.where(cnt[inv] == 2)[0]                     # edge slots whose edge another hat also has
    order = shared[np.argsort(inv[shared], kind="stable")]
    i, j = order[0::2], order[1::2]                         # the two slots of each shared edge
    assert np.all(inv[i] == inv[j])
    ha, hb = owner[i], owner[j]
    seg = np.concatenate([A.reshape(-1, 2)[i], B.reshape(-1, 2)[i]], 1)
    mid = 0.5 * (seg[:, :2] + seg[:, 2:])
    keep = np.hypot(*mid.T) < RMAX
    out = {}
    for lv, k in enumerate(KEEP):
        b = keep & (anc[ha, lv] != anc[hb, lv])
        out[k] = seg[b]
    return out, len(i)


def main():
    Ts, anc = floor()
    pos = Ts[:, [2, 5]]
    c = pos.mean(0)
    bd, n_shared = borders(Ts, anc, c)
    data = {f"b{k}": [round(float(v), 3) for v in bd[k].ravel()] for k in KEEP}
    OUT.write_text(json.dumps(data, separators=(",", ":")))
    (HERE / "build").mkdir(exist_ok=True)
    np.save(HERE / "build/clusters_anc.npy", anc)
    np.save(HERE / "build/clusters_pos.npy", pos - c)
    print(f"{len(Ts)} hats, {n_shared} shared joints; border joints per level {[len(bd[k]) for k in KEEP]}; "
          f"{OUT.name} {OUT.stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
