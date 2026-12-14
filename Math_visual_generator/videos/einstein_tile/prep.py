"""Precompute einstein_tile's heavy geometry once (render chunks only load it): build/et_data.pkl.

python prep.py      (run from this folder; re-run only if hat.py / geo.py change)
"""
from __future__ import annotations

import math
import pickle
import time
from pathlib import Path

import numpy as np

import geo as G
import hat as HT

HS = 0.16  # scene units per hat unit


def collect(node, T, path, types, out):
    if isinstance(node, HT.Hat):
        out.append((node.label, T, tuple(path), tuple(types)))
        return
    for i, (cT, g) in enumerate(node.children):
        collect(g, HT.mul(T, cT), path + [i], types + [g.label], out)


def rings(P, I0, n):
    """Ring index around hat I0 by shared edges: kite-grid edges are split into half-unit pieces so that a long
    hat edge matches the shorter pieces of its neighbours."""
    key = lambda p: (round(p[0] * 1e4), round(p[1] * 1e4))
    owner = {}
    for i, Q in enumerate(P):
        m = len(Q)
        for j in range(m):
            a, b = Q[j], Q[(j + 1) % m]
            steps = max(1, int(round(np.linalg.norm(b - a) / (HS * 0.5))))
            for s in range(steps):
                p, q = a + (b - a) * s / steps, a + (b - a) * (s + 1) / steps
                owner.setdefault(frozenset([key(p), key(q)]), []).append(i)
    nb = {}
    for ids in owner.values():
        for i in ids:
            nb.setdefault(i, set()).update(j for j in ids if j != i)
    ring = np.full(len(P), -1)
    ring[I0] = 0
    fr = [I0]
    for r in range(1, n + 1):
        nxt = []
        for i in fr:
            for j in nb.get(i, ()):
                if ring[j] < 0:
                    ring[j] = r
                    nxt.append(j)
        fr = nxt
    return ring


def main():
    t = time.time()
    LV = HT.levels(4)
    hats = []
    collect(LV[4][0], HT.IDENT, [], [], hats)
    P = np.array([HT.poly(T) * HS for _, T, _, _ in hats])
    C = P.mean(1)
    I0 = int(np.argmin(np.linalg.norm(C, axis=1)))
    C0 = C[I0].copy()
    P = P - C0
    C = C - C0
    keep = np.linalg.norm(C, axis=1) < 42          # everything any shot shows
    idx = np.nonzero(keep)[0]
    remap = {int(o): k for k, o in enumerate(idx)}
    d = {
        "HS": HS,
        "poly": P[idx],
        "cen": C[idx],
        "ref": np.array([HT.reflected(hats[i][1]) for i in idx]),
        "type": [hats[i][3][3] for i in idx],
        "path": [hats[i][2] for i in idx],
        "T": [hats[i][1] for i in idx],
        "I0": remap[I0],
        "C0": C0,
        "T0": hats[I0][1],
    }
    print(f"hats {len(idx)}  ({time.time() - t:.1f}s)")
    d["ring"] = rings(list(d["poly"]), d["I0"], 16)
    print(f"rings ({time.time() - t:.1f}s)  ring sizes", [int((d['ring'] == r).sum()) for r in range(17)])
    d["outlines"] = {k: [(lab, Q * HS - C0) for lab, Q in HT.supertiles(4, k)
                         if np.linalg.norm((Q * HS - C0).mean(0)) < 60] for k in range(4)}
    print(f"outlines ({time.time() - t:.1f}s)")
    pen = G.penrose_tiles(7, scale=4.4)
    d["penrose"] = pen
    verts = np.unique(np.round(np.vstack([Q for _, Q in pen]) / 4.4, 5), axis=0)
    verts = verts[np.linalg.norm(verts, axis=1) < 1.05]
    d["diffraction"] = G.diffraction(verts * 9.0, kmax=26, n=361)
    print(f"penrose {len(pen)} + diffraction of {len(verts)} vertices ({time.time() - t:.1f}s)")
    out = Path(__file__).parent / "build" / "et_data.pkl"
    out.parent.mkdir(exist_ok=True)
    out.write_bytes(pickle.dumps(d))
    print("wrote", out)


if __name__ == "__main__":
    main()
