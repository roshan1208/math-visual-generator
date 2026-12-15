"""foucault: the 2D body (Manim). FIRST PASS for the stills sheet. The 3D/real stretches (cold, hook, history footage,
loop/wonder, pole -> equator:Picture, proof -> walks, area, connect -> paris2:floor, check, finale) are three.js shots
spliced in by core/shot3d.py; under them this scene shows plain background.

Device (shared with foucault_globe.tsx): the floor disc seen from above: stone, LIME tick ring (the ground that turns),
ICE swing line (the thing that is carried, never twisted), brass bob. Colours: AMBER = the answer only, ROSE = the myth,
INK = the Earth's spin arrow and its parts. Everything is a pure function of the clock (redraw), so peek.py shows frames
exactly as rendered.
Angles: a floor turn `fl` is counterclockwise (the Earth's sense, seen from above the north); a swing angle `psi` is
measured clockwise from screen-up (as in the 3D shot), so a swing that turns with the floor has psi = -fl.
"""
from __future__ import annotations

import numpy as np

from base import *

STONE, BRASS, BARK, PAPER, PAPER_INK = "#3B2B22", "#C9A25A", "#4A2F1E", "#EADBC4", "#3A2A20"
LAT_P = np.radians(48.85)
SIN_P = float(np.sin(LAT_P))


def w(sec: str, word: str, k: int = 1) -> float:
    return cue(sec, word, k)


def P2(p) -> np.ndarray:
    return np.array([p[0], p[1], 0.0])


def label(s: str, p, size=34, color=INK, o=1.0, align="c", font=None) -> VMobject:
    m = glyphs(s, size, color, font or MONO).copy()
    m.set_fill(color, opacity=o)
    m.move_to(P2(p))
    if align == "l":
        m.align_to(P2(p), LEFT)
    elif align == "r":
        m.align_to(P2(p), RIGHT)
    return m


def serif(s: str, p, size=40, color=INK, o=1.0, align="c") -> VMobject:
    return label(s, p, size, color, o, align, MATH_FONT)


def arrow(a, b, color, width=6.0, o=1.0, tip=0.24) -> VGroup:
    a, b = np.asarray(a, float)[:2], np.asarray(b, float)[:2]
    d = b - a
    L = float(np.hypot(*d))
    if L < 1e-4 or o <= 0.01:
        return VGroup()
    u = d / L
    n = np.array([-u[1], u[0]])
    tip = min(tip, L * 0.6)
    base = b - u * tip
    return VGroup(Line(P2(a), P2(base)).set_stroke(color, width, o),
                  Polygon(P2(b), P2(base + n * tip * 0.55), P2(base - n * tip * 0.55)).set_stroke(width=0).set_fill(color, o))


def arc_arrow(pts, color, width, o) -> VGroup:
    """A polyline with an arrowhead sized to the stroke, pointing along its last segment."""
    if o <= 0.01 or len(pts) < 2:
        return VGroup()
    pts = np.asarray(pts, float)
    d = pts[-1] - pts[-2]
    u = d / max(1e-9, np.hypot(*d))
    n = np.array([-u[1], u[0]])
    L = 0.08 * width
    tip = pts[-1] + u * L * 0.5
    return VGroup(poly(pts, color, width, o), Polygon(P2(tip), P2(tip - u * L + n * L * 0.55), P2(tip - u * L - n * L * 0.55))
                  .set_stroke(width=0).set_fill(color, o))


def poly(pts, color, width, o=1.0) -> VMobject:
    pts = np.column_stack([np.asarray(pts)[:, :2], np.zeros(len(pts))])
    return segments(pts[:-1], pts[1:], stroke_color=color, stroke_width=width, stroke_opacity=o)


def dash(a, b, color, width=3.0, o=1.0, n=14) -> VMobject:
    a, b = np.asarray(a, float)[:2], np.asarray(b, float)[:2]
    k = np.linspace(0, 1, 2 * n + 1)
    p = a + (b - a) * k[:, None]
    return segments(np.column_stack([p[0:-1:2], np.zeros(n)]), np.column_stack([p[1::2], np.zeros(n)]), stroke_color=color, stroke_width=width, stroke_opacity=o)


def wedge(c, r, a0, a1, color, o) -> VMobject:
    """Filled sector from angle a0 to a1 (radians, counterclockwise from screen-up)."""
    if abs(a1 - a0) < 1e-3 or o <= 0.01:
        return VGroup()
    return AnnularSector(inner_radius=0, outer_radius=r, angle=a1 - a0, start_angle=PI / 2 + a0,
                         fill_color=color, fill_opacity=o, stroke_width=0).shift(P2(c))


def arc_pts(c, r, a0, a1, n=60) -> np.ndarray:
    a = np.linspace(a0, a1, n)
    return np.column_stack([c[0] - r * np.sin(a), c[1] + r * np.cos(a)])


def disc_top(c, r, t, fl=0.0, psi=0.0, o=1.0, bob=1.0, swing_o=1.0, ticks=24) -> VGroup:
    """The floor disc from above: stone, LIME tick ring turned by fl (counterclockwise), ICE swing line at psi, bob."""
    if o <= 0.01:
        return VGroup()
    c = np.asarray(c, float)
    g = VGroup(Circle(radius=r, stroke_width=0, fill_color=STONE, fill_opacity=0.95 * o).move_to(P2(c)),
               Circle(radius=r * 0.985, stroke_color=LIME, stroke_width=3, stroke_opacity=0.5 * o, fill_opacity=0).move_to(P2(c)))
    i = np.arange(ticks)
    a = fl + i / ticks * TAU
    r0 = np.where(i == 0, r * 0.6, np.where(i % 6 == 0, r * 0.76, r * 0.84))
    d = np.column_stack([-np.sin(a), np.cos(a), np.zeros(ticks)])
    c3 = P2(c)
    g.add(segments(c3 + d[1:] * r0[1:, None], c3 + d[1:] * r * 0.93, stroke_color=LIME, stroke_width=3.2, stroke_opacity=0.95 * o))
    g.add(Line(c3 + d[0] * r0[0], c3 + d[0] * r * 0.95).set_stroke(LIME, 7, o))
    if swing_o > 0.01:
        u = np.array([np.sin(psi), np.cos(psi)])
        g.add(Line(P2(c - u * r * 0.8), P2(c + u * r * 0.8)).set_stroke(ICE, 6, o * swing_o))
        if bob > 0:
            b = c + u * r * 0.58 * np.sin(t * TAU / 1.6) * bob
            g.add(Circle(radius=r * 0.085, stroke_width=0, fill_color=BRASS, fill_opacity=o * swing_o).move_to(P2(b)),
                  Circle(radius=r * 0.03, stroke_width=0, fill_color="#FFF1D0", fill_opacity=0.8 * o * swing_o).move_to(P2(b + r * 0.025)))
    return g


def stamp(s: str, p, o: float, k: float, color=ROSE, size=40, rot=-0.1) -> VGroup:
    """A rubber stamp landing: k 0..1 (scales down from 1.6x as it lands)."""
    if o <= 0.01 or k <= 0:
        return VGroup()
    txt = glyphs(s, size, color, MONO).copy().set_fill(color, o * k)
    box = RoundedRectangle(corner_radius=0.08, width=txt.width + 0.55, height=txt.height + 0.4).set_stroke(color, 5, o * k).set_fill(opacity=0)
    g = VGroup(box, txt.move_to(box)).move_to(P2(p))
    return g.scale(1 + 0.6 * (1 - k)).rotate(rot)


def log_side(c, half, r, roll, o=1.0) -> VGroup:
    """A log from the side, its axis along screen x, rolling about it: front bark stripes slide down as it rolls."""
    if o <= 0.01:
        return VGroup()
    c = np.asarray(c, float)
    g = VGroup(Rectangle(width=2 * half, height=2 * r).move_to(P2(c)).set_stroke(LIME, 3, 0.8 * o).set_fill(BARK, 0.95 * o))
    ph = roll + np.arange(9) / 9 * TAU
    vis = np.sin(ph) > 0.05
    ys = c[1] + r * np.cos(ph[vis])
    op = np.sin(ph[vis])
    for y, a in zip(ys, op):
        g.add(Line(P2((c[0] - half + 0.05, y)), P2((c[0] + half - 0.05, y))).set_stroke(LIME, 2.5, 0.45 * a * o))
    e = c + np.array([half, 0])
    g.add(Ellipse(width=0.62 * r, height=2 * r).move_to(P2(e)).set_stroke(LIME, 3, 0.8 * o).set_fill("#6B4630", o))
    for k in (0.35, 0.68):
        g.add(Ellipse(width=0.62 * r * k, height=2 * r * k).move_to(P2(e)).set_stroke(LIME, 2, 0.4 * o))
    g.add(Line(P2(e), P2(e + np.array([0.31 * r * np.sin(roll), r * np.cos(roll)]))).set_stroke(LIME, 3, 0.8 * o))
    return g


def record(c, r, spin, o=1.0) -> VGroup:
    """A vinyl record from above, turning counterclockwise by spin."""
    if o <= 0.01:
        return VGroup()
    c = np.asarray(c, float)
    g = VGroup(Circle(radius=r, stroke_width=0, fill_color="#1A1310", fill_opacity=0.97 * o).move_to(P2(c)))
    for k in np.linspace(0.45, 0.95, 6):
        g.add(Circle(radius=r * k, stroke_color=DIM, stroke_width=1.5, stroke_opacity=0.45 * o, fill_opacity=0).move_to(P2(c)))
    g.add(wedge(c, r * 0.97, spin + 0.3, spin + 0.75, INK, 0.07 * o))
    g.add(Circle(radius=r * 0.32, stroke_width=0, fill_color=LIME, fill_opacity=0.9 * o).move_to(P2(c)))
    g.add(Line(P2(c), P2(c + r * 0.3 * np.array([-np.sin(spin), np.cos(spin)]))).set_stroke(STONE, 5, o))
    g.add(Circle(radius=r * 0.04, stroke_width=0, fill_color=BG, fill_opacity=o).move_to(P2(c)))
    return g


def ant(p, o=1.0, s=1.0) -> VGroup:
    """A tiny ant facing screen-right."""
    if o <= 0.01:
        return VGroup()
    p = np.asarray(p, float)
    g = VGroup()
    for dx, rr in ((-0.16, 0.075), (0.0, 0.05), (0.13, 0.055)):
        g.add(Circle(radius=rr * s, stroke_width=0, fill_color=INK, fill_opacity=o).move_to(P2(p + np.array([dx * s, 0]))))
    for dx in (-0.06, 0.0, 0.06):
        for sy in (1, -1):
            g.add(Line(P2(p + np.array([dx * s, 0])), P2(p + np.array([(dx - 0.05) * s, 0.13 * sy * s]))).set_stroke(INK, 2, o))
    return g


def check_mark(c, s, color, o) -> VMobject:
    c = np.asarray(c, float)
    return poly(c + s * np.array([[-0.5, 0.0], [-0.15, -0.38], [0.55, 0.45]]), color, 9, o)


class Foucault(BaseScene):
    def construct(self):
        self.init_stage()
        self.precompute()
        for fn in (self.dials, self.history, self.twist, self.keys, self.log_ant, self.recap, self.split, self.share,
                   self.payoff, self.curve, self.dial2):
            self.add(redraw(fn))
        self.transition(self.T["k_try"] - 0.4)
        self.transition(self.T["r_the"] - 0.4)
        self.hit(self.T["t_floor"], at=(0, 0.55), color=AMBER, sparks=False, flash=False)
        self.finish_stage()

    def precompute(self):
        T = self.T = {}
        for key, (s, word, k) in {
            "m_once": ("myth", "once", 1), "m_spins": ("myth", "spins", 1), "m_day2": ("myth", "day", 2), "m_paris": ("myth", "Paris", 1),
            "m_how": ("myth", "how", 1),
            "b_about": ("bust", "About", 1), "b_32": ("bust", "thirty-two", 1), "b_north": ("bust", "North", 1),
            "b_24": ("bust", "twenty-four", 1), "b_eq": ("bust", "equator", 1), "b_never": ("bust", "never", 1),
            "h_18": ("history", "eighteen", 1), "h_leon": ("history", "Leon", 1), "h_sent": ("history", "sent", 1),
            "h_come": ("history", "come", 1), "h_weeks": ("history", "Weeks", 1),
            "t_first": ("twist", "First", 1), "t_isnt": ("twist", "isn't", 1), "t_floor": ("twist", "floor", 1),
            "k_try": ("keys", "Try", 1), "k_swinging": ("keys", "swinging", 1), "k_turn": ("keys", "turn", 1),
            "k_keep": ("keys", "keep", 1), "k_you": ("keys", "You", 1), "k_doesnt": ("keys", "doesn't", 1),
            "e_pic": ("equator", "Picture", 1), "e_ant": ("equator", "ant", 1), "e_tipped": ("equator", "tipped", 1),
            "e_never": ("equator", "never", 1), "e_so": ("equator", "So", 1),
            "r_the": ("recap", "The", 1), "r_pole": ("recap", "pole", 1), "r_eq": ("recap", "equator", 1),
            "r_paris": ("recap", "Paris", 1), "r_between": ("recap", "between", 1),
            "s_arrow": ("split", "arrow", 1), "s_slide": ("split", "slide", 1), "s_tilted": ("split", "tilted", 1),
            "s_up": ("split", "straight", 1), "s_record": ("split", "record", 1), "s_flat": ("split", "flat", 1),
            "s_log": ("split", "log", 1),
            "q_at": ("share", "At", 1), "q_eq": ("share", "equator", 1), "q_paris": ("share", "Paris", 1),
            "q_three": ("share", "three", 1), "q_sine": ("share", "sine", 1), "q_only": ("share", "only", 1),
            "p_turns": ("payoff", "turns", 1), "p_three": ("payoff", "three", 1), "p_slower": ("payoff", "Slower", 1),
            "p_third": ("payoff", "third", 1), "p_32": ("payoff", "thirty-two", 1),
            "c_on": ("curve", "On", 1), "c_unch": ("curve", "unchanged", 1), "c_ball": ("curve", "ball", 1),
            "c_how": ("curve", "how", 1), "c_wraps": ("curve", "wraps", 1),
            "d_floor": ("paris2", "floor", 1), "d_full": ("paris2", "full", 1), "d_quarter": ("paris2", "quarter", 3),
            "d_three": ("paris2", "three", 1), "d_32": ("paris2", "thirty-two", 1),
        }.items():
            T[key] = w(s, word, k)
        # twist: a fixed star field around the floor (the reference that never turns)
        g = np.random.default_rng(5)
        a, rr = g.uniform(0, TAU, 90), np.sqrt(g.uniform(3.0 ** 2, 7.5 ** 2, 90))
        self.stars = np.column_stack([rr * np.cos(a), rr * np.sin(a)])
        self.star_r = g.uniform(0.018, 0.045, 90)

    def note(self, s: str, o: float) -> VMobject:
        return label(s, (-6.85, 3.62), 20, DIM, 0.85 * o, "l") if o > 0.01 else VGroup()

    # ---------------- myth + bust: one dial becomes three ----------------
    def dials(self):
        t, T = self.t(), self.T
        o = gate(t, PH["myth"] - 0.4, PH["myth"] + 0.2, PH["history"] - 0.5, PH["history"] + 0.1)
        if o <= 0:
            return VGroup()
        g = VGroup()
        mv = ease((t - T["b_about"] + 0.7) / 0.9)                     # the myth dial slides into the Paris slot
        cP = (1 - mv) * np.array([-2.7, 0.55]) + mv * np.array([0.0, 0.8])
        rP = 2.2 + (1.3 - 2.2) * mv
        # myth: the guessed swing, once round in "a day" (time-lapse)
        guess = TAU * ease((t - T["m_spins"]) / (T["m_day2"] + 0.4 - T["m_spins"]))
        day = 7.0                                                       # bust time-lapse: 1 day in 7 s
        bt = max(0.0, t - T["b_32"] + 0.3)
        psiP = guess + (TAU / day) * SIN_P * bt
        g.add(disc_top(cP, rP, t, 0.0, psiP, o))
        # myth right column: stamp, hours readout, the question
        mo = o * (1 - mv)
        if mo > 0.01:
            hrs = 24 * ease((t - T["m_spins"]) / (T["m_day2"] + 0.4 - T["m_spins"]))
            q = ease((t - T["m_how"]) / 0.4)
            g.add(label("ONE FULL CIRCLE", (3.2, 0.95), 24, DIM, mo * ease((t - T["m_spins"]) / 0.4)))
            if q < 1:
                g.add(label(f"{hrs:.0f} h", (3.2, 0.1), 72, INK, mo * ease((t - T["m_spins"]) / 0.4) * (1 - q)))
            g.add(label("? HOURS", (3.2, 0.1), 72, ROSE, mo * q))
            g.add(label("PARIS", (cP[0], cP[1] + rP + 0.45), 28, DIM, mo * ease((t - T["m_paris"]) / 0.4)))
            g.add(self.note("THE GUESS · TIME-LAPSE", mo * ease((t - T["m_spins"]) / 0.4)))
        # the myth stamp: lands on "once", moves to the top in bust, cracks and falls on "never"
        sk = ease((t - T["m_once"] + 0.05) / 0.25)
        crack = ease((t - T["b_never"]) / 0.5)
        sp = (1 - mv) * np.array([3.2, 2.35]) + mv * np.array([2.25, 3.15])
        st = stamp("ONCE A DAY?", sp + np.array([0, -1.2 * crack ** 2]), o * (1 - crack), sk, size=40 - 10 * mv, rot=-0.1 - 0.5 * crack)
        g.add(st)
        if 0 < crack < 1:
            z = sp + np.array([[-1.3, 0.25], [-0.5, -0.1], [0.1, 0.3], [0.7, -0.2], [1.3, 0.1]]) * (1 - 0.2 * mv)
            g.add(poly(z + np.array([0, -1.2 * crack ** 2]), BG, 9, 1 - crack))
        # bust: three dials, each with its own answer
        if mv > 0.01:
            bo = o * mv
            g.add(label("PARIS", (0, 2.55), 26, DIM, bo))
            k32 = ease((t - T["b_32"]) / 0.9)
            if t > T["b_32"] - 0.2:
                g.add(label(f"{32 * k32:.0f}", (0, -1.05), 72, AMBER, bo * ease((t - T["b_32"] + 0.2) / 0.2)))
                g.add(label("HOURS", (0, -1.75), 24, AMBER, bo * ease((t - T["b_32"]) / 0.3)))
            po = bo * ease((t - T["b_north"]) / 0.5)
            g.add(disc_top((-4.5, 0.8), 1.3, t, 0.0, (TAU / day) * max(0.0, t - T["b_north"]), po))
            g.add(label("NORTH POLE", (-4.5, 2.55), 26, DIM, po))
            g.add(label("24", (-4.5, -1.05), 72, INK, bo * ease((t - T["b_24"]) / 0.3)))
            g.add(label("HOURS", (-4.5, -1.75), 24, INK, bo * ease((t - T["b_24"]) / 0.3)))
            eo = bo * ease((t - T["b_eq"]) / 0.5)
            g.add(disc_top((4.5, 0.8), 1.3, t, 0.0, 0.0, eo))
            g.add(label("EQUATOR", (4.5, 2.55), 26, DIM, eo))
            g.add(label("NEVER", (4.5, -1.05), 72, INK, bo * ease((t - T["b_never"]) / 0.3)))
            g.add(self.note("TIME-LAPSE · 1 DAY IN 7 s", bo * ease((t - T["b_32"]) / 0.4)))
        return g

    # ---------------- history: 1851 and the invitation (our replica) ----------------
    def history(self):
        t, T = self.t(), self.T
        o = gate(t, PH["history"] - 0.1, PH["history"] + 0.4, T["h_weeks"] + 0.2, T["h_weeks"] + 0.6)
        if o <= 0:
            return VGroup()
        g = VGroup()
        up = ease((t - T["h_sent"]) / 0.8)
        yo = ease((t - T["h_18"] + 0.1) / 0.4)
        g.add(serif("1851", (0, 1.3 + 2.0 * up + 0.2 * (1 - yo)), 120 - 70 * up, INK, o * yo))
        lo = ease((t - T["h_leon"]) / 0.4)
        g.add(serif("Léon Foucault", (0, 0.05 + 3.0 * up), 46 - 16 * up, DIM, o * lo * (1 - up)))
        co = o * up
        if co > 0.01:
            cy = 0.35 - 0.5 * (1 - up)
            card = RoundedRectangle(corner_radius=0.12, width=7.6, height=3.9).move_to(P2((0, cy)))
            g.add(card.copy().shift(P2((0.07, -0.1))).set_fill("#000000", 0.45 * co).set_stroke(width=0))
            g.add(card.set_fill(PAPER, 0.96 * co).set_stroke(PAPER_INK, 2, 0.4 * co))
            g.add(RoundedRectangle(corner_radius=0.08, width=7.2, height=3.5).move_to(P2((0, cy))).set_fill(opacity=0).set_stroke(PAPER_INK, 1.5, 0.35 * co))
            g.add(serif("You are invited", (0, cy + 1.05), 38, PAPER_INK, co))
            l1 = serif("to come and watch", (0, cy + 0.2), 58, PAPER_INK, co)
            l2 = serif("the Earth turn.", (0, cy - 0.62), 58, PAPER_INK, co)
            g.add(l1, l2)
            hk = ease((t - T["h_come"]) / 0.9)
            for m, k in ((l1, min(1, hk * 2)), (l2, max(0, hk * 2 - 1))):
                if k > 0:
                    a = m.get_corner(DL) + np.array([0, -0.08, 0])
                    g.add(Line(a, a + np.array([m.width * k, 0, 0])).set_stroke(AMBER, 6, co))
            g.add(label("PARIS · 1851", (0, cy - 1.45), 22, PAPER_INK, 0.7 * co))
            g.add(label("REPLICA", (3.25, cy - 1.45), 18, PAPER_INK, 0.55 * co, "r"))
        return g

    # ---------------- twist: the swing never turns, the floor does ----------------
    def twist(self):
        t, T = self.t(), self.T
        o = gate(t, PH["twist"] - 0.45, PH["twist"] - 0.05, T["k_try"] - 0.1, T["k_try"] - 0.05)
        if o <= 0:
            return VGroup()
        c, r, rate = np.array([0.0, 0.55]), 2.5, 0.32
        tf = T["t_floor"] - 0.05
        psi = rate * (min(t, tf) - PH["twist"])                  # floor frame: the swing (and the sky) creep clockwise
        fl = rate * max(0.0, t - tf)                               # then the true frame: floor turns, swing and sky stay
        so = ease((t - T["t_isnt"] + 0.4) / 0.6) * o
        g = VGroup()
        if so > 0.01:
            a = -psi
            R2 = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
            pts = self.stars @ R2.T + c
            keep = (np.abs(pts[:, 0]) < 7.3) & (np.abs(pts[:, 1]) < 4.1)
            for p, rr in zip(pts[keep], self.star_r[keep]):
                g.add(Circle(radius=rr, stroke_width=0, fill_color=INK, fill_opacity=0.55 * so).move_to(P2(p)))
        g.add(disc_top(c, r, t, fl, psi, o))
        q = ease((t - T["t_isnt"]) / 0.4) * (1 - ease((t - tf) / 0.3))
        g.add(label("SWING TURNING?", (4.75, 2.7), 30, ICE, o * q))
        a2 = ease((t - tf - 0.4) / 0.4)
        g.add(label("SWING: STILL", (4.75, 2.7), 30, ICE, o * a2))
        g.add(label("FLOOR: TURNING", (4.75, -1.45), 30, LIME, o * a2))
        if a2 > 0.01:
            pts = arc_pts(c, r + 0.32, 3.6, 4.4)
            g.add(arc_arrow(pts, LIME, 6, o * a2))
        g.add(self.note("TIME-LAPSE", o * ease((t - PH["twist"] - 0.3) / 0.4)))
        return g

    # ---------------- keys: turn on the spot, the swing stays ----------------
    def keys(self):
        t, T = self.t(), self.T
        o = gate(t, T["k_try"] - 0.05, T["k_try"], PH["pole"] + 0.3, PH["pole"] + 0.6)
        if o <= 0:
            return VGroup()
        c = np.array([0.0, 0.5])
        phi = TAU * ease((t - T["k_turn"]) / (T["k_you"] - 0.1 - T["k_turn"]))   # you turn once, slowly
        R2 = np.array([[np.cos(phi), -np.sin(phi)], [np.sin(phi), np.cos(phi)]])
        g = VGroup()
        body = Ellipse(width=3.3, height=1.15).move_to(P2(c)).rotate(phi).set_fill(LIME, 0.22 * o).set_stroke(LIME, 3, 0.9 * o)
        for sx in (-1, 1):                                   # arms up to the hand above the head
            g.add(Line(P2(c + R2 @ np.array([1.3 * sx, 0.12])), P2(c + R2 @ np.array([0.24 * sx, 0.42]))).set_stroke(LIME, 10, 0.8 * o))
        head = Circle(radius=0.52, stroke_color=LIME, stroke_width=3, stroke_opacity=o, fill_color=LIME, fill_opacity=0.35 * o).move_to(P2(c))
        nose = Polygon(*[P2(c + R2 @ v) for v in ([0, 0.85], [-0.2, 0.5], [0.2, 0.5])]).set_stroke(width=0).set_fill(LIME, o)
        g.add(body, head, nose)
        psi = 0.62
        so = ease((t - T["k_swinging"]) / 0.5)
        u = np.array([np.sin(psi), np.cos(psi)])
        if so > 0.01:
            g.add(Line(P2(c - 2.9 * u), P2(c + 2.9 * u)).set_stroke(ICE, 7, o * so))
            kp = c + u * 2.5 * np.sin((t - T["k_swinging"]) * TAU / 1.6)
            g.add(Line(P2(c), P2(kp)).set_stroke(DIM, 2, 0.6 * o * so))
            g.add(Circle(radius=0.14, stroke_color=BRASS, stroke_width=5, stroke_opacity=o * so, fill_opacity=0).move_to(P2(kp)))
            for dv, ln in (((0.18, -0.12), 0.34), ((-0.05, -0.2), 0.28)):
                a = kp + np.array(dv)
                g.add(Line(P2(a), P2(a + np.array([0.12, -ln]))).set_stroke(BRASS, 7, o * so))
        g.add(label("TRY IT", (-6.85, 3.55), 30, AMBER, o * ease((t - T["k_try"]) / 0.4), "l"))
        yo = ease((t - T["k_you"]) / 0.4)
        if yo > 0.01:
            pts = arc_pts(c, 2.35, 2.3, 3.9)
            g.add(arc_arrow(pts, LIME, 6, o * yo))
            g.add(label("YOU TURN", (-3.9, -1.4), 34, LIME, o * yo))
        g.add(label("IT DOESN'T", (3.7, 3.0), 34, ICE, o * ease((t - T["k_doesnt"]) / 0.4)))
        return g

    # ---------------- equator: the ant on a rolling log ----------------
    def log_ant(self):
        t, T = self.t(), self.T
        o = gate(t, T["e_pic"] - 0.45, T["e_pic"] - 0.05, T["r_the"] - 0.1, T["r_the"] - 0.05)
        if o <= 0:
            return VGroup()
        g = VGroup()
        side = ease((t - T["e_so"]) / 0.8)
        lo = o * (1 - 0.6 * side)
        c = np.array([-0.4 - 2.6 * side, 0.6])
        half, r = 3.1 - 1.0 * side, 1.25
        roll = 1.15 * max(0.0, t - T["e_pic"])
        g.add(log_side(c, half, r, roll, lo))
        a = roll - 1.15 * max(0.0, T["e_ant"] - T["e_pic"])               # the ant's place round the log (0 = on top)
        ao = lo * ease((t - T["e_ant"]) / 0.4)
        front = np.cos(a) > -0.2 and np.sin(a) > -0.35
        if ao > 0.01:
            p = np.array([c[0] - 0.4, c[1] + (r + 0.06) * np.cos(a)])
            vis = 1.0 if front else 0.4
            g.add(ant(p, ao * vis, 2.3))
            g.add(arrow(p + np.array([0.45, 0]), p + np.array([1.45, 0]), ICE, 6, ao * vis, 0.26))
        g.add(label("TIPPED OVER AND OVER", (-2.2, 2.75), 28, LIME, lo * ease((t - T["e_tipped"]) / 0.4)))
        g.add(label("NEVER SPINS ON THE SPOT", (2.6, 2.75), 28, ICE, lo * ease((t - T["e_never"]) / 0.4) * max(0.0, 1 - 3 * side)))
        do = o * side
        if do > 0.01:
            g.add(disc_top((3.6, 0.6), 1.7, t, 0.0, 0.0, do))
            g.add(label("EQUATOR FLOOR", (3.6, 2.75), 26, DIM, o * ease((side - 0.45) / 0.55)))
            g.add(label("NO TURN", (3.6, -1.5), 34, LIME, do * ease((t - T["e_so"] - 0.6) / 0.4)))
        return g

    # ---------------- recap: record | Paris ? | log ----------------
    def recap(self):
        t, T = self.t(), self.T
        o = gate(t, T["r_the"] - 0.05, T["r_the"], PH["split"] - 0.4, PH["split"] + 0.1)
        if o <= 0:
            return VGroup()
        g = VGroup()
        po = o * ease((t - T["r_pole"]) / 0.4)
        g.add(record((-4.6, 0.7), 1.5, 1.4 * (t - T["r_pole"]), po))
        g.add(label("POLE", (-4.6, 2.65), 28, DIM, po), label("SPINNING RECORD", (-4.6, -1.25), 26, LIME, po))
        eo = o * ease((t - T["r_eq"]) / 0.4)
        g.add(log_side((4.3, 0.7), 1.25, 0.65, 1.4 * (t - T["r_eq"]), eo))
        g.add(label("EQUATOR", (4.6, 2.65), 28, DIM, eo), label("ROLLING LOG", (4.6, -1.25), 26, LIME, eo))
        mo = o * ease((t - T["r_paris"]) / 0.4)
        g.add(disc_top((0, 0.7), 1.3, t, 0.0, 0.0, mo, bob=0, swing_o=0.5))
        g.add(serif("?", (0, 0.72), 110, INK, mo), label("PARIS", (0, 2.65), 28, DIM, mo))
        g.add(label("IN BETWEEN", (0, -1.25), 26, INK, o * ease((t - T["r_between"]) / 0.4)))
        return g

    # ---------------- split: the spin arrow at Paris, in two parts ----------------
    def split(self):
        t, T = self.t(), self.T
        o = gate(t, PH["split"] - 0.3, PH["split"] + 0.3, PH["share"] - 0.5, PH["share"] + 0.05)
        if o <= 0:
            return VGroup()
        dx = 2.4 * (1 - ease((t - T["s_up"] + 0.6) / 0.9))          # centred alone, slides left when the parts arrive
        c, R, L = np.array([-4.8 + dx, -2.2]), 3.4, 2.4
        nrm = np.array([np.cos(LAT_P), np.sin(LAT_P)])
        tan = np.array([-np.sin(LAT_P), np.cos(LAT_P)])
        Pp, N = c + R * nrm, c + np.array([0, R])
        g = VGroup(Circle(radius=R, stroke_color=INK, stroke_width=3.5, stroke_opacity=0.75 * o, fill_color="#2A1A12", fill_opacity=0.9 * o).move_to(P2(c)))
        g.add(dash(c - np.array([0, R + 0.4]), c + np.array([0, R + 0.25]), DIM, 2.5, 0.6 * o, 18))
        g.add(dash(c - np.array([R, 0]), c + np.array([R, 0]), DIM, 2.5, 0.45 * o, 18))
        g.add(label("PARIS", Pp + np.array([-0.95, -0.4]), 24, DIM, o * ease((t - T["s_slide"]) / 0.4)))
        g.add(Circle(radius=0.07, stroke_width=0, fill_color=INK, fill_opacity=o).move_to(P2(Pp)))
        ao = o * ease((t - T["s_arrow"] + 0.2) / 0.5)
        sl = ease((t - T["s_slide"]) / 1.2)
        base = N + (Pp - N) * sl
        parts = ease((t - T["s_up"] + 0.2) / 0.6)
        g.add(arrow(base, base + np.array([0, L]), INK, 8, ao * (1 - 0.65 * parts), 0.3))
        if ao > 0.01:                                             # the spin curl round the arrow
            cc = base + np.array([0, L * 0.55])
            e = Ellipse(width=0.9, height=0.28).move_to(P2(cc)).set_stroke(INK, 3, 0.7 * ao * (1 - parts)).set_fill(opacity=0)
            g.add(e)
        tl = ease((t - T["s_tilted"]) / 0.6)
        if tl > 0.01:
            g.add(Line(P2(Pp - 1.5 * tan), P2(Pp + 1.5 * tan)).set_stroke(LIME, 6, o * tl))
            g.add(dash(Pp, Pp + 2.3 * nrm, DIM, 3, o * tl, 8))
            ap = arc_pts(Pp, 0.8, 0.0, -(PI / 2 - LAT_P), 30)
            g.add(poly(ap, INK, 3, 0.8 * o * tl))
            g.add(label("YOUR FLOOR", Pp + np.array([1.8, -0.3]), 22, LIME, o * tl * (1 - parts)))
        up_tip, fl_tip = Pp + L * SIN_P * nrm, Pp + L * np.cos(LAT_P) * tan
        if parts > 0.01:
            g.add(arrow(Pp, Pp + (up_tip - Pp) * parts, INK, 9, o, 0.3))
            g.add(dash(up_tip, Pp + np.array([0, L]), DIM, 2, 0.6 * o * parts, 6))
            g.add(label("UP PART", (1.0, 2.35), 38, INK, o * parts, "l"))
            g.add(label("SPINS YOU", (1.0, 1.7), 26, DIM, o * parts, "l"))
            ro = o * ease((t - T["s_record"]) / 0.4)
            g.add(record((5.2, 2.05), 0.55, 1.6 * (t - T["s_record"]), ro))
        fk = ease((t - T["s_flat"] + 0.1) / 0.6)
        if fk > 0.01:
            g.add(arrow(Pp, Pp + (fl_tip - Pp) * fk, INK, 9, 0.75 * o, 0.3))
            g.add(dash(fl_tip, Pp + np.array([0, L]), DIM, 2, 0.6 * o * fk, 6))
            g.add(label("FLAT PART", (1.0, 0.35), 38, INK, 0.8 * o * fk, "l"))
            g.add(label("ROLLS YOU", (1.0, -0.3), 26, DIM, o * fk, "l"))
            lg = o * ease((t - T["s_log"]) / 0.4)
            g.add(log_side((4.95, 0.05), 0.75, 0.38, 1.6 * (t - T["s_log"]), lg))
        return g

    # ---------------- share: how big is the straight-up part? ----------------
    def share(self):
        t, T = self.t(), self.T
        o = gate(t, PH["share"] - 0.3, PH["share"] + 0.3, PH["payoff"] - 0.5, PH["payoff"] + 0.05)
        if o <= 0:
            return VGroup()
        c, R, L = np.array([-6.2, -1.9]), 4.1, 1.7
        lat = np.radians(90 - 90 * ease((t - T["q_eq"]) / 0.7) + 48.85 * ease((t - T["q_paris"]) / 0.8))
        g = VGroup(wedge(c, R, -PI / 2, 0, "#2A1A12", 0.85 * o))
        g.add(poly(arc_pts(c, R, -PI / 2, 0, 80), INK, 3, 0.55 * o))
        g.add(label("POLE", c + np.array([0.0, R + 0.35]), 22, DIM, o), label("EQUATOR", c + np.array([R + 0.2, -0.35]), 22, DIM, o, "l"))
        nrm = np.array([np.cos(lat), np.sin(lat)])
        p = c + R * nrm
        mo = o * ease((t - T["q_at"] + 0.3) / 0.4)
        g.add(arrow(p, p + np.array([0, L]), INK, 6, 0.3 * mo, 0.26))
        s = float(np.sin(lat))
        g.add(arrow(p, p + nrm * L * s, INK, 9, mo, 0.28))
        g.add(Circle(radius=0.08, stroke_width=0, fill_color=INK, fill_opacity=mo).move_to(P2(p)))
        amb = ease((t - T["q_three"]) / 0.3)
        col = interpolate_color(ManimColor(INK), ManimColor(AMBER), amb)
        x0, y0, H = 1.3, -1.6, 3.8
        g.add(Rectangle(width=1.0, height=H).move_to(P2((x0, y0 + H / 2))).set_stroke(DIM, 2.5, 0.8 * o).set_fill(opacity=0))
        if s > 0.005:
            g.add(Rectangle(width=0.94, height=H * s).move_to(P2((x0, y0 + H * s / 2))).set_stroke(width=0).set_fill(col, 0.9 * mo))
        g.add(label("STRAIGHT-UP PART", (x0, y0 + H + 0.45), 24, DIM, o))
        g.add(label(f"{100 * s:.0f}%", (x0 + 1.1, y0 + H * s), 64, col, mo, "l"))
        g.add(label("≈ 3/4", (x0 + 1.1, y0 + H * s - 0.75), 34, AMBER, o * amb, "l"))
        so = o * gate(t, T["q_sine"] - 0.1, T["q_sine"] + 0.3, T["q_only"] + 0.2, T["q_only"] + 0.6)
        g.add(serif("= sin(latitude)", (x0 + 1.1, y0 + H * s - 1.45), 34, INK, so, "l"))
        return g

    # ---------------- payoff: 3/4 speed -> a third longer -> 32 hours ----------------
    def payoff(self):
        t, T = self.t(), self.T
        o = gate(t, PH["payoff"] - 0.3, PH["payoff"] + 0.3, PH["proof"] + 0.3, PH["proof"] + 0.6)
        if o <= 0:
            return VGroup()
        g = VGroup()
        wr = 0.9 * max(0.0, t - T["p_turns"])
        g.add(disc_top((-3.4, 1.15), 1.45, t, wr, 0.0, o))
        g.add(disc_top((3.4, 1.15), 1.45, t, 0.75 * wr, 0.0, o))
        g.add(label("POLE · FULL SPEED", (-3.4, 3.0), 26, DIM, o))
        g.add(label("PARIS ·", (3.4 - 1.0, 3.0), 26, DIM, o, "r"))
        g.add(label("3/4 SPEED", (3.4 - 0.78, 3.0), 26, AMBER, o * ease((t - T["p_three"]) / 0.4), "l"))
        bo = o * ease((t - T["p_slower"]) / 0.5)
        if bo > 0.01:
            y, L = -1.35, 3.0
            g.add(Rectangle(width=L, height=0.22).move_to(P2((-4.9 + L / 2, y))).set_stroke(width=0).set_fill(INK, 0.85 * bo))
            g.add(label("24 h", (-4.9 + L + 0.25, y), 30, INK, bo, "l"))
            ext = ease((t - T["p_third"]) / 0.8)
            g.add(Rectangle(width=L, height=0.22).move_to(P2((0.9 + L / 2, y))).set_stroke(width=0).set_fill(INK, 0.85 * bo))
            if ext > 0.01:
                g.add(Rectangle(width=L / 3 * ext, height=0.22).move_to(P2((0.9 + L + L / 6 * ext, y))).set_stroke(width=0).set_fill(AMBER, bo))
                g.add(label("+ 1/3", (0.9 + L + L / 6, y + 0.45), 26, AMBER, bo * ext))
            hrs = 24 + 8 * ease((t - T["p_32"]) / 0.8)
            g.add(label(f"{hrs:.0f} h", (0.9 + L * (1 + ext / 3) + 0.25, y), 30, AMBER if t > T["p_32"] else INK, bo, "l"))
        g.add(self.note("FLOORS SEEN AGAINST THE SWING · TIME-LAPSE", o * ease((t - T["p_turns"]) / 0.4)))
        return g

    # ---------------- curve: flat floor vs ball ----------------
    def curve(self):
        t, T = self.t(), self.T
        o = gate(t, PH["curve"] - 0.4, PH["curve"] + 0.1, PH["area"] + 0.3, PH["area"] + 0.6)
        if o <= 0:
            return VGroup()
        g = VGroup()
        # left: a flat floor, a square walk, the arrow comes home unchanged
        g.add(label("FLAT FLOOR", (-3.6, 3.1), 28, DIM, o))
        xs = np.linspace(-6.2, -1.0, 9)
        ys = np.linspace(-1.4, 2.4, 7)
        g.add(segments(np.array([[x, ys[0], 0] for x in xs]), np.array([[x, ys[-1], 0] for x in xs]), stroke_color=AXIS, stroke_width=2, stroke_opacity=0.7 * o))
        g.add(segments(np.array([[xs[0], y, 0] for y in ys]), np.array([[xs[-1], y, 0] for y in ys]), stroke_color=AXIS, stroke_width=2, stroke_opacity=0.7 * o))
        sq = np.array([[-5.2, -0.8], [-5.2, 1.8], [-2.0, 1.8], [-2.0, -0.8], [-5.2, -0.8]])
        k = 4 * ease((t - T["c_on"]) / (T["c_unch"] - 0.1 - T["c_on"]))
        i = min(3, int(k))
        pos = sq[i] + (sq[i + 1] - sq[i]) * (k - i)
        g.add(poly(np.vstack([sq[: i + 1], pos]), INK, 4, 0.8 * o))
        g.add(arrow(pos, pos + np.array([0, 0.9]), ICE, 7, o, 0.26), Circle(radius=0.09, stroke_width=0, fill_color=INK, fill_opacity=o).move_to(P2(pos)))
        ck = ease((t - T["c_unch"]) / 0.4)
        g.add(arrow(sq[0] + np.array([0.0, 0]), sq[0] + np.array([0, 0.9]), ICE, 7, 0.4 * o * ck, 0.26))
        g.add(check_mark((-4.2, 0.45), 0.8, LIME, o * ck))
        g.shift(3.0 * (1 - ease((t - T["c_ball"] + 0.7) / 0.9)) * RIGHT)   # the flat floor sits centred until the ball arrives
        # right: a ball, the walked triangle, a quarter turn at the pole
        bo = o * ease((t - T["c_ball"] + 0.2) / 0.4)
        c, R = np.array([3.6, 0.3]), 2.3
        g.add(label("BALL", (3.6, 3.1), 28, DIM, bo))
        g.add(Circle(radius=R, stroke_color=INK, stroke_width=3, stroke_opacity=0.5 * bo, fill_color="#2A1A12", fill_opacity=0.85 * bo).move_to(P2(c)))
        d = self._geo(40, 45)
        right = np.cross(np.array([0, 1.0, 0]), d)
        right /= np.linalg.norm(right)
        upv = np.cross(d, right)
        proj = lambda v: c + R * np.array([v @ right, v @ upv])  # noqa: E731
        path = [self._geo(90 - 90 * s, 0) for s in np.linspace(0, 1, 40)] + [self._geo(0, 90 * s) for s in np.linspace(0, 1, 40)] + \
               [self._geo(90 * s, 90) for s in np.linspace(0, 1, 40)]
        pp = np.array([proj(v) for v in path])
        pk = ease((t - T["c_ball"]) / 1.4)
        fo = bo * ease((t - T["c_wraps"]) / 0.6)
        if fo > 0.01:
            g.add(Polygon(*[P2(q) for q in pp[::2]]).set_stroke(width=0).set_fill(LIME, 0.4 * fo))
        n = max(2, int(len(pp) * pk))
        g.add(poly(pp[:n], INK, 4, 0.85 * bo))
        pole = proj(self._geo(90, 0))
        v0, v1 = np.array([1.0, 0, 0]), np.array([0, 0, -1.0])
        s0, s1 = np.array([v0 @ right, v0 @ upv]), np.array([v1 @ right, v1 @ upv])
        ak = bo * ease((t - T["c_ball"] - 1.2) / 0.5)
        g.add(arrow(pole, pole + 1.0 * s0, ICE, 7, 0.45 * ak, 0.24), arrow(pole, pole + 1.0 * s1, ICE, 7, ak, 0.24))
        arc = np.array([pole + 0.6 * (np.cos(a) * s0 + np.sin(a) * s1) for a in np.linspace(0, PI / 2, 30)])
        g.add(poly(arc, ICE, 5, ak))
        g.add(label("90°", pole + 1.05 * (s0 + s1) / np.linalg.norm(s0 + s1), 30, ICE, ak))
        g.add(serif("?", (c[0] + 2.0, c[1] + 2.1), 70, INK, o * gate(t, T["c_how"], T["c_how"] + 0.3, T["c_wraps"], T["c_wraps"] + 0.4)))
        return g

    @staticmethod
    def _geo(lat, lon):
        a, b = np.radians(lat), np.radians(lon)
        return np.array([np.cos(a) * np.cos(b), np.sin(a), -np.cos(a) * np.sin(b)])

    # ---------------- paris2: floor a full turn, swing a quarter, gap 3/4 ----------------
    def dial2(self):
        t, T = self.t(), self.T
        o = gate(t, T["d_floor"] - 0.45, T["d_floor"] - 0.05, PH["check"] + 0.3, PH["check"] + 0.6)
        if o <= 0:
            return VGroup()
        c, r = np.array([-2.4, 0.45]), 2.45
        fl = TAU * ease((t - T["d_floor"]) / 1.7)
        sw = (PI / 2) * ease((t - T["d_quarter"] + 0.6) / 1.0)
        g = VGroup()
        gk = ease((t - T["d_three"]) / 0.7)
        g.add(disc_top(c, r, t, fl, -sw, o))
        g.add(wedge(c, r * 0.9, sw, sw + 1.5 * PI * gk, AMBER, 0.26 * o))
        if fl > 0.02:
            g.add(poly(arc_pts(c, r + 0.18, 0, fl, 90), LIME, 5, 0.85 * o))
        if sw > 0.02:
            g.add(poly(arc_pts(c, r + 0.36, 0, sw, 40), ICE, 5, 0.9 * o))
        g.add(label("FLOOR · 1 TURN", (1.6, 2.1), 32, LIME, o * ease((t - T["d_full"]) / 0.4), "l"))
        g.add(label("SWING · 1/4 TURN", (1.6, 1.2), 32, ICE, o * ease((t - T["d_quarter"]) / 0.4), "l"))
        g.add(label("AHEAD · 3/4 TURN", (1.6, 0.3), 32, AMBER, o * gk, "l"))
        g.add(label("≈ 32 HOURS", (1.6, -0.9), 64, AMBER, o * ease((t - T["d_32"]) / 0.4), "l"))
        g.add(self.note("ONE DAY, CARRIED ONCE ROUND", o))
        return g
