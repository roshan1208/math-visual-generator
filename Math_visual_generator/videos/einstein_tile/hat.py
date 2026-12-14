"""The hat tiling, built by the authors' own metatile substitution (H, T, P, F).

Python port of Craig S. Kaplan's hatviz (github.com/isohedral/hatviz, hat.js + geometry.js),
the reference implementation for Smith, Myers, Kaplan & Goodman-Strauss, "An aperiodic
monotile" (2023). Nothing here is drawn by eye: every hat is placed by an exact affine map.

    Copyright (c) 2023, Craig S. Kaplan. BSD 3-Clause License (see LICENSE_hatviz.txt).

Use:
    hats = patch(level)      # [(label, T)], T = 2x3 affine [a, b, c, d, e, f]; label 'H1' = the reflected hat
    poly(T)                  # the hat's 13 vertices under T, as an (13, 2) array
    supertiles(level, k)     # the level-k metatile outlines covering the same patch [(label, (n, 2) array)]
"""
from __future__ import annotations

import math

import numpy as np

R3 = math.sqrt(3.0)
HR3 = R3 / 2
IDENT = (1.0, 0.0, 0.0, 0.0, 1.0, 0.0)


def hexpt(x, y):
    return (x + 0.5 * y, HR3 * y)


HAT = [hexpt(0, 0), hexpt(-1, -1), hexpt(0, -2), hexpt(2, -2), hexpt(2, -1), hexpt(4, -2), hexpt(5, -1),
       hexpt(4, 0), hexpt(3, 0), hexpt(2, 2), hexpt(0, 3), hexpt(0, 2), hexpt(-1, 2)]


def inv(T):
    det = T[0] * T[4] - T[1] * T[3]
    return (T[4] / det, -T[1] / det, (T[1] * T[5] - T[2] * T[4]) / det,
            -T[3] / det, T[0] / det, (T[2] * T[3] - T[0] * T[5]) / det)


def mul(A, B):
    return (A[0] * B[0] + A[1] * B[3], A[0] * B[1] + A[1] * B[4], A[0] * B[2] + A[1] * B[5] + A[2],
            A[3] * B[0] + A[4] * B[3], A[3] * B[1] + A[4] * B[4], A[3] * B[2] + A[4] * B[5] + A[5])


def padd(p, q):
    return (p[0] + q[0], p[1] + q[1])


def psub(p, q):
    return (p[0] - q[0], p[1] - q[1])


def trot(a):
    c, s = math.cos(a), math.sin(a)
    return (c, -s, 0.0, s, c, 0.0)


def ttrans(x, y):
    return (1.0, 0.0, x, 0.0, 1.0, y)


def rot_about(p, a):
    return mul(ttrans(p[0], p[1]), mul(trot(a), ttrans(-p[0], -p[1])))


def tpt(M, P):
    return (M[0] * P[0] + M[1] * P[1] + M[2], M[3] * P[0] + M[4] * P[1] + M[5])


def match_seg(p, q):
    return (q[0] - p[0], p[1] - q[1], p[0], q[1] - p[1], q[0] - p[0], p[1])


def match_two(p1, q1, p2, q2):
    return mul(match_seg(p2, q2), inv(match_seg(p1, q1)))


def intersect(p1, q1, p2, q2):
    d = (q2[1] - p2[1]) * (q1[0] - p1[0]) - (q2[0] - p2[0]) * (q1[1] - p1[1])
    uA = ((q2[0] - p2[0]) * (p1[1] - p2[1]) - (q2[1] - p2[1]) * (p1[0] - p2[0])) / d
    return (p1[0] + uA * (q1[0] - p1[0]), p1[1] + uA * (q1[1] - p1[1]))


class Hat:
    def __init__(self, label):
        self.label = label
        self.shape = HAT

    def leaves(self, T, out):
        out.append((self.label, T))


class Meta:
    def __init__(self, label, shape):
        self.label, self.shape, self.children = label, list(shape), []

    def add(self, T, geom):
        self.children.append([T, geom])

    def ev(self, n, i):
        T, g = self.children[n]
        return tpt(T, g.shape[i])

    def leaves(self, T, out):
        for cT, g in self.children:
            g.leaves(mul(T, cT), out)

    def recentre(self):
        cx = sum(p[0] for p in self.shape) / len(self.shape)
        cy = sum(p[1] for p in self.shape) / len(self.shape)
        self.shape = [(p[0] - cx, p[1] - cy) for p in self.shape]
        M = ttrans(-cx, -cy)
        for ch in self.children:
            ch[0] = mul(M, ch[0])


def _init():
    H1, Hh, Th, Ph, Fh = Hat('H1'), Hat('H'), Hat('T'), Hat('P'), Hat('F')
    Ho = [(0, 0), (4, 0), (4.5, HR3), (2.5, 5 * HR3), (1.5, 5 * HR3), (-0.5, HR3)]
    H = Meta('H', Ho)
    H.add(match_two(HAT[5], HAT[7], Ho[5], Ho[0]), Hh)
    H.add(match_two(HAT[9], HAT[11], Ho[1], Ho[2]), Hh)
    H.add(match_two(HAT[5], HAT[7], Ho[3], Ho[4]), Hh)
    H.add(mul(ttrans(2.5, HR3), mul((-0.5, -HR3, 0, HR3, -0.5, 0), (0.5, 0, 0, 0, -0.5, 0))), H1)
    T = Meta('T', [(0, 0), (3, 0), (1.5, 3 * HR3)])
    T.add((0.5, 0, 0.5, 0, 0.5, HR3), Th)
    P = Meta('P', [(0, 0), (4, 0), (3, 2 * HR3), (-1, 2 * HR3)])
    P.add((0.5, 0, 1.5, 0, 0.5, HR3), Ph)
    P.add(mul(ttrans(0, 2 * HR3), mul((0.5, HR3, 0, -HR3, 0.5, 0), (0.5, 0, 0, 0, 0.5, 0))), Ph)
    F = Meta('F', [(0, 0), (3, 0), (3.5, HR3), (3, 2 * HR3), (-1, 2 * HR3)])
    F.add((0.5, 0, 1.5, 0, 0.5, HR3), Fh)
    F.add(mul(ttrans(0, 2 * HR3), mul((0.5, HR3, 0, -HR3, 0.5, 0), (0.5, 0, 0, 0, 0.5, 0))), Fh)
    return H, T, P, F


RULES = [['H'], [0, 0, 'P', 2], [1, 0, 'H', 2], [2, 0, 'P', 2], [3, 0, 'H', 2], [4, 4, 'P', 2], [0, 4, 'F', 3],
         [2, 4, 'F', 3], [4, 1, 3, 2, 'F', 0], [8, 3, 'H', 0], [9, 2, 'P', 0], [10, 2, 'H', 0], [11, 4, 'P', 2],
         [12, 0, 'H', 2], [13, 0, 'F', 3], [14, 2, 'F', 1], [15, 3, 'H', 4], [8, 2, 'F', 1], [17, 3, 'H', 0],
         [18, 2, 'P', 0], [19, 2, 'H', 2], [20, 4, 'F', 3], [20, 0, 'P', 2], [22, 0, 'H', 2], [23, 4, 'F', 3],
         [23, 0, 'F', 3], [16, 0, 'P', 2], [9, 4, 0, 2, 'T', 2], [4, 0, 'F', 3]]


def construct_patch(H, T, P, F):
    ret = Meta('patch', [])
    shapes = {'H': H, 'T': T, 'P': P, 'F': F}
    for r in RULES:
        if len(r) == 1:
            ret.add(IDENT, shapes[r[0]])
        elif len(r) == 4:
            cT, g = ret.children[r[0]]
            poly = g.shape
            Pp = tpt(cT, poly[(r[1] + 1) % len(poly)])
            Q = tpt(cT, poly[r[1]])
            n = shapes[r[2]]
            ret.add(match_two(n.shape[r[3]], n.shape[(r[3] + 1) % len(n.shape)], Pp, Q), n)
        else:
            Pc, Qc = ret.children[r[0]], ret.children[r[2]]
            Pp = tpt(Qc[0], Qc[1].shape[r[3]])
            Q = tpt(Pc[0], Pc[1].shape[r[1]])
            n = shapes[r[4]]
            ret.add(match_two(n.shape[r[5]], n.shape[(r[5] + 1) % len(n.shape)], Pp, Q), n)
    return ret


def construct_metatiles(patch):
    bps1, bps2 = patch.ev(8, 2), patch.ev(21, 2)
    rbps = tpt(rot_about(bps1, -2 * math.pi / 3), bps2)
    p72, p252 = patch.ev(7, 2), patch.ev(25, 2)
    llc = intersect(bps1, rbps, patch.ev(6, 2), p72)
    w = psub(patch.ev(6, 2), llc)
    Ho = [llc, bps1]
    w = tpt(trot(-math.pi / 3), w)
    Ho.append(padd(Ho[1], w))
    Ho.append(patch.ev(14, 2))
    w = tpt(trot(-math.pi / 3), w)
    Ho.append(psub(Ho[3], w))
    Ho.append(patch.ev(6, 2))
    nH = Meta('H', Ho)
    for c in [0, 9, 16, 27, 26, 6, 1, 8, 10, 15]:
        nH.add(*patch.children[c])
    nP = Meta('P', [p72, padd(p72, psub(bps1, llc)), bps1, llc])
    for c in [7, 2, 3, 4, 28]:
        nP.add(*patch.children[c])
    nF = Meta('F', [bps2, patch.ev(24, 2), patch.ev(25, 0), p252, padd(p252, psub(llc, bps1))])
    for c in [21, 20, 22, 23, 24, 25]:
        nF.add(*patch.children[c])
    A = Ho[2]
    B = padd(Ho[1], psub(Ho[4], Ho[5]))
    C = tpt(rot_about(B, -math.pi / 3), A)
    nT = Meta('T', [B, C, A])
    nT.add(*patch.children[11])
    for m in (nH, nP, nF, nT):
        m.recentre()
    return nH, nT, nP, nF


def levels(n):
    """[level0 (H,T,P,F), level1, ...]: each level's metatiles are built from the level below."""
    out = [_init()]
    for _ in range(n):
        out.append(construct_metatiles(construct_patch(*out[-1])))
    return out


def patch(level, kind=0):
    """All hats of one level-`level` supertile (kind 0..3 = H, T, P, F), as (label, T).
    Not construct_patch's 29-piece cluster: that is scaffolding, and its pieces 5, 12-14 and 17-19 (never
    used in a supertile) overlap the others (verify.py checks this)."""
    out = []
    levels(level)[level][kind].leaves(IDENT, out)
    return out


def poly(T):
    return np.array([tpt(T, p) for p in HAT])


def reflected(T) -> bool:
    return T[0] * T[4] - T[1] * T[3] < 0


def supertiles(level, k, kind=0):
    """Outlines of the level-k metatiles inside the level-`level` supertile (k=0: the H/T/P/F clusters of hats)."""
    out = []

    def walk(node, T, depth):
        if depth == k:
            out.append((node.label, np.array([tpt(T, p) for p in node.shape])))
            return
        for cT, g in node.children:
            walk(g, mul(T, cT), depth - 1)

    walk(levels(level)[level][kind], IDENT, level)
    return out
