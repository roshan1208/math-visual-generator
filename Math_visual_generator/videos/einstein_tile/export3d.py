"""Write the tilings for the three.js shots (three/public/et_hats.json, et_spectres.json).

Every tile comes from hat.py / spectre.py (exact substitutions, checked in verify.py); nothing is placed by eye.
et_hats.json:
  outline   the hat polygon (local coords, 13 points)
  s         the hats' common scale
  h         flat [x, y, angle, reflected] per hat (world = R(angle) * diag(1, -1 if reflected) * s * outline + (x, y))
  l0..l3    per hat: index of its level-0..3 cluster (level 0 = the H/T/P/F clusters of 1-4 hats)
  c0..c3    cluster outlines per level [[label, [x, y, x, y, ...]], ...] (lower levels only near the centre)
  hero      an ordinary hat near the centre (the close-up tile); mirror: a reflected hat near the centre
et_spectres.json: outline (curved, closed), t flat [x, y, angle] per spectre (all one handedness)
Usage: python videos/einstein_tile/export3d.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import hat  # noqa: E402
import spectre  # noqa: E402

OUT = HERE.parents[1] / "three" / "public"
LEVEL = 5
RADII = {0: 40.0, 1: 80.0, 2: 160.0, 3: 1e9}  # where each level's cluster outlines are exported


def r3(x):
    return round(float(x), 3)


def hats_with_clusters(level):
    top = hat.levels(level)[level][0]
    hats, anc = [], []
    outlines = {k: [] for k in range(4)}

    def walk(node, T, depth, chain):
        if isinstance(node, hat.Hat):
            hats.append((node.label, T))
            anc.append(chain[:])
            return
        if depth <= 3:  # node is a level-`depth` cluster
            idx = len(outlines[depth])
            outlines[depth].append((node.label, np.array([hat.tpt(T, p) for p in node.shape])))
            chain = chain[:]
            chain[depth] = idx
        for cT, g in node.children:
            walk(g, hat.mul(T, cT), depth - 1, chain)

    walk(top, hat.IDENT, level, [-1, -1, -1, -1])
    return hats, anc, outlines


def main():
    hats, anc, outlines = hats_with_clusters(LEVEL)
    pos = np.array([[T[2], T[5]] for _, T in hats])
    c = pos.mean(0)
    s = math.hypot(hats[0][1][0], hats[0][1][3])
    flat, refl = [], []
    for (lab, T), p in zip(hats, pos - c):
        ang = math.atan2(T[3], T[0])
        r = hat.reflected(T)
        flat += [r3(p[0]), r3(p[1]), round(ang, 4), int(r)]
        refl.append(r)
    d = np.hypot(*(pos - c).T)
    order = np.argsort(d)
    hero = int(next(i for i in order if not refl[i]))
    mirror = int(next(i for i in order if refl[i]))
    data = {"outline": [[r3(x), r3(y)] for x, y in hat.HAT], "s": round(s, 6), "n": len(hats), "h": flat,
            "hero": hero, "mirror": mirror}
    for k in range(4):
        data[f"l{k}"] = [a[k] for a in anc]
        keep = []
        for lab, P in outlines[k]:
            P = P - c
            if np.hypot(*P.mean(0)) < RADII[k]:
                keep.append([lab, [r3(v) for v in P.ravel()]])
        data[f"c{k}"] = keep
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "et_hats.json").write_text(json.dumps(data, separators=(",", ":")))
    print(f"et_hats.json: {len(hats)} hats ({sum(refl)} reflected), scale {s:.3f}, "
          f"outlines {[len(data[f'c{k}']) for k in range(4)]}, hero {hero}, mirror {mirror}, "
          f"{(OUT / 'et_hats.json').stat().st_size / 1e6:.1f} MB")

    sp = spectre.spectres(5)
    flat = []
    for _, T in sp:
        flat += [r3(T[2]), r3(T[5]), round(math.atan2(T[3], T[0]), 4)]
    ol = spectre.spectre_outline(10)
    sdata = {"outline": [[r3(x), r3(y)] for x, y in ol], "n": len(sp), "t": flat}
    (OUT / "et_spectres.json").write_text(json.dumps(sdata, separators=(",", ":")))
    print(f"et_spectres.json: {len(sp)} spectres, {(OUT / 'et_spectres.json').stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
