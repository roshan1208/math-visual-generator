"""A 1 cm line has as many points as the whole universe (Cantor 1877; Peano 1890, Hilbert 1891; Netto 1879).

World: one centimetre of ruler, gold, on green graph paper. Gold is always the line (the centimetre and its points);
mint (ICE) is always the other space (the long stick, the square, the universe); lime is "up"; rose marks tears and
repeats. Recurring devices: the BALANCE (the gut's verdict, tipping toward the bigger space, levelled by each
pairing), and the new central device, the DIGIT ZIPPER (across and up digits as teeth, a gold slider zips them into
one strand = one point of the centimetre). Act 2 draws Hilbert's curve live on the same square.
Camera: scale journey (identity): the hook and the space payoff are log zooms through 29 powers of ten, drawn by
hand in log space (the Manim frame camera only does small pushes). Everything is a pure function of the clock.
"""
from __future__ import annotations

import math

import numpy as np

from base import *

FW, FH = config.frame_width, config.frame_height
GOLD = AMBER
MINT = ICE
CREAM = "#E8DCBF"
WOOD = "#CDBB91"
PAPER = "#EFE6D2"
PINK_INK = "#3A3226"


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


def win_a(t, t0, t1, f=0.45):
    return gate(t, t0, t0 + f, t1 - f, t1)


# ---------------- geometry → bezier points ----------------
def poly(corners) -> np.ndarray:
    c = np.asarray(corners, float)
    if c.shape[1] == 2:
        c = np.hstack([c, np.zeros((len(c), 1))])
    b = np.roll(c, -1, axis=0)
    return np.stack([c, c + (b - c) / 3, c + 2 * (b - c) / 3, b], 1).reshape(-1, 3)


def polyline(pts) -> np.ndarray:
    p = np.asarray(pts, float)
    if len(p) < 2:
        return np.zeros((0, 3))
    if p.shape[1] == 2:
        p = np.hstack([p, np.zeros((len(p), 1))])
    a, b = p[:-1], p[1:]
    return np.stack([a, a + (b - a) / 3, a + 2 * (b - a) / 3, b], 1).reshape(-1, 3)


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


def rrect_s(cx, cy, wd, ht, r) -> np.ndarray:
    """A rounded rectangle with smooth corners (for big shapes)."""
    r = max(0.0, min(r, wd / 2, ht / 2))
    pts = []
    for qx, qy, a0 in ((cx + wd / 2 - r, cy + ht / 2 - r, 0), (cx - wd / 2 + r, cy + ht / 2 - r, PI / 2),
                       (cx - wd / 2 + r, cy - ht / 2 + r, PI), (cx + wd / 2 - r, cy - ht / 2 + r, 1.5 * PI)):
        for a in np.linspace(a0, a0 + PI / 2, 20):
            pts.append((qx + r * math.cos(a), qy + r * math.sin(a)))
    return poly(pts)


def rect(x0, y0, x1, y1) -> np.ndarray:
    return poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def vm(pts, color, op=1.0) -> VMobject:
    m = VMobject(fill_color=color, fill_opacity=c01(op), stroke_width=0)
    if isinstance(pts, list):
        pts = np.concatenate(pts) if pts else np.zeros((0, 3))
    if len(pts):
        m.set_points(pts)
    return m


def sv(pts, color, width, op=1.0) -> VMobject:
    m = VMobject(stroke_color=color, stroke_width=width, stroke_opacity=c01(op), fill_opacity=0)
    if isinstance(pts, list):
        pts = np.concatenate(pts) if pts else np.zeros((0, 3))
    if len(pts):
        m.set_points(pts)
    return m


_C = Circle(radius=1.0, num_components=9).points.copy()


def discs(cs, r) -> np.ndarray:
    cs = np.asarray(cs, float).reshape(-1, 2) if len(cs) else np.zeros((0, 2))
    if not len(cs):
        return np.zeros((0, 3))
    cs = np.hstack([cs, np.zeros((len(cs), 1))])
    r = np.broadcast_to(np.asarray(r, float), (len(cs),))
    return (_C[None] * r[:, None, None] + cs[:, None, :]).reshape(-1, 3)


def circ(c, r, n=48) -> np.ndarray:
    a = np.linspace(0, TAU, n, endpoint=False)
    return poly(np.stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a)], 1))


def arc(c, r, a0, a1, n=None) -> np.ndarray:
    n = n or max(3, int(abs(a1 - a0) / 0.05))
    a = np.linspace(a0, a1, n)
    return polyline(np.stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a)], 1))


def dashes(p0, p1, dash=0.12, gap=0.09) -> np.ndarray:
    p0, p1 = np.array([*p0[:2], 0.0]), np.array([*p1[:2], 0.0])
    L = np.linalg.norm(p1 - p0)
    if L < 1e-6:
        return np.zeros((0, 3))
    d = (p1 - p0) / L
    s = np.arange(0, L, dash + gap)
    a = p0 + d * s[:, None]
    b = p0 + d * np.minimum(s + dash, L)[:, None]
    return np.stack([a, a + (b - a) / 3, a + 2 * (b - a) / 3, b], 1).reshape(-1, 3)


def seg_pts(a, b) -> np.ndarray:
    return polyline([a[:2], b[:2]])


def glow_line(pts, color, width, a, halo=True) -> VGroup:
    """A stroke with a soft halo (stacked wider, fainter copies)."""
    g = VGroup()
    if a <= 0.004 or not len(pts):
        return g
    if halo:
        for k, o in ((5.0, 0.06), (3.2, 0.10), (2.0, 0.18)):
            g.add(sv(pts, color, width * k, o * a))
    g.add(sv(pts, color, width, a))
    return g


def glow_dot(c, r, color, a, halo=2.6) -> VGroup:
    g = VGroup()
    if a <= 0.004:
        return g
    for k, o in ((halo * 1.6, 0.06), (halo, 0.13), (1.6, 0.25)):
        g.add(vm(discs([c[:2]], r * k), color, o * a))
    g.add(vm(discs([c[:2]], r), color, a))
    return g


def soft_rect(cx, cy, wd, ht, color, a, r=0.12, layers=((0.22, 0.06), (0.12, 0.1), (0.05, 0.16))) -> VGroup:
    return VGroup(*[vm(rrect(cx, cy, wd + 2 * e, ht + 2 * e, r + e), color, o * a) for e, o in layers])


def shadow_rect(cx, cy, wd, ht, a, r=0.12) -> VGroup:
    return VGroup(*[vm(rrect(cx + 0.05, cy - 0.09, wd + 2 * e, ht + 2 * e, r + e), "#000000", o * a)
                    for e, o in ((0.16, 0.08), (0.09, 0.12), (0.03, 0.18))])


# ---------------- text: cached per-character outlines ----------------
_TP: dict = {}


def _tp(s, size, font):
    key = (s, size, font)
    if key not in _TP:
        k = max(1.0, 72 / size)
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


def txt(s, size, pos, color=INK, op=1.0, font=None, cfn=None, anchor=(0, 0), scale=1.0, reveal=1.0) -> VGroup:
    """Text from cached outlines. cfn(i, ch) -> colour per character; reveal < 1 writes it on left to right."""
    if font is None and any(ch in s for ch in "∞↔→←₁₂₃−×"):
        font = "Cambria"
    font = font or MATH_FONT
    g = VGroup()
    if op <= 0.004 or not s.strip():
        return g
    chars, pts, wd, ht = _tp(s, size, font)
    off = np.array([pos[0] - anchor[0] * wd * scale / 2, pos[1] - anchor[1] * ht * scale / 2, 0.0])
    groups: dict = {}
    n = len(chars)
    for i, (ch, p) in enumerate(zip(chars, pts)):
        a = c01(reveal * n - i) if reveal < 1 else 1.0
        if a <= 0.01:
            continue
        col = cfn(i, ch) if cfn else color
        groups.setdefault((col, round(a, 2)), []).append(p)
    for (col, a), ps in groups.items():
        m = vm(np.concatenate(ps) * scale + off, col, op * a)
        m.label = s
        g.add(m)
    return g


def tw(s, size, font=None) -> float:
    return _tp(s, size, font or MATH_FONT)[2]


SCRIPT_FONT = "Segoe Script"


# ---------------- Hilbert curve ----------------
def hilbert_cells(n: int) -> np.ndarray:
    """Cell (x, y) on a 2^n grid for each index d (vectorised classic d2xy). Orientation: start bottom-left,
    first move up, end bottom-right (the horseshoe: up, across, down)."""
    N = 1 << n
    d = np.arange(N * N)
    x = np.zeros_like(d)
    y = np.zeros_like(d)
    t = d.copy()
    s = 1
    while s < N:
        rx = 1 & (t // 2)
        ry = 1 & (t ^ rx)
        flip = (ry == 0) & (rx == 1)
        x = np.where(flip, s - 1 - x, x)
        y = np.where(flip, s - 1 - y, y)
        sw = ry == 0
        x, y = np.where(sw, y, x), np.where(sw, x, y)
        x = x + s * rx
        y = y + s * ry
        t //= 4
        s *= 2
    return np.stack([x, y], 1)


HIL = {n: (hilbert_cells(n) + 0.5) / (1 << n) for n in range(1, 9)}   # unit-square cell centres


def hil_point(t: float, n: int = 8) -> np.ndarray:
    """Position on the step-n path at fraction t of the way along it."""
    P = HIL[n]
    u = c01(t) * (len(P) - 1)
    i = min(int(u), len(P) - 2)
    return P[i] + (P[i + 1] - P[i]) * (u - i)


def hil_prefix(n: int, prog: float) -> np.ndarray:
    """First prog of the step-n path (unit square), ending exactly at the pen."""
    P = HIL[n]
    u = c01(prog) * (len(P) - 1)
    i = int(u)
    if i >= len(P) - 1:
        return P
    return np.vstack([P[: i + 1], P[i] + (P[i + 1] - P[i]) * (u - i)])


def hil_len(n: int) -> float:
    return (4 ** n - 1) / 2 ** n   # in units of the square's side


# ---------------- digits ----------------
def unzip_digits(s: str):
    return s[0::2], s[1::2]


def val(digs: str) -> float:
    return float("0." + digs)


# a fixed cosmic web: galaxies clustered along filaments, inside a unit disc
def _web():
    rng = np.random.default_rng(7)
    nodes = rng.uniform(-1, 1, (40, 2))
    nodes = nodes[np.hypot(nodes[:, 0], nodes[:, 1]) < 0.95]
    pts = []
    for i in range(len(nodes)):
        d = np.hypot(*(nodes - nodes[i]).T)
        for j in np.argsort(d)[1:3]:
            a, b = nodes[i], nodes[j]
            u = rng.uniform(0, 1, 14)[:, None]
            pts.append(a + (b - a) * u + rng.normal(0, 0.025, (14, 2)))
        pts.append(nodes[i] + rng.normal(0, 0.035, (10, 2)))
    p = np.vstack(pts)
    p = p[np.hypot(p[:, 0], p[:, 1]) < 0.97]
    sz = rng.uniform(0.4, 1.0, len(p)) ** 2
    return p, sz


WEB, WEB_SZ = _web()


def _stars():
    rng = np.random.default_rng(3)
    n = 900
    r = 10 ** rng.uniform(13.5, 20.5, n)       # metres from us
    a = rng.uniform(0, TAU, n)
    return np.stack([r * np.cos(a), r * np.sin(a)], 1), rng.uniform(0.5, 1.0, n)


STARS, STAR_B = _stars()


def _gals():
    rng = np.random.default_rng(13)
    n = 1400
    r = 10 ** rng.uniform(21.8, 26.7, n)
    a = rng.uniform(0, TAU, n)
    return np.stack([r * np.cos(a), r * np.sin(a)], 1), rng.uniform(0.4, 1.0, n)


GALS, GAL_B = _gals()


def _galaxy():
    rng = np.random.default_rng(5)
    pts = []
    for arm in range(4):
        th = rng.uniform(0, 3.4, 260)
        r = 0.08 + 0.3 * th
        ang = th + arm * PI / 2
        pts.append(np.stack([r * np.cos(ang), r * np.sin(ang)], 1) + rng.normal(0, 0.04, (260, 2)))
    pts.append(rng.normal(0, 0.09, (200, 2)))
    p = np.vstack(pts)
    return p / np.abs(p).max()


GALAXY = _galaxy()


class LineUniverse(BaseScene):
    def construct(self):
        self.init_stage()
        self.times()
        self.build_paper()
        self.build_hook()
        self.build_balance()
        self.build_promise()
        self.build_point()
        self.build_pairing()
        self.build_shadow()
        self.build_bowl()
        self.build_square()
        self.build_cantor()
        self.build_zipper()
        self.build_snag()
        self.build_quote()
        self.build_space()
        self.build_tear()
        self.build_challenge()
        self.build_peano()
        self.build_hilbert()
        self.build_price()
        self.build_why()
        self.build_finale()
        self.camera_plan()
        self.run_to(END - 0.02)
        self.finish_stage()

    # ================= timing =================
    def times(self):
        self.T1 = PH["square"] - 1.25      # shutters (screen covered at T + 0.34..0.46)
        self.T2 = PH["tear"] - 1.2
        self.T3 = PH["finale"] - 1.05
        self.SW1, self.SW2, self.SW3 = self.T1 + 0.4, self.T2 + 0.4, self.T3 + 0.4

    def layer(self, fn, t0, t1, z=0):
        def f():
            t = self.t()
            if t < t0 - 0.05 or t > t1 + 0.05:
                return VGroup()
            return fn(t)
        m = redraw(lambda: f().set_z_index(z))
        m.set_z_index(z)
        self.add(m)
        return m

    def build_paper(self):
        """The graph paper breathes very slowly: a faint gold sheen drifting across, so holds are never frozen."""
        def f(t):
            x = -9 + ((t * 0.35) % 18)
            g = VGroup()
            for e, o in ((2.6, 0.012), (1.6, 0.016), (0.8, 0.02)):
                g.add(vm(discs([(x, 1.5 * math.sin(t * 0.07))], e), GOLD, o))
            return g
        self.layer(f, 0, END, z=-8)

    # ================= drawers shared across sections =================
    def ruler(self, cx, cy, cm_w, a, ticks=True, band=1.0, body=1.0, span=None, slide=None, glow=1.0, bh=None):
        """A wooden ruler whose highlighted centimetre spans cm_w units, centred at (cx, cy).
        span = how many cm of wood to draw on each side; slide = position 0..1 of a gold point inside the cm."""
        g = VGroup()
        if a <= 0.004:
            return g
        span = span if span is not None else 3.0
        h = 0.36 * cm_w
        x0, x1 = cx - cm_w * (0.5 + span), cx + cm_w * (0.5 + span)
        if body > 0:
            g.add(shadow_rect((x0 + x1) / 2, cy - h * 0.15, x1 - x0, h, a * body * 0.9, r=0.04 * cm_w))
            g.add(vm(rrect((x0 + x1) / 2, cy - h * 0.15, x1 - x0, h, 0.03 * cm_w), WOOD, a * body))
            g.add(vm(rrect((x0 + x1) / 2, cy - h * 0.15 + h * 0.36, x1 - x0, h * 0.12, 0.01), "#E2D4AE", 0.6 * a * body))
            if h > 0.6:   # wood grain + a soft fall-off of the light toward the bottom edge
                gx0, gx1 = max(x0, -8.0), min(x1, 8.0)
                if gx1 > gx0:
                    xs = np.linspace(gx0, gx1, 160)
                    grain = []
                    for i, fy in enumerate((0.18, 0.3, 0.42, 0.55, 0.66, 0.78, 0.88)):
                        y = cy - h * 0.15 + h / 2 - fy * h
                        ph = 1.7 * i
                        ys = y + h * 0.012 * np.sin(xs / cm_w * 3.1 + ph) + h * 0.006 * np.sin(xs / cm_w * 11 + 2 * ph)
                        grain.append(polyline(np.stack([xs, ys], 1)))
                    g.add(sv(grain, "#A8915F", max(0.8, 0.12 * cm_w), 0.28 * a * body))
                    yb0 = cy - h * 0.15 - h / 2
                    for k_, o in ((0.34, 0.10), (0.2, 0.12), (0.08, 0.14)):
                        g.add(vm(rect(gx0, yb0, gx1, yb0 + h * k_), "#6E5B37", o * a * body))
        if ticks:
            ts = []
            top = cy - h * 0.15 + h / 2
            k0, k1 = int(-10 * (0.5 + span)), int(10 * (0.5 + span))
            for k in range(k0, k1 + 1):
                x = cx + (k / 10) * cm_w
                if x < x0 or x > x1:
                    continue
                L = h * (0.5 if (k + 5) % 10 == 0 else 0.32 if (k + 5) % 5 == 0 else 0.2)
                ts.append(seg_pts((x, top), (x, top - L)))
            if ts:
                g.add(sv(np.concatenate(ts), PINK_INK, max(1.0, 0.9 * cm_w), 0.85 * a * body))
        if band > 0:
            bx0, bx1 = cx - cm_w / 2, cx + cm_w / 2
            yb = cy + h * 0.42
            bh = bh or 0.05 * cm_w + 0.02
            g.add(soft_rect(cx, yb, cm_w, bh, GOLD, a * band * glow, r=0.02))
            g.add(vm(rrect(cx, yb, cm_w, bh, 0.01), GOLD, a * band))
            for x in (bx0, bx1):
                g.add(sv(seg_pts((x, yb - 0.07 * cm_w - 0.03), (x, yb + 0.07 * cm_w + 0.03)), GOLD, 2.5, a * band))
            if slide is not None:
                g.add(glow_dot((lerp(bx0, bx1, slide), yb), 0.025 * cm_w + 0.03, "#FFF2C8", a * band))
        return g

    def universe(self, c, r, a, rim=1.0, web=1.0):
        g = VGroup()
        if a <= 0.004 or r < 0.01:
            return g
        for k, o in ((1.18, 0.05), (1.08, 0.08), (1.0, 0.16)):
            g.add(vm(circ(c, r * k, 64), MINT, o * a * rim * 0.6))
        g.add(vm(circ(c, r, 64), "#0C2A22", 0.85 * a))
        if web > 0:
            P = WEB * r * 0.96 + np.array(c[:2])
            g.add(vm(discs(P, (0.006 + 0.016 * WEB_SZ) * max(0.4, min(r, 3.0))), MINT, 0.18 * a * web))
            g.add(vm(discs(P, (0.002 + 0.006 * WEB_SZ) * max(0.4, min(r, 3.0))), "#DFFBF2", 0.75 * a * web))
        g.add(sv(circ(c, r, 64), MINT, 2.2, 0.8 * a * rim))
        return g

    def cm_icon(self, c, s, a):
        return self.ruler(c[0], c[1] + 0.12 * s, 1.0 * s, a, span=0.45, ticks=True)

    PIV, BL, DROP = np.array([0.0, 1.25]), 3.6, 2.1

    def pans(self, th):
        d = np.array([math.cos(th), math.sin(th)])
        return self.PIV - d * self.BL + np.array([0, -self.DROP]), self.PIV + d * self.BL + np.array([0, -self.DROP])

    def balance(self, cx, cy, theta, a, left, right, L=3.6, drop=2.1):
        """A beam balance pivoting at (cx, cy). left/right(pos, a) draw the items sitting on each pan."""
        g = VGroup()
        if a <= 0.004:
            return g
        post = rect(cx - 0.06, cy - 3.35, cx + 0.06, cy)
        g.add(vm(post, WOOD, 0.9 * a))
        g.add(vm(rrect(cx, cy - 3.4, 1.6, 0.14, 0.05), WOOD, 0.9 * a))
        d = np.array([math.cos(theta), math.sin(theta)])
        e0, e1 = np.array([cx, cy]) - d * L, np.array([cx, cy]) + d * L
        g.add(glow_line(seg_pts(e0, e1), CREAM, 5, a, halo=False))
        g.add(vm(discs([(cx, cy)], 0.11), GOLD, a))
        for e, item in ((e0, left), (e1, right)):
            pc = e + np.array([0, -drop])
            g.add(sv(np.concatenate([seg_pts(e, pc + np.array([-0.8, 0])), seg_pts(e, pc + np.array([0.8, 0]))]),
                     DIM, 1.4, 0.8 * a))
            g.add(vm(poly([(pc[0] - 0.95, pc[1]), (pc[0] + 0.95, pc[1]), (pc[0] + 0.7, pc[1] - 0.16),
                           (pc[0] - 0.7, pc[1] - 0.16)]), CREAM, 0.85 * a))
            g.add(item(np.array([pc[0], pc[1] + 0.02]), a))
        return g

    def hud_card(self, s, pos, a, size=30, color=INK, accent=None):
        """A small rule card on a soft panel (drawn in screen space)."""
        g = VGroup()
        if a <= 0.004:
            return g
        wd, ht = tw(s, size) + 0.7, 0.62 * size / 30
        g.add(shadow_rect(pos[0], pos[1], wd, ht, 0.7 * a, r=0.16))
        g.add(vm(rrect(pos[0], pos[1], wd, ht, 0.16), mix(BG, INK, 0.1), 0.95 * a))
        if accent:
            g.add(vm(rrect(pos[0] - wd / 2 + 0.06, pos[1], 0.07, ht * 0.7, 0.03), accent, a))
        g.add(txt(s, size, pos, color, a))
        return g

    # ================= HOOK: the scale journey =================
    def zoom_hook(self, t):
        """log10 of the view width in metres."""
        keys = [(0, -1.80), (w("hook", "pull") - 0.1, -1.74), (w("hook", "room") + 0.15, 0.72),
                (w("hook", "city") + 0.2, 3.45), (w("hook", "Earth") + 0.3, 7.45), (w("hook", "Out") + 0.2, 12.35),
                (w("hook", "stars") + 0.2, 16.6), (w("hook", "edge") + 0.1, 21.45), (w("hook", "see") + 0.5, 27.45)]
        xs, ys = zip(*keys)
        ts = t + np.linspace(-0.4, 0.4, 9)
        return float(np.mean(np.interp(ts, xs, ys)))

    def build_hook(self):
        t_split = w("hook", "absurd") + 0.2
        t_nail = w("hook", "About")
        self.t_split = t_split
        rng = np.random.default_rng(23)
        # city: buildings over ±6 km, lit windows
        CX = np.sort(rng.uniform(-6500, 6500, 150))
        CW = rng.uniform(35, 110, 150)
        CH = rng.uniform(25, 140, 150) * (1 + 2.6 * np.exp(-(CX / 1400) ** 2))
        WIN = []
        for x, wd, h in zip(CX, CW, CH):
            n = int(h / 18)
            WIN.append(np.stack([x + rng.uniform(-0.35, 0.35, n) * wd, rng.uniform(6, h - 4, n)], 1))
        WIN = np.vstack(WIN)
        WIN = WIN[rng.uniform(0, 1, len(WIN)) < 0.55]
        GAL2 = np.vstack([GALAXY, rng.normal(0, 0.05, (300, 2))])
        STREAK_A = rng.uniform(0, TAU, 80)
        STREAK_R = rng.uniform(1.2, 8.0, 80)

        def sig(x):
            p = 10 ** (math.floor(math.log10(x)) - 1)
            return round(x / p) * p

        def fmt_view(z):
            m = sig(10 ** z)
            if m < 1:
                return f"{m * 100:.0f} cm"
            if m < 1000:
                return f"{m:.0f} m"
            if m < 9.46e14:
                return f"{sig(m / 1000):,.0f} km"
            ly = m / 9.461e15
            ly = sig(ly)
            if ly < 1e3:
                return f"{ly:,.2g} light-years" if ly < 10 else f"{ly:,.0f} light-years"
            if ly < 1e9:
                return f"{ly / 1e3:,.0f} thousand light-years" if ly < 1e6 else f"{ly / 1e6:,.0f} million light-years"
            return f"{ly / 1e9:,.0f} billion light-years"

        def finger(k, a, t):
            """A fingertip pointing down at the gold centimetre: the nail is the same width (true size)."""
            g = VGroup()
            if a <= 0.004:
                return g
            drop = (1 - ease((t - t_nail + 0.6) / 1.1)) * 3.0     # slides down into place
            nx = 0.0
            tip = 0.0019 + drop / max(k, 1e-9)                      # metres above the ruler's top edge
            fw, nw = 0.0155, 0.0098
            s = k
            body = rrect_s(nx * s, (tip + 0.04) * s, fw * s, 0.08 * s, fw * s * 0.48)
            g.add(VGroup(*[vm(rrect_s(nx * s + 0.06, (tip + 0.04) * s - 0.1, fw * s + 2 * e, 0.08 * s + 2 * e, fw * s * 0.5 + e),
                              "#000000", o * a) for e, o in ((0.2, 0.08), (0.1, 0.12))]))
            g.add(vm(body, "#C9957A", a))
            g.add(vm(rrect_s(nx * s, (tip + 0.0062) * s, nw * s, 0.0105 * s, nw * s * 0.45), "#F0D2C2", a))
            g.add(vm(rrect_s(nx * s - nw * s * 0.18, (tip + 0.0072) * s, nw * s * 0.28, 0.006 * s, nw * s * 0.12), "#FFF3EC", 0.6 * a))
            g.add(sv(rrect_s(nx * s, (tip + 0.0062) * s, nw * s, 0.0105 * s, nw * s * 0.45), "#B98370", 1.6, 0.8 * a))
            return g

        def scene_at(t, z, a=1.0):
            """Everything at true size, centred on the centimetre, for a view 10^z metres wide."""
            k = FW / 10 ** z                       # screen units per metre
            g = VGroup()
            # ---- deep space: star field, galaxy, universe
            if 12.5 < z < 24:
                sa = gate(z, 12.6, 14.0, 21.6, 23.6) * a
                P = STARS * k
                m = (np.abs(P[:, 0]) < 8) & (np.abs(P[:, 1]) < 4.6)
                if m.any():
                    g.add(vm(discs(P[m], 0.03 + 0.05 * STAR_B[m]), "#BFE7FF", 0.12 * sa))
                    g.add(vm(discs(P[m], 0.012 + 0.02 * STAR_B[m]), "#F2FAFF", 0.9 * sa))
            if 18 < z < 26.5:
                ga = gate(z, 18.3, 20.0, 23.6, 26.0) * a
                c = np.array([-2.6e20, 0.4e20]) * k
                rot = 0.05 * t
                R2 = np.array([[math.cos(rot), -math.sin(rot)], [math.sin(rot), math.cos(rot)]])
                P = (GAL2 @ R2.T) * np.array([1.0, 0.55]) * 5e20 * k + c
                sz = 0.01 + 0.025 * min(1, 1e21 * k / 4)
                for e, o in ((5, 0.05), (2.2, 0.12)):
                    g.add(vm(discs([c], 1.2e20 * k * e / 5), "#FFE6B0", o * ga))
                g.add(vm(discs(P, sz * 2.4), "#9FC8FF", 0.10 * ga))
                g.add(vm(discs(P, sz), "#E8F2FF", 0.75 * ga))
            if 21.0 < z < 27.0:   # other galaxies, everywhere, between our galaxy and the edge
                oa = gate(z, 21.3, 22.6, 25.6, 26.9) * a
                P = GALS * k
                m = (np.abs(P[:, 0]) < 8) & (np.abs(P[:, 1]) < 4.6)
                if m.any():
                    g.add(vm(discs(P[m], 0.035 + 0.04 * GAL_B[m]), "#9FC8FF", 0.12 * oa))
                    g.add(vm(discs(P[m], 0.012 + 0.016 * GAL_B[m]), "#E8F2FF", 0.85 * oa))
            if z > 23.5:
                ua = ramp(z, 23.8, 26.2) * a
                g.add(self.universe((0, 0), 4.4e26 * k, ua))
            # ---- the solar system: Sun to the left, planet orbits around it
            if 9.8 < z < 15.5:
                pa = gate(z, 10.2, 11.4, 13.6, 15.2) * a
                AU = 1.496e11
                sun = np.array([-AU * k, 0.0])
                orbits = [arc(sun, r * AU * k, 0, TAU, 160) for r in (0.39, 0.72, 1.0, 1.52, 5.2, 9.58, 19.2, 30.1)]
                g.add(sv(orbits, MINT, 1.3, 0.35 * pa))
                for e, o in ((0.9, 0.06), (0.45, 0.12), (0.2, 0.25)):
                    g.add(vm(discs([sun], e), "#FFD27A", o * pa))
                g.add(vm(discs([sun], max(0.06, 7e8 * k)), "#FFF2C8", pa))
                angs = (0.7, 2.1, 0.0, 4.0, 1.2, 3.3, 5.1, 2.6)
                pl = [sun + r * AU * k * np.array([math.cos(q + 0.02 * t / r), math.sin(q + 0.02 * t / r)])
                      for r, q in zip((0.39, 0.72, 1.0, 1.52, 5.2, 9.58, 19.2, 30.1), angs)]
                g.add(vm(discs(pl, 0.035), "#E8F2FF", 0.9 * pa))
            # ---- Earth (the city sits on top of it); the Moon's orbit
            if 2.0 < z < 12.5:
                ea = gate(z, 2.2, 3.0, 9.8, 11.8) * a
                R = 6.371e6 * k
                c = (0, -R)
                for e, o in ((1.08, 0.06), (1.045, 0.10), (1.02, 0.16)):
                    g.add(vm(circ(c, R + min((e - 1) * R, (e - 1) * 6), 128), "#8FE3FF", o * ea))
                g.add(vm(circ(c, R, 128), "#123F4A", ea))
                if R < 40:
                    for (dx, dy, rr) in ((-0.3, 0.25, 0.42), (0.28, -0.2, 0.33), (0.05, 0.55, 0.18), (-0.45, -0.4, 0.2)):
                        g.add(vm(circ((c[0] + dx * R, c[1] + dy * R), rr * R, 48), "#2D6B4A", 0.85 * ea))
                    g.add(vm(circ((c[0] + 0.25 * R, c[1] - 0.15 * R), 0.95 * R, 64), "#000814", 0.35 * ea))
                    g.add(vm(circ((c[0] - 0.35 * R, c[1] + 0.35 * R), 0.35 * R, 32), "#FFFFFF", 0.06 * ea))
                g.add(sv(circ(c, R, 128), "#BFF5E6", 1.8, 0.8 * ea))
                if 7 < z < 12:
                    ma = gate(z, 7.6, 8.4, 10.4, 11.6) * a
                    Rm = 3.84e8 * k
                    g.add(sv(arc(c, Rm, 0, TAU, 160), CREAM, 1.1, 0.35 * ma))
                    g.add(vm(discs([(c[0] + Rm * math.cos(2.2), c[1] + Rm * math.sin(2.2))], max(0.03, 1.737e6 * k)), CREAM, ma))
            # ---- a city at night
            if 1.6 < z < 6.0:
                ca = gate(z, 1.8, 2.6, 4.4, 5.6) * a
                blocks = [rect((x - wd / 2) * k, 0, (x + wd / 2) * k, h * k) for x, wd, h in zip(CX, CW, CH)]
                g.add(vm(blocks, "#0E2C22", ca))
                g.add(sv(blocks, "#2E5A47", 1.0, 0.6 * ca))
                g.add(vm(discs(WIN * k, max(0.008, 2.2 * k)), "#FFD98A", 0.85 * ca))
                for e, o in ((0.9, 0.05), (0.45, 0.07)):
                    g.add(vm(rect(-8, 0, 8, 260 * k * e * 2), GOLD, o * ca))
            # ---- a room: wall, floor, desk with the ruler, a lamp, a window at night, a shelf, a door
            if -1.2 < z < 2.6:
                ra = gate(z, -1.0, -0.2, 1.4, 2.4) * a
                s = k
                fl = -0.76
                g.add(vm(rect(-3.4 * s, fl * s, 3.4 * s, 1.9 * s), "#163A2E", 0.85 * ra))
                g.add(vm(rect(-3.4 * s, (fl - 0.5) * s, 3.4 * s, fl * s), "#2B2216", 0.9 * ra))
                g.add(sv(seg_pts((-3.4 * s, fl * s), (3.4 * s, fl * s)), CREAM, 2, 0.5 * ra))
                # window with night sky
                g.add(vm(rect(-2.7 * s, 0.15 * s, -1.4 * s, 1.35 * s), "#0A1A2A", ra))
                g.add(vm(discs(np.array([[-2.5, 1.2], [-2.1, 0.9], [-1.7, 1.25], [-1.9, 0.5], [-2.4, 0.4]]) * s, 0.012 * s), "#F2FAFF", ra))
                g.add(sv(np.concatenate([rect(-2.7 * s, 0.15 * s, -1.4 * s, 1.35 * s), seg_pts((-2.05 * s, 0.15 * s), (-2.05 * s, 1.35 * s))]),
                         CREAM, 2.5, 0.7 * ra))
                # desk + legs
                g.add(vm(rect(-0.75 * s, -0.045 * s, 0.75 * s, -0.012 * s), "#8A6A3E", ra))
                g.add(vm([rect(x * s - 0.03 * s, fl * s, x * s + 0.03 * s, -0.045 * s) for x in (-0.68, 0.68)], "#6E5430", ra))
                # desk lamp + its light
                lp = np.array([0.45, 0.42]) * s
                g.add(sv(polyline([(0.6 * s, -0.012 * s), (0.62 * s, 0.25 * s), (0.45 * s, 0.42 * s)]), CREAM, 3, 0.8 * ra))
                g.add(vm(poly([lp + np.array([-0.1, -0.02]) * s, lp + np.array([0.1, -0.02]) * s, lp + np.array([0.05, 0.08]) * s,
                               lp + np.array([-0.05, 0.08]) * s]), CREAM, ra))
                g.add(vm(poly([lp + np.array([-0.08, -0.02]) * s, lp + np.array([0.08, -0.02]) * s, (0.25 * s, -0.012 * s),
                               (-0.15 * s, -0.012 * s)]), "#FFF4D6", 0.10 * ra))
                for e, o in ((0.5, 0.05), (0.25, 0.08)):
                    g.add(vm(discs([lp], e * s), "#FFF4D6", o * ra))
                # shelf with books, door
                g.add(vm(rect(1.0 * s, 0.9 * s, 1.8 * s, 0.94 * s), "#8A6A3E", ra))
                cols = ["#C0573E", "#3F7F6B", "#E9C46A", "#8FA3B8", "#B55D7A"]
                g.add(VGroup(*[vm(rect((1.05 + 0.13 * i) * s, 0.94 * s, (1.15 + 0.13 * i) * s, (1.1 + 0.05 * (i % 3)) * s), cols[i % 5], 0.8 * ra)
                               for i in range(6)]))
                g.add(vm(rect(2.2 * s, fl * s, 3.05 * s, 1.25 * s), "#24493B", ra))
                g.add(sv(rect(2.2 * s, fl * s, 3.05 * s, 1.25 * s), CREAM, 2, 0.5 * ra))
                g.add(vm(discs([(2.95 * s, 0.2 * s)], 0.03 * s), GOLD, ra))
            # ---- the ruler (true size), the fingertip, then a gold 'you are here' point once it is tiny
            cm = 0.01 * k
            if cm > 0.02:
                sl = 0.5 + 0.42 * math.sin(t * 1.9)
                g.add(self.ruler(0, 0, cm, a * c01((cm - 0.02) / 0.1), span=14.5, slide=sl))
            fa = a * ramp(t, t_nail - 0.5, t_nail + 0.3) * (1 - ramp(z, -1.4, -0.9))
            if fa > 0:
                g.add(finger(k, fa, t))
                g.add(txt("about the width of a fingernail", 26, (3.9, -2.45), CREAM,
                          fa * win_a(t, t_nail - 0.2, w("hook", "Now") + 0.2, 0.3)))
            if z > -1.0:
                g.add(glow_dot((0, 0), 0.05, GOLD, a * ramp(z, -1.0, 0.2) * (1 - ramp(z, 25.5, 27))))
            # labels
            Re = 6.371e6 * k
            labs = [("1 cm", -1.78, (-5.2, 2.6), GOLD), ("a room", 0.72, (0, -2.05), CREAM),
                    ("a city", 3.45, (0, 2.35), CREAM), ("Earth", 7.45, (0, max(-2.45, -2 * Re - 0.4)), CREAM),
                    ("the solar system", 12.35, (-2.6, 2.6), CREAM), ("our galaxy", 21.45, (-2.2, -2.15), CREAM),
                    ("the observable universe", 27.45, (0, 2.8), MINT)]
            for s_, zz, pos, col in labs:
                if s_ == "1 cm":
                    la = 1 - ramp(z, -1.6, -1.0)
                elif s_ == "the observable universe":
                    la = ramp(z, 26.7, 27.4)
                else:
                    la = math.exp(-((z - zz) / 1.0) ** 2)
                if la > 0.02:
                    g.add(txt(s_, 34, pos, col, la * a))
            return g

        def f(t):
            g = VGroup()
            z = self.zoom_hook(t)
            if t < t_split + 1.2:
                a = 1 - ramp(t, t_split, t_split + 1.2)
                g.add(scene_at(t, z, max(a, 0.0)))
                # speed: radial streaks while the zoom races
                v = (self.zoom_hook(t + 0.05) - self.zoom_hook(t - 0.05)) / 0.1
                sa = c01((v - 2.5) / 3.0) * a
                if sa > 0.01:
                    ph = (t * 2.2) % 1.0
                    r0 = STREAK_R * (1 - 0.5 * ph)
                    L = 0.25 + 0.5 * sa
                    a0 = np.stack([r0 * np.cos(STREAK_A), r0 * np.sin(STREAK_A)], 1)
                    a1 = np.stack([(r0 - L) * np.cos(STREAK_A), (r0 - L) * np.sin(STREAK_A)], 1)
                    g.add(sv([seg_pts(p, q) for p, q in zip(a0, a1)], "#E8F6F0", 1.2, 0.2 * sa))
                # the scale readout under the picture
                ra = win_a(t, w("hook", "pull") - 0.2, t_split + 0.2, 0.3) * a
                if ra > 0:
                    g.add(txt("view: " + fmt_view(z), 26, (0, -2.95), DIM, ra, font=MONO))
                if t > w("hook", "see"):
                    g.add(txt("93 billion light-years across", 26, (0, -2.62), DIM,
                              win_a(t, w("hook", "see") + 0.3, t_split + 0.6) * (1 - ra)))
            return g
        self.layer(f, 0, t_split + 1.3, z=0)
        self.scene_at = scene_at

    # ================= the balance (claim → gut) =================
    def build_balance(self):
        t_split = self.t_split
        t_eq = w("hook", "exactly")
        t_no = w("gut", "no")
        t_more = w("gut", "More")
        t_out = PH["promise"] + 0.6
        self.t_bal_out = t_out
        t_eq2 = w("hook", "Exactly", 2)
        rng = np.random.default_rng(41)
        NP = 140
        launch = np.sort(rng.uniform(t_split + 1.1, t_no - 1.3, NP))
        fly = rng.uniform(0.9, 1.4, NP)
        src_u = rng.uniform(0.0, 1.0, NP)
        rr = np.sqrt(rng.uniform(0, 1, NP)) * 0.92
        an = rng.uniform(0, TAU, NP)
        bend = rng.uniform(0.6, 1.6, NP)

        def f(t):
            g = VGroup()
            s = ramp(t, t_split, t_split + 1.3)
            bal = ramp(t, t_no - 0.6, t_no + 0.2)
            a_out = 1 - ramp(t, t_out - 0.8, t_out)
            th = 0.0
            th -= 0.12 * ramp(t, t_no, t_no + 0.9)
            th -= 0.08 * ramp(t, t_more, t_more + 0.9)
            th += 0.012 * math.sin(t * 2.3) * bal
            # items: before the balance they float; then ride the pans
            pl, pr = self.pans(th)
            lpos = lerp(np.array([-4.0, 0.2]), pl + np.array([0, 0.25]), bal)
            rpos = lerp(np.array([4.0, 0.35]), pr + np.array([0, 0.98]), bal)
            ur = lerp(lerp(4.4e26 * FW / 10 ** 27.45, 2.0, ease(s)), 0.95, bal)
            cmw = lerp(lerp(0.1, 2.2, ease(s)), 1.5, bal)
            a = s * a_out
            if a > 0.004:
                if bal > 0:
                    g.add(self.balance(*self.PIV, th, bal * a, lambda p, aa: VGroup(), lambda p, aa: VGroup()))
                g.add(self.universe(rpos if bal > 0 else lerp(np.array([0, 0]), rpos, ease(s)), ur, a))
                g.add(self.ruler(lpos[0], lpos[1], cmw, a * ramp(t, t_split + 0.2, t_split + 1.0), span=0.5,
                                 slide=0.5 + 0.4 * math.sin(t * 1.9)))
                # the pairing, shown before it is explained: points stream out of the cm, each to its own place
                pa = a * (1 - ramp(t, t_no - 0.9, t_no - 0.4))
                if pa > 0 and t > launch[0]:
                    yb = lpos[1] + 0.36 * cmw * 0.42
                    src = np.stack([lpos[0] + (src_u - 0.5) * cmw, np.full(NP, yb)], 1)
                    dst = rpos + np.stack([rr * ur * np.cos(an), rr * ur * np.sin(an)], 1)
                    q = np.clip((t - launch) / fly, 0, 1)
                    on = t > launch
                    qq = q * q * (3 - 2 * q)
                    mid = (src + dst) / 2 + np.stack([np.zeros(NP), bend], 1)
                    P = (1 - qq)[:, None] ** 2 * src + 2 * ((1 - qq) * qq)[:, None] * mid + qq[:, None] ** 2 * dst
                    flying = on & (q < 1)
                    landed = q >= 1
                    if flying.any():
                        tail = (1 - np.clip(qq - 0.08, 0, 1))[:, None] ** 2 * src + 2 * ((1 - np.clip(qq - 0.08, 0, 1)) * np.clip(qq - 0.08, 0, 1))[:, None] * mid + np.clip(qq - 0.08, 0, 1)[:, None] ** 2 * dst
                        g.add(sv([seg_pts(p0, p1) for p0, p1 in zip(tail[flying], P[flying])], GOLD, 2.0, 0.55 * pa))
                        g.add(vm(discs(P[flying], 0.04), "#FFF2C8", pa))
                    if landed.any():
                        g.add(vm(discs(P[landed], 0.05), GOLD, 0.18 * pa))
                        g.add(vm(discs(P[landed], 0.022), "#FFE7A8", 0.9 * pa))
                # "=" and the claim words
                ea = win_a(t, t_eq, t_no + 0.2, 0.3) * a_out
                if ea > 0:
                    pulse = 1 + 0.22 * bump(t, t_eq - 0.05, 0.6) + 0.22 * bump(t, t_eq2 - 0.05, 0.6)
                    g.add(txt("=", 120, (0, 0.35), GOLD, ea, scale=pulse))
                    g.add(txt("same number of points", 30, (0, -1.35), INK, ea))
                # 29-digit count
                tn = w("gut", "number")
                if t > tn - 0.3:
                    num = "88,000,000,000,000,000,000,000,000,000"
                    rv = ramp(t, tn - 0.2, w("gut", "long") + 0.2)
                    ca = win_a(t, tn - 0.3, w("gut", "And") + 0.6, 0.3)
                    g.add(soft_rect(0, 3.1, 12.4, 0.75, MINT, 0.35 * ca * rv, r=0.3))
                    g.add(txt(num, 54, (0, 3.1), INK, ca, reveal=rv))
                    g.add(txt("centimetres to cross the universe: a 29-digit number", 26, (0, 2.45), MINT, ca * rv))
                # width / height / depth arrows on the universe
                for word, vec, lab in (("width", (1, 0), "width"), ("height", (0, 1), "height"),
                                       ("depth", (0.62, 0.5), "depth")):
                    tw0 = w("gut", word)
                    aa = win_a(t, tw0 - 0.1, t_out - 0.6, 0.25) * a
                    if aa > 0:
                        c = rpos
                        v = np.array(vec, float) / np.hypot(*vec)
                        p0, p1 = c - v * ur * 1.05, c + v * ur * 1.05
                        pr2 = lerp(c, p1, ramp(t, tw0 - 0.1, tw0 + 0.35))
                        pl2 = lerp(c, p0, ramp(t, tw0 - 0.1, tw0 + 0.35))
                        g.add(glow_line(seg_pts(pl2, pr2), INK, 2.2, 0.8 * aa, halo=False))
                        g.add(txt(lab, 22, p1 + v * 0.32 + np.array([0, 0.05]), INK, aa))
            return g
        self.layer(f, t_split - 0.1, t_out + 0.1, z=2)

    # ================= PROMISE: bigger and bigger spaces, and the teaser =================
    def build_promise(self):
        t0 = PH["promise"]
        tb = [t0 + 0.15, w("promise", "bigger", 2), w("promise", "spaces"), w("promise", "spaces") + 0.5]
        t_brk = w("promise", "breaks")
        t_end = w("promise", "by") - 0.3
        t_draw = w("promise", "drawn")
        t_sq = w("promise", "square")
        t_out = PH["point"] - 0.1

        def ladder(t):
            g = VGroup()
            a = win_a(t, t0 - 0.2, t_end + 0.5, 0.35)
            if a <= 0:
                return g
            xs = [-5.0, -2.1, 1.3, 4.7]
            for i, (x, tt) in enumerate(zip(xs, tb)):
                p = ramp(t, tt - 0.25, tt + 0.25)
                if p <= 0:
                    continue
                aa = a * p
                y = 0.5 + 0.25 * (1 - p)
                if i == 0:
                    g.add(glow_line(seg_pts((x - 0.5, y), (x + 0.5, y)), GOLD, 5, aa))
                elif i == 1:
                    g.add(glow_line(seg_pts((x - 1.2, y), (x + 1.2, y)), MINT, 4, aa))
                    for sgn in (-1, 1):
                        tip = np.array([x + sgn * 1.45, y])
                        g.add(vm(poly([tip, tip + np.array([-sgn * 0.22, 0.12]), tip + np.array([-sgn * 0.22, -0.12])]), MINT, aa))
                elif i == 2:
                    g.add(vm(rect(x - 0.9, y - 0.9, x + 0.9, y + 0.9), MINT, 0.22 * aa))
                    g.add(sv(rect(x - 0.9, y - 0.9, x + 0.9, y + 0.9), MINT, 3, aa))
                else:
                    s = 0.8
                    o = np.array([0.42, 0.36])
                    f0 = [(x - s, y - s), (x + s, y - s), (x + s, y + s), (x - s, y + s)]
                    f1 = [tuple(np.array(q) + o) for q in f0]
                    g.add(vm(poly(f0), MINT, 0.16 * aa))
                    edges = [poly(f0), poly(f1)] + [seg_pts(np.array(q), np.array(q) + o) for q in f0]
                    g.add(sv(edges, MINT, 2.5, aa))
                g.add(txt(["1 cm", "endless line", "square", "space"][i], 26, (x + (0.2 if i == 3 else 0), -0.95),
                          DIM, aa))
            # the crack: a rose jag across the row on "breaks"
            ca = win_a(t, t_brk - 0.1, t_end + 0.5, 0.2)
            if ca > 0:
                jag = [(-6.5, 2.1), (-3.2, 1.8), (-0.6, 2.25), (2.0, 1.75), (4.4, 2.2), (6.6, 1.9)]
                n = ramp(t, t_brk - 0.1, t_brk + 0.4) * (len(jag) - 1)
                pts = jag[: int(n) + 1]
                if int(n) < len(jag) - 1:
                    i = int(n)
                    pts = pts + [tuple(np.array(jag[i]) + (np.array(jag[i + 1]) - np.array(jag[i])) * (n - i))]
                g.add(glow_line(polyline(pts), ROSE, 3, ca))
                g.add(txt("?", 70, (0, 2.0 + 0.6), ROSE, ca * 0.0))
            return g

        S, C = 4.6, np.array([0.0, 0.35])

        def teaser(t):
            g = VGroup()
            a = win_a(t, t_end - 0.1, t_out, 0.5)
            if a <= 0:
                return g
            x0, y0 = C - S / 2
            g.add(shadow_rect(C[0], C[1], S, S, 0.8 * a, r=0.04))
            g.add(vm(rect(x0, y0, x0 + S, y0 + S), mix(BG, MINT, 0.12), 0.9 * a))
            g.add(sv(rect(x0, y0, x0 + S, y0 + S), MINT, 2.5, a))
            prog = ramp(t, t_draw - 1.0, t_sq + 0.6)
            P = hil_prefix(5, prog) * S + np.array([x0, y0])
            g.add(glow_line(polyline(P), GOLD, 2.6, a))
            if 0 < prog < 1:
                g.add(glow_dot(P[-1], 0.06, "#FFF2C8", a))
            return g
        self.layer(ladder, t0 - 0.3, t_end + 0.6, z=1)
        self.layer(teaser, t_end - 0.2, t_out + 0.1, z=1)

    # ================= POINT: no size, endless, the hotel's bus =================
    def build_point(self):
        t0, t1 = PH["point"] - 0.3, PH["pairing"] - 0.2
        t_ink, t_pos = w("point", "dot"), w("point", "perfect")
        t_zoom, t_never = w("point", "Zoom"), w("point", "never")
        t_inf = w("point", "infinite")
        t_hotel = w("point", "remember")
        t_bus = w("point", "bus")
        t_fit = w("point", "fit")
        t_which = w("point", "which")
        ZC = np.array([-2.2, -0.55])

        def f(t):
            g = VGroup()
            a = win_a(t, t0, t1, 0.5)
            # ruler cm across the top-left half; the camera of this section is the local log zoom zl
            zl = 3.6 * ease((t - t_zoom) / (t_never + 0.6 - t_zoom))
            side = 1 - ramp(t, t_hotel - 0.4, t_hotel + 0.8)
            cmw = 8.0 * 10 ** zl
            px = 0.37                     # the chosen point, as a fraction of the cm
            cx = ZC[0] - (px - 0.5) * cmw  # zoom about the point
            ra = a * side
            if zl < 0.3:
                g.add(self.ruler(cx, ZC[1], cmw, ra * (1 - ramp(zl, 0.1, 0.3)), span=0.2, ticks=True,
                                 body=1 - ramp(zl, 0.0, 0.3)))
            if zl > 0.02:   # deep inside the centimetre: the gold band fills the screen, ticks keep splitting
                yb0 = ZC[1] + 0.36 * 8.0 * 0.42
                za = ra * ramp(zl, 0.02, 0.25)
                g.add(soft_rect(0, yb0, 15.5, 0.26, GOLD, za, r=0.02))
                g.add(vm(rrect(0, yb0, 15.5, 0.26, 0.02), GOLD, za))
            # finer and finer ticks while zooming (powers of ten below the mm)
            if zl > 0.05:
                yb = ZC[1] + 0.36 * 8.0 * 0.42
                ts = []
                for lvl in range(1, 6):
                    sp = cmw / 10 ** lvl
                    if sp < 0.12 or sp > 30:
                        continue
                    va = c01((sp - 0.12) / 0.4)
                    n0, n1 = int((-7.2 - cx) / sp) - 1, int((7.2 - cx) / sp) + 1
                    xs = cx + np.arange(n0, n1) * sp
                    xs = xs[(xs > -7.3) & (xs < 7.3)]
                    L = 0.18 + 0.1 * min(3, math.log10(sp / 0.12 + 1))
                    ts.append((np.concatenate([seg_pts((x, yb - 0.05), (x, yb - 0.05 - L)) for x in xs]) if len(xs) else
                               np.zeros((0, 3)), va))
                for pts, va in ts:
                    g.add(sv(pts, GOLD, 2.0, 0.75 * va * ra))
                mag = 10 ** zl
                g.add(txt(f"×{int(round(mag)):,}" if mag < 1e4 else "×10,000", 30, (5.4, 2.9), GOLD,
                          ra * win_a(t, t_zoom + 0.3, t_hotel, 0.3)))
                # points never run out: a sprinkle of gold points between the ticks
                rng = np.random.default_rng(int(zl * 7))
                xs = rng.uniform(-7, 7, 26)
                g.add(vm(discs(np.stack([xs, np.full(26, yb)], 1), 0.05), "#FFF8E4",
                         0.8 * ra * win_a(t, t_zoom + 0.6, t_hotel, 0.3)))
            # ink blob vs a perfect point
            ink = win_a(t, t_ink - 0.2, t_pos + 0.6, 0.25)
            yb = ZC[1] + 0.36 * 8.0 * 0.42
            if ink > 0:
                sh = 1 - ramp(t, t_pos - 0.1, t_pos + 0.5)
                rng = np.random.default_rng(4)
                blob = [(ZC[0] + 0.42 * sh * (1 + 0.25 * rng.uniform(-1, 1)) * math.cos(q),
                         yb + 0.42 * sh * (1 + 0.25 * rng.uniform(-1, 1)) * math.sin(q))
                        for q in np.linspace(0, TAU, 14, endpoint=False)]
                if sh > 0.02:
                    g.add(vm(poly(blob), "#06140F", 0.92 * ink))
                    g.add(txt("a dot of ink", 26, (ZC[0], yb + 0.85), DIM, ink * sh))
            pa = a * ramp(t, t_pos - 0.05, t_pos + 0.4) * side
            if pa > 0:
                cr = 0.5
                g.add(sv(np.concatenate([seg_pts((ZC[0] - cr, yb), (ZC[0] - 0.12, yb)), seg_pts((ZC[0] + 0.12, yb), (ZC[0] + cr, yb)),
                                         seg_pts((ZC[0], yb - cr), (ZC[0], yb - 0.12)), seg_pts((ZC[0], yb + 0.12), (ZC[0], yb + cr))]),
                         INK, 1.5, 0.8 * pa * (1 - ramp(t, t_zoom, t_zoom + 0.5))))
                g.add(glow_dot((ZC[0], yb), 0.045, "#FFF2C8", pa))
                g.add(txt("a position, no size", 26, (ZC[0], yb + 0.85), INK, pa * win_a(t, t_pos, t_zoom + 0.3, 0.25)))
            # both sides infinite
            ia = win_a(t, t_inf - 0.15, t_hotel + 0.3, 0.3) * a
            if ia > 0:
                g.add(txt("∞", 120, (-2.2, 2.45), GOLD, ia))
                g.add(txt("∞", 120, (3.4, 2.45), MINT, ia))
                g.add(txt("points in 1 cm", 24, (-2.2, 1.45), DIM, ia))
                g.add(txt("points in the universe", 24, (3.4, 1.45), DIM, ia))
            # the infinite hotel, small: a corridor of doors and the bus that never fits
            ha = win_a(t, t_hotel - 0.2, t_which - 0.1, 0.45) * a
            if ha > 0:
                g.add(self.corridor(np.array([-0.9, 0.35]), ha, t, t_bus, t_fit))
            # which infinity is bigger?
            qa = win_a(t, t_which - 0.2, t1, 0.35) * a
            if qa > 0:
                g.add(txt("∞", 130, (-2.6, 0.6), GOLD, qa))
                g.add(txt("∞", 130, (2.6, 0.6), MINT, qa))
                g.add(txt("?", 110, (0, 0.6 + 0.08 * math.sin(t * 3)), INK, qa))
                g.add(txt("1 cm", 28, (-2.6, -0.65), DIM, qa))
                g.add(txt("the universe", 28, (2.6, -0.65), DIM, qa))
            return g
        self.layer(f, t0, t1, z=1)

    def corridor(self, c, a, t, t_bus, t_fit):
        """The infinite hotel in miniature: doors receding to a vanishing point, NO VACANCY, a gold bus of points."""
        g = VGroup()
        vx, vy = c[0] + 4.2, c[1] + 0.2
        for s in range(1, 15):
            d = 0.82 ** (s - 1)
            x = vx - 4.6 * d
            h = 1.9 * d
            wd = 0.62 * d
            y0 = vy - 0.45 - 0.9 * d
            g.add(vm(rect(x - wd / 2, y0, x + wd / 2, y0 + h), mix(BG, CREAM, 0.18), a * (0.9 - 0.04 * s)))
            g.add(sv(rect(x - wd / 2, y0, x + wd / 2, y0 + h), CREAM, 1.4, a * 0.6 * d + 0.1 * a))
            g.add(vm(discs([(x + wd * 0.3, y0 + h * 0.45)], 0.025 * d + 0.006), GOLD, a))
            if s <= 6:
                g.add(txt(str(s), 18, (x, y0 + h + 0.16 * d + 0.05), DIM, a * d, scale=max(0.5, d)))
        floor = seg_pts((vx - 6.0, vy - 1.4), (vx, vy - 0.45))
        g.add(sv(floor, CREAM, 1.2, 0.35 * a))
        g.add(txt("the infinite hotel", 26, (c[0] + 1.6, c[1] + 2.05), CREAM, a))
        # bus
        bt = ramp(t, t_bus - 1.2, t_bus + 0.3)
        if bt > 0:
            bx = lerp(-8.5, c[0] - 0.9, bt)
            by = c[1] - 1.75
            g.add(shadow_rect(bx, by, 2.8, 0.9, 0.8 * a, r=0.18))
            g.add(vm(rrect(bx, by, 2.8, 0.9, 0.18), GOLD, a))
            rng = np.random.default_rng(9)
            wins = [rrect(bx - 1.05 + 0.42 * i, by + 0.12, 0.3, 0.3, 0.05) for i in range(6)]
            g.add(vm(wins, "#20302A", a))
            pts = np.stack([bx - 1.05 + rng.uniform(-0.12, 0.12, 60) + 0.42 * rng.integers(0, 6, 60),
                            by + 0.12 + rng.uniform(-0.1, 0.1, 60)], 1)
            g.add(vm(discs(pts, 0.018), "#FFF2C8", a))
            g.add(vm(discs([(bx - 0.85, by - 0.48), (bx + 0.85, by - 0.48)], 0.16), "#0A1410", a))
            g.add(txt("the points of 1 cm", 22, (bx, by - 0.85), GOLD, a * ramp(t, t_bus, t_bus + 0.5)))
            na = ramp(t, t_fit - 0.1, t_fit + 0.3)
            if na > 0:
                g.add(self.stamp("NEVER FITS", (bx + 0.2, by + 0.95), na * a, ROSE))
        return g

    def stamp(self, s, c, a, color, size=30, ang=0.12):
        g = VGroup()
        sc = 1 + 0.5 * (1 - ease(a))
        wd, ht = tw(s, size, MONO) + 0.4, 0.55
        box = VGroup(sv(rrect(c[0], c[1], wd, ht, 0.08), color, 3.5, a), txt(s, size, c, color, a, font=MONO))
        return box.scale(sc).rotate(ang, about_point=np.array([c[0], c[1], 0]))

    # ================= PAIRING: musical chairs =================
    def build_pairing(self):
        t0, t1 = PH["pairing"] - 0.2, PH["shadow"] - 0.1
        t_walk = w("pairing", "Like")
        t_one = w("pairing", "One")
        t_stand, t_empty = w("pairing", "Nobody"), w("pairing", "empty")
        t_same = w("pairing", "Same")
        n = 7
        xs = np.linspace(-4.2, 4.2, n)
        rng = np.random.default_rng(12)
        starts = np.stack([rng.uniform(-6, 6, n), rng.uniform(1.8, 2.9, n)], 1)

        def person(p, a, col=GOLD):
            g = VGroup()
            g.add(vm(discs([(p[0], p[1] + 0.62)], 0.17), col, a))
            g.add(vm(rrect(p[0], p[1] + 0.12, 0.42, 0.62, 0.2), col, a))
            return g

        def chair(x, a):
            y = -1.25
            parts = [rect(x - 0.36, y, x + 0.36, y + 0.09), rect(x + 0.27, y, x + 0.36, y + 0.75),
                     rect(x - 0.33, y - 0.6, x - 0.26, y), rect(x + 0.26, y - 0.6, x + 0.33, y)]
            return vm(parts, MINT, a)

        def f(t):
            g = VGroup()
            a = win_a(t, t0, t1, 0.45)
            g.add(txt("two crowds you can't count", 30, (0, 3.2), DIM, a * win_a(t, t0, t_walk + 0.4, 0.3)))
            for i in range(n):
                g.add(chair(xs[i], a * ramp(t, t0 + 0.08 * i, t0 + 0.5 + 0.08 * i)))
            for i in range(n):
                tw0 = t_walk + 0.2 * i
                tsit = t_one + 0.22 * i
                p = lerp(starts[i], np.array([xs[i] - 0.02, 1.2]), ease((t - tw0) / 1.6))
                p = lerp(p, np.array([xs[i] - 0.05, -1.14]), ease((t - tsit) / 0.6))
                bob = 0.05 * math.sin(t * 6 + i) * (1 - ramp(t, tsit, tsit + 0.6))
                g.add(person(p + np.array([0, bob]), a * ramp(t, t0 + 0.3, t0 + 0.9)))
                la = ramp(t, tsit + 0.4, tsit + 0.8) * a
                if la > 0:
                    g.add(vm(discs([(xs[i], -2.05)], 0.07 * (1 + 0.6 * bump(t, tsit + 0.4, 0.5))), GOLD, la))
            ca = win_a(t, t_stand - 0.1, t1, 0.25) * a
            if ca > 0:
                g.add(txt("nobody standing", 28, (-2.6, 2.05), INK, ca))
                g.add(txt("no chair empty", 28, (2.6, 2.05), INK, a * win_a(t, t_empty - 0.3, t1, 0.25)))
            sa = win_a(t, t_same - 0.1, t1, 0.3) * a
            if sa > 0:
                g.add(self.hud_card("same size  =  a perfect pairing", (0, 1.75 + 1.4), sa, 30, INK, GOLD))
            return g
        self.layer(f, t0, t1, z=1)

    # ================= SHADOW: short stick, long stick, a lamp =================
    LAMP = np.array([0.0, 2.7])
    YS, YL = 1.9, -2.1

    def lamp(self, p, a, on=1.0):
        g = VGroup()
        if a <= 0:
            return g
        for r, o in ((1.6, 0.04), (0.9, 0.07), (0.45, 0.12)):
            g.add(vm(discs([p], r), "#FFF4D6", o * a * on))
        g.add(vm(poly([(p[0] - 0.42, p[1] + 0.05), (p[0] + 0.42, p[1] + 0.05), (p[0] + 0.2, p[1] + 0.42),
                       (p[0] - 0.2, p[1] + 0.42)]), CREAM, a))
        g.add(vm(discs([p], 0.11), "#FFF8E4", a))
        return g

    def build_shadow(self):
        t0, t1 = PH["shadow"] - 0.2, PH["bowl"] + 1.3
        t_short, t_long, t_lamp = w("shadow", "short"), w("shadow", "long"), w("shadow", "lamp")
        t_cast, t_back = w("shadow", "casts"), w("shadow", "And", 2)
        t_perf, t_ly = w("shadow", "perfect"), w("shadow", "light-year")
        t_spread = w("shadow", "Length")
        L, Y0, Y1 = self.LAMP, self.YS, self.YL
        k = (L[1] - Y1) / (L[1] - Y0)

        def f(t):
            g = VGroup()
            a = win_a(t, t0, t1 + 0.6, 0.45)
            a_late = 1 - ramp(t, PH["bowl"] + 0.2, PH["bowl"] + 1.3)   # fades into the bowl
            sa = a * ramp(t, t0 + 0.2, t0 + 0.7)
            la = a * ramp(t, t_long - 0.2, t_long + 0.3) * a_late
            lp = a * ramp(t, t0 + 0.4, t0 + 0.9) * (t < PH["bowl"] - 0.1)
            g.add(self.lamp(L, lp))
            if la > 0:
                g.add(glow_line(seg_pts((-0.8 * k, Y1), (0.8 * k, Y1)), MINT, 5, la))
                lab = "a long stick" if t < t_ly - 0.2 else "1 light-year"
                g.add(txt(lab, 26, (0, Y1 - 0.5), MINT, la))
                if t > t_ly - 0.2:
                    g.add(txt("NOT TO SCALE", 18, (5.6, -2.3), DIM, la * ramp(t, t_ly, t_ly + 0.4), font=MONO))
            if sa > 0 and t < PH["bowl"] + 0.2:
                g.add(glow_line(seg_pts((-0.8, Y0), (0.8, Y0)), GOLD, 6, sa))
                g.add(txt("1 cm", 24, (-1.45, Y0), GOLD, sa * a_late))
            # one scanning ray: short → long, then long → short
            ra = win_a(t, t_cast - 0.3, t_perf, 0.3) * a
            if ra > 0:
                if t < t_back:
                    xs = 0.75 * math.sin(1.4 * (t - t_cast))
                    col_from, p_from = GOLD, (xs, Y0)
                else:
                    xs = 0.75 * math.sin(1.4 * (t - t_back) + 1.2)
                    col_from, p_from = MINT, (xs * k, Y1)
                g.add(self.ray(L, (xs, Y0), (xs * k, Y1), ra))
                g.add(glow_dot((xs, Y0), 0.07, "#FFF2C8", ra))
                g.add(glow_dot((xs * k, Y1), 0.07, MINT, ra))
            # the fan: a perfect pairing
            fa = win_a(t, t_perf - 0.2, PH["bowl"] + 0.4, 0.35) * a
            if fa > 0:
                n = 13 if t < t_spread else 25
                xs = np.linspace(-0.78, 0.78, n)
                rays = [seg_pts((x, Y0), (x * k, Y1)) for x in xs]
                g.add(sv(rays, "#FFF4D6", 1.2, 0.35 * fa * a_late))
                g.add(vm(discs(np.stack([xs, np.full(n, Y0)], 1), 0.045), "#FFF2C8", fa))
                g.add(vm(discs(np.stack([xs * k, np.full(n, Y1)], 1), 0.06), MINT, fa * a_late))
            spa = win_a(t, t_spread - 0.1, PH["bowl"] - 0.2, 0.3) * a
            if spa > 0:
                g.add(txt("length doesn't add points", 28, (4.2, 2.2), INK, spa))
                g.add(txt("it spreads them out", 28, (4.2, 1.7), DIM, spa * ramp(t, w("shadow", "spreads") - 0.2, w("shadow", "spreads") + 0.3)))
            return g
        self.layer(f, t0, t1 + 0.7, z=1)

    def ray(self, L, p_mid, p_end, a):
        g = VGroup()
        cone = poly([L, (p_end[0] - 0.08, p_end[1]), (p_end[0] + 0.08, p_end[1])])
        g.add(vm(cone, "#FFF4D6", 0.07 * a))
        g.add(sv(seg_pts(L, p_end), "#FFF4D6", 1.8, 0.55 * a))
        return g

    # ================= BOWL: bend the cm, the endless line =================
    def build_bowl(self):
        t0, t1 = PH["bowl"] - 0.1, self.SW1
        t_bend, t_lamp = w("bowl", "Bend"), w("bowl", "lamp")
        t_near, t_rim = w("bowl", "Near"), w("bowl", "Toward")
        t_whole = w("bowl", "whole")
        t_tips = w("bowl", "two")
        t_hotel = w("bowl", "hotel's")
        t_up = w("bowl", "up")
        t_room = w("bowl", "room")
        C, R = np.array([0.0, 1.0]), 1.75
        FY = C[1] - R

        def bowl_pt(u, b):
            """u in [-1, 1] along the cm; b = bend 0 (straight at y=YS) .. 1 (lower semicircle)."""
            th = u * PI / 2
            straight = np.array([u * 0.8, self.YS])
            curved = C + R * np.array([math.sin(th), -math.cos(th)])
            return lerp(straight, curved, b)

        def f(t):
            g = VGroup()
            a = win_a(t, t0, t1, 0.35)
            b = ramp(t, t_bend, t_bend + 1.6)
            lamp_p = lerp(self.LAMP, C, ramp(t, t_lamp - 0.5, t_lamp + 0.3))
            g.add(self.lamp(lamp_p, a))
            # floor: the endless line
            fa = a * ramp(t, t_bend + 0.6, t_bend + 1.4)
            if fa > 0:
                g.add(glow_line(seg_pts((-7.6, FY), (7.6, FY)), MINT, 4 * (1 + 0.8 * bump(t, w("bowl", "Forever") - 0.1, 0.9)), fa))
                for sgn in (-1, 1):
                    g.add(txt("∞", 54, (sgn * 6.55, FY + 0.45), MINT, fa * ramp(t, t_whole - 0.3, t_whole + 0.4)))
                g.add(txt("a line that never ends", 26, (0, FY - 0.5), MINT, fa * win_a(t, t_bend + 0.6, t_near, 0.3)))
            us = np.linspace(-0.985, 0.985, 70)
            P = np.array([bowl_pt(u, b) for u in us])
            g.add(glow_line(polyline(P), GOLD, 6, a))
            # one ray near the bottom, then racing to the rim
            ra = win_a(t, t_near - 0.2, t_whole + 0.2, 0.3) * a
            if ra > 0:
                if t < t_rim:
                    u = 0.18 * math.sin(1.7 * (t - t_near))
                else:
                    q = ease((t - t_rim) / (t_whole - t_rim - 0.1))
                    u = 0.18 + (0.985 - 0.18) * q
                for sgn in ((1,) if t < t_rim else (1, -1)):
                    th = sgn * u * PI / 2
                    p = C + R * np.array([math.sin(th), -math.cos(th)])
                    x = C[0] + R * math.tan(th)
                    xe = max(-9.0, min(9.0, x))
                    g.add(self.ray(C, p, (xe, FY), ra))
                    g.add(glow_dot(p, 0.07, "#FFF2C8", ra))
                    if abs(x) < 7.4:
                        g.add(glow_dot((x, FY), 0.08, MINT, ra))
            # the whole fan: every point of the line comes from the bowl
            wa = win_a(t, t_whole - 0.1, t1, 0.4) * a
            if wa > 0:
                ths = np.linspace(-PI / 2 * 0.94, PI / 2 * 0.94, 31)
                pts = C + R * np.stack([np.sin(ths), -np.cos(ths)], 1)
                xs = C[0] + R * np.tan(ths)
                rays = [seg_pts(C, (max(-9, min(9, x)), FY)) for x in xs]
                g.add(sv(rays, "#FFF4D6", 1.0, 0.3 * wa))
                g.add(vm(discs(pts, 0.04), "#FFF2C8", wa))
                vis = np.abs(xs) < 7.4
                g.add(vm(discs(np.stack([xs[vis], np.full(vis.sum(), FY)], 1), 0.055), MINT, wa))
            # the rim tips: no shadow → the hotel makes room
            ta = win_a(t, t_tips - 0.15, t1, 0.25) * a
            if ta > 0:
                h1, h2 = ramp(t, t_up + 0.3, t_up + 0.8), ramp(t, t_up + 1.1, t_up + 1.6)
                hop = max(h1, h2) if False else (h1 + h2) / 2
                for sgn, slot in ((-1, 0), (1, 1)):
                    tip = C + R * np.array([sgn * 1.0, 0.0])
                    if slot == 0:   # first in: door 1, then shifts to door 2 with everyone
                        door = np.array([2.5 + 0.62 * ramp(t, t_up + 0.5, t_up + 1.1), 2.65])
                        q = h1
                    else:
                        door = np.array([2.5, 2.65])
                        q = h2
                    p = lerp(tip, door + np.array([0, 0.18]), ease(q))
                    g.add(sv(circ(p, 0.1, 24), ROSE, 2.5, ta))
                    if hop < 0.5:
                        g.add(txt("no shadow", 22, (tip[0] + sgn * 0.95, tip[1] + 0.3), ROSE, ta * (1 - 2 * hop)))
                g.add(self.door_row(np.array([2.5, 2.65]), t, t_up, ramp(t, t_hotel - 0.4, t_hotel + 0.2) * a))
            return g
        self.layer(f, t0, t1, z=1)

    def door_row(self, p0, t, t_up, a):
        """Seven little doors with guests; on 'up' every guest steps two doors along, freeing doors 1 and 2."""
        g = VGroup()
        if a <= 0:
            return g
        n = 6
        for i in range(n):
            x = p0[0] + 0.62 * i
            g.add(sv(rect(x - 0.22, p0[1] - 0.3, x + 0.22, p0[1] + 0.42), CREAM, 1.5, a))
            g.add(txt(str(i + 1), 16, (x, p0[1] + 0.58), DIM, a))
        h1, h2 = ramp(t, t_up - 0.3, t_up + 0.3), ramp(t, t_up + 0.5, t_up + 1.1)
        hop = h1 + h2
        for i in range(n):
            x = p0[0] + 0.62 * (i + hop)
            if x > p0[0] + 0.62 * (n - 1) + 0.3:
                continue
            g.add(vm(discs([(x, p0[1] + 0.18 + 0.25 * math.sin(PI * (hop % 1.0)))], 0.08), GOLD, a))
        g.add(txt("…", 30, (p0[0] + 0.62 * n - 0.05, p0[1]), DIM, a))
        g.add(txt("everyone one door up, twice", 22, (p0[0] + 1.55, p0[1] - 0.6), DIM, a * ramp(t, t_up - 0.2, t_up + 0.4)))
        return g

    # ================= SQUARE: a line's worth of lines; the balance tips =================
    SQ_C = np.array([0.0, 0.3])

    def build_square(self):
        t0, t1 = self.SW1, PH["cantor"] - 0.1
        t_lines, t_full = w("square", "lines"), w("square", "each")
        t_surely = w("square", "Surely")
        t_bal = t_surely - 0.9
        S = 4.2

        def f(t):
            g = VGroup()
            a = win_a(t, t0, t1, 0.4)
            nb = ramp(t, t_bal, t_surely)
            th = -0.2 * ramp(t, t_surely, t_surely + 0.8) + 0.01 * math.sin(t * 2.2) * nb
            # stacking
            c = lerp(self.SQ_C, self.pans(th)[1] + np.array([0, 0.79]), ease(nb))
            s = lerp(S, 1.5, ease(nb))
            x0, y0 = c[0] - s / 2, c[1] - s / 2
            nl = 44
            prog = ramp(t, t_lines - 0.4, t_lines + 2.4) * nl
            if prog <= 0.01:
                g.add(glow_line(seg_pts((x0, y0), (x0 + s, y0)), GOLD, 5, a))
                g.add(txt("1 cm", 28, (c[0], y0 - 0.45), GOLD, a))
                g.add(txt("length doesn't matter", 30, (c[0], y0 + 1.4), DIM, a * win_a(t, t0, t_lines - 0.6, 0.3)))
            lines = [seg_pts((x0, y0 + s * i / (nl - 1)), (x0 + s, y0 + s * i / (nl - 1)))
                     for i in range(nl) if i < prog]
            fill = ramp(t, t_lines + 2.2, t_lines + 3.2)
            if fill > 0:
                g.add(vm(rect(x0, y0, x0 + s, y0 + s), MINT, 0.28 * fill * a))
                g.add(sv(rect(x0, y0, x0 + s, y0 + s), MINT, 2.5, fill * a))
            if lines:
                g.add(sv(lines, GOLD, 2.0 * (s / S) + 0.4, a * (1 - 0.55 * fill)))
            # one line pulses: as full as the whole cm
            pa = win_a(t, t_full - 0.1, t_bal, 0.3) * a
            if pa > 0:
                yy = y0 + s * 0.62
                g.add(glow_line(seg_pts((x0, yy), (x0 + s, yy)), "#FFF2C8", 4.5, pa))
                g.add(txt("each one = a whole cm of points", 26, (c[0], y0 + s + 0.45), GOLD, pa))
            g.add(txt("a line's worth of lines", 28, (c[0], y0 - 0.5), DIM, a * win_a(t, t_lines - 0.2, t_full + 0.2, 0.3)))
            if nb > 0:
                g.add(self.balance(*self.PIV, th, nb * a, lambda p, aa: self.cm_icon(p, 1.5, aa), lambda p, aa: VGroup()))
            return g
        self.layer(f, t0, t1, z=1)

    # ================= CANTOR: a letter, three years =================
    def build_cantor(self):
        t0, t1 = PH["cantor"] - 0.3, PH["address"] - 0.2
        t_friend, t_no = w("cantor", "friend"), w("cantor", "no")
        t_yrs, t_done, t_way = w("cantor", "three"), w("cantor", "done"), w("cantor", "Then")

        def f(t):
            g = VGroup()
            a = win_a(t, t0, t1, 0.45)
            # letter (left)
            la = a * ramp(t, t0, t0 + 0.6)
            c = np.array([-3.0, 0.45 + 0.05 * math.sin(t * 0.9)])
            rot = 0.05 + 0.012 * math.sin(t * 0.7)
            card = VGroup()
            card.add(shadow_rect(c[0], c[1], 4.3, 4.6, 0.9 * la, r=0.06))
            card.add(vm(rrect(c[0], c[1], 4.3, 4.6, 0.06), PAPER, la))
            card.add(txt("Halle, 5 January 1874", 20, (c[0] + 0.3, c[1] + 1.9), PINK_INK, la, font=SCRIPT_FONT))
            rng = np.random.default_rng(21)
            strokes = []
            for i in range(5):
                y = c[1] + 1.25 - 0.36 * i
                xs = np.linspace(c[0] - 1.8, c[0] + 1.8 - rng.uniform(0, 0.8), 60)
                ys = y + 0.05 * np.sin(xs * 9 + i) * np.sin(xs * 2.3)
                strokes.append(polyline(np.stack([xs, ys], 1)))
            card.add(sv(strokes, PINK_INK, 1.4, 0.55 * la))
            # the sketch: a square ↔ a line, and the question
            sq = c + np.array([-1.0, -1.0])
            card.add(sv(rect(sq[0] - 0.45, sq[1] - 0.45, sq[0] + 0.45, sq[1] + 0.45), PINK_INK, 2, la))
            card.add(sv(seg_pts(c + np.array([0.35, -1.0]), c + np.array([1.55, -1.0])), PINK_INK, 2.4, la))
            card.add(txt("↔", 34, c + np.array([-0.15, -1.0]), PINK_INK, la, font="Cambria"))
            card.add(txt("?", 44, c + np.array([1.0, -0.55]), ROSE, la * ramp(t, t_friend, t_friend + 0.5)))
            card.rotate(rot, about_point=np.array([c[0], c[1], 0]))
            g.add(card)
            g.add(txt("Georg Cantor, writing to Richard Dedekind", 24, (c[0], c[1] - 2.75), DIM, la))
            # expectation
            na = win_a(t, t_no - 0.1, t_way + 0.1, 0.3) * a
            if na > 0:
                g.add(txt("his guess:  no", 34, (3.4, 2.4), ROSE, na))
            # the years flip by
            ya = a * ramp(t, t_yrs - 0.4, t_yrs)
            if ya > 0:
                yr = 1874 + min(3, int(3.999 * ramp(t, t_yrs, t_done + 0.3)))
                fl = ((t - t_yrs) * 4) % 1 if t < t_done + 0.3 else 1
                col = GOLD if t > t_way else INK
                g.add(shadow_rect(3.4, 0.4, 2.8, 1.6, 0.8 * ya, r=0.12))
                g.add(vm(rrect(3.4, 0.4, 2.8, 1.6, 0.12), mix(BG, INK, 0.1), ya))
                g.add(sv(seg_pts((2.0, 0.4), (4.8, 0.4)), BG, 2, ya))
                g.add(txt(str(yr), 80, (3.4, 0.4 + 0.1 * (1 - ease(fl))), col, ya))
                if t > t_way:
                    g.add(txt("he found a way", 30, (3.4, -0.85), GOLD, a * ramp(t, t_way, t_way + 0.5)))
            return g
        self.layer(f, t0, t1, z=1)

    # ================= ADDRESS → ZIP → UNZIP: the digit zipper =================
    SQZ_C, SQZ_S = np.array([-3.7, 0.45]), 4.3
    ZX0, ZDX = 0.75, 0.62           # zipper teeth: first tooth x, spacing
    YA, YB, YS_ = 2.35, 0.25, 1.3   # across row, up row, the zipped strand
    RUL_Y = -1.55                   # the ruler under the zipper

    def sq_pt(self, p):
        return self.SQZ_C - self.SQZ_S / 2 + np.asarray(p) * self.SQZ_S

    def tooth(self, d, c, col, a, size=34, wd=0.5):
        g = VGroup()
        if a <= 0:
            return g
        g.add(vm(rrect(c[0], c[1], wd, 0.62, 0.1), mix(BG, col, 0.2), 0.95 * a))
        g.add(sv(rrect(c[0], c[1], wd, 0.62, 0.1), col, 1.6, 0.9 * a))
        g.add(txt(d, size, c, "#FFF2C8" if (isinstance(col, str) and col == GOLD) else col, a))
        return g

    def build_zipper(self):
        t0, t1 = PH["address"] - 0.3, PH["snag"] + 0.4
        A, B = "251461", "739682"
        Z = "".join(x + y for x, y in zip(A, B))          # 0.275391466812
        Q = "618033988749"                                  # a point picked on the cm
        QA, QB = unzip_digits(Q)
        t_addr = w("address", "address")
        t_across, t_up = w("address", "across"), w("address", "up")
        t_dA, t_dB = w("address", "Across", 2), w("address", "Up", 2)
        t_zip, t_first = w("zip", "zip"), w("zip", "First")
        t_pairs = [w("zip", "Two"), w("zip", "Five"), w("zip", "One")]
        t_single, t_one = w("zip", "Out"), w("zip", "One", 2)
        t_back, t_pick, t_unzip = w("unzip", "runs"), w("unzip", "Pick"), w("unzip", "unzip")
        t_odd, t_even = w("unzip", "Odd"), w("unzip", "Even")
        t_every, t_nobody = w("unzip", "Every"), w("unzip", "Nobody")
        t_snag = PH["snag"]
        self.t_one_hit = t_one
        pA = (val(A), val(B))
        pQ = (val(QA), val(QB))

        # zip progress: k teeth pairs merged by time t
        def kz(t):
            if t < t_first:
                return 0.0
            ks = [(t_first, 0.0), (t_pairs[0] - 0.4, 0.3), (t_pairs[0] + 0.25, 1.0), (t_pairs[1] + 0.25, 2.0),
                  (t_pairs[2] + 0.35, 3.0), (t_single - 0.1, 6.0)]
            xs, ys = zip(*ks)
            return float(np.interp(t, xs, ys))

        def kq(t):   # unzip progress for Q
            return float(np.interp(t, [t_unzip - 0.1, t_odd + 0.6, t_even + 0.8], [0, 3, 6]))

        def strand_x(j):
            return self.ZX0 - 0.15 + 0.47 * j

        def f(t):
            g = VGroup()
            a = win_a(t, t0, t1, 0.45) * (1 - 0.75 * ramp(t, t_snag - 0.2, t_snag + 0.5))
            # --- the square with its address
            S, C = self.SQZ_S, self.SQZ_C
            x0, y0 = C - S / 2
            g.add(shadow_rect(C[0], C[1], S, S, 0.8 * a, r=0.04))
            g.add(vm(rect(x0, y0, x0 + S, y0 + S), mix(BG, MINT, 0.12), 0.92 * a))
            g.add(sv(rect(x0, y0, x0 + S, y0 + S), MINT, 2.5, a))
            push = 1 - win_a(t, t_first - 0.4, t_one - 0.4, 0.3)
            for s_, p in (("0", (x0 - 0.18, y0 - 0.25)), ("1", (x0 + S, y0 - 0.3)), ("1", (x0 - 0.25, y0 + S))):
                g.add(txt(s_, 22, p, DIM, a * (push if p[1] < y0 else 1)))
            pa = ramp(t, t_addr - 0.4, t_addr + 0.2) * a * (1 - ramp(t, t_back, t_back + 0.6) * 0.6)
            P = self.sq_pt(pA)
            if pa > 0:
                ha = ramp(t, t_across - 0.2, t_across + 0.6)
                va = ramp(t, t_up - 0.2, t_up + 0.6)
                if ha > 0:
                    g.add(sv(dashes((x0, P[1]), (lerp(x0, P[0], ha), P[1])), MINT, 2.5, pa))
                    g.add(txt("across", 22, (lerp(x0, P[0], 0.5), P[1] + 0.25), MINT, pa * ha))
                if va > 0:
                    g.add(sv(dashes((P[0], y0), (P[0], lerp(y0, P[1], va))), LIME, 2.5, pa))
                    g.add(txt("up", 22, (P[0] + 0.3, lerp(y0, P[1], 0.5)), LIME, pa * va))
                g.add(glow_dot(P, 0.08 * (1 + 0.25 * math.sin(t * 3.2)), "#FFF2C8", pa))
            # other points of the square twinkle: every one has an address
            ta = a * win_a(t, t0 + 0.3, t_first, 0.5)
            if ta > 0:
                rngt = np.random.default_rng(77)
                QT = rngt.uniform(0.04, 0.96, (40, 2))
                ph = rngt.uniform(0, TAU, 40)
                tw_ = 0.5 + 0.5 * np.sin(t * 1.7 + ph)
                for lvl in (0.25, 0.6, 0.95):
                    m = (tw_ > lvl - 0.35) & (tw_ <= lvl)
                    if m.any():
                        g.add(vm(discs(self.sq_pt(QT[m]), 0.03), GOLD, ta * lvl * 0.7))
            # --- teeth rows (address digits typed in on the words)
            tsA = [t_dA + 0.65 + 0.28 * i for i in range(6)]
            tsB = [t_dB + 0.3 + 0.28 * i for i in range(6)]
            k = kz(t)
            uz = 1 - ramp(t, t_back - 0.2, t_back + 0.6)       # first zip's teeth leave for the unzip demo
            for row, digs, ts, y, col in (("A", A, tsA, self.YA, MINT), ("B", B, tsB, self.YB, LIME)):
                ra = a * ramp(t, ts[0] - 0.6, ts[0] - 0.1)
                if ra <= 0:
                    continue
                g.add(txt("across" if row == "A" else "up", 24, (self.ZX0 - 0.95, y), col, ra * uz * c01(1.4 - k / 5)))
                g.add(txt("0.", 34, (self.ZX0 - 0.25, y - 0.05), col, ra * uz * c01(1 - k)))
                for i, d in enumerate(digs):
                    ia = ramp(t, ts[i] - 0.15, ts[i] + 0.1) * a * uz
                    if ia <= 0:
                        continue
                    # merged when the slider passes this pair
                    m = ease(c01(k - i))
                    home = np.array([self.ZX0 + self.ZDX * i + 0.2, y])
                    j = 2 * i + (0 if row == "A" else 1)
                    dest = np.array([strand_x(j) + 0.2, self.YS_])
                    p = lerp(home, dest, m)
                    p = p + np.array([0, 0.18 * math.sin(PI * m) * (1 if row == "A" else -1)])
                    g.add(self.tooth(d, p, col, ia, 30, lerp(0.5, 0.42, m)))
                if t > ts[-1]:
                    g.add(txt("…", 34, (self.ZX0 + self.ZDX * 6 + 0.2, y), col, ra * uz * c01(1 - k / 6)))
            # slider + strand
            if k > 0 and uz > 0:
                sx = strand_x(2 * k) + 0.02
                sl = a * uz * (1 - ramp(t, t_single - 0.1, t_single + 0.4))
                g.add(soft_rect(sx, self.YS_, 0.36, 1.9, GOLD, sl))
                g.add(vm(rrect(sx, self.YS_, 0.3, 1.8, 0.12), GOLD, sl))
                g.add(vm(rrect(sx, self.YS_ - 1.25, 0.24, 0.6, 0.1), GOLD, sl * 0.9))
                g.add(txt("0.", 34, (self.ZX0 - 0.5, self.YS_ - 0.05), GOLD, a * uz * ramp(k, 0, 0.5)))
                if k >= 5.99:
                    g.add(txt("…", 34, (strand_x(12) + 0.25, self.YS_), GOLD, a * uz))
                sg = win_a(t, t_single - 0.1, t_back, 0.3)
                if sg > 0:
                    g.add(soft_rect(strand_x(5.5) + 0.2, self.YS_, 6.0, 0.7, GOLD, a * uz * sg))
            # --- the ruler and the landing point
            ra = a * ramp(t, t_one - 0.9, t_one - 0.2)
            rx0, rx1 = self.ZX0 - 0.3, self.ZX0 + 5.7
            if ra > 0:
                g.add(self.ruler((rx0 + rx1) / 2, self.RUL_Y - 0.94, rx1 - rx0, ra, span=0.0, ticks=True, body=0.0))
                g.add(txt("our centimetre", 22, ((rx0 + rx1) / 2, self.RUL_Y - 0.75), GOLD, ra * win_a(t, t_one - 0.6, t_back, 0.3)))
            yb = self.RUL_Y - 0.94 + 0.36 * (rx1 - rx0) * 0.42
            if t > t_one - 0.6:
                la = a * ramp(t, t_one - 0.6, t_one) * (1 - ramp(t, t_back, t_back + 0.6) * 0.6)
                X = lerp(rx0, rx1, val(Z))
                drop = ramp(t, t_one - 0.6, t_one)
                g.add(glow_dot((X, lerp(self.YS_, yb, ease(drop))), 0.08, "#FFF2C8", la))
                if drop >= 1:
                    g.add(txt("0.2753…", 24, (X, yb + 0.42), GOLD, la))
                    arc_p = np.array([lerp(P, np.array([X, yb]), s) + np.array([0, 1.2 * math.sin(PI * s)]) for s in np.linspace(0, 1, 40)])
                    g.add(glow_line(polyline(arc_p), GOLD, 1.8, 0.6 * la * ramp(t, t_one, t_one + 0.6), halo=False))
            # --- unzip a point Q picked on the ruler
            qa = a * win_a(t, t_pick - 0.2, t_snag + 0.6, 0.3)
            if qa > 0:
                XQ = lerp(rx0, rx1, val(Q))
                g.add(glow_dot((XQ, yb), 0.08, "#FFF2C8", qa))
                g.add(txt("0.6180339887…", 22, (XQ, yb + 0.42), GOLD, qa * (1 - ramp(t, t_unzip, t_unzip + 0.4))))
                kk = kq(t)
                rise = ramp(t, t_unzip - 0.5, t_unzip)
                for j, d in enumerate(Q):
                    i, row = j // 2, j % 2
                    m = ease(c01(kk - i))
                    src = lerp(np.array([XQ, yb]), np.array([strand_x(j) + 0.2, self.YS_]), ease(rise))
                    dst = np.array([self.ZX0 + self.ZDX * i + 0.2, self.YA if row == 0 else self.YB])
                    p = lerp(src, dst, m) + np.array([0, 0.18 * math.sin(PI * m) * (1 if row == 0 else -1)])
                    col = mix(GOLD, MINT if row == 0 else LIME, m)
                    g.add(self.tooth(d, p, col, qa * rise, 30, lerp(0.42, 0.5, m)))
                lab = ramp(t, t_odd - 0.1, t_odd + 0.4)
                g.add(txt("odd places: across", 22, (self.ZX0 + 2.0, self.YA + 0.58), MINT, qa * lab))
                g.add(txt("even places: up", 22, (self.ZX0 + 2.0, self.YB - 0.58), LIME,
                          qa * ramp(t, t_even - 0.1, t_even + 0.4)))
                q_in = ramp(t, t_even + 0.6, t_even + 1.2)
                if q_in > 0:
                    PQ = self.sq_pt(pQ)
                    g.add(sv(dashes((x0, PQ[1]), (PQ[0], PQ[1])), MINT, 2, qa * q_in))
                    g.add(sv(dashes((PQ[0], y0), (PQ[0], PQ[1])), LIME, 2, qa * q_in))
                    g.add(glow_dot(PQ, 0.08, "#FFF2C8", qa * q_in))
            # --- many pairs at once: every point of the square ↔ one point of the line
            ma = a * win_a(t, t_every - 0.2, t_snag + 0.6, 0.35)
            if ma > 0:
                rng = np.random.default_rng(31)
                n = 26
                for i in range(n):
                    ti = t_every + 0.15 * i
                    pa_ = ramp(t, ti, ti + 0.4)
                    if pa_ <= 0:
                        continue
                    digs = "".join(str(d) for d in rng.integers(0, 10, 12))
                    X = lerp(rx0, rx1, val(digs))
                    PP = self.sq_pt((val(digs[0::2]), val(digs[1::2])))
                    curve = np.array([lerp(PP, np.array([X, yb]), s) + np.array([0, 0.9 * math.sin(PI * s)]) for s in np.linspace(0, 1, 30)])
                    g.add(sv(polyline(curve), GOLD, 1.1, 0.35 * ma * pa_))
                    g.add(vm(discs([PP, (X, yb)], 0.045), "#FFF2C8", ma * pa_))
                ca = win_a(t, t_nobody - 0.2, t_snag + 0.6, 0.3) * a
                if ca > 0:
                    g.add(self.hud_card("square and line:  a perfect pairing", (0, 3.35), ca, 28, INK, GOLD))
            return g
        self.layer(f, t0, t1, z=1)

    # ================= SNAG: two spellings, zip in chunks =================
    def build_snag(self):
        t0, t1 = PH["snag"] - 0.1, PH["quote"] + 0.2
        t_two, t_friend, t_chunks = w("snag", "two"), w("snag", "His"), w("snag", "Zipping")

        def f(t):
            g = VGroup()
            a = win_a(t, t0, t1, 0.4)
            c = np.array([0.0, 0.6])
            g.add(shadow_rect(c[0], c[1], 8.6, 4.1, 0.9 * a, r=0.18))
            g.add(vm(rrect(c[0], c[1], 8.6, 4.1, 0.18), mix(BG, INK, 0.08), 0.97 * a))
            g.add(txt("one honest snag", 28, (0, 2.25), ROSE, a))
            sa = a * ramp(t, t0 + 0.4, t0 + 0.9)
            g.add(txt("0.999…  =  1.000…", 50, (0, 1.45), INK, sa, scale=1 + 0.03 * math.sin(t * 2.0)))
            g.add(soft_rect(0, 1.45, 6.2, 0.8, GOLD, 0.25 * sa * (0.5 + 0.5 * math.sin(t * 1.6)), r=0.3))
            g.add(txt("two spellings, one number", 24, (0, 0.85), DIM, sa))
            fa = a * ramp(t, t_friend - 0.2, t_friend + 0.3)
            g.add(txt("spotted by Dedekind within days (22 June 1877)", 22, (0, 0.35), DIM, fa))
            ca = a * ramp(t, t_chunks - 0.2, t_chunks + 0.5)
            if ca > 0:
                # chunk = a run of zeros plus the next non-zero digit; zip chunk by chunk
                ax, ay = ["2", "01", "5"], ["7", "3", "004"]
                y = -0.35
                xs = -3.6
                cols = []
                for i in range(3):
                    cols += [(ax[i], MINT), (ay[i], LIME)]
                g.add(txt("0.", 36, (xs - 0.35, y), GOLD, ca))
                x = xs
                for i, (s, col) in enumerate(cols):
                    wd = 0.32 * len(s) + 0.3
                    pa = ramp(t, t_chunks + 0.25 * i, t_chunks + 0.25 * i + 0.3) * ca
                    g.add(vm(rrect(x + wd / 2, y, wd, 0.6, 0.1), mix(BG, col, 0.22), pa))
                    g.add(sv(rrect(x + wd / 2, y, wd, 0.6, 0.1), col, 1.5, pa))
                    g.add(txt(s, 32, (x + wd / 2, y), col, pa))
                    x += wd + 0.1
                g.add(txt("…", 34, (x + 0.2, y), GOLD, ca * ramp(t, t_chunks + 1.5, t_chunks + 1.8)))
                g.add(txt("zip in chunks: a run of zeros rides with the next digit", 22, (0, -1.05), DIM, ca))
            return g
        self.layer(f, t0, t1, z=3)

    # ================= QUOTE: I see it, but I don't believe it =================
    def build_quote(self):
        t0, t1 = PH["quote"] - 0.2, PH["space"] + 0.6
        t_q, t_fr = w("quote", "believe"), w("quote", "French")
        t_see, t_end = w("quote", "see"), w("quote", "believe", 2)

        def f(t):
            g = VGroup()
            a = win_a(t, t0, t1, 0.45)
            qa = win_a(t, t0, w("quote", "Until") + 0.3, 0.3) * a
            if qa > 0:
                g.add(txt("?", 170, (0, 0.6 + 0.06 * math.sin(t * 2.5)), GOLD, qa))
                g.add(txt("Did Cantor believe it?", 30, (0, -1.1), INK, qa))
            la = a * ramp(t, w("quote", "Until"), w("quote", "Until") + 0.6)
            if la > 0:
                c = np.array([0.0, 0.55])
                card = VGroup()
                card.add(shadow_rect(c[0], c[1], 9.6, 4.4, 0.9 * la, r=0.06))
                card.add(vm(rrect(c[0], c[1], 9.6, 4.4, 0.06), PAPER, la))
                rng = np.random.default_rng(8)
                strokes = []
                for i in range(3):
                    y = c[1] + 1.55 - 0.34 * i
                    xs = np.linspace(c[0] - 4.2, c[0] + 4.2 - rng.uniform(0, 2), 80)
                    strokes.append(polyline(np.stack([xs, y + 0.05 * np.sin(xs * 8 + i) * np.sin(xs * 2.1)], 1)))
                card.add(sv(strokes, PINK_INK, 1.3, 0.45 * la))
                rv = ramp(t, t_see - 0.35, t_end + 0.5)
                card.add(txt("Je le vois, mais je ne le crois pas!", 31, (c[0], c[1] - 0.05), PINK_INK, la, font=SCRIPT_FONT,
                             reveal=rv))
                card.add(txt("I see it, but I don't believe it.", 28, (c[0], c[1] - 0.95), "#6A5B44",
                             la * ramp(t, t_end, t_end + 0.6)))
                card.add(txt("Cantor to Dedekind, 29 June 1877", 20, (c[0] + 2.6, c[1] - 1.75), "#7A6A50",
                             la * ramp(t, t_fr - 0.2, t_fr + 0.4)))
                card.rotate(-0.025, about_point=np.array([c[0], c[1], 0]))
                g.add(card)
            return g
        self.layer(f, t0, t1, z=3)

    # ================= SPACE: three at a time, to the universe; the balance levels =================
    def build_space(self):
        t0, t1 = PH["space"] - 0.2, self.SW2
        t_three, t_zip = w("space", "three"), w("space", "Zip")
        t_stretch, t_edge, t_forever = w("space", "Stretch"), w("space", "edge"), w("space", "forever")
        t_every, t_fn = w("space", "Every"), w("space", "Your")
        t_same = w("space", "same")
        self.t_fingernail = w("space", "fingernail")
        A, B, Cc = "251", "739", "468"
        Z3 = "".join(x + y + z for x, y, z in zip(A, B, Cc))

        def f(t):
            g = VGroup()
            a = win_a(t, t0, t1, 0.4)
            cube_a = a * (1 - ramp(t, t_every - 0.8, t_every))
            st = ramp(t, t_stretch, t_edge + 0.6)
            if cube_a > 0:
                c = lerp(np.array([-3.4, 0.2]), np.array([-0.3, 0.0]), ease(st))
                s = 1.5 * (1 + 0.3 * ease(st))
                o = np.array([0.55, 0.45]) * s / 1.5
                f0 = [c + np.array(q) * s for q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                f1 = [q + o for q in f0]
                g.add(vm(poly(f0), MINT, 0.12 * cube_a))
                g.add(vm(poly(f1), MINT, 0.07 * cube_a))
                g.add(sv([poly(f0), poly(f1)] + [seg_pts(q, q + o) for q in f0], MINT, 2.2, cube_a))
                # the point and its three coordinates
                P0 = f0[0]
                pa = cube_a * ramp(t, PH["space"] + 1.8, PH["space"] + 2.5) * (1 - st)
                if pa > 0:
                    across, up, out = 0.251 * 2 * s, 0.739 * 2 * s, 0.468
                    q1 = P0 + np.array([across, 0])
                    q2 = q1 + o * out
                    q3 = q2 + np.array([0, up])
                    for (pp, qq, col, tw0) in ((P0, q1, MINT, w("space", "across")), (q1, q2, INK, w("space", "out")),
                                              (q2, q3, LIME, w("space", "up"))):
                        la = ramp(t, tw0 - 0.2, tw0 + 0.3) * pa
                        g.add(sv(dashes(pp, lerp(pp, qq, la / max(pa, 1e-3))), col, 2.4, la))
                    g.add(glow_dot(q3, 0.08, "#FFF2C8", pa * ramp(t, w("space", "out"), w("space", "out") + 0.3)))
                aa = cube_a * win_a(t, t_stretch, t_every, 0.3)
                if aa > 0:
                    grow = ramp(t, t_stretch, t_edge + 0.6)
                    for v in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        v = np.array(v, float)
                        p0 = c + v * (s + 0.15) + (o / 2 if v[0] > 0 or v[1] > 0 else 0)
                        p1 = p0 + v * (1.1 if v[0] else 0.45) * grow
                        g.add(glow_line(seg_pts(p0, p1), MINT, 3, aa, halo=False))
                        if grow > 0.05:
                            g.add(vm(poly([p1 + v * 0.22, p1 + np.array([-v[1], v[0]]) * 0.13, p1 - np.array([-v[1], v[0]]) * 0.13]), MINT, aa))
                        g.add(txt("∞", 44, p1 + v * (0.55 if v[0] else 0.0) + (np.array([0.75, 0]) if not v[0] else 0), MINT, aa * ramp(t, t_forever, t_forever + 0.4)))
                if st > 0:
                    g.add(txt("stretched with the lamp", 24, (4.6, -2.3), DIM, cube_a * win_a(t, t_stretch, t_every, 0.3)))
            # triple zipper
            za = a * win_a(t, t_three - 0.1, t_stretch + 0.3, 0.35)
            if za > 0:
                kk = ramp(t, t_zip, t_zip + 1.4) * 3
                rows = [(A, MINT, 2.1), (B, LIME, 1.2), (Cc, INK, 0.3)]
                for r_, (digs, col, y) in enumerate(rows):
                    for i, d in enumerate(digs):
                        m = ease(c01(kk - i))
                        home = np.array([1.2 + 0.62 * i, y])
                        dest = np.array([0.6 + 0.47 * (3 * i + r_), -0.75])
                        g.add(self.tooth(d, lerp(home, dest, m), col, za, 28, lerp(0.5, 0.42, m)))
                    g.add(txt(["across", "up", "out"][r_], 22, (0.4, y), col, za * (1 - ramp(kk, 2.5, 3))))
                g.add(txt("0.", 32, (0.2, -0.8), GOLD, za * ramp(kk, 0.2, 0.6)))
                g.add(txt("three at a time", 24, (2.5, -1.55), DIM, za * ramp(kk, 1, 2)))
            # the universe returns; the balance levels
            ua = a * ramp(t, t_every - 0.8, t_every)
            bal = ramp(t, t_fn - 1.0, t_fn - 0.2)
            if ua > 0:
                th = 0.08 * (1 - ramp(t, t_fn - 0.4, self.t_fingernail + 0.1)) * bal
                th += 0.008 * math.sin(t * 2.0) * bal * (1 - ramp(t, self.t_fingernail, self.t_fingernail + 1))
                pl, pr = self.pans(th)
                upos = lerp(np.array([1.6, 0.35]), pr + np.array([0, 0.98]), ease(bal))
                ur = lerp(2.4, 0.95, ease(bal))
                cpos = lerp(np.array([-4.3, -1.9]), pl + np.array([0, 0.25]), ease(bal))
                if bal > 0:
                    g.add(self.balance(*self.PIV, th, bal * ua, lambda p, aa: VGroup(), lambda p, aa: VGroup()))
                g.add(self.universe(upos, ur, ua))
                g.add(self.ruler(cpos[0], cpos[1], lerp(2.2, 1.5, ease(bal)), ua, span=0.5,
                                 slide=0.5 + 0.4 * math.sin(t * 1.9)))
                # links: points of the universe ↔ points of the cm
                la = ua * (1 - bal)
                if la > 0:
                    rng = np.random.default_rng(44)
                    yb = cpos[1] + 0.36 * 2.2 * 0.42
                    links = []
                    for i in range(18):
                        ti = t_every + 0.12 * i
                        if t < ti:
                            continue
                        rr = math.sqrt(rng.uniform()) * ur * 0.9
                        an = rng.uniform(0, TAU)
                        P = upos + rr * np.array([math.cos(an), math.sin(an)])
                        X = cpos[0] + rng.uniform(-1.1, 1.1)
                        curve = np.array([lerp(P, np.array([X, yb]), s) + np.array([0, 0.8 * math.sin(PI * s)]) for s in np.linspace(0, 1, 24)])
                        links.append(polyline(curve))
                    if links:
                        g.add(sv(links, GOLD, 1.2, 0.4 * la))
                sa = win_a(t, t_same - 0.15, t1, 0.3) * ua
                if sa > 0:
                    g.add(txt("the same number of points", 38, (0, 2.7), GOLD, sa))
            return g
        self.layer(f, t0, t1, z=1)

    # ================= TEAR: neighbours flung apart, the line shredded =================
    TR_Y = 2.75
    TSQ_C, TSQ_S = np.array([0.0, -0.4]), 4.0

    def tsq(self, p):
        return self.TSQ_C - self.TSQ_S / 2 + np.asarray(p) * self.TSQ_S

    def build_tear(self):
        t0, t1 = self.SW2, PH["challenge"] + 0.8
        t_two, t_p1, t_p2 = w("tear", "two"), w("tear", "Point"), w("tear", "point", 2)
        t_unzip, t_top, t_bot = w("tear", "Unzip"), w("tear", "top"), w("tear", "bottom")
        t_shred = w("tear", "shreds")
        rng = np.random.default_rng(5)
        N = 900
        D = rng.integers(0, 10, (N, 12))
        xs = (D * (10.0 ** -np.arange(1, 13))).sum(1)
        ux = (D[:, 0::2] * (10.0 ** -np.arange(1, 7))).sum(1)
        uy = (D[:, 1::2] * (10.0 ** -np.arange(1, 7))).sum(1)
        self.dust_dst = np.stack([ux, uy], 1)
        delay = rng.uniform(0, 1.1, N)

        def f(t):
            g = VGroup()
            a = win_a(t, t0, t1, 0.4)
            S, C = self.TSQ_S, self.TSQ_C
            x0, y0 = C - S / 2
            sqa = a * (1 - 0.0 * ramp(t, PH["challenge"], PH["challenge"] + 0.5))
            g.add(shadow_rect(C[0], C[1], S, S, 0.8 * sqa, r=0.04))
            g.add(vm(rect(x0, y0, x0 + S, y0 + S), mix(BG, MINT, 0.12), 0.92 * sqa))
            g.add(sv(rect(x0, y0, x0 + S, y0 + S), MINT, 2.5, sqa))
            # the ruler across the top
            shred = ramp(t, t_shred - 0.2, t_shred + 1.6)
            rx0, rx1 = -5.2, 5.2
            ra = a * (1 - shred)
            ry = 2.9 - 0.36 * (rx1 - rx0) * 0.42
            g.add(self.ruler(0, ry, rx1 - rx0, ra, span=0.0, ticks=False, body=0.0, bh=0.22))
            yb = 2.9
            # neighbours (magnified bubble)
            na = a * win_a(t, t_two - 0.1, t_shred, 0.3)
            if na > 0:
                X = lerp(rx0, rx1, 0.5)
                g.add(vm(discs([(X - 0.03, yb), (X + 0.03, yb)], 0.05), "#FFF2C8", na))
                bc = np.array([X + 2.6, yb - 1.35])
                g.add(vm(circ(bc, 0.95, 48), mix(BG, GOLD, 0.1), 0.95 * na))
                g.add(sv(circ(bc, 0.95, 48), GOLD, 2, na))
                g.add(sv(seg_pts((X + 0.12, yb - 0.1), bc + np.array([-0.7, 0.6])), GOLD, 1.2, 0.6 * na))
                g.add(glow_line(seg_pts(bc - np.array([0.9, 0]), bc + np.array([0.9, 0])), GOLD, 3, na, halo=False))
                g.add(glow_dot(bc - np.array([0.35, 0]), 0.07, "#FFF2C8", na * ramp(t, t_p1 - 0.2, t_p1 + 0.2)))
                g.add(glow_dot(bc + np.array([0.35, 0]), 0.07, "#FFF2C8", na * ramp(t, t_p2 - 0.2, t_p2 + 0.2)))
                g.add(txt("0.4999", 22, bc + np.array([-0.45, 0.35]), INK, na * ramp(t, t_p1, t_p1 + 0.3)))
                g.add(txt("0.5001", 22, bc + np.array([0.45, -0.35]), INK, na * ramp(t, t_p2, t_p2 + 0.3)))
                # unzip: flung to the top and the bottom
                for tt, tgt, lab in ((t_top, (0.49, 0.99), "(0.49, 0.99)"), (t_bot, (0.50, 0.01), "(0.50, 0.01)")):
                    u = ramp(t, t_unzip + (0 if tgt[1] > 0.5 else 0.4), tt + 0.1)
                    if u <= 0:
                        continue
                    P = self.tsq(tgt)
                    src = np.array([X, yb])
                    pts = np.array([lerp(src, P, s) + np.array([(-0.8 if tgt[1] > 0.5 else 3.0) * math.sin(PI * s), 0])
                                    for s in np.linspace(0, u, 40)])
                    g.add(glow_line(polyline(pts), ROSE, 2.2, na))
                    if u >= 1:
                        g.add(glow_dot(P, 0.09, ROSE, na))
                        g.add(txt(lab, 22, P + (np.array([-1.25, 0.25]) if tgt[1] > 0.5 else np.array([1.25, -0.2])), ROSE, na))
            # shred: the line's points fly to their unzipped places
            if shred > 0:
                da = a
                q = np.clip((shred * 2.1 - delay[:, None] * 0.9), 0, 1)
                qq = q * q * (3 - 2 * q)
                src = np.stack([lerp(rx0, rx1, xs), np.full(N, yb)], 1)
                dst = self.tsq(self.dust_dst)
                mid = (src + dst) / 2 + np.stack([np.zeros(N), np.full(N, 0.8)], 1)
                pts = (1 - qq) ** 2 * src + 2 * (1 - qq) * qq * mid + qq ** 2 * dst
                g.add(vm(discs(pts, 0.022), GOLD, 0.85 * da * (1 - 0.5 * ramp(t, PH["challenge"] - 0.3, PH["challenge"] + 0.6))))
                g.add(txt("shredded into dust", 26, (4.5, -0.4), ROSE, a * win_a(t, t_shred + 0.3, PH["challenge"] + 0.3, 0.3)))
            return g
        self.layer(f, t0, t1, z=1)

    # ================= CHALLENGE: one unbroken stroke? =================
    def build_challenge(self):
        t0, t1 = PH["challenge"] - 0.2, PH["peano"] + 0.4
        t_stroke, t_pen, t_every = w("challenge", "One"), w("challenge", "pen"), w("challenge", "every")
        t_wid, t_area, t_miss = w("challenge", "width"), w("challenge", "area"), w("challenge", "miss")
        rng = np.random.default_rng(14)
        knots = rng.uniform(0.1, 0.9, (16, 2))
        knots[0] = (0.04, 0.04)
        tt = np.linspace(0, 1, 16)
        ts = np.linspace(0, 1, 600)
        path = np.stack([np.interp(ts, tt, knots[:, 0]), np.interp(ts, tt, knots[:, 1])], 1)
        ker = np.exp(-np.linspace(-2.5, 2.5, 61) ** 2)
        ker /= ker.sum()
        path = np.stack([np.convolve(np.pad(path[:, i], 30, mode="edge"), ker, mode="valid") for i in range(2)], 1)

        def f(t):
            g = VGroup()
            a = win_a(t, t0, t1, 0.4)
            S, C = self.TSQ_S, self.TSQ_C
            x0, y0 = C - S / 2
            g.add(shadow_rect(C[0], C[1], S, S, 0.8 * a, r=0.04))
            g.add(vm(rect(x0, y0, x0 + S, y0 + S), mix(BG, MINT, 0.12), 0.92 * a))
            g.add(sv(rect(x0, y0, x0 + S, y0 + S), MINT, 2.5, a))
            g.add(txt("fill a square without tearing?", 36, (0, 2.6), INK, a * win_a(t, t0 + 0.2, t_stroke, 0.3)))
            g.add(txt("one unbroken stroke?", 36, (0, 2.6), INK, a * ramp(t, t_stroke - 0.1, t_stroke + 0.4)))
            prog = ramp(t, t_pen - 0.6, t_every + 1.2)
            if prog > 0:
                n = max(2, int(prog * len(path)))
                P = self.tsq(path[:n])
                g.add(glow_line(polyline(P), GOLD, 2.6, a))
                tip = P[-1]
                nib = [tip, tip + np.array([0.14, 0.42]), tip + np.array([0.32, 0.5]), tip + np.array([0.06, 0.14])]
                g.add(vm(poly(nib), CREAM, a * (1 - ramp(t, t_wid - 0.5, t_wid))))
            elif t > t0 + 0.5:
                tip = self.tsq(path[0])
                nib = [tip, tip + np.array([0.14, 0.42]), tip + np.array([0.32, 0.5]), tip + np.array([0.06, 0.14])]
                g.add(vm(poly(nib), CREAM, a * ramp(t, t0 + 0.5, t0 + 1.0)))
            # the gaps it leaves
            ma = a * win_a(t, t_every + 0.3, t1, 0.3)
            if ma > 0:
                for i, q in enumerate([(0.82, 0.2), (0.2, 0.75), (0.55, 0.88), (0.86, 0.62), (0.3, 0.32)]):
                    pa = ramp(t, t_every + 0.3 + 0.25 * i, t_every + 0.6 + 0.25 * i)
                    P = self.tsq(q)
                    g.add(txt("?", 34, P, ROSE, ma * pa * (0.7 + 0.3 * math.sin(t * 3 + i))))
            wa = a * win_a(t, t_wid - 0.2, t1, 0.3)
            if wa > 0:
                g.add(txt("a line: no width", 28, (-4.7, 0.5), GOLD, wa))
                g.add(glow_line(seg_pts((-6.0, 0.0), (-3.4, 0.0)), GOLD, 1.2, wa, halo=False))
            aa = a * win_a(t, t_area - 0.2, t1, 0.3)
            if aa > 0:
                g.add(txt("a square: area", 28, (4.7, 0.5), MINT, aa))
                g.add(vm(rect(3.9, -0.6, 5.5, 0.0), MINT, 0.5 * aa))
            return g
        self.layer(f, t0, t1, z=1)

    # ================= PEANO: no picture; a year later, a drawing =================
    def build_peano(self):
        t0, t1 = PH["peano"] - 0.1, PH["build"] + 0.6
        t_pic = w("peano", "picture")
        t_year, t_build = w("peano", "year"), w("peano", "build")

        def paper(c, wd, ht, a, rot):
            g = VGroup()
            g.add(shadow_rect(c[0], c[1], wd, ht, 0.9 * a, r=0.05))
            g.add(vm(rrect(c[0], c[1], wd, ht, 0.05), PAPER, a))
            return g

        def f(t):
            g = VGroup()
            a = win_a(t, t0, t1, 0.4)
            pa = a * (1 - ramp(t, t_build - 0.3, t_build + 0.5))
            if pa > 0:
                c = np.array([-3.3, 0.4])
                card = paper(c, 5.0, 4.8, pa, 0)
                card.add(txt("Sur une courbe, qui remplit", 22, (c[0], c[1] + 1.95), PINK_INK, pa))
                card.add(txt("toute une aire plane", 22, (c[0], c[1] + 1.6), PINK_INK, pa))
                lines = ["t = T a₁ a₂ a₃ a₄ …", "x = T b₁ b₂ b₃ …", "y = T c₁ c₂ c₃ …", "k a = 2 − a"]
                for i, s in enumerate(lines):
                    card.add(txt(s, 24, (c[0], c[1] + 0.85 - 0.5 * i), PINK_INK, pa, font="Cambria"))
                na = pa * ramp(t, t_pic - 0.3, t_pic + 0.2)
                box = np.array([c[0], c[1] - 1.55])
                card.add(sv(dashes(box + np.array([-1.0, -0.4]), box + np.array([1.0, -0.4])), PINK_INK, 1.4, na))
                card.add(sv(dashes(box + np.array([-1.0, 0.4]), box + np.array([1.0, 0.4])), PINK_INK, 1.4, na))
                card.add(txt("no figure", 20, box, ROSE, na))
                card.rotate(0.03, about_point=np.array([c[0], c[1], 0]))
                g.add(card)
                g.add(txt("Giuseppe Peano · 1890", 26, (c[0], c[1] - 2.75), INK, pa))
            ha = a * ramp(t, t_year - 0.3, t_year + 0.4)
            if ha > 0:
                grow = ramp(t, t_build - 0.3, t_build + 0.8)
                c = lerp(np.array([3.3, 0.4]), np.array([0.0, 0.25]), ease(grow))
                wd = lerp(4.6, 5.8, ease(grow))
                pap = 1 - ramp(t, t_build, t_build + 0.8)
                if pap > 0:
                    g.add(paper(c, wd, wd, ha * pap, 0))
                s = wd * 0.66
                P = HIL[3] * s + (c - s / 2)
                g.add(sv(polyline(P), PINK_INK if grow < 0.5 else GOLD, 2.2, ha * (1 - ramp(t, t_build + 0.5, t_build + 1.0))))
                g.add(txt("David Hilbert · 1891", 26, (c[0], c[1] - wd / 2 - 0.35), INK, ha * pap))
            return g
        self.layer(f, t0, t1, z=2)

    # ================= HILBERT: build it step by step; the stamp; the limit =================
    HC, HS = np.array([0.0, 0.25]), 5.0

    def hpt(self, P):
        return np.asarray(P) * self.HS + (self.HC - self.HS / 2)

    def build_hilbert(self):
        t0, t1 = PH["build"] - 0.2, PH["price"] + 0.2
        b = "build"
        t_rooms, t_horse = w(b, "rooms"), w(b, "horseshoe")
        t_cut2, t_small = w(b, "cut", 2), w(b, "smaller")
        t_again, t_again2 = w(b, "Again"), w(b, "again", 2)
        t_mow, t_missed = w(b, "mowing"), w(b, "missed")
        s = "stamp"
        t_doubles, t_close = w(s, "doubles"), w(s, "How")
        t_twenty, t_stamp, t_ten, t_spot = w(s, "twenty"), w(s, "postage"), w(s, "ten"), w(s, "No")
        L = "limit"
        t_never, t_final = w(L, "never"), w(L, "final")
        t_unbroken, t_close2 = w(L, "unbroken"), w(L, "Points")
        t_every = w(L, "every")
        t_every3 = w(L, "Every", 3)
        t_cover = w(L, "covering")
        self.t_every_hit = t_every
        # when each step is drawn: (order, start, end)
        draws = [(1, t_horse, w(b, "down") + 0.4), (2, t_small, w(b, "end", 2) + 0.2), (3, t_again - 0.1, t_again + 1.0),
                 (4, t_again2 - 0.1, t_again2 + 1.0), (5, t_mow - 0.2, t_mow + 1.1), (6, w(b, "tighter", 2) - 0.2, t_missed + 0.3)]
        grids = [(1, t_rooms - 0.3), (2, t_cut2), (3, t_again - 0.3), (4, t_again2 - 0.3), (5, t_mow - 0.4), (6, w(b, "tighter", 2) - 0.4)]

        def order_at(t):
            o = 1
            for n, a_, _ in draws:
                if t >= a_:
                    o = n
            if t > t_never:
                o = 7
            return o

        def f(t):
            g = VGroup()
            a = win_a(t, t0, t1, 0.4)
            S, C = self.HS, self.HC
            x0, y0 = C - S / 2
            g.add(shadow_rect(C[0], C[1], S, S, 0.8 * a, r=0.04))
            g.add(vm(rect(x0, y0, x0 + S, y0 + S), mix(BG, MINT, 0.12), 0.92 * a))
            # room grid of the current step
            gn = 0
            for n, tg in grids:
                if t >= tg:
                    gn = n
            if gn:
                N = 1 << gn
                ga = ramp(t, dict(grids)[gn], dict(grids)[gn] + 0.5)
                lines = [seg_pts((x0 + S * i / N, y0), (x0 + S * i / N, y0 + S)) for i in range(1, N)]
                lines += [seg_pts((x0, y0 + S * i / N), (x0 + S, y0 + S * i / N)) for i in range(1, N)]
                gfade = 1 - ramp(t, t_never, t_never + 1.0)
                g.add(sv(lines, MINT, 1.2 if gn < 4 else 0.7, (0.45 if gn < 4 else 0.25) * a * ga * gfade))
            g.add(sv(rect(x0, y0, x0 + S, y0 + S), MINT, 2.5, a))
            # paths: previous step as a ghost, the current one drawn by the pen
            o = order_at(t)
            if t < t_never:
                cur = [d for d in draws if d[0] == o][0]
                prog = ramp(t, cur[1], cur[2])
                if o > 1:
                    g.add(sv(polyline(self.hpt(HIL[o - 1])), GOLD, 1.6, 0.28 * a * (1 - prog)))
                P = self.hpt(hil_prefix(o, prog))
                if len(P) > 1:
                    g.add(glow_line(polyline(P), GOLD, max(1.3, 4.2 - 0.5 * o), a))
                if 0 < prog < 1:
                    g.add(glow_dot(P[-1], 0.08, "#FFF2C8", a))
                if t < t_doubles:
                    g.add(txt(f"step {o}", 30, (-5.3, 2.4), GOLD, a * ramp(t, t_rooms, t_rooms + 0.4)))
            else:
                # the limit: steps 6 → 7 settle, then the whole square lights
                blend = ramp(t, t_never, t_final + 0.8)
                g.add(sv(polyline(self.hpt(HIL[6])), GOLD, 1.3, a * (1 - blend)))
                g.add(glow_line(polyline(self.hpt(HIL[7])), GOLD, 0.9, a * blend))
                fill = ramp(t, t_every - 0.1, t_every + 0.5)
                if fill > 0:
                    g.add(soft_rect(C[0], C[1], S, S, GOLD, a * fill * (0.8 + 0.2 * math.sin(t * 2)), r=0.04))
                    g.add(vm(rect(x0, y0, x0 + S, y0 + S), GOLD, 0.32 * fill * a))
                ea = a * win_a(t, t_every3 - 0.15, t1, 0.3)
                if ea > 0:
                    g.add(txt("every point", 40, (0, 3.25), GOLD, ea))
            # the mower: tighter and tighter turns
            # stamp: perforated border + counters
            sa = a * ramp(t, t_stamp - 0.2, t_stamp + 0.6) * (1 - ramp(t, t_never, t_never + 0.8))
            if sa > 0:
                r = 0.11
                n = 18
                holes = []
                for i in range(n + 1):
                    u = i / n
                    for p in ((x0 + S * u, y0 - 0.22), (x0 + S * u, y0 + S + 0.22), (x0 - 0.22, y0 + S * u), (x0 + S + 0.22, y0 + S * u)):
                        holes.append(p)
                g.add(vm(rect(x0 - 0.35, y0 - 0.35, x0 + S + 0.35, y0 + S + 0.35), PAPER, 0.16 * sa))
                g.add(vm(discs(holes, r), BG, sa))
                g.add(txt("1 cm", 24, (C[0], y0 - 0.62), DIM, sa))
            ca = a * win_a(t, t_doubles - 0.2, t_never + 0.6, 0.3)
            if ca > 0:
                kk = int(np.interp(t, [t_doubles, t_close - 0.3, t_twenty, t_twenty + 1.0], [6, 10, 10, 20]))
                g.add(txt(f"step {kk}", 30, (-5.3, 2.4), GOLD, ca))
                L_cm = hil_len(kk)
                Ls = (f"{L_cm:,.1f} cm" if L_cm < 100 else f"{L_cm:,.0f} cm") if L_cm < 1000 else (f"{L_cm / 100:,.0f} m" if L_cm < 1e5 else f"{L_cm / 1e5:,.1f} km")
                g.add(txt("path", 24, (-5.3, 1.7), DIM, ca))
                g.add(txt(Ls, 32, (-5.3, 1.25), INK, ca))
                if kk > 6:
                    g.add(txt("(drawn here: step 6)", 18, (-5.3, 0.7), DIM, ca * ramp(t, t_twenty, t_twenty + 0.5)))
                if t > t_spot - 0.2:
                    da = ca * ramp(t, t_spot - 0.2, t_spot + 0.4)
                    g.add(txt("farthest spot", 24, (5.3, 1.7), DIM, da))
                    g.add(txt("0.0000067 mm", 32, (5.3, 1.25), INK, da))
            # the mini ruler: close on the line → close in the square
            ma = a * win_a(t, t_close2 - 0.3, t_every - 0.2, 0.3)
            if ma > 0:
                rx0, rx1 = -5.9, -3.3
                g.add(glow_line(seg_pts((rx0, 2.9), (rx1, 2.9)), GOLD, 4, ma))
                u0 = 0.3 + 0.12 * math.sin(0.6 * (t - t_close2))
                for du, col in ((0.0, "#FFF2C8"), (0.008, LIME)):
                    u = u0 + du
                    g.add(glow_dot((lerp(rx0, rx1, u), 2.9), 0.06, col, ma))
                    g.add(glow_dot(self.hpt(hil_point(u, 7)), 0.08, col, ma))
                g.add(txt("close on the line", 22, ((rx0 + rx1) / 2, 2.45), DIM, ma))
                g.add(txt("close in the square", 22, (4.9, 0.3), DIM, ma))
            return g
        self.layer(f, t0, t1, z=1)

    # ================= PRICE: some points are visited twice =================
    def build_price(self):
        t0, t1 = PH["price"] - 0.3, PH["why"] + 0.4
        t_twice, t_once = w("price", "visits"), w("price", "once")
        # a point on the shared edge x = 1/2 (lower half), reached in the first quarter of time and again in the last
        P8 = HIL[7]
        q = len(P8) // 4
        target = np.array([0.5, 0.27])
        i1 = int(np.argmin(np.hypot(*(P8[:q] - target).T)))
        i2 = 3 * q + int(np.argmin(np.hypot(*(P8[3 * q:] - target).T)))
        u1, u2 = i1 / (len(P8) - 1), i2 / (len(P8) - 1)
        Q = (P8[i1] + P8[i2]) / 2

        def f(t):
            g = VGroup()
            a = win_a(t, t0, t1, 0.4)
            S, C = self.HS, self.HC
            x0, y0 = C - S / 2
            g.add(vm(rect(x0, y0, x0 + S, y0 + S), mix(BG, MINT, 0.12), 0.92 * a))
            g.add(sv(polyline(self.hpt(P8)), GOLD, 0.8, 0.45 * a))
            g.add(sv(rect(x0, y0, x0 + S, y0 + S), MINT, 2.5, a))
            # time line on the left: two moments
            rx0, rx1 = -6.4, -3.3
            g.add(glow_line(seg_pts((rx0, 2.9), (rx1, 2.9)), GOLD, 4, a))
            g.add(txt("the line (time)", 22, ((rx0 + rx1) / 2, 2.45), DIM, a))
            for k_, (u, tt) in enumerate(((u1, t_twice - 0.4), (u2, t_twice + 0.6))):
                pa = a * ramp(t, tt, tt + 0.4)
                if pa <= 0:
                    continue
                g.add(glow_dot((lerp(rx0, rx1, u), 2.9), 0.07, ROSE, pa))
                # a bead runs along its stretch of curve to the shared point
                run = ramp(t, tt, tt + 1.4)
                uu = lerp(u - (0.04 if k_ == 0 else -0.04), u, run)
                g.add(glow_dot(self.hpt(hil_point(uu, 7)), 0.09, ROSE, pa))
            ra = a * ramp(t, t_once - 0.2, t_once + 0.3)
            if ra > 0:
                Pq = self.hpt(Q)
                g.add(sv(circ(Pq, 0.28 + 0.03 * math.sin(t * 5), 32), ROSE, 3, ra))
                g.add(txt("visited twice", 30, (Pq[0] + 1.75 + 2.2, Pq[1]), ROSE, ra))
                g.add(sv(seg_pts((Pq[0] + 0.32, Pq[1]), (Pq[0] + 2.55, Pq[1])), ROSE, 1.5, ra))
            return g
        self.layer(f, t0, t1, z=2)

    # ================= WHY: a snipped string vs a holed sheet; never both =================
    def build_why(self):
        t0, t1 = PH["why"] - 0.2, self.SW3
        y = "why"
        t_snip, t_two = w(y, "Snip"), w(y, "pieces")
        t_poke, t_one = w(y, "Poke"), w(y, "sheet", 2)
        t_match, t_turn, t_cant = w(y, "match"), w(y, "turn"), w(y, "can't")
        t_choose, t_pair, t_draw = w(y, "choose"), w(y, "Pair"), w(y, "draw")
        t_never = w(y, "Never")
        self.t_never = t_never
        rng = np.random.default_rng(2)

        def f(t):
            g = VGroup()
            a = win_a(t, t0, t1, 0.4)
            a1 = a * (1 - ramp(t, t_choose - 0.2, t_choose + 0.5))
            if a1 > 0:
                # string (left)
                sp = ramp(t, t_snip + 0.3, t_snip + 1.2)
                xs = np.linspace(-6.2, -1.2, 120)
                ys = 0.5 + 0.12 * np.sin(xs * 2.2)
                cut = -3.7
                left = np.stack([xs[xs < cut] - 0.35 * sp, ys[xs < cut] - 0.15 * sp], 1)
                right = np.stack([xs[xs >= cut] + 0.35 * sp, ys[xs >= cut] + 0.05 * sp], 1)
                g.add(glow_line(polyline(left), GOLD, 5, a1))
                g.add(glow_line(polyline(right), GOLD, 5, a1))
                sc = a1 * win_a(t, t_snip - 0.4, t_snip + 1.4, 0.25)
                if sc > 0:
                    cl = 0.35 * (1 - bump(t, t_snip + 0.1, 0.5))
                    c = np.array([cut, 0.5])
                    for sg in (1, -1):
                        bl = [c, c + np.array([-1.0, sg * (0.12 + cl)]), c + np.array([-1.0, sg * (0.02 + cl * 0.6)])]
                        g.add(vm(poly(bl), CREAM, sc))
                        g.add(sv(circ(c + np.array([-1.25, sg * (0.2 + cl)]), 0.16, 24), CREAM, 3, sc))
                g.add(txt("two pieces", 30, (-3.7, -0.6), GOLD, a1 * ramp(t, t_two - 0.2, t_two + 0.3)))
                # sheet (right)
                pa = a1 * ramp(t, t_poke - 0.6, t_poke - 0.1)
                if pa > 0:
                    c = np.array([3.6, 0.5])
                    g.add(shadow_rect(c[0], c[1], 4.2, 2.8, 0.9 * pa, r=0.05))
                    g.add(vm(rrect(c[0], c[1], 4.2, 2.8, 0.05), MINT, 0.85 * pa))
                    hp = ramp(t, t_poke + 0.1, t_poke + 0.5)
                    if hp > 0:
                        g.add(vm(circ(c + np.array([0.3, 0.1]), 0.28 * hp, 32), BG, pa))
                        g.add(sv(circ(c + np.array([0.3, 0.1]), 0.28 * hp, 32), CREAM, 2, pa))
                    oa = pa * ramp(t, t_one - 0.4, t_one + 0.2)
                    g.add(sv(rrect(c[0], c[1], 4.3, 2.9, 0.06), "#BFF5E6", 3, oa * (0.6 + 0.4 * math.sin(t * 4))))
                    g.add(txt("still one sheet", 30, (c[0], -1.35), MINT, oa))
                # match the snip to the hole → impossible
                ma = a1 * win_a(t, t_match - 0.2, t_choose, 0.3)
                if ma > 0:
                    pts = np.array([lerp(np.array([-3.7, 1.0]), np.array([3.9, 1.0]), s) + np.array([0, 1.1 * math.sin(PI * s)])
                                    for s in np.linspace(0, ramp(t, t_match - 0.2, t_match + 0.6), 40)])
                    g.add(glow_line(polyline(pts), INK, 1.8, 0.8 * ma, halo=False))
                    xa = a1 * ramp(t, t_cant - 0.15, t_cant + 0.2)
                    if xa > 0:
                        c = np.array([0.1, 2.15])
                        sz = 0.38 * (1 + 0.4 * (1 - ease(xa)))
                        g.add(glow_line(np.concatenate([seg_pts(c - sz, c + sz), seg_pts(c + np.array([-sz, sz]), c + np.array([sz, -sz]))]),
                                        ROSE, 6, xa))
            # the choice
            ca = a * ramp(t, t_choose - 0.2, t_choose + 0.5)
            if ca > 0:
                for k_, (c, title, line2, tt) in enumerate(((np.array([-3.3, 0.5]), "the zipper", "every point once · torn", t_pair),
                                                           (np.array([3.3, 0.5]), "the pen", "unbroken · some points twice", t_draw))):
                    pa = ca * ramp(t, tt - 0.3, tt + 0.3)
                    if pa <= 0:
                        continue
                    g.add(shadow_rect(c[0], c[1], 5.4, 4.1, 0.9 * pa, r=0.18))
                    g.add(vm(rrect(c[0], c[1], 5.4, 4.1, 0.18), mix(BG, INK, 0.08), 0.96 * pa))
                    g.add(txt(title, 34, (c[0], c[1] + 1.6), GOLD, pa))
                    g.add(txt(line2, 24, (c[0], c[1] - 1.55), INK, pa))
                    sq = 2.1
                    q0 = c + np.array([-sq / 2, -sq / 2 - 0.05])
                    g.add(sv(rect(q0[0], q0[1], q0[0] + sq, q0[1] + sq), MINT, 1.8, pa))
                    if k_ == 0:
                        dd = self.dust_dst[:400] * sq + q0
                        g.add(vm(discs(dd, 0.016), GOLD, 0.9 * pa))
                    else:
                        g.add(sv(polyline(HIL[4] * sq + q0), GOLD, 1.4, pa))
                na = a * ramp(t, t_never - 0.15, t_never + 0.3)
                if na > 0:
                    g.add(txt("never both", 44, (0, 3.2), ROSE, na))
                    g.add(txt("Netto, 1879", 20, (5.7, -1.95), DIM, na))
            return g
        self.layer(f, t0, t1, z=1)

    # ================= FINALE: the centimetre again, holding everything =================
    def build_finale(self):
        t0 = self.SW3
        f_ = "finale"
        t_holds, t_city, t_planet = w(f_, "holds"), w(f_, "city"), w(f_, "planet")
        t_every, t_cont = w(f_, "everything"), w(f_, "continuum")
        t_all = w(f_, "all")

        def f(t):
            g = VGroup()
            a = ramp(t, t0, t0 + 0.3)
            # the opening frame: the true-size ruler at the hook's first zoom
            g.add(self.scene_at(t, -1.78, a))
            # inside the gold band: what it holds
            cmw = 0.01 * FW / 10 ** -1.78
            yb = 0.36 * cmw * 0.42
            ha = a * gate(t, t_holds - 0.3, t_holds + 0.6, t_all + 0.5, END - 2.0)
            if ha > 0:
                # the band becomes a window: Hilbert's curve and the cosmic web glowing inside a lens above it
                c = np.array([0.0, 1.95])
                wd, ht = cmw, 2.2
                g.add(soft_rect(c[0], c[1], wd, ht, GOLD, 0.5 * ha, r=0.2))
                g.add(vm(rrect(c[0], c[1], wd, ht, 0.2), "#0C2A22", 0.92 * ha))
                ev = ramp(t, t_every - 0.2, t_every + 1.0)
                P = HIL[5] * np.array([wd * 0.9, ht * 0.8]) + (c - np.array([wd * 0.45, ht * 0.4]))
                g.add(sv(polyline(P), GOLD, 1.2, 0.45 * ha * (1 - 0.6 * ev)))
                W = WEB * np.array([wd * 0.47, ht * 0.45]) + c
                g.add(vm(discs(W, 0.012 + 0.02 * WEB_SZ), "#DFFBF2", 0.85 * ha * ev))
                g.add(sv(rrect(c[0], c[1], wd, ht, 0.2), GOLD, 2.2, ha))
                g.add(sv(np.concatenate([seg_pts((-wd / 2, c[1] - ht / 2), (-wd / 2, yb)), seg_pts((wd / 2, c[1] - ht / 2), (wd / 2, yb))]),
                         GOLD, 1.5, 0.5 * ha))
                # not a city, not a planet
                for tt, lab in ((t_city, "a city?"), (t_planet, "a planet?")):
                    la = ha * win_a(t, tt - 0.2, t_every, 0.25)
                    if la > 0:
                        g.add(txt(lab, 26, (c[0] + (-5.2 if lab == "a city?" else 5.2), c[1]), DIM, la))
                g.add(txt("everything", 34, (c[0], c[1] + ht / 2 + 0.4), MINT,
                          ha * ramp(t, t_every, t_every + 0.5) * (1 - ramp(t, t_cont - 0.6, t_cont - 0.1))))
            ca = a * gate(t, t_cont - 0.2, t_cont + 0.5, END - 4.0, END - 2.2)
            if ca > 0:
                g.add(txt("the continuum", 46, (0, 3.5), GOLD, ca))
            return g
        self.layer(f, t0, END + 0.1, z=1)

    # ================= camera, hits, sound =================
    def camera_plan(self):
        for T in (self.T1, self.T2, self.T3):
            self.transition(T, dur=0.8, sfx="whoosh")
        # hits: soft light (identity: "light"), only on hit words
        self.hit(w("promise", "drawn"), (0, 0.35), GOLD, 0.6, sparks=False, punch=False)
        self.hit(w("square", "Surely"), (3.6, -0.3), MINT, 0.6, sparks=False, punch=False, sfx="thud")
        self.hit(self.t_one_hit, (self.ZX0 + 1.4, self.RUL_Y + 0.9), GOLD, 0.7, sparks=False, sfx="chime", note="D6")
        self.hit(self.t_fingernail, (0, 0.15), GOLD, 1.2, sparks=False, sfx="impact", big=True)
        self.hit(self.t_every_hit, (0, 0.25), GOLD, 1.3, sparks=False, sfx="impact", big=True)
        self.hit(self.t_never, (0, 3.2), ROSE, 0.8, sparks=False, sfx="thud")
        # camera: small pushes only (the scale journey is drawn in log space)
        self.shot(self.t_split + 1.2, (0, 0.3), 1.07, 6.0)
        self.wide(w("gut", "no") - 1.0, 1.2)
        self.shot(w("zip", "First") - 0.3, (2.6, 1.1), 1.18, 1.6)
        self.wide(w("zip", "One", 2) - 0.6, 1.2)
        self.shot(w("tear", "Point") - 0.4, (1.4, 1.6), 1.15, 1.4)
        self.wide(w("tear", "Unzip") - 0.2, 1.0)
        self.shot(w("build", "Again") - 0.2, (0, 0.25), 1.12, 3.0)
        self.wide(w("stamp", "Each") - 0.3, 1.4)
        # sound design
        for wd in ("room", "city", "Earth", "stars"):
            self.sfx("tick", at=w("hook", wd), note="G5", soft=True)
        self.sfx("riser", at=w("hook", "edge") - 0.8, dur=1.6)
        self.sfx("chime", at=w("hook", "exactly"), note="G6")
        self.sfx("riffle", at=w("gut", "number"), dur=1.2)
        for wd in ("bigger", "spaces"):
            self.sfx("pop", at=w("promise", wd))
        self.sfx("pop", at=w("promise", "bigger", 2))
        self.sfx("glass" if False else "slice", at=w("promise", "breaks"), note="G5")
        self.sfx("thud", at=w("point", "dot") + 0.1)
        self.sfx("riser", at=w("point", "Zoom"), dur=2.4)
        self.sfx("pop", at=w("point", "bus"))
        self.sfx("thud", at=w("point", "fit"))
        for i in range(7):
            self.sfx("tick", at=w("pairing", "One") + 0.3 * i + 0.4, note=["G5", "A5", "B5", "D6", "E6", "G6", "D6"][i], soft=True)
        self.sfx("chime", at=w("shadow", "perfect"), note="E6")
        self.sfx("whoosh", at=w("bowl", "race") + 0.3)
        self.sfx("pop", at=w("bowl", "up"))
        self.sfx("riffle", at=w("square", "lines") - 0.2, dur=2.4)
        self.sfx("flick", at=w("cantor", "three") + 0.3)
        self.sfx("flick", at=w("cantor", "three") + 0.8)
        self.sfx("flick", at=w("cantor", "three") + 1.3)
        self.sfx("chime", at=w("cantor", "Then"), note="G6")
        for i in range(6):
            self.sfx("tick", at=w("address", "Across") + 0.65 + 0.28 * i, note="A5", soft=True)
            self.sfx("tick", at=w("address", "Up") + 0.3 + 0.28 * i, note="B5", soft=True)
        for i, wd in enumerate(("Two", "Five", "One")):
            self.sfx("click", at=w("zip", wd) + 0.2)
        self.sfx("riffle", at=w("zip", "One") + 0.4, dur=0.9)
        self.sfx("riffle", at=w("unzip", "unzip"), dur=1.6)
        self.sfx("chime", at=w("unzip", "Nobody"), note="E6")
        self.sfx("pop", at=w("snag", "Zipping"))
        self.sfx("riser", at=w("space", "Every") - 0.4, dur=w("space", "fingernail") - w("space", "Every") + 0.4)
        self.sfx("slice", at=w("tear", "Unzip") + 0.3, note="G5")
        self.sfx("whoosh", at=w("tear", "shreds") + 0.5)
        self.sfx("click", at=w("challenge", "pen"))
        self.sfx("pop", at=w("peano", "year"))
        for wd, k in (("rooms", 1), ("cut", 2), ("Again", 1), ("again", 2)):
            self.sfx("tick", at=w("build", wd, k), note="D6", soft=False)
        self.sfx("riser", at=w("limit", "never"), dur=w("limit", "every") - w("limit", "never"))
        self.sfx("slice", at=w("why", "Snip") + 0.1, note="D6")
        self.sfx("pop", at=w("why", "Poke") + 0.2)
        self.sfx("chime", at=w("finale", "continuum"), note="G6")
