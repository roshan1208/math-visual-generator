"""The spectre: Tile(1,1) tilings by the authors' 9-tile substitution (Γ Δ Θ Λ Ξ Π Σ Φ Ψ), the curved
spectre outline, and a periodic Tile(1,1) tiling that needs mirror copies.

The substitution is a Python port of Craig S. Kaplan's spectreviz (cs.uwaterloo.ca/~csk/spectre/,
spectre.js), the reference code for Smith, Myers, Kaplan & Goodman-Strauss, "A chiral aperiodic monotile"
(2023). Copyright (c) 2023, Craig S. Kaplan. BSD 3-Clause License (see LICENSE_spectreviz.txt).

The periodic tiling is not from that code: tile11_periodic() searches for it (a Tile(1,1) glued to a
mirror copy, kept only if the pair tiles the plane by translations: Beauquier-Nivat boundary criterion).

Use:
    spectres(level)        # [(label, T)], T = 2x3 affine; every det = +1 (one handedness)
    tile11()               # (14, 2) Tile(1,1) polygon, unit edges
    spectre_outline(n)     # closed curved outline, n points per edge (Kaplan's Bezier edges)
    tile11_periodic(r)     # [(mirrored, T)] tiles of a periodic tiling within radius r, plus its two periods
"""
from __future__ import annotations

import math
from functools import lru_cache

import numpy as np

S3 = math.sqrt(3)
IDENT = (1.0, 0.0, 0.0, 0.0, 1.0, 0.0)

TILE11 = [(0, 0), (1.0, 0.0), (1.5, -S3 / 2), (1.5 + S3 / 2, 0.5 - S3 / 2), (1.5 + S3 / 2, 1.5 - S3 / 2),
          (2.5 + S3 / 2, 1.5 - S3 / 2), (3 + S3 / 2, 1.5), (3.0, 2.0), (3 - S3 / 2, 1.5),
          (2.5 - S3 / 2, 1.5 + S3 / 2), (1.5 - S3 / 2, 1.5 + S3 / 2), (0.5 - S3 / 2, 1.5 + S3 / 2),
          (-S3 / 2, 1.5), (0.0, 1.0)]
KEYS = [3, 5, 7, 11]


def mul(A, B):
    return (A[0] * B[0] + A[1] * B[3], A[0] * B[1] + A[1] * B[4], A[0] * B[2] + A[1] * B[5] + A[2],
            A[3] * B[0] + A[4] * B[3], A[3] * B[1] + A[4] * B[4], A[3] * B[2] + A[4] * B[5] + A[5])


def trot(a):
    c, s = math.cos(a), math.sin(a)
    return (c, -s, 0.0, s, c, 0.0)


def ttrans(x, y):
    return (1.0, 0.0, x, 0.0, 1.0, y)


def tpt(M, P):
    return (M[0] * P[0] + M[1] * P[1] + M[2], M[3] * P[0] + M[4] * P[1] + M[5])


def det(T):
    return T[0] * T[4] - T[1] * T[3]


class Leaf:
    def __init__(self, label):
        self.label = label
        self.quad = [TILE11[i] for i in KEYS]

    def leaves(self, T, out):
        out.append((self.label, T))


class Meta:
    def __init__(self, quad=None):
        self.kids, self.quad = [], quad or []

    def leaves(self, T, out):
        for g, X in self.kids:
            g.leaves(mul(T, X), out)


NAMES = ['Delta', 'Theta', 'Lambda', 'Xi', 'Pi', 'Sigma', 'Phi', 'Psi']


def base():
    sys_ = {n: Leaf(n) for n in NAMES}
    mystic = Meta([TILE11[i] for i in KEYS])
    mystic.kids = [(Leaf('Gamma1'), IDENT),
                   (Leaf('Gamma2'), mul(ttrans(*TILE11[8]), trot(math.pi / 6)))]
    sys_['Gamma'] = mystic
    return sys_


T_RULES = [[60, 3, 1], [0, 2, 0], [60, 3, 1], [60, 3, 1], [0, 2, 0], [60, 3, 1], [-120, 3, 3]]
SUPER = {
    'Gamma': ['Pi', 'Delta', None, 'Theta', 'Sigma', 'Xi', 'Phi', 'Gamma'],
    'Delta': ['Xi', 'Delta', 'Xi', 'Phi', 'Sigma', 'Pi', 'Phi', 'Gamma'],
    'Theta': ['Psi', 'Delta', 'Pi', 'Phi', 'Sigma', 'Pi', 'Phi', 'Gamma'],
    'Lambda': ['Psi', 'Delta', 'Xi', 'Phi', 'Sigma', 'Pi', 'Phi', 'Gamma'],
    'Xi': ['Psi', 'Delta', 'Pi', 'Phi', 'Sigma', 'Psi', 'Phi', 'Gamma'],
    'Pi': ['Psi', 'Delta', 'Xi', 'Phi', 'Sigma', 'Psi', 'Phi', 'Gamma'],
    'Sigma': ['Xi', 'Delta', 'Xi', 'Phi', 'Sigma', 'Pi', 'Lambda', 'Gamma'],
    'Phi': ['Psi', 'Delta', 'Psi', 'Phi', 'Sigma', 'Pi', 'Phi', 'Gamma'],
    'Psi': ['Psi', 'Delta', 'Psi', 'Phi', 'Sigma', 'Psi', 'Phi', 'Gamma']}


def supertiles(sys_):
    quad = sys_['Delta'].quad
    R = (-1.0, 0.0, 0.0, 0.0, 1.0, 0.0)
    Ts = [IDENT]
    total, rot, tquad = 0, IDENT, list(quad)
    for ang, frm, to in T_RULES:
        total += ang
        if ang:
            rot = trot(math.radians(total))
            tquad = [tpt(rot, q) for q in quad]
        p = tpt(Ts[-1], quad[frm])
        Ts.append(mul(ttrans(p[0] - tquad[to][0], p[1] - tquad[to][1]), rot))
    Ts = [mul(R, T) for T in Ts]
    sq = [tpt(Ts[6], quad[2]), tpt(Ts[5], quad[1]), tpt(Ts[3], quad[2]), tpt(Ts[0], quad[1])]
    out = {}
    for lab, subs in SUPER.items():
        m = Meta(sq)
        m.kids = [(sys_[s], Ts[i]) for i, s in enumerate(subs) if s]
        out[lab] = m
    return out


@lru_cache(None)
def _levels(n):
    s = base()
    out = [s]
    for _ in range(n):
        s = supertiles(s)
        out.append(s)
    return out


def spectres(level, kind='Delta'):
    """All spectres of one level-`level` supertile, centred on the origin. The substitution mirrors once per
    level, so odd levels are mirrored back here: every returned transform has det = +1."""
    out = []
    _levels(level)[level][kind].leaves(IDENT, out)
    M = IDENT if level % 2 == 0 else (-1.0, 0.0, 0.0, 0.0, 1.0, 0.0)
    out = [(lab, mul(M, T)) for lab, T in out]
    c = np.mean([tpt(T, (1.5, 0.75)) for _, T in out], axis=0)
    return [(lab, mul(ttrans(-c[0], -c[1]), T)) for lab, T in out]


def tile11():
    return np.array(TILE11)


def _bez(p0, p1, p2, p3, t):
    u = 1 - t
    return u ** 3 * p0 + 3 * u * u * t * p1 + 3 * u * t * t * p2 + t ** 3 * p3


def spectre_outline(n=12):
    """Kaplan's curvy spectre: each edge becomes a cubic Bezier bulging +/-0.6 alternately (so neighbouring
    edges are S-curves that only a same-handed copy can meet). n samples per edge, closed polygon."""
    P = [np.array(p, float) for p in TILE11]
    prev = P[-1]
    pts, sign = [], 1
    for p in P:
        v = p - prev
        w = np.array([-v[1], v[0]])
        c1, c2 = prev + 0.33 * v + 0.6 * sign * w, prev + 0.67 * v + 0.6 * sign * w
        for k in range(n):
            pts.append(_bez(prev, c1, c2, p, k / n))
        sign, prev = -sign, p
    return np.array(pts)


# ---- a periodic Tile(1,1) tiling with mirror copies (computed) ---------------------------------------
def _dirs(P):
    """Edge directions of a unit-edge polygon, in twelfths of a turn."""
    out = []
    for i in range(len(P)):
        v = P[(i + 1) % len(P)] - P[i]
        out.append(round(math.degrees(math.atan2(v[1], v[0])) / 30) % 12)
    return out


def _inside(P, pts):
    x, y = pts[:, 0], pts[:, 1]
    res = np.zeros(len(pts), bool)
    for i in range(len(P)):
        (x1, y1), (x2, y2) = P[i], P[(i + 1) % len(P)]
        res ^= ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-300) + x1)
    return res


def _vec(d):
    return np.array([math.cos(d * math.pi / 6), math.sin(d * math.pi / 6)])


def _bn(word):
    """Beauquier-Nivat: a cyclic boundary word tiles by translation iff it is X Y Z X^ Y^ Z^ (Z may be empty).
    Returns the two period vectors, or None."""
    n = len(word)
    if n % 2:
        return None
    h = n // 2
    hat = lambda seg: [(d + 6) % 12 for d in reversed(seg)]
    for s in range(n):
        w = word[s:] + word[:s]
        for a in range(1, h):
            for b in range(1, h - a + 1):
                c = h - a - b
                X, Y, Z = w[:a], w[a:a + b], w[a + b:h]
                if w[h:h + a] == hat(X) and w[h + a:h + a + b] == hat(Y) and w[h + a + b:] == hat(Z):
                    vx = sum((_vec(d) for d in X), np.zeros(2))
                    vy = sum((_vec(d) for d in Y), np.zeros(2))
                    vz = sum((_vec(d) for d in Z), np.zeros(2)) if c else np.zeros(2)
                    u, v = vx + vy, vy + vz
                    if abs(u[0] * v[1] - u[1] * v[0]) > 1e-6:
                        return u, v
    return None


@lru_cache(None)
def _pair():
    A = np.array(TILE11)
    Bm = (A * np.array([1, -1]))[::-1].copy()  # mirror image, re-ordered counter-clockwise
    nA = len(A)
    for j in range(nA):
        for i in range(nA):
            for rk in range(12):
                R = np.array([[math.cos(rk * math.pi / 6), -math.sin(rk * math.pi / 6)],
                              [math.sin(rk * math.pi / 6), math.cos(rk * math.pi / 6)]])
                B = Bm @ R.T
                # B's edge j (b_j -> b_j+1) must run backwards along A's edge i (a_i+1 -> a_i)
                if np.linalg.norm((B[(j + 1) % nA] - B[j]) + (A[(i + 1) % nA] - A[i])) > 1e-9:
                    continue
                B = B + (A[(i + 1) % nA] - B[j])
                # no overlap: B's interior sample points must be outside A
                cen = B.mean(0)
                samp = np.array([cen + f * (p - cen) for p in B for f in (0.3, 0.6, 0.85)]
                                + [0.5 * (B[k] + B[(k + 2) % nA]) for k in range(nA)])
                samp = samp[_inside(B, samp)]
                if _inside(A, samp).any():
                    continue
                U = _union(A, B)
                if U is None:
                    continue
                per = _bn(_dirs(U))
                if per:
                    return A, B, U, per
    raise RuntimeError("no translational Tile(1,1) + mirror pair found")


def _union(A, B):
    """Boundary of A ∪ B when they share one contiguous chain of edges (else None)."""
    key = lambda p: (round(p[0] * 1e6), round(p[1] * 1e6))
    ea = {(key(A[k]), key(A[(k + 1) % len(A)])): k for k in range(len(A))}
    shared_a = []
    for k in range(len(B)):
        e = (key(B[(k + 1) % len(B)]), key(B[k]))
        if e in ea:
            shared_a.append(ea[e])
    if not shared_a:
        return None
    n = len(A)
    sa = set(shared_a)
    # A's shared edges must be contiguous: find the run start
    starts = [k for k in sa if (k - 1) % n not in sa]
    if len(starts) != 1:
        return None
    k0, L = starts[0], len(sa)
    # walk A from the end of the shared run round to its start, then B the other way
    out = [A[(k0 + L + t) % n] for t in range(n - L + 1)]  # from a_{k0+L} ... a_{k0}
    m = len(B)
    bk = {key(B[t]): t for t in range(m)}
    t0 = bk[key(A[k0])]  # B passes a_{k0} then walks away from the shared chain
    for t in range(1, m - L):
        out.append(B[(t0 + t) % m])
    U = np.array(out)
    # drop collinear points so the word is per unit edge (all edges stay unit length anyway)
    return U


def tile11_periodic(radius=12.0):
    """A periodic Tile(1,1) tiling using equal numbers of left- and right-handed tiles: translates of a
    (tile + mirror) pair. Returns ([(mirrored, polygon)], (u, v)) for pairs whose centre lies within radius."""
    A, B, U, (u, v) = _pair()
    c0 = U.mean(0)
    out = []
    M = np.array([u, v]).T
    span = int(radius / min(np.linalg.norm(u), np.linalg.norm(v))) + 3
    for p in range(-span, span + 1):
        for q in range(-span, span + 1):
            t = p * u + q * v
            if np.linalg.norm(c0 + t) < radius:
                out.append((False, A + t))
                out.append((True, B + t))
    return out, (u, v)
