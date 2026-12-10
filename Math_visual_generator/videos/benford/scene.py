"""Why do 30% of real numbers start with a 1? (Benford's law)

Central device: the DIGIT WHEEL. A ruler where every step multiplies (a log scale) is curled into a dial cut into nine
slices; each slice is the share of numbers whose first digit it holds (1 = 30.1% of the turn, 9 = 4.6%). Before the
wheel exists, the same nine shares live in a nine-column scoreboard (the sorter of the hook), the thumb tabs of
Newcomb's log book, the doubling ladder's tally and the growing town's timeline. Act 2: converting units is a spin of
the wheel; only an evenly spread crowd survives every spin, which is Benford's law. Then the liars.
Everything is a pure function of the clock (chunk-safe, peek-able). Camera: locked (identity): cuts via wipe_up.
Colour story: red = the digit 1, always. White and greys for everything else.
"""
from __future__ import annotations

import math

import numpy as np

from base import *

FW, FH = config.frame_width, config.frame_height
RED = AMBER
PAPER = "#E9E6E0"
PINK = "#2A2624"           # ink on paper
CHIP = "#171717"
LG = "#D2D2D2"
L2 = math.log10(2)
BEN = [math.log10(1 + 1 / d) for d in range(1, 10)]


def w(s: str, word: str, k: int = 1) -> float:
    return cue(s, word, k)


def c01(x):
    return min(max(x, 0.0), 1.0)


def lerp(a, b, x):
    return a + (b - a) * x


def mix(a, b, x):
    return interpolate_color(ManimColor(a), ManimColor(b), c01(x))


def ramp(t, a, b):
    return ease((t - a) / (b - a)) if b > a else float(t >= a)


def grey(d: int):
    """Slice / bar colour for digit d: red for 1, light-to-dark greys for 2..9."""
    return RED if d == 1 else mix("#E2E2E2", "#6E6E6E", (d - 2) / 7)


def lead(x: float) -> int:
    return int(f"{x:e}"[0])


def fmt(n: float) -> str:
    return f"{int(round(n)):,}"


# ---------------- geometry: polygons, merged into single VMobjects ----------------
def poly(corners) -> np.ndarray:
    c = np.asarray(corners, float)
    if c.shape[1] == 2:
        c = np.hstack([c, np.zeros((len(c), 1))])
    b = np.roll(c, -1, axis=0)
    return np.stack([c, c + (b - c) / 3, c + 2 * (b - c) / 3, b], 1).reshape(-1, 3)


def rrect_c(cx, cy, wd, ht, r):
    r = max(0.0, min(r, wd / 2, ht / 2))
    pts = []
    for qx, qy, a0 in ((cx + wd / 2 - r, cy + ht / 2 - r, 0), (cx - wd / 2 + r, cy + ht / 2 - r, PI / 2),
                       (cx - wd / 2 + r, cy - ht / 2 + r, PI), (cx + wd / 2 - r, cy - ht / 2 + r, 1.5 * PI)):
        for a in np.linspace(a0, a0 + PI / 2, 4):
            pts.append((qx + r * math.cos(a), qy + r * math.sin(a)))
    return pts


def rrect(cx, cy, wd, ht, r=0.06) -> np.ndarray:
    return poly(rrect_c(cx, cy, wd, ht, r))


def rect(x0, y0, x1, y1) -> np.ndarray:
    return poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def vm(pts, color, op=1.0) -> VMobject:
    m = VMobject(fill_color=color, fill_opacity=max(0.0, min(1.0, op)), stroke_width=0)
    if isinstance(pts, list):
        pts = np.concatenate(pts) if pts else np.zeros((0, 3))
    if len(pts):
        m.set_points(pts)
    return m


def sv(pts, color, width, op=1.0) -> VMobject:
    m = VMobject(stroke_color=color, stroke_width=width, stroke_opacity=max(0.0, min(1.0, op)), fill_opacity=0)
    if isinstance(pts, list):
        pts = np.concatenate(pts) if pts else np.zeros((0, 3))
    if len(pts):
        m.set_points(pts)
    return m


def polyline(pts) -> np.ndarray:
    p = np.asarray(pts, float)
    if p.shape[1] == 2:
        p = np.hstack([p, np.zeros((len(p), 1))])
    a, b = p[:-1], p[1:]
    return np.stack([a, a + (b - a) / 3, a + 2 * (b - a) / 3, b], 1).reshape(-1, 3)


_C = Circle(radius=1.0, num_components=9).points.copy()


def discs(cs, r) -> np.ndarray:
    cs = [np.asarray(c, float) for c in cs] if isinstance(cs, list) else cs
    cs = np.asarray([np.pad(c, (0, 3 - len(c))) for c in cs] if isinstance(cs, list) else cs, float).reshape(-1, 3)
    if not len(cs):
        return np.zeros((0, 3))
    r = np.broadcast_to(np.asarray(r, float), (len(cs),))
    return (_C[None] * r[:, None, None] + cs[:, None, :]).reshape(-1, 3)


def ring_pts(c, r0, r1, n=64) -> np.ndarray:
    a = np.linspace(0, TAU, n, endpoint=False)
    outer = [(c[0] + r1 * math.cos(x), c[1] + r1 * math.sin(x)) for x in a]
    inner = [(c[0] + r0 * math.cos(x), c[1] + r0 * math.sin(x)) for x in a[::-1]]
    return np.concatenate([poly(outer), poly(inner)])


def arc_poly(c, r0, r1, a0, a1, n=None) -> np.ndarray:
    """Annular sector between angles a0..a1 (radians)."""
    n = n or max(3, int(abs(a1 - a0) / 0.05))
    a = np.linspace(a0, a1, n)
    outer = [(c[0] + r1 * math.cos(x), c[1] + r1 * math.sin(x)) for x in a]
    inner = [(c[0] + r0 * math.cos(x), c[1] + r0 * math.sin(x)) for x in a[::-1]]
    return poly(outer + inner)


def arc_line(c, r, a0, a1, n=None) -> np.ndarray:
    n = n or max(3, int(abs(a1 - a0) / 0.04))
    a = np.linspace(a0, a1, n)
    return polyline([(c[0] + r * math.cos(x), c[1] + r * math.sin(x)) for x in a])


def dashes(p0, p1, dash=0.14, gap=0.1) -> np.ndarray:
    p0, p1 = np.array([*p0[:2], 0.0]), np.array([*p1[:2], 0.0])
    L = np.linalg.norm(p1 - p0)
    if L < 1e-6:
        return np.zeros((0, 3))
    d = (p1 - p0) / L
    s = np.arange(0, L, dash + gap)
    a = p0 + d * s[:, None]
    b = p0 + d * np.minimum(s + dash, L)[:, None]
    return np.stack([a, a + (b - a) / 3, a + 2 * (b - a) / 3, b], 1).reshape(-1, 3)


def soft(pts_fn, color, a, layers=((0.36, 0.05), (0.22, 0.08), (0.1, 0.12))):
    """Cheap glow: a few expanded copies (pts_fn(e) builds the shape grown by e)."""
    return VGroup(*[vm(pts_fn(e), color, o * a) for e, o in layers])


# ---------------- text: cached per-character outlines, coloured per character ----------------
_TP: dict = {}


def _tp(s, size, font):
    key = (s, size, font)
    if key not in _TP:
        k = max(1.0, 72 / size)          # small Text loses its word spacing: build large, scale down
        t = Text(s, font=font, font_size=size * k)
        t.scale(1 / k)
        chars = [c for c in s if not c.isspace()]
        subs = t.submobjects
        c0 = t.get_center()
        if len(subs) == len(chars):
            pts = []
            for sm in subs:
                fam = sm.family_members_with_points()
                pts.append(np.concatenate([m.points for m in fam]) - c0 if fam else np.zeros((0, 3)))
        else:
            chars = [s]
            pts = [np.concatenate([m.points for m in t.family_members_with_points()]) - c0]
        _TP[key] = (chars, pts, t.width, t.height)
    return _TP[key]


def txt(s, size, pos, color=INK, op=1.0, font=None, cfn=None, anchor=(0, 0), scale=1.0) -> VGroup:
    """Text built from cached outlines (cheap inside redraws). cfn(i, ch) -> colour per character.
    anchor (-1..1, -1..1): which point of the box sits on pos."""
    font = font or MATH_FONT
    g = VGroup()
    if op <= 0.004 or not s.strip():
        return g
    chars, pts, wd, ht = _tp(s, size, font)
    off = np.array([pos[0] - anchor[0] * wd * scale / 2, pos[1] - anchor[1] * ht * scale / 2, 0.0])
    groups: dict = {}
    for i, (ch, p) in enumerate(zip(chars, pts)):
        col = cfn(i, ch) if cfn else color
        groups.setdefault(col, []).append(p)
    for col, ps in groups.items():
        m = vm(np.concatenate(ps) * scale + off, col, op)
        m.label = s
        g.add(m)
    return g


def tw(s, size, font=None) -> float:
    return _tp(s, size, font or MATH_FONT)[2]


def lead_red(s):
    """cfn: the first digit of s is red when it is a 1, else ink."""
    idx = next((i for i, c in enumerate([c for c in s if not c.isspace()]) if c.isdigit()), -1)
    first = [c for c in s if not c.isspace()][idx] if idx >= 0 else ""

    def f(i, ch):
        if i == idx:
            return RED if first == "1" else INK
        return INK
    return f


def lead_dark(s, ink=PINK):
    idx = next((i for i, c in enumerate([c for c in s if not c.isspace()]) if c.isdigit()), -1)
    first = [c for c in s if not c.isspace()][idx] if idx >= 0 else ""
    return lambda i, ch: (RED if (i == idx and first == "1") else ink)


def chip(s, pos, size=20, a=1.0, sc=1.0, color_fn=None, fill=PAPER, edge="#9A968F", red_edge=0.0) -> VGroup:
    """A number tile: dark rounded card, soft shadow, mono digits; a red first digit when it is a 1."""
    g = VGroup()
    if a <= 0.01:
        return g
    wd = (tw(s, size, MONO) + 0.32) * sc
    ht = 0.36 * sc * size / 20
    x, y = pos[0], pos[1]
    g.add(vm(rrect(x + 0.04 * sc, y - 0.06 * sc, wd + 0.04, ht + 0.02, 0.08 * sc), "#000000", 0.5 * a))
    g.add(vm(rrect(x, y, wd, ht, 0.07 * sc), fill, 0.96 * a))
    g.add(sv(rrect(x, y, wd, ht, 0.07 * sc), mix(edge, RED, red_edge), 1.4 + 1.6 * red_edge, a))
    g.add(txt(s, size, (x, y), PINK, a, MONO, color_fn or lead_dark(s), scale=sc))
    return g


# ---------------- the scoreboard: nine glass columns ----------------
def columns(hs, a=1.0, cx=0.0, by=-2.2, sp=1.1, cw=0.74, tube=4.3, lab=1.0, lab_size=30, glow1=1.0, dim=None,
            tops=None, top_size=22, top_a=None, hl=None, ghost=None, ghost_a=0.0, hide_glass=0.0) -> VGroup:
    """hs: bar heights (scene units) for digits 1..9. dim[i] scales a bar's opacity; tops[i] is a label above it;
    ghost: outline heights drawn as dashed caps (e.g. Benford's shares, or the fair share)."""
    g = VGroup()
    if a <= 0.01:
        return g
    xs = [cx + sp * (i - 4) for i in range(9)]
    dim = dim or [1.0] * 9
    glass, shd, edge, hi = [], [], [], []
    bars = {}
    for i, (x, h) in enumerate(zip(xs, hs)):
        glass.append(rrect(x, by + tube / 2 - 0.02, cw + 0.16, tube + 0.12, 0.09))
        if h > 0.004:
            bars.setdefault((grey(i + 1), round(dim[i], 2)), []).append(rect(x - cw / 2, by, x + cw / 2, by + h))
            shd.append(rect(x - cw / 2 + 0.07, by - 0.03, x + cw / 2 + 0.07, by + h - 0.05))
            edge.append(rect(x + cw / 2 - 0.1 * cw / 0.74, by, x + cw / 2, by + h))
            hi.append(rect(x - cw / 2, by + h - 0.035, x + cw / 2, by + h))
    ga = a * (1 - hide_glass)
    if ga > 0.01:
        g.add(vm(glass, "#101010", 0.6 * ga), sv(glass, "#4A4A4A", 2.2, ga))
    if hs[0] > 0.01 and glow1 > 0:
        g.add(soft(lambda e: rrect(xs[0], by + hs[0] / 2, cw + e, hs[0] + e, 0.05 + e * 0.6), RED, a * glow1))
    if shd:
        g.add(vm(shd, "#000000", 0.45 * a))
    for (col, dm), ps in bars.items():
        g.add(vm(ps, col, a * dm))
    if edge:
        g.add(vm(edge, "#000000", 0.22 * a), vm(hi, WHITE, 0.35 * a))
    if ghost is not None and ghost_a > 0.01:
        caps = [dashes((x - cw / 2 - 0.06, by + gh), (x + cw / 2 + 0.06, by + gh), 0.09, 0.06) for x, gh in zip(xs, ghost)]
        g.add(sv(caps, RED if ghost_a > 0 else INK, 3, a * ghost_a))
    if hl is not None:
        i, s = hl
        if s > 0.01:
            g.add(sv(rrect(xs[i], by + tube / 2 - 0.02, cw + 0.34, tube + 0.3, 0.12), INK, 2.5, a * s))
    if lab > 0.01:
        for i, x in enumerate(xs):
            g.add(txt(str(i + 1), lab_size, (x, by - 0.34 * lab_size / 30), RED if i == 0 else DIM, a * lab, MATH_FONT))
    if tops:
        for i, (x, h) in enumerate(zip(xs, hs)):
            if tops[i] and (top_a is None or top_a[i] > 0.01):
                g.add(txt(tops[i], top_size, (x, by + h + 0.26 * top_size / 22), RED if i == 0 else INK,
                          a * (1 if top_a is None else top_a[i]), MATH_FONT))
    return g


# ---------------- the Digit Wheel ----------------
RL, RX0 = 12.0, -6.0           # the ruler: length and left end
RC = RL / TAU                  # radius when curled at true size


def curl_pt(u, m, y0, thick_off=0.0, target=(0.0, 0.25), Rt=2.5):
    """Point at log-position u: on the straight ruler (left end at (RX0, y0)) when m = 0, on the wheel (radius Rt
    round target, u = 0 at 12 o'clock, clockwise) when m = 1; in between, a smooth blend that bends the strip round.
    thick_off offsets along the (blended) outward normal."""
    e = m
    lx, ly = RX0 + RL * u, y0
    ang = PI / 2 - TAU * u
    cx, cy = target[0] + Rt * math.cos(ang), target[1] + Rt * math.sin(ang)
    # lift the middle of the strip as it bends, so it rolls up rather than sliding straight in
    lift = 1.2 * math.sin(PI * e) * math.sin(PI * u)
    x, y = lerp(lx, cx, e), lerp(ly, cy, e) + lift * 0.0
    nx, ny = lerp(0.0, math.cos(ang), e), lerp(1.0, math.sin(ang), e)
    n = math.hypot(nx, ny) or 1.0
    return np.array([x + nx / n * thick_off, y + ny / n * thick_off, 0.0])


def curl_band(u0, u1, m, y0, th, **kw) -> np.ndarray:
    n = max(3, int((u1 - u0) * 90) + 2)
    us = np.linspace(u0, u1, n)
    top = [curl_pt(u, m, y0, th / 2, **kw) for u in us]
    bot = [curl_pt(u, m, y0, -th / 2, **kw) for u in us[::-1]]
    return poly(np.array(top + bot))


def wheel_pt(c, R, u, dr=0.0):
    a = PI / 2 - TAU * u
    return np.array([c[0] + (R + dr) * math.cos(a), c[1] + (R + dr) * math.sin(a), 0.0])


def wheel(c, R, th, a=1.0, pop1=0.0, glow1=0.0, labels=1.0, pct=0.0, lab_size=26, dim_others=1.0, spin=0.0,
          outside=0.0) -> VGroup:
    """The Digit Wheel (slices fixed; spin only rotates the tick ring decoration)."""
    g = VGroup()
    if a <= 0.01:
        return g
    edges = np.concatenate([[0.0], np.cumsum(BEN)])
    g.add(vm(ring_pts(c, R - th / 2 - 0.02, R + th / 2 + 0.02) + np.array([0.05, -0.08, 0]), "#000000", 0.45 * a))
    for d in range(1, 10):
        u0, u1 = edges[d - 1], edges[d]
        off = pop1 * 0.28 if d == 1 else 0.0
        mid = (u0 + u1) / 2
        dv = wheel_pt((0, 0), 1, mid) * off
        cc = (c[0] + dv[0], c[1] + dv[1])
        a0, a1 = PI / 2 - TAU * u1 + 0.006, PI / 2 - TAU * u0 - 0.006
        if d == 1 and glow1 > 0.01:
            g.add(soft(lambda e: arc_poly(cc, R - th / 2 - e, R + th / 2 + e, a0 - e * 0.15, a1 + e * 0.15), RED, a * glow1))
        g.add(vm(arc_poly(cc, R - th / 2, R + th / 2, a0, a1), grey(d), a * (1.0 if d == 1 else dim_others)))
        g.add(vm(arc_poly(cc, R + th / 2 - 0.05, R + th / 2, a0, a1), WHITE, 0.25 * a))
        if labels > 0.01:
            p = wheel_pt(cc, R, mid)
            sz = lab_size if d < 7 else lab_size * 0.8
            g.add(txt(str(d), sz, p, BG if d != 1 else WHITE, a * labels, MATH_FONT))
        if outside > 0.01:
            p = wheel_pt(cc, R, mid, th / 2 + 0.3)
            g.add(txt(str(d), 24 if d < 7 else 20, p, RED if d == 1 else DIM, a * outside, MATH_FONT))
        if pct > 0.01:
            p = wheel_pt(cc, R, mid, th / 2 + 0.38)
            s = f"{100 * BEN[d - 1]:.1f}%"
            g.add(txt(s, 20 if d > 1 else 26, p, RED if d == 1 else DIM, a * pct, MATH_FONT))
    # fine tick ring inside (rotates with spin: the wheel's "dial")
    ticks = []
    for k in range(60):
        u = k / 60 + spin
        p0, p1 = wheel_pt(c, R - th / 2 - 0.1, u), wheel_pt(c, R - th / 2 - (0.22 if k % 5 == 0 else 0.15), u)
        ticks.append(polyline([p0, p1]))
    g.add(sv(ticks, DIM, 1.4, 0.55 * a))
    return g


def crowd_pts(c, R, th, us, rj) -> np.ndarray:
    a = PI / 2 - TAU * us
    r = R + rj * th * 0.38
    return np.stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a), np.zeros_like(a)], 1)


def crowd(c, R, th, us, rj, a=1.0, r=0.032, red_ones=True) -> VGroup:
    g = VGroup()
    if a <= 0.01 or not len(us):
        return g
    us = np.mod(us, 1.0)
    P = crowd_pts(c, R, th, us, rj)
    ones = us < BEN[0] if red_ones else np.zeros(len(us), bool)
    g.add(vm(discs(P[~ones] + np.array([0.012, -0.02, 0]), r * 1.15), "#000000", 0.5 * a))
    g.add(vm(discs(P[~ones], r), "#111111", 0.95 * a), vm(discs(P[ones], r * 1.1), WHITE, a))
    return g


def ring_timer(c, r, prog, a=1.0, color=INK) -> VGroup:
    """A countdown ring (the 'pause and think' beat)."""
    g = VGroup()
    if a <= 0.01:
        return g
    g.add(sv(arc_line(c, r, 0, TAU, 80), "#3A3A3A", 5, a))
    if prog > 0.002:
        g.add(sv(arc_line(c, r, PI / 2, PI / 2 - TAU * c01(prog), max(4, int(80 * prog))), color, 5, a))
    return g


def magnifier(c, r, a=1.0, color=INK, ang=-0.8) -> VGroup:
    g = VGroup()
    if a <= 0.01:
        return g
    g.add(vm(discs([c], r), WHITE, 0.06 * a))
    g.add(sv(arc_line(c, r, 0, TAU, 60), color, 6, a))
    p0 = np.array([c[0] + r * math.cos(ang), c[1] + r * math.sin(ang), 0])
    p1 = p0 + np.array([math.cos(ang), math.sin(ang), 0]) * r * 0.9
    g.add(sv(polyline([p0, p1]), color, 12, a))
    return g


def house(x, y, s=1.0, col=LG) -> list:
    wd, ht = 0.34 * s, 0.26 * s
    body = rect(x - wd / 2, y, x + wd / 2, y + ht)
    roof = poly([(x - wd / 2 - 0.04 * s, y + ht), (x + wd / 2 + 0.04 * s, y + ht), (x, y + ht + 0.2 * s)])
    return [body, roof]


def person(x, y, h, a=1.0, col=LG) -> list:
    """A simple standing figure, feet at y, total height h."""
    hr = h * 0.085
    return [discs([(x, y + h - hr, 0)], hr), rrect(x, y + h * 0.48, h * 0.21, h * 0.56, h * 0.07),
            rect(x - h * 0.075, y, x - h * 0.015, y + h * 0.22), rect(x + h * 0.015, y, x + h * 0.075, y + h * 0.22)]


def stamp(text, c, a, ang=0.18, size=40, color=RED, sc=1.0) -> VGroup:
    g = VGroup()
    if a <= 0.01:
        return g
    t = txt(text, size, (0, 0), color, a, MATH_FONT)
    wd, ht = tw(text, size) + 0.4, _tp(text, size, MATH_FONT)[3] + 0.3
    box = sv(rrect(0, 0, wd, ht, 0.08), color, 5, a)
    box2 = sv(rrect(0, 0, wd - 0.12, ht - 0.12, 0.05), color, 1.5, a)
    g.add(box, box2, t)
    g.scale(sc, about_point=ORIGIN).rotate(ang, about_point=ORIGIN).shift(np.array([c[0], c[1], 0]))
    return g


# ---------------- data ----------------
def _hook_sample():
    """1000 'real-life' numbers: log-uniform over six decades (so Benford), seed picked so the 1s land on 30%."""
    for seed in range(200):
        rng = np.random.default_rng(seed)
        e = rng.uniform(0, 6, 1000)
        x = 10 ** e
        d = np.array([lead(v) for v in x])
        c = np.bincount(d, minlength=10)[1:]
        if 299 <= c[0] <= 301 and c[8] <= 48 and all(c[i] > c[i + 1] for i in range(8)):
            return x, d, seed
    raise RuntimeError("no sample")


HX, HD, _ = _hook_sample()
HC = np.zeros((1001, 9), int)
for i, dd in enumerate(HD):
    HC[i + 1] = HC[i]
    HC[i + 1][dd - 1] += 1
UNITS = [("{} km²", 1), ("{} people", 1), ("${}", 1), ("{} KB", 1)]


def hook_str(i: int) -> str:
    v = HX[i]
    kind = i % 4
    if kind == 0:
        s = fmt(v) if v >= 10 else f"{v:.1f}"
        return f"{s} km²"
    if kind == 1:
        return f"{fmt(max(v, 1))} people" if v >= 10 else f"{fmt(v * 100)} people"
    if kind == 2:
        return f"${fmt(v * 10)}"
    return f"{fmt(v)} KB" if v >= 10 else f"{v:.1f} KB"


POW_U = np.mod(np.arange(1000) * L2, 1.0)             # the doubled numbers on the wheel
POW_D = np.array([int(10 ** u + 1e-9) for u in POW_U])
POWC = np.zeros((1001, 9), int)
for i, dd in enumerate(POW_D):
    POWC[i + 1] = POWC[i]
    POWC[i + 1][dd - 1] += 1
assert POWC[1000][0] == 301 and POWC[1000][8] == 45


def _fib_u():
    a, b, out = 1, 1, []
    for _ in range(1000):
        s = str(a)
        out.append((math.log10(int(s[:15])) - (min(len(s), 15) - 1)) % 1.0)
        a, b = b, a + b
    return np.array(out)


FIB_U = _fib_u()
RJ = np.random.default_rng(11).uniform(-1, 1, 1000)
YEN = math.log10(150) % 1.0          # converting $ -> yen is a turn of 0.176
MILE = math.log10(1.609344) % 1.0


def count_ones(us) -> int:
    return int(np.sum(np.mod(us, 1.0) < BEN[0]))


class Benford(BaseScene):
    def construct(self):
        self.init_stage()
        self.times()
        self.ambient()
        self.build_hook()
        self.build_book()
        self.build_climb()
        self.build_town()
        self.build_turn()
        self.build_spin()
        self.build_liars()
        self.build_finale()
        self.camera_plan()
        self.run_to(END - 0.02)
        self.finish_stage()

    # ================= timing =================
    def times(self):
        self.T1 = PH["newcomb"] - 0.75
        self.SW1 = self.T1 + 0.4
        self.T2 = PH["town"] - 0.7
        self.SW2 = self.T2 + 0.4
        self.T3 = PH["turn"] - 1.0
        self.SW3 = self.T3 + 0.4
        self.T4 = PH["liars"] - 0.85
        self.SW4 = self.T4 + 0.4
        self.t30 = w("hook", "Thirty")
        self.t_now = w("hook", "Now")

    def ambient(self):
        """A faint field of digits drifting upward behind everything: the world is made of numbers, and the frame
        is never frozen (camera is locked). 1s are a dim red, like everywhere else."""
        rng = np.random.default_rng(17)
        N = 56
        x0 = rng.uniform(-7.4, 7.4, N)
        y0 = rng.uniform(0, 9.6, N)
        v = rng.uniform(0.22, 0.42, N)
        ph = rng.uniform(0, TAU, N)
        sz = rng.choice([28, 38, 50], N)
        dg = np.array([lead(10 ** u) for u in rng.uniform(0, 1, N)])
        for sgl in set(sz):
            for d in range(1, 10):
                _tp(str(d), int(sgl), MATH_FONT)

        def f():
            t = self.t()
            ink, red = [], []
            for i in range(N):
                y = (y0[i] + v[i] * t) % 9.6 - 4.8
                x = x0[i] + 0.3 * math.sin(0.35 * t + ph[i])
                fade = c01((y + 4.8) / 1.2) * c01((4.8 - y) / 1.2)
                if fade < 0.2:
                    continue
                chars, pts, wd, ht = _tp(str(dg[i]), int(sz[i]), MATH_FONT)
                (red if dg[i] == 1 else ink).append(pts[0] + np.array([x, y, 0]))
            g = VGroup(vm(ink, "#292929", 1.0), vm(red, "#401816", 1.0))
            return g
        m = redraw(f)
        m.set_z_index(-5)
        self.add(m)

    def layer(self, fn, t0, t1, z=0):
        def f():
            t = self.t()
            if t < t0 - 0.05 or t > t1 + 0.05:
                return VGroup()
            return fn(t)
        m = redraw(f)
        m.set_z_index(z)
        self.add(m)
        return m

    # ================= HOOK / PROMISE / CHALLENGE: the sorter =================
    def n_hook(self, t):
        """Numbers sorted by time t: a steady trickle, then a flood that lands on 1000 at 'Thirty'."""
        a, b = self.t_now, self.t30 - 0.1
        if t < 0:
            return max(0, int(14 * (t + 0.62) / 0.62))
        if t < a:
            return int(14 + 56 * (max(t, 0) / a) ** 1.15)
        if t < b:
            x = (t - a) / (b - a)
            return int(70 + 930 * x ** 2.2)
        return 1000

    def t_of_n(self, n):
        a, b = self.t_now, self.t30 - 0.1
        if n <= 14:
            return -0.62 + 0.62 * n / 14
        if n <= 70:
            return a * ((n - 14) / 56) ** (1 / 1.15)
        return a + (b - a) * ((n - 70) / 930) ** (1 / 2.2)

    def build_hook(self):
        K = 4.0 / 301                      # bar height per number
        BY = -2.2
        tN = w("hook", "Now")
        t9 = w("hook", "9")
        tP = PH["promise"]
        tSpecial = w("challenge", "special")
        tRiver = w("challenge", "river")
        tTown = w("challenge", "town")
        tMiles = w("challenge", "Measure")
        tChange = w("challenge", "changes")
        tReason = w("challenge", "There's")
        tPause = w("challenge", "Pause")
        self.hook_K = K
        final_pct = [f"{100 * c / 1000:.1f}%" for c in HC[1000]]
        feeders = [("RIVER AREAS", w("promise", "river")), ("TOWN POPULATIONS", w("promise", "town")),
                   ("HOUSE PRICES", w("promise", "house")), ("FILE SIZES", w("promise", "files"))]
        FX = [-4.6, -1.55, 1.55, 4.6]
        tFake = w("promise", "catch")
        tCountry = w("promise", "country's")
        rng = np.random.default_rng(5)
        spawn_x = rng.uniform(-5.6, 5.6, 1000)
        # the promise stream: slow, readable, each from its feeder
        pro_ts = np.arange(tP + 0.3, self.SW1, 0.42)
        miles = [(48, "km"), (112, "km"), (1250, "km"), (7, "km"), (19, "km"), (230, "km")]

        def colscale(t):  # columns squeeze down to make room for the challenge's pictures
            return 1 - 0.45 * ramp(t, tSpecial + 0.6, tSpecial + 2.0) + 0.45 * ramp(t, tPause + 0.2, tPause + 1.4)

        def draw(t):
            g = VGroup()
            n = self.n_hook(t)
            cnt = HC[n]
            ys = colscale(t)
            hs = [c * K * ys for c in cnt]
            after = ramp(t, self.t30, self.t30 + 0.6)
            tops = final_pct if after > 0 else None
            top_a = [after] + [ramp(t, self.t30 + 0.5 + 0.12 * i, self.t30 + 0.9 + 0.12 * i) * 0.9 for i in range(8)]
            top_a[8] = max(top_a[8], ramp(t, t9 - 0.2, t9 + 0.2))
            hl9 = gate(t, t9 - 0.2, t9 + 0.2, tP + 1.0, tP + 1.6)
            fair_a = gate(t, w("hook", "one", 2) - 0.3, w("hook", "one", 2) + 0.2, self.t30 + 2.0, self.t30 + 3.0)
            ghost_eq = ramp(t, tReason - 0.2, tReason + 0.5) * (1 - ramp(t, tPause + 0.4, tPause + 1.2))
            dim = [1.0] + [1 - 0.55 * hl9] * 7 + [1.0]
            g.add(columns(hs, 1.0, by=BY, tube=4.3 * ys + 0.1, glow1=0.5 + 0.8 * after, dim=dim, tops=tops, top_a=top_a,
                          hl=(8, hl9), lab_size=30, top_size=24))
            # the fair share: a dashed line at n/9 that rises with the count
            if fair_a > 0.01:
                hf = BY + (max(n, 9) / 9) * K * ys
                g.add(sv(dashes((-5.0, hf), (5.0, hf), 0.16, 0.1), INK, 2.5, 0.8 * fair_a))
                g.add(txt("fair share", 22, (5.05, hf + 0.22), INK, 0.8 * fair_a, anchor=(1, 0)))
            if ghost_eq > 0.01:
                ge = [1000 / 9 * K * ys] * 9
                g.add(columns([0] * 9, ghost_eq, by=BY, tube=4.3 * ys + 0.1, lab=0, glow1=0, ghost=ge, ghost_a=1.0,
                              hide_glass=1.0))
            # falling chips
            if t < self.t30 + 0.8:
                FALL = 1.0 if t < self.t_now + 0.5 else 0.62
                lo = int(self.n_hook(t - FALL)) if t > -1 else 0
                idx = list(range(lo, n))
                if len(idx) > 30:
                    idx = idx[:: int(math.ceil(len(idx) / 30))]
                tiny = []
                for i in idx:
                    ts = self.t_of_n(i)
                    rate = 1 / max(self.t_of_n(i + 1) - ts, 1e-3)
                    x = c01((t - ts) / FALL)
                    d = HD[i]
                    colx = (d - 5) * 1.1
                    top = BY + HC[i][d - 1] * K * ys + 0.25
                    px = lerp(spawn_x[i] * 0.85, colx, ease(x))
                    py = lerp(2.25, top, x * x)
                    fade = c01(x * 6) * (1 - c01((x - 0.85) / 0.15))
                    if rate < 14:
                        g.add(chip(hook_str(i), (px, py), 30, fade, sc=lerp(1.0, 0.75, x)))
                    else:
                        tiny.append((px, py, d, fade))
                if tiny:
                    for red in (True, False):
                        ps = [rrect(px, py, 0.62, 0.2, 0.05) for px, py, d, f in tiny if (d == 1) == red and f > 0.2]
                        if ps:
                            g.add(vm(ps, RED if red else LG, 0.9))
            # promise stream: readable chips from four labelled feeders
            if tP - 0.5 < t < self.SW1:
                for k, ts in enumerate(pro_ts[pro_ts < tSpecial - 1.5]):
                    x = (t - ts) / 1.5
                    if not 0 <= x <= 1:
                        continue
                    i = 600 + k
                    kind = i % 4
                    d = HD[i]
                    colx = (d - 5) * 1.1
                    top = BY + HC[1000][d - 1] * K * ys + 0.3
                    px = lerp(FX[kind], colx, ease(x))
                    py = lerp(2.85, top, x * x)
                    g.add(chip(hook_str(i), (px, py), 20, c01(x * 5) * (1 - c01((x - 0.85) / 0.15)), sc=lerp(1.0, 0.75, x)))
                fa = gate(t, tP, tP + 0.6, tSpecial, tSpecial + 0.8)
                for k, (name, tf) in enumerate(feeders):
                    on = ramp(t, tf - 0.15, tf + 0.25)
                    if fa * on > 0.01:
                        g.add(vm(rrect(FX[k], 3.25, tw(name, 22) + 0.5, 0.5, 0.25), "#1E1E1E", 0.95 * fa * on))
                        g.add(sv(rrect(FX[k], 3.25, tw(name, 22) + 0.5, 0.5, 0.25), mix("#4A4A4A", INK, bump(t, tf, 0.8)),
                                 1.5, fa * on))
                        g.add(txt(name, 22, (FX[k], 3.25), INK, fa * on))
                # the tease: a magnifier finds a forged tile, then a stamped ledger
                ma = gate(t, tFake - 0.3, tFake + 0.3, tCountry - 0.2, tCountry + 0.4)
                if ma > 0.01:
                    mc = (lerp(-6.0, -3.6, ramp(t, tFake - 0.3, tFake + 0.9)), 1.2)
                    g.add(chip("$5,000", mc, 22, ma, red_edge=ramp(t, tFake + 0.6, tFake + 1.0), fill="#F1DCDA"))
                    g.add(magnifier(mc, 0.72, ma, INK))
                    g.add(txt("invented?", 22, (mc[0], mc[1] - 1.0), RED, ma * ramp(t, tFake + 0.7, tFake + 1.1)))
                la = gate(t, tCountry - 0.2, tCountry + 0.3, tSpecial - 0.6, tSpecial)
                if la > 0.01:
                    lc = (-5.3, 1.0)
                    g.add(vm(rrect(lc[0] + 0.05, lc[1] - 0.08, 1.7, 2.1, 0.08), "#000000", 0.45 * la))
                    g.add(vm(rrect(lc[0], lc[1], 1.7, 2.1, 0.08), PAPER, la))
                    g.add(vm([rect(lc[0] - 0.6, lc[1] + 0.7 - 0.28 * r, lc[0] + 0.6 - 0.25 * (r % 3), lc[1] + 0.63 - 0.28 * r)
                              for r in range(6)], "#9A968F", la))
                    g.add(stamp("FAIL", lc, la * ramp(t, tCountry + 0.25, tCountry + 0.45), 0.25, 30,
                                sc=lerp(1.6, 1.0, ramp(t, tCountry + 0.25, tCountry + 0.45))))
            # readout: the count races from frame 0 and stops on 1,000 at 'Thirty', then flips to 30%
            ra = 1 - ramp(t, tSpecial + 0.4, tSpecial + 1.2) * 0.0
            mv = ramp(t, tP - 0.2, tP + 0.8)
            pos = (lerp(0.0, 6.05, mv), lerp(3.3, 1.6, mv))
            sc = lerp(1.0, 0.62, mv)
            flip = ramp(t, self.t30 - 0.08, self.t30 + 0.2)
            if flip < 1:
                g.add(txt(fmt(n), 96, (pos[0], pos[1] + 0.1), INK, ra * (1 - flip), scale=sc))
                g.add(txt("numbers sorted", 24, (pos[0], pos[1] - 0.62 * sc), DIM, ra * (1 - flip), scale=sc))
            if flip > 0:
                big = lerp(1.35, 1.0, ramp(t, self.t30, self.t30 + 0.5)) * sc
                g.add(soft(lambda e: rrect(pos[0], pos[1] + 0.06, 2.6 * sc + e, 1.05 * sc + e, 0.3), RED, 0.6 * flip))
                g.add(txt("30%", 96, (pos[0], pos[1] + 0.08), RED, flip, scale=big))
                g.add(txt("start with a 1", 24, (pos[0], pos[1] - 0.72 * sc), INK, flip, scale=sc))
            # CHALLENGE pictures (upper band)
            ca = gate(t, tSpecial - 0.3, tSpecial + 0.2, self.T1 + 0.2, self.SW1)
            if ca > 0.01:
                # the '1' and its question mark
                qa = gate(t, tSpecial - 0.2, tSpecial + 0.3, tRiver - 0.4, tRiver + 0.2)
                if qa > 0.01:
                    g.add(txt("1", 150, (-1.0, 1.9), RED, qa, scale=lerp(0.7, 1.0, ramp(t, tSpecial - 0.2, tSpecial + 0.4))))
                    g.add(txt("?", 120, (0.4, 1.95), INK, qa * ramp(t, tSpecial + 0.3, tSpecial + 0.7)))
                    g.add(ring_timer((-0.3, 1.9), 1.55, ramp(t, tSpecial + 0.4, tRiver - 0.3), qa * 0.8, RED))
                # a river that never heard of digits, and a town
                ra2 = gate(t, tRiver - 0.2, tRiver + 0.4, tPause - 0.5, tPause + 0.1)
                if ra2 > 0.01:
                    draw_k = ramp(t, tRiver - 0.2, tRiver + 1.4)
                    xs = np.linspace(-6.3, lerp(-6.3, -0.6, draw_k), 70)
                    ys_ = 2.7 + 0.35 * np.sin(xs * 1.6) + 0.18 * np.sin(xs * 3.7 + 1)
                    pts = np.stack([xs, ys_, 0 * xs], 1)
                    g.add(sv(polyline(pts), "#5A5A5A", 26, ra2), sv(polyline(pts), "#9A9A9A", 12, ra2),
                          sv(polyline(pts + np.array([0, 0.05, 0])), WHITE, 2, 0.5 * ra2))
                    ta = ramp(t, tTown - 0.2, tTown + 0.6) * ra2
                    if ta > 0.01:
                        hs_ = []
                        for k, (hx, hy) in enumerate([(1.3, 2.4), (1.75, 2.55), (2.2, 2.35), (2.65, 2.6), (3.1, 2.4),
                                                      (1.55, 2.95), (2.0, 3.1), (2.45, 2.95), (2.9, 3.15)]):
                            s = ramp(t, tTown - 0.2 + 0.07 * k, tTown + 0.3 + 0.07 * k)
                            if s > 0.01:
                                hs_ += house(hx, hy, 0.9 * s)
                        g.add(vm(hs_, LG, ta))
                # km -> miles: every number changes, and so do the first digits
                ma2 = gate(t, tMiles - 0.3, tMiles + 0.3, tPause - 0.5, tPause + 0.1)
                if ma2 > 0.01:
                    for k, (v, u) in enumerate(miles):
                        fl = ramp(t, tChange - 0.9 + 0.12 * k, tChange - 0.6 + 0.12 * k)
                        s = f"{fmt(v)} km" if fl < 0.5 else f"{v * 0.621371:,.1f} mi"
                        sy = abs(1 - 2 * fl)
                        x = -5.7 + 1.75 * k
                        ch = chip(s, (x, 1.25), 22, ma2 * ramp(t, tMiles - 0.3 + 0.08 * k, tMiles + 0.2 + 0.08 * k))
                        ch.stretch(max(sy, 0.05), 1, about_point=np.array([x, 1.25, 0]))
                        g.add(ch)
                # pause and guess
                pa = gate(t, tPause - 0.3, tPause + 0.2, self.T1 + 0.2, self.SW1)
                if pa > 0.01:
                    g.add(ring_timer((0.0, 2.05), 1.0, ramp(t, tPause, self.T1 + 0.3), pa, RED))
                    g.add(txt("?", 110, (0.0, 2.05), INK, pa))
            return g

        self.layer(draw, 0.0, self.SW1)

    # ================= NEWCOMB'S BOOK and BENFORD'S COUNT =================
    def build_book(self):
        t0 = self.SW1
        tBook = w("newcomb", "book")
        tGrubby = w("newcomb", "grubby")
        tThumbs = w("newcomb", "thumbs")
        tBack = w("newcomb", "back")
        tNew = w("newcomb", "new")
        tPeople = w("newcomb", "People")
        t9 = w("newcomb", "9")
        tWhy = w("newcomb", "Why")
        tNote = w("benford", "note")
        tForgot = w("benford", "forgot")
        t57 = w("benford", "Fifty-seven")
        tFrank = w("benford", "Frank")
        tFluke = w("benford", "fluke")
        tOver = w("benford", "Over")
        tRivers = w("benford", "rivers")
        tStreet = w("benford", "street")
        tBase = w("benford", "baseball")
        tAbout = w("benford", "About")
        tReal = w("benford", "real")
        tClimb = PH["climb"]
        self.t_cols_to_board = (tClimb - 1.3, tClimb + 0.2)
        rows1 = [(1 + k / 100, math.log10(1 + k / 100)) for k in range(10)]
        rows9 = [(9 + k / 10, math.log10(9 + k / 10)) for k in range(10)]
        PX, PY, PW, PH_ = -3.75, 0.2, 5.3, 5.6      # the open page
        EX = 0.85                                  # fore-edge block
        tabs_y = [2.55 - 0.62 * k for k in range(9)]
        rng = np.random.default_rng(3)
        prints = [(rng.uniform(-0.12, 0.12), rng.uniform(-0.15, 0.15), rng.uniform(0, PI)) for _ in range(40)]
        page_prints = [(rng.uniform(0.6, 2.1), rng.uniform(-2.2, -0.9), rng.uniform(0, PI)) for _ in range(14)]
        book_out = tNote + 0.2

        def thumbprint(c, s, a, ang):
            ls = []
            for k in range(4):
                r = (0.06 + 0.045 * k) * s
                pts = [(c[0] + r * 0.75 * math.cos(x) * math.cos(ang) - r * math.sin(x) * math.sin(ang),
                        c[1] + r * 0.75 * math.cos(x) * math.sin(ang) + r * math.sin(x) * math.cos(ang)) for x in
                       np.linspace(0.3, TAU - 0.3, 18)]
                ls.append(polyline(pts))
            return sv(ls, "#5B5148", 1.6, a)

        def draw(t):
            g = VGroup()
            ba = gate(t, t0 - 0.1, t0 + 0.3, book_out, book_out + 0.8)
            if ba > 0.01:
                slide = ramp(t, book_out, book_out + 0.8)
                sx = -1.5 * slide
                op = ramp(t, tBook - 0.6, tBook + 0.6)
                # page
                show9 = ramp(t, tBack - 0.1, tBack + 0.4) * (1 - ramp(t, tPeople - 0.2, tPeople + 0.3))
                pc = (PX + sx, PY)
                g.add(vm(rrect(pc[0] + 0.08, pc[1] - 0.12, PW, PH_, 0.06), "#000000", 0.5 * ba))
                grime = ramp(t, tGrubby - 0.3, tThumbs + 0.4) * (1 - show9)
                g.add(vm(rrect(*pc, PW, PH_, 0.06), mix(PAPER, "#B9B0A4", 0.55 * grime), ba))
                # worn corner
                if grime > 0.01:
                    g.add(vm(poly([(pc[0] + PW / 2, pc[1] - PH_ / 2), (pc[0] + PW / 2 - 1.8, pc[1] - PH_ / 2),
                                   (pc[0] + PW / 2, pc[1] - PH_ / 2 + 2.2)]), "#7A6E62", 0.35 * grime * ba))
                    for k, (dx, dy, an) in enumerate(page_prints):
                        if ramp(t, tGrubby + 0.12 * k, tGrubby + 0.12 * k + 0.2) > 0:
                            g.add(thumbprint((pc[0] + dx, pc[1] + dy), 1.3, 0.7 * grime * ba, an))
                head = "LOGARITHMS" if True else ""
                g.add(txt(head, 26, (pc[0], pc[1] + PH_ / 2 - 0.42), PINK, ba * 0.8, MATH_FONT))
                rows = rows1 if show9 < 0.5 else rows9
                for k, (n, lg) in enumerate(rows):
                    y = pc[1] + PH_ / 2 - 1.05 - 0.4 * k
                    s1 = f"{n:.2f}" if show9 < 0.5 else f"{n:.1f}0"
                    g.add(txt(s1, 26, (pc[0] - 1.05, y), PINK, ba * abs(1 - 2 * show9) ** 0.5, MONO,
                              cfn=lead_dark(s1)))
                    g.add(txt(f"{lg:.4f}", 26, (pc[0] + 0.95, y), PINK, ba * abs(1 - 2 * show9) ** 0.5, MONO))
                g.add(sv(polyline([(pc[0] - 0.1, pc[1] + PH_ / 2 - 0.8), (pc[0] - 0.1, pc[1] - PH_ / 2 + 0.3)]), "#8E877E", 1.5, ba))
                tag = "page 1" if show9 < 0.5 else "page 90"
                g.add(txt(tag, 20, (pc[0], pc[1] - PH_ / 2 + 0.25), "#6E675F", ba * abs(1 - 2 * show9) ** 0.5))
                # fore-edge with thumb tabs
                ex = EX + sx
                g.add(vm(rrect(ex + 0.9 + 0.08, 0.3 - 0.12, 1.8, 5.4, 0.05), "#000000", 0.5 * ba))
                g.add(vm(rrect(ex + 0.9, 0.3, 1.8, 5.4, 0.05), "#CFC9BF", ba))
                g.add(sv([polyline([(ex + 0.05, y), (ex + 1.75, y)]) for y in np.linspace(-2.3, 2.9, 40)], "#A79F94", 1, ba * 0.7))
                tapc = np.zeros(9)
                bars_on = ramp(t, tPeople - 0.2, t9 + 0.3)
                for d in range(1, 10):
                    y = tabs_y[d - 1]
                    wear = BEN[d - 1] / BEN[0]
                    gr = grime * wear + (1 - grime) * 0.0
                    tc = mix("#F1EEE8", "#6A5F55", gr * 0.85)
                    jag = [(ex + 1.8, y - 0.22), (ex + 2.35, y - 0.22)]
                    nj = 6
                    for j in range(nj + 1):
                        yy = y - 0.22 + 0.44 * j / nj
                        jag.append((ex + 2.35 + (0.05 * math.sin(j * 2.3 + d) * gr), yy))
                    jag += [(ex + 2.35, y + 0.22), (ex + 1.8, y + 0.22)]
                    g.add(vm(poly(jag), tc, ba))
                    g.add(txt(str(d), 26, (ex + 2.1, y), RED if d == 1 else PINK, ba))
                    # how often each tab is opened: a bar running right from the tab
                    if bars_on > 0.01:
                        L = 3.05 * BEN[d - 1] / BEN[0] * c01(bars_on * 1.25 - 0.03 * d)
                        if L > 0.01:
                            g.add(vm(rrect(ex + 2.55 + L / 2, y, L, 0.3, 0.05), grey(d), ba))
                    if grime > 0.05 and d <= 4:
                        for k, (dx, dy, an) in enumerate(prints[: int(9 * wear)]):
                            g.add(thumbprint((ex + 2.08 + dx * 1.5, y + dy), 1.0, 0.55 * grime * ba, an))
                if bars_on > 0.01:
                    g.add(txt("look-ups", 22, (ex + 4.05, 3.15), DIM, ba * bars_on))
                # a sparkle on the clean back tab
                sp = bump(t, tNew - 0.3, 1.0)
                if sp > 0.01:
                    c9 = (ex + 2.1, tabs_y[8])
                    g.add(sv([polyline([(c9[0] - 0.35 * sp, c9[1]), (c9[0] + 0.35 * sp, c9[1])]),
                              polyline([(c9[0], c9[1] - 0.35 * sp), (c9[0], c9[1] + 0.35 * sp)])], WHITE, 3, sp * ba))
                # a thumb, tapping the early tabs
                ta = gate(t, tGrubby - 0.4, tGrubby, tNew - 0.4, tNew)
                if ta > 0.01:
                    seq = [1, 2, 1, 3, 1, 2, 1, 4, 1, 2, 1, 3]
                    k = int(max(0, t - tGrubby) / 0.32) % len(seq)
                    ph = (max(0, t - tGrubby) % 0.32) / 0.32
                    d = seq[k]
                    tc = (ex + 2.15 + 0.3 * (1 - bump(ph, 0, 1)), tabs_y[d - 1] - 0.1)
                    g.add(vm(discs([tc + np.array([0.06, -0.08])], 0.33), "#000000", 0.4 * ta))
                    th = vm(discs([tc], 0.33), "#BDB4A8", ta).stretch(0.7, 0)
                    g.add(th)
                # year + name
                g.add(txt("1881", 60, (-5.5 + sx, 3.35), INK, ba * ramp(t, w("newcomb", "1881") - 0.2, w("newcomb", "1881") + 0.3)))
                g.add(txt("Simon Newcomb, astronomer", 24, (-3.0 + sx, 3.38), DIM, ba * ramp(t, w("newcomb", "Simon") - 0.2, w("newcomb", "Simon") + 0.3), anchor=(-1, 0)))
                qa = gate(t, tWhy - 0.2, tWhy + 0.2, book_out - 0.3, book_out)
                if qa > 0.01:
                    g.add(txt("?", 80, (ex + 5.0, tabs_y[2] + 0.05), RED, qa))
            # BENFORD: a forgotten note, the years racing, his count
            na = gate(t, tNote - 0.4, tNote, tForgot + 0.2, tForgot + 1.3)
            if na > 0.01:
                fall = ramp(t, tForgot - 0.1, tForgot + 1.3)
                nc = (-0.6 - 0.8 * fall, 0.4 - 1.2 * fall)
                g.add(vm(rrect(nc[0] + 0.06, nc[1] - 0.1, 3.4, 2.0, 0.06), "#000000", 0.4 * na))
                g.add(vm(rrect(*nc, 3.4, 2.0, 0.06), mix(PAPER, "#555", fall), na).rotate(-0.08 - 0.3 * fall))
                g.add(txt("Note on the frequency", 22, (nc[0], nc[1] + 0.45), PINK, na * (1 - fall)))
                g.add(txt("of digits — 1881", 22, (nc[0], nc[1] + 0.05), PINK, na * (1 - fall)))
                g.add(txt("S. Newcomb", 20, (nc[0] + 0.6, nc[1] - 0.55), "#6E675F", na * (1 - fall)))
            ya = gate(t, t57 - 0.3, t57 + 0.1, tOver - 0.4, tOver + 0.1)
            if ya > 0.01:
                yr = int(lerp(1881, 1938, ramp(t, t57, t57 + 1.4)))
                g.add(txt(str(yr), 120, (0, 1.1), INK, ya))
                g.add(txt("Frank Benford, engineer", 30, (0, -0.2), DIM, ya * ramp(t, tFrank - 0.2, tFrank + 0.3)))
                g.add(txt("a fluke?", 34, (0, -0.9), RED, ya * ramp(t, tFluke - 0.3, tFluke + 0.2)))
                tl = ramp(t, t57, t57 + 1.4)
                yA = -2.05
                g.add(vm(rect(-5.0, yA - 0.04, 5.0, yA + 0.04), "#333333", ya))
                g.add(vm(rect(-5.0, yA - 0.04, lerp(-5.0, 5.0, tl), yA + 0.04), RED, ya))
                for k in range(0, 7):
                    yy = 1881 + 10 * k - 1 if k else 1881
                    x = lerp(-5.0, 5.0, (yy - 1881) / 57)
                    g.add(vm(rect(x - 0.015, yA - 0.14, x + 0.015, yA + 0.14), DIM, ya))
                g.add(txt("1881", 22, (-5.0, yA - 0.42), DIM, ya), txt("1938", 22, (5.0, yA - 0.42), DIM, ya))
                g.add(vm(rrect(-5.0, yA + 0.62, 0.9, 0.62, 0.04), mix(PAPER, "#555", 0.6), ya))
                g.add(soft(lambda e: discs([(lerp(-5.0, 5.0, tl), yA, 0)], 0.12 + e), RED, ya))
                g.add(vm(discs([(lerp(-5.0, 5.0, tl), yA, 0)], 0.12), WHITE, ya))
            # his count: columns at Benford's shares, filling as the counter races to 20,229
            ca = ramp(t, tOver - 0.3, tOver + 0.3)
            if ca > 0.01 and t < tClimb + 0.3:
                fill = ramp(t, tOver, tAbout + 0.2)
                mv = ramp(t, *self.t_cols_to_board)
                hs = [b * 10.0 * fill for b in BEN]
                g.add(self.board_morph(hs, mv, ca * (1 - ramp(t, tClimb - 0.1, tClimb + 0.3)), tops_a=ramp(t, tAbout - 0.2, tAbout + 0.4) * (1 - mv)))
                ra = ca * (1 - ramp(t, tReal + 0.3, tClimb - 0.6))
                g.add(txt(fmt(20229 * ramp(t, tOver, tRivers + 1.8)), 66, (0, 3.3), INK, ra))
                for k, (s, tt) in enumerate((("RIVERS", tRivers), ("STREET ADDRESSES", tStreet), ("BASEBALL STATS", tBase))):
                    g.add(txt(s, 22, (-4.4 + 4.4 * k, 2.55), DIM, ra * ramp(t, tt - 0.2, tt + 0.3)))
            return g

        self.layer(draw, self.SW1 - 0.1, PH["climb"] + 0.4)

    def board_morph(self, hs, mv, a, tops_a=0.0, cnt_labels=None):
        """The big centre columns (mv = 0) shrink into the climb's scoreboard at the right (mv = 1)."""
        cx = lerp(0.0, 5.0, mv)
        sp = lerp(1.1, 0.34, mv)
        cw = lerp(0.74, 0.25, mv)
        by = lerp(-2.2, -1.9, mv)
        scale = lerp(1.0, 0.55, mv)
        tops = [f"{100 * b:.0f}%" if i == 0 else "" for i, b in enumerate(BEN)]
        tops[0] = "≈30%"
        g = columns([h * scale for h in hs], a, cx=cx, by=by, sp=sp, cw=cw, tube=lerp(3.4, 2.6, mv), lab=1.0,
                    lab_size=lerp(30, 18, mv), glow1=lerp(1.0, 0.4, mv), tops=tops if tops_a > 0.01 else None,
                    top_a=[tops_a] + [0] * 8, top_size=30)
        return g

    # ================= CLIMB and TALLY =================
    def build_climb(self):
        t0 = PH["climb"]
        vals = [2 ** k for k in range(11)]
        words = ["1", "2", "4", "8", "16", "32", "64", "128", "256", "512", "1024"]
        tw_ = [t0 - 0.3] + [w("climb", wd) for wd in words[1:]]
        tWatch = w("climb", "Watch")
        tLonger = w("climb", "longer")
        tEvery = w("climb", "Every")
        tCall = w("climb", "Now")
        tRest = w("tally", "rest")
        tHund = w("tally", "hundred")
        tPct = w("tally", "Thirty")
        tN = w("tally", "nines")
        t45 = w("tally", "Forty-five")
        tRiver = w("tally", "river")
        tBut = w("tally", "But")
        pos = [(-5.8 + 0.86 * k, -2.0 + 0.5 * k) for k in range(11)]
        K2 = 0.33
        tEnd = self.SW2
        n0, n1 = 11, 1000
        tr0, tr1 = tRest - 0.1, tHund - 0.05

        def n_run(t):
            x = ramp(t, tr0, tr1)
            return int(lerp(n0, n1, x ** 1.6))

        def draw(t):
            g = VGroup()
            # the staircase of doublings
            sa = 1 - ramp(t, tRest - 0.1, tRest + 0.8)
            if sa > 0.01:
                # rail
                g.add(sv(dashes((pos[0][0] - 0.4, pos[0][1] - 0.45), (pos[10][0] + 0.6, pos[10][1] - 0.15), 0.1, 0.1),
                         "#3A3A3A", 2, sa))
                for k, v in enumerate(vals):
                    tk = tw_[k] - 0.12
                    x = ramp(t, tk, tk + 0.35)
                    if x <= 0:
                        continue
                    s = str(v) if v < 1000 else "1,024"
                    newdig = k in (0, 4, 7, 10)
                    hl = 0.0
                    if newdig and k > 0:
                        hl = max(bump(t, tk + 0.1, 0.9), gate(t, tWatch + 0.3 * (k // 3), tWatch + 0.3 * (k // 3) + 0.3, tEvery + 0.6, tEvery + 1.2))
                    if k == 10:
                        hl = max(hl, gate(t, tk, tk + 0.4, tEvery + 0.6, tEvery + 1.2))
                    if k == 0:
                        hl = gate(t, tWatch, tWatch + 0.3, tEvery + 0.6, tEvery + 1.2)
                    sc = (1.25 if k == 10 else 1.0) * (1 + 0.18 * bump(x, 0, 1))
                    py = pos[k][1] + 0.35 * (1 - x)
                    if k == 0:   # 'start at 1': the seed number is the hero until the doubling begins
                        fo = ramp(t, tw_[1] - 0.7, tw_[1] - 0.05)
                        sc *= lerp(2.6, 1.0, fo)
                        px0 = lerp(-2.6, pos[0][0], fo)
                        py = lerp(0.3, pos[0][1], fo)
                        g.add(chip(s, (px0, py), 40, x * sa, sc=sc, red_edge=max(hl, 1 - fo)))
                        continue
                    if hl > 0.01:
                        g.add(soft(lambda e: rrect(pos[k][0], py, (tw(s, 40, MONO) + 0.32) * sc + e, 0.72 * sc + e, 0.1 + e), RED, hl * sa))
                    g.add(chip(s, (pos[k][0], py), 40, x * sa, sc=sc, red_edge=hl))
                    if newdig and k > 0:
                        la = ramp(t, tLonger - 0.4 + 0.25 * (k // 3), tLonger - 0.1 + 0.25 * (k // 3)) * sa * (1 - ramp(t, tCall - 0.3, tCall))
                        g.add(txt(f"{len(s.replace(',', ''))} digits", 20, (pos[k][0], py + 0.48), RED, la))
                    # a tally dot flies to the board
                    fl = ramp(t, tk + 0.15, tk + 0.75)
                    if 0 < fl < 1:
                        d = int(s[0])
                        bx = 5.0 + 0.34 * (d - 5)
                        p = (lerp(pos[k][0], bx, ease(fl)), lerp(py, -1.9 + 0.5 * (POWC[k][d - 1] + 1), ease(fl)) + 0.8 * math.sin(PI * fl))
                        g.add(vm(discs([p + (0,)], 0.07), grey(d), sa))
                # the doubling engine
                ea_ = sa * gate(t, t0 - 0.2, t0 + 0.5, tCall - 0.4, tCall)
                if ea_ > 0.01:
                    kick = max([bump(t, tw_[k] - 0.05, 0.45) for k in range(1, 11)] + [0])
                    g.add(txt("× 2", 120, (-5.0, 2.75), RED, ea_ * (0.85 + 0.15 * kick), scale=1 + 0.12 * kick))
                    g.add(txt("keep doubling", 26, (-5.0, 1.8), DIM, ea_))
                # 'you call it'
                qa = gate(t, tCall - 0.2, tCall + 0.3, tRest - 0.3, tRest + 0.2)
                if qa > 0.01:
                    g.add(ring_timer((5.0, 1.75), 0.62, ramp(t, tCall, tRest), qa, RED))
                    g.add(txt("?", 56, (5.0, 1.75), INK, qa))
                    g.add(txt("after 1,000 doublings", 22, (5.0, 2.7), DIM, qa))
            # the board: small at right during the climb, centre-stage for the tally
            big = ramp(t, tRest - 0.1, tRest + 0.9)
            n = 0
            for k in range(11):
                if t >= tw_[k] + 0.75:
                    n = k + 1
            if t >= tr0:
                n = max(n, n_run(t))
            cnt = POWC[n]
            K = lerp(K2 * 0.55 / 0.55, 4.0 / 301, big)
            mv = 1 - big
            cx, sp, cw = lerp(0.0, 5.0, mv), lerp(1.1, 0.34, mv), lerp(0.74, 0.25, mv)
            by = lerp(-2.2, -1.9, mv)
            hs = [c * (K if big > 0 else 0.55 * K2) for c in cnt]
            hs = [c * lerp(0.5, 4.0 / 301, big) for c in cnt]
            ea = (1 - ramp(t, tEnd - 0.4, tEnd)) * ramp(t, t0 - 0.1, t0 + 0.3)
            done = ramp(t, tHund - 0.1, tHund + 0.3)
            tops = [str(c) for c in cnt] if big > 0.5 else None
            top_a = [done] + [ramp(t, tHund + 0.3 + 0.08 * i, tHund + 0.6 + 0.08 * i) * 0.85 for i in range(8)]
            top_a[8] = max(top_a[8], ramp(t, t45 - 0.2, t45 + 0.2))
            hl9 = gate(t, tN - 0.2, tN + 0.2, tRiver - 0.3, tRiver)
            g.add(columns(hs, ea, cx=cx, by=by, sp=sp, cw=cw, tube=lerp(2.6, 4.3, big), lab_size=lerp(20, 30, big),
                          glow1=lerp(0.4, 1.2, done), tops=tops, top_a=top_a, top_size=26, hl=(8, hl9),
                          ghost=[c * 4.0 / 301 for c in HC[1000]], ghost_a=gate(t, tRiver - 0.3, tRiver + 0.3, tEnd - 0.6, tEnd - 0.2) if big > 0.5 else 0))
            if big < 0.5 and t > t0 - 0.2:
                g.add(txt("score", 24, (5.0, 0.95), DIM, (1 - 2 * big) * ramp(t, t0 - 0.2, t0 + 0.5) * (1 - gate(t, tCall - 0.2, tCall + 0.3, tRest - 0.3, tRest + 0.2))))
            # the doubling engine readout
            ra = gate(t, tRest - 0.1, tRest + 0.4, tPct - 0.75, tPct - 0.3)
            if ra > 0.01:
                g.add(txt(f"2^{n - 1}", 44, (-1.4, 3.3), INK, ra, MONO, anchor=(1, 0)))
                lg = (n - 1) * L2
                mant = 10 ** (lg % 1)
                dg = int(lg) + 1
                s = f"= {mant * 1000:.0f}…  ({dg} digits)"
                g.add(txt(s, 34, (-1.1, 3.3), INK, ra, MONO, cfn=lead_red(s), anchor=(-1, 0)))
            pa = ramp(t, tPct - 0.2, tPct + 0.3) * ea
            if pa > 0.01:
                g.add(txt("30.1%", 64, (0, 3.3), RED, pa))
            ba = gate(t, tRiver - 0.3, tRiver + 0.3, tEnd - 0.6, tEnd - 0.2)
            if ba > 0.01:
                g.add(txt("dashed: the real-world numbers from the start", 22, (0, 2.55), DIM, ba * ramp(t, tBut - 0.2, tBut + 0.3)))
            return g

        self.layer(draw, t0 - 0.1, self.SW2)

    # ================= TOWN, ADDING, RULER, WHEEL, PAYOFF =================
    def build_town(self):
        t0 = self.SW2
        tGrow = w("town", "growing")
        tDouble = w("town", "double")
        tSeven = w("town", "seven", 1)
        tLater = w("town", "Later")
        tNine = w("town", "nine")
        tNinth = w("town", "ninth")
        tOneY = w("town", "year", 2)
        tSevenW = w("town", "Seven")
        tOneW = w("town", "One", 1)
        tAddS = PH["adding"]
        tHundred = w("adding", "hundred")
        tTen1 = w("adding", "ten", 1)
        tTen2 = w("adding", "ten", 3)
        tFair = w("adding", "fair", 1)
        tAddFair = w("adding", "Adding")
        tAgain = w("adding", "again")
        tRuler = PH["ruler"]
        tNormal = w("ruler", "normal")
        tMult = w("ruler", "multiplies")
        tSteady = w("ruler", "Steady")
        tLinger = w("ruler", "linger")
        tThirty = w("ruler", "thirty")
        tSliver = w("ruler", "sliver")
        tRepeats = w("wheel", "repeats")
        tTop = w("wheel", "top")
        tBend = w("wheel", "bend")
        tAny = w("wheel", "Any")
        tSlice = w("wheel", "slice")
        tLog = w("wheel", "logarithmic")
        tLaw = w("wheel", "law")
        tPay = PH["payoff"]
        tMultP = w("payoff", "multiplying")
        tHit = w("payoff", "slice")
        self.t_payhit = tHit
        TOT = math.log(10) / math.log(1.1)       # 24.16 years from 1,000 to 10,000

        def years(t):
            y = lerp(0, math.log(2) / math.log(1.1), ramp(t, tDouble - 0.2, tSeven))
            y = lerp(y, math.log(9) / math.log(1.1), ramp(t, tLater, tNine + 0.2))
            y = lerp(y, TOT, ramp(t, tNinth - 0.3, tOneY))
            return y

        SY1, SY2 = -0.35, -2.0                   # the two strips
        XL, XR = -6.0, 6.0

        def strip(y, bounds, a, prog, labels=True, hl=None, shift=0.0, h=0.5, lab_size=24):
            """bounds: list of (u0, u1, digit) in 0..1 of the strip; drawn up to prog (0..1); shift scrolls left."""
            g = VGroup()
            if a <= 0.01:
                return g
            g.add(vm(rect(XL + 0.06, y - h / 2 - 0.09, XR + 0.06, y + h / 2 - 0.09), "#000000", 0.4 * a))
            g.add(vm(rect(XL, y - h / 2, XR, y + h / 2), "#141414", a))
            for u0, u1, d in bounds:
                u0s, u1s = u0 - shift, u1 - shift
                hi_ = min(u1s, prog - shift)
                lo = max(u0s, 0)
                hi_ = min(hi_, 1)
                if hi_ <= lo:
                    continue
                x0, x1 = lerp(XL, XR, lo), lerp(XL, XR, hi_)
                gl = (hl or {}).get((d, round(u0, 3)), 0)
                if gl > 0.01:
                    g.add(soft(lambda e: rect(x0 - e, y - h / 2 - e, x1 + e, y + h / 2 + e), RED if d == 1 else INK, gl * a))
                g.add(vm(rect(x0 + 0.015, y - h / 2, x1 - 0.015, y + h / 2), grey(d), a))
                if labels and x1 - x0 > 0.22:
                    g.add(txt(str(d), lab_size, ((x0 + x1) / 2, y), BG if d != 1 else WHITE, a))
            return g

        mult = [(math.log10(d) * 1.0, math.log10(d + 1), d) for d in range(1, 10)]
        mult2 = [(1 + u0, 1 + u1, d) for u0, u1, d in mult]
        addb = [((d - 1) / 9, d / 9, d) for d in range(1, 10)]
        rng = np.random.default_rng(8)
        hp = []
        order = sorted([(c, r) for r in range(3) for c in range(10)], key=lambda q: (abs(q[0] - 4.5) + 1.5 * q[1], q[1]))
        for c, r in order:
            hp.append((-6.1 + 0.6 * c + 0.28 * (r % 2), 1.2 + 0.78 * r + rng.uniform(-0.04, 0.04), 1.3 + 0.3 * rng.uniform()))
        hp.sort(key=lambda q: -q[1])

        def draw(t):
            g = VGroup()
            ta = gate(t, t0 - 0.1, t0 + 0.3, tRuler - 0.3, tRuler + 0.4)
            yrs = years(t)
            pop = 1000 * 1.1 ** yrs
            # the town
            if ta > 0.01:
                nh = 5 + (pop - 1000) / 360
                for k, (hx, hy, hs_) in enumerate(hp):
                    rank = sorted(range(len(hp)), key=lambda q: abs(hp[q][0] + 3.25) / 0.6 + 1.5 * (hp[q][1] - 1.2) / 0.78).index(k)
                    s = c01(nh - rank)
                    if s <= 0.01:
                        continue
                    ps = house(hx, hy, 1.05 * hs_ * ease(s))
                    win = [rect(hx - 0.05 * hs_, hy + 0.05 * hs_, hx + 0.05 * hs_, hy + 0.15 * hs_)]
                    col = mix(LG, "#8A8A8A", (hy - 1.2) / 1.8)
                    g.add(vm([p + np.array([0.04, -0.06, 0]) for p in ps], "#000000", 0.5 * ta), vm(ps, col, ta),
                          vm(win, "#202020", ta * s))
                g.add(txt(fmt(pop), 110, (3.3, 2.5), RED if lead(pop) == 1 else INK, ta, cfn=lead_red(fmt(pop))))
                g.add(txt("people", 26, (3.3, 1.75), DIM, ta))
                g.add(txt(f"year {yrs:4.1f}", 34, (3.3, 1.15), INK, ta, MONO))
                g.add(txt("+10% every year", 24, (-3.6, 3.45), DIM, ta * ramp(t, tGrow - 0.2, tGrow + 0.3)))
            # strip 1: the multiplying town's years, coloured by first digit
            s1a = gate(t, t0, t0 + 0.5, tBend - 0.05, tBend + 0.05)
            shift = 0.5 * ramp(t, tAgain - 0.2, tAgain + 1.4) * (1 - ramp(t, tRuler - 0.3, tRuler + 0.6))
            prog = yrs / TOT + 1.0 * ramp(t, tAgain - 0.2, tAgain + 1.4) * (1 - ramp(t, tRuler - 0.3, tRuler + 0.6))
            ruler_m = ramp(t, tRuler + 0.35, tRuler + 1.1)   # strip -> ruler: moves up, gets ticks
            if t < tBend - 0.05:
                y1 = lerp(SY1, 0.4, ruler_m)
                hl = {(1, 0.0): max(gate(t, tSevenW - 0.2, tSevenW + 0.2, tAddS + 1.0, tAddS + 1.6),
                                    gate(t, tThirty - 0.2, tThirty + 0.2, tRepeats - 0.5, tRepeats)),
                      (9, round(math.log10(9), 3)): max(gate(t, tOneW - 0.2, tOneW + 0.2, tAddS + 1.0, tAddS + 1.6),
                                                        gate(t, tSliver - 0.2, tSliver + 0.2, tRepeats - 0.5, tRepeats))}
                if s1a > 0.01:
                    g.add(strip(y1, mult + mult2, s1a, prog if ruler_m < 1 else 1.0, hl=hl, shift=shift))
                    la = s1a * (1 - ramp(t, tRuler - 0.3, tRuler + 0.2))
                    g.add(txt("× 1.1 per year", 24, (XL, SY1 + 0.55), INK, la * ramp(t, tGrow, tGrow + 0.5), anchor=(-1, 0)))
                    # durations
                    for (txt_, u, tt, col) in (("≈ 7 years", math.log10(1.5), tSeven, RED), ("≈ 1 year", math.log10(9.5), tOneY, INK)):
                        a_ = la * ramp(t, tt - 0.1, tt + 0.3) * (1 - ramp(t, tAgain - 0.3, tAgain))
                        g.add(txt(txt_, 24, (lerp(XL, XR, u), SY1 - 0.55), col, a_))
            # strip 2: the adding town
            s2a = gate(t, tAddS - 0.2, tAddS + 0.4, tSteady - 0.3, tSteady + 0.4)
            if s2a > 0.01:
                prog2 = ramp(t, tHundred - 0.3, tTen2 + 0.6)
                nm = ramp(t, tRuler + 0.35, tRuler + 1.1)
                g.add(strip(SY2, addb, s2a, prog2 if nm < 1 else 1.0, h=0.5))
                g.add(txt("+ 100 per year", 24, (XL, SY2 + 0.55), INK, s2a * (1 - ramp(t, tRuler - 0.3, tRuler + 0.2)), anchor=(-1, 0)))
                for k, tt in ((0, tTen1), (8, tTen2)):
                    g.add(txt("10 years", 22, (lerp(XL, XR, (k + 0.5) / 9), SY2 - 0.55), INK, s2a * ramp(t, tt - 0.1, tt + 0.3) * (1 - ramp(t, tRuler - 0.3, tRuler + 0.2))))
                fa = gate(t, tFair - 0.3, tFair + 0.1, tAgain - 0.5, tAgain)
                if fa > 0.01:
                    g.add(txt("fair", 26, (XR, SY2 + 0.55), INK, fa, anchor=(1, 0)))
                    g.add(txt("lopsided", 26, (XR, SY1 + 0.55), RED, ramp(t, tAddFair + 0.6, tAddFair + 1.0) * fa, anchor=(1, 0)))
                # normal ruler ticks + a walker hopping +1
                if nm > 0.01:
                    ticks, labs = [], []
                    for k in range(1, 11):
                        x = lerp(XL, XR, (k - 1) / 9)
                        ticks.append(polyline([(x, SY2 + 0.25), (x, SY2 + 0.42)]))
                        g.add(txt(str(k), 22, (x, SY2 + 0.62), DIM, s2a * nm))
                    g.add(sv(ticks, DIM, 2, s2a * nm))
                    g.add(txt("adds 1 each step", 22, (XL, SY2 - 0.55), DIM, s2a * nm, anchor=(-1, 0)))
                    hop = (t - tNormal) / 0.45
                    if 0 < hop < 9:
                        k = int(hop)
                        f = hop - k
                        x = lerp(lerp(XL, XR, k / 9), lerp(XL, XR, (k + 1) / 9), ease(f))
                        g.add(vm(discs([(x, SY2 + 0.95 + 0.4 * math.sin(PI * f), 0)], 0.1), INK, s2a * nm))
            # the ruler: ticks, a ×2 hopper, a steady walker, braces; then repeat, curl into the wheel
            if ruler_m > 0.01 and t < tBend + 0.1:
                y1 = 0.4
                ticks = []
                for k in range(1, 11):
                    x = lerp(XL, XR, math.log10(k))
                    ticks.append(polyline([(x, y1 + 0.25), (x, y1 + 0.42)]))
                    g.add(txt(str(k), 24, (x, y1 + 0.66), RED if k in (1, 2) and gate(t, tThirty - 0.2, tThirty + 0.2, tRepeats - 0.5, tRepeats) > 0.5 else INK, ruler_m))
                g.add(sv(ticks, INK, 2, ruler_m))
                g.add(txt("multiplies each step", 22, (XL, y1 - 0.55), DIM, ruler_m * ramp(t, tMult - 0.2, tMult + 0.3) * (1 - ramp(t, tSteady - 0.2, tSteady + 0.2)), anchor=(-1, 0)))
                # x2 hops: 1 -> 2 -> 4 -> 8 (equal spacing)
                hop = (t - tMult) / 0.6
                if 0 < hop < 3.6:
                    k = min(int(hop), 2)
                    f = c01(hop - k)
                    x0_, x1_ = lerp(XL, XR, k * L2), lerp(XL, XR, (k + 1) * L2)
                    x = lerp(x0_, x1_, ease(f))
                    g.add(vm(discs([(x, y1 + 1.15 + 0.45 * math.sin(PI * f), 0)], 0.1), RED, ruler_m))
                    for j in range(k + 1):
                        xa, xb = lerp(XL, XR, j * L2), lerp(XL, XR, (j + 1) * L2)
                        arc = [((xa + xb) / 2 + (xb - xa) / 2 * math.cos(s), y1 + 0.95 + 0.42 * math.sin(s)) for s in np.linspace(PI, 0, 20)]
                        g.add(sv(polyline(arc), RED, 2.5, ruler_m * (0.9 if j < k or f > 0.5 else 0.3)))
                        g.add(txt("×2", 22, ((xa + xb) / 2, y1 + 1.6), RED, ruler_m * (1 if j < k or f > 0.5 else 0)))
                # the steady walker with a time trail: lingering = long stretch
                wa = gate(t, tSteady - 0.2, tSteady + 0.3, tRepeats - 0.4, tRepeats)
                if wa > 0.01:
                    ph = ((t - tSteady) / 4.2) % 1.0
                    x = lerp(XL, XR, ph)
                    g.add(soft(lambda e: discs([(x, y1, 0)], 0.16 + e), RED if ph < L2 else INK, wa))
                    g.add(vm(discs([(x, y1, 0)], 0.16), WHITE, wa))
                    g.add(txt("steady growth", 22, (x, y1 - 0.55), INK, wa * (1 - ramp(t, tLinger, tLinger + 0.3))))
                    T = max(t - tSteady, 1e-3) / 4.2
                    laps, part = int(T), T - int(T)
                    edges = [math.log10(d) for d in range(1, 11)]
                    hb, bars = 1.3, []
                    for d in range(1, 10):
                        acc = laps * BEN[d - 1] + c01((part - edges[d - 1]) / BEN[d - 1]) * BEN[d - 1]
                        hgt = 5.2 * acc / max(T, 0.25)
                        xm = lerp(XL, XR, (edges[d - 1] + edges[d]) / 2)
                        bw = min(0.5, 12 * BEN[d - 1] * 0.6)
                        if hgt > 0.01:
                            g.add(vm(rect(xm - bw / 2 + 0.05, hb - 0.03, xm + bw / 2 + 0.05, hb + hgt - 0.05), "#000000", 0.4 * wa))
                            g.add(vm(rect(xm - bw / 2, hb, xm + bw / 2, hb + hgt), grey(d), wa))
                    g.add(vm(rect(XL, hb - 0.02, XR, hb), "#3A3A3A", wa))
                    g.add(txt("time spent on each digit", 22, (XL, hb + 2.05), DIM, wa, anchor=(-1, 0)))
                # braces
                for (u0, u1, s, tt, col) in ((0, L2, "30.1%", tThirty, RED), (math.log10(9), 1.0, "4.6%", tSliver, INK)):
                    ba = gate(t, tt - 0.2, tt + 0.3, tBend - 0.5, tBend)
                    if ba > 0.01:
                        xa, xb = lerp(XL, XR, u0), lerp(XL, XR, u1)
                        yb = y1 - 0.42
                        g.add(sv(polyline([(xa, yb + 0.1), (xa, yb), (xb, yb), (xb, yb + 0.1)]), col, 3, ba))
                        g.add(txt(s, 40 if col == RED else 30, ((xa + xb) / 2, yb - 0.42), col, ba))
                        if col == RED:
                            g.add(txt("of the way to 10", 22, ((xa + xb) / 2, yb - 0.92), DIM, ba))
                # the repeat: a second ruler, 10..100, slides on top of the first
                rp = ramp(t, tRepeats - 0.3, tTop + 0.3)
                if rp > 0.01:
                    ra = rp * (1 - ramp(t, tBend - 0.4, tBend))
                    dx = lerp(12.5, 0.0, ease(c01(rp * 1.1)))
                    settle = ramp(t, tTop - 0.3, tTop + 0.5)
                    yy = lerp(y1 + 1.35, y1, settle)
                    g.add(vm(rect(XL + dx, yy - 0.15, XR + dx, yy + 0.15), "#1E1E1E", ra * (1 - settle)))
                    for d in range(1, 10):
                        x0_, x1_ = lerp(XL, XR, math.log10(d)) + dx, lerp(XL, XR, math.log10(d + 1)) + dx
                        g.add(vm(rect(x0_ + 0.01, yy - 0.15, x1_ - 0.01, yy + 0.15), grey(d), ra * 0.9 * (1 - 0.85 * settle)))
                    for k in range(1, 11):
                        x = lerp(XL, XR, math.log10(k)) + dx
                        if -7.0 < x < 7.0:
                            lab_ = txt(str(10 * k), 22, (x, yy + lerp(0.42, 1.0, settle)), INK if k != 1 and k != 2 else RED, ra)
                            lab_.qa_ok = True
                            g.add(lab_)
            # the curl into the wheel and the wheel itself
            m = ramp(t, tBend - 0.05, tBend + 2.0)
            wa = gate(t, tBend - 0.1, tBend + 0.05, self.T3 + 0.3, self.SW3)
            if wa > 0.01 and m < 0.999:
                y1 = 0.4
                for d in range(1, 10):
                    g.add(vm(curl_band(math.log10(d) + 0.0015, math.log10(d + 1) - 0.0015, m, y1, 0.5), grey(d), wa))
                    p = curl_pt((math.log10(d) + math.log10(d + 1)) / 2, m, y1)
                    g.add(txt(str(d), 24, p, BG if d != 1 else WHITE, wa))
            if m >= 0.999 and wa > 0.01:
                tPop = ramp(t, tHit - 0.1, tHit + 0.35)
                g.add(wheel((0, 0.25), 2.5, 0.655, wa, pop1=tPop, glow1=0.35 + 0.9 * tPop,
                            pct=ramp(t, tLaw - 0.3, tLaw + 0.4)))
                # numbers find their slice
                nums = [("37", 37), ("512", 512), ("1,024", 1024), ("6.02", 6.02), ("8,000,000", 8e6), ("250", 250), ("19", 19)]
                for k, (s, v) in enumerate(nums):
                    ts = tAny + 0.45 * k
                    x = ramp(t, ts, ts + 1.0)
                    if x <= 0:
                        continue
                    u = math.log10(v) % 1
                    tgt = wheel_pt((0, 0.25), 2.5, u)
                    src = np.array([(-6.2 if k % 2 == 0 else 6.2), 2.8 - 0.75 * k, 0])
                    p = src + (tgt - src) * ease(x)
                    ca = 1 - ramp(t, ts + 0.85, ts + 1.2)
                    g.add(chip(s, p, 20, ca * wa, sc=lerp(1.0, 0.6, x)))
                    if x >= 0.95:
                        dot_a = wa * (1 - ramp(t, tPay - 0.4, tPay))
                        g.add(vm(discs([tgt], 0.09), WHITE, dot_a), sv(arc_line(tgt, 0.09 + 0.3 * c01((t - ts - 1.0) / 0.5), 0, TAU, 24), WHITE, 2, dot_a * (1 - c01((t - ts - 1.0) / 0.5))))
                landed = [(s, v) for k, (s, v) in enumerate(nums) if t >= tAny + 0.45 * k + 1.0]
                ca_ = wa * (1 - ramp(t, tPay - 0.6, tPay - 0.2))
                if landed and ca_ > 0.01:
                    s, v = landed[-1]
                    g.add(txt(s, 44, (0, 0.55), INK, ca_, MONO, cfn=lead_red(s)))
                    g.add(txt(f"lands in slice {s[0]}", 24, (0, -0.15), RED if s[0] == "1" else DIM, ca_))
                g.add(txt("LOGARITHMIC SCALE", 24, (-4.9, 3.3), DIM, wa * gate(t, tLog - 0.3, tLog + 0.3, tPay - 0.4, tPay)))
                # the walker circles: growth goes round and round
                ca2 = ramp(t, tMultP - 0.6, tMultP)
                if ca2 > 0.01:
                    ph = (t - tMultP + 0.6) / 4.2
                    trail = [wheel_pt((0, 0.25), 2.5, (ph - k * 0.006) % 1, 0.0) for k in range(40)]
                    g.add(sv(polyline(trail), WHITE, 6, 0.5 * ca2 * wa))
                    p = wheel_pt((0, 0.25), 2.5, ph % 1)
                    g.add(vm(discs([p], 0.17), WHITE, ca2 * wa))
                    g.add(txt("×10 per lap", 22, (0, -0.4), DIM, ca2 * wa))
                ra = ramp(t, tPay - 0.3, tPay + 0.3) * wa
                if ra > 0.01:
                    g.add(txt("30.1%", 70, (0, 0.5), RED, ra))
            return g

        self.layer(draw, self.SW2 - 0.1, self.SW3)
        # the formula card: the slice sizes, after the wheel is understood
        card = VGroup(mt('share of first digit <span foreground="%s">d</span>' % RED, 28, DIM),
                      mt('log<sub>10</sub>(1 + 1/<span foreground="%s">d</span>)' % RED, 46, INK)).arrange(DOWN, buff=0.22)
        card.move_to((4.95, -1.65, 0))
        self.hud(card, tLaw - 0.2, tPay - 0.5)

    # ================= TURN: piles that don't obey =================
    def build_turn(self):
        t0 = self.SW3
        tNot = w("turn", "Not")
        tMeasure = w("turn", "Measure")
        tNearly = w("turn", "Nearly")
        tRaffle = w("turn", "raffle")
        tEvery = w("turn", "Every")
        tHeights = w("turn", "Heights")
        tCeil = w("turn", "ceiling")
        tNeeds = w("turn", "needs")
        tTens = w("turn", "tens")
        tThous = w("turn", "thousands")
        tMill = w("turn", "millions")
        tEnd = PH["units"] + 0.2
        self.t_not = tNot
        hts = [163, 178, 152, 189, 171, 145, 182, 158]
        tickets = [7, 412, 88, 903, 251, 36, 674, 519, 145, 760, 3, 328]
        DX = 1.0                                  # one decade on the log strip

        def draw(t):
            g = VGroup()
            a = gate(t, t0, t0 + 0.4, tEnd - 0.8, tEnd)
            if a <= 0.01:
                return g
            # 'every pile obeys... right?': a wheel echo, then the turn
            qa = gate(t, t0, t0 + 0.3, tMeasure - 0.5, tMeasure)
            if qa > 0.01:
                g.add(wheel((0, 0.25), 2.0, 0.5, a * qa, glow1=0.3, labels=1, lab_size=22))
                na = ramp(t, tNot - 0.1, tNot + 0.2)
                g.add(txt("?", 120, (0, 0.25), INK, a * qa * (1 - na)))
                g.add(txt("not quite", 54, (0, 0.25), RED, a * qa * na))
            up = ramp(t, tHeights - 0.4, tHeights + 0.5)
            # heights
            ha = ramp(t, tMeasure - 0.3, tMeasure + 0.3) * a
            if ha > 0.01:
                oy = 0.5 * up
                ps, lab = [], []
                for k, h in enumerate(hts):
                    x = -6.1 + 0.62 * k
                    hh = h / 100 * 1.25
                    s = ramp(t, tMeasure + 0.1 * k, tMeasure + 0.1 * k + 0.4)
                    ps += person(x, 0.1 + oy, hh * s)
                    g.add(txt(str(h), 20, (x, 0.1 + oy + hh * s + 0.2), INK, ha * s, MONO, cfn=lead_red(str(h))))
                g.add(vm(ps, LG, ha))
                g.add(txt("heights (cm)", 24, (-3.95, -0.35 + oy), DIM, ha))
                # mini chart under the people
                mh = [1.0 * ramp(t, tNearly - 0.2, tNearly + 0.6)] + [0] * 8
                g.add(columns(mh, ha * (1 - up), cx=-3.95, by=-2.3, sp=0.42, cw=0.3, tube=1.1, lab_size=18, glow1=0.6,
                              tops=["~100%"] + [""] * 8, top_a=[ramp(t, tNearly, tNearly + 0.4)] + [0] * 8, top_size=20))
            # raffle tickets
            ra = ramp(t, tRaffle - 0.3, tRaffle + 0.3) * a
            if ra > 0.01:
                oy = 0.5 * up
                for k, v in enumerate(tickets):
                    x, y = 1.6 + 1.25 * (k % 4), 1.95 - 0.68 * (k // 4) + oy
                    s = ramp(t, tRaffle + 0.06 * k, tRaffle + 0.06 * k + 0.3)
                    g.add(chip(f"№ {v}", (x, y), 22, ra * s))
                g.add(txt("raffle tickets 1–999", 24, (3.45, -0.35 + oy), DIM, ra))
                mh = [1.0 / 3.0 * ramp(t, tEvery - 0.2, tEvery + 0.6)] * 9
                g.add(columns(mh, ra * (1 - up), cx=3.45, by=-2.3, sp=0.42, cw=0.3, tube=1.1, lab_size=18, glow1=0.4,
                              tops=["11.1%"] + [""] * 8, top_a=[ramp(t, tEvery, tEvery + 0.4)] + [0] * 8, top_size=20))
            # the log strip of sizes: narrow band, ceiling, and the wide range Benford needs
            if up > 0.01:
                y = -1.95
                XL = -6.0
                sa = up * a
                g.add(vm(rect(XL, y - 0.08, XL + 12.0, y + 0.08), "#2A2A2A", sa))
                labs = ["1", "10", "100", "1,000", "10K", "100K", "1M", "10M", "100M"]
                ticks = []
                for k, s in enumerate(labs):
                    x = XL + 1.5 * k
                    ticks.append(polyline([(x, y - 0.18), (x, y + 0.18)]))
                    g.add(txt(s, 20, (x, y - 0.45), DIM, sa))
                g.add(sv(ticks, DIM, 2, sa))
                # heights: 140-200 cm
                x0, x1 = XL + 1.5 * math.log10(140), XL + 1.5 * math.log10(200)
                g.add(vm(rrect((x0 + x1) / 2, y + 0.95, x1 - x0, 0.3, 0.05), LG, sa))
                g.add(txt("heights", 22, (x1 + 0.15, y + 0.95), INK, sa, anchor=(-1, 0)))
                # raffle: up to a ceiling at 999
                cx1 = XL + 1.5 * math.log10(999)
                rr = ramp(t, tCeil - 0.6, tCeil + 0.2)
                if rr > 0.01:
                    g.add(vm(rrect((XL + cx1) / 2, y + 0.42 - 0.0, cx1 - XL, 0.3, 0.05), "#7A7A7A", sa * rr).shift(UP * 0.0))
                    g.add(vm(rect(cx1, y - 0.25, cx1 + 0.07, y + 1.5), RED, sa * rr))
                    g.add(txt("raffle", 22, (XL + 0.15, y + 0.42), BG, sa * rr, anchor=(-1, 0)))
                    g.add(txt("ceiling", 22, (cx1 + 0.12, y + 1.35), RED, sa * rr, anchor=(-1, 0)))
                # Benford's wide range sweeping across the decades
                wr = ramp(t, tTens - 0.2, tMill + 0.4)
                if wr > 0.01:
                    xa = XL + 1.5
                    xb = lerp(xa, XL + 1.5 * 7, wr)
                    g.add(soft(lambda e: rrect((xa + xb) / 2, y + 0.0, xb - xa + e, 0.34 + e, 0.1), RED, sa))
                    g.add(vm(rrect((xa + xb) / 2, y, xb - xa, 0.34, 0.1), RED, sa))
                    for word, k in ((tTens, 1), (tThous, 3), (tMill, 6)):
                        b = bump(t, word - 0.1, 0.6)
                        if b > 0.01:
                            g.add(sv(arc_line((XL + 1.5 * k, y), 0.3 + 0.2 * b, 0, TAU, 30), WHITE, 3, sa * b))
                    g.add(txt("many sizes", 26, (XL + 1.5 * 4, y + 0.7), RED, sa * ramp(t, tNeeds, tNeeds + 0.4)))
            return g

        self.layer(draw, self.SW3 - 0.1, tEnd)

    # ================= UNITS, SPIN, NATURE: the crowd on the wheel =================
    def build_spin(self):
        t0 = PH["units"] - 0.6
        tChange = w("units", "Change")
        tDollars = w("units", "dollars")
        tConvert = w("units", "Convert")
        tYen = w("units", "yen")
        tPause = w("units", "Pause")
        tThree = w("units", "Three")
        tNotOne = w("units", "Not")
        tS = PH["spin"]
        tTurn = w("spin", "turn")
        tCrowd = w("spin", "crowd", 1)
        tBunched = w("spin", "bunched")
        tSwing = w("spin", "swing")
        tChangeS = w("spin", "change")
        tWhich = w("spin", "which")
        tOnly = w("spin", "Only")
        tMeans = w("spin", "means")
        tUnitsAny = w("spin", "units")
        tN = PH["nature"]
        tRiver = w("nature", "river")
        tMiles = w("nature", "miles")
        tOnlyP = w("nature", "only")
        tFib = w("nature", "Fibonacci")
        tSun = w("nature", "sunflower's")
        tThreeN = w("nature", "Three")
        tSame = w("nature", "Same")
        tEnd = self.SW4
        R, TH = 2.35, 0.62
        rows = [2 ** k for k in range(11)]
        bunch_u = np.random.default_rng(4).uniform(0.03, 0.27, 400)
        bunch_rj = np.random.default_rng(5).uniform(-1, 1, 400)
        sun_n = 420

        def rot(t):
            r = YEN * ramp(t, tCrowd - 0.4, tCrowd + 1.6)
            # the even crowd keeps spinning to show the count never moves
            r += 0.55 * math.sin(max(0, t - tWhich) * 0.9) * ramp(t, tWhich, tWhich + 0.8) * (1 - ramp(t, tMeans - 0.4, tMeans + 0.4))
            r += MILE * (ramp(t, tMiles - 0.3, tMiles + 0.5) - ramp(t, tOnlyP - 0.3, tOnlyP + 0.5))
            return r

        def wheel_c(t):
            side = ramp(t, tBunched - 0.5, tBunched + 0.6) * (1 - ramp(t, tMeans - 0.6, tMeans + 0.4))
            nat = ramp(t, tN - 0.6, tN + 0.4)
            x = lerp(-2.7, 0.0, ramp(t, tTurn - 1.2, tTurn - 0.2))
            x = lerp(x, 3.4, side)
            x = lerp(x, 2.7, nat)
            return (x, 0.2)

        def draw(t):
            g = VGroup()
            a = gate(t, t0, t0 + 0.6, tEnd - 0.4, tEnd)
            c = wheel_c(t)
            r_ = rot(t)
            # crowd source: doubled numbers, morphing to the Fibonacci numbers
            fm = ramp(t, tFib + 0.6, tThreeN)
            us = lerp(POW_U, FIB_U, fm) if fm > 0 else POW_U
            us = us + r_
            vis = 1000
            g.add(wheel(c, R, TH, a, glow1=0.35 + 0.6 * gate(t, tMeans - 0.2, tMeans + 0.3, tEnd - 1, tEnd),
                        pct=gate(t, tMeans - 0.2, tMeans + 0.4, tN + 1.0, tN + 1.6), spin=r_, lab_size=24, labels=0.0,
                        outside=1 - gate(t, tMeans - 0.2, tMeans + 0.4, tN + 1.0, tN + 1.6)))
            g.add(crowd(c, R, TH, us[:vis], RJ[:vis], a))
            # the count of ones, live (exact): centre of the wheel
            pa = gate(t, tPause - 0.2, tPause + 0.2, tThree - 0.2, tThree)
            n1 = count_ones(us)
            recount = ramp(t, tThree - 0.1, tThree + 0.9)
            shown = n1 if not (tThree - 0.2 < t < tThree + 0.9) else int(301 * recount)
            if 0 < fm < 1:
                shown = 301
            if pa > 0.01:
                g.add(txt("?", 90, (c[0], c[1] + 0.15), INK, a * pa))
                g.add(ring_timer((c[0], c[1] + 0.15), 0.85, ramp(t, tPause, tThree), a * pa, RED))
            ca = a * (1 - pa)
            if ca > 0.01:
                glowc = bump(t, tNotOne - 0.2, 1.4)
                if glowc > 0.01:
                    g.add(soft(lambda e: discs([(c[0], c[1] + 0.2, 0)], 0.8 + e), RED, glowc * ca))
                g.add(txt(str(shown), 80, (c[0], c[1] + 0.25), RED, ca))
                g.add(txt("ones", 24, (c[0], c[1] - 0.45), INK, ca))
                g.add(txt("of 1,000", 20, (c[0], c[1] - 0.8), DIM, ca))
            # the ledger: $ -> yen
            la = gate(t, t0 + 0.2, t0 + 0.8, tTurn - 1.4, tTurn - 0.6)
            if la > 0.01:
                lx = 3.6
                g.add(txt("our 1,000 doubled numbers", 22, (lx, 3.45), DIM, la))
                for k, v in enumerate(rows):
                    y = 2.85 - 0.47 * k
                    fl = ramp(t, tConvert - 0.2 + 0.07 * k, tConvert + 0.1 + 0.07 * k)
                    dol = ramp(t, tDollars - 0.2, tDollars + 0.2)
                    if fl < 0.5:
                        s = (f"${v:,}" if dol > 0.5 else f"{v:,}")
                    else:
                        s = f"¥{v * 150:,}"
                    sy = abs(1 - 2 * fl)
                    rr = txt(s, 26, (lx, y), INK, la, MONO, cfn=lead_red(s))
                    rr.stretch(max(sy, 0.05), 1, about_point=np.array([lx, y, 0]))
                    g.add(rr)
                g.add(txt("…", 26, (lx, 2.85 - 0.47 * 11 + 0.15), DIM, la))
                ya = gate(t, tConvert - 0.3, tConvert + 0.2, tTurn - 1.4, tTurn - 0.6)
                if ya > 0.01:
                    g.add(chip("× 150", (lx + 2.35, 2.85), 24, ya, color_fn=lambda i, ch: RED))
            # one number travelling: $2 -> ¥300 is a turn of the wheel
            oa = gate(t, PH["spin"] + 0.3, PH["spin"] + 0.8, tCrowd - 0.4, tCrowd)
            if oa > 0.01:
                u0 = L2
                tr = ramp(t, tTurn - 0.3, tTurn + 1.0)
                u1 = u0 + YEN * tr
                p = wheel_pt(c, R, u1, 0.75)
                g.add(sv(arc_line(c, R + 0.75, PI / 2 - TAU * u0, PI / 2 - TAU * u1 - 0.001), RED, 4, oa))
                g.add(vm(discs([wheel_pt(c, R, u1)], 0.13), RED, oa))
                s = "$2" if tr < 0.5 else "¥300"
                g.add(chip(s, p + np.array([0.5, 0.25, 0]), 22, oa))
                g.add(txt("× 150 = a turn", 26, (c[0] + 4.1, c[1] + 2.0), RED, oa * ramp(t, tTurn - 0.2, tTurn + 0.3)))
            # bunched crowd: the count of ones collapses when it turns
            ba = gate(t, tBunched - 0.3, tBunched + 0.4, tOnly - 0.4, tOnly + 0.2)
            if ba > 0.01:
                bc = (-3.4, 0.2)
                br = 0.42 * ramp(t, tSwing - 0.3, tSwing + 1.3)
                bu = bunch_u + br
                g.add(wheel(bc, R, TH, ba, glow1=0.2, labels=0.0, spin=br, lab_size=24, outside=1.0))
                g.add(crowd(bc, R, TH, bu, bunch_rj, ba))
                nb = int(round(count_ones(bu) * 1000 / 400))
                col = RED if nb > 0 else INK
                g.add(txt(str(nb), 80, (bc[0], bc[1] + 0.25), col, ba))
                g.add(txt("ones", 24, (bc[0], bc[1] - 0.45), INK, ba))
                g.add(txt("bunched", 26, (bc[0], -2.55), DIM, ba))
                g.add(txt("spread evenly", 26, (c[0], -2.55), DIM, ba))
                xa = ramp(t, tChangeS - 0.1, tChangeS + 0.3) * ba
                if xa > 0.01:
                    g.add(sv([polyline([(bc[0] - 2.9, 2.6), (bc[0] - 2.4, 2.1)]), polyline([(bc[0] - 2.9, 2.1), (bc[0] - 2.4, 2.6)])], RED, 7, xa))
                    g.add(sv([polyline([(c[0] + 2.5, 2.3), (c[0] + 2.7, 2.1), (c[0] + 3.05, 2.6)])], WHITE, 7, ramp(t, tOnly - 0.1, tOnly + 0.3) * ba))
            # the answer, in any units
            ua = gate(t, tUnitsAny - 0.6, tUnitsAny - 0.1, tN - 0.3, tN + 0.3)
            if ua > 0.01:
                for k, s in enumerate(["$", "¥", "€", "₹", "km", "mi", "kg", "lb"]):
                    ang = PI / 2 - TAU * (k / 8) - (t - tUnitsAny) * 0.25
                    p = (c[0] + 3.35 * math.cos(ang), c[1] + 3.0 * math.sin(ang) * 0.92)
                    g.add(txt(s, 30, p, DIM, ua * ramp(t, tUnitsAny - 0.6 + 0.06 * k, tUnitsAny - 0.2 + 0.06 * k), MATH_FONT))
            # nature: a river measured two ways, then a sunflower
            rva = gate(t, tRiver - 0.4, tRiver + 0.3, tFib - 0.5, tFib)
            if rva > 0.01:
                xs = np.linspace(-6.4, -0.6, 70)
                ys_ = 0.4 + 0.65 * np.sin(xs * 1.25) + 0.22 * np.sin(xs * 3.1 + 1)
                pts = np.stack([xs, ys_, 0 * xs], 1)
                k = int(70 * ramp(t, tRiver - 0.4, tRiver + 1.0))
                if k > 2:
                    g.add(sv(polyline(pts[:k]), "#5A5A5A", 30, rva), sv(polyline(pts[:k]), "#9A9A9A", 14, rva))
                mi = ramp(t, tMiles - 0.3, tMiles + 0.5) - ramp(t, tOnlyP - 0.3, tOnlyP + 0.5)
                s = "6,650 km" if mi < 0.5 else "4,132 mi"
                g.add(chip(s, (-3.5, 2.35), 26, rva))
                g.add(txt("km  ⇄  mi", 26, (-3.5, -1.6), DIM, rva * ramp(t, tMiles - 0.3, tMiles + 0.3)))
            sa = gate(t, tFib - 0.4, tFib + 0.4, tEnd - 0.5, tEnd)
            if sa > 0.01:
                sc = (-3.6, 0.25)
                grow = ramp(t, tFib - 0.4, tSun + 1.0)
                n = int(sun_n * grow)
                ga = TAU * (1 - 1 / ((1 + 5 ** 0.5) / 2))
                ks = np.arange(1, n + 1)
                rr = 0.105 * np.sqrt(ks)
                P = np.stack([sc[0] + rr * np.cos(ks * ga), sc[1] + rr * np.sin(ks * ga), 0 * ks], 1)
                g.add(vm(discs(P + np.array([0.02, -0.03, 0]), 0.075), "#000000", 0.5 * sa))
                inner = ks < n * 0.45
                g.add(vm(discs(P[inner], 0.065), "#8A8A8A", sa), vm(discs(P[~inner], 0.072), "#D6D6D6", sa))
                fibs = [1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233]
                for k, v in enumerate(fibs):
                    ts = tFib + 0.2 + 0.28 * k
                    x = ramp(t, ts, ts + 0.9)
                    if 0 < x < 1:
                        tgt = wheel_pt(c, R, math.log10(v) % 1 + r_)
                        src = np.array([sc[0] + 1.0, sc[1] + 1.6, 0])
                        p = src + (tgt - src) * ease(x)
                        g.add(chip(str(v), p, 20, sa * (1 - c01((x - 0.8) / 0.2)), sc=0.9))
                g.add(txt("first 1,000 Fibonacci numbers", 24, (c[0], -2.6), DIM, sa * ramp(t, tFib, tFib + 0.5)))
                sm = gate(t, tSame - 0.2, tSame + 0.3, tEnd - 0.6, tEnd)
                if sm > 0.01:
                    g.add(stamp("SAME SCORE", (c[0] + 0.1, c[1] + 2.95), sm, -0.05, 26, INK))
            return g

        self.layer(draw, t0, self.SW4)

    # ================= LIARS, AUDITORS, GREECE =================
    def build_liars(self):
        t0 = self.SW4
        tReal = w("liars", "real")
        tTyped = w("liars", "typed")
        tWhich = w("liars", "Which")
        tFake = w("liars", "fake", 2)
        tSpread = w("liars", "spread", 1)
        tGrows = w("liars", "grows")
        tA = PH["auditors"]
        tNig = w("auditors", "Nigrini")
        tStray = w("auditors", "stray")
        tCloser = w("auditors", "closer")
        tNever = w("auditors", "never")
        tDig = w("auditors", "dig")
        tG = PH["greece"]
        t2011 = w("greece", "2011")
        tBudget = w("greece", "budget")
        tDecade = w("greece", "decade")
        tOneC = w("greece", "One")
        tGreece = w("greece", "Greece")
        self.t_greece = tGreece
        tMis = w("greece", "misreported")
        tTest = w("greece", "test", 2)
        tEnd = PH["finale"] + 0.15
        real = ["$1,284.50", "$362.00", "$1,920.75", "$145.20", "$78.40", "$2,310.00", "$118.99", "$540.00", "$19.80",
                "$236.15"]
        fake = ["$4,750.00", "$6,280.00", "$3,915.00", "$5,560.00", "$7,340.00", "$2,875.00", "$8,120.00", "$4,460.00",
                "$6,930.00", "$1,780.00"]
        real_h = [b for b in BEN]
        fake_h = [0.06, 0.1, 0.12, 0.13, 0.13, 0.13, 0.12, 0.11, 0.10]
        rng = np.random.default_rng(21)
        cos_ = [[b * rng.uniform(0.8, 1.2) for b in BEN] for _ in range(12)]
        cos_[6] = [0.12, 0.09, 0.1, 0.14, 0.16, 0.13, 0.1, 0.09, 0.07]
        swap = lambda x: x

        def sheet(cx, cy, rows, a, mark=0.0, hl=0.0, title=""):
            g = VGroup()
            if a <= 0.01:
                return g
            W_, H_ = 3.9, 4.15
            g.add(vm(rrect(cx + 0.08, cy - 0.12, W_, H_, 0.06), "#000000", 0.5 * a))
            g.add(vm(rrect(cx, cy, W_, H_, 0.06), PAPER, a))
            g.add(txt(title, 26, (cx, cy + H_ / 2 - 0.38), PINK, a))
            g.add(vm(rect(cx - W_ / 2 + 0.25, cy + H_ / 2 - 0.65, cx + W_ / 2 - 0.25, cy + H_ / 2 - 0.62), "#9A968F", a))
            for k, s in enumerate(rows):
                y = cy + H_ / 2 - 0.98 - 0.32 * k
                g.add(txt(f"{k + 1:02d}", 20, (cx - 1.5, y), "#8F8880", a, MONO))
                cf = (lambda s_: (lambda i, ch: RED if (i == 1 and s_[1] == "1" and hl > 0.5) else
                                  (INK if False else PINK)))(s)
                g.add(txt(s, 24, (cx + 1.6, y), PINK, a, MONO, cfn=cf, anchor=(1, 0)))
                if hl > 0.01:
                    adv = tw(s, 24, MONO) / len(s)
                    x0 = cx + 1.6 - tw(s, 24, MONO)
                    g.add(sv(rrect(x0 + 1.5 * adv, y, adv * 1.25, 0.3, 0.04), RED if s[1] == "1" else "#8F8880", 2, a * hl))
            return g

        def draw(t):
            g = VGroup()
            # LIARS: two reports
            la = gate(t, t0, t0 + 0.5, tA - 0.3, tA + 0.4)
            if la > 0.01:
                xa, xb = -3.3, 3.3
                ina = ramp(t, t0 + 0.1, t0 + 0.9)
                inb = ramp(t, tTyped - 0.4, tTyped + 0.4)
                hl = ramp(t, tFake - 0.2, tFake + 0.3)
                g.add(sheet(xa - 4 * (1 - ina), 1.45, real, la * ina, hl=hl, title="REPORT A"))
                g.add(sheet(xb + 4 * (1 - inb), 1.45, fake, la * inb, hl=hl, title="REPORT B"))
                qa = gate(t, tWhich - 0.2, tWhich + 0.3, tFake - 0.3, tFake)
                if qa > 0.01:
                    g.add(ring_timer((0, 1.45), 0.62, ramp(t, tWhich, tFake), qa, RED), txt("?", 60, (0, 1.45), INK, qa))
                # first-digit charts (from 200 rows each), Benford caps dashed
                ch = ramp(t, tFake - 0.2, tFake + 1.2)
                if ch > 0.01:
                    for cx, hs in ((xa, real_h), (xb, fake_h)):
                        g.add(columns([h * 4.0 * ch for h in hs], la * ramp(t, tFake - 0.2, tFake + 0.3), cx=cx, by=-2.3,
                                      sp=0.42, cw=0.3, tube=1.3, lab=0.8, lab_size=18, glow1=0.4,
                                      ghost=[b * 4.0 for b in BEN], ghost_a=ramp(t, tFake + 0.8, tFake + 1.3)))
                sa = ramp(t, tFake + 0.2, tFake + 0.45)
                if sa > 0.01:
                    g.add(stamp("INVENTED", (xb + 0.2, 1.2), la * sa, 0.2, 40, sc=lerp(1.7, 1.0, sa)))
                ok = ramp(t, tGrows - 0.2, tGrows + 0.2)
                if ok > 0.01:
                    g.add(stamp("REAL", (xa + 0.3, 1.2), la * ok, -0.12, 40, INK, sc=lerp(1.7, 1.0, ok)))
                g.add(txt("ILLUSTRATION", 18, (6.85, 3.75), DIM, la, anchor=(1, 0)))
            # AUDITORS: a wall of company charts, a magnifier sweeping
            aa = gate(t, tA - 0.3, tA + 0.5, tG - 0.4, tG + 0.3)
            if aa > 0.01:
                for k in range(12):
                    cx, cy = -4.65 + 3.1 * (k % 4), 2.35 - 1.65 * (k // 4)
                    s = ramp(t, tA - 0.3 + 0.05 * k, tA + 0.2 + 0.05 * k)
                    bad = k == 6
                    flag = ramp(t, tStray - 0.2, tStray + 0.4) if bad else 0
                    g.add(vm(rrect(cx + 0.05, cy - 0.08, 2.7, 1.35, 0.08), "#000000", 0.45 * aa * s))
                    g.add(vm(rrect(cx, cy, 2.7, 1.35, 0.08), "#181818", aa * s))
                    g.add(sv(rrect(cx, cy, 2.7, 1.35, 0.08), mix("#333333", RED, flag), 1.5 + 3 * flag, aa * s))
                    g.add(columns([h * 2.6 for h in cos_[k]], aa * s, cx=cx, by=cy - 0.5, sp=0.26, cw=0.18, tube=0.95, lab=0,
                                  glow1=0.0, ghost=[b * 2.6 for b in BEN], ghost_a=0.8, hide_glass=1.0))
                    g.add(txt(f"company {k + 1:02d}", 16, (cx - 1.25, cy + 0.5), DIM, aa * s, anchor=(-1, 0)))
                # magnifier path
                ph = ramp(t, tA + 0.6, tStray + 0.2)
                k = min(int(ph * 6.999), 6)
                fx = ph * 6.999 - k
                p0 = np.array([-4.65 + 3.1 * (k % 4), 2.35 - 1.65 * (k // 4)])
                k2 = min(k + 1, 6)
                p1 = np.array([-4.65 + 3.1 * (k2 % 4), 2.35 - 1.65 * (k2 // 4)])
                p = p0 + (p1 - p0) * ease(fx)
                hold = ramp(t, tStray - 0.2, tStray + 0.2)
                g.add(magnifier((p[0], p[1]), 0.85, aa * (1 - ramp(t, tNever - 0.4, tNever)), mix(INK, RED, hold)))
                fa = gate(t, tCloser - 0.2, tCloser + 0.3, tG - 0.5, tG)
                if fa > 0.01:
                    g.add(stamp("LOOK CLOSER", (1.55, 0.72), fa, -0.08, 30))
                g.add(txt("Mark Nigrini, 1990s", 26, (-6.85, 3.4), DIM, aa * ramp(t, tNig - 0.2, tNig + 0.3), anchor=(-1, 0)))
                pa = gate(t, tNever - 0.2, tNever + 0.3, tG - 0.5, tG)
                if pa > 0.01:
                    g.add(chip("a lead, not proof", (0, -2.55 + 0.0), 26, pa))
            # GREECE
            ga = gate(t, tG - 0.3, tG + 0.4, tEnd - 0.8, tEnd)
            if ga > 0.01:
                g.add(txt("2011", 54, (-5.9, 3.3), INK, ga * ramp(t, t2011 - 0.2, t2011 + 0.3)))
                g.add(txt("EU budget data, 1999–2009", 26, (-4.6, 3.42), DIM, ga * ramp(t, tBudget - 0.2, tBudget + 0.3), anchor=(-1, 0)))
                scan = ramp(t, tBudget, tDecade + 0.8)
                G = 13
                lift = ramp(t, tOneC - 0.1, tOneC + 0.9)
                fly = ramp(t, tGreece - 0.5, tGreece + 0.1)
                for k in range(27):
                    cx, cy = -6.0 + 1.5 * (k % 9), 2.35 - 1.05 * (k // 9)
                    s = ramp(t, tG - 0.3 + 0.02 * k, tG + 0.2 + 0.02 * k)
                    lit_ = c01((scan * 10.5 - (k % 9)) * 1.0)
                    if k == G:
                        continue
                    op = 1 - 0.55 * lift
                    g.add(vm(rrect(cx + 0.04, cy - 0.06, 1.25, 0.82, 0.06), "#000000", 0.4 * ga * s))
                    g.add(vm(rrect(cx, cy, 1.25, 0.82, 0.06), mix("#1B1B1B", "#2A2A2A", lit_), ga * s * op))
                    g.add(vm([rect(cx - 0.42, cy + 0.2 - 0.17 * r, cx + 0.42 - 0.18 * (r % 2), cy + 0.25 - 0.17 * r) for r in range(4)], "#5A5A5A", ga * s * op))
                    if lit_ > 0.5:
                        g.add(sv(polyline([(cx + 0.36, cy - 0.27), (cx + 0.44, cy - 0.35), (cx + 0.58, cy - 0.17)]), INK, 2.5, ga * op * 0.8))
                # the one that strays
                cx0, cy0 = -6.0 + 1.5 * (G % 9), 2.35 - 1.05 * (G // 9)
                jit = 0.05 * math.sin(t * 40) * gate(t, tOneC, tOneC + 0.2, tGreece - 0.6, tGreece - 0.4)
                cx = lerp(cx0, 0.0, ease(fly)) + jit
                cy = lerp(cy0 + 0.25 * lift, -0.95, ease(fly))
                sc = lerp(1.0, 2.9, ease(fly))
                W_, H_ = 1.25 * sc, 0.82 * sc
                gl = ramp(t, tGreece - 0.1, tGreece + 0.4)
                if lift > 0.01 or fly > 0:
                    g.add(soft(lambda e: rrect(cx, cy, W_ + e, H_ + e, 0.08 + e), RED, ga * max(lift * 0.6, gl)))
                g.add(vm(rrect(cx + 0.05, cy - 0.08, W_, H_, 0.06), "#000000", 0.5 * ga))
                g.add(vm(rrect(cx, cy, W_, H_, 0.06), mix("#1B1B1B", "#2A1413", lift), ga))
                g.add(sv(rrect(cx, cy, W_, H_, 0.06), mix("#333333", RED, lift), 1.5 + 2.5 * lift, ga))
                if gl > 0.01:
                    g.add(txt("GREECE", 60, (cx, cy + 0.2), INK, ga * gl))
                    g.add(txt("furthest from the wheel", 24, (cx, cy - 0.5), RED, ga * gl))
                else:
                    g.add(vm([rect(cx - 0.42 * sc, cy + (0.2 - 0.17 * r) * sc, cx + (0.42 - 0.18 * (r % 2)) * sc, cy + (0.25 - 0.17 * r) * sc) for r in range(4)], "#7A5A58", ga))
                ma = ramp(t, tMis - 0.4, tMis - 0.1)
                if ma > 0.01:
                    g.add(stamp("MISREPORTED", (cx + 1.6, cy + 0.95), ga * ma, -0.14, 30, sc=lerp(1.6, 1.0, ma)))
                    g.add(txt("Eurostat, 2010", 22, (cx, cy - H_ / 2 - 0.3), DIM, ga * ma))
                ta = ramp(t, tTest - 0.3, tTest + 0.4)
                if ta > 0.01:
                    wc = (-4.6, -1.35)
                    g.add(wheel(wc, 0.85, 0.3, ga * ta, glow1=0.4, labels=0))
                    g.add(sv(polyline([(wc[0] + 1.2, wc[1]), (cx - W_ / 2 - 0.2, cy)]), RED, 4, ga * ta * ramp(t, tTest, tTest + 0.6)))
                g.add(txt("Rauch et al., 2011", 18, (6.85, 3.75), DIM, ga * ramp(t, tOneC, tOneC + 0.5), anchor=(1, 0)))
            return g

        self.layer(draw, t0 - 0.1, tEnd)

    # ================= FINALE: the sorter returns, under the wheel =================
    def build_finale(self):
        t0 = PH["finale"]
        tPile = w("finale", "pile")
        tRivers = w("finale", "Rivers")
        tStars = w("finale", "stars")
        tPrices = w("finale", "prices")
        tTowns = w("finale", "towns")
        tMult = w("finale", "multiplying")
        tLaw = w("finale", "law")
        tNine = w("finale", "nine")
        tWatch = w("finale", "Watch")
        K = self.hook_K
        rng = np.random.default_rng(9)
        fx = rng.uniform(-5.5, 5.5, 400)
        streams = [("{} km²", tRivers), ("{} ly", tStars), ("${}", tPrices), ("{} people", tTowns)]

        def draw(t):
            g = VGroup()
            a = ramp(t, t0 - 0.2, t0 + 0.8)
            if a <= 0.01:
                return g
            fill = 0.35 + 0.65 * ramp(t, t0 - 0.2, tMult + 0.5)
            hs = [c * K * 0.62 * fill for c in HC[1000]]
            pulse = 0.4 * bump((t - tWatch) % 1.2, 0, 1.2) if t > tWatch else 0
            g.add(columns(hs, a, by=-2.2, tube=4.3 * 0.62 + 0.1, glow1=0.7 + 1.2 * ramp(t, tWatch - 0.2, tWatch + 0.3) + pulse,
                          ghost=[b * 1000 * K * 0.62 for b in BEN], ghost_a=ramp(t, tMult - 0.2, tMult + 0.6),
                          tops=[f"{100 * c / 1000:.0f}%" for c in HC[1000]],
                          top_a=[ramp(t, tWatch - 0.3, tWatch + 0.2)] + [0.0] * 8, top_size=26))
            # chips pour in again, now labelled by what they measure
            for k in range(60):
                ts = t0 + 0.25 * k
                x = (t - ts) / 1.2
                if not 0 <= x <= 1:
                    continue
                i = 300 + k
                d = HD[i]
                kind = [0, 1, 2, 3][k % 4]
                u, _tt = streams[kind]
                if t < _tt - 0.4 and k > 6:
                    kind = 0
                    u = streams[0][0]
                v = HX[i]
                s = u.format(fmt(v * (10 if kind == 2 else 1)) if v >= 10 else f"{v:.1f}")
                colx = (d - 5) * 1.1
                top = -2.2 + hs[d - 1] + 0.3
                px = lerp(fx[k], colx, ease(x))
                py = lerp(2.0, top, x * x)
                g.add(chip(s, (px, py), 18, a * c01(x * 5) * (1 - c01((x - 0.85) / 0.15)), sc=lerp(1.0, 0.7, x)))
            # the wheel above, its slices matching the columns
            wa = ramp(t, tMult - 0.3, tMult + 0.5) * a
            if wa > 0.01:
                g.add(wheel((5.6, 2.35), 0.95, 0.34, wa, glow1=0.6, labels=0))
            la = ramp(t, tLaw - 0.2, tLaw + 0.3) * a
            if la > 0.01:
                g.add(txt("BENFORD'S LAW", 64, (-0.6, 3.1), INK, la))
                g.add(txt("log₁₀(1 + 1/d)", 30, (-0.6, 2.3), DIM, la * (1 - ramp(t, tNine - 0.3, tNine))))
            na = ramp(t, tNine - 0.2, tNine + 0.3) * a
            if na > 0.01:
                g.add(txt("nine digits.", 34, (-0.6, 2.3), DIM, na * (1 - ramp(t, tWatch - 0.2, tWatch))))
                g.add(txt("watch the ones.", 34, (-0.6, 2.3), RED, ramp(t, tWatch - 0.1, tWatch + 0.3) * a))
            return g

        self.layer(draw, t0 - 0.3, END)

    # ================= camera, transitions, hits, sound =================
    def camera_plan(self):
        for T in (self.T1, self.T2, self.T3, self.T4):
            self.transition(T, dur=0.8, sfx="whoosh")
        self.hit(self.t30, (0, 3.35), RED, 1.0, sfx="chime", note="G6")
        self.hit(w("challenge", "special"), (-1.0, 1.9), RED, 0.6, sparks=False, punch=False)
        self.hit(w("tally", "hundred"), (-4.4, 1.9), RED, 1.0, sfx="chime", note="D6")
        self.hit(self.t_payhit, wheel_pt((0, 0.25), 2.5, BEN[0] / 2), RED, 1.0, sfx="impact", big=True)
        self.hit(self.t_not, (0, 0.25), INK, 0.7, sparks=False, sfx="thud")
        self.hit(self.t_greece, (0, -0.95), RED, 1.1, sfx="impact", big=True)
        # sorter ticks
        for i in range(0, 1000, 1):
            ts = self.t_of_n(i) + (1.0 if self.t_of_n(i) < self.t_now + 0.5 else 0.62)
            if 0 < ts < self.t_now + 0.6 and i % 3 == 0:
                self.sfx("tick", at=ts, note=["G5", "A5", "D6"][i % 3], soft=True)
        self.sfx("riser", at=self.t_now, dur=self.t30 - self.t_now)
        self.sfx("riffle", at=w("hook", "pour") - 0.2, dur=self.t30 - w("hook", "pour"))
        for wd in ("river", "town", "house", "files"):
            self.sfx("click", at=w("promise", wd))
        self.sfx("pop", at=w("promise", "country's") + 0.3)
        for k, wd in enumerate(["1", "2", "4", "8", "16", "32", "64", "128", "256", "512", "1024"]):
            self.sfx("tick", at=w("climb", wd) + 0.1, note="E6" if k in (0, 4, 7, 10) else "G5", soft=k not in (0, 4, 7, 10))
        self.sfx("riser", at=w("tally", "rest"), dur=w("tally", "hundred") - w("tally", "rest"))
        self.sfx("riffle", at=w("newcomb", "book"), dur=0.8)
        for k in range(12):
            self.sfx("click", at=w("newcomb", "grubby") + 0.32 * k)
        self.sfx("pop", at=w("liars", "fake", 2) + 0.3)
        self.sfx("pop", at=w("liars", "grows"))
        self.sfx("pop", at=w("auditors", "closer"))
        self.sfx("pop", at=w("greece", "misreported") - 0.1)
        self.sfx("chime", at=w("units", "Three") + 0.9, note="G6")
        self.sfx("riser", at=w("spin", "swing") - 0.3, dur=1.6)
        self.sfx("chime", at=w("nature", "Same"), note="D6")
        self.sfx("chime", at=w("finale", "Watch"), note="G6")
