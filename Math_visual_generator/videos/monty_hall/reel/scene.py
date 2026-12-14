"""monty_hall reel, "Pick a door" (Manim, 1080x1920 @ 60 fps, 28 s; see timeline.py for the story and the clock).

Every frame is drawn from scratch as a pure function of t (frame()), so any frame can be checked on its own and the
seam is exact: the world repeats every H px, the camera ends one tower lower than it started, and every state of
copy 1 of the tower (the next doors) at t - DUR equals copy 0's state at t.
The car and goat drawings are the long video's models (../scene.py: car_icon, goat_shapes).
   python ../../../core/reel/render.py . draft|hd|peek ...
"""
from __future__ import annotations

import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from manim import *

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import timeline as T  # noqa: E402

config.frame_height = 19.2
config.frame_width = 10.8
config.background_color = "#0B0A1F"

BG, INK, DIM, AMBER = "#0B0A1F", "#ECEBFF", "#8C89B8", "#FFC857"
GOLD_HOT, GOATC, GOAT_BALL = "#FFE3A0", "#D8D3F0", "#5F5A93"
SLABC, FRAMEC, INTERIOR, BULB = "#17153A", "#2E2A66", "#07061A", "#FFE7A8"
DOORC = ["#D7263D", "#2B59C3", "#1FA463"]           # red, blue, green
DOOR_DARK = ["#7E1220", "#16306E", "#0E5C36"]
FONT = "Calibri"                                   # the long video's caption font; its "1" has a flag (Gill Sans' reads as "I")
COLS = {"INK": INK, "DIM": DIM, "AMBER": AMBER}
FW = 1080


def P(x, y):
    """px (1080x1920, y down) -> Manim units (frame 10.8 x 19.2, origin at the centre)."""
    return np.array([(x - 540) / 100, (960 - y) / 100, 0.0])


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def back_out(u, s=1.6):
    u = min(max(u, 0.0), 1.0) - 1
    return 1 + u * u * ((s + 1) * u + s)


def poly(pts, **style):
    pts = [P(x, y) for x, y in pts]
    out = []
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        out += [a, a + (b - a) / 3, a + 2 * (b - a) / 3, b]
    m = VMobject(**style)
    m.set_points(np.array(out))
    return m


def rrect(cx, cy, w, h, r, **style):
    m = RoundedRectangle(corner_radius=r / 100, width=w / 100, height=h / 100, **style)
    return m.move_to(P(cx, cy))


_CIRC = Circle(radius=1.0, num_components=9).points.copy()


def dots(xy, r, ry=None, **style):
    """Many circles (or vertical ellipses, ry) as one VMobject (one draw call)."""
    m = VMobject(**style)
    if len(xy):
        c = np.c_[(np.asarray(xy)[:, 0] - 540) / 100, (960 - np.asarray(xy)[:, 1]) / 100, np.zeros(len(xy))]
        rx = np.broadcast_to(np.asarray(r, float) / 100, (len(xy),))
        ry = rx if ry is None else np.broadcast_to(np.asarray(ry, float) / 100, (len(xy),))
        k = np.stack([rx, ry, np.ones(len(xy))], 1)
        m.set_points((_CIRC[None] * k[:, None, :] + c[:, None]).reshape(-1, 3))
    return m


def segs(a, b, **style):
    """Many line segments as one VMobject."""
    m = VMobject(**style)
    if len(a):
        a = np.c_[(np.asarray(a)[:, 0] - 540) / 100, (960 - np.asarray(a)[:, 1]) / 100, np.zeros(len(a))]
        b = np.c_[(np.asarray(b)[:, 0] - 540) / 100, (960 - np.asarray(b)[:, 1]) / 100, np.zeros(len(b))]
        m.set_points(np.stack([a, a + (b - a) / 3, a + 2 * (b - a) / 3, b], 1).reshape(-1, 3))
    return m


@lru_cache(None)
def _cap():
    return Text("H", font=FONT, weight=BOLD, font_size=100).height


@lru_cache(None)
def _text(s, size, color, bold=True):
    m = Text(s, font=FONT, weight=BOLD if bold else NORMAL, font_size=100 * (0.0068 * size) / _cap(), color=color)
    m.set_stroke(BG, width=size * 0.16, background=True)
    return m


def text(s, size, color, x, y, alpha=1.0, bold=True, scale=1.0, anchor="c"):
    m = _text(s, size, color, bold).copy()
    if scale != 1.0:
        m.scale(scale)
    if anchor == "l":
        m.move_to(P(x, y), aligned_edge=LEFT)
    elif anchor == "r":
        m.move_to(P(x, y), aligned_edge=RIGHT)
    else:
        m.move_to(P(x, y))
    if alpha < 1:
        m.set_fill(opacity=alpha)
        m.set_stroke(opacity=alpha, background=True)
    return m


# ---- the long video's models (../scene.py), in px ----
def goat_shapes(s):
    body = [(x * 0.48 * s, 0.1 * s + y * 0.24 * s) for x, y in [(math.cos(a), math.sin(a)) for a in np.linspace(0, TAU, 14, endpoint=False)]]
    head = [(0.56 * s + x * 0.2 * s, 0.42 * s + y * 0.13 * s) for x, y in [(math.cos(a), math.sin(a)) for a in np.linspace(0, TAU, 10, endpoint=False)]]
    neck = [(0.3 * s, 0.12 * s), (0.5 * s, 0.32 * s), (0.6 * s, 0.4 * s), (0.4 * s, 0.05 * s)]
    rect = lambda cx, cy, w, h: [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]
    legs = [rect(x * s, -0.27 * s, 0.08 * s, 0.36 * s) for x in (-0.33, -0.19, 0.2, 0.33)]
    horn1 = [(0.5 * s, 0.52 * s), (0.42 * s, 0.75 * s), (0.36 * s, 0.78 * s), (0.45 * s, 0.53 * s)]
    horn2 = [(0.6 * s, 0.53 * s), (0.56 * s, 0.76 * s), (0.5 * s, 0.79 * s), (0.54 * s, 0.53 * s)]
    tail = [(-0.46 * s, 0.22 * s), (-0.62 * s, 0.36 * s), (-0.5 * s, 0.14 * s)]
    beard = [(0.66 * s, 0.32 * s), (0.7 * s, 0.16 * s), (0.6 * s, 0.3 * s)]
    return [body, head, neck, *legs, horn1, horn2, tail, beard]


def goat(cx, cy, wd, color=GOATC, alpha=1.0):
    """Goat silhouette wd px wide centred at (cx, cy) px (model units: y up)."""
    s = wd / 1.3
    g = VGroup(*[poly([(cx + x, cy - y) for x, y in q], fill_color=color, fill_opacity=alpha, stroke_width=0) for q in goat_shapes(s)])
    g.add(dots([(cx + 0.6 * s, cy - 0.45 * s)], 0.03 * s, fill_color=INTERIOR, fill_opacity=alpha, stroke_width=0))
    return g


def car(cx, cy, wd, color=AMBER, alpha=1.0):
    s = wd / 1.7
    k = lambda x, y: (cx + x * s, cy - y * s)
    g = VGroup(rrect(cx, cy, 1.7 * s, 0.42 * s, 0.14 * s, fill_color=color, fill_opacity=alpha, stroke_width=0),
               poly([k(-0.5, 0.2), k(-0.27, 0.56), k(0.3, 0.56), k(0.56, 0.2)], fill_color=color, fill_opacity=alpha, stroke_width=0),
               poly([k(-0.42, 0.23), k(-0.24, 0.5), k(-0.03, 0.5), k(-0.03, 0.23)], fill_color=INTERIOR, fill_opacity=alpha, stroke_width=0),
               poly([k(0.03, 0.23), k(0.03, 0.5), k(0.27, 0.5), k(0.46, 0.23)], fill_color=INTERIOR, fill_opacity=alpha, stroke_width=0))
    g.add(dots([k(-0.5, -0.21), k(0.5, -0.21)], 0.19 * s, fill_color="#141130", fill_opacity=alpha, stroke_color=color, stroke_width=2,
               stroke_opacity=alpha))
    return g


def halo(cx, cy, w, h, color, alpha, layers=6, gw=1.0, gh=0.2):
    """Soft glow: nested rounded rects, each faint."""
    g = VGroup()
    for i in range(layers):
        ww, hh = w * (1 + gw * (i + 1) / layers), h * (1 + gh * (i + 1) / layers)
        g.add(rrect(cx, cy, ww, hh, min(ww, hh) * 0.45, fill_color=color, fill_opacity=alpha / layers, stroke_width=0))
    return g


def path(segments, **style):
    """Open path from cubic segments [(a, h1, h2, b), ...] in px."""
    m = VMobject(**style)
    m.set_points(np.array([P(*q) for seg in segments for q in seg]))
    return m


def line_seg(a, b):
    return (a, (a[0] + (b[0] - a[0]) / 3, a[1] + (b[1] - a[1]) / 3), (a[0] + 2 * (b[0] - a[0]) / 3, a[1] + 2 * (b[1] - a[1]) / 3), b)


# ---- doors ----
def door_open(d, tl):
    """Open fraction of door d at local time tl (0 shut, 1 fully open)."""
    if d == 1:
        if tl < T.T_SLAM - 0.09:
            return 0.2
        if tl < T.T_SLAM:
            u = (tl - (T.T_SLAM - 0.09)) / 0.09
            return 0.2 * (1 - u * u)
        u = tl - T.T_SLAM
        return 0.025 * math.sin(min(u / 0.14, 1) * math.pi) if u < 0.14 else 0.0
    if d == 2 and tl >= T.T_GOAT - 0.02:
        return min(1.0, back_out((tl - T.T_GOAT + 0.02) / 0.3, 1.2))
    return 0.0


def door_shake(d, tl):
    u = tl - T.T_RATTLE[d]
    dx = 8 * math.sin(2 * math.pi * 17 * u) * math.exp(-u / 0.09) if 0 <= u < 0.45 else 0.0
    us = tl - T.T_SLAM
    if 0 <= us < 0.3:
        dx += (5 if d == 1 else 2) * math.sin(2 * math.pi * 21 * us) * math.exp(-us / 0.06)
    return dx


def leak(d, tl):
    """Gold light round the edges of door d while it rattles."""
    u = tl - T.T_RATTLE[d]
    return math.exp(-u / 0.13) if 0 <= u < 0.6 else 0.0


def door_mobs(d, tl, oy):
    """Door d of the stage whose top is at world-screen offset oy (screen y = world y - cam)."""
    g = VGroup()
    x0 = T.DOOR_X[d] - T.DOOR_W / 2 + door_shake(d, tl)
    x1 = x0 + T.DOOR_W
    top, bot = T.DOOR_TOP - oy, T.FLOOR - oy
    a = door_open(d, tl)
    gold = d == 1 and tl < T.T_SLAM + 0.02
    # interior
    g.add(poly([(x0, top), (x1, top), (x1, bot), (x0, bot)], fill_color=GOLD_HOT if gold else INTERIOR, fill_opacity=1, stroke_width=0))
    if gold:
        g.add(poly([(x0, top), (x1, top), (x1, bot), (x0, bot)], fill_color=AMBER, fill_opacity=0.55, stroke_width=0))
    if d == 2 and a > 0:
        al = min(1.0, a * 1.5)
        g.add(poly([(x0 + 40, top + 8), (x1 - 40, top + 8), (x1 - 4, bot), (x0 + 4, bot)], fill_color="#3A3470", fill_opacity=0.35 * al,
                   stroke_width=0))
        g.add(goat(T.DOOR_X[2] + 6, bot - 120, 196 * (0.85 + 0.15 * al), GOATC, al))
    # panel (hinged on the left edge for doors 1-2, the right edge for door 3)
    wd = T.DOOR_W * (1 - 0.86 * a)
    dd = 26 * math.sin(a * math.pi / 2)
    right = d == 2

    def Pd(u, v):
        f = (1 - u) if right else u           # distance from the hinge, 0..1
        x = (x1 - wd * f) if right else (x0 + wd * f)
        yt, yb = top - dd * f, bot + dd * f
        return x, yt + (yb - yt) * v
    col = interpolate_color(ManimColor(DOORC[d]), ManimColor(DOOR_DARK[d]), min(1, a * 1.4))
    g.add(poly([Pd(0, 0), Pd(1, 0), Pd(1, 1), Pd(0, 1)], fill_color=col, fill_opacity=1, stroke_color=DOOR_DARK[d], stroke_width=3))
    g.add(poly([Pd(0, 0), Pd(1, 0), Pd(1, 0.5), Pd(0, 0.5)], fill_color=WHITE, fill_opacity=0.06 * (1 - a), stroke_width=0))
    for v0, v1 in ((0.06, 0.62), (0.68, 0.94)):
        g.add(poly([Pd(0.13, v0), Pd(0.87, v0), Pd(0.87, v1), Pd(0.13, v1)], fill_opacity=0, stroke_color=DOOR_DARK[d],
                   stroke_width=4, stroke_opacity=0.8))
    if a < 0.9:
        num = _text(str(d + 1), 190, WHITE).copy()
        num.set_stroke(width=0, background=True)
        num.move_to(P(x0 + T.DOOR_W / 2, top + 0.34 * T.DOOR_H))
        num.apply_function(lambda p: P(*Pd((p[0] * 100 + 540 - x0) / T.DOOR_W, (960 - p[1] * 100 - top) / T.DOOR_H)))
        num.set_fill(opacity=1 - a)
        g.add(num)
        kx, ky = Pd(0.12 if right else 0.88, 0.66)
        g.add(dots([(kx, ky)], 11 * (1 - 0.6 * a), fill_color="#C9A85A", fill_opacity=1, stroke_width=0))
    # frame
    g.add(poly([(x0 - 10, top - 10), (x1 + 10, top - 10), (x1 + 10, bot), (x0 - 10, bot)], fill_opacity=0, stroke_color=FRAMEC,
               stroke_width=9))
    lk = leak(d, tl)
    if lk > 0.01:
        g.add(poly([(x0 - 2, top - 2), (x1 + 2, top - 2), (x1 + 2, bot), (x0 - 2, bot)], fill_opacity=0, stroke_color=AMBER,
                   stroke_width=5, stroke_opacity=lk))
        g.add(poly([(x0 - 6, top - 6), (x1 + 6, top - 6), (x1 + 6, bot), (x0 - 6, bot)], fill_opacity=0, stroke_color=AMBER,
                   stroke_width=22, stroke_opacity=0.18 * lk))
    if gold:
        sx = x0 + wd                      # the slit: free edge of the panel -> frame
        g.add(halo((sx + x1) / 2, (top + bot) / 2, x1 - sx, bot - top, AMBER, 0.75, 8, 3.2, 0.16))
        w0 = x1 - sx
        for i, k in enumerate((1.0, 1.7, 2.6, 3.6)):
            g.add(poly([(sx, bot), (x1, bot), (x1 + 110 * k, bot + 58 * k), (sx - 90 * k, bot + 58 * k)], fill_color=AMBER,
                       fill_opacity=0.2 / (i + 1), stroke_width=0))
        r = np.random.default_rng(3)                     # dust in the light: a pure function of tl, so the seam matches
        ph, sp = r.uniform(0, 1, 26), r.uniform(0.15, 0.4, 26)
        my = bot - ((ph + sp * (tl + 3)) % 1) * (bot - top) * 0.9
        mx = (sx + x1) / 2 + r.uniform(-1, 1, 26) * (40 + 0.25 * (bot - my)) + 10 * np.sin(2 * (tl + 3) + ph * 6)
        g.add(dots(list(zip(mx, my)), r.uniform(1.6, 3.4, 26), fill_color=GOLD_HOT, fill_opacity=0.7, stroke_width=0))
        g.add(poly([(sx, top), (sx + w0 * 0.35, top), (sx + w0 * 0.35, bot), (sx, bot)], fill_color=WHITE, fill_opacity=0.35, stroke_width=0))
    return g


def stage(tl, oy):
    g = VGroup()
    # slab
    g.add(poly([(30, T.FLOOR - oy), (930, T.FLOOR - oy), (930, T.SLAB - oy), (30, T.SLAB - oy)], fill_color=SLABC, fill_opacity=1, stroke_width=0))
    g.add(segs([(30, T.FLOOR - oy)], [(930, T.FLOOR - oy)], stroke_color=INK, stroke_width=3, stroke_opacity=0.25))
    for x in T.JAR_X:                     # hatches
        g.add(poly([(x - 60, T.SLAB - oy - 14), (x + 60, T.SLAB - oy - 14), (x + 60, T.SLAB - oy), (x - 60, T.SLAB - oy)],
                   fill_color=INTERIOR, fill_opacity=1, stroke_width=0))
    # marquee bulbs, alternating on the beat
    xs = np.arange(60, 905, 40.0)
    ph = int(math.floor(tl / T.BEAT)) % 2
    on = (np.arange(len(xs)) % 2) == ph
    y = T.DOOR_TOP - 62 - oy
    g.add(segs([(50, y)], [(910, y)], stroke_color=FRAMEC, stroke_width=4))
    g.add(dots([(x, y) for x in xs[on]], 16, fill_color=BULB, fill_opacity=0.10, stroke_width=0))
    g.add(dots([(x, y) for x in xs[on]], 6.5, fill_color=BULB, fill_opacity=0.95, stroke_width=0))
    g.add(dots([(x, y) for x in xs[~on]], 6.0, fill_color=BULB, fill_opacity=0.22, stroke_width=0))
    for d in range(3):
        g.add(door_mobs(d, tl, oy))
    # the pick ring round door 1
    if T.T_PICK <= tl < T.T_LAND0 + 1:
        u = tl - T.T_PICK
        al = min(1, u / 0.08) * (1 - ease((tl - T.T_GO) / 0.5) if tl > T.T_GO else 1)
        k = 1 + 0.12 * math.exp(-u / 0.07)
        cx, cy = T.DOOR_X[0], (T.DOOR_TOP + T.FLOOR) / 2 - oy - 4
        g.add(rrect(cx, cy, (T.DOOR_W + 44) * k, (T.DOOR_H + 40) * k, 22, fill_opacity=0, stroke_color=INK, stroke_width=22,
                    stroke_opacity=0.15 * al))
        g.add(rrect(cx, cy, (T.DOOR_W + 44) * k, (T.DOOR_H + 40) * k, 22, fill_opacity=0, stroke_color=INK, stroke_width=6,
                    stroke_opacity=al))
        ty = cy - (T.DOOR_H + 40) * k / 2
        g.add(rrect(cx, ty, 96 * k, 42 * k, 21, fill_color=INK, fill_opacity=al, stroke_width=0))
        g.add(text("YOU", 30, BG, cx, ty + 1, al, scale=k).set_stroke(width=0, background=True))
    return g


def pills(tl, oy, cam):
    """STAY under door 1, SWITCH under door 2 (with an arrow), then carried down to label the jars."""
    g = VGroup()
    if tl < T.T_Q:
        return g
    u = tl - T.T_Q
    al = min(1, u / 0.1)
    k = 1 + 0.15 * math.exp(-u / 0.06)
    m = ease((tl - T.T_GO) / (T.T_LAND0 - T.T_GO))
    for side, (lab, w) in enumerate((("STAY", 150), ("SWITCH", 210))):
        x = T.DOOR_X[side] + (T.JAR_X[side] - T.DOOR_X[side]) * m
        yw = (T.FLOOR + 30) + ((T.JAR_BOT + 58) - (T.FLOOR + 30)) * m
        y = yw - oy
        g.add(rrect(x, y, w * k, 58 * k, 29, fill_color=SLABC, fill_opacity=0.95 * al, stroke_color=INK, stroke_width=3, stroke_opacity=0.7 * al))
        g.add(text(lab, 40, INK, x, y, al, scale=k))
    if tl < T.T_GO + 0.3:
        aa = al * (1 - ease((tl - T.T_GO) / 0.3))
        y = T.FLOOR + 30 - oy
        g.add(Arrow(P(T.DOOR_X[0] + 82, y), P(T.DOOR_X[1] - 112, y), buff=0, stroke_width=6, color=INK,
                    max_tip_length_to_length_ratio=0.3).set_opacity(aa))
    return g


# ---- glass, balls, counters ----
def glass(oy):
    g = VGroup()
    for x in T.JAR_X:
        l, r = x - T.JAR_W / 2 - 5, x + T.JAR_W / 2 + 5
        g.add(segs([(l, T.SLAB - oy), (r, T.SLAB - oy)], [(l, T.JAR_TOP - oy), (r, T.JAR_TOP - oy)], stroke_color=INK, stroke_width=2,
                   stroke_opacity=0.10))
        a, b, top, bot, c = l - 3, r + 3, T.JAR_TOP - oy, T.JAR_BOT + 6 - oy, 16
        k = 0.45 * c
        g.add(path([line_seg((a, top), (a, bot - c)), ((a, bot - c), (a, bot - c + k), (a + c - k, bot), (a + c, bot)),
                    line_seg((a + c, bot), (b - c, bot)), ((b - c, bot), (b - c + k, bot), (b, bot - c + k), (b, bot - c)),
                    line_seg((b, bot - c), (b, top))], stroke_color=INK, stroke_width=4, stroke_opacity=0.32, fill_opacity=0))
        g.add(segs([(l - 14, T.JAR_TOP - oy), (r + 3, T.JAR_TOP - oy)], [(l - 3, T.JAR_TOP - oy), (r + 14, T.JAR_TOP - oy)],
                   stroke_color=INK, stroke_width=6, stroke_opacity=0.35))
        g.add(segs([(l + 16, T.JAR_TOP + 30 - oy)], [(l + 16, T.JAR_BOT - 40 - oy)], stroke_color=WHITE, stroke_width=7, stroke_opacity=0.06))
        g.add(poly([(l - 20, T.JAR_BOT + 10 - oy), (r + 20, T.JAR_BOT + 10 - oy), (r + 20, T.JAR_BOT + 24 - oy), (l - 20, T.JAR_BOT + 24 - oy)],
                   fill_color=SLABC, fill_opacity=1, stroke_width=0))
    return g


SORTED = [T.sorted_slot(0), T.sorted_slot(1)]
SORTED_XY = [(np.array([T.slot_xy(s, r_, c_, True)[0] for r_, c_ in zip(*SORTED[s])]), T.JAR_BOT - (SORTED[s][0] + 0.5) * T.PITCH)
             for s in (0, 1)]
DELAY = [np.random.default_rng(5 + s).uniform(0, 0.18, T.N) for s in (0, 1)]
T_SORT = 0.55


def balls(tl, oy):
    g = VGroup()
    if tl < T.T_GO - 0.1:
        return g
    fly_xy, fly_tail, gold_xy, goat_xy, fresh_xy, rings, pops = [], [], [], [], [], [], []
    for side in (0, 1):
        b = T.BALLS[side]
        rel, land = b["release"], b["land"]
        f = (rel <= tl) & (tl < land)
        if f.any():
            dt = tl - rel[f]
            y = T.SPAWN_Y + 0.5 * T.G * dt ** 2
            frac = np.clip((y - T.SPAWN_Y) / 500, 0, 1)
            x = b["x0"][f] + (b["x1"][f] - b["x0"][f]) * frac * frac * (3 - 2 * frac)
            v = T.G * dt
            st = np.minimum(v / 60 * 0.55, 16)                 # half a frame of travel: motion stretch
            fly_xy += list(zip(x, y - oy - st))
            fly_tail += list(st)
        m = land <= tl
        if not m.any():
            continue
        x, y = b["x1"][m].copy(), b["y1"][m].copy()
        if tl >= T.T_DROP:
            u = np.clip((tl - T.T_DROP - DELAY[side][m]) / T_SORT, 0, 1)
            u = u * u * (3 - 2 * u)
            xs, ys = SORTED_XY[side][0][m], SORTED_XY[side][1][m]
            x, y = x + (xs - x) * u, y + (ys - y) * u
        won = b["won"][m]
        age = tl - land[m]
        fresh = age < 0.1
        gold_xy += list(zip(x[won & ~fresh], y[won & ~fresh] - oy))
        goat_xy += list(zip(x[~won & ~fresh], y[~won & ~fresh] - oy))
        fresh_xy += list(zip(x[fresh], y[fresh] - oy))
        idx = np.nonzero(m)[0]
        for j in idx[(idx < 28)]:
            a = tl - land[j]
            if b["won"][j] and a < 0.4:
                rings.append((b["x1"][j], b["y1"][j] - oy, a))
            if j < 4 and a < 0.9:
                pops.append((b["x1"][j], b["y1"][j] - oy, a, bool(b["won"][j])))
    R = T.BALL_R
    if fly_xy:
        st = np.array(fly_tail)
        g.add(dots(fly_xy, R * 0.92, R + st, fill_color=INK, fill_opacity=0.9, stroke_width=0))
    if gold_xy:
        g.add(dots(gold_xy, R * 2.3, fill_color=AMBER, fill_opacity=0.07, stroke_width=0))
    g.add(dots(goat_xy, R, fill_color=GOAT_BALL, fill_opacity=1, stroke_width=0))
    g.add(dots(gold_xy, R, fill_color=AMBER, fill_opacity=1, stroke_width=0))
    g.add(dots(fresh_xy, R * 1.35, fill_color=WHITE, fill_opacity=1, stroke_width=0))
    for x, y, a in rings:
        g.add(Circle(radius=(R + 40 * a ** 0.5) / 100, stroke_color=AMBER, stroke_width=4, stroke_opacity=1 - a / 0.4).move_to(P(x, y)))
    for x, y, a, won in pops:
        al = min(1, a / 0.08) * (1 - ease((a - 0.6) / 0.3))
        yy = y - 46 - 30 * ease(a / 0.25)
        g.add(car(x, yy, 64, AMBER, al) if won else goat(x, yy + 6, 56, GOATC, al))
    return g


def labels(tl, oy):
    """Counters under the jars; at the drop the 50/50 line and the fractions."""
    g = VGroup()
    if tl < T.T_LAND0 - 0.3:
        return g
    al0 = min(1, (tl - T.T_LAND0 + 0.3) / 0.3)
    for side in (0, 1):
        cars, n = T.counts(side, tl)
        x = T.JAR_X[side]
        y = T.JAR_BOT + 122 - oy
        lock = tl >= T.T_DROP
        k = 1 + (0.18 * math.exp(-(tl - T.T_DROP) / 0.1) if lock else 0)
        a = text(f"{cars}", 50, AMBER, 0, y, al0, scale=k)
        b = text(f"cars / {n:,}", 34, DIM, 0, y, al0)
        x0 = x - (a.width + b.width + 0.12) / 2 * 100
        a.move_to(P(x0, y), aligned_edge=LEFT)
        b.move_to(P(x0 + a.width * 100 + 12, y + 4), aligned_edge=LEFT)
        g.add(a, b)
    if tl >= T.T_DROP + 0.05:
        u = ease((tl - T.T_DROP - 0.05) / 0.35)
        yl = T.JAR_BOT - 25 * T.PITCH - oy
        x0, x1 = T.JAR_X[0] - T.JAR_W / 2 - 28, T.JAR_X[1] + T.JAR_W / 2 + 28
        xe = x0 + (x1 - x0) * u
        xs = np.arange(x0, xe, 26.0)
        g.add(segs([(x, yl) for x in xs], [(min(x + 15, xe), yl) for x in xs], stroke_color=INK, stroke_width=4, stroke_opacity=0.8))
        g.add(text("50/50", 30, INK, T.JAR_X[0] - T.JAR_W / 2 - 66, yl - 24, u))
    if tl >= T.T_DROP + 0.45:
        u = ease((tl - T.T_DROP - 0.45) / 0.25)
        for side, s in enumerate(("≈1/3", "≈2/3")):
            w = int(T.WON[side].sum())
            yl = T.JAR_BOT - (w / T.COLS) * T.PITCH - oy
            xe = T.JAR_X[side] + (-1 if side == 0 else 1) * (T.JAR_W / 2 + 12)
            xt = T.JAR_X[side] + (-1 if side == 0 else 1) * (T.JAR_W / 2 + 64)
            g.add(segs([(xe, yl)], [(xe + (-26 if side == 0 else 26), yl)], stroke_color=AMBER, stroke_width=5, stroke_opacity=u))
            g.add(text(s, 40, AMBER, xt, yl + 40, u, scale=0.9 + 0.1 * u))
    return g


def scaffold(cam):
    """Faint tower ties every H/8 px (so they repeat with the tower) and two rails."""
    g = VGroup()
    sp = T.H / 8
    ys = [k * sp for k in range(int(cam // sp) - 1, int((cam + 1920) // sp) + 2)]
    g.add(segs([(40, y - cam) for y in ys], [(920, y - cam) for y in ys], stroke_color="#2E2A66", stroke_width=3, stroke_opacity=0.35))
    g.add(segs([(40, -10), (920, -10)], [(40, 1930), (920, 1930)], stroke_color="#2E2A66", stroke_width=3, stroke_opacity=0.35))
    return g


def frame(t):
    cam = T.cam(t)
    sx, sy = T.shake(t)
    g = VGroup()
    g.add(scaffold(cam))
    for k in (-1, 0, 1):
        tl = t - k * T.DUR
        oy = cam - k * T.H
        if oy > T.JAR_BOT + 300 or oy + 1920 < 400:    # copy not on screen
            continue
        g.add(glass(oy), balls(tl, oy), stage(tl, oy), pills(tl, oy, cam), labels(tl, oy))
    for s, size, col, y, al in T.text_lines(t):
        g.add(text(s, size, COLS[col], T.CX, y, al))
    if sx or sy:
        g.shift(np.array([sx / 100, -sy / 100, 0]))
    return g


def background_png(path, w=540, h=960):
    """Screen-fixed indigo glow (the long video's mottled bg_inner -> bg_outer), dithered so it doesn't band."""
    from PIL import Image
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot((xx / w - T.CX / FW) / 0.9, (yy / h - 0.40) / 0.75)
    k = np.clip(1 - d, 0, 1) ** 1.6
    inner, outer = np.array([28, 24, 74.0]), np.array([5, 4, 14.0])
    img = outer + (inner - outer) * k[..., None]
    img += np.random.default_rng(0).uniform(-0.5, 0.5, img.shape)
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(path)
    return path


class Reel(Scene):
    def construct(self):
        bg = ImageMobject(str(background_png(HERE / "build" / "bg.png")))
        bg.stretch_to_fit_width(config.frame_width).stretch_to_fit_height(config.frame_height)
        self.add(bg)
        clock = ValueTracker(0.0)
        clock.add_updater(lambda m, dt: m.increment_value(dt))
        self.add(clock)
        box = VGroup()

        def upd(m):
            for old in m.submobjects:
                for sm in old.get_family():
                    sm.points = np.zeros((0, 3))
            m.remove(*m.submobjects)
            m.add(frame(clock.get_value()))
        box.add_updater(upd)
        upd(box)
        self.add(box)
        self.wait(T.DUR)
