"""minus_twelfth: the 2D body (Manim). FIRST PASS for the stills sheet.

Device: THE TILE ROAD. Every number is an engraved rounded tile: positive = white tile, dark numeral; negative =
grey OUTLINED tile, grey numeral. Red (AMBER/ROSE = #FF3B30) means only -1/12 (the proof card, the gap bracket, the
road card). Big moments are a centred Century Gothic card with a thin rule (red for -1/12), the picture dimmed behind.
Everything is a pure function of the clock (redraw layers), so peek.py stills match the render.

3D shots (core/shot3d.py, script.json "shots3d") cover: 0 -> stakes, lamp -> slide, doubt:mailed -> doubt:Today,
road -> road:But, any_fog -> any_fog:The, fingerprint -> end. Under them only a cheap backdrop (faint top-down tiles).
Helpers: tile()/row() (engraved tiles), Lane (racer: hops arc ABOVE for forward, BELOW for backward), expr() (text with
stacked fractions; Century Gothic lacks 1/3, 1/6 ...), road_persp() (a perspective tile road), card() (big moments).
"""
from __future__ import annotations

import functools
import math
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance, ImageOps

from base import *
from fog_data import FOGS, curve, total

RED = AMBER                       # the only accent: -1/12
STONE = "#101010"
TS, PITCH, X0, XT = 0.9, 1.12, -5.6, 5.75     # tile size, pitch, first column x, tag column x
YA, YB, YC = 1.35, 0.05, -1.35                 # the three row heights (top, slid copy / quarter row, result)
Y2R = 0.18                                     # shuffle: the reordered tile row, between the two lanes
FOOT_H = 0.15                                  # footnote cap height (small caps grey)
REAL = Path("real")
GRAPH_L = (-6.85, -1.475, -0.45, 2.125)            # road split screen: left panel (16:9) for the 3D plate


# ============================================================ timing
def W(pid: str, word: str, after: float | None = None) -> float:
    """Start of `word` in section pid (the first one at or after `after`)."""
    if after is None:
        return cue(pid, word)
    norm = lambda s: "".join(ch for ch in s.lower() if ch.isalnum() or ch == "'")
    words = next(p for p in NARR["phrases"] if p["id"] == pid)["words"]
    for x in words:
        if x["start"] >= after - 1e-6 and norm(word) == norm(x["text"]):
            return x["start"]
    raise KeyError(f"{pid}:{word} after {after}")


def win_(t, a, b, fade=0.35) -> float:
    """1 inside [a, b], eased fades of `fade` outside."""
    return gate(t, a - fade, a, b, b + fade)


def lerp(a, b, k):
    return a + (b - a) * k


def ramp(t, a, dur=0.4) -> float:
    return ease((t - a) / dur)


# ============================================================ text
@functools.lru_cache(maxsize=None)
def _run(s: str, bold: bool = True):
    """Outline points of s, in units of digit height, baseline at y = 0 and left edge at x = 0 (a leading '0' sets the
    baseline and the scale, then is dropped)."""
    t = Text("0" + s, font=MATH_FONT, font_size=96, weight=BOLD if bold else NORMAL)
    z = t.submobjects[0]
    zh, base = z.height, z.get_bottom()[1]
    rest = t.submobjects[1:]
    pts = [m.points for r in rest for m in r.family_members_with_points()]
    if not pts:
        return np.zeros((0, 3)), 0.0
    P = np.concatenate(pts)
    left = min(r.get_left()[0] for r in rest)
    P = (P - np.array([left, base, 0])) / zh
    return P, float(P[:, 0].max())


def txt(s: str, h: float, color=INK, o: float = 1.0, bold: bool = True) -> VMobject:
    P, _ = _run(s, bold)
    m = VMobject(fill_color=color, fill_opacity=o, stroke_width=0)
    m.set_points(P * h)
    m.label = s
    return m


FR = re.compile(r"\{([^{}/]*)/([^{}]*)\}")


def expr(s: str, h: float, color=INK, o: float = 1.0, bold: bool = True) -> VGroup:
    """A line of text with stacked fractions written {a/b}; baseline at y = 0, left at x = 0."""
    parts, pos = [], 0
    for m in FR.finditer(s):
        if m.start() > pos:
            parts.append(("t", s[pos:m.start()]))
        parts.append(("f", m.group(1), m.group(2)))
        pos = m.end()
    if pos < len(s):
        parts.append(("t", s[pos:]))
    g, x = VGroup(), 0.0
    for p in parts:
        if p[0] == "t":
            run = p[1]
            core = run.strip(" ")
            x += (len(run) - len(run.lstrip(" "))) * 0.3 * h
            if core:
                g.add(txt(core, h, color, o, bold).shift(RIGHT * x))
                x += _run(core, bold)[1] * h
            x += (len(run) - len(run.rstrip(" "))) * 0.3 * h
        else:
            fh = 0.64 * h
            A, B = txt(p[1], fh, color, o, bold), txt(p[2], fh, color, o, bold)
            wb = max(A.width, B.width) + 0.2 * h
            cx, ax = x + 0.06 * h + wb / 2, 0.5 * h
            bar = Rectangle(width=wb, height=0.08 * h).set_fill(color, o).set_stroke(width=0).move_to([cx, ax, 0])
            A.shift([cx - A.get_center()[0], ax + 0.14 * h - A.get_bottom()[1], 0])
            B.shift([cx - B.get_center()[0], ax - 0.14 * h - B.get_top()[1], 0])
            g.add(A, bar, B)
            x += wb + 0.14 * h
    return g


def at_c(m: Mobject, x, y) -> Mobject:
    return m.move_to([x, y, 0])


def num(label: str, h: float, color, o=1.0) -> VGroup:
    """A tile engraving: '7', '−4', '+1/3' (fractions stack)."""
    s, sign = label, ""
    if s[:1] in "+−":
        sign, s = s[0], s[1:]
    if "/" in s and "{" not in s:
        a, b = s.split("/")
        return expr(f"{sign}{{{a}/{b}}}", h, color, o)
    return expr(label, h, color, o)


def foot(s: str, x: float, y: float, o: float, align="r") -> VMobject:
    m = txt(s, FOOT_H, DIM, o, bold=False)
    return m.shift([x - (m.get_right()[0] if align == "r" else 0), y, 0])


def fmt_n(v: float) -> str:
    return f"{v:,.0f}" if abs(v) >= 100 else (f"{v:.2f}".rstrip("0").rstrip(".") if v != int(v) else str(int(v)))


# ============================================================ tiles
@functools.lru_cache(maxsize=None)
def _rr(w: float, h: float):
    return RoundedRectangle(corner_radius=0.2 * min(w, h), width=w, height=h).points.copy()


def tile(label, x, y, kind="pos", o=1.0, s=TS, glow=0.0, lift=0.0, h=None) -> VGroup:
    """One engraved tile. kind: pos (white, dark numeral), neg (grey outline), zero (faint), tag (dark, white
    outline), red (dark, red outline). lift raises it off the road (bigger, softer shadow)."""
    g = VGroup()
    if o <= 0.004:
        return g
    P = _rr(round(s, 3), round(h or s, 3))
    c = np.array([x, y + lift, 0.0])
    g.add(VMobject().set_points(P + c + [0.04 + 0.12 * lift, -0.07 - 0.3 * lift, 0]).set_fill(BLACK, 0.5 * o)
          .set_stroke(width=0))
    if glow > 0:
        col = RED if kind == "red" else INK
        g.add(VMobject().set_points(P * 1.22 + c).set_fill(col, 0.13 * glow * o).set_stroke(col, 14, 0.06 * glow * o))
    body = VMobject().set_points(P + c)
    nc, no = "#151515", o
    if kind == "pos":
        body.set_fill(INK, o).set_stroke("#BEBEBE", 1.5, o)
    elif kind == "neg":
        body.set_fill(STONE, 0.92 * o).set_stroke(DIM, 3.2, o)
        nc = DIM
    elif kind == "zero":
        body.set_fill(STONE, 0.6 * o).set_stroke(DIM, 1.6, 0.45 * o)
        nc, no = DIM, 0.6 * o
    elif kind == "tag":
        body.set_fill("#0D0D0D", 0.94 * o).set_stroke(INK, 2.6, o)
        nc = INK
    elif kind == "red":
        body.set_fill("#0D0D0D", 0.94 * o).set_stroke(RED, 3.2, o)
        nc = RED
    g.add(body)
    if label != "":
        n = num(label, 0.4 * s, nc, no)
        sc = min(1.0, 0.76 * s / max(n.width, 1e-3), 0.76 * (h or s) / max(n.height, 1e-3))
        n.scale(sc).move_to(c)
        g.add(n)
    return g


def kind_of(label: str) -> str:
    if label.startswith("−"):
        return "neg"
    if label == "0":
        return "zero"
    return "pos"


def colx(k: float) -> float:
    return X0 + k * PITCH


def edge_fade(k: float) -> float:
    """Rows run off to the right into darkness (endless)."""
    return 1.0 if k <= 5 else max(0.0, 1 - 0.3 * (k - 5)) ** 1.3


def row(labels, y, t, t_in=None, o=1.0, dx=0.0, s=TS, kinds=None, glows=None, lifts=None, fade=True) -> VGroup:
    """A row of tiles from column 0; t_in[k] = when tile k appears (drops in)."""
    g = VGroup()
    for k, lab in enumerate(labels):
        a = 1.0 if t_in is None else ramp(t, t_in[k], 0.3)
        if a <= 0.004:
            continue
        x = colx(k) + dx
        kk = (x - X0) / PITCH
        f = edge_fade(kk) if fade else 1.0
        g.add(tile(lab, x, y + 0.25 * (1 - a), (kinds[k] if kinds else kind_of(lab)), o * a * f, s,
                   glow=(glows[k] if glows else 0.0), lift=(lifts[k] if lifts else 0.0)))
    return g


def bracket_h(x0, x1, y, o, color=INK, tick=0.14, down=True, w=3.0) -> VGroup:
    s = -1 if down else 1
    g = VGroup(Line([x0, y, 0], [x1, y, 0]), Line([x0, y, 0], [x0, y - s * tick, 0]), Line([x1, y, 0], [x1, y - s * tick, 0]))
    return g.set_stroke(color, w, o)


def bracket_v(x, y0, y1, o, color=RED, tick=0.16, w=4.5) -> VGroup:
    g = VGroup(Line([x, y0, 0], [x, y1, 0]), Line([x, y0, 0], [x - tick, y0, 0]), Line([x, y1, 0], [x - tick, y1, 0]))
    return g.set_stroke(color, w, o)


def lamp_icon(x, y, s, b, o) -> VGroup:
    """A small desk lamp: shade, bulb at brightness b (0..1), stand."""
    g = VGroup()
    if o <= 0.004:
        return g
    for k in range(3, 0, -1):
        g.add(Circle(radius=s * (0.22 + 0.32 * k)).move_to([x, y - 0.12 * s, 0]).set_fill(INK, 0.06 * b * o).set_stroke(width=0))
    shade = Polygon([x - 0.32 * s, y, 0], [x + 0.32 * s, y, 0], [x + 0.16 * s, y + 0.34 * s, 0], [x - 0.16 * s, y + 0.34 * s, 0])
    g.add(shade.set_fill("#2A2A2A", o).set_stroke(DIM, 2, o))
    g.add(Circle(radius=0.11 * s).move_to([x, y - 0.06 * s, 0]).set_fill(interpolate_color(ManimColor("#333333"), ManimColor(INK), b), o)
          .set_stroke(width=0))
    g.add(Line([x + 0.12 * s, y + 0.3 * s, 0], [x + 0.36 * s, y + 0.62 * s, 0]).set_stroke(DIM, 3, o))
    g.add(Line([x + 0.36 * s, y + 0.62 * s, 0], [x + 0.5 * s, y - 0.55 * s, 0]).set_stroke(DIM, 3, o))
    g.add(Line([x + 0.25 * s, y - 0.55 * s, 0], [x + 0.75 * s, y - 0.55 * s, 0]).set_stroke(DIM, 4, o))
    return g


# ============================================================ racer lanes
def greedy(target: float, n: int):
    """Riemann's recipe (verify.py): forward 1, 1/3, 1/5 ... while at or below the target, else back 1/2, 1/4 ..."""
    s, o, e, mv = 0.0, 1, 2, []
    for _ in range(n):
        if s <= target:
            mv.append(1 / o)
            o += 2
        else:
            mv.append(-1 / e)
            e += 2
        s += mv[-1]
    return mv


def sched(segs):
    """[(n hops, t_first, t_last, max dur)] -> start times and durations."""
    ts, ds = [], []
    for n, a, b, dmax in segs:
        if n <= 0:
            continue
        step = (b - a) / max(1, n - 1)
        for i in range(n):
            ts.append(a + i * step)
            ds.append(dmax if n == 1 else min(dmax, 0.95 * step) if step > 0 else dmax)
    return ts, ds


def arc_pts(xa, xb, y, hgt, upto=1.0, n=None):
    n = n or max(4, min(18, int(abs(xb - xa) * 9) + 4))
    th = np.linspace(0, PI * upto, n + 1)
    return np.column_stack([(xa + xb) / 2 - (xb - xa) / 2 * np.cos(th), y + hgt * np.sin(th), np.zeros(n + 1)])


class Lane:
    """A racer making signed moves: positions are the running sums; hop k starts at times[k] and lasts durs[k]."""

    def __init__(self, moves, times, durs):
        self.mv = np.asarray(moves, float)
        self.pos = np.concatenate([[0.0], np.cumsum(self.mv)])
        self.ts, self.ds = np.asarray(times, float), np.asarray(durs, float)

    def done(self, t) -> int:
        return int(np.searchsorted(self.ts + self.ds, t, side="right"))

    def value(self, t) -> float:
        k = self.done(t)
        if k < len(self.mv) and t > self.ts[k]:
            a = ease((t - self.ts[k]) / self.ds[k])
            return lerp(self.pos[k], self.pos[k + 1], a)
        return self.pos[k]

    def draw(self, t, y, xm, arc_k, o=1.0, puck=True, sx=1.0, ox=None, fresh=8) -> VGroup:
        """Arcs above (forward) / below (backward), arc height = arc_k x hop length; sx scales x about ox (why_half)."""
        g = VGroup()
        if o <= 0.004:
            return g
        X = (lambda v: xm(v)) if sx == 1.0 else (lambda v: ox + (xm(v) - ox) * sx)
        k = self.done(t)
        cur = None
        if k < len(self.mv) and t > self.ts[k]:
            cur = ease((t - self.ts[k]) / self.ds[k])
        bins = {(f, r): ([], []) for f in (True, False) for r in (True, False)}
        last = k + (1 if cur is not None else 0)
        for i in range(last):
            xa, xb = X(self.pos[i]), X(self.pos[i + 1])
            fwd = self.mv[i] > 0
            P = arc_pts(xa, xb, y, (1 if fwd else -1) * arc_k * abs(xb - xa), cur if i == k else 1.0)
            A, B = bins[(fwd, i >= last - fresh)]
            A.append(P[:-1])
            B.append(P[1:])
        # the travelled path: recent hops bright with a soft glow underlay, older ones a dimmer trace
        for (fwd, rec), (A, B) in sorted(bins.items(), key=lambda kv: kv[0][1]):
            if A:
                a, b = np.concatenate(A), np.concatenate(B)
                col = INK if fwd else "#ABABAB"
                if rec:
                    g.add(segments(a, b, stroke_color=col, stroke_width=14, stroke_opacity=0.10 * o))
                    g.add(segments(a, b, stroke_color=col, stroke_width=4.6, stroke_opacity=o))
                else:
                    g.add(segments(a, b, stroke_color=col, stroke_width=3.2, stroke_opacity=0.62 * o))
        if puck:
            v = self.value(t)
            px, py = X(v), y
            if cur is not None:
                xa, xb = X(self.pos[k]), X(self.pos[k + 1])
                fwd = self.mv[k] > 0
                py = y + (1 if fwd else -1) * arc_k * abs(xb - xa) * math.sin(PI * cur)
                px = (xa + xb) / 2 - (xb - xa) / 2 * math.cos(PI * cur)
            # lit puck: a pool of light on the stone strip under it (fades as it hops away), halo, hot core
            near = 1 - min(1.0, abs(py - y) / 1.6)
            g.add(Ellipse(width=1.1, height=0.34).move_to([px, y, 0]).set_fill(INK, 0.16 * near * o).set_stroke(width=0))
            g.add(Ellipse(width=0.55, height=0.17).move_to([px, y, 0]).set_fill(INK, 0.22 * near * o).set_stroke(width=0))
            g.add(Circle(radius=0.48).move_to([px, py, 0]).set_fill(INK, 0.07 * o).set_stroke(width=0))
            g.add(Circle(radius=0.29).move_to([px, py, 0]).set_fill(INK, 0.2 * o).set_stroke(width=0))
            g.add(Circle(radius=0.15).move_to([px, py, 0]).set_fill(INK, o).set_stroke("#FFFFFF", 2, o))
        return g


def lane_line(xm, y, v0, v1, ticks, o, labels=True, h=0.32, draw=1.0) -> VGroup:
    g = VGroup()
    if o <= 0.004:
        return g
    xa, xb = xm(v0), xm(v1)
    xe = lerp(xa, xb, draw)
    # the lane is a strip of stone slabs (the road's tile language), the line engraved along it
    SH, SL = 0.42, 1.0
    x = xa
    while xe - x > 0.08:
        w = min(SL, xe - x)
        r = RoundedRectangle(corner_radius=0.06, width=max(0.02, w - 0.06), height=SH).move_to([x + w / 2, y, 0])
        g.add(r.set_fill("#1E1E1E", 0.95 * o).set_stroke("#343434", 1.4, o))
        x += SL
    g.add(Line([xa, y + SH / 2 - 0.01, 0], [xe, y + SH / 2 - 0.01, 0]).set_stroke("#454545", 1.4, o))
    g.add(Line([xa, y, 0], [xe, y, 0]).set_stroke("#9A9A9A", 3.0, o))
    for v, s in ticks:
        x = xm(v)
        if x > xe:
            continue
        g.add(Line([x, y - 0.13, 0], [x, y + 0.13, 0]).set_stroke("#C4C4C4", 3.0, o))
        if labels and s:
            m = txt(s, h, "#B4B4B4", o)
            g.add(m.shift([x - m.get_center()[0], y - 0.32 - h - m.get_bottom()[1], 0]))
    return g


def flag(x, y, o, drop=1.0, label=None, h=0.3, lab_side="up") -> VGroup:
    g = VGroup()
    if o <= 0.004:
        return g
    dy = 0.8 * (1 - drop)
    g.add(Line([x, y + dy, 0], [x, y + 0.78 + dy, 0]).set_stroke(INK, 3, o))
    g.add(Polygon([x, y + 0.78 + dy, 0], [x + 0.34, y + 0.66 + dy, 0], [x, y + 0.54 + dy, 0]).set_fill(INK, o).set_stroke(width=0))
    if label:
        m = txt(label, h, INK, o)
        if lab_side == "up":
            m.shift([x - m.get_center()[0], y + 0.95 + dy, 0])
        else:
            m.shift([x - m.get_center()[0], y - 0.32 - h - 0.05, 0])
        # dark pill behind the value so the lane's arcs never run through it
        g.add(RoundedRectangle(corner_radius=0.08, width=m.width + 0.3, height=m.height + 0.22).move_to(m.get_center())
              .set_fill("#0B0B0B", 0.88 * o).set_stroke(width=0))
        g.add(m)
    return g


# ============================================================ road pictures
def road_persp(off: float, o: float = 1.0, fogN: float | None = None, n: int = 30, hz: float = 1.0) -> VGroup:
    """The tile road in perspective (frame coordinates, horizon at y = hz), tile n numbered n; off = tiles travelled.
    fogN: numerals dim by the even fade eta = exp(-n/N) (the fog), plus a grey haze toward the horizon."""
    g = VGroup()
    if o <= 0.004:
        return g
    F, Hc = 3.2, 5.0
    P = lambda X, Z: [X * F / Z, hz - Hc / Z, 0]
    k0 = max(1, int(math.floor(off - 1)))
    for m in range(k0 + n, k0 - 1, -1):     # far to near
        z = 0.4 + (m - off) * 0.9
        za, zb = z - 0.36, z + 0.36
        if za < Hc / (hz + 4.0) or m < 1:
            continue
        far = max(0.0, 1 - z / 26)
        if far <= 0:
            continue
        q = [P(-0.72, za), P(0.72, za), P(0.72, zb), P(-0.72, zb)]
        g.add(Polygon(*q).set_fill("#141414", o * min(1, far * 1.5)).set_stroke("#3C3C3C", 1.2, o * far))
        hh = 0.34 * F / z
        if hh > 0.05:
            b = math.exp(-m / fogN) if fogN else 1.0
            lab = txt(str(m), hh, "#F3EBDD", o * far * (0.15 + 0.85 * b))
            lab.stretch(0.55, 1).move_to(P(0, z))
            g.add(lab)
    if fogN:
        for k in range(5):
            yb = hz - 0.15 - 0.35 * k
            g.add(Rectangle(width=6.0 - k, height=0.5).move_to([0, yb, 0]).set_fill("#A9B2BC", 0.05 * o).set_stroke(width=0))
    return g


def receipt(x, y, o, tick=0.0) -> VGroup:
    g = VGroup()
    if o <= 0.004:
        return g
    w, h = 2.7, 3.7
    paper = RoundedRectangle(corner_radius=0.06, width=w, height=h).move_to([x, y, 0])
    g.add(paper.copy().shift([0.06, -0.1, 0]).set_fill(BLACK, 0.5 * o).set_stroke(width=0))
    g.add(paper.set_fill("#E9E6DF", o).set_stroke(width=0))
    for i, (a, b) in enumerate(((0.9, 0.35), (0.7, 0.3), (1.1, 0.4), (0.6, 0.3), (0.8, 0.35))):
        yy = y + h / 2 - 0.45 - 0.38 * i
        g.add(Rectangle(width=a, height=0.09).move_to([x - w / 2 + 0.3 + a / 2, yy, 0]).set_fill("#9A958C", o).set_stroke(width=0))
        g.add(Rectangle(width=b, height=0.09).move_to([x + w / 2 - 0.3 - b / 2, yy, 0]).set_fill("#9A958C", o).set_stroke(width=0))
    yl = y + h / 2 - 0.45 - 0.38 * 5 + 0.08
    g.add(Line([x - w / 2 + 0.25, yl, 0], [x + w / 2 - 0.25, yl, 0]).set_stroke("#555046", 2, o))
    tot = txt("12.40", 0.36, "#151515", o)
    g.add(tot.shift([x + w / 2 - 0.3 - tot.get_right()[0], yl - 0.62, 0]))
    if tick > 0:
        ck = VMobject().set_points_as_corners([[x - 0.95, yl - 0.45, 0], [x - 0.75, yl - 0.65, 0], [x - 0.38, yl - 0.18, 0]])
        g.add(ck.set_stroke("#151515", 6, o * tick))
    return g


def plates_sil(o, glow=1.0, t=0.0) -> VGroup:
    """Two metal plates seen slightly from the side (a preview of the 3D plates shot): bevelled faces, a soft light
    between them, and empty space as wiggling waves: every wavelength outside, only the ones that fit inside."""
    g = VGroup()
    if o <= 0.004:
        return g
    for k in range(5, 0, -1):
        g.add(Rectangle(width=0.2 + 0.26 * k, height=4.8).move_to([0, 0.35, 0]).set_fill(INK, 0.03 * glow * o).set_stroke(width=0))
    # waves: one multi-path, outside on both sides (all wavelengths), inside only whole half-waves across the gap
    w_out, w_in = VMobject(), VMobject()
    for j in range(14):
        y = -1.75 + j * 0.32
        lam = 0.35 + 0.9 * ((j * 0.37) % 1)
        for side in (-1, 1):
            xs = np.linspace(side * 0.62, side * 6.6, 70)
            amp = 0.07 * (1 - np.abs(xs) / 7.2)
            pts = np.stack([xs, y + amp * np.sin(2 * np.pi * xs / lam - 2.2 * t * (1 + 0.2 * j % 3) + j), 0 * xs], 1)
            w_out.start_new_path(pts[0])
            w_out.add_points_as_corners(pts[1:])
        if j % 3 == 1:                                  # inside: a standing wave with nodes on the plates
            xs = np.linspace(-0.25, 0.25, 24)
            pts = np.stack([xs, y + 0.06 * np.sin(np.pi * (xs + 0.25) / 0.5) * np.sin(2.6 * t + j), 0 * xs], 1)
            w_in.start_new_path(pts[0])
            w_in.add_points_as_corners(pts[1:])
    g.add(w_out.set_stroke(INK, 1.6, 0.28 * o).set_fill(opacity=0))
    g.add(w_in.set_stroke(INK, 1.6, 0.5 * o).set_fill(opacity=0))
    for sx in (-1, 1):
        x = sx * 0.42
        face = Polygon([x - 0.17, -2.15, 0], [x + 0.17, -2.0, 0], [x + 0.17, 2.85, 0], [x - 0.17, 2.7, 0])
        g.add(face.set_fill("#3A3E42", o).set_stroke("#8A8E92", 1.5, o))
        g.add(Line([sx * 0.25, -2.05, 0], [sx * 0.25, 2.78, 0]).set_stroke(INK, 3, 0.9 * o))     # lit inner edge
    return g


# ============================================================ graph (road, any_fog)
class View:
    """A window on the (N, total) plane drawn into a screen panel."""

    def __init__(self, panel, n0, n1, y0, y1):
        self.panel = panel          # (x0, y0, x1, y1) on screen
        self.n0, self.n1, self.y0, self.y1 = n0, n1, y0, y1

    def P(self, N, Y):
        x0, y0, x1, y1 = self.panel
        return np.array([x0 + (N - self.n0) / (self.n1 - self.n0) * (x1 - x0), y0 + (Y - self.y0) / (self.y1 - self.y0) * (y1 - y0), 0.0])

    def inside(self, p, m=0.0):
        x0, y0, x1, y1 = self.panel
        return x0 - m <= p[0] <= x1 + m and y0 - m <= p[1] <= y1 + m


def view_mix(a: View, b: View, k: float) -> View:
    """Glide between windows: centres linear, sizes in log (a camera push)."""
    ca, cb = ((a.n0 + a.n1) / 2, (a.y0 + a.y1) / 2), ((b.n0 + b.n1) / 2, (b.y0 + b.y1) / 2)
    wa, wb = (a.n1 - a.n0, a.y1 - a.y0), (b.n1 - b.n0, b.y1 - b.y0)
    kc = k ** 0.6 if k > 0 else 0.0     # centre arrives a little before the zoom finishes
    cx, cy = lerp(ca[0], cb[0], kc), lerp(ca[1], cb[1], kc)
    w = math.exp(lerp(math.log(wa[0]), math.log(wb[0]), k))
    h = math.exp(lerp(math.log(wa[1]), math.log(wb[1]), k))
    return View(a.panel, cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2)


def zoom_view(panel, shape, N, half_h=0.17, slope=1.15) -> View:
    """A window centred between the curve and the total at N, the gap 1/12 filling a fixed share of the height; its
    width keeps the curve's on-screen slope fixed, so the picture rides up the curve unchanged."""
    x0, y0, x1, y1 = panel
    C = FOGS[shape][1]
    half_w = slope * (x1 - x0) * half_h / (2 * C * N * (y1 - y0))
    yc = curve(shape, N) - 1 / 24
    return View(panel, N - half_w, N + half_w, yc - half_h, yc + half_h)


@functools.lru_cache(maxsize=None)
def tot(shape: str, N: float) -> float:
    return total(shape, N)


def curve_mob(v: View, shape, o, upto=1.0, width=4.0, color=INK) -> VMobject:
    ns = np.linspace(max(v.n0, 0.0), v.n0 + (v.n1 - v.n0) * upto, 90)
    pts = np.array([v.P(n, curve(shape, n)) for n in ns])
    x0, y0, x1, y1 = v.panel
    keep = (pts[:, 1] >= y0 - 0.02) & (pts[:, 1] <= y1 + 0.02)
    pts = pts[keep]
    m = VMobject()
    if len(pts) > 1:
        m.set_points_as_corners(pts)
    return m.set_stroke(color, width, o).set_fill(opacity=0)


def dots_mob(v: View, shape, Ns, o, r=0.075) -> VGroup:
    g = VGroup()
    for n in Ns:
        p = v.P(n, tot(shape, round(n, 6)))
        if v.inside(p, -0.02):
            g.add(Circle(radius=r).move_to(p).set_fill(INK, o).set_stroke(width=0))
    return g


# ============================================================ the scene
class MinusTwelfth(BaseScene):
    def construct(self):
        self.still = []
        self.init_stage()
        self.plan()
        self.camera_plan()
        self.backdrop()
        self.photo()
        self.plates()
        for fn, z in ((self.L_stakes, 2), (self.L_lamprow, 2), (self.L_rows, 2), (self.L_eqs, 4), (self.L_suspect, 2),
                      (self.L_zero, 2), (self.L_broken, 2), (self.L_turn, 2), (self.L_race, 2), (self.L_riemann, 2),
                      (self.L_lesson, 2), (self.L_doubt, 3), (self.L_graph, 2), (self.L_anyfog, 2),
                      (self.L_cards, 20), (self.L_chips, 25)):
            self.add(redraw(lambda fn=fn, z=z: fn(self.t()).set_z_index(z)))
        T = self.T
        self.hit(T["sub_12"], at=(0, 0.35), color=RED, power=0.9, sparks=False, ring=False, sfx="impact")
        self.hit(T["zo_zero"], at=(0, 0.35), color=INK, power=0.9, sparks=False, ring=False, sfx="impact")
        self.hit(T["rd_12"], at=(0, 0.35), color=RED, power=1.0, sparks=False, ring=False, sfx="impact", big=True)
        self.transition(W("doubt", "So") - 0.4, "shutter", 0.8, accent=RED)
        self.transition(W("plates", "And") - 0.4, "shutter", 0.8, accent=RED)
        self.transition(W("ending", "So") - 0.4, "shutter", 0.8, accent=RED)
        self.sfx("thud", at=T["sl_slide"] + 0.55)
        self.sfx("thud", at=T["zo_slide"] + 1.3)
        self.run_to(END)
        self.finish_stage()

    def dust(self) -> VGroup:
        """The base dust, without the accent colour (red means only -1/12 in this video)."""
        g = super().dust()
        for d in g:
            d.set_color(INK if d.get_color().to_hex().upper() != ICE.upper() else ICE)
        return g

    def _frame_at(self, t: float):
        d0 = self.drift
        if any(a <= t <= b for a, b in self.still):      # no drift on the equations or the graph
            self.drift = 0.0
        super()._frame_at(t)
        self.drift = d0

    # ============================================================ plan
    def plan(self):
        T = self.T = {}
        T["st_three"] = W("stakes", "three")
        T["st_so"] = W("stakes", "So")
        T["st_true"] = W("stakes", "true")
        T["st_pick"] = W("stakes", "Pick")
        T["st_half"] = W("stakes", "half")
        sl = PH["slide"]
        T["sl_one"] = W("slide", "One")
        T["sl_minus"], T["sl_two"] = W("slide", "minus"), W("slide", "two", sl + 1.0)
        T["sl_three"], T["sl_four"] = W("slide", "three"), W("slide", "four")
        T["sl_twice"], T["sl_slide"] = W("slide", "twice"), W("slide", "slide")
        T["sl_add"] = W("slide", "add")
        c1 = W("slide", "One", T["sl_add"])
        c2 = W("slide", "Minus", T["sl_add"])
        c3 = W("slide", "Plus", T["sl_add"])
        c4 = W("slide", "Minus", c3)
        T["sl_cols"] = [c1, c2, c3, c4, c4 + 0.45, c4 + 0.6, c4 + 0.75, c4 + 0.9, c4 + 1.05]
        T["sl_lamp"], T["sl_half"] = W("slide", "lamp"), W("slide", "half")
        T["sl_copies"], T["sl_quarter"] = W("slide", "copies"), W("slide", "quarter")
        T["sl_one_copy"] = W("slide", "copy", T["sl_copies"] + 1.0)
        T["sub_step"], T["sub_all"] = W("subtract", "Step"), W("subtract", "counting")
        T["sub_sum"] = W("subtract", "sum")
        T["sub_under"] = W("subtract", "quarter")
        T["sub_subtract"] = W("subtract", "Subtract")
        z1 = W("subtract", "Zero")
        T["sub_cols"] = [z1, W("subtract", "Four"), W("subtract", "Zero", z1 + 0.5), W("subtract", "Eight"),
                         W("subtract", "Zero", W("subtract", "Eight")), W("subtract", "Twelve")]
        T["sub_cols"] += [T["sub_cols"][-1] + 0.25 * k for k in (1, 2, 3)]
        f2 = W("subtract", "Four", T["sub_cols"][-1] + 0.2)
        T["sub_4812"] = [f2, W("subtract", "eight", f2), W("subtract", "twelve", f2)]
        T["sub_times"] = W("subtract", "That's")
        T["sub_eq1"] = W("subtract", "So")
        T["sub_eq2"] = W("subtract", "Then")
        T["sub_div"] = W("subtract", "Divide")
        T["sub_out"] = W("subtract", "out")
        T["sub_minus"] = W("subtract", "minus", T["sub_out"])
        T["sub_12"] = W("subtract", "twelfth")
        T["su_three"], T["su_steps"] = W("suspect", "Three"), W("suspect", "steps")
        T["su_each"], T["su_fair"] = W("suspect", "each"), W("suspect", "fair")
        T["su_where"], T["su_try"], T["su_nobody"] = W("suspect", "where's"), W("suspect", "Try"), W("suspect", "nobody")
        zo = PH["zero_one"]
        T["zo_ones"] = [W("zero_one", "One"), W("zero_one", "one", zo + 0.4), W("zero_one", "one", zo + 1.0)]
        T["zo_forever"], T["zo_T"] = W("zero_one", "forever"), W("zero_one", "T")
        T["zo_slide"], T["zo_top"] = W("zero_one", "Slide"), W("zero_one", "Top")
        T["zo_bottom"] = W("zero_one", "Bottom")
        T["zo_a1"] = W("zero_one", "one", T["zo_bottom"])
        T["zo_all"] = W("zero_one", "all")
        T["zo_so"], T["zo_take"] = W("zero_one", "So"), W("zero_one", "Take")
        T["zo_away"] = W("zero_one", "away")
        T["zo_zero"] = W("zero_one", "Zero")
        T["br_T"], T["br_inf"] = W("broken", "T"), W("broken", "infinite")
        T["br_exactly"], T["br_step"] = W("broken", "Exactly"), W("broken", "step")
        T["br_inf2"] = W("broken", "infinite", T["br_step"])
        T["br_lists"], T["br_never"] = W("broken", "lists"), W("broken", "never")
        T["br_as"] = W("broken", "As")
        T["tu_but"], T["tu_watch"] = W("turn", "But"), W("turn", "Watch")
        ra = PH["race"]
        T["ra_moves"] = [W("race", "One"), W("race", "minus"), W("race", "plus"), W("race", "minus", ra + 2.0)]
        T["ra_forever"] = W("race", "forever")
        f1 = W("race", "Forward")
        T["ra_fwd"] = [f1, W("race", "Back"), W("race", "Forward", f1 + 0.5)]
        T["ra_racer"] = W("race", "racer")
        T["ra_zig"] = W("race", "zigzags")
        o1 = W("race", "One", T["ra_zig"])
        T["ra_reads"] = [o1, W("race", "Point", o1), W("race", "Point", o1 + 1.0), W("race", "Point", o1 + 2.0)]
        T["ra_swings"], T["ra_here"] = W("race", "swings"), W("race", "here")
        T["ra_693"] = W("race", "Point", T["ra_here"])
        T["sh_second"], T["sh_same"] = W("shuffle", "second"), W("shuffle", "same")
        T["sh_new"], T["sh_one"] = W("shuffle", "new"), W("shuffle", "One")
        T["sh_two"], T["sh_nothing"] = W("shuffle", "two"), W("shuffle", "Nothing")
        T["sh_settles"], T["sh_347"] = W("shuffle", "settles"), W("shuffle", "point")
        T["sh_exactly"] = W("shuffle", "Exactly")
        T["wh_pair"] = W("why_half", "Pair")
        T["wh_f1"] = W("why_half", "Forward")
        T["wh_left1"] = W("why_half", "half", W("why_half", "back"))
        T["wh_left1"] = W("why_half", "a", T["wh_left1"] + 0.3)
        T["wh_f3"] = W("why_half", "Forward", T["wh_f1"] + 1.0)
        T["wh_left2"] = W("why_half", "a", W("why_half", "sixth"))
        T["wh_every"], T["wh_whole"] = W("why_half", "Every"), W("why_half", "whole")
        T["wh_halfof"] = W("why_half", "Half", T["wh_whole"] + 1.5)
        T["ri_and"], T["ri_two"] = W("riemann", "And"), W("riemann", "two")
        T["ri_take"], T["ri_then"] = W("riemann", "Take"), W("riemann", "Then")
        T["ri_again"] = W("riemann", "Then", T["ri_then"] + 0.5)
        T["ri_closes"], T["ri_minus"] = W("riemann", "closes"), W("riemann", "Minus")
        T["ri_pi"], T["ri_bern"] = W("riemann", "pi"), W("riemann", "Bernhard")
        T["ri_fwd"], T["ri_so"] = W("riemann", "forward", W("riemann", "1850s")), W("riemann", "So", W("riemann", "1850s"))
        T["ri_two_inf"], T["ri_order"] = W("riemann", "Two", T["ri_so"] + 0.5), W("riemann", "order")
        T["ri_decides"], T["ri_who"], T["ri_wins"] = W("riemann", "decides"), W("riemann", "who"), W("riemann", "wins")
        T["le_so"], T["le_every"], T["le_earned"] = W("lesson", "So"), W("lesson", "Every"), W("lesson", "earned")
        T["do_so"], T["do_1913"] = W("doubt", "So"), W("doubt", "1913")
        T["do_mailed"], T["do_today"] = W("doubt", "mailed"), W("doubt", "Today")
        T["do_something"], T["do_heres"] = W("doubt", "Something"), W("doubt", "Here's")
        T["rd_but"], T["rd_curve"] = W("road", "But"), W("road", "curve")
        T["rd_watch"], T["rd_gap"] = W("road", "Watch"), W("road", "gap")
        T["rd_never"] = W("road", "It", T["rd_gap"])
        T["rd_one12"] = W("road", "twelfth")
        T["rd_minus"] = W("road", "Minus")
        T["rd_12"] = W("road", "twelfth", T["rd_minus"])
        T["af_the"] = W("any_fog", "The")
        T["af_leftover"] = W("any_fog", "leftover")
        T["af_minus"] = W("any_fog", "Minus")
        T["af_every"] = W("any_fog", "Every")
        T["af_as"] = W("any_fog", "As")
        self.still = [(T["sub_eq1"] - 0.3, PH["suspect"]), (T["rd_but"] - 0.4, PH["any_fog"] + 0.4),
                      (T["af_the"] - 0.4, PH["fingerprint"] + 0.3)]

        # racers: lane 1 = 1 - 1/2 + 1/3 ... (-> ln 2); lane 2 = one forward, two back (-> ln 2 / 2)
        m1 = [(-1) ** (k + 1) / k for k in range(1, 61)]
        r = T["ra_reads"]
        t1, d1 = sched([(1, r[0] - 0.32, r[0] - 0.32, 0.35), (1, r[1] - 0.32, r[1] - 0.32, 0.35),
                        (1, r[2] - 0.32, r[2] - 0.32, 0.35), (1, r[3] - 0.32, r[3] - 0.32, 0.35),
                        (56, T["ra_swings"], T["ra_here"] - 0.1, 0.12)])
        self.lane1 = Lane(m1, t1, d1)
        m2 = []
        for j in range(1, 21):
            m2 += [1 / (2 * j - 1), -1 / (4 * j - 2), -1 / (4 * j)]
        t2, d2 = sched([(1, T["sh_one"] - 0.1, T["sh_one"] - 0.1, 0.35), (2, T["sh_two"] - 0.15, T["sh_two"] + 0.3, 0.3),
                        (57, T["sh_nothing"], T["sh_settles"] - 0.3, 0.1)])
        self.lane2 = Lane(m2, t2, d2)
        # Riemann: the same moves, greedy order, to 2 (readable first runs), then -1 and pi at 3x speed
        g2 = greedy(2.0, 240)
        runs, i = [], 0
        while i < len(g2) and len(runs) < 3:
            j = i
            while j < len(g2) and (g2[j] > 0) == (g2[i] > 0):
                j += 1
            runs.append(j - i)
            i = j
        rest = len(g2) - sum(runs)
        t3, d3 = sched([(runs[0], T["ri_take"] + 0.1, T["ri_then"] - 0.5, 0.3), (runs[1], T["ri_then"] + 0.2, T["ri_then"] + 1.2, 0.5),
                        (runs[2], T["ri_again"] + 0.2, T["ri_again"] + 1.6, 0.15), (rest, T["ri_again"] + 1.8, T["ri_closes"] + 0.8, 0.06)])
        self.lane3 = Lane(g2, t3, d3)
        gm = greedy(-1.0, 300)
        t4, d4 = sched([(300, T["ri_minus"] + 0.3, T["ri_minus"] + 3.4, 0.25)])
        self.lane4 = Lane(gm, t4, d4)
        gp = greedy(math.pi, 360)
        t5, d5 = sched([(360, T["ri_pi"] + 0.1, T["ri_pi"] + 3.6, 0.2)])
        self.lane5 = Lane(gp, t5, d5)

    def camera_plan(self):
        T = self.T
        io = rate_functions.ease_in_out_sine
        self.shot(0, (0, 0), 1.0, 0.01)
        self.shot(T["su_where"], (0, 0.45), 1.32, 2.6, io)           # creep toward the middle (sliding) step
        self.shot(T["su_try"] + 0.2, (0, 0), 1.0, 1.2)
        self.shot(T["do_something"], (0, 0.3), 1.25, 1.9, io)        # into the plates' gap
        self.shot(T["do_heres"] - 0.2, (0, 0), 1.45, 0.01)           # cut (plates gone): low over the road ...
        self.shot(T["do_heres"] - 0.15, (0, 0), 1.0, 2.6, io)        # ... and rise off it

    # ============================================================ static backdrop + photo
    def backdrop(self):
        """Under the 3D stretches: a faint top-down tile road (the 3D road's top view)."""
        g = VGroup()
        for k in range(14):
            x = -6.9 + k * 1.12
            r = RoundedRectangle(corner_radius=0.14, width=0.95, height=1.45).move_to([x, 0.3, 0])
            g.add(r.set_fill("#161616", 0.9).set_stroke("#3A3A3A", 1.4, 1.0))
            n = txt(str(k + 1), 0.36, "#F3EBDD", 0.35).move_to([x, 0.3, 0])
            g.add(n)
        g.add(Line([-7.3, 1.15, 0], [7.3, 1.15, 0]).set_stroke("#2E2E2E", 2), Line([-7.3, -0.55, 0], [7.3, -0.55, 0]).set_stroke("#2E2E2E", 2))
        T = self.T
        wins = [(0, PH["stakes"] + 0.1), (PH["lamp"] - 0.2, PH["slide"] - 0.45), (T["do_mailed"] + 0.3, T["do_today"] - 0.2),
                (T["do_heres"] - 0.3, PH["road"] + 0.5), (PH["road"], T["rd_but"] - 0.3), (PH["any_fog"], T["af_the"] - 0.3),
                (PH["fingerprint"] + 0.2, END + 1)]
        fam = [m for m in g.family_members_with_points()]
        base = [(m.get_fill_opacity(), m.get_stroke_opacity()) for m in fam]
        last = [None]

        def upd(m):
            t = self.t()
            # full strength on the bridge into the 3D road (it is the picture there), faint elsewhere
            bw = win_(t, T["do_heres"] - 0.3, PH["road"] + 0.5, 0.4)
            a = round(max(win_(t, a0, b0, 0.4) for a0, b0 in wins) * (0.55 + 0.45 * bw), 3)
            if a != last[0]:
                last[0] = a
                for sm, (f, s) in zip(fam, base):
                    sm.set_fill(opacity=f * a, family=False)
                    sm.set_stroke(opacity=s * a, family=False)

        g.add_updater(upd)
        upd(g)
        g.set_z_index(-5)
        self.add(g)

    def photo(self):
        """Srinivasa Ramanujan (public domain, credits.json), graded to the palette: greyscale, a little contrast, soft
        edges into the background; a slow push."""
        src = REAL / "ramanujan_opc.jpg"
        if not src.exists():
            return
        hi = config.pixel_height >= 1000
        im = ImageOps.grayscale(Image.open(src))
        im = ImageEnhance.Contrast(ImageOps.autocontrast(im, cutoff=1)).enhance(1.12)
        H = 1300 if hi else 600
        im = im.resize((round(im.width * H / im.height), H), Image.LANCZOS)
        a = np.array(im, float)
        h, w = a.shape
        yy, xx = np.mgrid[0:h, 0:w]
        r = np.sqrt(((xx - w / 2) / (0.5 * w)) ** 2 + ((yy - h * 0.46) / (0.56 * h)) ** 2)
        alpha = np.clip((1.0 - r) / 0.32, 0, 1) ** 1.4 * 255
        rgba = np.dstack([a * 0.93, a * 0.93, a * 0.93, alpha]).astype(np.uint8)
        m = ImageMobject(rgba)
        m.set_z_index(1)
        T = self.T
        t0, t1 = T["do_1913"] - 0.25, T["do_mailed"] + 0.6
        H0 = 6.9
        last = [None]

        def upd(mm):
            t = self.t()
            o = round(win_(t, t0, t1, 0.5), 3)
            if o <= 0.003:
                mm.set_height(0.01).move_to([60, 60, 0])
                return
            k = ease((t - t0) / (t1 - t0 + 0.5))
            mm.set_height(H0 * (1 + 0.07 * k)).move_to([0.0, 0.45 + 0.08 * k, 0])
            if o != last[0]:
                mm.set_opacity(o)
                last[0] = o

        m.add_updater(upd)
        upd(m)
        self.add(m)

    # ============================================================ stakes
    def L_stakes(self, t):
        T = self.T
        g = VGroup()
        a0, a1 = PH["stakes"] - 0.3, T["st_so"] + 0.4
        o = win_(t, a0, a1, 0.3)
        if o > 0.004:
            # the 3D road's last frame: the road's edge as a number line, 0 marked, the red -1/12 chip just left of 0
            y = -0.7
            g.add(Line([-6.8, y, 0], [6.8, y, 0]).set_stroke(INK, 3, o))
            g.add(Line([0, y - 0.16, 0], [0, y + 0.16, 0]).set_stroke(INK, 3, o))
            z = txt("0", 0.34, INK, o)
            g.add(z.shift([-z.get_center()[0], y - 0.65, 0]))
            g.add(Circle(radius=0.09).move_to([-0.42, y, 0]).set_fill(RED, o).set_stroke(width=0))
            m = txt("−1/12", 0.34, RED, o)
            g.add(m.shift([-0.42 - m.get_center()[0], y + 0.4, 0]))
            for k in range(3):
                a = ramp(t, T["st_three"] + 0.12 * k, 0.3) * o
                g.add(tile(str(k + 1), -1.4 + 1.4 * k, 1.75, "tag", a, 0.95))
        # TRUE / FALSE card: 'Pick one' both pulse; 'half right' each word half lit; then chips in the corners
        o2 = ramp(t, T["st_true"] - 0.2, 0.4) * (1 - ramp(t, PH["lamp"] + 0.1, 0.3))
        if o2 > 0.004:
            g.add(Rectangle(width=16, height=9).set_fill("#050505", 0.45 * o2).set_stroke(width=0))
            fill = 0.5 * ramp(t, T["st_half"], 0.5)
            mv = ease((t - T["st_half"] - 0.6) / 0.5)
            pulse = 1 + 0.06 * bump(t, T["st_pick"], 0.5)
            for s, side, cx in (("TRUE", "left", -3.0), ("FALSE", "right", 3.0)):
                h = lerp(0.72, 0.3, mv) * pulse
                wd = _run(s)[1] * h
                x_chip = -6.59 + wd / 2 if side == "left" else 6.59 - wd / 2
                x, y = lerp(cx, x_chip, mv), lerp(0.25, 3.36, mv)
                g.add(self.halfword(s, x, y, h, fill, side, o2))
            rl = Line([0, -0.25, 0], [0, 1.25, 0]).set_stroke(RED, 3, o2 * (1 - mv))
            g.add(rl)
        return g

    def halfword(self, s, x, y, h, frac, side, o) -> VMobject:
        """A word lit only over `frac` of its width, from its own side (the rest a ghost)."""
        m = txt(s, h, INK, o)
        m.shift([x - m.get_center()[0], y - h / 2, 0])
        n = 48
        cols, ops = [], []
        for i in range(n):
            p = (i + 0.5) / n
            lit = p <= frac if side == "left" else p >= 1 - frac
            cols.append(INK)
            ops.append(o if lit else 0.22 * o)
        m.set_fill(color=cols, opacity=ops)
        m.set_sheen_direction(RIGHT)
        return m

    def chips(self, o, tf, ff) -> VGroup:
        g = VGroup()
        if o <= 0.004:
            return g
        for s, side, f in (("TRUE", "left", tf), ("FALSE", "right", ff)):
            h = 0.3
            wd = _run(s)[1] * h
            x = -6.59 + wd / 2 if side == "left" else 6.59 - wd / 2
            g.add(self.halfword(s, x, 3.36, h, f, side, o))
        return g

    def L_chips(self, t):
        T = self.T
        o = win_(t, T["br_as"] + 0.1, PH["turn"] + 0.2, 0.35)
        if o <= 0.004:
            return VGroup()
        ff = 0.5 + 0.5 * gate(t, T["br_as"] + 0.4, T["br_as"] + 0.8, PH["turn"] - 0.6, PH["turn"] - 0.2)
        return self.screen(self.chips(o, 0.5, ff))

    # ============================================================ lamp row (match cut from the 3D lamp)
    def L_lamprow(self, t):
        """Hard cut from the 3D lamp's last frame (top-down): the row starts exactly where the 3D tiles were (dark slabs,
        warm numerals, 1.96 x 1.32 at x = -3.33 + 1.655 k), fully visible on the cut, then eases into the 2D row (white
        positive tiles) while the warm pool fades and two more tiles join."""
        T = self.T
        cut = PH["slide"]
        if not (cut - 0.1 < t < T["sl_one"] + 0.1):
            return VGroup()
        o = 1 - ramp(t, T["sl_one"] - 0.3, 0.3)
        m = ramp(t, cut + 0.15, 0.8)
        kf = ramp(t, cut + 0.7, 0.3)                 # dark slab -> white tile, once in place
        g = VGroup()
        pool = 1 - ramp(t, cut + 0.05, 0.6)
        if pool > 0.004:
            for k in range(6, 0, -1):
                g.add(Circle(radius=0.6 + 0.55 * k).move_to([0, -0.2, 0]).set_fill("#FFD9A0", 0.035 * pool * o).set_stroke(width=0))
        labs = ["1", "−1", "1", "−1", "1", "−1"]
        for k, s_ in enumerate(labs):
            x3, x2 = -3.33 + 1.655 * k, -3.9 + 1.12 * k
            x, y = lerp(x3, x2, m), lerp(0.05, YB, m)
            w, h = lerp(1.6, TS, m), lerp(1.32, TS, m)
            a = o if k < 4 else o * ramp(t, cut + 0.75, 0.35)
            kd = kind_of(s_)
            if kd == "pos":
                g.add(tile(s_, x, y, "zero", a * (1 - kf), w, h=h))
                g.add(tile(s_, x, y, "pos", a * kf, w, h=h))
            else:
                g.add(tile(s_, x, y, kd, a, w, h=h))
        xh = lerp(-3.33 + 1.655 * 4, -3.9 + 1.12 * 6 + 0.35, m)
        wh, hh = lerp(1.6, TS, m), lerp(1.32, TS, m)
        g.add(tile("1/2", xh, lerp(0.05, YB, m), "zero", o * (1 - kf), wh, h=hh))
        g.add(tile("1/2", xh, lerp(0.05, YB, m), "pos", o * kf, wh, glow=0.6 * kf, h=hh))
        g.add(lamp_icon(-3.9 + 1.12 * 6 + 0.35, YB + 1.35, 1.0, 0.5, o * ramp(t, cut + 0.7, 0.4)))
        return g

    # ============================================================ slide + subtract rows
    def L_rows(self, t):
        T = self.T
        g = VGroup()
        if not (PH["slide"] - 0.1 < t < PH["suspect"] + 0.2):
            return g
        N = 9
        alt = [("−" if k % 2 else "") + str(k + 1) for k in range(N)]          # 1, -2, 3, -4 ...
        nat = [str(k + 1) for k in range(N)]
        sub = T["sub_step"]
        eqdim = 1 - 0.75 * ramp(t, T["sub_eq1"] - 0.2, 0.5)
        # --- row A (1 - 2 + 3 ...): top in slide; slides down to become the quarter row in subtract
        tin = [T["sl_one"], T["sl_two"] - 0.15, T["sl_three"], T["sl_four"]] + [T["sl_four"] + 0.3 + 0.08 * k for k in range(N - 4)]
        yA = lerp(YA, YB, ramp(t, sub + 0.1, 0.8))
        oA = (1 - ramp(t, PH["suspect"] - 0.4, 0.4)) * eqdim
        hl = bump(t, T["sub_under"], 0.7)
        g.add(row(alt, yA, t, tin, oA, glows=[hl] * N))
        tagq = ramp(t, T["sl_quarter"], 0.4) * oA
        g.add(tile("1/4", XT, yA, "tag", tagq))
        # --- row B (the copy): drops on 'twice', slides one place on 'slide'; out on 'one copy'
        oB = ramp(t, T["sl_twice"] - 0.1, 0.4) * (1 - ramp(t, T["sl_one_copy"], 0.5))
        if oB > 0.004:
            dy = 0.6 * (1 - ramp(t, T["sl_twice"] - 0.1, 0.5))
            dx = PITCH * ramp(t, T["sl_slide"], 0.65)
            g.add(row(alt, YB + dy, t, None, oB, dx=dx))
        # --- column sums (slide): 1, -1, 1, -1 ... land on the result row
        oR = (1 - ramp(t, T["sl_copies"] - 0.2, 0.5) * 0.7) * (1 - ramp(t, T["sl_one_copy"], 0.5))
        if t > T["sl_cols"][0] - 0.4 and oR > 0.004:
            res = ["1"] + [("−1" if k % 2 else "1") for k in range(1, N)]
            for k in range(N):
                tc = T["sl_cols"][k] - 0.25
                a = ramp(t, tc, 0.35)
                if t < tc - 0.05:
                    continue
                if a < 1:   # the two column tiles drop and merge
                    for yy in ((YA,) if k == 0 else (YA, YB)):
                        y = lerp(yy, YC, a)
                        g.add(tile(alt[k] if yy == YA or k == 0 else alt[k - 1], colx(k), y, "zero", 0.7 * (1 - a) * edge_fade(k)))
                g.add(tile(res[k], colx(k), YC + 0.2 * (1 - a), kind_of(res[k]), a * oR * edge_fade(k)))
            # the lamp again: half
            ol = ramp(t, T["sl_lamp"] - 0.1, 0.4) * oR
            g.add(lamp_icon(4.55, YC + 0.05, 0.85, 0.5 + 0.08 * math.sin(6 * t), ol))
            g.add(tile("1/2", XT + 0.1, YC, "pos", ramp(t, T["sl_half"] - 0.1, 0.35) * oR, glow=0.5))
        # 'two copies make a half': a brace over rows A and B, tag 1/2
        ob = gate(t, T["sl_copies"] - 0.2, T["sl_copies"] + 0.2, T["sl_one_copy"] - 0.1, T["sl_one_copy"] + 0.3)
        if ob > 0.004:
            x = 4.45
            br = VGroup(Line([x, YA + 0.45, 0], [x + 0.18, YA + 0.45, 0]), Line([x + 0.18, YA + 0.45, 0], [x + 0.18, YB - 0.45, 0]),
                        Line([x + 0.18, YB - 0.45, 0], [x, YB - 0.45, 0]), Line([x + 0.18, (YA + YB) / 2, 0], [x + 0.4, (YA + YB) / 2, 0]))
            g.add(br.set_stroke(INK, 3, ob))
            g.add(tile("1/2", XT + 0.1, (YA + YB) / 2, "pos", ob, glow=0.4))
        if t < sub - 0.2:
            return g
        # --- subtract: S row on top
        tinS = [T["sub_all"] + 0.07 * k for k in range(N)]
        oS = (1 - ramp(t, PH["suspect"] - 0.4, 0.4)) * eqdim
        g.add(row(nat, YA, t, tinS, oS))
        g.add(tile("S", XT, YA, "tag", ramp(t, T["sub_sum"], 0.35) * oS))
        # minus sign between the rows
        om = ramp(t, T["sub_subtract"], 0.4) * oS
        if om > 0.004:
            g.add(Line([-6.75, (YA + YB) / 2, 0], [-6.35, (YA + YB) / 2, 0]).set_stroke(INK, 5, om))
        # results 0, 4, 0, 8, 0, 12 ...; zeros dim; 'four times the sum' regroups 4, 8, 12 -> 4 x (1, 2, 3)
        diff = [(k + 1) - (k + 1) * (-1) ** k for k in range(N)]
        tg = T["sub_times"]
        reg = ramp(t, tg, 0.8)
        for k in range(N):
            tc = T["sub_cols"][k] - 0.2
            if t < tc:
                continue
            a = ramp(t, tc, 0.35)
            v = diff[k]
            if v == 0:
                o0 = a * (1 - 0.75 * ramp(t, tc + 0.6, 0.6)) * (1 - reg) * oS
                g.add(tile("0", colx(k), YC + 0.2 * (1 - a), "zero", o0 * edge_fade(k)))
                continue
            j = (k + 1) // 2                     # 4 -> 1, 8 -> 2, 12 -> 3 ...
            x = lerp(colx(k), colx(j), reg)
            gl = max(bump(t, T["sub_4812"][j - 1], 0.6) if j <= 3 else 0.0, 0.0)
            lab = str(v) if reg < 0.5 else str(j)
            g.add(tile(lab, x, YC + 0.2 * (1 - a), "pos", a * oS * edge_fade((x - X0) / PITCH), glow=gl, lift=0.25 * bump(t, tg, 0.8)))
        o4 = reg * oS
        if o4 > 0.004:
            m = expr("4 ×", 0.4, INK, o4)
            g.add(m.shift([colx(0) - m.get_center()[0], YC - 0.2, 0]))
            g.add(tile("S", XT, YC, "tag", o4))
        return g

    # ============================================================ proof equations + the red card
    def L_eqs(self, t):
        T = self.T
        g = VGroup()
        lines = [("S − {1/4} = 4S", T["sub_eq1"] - 0.1, T["sub_eq2"] - 0.25), ("−{1/4} = 3S", T["sub_eq2"] - 0.1, T["sub_div"] - 0.25),
                 ("S = −{1/4} ÷ 3", T["sub_div"] - 0.1, T["sub_minus"] - 0.3)]
        for s, a, b in lines:
            o = win_(t, a + 0.3, b, 0.3)
            if o > 0.004:
                m = expr(s, 0.62, INK, o)
                g.add(m.shift([-m.get_center()[0], 0.05 - 0.31 + 0.1 * (1 - ramp(t, a, 0.4)), 0]))
        return g

    # ============================================================ cards (screen space)
    def card(self, lines, o, rule=INK, dim=0.84, y=0.4, pop=1.0, lo=1.0) -> VGroup:
        g = VGroup()
        if o <= 0.004:
            return g
        g.add(Rectangle(width=16, height=9.5).set_fill("#050505", dim * o).set_stroke(width=0))
        body, yy = VGroup(), y
        for s, h, col in lines:
            m = expr(s, h * pop, col, o * lo)
            m.shift([-m.get_center()[0], yy - m.get_center()[1], 0])
            if col == RED and o * lo > 0.02:
                body.add(glow(m, RED, 0.18, 0.28 * o * lo))
            body.add(m)
            yy -= h * 1.9
        g.add(body)
        g.add(Rectangle(width=3.1 * max(o, 0.02), height=0.028).set_fill(rule, o).set_stroke(width=0)
              .move_to([0, body.get_bottom()[1] - 0.42, 0]))
        return self.screen(g)

    def L_cards(self, t):
        T = self.T
        g = VGroup()
        # proof result: -1/12 (red), lands on 'twelfth'
        o = ramp(t, T["sub_minus"] - 0.2, 0.4) * (1 - ramp(t, PH["suspect"] + 0.1, 0.35))
        if o > 0.004:
            k = ramp(t, T["sub_12"] - 0.35, 0.35)
            g.add(self.card([("−1/12", 0.95, RED)], o, RED, pop=0.9 + 0.1 * k + 0.05 * bump(t, T["sub_12"], 0.5), lo=k))
        # 0 = 1 (white), a crack through '='
        o = ramp(t, T["zo_zero"] - 0.15, 0.2) * (1 - ramp(t, PH["broken"] + 0.15, 0.35))
        if o > 0.004:
            c = self.card([("0 = 1", 0.95, INK)], o, INK)
            g.add(c)
            k = ramp(t, T["zo_zero"], 0.25)
            if k > 0:
                pts = [[0.1, 0.55], [-0.05, 0.42], [0.12, 0.3], [-0.08, 0.16], [0.06, 0.05], [-0.04, -0.12]]
                n = max(2, int(round(k * len(pts))))
                P = [[x * 1.4, y * 1.5 + 0.4 - 0.25, 0] for x, y in pts[:n]]
                cr = VMobject().set_points_as_corners(P)
                g.add(self.screen(VGroup(cr.copy().set_stroke("#050505", 9, o), cr.set_stroke(INK, 2.2, o))))
        # AS A SUM: infinity
        o = win_(t, T["br_as"] - 0.1, PH["turn"] + 0.1, 0.3)
        if o > 0.004:
            g.add(self.card([("AS A SUM:  ∞", 0.78, INK)], o, INK))
        # So is -1/12 a mistake?
        o = win_(t, T["do_so"] + 0.05, T["do_1913"] - 0.4, 0.25)
        if o > 0.004:
            g.add(self.card([("−1/12  ?", 0.8, RED)], o, RED, dim=0.2))
        # the road: -1/12
        o = ramp(t, T["rd_minus"] - 0.38, 0.35) * (1 - ramp(t, PH["any_fog"] + 0.3, 0.3))
        if o > 0.004:
            g.add(self.card([("−1/12", 1.05, RED)], o, RED, pop=1 + 0.06 * bump(t, T["rd_12"], 0.5)))
        return g

    # ============================================================ suspect: three thumbnails
    def thumb(self, i, x, y, o, lit) -> VGroup:
        g = VGroup()
        w, h = 3.7, 2.5
        fr = RoundedRectangle(corner_radius=0.16, width=w, height=h).move_to([x, y, 0])
        if lit > 0:
            g.add(fr.copy().scale(1.04).set_fill(INK, 0.07 * lit * o).set_stroke(INK, 12, 0.08 * lit * o))
        g.add(fr.set_fill("#0E0E0E", 0.95 * o).set_stroke(interpolate_color(ManimColor(DIM), ManimColor(INK), lit), 2.5, o))
        s = 0.44
        if i == 0:
            for k, lab in enumerate(["1", "−1", "1", "−1"]):
                g.add(tile(lab, x - 1.35 + 0.52 * k, y - 0.45, kind_of(lab), o, s))
            g.add(tile("1/2", x + 1.25, y - 0.45, "pos", o, s))
            g.add(lamp_icon(x + 1.25, y + 0.55, 0.55, 0.5, o))
        elif i == 1:
            for k in range(5):
                a = ("−" if k % 2 else "") + str(k + 1)
                g.add(tile(a, x - 1.45 + 0.52 * k, y + 0.45, kind_of(a), o, s))
                g.add(tile(a, x - 0.93 + 0.52 * k, y - 0.15, kind_of(a), o, s))
            g.add(tile("1/4", x + 1.35, y - 0.75, "tag", o, s))
        else:
            m = txt("−1/12", 0.42, RED, o)
            g.add(m.shift([x - m.get_center()[0], y - 0.21, 0]))
            g.add(Rectangle(width=1.4, height=0.02).set_fill(RED, o).set_stroke(width=0).move_to([x, y - 0.55, 0]))
        return g

    def L_suspect(self, t):
        T = self.T
        g = VGroup()
        if not (PH["suspect"] - 0.1 < t < T["su_nobody"] + 1.0):
            return g
        ins = [T["su_three"], T["su_steps"], T["su_steps"] + 0.3]
        lits = [T["su_each"], T["su_each"] + 0.25, T["su_fair"] + 0.1]
        out = T["su_try"] + 0.6
        for i in range(3):
            a = ramp(t, ins[i] - 0.1, 0.4) * (1 - ramp(t, out + 0.12 * i, 0.5))
            if a <= 0.004:
                continue
            dy = 0.4 * (1 - ramp(t, ins[i] - 0.1, 0.4)) + 3.0 * ease((t - out - 0.12 * i) / 0.6)
            lit = bump(t, lits[i], 0.9) + (0.35 if i == 1 and t > T["su_where"] else 0.0)
            g.add(self.thumb(i, -4.4 + 4.4 * i, 0.45 + dy, a, min(1.0, lit)))
        return g

    # ============================================================ zero_one: 1 + 1 + 1 ... = T
    def L_zero(self, t):
        T = self.T
        g = VGroup()
        if not (T["su_nobody"] - 0.2 < t < PH["broken"] + 0.6):
            return g
        N = 9
        ones = ["1"] * N
        tin = [T["su_nobody"] + 0.06 * k for k in range(N)]
        tl = T["zo_ones"] + [T["zo_forever"] + 0.1 * k for k in range(N - 3)]
        glows = [bump(t, tl[k], 0.6) for k in range(N)]
        dim = 1 - 0.0 * ramp(t, T["zo_zero"] - 0.2, 0.3)
        g.add(row(ones, YA, t, tin, dim, glows=glows))
        g.add(tile("T", XT, YA, "tag", ramp(t, T["zo_T"], 0.35), glow=bump(t, T["zo_top"] + 0.3, 0.7)))
        oB = ramp(t, T["zo_slide"] - 0.1, 0.4) * (1 - ramp(t, PH["broken"] + 0.3, 0.4))
        if oB > 0.004:
            dy = 0.6 * (1 - ramp(t, T["zo_slide"] - 0.1, 0.5))
            dx = PITCH * ramp(t, T["zo_slide"] + 0.75, 0.65)
            g.add(row(ones, YB + dy, t, None, oB, dx=dx))
            a1 = ramp(t, T["zo_a1"] - 0.1, 0.35) * oB
            g.add(tile("1", colx(0), YB + 0.3 * (1 - a1), "pos", a1, glow=bump(t, T["zo_a1"], 0.8)))
            ob = ramp(t, T["zo_all"] - 0.05, 0.35) * oB
            if ob > 0.004:
                g.add(bracket_h(colx(1) - 0.45, 4.2, YB - 0.62, ob, INK, down=False))
                g.add(tile("T", XT, YB, "tag", ob))
        # T = 1 + T; on 'Take T away' both T's fade
        oe = ramp(t, T["zo_so"], 0.4) * (1 - ramp(t, T["zo_zero"] - 0.2, 0.25))
        if oe > 0.004:
            gone = ramp(t, T["zo_away"], 0.6)
            h = 0.55
            parts = [("T", 1 - 0.85 * gone), ("=", 1), ("1", 1), ("+", 1), ("T", 1 - 0.85 * gone)]
            xs = [-1.6, -0.8, 0.0, 0.8, 1.6]
            for (s, k), x in zip(parts, xs):
                m = txt(s, h, INK, oe * k)
                g.add(m.shift([x - m.get_center()[0], YC - 0.28, 0]))
        return g

    # ============================================================ broken: infinite rows; finite list; counter
    def stream(self, labels_fn, y, t, t0, o, speed=2.2) -> VGroup:
        """Travel along an endless row: tiles run left, ever bigger ones arrive from the right."""
        g = VGroup()
        off = 0.0 if t < t0 else speed * (t - t0) ** 1.4
        base, frac = int(off // PITCH), off % PITCH
        for j in range(0, 11):
            x = X0 + j * PITCH - frac
            a = min(1.0, (x - X0 + 0.7) / 0.7) * edge_fade((x - X0) / PITCH)
            if a > 0.004:
                lab = labels_fn(j + base)
                g.add(tile(lab, x, y, kind_of(lab), o * a))
        return g

    def L_broken(self, t):
        T = self.T
        g = VGroup()
        if not (PH["broken"] < t < PH["turn"] + 0.6):
            return g
        # the row of ones streams off; T -> infinity
        o1 = ramp(t, PH["broken"] + 0.2, 0.4) * (1 - ramp(t, T["br_step"] - 0.2, 0.4))
        if o1 > 0.004:
            g.add(self.stream(lambda j: "1", YA, t, T["br_T"], o1))
            k = ramp(t, T["br_inf"], 0.4)
            g.add(tile("T", XT, YA, "tag", o1 * (1 - k)))
            inf = txt("∞", 0.62 * (1 + 0.12 * bump(t, T["br_exactly"], 0.6)), INK, o1 * k)
            g.add(inf.move_to([XT, YA, 0]))
        # back to the subtraction rows: S streams to infinity the same way
        o2 = ramp(t, T["br_step"], 0.5) * (1 - ramp(t, T["br_as"] - 0.2, 0.3) * 0.0)
        o2 *= 1 - ramp(t, PH["turn"] + 0.1, 0.4)
        if o2 > 0.004:
            g.add(self.stream(lambda j: str(j + 1), YA, t, T["br_inf2"] - 0.3, o2))
            g.add(row([("−" if k % 2 else "") + str(k + 1) for k in range(9)], YB, t, None, 0.45 * o2))
            k = ramp(t, T["br_inf2"], 0.4)
            g.add(tile("S", XT, YA, "tag", o2 * (1 - k)))
            g.add(txt("∞", 0.62, INK, o2 * k).move_to([XT, YA, 0]))
            g.add(tile("1/4", XT, YB, "tag", 0.45 * o2))
        # lists that end: 3 + 5 = 8, calm
        o3 = win_(t, T["br_lists"] - 0.2, T["br_never"] + 2.8, 0.4)
        if o3 > 0.004:
            for s, x in (("3", -1.7), ("5", 0.0), ("8", 1.7)):
                g.add(tile(s, x, YC, "pos", o3))
            for s, x in (("+", -0.85), ("=", 0.85)):
                m = txt(s, 0.42, INK, o3)
                g.add(m.shift([x - m.get_center()[0], YC - 0.21, 0]))
        # never settles: the running total climbs again
        o4 = win_(t, T["br_never"], T["br_as"] - 0.3, 0.3)
        if o4 > 0.004:
            n = 1 + int(2.2 * (math.exp(0.9 * max(0.0, t - T["br_never"])) - 1))
            m = txt(f"{n * (n + 1) // 2:,}", 0.5, INK, o4)
            g.add(m.shift([-m.get_center()[0], 2.65, 0]))
        return g

    # ============================================================ turn: tiles travel in, re-engrave as fractions
    def L_turn(self, t):
        T = self.T
        g = VGroup()
        if not (PH["turn"] < t < T["ra_forever"] + 0.6):
            return g
        N = 9
        reng = ramp(t, T["tu_but"] + 1.6, 0.6)
        up = ramp(t, PH["race"] - 0.1, 0.5)
        s = lerp(TS, 0.78, up)
        y = lerp(YA, 3.05, up)
        o = ramp(t, PH["turn"] + 0.3, 0.3) * (1 - ramp(t, T["ra_forever"] + 0.35, 0.1))
        for k in range(N):
            tk = PH["turn"] + 0.3 + 0.12 * k
            a = ramp(t, tk, 0.6)
            x0 = lerp(colx(k), -5.6 + 0.92 * k, up)
            x = x0 + 9 * (1 - a)
            if reng < 0.5:
                lab, kd = str(k + 1), "pos"
            else:
                sign = ("−" if k % 2 else "+") if t >= self.T["ra_moves"][min(k, 3)] - 0.1 and (k < 4 or t > T["ra_forever"]) else ""
                lab = sign + ("1" if k == 0 else f"1/{k + 1}")
                kd = "neg" if sign == "−" else "pos"
            fl = abs(math.sin(PI * reng)) if 0 < reng < 1 else 0
            g.add(tile(lab, x, y, kd, o * a * edge_fade(k) * (1 - 0.6 * fl), s))
        return g

    # ============================================================ race / shuffle / why_half (racer lanes)
    def L_race(self, t):
        T = self.T
        g = VGroup()
        if not (T["tu_watch"] - 0.1 < t < T["ri_and"] + 0.8):
            return g
        xm = lambda v: -5.5 + 10 * v
        two = ramp(t, T["sh_second"], 0.8)
        oall = 1 - ramp(t, T["ri_and"] + 0.1, 0.6)
        y1 = lerp(0.0, 1.55, two)
        k1 = lerp(0.22, 0.09, two)
        ticks = [(0, "0"), (0.5, "0.5"), (1, "1")]
        g.add(lane_line(xm, y1, -0.05, 1.12, ticks, oall, labels=two < 0.5, draw=ramp(t, T["tu_watch"], 0.6)))
        # move tiles (race): rendered by L_turn until the race starts; from here this row
        N = 8
        sz = lerp(0.78, 0.66, two)
        lab1 = [("+" if k % 2 == 0 else "−") + ("1" if k == 0 else f"1/{k + 1}") for k in range(N)]
        o_r1 = ramp(t, T["ra_forever"] + 0.3, 0.1) * oall
        for k in range(N):
            x = -5.6 + lerp(0.92, 0.8, two) * k
            gl = bump(t, T["ra_fwd"][k], 0.9) if k < 3 else 0.0
            if k == 3:
                gl = bump(t, T["ra_zig"] - 0.4, 0.9)
            g.add(tile(lab1[k], x, 3.05, kind_of(lab1[k]), o_r1 * edge_fade(k * 1.1), sz, glow=gl))
        # 'Forward one / Back a half / Forward a third': an arrow under each move, length = the move
        oa = win_(t, T["ra_fwd"][0], T["sh_second"] - 0.3, 0.3) * oall
        if oa > 0.004:
            for k in range(4):
                tk = T["ra_fwd"][k] if k < 3 else T["ra_zig"] - 0.4
                a = ramp(t, tk, 0.3) * oa
                if a <= 0.004:
                    continue
                x = -5.6 + 0.92 * k
                L = 0.85 / (k + 1)
                d = 1 if k % 2 == 0 else -1
                ar = Arrow([x - d * L / 2, 2.38, 0], [x + d * L / 2, 2.38, 0], buff=0, stroke_width=4, tip_length=0.14,
                           max_tip_length_to_length_ratio=0.5)
                g.add(ar.set_color(INK if d > 0 else DIM).set_opacity(a))
        # lane 1
        ol = ramp(t, T["ra_racer"] - 0.3, 0.4) * oall
        g.add(self.lane1.draw(t, y1, xm, k1, ol))
        # readout under the puck: 1, 0.5, 0.83, 0.58; then the flag at 0.693
        ro = win_(t, T["ra_reads"][0], T["ra_swings"] - 0.2, 0.25) * oall
        if ro > 0.004:
            v = self.lane1.value(t)
            m = txt(f"{v:.2f}".rstrip("0").rstrip(".") if abs(v - round(v)) > 1e-6 else str(int(round(v))), 0.36, INK, ro)
            g.add(m.shift([xm(v) - m.get_center()[0], y1 - 1.62, 0]))
        of = ramp(t, T["ra_here"] + 0.2, 0.3) * oall
        if of > 0.004:
            lab = "0.693" if t > T["ra_693"] - 0.1 else None
            g.add(flag(xm(math.log(2)), y1, of, ramp(t, T["ra_here"] + 0.2, 0.45), lab, 0.36 if two < 0.5 else 0.3,
                       "down" if two < 0.5 else "down"))
        if two <= 0.004:
            return g
        # --- shuffle: lane 2, the same tiles reordered (one forward, two back)
        y2 = -1.45
        o2 = two * oall
        g.add(lane_line(xm, y2, -0.05, 1.12, [(0, "0")], o2, labels=False))
        order = [0, 1, 3, 2, 5, 7, 4, 9]                # indices into 1, -1/2, 1/3, -1/4, 1/5, -1/6, 1/7, -1/8, 1/9, -1/10
        lab = lambda i: ("+" if i % 2 == 0 else "−") + ("1" if i == 0 else f"1/{i + 1}")
        drop = ramp(t, T["sh_same"] - 0.1, 0.6)
        swap = ramp(t, T["sh_new"] - 0.1, 1.0)
        orow = drop * (1 - ramp(t, T["wh_halfof"] - 0.5, 0.4)) * oall
        merge1 = ramp(t, T["wh_left1"] - 0.2, 0.5)
        merge2 = ramp(t, T["wh_left2"] - 0.2, 0.5)
        merge3 = ramp(t, T["wh_every"] + 0.3, 0.5)
        xr = lambda j: -5.6 + 0.8 * j
        if orow > 0.004:
            for j in range(N):
                i = order[j]
                src = order.index(i) if False else (i if i < N else N + 1)
                xa = xr(src) if src < N else xr(N + 0.5)
                x = lerp(xa, xr(j), swap)
                lift = 0.55 * math.sin(PI * swap) if xa != xr(j) else 0.0
                yy = lerp(3.05, Y2R, drop)
                a = orow * (1 if src < N else swap) * edge_fade(j * 1.1)
                # why_half: pairs (+1, -1/2) -> +1/2, (+1/3, -1/6) -> +1/6, (+1/5, -1/10) -> +1/10
                pair = {0: (merge1, "+1/2", 0.5), 1: (merge1, None, -0.5), 3: (merge2, "+1/6", 0.5), 4: (merge2, None, -0.5),
                        6: (merge3, "+1/10", 0.5), 7: (merge3, None, -0.5)}
                if j in pair:
                    mk, nl, sh = pair[j]
                    x += -sh * 0.8 * mk if nl is None else 0.4 * mk
                    if nl is None:
                        a *= 1 - mk
                    elif mk > 0.5:
                        g.add(tile(nl, x, yy, "pos", a, sz, glow=bump(t, T["wh_every"] + 0.2, 1.2) + 0.3))
                        continue
                g.add(tile(lab(i), x, yy + lift, kind_of(lab(i)), a, sz))
            # the copy's +1/7 makes room: it slides on down the endless row as the order changes
            a6 = orow * (1 - swap) * edge_fade(6 * 1.1)
            if a6 > 0.004:
                g.add(tile(lab(6), lerp(xr(6), xr(N + 0.5), swap), lerp(3.05, Y2R, drop), "pos", a6, sz))
            # 'Pair each forward move with the backward move right after it': soft outlines round the pairs
            op = win_(t, T["wh_pair"] + 0.3, T["wh_whole"] - 0.5, 0.4) * orow
            if op > 0.004:
                for j0 in (0, 3, 6):
                    r = RoundedRectangle(corner_radius=0.2, width=0.8 + sz + 0.2, height=sz + 0.28).move_to([(xr(j0) + xr(j0 + 1)) / 2, Y2R, 0])
                    g.add(r.set_fill(opacity=0).set_stroke(INK, 2, 0.45 * op))
        # one-to-one lines: each tile of lane 1's row to its twin
        oln = win_(t, T["sh_nothing"], T["sh_settles"] - 0.6, 0.4) * oall
        if oln > 0.004:
            A, B = [], []
            for j in range(N):
                i = order[j]
                if i < N:
                    A.append([-5.6 + 0.8 * i, 3.05 - 0.36, 0])
                    B.append([xr(j), Y2R + 0.36, 0])
            g.add(segments(np.array(A), np.array(B), stroke_color=INK, stroke_width=1.6, stroke_opacity=0.55 * oln))
        g.add(self.lane2.draw(t, y2, xm, 0.09, o2))
        of2 = ramp(t, T["sh_settles"] + 0.2, 0.3) * oall
        if of2 > 0.004:
            g.add(flag(xm(math.log(2) / 2), y2, of2, ramp(t, T["sh_settles"] + 0.2, 0.45), "0.347" if t > T["sh_347"] else None,
                       0.3, "down"))
        # 'Exactly half': a bracket 0 -> 0.693 on lane 1 halves onto lane 2
        ob = ramp(t, T["sh_exactly"] - 0.1, 0.3) * (1 - ramp(t, T["wh_pair"], 0.5)) * oall
        if ob > 0.004:
            k = ramp(t, T["sh_exactly"] + 0.35, 0.9)
            x0, x1 = xm(0), lerp(xm(math.log(2)), xm(math.log(2) / 2), k)
            yb = lerp(y1 - 0.3, y2 - 0.3, k)
            g.add(bracket_h(x0, x1, yb, ob, INK, down=False))
        # why_half: merged arcs glow on lane 2; lane 1's whole trip shrinks to half and lands on lane 2
        for tt, v0, v1 in ((T["wh_left1"], 0.0, 0.5), (T["wh_left2"], 0.25, 0.25 + 1 / 6)):
            oh = win_(t, tt, T["wh_whole"] - 0.3, 0.4) * oall
            if oh > 0.004:
                P = arc_pts(xm(v0), xm(v1), y2, 0.18 * abs(xm(v1) - xm(v0)))
                g.add(segments(P[:-1], P[1:], stroke_color=INK, stroke_width=7, stroke_opacity=0.85 * oh))
        ow = ramp(t, T["wh_whole"] - 0.2, 0.3) * oall
        if ow > 0.004:
            k = ramp(t, T["wh_whole"] + 0.1, 1.2)
            yy = lerp(y1, y2, k)
            g.add(self.lane1.draw(t, yy, xm, 0.09 * lerp(1, 0.5, k), ow * 0.9, puck=False, sx=lerp(1, 0.5, k), ox=xm(0), fresh=0))
        oq = ramp(t, T["wh_halfof"], 0.4) * oall
        if oq > 0.004:
            m = expr("0.693 ÷ 2 = 0.347", 0.42, INK, oq)
            g.add(m.shift([-m.get_center()[0], 0.05 - 0.21, 0]))
        return g

    # ============================================================ riemann: lanes to 2, -1, pi; towers + rope
    def L_riemann(self, t):
        T = self.T
        g = VGroup()
        if not (T["ri_and"] + 0.3 < t < PH["lesson"] + 0.8):
            return g
        xm = lambda v: -6.4 + (v + 1.4) * 2.48
        three = ramp(t, T["ri_minus"] - 0.2, 0.7)
        ol = ramp(t, T["ri_and"] + 0.35, 0.5) * (1 - ramp(t, T["ri_fwd"] - 0.2, 0.6))
        if ol > 0.004:
            y3 = lerp(0.2, 2.15, three)
            ak = lerp(0.45, 0.25, three)
            g.add(lane_line(xm, y3, -1.4, 3.6, [(0, "0")], ol))
            g.add(flag(xm(2), y3, ol * ramp(t, T["ri_two"], 0.3), ramp(t, T["ri_two"], 0.45), "2", 0.34))
            g.add(self.lane3.draw(t, y3, xm, ak, ol * ramp(t, T["ri_take"] - 0.6, 0.4)))
            for lane, y, tt, v, lab in ((self.lane4, 0.35, T["ri_minus"], -1.0, "−1"), (self.lane5, -1.4, T["ri_pi"] - 0.2, math.pi, "π")):
                o = ramp(t, tt - 0.3, 0.5) * ol
                if o <= 0.004:
                    continue
                dx = 9 * (1 - ramp(t, tt - 0.3, 0.6))
                xm2 = lambda u, dx=dx: xm(u) + dx
                g.add(lane_line(xm2, y, -1.4, 3.6, [(0, "0")], o))
                g.add(flag(xm2(v), y, o, ramp(t, tt + 0.2, 0.45), lab, 0.34))
                g.add(lane.draw(t, y, xm2, 0.25, o))
        of = win_(t, T["ri_bern"], T["ri_fwd"] - 0.3, 0.4)
        if of > 0.004:
            g.add(self.screen(foot("RIEMANN, 1850s", 6.55, 3.45, of)))
        # towers: the forward moves alone (white), the backward ones (grey outlined), each growing off the frame
        ot = ramp(t, T["ri_fwd"] - 0.1, 0.4) * (1 - ramp(t, PH["lesson"] + 0.1, 0.4))
        if ot > 0.004:
            for side, t0, den, kind in ((-1, T["ri_fwd"], lambda k: 2 * k - 1, "pos"), (1, T["ri_so"], lambda k: 2 * k, "neg")):
                if t < t0 - 0.1:
                    continue
                x, wd, yb, S = side * 4.3, 1.7, -2.6, 2.2
                n_now = 400 * ease((t - t0) / 2.6) ** 2.2
                cum = 0.0
                for k in range(1, 26):
                    if k > n_now + 1:
                        break
                    hk = S / den(k)
                    a = min(1.0, n_now + 1 - k)
                    yk = yb + cum + hk / 2 + 0.9 * (1 - a)
                    if hk > 0.06:
                        r = RoundedRectangle(corner_radius=min(0.08, hk / 3), width=wd, height=hk - 0.04).move_to([x, yk, 0])
                        if kind == "pos":
                            r.set_fill(INK, ot * a).set_stroke("#BEBEBE", 1, ot * a)
                        else:
                            r.set_fill(STONE, 0.9 * ot * a).set_stroke(DIM, 2.2, ot * a)
                        g.add(r)
                    cum += hk
                if n_now > 25:
                    extra = sum(S / den(k) for k in range(26, int(n_now) + 1))
                    if extra > 0.01:
                        r = Rectangle(width=wd, height=extra).move_to([x, yb + cum + extra / 2, 0])
                        if kind == "pos":
                            r.set_fill(INK, 0.85 * ot).set_stroke(width=0)
                        else:
                            r.set_fill(STONE, 0.9 * ot).set_stroke(DIM, 2.2, ot)
                        g.add(r)
            # the rope between them; its knot slides, then the order decides who wins
            orp = ramp(t, T["ri_two_inf"], 0.5) * ot
            if orp > 0.004:
                kx = 0.25 * math.sin(2.3 * (t - T["ri_two_inf"])) * ramp(t, T["ri_two_inf"] + 0.6, 1.0)
                kx = lerp(kx, -1.9, ramp(t, T["ri_decides"], 0.25))
                kx = lerp(kx, 1.9, ramp(t, T["ri_who"] + 0.1, 0.3))
                xa, xb, yr = -4.3 + 0.85, 4.3 - 0.85, -0.6
                pts = [[xa, yr, 0], [kx, yr - 0.18, 0], [xb, yr, 0]]
                rope = VMobject().set_points_smoothly(pts)
                g.add(rope.set_stroke("#CFC8BA", 5, orp))
                g.add(Circle(radius=0.17).move_to([kx, yr - 0.18, 0]).set_fill("#CFC8BA", orp).set_stroke(BG, 2, orp))
        return g

    # ============================================================ lesson: receipt vs the endless road
    def L_lesson(self, t):
        T = self.T
        g = VGroup()
        if not (PH["lesson"] < t < T["do_so"] + 0.2):
            return g
        out = 1 - ramp(t, T["do_so"] - 0.1, 0.05)
        a = ramp(t, T["le_so"], 0.6) * out
        tick = ramp(t, T["le_earned"], 0.4)
        g.add(receipt(lerp(-9, -3.9, a), 0.55, a, tick))
        orr = ramp(t, T["le_so"] + 0.3, 0.6) * out
        if orr > 0.004:
            rd = road_persp(1.0 + 0.9 * (t - T["le_so"]), orr, None, 26, hz=1.2)
            g.add(rd.scale(0.8, about_point=ORIGIN).shift([3.5, 0.62, 0]))
            q = txt("?", 0.8 * (1 + 0.1 * bump(t, T["le_earned"], 0.6)), DIM, orr)
            g.add(q.shift([3.5 - q.get_center()[0], 2.25, 0]))
        return g

    # ============================================================ doubt: plates silhouettes, then the road below
    def L_doubt(self, t):
        T = self.T
        g = VGroup()
        o = win_(t, T["do_today"], T["do_heres"] - 0.75, 0.4)
        if o > 0.004:
            g.add(plates_sil(o, 0.6 + 0.4 * ramp(t, T["do_something"], 1.0), t))
        of = win_(t, T["do_1913"], T["do_mailed"] + 0.4, 0.4)
        if of > 0.004:
            g.add(self.screen(foot("S. RAMANUJAN", 3.25, -2.65, of, align="l")))
        return g

    # ============================================================ road: split screen, the gap graph
    def plates(self):
        """The left panel of the split screen: stills of the 3D road (plates.py). plate_clear = the fog shot's last frame,
        full screen under its fade-out; it shrinks into the left panel while the fogged plate dissolves in."""
        T = self.T
        srcs = [Path("build") / f"plate_{n}.png" for n in ("clear", "fog")]
        if not all(f.exists() for f in srcs):
            print("WARN plates missing: run plates.py")
            return
        pw = config.pixel_width
        ims = []
        for f in srcs:
            im = Image.open(f).convert("RGB")
            im = im.resize((pw, round(pw * im.height / im.width)), Image.LANCZOS)
            m = ImageMobject(np.array(im))
            m.set_z_index(1)
            ims.append(m)
        t0 = T["rd_but"] - 0.35
        fw = config.frame_width
        last = [None, None]

        def upd_for(i):
            def upd(mm):
                t = self.t()
                o = ramp(t, t0, 0.3) * (1 - ramp(t, PH["any_fog"], 0.3))
                if i == 1:
                    o *= ramp(t, T["rd_but"] + 0.5, 0.9)
                o = round(o, 3)
                if o <= 0.003:
                    mm.set_width(0.01).move_to([60, 60, 0])
                    last[i] = None
                    return
                sp = ramp(t, T["rd_but"] + 0.1, 1.0)
                x0, y0, x1, y1 = GRAPH_L
                mm.set_width(lerp(fw, x1 - x0, sp)).move_to([lerp(0, (x0 + x1) / 2, sp), lerp(0, (y0 + y1) / 2, sp), 0])
                if o != last[i]:
                    mm.set_opacity(o)
                    last[i] = o
            return upd

        for i, m in enumerate(ims):
            m.add_updater(upd_for(i))
            m.get_updaters()[0](m)
            self.add(m)

    def L_graph(self, t):
        """Right panel: x = how thin the fog is (N), y = the total. The dots (honest totals) ride the curve C N^2; on
        'Watch' the curve is subtracted from everything (the curve flattens onto the axis, carrying the dots), the y axis
        zooms in, and the dots are seen settling onto a red line at -1/12; the fog thins (x grows), every new dot lands on
        the same line."""
        T = self.T
        g = VGroup()
        t0 = T["rd_but"] - 0.35
        if not (t0 < t < PH["any_fog"] + 0.4):
            return g
        o = ramp(t, t0, 0.3) * (1 - ramp(t, PH["any_fog"], 0.3))
        sp = ramp(t, T["rd_but"] + 0.1, 1.0)
        x0, y0, x1, y1 = GRAPH_L
        full = (-7.12, -4.0, 7.12, 4.0)
        box = [lerp(full[i], GRAPH_L[i], sp) for i in range(4)]
        g.add(Rectangle(width=box[2] - box[0], height=box[3] - box[1]).move_to([(box[0] + box[2]) / 2, (box[1] + box[3]) / 2, 0])
              .set_fill(opacity=0).set_stroke("#3A3A3A", 1.5, o * sp))
        og = ramp(t, T["rd_but"] + 0.95, 0.5) * o
        if og <= 0.004:
            return g
        Pn = (0.45, -2.3, 6.75, 2.95)
        flat = ramp(t, T["rd_watch"] + 0.1, 1.3)                 # subtract the curve
        zk = ramp(t, T["rd_watch"] + 1.5, 1.4)                   # zoom the y axis onto the gap
        xk = ease((t - T["rd_never"] + 0.2) / 4.0)                # the fog thins: the window runs out to N = 24
        n1 = math.exp(lerp(math.log(3.3), math.log(24.0), xk))
        # zoom about the zero line (it stays on screen, sliding from the bottom edge to the upper part)
        fz, hz = lerp(0.6 / 11.5, 0.125 / 0.17, zk), math.exp(lerp(math.log(11.5), math.log(0.17), zk))
        v = View(Pn, 0.0, n1, -fz * hz, (1 - fz) * hz)
        Y = lambda N, val: val - flat * curve("exp", N)
        # axes: the y axis leaves as the picture becomes 'total minus curve'; the x axis is the line Y = 0
        oy = og * (1 - flat)
        if oy > 0.004:
            g.add(Line([Pn[0], Pn[1], 0], [Pn[0], Pn[3], 0]).set_stroke("#7A7A7A", 2.5, oy))
            g.add(foot("TOTAL", Pn[0] + 0.15, Pn[3] - 0.15, oy, align="l"))
        ya = v.P(0, 0)[1]
        if Pn[1] - 0.01 <= ya <= Pn[3]:
            g.add(Line([Pn[0], ya, 0], [Pn[2], ya, 0]).set_stroke("#7A7A7A", 2.5, og * (1 - flat)))
        g.add(foot("THINNER FOG  →", Pn[2], Pn[1] - 0.35, og))
        # the curve (white): C N^2, flattening to the line Y = 0
        cu = ramp(t, T["rd_curve"] - 0.3, 0.9)
        if cu > 0:
            ns = np.linspace(0.0, n1 * (cu if flat == 0 else 1.0), 120)
            pts = np.array([v.P(n, (1 - flat) * curve("exp", n)) for n in ns])
            pts = pts[(pts[:, 1] >= Pn[1] - 0.02) & (pts[:, 1] <= Pn[3] + 0.02)]
            if len(pts) > 1:
                g.add(VMobject().set_points_as_corners(pts).set_stroke(INK, 4.5, og * min(1.0, cu * 3)).set_fill(opacity=0))
        # the dots: honest totals, early (thick fog) ones in sequence, more as the fog thins
        Ns = [0.25 * j for j in range(1, 14)] + [4.0, 5.0, 6.5, 8.0, 10.0, 12.5, 15.0, 18.0, 21.0]
        for j, n in enumerate(Ns):
            a = ramp(t, T["rd_but"] + 1.1 + 0.16 * j, 0.3) if j < 13 else ramp(t, T["rd_never"] - 0.2 + 4.0 * (math.log(n / 3.3) / math.log(24 / 3.3)), 0.3)
            p = v.P(n, Y(n, tot("exp", round(n, 6))))
            if a > 0.004 and v.inside(p, -0.02):
                g.add(Circle(radius=0.085).move_to(p).set_fill(INK, og * a).set_stroke(width=0))
        # after the zoom: 'curve' tag on the flat line; the red line at -1/12; the bracket + 1/12
        oc = ramp(t, T["rd_watch"] + 2.6, 0.5) * og
        if oc > 0.004:
            m = txt("curve", 0.32, INK, oc, bold=False)
            g.add(m.shift([Pn[2] - 0.15 - m.get_right()[0], ya + 0.22 - m.get_bottom()[1], 0]))
        orl = ramp(t, T["rd_never"] - 0.1, 0.8)
        if orl > 0 and zk >= 1:
            yr = v.P(0, -1 / 12)[1]
            xe = lerp(Pn[0], Pn[2], orl)
            d = VMobject()
            xx = Pn[0]
            while xx < xe:
                d.start_new_path(np.array([xx, yr, 0.0]))
                d.add_line_to(np.array([min(xx + 0.22, xe), yr, 0.0]))
                xx += 0.36
            g.add(d.set_stroke(RED, 4, og).set_fill(opacity=0))
            ob = ramp(t, T["rd_one12"] - 0.15, 0.3) * og
            if ob > 0.004:
                xb = Pn[2] - 0.22
                g.add(bracket_v(xb, yr, ya, ob, RED))
                m = txt("1/12", 0.42, RED, ob)
                g.add(m.shift([xb - 0.3 - m.get_right()[0], (yr + ya) / 2 - m.get_center()[1], 0]))
        g.add(Rectangle(width=Pn[2] - Pn[0] + 0.2, height=Pn[3] - Pn[1] + 0.2).move_to([(Pn[0] + Pn[2]) / 2, (Pn[1] + Pn[3]) / 2, 0])
              .set_fill(opacity=0).set_stroke("#2A2A2A", 1.2, og))
        return g

    # ============================================================ any_fog: three curves, three equal gaps
    def L_anyfog(self, t):
        T = self.T
        g = VGroup()
        t0 = T["af_the"] - 0.3
        if not (t0 < t < PH["fingerprint"] + 0.4):
            return g
        o = ramp(t, t0, 0.3) * (1 - ramp(t, PH["fingerprint"] - 0.2, 0.4))
        shapes = ["exp", "gauss", "sech"]
        Pn = (-5.2, -2.2, 5.2, 3.0)
        main = o * (1 - ramp(t, T["af_leftover"] - 0.1, 0.5))
        if main > 0.004:
            v = View(Pn, 0.0, 3.3, 0.0, 18.5)
            g.add(Line([Pn[0], Pn[1], 0], [Pn[2], Pn[1], 0]).set_stroke("#7A7A7A", 2.5, main))
            g.add(Line([Pn[0], Pn[1], 0], [Pn[0], Pn[3], 0]).set_stroke("#7A7A7A", 2.5, main))
            for i, sh in enumerate(shapes):
                a = ramp(t, t0 + 0.2 + 0.45 * i, 0.6)
                g.add(curve_mob(v, sh, main * min(1.0, 3 * a), upto=a, width=4, color=INK))
                g.add(dots_mob(v, sh, [0.5 * j for j in range(1, 7) if a > j / 7], main, 0.07))
        # three insets: the same red gap under each curve
        oi = ramp(t, T["af_leftover"] - 0.1, 0.5) * o
        mg = ramp(t, T["af_minus"] - 0.2, 0.7)
        if oi > 0.004:
            for i, sh in enumerate(shapes):
                cx = -4.4 + 4.4 * i
                P = (cx - 1.75, -0.95, cx + 1.75, 2.35)
                # the same 'total minus curve' picture as the road graph: the curve is the flat white line, every
                # total (dots, N = 2..9) sits on the red line 1/12 below it
                v = View(P, 0.0, 11.2, -0.13, 0.05)
                oin = oi * (1 - mg)
                if oin > 0.004:
                    g.add(Rectangle(width=3.5, height=3.3).move_to([cx, 0.7, 0]).set_fill("#0D0D0D", 0.9 * oin).set_stroke("#3A3A3A", 1.5, oin))
                    y0l, yrl = v.P(0, 0)[1], v.P(0, -1 / 12)[1]
                    g.add(Line([P[0] + 0.15, y0l, 0], [P[2] - 0.15, y0l, 0]).set_stroke(INK, 4, oin))
                    d = VMobject()
                    xx = P[0] + 0.15
                    while xx < P[2] - 0.15:
                        d.start_new_path(np.array([xx, yrl, 0.0]))
                        d.add_line_to(np.array([min(xx + 0.18, P[2] - 0.15), yrl, 0.0]))
                        xx += 0.3
                    g.add(d.set_stroke(RED, 3.5, oin).set_fill(opacity=0))
                    for j, n in enumerate(range(2, 10)):
                        a = ramp(t, T["af_leftover"] + 0.1 + 0.08 * j + 0.15 * i, 0.3)
                        g.add(Circle(radius=0.075).move_to(v.P(n, tot(sh, float(n)) - curve(sh, float(n)))).set_fill(INK, oin * a).set_stroke(width=0))
                    # the fog's own shape, small, under the inset
                    eta = FOGS[sh][0]
                    xs = np.linspace(0, 3, 40)
                    pts = [[cx - 1.0 + 0.66 * x, -1.85 + 0.55 * eta(x), 0] for x in xs]
                    g.add(VMobject().set_points_as_corners(pts).set_stroke(INK, 2.5, 0.8 * oin))
                pc, pt = np.array([P[2] - 0.35, v.P(0, 0)[1], 0]), np.array([P[2] - 0.35, v.P(0, -1 / 12)[1], 0])
                pc[0] -= 0.5
                # brackets line up, then fly together into one red -1/12
                xb = lerp(pc[0] + 0.5, -0.3 + 0.3 * i, mg)
                yb0, yb1 = lerp(pt[1], 0.2, mg), lerp(pc[1], 0.2 + (pc[1] - pt[1]), mg)
                g.add(bracket_v(xb, yb0, yb1, oi * (1 - ramp(t, T["af_minus"] + 0.4, 0.3)), RED))
            om = ramp(t, T["af_minus"] + 0.35, 0.4) * o
            if om > 0.004:
                m = txt("−1/12", 0.8, RED, om)
                m.shift([-m.get_center()[0], 0.35, 0])
                g.add(glow(m, RED, 0.18, 0.28 * om), m)
                # every fog: the three fog shapes under it
                oe = ramp(t, T["af_every"], 0.5) * o
                for i, sh in enumerate(shapes):
                    eta = FOGS[sh][0]
                    xs = np.linspace(0, 3, 40)
                    cx = -2.4 + 2.4 * i
                    pts = [[cx - 0.9 + 0.6 * x, -1.6 + 0.7 * eta(x), 0] for x in xs]
                    oi_ = oe * ramp(t, T["af_every"] + 0.3 * i, 0.4)
                    g.add(VMobject().set_points_as_corners(pts).set_stroke(INK, 3, oi_))
                    xq = 3 * ((t * 0.45 + i / 3) % 1)
                    g.add(glow(Dot([cx - 0.9 + 0.6 * xq, -1.6 + 0.7 * eta(xq), 0], radius=0.06).set_fill(INK, oi_), INK, 0.12, 0.25 * oi_),
                          Dot([cx - 0.9 + 0.6 * xq, -1.6 + 0.7 * eta(xq), 0], radius=0.06).set_fill(INK, oi_))
        ofn = ramp(t, T["af_as"], 0.5) * o
        if ofn > 0.004:
            g.add(self.screen(foot("ANY SMOOTH FOG", 6.55, 3.45, ofn)))
        return g
