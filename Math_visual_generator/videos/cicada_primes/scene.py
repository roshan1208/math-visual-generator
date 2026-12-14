"""Why some insects count in prime numbers (periodical cicadas, 13 and 17 years).

One persistent world, travelled by one scale journey (identity: scale_journey):
  F  a forest cross-section (trees above, roots and nymphs below)         hook, nymph, swarm, ending
  R  deep in the soil, the strata become seven race lanes (12..18 years)  race, twelve, score, payoff, hole
  W  two friends' shift calendars beside the lanes                        why
  C  a century ruler (1780..2260) and a schematic range map above it      cold open, promise, 2024
  H  short timelines under the ruler                                      hybrid, verdict
Central device: soil-strata race lanes; an emergence is a burrow bursting up through the lane's surface,
a hunter boom is a red beam dropping through the strata. Everything is a pure function of the clock.
"""
from __future__ import annotations

import math

import numpy as np

from base import *

RED, PALE = AMBER, ICE
BODY = "#3A3A3A"
SOIL = "#1B1B1B"
G0 = 0.55
RY, CY, MY, HY = -20.0, -60.0, -47.6, -72.0
WX = 16.0
MX = -2.3
FW, FH = config.frame_width, config.frame_height


def w(s: str, word: str, k: int = 1) -> float:
    return cue(s, word, k)


def ez(x: float) -> float:
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def eo(x: float) -> float:
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def kf(t: float, keys) -> float:
    """Eased keyframes [(t, v), ...]; equal neighbours hold."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t < t1:
            return v1 if t1 - t0 < 1e-6 else v0 + (v1 - v0) * ez((t - t0) / (t1 - t0))
    return keys[-1][1]


def wa(t, a, b, fi=0.35, fo=0.35) -> float:
    return min(ez((t - a) / fi), ez((b - t) / fo))


def P(x, y):
    return np.array([x, y, 0.0])


# ---------------- batched cicadas ----------------
def _pts(*mobs):
    return np.concatenate([m.points for mob in mobs for m in mob.family_members_with_points()])[:, :2]


_WING = _pts(Ellipse(width=0.36, height=1.18).rotate(-0.2).shift([-0.13, -0.3, 0]),
             Ellipse(width=0.36, height=1.18).rotate(0.2).shift([0.13, -0.3, 0]))
_BODY = _pts(Ellipse(width=0.36, height=0.66).shift([0, -0.26, 0]), Ellipse(width=0.5, height=0.44).shift([0, 0.1, 0]),
             Ellipse(width=0.56, height=0.22).shift([0, 0.38, 0]))
_EYES = _pts(Circle(radius=0.095).shift([-0.27, 0.39, 0]), Circle(radius=0.095).shift([0.27, 0.39, 0]))
_LEAF11 = _pts(Circle(radius=0.11))
_LEAF12 = _pts(Circle(radius=0.12))
_NYMPH = _pts(Ellipse(width=0.5, height=0.74).shift([0, -0.06, 0]), Ellipse(width=0.48, height=0.28).shift([0, 0.36, 0]),
              *[Ellipse(width=0.09, height=0.3).rotate(sg * a).shift([sg * x, y, 0])
                for sg in (-1, 1) for a, x, y in ((0.7, 0.3, 0.24), (1.2, 0.3, -0.02), (2.2, 0.27, -0.26))])


def place(tpl, items) -> np.ndarray:
    it = np.asarray(items, float).reshape(-1, 4)
    if len(it) == 0:
        return np.zeros((0, 3))
    c, s = np.cos(it[:, 3]), np.sin(it[:, 3])
    px, py = tpl[None, :, 0] * it[:, 2, None], tpl[None, :, 1] * it[:, 2, None]
    X = px * c[:, None] - py * s[:, None] + it[:, 0, None]
    Y = px * s[:, None] + py * c[:, None] + it[:, 1, None]
    return np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)


def fillm(pts, color, op) -> VMobject:
    m = VMobject(fill_color=color, fill_opacity=op, stroke_width=0)
    m.set_points(pts)
    return m


def bugs(items, eye=RED, body=BODY, wing=0.38, op=1.0) -> VGroup:
    g = VGroup()
    if len(items) == 0 or op <= 0.003:
        return g
    g.add(fillm(place(_BODY, items), body, op))
    if wing > 0:
        wm = fillm(place(_WING, items), INK, wing * op)
        wm.set_stroke(INK, 1.1, 0.55 * op)
        g.add(wm)
    g.add(fillm(place(_EYES, items), eye, op))
    return g


def nymphs(items, op=1.0, eye=RED, body=PALE) -> VGroup:
    g = VGroup()
    if len(items) == 0 or op <= 0.003:
        return g
    g.add(fillm(place(_NYMPH, items), body, op), fillm(place(_EYES, items), eye, op))
    return g


def disc(p, r, color, op) -> Circle:
    return Circle(radius=r, stroke_width=0, fill_color=color, fill_opacity=op).move_to(P(p[0], p[1]))


def halo(p, r, color, op, n=4) -> VGroup:
    """Concentric translucent discs: a cheap soft glow (safe inside redraws)."""
    return VGroup(*[disc(p, r * k / n, color, op / n) for k in range(n, 0, -1)])


def G(s, size, color=INK, font=MONO, at=(0, 0), anchor="c", op=1.0, sc=1.0) -> VMobject:
    m = glyphs(s, size, color, font)
    if sc != 1.0:
        m.scale(sc)
    if op < 1:
        m.set_fill(opacity=op)
    p = P(at[0], at[1])
    if anchor == "c":
        m.move_to(p)
    elif anchor == "l":
        m.shift(p - m.get_left())
    else:
        m.shift(p - m.get_right())
    return m


def bird(x, y, s, flap, color=INK, op=1.0) -> Polygon:
    f = 0.38 * math.sin(flap)
    pts = [(-1, 0.12 + f), (-0.55, 0.3 + 0.6 * f), (-0.12, 0.06), (0, 0.16), (0.12, 0.06), (0.55, 0.3 + 0.6 * f),
           (1, 0.12 + f), (0.5, 0.1), (0.1, -0.16), (-0.1, -0.16), (-0.5, 0.1)]
    return Polygon(*[P(x + px * s, y + py * s) for px, py in pts], fill_color=color, fill_opacity=op, stroke_width=0)


def bez(ctrl, u):
    a, b, c, d = [np.asarray(p, float) for p in ctrl]
    return (1 - u) ** 3 * a + 3 * (1 - u) ** 2 * u * b + 3 * (1 - u) * u * u * c + u ** 3 * d


def lay(n, rows, center, sp):
    """n tokens in `rows` rows; tokens that don't fit the full grid sit in one extra column (the leftover)."""
    cols = n // rows
    full = rows * cols
    extra = n - full
    width = cols + (1 if extra else 0)
    out = []
    for i in range(n):
        if i < full:
            r, c = divmod(i, cols)
        else:
            r, c = i - full, cols
        out.append((center[0] + (c - (width - 1) / 2) * sp, center[1] + ((rows - 1) / 2 - r) * sp))
    return out, list(range(full, n))


# ---------------- forest geometry (stage F) ----------------
TREES = [(-4.6, 1.0), (0.9, 0.85), (5.0, 0.95)]   # (x, scale)
ROOT_A = [(0.95, 0.45), (1.15, -0.2), (1.55, -0.7), (2.65, -1.45)]
ROOT_B = [(-4.55, 0.45), (-4.35, -0.35), (-3.95, -1.0), (-2.95, -1.75)]
UA, UB = 0.72, 0.7
NA = bez(ROOT_A, UA)[:2] + np.array([0.0, 0.1])
NB = bez(ROOT_B, UB)[:2] + np.array([0.0, 0.1])
TWIG = np.array([2.15, 2.62])
GROUND_IN = np.array([2.42, G0 + 0.02])


def ground_y(x):
    return G0 + 0.05 * math.sin(0.8 * x) + 0.03 * math.sin(2.3 * x + 1)


def branches(x, s):
    """(start, end) for a tree's branches; heights above G0."""
    top = G0 + 3.3 * s
    out = [((x, G0 + 1.9 * s), (x - 1.25 * s, G0 + 2.75 * s)), ((x, G0 + 2.3 * s), (x + 1.35 * s, G0 + 3.0 * s)),
           ((x, G0 + 2.8 * s), (x - 0.9 * s, G0 + 3.5 * s)), ((x, G0 + 3.0 * s), (x + 0.75 * s, G0 + 3.7 * s)),
           ((x, top - 0.1), (x + 0.1, top + 0.9 * s))]
    return out


# ---------------- race geometry (stage R) ----------------
LANES = list(range(12, 19))
XL = -4.0
HUNT_P = [2, 3, 4, 5, 6]


def lane_base_y(c):
    return 2.15 - 0.74 * (c - 12)


def meets(c, cur, ps):
    return sum(int(cur // (c * p // math.gcd(c, p))) for p in ps)


# ---------------- ruler geometry (stage C) ----------------
def xc(year):
    return (year - 1913.5) * 0.05


XIX = [1803 + 13 * n for n in range(-1, 36) if 1785 <= 1803 + 13 * n <= 2262]
XIII = [1803 + 17 * n for n in range(-1, 28) if 1785 <= 1803 + 17 * n <= 2262]
SHARED = [1803, 2024, 2245]
L13Y, L17Y = CY + 0.5, CY - 0.5


def mp(lon, lat):
    return P(MX + (lon + 89.25) * 1.1 * 0.766, MY + (lat - 39.75) * 1.1)


ILLINOIS = [(-90.64, 42.51), (-87.8, 42.49), (-87.52, 41.71), (-87.53, 39.35), (-87.6, 38.85), (-87.95, 38.45),
            (-88.06, 37.8), (-88.13, 37.47), (-88.45, 37.4), (-88.6, 37.13), (-89.15, 37.0), (-89.5, 37.33),
            (-89.45, 37.6), (-89.9, 37.9), (-90.2, 38.1), (-90.35, 38.5), (-90.18, 38.75), (-90.6, 38.9),
            (-90.95, 39.25), (-91.42, 39.85), (-91.45, 40.2), (-91.12, 40.7), (-91.1, 40.95), (-90.95, 41.2),
            (-90.6, 41.5), (-90.2, 41.8), (-90.15, 42.1)]
TOUCH = [(-90.25, 40.35), (-89.7, 40.45), (-89.2, 40.4), (-88.7, 40.5), (-88.25, 40.42)]
ZONE = mp(-89.2, 40.42)


class CicadaPrimes(BaseScene):
    def construct(self):
        self.init_stage()
        self.precompute()
        self.build_soil()
        self.build_forest()
        self.build_race()
        self.build_why()
        self.build_ruler()
        self.build_map()
        self.build_hybrid()
        self.build_verdict()
        self.build_finale()
        self.camera_plan()
        self.sounds()
        self.run_to(END)
        self.finish_stage()

    # ================= infrastructure =================
    def show(self, mob, wins, fade=0.35):
        """Clock-driven visibility over several windows (a, b[, fade_in, fade_out]); never removed."""
        fam = [m for m in mob.get_family() if isinstance(m, VMobject)]
        base = [(m.get_fill_opacity(), m.get_stroke_opacity()) for m in fam]
        W = [(x[0], x[1], x[2] if len(x) > 2 else fade, x[3] if len(x) > 3 else fade) for x in wins]
        last = [None]

        def upd(m):
            t = self.t()
            a = round(max(min(ez((t - a0) / fi), ez((b0 - t) / fo)) for a0, b0, fi, fo in W), 3)
            if a != last[0]:
                last[0] = a
                for sm, (f, s) in zip(fam, base):
                    sm.set_fill(opacity=f * a, family=False)
                    sm.set_stroke(opacity=s * a, family=False)

        mob.add_updater(upd)
        upd(mob)
        self.add(mob)
        return mob

    def canopy(self, a):
        g = VGroup()
        for col in ("#2B2B2B", "#333333", "#3D3D3D"):
            ds = [Circle(radius=r).move_to(P(p[0], p[1])) for p, r, c in self.canopy_parts if c == col]
            g.add(VGroup(*ds).set_fill(col, 0.85 * a).set_stroke(width=0))
        return g

    def layer(self, fn, wins, z=0):
        def f():
            t = self.t()
            if not any(a <= t <= b for a, b in wins):
                return VGroup()
            g = fn(t)
            if z:
                g.set_z_index(z)
            return g

        m = redraw(f)
        self.add(m)
        return m

    def precompute(self):
        self.T = {
            "cut_forest": 2.25,
            "dive_R": w("swarm", "waiting") + 0.35,
            "cut_C": w("hole", "2024"),
            "cut_end": w("ending", "Next") - 0.15,
            "W_in": w("why", "Picture") - 0.3,
            "W_out": w("score", "So") - 0.2,
        }
        self.T["micro"] = w("nymph", "It") - 0.15

    # ================= soil and strata (the dive between stages) =================
    def build_soil(self):
        xs = np.linspace(-9, 9, 120)
        top = [P(x, ground_y(x)) for x in xs]
        soil = Polygon(*top, P(9, -17.2), P(-9, -17.2), fill_color=SOIL, fill_opacity=1, stroke_width=0)
        surf = VMobject(stroke_color="#6A6A6A", stroke_width=2.2).set_points_smoothly(top)
        rng = np.random.default_rng(4)
        peb = []
        for _ in range(700):
            x, y = rng.uniform(-8.5, 8.5), rng.uniform(-16.8, 0.2)
            peb.append(Ellipse(width=rng.uniform(0.05, 0.2), height=rng.uniform(0.04, 0.1)).move_to(P(x, y)).rotate(rng.uniform(0, 3)))
        pebbles = VGroup(*peb).set_fill("#333333", 1).set_stroke(width=0)
        strata = VGroup()
        for k, y0 in enumerate(np.arange(-3.6, -16.5, -1.25)):
            pts = [P(x, y0 + 0.12 * math.sin(0.6 * x + k) + 0.05 * math.sin(1.7 * x)) for x in np.linspace(-9, 9, 60)]
            strata.add(VMobject(stroke_color="#2C2C2C", stroke_width=4).set_points_smoothly(pts))
        self.add(soil, pebbles, strata, surf)

    # ================= stage F: the forest =================
    def build_forest(self):
        trunks, limbs = VGroup(), VGroup()
        self.tips = []
        for x, s in TREES:
            h = 3.3 * s
            trunks.add(Polygon(P(x - 0.27 * s, G0 - 0.05), P(x + 0.27 * s, G0 - 0.05), P(x + 0.1 * s, G0 + h + 0.9 * s),
                               P(x - 0.1 * s, G0 + h + 0.9 * s), fill_color="#3A3A3A", fill_opacity=1,
                               stroke_color="#7A7A7A", stroke_width=2))
            for a, b in branches(x, s):
                limbs.add(Line(P(*a), P(*b), stroke_color="#6E6E6E", stroke_width=6 * s))
                self.tips.append(np.array(b))
        twig = Line(P(1.0, 2.25), P(2.45, 2.7), stroke_color="#5E5E5E", stroke_width=3.2)
        roots = VGroup()
        for (x, s), extra in zip(TREES, (ROOT_B, ROOT_A, None)):
            for dx, dy in ((-1.3, -1.2), (1.2, -1.5), (-0.4, -2.2), (0.6, -1.0)):
                roots.add(CubicBezier(P(x, G0 - 0.05), P(x + 0.2 * dx, G0 - 0.5), P(x + 0.7 * dx, G0 + 0.6 * dy),
                                      P(x + dx, G0 + dy)).set_stroke("#4A4A4A", 5 * s))
        for ctrl in (ROOT_A, ROOT_B):
            roots.add(CubicBezier(*[P(*p) for p in ctrl]).set_stroke("#6A6A6A", 5.5))
        self.add(roots, trunks, limbs, twig)
        rng = np.random.default_rng(7)
        self.leaves = np.array([tip + rng.normal(0, 0.28, 2) for tip in self.tips for _ in range(14)])
        self.annual = [np.array([x + 0.13 * s * sg, G0 + h * s]) for (x, s), sg, h in zip(TREES * 2, (1, -1, 1, -1, 1, -1), (1.2, 1.6, 0.9, 2.1, 1.5, 1.1))]
        cl = []
        for k, tip in enumerate(self.tips):
            for j in range(9):
                cl.append((tip + rng.normal(0, 0.32, 2), rng.uniform(0.18, 0.36), ["#2B2B2B", "#333333", "#3D3D3D"][rng.integers(3)]))
        self.canopy_parts = cl

        tm = self.T
        # hook: summer leaves, annual cicadas singing, a year ticker
        def summer(t):
            g = VGroup()
            te = tm["cut_end"]
            leaf = max(wa(t, 2.2, 8.6, 0.01, 0.8), wa(t, te, END + 1, 0.01, 0.5))
            if leaf > 0:
                g.add(self.canopy(leaf))
            sing = max(wa(t, 2.4, 8.0, 0.3, 0.6), wa(t, te + 0.2, w("ending", "quiet"), 0.3, 1.0))
            if sing > 0:
                g.add(bugs([(x, y, 0.3, 0.0) for x, y in self.annual], eye="#1E1E1E", body="#7A7A7A", op=sing))
                for k, (x, y) in enumerate(self.annual):
                    for j in range(2):
                        a = ((t * 1.3 + 0.37 * k + 0.5 * j) % 1.0)
                        r = 0.3 + 0.8 * a
                        arc = Arc(radius=r, start_angle=-0.5, angle=1.0, arc_center=P(x, y)).set_stroke(INK, 3, (1 - a) * 0.6 * sing)
                        g.add(arc, arc.copy().rotate(PI, about_point=P(x, y)))
            return g

        self.layer(summer, [(tm["cut_forest"], 8.7), (tm["cut_end"], END)])
        yrs = [w("hook", "The") + 0.5 * k for k in range(6)]
        for k, t0 in enumerate(yrs):
            lab = self.pin(Text(f"SUMMER {2020 + k}", font=MONO, font_size=20, color=PALE).move_to(P(5.2, 3.4)))
            self.show(lab, [(t0, (yrs[k + 1] if k + 1 < len(yrs) else w("hook", "But") + 0.4), 0.08, 0.08)])

        # nymph A and B, their tally rings and numerals
        def tally(c, n, filled, r, op, col=RED):
            ang = [PI / 2 - TAU * k / n for k in range(n)]
            a = np.array([[c[0] + r * math.cos(q), c[1] + r * math.sin(q), 0] for q in ang])
            b = np.array([[c[0] + (r + 0.09 * r / 0.3) * math.cos(q), c[1] + (r + 0.09 * r / 0.3) * math.sin(q), 0] for q in ang])
            g = VGroup()
            k = int(filled)
            if k < n:
                g.add(segments(a[k:], b[k:], stroke_color="#3C3C3C", stroke_width=3.5 * r / 0.3, stroke_opacity=op))
            if k > 0:
                g.add(segments(a[:k], b[:k], stroke_color=col, stroke_width=3.5 * r / 0.3, stroke_opacity=op))
            return g

        self.tally = tally
        tA, tB = w("hook", "some"), w("hook", "Others")

        def hook_nymphs(t):
            g = VGroup()
            for c, n, t0, t1 in ((NA, 17, tA + 0.6, w("hook", "years") + 0.1), (NB, 13, tB + 0.4, w("hook", "thirteen") + 0.5)):
                lit_ = ez((t - t0 + 0.6) / 0.5) * ez((w("promise", "A") + 0.2 - t) / 0.5)
                if lit_ > 0:
                    g.add(halo(c, 0.55, RED, 0.12 * lit_))
                    g.add(tally(c, n, n * ez((t - t0) / (t1 - t0)), 0.42, lit_))
            out = ez((w("promise", "A") + 0.3 - t) / 0.4)
            g.add(nymphs([(NA[0], NA[1], 0.3, 2.5 + 0.05 * math.sin(2 * t)), (NB[0], NB[1], 0.3, 2.4 + 0.05 * math.sin(2 * t + 1))], op=out))
            return g

        self.layer(hook_nymphs, [(7.0, w("promise", "A") + 0.3)])
        n17 = Text("17", font=MATH_FONT, font_size=64, color=INK).move_to(P(NA[0] + 1.0, NA[1] + 0.55))
        n13 = Text("13", font=MATH_FONT, font_size=64, color=INK).move_to(P(NB[0] + 1.0, NB[1] + 0.6))
        t_out = w("promise", "A") + 0.1
        self.show(VGroup(glow(n17, RED, 0.2, 0.0), n17), [(tA + 0.7, t_out)])
        self.show(n13, [(tB + 0.5, t_out)])
        n12 = Text("12", font=MATH_FONT, font_size=50, color=DIM).move_to(P(-1.0, -0.35))
        n15 = Text("15", font=MATH_FONT, font_size=50, color=DIM).move_to(P(0.2, -2.2))
        self.show(n12, [(w("hook", "twelve") - 0.2, w("hook", "Thirteen", 2) - 0.1)])
        self.show(n15, [(w("hook", "fifteen") - 0.2, w("hook", "Thirteen", 2) - 0.1)])

        def strikes(t):
            g = VGroup()
            for m, t0 in ((n12, w("hook", "twelve") + 0.2), (n15, w("hook", "fifteen") + 0.2)):
                a = ez((t - t0) / 0.3) * ez((w("hook", "Thirteen", 2) - 0.1 - t) / 0.3)
                if a > 0:
                    l, r = m.get_left() + LEFT * 0.1 + DOWN * 0.05, m.get_right() + RIGHT * 0.1 + UP * 0.05
                    g.add(Line(l, l + (r - l) * eo((t - t0) / 0.3), stroke_color=RED, stroke_width=6, stroke_opacity=a))
            tp = w("hook", "prime")
            for m, t0 in ((n13, w("hook", "Thirteen", 2)), (n17, w("hook", "seventeen", 2))):
                a = ez((t - t0) / 0.25) * ez((t_out - t) / 0.3)
                if a > 0:
                    l = m.get_corner(DL) + DOWN * 0.08
                    g.add(Line(l, l + RIGHT * m.width * eo((t - t0) / 0.4), stroke_color=INK, stroke_width=4, stroke_opacity=a))
                ap = ez((t - tp) / 0.3) * ez((t_out - t) / 0.3)
                if ap > 0:
                    g.add(halo(m.get_center()[:2], 0.7, RED, 0.14 * ap))
                    g.add(G("PRIME", 18, RED, at=(m.get_center()[0], m.get_bottom()[1] - 0.22), op=ap))
            return g

        self.layer(strikes, [(15.5, t_out + 0.4)])

        # promise: twelve splits into rectangles, thirteen won't; then rows of 13 and 17
        c0 = (-0.6, -0.75)
        t12, t3x4 = w("promise", "prime") - 0.1, w("promise", "splits") + 0.15
        t13, t1row = w("promise", "evenly") + 0.45, w("promise", "one") - 0.05
        L1, _ = lay(12, 1, c0, 0.42)
        L2, _ = lay(12, 2, c0, 0.48)
        L3, _ = lay(12, 3, c0, 0.48)
        L13a, left_a = lay(13, 2, c0, 0.48)
        L13b, _ = lay(13, 1, c0, 0.4)
        tq = w("promise", "So")
        R13, _ = lay(13, 1, (c0[0], c0[1] + 0.4), 0.33)
        R17, _ = lay(17, 1, (c0[0], c0[1] - 0.35), 0.33)

        def prime_dots(t):
            g = VGroup()
            out = ez((w("promise", "best") - 0.1 - t) / 0.4)
            items, lefts = [], []
            for i in range(30):
                if i < 12:
                    keys = [(t12, L1[i]), (t12 + 0.45, L2[i]), (t3x4, L2[i]), (t3x4 + 0.5, L3[i]), (t13, L3[i]),
                            (t13 + 0.45, L13a[i]), (t1row, L13a[i]), (t1row + 0.5, L13b[i]), (tq + 0.3, L13b[i]), (tq + 0.9, R13[i])]
                elif i == 12:
                    keys = [(t13, (c0[0] + 3.4, c0[1] + 1.0)), (t13 + 0.45, L13a[i]), (t1row, L13a[i]), (t1row + 0.5, L13b[i]),
                            (tq + 0.3, L13b[i]), (tq + 0.9, R13[i])]
                else:
                    keys = [(tq + 0.5, R17[i - 13])]
                t_in = {True: t12 - 0.3 + 0.03 * i}.get(i < 12, t13 - 0.2 if i == 12 else tq + 0.5 + 0.04 * (i - 13))
                a = ez((t - t_in) / 0.3) * out
                if a <= 0:
                    continue
                stag = 0.025 * i
                x = kf(t - stag, [(k[0], k[1][0]) for k in keys])
                y = kf(t - stag, [(k[0], k[1][1]) for k in keys])
                wob = 0.06 * math.sin(9 * t + i) * gate(t, w("promise", "An"), w("promise", "An") + 0.3, w("promise", "arithmetic") + 0.6, w("promise", "arithmetic") + 0.9)
                items.append((x, y, 0.3 * a, wob))
                if i == 12 and t13 + 0.45 <= t < t1row + 0.1:
                    lefts.append((x, y))
            g.add(nymphs(items, op=1.0))
            for x, y in lefts:
                g.add(Circle(radius=0.24).move_to(P(x, y)).set_stroke(RED, 4, 0.9))
            lab = ez((t - tq - 0.6) / 0.4) * out
            if lab > 0:
                g.add(G("13", 30, INK, MATH_FONT, (c0[0] - 2.75, R13[0][1]), op=lab), G("17", 30, INK, MATH_FONT, (c0[0] - 3.4, R17[0][1]), op=lab))
                qa = ez((t - w("promise", "prime", 2)) / 0.4) * out
                if qa > 0:
                    q = G("?", 90, RED, MATH_FONT, (c0[0] + 3.55, c0[1] + 0.05), op=qa)
                    g.add(halo(q.get_center()[:2], 0.7 * (1 + 0.06 * math.sin(4 * t)), RED, 0.25 * qa), q)
            return g

        self.layer(prime_dots, [(t12 - 0.4, w("promise", "best") + 0.4)])

        # nymph section: egg, hatch, fall, dig, root, growth, the count, the peach-tree inset
        t_h, t_f, t_dig, t_root = w("nymph", "hatches"), w("nymph", "drops"), w("nymph", "digs"), w("nymph", "Down")
        self.springs = [w("nymph", "sap", 2)] + [w("nymph", "cicada", 2) + 0.7 * k for k in range(16)]
        t_up = w("swarm", "When")

        def nymph_pos(t):
            egg = TWIG + np.array([0.0, 0.0])
            if t < t_h + 0.6:
                return egg + np.array([0.04 * ez((t - t_h) / 0.6), -0.02 * ez((t - t_h) / 0.6)]), 0.0
            if t < t_f:
                return egg + np.array([0.04, -0.02]), 0.0
            if t < t_f + 0.8:
                a = (t - t_f) / 0.8
                p0, p1 = egg + np.array([0.04, -0.02]), GROUND_IN
                return np.array([p0[0] + (p1[0] - p0[0]) * a, p0[1] + (p1[1] - p0[1]) * a * a]), 6 * a
            if t < t_dig:
                return GROUND_IN, 0.0
            if t < t_root + 0.6:
                a = ez((t - t_dig) / (t_root + 0.6 - t_dig))
                return GROUND_IN + (NA - GROUND_IN) * a, 2.6
            if t < t_up + 0.2:
                return NA, 2.6
            a = ez((t - t_up - 0.2) / 1.1)
            return NA + (GROUND_IN + np.array([0, 0.12]) - NA) * a, 2.6 + (0.0 - 2.6) * a

        self.nymph_pos = nymph_pos

        def nymph_world(t):
            g = VGroup()
            # eggs in the twig
            ea = wa(t, tm["micro"], t_f + 1.0, 0.01, 0.6)
            if ea > 0:
                for k in range(5):
                    p = TWIG + np.array([-0.16 + 0.07 * k, 0.012 * k])
                    g.add(Ellipse(width=0.05, height=0.022).move_to(P(*p)).rotate(0.3).set_fill(PALE, 0.8 * ea).set_stroke(width=0))
            # tunnel
            if t >= t_dig:
                a = ez((t - t_dig) / (t_root + 0.6 - t_dig))
                g.add(Line(P(*GROUND_IN), P(*(GROUND_IN + (NA - GROUND_IN) * a)), stroke_color="#2C2C2C", stroke_width=6))
            # sap droplets along the root
            sa = wa(t, w("nymph", "sips"), t_up, 0.5, 0.5)
            if sa > 0:
                items = []
                for k in range(5):
                    u = (0.18 + 0.14 * ((t * 0.5 + k / 5) % 1.0)) + 0.4 * ((t * 0.5 + k / 5) % 1.0)
                    u = min(u, UA - 0.02)
                    p = bez(ROOT_A, u)
                    g.add(disc(p, 0.022, PALE, 0.5 * sa))
            # spring pulses down the root, and the count
            for k, ts in enumerate(self.springs):
                a = (t - ts) / 0.6
                if 0 <= a <= 1:
                    p = bez(ROOT_A, UA * a)
                    g.add(halo(p, 0.16, RED, 0.6), disc(p, 0.035, INK, 1))
            # the nymph (grows over the seventeen years)
            if tm["micro"] <= t < t_up + 1.4:
                p, ang = nymph_pos(t)
                grow = 0.11 + 0.11 * ez((t - w("nymph", "For")) / 18)
                wig = 0.15 * math.sin(14 * t) * gate(t, t_h, t_h + 0.2, t_h + 0.6, t_h + 0.8)
                g.add(nymphs([(p[0], p[1], grow, ang + wig)]))
            return g

        self.layer(nymph_world, [(tm["micro"], t_up + 1.5)])

        def nymph_hud(t):
            g = VGroup()
            # the dark
            da = wa(t, w("nymph", "In"), w("nymph", "Every") + 0.4, 0.6, 0.8)
            if da > 0:
                for k in range(5):
                    r = 0.7 + 0.35 * k
                    g.add(Annulus(inner_radius=r, outer_radius=6.0, fill_color=BG, fill_opacity=0.16 * da, stroke_width=0).move_to(P(*NA)))
            # the tally ring around nymph A
            ta = wa(t, w("nymph", "For"), t_up + 0.3, 0.4, 0.4)
            if ta > 0:
                n = sum(1 for s in self.springs if t >= s + 0.6)
                g.add(self.tally(NA, 17, n, 0.3, ta))
                g.add(G(f"{n}", 22, RED if n else DIM, at=(NA[0] + 0.62, NA[1] + 0.22), op=ta))
            # question mark
            qa = wa(t, w("nymph", "how") - 0.1, w("nymph", "Every") + 0.2, 0.3, 0.4)
            if qa > 0:
                q = G("?", 44, RED, MATH_FONT, (NA[0] - 0.05, NA[1] + 0.42 + 0.03 * math.sin(4 * t)), op=qa)
                g.add(q)
            # spring leaves on tree 1
            la = 0.0
            for ts in self.springs:
                la = max(la, ez((t - ts + 0.15) / 0.2) * ez((ts + 0.5 - t) / 0.25))
            if la > 0:
                lv = [(x, y, 1, 0) for x, y in self.leaves[14 * 5:14 * 10]]
                g.add(fillm(place(_LEAF12, lv), PALE, 0.55 * la))
            return g

        self.layer(nymph_hud, [(w("nymph", "In") - 0.1, t_up + 1.0)])

        # peach-tree inset (screen space): two blooms a year, out a year early
        tp0, tpe = w("nymph", "Scientists"), w("nymph", "came") - 0.05
        pulses_peach = [w("nymph", "twice") - 0.1, w("nymph", "twice") + 0.45]

        def peach(t):
            a = wa(t, tp0, t_up + 0.4, 0.4, 0.4)
            g = VGroup()
            if a <= 0:
                return g
            cx, cy = 4.15, 1.45
            g.add(RoundedRectangle(corner_radius=0.22, width=4.9, height=3.6, fill_color="#171717", fill_opacity=0.96 * a,
                                   stroke_color="#3A3A3A", stroke_width=2, stroke_opacity=a).move_to(P(cx, cy)))
            g.add(G("PEACH TREE: 2 BLOOMS A YEAR", 15, PALE, at=(cx, cy + 1.5), op=a))
            gy = cy - 0.15
            g.add(Line(P(cx - 2.2, gy), P(cx + 2.2, gy), stroke_color="#6A6A6A", stroke_width=2, stroke_opacity=a))
            g.add(Polygon(P(cx - 0.75, gy), P(cx - 0.6, gy), P(cx - 0.64, gy + 0.95), P(cx - 0.71, gy + 0.95),
                          fill_color="#2A2A2A", fill_opacity=a, stroke_color="#5E5E5E", stroke_width=1.5, stroke_opacity=a))
            bl = 0.0
            for ts in pulses_peach:
                bl = max(bl, ez((t - ts + 0.1) / 0.15) * ez((ts + 0.4 - t) / 0.2))
            rng = np.random.default_rng(3)
            for k in range(16):
                p = (cx - 0.68 + rng.normal(0, 0.32), gy + 1.05 + rng.normal(0, 0.18))
                g.add(disc(p, 0.06, PALE if bl > 0 else "#3A3A3A", (0.35 + 0.6 * bl) * a))
            root = [(cx - 0.67, gy), (cx - 0.5, gy - 0.4), (cx - 0.1, gy - 0.7), (cx + 0.5, gy - 1.05)]
            g.add(CubicBezier(*[P(*q) for q in root]).set_stroke("#4A4A4A", 3, a))
            npos = bez(root, 0.8)[:2] + np.array([0, 0.07])
            n = 15 + sum(1 for s in pulses_peach if t >= s + 0.45)
            for ts in pulses_peach:
                u = (t - ts) / 0.45
                if 0 <= u <= 1:
                    q = bez(root, 0.8 * u)
                    g.add(halo(q, 0.12, RED, 0.6 * a), disc(q, 0.03, INK, a))
            up = ez((t - tpe) / 0.8)
            pos = npos + (np.array([cx + 0.15, gy + 0.12]) - npos) * up
            if up < 1:
                g.add(self.tally(npos, 17, n, 0.24, a * (1 - up)))
                g.add(nymphs([(pos[0], pos[1], 0.17, 2.6 * (1 - up))], op=a))
            else:
                g.add(bugs([(pos[0], pos[1], 0.2, 0.0)], op=a))
            g.add(G(f"AGE {n}" if up < 0.5 else "OUT AT 16, NOT 17", 15, RED if up >= 0.5 else PALE, at=(cx + 1.25, cy - 1.45), op=a))
            return self.screen(g)

        self.layer(peach, [(tp0, t_up + 0.8)], z=20)

        # swarm: the crowd comes up at night; birds gorge and fill up
        rng = np.random.default_rng(21)
        N = 420
        pos, ang, te = [], [], []
        trunk_pts = []
        for x, s in TREES:
            for a, b in branches(x, s):
                for u in np.linspace(0.15, 0.95, 6):
                    trunk_pts.append((np.array(a) + (np.array(b) - np.array(a)) * u, math.atan2(b[1] - a[1], b[0] - a[0]) - PI / 2))
            for y in np.linspace(G0 + 0.3, G0 + 2.8 * s, 10):
                trunk_pts.append((np.array([x + rng.choice([-0.12, 0.12]) * s, y]), 0.0))
        t_few = w("swarm", "Not")
        for i in range(N):
            if rng.random() < 0.58:
                x = rng.uniform(-7.3, 7.3)
                p = np.array([x, ground_y(x) + rng.uniform(0.04, 0.2)])
                a_ = rng.uniform(-PI, PI)
            else:
                b, a_ = trunk_pts[rng.integers(len(trunk_pts))]
                p = b + rng.normal(0, 0.05, 2)
                a_ += rng.normal(0, 0.25)
            pos.append(p)
            ang.append(a_)
            te.append(rng.uniform(t_up + 1.0, t_few - 0.2) if i < 40 else t_few + 0.1 + 6.0 * rng.random() ** 1.6)
        pos, ang, te = np.array(pos), np.array(ang), np.array(te)
        # birds: a swoop across the crowd, then a perch; each eats until full
        tb = w("swarm", "Think")
        perches = [self.tips[i] + np.array([0, 0.1]) for i in (1, 3, 5, 7, 9, 12)]
        birds_ = []
        for j in range(6):
            t0 = tb + 0.25 + 0.38 * j
            x0, x1 = 8.6 + 0.4 * j, -7.0 + 1.2 * j
            yl = G0 + 0.25 + 0.5 * (j % 3)
            birds_.append((t0, x0, x1, yl, perches[j]))

        def bird_at(j, t):
            t0, x0, x1, yl, per = birds_[j]
            sw = 2.4
            if t < t0:
                return None
            if t < t0 + sw:
                u = (t - t0) / sw
                return np.array([x0 + (x1 - x0) * u, yl + 2.8 * (2 * u - 1) ** 2])
            end = np.array([x1, yl + 2.8])
            if t < t0 + sw + 1.2:
                u = ez((t - t0 - sw) / 1.2)
                return end + (per - end) * u
            return per

        eaten = np.full(N, 1e9)
        full = [[] for _ in range(6)]
        CAP = 12
        for j in range(6):
            t0 = birds_[j][0]
            for t in np.arange(t0, t0 + 2.4, 1 / 30):
                if len(full[j]) >= CAP:
                    break
                b = bird_at(j, t)
                d = np.hypot(*(pos - b).T)
                cand = np.where((d < 0.42) & (te < t) & (eaten > t))[0]
                for i in cand[: CAP - len(full[j])]:
                    eaten[i] = t
                    full[j].append(t)
        self.crowd = (pos, ang, te, eaten)
        t_end_sw = tm["dive_R"] + 1.6

        def swarm(t):
            g = VGroup()
            night = ez((t - t_up) / 1.2)
            moon = P(5.7, 3.25)
            g.add(halo((5.7, 3.25), 0.9, INK, 0.18 * night), disc((5.7, 3.25), 0.32, "#EDEDED", night))
            alive = (te <= t) & (eaten > t)
            age = t - te
            emerg = alive & (age < 0.35)
            adult = alive & (age >= 0.35)
            def it(mask, s):
                idx = np.where(mask)[0]
                return [(pos[i, 0], pos[i, 1] - 0.25 * (1 - ez(age[i] / 0.35)) * (age[i] < 0.35), s, ang[i]) for i in idx]
            g.add(nymphs(it(emerg, 0.11)))
            g.add(bugs(it(adult, 0.12), wing=0.32))
            for j in range(6):
                b = bird_at(j, t)
                if b is None:
                    continue
                t0 = birds_[j][0]
                flying = t < t0 + 3.6
                flap = 9 * t + j if flying else 0.0
                n = sum(1 for x in full[j] if x <= t)
                s = (0.42 if flying else 0.34) * (1 + 0.35 * n / CAP)
                g.add(bird(b[0], b[1], s, flap, INK, 1.0))
                if not flying:
                    g.add(Ellipse(width=0.34 * s / 0.34, height=0.22 * s / 0.34).move_to(P(b[0], b[1] - 0.05)).set_fill(INK, 1).set_stroke(width=0))
            return g

        self.layer(swarm, [(t_up - 0.05, t_end_sw)])
        tc = w("swarm", "up", 2)

        def acre(t):
            a = wa(t, w("swarm", "densest") - 0.2, w("swarm", "Think") - 0.3, 0.3, 0.4)
            g = VGroup()
            if a <= 0:
                return g
            v = int(round(1_500_000 * ez((t - w("swarm", "one")) / 1.1) / 10_000) * 10_000)
            g.add(RoundedRectangle(corner_radius=0.2, width=4.6, height=1.75, fill_color="#141414", fill_opacity=0.92 * a,
                                   stroke_color="#333333", stroke_width=1.5, stroke_opacity=a).move_to(P(-4.55, 2.98)))
            num = G(f"{v:,}", 44, INK, MATH_FONT, (-6.6, 3.0), "l", a)
            g.add(G("UP TO ABOUT", 15, PALE, at=(-6.6, 3.55), anchor="l", op=a), num)
            g.add(G("CICADAS ON ONE ACRE", 15, RED, at=(-6.6, 2.5), anchor="l", op=a))
            return self.screen(g)

        self.layer(acre, [(tc - 1.0, w("swarm", "Think"))], z=20)

        def menace(t):
            a = wa(t, w("swarm", "But"), tm["dive_R"] + 0.6, 0.8, 0.3)
            g = VGroup()
            if a <= 0:
                return g
            pul = 0.6 + 0.4 * math.sin(5 * t)
            for k in range(4):
                g.add(Rectangle(width=FW + 1, height=0.2 + 0.25 * k, fill_color=RED, fill_opacity=0.07 * a * pul, stroke_width=0).move_to(P(0, FH / 2 - 0.1 - 0.12 * k)))
            g.add(Line(P(-FW / 2 - 0.5, FH / 2 - 0.35), P(FW / 2 + 0.5, FH / 2 - 0.35), stroke_color=RED, stroke_width=3, stroke_opacity=0.8 * a * pul))
            return self.screen(g)

        self.layer(menace, [(w("swarm", "But") - 0.1, tm["dive_R"] + 1.0)], z=15)

    # ================= stage R: the race lanes =================
    def k_of(self, t):
        return kf(t, [(0, 0.105), (w("twelve", "Watch") - 0.2, 0.105), (w("twelve", "Watch") + 0.8, 0.075), (w("score", "run"), 0.075), (w("score", "years") + 0.4, 0.032)])

    def cur(self, c, t):
        g = kf(t, [(0, 0), (w("score", "wins") + 0.15, 0), (w("score", "wins") + 3.45, 300)])
        if t >= w("score", "So") + 0.1:
            return g
        t12 = [(w("twelve", "Twelve") + 0.1, 0), (w("twelve", "Year") + 0.25, 12), (w("twelve", "Year", 3) - 0.1, 12),
               (w("twelve", "four") - 0.1, 24), (w("twelve", "Every") - 0.1, 24), (w("twelve", "there") - 0.1, 80)]
        t13 = [(w("twelve", "Thirteen") + 0.05, 0), (w("twelve", "Thirteen", 2) + 0.15, 13), (w("twelve", "Twenty", 2) - 0.1, 13),
               (w("twelve", "six", 2) - 0.0, 26), (w("twelve", "Thirty") - 0.05, 26), (w("twelve", "nine"), 39),
               (w("twelve", "fifty") - 0.05, 39), (w("twelve", "two", 1) + 0.05, 52), (w("twelve", "sixty") - 0.05, 52),
               (w("twelve", "five") + 0.05, 65), (w("twelve", "first", 2) - 0.3, 65), (w("twelve", "seventy") + 0.2, 78)]
        if c == 12:
            return kf(t, t12) if t >= w("twelve", "Twelve") else 0
        if c == 13:
            return kf(t, t13) if t >= w("twelve", "Thirteen") else 0
        if c == 18:
            t0 = w("race", "comes")
            return kf(t, [(t0, 0), (t0 + 0.35, 18), (w("race", "them") + 0.5, 18), (w("race", "them") + 0.8, 0)])
        return 0

    def build_race(self):
        tm = self.T
        T_in, T_out = tm["dive_R"] - 0.2, tm["cut_C"] + 0.05
        t_lane = w("race", "hold")
        lab_t = {12: w("race", "Twelve"), 13: w("race", "thirteen"), 14: w("race", "fourteen")}
        for c in range(15, 19):
            lab_t[c] = w("race", "all") + 0.22 * (c - 15)
        t_hunt = w("race", "hunter")
        t_boom = w("race", "every")
        t_score_h = w("score", "Hunters")
        t_hp = {p: w("score", n) for p, n in ((2, "two"), (6, "six"))}
        t_hp[3], t_hp[4], t_hp[5] = [t_hp[2] + (t_hp[6] - t_hp[2]) * f for f in (0.25, 0.5, 0.75)]
        tc_ = w("payoff", "eaten")
        collapse = {12: tc_, 15: tc_ + 0.9, 18: tc_ + 1.8, 16: tc_ + 2.7, 14: tc_ + 3.6}
        t_slide = w("payoff", "left") + 0.3
        ST = {(12, 12): w("twelve", "Caught"), (12, 24): w("twelve", "Caught", 2), (13, 13): w("twelve", "Missed"),
              (13, 26): w("twelve", "Missed", 2), (13, 39): w("twelve", "Missed", 3), (13, 52): w("twelve", "missed", 4),
              (13, 65): w("twelve", "missed", 5), (13, 78): w("twelve", "eight") + 0.15, (18, 18): w("race", "crowd")}
        self.ST = ST
        tw0, tw1 = w("twelve", "Watch") - 0.3, w("score", "So")
        t_hole = w("hole", "Nobody")

        def ly(c, t):
            y = lane_base_y(c)
            if c in (13, 17):
                y += ((0.5 if c == 13 else -0.5) - y) * ez((t - t_slide) / 2.4)
            return RY + y

        self.ly = ly

        def dimf(c, t):
            d = 1.0
            if c not in (12, 13):
                d = min(d, 1 - 0.88 * gate(t, tw0, tw0 + 0.6, tw1, tw1 + 0.6))
            if c in collapse:
                d *= 1 - ez((t - collapse[c]) / 2.4)
            return d

        def hunters(t):
            return HUNT_P if t >= t_score_h else [6]

        def lanes(t):
            g = VGroup()
            k = self.k_of(t)
            xe = min(6.9, XL + 300 * k) + 0.2
            for i, c in enumerate(LANES):
                grow = ez((t - (t_lane + 0.09 * i)) / 0.7)
                d = dimf(c, t)
                if grow <= 0 or d <= 0.01:
                    continue
                y = ly(c, t)
                h = 0.6 * (d if c in collapse and t > collapse[c] else 1)
                x1 = XL - 0.3 + (xe - XL + 0.3) * grow
                lit_ = 0.0
                if c in (13, 17):
                    lit_ = ez((t - w("payoff", "primes")) / 0.5)
                g.add(Rectangle(width=x1 - XL + 0.3, height=h, fill_color="#3B3B3B" if i % 2 else "#343434", fill_opacity=d,
                                stroke_width=0).move_to(P((x1 + XL - 0.3) / 2, y)))
                g.add(Line(P(XL - 0.3, y + h / 2), P(x1, y + h / 2), stroke_color=INK if lit_ else "#8A8A8A",
                           stroke_width=2 + 2 * lit_, stroke_opacity=d * (0.7 + 0.3 * lit_)))
                if lit_:
                    g.add(Rectangle(width=x1 - XL + 0.3, height=h + 0.12, stroke_width=0, fill_color=INK, fill_opacity=0.05 * lit_).move_to(P((x1 + XL - 0.3) / 2, y)))
                la = ez((t - lab_t[c]) / 0.3) * d
                if la > 0:
                    sc = 1 + 0.25 * ez((t - w("payoff", "winners")) / 0.6) * (c in (13, 17))
                    g.add(self.world(G(str(c), 26, INK, MATH_FONT, (XL - 0.22, y), "r", la, sc=sc)))
                if c in (13, 17):
                    pa = ez((t - w("payoff", "primes") - 0.15) / 0.3) * ez((t_hole + 3 - t) / 0.5)
                    if pa > 0:
                        g.add(G("PRIME", 13, RED, at=(XL - 0.38, y - 0.36), anchor="r", op=pa))
            return g

        self.layer(lanes, [(T_in, T_out)])

        def startline(t):
            g = VGroup()
            a = wa(t, t_lane + 0.4, tw0 + 0.6, 0.6, 0.6)
            if a > 0:
                items = []
                for i, c in enumerate(LANES):
                    ai = ez((t - lab_t[c]) / 0.4)
                    if ai <= 0:
                        continue
                    y = ly(c, t) - 0.05
                    for j, (dx_, dy_) in enumerate(((0.0, 0.0), (0.22, 0.05), (0.42, -0.03))):
                        items.append((XL + 0.15 + dx_, y + dy_ + 0.015 * math.sin(3 * t + i + j), 0.15 * ai, 2.0 + 0.3 * j))
                g.add(nymphs(items, op=a))
            ax = wa(t, w("score", "years"), w("payoff", "winners") - 0.3, 0.5, 0.4)
            if ax > 0:
                k = self.k_of(t)
                yb = ly(18, t) - 0.45
                for v in range(0, 301, 50):
                    x = XL + v * k
                    g.add(Line(P(x, yb + 0.06), P(x, yb - 0.04), stroke_color=DIM, stroke_width=2, stroke_opacity=ax))
                    g.add(G(str(v), 12, DIM, at=(x, yb - 0.2), op=ax))
                g.add(G("YEARS", 12, DIM, at=(XL + 300 * k + 0.12, yb - 0.2), anchor="l", op=ax))
            return g

        self.layer(startline, [(t_lane, w("payoff", "eaten") + 0.7)])

        def hunter_band(t):
            g = VGroup()
            k = self.k_of(t)
            a0 = ez((t - t_hunt) / 0.5)
            gone = 1 - ez((t - w("hole", "imaginary")) / 1.2)
            if a0 <= 0 or gone <= 0:
                return g
            flick = 1.0
            if t > w("payoff", "But"):
                flick = 0.55 + 0.45 * (math.sin(23 * t) > -0.3)
            ghost = ez((t - t_hole) / 0.6)
            xe = min(6.9, XL + 300 * k)
            single = 1 - ez((t - t_score_h) / 0.5)
            if single > 0:
                y = RY + 2.9
                op = a0 * single * flick * gone
                g.add(Rectangle(width=xe - XL + 0.3, height=0.22, fill_color=RED, fill_opacity=0.12 * op, stroke_width=0).move_to(P((xe + XL - 0.3) / 2, y)))
                g.add(G("IMAGINED HUNTER: BOOMS EVERY 6 YEARS", 15, RED, at=(XL - 0.25, y + 0.33), anchor="l", op=op))
                for n in range(1, 50):
                    b = 6 * n
                    x = XL + b * k
                    if x > xe:
                        break
                    pa = ez((t - (t_boom + 0.05 * n)) / 0.25)
                    if pa <= 0:
                        continue
                    pul = 1 + 1.4 * max(bump(t, w("twelve", "six") if b == 6 else -9, 0.6), bump(t, w("twelve", "twelve", 3) if b == 12 else -9, 0.6),
                                        bump(t, w("twelve", "twelve", 5) if b == 12 else -9, 0.6), bump(t, w("twelve", "eighteen") if b == 18 else -9, 0.6),
                                        bump(t, w("race", "boom", 2) if b == 18 else -9, 0.8))
                    g.add(Square(side_length=0.12 * min(pul, 1.8)).rotate(PI / 4).move_to(P(x, y)).set_fill(RED, op * pa).set_stroke(width=0))
                    bottom = ly(18, t) - 0.3 if not (tw0 < t < tw1) else ly(13, t) - 0.3
                    g.add(Rectangle(width=0.05 + 0.03 * (pul - 1), height=y - bottom, fill_color=RED,
                                    fill_opacity=min(0.6, 0.13 * pul) * op * pa, stroke_width=0).move_to(P(x, (y + bottom) / 2)))
            if t >= t_score_h - 0.1:
                for j, p in enumerate(HUNT_P):
                    ra = ez((t - t_hp[p]) / 0.3) * flick * gone
                    if ra <= 0:
                        continue
                    y = RY + 3.38 - 0.14 * j
                    lab = "?" if ghost > 0.5 else str(p)
                    g.add(G(lab, 12, RED, at=(XL - 0.2, y), anchor="r", op=ra))
                    xs = np.array([XL + b * k for b in range(p, 301, p)])
                    if ghost < 1:
                        a = np.stack([xs, np.full(len(xs), y - 0.045), np.zeros(len(xs))], 1)
                        g.add(segments(a, a + np.array([0, 0.09, 0]), stroke_color=RED, stroke_width=2.4, stroke_opacity=ra * (1 - ghost)))
                    if ghost > 0:
                        dash = np.arange(XL, xe, 0.24)
                        a = np.stack([dash, np.full(len(dash), y), np.zeros(len(dash))], 1)
                        g.add(segments(a, a + np.array([0.12, 0, 0]), stroke_color=RED, stroke_width=1.6, stroke_opacity=0.6 * ra * ghost))
            return g

        self.layer(hunter_band, [(t_hunt - 0.1, w("hole", "imaginary") + 1.4)])

        def emergences(t):
            g = VGroup()
            k = self.k_of(t)
            hs = hunters(t)
            white, red, ticks_a, ticks_b, halos, holes = [], [], [], [], [], []
            for c in LANES:
                d = dimf(c, t)
                if d <= 0.01:
                    continue
                cu = self.cur(c, t)
                if cu <= 0:
                    continue
                y = ly(c, t) - 0.06
                for n in range(1, 300 // c + 1):
                    e = c * n
                    pop = ez((cu - e + 2.0) / 2.0)
                    if pop <= 0:
                        break
                    if (c, e) in ST and t < tw1 and not (c == 18 and t > w("race", "them") + 0.9):
                        st = ez((t - ST[(c, e)]) / 0.3)
                    else:
                        st = ez((cu - e - 1.5) / 3)
                    m = sum(1 for p in hs if e % p == 0)
                    x = XL + e * k
                    s = 0.145 * pop * d
                    if c == 18 and e == 18 and t < tw0:
                        s *= 1 - ez((t - w("race", "them")) / 0.5)
                    holes.append((x, y - 0.1, pop * d))
                    pts = [(x - 0.07, y - 0.06 + 0.06 * pop, s, 0.25), (x + 0.07, y - 0.06 + 0.06 * pop, s, -0.25), (x, y + 0.0 + 0.08 * pop, s, 0.0)]
                    met = m > 0 and st > 0.5
                    (red if met else white).extend(pts)
                    if met and d > 0.6:
                        for q in range(m):
                            xx = x - 0.045 * (m - 1) + 0.09 * q
                            ticks_a.append([xx, y + 0.22, 0])
                            ticks_b.append([xx, y + 0.31, 0])
                    elif st > 0.5 and m == 0:
                        hp = gate(t, w("score", "Only") + 0.4, w("score", "Only") + 0.9, w("payoff", "primes") + 1.5, w("payoff", "primes") + 2.5)
                        hm = ez((t - ST.get((c, e), 1e9)) / 0.3) * ez((ST.get((c, e), 1e9) + 1.5 - t) / 0.5) if t < tw1 else 0
                        h = max(hp * (c in (13, 17)), hm, 0.35 * st * (t < tw1))
                        if h > 0:
                            halos.append((x, y + 0.08, 0.36 * (1 + 0.15 * math.sin(5 * t + e)), 0.22 * h * d))
            if holes:
                g.add(VGroup(*[Ellipse(width=0.2 * p, height=0.06 * p).move_to(P(x, y)) for x, y, p in holes]).set_fill("#050505", 1).set_stroke("#6A6A6A", 1, 0.6))
            for x, y, r, o in halos:
                g.add(halo((x, y), r, INK, o))
            fl = gate(t, w("race", "crowd") - 0.1, w("race", "crowd") + 0.2, w("race", "them") + 0.2, w("race", "them") + 0.7)
            if fl > 0:
                fx, fy = XL + 18 * k, ly(18, t) + 0.38
                g.add(halo((fx, fy), 0.55 * (1 + 0.1 * math.sin(9 * t)), RED, 0.45 * fl))
                for j in range(7):
                    q = TAU * j / 7 + 0.6 * t
                    r1 = 0.62 - 0.25 * ez((t - w("race", "crowd")) / 1.2)
                    g.add(Triangle().scale(0.05).rotate(q + PI / 2).move_to(P(fx + r1 * math.cos(q), fy + r1 * math.sin(q))).set_fill(RED, fl).set_stroke(width=0))
            g.add(bugs(white, eye=RED, body="#9A9A9A"))
            g.add(bugs(red, eye=INK, body=RED, wing=0.2))
            if ticks_a:
                g.add(segments(np.array(ticks_a), np.array(ticks_b), stroke_color=RED, stroke_width=2.4))
            return g

        self.layer(emergences, [(w("race", "comes") - 0.1, T_out)])

        # twelve-section cursors with the year readout
        def cursors(t):
            g = VGroup()
            if not (tw0 < t < tw1 + 0.3):
                return g
            k = self.k_of(t)
            for c, t0, t1 in ((12, w("twelve", "Twelve"), w("twelve", "Now") - 0.2), (13, w("twelve", "Thirteen"), tw1)):
                a = wa(t, t0, t1, 0.3, 0.4)
                if a <= 0:
                    continue
                cu = self.cur(c, t)
                x, y = XL + cu * k, ly(c, t)
                g.add(Line(P(x, y - 0.33), P(x, y + 0.5), stroke_color=INK, stroke_width=2.5, stroke_opacity=0.8 * a))
                g.add(G(f"YEAR {int(round(cu))}", 14, PALE, at=(x - 0.08 if cu > 40 else x + 0.08, y - 0.18), anchor="r" if cu > 40 else "l", op=a))
            m78 = ez((t - w("twelve", "seventy")) / 0.4) * ez((tw1 - t) / 0.4)
            if m78 > 0:
                x = XL + 78 * k
                g.add(G("78", 26, RED, MATH_FONT, (x, ly(13, t) + 0.66), op=m78))
            return g

        self.layer(cursors, [(tw0, tw1 + 0.4)], z=5)

        # score: counters per lane, notes
        t_q = w("score", "Who")

        def counters(t):
            g = VGroup()
            if t < t_q:
                return g
            hl = {12: w("score", "hundred"), 13: w("score", "Thirteen"), 17: w("score", "Seventeen")}
            for c in (14, 15, 16, 18):
                hl[c] = w("score", "others")
            for c in LANES:
                d = dimf(c, t)
                a = ez((t - t_q) / 0.4) * d * ez((w("hole", "Nobody") - t) / 0.6)
                if a <= 0.01:
                    continue
                y = ly(c, t)
                cu = self.cur(c, t)
                txt = "?" if cu <= 0 else str(meets(c, cu, HUNT_P))
                h = ez((t - hl[c]) / 0.3)
                col = (RED if c not in (13, 17) else INK) if h > 0.5 else PALE
                g.add(G(txt, 26, col, MATH_FONT, (6.4, y), op=a, sc=1 + 0.23 * h))
                if h > 0 and c in (13, 17):
                    g.add(halo((6.4, y), 0.5, INK, 0.22 * h * a))
            return g

        self.layer(counters, [(t_q, T_out)])
        note = self.pin(Text("ALL CLOCKS START IN YEAR 0", font=MONO, font_size=13, color=DIM).move_to(P(4.9, 3.78)))
        self.show(note, [(t_score_h, w("payoff", "But"))])
        hyp = self.pin(self.card(Text("LEADING HYPOTHESIS, NOT PROVEN", font=MONO, font_size=18, color=RED), pad=(0.5, 0.3)).move_to(P(0.6, -2.35)))
        self.show(hyp, [(w("payoff", "leading") - 0.1, w("hole", "Nobody") + 0.4)])

        # the hole: no bird, no wasp, no fungus has been shown to keep that cycle
        def suspects(t):
            g = VGroup()
            gone = 1 - ez((t - w("hole", "imaginary")) / 1.0)
            ys = RY + 3.0
            for (x, word_), kind in zip(((-2.6, "bird"), (0.0, "wasp"), (2.6, "fungus")), ("bird", "wasp", "fungus")):
                a = ez((t - w("hole", word_)) / 0.35) * gone
                if a <= 0:
                    continue
                cross = ez((t - w("hole", "shown")) / 0.4)
                col = RED
                if kind == "bird":
                    g.add(bird(x, ys, 0.5, 0.6, RED, a))
                elif kind == "wasp":
                    g.add(Ellipse(width=0.85, height=0.32).move_to(P(x, ys)).set_fill(RED, a).set_stroke(width=0))
                    for q in (-0.15, 0.05, 0.25):
                        g.add(Line(P(x + q, ys - 0.17), P(x + q, ys + 0.17), stroke_color=BG, stroke_width=5, stroke_opacity=a))
                    g.add(Ellipse(width=0.42, height=0.24).move_to(P(x - 0.05, ys + 0.24)).rotate(0.4).set_fill(PALE, 0.4 * a).set_stroke(width=0))
                else:
                    g.add(Rectangle(width=0.16, height=0.36).move_to(P(x, ys - 0.12)).set_fill(PALE, 0.8 * a).set_stroke(width=0))
                    g.add(Sector(radius=0.36, angle=PI, start_angle=0).move_to(P(x, ys + 0.12)).set_fill(RED, a).set_stroke(width=0))
                g.add(G(kind.upper(), 14, PALE, at=(x, ys - 0.45), op=a))
                if cross > 0:
                    l, r = P(x - 0.55, ys - 0.3), P(x + 0.55, ys + 0.3)
                    g.add(Line(l, l + (r - l) * eo(cross / 1.0), stroke_color=INK, stroke_width=5, stroke_opacity=a))
            return g

        self.layer(suspects, [(w("hole", "bird") - 0.1, w("hole", "imaginary") + 1.1)], z=6)
        tnot = w("hole", "found")
        nf = self.pin(Text("NO CYCLE-KEEPING PREDATOR IDENTIFIED", font=MONO, font_size=17, color=PALE).move_to(P(0, 1.8)))
        self.show(nf, [(tnot, w("hole", "bird") - 0.2)])

    # ================= stage W: the two friends' shifts =================
    def build_why(self):
        t0 = self.T["W_in"]
        t_out_rows = w("why", "isn't") - 0.3
        s_k = lambda t: kf(t, [(0, 0.38), (w("why", "until") - 0.2, 0.38), (w("why", "Day") - 0.1, 0.115)])
        X0 = WX - 4.7
        YA, YB = RY + 1.15, RY + 0.0

        def dx(d, t):
            return X0 + (d - 0.5) * s_k(t)

        tA = w("why", "works")
        tB = w("why", "other")
        t13 = w("why", "Now")

        def a_time(d):
            n = d // 6
            return tA + 0.15 * (n - 1) if n <= 4 else w("why", "until") + 0.07 * (n - 4)

        def b_time(d, t):
            if t < t13 + 0.3:
                return tB + 0.25 * (d // 12 - 1) if d % 12 == 0 and d <= 24 else None
            if d % 13:
                return None
            n = d // 13
            return w("why", "thirteenth") + 0.2 + 0.35 * (n - 1) if n <= 2 else w("why", "until") + 0.55 * (n - 2)

        def shared_time(d, t):
            if t < t13 + 0.3:
                return {12: w("why", "shift") + 0.1, 24: w("why", "twelve", 1)}.get(d)
            return w("why", "seventy") if d == 78 else None

        def rows(t):
            g = VGroup()
            a = wa(t, t0, t_out_rows, 0.4, 0.5)
            if a <= 0:
                return g
            s = s_k(t)
            sq = 0.82 * s
            base_a, base_b, fa, fb, fr = [], [], [], [], []
            for d in range(1, 81):
                x = dx(d, t)
                if x > WX + 6.2:
                    break
                for y, lst in ((YA, base_a), (YB, base_b)):
                    lst.append(Square(side_length=sq).move_to(P(x, y)))
                ta = a_time(d) if d % 6 == 0 else None
                tb = b_time(d, t)
                ts = shared_time(d, t)
                if ts is not None and t >= ts:
                    fr.append((x, YA, sq))
                    fr.append((x, YB, sq))
                    continue
                if ta is not None and t >= ta:
                    fa.append((x, YA, sq))
                if tb is not None and t >= tb:
                    fb.append((x, YB, sq))
            g.add(VGroup(*base_a, *base_b).set_fill("#3E3E3E", a).set_stroke("#707070", 1.6, a))
            for lst, col in ((fa, "#9E9E9E"), (fb, INK), (fr, RED)):
                if lst:
                    g.add(VGroup(*[Square(side_length=q).move_to(P(x, y)) for x, y, q in lst]).set_fill(col, a).set_stroke(width=0))
            for x, y, q in fr:
                g.add(halo((x, y), 0.6 * q / 0.35, RED, 0.25 * a))
            # friends
            for y, lab, tt in ((YA, "EVERY 6", w("why", "two")), (YB, "EVERY 12" if t < w("why", "every", 4) else "EVERY 13", w("why", "friends"))):
                fa_ = ez((t - tt) / 0.35) * a
                if fa_ <= 0:
                    continue
                cx = WX - 5.3
                g.add(Circle(radius=0.15).move_to(P(cx, y + 0.13)).set_fill(PALE, fa_).set_stroke(width=0))
                g.add(Sector(radius=0.26, angle=PI, start_angle=0).move_to(P(cx, y - 0.16)).set_fill(PALE, fa_).set_stroke(width=0))
                g.add(G(lab, 12, PALE, at=(cx, y - 0.42), op=fa_))
            # hops
            def hops(y, step, n, t_start, col):
                out = VGroup()
                for j in range(n):
                    tj = t_start + 0.32 * j
                    u = ez((t - tj) / 0.3)
                    if u <= 0:
                        break
                    xa, xb = dx(step * j, t), dx(step * (j + 1), t)
                    arc = ArcBetweenPoints(P(xa, y + 0.25), P(xb, y + 0.25), angle=-4 * math.atan(0.8 / max(xb - xa, 0.1))).set_stroke(col, 3.5, 0.9 * a)
                    out.add(arc.pointwise_become_partial(arc.copy(), 0, u) if u < 1 else arc)
                return out
            h1 = 1 - ez((t - t13) / 0.3)
            if h1 > 0 and t >= w("why", "because"):
                g.add(hops(YA, 6, 2, w("why", "six", 1), RED), hops(YB, 12, 1, w("why", "fits", 1), INK))
            if t >= w("why", "Six", 2) and t < w("why", "until"):
                g.add(hops(YA, 6, 3, w("why", "Six", 2), RED), hops(YB, 13, 1, w("why", "fit", 1), INK))
                xm = ez((t - w("why", "thirteen", 1)) / 0.3)
                if xm > 0:
                    x13 = dx(13, t)
                    g.add(G("×", 36, RED, at=(x13, YA + 0.55), op=xm * a))
            m = ez((t - w("why", "seventy")) / 0.4) * a
            if m > 0:
                g.add(G("DAY 78", 20, RED, at=(dx(78, t), YA + 0.55), op=m))
            return g

        self.layer(rows, [(t0, t_out_rows + 0.6)])
        lcm = self.pin(self.card(Text("LCM(6, 13) = 78", font=MATH_FONT, font_size=34, color=INK), pad=(0.7, 0.36)).move_to(P(0, 3.0)))
        self.show(lcm, [(w("why", "least") - 0.2, w("why", "isn't") - 0.1)])
        # the rectangles of twelve, and thirteen that won't split
        cz = (WX, RY + 0.85)
        tl = {2: w("why", "two", 2), 3: w("why", "three"), 4: w("why", "four"), 6: w("why", "six", 5)}
        t13r = w("why", "Thirteen", 3)
        L = {r: lay(12, r, cz, 0.62)[0] for r in (1, 2, 3, 4, 6)}
        M2, l2 = lay(13, 2, cz, 0.62)
        M3, l3 = lay(13, 3, cz, 0.62)
        M1, _ = lay(13, 1, cz, 0.56)
        t_in = w("why", "isn't")

        def rects(t):
            g = VGroup()
            a = wa(t, t_in, self.T["W_out"] + 0.3, 0.4, 0.4)
            if a <= 0:
                return g
            items, ring = [], []
            for i in range(13):
                if i < 12:
                    keys = [(t_in, L[1][i]), (tl[2], L[1][i]), (tl[2] + 0.4, L[2][i]), (tl[3], L[2][i]), (tl[3] + 0.4, L[3][i]),
                            (tl[4], L[3][i]), (tl[4] + 0.4, L[4][i]), (tl[6], L[4][i]), (tl[6] + 0.4, L[6][i]),
                            (t13r - 0.2, L[6][i]), (t13r + 0.3, M2[i]), (w("why", "nothing"), M2[i]), (w("why", "nothing") + 0.4, M3[i]),
                            (w("why", "one", 2) - 0.1, M3[i]), (w("why", "one", 2) + 0.4, M1[i])]
                    op = ez((t - t_in - 0.03 * i) / 0.3)
                else:
                    keys = [(t13r, (cz[0] + 3.5, cz[1] + 1.2)), (t13r + 0.3, M2[i]), (w("why", "nothing"), M2[i]), (w("why", "nothing") + 0.4, M3[i]),
                            (w("why", "one", 2) - 0.1, M3[i]), (w("why", "one", 2) + 0.4, M1[i])]
                    op = ez((t - t13r) / 0.3)
                if op <= 0:
                    continue
                x = kf(t - 0.02 * i, [(k_[0], k_[1][0]) for k_ in keys])
                y = kf(t - 0.02 * i, [(k_[0], k_[1][1]) for k_ in keys])
                items.append((x, y, 0.42, 0.0))
                if i == 12 and t13r + 0.3 <= t < w("why", "one", 2) + 0.1:
                    ring.append((x, y))
            g.add(nymphs(items, op=a))
            for x, y in ring:
                g.add(Circle(radius=0.34).move_to(P(x, y)).set_stroke(RED, 4, a))
            # the label of the current rectangle
            lab = None
            for r, tt in sorted(tl.items(), key=lambda kv: kv[1]):
                if t >= tt:
                    lab = f"{r} × {12 // r}"
            if t >= t13r - 0.2:
                lab = "13 = 13 × 1" if t >= w("why", "one", 2) else None
            if lab:
                g.add(G(lab, 30, INK, MATH_FONT, (cz[0], RY - 1.55), op=a))
            # the hunters that divide twelve
            for j, p in enumerate((2, 3, 4, 6)):
                ca = ez((t - (w("why", "hunter") + 0.22 * j)) / 0.3) * a
                if ca <= 0:
                    continue
                dead = ez((t - w("why", "No")) / 0.4)
                col = RED if dead < 0.5 else DIM
                y = RY + 2.15 - 0.5 * j
                g.add(RoundedRectangle(corner_radius=0.12, width=1.9, height=0.38, fill_color="#1A1A1A", fill_opacity=ca,
                                       stroke_color=col, stroke_width=2, stroke_opacity=ca).move_to(P(WX + 4.55, y)))
                g.add(G(f"{p}-YEAR HUNTER", 13, col, at=(WX + 4.55, y), op=ca))
            return g

        self.layer(rects, [(t_in, self.T["W_out"] + 0.8)])

    # ================= stage C: the century ruler =================
    def cur_c(self, t):
        return kf(t, [(0, 2262), (2.3, 2262), (2.31, 1785), (w("promise", "is", 1) - 0.4, 1785), (w("promise", "And", 2) + 0.1, 2030),
                      (w("y2024", "Add"), 2030), (w("y2024", "2245") - 0.1, 2262)])

    def build_ruler(self):
        tm = self.T
        wins = [(0, 2.3), (w("promise", "best") - 1.4, tm["micro"] + 0.05), (tm["cut_C"] - 0.05, w("hybrid", "Now") + 1.8)]
        t_br1 = w("promise", "By", 2)
        t_br2 = w("y2024", "hundred")
        t_end = w("hybrid", "Now") + 1.8
        cols_t = {2024: [0.0, w("promise", "2024"), w("y2024", "2024", 1), w("y2024", "That")],
                  1803: [w("promise", "1803"), w("y2024", "1803"), w("y2024", "1803", 2)],
                  2245: [w("y2024", "2245")]}
        t_names = w("y2024", "Brood")
        t_run0, t_run1 = w("y2024", "Thirteen", 2), w("y2024", "hundred") - 0.3

        def ruler(t):
            g = VGroup()
            cc = self.cur_c(t)
            x0, x1 = xc(1780), xc(2265)
            for y, lab, lab2 in ((L13Y, "13 YRS", "BROOD XIX: 13 YRS"), (L17Y, "17 YRS", "BROOD XIII: 17 YRS")):
                g.add(Rectangle(width=x1 - x0, height=0.78, fill_color="#363636", fill_opacity=1, stroke_width=0).move_to(P((x0 + x1) / 2, y)))
                g.add(Line(P(x0, y + 0.39), P(x1, y + 0.39), stroke_color="#8A8A8A", stroke_width=2))
                txt = lab2 if t > tm["cut_C"] else lab
                g.add(self.world(G(txt, 13, PALE, at=(-6.2, y - 0.24), anchor="l")))
            # year axis
            ys = CY - 1.0
            yrs = np.arange(1780, 2266, 10)
            a = np.stack([[xc(v) for v in yrs], np.full(len(yrs), ys), np.zeros(len(yrs))], 1)
            g.add(segments(a, a + np.array([0, -0.08, 0]), stroke_color="#4A4A4A", stroke_width=2))
            for v in range(1800, 2266, 50):
                g.add(self.world(G(str(v), 12, DIM, at=(xc(v), ys - 0.24))))
            # emergences
            items = []
            for y, years in ((L13Y, XIX), (L17Y, XIII)):
                for e in years:
                    pop = ez((cc - e) / 5)
                    if pop <= 0 or e in SHARED:
                        continue
                    x = xc(e)
                    items.append((x, y + 0.5, 0.2 * pop, 0.0))
            g.add(bugs(items, body="#9A9A9A"))
            # shared years: columns, big swarms, labels
            big = []
            for yv in SHARED:
                pop = ez((cc - yv) / 5)
                if pop <= 0:
                    continue
                x = xc(yv)
                pul = max([bump(t, tt, 0.9) for tt in cols_t[yv]] + [0])
                g.add(Rectangle(width=0.2 + 0.1 * pul, height=2.2, fill_color=RED, fill_opacity=(0.16 + 0.3 * pul) * pop, stroke_width=0).move_to(P(x, CY + 0.05)))
                g.add(halo((x, CY + 0.05), 0.9 + 0.4 * pul, RED, 0.12 * pop))
                for y in (L13Y, L17Y):
                    for dxx, dyy, an in ((-0.15, 0.48, 0.25), (0.15, 0.48, -0.25), (0, 0.62, 0)):
                        big.append((x + dxx, y + dyy, 0.13 * pop, an))
                sz = 30 if yv != 2245 else 44
                g.add(G(str(yv), sz, INK, MATH_FONT, (x, CY + 1.55 + (0.2 if yv == 2245 else 0)), op=pop, sc=1 + 0.15 * pul))
            g.add(bugs(big, body=INK, eye=RED))
            # cold open caption
            co = wa(t, 0, 2.3, 0.01, 0.15)
            if co > 0:
                g.add(G("LAST TIME TOGETHER: 1803", 13, RED, at=(xc(2024), CY + 2.1), op=co))
            # brackets
            def bracket(ya, yb, ty, t0, label_t, big_=False):
                out = VGroup()
                u = eo((t - t0) / 1.4)
                if u <= 0:
                    return out
                xa, xb = xc(ya), xc(yb)
                yy = CY + 2.2 + (0.35 if big_ else 0)
                xm = xa + (xb - xa) * u
                out.add(Line(P(xa, yy), P(xm, yy), stroke_color=INK, stroke_width=3 * (1.6 if big_ else 1)))
                out.add(Line(P(xa, yy - 0.15), P(xa, yy + 0.15), stroke_color=INK, stroke_width=3))
                if u >= 1:
                    out.add(Line(P(xb, yy - 0.15), P(xb, yy + 0.15), stroke_color=INK, stroke_width=3))
                la = ez((t - label_t) / 0.3)
                if la > 0:
                    v = int(round(221 * ez((t - label_t) / 1.2)))
                    out.add(G(f"{v} YEARS", 26, INK, MATH_FONT, ((xa + xb) / 2, yy + 0.4 * (1.5 if big_ else 1)), op=la, sc=1.6 if big_ else 1.0))
                return out
            pa = wa(t, t_br1, tm["micro"], 0.2, 0.2)
            if pa > 0:
                b = bracket(1803, 2024, 0, t_br1 + 0.1, w("promise", "two", 2))
                g.add(b)
                qa = ez((t - w("promise", "change")) / 0.3)
                if qa > 0:
                    g.add(G("?", 40, RED, MATH_FONT, (2.3, CY + 2.62), op=qa))
            if t > tm["cut_C"]:
                g.add(bracket(1803, 2024, 0, t_br2 - 0.3, t_br2))
                g.add(bracket(2024, 2245, 0, w("y2024", "Add"), w("y2024", "again"), big_=True))
            # runners: same years elapsed, different hop rhythms
            ra = wa(t, t_run0, t_br2 + 0.6, 0.2, 0.4)
            if ra > 0:
                Y = 221 * ez((t - t_run0) / (t_run1 - t_run0)) if t < t_run1 else 221
                for y, step in ((L13Y, 13), (L17Y, 17)):
                    hop = min(int(Y // step), 221 // step - 1) if Y < 221 else 221 // step - 1
                    f = (Y - hop * step) / step if Y < 221 else 1.0
                    xa_, xb_ = xc(1803 + hop * step), xc(1803 + (hop + 1) * step)
                    xx = xa_ + (xb_ - xa_) * f
                    yy = y + 0.95 + 0.55 * math.sin(PI * f)
                    for j in range(hop):
                        arc = ArcBetweenPoints(P(xc(1803 + j * step), y + 0.95), P(xc(1803 + (j + 1) * step), y + 0.95), angle=-PI * 0.6)
                        g.add(arc.set_stroke(RED if y == L13Y else INK, 2, 0.35 * ra))
                    g.add(halo((xx, yy), 0.25, RED if y == L13Y else INK, 0.5 * ra), disc((xx, yy), 0.06, INK, ra))
            # jefferson
            ja = wa(t, w("y2024", "Thomas") - 0.1, w("y2024", "Why") + 0.4, 0.3, 0.4)
            if ja > 0:
                g.add(G("PRESIDENT: THOMAS JEFFERSON", 13, PALE, at=(xc(1803), CY + 2.0), op=ja))
            return g

        self.layer(ruler, wins)
        # the promise's race cursor sweeping the centuries
        def sweep(t):
            g = VGroup()
            a = wa(t, w("promise", "is", 1) - 0.4, w("promise", "And", 2) + 0.5, 0.2, 0.4)
            if a > 0:
                x = xc(self.cur_c(t))
                g.add(Line(P(x, CY - 0.9), P(x, CY + 0.95), stroke_color=INK, stroke_width=3, stroke_opacity=a))
                g.add(halo((x, CY), 0.6, INK, 0.15 * a))
                g.add(G(str(int(self.cur_c(t))), 16, INK, at=(x, CY - 1.32), op=a))
            return g

        self.layer(sweep, [(w("promise", "best"), w("promise", "And", 2) + 0.6)], z=4)

    # ================= the schematic range map (above the ruler) =================
    def build_map(self):
        tm = self.T
        t_map0 = w("y2024", "Brood") - 0.3
        t_map1 = w("y2024", "last") + 1.2
        win = [(t_map0, t_map1), (w("hybrid", "Now") - 0.2, w("hybrid", "Those") + 1.0), (w("verdict", "That's") - 0.2, tm["cut_end"] + 0.05)]
        il = Polygon(*[mp(*p) for p in ILLINOIS], fill_color="#2E2E2E", fill_opacity=1, stroke_color=PALE, stroke_width=2.5)
        b13 = Polygon(*[mp(*p) for p in TOUCH + [(-87.55, 40.9), (-87.4, 41.7), (-87.8, 42.55), (-88.9, 42.8),
                                                (-90.2, 42.7), (-90.95, 41.9), (-90.8, 40.95)]]).round_corners(radius=0.12)
        b13.set_fill(INK, 0.3).set_stroke(INK, 2, 0.7)
        b19 = Polygon(*[mp(*p) for p in [TOUCH[0], (-91.05, 39.6), (-91.2, 38.4), (-90.6, 37.25), (-89.1, 36.85),
                                         (-87.5, 37.1), (-86.7, 38.2), (-87.0, 39.6), (-87.75, 40.2)] + TOUCH[::-1][:-1]]).round_corners(radius=0.12)
        b19.set_fill(PALE, 0.2).set_stroke(PALE, 2, 0.6)
        touch = VMobject(stroke_color=RED, stroke_width=6).set_points_smoothly([mp(*p) for p in TOUCH])
        name = Text("ILLINOIS", font=MONO, font_size=16, color=DIM).move_to(mp(-89.4, 39.0))
        self.show(il, win)
        self.show(name, win[:1])
        self.show(b19, [(w("y2024", "Brood") - 0.1, t_map1), win[1], win[2]])
        self.show(b13, [(w("y2024", "Brood", 2) - 0.1, t_map1), win[1], win[2]])
        self.show(VGroup(glow(touch, RED, 0.25, 0.6), touch), [(w("y2024", "central") - 0.2, t_map1), win[1], win[2]])
        l19 = VGroup(Text("BROOD XIX", font=MATH_FONT, font_size=34, color=INK),
                     Text("13-YEAR CLOCK, ACROSS THE SOUTH", font=MONO, font_size=15, color=PALE)).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        l13 = VGroup(Text("BROOD XIII", font=MATH_FONT, font_size=34, color=INK),
                     Text("17-YEAR CLOCK, NORTHERN ILLINOIS", font=MONO, font_size=15, color=PALE)).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        lt = Text("CENTRAL ILLINOIS: THE RANGES TOUCH", font=MONO, font_size=15, color=RED)
        l13.move_to(P(1.2, MY + 2.4), aligned_edge=LEFT)
        lt.move_to(P(1.2, ZONE[1]), aligned_edge=LEFT)
        l19.move_to(P(1.2, MY - 1.4), aligned_edge=LEFT)
        lead = DashedLine(mp(*TOUCH[-1]) + RIGHT * 0.1, P(1.1, ZONE[1]), dash_length=0.08).set_stroke(RED, 2)
        self.show(l19, [(w("y2024", "Brood"), t_map1)])
        self.show(l13, [(w("y2024", "Brood", 2), t_map1)])
        self.show(VGroup(lt, lead), [(w("y2024", "central"), t_map1)])
        sch = self.pin(Text("SCHEMATIC RANGES, NOT A SURVEY MAP", font=MONO, font_size=12, color=DIM).move_to(P(-4.9, 3.75)))
        self.show(sch, [(w("y2024", "Brood") - 0.1, t_map1)])
        arrow = Arrow(mp(-88.2, 37.2), mp(-86.6, 36.6), buff=0, stroke_width=4, max_tip_length_to_length_ratio=0.25, color=PALE)
        self.show(arrow, [(w("y2024", "South") - 0.2, t_map1)])

        # two parents meet at the edge; a young one with a clock that's neither
        t_m = w("hybrid", "thirteenyear")
        tv = w("verdict", "thirteen")

        def parents(t):
            g = VGroup()
            a = max(wa(t, w("hybrid", "edge"), w("hybrid", "Those") + 0.9, 0.4, 0.4), wa(t, tv - 0.6, tm["cut_end"], 0.4, 0.05))
            if a <= 0:
                return g
            zx, zy = ZONE[0], ZONE[1]
            ts = t_m if t < tv - 1 else tv - 0.3
            u = ez((t - ts) / 1.6)
            p17 = np.array([zx - 0.35, zy + 1.0]) + (np.array([zx - 0.12, zy + 0.13]) - np.array([zx - 0.35, zy + 1.0])) * u
            p13 = np.array([zx + 0.4, zy - 1.0]) + (np.array([zx + 0.12, zy - 0.1]) - np.array([zx + 0.4, zy - 1.0])) * u
            g.add(halo(p17, 0.3, INK, 0.15 * a), halo(p13, 0.3, INK, 0.15 * a))
            g.add(bugs([(p17[0], p17[1], 0.3, PI - 0.4 * u)], body="#8A8A8A", op=a), bugs([(p13[0], p13[1], 0.3, 0.4 * u)], body="#8A8A8A", op=a))
            g.add(G("17", 18, INK, MATH_FONT, (p17[0] - 0.4, p17[1] + 0.05), op=a), G("13", 18, INK, MATH_FONT, (p13[0] + 0.4, p13[1] - 0.05), op=a))
            if t < tv - 1:
                ya = ez((t - w("hybrid", "young")) / 0.4) * a
                if ya > 0:
                    g.add(halo((zx + 0.45, zy + 0.45), 0.3, INK, 0.2 * ya), nymphs([(zx + 0.45, zy + 0.45, 0.13 * ya, 0.3 * math.sin(6 * t))]))
                    la = ez((t - w("hybrid", "Fifteen")) / 0.3) * a
                    g.add(G("15?" if la > 0.5 else "?", 22, RED, MATH_FONT, (zx + 0.45, zy + 0.75), op=max(la, ez((t - w("hybrid", "neither")) / 0.3) * a)))
            return g

        self.layer(parents, [(w("hybrid", "edge") - 0.1, w("hybrid", "Those") + 1.0), (tv - 0.7, tm["cut_end"] + 0.05)], z=5)

    # ================= stage H: short timelines (hybrid, rival idea) =================
    def build_hybrid(self):
        t0 = w("hybrid", "Those") - 0.4
        tv = w("verdict", "So")
        tB, tC = w("hybrid", "Broods"), w("hybrid", "Thirteen")
        kh = lambda t: kf(t, [(0, 0.12), (tC + 0.1, 0.12), (tC + 2.2, 0.042)])
        X0 = -4.4
        YS = [HY + 1.35, HY + 0.4, HY - 0.55]

        def phase(t):
            if t < tB:
                return (13, 17, 15)
            if t < tC:
                return (12, 18)
            return (13, 17)

        def curh(t):
            return kf(t, [(t0 + 0.3, 0), (w("hybrid", "everyone"), 80), (tB - 0.1, 80), (tB + 0.2, 0), (w("hybrid", "clocks", 1) - 0.4, 0),
                          (w("hybrid", "thirty") - 0.2, 80), (tC - 0.1, 80), (tC + 0.15, 0), (tC + 0.2, 0), (w("hybrid", "centuries") - 0.2, 230)])

        t_eat = w("hybrid", "Eaten")

        def hyb(t):
            g = VGroup()
            a = wa(t, t0, tv + 0.6, 0.4, 0.5)
            if a <= 0:
                return g
            k = kh(t)
            ph = phase(t)
            cu = curh(t)
            for j, c in enumerate(ph):
                y = YS[j]
                la = a * (1 - ez((t - w("hybrid", "rival")) / 0.6)) if c == 15 else a
                if la <= 0:
                    continue
                xe = min(X0 + 230 * k if t >= tC else 5.5, 5.5)
                g.add(Rectangle(width=xe - X0 + 0.3, height=0.62, fill_color="#3A3A3A", fill_opacity=la, stroke_width=0).move_to(P((xe + X0 - 0.3) / 2, y)))
                g.add(Line(P(X0 - 0.3, y + 0.31), P(xe, y + 0.31), stroke_color="#5A5A5A", stroke_width=2, stroke_opacity=la))
                g.add(G("15?" if c == 15 else str(c), 28, RED if c == 15 else INK, MATH_FONT, (X0 - 0.42, y), "r", la))
                items = []
                for n in range(1, 300):
                    e = c * n
                    if e > cu:
                        break
                    pop = ez((cu - e) / 3)
                    x = X0 + e * k
                    if c == 15:
                        if t > t_eat:
                            bx = -6 + 14 * (t - t_eat) / 1.0
                            if bx > x:
                                continue
                        items.append((x, y - 0.02, 0.17 * pop, 0.0))
                    else:
                        shared_ = len(ph) == 2 and e % (ph[0] * ph[1] // math.gcd(ph[0], ph[1])) == 0
                        blur = ez((t - w("hybrid", "blur")) / 0.6) if shared_ and t < tC else 0
                        yy = y + 0.42 - (y - (YS[0] + YS[1]) / 2 + 0.42 - 0.42) * blur * 0
                        for dx_, dy_ in ((-0.1, -0.1), (0.0, -0.1), (0.1, -0.1), (-0.05, 0.05), (0.05, 0.05)):
                            items.append((x + dx_ * (k / 0.12) ** 0.5, y - 0.02 + dy_, 0.13 * pop * (k / 0.12) ** 0.3, 0.0))
                g.add(bugs(items, body="#9A9A9A"))
            # the bird that finds the lone young
            if t_eat - 0.1 < t < t_eat + 1.1 and t < w("hybrid", "rival"):
                bx = -6 + 14 * (t - t_eat) / 1.0
                g.add(bird(bx, YS[2] + 0.1, 0.4, 10 * t, RED, a))
            # shared years for 12/18 and 13/17
            if len(ph) == 2:
                l = ph[0] * ph[1] // math.gcd(ph[0], ph[1])
                for e in range(l, 231, l):
                    if e > cu:
                        break
                    x = X0 + e * k
                    if x > 6.8:
                        break
                    pa = ez((cu - e) / 3) * a
                    g.add(Rectangle(width=0.16, height=YS[0] - YS[1] + 0.95, fill_color=RED, fill_opacity=0.3 * pa, stroke_width=0).move_to(P(x, (YS[0] + YS[1]) / 2 + 0.1)))
                    g.add(G(str(e), 24, RED, MATH_FONT, (x, YS[0] + 0.95), op=pa))
            # lone young: "no crowd"
            if ph[-1] == 15:
                for n in range(1, 6):
                    e = 15 * n
                    if e <= cu:
                        x = X0 + e * k
                        h = gate(t, w("hybrid", "No") - 0.1, w("hybrid", "No") + 0.2, t_eat, t_eat + 0.3)
                        if h > 0:
                            g.add(Circle(radius=0.3).move_to(P(x, YS[2] - 0.02)).set_stroke(RED, 2.5, 0.8 * h * a))
            return g

        self.layer(hyb, [(t0, tv + 0.7)])
        rv = self.pin(self.card(Text("RIVAL IDEA: PRIMES KEEP BROODS FROM MEETING EACH OTHER", font=MONO, font_size=16, color=INK), pad=(0.5, 0.3)).move_to(P(0, 3.45)))
        self.show(rv, [(w("hybrid", "Maybe"), tv - 0.1)])

    # ================= verdict cards =================
    def build_verdict(self):
        t0 = w("verdict", "So") + 0.2
        t1 = w("verdict", "That's") + 0.3
        cl, cr = P(-3.3, HY + 0.9), P(3.3, HY + 0.9)

        def card(c, title):
            box = RoundedRectangle(corner_radius=0.25, width=4.4, height=2.5, fill_color="#171717", fill_opacity=1,
                                   stroke_color="#3A3A3A", stroke_width=2).move_to(c)
            return box, Text(title, font=MATH_FONT, font_size=34, color=INK).move_to(c + DOWN * 0.75)

        bl, tl = card(cl, "HUNTERS")
        br, tr = card(cr, "EACH OTHER")
        icon_l = VGroup(*[Line(cl + P(-1.3, 0.55 - 0.18 * j), cl + P(1.3, 0.55 - 0.18 * j)).set_stroke(RED, 3) for j in range(5)])
        self.show(VGroup(shadow(bl, (0.04, -0.08), 0.12, 0.5), bl, tl, icon_l), [(t0, t1)])
        self.show(VGroup(shadow(br, (0.04, -0.08), 0.12, 0.5), br, tr), [(t0 + 0.25, t1)])
        mid = Text("13  ·  17", font=MATH_FONT, font_size=60, color=INK).move_to(P(0, HY - 1.35))
        self.show(VGroup(glow(mid, INK, 0.3, 0.25), mid), [(w("verdict", "point") - 0.2, t1)])
        arrows = VGroup(Arrow(cl + P(1.0, -1.35), P(-1.4, HY - 1.2), buff=0.05, stroke_width=4, color=PALE),
                        Arrow(cr + P(-1.0, -1.35), P(1.4, HY - 1.2), buff=0.05, stroke_width=4, color=PALE))
        self.show(arrows, [(w("verdict", "point"), t1)])

        def lights(t):
            g = VGroup()
            if not (t0 < t < t1 + 0.3):
                return g
            g.add(bugs([(cr[0] - 0.45, cr[1] + 0.35, 0.3, -PI / 2 - 0.2), (cr[0] + 0.45, cr[1] + 0.35, 0.3, PI / 2 + 0.2)],
                       op=wa(t, t0 + 0.25, t1, 0.35, 0.35)))
            for c, tt in ((cl, w("verdict", "hunters")), (cr, w("verdict", "each"))):
                a = max(ez((t - tt) / 0.3) * ez((w("verdict", "both") - t) / 0.3), ez((t - w("verdict", "both")) / 0.3)) * ez((t1 - t) / 0.35)
                if a > 0:
                    g.add(RoundedRectangle(corner_radius=0.25, width=4.5, height=2.6).move_to(c).set_stroke(RED, 5, a).set_fill(opacity=0))
            return g

        self.layer(lights, [(t0, t1 + 0.4)], z=4)

    # ================= ending: back in the forest, the count goes on =================
    def build_finale(self):
        t0 = self.T["cut_end"]
        sp = [t0 + 0.6 + 0.62 * k for k in range(16)]

        def fin(t):
            g = VGroup()
            for ts in sp:
                a = (t - ts) / 0.55
                if 0 <= a <= 1:
                    p = bez(ROOT_A, UA * a)
                    g.add(halo(p, 0.14, RED, 0.6), disc(p, 0.03, INK, 1))
            la = 0.0
            for ts in sp:
                la = max(la, ez((t - ts + 0.15) / 0.2) * ez((ts + 0.45 - t) / 0.25))
            if la > 0:
                g.add(fillm(place(_LEAF12, [(x, y, 1, 0) for x, y in self.leaves[14 * 5:14 * 10]]), PALE, 0.5 * la))
            n = sum(1 for s in sp if t >= s + 0.55)
            g.add(self.tally(NA, 17, n, 0.3, 1.0))
            if n >= 16:
                q = PI / 2 - TAU * 16 / 17
                p = (NA[0] + 0.34 * math.cos(q), NA[1] + 0.34 * math.sin(q))
                g.add(halo(p, 0.16, RED, 0.5 * (0.6 + 0.4 * math.sin(5 * t))))
            g.add(nymphs([(NA[0], NA[1], 0.24, 2.6 + 0.04 * math.sin(2 * t))]))
            return g

        self.layer(fin, [(t0, END)])
        tc = w("ending", "waiting", 2) + 0.4
        card = VGroup(Text("13 × 17 = 221", font=MATH_FONT, font_size=64, color=INK),
                      Text("TOGETHER AGAIN IN 2245", font=MONO, font_size=22, color=RED)).arrange(DOWN, buff=0.25)
        c = self.pin(self.card(card, pad=(1.0, 0.6)).move_to(P(0, 1.6)))
        self.show(c, [(tc, END - 0.6, 0.6, 1.4)])
        fade = self.pin(Rectangle(width=FW + 1, height=FH + 1, fill_color=BG, fill_opacity=1, stroke_width=0))
        fade.set_z_index(90)
        self.show(fade, [(END - 1.6, END + 5, 1.3, 0.1)])

    # ================= camera =================
    def camera_plan(self):
        tm = self.T
        sh = self.shot
        sh(0.0, (xc(2024), CY + 0.3), 1.8, dur=0.01)
        sh(0.05, (xc(2024), CY + 0.35), 2.0, dur=2.1, rate=rate_functions.linear)
        sh(tm["cut_forest"], (0, 1.75), 1.0, dur=0.01)
        sh(w("hook", "But") - 0.1, (-0.7, -0.75), 1.5, dur=1.7)
        sh(w("promise", "A") - 0.2, (-0.6, -0.8), 1.45, dur=0.8)
        sh(w("promise", "best") - 0.6, (0, CY + 0.75), 1.1, dur=1.3)
        sh(tm["micro"], (TWIG[0] + 0.05, TWIG[1] - 0.05), 4.5, dur=0.01)
        sh(w("nymph", "drops") - 0.1, (2.35, 1.65), 2.4, dur=0.9)
        sh(w("nymph", "digs") + 0.1, (2.2, -0.35), 2.8, dur=1.6)
        sh(w("nymph", "sips") - 0.3, (NA[0], NA[1] + 0.05), 3.4, dur=1.4)
        sh(w("nymph", "Every") - 0.3, (1.3, 0.95), 1.45, dur=1.6)
        sh(w("swarm", "When") + 0.2, (0, 0.95), 1.0, dur=1.8)
        sh(w("swarm", "Why") - 0.2, (0.3, 0.7), 1.18, dur=1.0)
        sh(w("swarm", "Think") - 0.1, (0.4, 1.15), 1.0, dur=1.0)
        sh(tm["dive_R"], (0, RY), 1.0, dur=1.6)
        sh(w("race", "Whenever") - 0.2, (XL + 18 * 0.105, RY + lane_base_y(18) + 0.45), 2.3, dur=1.2)
        sh(w("race", "them") + 0.4, (0, RY), 1.0, dur=0.9)
        sh(w("twelve", "Watch") - 0.2, (-1.1, RY + 2.3), 2.0, dur=1.0)
        sh(tm["W_in"], (WX, RY + 0.55), 1.2, dur=1.0)
        sh(tm["W_out"], (0, RY), 1.0, dur=1.0)
        sh(w("payoff", "winners") - 0.2, (0.3, RY), 1.04, dur=1.6)
        sh(w("payoff", "idea") - 0.2, (0, RY), 1.0, dur=1.4)
        sh(w("hole", "bird") - 0.4, (0, RY + 0.6), 1.08, dur=1.0)
        sh(w("hole", "So", 2) - 0.2, (0, RY), 1.0, dur=1.2)
        sh(tm["cut_C"], (0, CY + 0.35), 1.05, dur=0.01)
        sh(w("y2024", "That") - 0.1, (xc(2024), CY + 0.3), 2.1, dur=1.2)
        sh(w("y2024", "Brood") - 0.4, (0, MY), 1.0, dur=1.1)
        sh(w("y2024", "last") - 0.3, (xc(2024), CY + 0.45), 1.6, dur=1.0)
        sh(w("y2024", "1803") - 0.6, (xc(1803), CY + 0.45), 1.6, dur=1.4)
        sh(w("y2024", "Why") - 0.1, (0, CY + 0.5), 1.05, dur=1.2)
        sh(w("y2024", "Add") - 0.1, ((xc(1803) + xc(2245)) / 2, CY + 0.9), 0.6, dur=1.4)
        sh(w("hybrid", "Now") + 0.1, (ZONE[0] + 0.1, ZONE[1] + 0.05), 2.4, dur=1.4)
        sh(w("hybrid", "Those") - 0.4, (0.4, HY + 0.45), 1.18, dur=1.0)
        sh(w("verdict", "So") - 0.1, (0, HY + 0.2), 1.0, dur=1.0)
        sh(w("verdict", "That's") - 0.1, (ZONE[0] + 0.1, ZONE[1] + 0.05), 2.4, dur=1.4)
        sh(tm["cut_end"], (0, 0.9), 1.0, dur=0.01)
        sh(w("ending", "think") - 0.1, (NA[0] - 0.3, NA[1] + 0.55), 1.9, dur=6.5, rate=rate_functions.ease_in_out_sine)

        # hits: the five words the story turns on
        self.hit(w("hook", "prime"), (-0.6, -0.3), RED, 0.6, sfx="chime", note="G6")
        self.hit(w("promise", "race"), (xc(1800), CY), RED, 1.0, sparks=True, punch=True)
        self.hit(w("twelve", "Caught"), (XL + 12 * 0.075, RY + 2.15 + 0.4), RED, 0.45, sfx="thud")
        self.hit(w("payoff", "primes"), (XL - 0.4, RY - 0.07), RED, 0.9, sfx="impact")
        self.hit(w("y2024", "hundred"), (xc(2024), CY + 0.1), RED, 1.0, sfx="impact", big=True)

    def hit(self, *a, **k):
        super().hit(*a, **k)
        self.mobjects[-1].add_updater(lambda m: m.set_z_index(50))

    # ================= sound =================
    def sounds(self):
        s = self.sfx
        s("riser", at=w("promise", "best") - 0.8, dur=1.4)
        s("chime", at=w("promise", "2024"), note="D6")
        s("chime", at=w("promise", "1803"), note="A5")
        s("pop", at=w("nymph", "hatches"))
        s("whoosh", at=w("nymph", "ground") - 0.1)
        for ts in self.springs:
            s("tick", at=ts + 0.6, note="G5", soft=True)
        s("riffle", at=w("swarm", "Not") + 0.1, dur=1.6)
        s("whoosh", at=w("swarm", "Think") + 0.5)
        s("whoosh", at=self.T["dive_R"] + 0.8)
        for c, t in ((12, w("race", "Twelve")), (13, w("race", "thirteen")), (14, w("race", "fourteen"))):
            s("click", at=t)
        s("thud", at=w("race", "crowd"))
        s("thud", at=w("twelve", "Caught", 2))
        for k in (1, 2, 3):
            s("chime", at=w("twelve", "Missed", k), note="E6")
        s("thud", at=w("twelve", "eight") + 0.15)
        s("chime", at=w("why", "seventy"), note="G6")
        for k in range(12):
            s("tick", at=w("score", "wins") + 0.2 + 0.27 * k, note="D6", soft=True)
        s("chime", at=w("score", "Seventeen"), note="G6")
        s("whoosh", at=w("hole", "imaginary"))
        s("whoosh", at=self.T["cut_C"] + 0.1)
        s("pop", at=w("hybrid", "young"))
        s("thud", at=w("hybrid", "Eaten"))
        s("chime", at=w("y2024", "2245"), note="G6")
        for k in range(16):
            s("tick", at=self.T["cut_end"] + 0.6 + 0.62 * k + 0.55, note="G5", soft=True)
