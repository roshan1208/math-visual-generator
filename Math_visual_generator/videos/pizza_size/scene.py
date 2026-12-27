"""pizza_size: the 2D body (Manim). FIRST PASS for the stills sheet.

One table seen from straight above: the 3D hero's TOP view (three/src/shots/pizza_table.tsx), so the cuts at count:Cut
and ending:Back are match cuts. The table and pizzas are plates rendered from that comp (build/plates/make_plates.py):
table_top is the backdrop of every section (TOP, 1.15x wider, shown at true scale), pizza_top_k is hero pizza k shot
from TOP and cropped to a 1.05 d square (so its highlights match the cut). The 3D shots' caption scrim is drawn here too.
Layout: S = 0.27 units per inch, pizza row y = 0.25, centres x = -5.15 (12), -1.75 (12), 3.75 (18).

Device: THE TILE PILE. Every pizza is cut into one-inch cells (build/pizza_geom.json); the cells are tokens that count,
lift, fly and land on another pizza, leaving dark holes behind and glowing empties where they run out. The why uses
crackers (1x, 2x, 3x) and then 6-inch blocks in each pizza's box (2x2 vs 3x3).
Colours: AMBER = the big pizza / the answer, ICE = the small pizzas, ROSE = the wrong intuition and losses, LIME =
money only. 3D hero shots (hook + bet, crust close-up, ending) are spliced over their stretches by core/shot3d.py.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

from base import *

GEO = json.loads(Path("build/pizza_geom.json").read_text(encoding="utf-8"))
PLATES = Path("build/plates")
S, Y0 = 0.27, 0.25
XA, XB, XC = -5.15, -1.75, 3.75
PLX, PLY = 8.178, 4.6              # table plate half extents (a 1.15x wider TOP view): the camera never looks past them
WOOD = "#2A190F"                   # a cell whose tile has left: the table showing through
CUT = "#24140C"
KRAFT, KRAFT_D = "#B88A58", "#7A5532"
CRACK, CRACK_D, CRACK_H = "#E2AE5C", "#A06C2C", "#7E5020"
SHADE = "#0B0E14"
U = 1.25                           # one cracker, in units
ES = [(-5.6, 1.45), (-3.0, 1.45), (-5.6, -1.0), (-3.0, -1.0)]   # the 8-inch slots (test)
w = cue


# ============================================================ geometry
def quads(C) -> np.ndarray:
    C = np.asarray(C, float)
    D = np.roll(C, -1, axis=0)
    return np.stack([C, C + (D - C) / 3, C + 2 * (D - C) / 3, D], axis=1).reshape(-1, 2)


CIRC = quads([(math.cos(a), math.sin(a)) for a in np.linspace(0, TAU, 24, endpoint=False)])


class Disc:
    """The 1-inch cells of a d-inch pizza: centres, areas, inset tile outlines (relative to the cell centre),
    sweep order (row by row from the top) and the cumulative area along it."""

    def __init__(self, d: int):
        cs = GEO["cells"][str(d)]
        self.d, self.n = d, len(cs)
        self.cc = np.array([[c[0] + 0.5, c[1] + 0.5] for c in cs])
        self.area = np.array([c[2] for c in cs])
        self.full = np.array([c[3] is None for c in cs])
        self.rel = []
        for k, c in enumerate(cs):
            P = np.array(c[3], float) if c[3] else np.array([[c[0], c[1]], [c[0] + 1, c[1]], [c[0] + 1, c[1] + 1], [c[0], c[1] + 1]], float)
            ctr = P.mean(0)
            self.rel.append(quads(ctr + (P - ctr) * 0.86) - self.cc[k])
        self.sweep = sorted(range(self.n), key=lambda k: (-self.cc[k][1], self.cc[k][0]))
        self.cum = np.cumsum(self.area[self.sweep])
        self.partial = [k for k in range(self.n) if not self.full[k]]

    def upto(self, v: float):
        return self.sweep[:int(np.searchsorted(self.cum, v + 1e-6, side="right"))]


DISC = {d: Disc(d) for d in (8, 10, 11, 12, 14, 16, 18)}


def pile(ds: int, nsrc: int, db: int, tol: float = 0.05):
    """Pour nsrc small pizzas' cells (each centre-out) onto the big one centre-out by cumulative area:
    [(source, small cell, big cell or None = overflow)]. Same rule as pizza_geom.py's 12 -> 18 pile."""
    a, b = DISC[ds], DISC[db]
    small = sorted(range(a.n), key=lambda k: math.hypot(*a.cc[k]))
    big = sorted(range(b.n), key=lambda k: (math.hypot(*b.cc[k]), math.atan2(b.cc[k][1], b.cc[k][0])))
    cum = np.cumsum(b.area[big])
    out, acc, j = [], 0.0, 0
    for s in range(nsrc):
        for k in small:
            acc += a.area[k]
            while j < len(big) and cum[j] < acc - tol:
                j += 1
            out.append((s, k, big[j] if j < len(big) else None))
    return out


# ============================================================ drawing helpers
def vm(P, fill=None, fo=0.0, stroke=None, sw=0.0, so=1.0) -> VMobject:
    m = VMobject()
    P = np.asarray(P, float).reshape(-1, 2)
    if len(P):
        m.set_points(np.column_stack([P, np.zeros(len(P))]))
    m.set_fill(fill or BLACK, fo)
    m.set_stroke(stroke or fill or BLACK, sw, so)
    return m


def cat(parts) -> np.ndarray:
    return np.concatenate(parts) if parts else np.zeros((0, 2))


def label(s: str, p, size=40, color=INK, o=1.0, align="c", font=None) -> VMobject:
    m = glyphs(s, size, color, font or MATH_FONT)
    m.set_fill(color, opacity=max(0.0, min(1.0, o)))
    m.move_to([p[0], p[1], 0])
    if align == "l":
        m.align_to([p[0], 0, 0], LEFT)
    elif align == "r":
        m.align_to([p[0], 0, 0], RIGHT)
    return m


def pill(m: Mobject, o=1.0, fill=SHADE, fo=0.72, stroke=None, pad=(0.36, 0.2)) -> VGroup:
    r = RoundedRectangle(corner_radius=min(0.18, (m.height + pad[1] * 2) / 2), width=m.width + 2 * pad[0],
                         height=m.height + 2 * pad[1]).move_to(m)
    r.set_fill(fill, fo * o).set_stroke(stroke or fill, 2 if stroke else 0, o)
    return VGroup(r, m)


def arrow2(a, b, color=INK, o=1.0, width=3.0, tick=0.1) -> VGroup:
    """A dimension mark: a line with end ticks, on a dark under-stroke so it reads over the pizza."""
    a, b = np.array([a[0], a[1], 0.0]), np.array([b[0], b[1], 0.0])
    d = b - a
    L = np.linalg.norm(d)
    if L < 1e-4 or o <= 0:
        return VGroup()
    n = np.array([-d[1], d[0], 0]) / L * tick
    g = VGroup()
    for col, wd, op in ((SHADE, width + 4, 0.55 * o), (color, width, o)):
        g.add(Line(a, b).set_stroke(col, wd, op), Line(a - n, a + n).set_stroke(col, wd, op),
              Line(b - n, b + n).set_stroke(col, wd, op))
    return g


def dashed_circle(c, r, color=INK, o=0.6, width=2.5, n=56) -> VMobject:
    th = np.linspace(0, TAU, n + 1)
    p = np.column_stack([c[0] + r * np.cos(th), c[1] + r * np.sin(th), np.zeros(n + 1)])
    return segments(p[0:-1:2], p[1::2], stroke_color=color, stroke_width=width, stroke_opacity=o)


def ring(c, r0, r1, color, fo, sw=0.0, so=0.0, angle=TAU) -> VMobject:
    if angle <= 1e-3:
        return VMobject()
    m = AnnularSector(inner_radius=r0, outer_radius=r1, angle=angle, start_angle=PI / 2, arc_center=[c[0], c[1], 0])
    return m.set_fill(color, fo).set_stroke(color, sw, so)


def row(t, toks, x, y, size=56, align="c", font=None, o=1.0, gap=0.16) -> VGroup:
    """A line of tokens, each fading in (with a small rise) on its own time; numbers can count up.
    tok = (text | ("n", v0, v1, fmt), color, t_in[, t_land][, fx]) ; fx(t) -> (opacity mult, scale)."""
    font = font or MATH_FONT
    finals = [tk[0] if isinstance(tk[0], str) else tk[0][3].format(tk[0][2]) for tk in toks]
    ws = [glyphs(s, size, INK, font).width for s in finals]
    W = sum(ws) + gap * (len(ws) - 1)
    cx = x - W / 2 if align == "c" else (x - W if align == "r" else x)
    g = VGroup()
    for tk, s, wd in zip(toks, finals, ws):
        spec, col, t0 = tk[0], tk[1], tk[2]
        a = ease((t - t0) / 0.3) * o
        fx = next((e for e in tk[3:] if callable(e)), None)
        mul, sc = fx(t) if fx else (1.0, 1.0)
        if a * mul > 0.002:
            if not isinstance(spec, str):
                t1 = tk[3]
                k = ease((t - t0) / max(1e-3, t1 - t0))
                s = spec[3].format(spec[1] + (spec[2] - spec[1]) * k)
            m = glyphs(s, size, col, font)
            m.set_fill(col, min(1.0, a * mul))
            if sc != 1.0:
                m.scale(sc)
            g.add(m.move_to([cx + wd / 2, y - 0.12 * (1 - ease((t - t0) / 0.3)), 0]))
        cx += wd + gap
    return g


class Track:
    """Keyframed pizza state (x, y, d, o, m): .to(t0, t1, **values) glides there between t0 and t1."""

    def __init__(self, **v0):
        self.v0, self.keys = v0, []

    def to(self, t0, t1, **v):
        self.keys.append((t0, t1, v))
        self.keys.sort(key=lambda k: k[0])
        return self

    def at(self, t: float) -> dict:
        cur = dict(self.v0)
        for t0, t1, v in self.keys:
            if t < t0:
                break
            a = 1.0 if t1 <= t0 else ease((t - t0) / (t1 - t0))
            for k, val in v.items():
                cur[k] = cur[k] + (val - cur[k]) * a
        return cur


def cf(x, y, zoom):
    """A camera focus clamped so the frame stays on the table plate."""
    hx, hy = PLX - 0.12 - config.frame_width / 2 / zoom, PLY - 0.12 - config.frame_height / 2 / zoom
    return (max(-hx, min(hx, x)), max(-hy, min(hy, y)))


# ============================================================ scene
class PizzaSize(BaseScene):
    def construct(self):
        self.init_stage()
        self.precompute()
        self.camera_plan()
        self.table()
        for fn, z in ((self.l_tiles, 1), (self.l_tiles_text, 3), (self.l_crackers, 1), (self.l_test, 1),
                      (self.l_boxes, None), (self.l_blocks, 1), (self.l_counter_card, 4), (self.l_fourteen, 1),
                      (self.l_crust, 1), (self.l_shrink, 1), (self.l_eye, 2), (self.l_notquite, 3),
                      (self.l_menu, 4), (self.l_overlay, 3.5), (self.l_hud, 6)):
            if z is None:
                fn()
            else:
                self.layer(fn, z)
        T = self.T
        # scene hits: light only (identity), punch on the two story hits; double:Four is calm
        self.hit(T["over"], at=(XC, Y0), color=AMBER, power=0.9, sparks=False, sfx="chime", note="E6")
        self.hit(T["r_against"], at=self.lone_c, color=AMBER, power=0.8, sparks=False, sfx="chime", note="D6")
        self.hit(T["four"], at=(0.3, 0.45), color=AMBER, power=0.55, sparks=False, punch=False)
        self.sounds()
        self.counters()
        self.run_to(END)
        self.finish_stage()

    def layer(self, fn, z):
        self.add(redraw(lambda: fn().set_z_index(z)))

    # ============================================================ plan
    def precompute(self):
        T = self.T = {}
        T["cut"] = w("count", "Cut"); T["oneinch"] = w("count", "one-inch"); T["edge"] = w("count", "edge")
        T["countw"] = w("count", "count"); T["each"] = w("count", "Each"); T["thirteen"] = w("count", "thirteen")
        T["two_of"] = w("count", "Two"); T["twentysix"] = w("count", "twenty-six")
        T["eighteen"] = w("big", "eighteen-inch"); T["watch"] = w("big", "Watch"); T["fiftyfour"] = w("big", "fifty-four")
        T["move"] = w("big", "Move"); T["runout"] = w("big", "run"); T["t28"] = w("big", "Twenty-eight")
        T["left"] = w("big", "left"); T["over"] = w("big", "over")
        T["q_squares"] = w("quarter", "squares"); T["quarter"] = w("quarter", "quarter"); T["q_so"] = w("quarter", "So")
        T["q_two"] = w("quarter", "two"); T["q_plus"] = w("quarter", "plus")
        T["how"] = w("wonder", "how"); T["more_w"] = w("wonder", "more"); T["w_width"] = w("wonder", "width")
        T["w_against"] = w("wonder", "against"); T["w_eighteen"] = w("wonder", "eighteen"); T["extra"] = w("wonder", "extra")
        T["start"] = w("double", "Start"); T["twice"] = w("double", "twice"); T["howmany"] = w("double", "How")
        T["not2"] = w("double", "Not"); T["four"] = w("double", "Four"); T["twice2"] = w("double", "twice", 2)
        T["twice3"] = w("double", "twice", 3); T["tall"] = w("double", "tall")
        T["three"] = w("triple", "Three"); T["rows"] = w("triple", "rows"); T["nine"] = w("triple", "Nine")
        T["t_width"] = w("triple", "width"); T["floor"] = w("triple", "floor"); T["t3x3"] = w("triple", "three", 6)
        T["secret"] = w("secret", "secret"); T["area"] = w("secret", "Area"); T["your"] = w("secret", "Your")
        T["s_pizza"] = w("secret", "pizza")
        T["quick"] = w("test", "Quick"); T["eight_in"] = w("test", "eight-inch"); T["sixteen"] = w("test", "sixteen-inch")
        T["e_twice"] = w("test", "twice"); T["e_four"] = w("test", "four"); T["takes"] = w("test", "takes")
        T["b_square"] = w("boxes", "square"); T["put"] = w("boxes", "put"); T["round"] = w("boxes", "round")
        T["same"] = w("boxes", "same"); T["just"] = w("boxes", "Just")
        T["sixinch"] = w("blocks", "six-inch"); T["b_twelve"] = w("blocks", "twelve"); T["b_eighteen"] = w("blocks", "eighteen")
        T["b_12box"] = w("blocks", "twelve-inch"); T["b_four"] = w("blocks", "four"); T["b_18box"] = w("blocks", "eighteen-inch")
        T["b_nine"] = w("blocks", "nine")
        T["r_two"] = w("reveal", "two"); T["r_four1"] = w("reveal", "four"); T["r_plus"] = w("reveal", "plus")
        T["r_four2"] = w("reveal", "four", 2); T["r_nine"] = w("reveal", "nine"); T["r_eight"] = w("reveal", "Eight")
        T["r_against"] = w("reveal", "against"); T["r_nine2"] = w("reveal", "nine", 2); T["r_same"] = w("reveal", "same")
        T["r_no"] = w("reveal", "No"); T["r_nine3"] = w("reveal", "Nine", 3)
        T["c_square"] = w("counter", "Square"); T["c_12"] = w("counter", "Twelve"); T["c_12b"] = w("counter", "twelve", 2)
        T["c_144"] = w("counter", "forty-four"); T["c_two"] = w("counter", "Two"); T["c_two2"] = w("counter", "two", 2)
        T["c_288"] = w("counter", "eighty-eight"); T["c_18"] = w("counter", "Eighteen"); T["c_18b"] = w("counter", "eighteen", 2)
        T["c_324"] = w("counter", "twenty-four"); T["bigger"] = w("counter", "Bigger"); T["c_more"] = w("counter", "more")
        T["f_ten"] = w("fourteen", "ten"); T["f_fourteen"] = w("fourteen", "fourteen"); T["f_ten2"] = w("fourteen", "Ten", 2)
        T["f_100"] = w("fourteen", "hundred"); T["f_14b"] = w("fourteen", "Fourteen", 2); T["f_196"] = w("fourteen", "ninety-six")
        T["f_one"] = w("fourteen", "One"); T["f_holds"] = w("fourteen", "holds")
        T["gap"] = w("crust", "gap"); T["look"] = w("crust", "Look"); T["say"] = w("crust", "Say")
        T["rim"] = w("crust", "one-inch")
        T["thirty"] = w("toppings", "thirty"); T["t_eighteen"] = w("toppings", "eighteen"); T["count_only"] = w("toppings", "Count")
        T["toppings"] = w("toppings", "toppings"); T["t_quarter"] = w("toppings", "quarter")
        T["picture"] = w("shrink", "Picture"); T["quietly"] = w("shrink", "quietly"); T["sh_width"] = w("shrink", "width")
        T["sh_pizza"] = w("shrink", "pizza", 2); T["sh_16"] = w("shrink", "sixteen")
        T["study"] = w("eye", "2001"); T["one_dir"] = w("eye", "one"); T["e_width"] = w("eye", "width")
        T["adjust"] = w("eye", "adjust")
        T["always"] = w("notquite", "always"); T["notq"] = w("notquite", "Not"); T["mediums"] = w("notquite", "mediums")
        T["menu"] = w("menu", "menu"); T["m_two"] = w("menu", "Two"); T["m_16"] = w("menu", "sixteen")
        T["m_one"] = w("menu", "one"); T["m_20"] = w("menu", "twenty"); T["divide"] = w("menu", "Divide")
        T["per"] = w("menu", "Per"); T["m_ten"] = w("menu", "ten"); T["compare"] = w("menu", "Compare", 2)
        T["back"] = w("ending", "Back")
        self.end_A = PH["quarter"] - 0.05          # A/B images fade to ghosts as the quarter forms
        self.reset = (T["q_plus"] + 1.2, T["how"] - 0.6)

        # pizzas (plates 0, 1, 2 = the hero's three); E1..E4 are 8-inch copies for the test
        A = Track(x=XA, y=Y0, d=12, o=1.0, m=1.0)
        B = Track(x=XB, y=Y0, d=12, o=1.0, m=1.0)
        C = Track(x=XC, y=Y0, d=18, o=1.0, m=1.0)
        r0, r1 = self.reset
        st, q = T["start"], T["quick"]
        for P, dx in ((A, 0.2), (B, 0.1)):
            P.to(self.end_A, self.end_A + 0.5, o=0.0).to(r0, r1, o=1.0)
            P.to(st - 0.1 + dx, st + 0.6 + dx, x=P.v0["x"] + 15)
            P.to(T["b_square"] - 1.0, T["b_square"] - 1.0, x=-15.0).to(T["b_square"] - 0.9 + dx, T["b_square"] - 0.1 + dx, x=P.v0["x"])
            P.to(T["f_ten"] - 0.1, T["f_ten"] + 0.5, d=10.0).to(T["gap"] - 1.8, T["gap"] - 1.0, d=12.0)
        A.to(T["same"] - 0.1, T["same"] + 0.8, x=XC, m=1.5).to(T["just"] - 1.0, T["just"] - 0.1, x=XA, m=1.0)
        A.to(T["picture"] - 0.1, T["picture"] + 0.9, x=0.0, y=0.4, m=1.55).to(T["quietly"] + 0.3, T["quietly"] + 1.2, d=11.0)
        A.to(PH["eye"] - 0.2, PH["eye"] + 0.7, x=XA, y=Y0, m=1.0, d=12.0)
        B.to(T["picture"] - 0.2, T["picture"] + 0.5, o=0.0).to(PH["notquite"] - 0.2, PH["notquite"] + 0.4, o=1.0)
        C.to(st - 0.3, st + 0.4, x=XC + 15).to(q - 0.7, q - 0.7, d=16.0).to(q - 0.55, q + 0.25, x=3.6)
        C.to(T["b_square"] - 1.0, T["b_square"] - 0.2, d=18.0, x=XC)
        C.to(T["f_fourteen"] - 0.1, T["f_fourteen"] + 0.5, d=14.0).to(T["gap"] - 1.6, T["gap"] - 0.8, d=18.0)
        C.to(T["picture"] - 0.2, T["picture"] + 0.5, o=0.0).to(PH["eye"] - 0.2, PH["eye"] + 0.7, o=1.0)
        E = []
        for i, (x, y) in enumerate(ES):
            t_in = q - 0.5 + 0.1 * i if i < 2 else T["e_four"] - 0.3 + 0.1 * (i - 2)
            E.append(Track(x=-15.0, y=y, d=8, o=1.0, m=1.0).to(t_in, t_in + 0.8, x=x).to(T["b_square"] - 1.6, T["b_square"] - 1.1, o=0.0))
        self.A, self.B, self.C, self.E = A, B, C, E

        # piles
        self.P18 = [tuple(e) for e in GEO["pile"]["dst"]]
        self.left18 = list(GEO["pile"]["left"])
        D12, D18 = DISC[12], DISC[18]
        la = sorted(self.left18, key=lambda k: math.atan2(D18.cc[k][1], D18.cc[k][0]))
        qcells = [k for k, _ in GEO["quarter"]]
        self.qmap = [(src, qcells[int(n * len(qcells) / len(la))]) for n, src in enumerate(la)]
        self.qcells = qcells
        self.P16 = pile(8, 4, 16)
        self.P14 = pile(10, 2, 14)
        self.over14 = [n for n, e in enumerate(self.P14) if e[2] is None]
        # boxes: 6-inch blocks; the 8 small blocks land on these cells of the big box, (2, 2) is left over
        self.dest = [(0, 0), (1, 0), (0, 1), (1, 1), (2, 0), (2, 1), (0, 2), (1, 2)]
        self.lone_c = self.block_c(C.at(150), 18, 2, 2)

    def camera_plan(self):
        sh, T = self.shot, self.T
        io = rate_functions.ease_in_out_sine
        q = lambda t, x, y, z, dur=0.55, rate=None: sh(t, cf(x, y, z), z, dur, rate)   # kinetic: quick push-ins
        sh(0, (0, 0), 1.0, 0.01)
        q(T["each"] - 0.3, -3.4, 0.8, 1.12)
        sh(T["twentysix"] + 1.0, (0, 0), 1.0, 0.9)
        q(T["eighteen"] - 0.2, 3.75, 0.8, 1.15)
        sh(T["move"] - 0.3, (0, 0), 1.0, 0.8)
        q(T["t28"] - 0.2, 3.75, 0.8, 1.18)
        sh(PH["quarter"] - 0.1, (0, 0), 1.0, 0.9)
        sh(T["how"] + 0.2, cf(3.0, 0.3, 1.12), 1.12, 1.8, io)          # the wonder pause: a slow push, nothing new
        sh(T["more_w"] - 0.4, (0, 0), 1.0, 0.8)
        q(T["howmany"] - 0.3, 0.3, 0.45, 1.12)
        sh(T["twice2"] - 0.3, (0, 0), 1.0, 0.8)
        q(T["rows"] - 0.4, 1.0, 0.55, 1.1)
        sh(T["secret"] - 0.3, (0, 0), 1.0, 0.8)
        q(T["same"] - 0.3, 3.75, 0.3, 1.1)
        sh(T["just"] - 0.2, (0, 0), 1.0, 0.8)
        sh(PH["reveal"] - 0.2, (0, 0), 1.0, 0.8)
        sh(T["r_no"] - 1.6, cf(2.0, 0.6, 1.12), 1.12, 1.6, io)         # the held beat: creep in on the lone block
        sh(T["r_nine3"] + 0.9, (0, 0), 1.0, 1.0)
        sh(T["gap"] - 0.4, (0, 0), 1.0, 0.8)
        q(T["always"] - 0.2, 3.75, 0.6, 1.1)
        sh(T["mediums"] - 0.5, (0, 0), 1.0, 0.8)
        sh(T["back"] - 1.6, (0, 0), 1.0, 0.8)

    # ============================================================ table + pizza plates
    def table(self):
        hi = config.pixel_width >= 1900
        im = Image.open(PLATES / "table_top.png").convert("RGB")
        if not hi:
            im = im.resize((1472, 828), Image.LANCZOS)
        plate = ImageMobject(np.array(im)).set_height(2 * PLY)
        plate.set_z_index(-20)
        self.add(plate)
        files = {"A": 0, "B": 1, "C": 2}
        for name, tr, z in (("C", self.C, -6.0), ("B", self.B, -5.5), ("A", self.A, -5.0)):
            self.image(PLATES / f"pizza_top_{files[name]}.png", tr, z, hi)
        for i, tr in enumerate(self.E):
            self.image(PLATES / f"pizza_top_{i % 2}.png", tr, -5.2, hi)
        self.scrim()

    def scrim(self):
        """The 3D shots' CapScrim (bottom 28%: 0.6 -> 0.35 -> 0 of #080A10), on screen, so the cuts match.
        Drawn as 24 stacked bands (each band's alpha is the increment, so the stack reaches the gradient)."""
        FW, FH = config.frame_width, config.frame_height
        n, top = 24, 0.28 * FH
        prof = lambda y: 0.35 + 0.25 * (y - 0.5) / 0.5 if y > 0.5 else 0.35 * y / 0.5   # y = 1 at the bottom edge
        bands, prev = [], 1.0
        for k in range(n):                              # from the top of the scrim down, each band reaches the bottom
            y = (k + 1) / n
            want = prof(y)
            a = 1 - (1 - want) / prev if prev > 0 else want
            prev *= (1 - a)
            h = top * (1 - k / n)
            bands.append(Rectangle(width=FW + 0.4, height=h).move_to([0, -FH / 2 + h / 2 - 0.1, 0])
                         .set_fill("#080A10", max(0.0, a)).set_stroke(width=0))
        base = VGroup(*bands)
        self.layer(lambda: self.screen(base.copy()), 0.5)

    def image(self, path, tr: Track, z, hi):
        im = Image.open(path).convert("RGBA")
        cap = 1800 if hi else 420
        if im.width > cap:
            im = im.resize((cap, cap), Image.LANCZOS)
        m = ImageMobject(np.array(im))
        m.set_z_index(z)
        last = [None]

        def upd(mm):
            s = tr.at(self.t())
            o = round(min(1.0, s["o"]), 3)
            if o <= 0.005 or abs(s["x"]) > 12:
                mm.set_height(0.01).move_to([60, 60, 0])
                return
            mm.set_height(1.05 * s["d"] * S * s["m"]).move_to([s["x"], s["y"], 0])
            if o != last[0]:
                mm.set_opacity(o)
                last[0] = o

        m.add_updater(upd)
        upd(m)
        self.add(m)
        return m

    # ============================================================ tile helpers
    def cells_at(self, D: Disc, idx, st, scale=1.0) -> np.ndarray:
        k = S * st["m"]
        return cat([D.rel[i] * scale * k + (st["x"] + D.cc[i][0] * k, st["y"] + D.cc[i][1] * k) for i in idx])

    def cell_c(self, D: Disc, i, st) -> np.ndarray:
        k = S * st["m"]
        return np.array([st["x"] + D.cc[i][0] * k, st["y"] + D.cc[i][1] * k])

    def grid(self, st, d, pv, ph, o) -> VGroup:
        """Knife cuts every inch, clipped to the disc; a bright cutter line leads each sweep."""
        if o <= 0 or pv <= 0:
            return VGroup()
        r, k, n = d / 2, S * st["m"], math.ceil(d / 2)
        a, b = [], []
        xs, ys = -r + 2 * r * pv, r - 2 * r * ph
        for i in range(-n + 1, n):
            if abs(i) < r:
                h = math.sqrt(r * r - i * i)
                if i < xs:
                    a.append((i, -h)); b.append((i, h))
                if i > ys and ph > 0:
                    a.append((-h, i)); b.append((h, i))
        g = VGroup()
        if a:
            A = np.array([[st["x"] + p[0] * k, st["y"] + p[1] * k, 0] for p in a])
            Bp = np.array([[st["x"] + p[0] * k, st["y"] + p[1] * k, 0] for p in b])
            g.add(segments(A, Bp, stroke_color=CUT, stroke_width=3.2, stroke_opacity=0.8 * o))
            g.add(segments(A + [0.012, -0.012, 0], Bp + [0.012, -0.012, 0], stroke_color="#F3D9A0", stroke_width=0.8, stroke_opacity=0.35 * o))
        for p, horiz in ((pv, False), (ph, True)):
            if 0 < p < 1:
                c = -r + 2 * r * p if not horiz else r - 2 * r * p
                h = math.sqrt(max(0.0, r * r - c * c))
                P0 = (st["x"] + (-h if horiz else c) * k, st["y"] + (c if horiz else -h) * k, 0)
                P1 = (st["x"] + (h if horiz else c) * k, st["y"] + (c if horiz else h) * k, 0)
                ln = Line(P0, P1)
                g.add(ln.copy().set_stroke(WHITE, 9, 0.12 * o), ln.set_stroke(WHITE, 2.5, 0.9 * o))
        return g

    def pour(self, t, P, srcs, Ds, big, Db, T0, spread, fly, over_at=None):
        """The tile pile: entry n lifts at T0 + spread n/N, flies (arc + lift) and lands on its big cell."""
        N = len(P)
        sts = [s.at(t) for s in srcs]
        sb = big.at(t)
        kb = S * sb["m"]
        holes, fl, sh, land, covered = [], [], [], [], set()
        n_over = 0
        for n, (s, k, bk) in enumerate(P):
            a = (t - (T0 + spread * n / max(1, N - 1))) / fly
            if bk is None:
                n_over += 1
            if a <= 0:
                continue
            ss = sts[s]
            ks = S * ss["m"]
            src = np.array([ss["x"] + Ds.cc[k][0] * ks, ss["y"] + Ds.cc[k][1] * ks])
            holes.append(Ds.rel[k] * ks + src)
            if bk is None:
                dst, rel = over_at(n_over - 1), Ds.rel[k] * ks
            else:
                dst, rel = np.array([sb["x"] + Db.cc[bk][0] * kb, sb["y"] + Db.cc[bk][1] * kb]), Db.rel[bk] * kb
            if a >= 1:
                land.append(rel + dst)
                if bk is not None:
                    covered.add(bk)
            else:
                e = ease(a)
                lift = math.sin(PI * a)
                c = src + (dst - src) * e + np.array([0, 0.45 * lift])
                sc = 1 + 0.32 * lift
                fl.append(rel * sc + c)
                sh.append(rel * sc + c + np.array([0.05 + 0.12 * lift, -0.08 - 0.3 * lift]))
        return cat(holes), cat(fl), cat(sh), cat(land), covered

    def pour_group(self, res, col, o=1.0, hole_o=1.0, land_fo=0.42, land_glow=0.0) -> VGroup:
        holes, fl, sh, land, _ = res
        g = VGroup()
        if len(holes):
            g.add(vm(holes, WOOD, 0.82 * o * hole_o, CUT, 1.2, 0.6 * o * hole_o))
        if len(land):
            fo = land_fo + land_glow
            g.add(vm(land, col, min(0.9, fo) * o, col, 1.6, 0.9 * o))
        if len(sh):
            g.add(vm(sh, BLACK, 0.3 * o))
        if len(fl):
            g.add(vm(fl, col, 0.88 * o, WHITE, 1.2, 0.7 * o))
        return g

    def tint(self, D, idx, st, col, fo=0.22, so=0.75, o=1.0, sw=1.3) -> VMobject:
        return vm(self.cells_at(D, idx, st), col, fo * o, col, sw, so * o) if len(idx) and o > 0 else VMobject()

    # ============================================================ count / big / quarter / wonder (the tile pile)
    def l_tiles(self):
        t, T = self.t(), self.T
        r0, r1 = self.reset
        if t < T["cut"] - 0.2 or t > PH["double"]:
            return VGroup()
        g = VGroup()
        A, B, C = (tr.at(t) for tr in (self.A, self.B, self.C))
        D12, D18 = DISC[12], DISC[18]
        go = gate(t, T["cut"] - 0.1, T["cut"], r0, r1)
        # the cut: vertical then horizontal sweeps on all three (the 18 a beat later)
        for st, d, dt in ((A, 12, 0.0), (B, 12, 0.08), (C, 18, 0.16)):
            t0 = T["oneinch"] - 0.5 + dt
            pv, ph = ease((t - t0) / 1.0), ease((t - t0 - 0.75) / 1.0)
            oo = go * (1.0 if d == 18 else st["o"])
            g.add(self.grid(st, d, pv, ph, oo))
        # "edge bits included": the partial cells flash
        eb = bump(t, T["edge"] - 0.1, 1.3)
        if eb > 0:
            for st, D in ((A, D12), (B, D12), (C, D18)):
                g.add(vm(self.cells_at(D, D.partial, st), INK, 0.4 * eb, INK, 1.5, 0.8 * eb))
        # "count them": a quick wave over every cell
        cw = (t - T["countw"]) / 0.9
        if 0 < cw < 1.4:
            for st, D in ((A, D12), (B, D12), (C, D18)):
                pos = np.array([(D.cc[k][0] + D.d / 2) / D.d for k in range(D.n)])
                idx = [k for k in range(D.n) if abs(pos[k] - cw) < 0.12]
                g.add(self.tint(D, idx, st, INK, 0.35, 0.9))
        # counting tints: A by its counter, B all at once on "Two of them", C by its counter until the pour
        tA = self.v_count(t, T["each"], T["thirteen"] + 0.15, 113.1)
        hold = gate(t, -1, 0, self.end_A, self.end_A + 0.4)
        g.add(self.tint(D12, D12.upto(tA), A, ICE, o=hold))
        bo = ease((t - T["two_of"]) / 0.4) * hold
        if bo > 0:
            g.add(self.tint(D12, range(D12.n), B, ICE, o=bo))
        T0 = T["move"] + 0.35
        if t < T0:
            tC = self.v_count(t, T["watch"] + 0.4, T["fiftyfour"] + 0.15, 254.5)
            g.add(self.tint(D18, D18.upto(tC), C, AMBER, 0.2, 0.7))
            return g
        # the pour: 226 ICE tiles fly onto the 18, centre out; holes left behind
        res = self.pour(t, self.P18, [self.A, self.B], D12, self.C, D18, T0, 2.3, 0.8)
        covered = res[4]
        po = gate(t, -1, 0, r0, r1)
        pulse = 0.35 * bump(t, T["q_two"] - 0.1, 1.2)
        g.add(self.pour_group(res, ICE, po, hole_o=hold, land_glow=pulse))
        # uncovered cells of the 18 stay AMBER; once the tiles run out they glow (the left-over rim)
        un = [k for k in range(D18.n) if k not in covered and k not in self.left18]
        if un and t < T["runout"] + 0.8:
            g.add(self.tint(D18, un, C, AMBER, 0.2, 0.7))
        lo_t = T["runout"] + 0.25
        q0 = T["q_squares"] - 0.3
        lo = ease((t - lo_t) / 0.5) * (1 - ease((t - q0) / 0.25))
        if lo > 0:
            k = ease((t - T["t28"] + 0.2) / 0.4)
            pul = 0.5 + 0.5 * math.sin(4.2 * (t - T["t28"])) if t > T["t28"] else 0.0
            m = vm(self.cells_at(D18, self.left18, C), AMBER, (0.25 + 0.35 * k + 0.1 * pul) * lo, AMBER, 2.0, lo)
            g.add(soft_halo(m, AMBER, 0.12, (0.25 + 0.25 * k) * lo, 4) if k > 0 else VGroup(), m)
        # quarter: the left-over slivers fly into a quarter of a ghost 12-inch where pizza B stood
        if t > q0 - 0.5:
            qo = gate(t, q0 - 0.3, q0, r0, r1)
            ghost = VGroup(dashed_circle((XA, Y0), 6 * S, DIM, 0.55 * qo), dashed_circle((XB, Y0), 6 * S, INK, 0.7 * qo))
            g.add(ghost)
            Bst = dict(x=XB, y=Y0, m=1.0)
            fl, filled = [], set()
            for n, (src, qk) in enumerate(self.qmap):
                a = (t - (q0 + 0.7 * n / len(self.qmap))) / 0.8
                if a <= 0:
                    fl.append(self.cells_at(D18, [src], C))
                    continue
                if a >= 1:
                    filled.add(qk)
                    continue
                s0, s1 = self.cell_c(D18, src, C), self.cell_c(D12, qk, Bst)
                lift = math.sin(PI * a)
                c = s0 + (s1 - s0) * ease(a) + np.array([0, 0.6 * lift])
                fl.append(D18.rel[src] * S * (1 + 0.3 * lift) + c)
            if fl:
                g.add(vm(cat(fl), AMBER, 0.75 * qo, AMBER, 1.5, qo))
            if filled:
                fq = 0.5 + 0.35 * bump(t, T["q_plus"] - 0.1, 1.3)
                m = vm(self.cells_at(D12, sorted(filled), Bst), AMBER, fq * qo, AMBER, 1.8, qo)
                g.add(soft_halo(m, AMBER, 0.1, 0.3 * qo, 4), m)
        return g

    def v_count(self, t, t0, t1, v1):
        return v1 * ease((t - t0) / max(1e-6, t1 - t0)) if t > t0 else 0.0

    def counters(self):
        T = self.T
        cnt = self.counter
        r0 = self.reset[0]
        cnt(T["each"], T["thirteen"] + 0.15, 0, 113.1, (XA, 2.35, 0), 64, ICE, t_out=T["two_of"] + 0.55)
        cnt(T["two_of"], T["two_of"], 113.1, 113.1, (XB, 2.35, 0), 64, ICE, t_out=T["two_of"] + 0.55)
        cnt(T["two_of"] + 0.6, T["twentysix"] + 0.15, 113.1, 226.2, (-3.45, 2.35, 0), 64, ICE, t_out=T["t28"] - 0.4)
        cnt(T["watch"] + 0.4, T["fiftyfour"] + 0.15, 0, 254.5, (XC, 3.1, 0), 64, AMBER, t_out=T["t28"] - 0.3)

    def l_tiles_text(self):
        """Readouts for the tile pile (above the pizzas, out of the caption band)."""
        t, T = self.t(), self.T
        g = VGroup()
        # 254 - 226 = 28 on "Twenty-eight", then "= 2 x 12" + 1/4"
        o = gate(t, T["t28"] - 0.3, T["t28"], T["q_so"] - 0.2, T["q_so"] + 0.1)
        if o > 0:
            g.add(row(t, [("254", AMBER, T["t28"] - 0.25), ("−", INK, T["t28"] - 0.15), ("226", ICE, T["t28"] - 0.1),
                          ("=", INK, T["t28"]), ("28", AMBER, T["t28"] + 0.05)], XC, 3.1, 56, o=o))
        o2 = gate(t, T["q_two"] - 0.3, T["q_two"], self.reset[0], self.reset[1])
        if o2 > 0:
            g.add(row(t, [('2 × 12"', ICE, T["q_two"] - 0.1), ("+", INK, T["q_plus"]), ("¼", AMBER, T["q_plus"] + 0.15)],
                      XC, 3.1, 60, o=o2))
            # the quarter's caption, on the ghost
        o3 = gate(t, T["quarter"] - 0.1, T["quarter"] + 0.2, self.reset[0], self.reset[1])
        if o3 > 0:
            g.add(label('¼ of a 12"', (XB, 2.35), 40, AMBER, o3))
        # wonder: the width tapes (ICE across the two 12s, AMBER across the 18), then side by side
        tw = T["w_width"] - 0.2
        wo = gate(t, tw - 0.2, tw, PH["double"] - 0.6, PH["double"] - 0.2)
        if wo > 0:
            k = ease((t - tw) / 0.8)
            y1 = -1.75
            g.add(arrow2((XA - 1.62, y1), (XA - 1.62 + (3.24 + 3.4) * k, y1), ICE, wo, 4))
            g.add(pill(label("24 in", (-3.45, y1 - 0.42), 36, ICE, wo * k), wo * k))
            k2 = ease((t - T["w_eighteen"] + 0.1) / 0.6)
            if k2 > 0:
                y2 = -2.5
                g.add(arrow2((XC - 2.43, y2), (XC - 2.43 + 4.86 * k2, y2), AMBER, wo, 4))
                g.add(pill(label("18 in", (XC, y2 - 0.38), 36, AMBER, wo * k2), wo * k2))
            ex = bump(t, T["extra"] - 0.1, 1.5)
            if ex > 0:
                m = vm(self.cells_at(DISC[18], self.left18, self.C.at(t)), AMBER, 0.55 * ex, AMBER, 2, ex)
                g.add(soft_halo(m, AMBER, 0.14, 0.4 * ex, 4), m)
        return g

    # ============================================================ crackers: double / triple / secret
    def cracker(self, c, s, o, lift=0.0, sy=None) -> VGroup:
        """A square cracker (golden, baked rim, docking holes); sy: a different height (the eye's guess)."""
        if o <= 0 or s <= 0.01:
            return VGroup()
        sy = s if sy is None else sy
        x, y = c
        sc = 1 + 0.08 * lift
        W, H = s * sc, sy * sc
        rr = min(0.1 * min(s, sy), 0.12)
        g = VGroup()
        g.add(RoundedRectangle(corner_radius=rr, width=W, height=H).move_to([x + 0.05 + 0.12 * lift, y - 0.08 - 0.2 * lift, 0])
              .set_fill(BLACK, 0.4 * o * (1 - 0.35 * lift)).set_stroke(width=0))
        g.add(RoundedRectangle(corner_radius=rr, width=W, height=H).move_to([x, y, 0]).set_fill(CRACK, o).set_stroke(CRACK_D, 3, o))
        g.add(RoundedRectangle(corner_radius=rr * 0.8, width=W - 0.16 * min(W, H), height=H - 0.16 * min(W, H)).move_to([x, y, 0])
              .set_fill(opacity=0).set_stroke("#F5CF86", 1.6, 0.55 * o))
        nx, ny = max(1, round(3 * s / U)), max(1, round(3 * sy / U))
        hx = (np.arange(nx) + 0.5) / nx - 0.5
        hy = (np.arange(ny) + 0.5) / ny - 0.5
        r = 0.028 * U * sc
        holes = cat([CIRC * r + (x + u * W * 0.82, y + v * H * 0.82) for u in hx for v in hy])
        g.add(vm(holes, CRACK_H, 0.9 * o))
        return g

    def frame_box(self, c, s, o, color=INK, sy=None) -> VGroup:
        sy = s if sy is None else sy
        if o <= 0:
            return VGroup()
        r = RoundedRectangle(corner_radius=0.08, width=s, height=sy).move_to([c[0], c[1], 0])
        return VGroup(r.copy().set_fill(SHADE, 0.35 * o).set_stroke(width=0), r.set_fill(opacity=0).set_stroke(color, 2.5, 0.75 * o))

    def drop(self, t, t0, c, dur=0.38):
        """A cracker dropped in: falls from above (gravity ease), a little lift shadow, lands on c."""
        a = (t - t0) / dur
        if a <= 0:
            return None
        a = min(1.0, a)
        y = c[1] + 1.8 * (1 - a * a)
        return (c[0], y), 1 - a, min(1.0, a * 3)

    def l_crackers(self):
        t, T = self.t(), self.T
        ao = gate(t, T["start"] - 0.2, T["start"] + 0.2, T["quick"] - 0.3, T["quick"] + 0.2)
        if ao <= 0:
            return VGroup()
        g = VGroup()
        # the reference cracker (stays on the left the whole time)
        x = -4.4 - 4.0 * (1 - ease((t - T["start"] - 0.1) / 0.8))
        g.add(self.cracker((x, 0.6), U, ao))
        g.add(label("1 cracker", (-4.4, 0.6 - U / 2 - 0.35), 30, DIM, ao * ease((t - T["start"] - 0.9) / 0.4), font=MONO))
        # double: grows from the reference, becomes an empty frame, four crackers fill it
        FD = np.array([0.3, 0.45])
        do = gate(t, T["twice"] - 0.2, T["twice"], T["three"] - 0.3, T["three"] + 0.1) * ao
        if do > 0:
            k = ease((t - T["twice"]) / 0.8)
            c = np.array([-4.4, 0.6]) + (FD - np.array([-4.4, 0.6])) * k
            solid = 1 - ease((t - T["howmany"] + 0.1) / 0.45)
            if solid > 0:
                g.add(self.cracker(c, U * (1 + k), do * solid))
            fo = ease((t - T["howmany"] + 0.1) / 0.45) * do
            g.add(self.frame_box(FD, 2 * U, fo))
            gh = gate(t, T["howmany"] + 0.3, T["howmany"] + 0.7, T["not2"] - 0.3, T["not2"]) * do
            if gh > 0:
                bob = 0.12 * math.sin(3.0 * t)
                gc = FD + np.array([-U / 2, U / 2 + 0.35 + bob])
                r = RoundedRectangle(corner_radius=0.1, width=U, height=U).move_to([gc[0], gc[1], 0])
                g.add(DashedVMobject(r.set_stroke(CRACK, 3, gh), num_dashes=24))
                g.add(label("?", (gc[0], gc[1]), 60, CRACK, gh))
            cells = [(0, 0), (1, 0), (0, 1), (1, 1)]
            times = [T["not2"] - 0.15, T["not2"], T["four"] - 0.3, T["four"] - 0.18]
            n_land = 0
            for (i, j), t0 in zip(cells, times):
                st = self.drop(t, t0, FD + np.array([(i - 0.5) * U, (j - 0.5) * U]))
                if st:
                    n_land += st[2] >= 1 and (t - t0) > 0.38
                    g.add(self.cracker(st[0], U * 0.97, do * st[2], st[1]))
            gap = gate(t, T["not2"] + 0.35, T["not2"] + 0.6, T["four"] - 0.25, T["four"]) * do
            if gap > 0:
                r = RoundedRectangle(corner_radius=0.08, width=2 * U, height=U).move_to([FD[0], FD[1] + U / 2, 0])
                g.add(r.set_fill(ROSE, 0.12 * gap).set_stroke(ROSE, 3.5, gap))
                g.add(label("empty", (FD[0], FD[1] + U / 2), 34, ROSE, gap, font=MONO))
            if t > T["four"]:
                fo4 = ease((t - T["four"]) / 0.3) * do
                g.add(lit(label("4", (FD[0], FD[1] + U + 0.55), 80, AMBER, fo4), AMBER, 0.2, 0.3 * fo4))
            # width (x2) and height (x2) arrows
            wa = ease((t - T["twice"] - 0.6) / 0.4) * do
            bright = 1 + 0.6 * bump(t, T["twice2"] - 0.1, 0.9)
            yb = FD[1] - U - 0.3
            g.add(arrow2((FD[0] - U, yb), (FD[0] + U, yb), INK, min(1, wa * 0.8 * bright), 3))
            g.add(label("× 2", (FD[0], yb - 0.36), 36, INK, wa))
            ha = ease((t - T["twice3"]) / 0.6) * do
            if ha > 0:
                xr = FD[0] + U + 0.3
                g.add(arrow2((xr, FD[1] - U), (xr, FD[1] - U + 2 * U * ha), INK, do, 3))
                g.add(label("× 2", (xr + 0.25, FD[1]), 36, INK, ha, "l"))
        # triple: a 3x frame, crackers drop row by row, counter 1..9, "3 x 3 = 9"
        FT = np.array([1.0, 0.55])
        to = gate(t, T["three"] - 0.1, T["three"] + 0.3, T["secret"] + 0.3, T["secret"] + 0.8) * ao
        if to > 0:
            g.add(self.frame_box(FT, 3 * U, to))
            n_land = 0
            for r_ in range(3):
                for c_ in range(3):
                    t0 = T["rows"] - 0.25 + 0.42 * r_ + 0.09 * c_
                    st = self.drop(t, t0, FT + np.array([(c_ - 1) * U, (r_ - 1) * U]))
                    if st:
                        if t - t0 >= 0.38:
                            n_land += 1
                        glowk = 0.25 * bump(t, T["floor"] - 0.1, 1.2)
                        g.add(self.cracker(st[0], U * 0.97, to * st[2], st[1] + glowk))
            if n_land:
                g.add(lit(label(str(n_land), (FT[0], FT[1] + 1.5 * U + 0.5), 72, AMBER, to), AMBER, 0.2, 0.3 * to))
            wa = ease((t - T["three"] - 0.9) / 0.4) * to
            yb = FT[1] - 1.5 * U - 0.3
            bright = 1 + 0.6 * bump(t, T["t_width"] - 0.1, 1.0)
            g.add(arrow2((FT[0] - 1.5 * U, yb), (FT[0] + 1.5 * U, yb), INK, min(1, 0.8 * wa * bright), 3))
            g.add(label("× 3", (FT[0], yb - 0.36), 36, INK, wa))
            ha = ease((t - T["floor"] - 0.7) / 0.7) * to
            if ha > 0:
                xr = FT[0] + 1.5 * U + 0.3
                g.add(arrow2((xr, FT[1] - 1.5 * U), (xr, FT[1] - 1.5 * U + 3 * U * ha), INK, to, 3))
                g.add(label("× 3", (xr + 0.25, FT[1]), 36, INK, ha, "l"))
            eq = ease((t - T["t3x3"] + 0.25) / 0.35) * to
            if eq > 0:
                g.add(row(t, [("3 × 3", INK, T["t3x3"] - 0.25), ("=", INK, T["t3x3"] - 0.1), ("9", AMBER, T["t3x3"])],
                          5.75, FT[1] + 1.05, 60, o=to))
        # secret: one cracker that grows 1x -> 3x; the eye's guess (3 wide, 1 tall) vs the real square
        so = gate(t, T["secret"] + 0.1, T["secret"] + 0.6, T["quick"] - 0.3, T["quick"] + 0.1) * ao
        if so > 0:
            BL = FT - 1.5 * U
            ts = T["area"]
            s = 3 * U
            s = s + (U - s) * ease((t - ts + 0.5) / 0.6)
            s = s + (3 * U - s) * ease((t - ts - 0.4) / 1.9)
            s = s + (U - s) * ease((t - T["your"] + 0.4) / 0.4)
            tp = T["s_pizza"] + 0.1
            guess = gate(t, T["your"] + 0.3, T["your"] + 1.3, T["quick"] - 0.3, T["quick"])
            if t < T["your"] + 0.3:
                W_, H_ = s, s
            elif t < tp:          # the eye only follows the width: 3 wide, still 1 tall
                W_, H_ = U + 2 * U * ease((t - T["your"] - 0.3) / 1.0), U
            else:                 # the real thing grows in both directions
                W_, H_ = 3 * U, U + 2 * U * ease((t - tp) / 1.3)
            g.add(self.cracker((BL[0] + W_ / 2, BL[1] + H_ / 2), W_, so, sy=H_))
            if guess > 0:
                r = RoundedRectangle(corner_radius=0.06, width=3 * U, height=U).move_to([BL[0] + 1.5 * U, BL[1] + U / 2, 0])
                g.add(DashedVMobject(r.set_stroke(ROSE, 3.5, guess * so), num_dashes=40))
                lo = guess * so * ease((t - T["your"] - 1.0) / 0.4) * (1 - ease((t - tp) / 0.4))
                if lo > 0:
                    g.add(label("what the eye sees", (BL[0] + 1.5 * U, BL[1] + U + 0.3), 30, ROSE, lo, font=MONO))
            eye = T["your"] - 0.1 < t < tp
            wcol = AMBER if T["your"] - 0.1 < t < tp + 1.6 else INK
            vcol = DIM if eye else (AMBER if t > tp else INK)
            yb, xr = BL[1] - 0.3, BL[0] + W_ + 0.3
            g.add(arrow2((BL[0], yb), (BL[0] + W_, yb), wcol, so, 3.5))
            g.add(label("width", (BL[0] + W_ / 2, yb - 0.34), 32, wcol, so, font=MONO))
            g.add(arrow2((xr, BL[1]), (xr, BL[1] + H_), vcol, so, 3.5))
            g.add(label("× width", (xr + 0.2, BL[1] + H_ / 2), 32, vcol, so, "l", font=MONO))
            ao2 = gate(t, T["area"] - 0.1, T["area"] + 0.3, T["quick"] - 0.3, T["quick"])
            if ao2 > 0:
                g.add(row(t, [("AREA", AMBER, T["area"]), ("=", INK, T["area"] + 0.3), ("WIDTH", INK, w("secret", "width")),
                              ("×", INK, w("secret", "times")), ("WIDTH", INK, w("secret", "width", 2))], 0.6, 3.3, 46, o=ao2 * so))
        return g

    # ============================================================ test: 16-inch vs 8-inch
    def l_test(self):
        t, T = self.t(), self.T
        to = gate(t, T["quick"] - 0.2, T["quick"] + 0.2, T["b_square"] - 1.4, T["b_square"] - 0.9)
        if to <= 0:
            return VGroup()
        g = VGroup()
        D8, D16 = DISC[8], DISC[16]
        Cst = self.C.at(t)
        # rims: ICE on the 8s ("eight-inch"), AMBER on the 16 ("sixteen-inch")
        for i, tr in enumerate(self.E):
            st = tr.at(t)
            if st["o"] > 0 and abs(st["x"]) < 9:
                b = bump(t, T["eight_in"] - 0.1, 1.0) if i < 2 else bump(t, T["e_four"], 1.0)
                if b > 0:
                    g.add(Circle(radius=4 * S + 0.06).move_to([st["x"], st["y"], 0]).set_stroke(ICE, 6, b * to))
        b = bump(t, T["sixteen"] - 0.1, 1.0)
        if b > 0:
            g.add(Circle(radius=8 * S + 0.06).move_to([Cst["x"], Cst["y"], 0]).set_stroke(AMBER, 6, b * to))
        # the 16's cells as AMBER empties; the 8s' cells tinted ICE
        eo = ease((t - T["sixteen"] - 0.2) / 0.5) * to
        T1, T2 = T["sixteen"] + 1.0, T["e_four"] + 0.45
        first = self.pour(t, self.P16[:2 * D8.n], self.E, D8, self.C, D16, T1, 1.3, 0.75)
        second = self.pour(t, [(s, k, b_) for s, k, b_ in self.P16[2 * D8.n:]], self.E, D8, self.C, D16, T2, 1.2, 0.75)
        covered = first[4] | second[4]
        if eo > 0:
            un = [k for k in range(D16.n) if k not in covered]
            g.add(self.tint(D16, un, Cst, AMBER, 0.08, 0.55, eo, 1.2))
        for i, tr in enumerate(self.E):
            st = tr.at(t)
            if st["o"] > 0.01 and abs(st["x"]) < 9:
                ti = T["eight_in"] if i < 2 else T["e_four"] + 0.1
                g.add(self.tint(D8, range(D8.n), st, ICE, 0.2, 0.7, ease((t - ti) / 0.4) * st["o"] * to))
        for res in (first, second):
            g.add(self.pour_group(res, ICE, to))
        # readouts: half covered after two; "4 x 8' = 16"' on "takes four"
        ho = gate(t, T1 + 1.9, T1 + 2.3, T["e_four"] - 0.1, T["e_four"] + 0.2) * to
        if ho > 0:
            g.add(pill(label("2 of them: half", (Cst["x"], 2.85), 40, ROSE, ho), ho))
        ko = ease((t - T["takes"]) / 0.4) * to
        if ko > 0:
            g.add(row(t, [('4 × 8"', ICE, T["takes"]), ("=", INK, T["takes"] + 0.15), ('16"', AMBER, T["takes"] + 0.3)],
                      Cst["x"], 2.85, 56, o=to))
        return g

    # ============================================================ boxes, 6-inch blocks, the reveal
    def box_geom(self, st):
        return st["x"], st["y"], st["d"] * S * st["m"]

    def block_c(self, st, d, i, j):
        x, y, side = self.box_geom(st)
        b = 6 * S * st["m"]
        return np.array([x - side / 2 + (i + 0.5) * b, y - side / 2 + (j + 0.5) * b])

    def boxes_on(self, t):
        T = self.T
        return gate(t, T["put"] - 0.1, T["put"] + 0.7, PH["counter"] + 0.1, PH["counter"] + 0.7)

    def l_boxes(self):
        """Per pizza: the kraft box just under its image, the corner shade just over it (so A can fly onto C)."""
        for tr, zi in ((self.C, -6.0), (self.B, -5.5), (self.A, -5.0)):
            self.layer(lambda tr=tr: self.box_draw(tr), zi - 0.1)
            self.layer(lambda tr=tr: self.corner_draw(tr), zi + 0.1)

    def box_draw(self, tr):
        t = self.t()
        bo = self.boxes_on(t)
        if bo <= 0:
            return VGroup()
        st = tr.at(t)
        x, y, side = self.box_geom(st)
        k = ease((t - self.T["put"] + 0.1) / 0.8)
        side *= 1.08 - 0.08 * k
        sq = Square(side_length=side).move_to([x, y, 0])
        g = VGroup(sq.copy().shift([0.06, -0.1, 0]).set_fill(BLACK, 0.45 * bo).set_stroke(width=0),
                   sq.copy().set_fill(KRAFT, bo).set_stroke(KRAFT_D, 4, bo),
                   Square(side_length=side - 0.16).move_to([x, y, 0]).set_fill(opacity=0).set_stroke(KRAFT_D, 1.4, 0.6 * bo))
        return g

    def corner_draw(self, tr):
        t, T = self.t(), self.T
        bo = self.boxes_on(t)
        co = gate(t, T["round"] - 0.1, T["round"] + 0.6, T["just"] + 1.0, T["just"] + 1.6)
        co = max(co, 0.9 * bump(t, T["r_same"] - 0.1, 1.6))
        if bo <= 0 or co <= 0:
            return VGroup()
        st = tr.at(t)
        x, y, side = self.box_geom(st)
        r = side / 2
        g = VGroup()
        arc = [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, PI / 2, 18)]
        base = np.array(arc + [(r, r)])
        for q in range(4):
            c, s_ = math.cos(q * PI / 2), math.sin(q * PI / 2)
            P = base @ np.array([[c, s_], [-s_, c]]) + (x, y)
            g.add(vm(quads(P), SHADE, 0.62 * co * bo, ROSE, 0, 0))
        return g

    def l_blocks(self):
        t, T = self.t(), self.T
        bo = self.boxes_on(t)
        if bo <= 0:
            return VGroup()
        g = VGroup()
        sts = {"A": self.A.at(t), "B": self.B.at(t), "C": self.C.at(t)}
        # "same share": the 12-inch box, blown up 1.5x on top of the 18-inch, matches it exactly
        so = gate(t, T["just"] - 0.2, T["just"] + 0.2, PH["blocks"] - 0.2, PH["blocks"] + 0.2)
        if so > 0:
            g.add(pill(label("≈ 79% of its box", (0.0, 3.35), 44, INK, so), so))
        # rulers along the top edges: 6-inch steps
        ro = gate(t, T["sixinch"] - 0.2, T["sixinch"] + 0.3, T["b_12box"] - 0.3, T["b_12box"] + 0.1) * bo
        for key, n, col, tc in (("A", 2, ICE, T["b_twelve"]), ("B", 2, ICE, T["b_twelve"]), ("C", 3, AMBER, T["b_eighteen"])):
            if ro <= 0:
                break
            x, y, side = self.box_geom(sts[key])
            yt = y + side / 2 + 0.13
            c = col if t > tc - 0.1 else INK
            hi = 1 + 0.8 * bump(t, tc - 0.1, 1.0)
            pts = [x - side / 2 + side * k / n for k in range(n + 1)]
            g.add(Line([pts[0], yt, 0], [pts[-1], yt, 0]).set_stroke(c, 3, min(1, 0.8 * ro * hi)))
            for px in pts:
                g.add(Line([px, yt - 0.09, 0], [px, yt + 0.09, 0]).set_stroke(c, 3, ro))
            for k in range(n):
                g.add(label('6"', ((pts[k] + pts[k + 1]) / 2, yt + 0.22), 26, c, ro))
        # blocks: 2x2 ICE on each 12-inch box, 3x3 AMBER on the 18
        b6 = 6 * S * 0.92
        lone = (2, 2)
        for key, n, col, t0, dt in (("A", 2, ICE, T["b_four"] - 0.85, 0.27), ("B", 2, ICE, T["b_four"] + 0.3, 0.12),
                                     ("C", 3, AMBER, T["b_nine"] - 0.9, 0.11)):
            order = [(i, j) for j in range(n - 1, -1, -1) for i in range(n)]
            for kk, (i, j) in enumerate(order):
                tk = t0 + dt * kk
                a = ease((t - tk) / 0.25) * bo
                if a <= 0:
                    continue
                if key != "C":
                    idx = (0 if key == "A" else 4) + [(0, 0), (1, 0), (0, 1), (1, 1)].index((i, j))
                    c = self.fly_block(t, idx, sts[key], (i, j), sts["C"])
                else:
                    c = self.block_c(sts["C"], 18, i, j)
                sc = 1.12 - 0.12 * ease((t - tk) / 0.3)
                sq = RoundedRectangle(corner_radius=0.08, width=b6 * sc, height=b6 * sc).move_to([c[0], c[1], 0])
                if key == "C" and (i, j) == lone and t > T["r_against"] - 0.05:
                    pul = 0.5 + 0.5 * math.sin(4 * (t - T["r_against"]))
                    sq.set_fill(AMBER, (0.45 + 0.2 * pul) * a).set_stroke(AMBER, 5, a)
                    g.add(soft_halo(sq, AMBER, 0.25, 0.45 * a, 5), sq)
                else:
                    fo = 0.3 if key == "C" else (0.3 + 0.35 * ease((t - T["r_eight"] + 1.2) / 0.5))
                    g.add(sq.set_fill(col, fo * a).set_stroke(col, 3.5, a))
        # counts, "4 + 4", "9", then "8 < 9" -> "NINE BEATS EIGHT"
        lo = gate(t, T["b_four"], T["b_four"] + 0.2, T["r_eight"] - 0.9, T["r_eight"] - 0.6) * bo
        if lo > 0:
            p1 = 1 + 0.25 * bump(t, T["r_four1"] - 0.05, 0.5)
            p2 = 1 + 0.25 * bump(t, T["r_four2"] - 0.05, 0.5)
            g.add(label("4", (XA, 2.6), int(64 * p1), ICE, lo))
            g.add(label("4", (XB, 2.6), int(64 * p2), ICE, lo * ease((t - T["b_four"] - 0.7) / 0.3)))
            g.add(label("+", (-3.45, 2.6), 56, INK, lo * ease((t - T["r_plus"]) / 0.3)))
            if t > T["b_nine"]:
                p3 = 1 + 0.25 * bump(t, T["r_nine"] - 0.05, 0.5)
                g.add(label("9", (XC, 3.45), int(64 * p3), AMBER, lo * ease((t - T["b_nine"]) / 0.3)))
        eo = gate(t, T["r_eight"] - 0.1, T["r_eight"] + 0.2, T["r_nine3"] - 0.2, T["r_nine3"] + 0.1) * bo
        if eo > 0:
            g.add(row(t, [("8", ICE, T["r_eight"]), ("<", INK, T["r_against"]), ("9", AMBER, T["r_nine2"])], 0.6, 3.45, 88, o=eo))
        no = gate(t, T["r_nine3"] - 0.1, T["r_nine3"] + 0.25, PH["counter"] + 0.1, PH["counter"] + 0.6) * bo
        if no > 0:
            m = label("NINE BEATS EIGHT", (0.6, 3.35), 60, AMBER, no, font=MONO)
            g.add(lit(pill(m, no), AMBER, 0.15, 0.25 * no))
        npi = gate(t, T["r_no"], T["r_no"] + 0.3, PH["counter"] + 0.1, PH["counter"] + 0.6) * bo
        if npi > 0:
            g.add(label("no π, no calculator", (2.0, 3.3), 30, INK, 0.7 * npi, align="l", font=MONO))
        return g

    def fly_block(self, t, idx, st_src, ij, stC):
        """The 8 small blocks fly onto the big box's cells (self.dest), one each, landing just before 'against'."""
        T = self.T
        src = self.block_c(st_src, 12, *ij)
        t0 = T["r_against"] - 1.45 + 0.1 * idx
        a = (t - t0) / 0.55
        if a <= 0:
            return src
        dst = self.block_c(stC, 18, *self.dest[idx])
        if a >= 1:
            return dst
        return src + (dst - src) * ease(a) + np.array([0, 0.6 * math.sin(PI * a)])

    # ============================================================ counter card
    def card_y(self, t, t_in, t_out, y0=0.45):
        return y0 - 7 * (1 - ease((t - t_in) / 0.7)) - 7 * ease((t - t_out) / 0.6)

    def card_panel(self, cy, w_, h_, o=1.0) -> VGroup:
        r = RoundedRectangle(corner_radius=0.22, width=w_, height=h_).move_to([0, cy, 0])
        return VGroup(r.copy().shift([0.08, -0.14, 0]).set_fill(BLACK, 0.5 * o).set_stroke(width=0),
                      r.set_fill("#131A26", 0.96 * o).set_stroke("#2C3648", 2, o))

    def l_counter_card(self):
        t, T = self.t(), self.T
        t_in, t_out = PH["counter"] + 0.1, PH["fourteen"] - 0.3
        if not (t_in - 0.1 < t < t_out + 0.7):
            return VGroup()
        cy = self.card_y(t, t_in, t_out)
        dy = cy - 0.45
        g = VGroup(self.card_panel(cy, 8.2, 4.8))
        g.add(label("SQUARE\u2002EACH\u2002WIDTH", (0, 2.3 + dy), 34, DIM, ease((t - T["c_square"]) / 0.3), font=MONO))
        dim288 = lambda tt: (1 - 0.55 * ease((tt - T["bigger"]) / 0.4), 1.0)
        big324 = lambda tt: (1.0, 1 + 0.12 * ease((tt - T["bigger"]) / 0.4))
        xr = 1.9
        g.add(row(t, [("12", ICE, T["c_12"]), ("×", INK, T["c_12"] + 0.2), ("12", ICE, T["c_12b"]), ("=", INK, T["c_144"] - 0.5),
                      (("n", 0, 144, "{:.0f}"), ICE, T["c_144"] - 0.45, T["c_144"] + 0.1)], xr, 1.35 + dy, 66, "r"))
        g.add(row(t, [("× 2", ICE, T["c_two"]), ("=", INK, T["c_two2"] - 0.1),
                      (("n", 144, 288, "{:.0f}"), ICE, T["c_two2"], T["c_288"] + 0.15, dim288)], xr, 0.35 + dy, 66, "r"))
        g.add(row(t, [("18", AMBER, T["c_18"]), ("×", INK, T["c_18"] + 0.35), ("18", AMBER, T["c_18b"]), ("=", INK, T["c_324"] - 0.35),
                      (("n", 0, 324, "{:.0f}"), AMBER, T["c_324"] - 0.3, T["c_324"] + 0.15, big324)], xr, -0.75 + dy, 66, "r"))
        mo = ease((t - T["c_more"]) / 0.3)
        if mo > 0:
            g.add(label("MORE PIZZA", (xr - 0.75, -1.55 + dy), 32, AMBER, mo, font=MONO))
        return g

    def l_overlay(self):
        """Dims the table under the counter and menu cards."""
        t, T = self.t(), self.T
        o = max(gate(t, PH["counter"], PH["counter"] + 0.6, PH["fourteen"] - 0.3, PH["fourteen"] + 0.3),
                gate(t, PH["menu"] + 0.1, PH["menu"] + 0.7, T["back"] - 1.4, T["back"] - 0.8))
        if o <= 0:
            return VGroup()
        return Rectangle(width=2 * PLX, height=2 * PLY).set_fill(SHADE, 0.5 * o).set_stroke(width=0)

    # ============================================================ ten vs fourteen
    def l_fourteen(self):
        t, T = self.t(), self.T
        fo = gate(t, T["f_ten"], T["f_ten"] + 0.3, T["gap"] - 2.2, T["gap"] - 1.7)
        if fo <= 0:
            return VGroup()
        g = VGroup()
        A, B, C = (tr.at(t) for tr in (self.A, self.B, self.C))
        g.add(row(t, [("10 × 10", ICE, T["f_ten2"]), ("=", INK, T["f_100"] - 0.3),
                      (("n", 0, 100, "{:.0f}"), ICE, T["f_100"] - 0.25, T["f_100"] + 0.2)], -3.45, 2.3, 56, o=fo))
        g.add(row(t, [("14 × 14", AMBER, T["f_14b"]), ("=", INK, T["f_196"] - 0.5),
                      (("n", 0, 196, "{:.0f}"), AMBER, T["f_196"] - 0.45, T["f_196"] + 0.15)], XC, 2.65, 56,
                  o=fo * (1 - ease((t - T["f_holds"] - 0.3) / 0.3))))
        D10, D14 = DISC[10], DISC[14]
        go = ease((t - T["f_one"] + 0.4) / 0.4) * fo
        if go > 0:
            for st, d in ((A, 10), (B, 10), (C, 14)):
                g.add(self.grid(st, d, 1.0, 1.0, go * 0.8))
            T0 = T["f_one"] + 0.3
            res = self.pour(t, self.P14, [self.A, self.B], D10, self.C, D14, T0, 1.3, 0.7,
                            over_at=lambda i: np.array([5.95 + 0.32 * (i % 3), -1.75 - 0.32 * (i // 3)]))
            un = [k for k in range(D14.n) if k not in res[4]]
            g.add(self.tint(D14, un, C, AMBER, 0.1, 0.6, go, 1.2))
            for st in (A, B):
                g.add(self.tint(D10, range(D10.n), st, ICE, 0.2, 0.7, go))
            g.add(self.pour_group(res, ICE, fo))
            ko = ease((t - T["f_holds"] - 0.6) / 0.4) * fo
            if ko > 0:
                g.add(pill(row(t, [('14"', AMBER, T["f_holds"] + 0.6), ("≈", INK, T["f_holds"] + 0.7), ('2 × 10"', ICE, T["f_holds"] + 0.8)],
                               XC, 2.65, 52, o=fo), ko))
        return g

    # ============================================================ crust + toppings
    def l_crust(self):
        t, T = self.t(), self.T
        co = gate(t, T["rim"] - 0.4, T["rim"] - 0.1, PH["shrink"] - 0.2, PH["shrink"] + 0.4)
        if co <= 0:
            return VGroup()
        g = VGroup()
        k = ease((t - T["rim"] + 0.3) / 1.1)
        dark = ease((t - T["count_only"]) / 0.6)
        for tr in (self.A, self.B, self.C):
            st = tr.at(t)
            r = st["d"] / 2 * S
            c = (st["x"], st["y"])
            g.add(ring(c, r - S, r, ROSE, 0.42 * co * (1 - dark), 1.5, co * (1 - dark), TAU * k))
            if dark > 0:
                g.add(ring(c, r - S, r, SHADE, 0.66 * co * dark, 1.5, 0.4 * co * dark))
        mo = ease((t - w("crust", "rim") + 0.1) / 0.4) * co * (1 - dark)
        if mo > 0:
            x1 = XC - 9 * S       # on the 18's left rim, the label in the gap beside it
            g.add(arrow2((x1, Y0), (x1 + S, Y0), WHITE, mo, 3, 0.07))
            g.add(pill(label("1 in", (x1 - 0.55, Y0 + 0.42), 30, ROSE, mo), mo))
        # toppings: crust shares, then topping-only counts
        po = gate(t, T["thirty"] - 0.2, T["thirty"] + 0.1, T["count_only"] - 0.3, T["count_only"])
        if po > 0:
            g.add(pill(label("≈ 30% crust", (-3.45, 2.35), 40, ROSE, po), po))
            p2 = ease((t - T["t_eighteen"]) / 0.3) * po
            g.add(pill(label("≈ 21% crust", (XC, 3.15), 40, ROSE, p2), p2))
        qo = gate(t, T["toppings"] - 0.2, T["toppings"], PH["shrink"] - 0.2, PH["shrink"] + 0.3)
        if qo > 0:
            t1 = T["toppings"]
            sm = 1 - ease((t - t1 - 1.2) / 0.3)
            for x in (XA, XB):
                if sm > 0:
                    g.add(label(f"{78.54 * ease((t - t1) / 0.6):.0f}", (x, 2.35), 60, ICE, qo * sm))
            if t > t1 + 1.1:
                g.add(label(f"{78.54 + 78.54 * ease((t - t1 - 1.2) / 0.5):.0f}", (-3.45, 2.35), 64, ICE, qo))
            tb = T["toppings"] + 1.4
            if t > tb - 0.3:
                v = 201.06 * ease((t - tb) / 0.5)
                g.add(label(f"{v:.0f}", (XC, 3.15), 64, AMBER, qo * ease((t - tb + 0.3) / 0.3)))
            ro = ease((t - T["t_quarter"] + 0.6) / 0.4) * qo
            if ro > 0:
                m = label("+28%", (0.55, 2.9), 72, AMBER, ro)
                g.add(lit(m, AMBER, 0.2, 0.3 * ro))
        return g

    # ============================================================ shrink
    def l_shrink(self):
        t, T = self.t(), self.T
        so = gate(t, T["quietly"] - 0.4, T["quietly"], PH["eye"] - 0.4, PH["eye"])
        if so <= 0:
            return VGroup()
        g = VGroup()
        st = self.A.at(t)
        k = S * st["m"]
        c = (st["x"], st["y"])
        r12, rc = 6 * k, st["d"] / 2 * k
        g.add(dashed_circle(c, r12, INK, 0.7 * so, 3))
        if r12 - rc > 0.005:
            pk = 0.25 * bump(t, T["sh_pizza"] - 0.1, 1.2)
            g.add(ring(c, rc, r12, ROSE, (0.45 + pk) * so, 2, so))
        g.add(label('12"', (c[0] - r12 * 0.8, c[1] + r12 * 0.85), 34, DIM, so))
        g.add(label('11"', (c[0] + r12 * 0.8, c[1] + r12 * 0.85), 34, ICE, so * ease((t - T["quietly"] - 1.0) / 0.4)))
        x0, L, hh = 2.9, 2.4, 0.3
        for yb, name, t0, frac, txt in ((1.3, "WIDTH", T["sh_width"], 11 / 12, "−8%"), (-0.15, "PIZZA", T["sh_pizza"], 121 / 144, "−16%")):
            a = ease((t - t0 + 0.3) / 0.3) * so
            if a <= 0:
                continue
            kk = ease((t - t0 - 0.1) / 0.9)
            f = 1 - (1 - frac) * kk
            g.add(label(name, (x0, yb + 0.42), 28, DIM, a, "l", MONO))
            g.add(Rectangle(width=L * f, height=hh).move_to([x0 + L * f / 2, yb, 0]).set_fill(ICE, 0.8 * a).set_stroke(width=0))
            if kk > 0:
                g.add(Rectangle(width=L * (1 - f), height=hh).move_to([x0 + L * f + L * (1 - f) / 2, yb, 0]).set_fill(ROSE, 0.85 * a).set_stroke(width=0))
            g.add(Rectangle(width=L, height=hh).move_to([x0 + L / 2, yb, 0]).set_fill(opacity=0).set_stroke(INK, 1.5, 0.5 * a))
            g.add(label(txt, (x0 + L + 0.2, yb), 40, ROSE, a * ease((t - t0 - 0.9) / 0.3), "l"))
        return g

    # ============================================================ eye
    def l_eye(self):
        t, T = self.t(), self.T
        eo = gate(t, T["one_dir"] - 0.3, T["one_dir"], PH["notquite"] - 0.4, PH["notquite"])
        if eo <= 0:
            return VGroup()
        g = VGroup()
        k = ease((t - T["one_dir"]) / 0.6)
        for tr, col in ((self.A, ICE), (self.C, AMBER)):
            st = tr.at(t)
            r = st["d"] / 2 * S
            x, y = st["x"], st["y"]
            g.add(arrow2((x - r * k, y), (x + r * k, y), col, eo, 5, 0.12))
            if col == ICE:
                g.add(arrow2((x, y - r), (x, y + r), DIM, 0.35 * eo, 2.5))
        st = self.C.at(t)
        r = 9 * S
        x, y = st["x"], st["y"]
        va = ease((t - T["adjust"] + 0.2) / 0.5)
        vh = 2 * r * (0.62 * va - 0.07 * ease((t - T["adjust"] - 0.4) / 0.5))
        g.add(arrow2((x, y - r), (x, y + r), DIM, 0.35 * eo, 2.5))
        if va > 0:
            g.add(arrow2((x, y - r), (x, y - r + vh), ROSE, eo, 5, 0.12))
        lo = ease((t - T["e_width"] + 0.2) / 0.4) * eo
        if lo > 0:
            g.add(pill(label("looks 1.5× wider", (-0.4, 3.05), 40, AMBER, lo), lo))
        l2 = ease((t - T["adjust"] - 0.5) / 0.4) * eo
        if l2 > 0:
            g.add(pill(label("but holds 2.25× the pizza", (-0.4, 2.45), 36, INK, l2), l2))
        return g

    # ============================================================ not quite / menu
    def l_notquite(self):
        t, T = self.t(), self.T
        no = gate(t, T["always"] - 0.2, T["always"] + 0.2, PH["menu"] - 0.1, PH["menu"] + 0.3)
        if no <= 0:
            return VGroup()
        g = VGroup()
        sh = 0.07 * math.sin(40 * (t - T["notq"])) * bump(t, T["notq"], 0.5)
        qc = ROSE if t > T["notq"] else INK
        r = row(t, [("ALWAYS GO BIG", AMBER, T["always"] - 0.1), ("?", qc, T["always"] + 0.1)], XC + sh, 3.25, 46, font=MONO, gap=0.05)
        k = ease((t - T["notq"] + 0.05) / 0.3)
        g.add(pill(r, no, stroke=ROSE if k > 0 else None))
        if k > 0:   # "Not": a ROSE strike draws across ALWAYS GO BIG
            x0, x1 = r[0].get_left()[0] - 0.08, r[0].get_right()[0] + 0.08
            yy = r[0].get_center()[1]
            g.add(Line([x0, yy, 0], [x0 + (x1 - x0) * k, yy, 0]).set_stroke(ROSE, 6, no))
        do = ease((t - T["mediums"] + 0.2) / 0.5) * no
        if do > 0:
            y = 2.45 + 1.5 * (1 - do)
            g.add(pill(label("DEAL: 2 MEDIUMS FOR LESS", (-3.45, y), 36, ICE, do, font=MONO), do, stroke=ICE))
        return g

    def l_menu(self):
        t, T = self.t(), self.T
        t_in, t_out = PH["menu"] + 0.1, T["back"] - 1.4
        if not (t_in - 0.1 < t < t_out + 0.7):
            return VGroup()
        cy = self.card_y(t, t_in, t_out)
        dy = cy - 0.45
        g = VGroup(self.card_panel(cy, 10.6, 4.8))
        g.add(label("MENU", (0, 2.3 + dy), 40, INK, ease((t - T["menu"] + 0.2) / 0.3), font=MONO))
        g.add(Line([-4.6, 1.95 + dy, 0], [4.6, 1.95 + dy, 0]).set_stroke(DIM, 1.5, 0.6))
        less = lambda tt: (1.0, 1 + 0.12 * bump(tt, T["m_ten"] - 0.1, 0.8))
        rows = ((1.2, '2 × 12"', ICE, T["m_two"], "$16", T["m_16"], "÷ 226 sq in", T["divide"] + 0.5, 7.07, T["per"], less),
                (0.0, '1 × 18"', AMBER, T["m_one"], "$20", T["m_20"], "÷ 254 sq in", T["divide"] + 1.6, 7.86, T["per"] + 0.25, None))
        for y, size_s, col, ts, price, tp, div, td, cents, tc, fx in rows:
            y += dy
            g.add(label(size_s, (-4.6, y), 52, col, ease((t - ts) / 0.3), "l"))
            g.add(label(price, (-1.75, y), 52, INK, ease((t - tp) / 0.3), "l"))
            g.add(label(div, (0.05, y), 38, DIM, ease((t - td) / 0.3), "l"))
            tok = [("=", INK, tc), (("n", 0, cents, "{:.1f}¢"), LIME, tc, tc + 0.8)] + ([] if fx is None else [])
            if fx:
                tok[1] = tok[1] + (fx,)
            g.add(row(t, tok, 3.15, y, 52, "l"))
        lo = gate(t, T["m_ten"] - 0.1, T["m_ten"] + 0.2, T["compare"] - 0.3, T["compare"])
        if lo > 0:
            g.add(label("about 10% less per sq in", (2.4, -1.15 + dy), 34, LIME, lo, font=MONO))
        co = ease((t - T["compare"]) / 0.3)
        if co > 0:
            g.add(row(t, [("COMPARE", INK, T["compare"]), ("PRICE ÷ AREA", AMBER, T["compare"] + 0.2)], 0, -1.25 + dy, 44, font=MONO))
        return g

    # ============================================================ HUD: corner notes, source, the 8 < 9 reminder
    def l_hud(self):
        t, T = self.t(), self.T
        g = VGroup()
        notes = (("COUNTING PARTIAL SQUARES AS PIECES", T["edge"], PH["quarter"]),
                 ("ASSUMES A 1-INCH CRUST", T["rim"], PH["shrink"]),
                 ("EXAMPLE PRICES", T["menu"] - 0.4, T["back"] - 1.4))
        for s, a, b in notes:
            o = gate(t, a - 0.3, a, b - 0.3, b)
            if o > 0:
                g.add(label(s, (6.85, 3.78), 20, INK, 0.75 * o, "r", MONO))
        so = gate(t, T["study"] - 0.2, T["study"] + 0.2, PH["notquite"] - 0.4, PH["notquite"])
        if so > 0:
            g.add(label("Krider, Raghubir & Krishna (2001), Marketing Science", (-6.8, 3.66), 22, INK, 0.75 * so, "l", MONO))
        ro = gate(t, T["gap"] - 0.3, T["gap"], PH["shrink"] - 0.3, PH["shrink"])
        if ro > 0:
            r = row(t, [("BOXES", DIM, T["gap"]), ("8", ICE, T["gap"]), ("<", INK, T["gap"]), ("9", AMBER, T["gap"])],
                    -5.6, 3.45, 34, font=MONO, gap=0.12)
            g.add(pill(r, ro))
        return self.screen(g)

    # ============================================================ sound
    def sounds(self):
        T, sf = self.T, self.sfx
        sf("slice", at=T["oneinch"] - 0.4, note="A5", dur=0.7)
        sf("slice", at=T["oneinch"] + 0.35, note="D6", dur=0.7)
        sf("whoosh", at=T["move"] + 0.8)
        sf("riffle", at=T["move"] + 0.5, dur=2.4)
        sf("whoosh", at=T["q_squares"] + 0.2)
        for t0 in (T["not2"] - 0.15, T["not2"], T["four"] - 0.3, T["four"] - 0.18):
            sf("thud", at=t0 + 0.38)
        for r_ in range(3):
            sf("thud", at=T["rows"] - 0.25 + 0.42 * r_ + 0.38)
        sf("riffle", at=T["sixteen"] + 1.0, dur=1.6)
        sf("riffle", at=T["e_four"] + 0.45, dur=1.5)
        sf("thud", at=T["put"] + 0.3)
        sf("whoosh", at=T["same"] + 0.5)
        sf("pop", at=T["b_four"])
        sf("pop", at=T["b_nine"])
        sf("whoosh", at=T["r_against"] - 0.4)
        sf("whoosh", at=PH["counter"] + 0.6)
        sf("riffle", at=T["f_one"] + 0.3, dur=1.4)
        sf("whoosh", at=PH["menu"] + 0.6)
