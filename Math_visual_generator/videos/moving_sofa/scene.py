"""moving_sofa: the 2D body (Manim). FIRST PASS for the stills sheet.

The hallway of attempts: one wide top-down canvas, the travelling camera arrives at one station per try (square,
long box, half circle, split + bite, trade-off), then the carving station (the sofa held still, the hallway moving
around it) and the proof ruler. 3D hero shots (hook, champion swing, wonder freeze, ending) are three.js, spliced in
by core/shot3d.py over their stretches here.

Geometry is all from build/sofa_geom.json (sofa_geom.py) or the exact Hammersley family below. Sofa frame: strip
0 <= y <= 1, flat side + bite on y = 0. Hallway local: horizontal arm x <= 1, vertical arm 0 <= x <= 1, inner corner
at the origin; the sofa at angle a sits at R(-a)(p - c). The screen mirrors y (scr = O + S (x, -y)) so the hallway
turns UP, away from the caption band. Colours: LIME = a sofa that fits / the answer, ROSE = collisions and fails,
ICE = the corner and its path (and the ghost hallways), INK/DIM = walls and labels.
"""
from __future__ import annotations

import functools
import math
import json
from pathlib import Path

import numpy as np
from shapely import affinity
from shapely.geometry import Point as SPoint, Polygon as SPoly, box
from shapely.ops import unary_union

from base import *

GEO = json.loads(Path("build/sofa_geom.json").read_text(encoding="utf-8"))
HAMM = np.array(GEO["hammersley"]["poly"])
HBITE = np.array(GEO["hammersley"]["corner_path"])
GERV = np.array(GEO["gerver"]["poly"])
GPATH = np.array(GEO["gerver"]["corner_path"])
GPOSES = [(q["a"], np.array(q["c"])) for q in GEO["gerver"]["poses"]]
G0 = 4 / PI                      # Hammersley's best gap; bite radius G0/2 = 2/pi
A_HAMM = PI / 2 + 2 / PI         # 2.2074
A_GERV = 2.21953166
SHADE = "#05080A"
WALL = "#C9D1D6"
BOOK = "#A0764E"

# stations along the world x axis (the camera travels left to right)
X = {"rules": 0.0, "long": 20.0, "half": 40.0, "split": 60.0, "trade": 80.0, "carve": 100.0, "proof": 120.0}
S, OY = 1.5, -0.9                # hallway stations: metres -> units, inner corner height
SC, CY = 1.9, 1.0                # carving station: metres -> units, flat side height


def w(sec: str, word: str, k: int = 1) -> float:
    return cue(sec, word, k)


def rot(a):
    return np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])


def placed(P, a, c, shift=(0.0, 0.0)):
    """Sofa-frame points -> hallway-local, the sofa at angle a with the hallway's inner corner at c."""
    Q = np.asarray(P) - c
    ca, sa = np.cos(a), np.sin(a)
    return np.column_stack([ca * Q[:, 0] + sa * Q[:, 1], -sa * Q[:, 0] + ca * Q[:, 1]]) + np.asarray(shift)


def hc(g, a):
    """Hammersley-family motion: the inner corner sees both disc centres at a right angle (Thales)."""
    return (g / 2) * np.array([np.cos(2 * a), np.sin(2 * a)])


def ext(s) -> np.ndarray:
    if s.geom_type != "Polygon":
        s = max(s.geoms, key=lambda p: p.area)
    return np.asarray(s.exterior.coords)[:-1]


@functools.lru_cache(maxsize=None)
def ham_shape(g: float, bite: bool = True, block: bool = True):
    q = SPoint(0, 0).buffer(1, 48)
    parts = [affinity.translate(q.intersection(box(-1, 0, 0, 1)), -g / 2, 0),
             affinity.translate(q.intersection(box(0, 0, 1, 1)), g / 2, 0)]
    if block and g > 1e-6:
        parts.append(box(-g / 2, 0, g / 2, 1))
    s = unary_union(parts)
    if bite and g > 1e-6:
        s = s.difference(SPoint(0, 0).buffer(g / 2, 64))
    return s


def ham_pts(g, bite=True, block=True) -> np.ndarray:
    return ext(ham_shape(round(float(g), 3), bite, block))


def ham_area(g):
    return PI / 2 + g - PI * g * g / 8


def poly_m(P, color, fo=0.3, sw=4.0, so=1.0, stroke=None, closed=True) -> VMobject:
    P = np.asarray(P)
    pts = np.column_stack([P[:, :2], np.zeros(len(P))])
    if closed:
        pts = np.vstack([pts, pts[:1]])
    m = VMobject()
    m.set_points_as_corners(pts)
    m.set_fill(color, fo if closed else 0).set_stroke(stroke or color, sw, so)
    return m


def line_m(P, color, width, o=1.0) -> VMobject:
    P = np.asarray(P)
    return poly_m(P, color, 0, width, o, closed=False)


def dot(p, color, r=0.07, o=1.0) -> VGroup:
    p = [p[0], p[1], 0]
    return VGroup(Circle(radius=r * 2.6).move_to(p).set_fill(color, 0.18 * o).set_stroke(width=0),
                  Circle(radius=r).move_to(p).set_fill(color, o).set_stroke(width=0))


def label(s: str, p, size=34, color=INK, o=1.0, align="c", font=None) -> VMobject:
    m = glyphs(s, size, color, font or MATH_FONT).copy()
    m.set_fill(color, opacity=max(0.0, min(1.0, o)))
    m.move_to([p[0], p[1], 0])
    if align == "l":
        m.align_to([p[0], 0, 0], LEFT)
    elif align == "r":
        m.align_to([p[0], 0, 0], RIGHT)
    return m


def xmark(p, r, color=ROSE, o=1.0, k=1.0) -> VGroup:
    p = np.array([p[0], p[1], 0])
    a = r * max(k, 1e-3)
    return VGroup(Line(p + [-a, -a, 0], p + [a, a, 0]), Line(p + [-a, a, 0], p + [a, -a, 0])).set_stroke(color, 7, o)


def arrow2(a, b, color=DIM, o=1.0, width=2.5, tip=0.1) -> VGroup:
    """A dimension mark: a line with ticks at both ends."""
    a, b = np.array([a[0], a[1], 0]), np.array([b[0], b[1], 0])
    d = (b - a) / max(np.linalg.norm(b - a), 1e-6)
    n = np.array([-d[1], d[0], 0]) * tip
    return VGroup(Line(a, b), Line(a - n, a + n), Line(b - n, b + n)).set_stroke(color, width, o)


# ---------------------------------------------------------------- the carving: poses, wall shading, ghost walls
CBOX = box(-3.8, -1.5, 3.8, 2.0)
L_LOCAL = SPoly([(-9, 0), (0, 0), (0, -9), (1, -9), (1, 1), (-9, 1)])


def pose_data(a, c):
    P = affinity.translate(affinity.rotate(L_LOCAL, a, origin=(0, 0), use_radians=True), c[0], c[1])
    comp = CBOX.difference(P)
    polys = [ext(g) for g in getattr(comp, "geoms", [comp]) if g.geom_type == "Polygon" and g.area > 1e-4]
    R = rot(a)
    walls = [c + (R @ np.array(v).T).T for v in ([(-9, 0), (0, 0), (0, -9)], [(-9, 1), (1, 1), (1, -9)])]
    return polys, walls


def strip_data():
    comp = CBOX.difference(box(-3.8, 0, 3.8, 1))
    return [ext(g) for g in comp.geoms], [np.array([(-3.8, 0), (3.8, 0)]), np.array([(-3.8, 1), (3.8, 1)])]


class MovingSofa(BaseScene):
    def construct(self):
        self.init_stage()
        self.precompute()
        self.camera_plan()
        for fn in (self.st_rules, self.st_long, self.st_half, self.st_split, self.st_trade, self.st_carve,
                   self.st_proof, self.hud_layer):
            self.add(redraw(fn))
        T = self.T
        for word_t in (w("rules", "A"), w("longbox", "Let's"), w("biggest", "Here")):
            self.transition(word_t - 0.45)
        # hook (3D): the missing bite piece fills in on "Cut", lifts out on "out"
        self.sfx("pop", at=w("hook", "Cut") + 0.05)
        self.sfx("whoosh", at=w("hook", "out", 2) + 0.45)
        self.sfx("thud", at=w("hook", "smaller"))
        self.hit(w("champion", "twice"), at=self.sv("rules", self.champ_centre), color=LIME)
        self.hit(w("bite", "bite"), at=self.sv("split", np.array([0.0, 0.25]) - hc(G0, 0)), color=LIME)
        self.hit(w("gerver", "nine"), at=self.cv(np.array([0.0, 0.55])), color=LIME)
        self.hit(w("baek", "best"), at=(X["proof"] - 0.6, self.ry(A_GERV)), color=LIME)
        self.punch(T["hits"], 0.05, shake=0.08)
        self.run_to(END)
        self.finish_stage()

    # ============================================================ plan
    def precompute(self):
        T = self.T = {}
        T["A"] = w("rules", "A"); T["metre"] = w("rules", "metre"); T["slide"] = w("rules", "slide"); T["spin"] = w("rules", "spin")
        T["tip"] = w("rules", "tip"); T["up"] = w("rules", "up"); T["how"] = w("rules", "How")
        T["c_sq"] = w("champion", "square"); T["c_round"] = w("champion", "round"); T["c_one"] = w("champion", "one", 2)
        T["watch"] = w("champion", "watch"); T["about"] = w("champion", "About"); T["two2"] = w("champion", "two")
        T["twice"] = w("champion", "twice")
        T["cutting"] = w("wonder", "Cutting"); T["longer"] = w("wonder", "longer"); T["jam"] = w("wonder", "jam")
        T["lets"] = w("longbox", "Let's"); T["l_longer"] = w("longbox", "longer"); T["l_reaches"] = w("longbox", "reaches")
        T["jams"] = w("longbox", "jams"); T["noroom"] = w("longbox", "No"); T["toolong"] = w("longbox", "too")
        T["h_half"] = w("halfcircle", "half"); T["h_two"] = w("halfcircle", "two"); T["h_high"] = w("halfcircle", "one")
        T["h_turn"] = w("halfcircle", "turn"); T["pivots"] = w("halfcircle", "pivots"); T["hinge"] = w("halfcircle", "hinge")
        T["h_about"] = w("halfcircle", "About"); T["books"] = w("halfcircle", "books"); T["h_try"] = w("halfcircle", "Try")
        T["s_sq"] = w("split", "Square"); T["s_half"] = w("split", "Half"); T["cut"] = w("split", "cut")
        T["pull"] = w("split", "pull"); T["fill"] = w("split", "Fill"); T["s_longer"] = w("split", "longer")
        T["swing"] = w("split", "swing"); T["hits"] = w("split", "hits")
        T["b_watch"] = w("bite", "watch"); T["b_as"] = w("bite", "As"); T["b_block"] = w("bite", "block")
        T["nowhere"] = w("bite", "nowhere"); T["scoop"] = w("bite", "Scoop"); T["bite"] = w("bite", "bite")
        T["clears"] = w("bite", "clears"); T["keeps"] = w("bite", "keeps")
        T["t_pull"] = w("tradeoff", "Pull"); T["notq"] = w("tradeoff", "Not"); T["eats"] = w("tradeoff", "eats")
        T["best"] = w("tradeoff", "best")
        T["g_is"] = w("biggest", "Is"); T["every_sofa"] = w("biggest", "every"); T["here"] = w("biggest", "Here")
        T["hold"] = w("biggest", "Hold"); T["let"] = w("biggest", "let")
        T["k_every"] = w("carve", "Every"); T["k_fit"] = w("carve", "fit"); T["stack"] = w("carve", "stack")
        T["any"] = w("carve", "Any"); T["through"] = w("carve", "through"); T["k_hit"] = w("carve", "hit")
        T["left"] = w("carve", "What's")
        T["path"] = w("gerver", "path"); T["1992"] = w("gerver", "1992"); T["smarter"] = w("gerver", "smarter")
        T["slide1"] = w("gerver", "slide"); T["again"] = w("gerver", "again"); T["carve"] = w("gerver", "Carve")
        T["eighteen"] = w("gerver", "eighteen"); T["g_two"] = w("gerver", "Two"); T["nine"] = w("gerver", "nine")
        T["first"] = w("phone", "first"); T["phone"] = w("phone", "phone"); T["tiny"] = w("phone", "Tiny")
        T["p_bite"] = w("phone", "bite")
        T["1966"] = w("proof", "1966"); T["endless"] = w("proof", "endless"); T["2018"] = w("proof", "2018")
        T["ceiling"] = w("proof", "ceiling"); T["beats"] = w("proof", "beats"); T["between"] = w("proof", "between")
        T["2024"] = w("baek", "2024"); T["jineon"] = w("baek", "Jineon"); T["hundred"] = w("baek", "hundred")
        T["pages"] = w("baek", "pages"); T["b_best"] = w("baek", "best"); T["formal"] = w("baek", "formal")
        # the champion parked in the first arm (Gerver, a = 0) and frozen mid-turn for the wonder beat
        a0, c0 = GPOSES[0]
        self.champ_park = placed(GERV, 0.0, np.array([c0[0], 0.0]), (-1.35, 0.0))
        self.champ_centre = self.champ_park.mean(0)
        am, cm = GPOSES[30]
        self.mid = placed(GERV, am, cm)
        self.mid_bite = placed(GPATH, am, cm)
        # the carving: Hammersley's path (exact c(a)) and Gerver's (optimised poses), each with the strip first
        hp = [(a, hc(G0, a)) for a in np.linspace(0, PI / 2, 60)]
        self.carve_h = [strip_data()] + [pose_data(a, c) for a, c in hp]
        self.carve_g = [strip_data()] + [pose_data(a, c) for a, c in GPOSES]
        self.poses_h, self.poses_g = hp, GPOSES
        sg, sh = SPoly(GERV).buffer(0), SPoly(HAMM).buffer(0)
        d = sg.difference(sh)
        self.sliver = [ext(p) for p in getattr(d, "geoms", [d]) if p.geom_type == "Polygon" and p.area > 1e-5]
        # proof: candidate shapes that rise toward the ceiling and fail
        rng = np.random.default_rng(5)
        self.cands = [(rng.uniform(0.3, 1.9), rng.uniform(2.02, 2.2), rng.integers(3)) for _ in range(9)]

    def camera_plan(self):
        sh, io = self.shot, rate_functions.ease_in_out_sine
        T = self.T
        x0, xl, xh, xs, xt, xc, xp = (X[k] for k in ("rules", "long", "half", "split", "trade", "carve", "proof"))
        sh(0, (x0 + 0.9, -0.25), 1.1, 0.01)
        sh(T["slide"] - 0.3, (x0 - 1.4, -0.5), 1.14, 2.4, io)
        sh(T["how"] - 0.2, (x0 + 0.9, -0.25), 1.1, 1.4, io)
        sh(T["c_sq"] - 0.5, (x0 + 1.2, -0.3), 1.1, 2.0, io)
        sh(T["about"] - 0.3, (x0 + 0.0, 0.2), 1.0, 0.01)
        sh(T["cutting"] - 0.2, (x0 + 1.0, -0.4), 1.1, 3.5, io)
        sh(T["longer"] - 0.2, (x0 + 0.2, 0.0), 1.0, 1.6, io)
        sh(T["lets"] - 0.1, (xl + 0.9, -0.25), 1.1, 0.01)
        sh(T["l_reaches"] - 0.4, (xl + 1.6, -0.5), 1.25, 1.8, io)
        sh(T["toolong"] + 0.6, (xl + 0.6, 0.2), 1.05, 1.4, io)
        sh(PH["halfcircle"] - 0.2, (xh + 0.9, -0.25), 1.1, 2.0, io)
        sh(T["h_turn"] - 0.4, (xh + 1.4, -0.3), 1.16, 1.6, io)
        sh(T["h_about"] - 0.2, (xh + 0.9, -0.25), 1.1, 1.4, io)
        sh(PH["split"] - 0.2, (xs + 0.9, -0.25), 1.1, 2.0, io)
        sh(T["swing"] - 0.3, (xs + 0.6, -0.4), 1.12, 1.4, io)
        sh(T["hits"] + 1.4, (xs + 1.1, -1.0), 1.45, 3.8, io)                 # the rewind: push in on the block
        sh(T["b_watch"] - 0.3, (xs + 1.3, -0.95), 1.65, 2.9, io)            # "watch where the corner goes": creep in on the dot
        sh(T["clears"] - 1.4, (xs + 0.6, 0.2), 1.0, 1.4, io)
        sh(PH["tradeoff"] - 0.2, (xt, 0.3), 1.0, 2.0, io)
        sh(T["here"] - 0.05, (xc, 0.4), 1.0, 0.01)
        sh(T["stack"] - 0.3, (xc, 0.3), 1.05, 2.0, io)
        sh(T["any"] - 0.2, (xc + 0.4, 0.6), 1.35, 1.2, io)
        sh(T["left"] - 0.2, (xc, 0.3), 1.0, 1.2, io)
        sh(T["smarter"] - 0.2, (xc, 0.9), 1.7, 1.6, io)                    # in on the bite: the two paths
        sh(T["carve"] - 0.4, (xc, 0.3), 1.0, 1.2, io)
        sh(T["phone"] - 0.3, (xc + 3.2, 0.3), 2.0, 1.0, io)
        sh(T["tiny"] + 0.2, (xc, 0.3), 1.0, 1.4, io)
        sh(PH["proof"] - 0.2, (xp, 0.3), 1.0, 2.2, io)
        sh(T["between"] - 0.2, (xp - 0.4, 0.6), 1.15, 2.0, io)
        sh(T["b_best"] - 0.6, (xp, 0.3), 1.0, 1.0, io)

    # ============================================================ shared drawing
    def sv(self, st, L):
        """hallway-local metres -> world units at a station (mirrored: the hallway turns up)."""
        L = np.atleast_2d(L)
        P = np.column_stack([X[st] + 1.5 + S * L[:, 0], OY - S * L[:, 1]])
        return P[0] if len(P) == 1 else P

    def cv(self, P):
        """sofa-frame metres -> world units at the carving station."""
        P = np.atleast_2d(P)
        Q = np.column_stack([X["carve"] + SC * P[:, 0], CY - SC * P[:, 1]])
        return Q[0] if len(Q) == 1 else Q

    def hallway(self, st, o=1.0, corner=False) -> VGroup:
        if o <= 0:
            return VGroup()
        top = -(4.8 - OY) / S
        floor = [(-6.4, 0), (0, 0), (0, top), (1, top), (1, 1), (-6.4, 1)]
        g = VGroup(poly_m(self.sv(st, floor), INK, 0.055 * o, 0, 0))
        for P in ([(-6.4, 0), (0, 0), (0, top)], [(-6.4, 1), (1, 1), (1, top)]):
            g.add(line_m(self.sv(st, P), DIM, 16, 0.16 * o), line_m(self.sv(st, P), WALL, 4.5, 0.9 * o))
        if corner:
            g.add(dot(self.sv(st, (0, 0)), ICE, 0.06, o))
        return g

    def sofa(self, P, color=LIME, o=1.0, fo=0.32, sw=4.0, lift=0.0) -> VGroup:
        if o <= 0:
            return VGroup()
        m = poly_m(P, color, fo * o, sw, o)
        if lift > 0:
            return VGroup(shadow(m, (0.06 * lift, -0.14 * lift), 0.16 * lift, 0.55 * o * lift), m)
        return VGroup(m)

    # ============================================================ station 0: rules, square, champion (2D), wonder
    def st_rules(self):
        t, T = self.t(), self.T
        o = gate(t, -1, 0, T["lets"] - 0.32, T["lets"] - 0.3)
        if o <= 0:
            return VGroup()
        st = "rules"
        g = VGroup(self.hallway(st, o))
        mo = ease((t - T["metre"] + 0.2) / 0.5) * o * (1 - ease((t - T["slide"] - 1.5) / 0.6))
        if mo > 0:
            a, b = self.sv(st, (-3.6, 0.04)), self.sv(st, (-3.6, 0.96))
            g.add(arrow2(a, b, ICE, mo), label("1 m", (a[0] + 0.45, (a[1] + b[1]) / 2), 32, ICE, mo, "l"))
        # a plain sofa: slides, spins a little, a ghost tips up and gets an X
        so = gate(t, T["slide"] - 0.5, T["slide"] - 0.1, T["c_sq"] - 1.2, T["c_sq"] - 0.6)
        if so > 0:
            box_s = np.array([(-0.7, 0.12), (0.7, 0.12), (0.7, 0.88), (-0.7, 0.88)])
            x = -4.6 + 2.2 * ease((t - T["slide"]) / 0.9)
            ang = 0.42 * bump(t, T["spin"] - 0.05, 1.1)
            P = (rot(ang) @ box_s.T).T + (x, 0.0)
            g.add(self.sofa(self.sv(st, P), LIME, so, 0.25))
            back = (rot(ang) @ np.array([(-0.62, 0.78), (0.62, 0.78)]).T).T + (x, 0.0)
            g.add(line_m(self.sv(st, back), LIME, 3, 0.7 * so))
            to = gate(t, T["tip"] - 0.2, T["tip"] + 0.2, T["how"] - 0.4, T["how"])
            if to > 0:
                k = ease((t - T["tip"]) / 0.5)
                Q = np.array([(-0.38, -0.7), (0.38, -0.7), (0.38, 0.7), (-0.38, 0.7)])
                Q = np.column_stack([Q[:, 0] * (0.5 + 0.5 * k), Q[:, 1] * (0.4 + 0.6 * k)]) + (x, -1.25)
                g.add(poly_m(self.sv(st, Q), DIM, 0.14 * to, 3, 0.8 * to))
                g.add(label("on end", self.sv(st, (x + 0.75, -1.25)), 28, DIM, to, "l"))
                c = self.sv(st, Q.mean(0))
                g.add(xmark(c, 0.32, ROSE, to, ease((t - T["up"] + 0.05) / 0.25)))
        # the 1 m square slides in, waits in the corner square, slides out up the second arm
        qo = gate(t, T["c_sq"] - 0.6, T["c_sq"] - 0.2, T["watch"] - 0.3, T["watch"])
        if qo > 0:
            sx = -4.2 + 4.2 * ease((t - T["c_sq"] + 0.5) / 0.9)
            sy = -3.0 * ease((t - T["c_round"] + 0.1) / 0.9)
            Q = np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float) + (sx, sy)
            g.add(self.sofa(self.sv(st, Q), LIME, qo, 0.3))
            go = ease((t - T["c_round"] - 0.9) / 0.4) * qo
            if go > 0:
                g.add(poly_m(self.sv(st, [(0, 0), (1, 0), (1, 1), (0, 1)]), LIME, 0, 2.5, 0.35 * go))
        # back from the 3D swing: Gerver's sofa parked, the 1 m square ghost beside it, "> 2x"
        co = gate(t, T["about"] - 0.5, T["about"] - 0.3, T["cutting"] - 0.6, T["cutting"] - 0.2)
        if co > 0:
            fill = 0.12 + 0.28 * ease((t - T["two2"]) / 1.0)
            g.add(self.sofa(self.sv(st, self.champ_park), LIME, co, fill, lift=1.0))
            g.add(poly_m(self.sv(st, [(0, 0), (1, 0), (1, 1), (0, 1)]), INK, 0.06 * co, 3, 0.6 * co))
            g.add(label("1 m²", self.sv(st, (0.5, 0.5)), 30, INK, 0.8 * co))
            ko = ease((t - T["twice"] + 0.1) / 0.3) * co
            if ko > 0:
                g.add(label("more than 2 ×", self.sv(st, self.champ_centre + np.array([0, -1.45])), 60, LIME, ko))
        # wonder (2D after the 3D freeze): Gerver frozen mid-turn, the bite glowing, "−", a long box that should jam
        wo = gate(t, T["cutting"] - 0.5, T["cutting"] - 0.3, T["lets"] - 0.32, T["lets"] - 0.3)
        if wo > 0:
            g.add(self.sofa(self.sv(st, self.mid), LIME, wo, 0.3, lift=0.8))
            bo = wo * (0.75 + 0.25 * np.sin(t * 3.0))
            B = self.sv(st, self.mid_bite)
            g.add(line_m(B, LIME, 16, 0.18 * bo), line_m(B, LIME, 6, bo))
            mo2 = ease((t - T["cutting"] - 0.2) / 0.4) * wo
            if mo2 > 0:
                c = B.mean(0) + np.array([0.55, -0.55])
                c = self.sv(st, (-4.3, -1.45))
                g.add(Rectangle(width=0.5, height=0.12).move_to([c[0], c[1], 0]).set_fill(ROSE, mo2).set_stroke(width=0))
                g.add(label("cutting = less floor?", (c[0] + 0.45, c[1]), 32, ROSE, mo2, "l"))
            lo = ease((t - T["longer"] + 0.1) / 0.4) * wo
            if lo > 0:
                Q = np.array([(-4.9, 0), (-1.0, 0), (-1.0, 1), (-4.9, 1)])
                g.add(poly_m(self.sv(st, Q), ROSE, 0.08 * lo, 3, 0.8 * lo))
                g.add(label("longer = jams?", self.sv(st, (-2.95, 0.5)), 34, ROSE, lo))
        return g

    # ============================================================ station 1: the long box jams
    def st_long(self):
        t, T = self.t(), self.T
        o = gate(t, T["lets"] - 0.32, T["lets"] - 0.3, PH["halfcircle"] + 0.4, PH["halfcircle"] + 1.6)
        if o <= 0:
            return VGroup()
        st = "long"
        g = VGroup(self.hallway(st, o))
        L = 1.05
        bo = ease((t - T["l_longer"] + 0.6) / 0.5) * o
        if bo <= 0:
            return g
        x = -4.6 + (4.6 - (1 - L)) * ease((t - T["l_reaches"] + 0.6) / 1.2)
        Q = np.array([(0, 0), (L, 0), (L, 1), (0, 1)]) + (x - 0.0, 0.0)
        # tries to turn: tilts a few degrees about its front-bottom, hits both walls, falls back
        tilt = 0.09 * bump(t, T["jams"] - 0.25, 0.9)
        piv = np.array([x + L, 1.0])
        Q = (rot(-tilt) @ (Q - piv).T).T + piv
        jam = ease((t - T["jams"]) / 0.3)
        col = ROSE if t > T["jams"] else LIME
        dim = 1 - 0.5 * ease((t - T["toolong"] - 0.9) / 0.6)
        g.add(self.sofa(self.sv(st, Q), col, bo * dim, 0.28))
        for p in ((x + L, 1.0), (x, 0.0)):
            fo = bump(t, T["jams"] - 0.05, 0.7)
            if fo > 0:
                g.add(Circle(radius=0.12 + 0.35 * fo).move_to([*self.sv(st, p), 0]).set_stroke(ROSE, 5, fo * o))
        ro = ease((t - T["noroom"] + 0.1) / 0.3) * o
        if ro > 0:
            g.add(xmark(self.sv(st, (0.0, 0.0)) + np.array([-0.3, 0.45]), 0.16, ROSE, ro))
            g.add(label("no room to turn", self.sv(st, (-1.2, -0.75)), 30, ROSE, ro))
        lo = ease((t - T["toolong"] + 0.1) / 0.3) * o
        if lo > 0:
            a, b = self.sv(st, (x, -0.2)), self.sv(st, (x + L, -0.2))
            g.add(arrow2(a, b, ROSE, lo), label("1.05 m", (b[0] + 0.25, a[1]), 30, ROSE, lo, "l"))
            c, d = self.sv(st, (0, -1.6)), self.sv(st, (1, -1.6))
            g.add(arrow2(c, d, ICE, lo), label("1 m", (d[0] + 0.25, d[1]), 30, ICE, lo, "l"))
        jo = ease((t - T["toolong"] - 0.9) / 0.3) * o
        if jo > 0:
            g.add(label("JAMMED", self.sv(st, (x + L / 2, 0.5)), 40, ROSE, jo))
        return g

    # ============================================================ station 2: the half circle pivots on the inside corner
    def st_half(self):
        t, T = self.t(), self.T
        o = gate(t, PH["halfcircle"] - 1.2, PH["halfcircle"] - 0.2, PH["split"] + 0.4, PH["split"] + 1.6)
        if o <= 0:
            return VGroup()
        st = "half"
        g = VGroup(self.hallway(st, o))
        ho = ease((t - T["h_half"] + 0.3) / 0.5) * o
        if ho > 0:
            disc = ham_pts(0.0)
            d0 = 2.2 * (1 - ease((t - T["h_turn"] + 1.2) / 1.2))
            a = PI / 2 * ease((t - T["pivots"]) / (T["hinge"] + 0.3 - T["pivots"]))
            up = 3.2 * ease((t - T["hinge"] - 0.4) / 1.0)
            if a < PI / 2:
                P = placed(disc, a, np.zeros(2), (-d0, 0.0))
            else:
                P = placed(disc, PI / 2, np.zeros(2), (0.0, -up))
            g.add(self.sofa(self.sv(st, P), LIME, ho, 0.3))
            # 2 m x 1 m marks while it waits in the arm
            mo = gate(t, T["h_two"] - 0.2, T["h_two"] + 0.2, T["h_turn"] - 1.3, T["h_turn"] - 1.0) * o
            if mo > 0:
                a2, b2 = self.sv(st, (-1 - d0 + 0.05, 0.12)), self.sv(st, (1 - d0 - 0.05, 0.12))
                g.add(arrow2(a2, b2, INK, mo), label("2 m", ((a2[0] + b2[0]) / 2, a2[1] - 0.3), 30, INK, mo))
                h1 = ease((t - T["h_high"] + 0.2) / 0.3) * mo
                if h1 > 0:
                    c1, c2 = self.sv(st, (-d0, 0.05)), self.sv(st, (-d0, 0.97))
                    g.add(arrow2(c1, c2, INK, h1), label("1 m", (c1[0] + 0.4, (c1[1] + c2[1]) / 2 - 0.15), 28, INK, h1, "l"))
            # the hinge pin: the ICE corner dot pulses as it pivots
            po = gate(t, T["h_turn"] - 0.1, T["h_turn"] + 0.3, T["hinge"] + 0.6, T["hinge"] + 1.0) * o
            if po > 0:
                c = self.sv(st, (0, 0))
                g.add(dot(c, ICE, 0.08 + 0.03 * np.sin(t * 8), po))
                g.add(label("hinge", c + np.array([-0.75, 0.32]), 28, ICE, po))
        # two books and a paper half circle (a 2 s illustration, upper left)
        bo = gate(t, T["books"] - 0.4, T["books"], PH["split"] - 0.4, PH["split"])
        if bo > 0:
            c = np.array([X[st] - 3.9, 2.0])
            g.add(Rectangle(width=2.6, height=0.32).move_to([c[0] - 0.2, c[1] + 0.85, 0]).set_fill(BOOK, 0.9 * bo).set_stroke("#D9B38C", 2, bo))
            g.add(Rectangle(width=0.32, height=2.0).move_to([c[0] + 1.25, c[1] + 0.0, 0]).set_fill(BOOK, 0.9 * bo).set_stroke("#D9B38C", 2, bo))
            k = PI / 2 * ease((t - T["books"] - 0.2) / 1.2)
            P = placed(ham_pts(0.0), k, np.zeros(2)) * 0.42
            P = np.column_stack([c[0] + 0.85 + P[:, 0] * 1.0, c[1] + 0.69 - P[:, 1]])
            g.add(poly_m(P, "#F2EEE6", 0.85 * bo, 2, bo))
            g.add(label("try it on a table", (c[0], c[1] - 1.25), 28, DIM, bo))
        return g

    # ============================================================ station 3: split, block, hit; then the bite
    def st_split(self):
        t, T = self.t(), self.T
        o = gate(t, PH["split"] - 1.2, PH["split"] - 0.2, PH["tradeoff"] + 0.4, PH["tradeoff"] + 1.6)
        if o <= 0:
            return VGroup()
        st = "split"
        hall = 1 - 0.85 * gate(t, T["hits"] + 2.0, T["hits"] + 3.5, T["clears"] - 1.6, T["clears"] - 0.8)
        g = VGroup(self.hallway(st, o * hall))
        h = G0 / 2
        park = -1.75
        if t < T["swing"]:
            ko = ease((t - PH["split"] - 0.2) / 0.5) * o
            sep = h * ease((t - T["pull"]) / 0.9)
            qd = ham_shape(0.0)
            left = ext(qd.intersection(box(-1, 0, 0, 1)))
            right = ext(qd.intersection(box(0, 0, 1, 1)))
            g.add(self.sofa(self.sv(st, left + (park - sep, 0)), LIME, ko, 0.3))
            g.add(self.sofa(self.sv(st, right + (park + sep, 0)), LIME, ko, 0.3))
            co = gate(t, T["cut"] - 0.1, T["cut"] + 0.3, T["pull"] + 0.6, T["pull"] + 1.0) * o
            if co > 0:
                k = ease((t - T["cut"]) / 0.6)
                g.add(line_m(self.sv(st, [(park, -0.15), (park, -0.15 + 1.3 * k)]), INK, 5, co))
            fo = ease((t - T["fill"] - 0.6) / 0.6) * o
            if fo > 0:
                blk = np.array([(-h, 0), (h, 0), (h, 1), (-h, 1)]) + (park, 0)
                g.add(poly_m(self.sv(st, blk), LIME, 0.3 * fo, 4, fo))
                if t > T["fill"] + 0.8:
                    a2, b2 = self.sv(st, (park - h, -0.12)), self.sv(st, (park + h, -0.12))
                    g.add(arrow2(a2, b2, DIM, fo * (1 - ease((t - T["swing"] + 0.6) / 0.4))),
                          label("gap", ((a2[0] + b2[0]) / 2, a2[1] + 0.3), 26, DIM, fo * (1 - ease((t - T["swing"] + 0.6) / 0.4))))
            return g
        # from "swing": the whole (unbitten) sofa slides to the corner and turns until the block hits the corner
        full = ham_pts(G0, bite=False)
        bitten = ham_pts(G0)
        c0 = hc(G0, 0)
        d = (park + c0[0]) * (1 - ease((t - T["swing"]) / 0.8))
        if t < T["scoop"] + 0.6:
            a = 0.16 * ease((t - T["swing"] - 0.8) / (T["hits"] - T["swing"] - 0.8))
            a *= 1 - ease((t - T["hits"] - 1.6) / 1.2)                    # the rewind back to a = 0
            P = placed(full, a, hc(G0, a), (d, 0))
            col = ROSE if T["hits"] - 0.02 < t < T["hits"] + 1.4 else LIME
            g.add(self.sofa(self.sv(st, P), col, o, 0.3))
            fo = bump(t, T["hits"] - 0.05, 0.8)
            if fo > 0:
                c = self.sv(st, (0, 0))
                g.add(Circle(radius=0.12 + 0.5 * fo).move_to([*c, 0]).set_stroke(ROSE, 6, fo))
            g.add(dot(self.sv(st, (0, 0)), ICE, 0.065, o))
        g.add(self.bite_layer(t, T, o, st, full, bitten, c0))
        return g

    def bite_layer(self, t, T, o, st, full, bitten, c0) -> VGroup:
        g = VGroup()
        if t < T["b_as"] - 0.5:
            return g
        # sofa held at a = 0; the corner's route relative to the sofa: c(a) - c(0), a half circle r = 2/pi
        k = ease((t - T["b_as"] - 0.2) / (T["b_block"] + 0.2 - T["b_as"] - 0.2))
        rk = ease((t - T["nowhere"]) / 1.0)
        a = PI / 2 * (rk if T["nowhere"] < t < T["nowhere"] + 1.0 else k)
        trail = np.array([hc(G0, x) - c0 for x in np.linspace(0, PI / 2 * k, max(2, int(60 * k) + 2))])
        after_scoop = t > T["scoop"] + 0.6
        if not after_scoop:
            to = o * (1 - ease((t - T["scoop"] - 0.2) / 0.4))
            if to > 0:
                Tw = self.sv(st, trail)
                g.add(line_m(Tw, ICE, 14, 0.18 * to), line_m(Tw, ICE, 5, to))
            if t < T["scoop"]:
                p = hc(G0, a) - c0
                Rm = rot(a)
                for v in ((-1.3, 0), (0, -1.3)):
                    q = p + Rm @ np.array(v)
                    g.add(line_m(self.sv(st, [p, q]), ICE, 3, 0.45 * o))
                g.add(dot(self.sv(st, p), ICE, 0.08, o))
        # scoop: the bite region fills ICE and lifts away
        so = gate(t, T["scoop"] - 0.1, T["scoop"] + 0.4, T["scoop"] + 1.4, T["scoop"] + 1.9) * o
        if so > 0:
            bite = ext(SPoint(0, 0).buffer(G0 / 2, 64).intersection(box(-1, 0, 1, 1))) - c0
            lift = 0.9 * ease((t - T["scoop"] - 0.7) / 1.0)
            g.add(poly_m(self.sv(st, bite + (0, -lift)), ICE, 0.5 * so, 3, so))
        if t < T["scoop"] + 0.6:
            return g
        # the bitten sofa: flare on "bite", then it swings cleanly past the corner
        a2 = PI / 2 * ease((t - T["clears"] + 0.9) / 2.2)
        P = placed(bitten, a2, hc(G0, a2))
        g.add(self.sofa(self.sv(st, P), LIME, o, 0.32, lift=0.6))
        fl = bump(t, T["bite"] - 0.1, 1.2) + 0.5 * gate(t, T["bite"], T["bite"] + 0.3, T["clears"] - 1.0, T["clears"] - 0.6)
        if fl > 0:
            B = self.sv(st, placed(HBITE, a2, hc(G0, a2)))
            g.add(line_m(B, LIME, 18, 0.22 * min(fl, 1) * o), line_m(B, "#F4FFD0", 5, min(fl, 1) * o))
        ko = gate(t, T["keeps"] - 0.1, T["keeps"] + 0.3, PH["tradeoff"] - 0.6, PH["tradeoff"]) * o
        if ko > 0:
            blk = SPoly([(-G0 / 2, 0), (G0 / 2, 0), (G0 / 2, 1), (-G0 / 2, 1)]).difference(SPoint(0, 0).buffer(G0 / 2, 64))
            for piece in getattr(blk, "geoms", [blk]):
                g.add(poly_m(self.sv(st, placed(ext(piece), a2, hc(G0, a2))), LIME, 0.6 * ko, 0, 0))
        g.add(dot(self.sv(st, (0, 0)), ICE, 0.065, o))
        return g

    # ============================================================ station 4: the trade-off, then "is that the biggest?"
    def gap_at(self, t):
        T = self.T
        g = G0
        g += (1.62 - G0) * ease((t - T["t_pull"] - 0.6) / 3.0)
        g += (1.95 - 1.62) * ease((t - T["notq"]) / 0.7)
        g += (G0 - 1.95) * ease((t - T["best"]) / 0.9)
        return g

    def st_trade(self):
        t, T = self.t(), self.T
        o = gate(t, PH["tradeoff"] - 1.2, PH["tradeoff"] - 0.2, T["here"] - 0.07, T["here"] - 0.05)
        if o <= 0:
            return VGroup()
        x0 = X["trade"]
        gp = self.gap_at(t)
        cx, top = x0 - 3.3, 0.75
        sc = lambda P: np.column_stack([cx + S * np.asarray(P)[:, 0], top - S * np.asarray(P)[:, 1]])
        g = VGroup()
        for y in (top, top - S):
            g.add(line_m([(x0 - 7.6, y), (x0 + 0.1, y)], WALL, 4.5, 0.8 * o))
        shape = ham_shape(round(gp, 3))
        g.add(self.sofa(sc(ext(shape)), LIME, o, 0.3, lift=0.5))
        eo = gate(t, T["eats"] - 0.2, T["eats"] + 0.2, T["best"] - 0.3, T["best"]) * o
        if eo > 0:
            bite = ext(SPoint(0, 0).buffer(gp / 2, 64).intersection(box(-1, 0, 1, 1)))
            g.add(poly_m(sc(bite), ROSE, 0.45 * eo, 3, eo))
            g.add(label("bite", sc([(0, 0.25)])[0], 28, BG, eo))
        a2, b2 = sc([(-gp / 2, 1.13)])[0], sc([(gp / 2, 1.13)])[0]
        g.add(arrow2(a2, b2, INK, 0.8 * o), label(f"gap {gp:.2f} m", ((a2[0] + b2[0]) / 2, a2[1] - 0.32), 30, INK, o))
        # the area curve: floor vs gap, a dot at the current gap
        px, py = x0 + 1.0, -1.7
        X_ = lambda v: px + 2.6 * v
        Y_ = lambda v: py + 5.0 * (v - 1.5)
        g.add(line_m([(X_(0), Y_(1.5)), (X_(2.05), Y_(1.5))], AXIS, 3, o), line_m([(X_(0), Y_(1.5)), (X_(0), Y_(2.32))], AXIS, 3, o))
        gs = np.linspace(0, 2.0, 80)
        g.add(line_m(np.column_stack([X_(gs), Y_(ham_area(gs))]), DIM, 4, 0.8 * o))
        g.add(label("gap", (X_(2.0), Y_(1.5) - 0.32), 26, DIM, o, "r"), label("floor", (X_(0) + 0.15, Y_(2.32)), 26, DIM, o, "l"))
        A = ham_area(gp)
        col = ROSE if T["notq"] - 0.05 < t < T["best"] + 0.4 else (LIME if t > T["best"] + 0.4 else INK)
        g.add(dot((X_(gp), Y_(A)), col, 0.09, o))
        bo = ease((t - T["best"] - 0.6) / 0.4) * o
        if bo > 0:
            g.add(line_m([(X_(G0), Y_(1.5)), (X_(G0), Y_(A_HAMM))], LIME, 2.5, 0.6 * bo))
            g.add(label("best gap 1.27 m", (X_(G0), Y_(A_HAMM) + 0.42), 30, LIME, bo))
        # "Is that the biggest sofa possible?" ... "every sofa at once": ghost candidates flicker over it
        qo = gate(t, T["g_is"] - 0.2, T["g_is"] + 0.3, T["here"] - 0.6, T["here"] - 0.3) * o
        if qo > 0:
            g.add(label("the biggest possible?", (cx, 2.6), 46, INK, qo))
        fo = gate(t, T["every_sofa"] - 0.4, T["every_sofa"], T["here"] - 0.5, T["here"] - 0.3) * o
        if fo > 0:
            for i, gg in enumerate((0.5, 0.9, 1.6, 1.9)):
                k = bump(t, T["every_sofa"] - 0.3 + 0.35 * i, 1.0)
                if k > 0:
                    g.add(poly_m(sc(ham_pts(gg)), ICE, 0, 2.5, 0.6 * k * fo))
        return g

    # ============================================================ station 5: the carving
    def carve_stack(self, data, n, o, cur=None, cur_o=1.0) -> VGroup:
        g = VGroup()
        n = int(min(n, len(data)))
        for k in range(n):
            polys, walls = data[k]
            a = 0.45 if k == 0 else 0.2
            for P in polys:
                g.add(poly_m(self.cv(P), SHADE, a * o, 0, 0))
        for k in range(1, n):
            for Wl in data[k][1]:
                g.add(line_m(self.cv(Wl), ICE, 1.6, 0.16 * o))
        if cur is not None and 0 <= cur < len(data):
            polys, walls = data[cur]
            for P in polys:
                g.add(poly_m(self.cv(P), SHADE, 0.3 * cur_o, 0, 0))
            for Wl in walls:
                g.add(line_m(self.cv(Wl), ICE, 12, 0.15 * cur_o), line_m(self.cv(Wl), ICE, 4, 0.95 * cur_o))
        return g

    def st_carve(self):
        t, T = self.t(), self.T
        o = gate(t, T["here"] - 0.07, T["here"] - 0.05, PH["proof"] + 0.6, PH["proof"] + 1.8)
        if o <= 0:
            return VGroup()
        g = VGroup()
        fo = ease((t - T["k_every"] + 0.4) / 0.8) * o * (1 - ease((t - PH["phone"]) / 0.6))
        if fo > 0:
            g.add(poly_m(self.cv(ext(CBOX)), INK, 0.07 * fo, 0, 0))
        # Hammersley stack: one moving hallway, then every position stacks up; dims for the Gerver replay
        hs = o * (1 - ease((t - T["carve"] + 0.3) / 0.6))
        if hs > 0:
            n = 0.0
            if t > T["stack"]:
                n = 61 * ease((t - T["stack"]) / (T["any"] - 0.4 - T["stack"])) ** 1.4
            cur = None
            if T["let"] - 0.3 < t < T["k_fit"] + 1.6:
                k = ((t - T["let"] + 0.3) / 2.7) % 1.0
                cur = 1 + int(59 * k)
            elif T["stack"] < t < T["any"] - 0.4:
                cur = int(min(n, 60))
            elif T["any"] + 0.5 < t < T["k_hit"] + 0.2:
                cur = 1 + int(59 * ease((t - T["any"] - 0.5) / (T["k_hit"] - T["any"] - 0.6)))
            dimk = 1 - 0.5 * ease((t - T["path"] + 0.3) / 0.6)
            g.add(self.carve_stack(self.carve_h, n if t < T["any"] - 0.4 else 61, hs * dimk, cur, hs))
        # the sofa: held still and LIME; a faint outline while it is carved; "What's left" glows and lifts
        sofa_o = o * (1 - ease((t - T["k_every"] + 0.2) / 0.8))
        lo = ease((t - T["left"]) / 0.8) * hs
        if sofa_o > 0:
            g.add(self.sofa(self.cv(HAMM), LIME, sofa_o, 0.32))
        elif lo <= 0 and hs > 0:
            fl = 0.25 + 0.6 * bump(t, T["k_fit"] - 0.3, 1.0)
            g.add(poly_m(self.cv(HAMM), LIME, 0, 2.5, fl * hs))
        if lo > 0:
            g.add(self.sofa(self.cv(HAMM), LIME, lo, 0.42, lift=lo))
        ho = gate(t, T["hold"] - 0.1, T["hold"] + 0.3, T["k_every"] - 0.2, T["k_every"] + 0.2) * o
        if ho > 0:
            g.add(label("HELD STILL", self.cv(np.array([0.0, -0.45])), 34, LIME, ho))
        # the test dot: a wall passes through it, so it can't be sofa
        to = gate(t, T["any"] - 0.1, T["any"] + 0.3, T["left"] - 0.4, T["left"]) * o
        if to > 0:
            p = self.cv(np.array([0.05, 0.35]))
            g.add(dot(p, ROSE, 0.09, to))
            for tt in (T["through"], T["k_hit"]):
                b = bump(t, tt - 0.05, 0.7)
                if b > 0:
                    g.add(Circle(radius=0.12 + 0.45 * b).move_to([*p, 0]).set_stroke(ROSE, 5, b * to))
            g.add(xmark(p, 0.2, ROSE, to * ease((t - T["k_hit"] + 0.05) / 0.2), ease((t - T["k_hit"]) / 0.25)))
            g.add(label("can't be sofa", p + np.array([1.4, 0.45]), 30, ROSE, to * ease((t - T["through"] - 0.3) / 0.3)))
        # Gerver: the two corner paths, a smarter route, then the carve replays with his poses
        po = gate(t, T["path"] - 0.2, T["path"] + 0.2, T["carve"] - 0.2, T["carve"] + 0.4) * o
        if po > 0:
            k = ease((t - T["path"]) / 0.9)
            P = self.cv(HBITE[: max(2, int(len(HBITE) * k))])
            g.add(line_m(P, ICE, 14, 0.18 * po), line_m(P, ICE, 4, po))
            g.add(label("path 1", self.cv(np.array([0.85, -0.3])), 26, ICE, po))
        go = gate(t, T["smarter"] - 0.1, T["smarter"] + 0.3, T["carve"] - 0.2, T["carve"] + 0.4) * o
        if go > 0:
            k = ease((t - T["smarter"]) / 1.0)
            P = self.cv(GPATH[: max(2, int(len(GPATH) * k))])
            g.add(line_m(P, "#E9FBFF", 10, 0.2 * go), line_m(P, "#E9FBFF", 3, go))
            g.add(label("Gerver's path", self.cv(np.array([-0.95, -0.3])), 26, "#E9FBFF", go))
            mv = gate(t, T["slide1"] - 0.2, T["slide1"], T["again"] + 0.6, T["again"] + 0.9)
            if mv > 0:
                i = int(59 * ease((t - T["slide1"]) / (T["again"] + 0.6 - T["slide1"])))
                g.add(self.carve_stack(self.carve_g, 0, 0, 1 + i, mv * go))
        no = gate(t, T["1992"] - 0.1, T["1992"] + 0.3, T["carve"] - 0.3, T["carve"]) * o
        if no > 0:
            g.add(label("Joseph Gerver, 1992", self.cv(np.array([0.0, -0.95])), 34, INK, no))
        gs = o * (1 - ease((t - PH["phone"]) / 0.6))
        if t > T["carve"] - 0.2 and gs > 0:
            n = 61 * ease((t - T["carve"] - 0.1) / 1.6)
            cur = int(min(n, 60)) if n < 61 else None
            g.add(self.carve_stack(self.carve_g, n, gs, cur, gs))
        ge = ease((t - T["carve"] - 1.7) / 0.6) * o
        if ge > 0:
            g.add(self.sofa(self.cv(GERV), LIME, ge, 0.4, lift=ge))
            # "eighteen pieces": the outline traces once while a piece count ticks to 18
            k = ease((t - T["eighteen"] + 0.9) / 1.3)
            if 0 < k and t < PH["phone"]:
                P = self.cv(GERV[: max(2, int(len(GERV) * k))])
                g.add(line_m(P, "#F4FFD0", 7, ge))
                g.add(label(f"{max(1, int(round(18 * k)))} pieces", self.cv(np.array([0.0, 1.4])), 40, LIME,
                            ge * (1 - ease((t - T["g_two"]) / 0.4))))
        # phone: Hammersley's outline over Gerver's sofa; the gain flashes; a phone at true scale; the bite traced
        ph = gate(t, PH["phone"] - 0.1, PH["phone"] + 0.4, PH["proof"] + 0.6, PH["proof"] + 1.2) * o
        if ph > 0:
            ho2 = ease((t - T["first"] + 0.2) / 0.4) * ph
            g.add(poly_m(self.cv(HAMM), INK, 0, 2.5, 0.75 * ho2))
            sl = ease((t - T["first"] - 0.6) / 0.4) * (0.6 + 0.4 * np.sin(t * 6)) * ph
            for P in self.sliver:
                g.add(poly_m(self.cv(P), "#F4FFD0", 0.9 * sl, 2, sl))
            pf = ease((t - T["phone"] + 0.3) / 0.5) * ph
            if pf > 0:
                c = self.cv(np.array([1.95, 0.32]))
                w_, h_ = 0.075 * SC, 0.16 * SC
                g.add(RoundedRectangle(width=w_, height=h_, corner_radius=0.02).move_to([c[0] + 0.6 * (1 - pf), c[1], 0])
                      .set_fill("#1C2228", pf).set_stroke(INK, 1.5, pf))
                g.add(label("phone, to scale", (c[0], c[1] + 0.3), 12, INK, pf))
            bo = ease((t - T["p_bite"] + 0.1) / 0.8) * ph
            if bo > 0:
                P = self.cv(GPATH[: max(2, int(len(GPATH) * bo))])
                g.add(line_m(P, ICE, 12, 0.2 * ph), line_m(P, ICE, 4, ph))
        return g

    # ============================================================ station 6: the proof ruler, Baek
    def ry(self, v):
        return -1.45 + (v - 2.0) * 8.6

    def st_proof(self):
        t, T = self.t(), self.T
        o = gate(t, PH["proof"] - 1.2, PH["proof"] - 0.2, END + 1, END + 2)
        if o <= 0:
            return VGroup()
        x0 = X["proof"]
        rx = x0 - 0.6
        g = VGroup(line_m([(rx, self.ry(2.0)), (rx, self.ry(2.5))], AXIS, 5, o))
        for i, v in enumerate(np.arange(2.0, 2.501, 0.05)):
            big = i % 2 == 0
            g.add(line_m([(rx - (0.22 if big else 0.12), self.ry(v)), (rx, self.ry(v))], DIM, 2.5, o))
            if big:
                g.add(label(f"{v:.1f}", (rx - 0.35, self.ry(v)), 26, DIM, o, "r", MONO))
        g.add(label("floor, m²", (rx, self.ry(2.5) + 0.35), 26, DIM, o))
        lock = ease((t - T["b_best"] + 0.25) / 0.5)
        ceil_v = 2.37 + (A_GERV - 2.37) * lock
        # Gerver's mark
        g.add(line_m([(rx - 0.3, self.ry(A_GERV)), (rx + 0.5, self.ry(A_GERV))], LIME, 6, o))
        g.add(label("Gerver's sofa  2.219", (rx + 0.7, self.ry(A_GERV)), 32, LIME, o, "l"))
        g.add(dot((rx, self.ry(A_GERV)), LIME, 0.07, o))
        G = GERV * 0.9
        gi = o * (1 - 0.6 * ease((t - T["endless"] + 0.2) / 0.3) * (1 - ease((t - T["2018"] + 1.2) / 0.4)))
        g.add(self.sofa(np.column_stack([x0 - 4.4 + G[:, 0], -0.35 - G[:, 1]]), LIME, gi, 0.32, lift=0.6))
        g.add(label("Gerver's sofa", (x0 - 4.4, -1.7), 30, LIME, gi))
        # 1966 tag
        yo = ease((t - T["1966"] + 0.1) / 0.4) * o * (1 - ease((t - T["2018"] + 0.4) / 0.4))
        if yo > 0:
            g.add(label("1966: first asked", (x0 + 4.0, 2.6), 34, INK, yo))
        # endless shapes: candidates rise on the ruler and fall back
        eo = gate(t, T["endless"] - 0.3, T["endless"], T["2018"] - 1.4, T["2018"] - 1.0) * o
        if eo > 0:
            for i, (gg, top, kind) in enumerate(self.cands):
                t0 = T["endless"] + 0.42 * i
                k = (t - t0) / 1.2
                if 0 < k < 1:
                    v = 2.0 + (top - 2.0) * np.sin(PI * min(k * 1.4, 1.0)) ** 0.7
                    P = ham_pts(gg) * 0.75
                    c = np.array([x0 - 4.4, 1.0])
                    g.add(poly_m(np.column_stack([c[0] + P[:, 0], c[1] - P[:, 1] + 0.4]), ICE, 0.12 * eo, 2.5, 0.8 * eo))
                    g.add(line_m([(rx - 0.4, self.ry(v)), (rx + 0.4, self.ry(v))], ICE, 5, eo))
                    if k > 0.7:
                        g.add(xmark((c[0], c[1]), 0.25, ROSE, eo))
            g.add(label("every shape, every path?", (x0 - 4.4, 2.55), 32, INK, eo))
        # the 2018 ceiling, then it drops onto Gerver on "best"
        co = ease((t - T["ceiling"] + 0.2) / 0.5) * o
        if co > 0:
            col = ROSE if lock < 1 else LIME
            g.add(line_m([(rx - 0.6, self.ry(ceil_v)), (rx + 0.6 + 4.0 * (1 - lock), self.ry(ceil_v))], col, 7, co))
            if lock < 0.5:
                g.add(label("no sofa beats 2.37", (rx + 0.7, self.ry(ceil_v) + 0.4), 32, ROSE, co * (1 - 2 * lock), "l"))
                g.add(label("2018: computer-assisted ceiling", (rx + 0.7, self.ry(ceil_v) + 0.95), 26, DIM,
                            co * (1 - 2 * lock) * ease((t - T["2018"]) / 0.4) if t > T["ceiling"] else 0, "l"))
            qo = ease((t - T["between"] + 0.2) / 0.5) * o * (1 - lock)
            if qo > 0:
                h = self.ry(ceil_v) - self.ry(A_GERV)
                g.add(Rectangle(width=0.8, height=max(h - 0.1, 0.01)).move_to([rx + 0.1, (self.ry(ceil_v) + self.ry(A_GERV)) / 2, 0])
                      .set_fill(ROSE, 0.16 * qo).set_stroke(width=0))
                g.add(label("?", (rx + 0.1, (self.ry(ceil_v) + self.ry(A_GERV)) / 2), 64, ROSE, qo))
        # Baek
        bo = ease((t - T["2024"] + 0.2) / 0.4) * o
        if bo > 0:
            g.add(label("2024", (x0 + 4.4, 2.6), 40, INK, bo))
            no = ease((t - T["jineon"]) / 0.4) * o
            g.add(label("Jineon Baek", (x0 + 4.4, 2.0), 34, INK, no))
            k = ease((t - T["hundred"] + 0.2) / (T["pages"] + 0.3 - T["hundred"] + 0.2))
            if k > 0:
                n = int(round(119 * k))
                for i in range(min(n // 8 + 1, 15)):
                    g.add(Rectangle(width=0.9, height=0.62).move_to([x0 + 4.5 + 0.025 * i, -0.9 + 0.045 * i, 0])
                          .set_fill("#EDEAE2", 0.95 * bo).set_stroke("#9AA3A9", 1, bo))
                g.add(label(f"{n} pages", (x0 + 4.6, -1.75), 36, INK, bo))
            if lock > 0:
                g.add(label("the best possible", (rx + 0.7, self.ry(A_GERV) - 0.5), 32, LIME, lock * o, "l"))
            fo2 = ease((t - T["formal"] + 0.1) / 0.4) * o
            if fo2 > 0:
                g.add(label("PROOF UNDER FORMAL REVIEW", (x0 + 4.4, 1.45), 22, DIM, fo2))
        return g

    # ============================================================ HUD: the floor scoreboard, recap tiles, corner notes
    def score(self, t):
        """(value, decimals, colour) of the floor counter, or None when hidden."""
        T = self.T
        if t < T["how"] - 0.1 or t > PH["proof"] - 0.3:
            return None
        if t < T["about"] - 0.3:
            k = ease((t - T["c_one"] + 0.3) / 0.6)
            return k, 2, LIME if k >= 1 else DIM
        if t < T["lets"]:
            k = ease((t - T["two2"] - 0.2) / 1.0)
            return 1 + (A_GERV - 1) * k, 2 if k < 1 else 1, LIME if k >= 1 else INK
        if t < PH["halfcircle"]:
            if t < T["l_longer"]:
                return 0.0, 2, DIM
            return 1.05, 2, ROSE if t > T["jams"] else DIM
        if t < PH["split"]:
            k = ease((t - T["h_about"] - 0.2) / 1.4)
            return PI / 2 * k, 2, LIME if k >= 1 else DIM
        if t < PH["bite"]:
            k = ease((t - T["s_longer"] + 0.1) / 1.2)
            col = ROSE if t > T["hits"] else (DIM if k > 0 else LIME)
            return PI / 2 + G0 * k, 2, col
        if t < PH["tradeoff"]:
            k = ease((t - T["scoop"] - 0.6) / 1.0)
            return PI / 2 + G0 + (A_HAMM - PI / 2 - G0) * k, 2, LIME if t > T["clears"] else (DIM if k > 0 else ROSE)
        if t < PH["biggest"]:
            gp = self.gap_at(t)
            col = ROSE if T["notq"] - 0.05 < t < T["best"] + 0.4 else (LIME if t > T["best"] + 0.4 or t < T["t_pull"] + 0.6 else DIM)
            return ham_area(gp), 2, col
        if t < T["g_two"]:
            return A_HAMM, 2, LIME
        k = ease((t - T["g_two"]) / (T["nine"] - T["g_two"]))
        return A_HAMM + (A_GERV - A_HAMM) * k, 3, LIME

    def hud_layer(self):
        t, T = self.t(), self.T
        g = VGroup()
        s = self.score(t)
        if s is not None:
            v, dec, col = s
            o = ease((t - T["how"] + 0.1) / 0.4) * (1 - ease((t - PH["proof"] + 0.9) / 0.5))
            prefix = "≈ " if (dec == 1) else ""
            txt = f"{math.floor(v * 1000 + 1e-9) / 1000:.3f}" if dec == 3 else f"{v:.{dec}f}"
            num = glyphs(prefix + txt, 54, col, MONO).copy().set_fill(col, o)
            num.move_to([-2.3, 3.38, 0])
            g.add(num)
            g.add(label("FLOOR", (num.get_left()[0] - 0.25, 3.36), 24, DIM, o, "r"))
            g.add(label("m²", (num.get_right()[0] + 0.15, 3.4), 30, col, o, "l"))
        # recap tiles (split)
        for i, (txt, tt) in enumerate((("square  1.00", T["s_sq"]), ("half circle  1.57", T["s_half"]))):
            ro = gate(t, tt - 0.2, tt + 0.2, T["cut"] - 0.4, T["cut"] - 0.1)
            if ro > 0:
                lab = label(txt, (-6.5, 1.25 - 0.62 * i), 30, INK, ro, "l")
                pill = RoundedRectangle(corner_radius=0.12, width=lab.width + 0.4, height=0.5).move_to(lab)
                g.add(pill.set_fill(interpolate_color(ManimColor(BG), ManimColor(INK), 0.12), 0.9 * ro).set_stroke(width=0), lab)
        for t0, t1, a, b in ((T["lets"] + 0.4, PH["halfcircle"] + 0.6, "TRY 1", "a longer box"),
                             (PH["halfcircle"] + 0.6, PH["split"] + 0.6, "TRY 2", "a half circle"),
                             (PH["split"] + 0.6, PH["tradeoff"] + 0.6, "TRY 3", "split + block"),
                             (PH["tradeoff"] + 0.6, T["g_is"] - 0.3, "TRY 4", "a wider gap?")):
            so = gate(t, t0, t0 + 0.4, t1 - 0.4, t1)
            if so > 0:
                g.add(label(a, (-6.7, 2.55), 40, DIM, so, "l"), label(b, (-6.7, 2.0), 32, INK, 0.85 * so, "l"))
        notes = [
            (T["stack"] - 0.4, PH["phone"] - 0.3, "SHOWN WITH 60 POSITIONS; THE REAL PATH IS SMOOTH"),
            (T["phone"] - 0.3, PH["proof"] - 0.3, "PHONE ~7.5 × 16 CM"),
        ]
        for t0, t1, txt in notes:
            no = gate(t, t0, t0 + 0.4, t1 - 0.3, t1)
            if no > 0:
                g.add(label(txt, (6.75, 3.68), 18, DIM, 0.85 * no, "r"))
        if len(g) == 0:
            return g
        return self.screen(g)
