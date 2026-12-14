"""The einstein_tile reel's clock (v2): floors, the glass tracing, the slides, the check, the payoff flare, the cluster
bloom and the camera, on a 120 BPM grid. Shared by the picture (three/src/shots/einstein_tile_reel.tsx reads
data/einstein_tile_reel_tl.json), audio.py and verify.py. 21 s, 1080x1920 @ 60 fps. v1 (20 s, seamless glint loop): v1_src/.

A sunlit glazed floor with a clear glass sheet over the WHOLE floor, carrying an amber tracing of every tile. Slide the
sheet: if every traced line lands on a joint again, the floor repeats (it has a period). Squares, hexagons and bricks
snap on every beat. Then the floor becomes the hat (the einstein tile): every slide leaves red tiles that don't fit.
Why the whole floor: any small patch of a hat floor DOES turn up again (the long video says so); what never happens is
the whole floor lining up with itself. So the tracing covers every tile, and MATCH counts the whole generated floor.
  0.0        frame 0: squares, the glass hovering mid-drop (tracing off by a fraction of a tile), "Find where it repeats"
  0.5        the glass lands: SNAP (MATCH 100%)          1.0  slide one tile: SNAP
  1.5        the floor flips to hexagons                 2.0  slide: SNAP
  2.5        bricks                                      3.0, 3.5  slides: SNAP, SNAP
  4.0        the drop: the floor flips to ONE SHAPE (the hat; dark tiles are its mirror image)
  4.5-8.0    eight slides, one per beat, further each time: MATCH 7.9% ... 88.0%, never 100%; the camera cranes up
  8.0-11.5   the best slide is checked across the whole floor (a ripple; live counter); the camera rises to top-down
  12.0       PAYOFF: every tile that doesn't fit flares red at once, a bright front racing out to the edges, as the camera
             pulls back: "It never repeats. Ever." (held to 14.3)
  14.2-14.9  the tracing fades off the glass; 14.5, 15.5, 16.5, 17.5: the floor's own clusters light up, one level per
             bar-half (borders along real joints, thicker each level), while the camera pulls back over the floor's centre:
             "Shapes inside shapes, forever." (the one-picture why)
  17.5-21.0  the biggest clusters land on a resolved chord and the picture holds; 18.5 a quiet "Full story -> full video"
  21.0       hard cut to frame 0 on frame 0's hit (v2: the ending lands first; no fade into a seamless loop)
   python timeline.py      write cuts.json + the picture's copy and print the plan
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ROOT = HERE.parents[2]                                   # Math_visual_generator/
SHOT_DATA = ROOT / "three/src/shots/data/einstein_tile_reel_tl.json"
HATS = ROOT / "three/public/et_hats.json"

DUR, FPS, BPM = 21.0, 60, 120.0
BEAT, BAR = 60 / BPM, 240 / BPM
N = int(DUR * FPS)

# ---- the hat floor (the long video's level-5 metatile floor: 54,289 hats, 6,912 mirrored) -------------------
HD = json.loads(HATS.read_text())
H = np.array(HD["h"]).reshape(-1, 4)
P = H[:, :2]
CLS = (np.round(np.mod(H[:, 2], 2 * np.pi) / (np.pi / 3)).astype(int) % 6) * 2 + H[:, 3].astype(int)   # pose class
R_ALL = np.hypot(*P.T)
_ol = np.array(HD["outline"]) * HD["s"]
HAT_AREA = 0.5 * abs(np.dot(_ol[:, 0], np.roll(_ol[:, 1], 1)) - np.dot(_ol[:, 1], np.roll(_ol[:, 0], 1)))


def complete_radius():
    """The floor is complete (no gaps) inside this radius: the smallest outer radius over 72 directions, less a hat."""
    th = np.arctan2(P[:, 1], P[:, 0])
    b = ((th + np.pi) / (2 * np.pi) * 72).astype(int) % 72
    return float(min(R_ALL[b == k].max() for k in range(72))) - 8.0


RC = complete_radius()                                   # tiles compared: |x| < RC and |x + v| < RC
RF = RC + 18.0                                           # tiles drawn
TRACED = np.where(R_ALL < RC)[0]                         # every tile of the complete floor is traced on the glass


CELL = 0.02                                              # positions are stored to 0.001; tiles of one pose sit >= 1 apart
OFFS = [(0.0, 0.0), (0.5, 0.0), (0.0, 0.5), (0.5, 0.5)]  # four offset grids: two points within CELL/4 share a cell in one


def _keys(X, c, o):
    k = np.floor(X / CELL + np.asarray(o)).astype(np.int64)
    return (k[:, 0] * 1000003 + k[:, 1]) * 16 + c


_K = [np.sort(_keys(P, CLS, o)) for o in OFFS]


def matches(v):
    """For shift v: (compared mask over TRACED, matched mask over TRACED). Tile i matches when a floor tile of the same
    pose (rotation and reflection) sits at x_i + v (to the data's rounding), i.e. its traced outline lands on a real
    tile's joints."""
    X = P[TRACED] + v
    comp = np.hypot(*X.T) < RC
    hit = np.zeros(len(X), bool)
    for o, K in zip(OFFS, _K):
        kk = _keys(X, CLS[TRACED], o)
        i = np.minimum(np.searchsorted(K, kk), len(K) - 1)
        hit |= K[i] == kk
    return comp, hit & comp


def all_shifts(rmax=121.0):
    """Every shift that maps the centre hat onto a hat of the same pose (any period would have to be one of these)."""
    hero = HD["hero"]
    c = np.where(CLS == CLS[hero])[0]
    V = P[c] - P[hero]
    n = np.hypot(*V.T)
    return V[(n > 0.1) & (n < rmax)]


def fraction(v):
    comp, m = matches(v)
    return m.sum() / comp.sum(), int(comp.sum())


# the eight tries: one per distance band, each better than the last and ending on the best shift of all; among the
# near-best in a band, the one closest to the previous try (the glass keeps sliding on, not jumping about)
BANDS = [(0, 4), (4, 8), (8, 12), (12, 18), (25, 35), (35, 45), (60, 80), (100, 121)]


def choose_tries():
    V = all_shifts()
    fr = np.array([fraction(v)[0] for v in V])
    n = np.hypot(*V.T)
    out, prev, last = [], np.zeros(2), 0.0
    for b, (lo, hi) in enumerate(BANDS):
        m = (n >= lo) & (n < hi) & (fr > last + 0.01)
        if b == len(BANDS) - 1:
            j = int(np.argmax(np.where((n >= lo) & (n < hi), fr, -1)))
        else:
            ok = m & (fr >= 0.97 * fr[m].max())
            idx = np.where(ok)[0]
            j = int(idx[np.argmin(np.hypot(*(V[idx] - prev).T))])
        out.append(np.round(V[j], 4))
        prev, last = V[j], fr[j]
    return out, V, fr


# ---- the periodic floors (same area per tile as the hat) -----------------------------------------------------
A_SQ = math.sqrt(HAT_AREA)                               # square side
R_HEX = math.sqrt(HAT_AREA / (1.5 * math.sqrt(3)))       # hexagon circumradius
B_H = math.sqrt(HAT_AREA / 2)                            # brick height (2:1)
B_L = 2 * B_H
LATT = {
    "sq": [[A_SQ, 0.0], [0.0, A_SQ]],
    "hex": [[math.sqrt(3) * R_HEX, 0.0], [math.sqrt(3) * R_HEX / 2, 1.5 * R_HEX]],
    "brick": [[B_L, 0.0], [B_L / 2, B_H]],
}
OUTLINE = {
    "sq": [[-A_SQ / 2, -A_SQ / 2], [A_SQ / 2, -A_SQ / 2], [A_SQ / 2, A_SQ / 2], [-A_SQ / 2, A_SQ / 2]],
    "hex": [[R_HEX * math.cos(math.radians(90 + 60 * k)), R_HEX * math.sin(math.radians(90 + 60 * k))] for k in range(6)],
    "brick": [[-B_L / 2, -B_H / 2], [B_L / 2, -B_H / 2], [B_L / 2, B_H / 2], [-B_L / 2, B_H / 2]],
}
RL = 70.0                                                # lattice floors are drawn within RL of F


def lattice_points(kind, centre, radius):
    (ax, ay), (bx, by) = LATT[kind]
    n = int(radius / min(math.hypot(ax, ay), math.hypot(bx, by))) + 3
    out = []
    for i in range(-2 * n, 2 * n + 1):
        for j in range(-n, n + 1):
            x, y = i * ax + j * bx, i * ay + j * by
            if math.hypot(x - centre[0], y - centre[1]) < radius:
                out.append([round(x, 4), round(y, 4)])
    return out


def nearest_lattice(kind, u):
    (ax, ay), (bx, by) = LATT[kind]
    M = np.array([[ax, bx], [ay, by]])
    ij = np.linalg.solve(M, np.asarray(u, float))
    best = None
    for di in (-1, 0, 1, 2):
        for dj in (-1, 0, 1, 2):
            g = M @ (np.floor(ij) + [di, dj])
            if best is None or np.hypot(*(g - u)) < np.hypot(*(best - u)):
                best = g
    return best


# ---- the glass: offset u(t) (data coords) and gap g(t) above the tiles --------------------------------------------
G0, GS = 0.36, 0.24                                       # frame 0: 0.6 above the tiles, coming down at 0.4 per s
U0 = np.array([0.5 * A_SQ, 0.5 * A_SQ])                  # frame 0: off by half a tile both ways (lines through tile centres)
W0 = np.array([-0.35, -0.25])                            # ... and drifting into place
SLIDE = 0.22                                             # one slide (s), ending on the beat
T_LAND = 0.5
TRIES_T = [4.5 + 0.5 * k for k in range(8)]              # the hat slides land on these beats


def qh(t, t0, t1, x0, x1, v0=0.0, v1=0.0):
    """Quintic Hermite from (x0, v0) to (x1, v1) over [t0, t1], zero acceleration at both ends."""
    h = t1 - t0
    s = min(1.0, max(0.0, (t - t0) / h))
    h00 = 1 - 10 * s ** 3 + 15 * s ** 4 - 6 * s ** 5
    h10 = s - 6 * s ** 3 + 8 * s ** 4 - 3 * s ** 5
    h01 = 10 * s ** 3 - 15 * s ** 4 + 6 * s ** 5
    h11 = -4 * s ** 3 + 7 * s ** 4 - 3 * s ** 5
    return h00 * np.asarray(x0) + h10 * h * np.asarray(v0) + h01 * np.asarray(x1) + h11 * h * np.asarray(v1)


def plan():
    tries, V, fr = choose_tries()
    u1 = np.array([A_SQ, 0.0])                                         # squares: one tile right
    u2 = nearest_lattice("hex", u1 + np.array([-0.9, 0.7]))           # hexagons
    u3 = nearest_lattice("brick", u2 + np.array([0.9, 0.5]))          # bricks
    u4 = u3 + np.array([-B_L, 0.0])
    lat_slides = [(1.0, u1), (2.0, u2), (3.0, u3), (3.5, u4)]
    slides = lat_slides + list(zip(TRIES_T, tries))
    return tries, V, fr, slides


TRIES, SHIFTS, SHIFT_FR, SLIDES = plan()
F = np.array([1.0, 0.6])                                 # where frame 0 looks


def top_centre():
    """Where the top-down payoff looks: the spot near halfway along the best slide that shows the most red (tiles that
    don't fit) in the clear middle of the picture, between the caption and the readout."""
    comp, m = matches(TRIES[-1])
    X = P[TRACED][comp & ~m] + TRIES[-1]
    a = math.radians(-112.0)
    fwd = np.array([-math.cos(a), math.sin(a)])
    rgt = np.array([fwd[1], -fwd[0]])
    base, best = 0.5 * TRIES[-1], None
    for dx in np.arange(-44, 45, 4.0):
        for dy in np.arange(-44, 45, 4.0):
            c = base + [dx, dy]
            if np.hypot(*c) > 75:
                continue
            q = X - c
            n = int(((np.abs(q @ rgt) < 26) & (q @ fwd < 26) & (q @ fwd > -22)).sum())
            if best is None or n > best[0]:
                best = (n, c)
    return best[1] - 2.0 * fwd     # the clear band sits a little above the screen centre


def landing_look(c_top, half=(8.0, 9.0)):
    """Where the camera looks as the best slide lands (8.0 s, d = 50): on the way to the payoff view, over some red."""
    comp, m = matches(TRIES[-1])
    X = P[TRACED][comp & ~m] + TRIES[-1]
    a = math.radians(-112.0)
    fwd = np.array([-math.cos(a), math.sin(a)])
    rgt = np.array([fwd[1], -fwd[0]])
    best = None
    for k in np.linspace(0.05, 0.45, 9):
        for side in np.arange(-10, 11, 2.5):
            c = F + k * (c_top - F) + side * rgt
            q = X - c
            n = int(((np.abs(q @ rgt) < half[0]) & (np.abs(q @ fwd - 2) < half[1])).sum())
            score = min(n, 25) - 0.3 * abs(side) - 6 * k
            if best is None or score > best[0]:
                best = (score, c)
    return best[1]


C_TOP = top_centre()
P_LAND = landing_look(C_TOP)

# ---- the why: the floor's own clusters (export_clusters.py: borders along real joints, levels 1-4) ----------------
CLUSTERS = ROOT / "three/public/et_reel_clusters.json"
CL = {k: np.array(v).reshape(-1, 4) for k, v in json.loads(CLUSTERS.read_text()).items()}
BLOOM = [(14.5, 1), (15.5, 2), (16.5, 3), (17.5, 4)]     # one level per bar-half; the biggest lands on the chord
BLOOM_SECS = 0.9                                         # each level's wave runs out from the look point in this long
D_END0, D_END1 = 385.0, 400.0                            # the why's pull-back: d at 17.5 and at the last frame
TAN = math.tan(math.radians(20.0))                       # half the vertical fov


def footprint(p, d):
    """The four ground corners of a top-down view at look point p, distance d (data coords)."""
    a = math.radians(-112.0)
    fwd = np.array([-math.cos(a), math.sin(a)])
    rgt = np.array([fwd[1], -fwd[0]])
    hh, hw = d * TAN, d * TAN * 9 / 16
    return np.array([p + sy * hh * fwd + sx * hw * rgt for sy in (-1, 1) for sx in (-1, 1)])


def end_centre():
    """Where the why ends: the spot (keeping the whole view inside the complete floor) whose picture holds the most of
    the biggest clusters' borders in its clear middle band, so level 4 is plainly there when it lands."""
    a = math.radians(-112.0)
    fwd = np.array([-math.cos(a), math.sin(a)])
    rgt = np.array([fwd[1], -fwd[0]])
    mid = 0.5 * (CL["b4"][:, :2] + CL["b4"][:, 2:])
    best = None
    for x in np.arange(-24, 25, 2.0):
        for y in np.arange(-24, 25, 2.0):
            c = np.array([x, y])
            if np.hypot(*footprint(c, D_END1).T).max() > RC - 3:
                continue
            q = mid - c
            hh, hw = D_END0 * TAN, D_END0 * TAN * 9 / 16
            n = int(((np.abs(q @ rgt) < 0.8 * hw) & (q @ fwd < 0.45 * hh) & (q @ fwd > -0.6 * hh)).sum())
            if best is None or n > best[0]:
                best = (n, c)
    return best[1]


P_END = end_centre()


def glass_u(t):
    t = t % DUR
    if t < T_LAND:                                       # frame 0's drift into place
        return qh(t, 0, T_LAND, U0, np.zeros(2), W0, np.zeros(2))
    prev = np.zeros(2)
    for ts, u in SLIDES:
        if t < ts - SLIDE:
            return prev
        if t < ts:
            return qh(t, ts - SLIDE, ts, prev, u)
        prev = np.asarray(u, float)
    return prev


def glass_g(t):
    t = t % DUR
    if t < T_LAND:
        k = (G0 - GS * T_LAND) / T_LAND ** 2
        return G0 - GS * t - k * t * t
    return 0.0


def slide_speed(t):
    """|du/dt| (data units per s), for motion blur and the slide whoosh."""
    e = 1 / 240
    return float(np.hypot(*(glass_u(t + e) - glass_u(t - e)) / (2 * e)))


# ---- the camera: look point p (data coords), distance d, elevation el (deg), fixed azimuth, fov ------------------
AZ, FOV = -112.0, 40.0
EL0, D0 = 46.0, 18.0
PV = np.array([0.10, 0.16])                              # frame 0's drift (data units / s)
LDV = -0.012                                             # frame 0's push-in (d / s in log)
D_TOP, EL_TOP = 150.0, 89.0
_P14 = C_TOP + 0.4 * (P_END - C_TOP)
_LD_END = math.log(D_END1 / D_END0) / (DUR - 17.5)
KN = [  # (t, p, log d, el) with velocities; quintic Hermite between knots
    (0.0, F, math.log(D0), EL0, PV, LDV, 0.0),
    (5.0, F + 5 * PV, math.log(D0) + 5 * LDV, EL0, PV, 0.05, 0.0),
    (8.0, P_LAND, math.log(50.0), 64.0, 0.12 * (C_TOP - P_LAND), 0.36, 5.0),
    # the payoff: already rising as the flare hits, the camera keeps pulling back so the red runs off every edge
    (12.0, C_TOP, math.log(D_TOP), EL_TOP, np.array([0.08, 0.12]), 0.2, 0.0),
    (14.0, _P14, math.log(225.0), EL_TOP, 0.22 * (P_END - C_TOP), 0.16, 0.0),
    # the why: over the floor's centre, back far enough for the biggest clusters; then a slow drift through the hold
    (17.5, P_END, math.log(D_END0), EL_TOP, np.zeros(2), _LD_END, 0.0),
    (DUR, P_END, math.log(D_END1), EL_TOP, np.zeros(2), _LD_END, 0.0),
]


def camera(t):
    """(px, py, d, el_deg, fov) at time t (periodic)."""
    t = t % DUR
    for a, b in zip(KN, KN[1:]):
        if t <= b[0]:
            p = qh(t, a[0], b[0], a[1], b[1], a[4], b[4])
            ld = float(qh(t, a[0], b[0], a[2], b[2], a[5], b[5]))
            el = float(qh(t, a[0], b[0], a[3], b[3], a[6], b[6]))
            return float(p[0]), float(p[1]), math.exp(ld), el, FOV
    return camera(0.0)


def cam_world(t):
    """Camera position and look point in world coords (data (x, y) -> world (x, 0, -y))."""
    px, py, d, el, fov = camera(t)
    look = np.array([px, 0.0, -py])
    e, a = math.radians(el), math.radians(AZ)
    pos = look + d * np.array([math.cos(e) * math.cos(a), math.sin(e), math.cos(e) * math.sin(a)])
    return pos, look, fov


# ---- the check ripple and the counter (the best slide, 8.0-11.5) ---------------------------------------------------
T_CHECK0, T_CHECK1 = 8.0, 11.5


def check_data():
    v = TRIES[-1]
    comp, m = matches(v)
    X = P[TRACED] + v
    cen = np.array(camera(T_CHECK0)[:2])
    dist = np.hypot(*(X - cen).T)
    rmax = float(dist[comp].max()) + 2.0
    order = np.argsort(dist[comp])
    dc, mc = dist[comp][order], m[comp][order]
    cm = np.cumsum(mc)
    return cen, rmax, dc, cm


CEN, RMAX, _DC, _CM = check_data()


def ripple_r(t):
    """Radius of the checked disc: area grows linearly, so tiles are checked at a steady rate."""
    t = t % DUR
    if t < T_CHECK0:
        return 0.0
    k = min(1.0, (t - T_CHECK0) / (T_CHECK1 - T_CHECK0))
    k = k * k * (3 - 2 * k) if k < 1 else 1.0
    return RMAX * math.sqrt(k)


def counter(t):
    """(tiles checked, match %) inside the ripple."""
    n = int(np.searchsorted(_DC, ripple_r(t), side="right"))
    return n, (100.0 * _CM[n - 1] / n if n else 0.0)


# ---- floors over time --------------------------------------------------------------------------------------------
# a flip wave: tiles flip from one floor to the next as a circle (centre = the look point at its start) grows
WAVES = [  # (t0, from, to, speed u/s, accel u/s^2)
    (1.5, "sq", "hex", 55.0, 0.0),
    (2.5, "hex", "brick", 55.0, 0.0),
    (4.0, "brick", "hat", 30.0, 600.0),
]


def wave_r(w, t):
    t0, _, _, sp, ac = w
    return 0.0 if t < t0 else sp * (t - t0) + 0.5 * ac * (t - t0) ** 2


# the payoff flare (12.0): every misfit flares red as a front races out from the check's centre; then the tracing fades
T_FLARE, FLARE_SECS, FADE = 12.0, 0.8, (14.2, 14.9)


# ---- text ------------------------------------------------------------------------------------------------------
# "main" and "sq" are on screen at frame 0 (drawn, not tracing on); every other item traces on at its start
TXT = {
    "main": [0.0, 2.6], "sub": [0.6, 3.75],
    "sq": [0.0, 1.45], "hex": [1.5, 2.45], "brick": [2.5, 3.95], "hat": [4.0, 11.85], "mirror": [4.6, 6.2],
    "readout": [0.5, 14.3], "payoff": [12.0, 14.3], "why": [14.75, DUR], "fullvideo": [18.5, DUR],
}


def events():
    ev = [(0.0, "hit"), (T_LAND, "land")] + [(ts, "snap") for ts, _ in SLIDES[:4]]
    ev += [(w[0], "flip") for w in WAVES[:2]] + [(4.0, "drop")]
    ev += [(ts, "miss") for ts in TRIES_T[:-1]] + [(TRIES_T[-1], "best")]
    ev += [(T_FLARE, "payoff")] + [(tb, f"bloom{k}") for tb, k in BLOOM]
    ev += [(TXT["why"][0], "text"), (TXT["fullvideo"][0], "text")]
    return sorted((round(t, 4), k) for t, k in ev)


def tl_json():
    fr = np.arange(N) / FPS
    cams = [camera(t) for t in fr]
    us = [glass_u(t) for t in fr]
    tries = []
    masks = np.zeros(len(TRACED), np.int64)
    for k, v in enumerate(TRIES):
        comp, m = matches(v)
        masks |= (~m & comp).astype(np.int64) << k
        masks |= (~comp).astype(np.int64) << (8 + k)
        f, nc = fraction(v)
        tries.append({"t": TRIES_T[k], "v": [float(v[0]), float(v[1])], "pct": round(100 * f, 1), "n": nc,
                      "c": [round(x, 3) for x in camera(TRIES_T[k])[:2]]})
    cnt = [counter(t) for t in fr]
    return {
        "dur": DUR, "fps": FPS, "bpm": BPM, "F": F.tolist(), "az": AZ, "fov": FOV,
        "rc": RC, "rf": RF, "rl": RL, "g0": G0, "land": T_LAND,
        "flare": [T_FLARE, FLARE_SECS], "fade": list(FADE),
        "bloom": [[tb, k, [round(x, 3) for x in camera(tb)[:2]]] for tb, k in BLOOM], "bloomSecs": BLOOM_SECS,
        "latt": LATT, "outline": OUTLINE,
        "lat": {k: lattice_points(k, F, RL) for k in LATT},
        "traced": TRACED.tolist(), "mask": masks.tolist(), "tries": tries,
        "slides": [[ts, [round(float(u[0]), 4), round(float(u[1]), 4)]] for ts, u in SLIDES],
        "waves": [[w[0], w[1], w[2], w[3], w[4], [round(x, 3) for x in camera(w[0])[:2]]] for w in WAVES],
        "check": [T_CHECK0, T_CHECK1], "cen": CEN.tolist(), "rmax": RMAX,
        "txt": TXT,
        # per frame
        "cam": [[round(c[0], 4), round(c[1], 4), round(c[2], 4), round(c[3], 4)] for c in cams],
        "u": [[round(float(u[0]), 4), round(float(u[1]), 4)] for u in us],
        "g": [round(glass_g(t), 4) for t in fr],
        "spd": [round(slide_speed(t), 3) for t in fr],
        "rip": [round(ripple_r(t), 3) for t in fr],
        "cnt": [[c[0], round(c[1], 1)] for c in cnt],
    }


def write():
    sys.path.insert(0, str(ROOT / "core"))
    from reel.beats import write_cuts
    ev = events()
    write_cuts(HERE / "cuts.json", [t for t, _ in ev], "own 120 BPM grid (no trend sound measured)", bpm=BPM,
               kinds=[k for _, k in ev])
    SHOT_DATA.write_text(json.dumps(tl_json(), separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    write()
    print(f"hat area {HAT_AREA:.3f}; square {A_SQ:.3f}, hex R {R_HEX:.3f}, brick {B_L:.3f}x{B_H:.3f}")
    print(f"complete radius {RC:.1f}; traced {len(TRACED)}; shifts tested {len(SHIFTS)}; best {SHIFT_FR.max() * 100:.2f}%")
    for k, v in enumerate(TRIES):
        f, n = fraction(v)
        print(f"  try {k + 1} @ {TRIES_T[k]}: v=({v[0]:.2f}, {v[1]:.2f}) |v|={np.hypot(*v):.1f}  match {100 * f:.1f}% of {n}")
    print("lattice slides:", [(ts, np.round(u, 3).tolist()) for ts, u in SLIDES[:4]])
    print("C_TOP", np.round(C_TOP, 2), "P_END", P_END, "check rmax", round(RMAX, 1), "final", counter(11.6))
    for t in (0, 0.5, 4.5, 8.0, 10, 12, 13, 14, 15.5, 17.5, 20.99):
        print(f"  cam {t}: {np.round(camera(t), 2).tolist()}  u {np.round(glass_u(t), 2).tolist()}  g {glass_g(t):.3f}")
    print(f"size {SHOT_DATA.stat().st_size / 1e6:.2f} MB")
