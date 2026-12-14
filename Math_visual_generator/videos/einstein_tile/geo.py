"""Generated geometry for einstein_tile's 2D scenes: ordinary floors, Wang tiles, Penrose kites and darts,
and the Penrose diffraction pattern. Everything is computed; verify.py checks the Penrose tiling."""
from __future__ import annotations

import cmath
import math

import numpy as np

PHI = (1 + 5 ** 0.5) / 2
R3 = math.sqrt(3)


# ---- ordinary floors (lists of (n,2) polygons) ----------------------------------------------------------
def square_floor(nx, ny, s=1.0):
    return [np.array([[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]], float) * s - [nx * s / 2, ny * s / 2]
            for i in range(nx) for j in range(ny)]


def hex_floor(rx, ry, r=0.5):
    """Pointy-top hexagons of circumradius r."""
    out = []
    w, h = R3 * r, 1.5 * r
    for j in range(-ry, ry + 1):
        for i in range(-rx, rx + 1):
            c = np.array([i * w + (j % 2) * w / 2, j * h])
            out.append(np.array([c + r * np.array([math.cos(math.pi / 6 + k * math.pi / 3),
                                                    math.sin(math.pi / 6 + k * math.pi / 3)]) for k in range(6)]))
    return out


def brick_floor(nrows, ncols, w=1.0, h=0.5, offsets=None):
    """Running-bond bricks; offsets[r] shifts row r (None = the neat half-brick bond)."""
    out = []
    for r in range(nrows):
        off = (r % 2) * w / 2 if offsets is None else offsets[r]
        y = (r - nrows / 2) * h
        for c in range(-1, ncols + 1):
            x = (c - ncols / 2) * w + off
            out.append(np.array([[x, y], [x + w, y], [x + w, y + h], [x, y + h]]))
    return out


# ---- Wang tiles -------------------------------------------------------------------------------------------
def wang_patch(nx, ny, ncol=3, period=None, seed=3):
    """Square tiles whose edge colours match across every shared edge (colours live on the grid edges).
    period=(px,py): the edge colours repeat with that period, so the patch repeats."""
    rng = np.random.default_rng(seed)
    px, py = period or (nx, ny)
    H = rng.integers(0, ncol, (px, py + 1))  # horizontal edges: colour of the edge below cell (i,j)
    V = rng.integers(0, ncol, (px + 1, py))
    if period:
        H[:, py] = H[:, 0]
        V[px, :] = V[0, :]
    tiles = []
    for i in range(nx):
        for j in range(ny):
            a, b = i % px, j % py
            s = int(H[a, b]); n = int(H[a, b + 1]) if (b + 1) < py + 1 else int(H[a, 0])
            w = int(V[a, b]); e = int(V[a + 1, b])
            tiles.append(((i, j), (n, e, s, w)))
    return tiles


# ---- Penrose kites and darts (P2) by Robinson-triangle deflation ----------------------------------------
def _sun():
    tris = []
    for i in range(10):
        B = cmath.rect(1, (2 * i - 1) * math.pi / 10)
        C = cmath.rect(1, (2 * i + 1) * math.pi / 10)
        if i % 2 == 0:
            B, C = C, B
        tris.append((0, B, 0j, C))  # roles (A, apex, C): the convention _deflate expects
    return tris


def _deflate(tris):
    out = []
    for kind, A, B, C in tris:
        if kind == 0:  # half-kite
            Q = A + (B - A) / PHI
            R = B + (C - B) / PHI
            out += [(1, R, Q, B), (0, Q, A, R), (0, C, A, R)]
        else:  # half-dart
            P = C + (A - C) / PHI
            out += [(1, B, P, A), (0, P, C, B)]
    return out


def penrose_triangles(n):
    t = _sun()
    for _ in range(n):
        t = _deflate(t)
    return t


def penrose_tiles(n, scale=1.0):
    """Whole kites and darts: pairs of half-triangles glued along their shared B-C edge (the tile's axis:
    _deflate glues sibling halves along B-C).
    Returns [(kind, (4,2) polygon)] with kind 0 = kite, 1 = dart; boundary halves are dropped."""
    tris = penrose_triangles(n)
    key = lambda z: (round(z.real * 1e7), round(z.imag * 1e7))
    by_axis = {}
    for kind, A, B, C in tris:
        k = (kind, frozenset([key(B), key(C)]))
        by_axis.setdefault(k, []).append((B, C, A))
    tiles = []
    for (kind, _), halves in by_axis.items():
        if len(halves) != 2:
            continue
        (A, B, C1), (_, _, C2) = halves
        poly = [A, C1, B, C2]
        tiles.append((kind, np.array([[z.real, z.imag] for z in poly]) * scale))
    return tiles


def poly_angles(P):
    n = len(P)
    out = []
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        u, v = a - b, c - b
        ang = math.degrees(math.atan2(u[0] * v[1] - u[1] * v[0], u @ v))
        out.append(ang % 360)
    return out


def diffraction(points, kmax=40.0, n=241):
    """|sum exp(i k.x)|^2 over a k-grid: the pattern X-rays would make from atoms at these points."""
    k = np.linspace(-kmax, kmax, n)
    KX, KY = np.meshgrid(k, k)
    amp = np.zeros_like(KX, dtype=complex)
    for chunk in np.array_split(points, max(1, len(points) // 200)):
        amp += np.exp(1j * (KX[..., None] * chunk[:, 0] + KY[..., None] * chunk[:, 1])).sum(-1)
    I = np.abs(amp) ** 2
    return I / I.max()
