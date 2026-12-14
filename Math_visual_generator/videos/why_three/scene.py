"""Why does space have exactly three dimensions?

World: felt-green drafting space. The central device is the DIMENSION DIAL, a brass rotary knob 0-9: each test
crosses out numbers along its rim (the logic chain), so the survivor 3 is lit at the end; Tegmark's second dial
(time) joins it and they open into his chart. A three-item CHECKLIST (orbit, voice, shoelaces) is the open loop,
ticked as each one is paid off.
3D shots (three/src/shots/why_three_*.tsx) replace: 0 → promise (hook), four:They → four:Paul (orbits),
knot → knot:Too (knot), clap:three → clap:So (clap), ending:Meanwhile → end (finale). Here those stretches are bare
background except for the dial HUD at the hook/finale ends, so every cut matches.
Everything is a pure function of the clock (chunk-safe, peek-able).
"""
from __future__ import annotations

import numpy as np

from base import *

FW, FH = config.frame_width, config.frame_height


def w(sec: str, word: str, k: int = 1) -> float:
    return cue(sec, word, k)


def clip01(x: float) -> float:
    return min(max(x, 0.0), 1.0)


def sm(x: float) -> float:
    return ease(clip01(x))


def mix(a, b, t):
    return interpolate_color(ManimColor(a), ManimColor(b), clip01(t))


def V(x, y=0.0):
    return np.array([x, y, 0.0])


def txt(s, size=28, color=INK, op=1.0, font=None, at=None):
    g = glyphs(s, size, color, font or MONO).set_fill(color, opacity=op)
    if at is not None:
        g.move_to(at)
    return g


def serif(s, size=40, color=INK, op=1.0, at=None):
    return txt(s, size, color, op, MATH_FONT, at)


def arrow(p0, p1, color, width=5.0, op=1.0, tip=0.2) -> VGroup:
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    d = p1 - p0
    L = float(np.linalg.norm(d))
    if L < 1e-3 or op <= 0.01:
        return VGroup()
    u = d / L
    n = V(-u[1], u[0])
    tip = min(tip, L * 0.6)
    base = p1 - u * tip
    return VGroup(Line(p0, base, stroke_color=color, stroke_width=width, stroke_opacity=op),
                  Polygon(p1, base + n * tip * 0.55, base - n * tip * 0.55, stroke_width=0, fill_color=color, fill_opacity=op))


def disc(c, r, color, op=1.0) -> Circle:
    return Circle(radius=r, stroke_width=0, fill_color=color, fill_opacity=op).move_to(c)


def halo(c, r, color, op=0.3, k=5) -> VGroup:
    """Cheap radial glow: concentric translucent discs."""
    g = VGroup()
    for i in range(k, 0, -1):
        g.add(disc(c, r * i / k, color, op / k))
    return g


def poly(pts, color, op=1.0, width=3.0, closed=False, fill=None, fop=0.0) -> VMobject:
    m = VMobject(stroke_color=color, stroke_width=width, stroke_opacity=op)
    pts = [np.asarray(p, float) for p in pts]
    if closed:
        pts = pts + [pts[0]]
    m.set_points_as_corners(pts)
    if fill is not None:
        m.set_fill(fill, fop)
    return m


def smooth_path(pts, color, op=1.0, width=3.0) -> VMobject:
    m = VMobject(stroke_color=color, stroke_width=width, stroke_opacity=op)
    m.set_points_smoothly([np.asarray(p, float) for p in pts])
    return m


def panel(c, wdt, hgt, op=0.85, color=None) -> VGroup:
    r = RoundedRectangle(corner_radius=0.18, width=wdt, height=hgt, stroke_width=0,
                         fill_color=color or mix(BG, "#000000", 0.45), fill_opacity=op).move_to(c)
    return VGroup(shadow(r, (0.03, -0.06), 0.1, 0.35 * op), r)


BRASS_D, BRASS_L = "#7A4E12", "#FFE9B8"
EARTH = "#7FB8E6"
PAPER, PAPER_INK = "#EFE5D2", "#1B2233"
HUD_DIAL = (V(-5.85, 2.70), 1.85)  # matches the 3D shots' dial (x 170 px, y 175 px, 250 px wide)


def dial(c, size, value, struck=None, lit=0.0, label="SPACE", op=1.0, rings=None) -> VGroup:
    """The brass dimension dial (same design as the 3D HUD): digits 0-9 over 270°, a pointer, strikes, glow."""
    struck, rings = struck or {}, rings or {}
    R = size / 2
    ang = lambda d: (-135 + d * 30) * DEGREES
    pt = lambda d, rr: c + V(rr * math.sin(ang(d)), rr * math.cos(ang(d)))
    g = VGroup()
    g.add(disc(c + V(0.03 * size, -0.05 * size), R * 0.99, "#000000", 0.35 * op))
    g.add(disc(c, R * 0.98, BRASS_D, op))
    g.add(Circle(radius=R * 0.93, stroke_color=AMBER, stroke_width=size * 6, stroke_opacity=0.9 * op).move_to(c))
    g.add(Arc(radius=R * 0.93, start_angle=100 * DEGREES, angle=70 * DEGREES, stroke_color=BRASS_L,
              stroke_width=size * 3, stroke_opacity=0.55 * op).shift(c))
    g.add(disc(c, R * 0.86, mix(BG, "#000000", 0.5), op))
    g.add(disc(c + V(0, 0.08 * R), R * 0.62, mix(BG, "#24324F", 0.6), 0.5 * op))
    near = int(round(value))
    for d in range(10):
        s = struck.get(d, 0.0)
        on = lit if d == near else 0.0
        a1, a2 = pt(d, R * 0.84), pt(d, R * 0.77)
        g.add(Line(a1, a2, stroke_color=AMBER, stroke_width=size * 1.6, stroke_opacity=0.8 * op))
        tp = pt(d, R * 0.67)
        rg = rings.get(d, 0.0)
        if rg > 0.01:
            g.add(Circle(radius=size * 0.085, stroke_color=AMBER, stroke_width=size * 2.2, stroke_opacity=rg * op).move_to(tp))
        if on > 0.01:
            g.add(halo(tp, size * 0.16, AMBER, 0.5 * on * op))
        col = mix(INK, AMBER, on)
        g.add(serif(str(d), size * (10.5 + 3 * on), col, op * (1 - 0.6 * min(s, 1))).move_to(tp))
        if s > 0.01:
            k = min(s, 1)
            g.add(Line(tp + V(-0.07, -0.06) * size, tp + V(-0.07 + 0.14 * k, -0.06 + 0.12 * k) * size,
                       stroke_color=ROSE, stroke_width=size * 2.6, stroke_opacity=op))
            if s > 1.01:
                k2 = min(s - 1, 1)
                g.add(Line(tp + V(0.07, -0.06) * size, tp + V(0.07 - 0.14 * k2, -0.06 + 0.12 * k2) * size,
                           stroke_color=ROSE, stroke_width=size * 2.6, stroke_opacity=op))
    g.add(Line(c, pt(value, R * 0.5), stroke_color=AMBER, stroke_width=size * 5.5, stroke_opacity=op))
    g.add(disc(c, size * 0.07, AMBER, op), disc(c + V(-0.015, 0.015) * size, size * 0.035, BRASS_L, 0.8 * op))
    g.add(txt(label, size * 5.2, DIM, op, at=c + V(0, -R * 0.3)))
    return g


def trefoil_pts(c, s, n=160):
    t = np.linspace(0, TAU, n)
    return [c + V((np.sin(a) + 2 * np.sin(2 * a)) * s, (np.cos(a) - 2 * np.cos(2 * a)) * s) for a in t]


class WhyThree(BaseScene):
    def construct(self):
        self.init_stage()
        self.times()
        self.zr(self.world_fx, 5)
        self.zr(self.hud_fx, 40)
        self.camera_plan()
        self.run_to(END - 0.02)
        self.finish_stage()

    def zr(self, fn, z):
        m = redraw(lambda: fn().set_z_index(z))
        m.set_z_index(z)
        self.add(m)
        return m

    # ================= timing =================
    def times(self):
        self.S = {k: PH[k] for k in PH}
        ids = [p["id"] for p in NARR["phrases"]]
        self.E = {a: PH[b] for a, b in zip(ids, ids[1:])}
        self.E[ids[-1]] = END
        self.win3d = [(0.0, PH["promise"]), (w("spread", "Start"), PH["fight"]), (w("four", "They"), w("four", "Paul")), (PH["knot"], w("knot", "Too")),
                      (w("clap", "three"), w("clap", "So")), (w("ending", "Meanwhile"), END)]
        self.t_worse = w("four", "Worse")
        self.t_lingers = w("odd", "lingers")
        self.t_us = w("time", "us")
        self.hit(self.t_worse, at=V(-3.4, 0.35), color=ROSE, power=1.1, sparks=False, ring=False)
        self.hit(self.t_lingers, at=V(3.4, 0.25), color=AMBER, power=1.1, sparks=False, ring=False)
        self.hit(self.t_us, at=self.cell_c(3, 1), color=AMBER, power=1.0, sparks=False, ring=False)
        self.transition(PH["clap"] - 0.55, dur=0.9)
        self.transition(PH["time"] - 0.55, dur=0.9)
        self.transition(PH["curled"] - 0.55, dur=0.9)
        self.transition(PH["ending"] - 0.55, dur=0.9)

    def in_shot(self, t) -> bool:
        return any(a + 0.6 <= t <= b - 0.6 for a, b in self.win3d)

    def sec(self, t) -> str:
        cur = "hook"
        for p in NARR["phrases"]:
            if t >= p["start"] - p.get("lead", 0) - 0.4:
                cur = p["id"]
        return cur

    # ================= camera =================
    def camera_plan(self):
        # scale journey: out to Tegmark's whole chart, then into the "us" cell and down to a thread
        self.shot(w("time", "mapped") - 0.3, V(0.6, -0.1), 0.86, 2.0)
        self.shot(w("time", "us") - 0.4, self.cell_c(3, 1), 3.2, 1.6)
        self.wide(PH["curled"] - 0.12, 0.05)
        self.punch(w("flatyou", "falls"), 0.04)
        self.punch(w("knot", "Exactly"), 0.05)

    # ================= the dial and checklist (HUD) =================
    def dial_state(self, t):
        """(centre, size, value, struck, lit, rings) of the SPACE dial at time t; None when hidden."""
        corner, cs = HUD_DIAL
        mid, ms = V(-3.4, 0.35), 4.4
        cen, cs2 = V(0, 0.35), 4.6
        struck, rings = {}, {}
        # value (pointer)
        val = 3.0
        tf = w("four", "four") + 0.1
        val += sm((t - tf) / 0.6)
        t2 = w("flat", "two")
        val -= 2 * sm((t - t2) / 0.7)
        val += 1 * sm((t - (w("flatyou", "cramped") + 0.6)) / 0.7)
        # ending flicks: 4 (falls), 4 (slip) 2 (wake), back to 3
        te = [w("ending", "falls"), w("ending", "slip"), w("ending", "wake"), w("ending", "Nobody", 2)]
        targets = [4, 5, 2, 3]
        if t > te[0] - 0.4:
            v = 3.0
            for tt, tg in zip(te, targets):
                v += (tg - v) * sm((t - tt + 0.3) / 0.45)
            val = v
        # strikes
        s4 = [(4, w("four", "Worse")), (5, w("four", "Five")), (6, w("four", "six")), (7, w("four", "seven")),
              (8, w("four", "Worse") + 0.12), (9, w("four", "Worse") + 0.24)]
        for d, tt in s4:
            struck[d] = sm((t - tt) / 0.3)
        for d, k in ((2, 0), (1, 1), (0, 2)):
            struck[d] = sm((t - (w("flatyou", "cramped") + 0.1 * k)) / 0.3)
        for d, tt in ((2, w("odd", "even")), (4, w("odd", "even") + 0.15), (6, w("odd", "even") + 0.3), (8, w("odd", "even") + 0.45)):
            struck[d] = struck.get(d, 0) + sm((t - tt - 0.3) / 0.3) * (1 if d in (2, 4) else 0)
        for d, word in ((3, "Three"), (5, "five"), (7, "seven")):
            rings[d] = gate(t, w("odd", word) - 0.05, w("odd", word) + 0.3, w("odd", "survives") + 1.5, w("odd", "survives") + 2.2)
        lit = 0.9 if t < tf else 0.15
        lit = max(lit, gate(t, w("knot", "Exactly") - 0.2, w("knot", "Exactly") + 0.3, w("turn", "physicist"), w("turn", "physicist") + 0.5))
        lit = max(lit, gate(t, w("odd", "survives") - 0.2, w("odd", "survives") + 0.3, PH["time"] - 0.6, PH["time"]))
        lit = max(lit, sm((t - (w("ending", "Nobody", 2) + 0.2)) / 0.5))
        # where it sits
        segs = [
            (PH["promise"], PH["promise"] + 1.3, corner, cs, mid, ms),
            (PH["spread"] - 0.3, PH["spread"] + 0.9, mid, ms, corner, cs),
            (w("four", "Paul") - 0.3, w("four", "Paul") + 0.6, corner, cs, mid, ms),
            (w("flat", "two") + 0.5, w("flat", "flat") + 0.5, mid, ms, corner, cs),
            (w("knot", "Too") - 0.3, w("knot", "Too") + 0.6, corner, cs, cen, cs2),
            (w("turn", "tests") - 0.3, w("turn", "tests") + 0.5, cen, cs2, cen, 3.4),
            (w("turn", "message") - 0.2, w("turn", "message") + 0.7, cen, 3.4, corner, cs),
            (w("odd", "odd") - 0.9, w("odd", "odd") - 0.1, corner, cs, V(3.4, 0.25), 4.2),
            (PH["time"] - 0.3, PH["time"] + 0.1, V(3.4, 0.25), 4.2, V(-2.6, 0.3), 3.6),
            (w("time", "mapped") - 0.2, w("time", "mapped") + 1.6, V(-2.6, 0.3), 3.6, V(-6.15, -2.05), 1.35),
            (PH["ending"] - 0.3, PH["ending"] + 0.1, corner, cs, cen, cs2),
            (w("ending", "Meanwhile") - 1.4, w("ending", "Meanwhile") - 0.2, cen, cs2, corner, cs),
        ]
        c, s = corner, cs
        for a, b, c0, s0, c1, s1 in segs:
            if t >= a:
                k = sm((t - a) / max(1e-3, b - a))
                c, s = c0 + (c1 - c0) * k, s0 + (s1 - s0) * k
        return c, s, val, struck, lit, rings

    def dial_op(self, t):
        if t < PH["promise"] - 0.4:
            return 0.0
        if PH["curled"] - 0.3 <= t < PH["ending"] - 0.3:
            return 0.0
        return 1.0

    def time_dial(self, t, g):
        a, b = w("time", "Tegmark") - 0.2, w("time", "Time") + 0.3
        if t < a or t > PH["curled"] - 0.2:
            return
        k = sm((t - a) / (b - a))
        c0, c1 = V(3.0, 0.3), V(-6.2, 0.15)
        s0, s1 = 3.6, 1.35
        m = sm((t - (w("time", "mapped") - 0.2)) / 1.8)
        c, s = c0 + (c1 - c0) * m, s0 + (s1 - s0) * m
        g.add(dial(c + V(0, 0.4 * (1 - k)), s, 1.0, label="TIME", op=k, lit=0.6))

    def checklist(self, t, g):
        a = w("promise", "orbit") - 0.3
        if t < a or t > PH["ending"] + 0.5 and t > w("ending", "Meanwhile") - 0.5:
            return
        items = [("ORBIT", w("promise", "orbit"), w("four", "Worse") + 0.4), ("VOICE", w("promise", "voice"), w("odd", "survives") + 0.2),
                 ("SHOELACES", w("promise", "shoelaces"), w("knot", "Exactly") + 0.3)]
        to_hud = sm((t - (PH["spread"] - 0.3)) / 1.0)
        hide = 1 - sm((t - (w("ending", "Meanwhile") - 1.2)) / 0.6)
        for i, (name, t_in, t_ok) in enumerate(items):
            o = sm((t - t_in + 0.2) / 0.4) * hide
            if o < 0.01:
                continue
            big = V(4.2, 1.6 - 1.35 * i)
            small = V(5.25, 3.45 - 0.42 * i)
            c = big + (small - big) * to_hud
            s = 1.0 + (0.42 - 1.0) * to_hud
            ok = sm((t - t_ok) / 0.35)
            box = RoundedRectangle(corner_radius=0.06 * s, width=0.36 * s, height=0.36 * s, stroke_color=mix(DIM, AMBER, ok),
                                   stroke_width=3 * s, stroke_opacity=o, fill_color=AMBER, fill_opacity=0.18 * ok * o).move_to(c + V(-1.3 * s, 0))
            g.add(box)
            if ok > 0.01:
                g.add(poly([c + V(-1.42 * s, 0.0), c + V(-1.32 * s, -0.1 * s), c + V(-1.15 * s, 0.14 * s)], AMBER, o * ok, 5 * s))
            g.add(txt(name, 40 * s, mix(INK, AMBER, ok), o).next_to(box, RIGHT, buff=0.22 * s))
            # the icon (big mode only)
            if to_hud < 0.98:
                ic = c + V(2.15, 0)
                io = o * (1 - to_hud)
                if i == 0:
                    g.add(Circle(radius=0.36, stroke_color=DIM, stroke_width=2, stroke_opacity=io).move_to(ic))
                    a2 = t * 2.2
                    g.add(disc(ic, 0.08, AMBER, io), disc(ic + 0.36 * V(math.cos(a2), math.sin(a2)), 0.06, EARTH, io))
                elif i == 1:
                    xs = np.linspace(-0.45, 0.45, 60)
                    g.add(poly([ic + V(x, 0.28 * math.sin(14 * x - 6 * t) * math.exp(-(x / 0.28) ** 2)) for x in xs], ICE, io, 3))
                else:
                    g.add(smooth_path(trefoil_pts(ic, 0.12), INK, io, 4))

    def hud_fx(self):
        t = self.t()
        g = VGroup()
        op = self.dial_op(t)
        # during 3D shots the dial is drawn by the shot itself (hook/finale), so Manim hides it inside them
        if op > 0 and not self.in_shot(t):
            c, s, val, struck, lit, rings = self.dial_state(t)
            fade_in = sm((t - (PH["promise"] - 0.5)) / 0.5)
            g.add(dial(c, s, val, struck, lit, op=op * fade_in, rings=rings))
        self.time_dial(t, g)
        self.checklist(t, g)
        return self.screen(g)

    # ================= the world, section by section =================
    def world_fx(self):
        t = self.t()
        g = VGroup()
        if self.in_shot(t):
            return g
        s = self.sec(t)
        fn = getattr(self, "fx_" + s, None)
        if fn:
            fn(t, g)
        # neighbours overlap at section changes (bridges)
        ids = [p["id"] for p in NARR["phrases"]]
        i = ids.index(s)
        if i + 1 < len(ids) and t > PH[ids[i + 1]] - 1.4:
            f2 = getattr(self, "fx_" + ids[i + 1], None)
            if f2:
                f2(t, g)
        return g

    def note(self, g, s, op):
        if op > 0.01:
            g.add(txt(s, 17, DIM, op).move_to(V(FW / 2 - 0.25, FH / 2 - 0.3), aligned_edge=RIGHT))

    # ---------------- promise: three directions, three things ----------------
    def fx_promise(self, t, g):
        a, b = PH["promise"], PH["spread"]
        o = gate(t, a, a + 0.6, b - 0.8, b)
        if o <= 0:
            return
        O = V(2.3, -1.3)
        dirs = [("WIDTH", V(3.2, 0), ICE, "Width"), ("DEPTH", V(1.7, 1.15), ICE, "depth"), ("HEIGHT", V(0, 2.6), ICE, "height")]
        ax_out = 1 - sm((t - w("promise", "ordinary") + 0.2) / 0.6)
        for name, d, col, word in dirs:
            k = sm((t - w("promise", word) + 0.15) / 0.5) * ax_out * o
            if k > 0.01:
                g.add(arrow(O, O + d * k, col, 6, k, 0.24))
                g.add(txt(name, 26, INK, k).move_to(O + d * 1.08 + (V(0.55, -0.32) if name == "WIDTH" else V(0.6, 0.12) if name == "DEPTH" else V(0, 0.28))))
        if ax_out > 0.01:
            g.add(disc(O, 0.09, AMBER, o * ax_out))
        q = gate(t, w("promise", "Nobody") - 0.1, w("promise", "Nobody") + 0.4, w("promise", "ordinary") - 0.4, w("promise", "ordinary"))
        if q > 0.01:
            g.add(halo(V(4.9, 2.0), 0.9, AMBER, 0.25 * q))
            g.add(serif("?", 120, AMBER, q, at=V(4.9, 2.0)))
        # every other number breaks something: a red flicker over the dial's other digits
        fl = bump(t, w("promise", "every"), 1.4)
        if fl > 0.01:
            c, s = V(-3.4, 0.35), 4.4
            for d in range(10):
                if d != 3:
                    ang = (-135 + d * 30) * DEGREES
                    g.add(halo(c + V(s / 2 * 0.66 * math.sin(ang), s / 2 * 0.66 * math.cos(ang)), 0.32, ROSE, 0.45 * fl * o))

    # ---------------- spread: the lamp and the wall ----------------
    def fx_spread(self, t, g):
        a, b = PH["spread"], PH["fight"]
        o = gate(t, a + 0.4, a + 1.2, b - 0.9, b - 0.1)
        if o <= 0:
            return
        L = V(-5.4, 0.1)
        sun = sm((t - w("spread", "Gravity") + 0.2) / 0.8)
        four_q = gate(t, a + 0.4, a + 1.0, w("spread", "lamp") - 0.3, w("spread", "lamp") + 0.2)
        if four_q > 0.01:
            g.add(halo(V(0, 0.3), 1.6, ROSE, 0.3 * four_q))
            g.add(serif("4", 180, ROSE, four_q, at=V(-0.3, 0.3)), serif("?", 120, INK, four_q, at=V(1.0, 0.6)))
            g.add(txt("WHY FOUR IS FATAL", 24, DIM, four_q).move_to(V(0, -1.4)))
        lamp_on = sm((t - w("spread", "lamp") + 0.1) / 0.5) * o
        if lamp_on < 0.01:
            return
        fl = bump(t, w("spread", "lamp") - 0.05, 0.7)
        if fl > 0.01:
            g.add(halo(L, 2.6, AMBER, 0.5 * fl))
        col = mix(AMBER, "#FFD27A", sun)
        g.add(halo(L, 1.0 + 0.5 * sun, AMBER, 0.35 * lamp_on))
        g.add(disc(L, 0.26 + 0.12 * sun, col, lamp_on))
        if sun < 0.99:
            g.add(RoundedRectangle(corner_radius=0.04, width=0.22, height=0.22, stroke_width=0, fill_color=DIM,
                                   fill_opacity=lamp_on * (1 - sun)).move_to(L + V(0, -0.34)))
        g.add(txt("LAMP" if sun < 0.5 else "SUN", 22, DIM, lamp_on).move_to(L + V(0, -0.75)))
        # the wall: near, then twice as far
        far = sm((t - w("spread", "Move")) / 1.4)
        dist = 2.0 + 2.0 * far
        wx = L[0] + dist
        hh = 0.42 * dist / 2.0
        rays = sm((t - w("spread", "Light") + 0.1) / 0.6) * o
        if rays > 0.01:
            g.add(Line(V(wx, -1.9), V(wx, 2.1), stroke_color=INK, stroke_width=6, stroke_opacity=0.5 * rays))
            beam = Polygon(L, V(wx, L[1] + hh), V(wx, L[1] - hh), stroke_width=0, fill_color=AMBER, fill_opacity=0.16 * rays)
            g.add(beam, Line(L, V(wx, L[1] + hh), stroke_color=AMBER, stroke_width=2, stroke_opacity=0.7 * rays),
                  Line(L, V(wx, L[1] - hh), stroke_color=AMBER, stroke_width=2, stroke_opacity=0.7 * rays))
            g.add(Line(V(wx, L[1] - hh), V(wx, L[1] + hh), stroke_color=AMBER, stroke_width=9, stroke_opacity=(1 - 0.6 * far) * rays))
            # distance ruler
            g.add(DoubleArrow(L + V(0.35, -1.35), V(wx, L[1] - 1.35), buff=0, stroke_width=2.5, tip_length=0.14,
                              color=DIM).set_opacity(0.8 * rays))
            g.add(txt("2×" if far > 0.5 else "1×", 24, DIM, rays).move_to(V((L[0] + wx) / 2 + 0.2, L[1] - 1.6)))
        # face-on patches (right): 1 cell, then 2x2 cells a quarter as bright, then 2x2x2 cubes
        C1, C2 = V(1.7, 0.75), V(4.6, 0.75)
        cell = 0.9
        p1 = sm((t - w("spread", "patch") + 0.2) / 0.5) * o
        if p1 > 0.01:
            g.add(halo(C1, 0.9, AMBER, 0.25 * p1))
            g.add(Square(cell, stroke_width=0, fill_color=AMBER, fill_opacity=0.95 * p1).move_to(C1))
            g.add(txt("UP CLOSE", 20, DIM, p1).move_to(C1 + V(0, -0.95)))
        four = w("spread", "area")
        cube = sm((t - w("spread", "eight") + 0.3) / 0.9)
        for k, (i, j) in enumerate([(0, 0), (1, 0), (0, 1), (1, 1)]):
            pk = sm((t - four + 0.35 - 0.1 * k) / 0.35) * o * (1 - cube)
            if pk > 0.01:
                c = C2 + V((i - 0.5) * cell * 1.02, (0.5 - j) * cell * 1.02)
                g.add(Square(cell, stroke_color=AMBER, stroke_width=2, stroke_opacity=0.6 * pk, fill_color=AMBER,
                             fill_opacity=0.95 * 0.25 * pk + 0.15 * pk * bump(t, w("spread", "quarter"), 0.8)).move_to(c))
        lab = gate(t, four, four + 0.4, w("spread", "Gravity") + 5.0, w("spread", "Add"))
        if lab > 0.01:
            g.add(txt("TWICE AS FAR: ×4 AREA", 20, DIM, lab).move_to(C2 + V(0, -1.25)))
            q = sm((t - w("spread", "quarter")) / 0.4) * lab
            g.add(serif("¼", 64, AMBER, q, at=C2 + V(1.55, 0.95)))
        # 4 directions: a 2x2x2 block of cells (8 times the room), lime = the extra direction
        if cube > 0.01:
            iso = lambda x, y, z: C2 + V(0.2, -0.25) + V(0.62 * (x - y), 0.36 * (x + y) + 0.72 * z) * 1.0
            order = [(x, y, z) for z in (0, 1) for y in (1, 0) for x in (0, 1)]
            for n, (x, y, z) in enumerate(order):
                ck = sm((t - w("spread", "eight") + 0.2 - 0.08 * n) / 0.3) * cube * o
                if ck <= 0.01:
                    continue
                o0 = iso(x, y, z)
                top = [o0 + V(0, 0.72), o0 + V(0.62, 1.08), o0 + V(0, 1.44), o0 + V(-0.62, 1.08)]
                left = [o0, o0 + V(0, 0.72), o0 + V(-0.62, 1.08), o0 + V(-0.62, 0.36)]
                right = [o0, o0 + V(0.62, 0.36), o0 + V(0.62, 1.08), o0 + V(0, 0.72)]
                for face, sh in ((left, 0.45), (right, 0.3), (top, 0.65)):
                    g.add(Polygon(*face, stroke_color=LIME, stroke_width=1.5, stroke_opacity=0.7 * ck, fill_color=mix(BG, LIME, sh),
                                  fill_opacity=0.9 * ck))
            lab8 = sm((t - w("spread", "eight")) / 0.5) * o
            g.add(txt("4 DIRECTIONS: ×8 ROOM", 20, LIME, lab8).move_to(C2 + V(0, -1.25)))
            g.add(serif("⅛", 64, LIME, sm((t - w("spread", "eighth")) / 0.4) * o, at=C2 + V(1.65, 1.35)))
        # rule card
        rc = gate(t, w("spread", "pull") + 0.3, w("spread", "pull") + 0.8, b - 1.0, b - 0.4)
        if rc > 0.01:
            pc = V(-1.6, -2.35)
            g.add(panel(pc, 6.0, 0.62, 0.85 * rc))
            s3 = "twice as far:  3 directions → ¼ pull"
            s4 = "twice as far:  3 → ¼ pull,  4 → ⅛ pull"
            g.add(serif(s4 if t > w("spread", "eighth") else s3, 28, INK, rc, at=pc))

    # ---------------- fight: pull vs fling ----------------
    def r_fight(self, t):
        """Earth's distance (1 = its orbit) in the fight section."""
        r = 1.0
        r -= 0.2 * gate(t, w("fight", "Drift", 1), w("fight", "closer") + 0.4, w("fight", "Pushed"), w("fight", "Pushed") + 1.0)
        r += 0.25 * gate(t, w("fight", "Drift", 2), w("fight", "farther") + 0.4, w("fight", "Reeled"), w("fight", "Reeled") + 1.0)
        yr = w("fight", "year")
        if t > yr:
            ph = (t - w("fight", "January") + 0.3) * TAU / 4.2
            r += 0.10 * math.cos(ph) * -1 * sm((t - yr) / 0.8)
        return r

    def fx_fight(self, t, g):
        a, b = PH["fight"], PH["four"]
        o = gate(t, a + 0.1, a + 0.9, 1e9, 1e9 + 1)
        if o <= 0 or t >= PH["four"]:
            return
        self.orbit_world(t, g, o, law=3)

    def fx_four(self, t, g):
        a = PH["four"]
        if t < PH["four"]:
            return
        if t < w("four", "They") + 0.2:
            self.orbit_world(t, g, 1.0, law=3 if t < w("four", "fades") - 0.3 else 4)
            return
        # after the 3D shot: Ehrenfest, the atom, the strikes
        pa = w("four", "Paul") - 0.5
        o = gate(t, pa, pa + 0.8, PH["flat"] - 0.6, PH["flat"])
        if o <= 0:
            return
        cc = V(3.9, 1.35)
        ok = sm((t - pa) / 0.6) * o
        g.add(panel(cc, 5.0, 1.55, 0.85 * ok))
        g.add(serif("PAUL EHRENFEST · 1917", 32, AMBER, ok, at=cc + V(0, 0.38)))
        g.add(serif("orbits hold only if the pull", 26, INK, ok, at=cc + V(0, -0.12)))
        g.add(serif("fades slower than the fling", 26, INK, ok, at=cc + V(0, -0.5)))
        # the atom: an electron spiralling into its nucleus
        at_t = w("four", "Atoms")
        ao = gate(t, at_t - 0.2, at_t + 0.3, PH["flat"] - 0.8, PH["flat"] - 0.2)
        if ao > 0.01:
            A = V(3.9, -1.35)
            g.add(halo(A, 0.5, ROSE, 0.3 * ao), disc(A, 0.14, ROSE, ao))
            g.add(Circle(radius=1.0, stroke_color=DIM, stroke_width=1.5, stroke_opacity=0.5 * ao).move_to(A))
            k = clip01((t - at_t - 0.6) / 3.2)
            th = np.linspace(0, 1, 90)
            rr = 1.0 * (1 - k * th) ** 1.0
            pts = [A + V(r * math.cos(6 * k * TAU * x + 1.0), r * math.sin(6 * k * TAU * x + 1.0)) for x, r in zip(th, rr)]
            if k > 0.01:
                g.add(poly(pts, ICE, 0.8 * ao, 2.5))
            e = pts[-1] if k > 0.01 else A + V(math.cos(1.0), math.sin(1.0))
            g.add(disc(e, 0.07, ICE, ao * (1 - sm((k - 0.95) / 0.05))))
            g.add(txt("ATOM, 4 DIRECTIONS", 20, DIM, ao).move_to(A + V(0, -1.3)))

    def orbit_world(self, t, g, o, law):
        """The fight world: Sun, Earth, pull/fling arrows, and the strength-vs-distance graph."""
        S = V(-5.3, -0.1)
        R0 = 3.7
        r = self.r_fight(t) if t < PH["four"] else 1.0
        th = 0.10 * math.sin(0.45 * (t - PH["fight"]))
        E_ = S + R0 * r * V(math.cos(th), math.sin(th))
        g.add(halo(S, 1.3, AMBER, 0.4 * o), disc(S, 0.42, "#FFE7A8", o))
        g.add(Arc(radius=R0, start_angle=-28 * DEGREES, angle=56 * DEGREES, stroke_color=DIM, stroke_width=2,
                  stroke_opacity=0.35 * o).shift(S))
        g.add(halo(E_, 0.35, EARTH, 0.35 * o), disc(E_, 0.16, EARTH, o))
        qq = gate(t, w("fight", "Why") - 0.2, w("fight", "Why") + 0.3, w("fight", "slip") - 0.6, w("fight", "slip")) * o
        if qq > 0.01 and t < PH["four"]:
            g.add(serif("why doesn't the Earth just fall in?", 44, INK, qq, at=V(2.4, 2.35)))
        pull = 1.25 / r ** 2 if law == 3 else 1.25 / r ** 3
        fling = 1.25 / r ** 3
        pa = sm((t - w("fight", "Gravity") + 0.1) / 0.5) * o
        fa = sm((t - w("fight", "flings") + 0.1) / 0.5) * o
        if pa > 0.01:
            g.add(arrow(E_ + V(-0.2, 0.0), E_ + V(-0.2 - pull, 0), ROSE, 7, pa, 0.26))
            g.add(txt("PULL", 22, ROSE, pa).move_to(E_ + V(-0.2 - pull / 2, 0.36)))
        if fa > 0.01:
            g.add(arrow(E_ + V(0.2, 0.0), E_ + V(0.2 + fling, 0), ICE, 7, fa, 0.26))
            g.add(txt("FLING", 22, ICE, fa).move_to(E_ + V(0.2 + fling / 2, 0.36)))
        # net push, shown while drifting
        net = fling - pull
        if pa > 0.5 and fa > 0.5 and abs(net) > 0.06 and t < PH["four"]:
            col = ICE if net > 0 else ROSE
            g.add(arrow(E_ + V(0, -0.55), E_ + V(0.9 * net, -0.55), col, 5, 0.9 * o, 0.18))
            g.add(txt("NET: OUT" if net > 0 else "NET: IN", 18, col, o).move_to(E_ + V(0, -0.9)))
        # the stone on a string
        st = gate(t, w("fight", "stone") - 0.2, w("fight", "stone") + 0.3, w("fight", "slip") - 0.5, w("fight", "slip"))
        if st > 0.01:
            H = V(-1.6, 2.1)
            ang = (t - w("fight", "stone")) * 5.5
            Pst = H + 0.75 * V(math.cos(ang), 0.45 * math.sin(ang))
            g.add(disc(H, 0.06, INK, st), Line(H, Pst, stroke_color=INK, stroke_width=2, stroke_opacity=st), disc(Pst, 0.11, DIM, st))
        # graph
        go = sm((t - w("fight", "slip") + 0.3) / 0.7) * o
        if go > 0.01:
            G0, GW, GH = V(1.5, -1.9), 4.8, 3.6
            g.add(panel(G0 + V(GW / 2, GH / 2 - 0.05), GW + 0.6, GH + 0.7, 0.75 * go))
            g.add(Line(G0, G0 + V(GW, 0), stroke_color=DIM, stroke_width=2, stroke_opacity=go),
                  Line(G0, G0 + V(0, GH), stroke_color=DIM, stroke_width=2, stroke_opacity=go))
            g.add(txt("DISTANCE FROM THE SUN", 16, DIM, go).move_to(G0 + V(GW / 2, -0.25)))
            g.add(txt("STRENGTH", 16, DIM, go).move_to(G0 + V(0.55, GH + 0.18)))
            xr = lambda rr: G0[0] + GW * (rr - 0.55) / 1.0
            yv = lambda v: G0[1] + GH * v / 3.3
            rs = np.linspace(0.74, 1.55, 80)
            morph = sm((t - w("four", "fades") + 0.3) / 1.0) if t >= PH["four"] else 0.0
            pull_c = [V(xr(x), yv(1.25 / x ** (2 + morph))) for x in rs]
            fling_c = [V(xr(x), yv(1.25 / x ** 3)) for x in rs]
            # in 4 directions the pull is drawn just above the fling (same shape: they never cross)
            if morph > 0:
                pull_c = [V(p[0], p[1] + 0.12 * morph) for p in pull_c]
            g.add(poly(fling_c, ICE, go, 4), poly(pull_c, ROSE, go, 4))
            g.add(txt("FLING", 18, ICE, go).move_to(fling_c[6] + V(-0.55, -0.1)))
            g.add(txt("PULL ~ 1/r²" if morph < 0.5 else "PULL ~ 1/r³", 18, ROSE, go).move_to(pull_c[-1] + V(-0.75, 0.32)))
            # the Earth's marker
            g.add(DashedLine(V(xr(r), G0[1]), V(xr(r), G0[1] + GH), dash_length=0.08, stroke_color=EARTH,
                             stroke_width=2, stroke_opacity=0.7 * go))
            g.add(disc(V(xr(r), G0[1] + 0.02), 0.09, EARTH, go))
            if morph > 0.5:
                g.add(txt("SAME SHAPE: THEY NEVER CROSS", 18, INK, go * morph).move_to(G0 + V(GW / 2, GH - 0.35)))
            elif t < PH["four"]:
                g.add(txt("THEY CROSS HERE", 16, INK, go * 0.8).move_to(V(xr(1.0) + 0.95, yv(1.25) + 0.25)))
        # the yearly wobble readout
        yo = gate(t, w("fight", "year") - 0.2, w("fight", "year") + 0.4, w("fight", "Always") + 1.2, PH["four"] - 0.1)
        if yo > 0.01:
            km = 149.6 + (r - 1.0) / 0.10 * 2.5
            pc = E_ + V(0.2, -1.6)
            g.add(txt(f"{km:5.1f} MILLION KM", 22, INK, yo).move_to(pc))
            mon = "JANUARY" if r < 0.97 else ("JULY" if r > 1.03 else "")
            if mon:
                g.add(txt(mon, 22, EARTH, yo).move_to(pc + V(0, -0.38)))
            self.note(g, "WOBBLE EXAGGERATED", yo)

    # ---------------- flat world ----------------
    def paper(self, g, o):
        P0 = V(0.6, -0.1)
        sh = Polygon(V(-4.2, -2.55), V(5.6, -2.45), V(5.45, 2.4), V(-4.35, 2.3), stroke_width=0).shift(P0 * 0)
        g.add(shadow(sh, (0.06, -0.1), 0.15, 0.5 * o))
        g.add(sh.set_fill(PAPER, 0.96 * o))
        return P0

    def fx_flat(self, t, g):
        a, b = PH["flat"], PH["flatyou"]
        po = sm((t - w("flat", "flat") + 0.2) / 0.8)
        if po <= 0.01:
            return
        self.paper(g, po)
        q = gate(t, w("flat", "Guess") - 0.1, w("flat", "Guess") + 0.4, w("flat", "Not") - 0.2, w("flat", "Not") + 0.2)
        if q > 0.01:
            g.add(serif("?", 110 + 60 * bump(t, w("flat", "Guess") - 0.05, 0.5), PAPER_INK, q * po, at=V(0.6, 0.0)))
        oo = gate(t, w("flat", "Not") - 0.1, w("flat", "Not") + 0.5, b - 0.6, b)
        if oo > 0.01:
            S = V(-1.6, 0.0)
            g.add(disc(S, 0.25, "#C9971E", oo))
            for rr, lab, x in ((1.0, "1×", 0), (2.0, "2×", 1)):
                k = sm((t - w("flat", "half") + 1.4 - 0.7 * x) / 0.5) * oo
                if k > 0.01:
                    g.add(Circle(radius=rr, stroke_color=PAPER_INK, stroke_width=2.5, stroke_opacity=0.6 * k).move_to(S))
                    g.add(txt(lab, 20, PAPER_INK, k).move_to(S + V(rr * 0.75, rr * 0.75)))
            hk = sm((t - w("flat", "half")) / 0.4) * oo
            g.add(txt("FLAT: TWICE AS FAR = ½ THE PULL", 22, PAPER_INK, hk).move_to(V(-1.0, -2.0)))
            # the little orbit still wobbles and stays
            ok = sm((t - w("flat", "slips") + 0.3) / 0.5) * oo
            if ok > 0.01:
                C = V(3.4, 0.2)
                g.add(disc(C, 0.16, "#C9971E", ok))
                ang = (t - w("flat", "slips")) * 2.6
                rr = 1.2 * (1 + 0.12 * math.sin(1.4 * ang))
                g.add(Ellipse(width=2.4, height=2.4, stroke_color=PAPER_INK, stroke_width=1.5, stroke_opacity=0.35 * ok).move_to(C))
                g.add(disc(C + rr * V(math.cos(ang), math.sin(ang)), 0.1, "#2F6FA8", ok))
                g.add(txt("STILL STABLE", 20, PAPER_INK, ok).move_to(C + V(0, -1.65)))

    def fx_flatyou(self, t, g):
        a, b = PH["flatyou"], PH["knot"]
        po = 1 - sm((t - (b - 0.9)) / 0.7)
        if po <= 0.01:
            return
        self.paper(g, po)
        # the flat animal: a body outline drawn on "Draw"; mouth notch, gut, tail; then it falls in half
        C = V(-0.9, 0.35)
        dr = sm((t - w("flatyou", "problem") - 0.2) / 2.0)
        split = sm((t - w("flatyou", "falls") - 0.1) / 0.9)
        th = np.linspace(0.18, TAU - 0.18, 120)
        body = [C + V(2.0 * math.cos(a_) * (1 + 0.12 * math.cos(2 * a_)), 1.0 * math.sin(a_)) for a_ in th]
        tail_t = sm((t - w("flatyou", "tail") + 0.1) / 0.4)
        gut = sm((t - w("flatyou", "gut", 1) + 0.1) / 0.5)
        runs = sm((t - w("flatyou", "runs")) / 0.9)
        ink = PAPER_INK
        ao = po * (1 - sm((t - w("flatyou", "pipe") + 0.3) / 0.6))
        if dr > 0.01 and ao > 0.01:
            n = max(2, int(len(body) * dr))
            up, down = [p for p in body[:n] if p[1] >= C[1]], [p for p in body[:n] if p[1] < C[1]]
            off = 0.55 * split
            rot = 6 * DEGREES * split
            def place(pts, sgn):
                return [C + rotate_vector(p - C, sgn * rot) + V(0.25 * split * sgn, sgn * off) for p in pts]
            if len(up) > 1:
                g.add(poly(place(up, 1), ink, ao, 5))
            if len(down) > 1:
                g.add(poly(place(down, -1), ink, ao, 5))
            m_ = sm((t - w("flatyou", "mouth") + 0.1) / 0.4)
            if m_ > 0.01:
                mo = C + V(2.25, 0)
                g.add(poly(place([mo + V(0, 0.18), mo + V(-0.25, 0)], 1), ink, ao * m_, 5),
                      poly(place([mo + V(-0.25, 0), mo + V(0, -0.18)], -1), ink, ao * m_, 5))
                g.add(disc(place([C + V(1.45, 0.4)], 1)[0], 0.08, ink, ao * m_))
            if tail_t > 0.01:
                tb = C + V(-2.2, 0)
                g.add(poly(place([tb, tb + V(-0.8, 0.6 * tail_t)], 1), ink, ao, 5),
                      poly(place([tb, tb + V(-0.8, -0.6 * tail_t)], -1), ink, ao, 5))
            if gut > 0.01:
                x0 = C[0] + 1.8 - (1.8 + 0.6 * (1 - gut)) * 0
                x_end = C[0] + 1.8 - (1.8 * gut + 2.2 * runs)
                g.add(Line(V(C[0] + 1.95, C[1]), V(max(x_end, C[0] - 2.6), C[1]), stroke_color="#B5453F", stroke_width=7,
                           stroke_opacity=ao * (1 - split)))
            for lab, word, pos in (("MOUTH", "mouth", C + V(2.6, 0.55)), ("GUT", "gut", C + V(0.3, -0.45)), ("TAIL", "tail", C + V(-3.0, 0.9))):
                lo = gate(t, w("flatyou", word), w("flatyou", word) + 0.3, w("flatyou", "falls") - 0.3, w("flatyou", "falls")) * ao
                if lo > 0.01:
                    g.add(txt(lab, 20, ink, lo).move_to(pos))
            if split > 0.3:
                g.add(txt("IN HALF", 24, "#B5453F", ao * sm((split - 0.3) / 0.3)).move_to(C + V(0, -1.9)))
        # two roads that can't cross
        ro = sm((t - w("flatyou", "pipe") + 0.1) / 0.5) * po
        if ro > 0.01:
            k = sm((t - w("flatyou", "road")) / 1.4)
            g.add(Line(V(-3.6, 0.2), V(5.0, 0.2), stroke_color=ink, stroke_width=16, stroke_opacity=ro))
            g.add(Line(V(1.2, 2.1), V(1.2, 2.1 - (1.65) * k), stroke_color="#2F6FA8", stroke_width=16, stroke_opacity=ro))
            bl = sm((t - w("flatyou", "cross")) / 0.3) * ro
            if bl > 0.01:
                g.add(halo(V(1.2, 0.45), 0.55, "#B5453F", 0.55 * bl))
                g.add(txt("BLOCKED", 22, "#B5453F", bl).move_to(V(2.35, 0.85)))
                g.add(Line(V(1.2, -0.05), V(1.2, -2.0), stroke_color="#2F6FA8", stroke_width=10, stroke_opacity=0.25 * bl))
                g.add(txt("NO WAY UNDER, NO WAY OVER", 20, ink, bl).move_to(V(0.7, -1.4)))

    # ---------------- after the knot shot ----------------
    def fx_knot(self, t, g):
        a = w("knot", "Too") - 0.4
        o = gate(t, a, a + 0.6, PH["turn"] + 0.6, PH["turn"] + 1.2)
        if o <= 0:
            return
        for d, word, xoff in ((2, "Too", -1), (4, "roomy", 1)):
            k = gate(t, w("knot", word) - 0.1, w("knot", word) + 0.3, w("knot", "Exactly") - 0.2, w("knot", "Exactly") + 0.3)
            if k > 0.01:
                c = V(4.0 * xoff, 0.6)
                g.add(panel(c, 2.6, 1.2, 0.8 * k))
                g.add(txt("2: TOO CRAMPED" if d == 2 else "4: TOO ROOMY", 22, ROSE, k).move_to(c))
        ex = sm((t - w("knot", "Exactly") + 0.1) / 0.5) * o
        if ex > 0.01:
            g.add(smooth_path(trefoil_pts(V(3.9, 0.6), 0.36), AMBER, ex, 6))
            g.add(txt("A KNOT HOLDS", 22, AMBER, ex).move_to(V(3.9, -0.9)))
            g.add(txt("ONLY IN 3", 22, AMBER, ex).move_to(V(3.9, -1.25)))

    # ---------------- turn ----------------
    def fx_turn(self, t, g):
        a, b = PH["turn"], PH["clap"]
        o = gate(t, a + 0.3, a + 0.9, b - 0.9, b - 0.3)
        if o <= 0:
            return
        for i, (name, word) in enumerate((("TEST 1: ORBITS", "tests"), ("TEST 2: KNOTS", "tests"))):
            k = sm((t - w("turn", word) - 0.25 * i) / 0.5) * o
            obj = sm((t - w("turn", "geometry") + 0.1 + (0 if i else -1.4)) / 0.4)
            c = V(-4.3 if i == 0 else 4.3, 0.4)
            if k > 0.01:
                g.add(panel(c, 3.6, 1.5, 0.85 * k))
                g.add(txt(name, 24, INK, k).move_to(c + V(0, 0.3)))
                g.add(txt("SURVIVOR: 3", 24, AMBER, k).move_to(c + V(0, -0.2)))
                if obj > 0.01:
                    g.add(txt("assumes our gravity" if i == 0 else "just geometry", 22, ROSE, k * obj, MATH_FONT).move_to(c + V(0, -0.6)))
        st = gate(t, w("turn", "Case") - 0.05, w("turn", "Case") + 0.25, w("turn", "physicist") + 0.4, w("turn", "physicist") + 0.9)
        if st > 0.01:
            s_ = txt("CASE CLOSED?", 44, AMBER, st).rotate(8 * DEGREES).move_to(V(0, -1.95))
            box = SurroundingRectangle(s_, buff=0.18, stroke_color=AMBER, stroke_width=5, stroke_opacity=st, corner_radius=0.06)
            g.add(box, s_)
        ms = sm((t - w("turn", "message") + 0.2) / 0.6) * o
        if ms > 0.01:
            xs = np.linspace(-1.5, 1.5, 140)
            g.add(poly([V(x, -1.95 + 0.45 * math.sin(9 * x - 7 * t) * math.exp(-(x / 0.9) ** 2)) for x in xs], ICE, ms, 4))
            g.add(txt("A MESSAGE", 22, ICE, ms).move_to(V(0, -2.65 + 0.0)))

    # ---------------- clap (before and after the 3D shot) ----------------
    def scope(self, g, c, wdt, hgt, ys, title, o, color=ICE, shade=None):
        g.add(panel(c, wdt, hgt, 0.85 * o))
        x0, y0 = c[0] - wdt / 2 + 0.3, c[1] - hgt * 0.36
        g.add(Line(V(x0, y0), V(x0 + wdt - 0.6, y0), stroke_color=DIM, stroke_width=1.5, stroke_opacity=0.5 * o))
        if len(ys) > 1:
            pts = [V(x0 + (wdt - 0.6) * i / (len(ys) - 1), y0 + (hgt * 0.5) * v) for i, v in enumerate(ys)]
            if shade is not None:
                i0 = shade
                if i0 < len(pts) - 1:
                    area = Polygon(*([V(pts[i0][0], y0)] + pts[i0:] + [V(pts[-1][0], y0)]), stroke_width=0, fill_color=ROSE, fill_opacity=0.25 * o)
                    g.add(area)
            g.add(poly(pts, color, o, 3.5))
        g.add(txt(title, 17, DIM, o).move_to(V(c[0] + wdt / 2 - 0.25, c[1] + hgt / 2 - 0.22), aligned_edge=RIGHT))

    def fx_clap(self, t, g):
        a, b = PH["clap"], PH["line"]
        t3 = w("clap", "three")
        if t < t3 + 0.3:
            o = gate(t, a, a + 0.5, t3 - 0.4, t3 + 0.2)
            if o <= 0:
                return
            tc = w("clap", "Clap") + 0.15
            gap = 1.1 * (1 - sm((t - tc + 0.35) / 0.35)) + 0.0
            for sgn in (-1, 1):
                c = V(-2.2 + sgn * (0.42 + gap), 0.4)
                hand = RoundedRectangle(corner_radius=0.35, width=0.7, height=2.0, stroke_width=0, fill_color=mix(INK, BG, 0.25),
                                        fill_opacity=o).move_to(c).rotate(-sgn * 8 * DEGREES)
                g.add(grounded(hand, (0.04, -0.08), 0.1, 0.4 * o))
            fl = math.exp(-max(0.0, t - tc) / 0.25) * (t > tc)
            if fl > 0.01:
                g.add(halo(V(-2.2, 0.6), 1.6 * fl + 0.2, AMBER, 0.6 * fl * o))
            # the scope: one spike, then flat
            span = 3.0
            n = 160
            ys = []
            for i in range(n + 1):
                s = tc - 0.4 + span * i / n
                if s > t:
                    break
                ys.append(math.exp(-((s - tc - 0.05) / 0.035) ** 2))
            self.scope(g, V(3.6, 0.6), 4.6, 2.2, ys, "WHAT YOU HEAR", o)
            q = gate(t, w("clap", "Guess") - 0.1, w("clap", "Guess") + 0.4, t3 - 0.6, t3)
            if q > 0.01:
                g.add(serif("?", 110, AMBER, q, at=V(-2.2, 0.5)))
            return
        # after the 3D shot: every signal drags a wake (the 2D field at a fixed distance, computed exactly)
        so = w("clap", "So")
        o = gate(t, so - 0.5, so + 0.2, b - 0.8, b - 0.1)
        if o <= 0:
            return
        rows = (("A CLICK", "click", [0.0]), ("A FLASH", "flash", [0.0]), ("A WORD", "word", [0.0, 0.28, 0.5, 0.86]))
        for i, (name, word, pulses) in enumerate(rows):
            k = sm((t - w("clap", word) + 0.2) / 0.5) * o
            if k <= 0.01:
                continue
            y = 1.15 - 1.4 * i
            self.scope(g, V(-3.4, y), 5.0, 1.25, self.sig3(pulses), f"{name}: 3 DIRECTIONS", k)
            self.scope(g, V(2.8, y), 5.0, 1.25, self.sig2(pulses), f"{name}: FLAT", k, shade=None)
        wk = sm((t - w("clap", "wake")) / 0.5) * o
        if wk > 0.01:
            g.add(txt("THE WAKE NEVER QUITE ENDS", 22, ROSE, wk).move_to(V(2.8, -2.45)))

    @staticmethod
    def _grid():
        return np.linspace(0, 2.6, 170)

    def sig3(self, pulses):
        x = self._grid()
        y = sum(np.exp(-((x - 0.25 - p) / 0.04) ** 2) for p in pulses)
        return list(np.clip(y, 0, 1.1))

    def sig2(self, pulses):
        if not hasattr(self, "_sig2"):
            self._sig2 = {}
        key = tuple(pulses)
        if key not in self._sig2:
            x = self._grid()
            dt = x[1] - x[0]
            r = 0.05
            out = np.zeros_like(x)
            ss = np.linspace(r + 1e-4, 3.0, 4000)
            ker = 1 / np.sqrt(ss ** 2 - r ** 2)
            for p in pulses:
                for j, xx in enumerate(x):
                    tau = xx - 0.25 - p + r
                    out[j] += np.sum(np.exp(-((tau - ss) / 0.04) ** 2) * ker) * (ss[1] - ss[0])
            out /= max(out.max(), 1e-9)
            self._sig2[key] = list(np.clip(out * 1.0, 0, 1.1))
        return self._sig2[key]

    # ---------------- line: stacked flat worlds = a line of claps ----------------
    def fx_line(self, t, g):
        a, b = PH["line"], PH["odd"]
        o = gate(t, a, a + 0.6, b - 0.8, b - 0.1)
        if o <= 0:
            return
        q = gate(t, a, a + 0.4, w("line", "Stack") - 0.2, w("line", "Stack") + 0.4) * o
        if q > 0.01:
            g.add(serif("why does a flat world ring on?", 50, INK, q, at=V(0, 1.6)))
            g.add(poly([V(x, -0.3 + 0.25 * math.exp(-0.25 * max(x + 3, 0)) * math.sin(5 * x - 6 * t) * (x > -3)) for x in np.linspace(-5, 5, 160)], ICE, q, 4))
        X0, XL = -3.4, 1.7
        dy = 0.48
        n_side = 10
        stk = w("line", "Stack")
        for j in range(-n_side, n_side + 1):
            y = 0.2 + j * dy
            k = sm((t - stk - 0.08 * abs(j)) / 0.4) * o
            if k <= 0.01 or abs(y) > 4.6:
                continue
            fade = 1 - min(abs(j) / (n_side + 1), 1) * 0.6
            g.add(Line(V(-7.4, y), V(2.7, y), stroke_color=ICE if j == 0 else mix(DIM, ICE, 0.3), stroke_width=4 if j == 0 else 2.4,
                       stroke_opacity=(0.95 if j == 0 else 0.6) * k * fade))
            if j == 3 and k > 0.5:
                g.add(txt("A STACK OF FLAT WORLDS", 18, DIM, k).move_to(V(0.2, y + 0.22)))
        tc = w("line", "moment")
        clap_on = sm((t - tc + 0.1) / 0.3) * o
        line_k = sm((t - w("line", "line")) / 0.6) * o
        v = 1.25
        if clap_on > 0.01:
            fl = math.exp(-max(0.0, t - tc) / 0.3)
            for j in range(-n_side, n_side + 1):
                y = 0.2 + j * dy
                if abs(y) > 4.6:
                    continue
                g.add(disc(V(X0, y), 0.08, AMBER, clap_on))
                if fl > 0.02:
                    g.add(halo(V(X0, y), 0.4, AMBER, 0.5 * fl * clap_on))
        if line_k > 0.01:
            g.add(Line(V(X0, -4.4), V(X0, 4.4), stroke_color=AMBER, stroke_width=6, stroke_opacity=0.7 * line_k))
            g.add(txt("ONE LINE OF CLAPS", 20, AMBER, line_k).move_to(V(X0, 3.45) + V(1.6, 0)))
        lis = sm((t - w("line", "listen") + 0.2) / 0.5) * o
        YOU = V(XL, 0.2)
        if lis > 0.01:
            g.add(halo(YOU, 0.4, AMBER, 0.4 * lis), disc(YOU, 0.12, AMBER, lis))
            g.add(txt("YOU", 20, AMBER, lis).move_to(YOU + V(0, 0.42)))
        # shells, released on "nearest"
        t0 = w("line", "nearest") - (XL - X0) / v + 0.15
        d0 = XL - X0
        if t > t0 and lis > 0.01:
            R = v * (t - t0)
            for j in range(-n_side * 2, n_side * 2 + 1):
                y = 0.2 + j * dy
                dist = math.hypot(d0, y - 0.2)
                if R > dist + 1.4 or R < 0.05:
                    continue
                op = 0.6 * lis * clip01((dist + 1.4 - R) / 1.0) * (1.0 if j == 0 else 0.45) / (1 + 0.1 * abs(j))
                if abs(y) < 4.6 or R > abs(y) - 4.6:
                    g.add(Circle(radius=R, stroke_color=ICE, stroke_width=2.2, stroke_opacity=op).move_to(V(X0, y)))
            # the scope: one tick per arrival, the envelope ~ 1/sqrt(t^2 - r^2)
            c = V(5.0, 0.9)
            g.add(panel(c, 3.9, 2.6, 0.88 * lis))
            x0, y0 = c[0] - 1.7, c[1] - 0.85
            g.add(Line(V(x0, y0), V(x0 + 3.4, y0), stroke_color=DIM, stroke_width=1.5, stroke_opacity=0.6 * lis))
            g.add(txt("ARRIVALS AT YOU", 17, DIM, lis).move_to(V(c[0] - 1.75, c[1] + 1.05), aligned_edge=LEFT))
            scale_t = 3.4 / 9.0
            ticks = []
            for j in range(-60, 61):
                dist = math.hypot(d0, j * dy)
                ta = dist / v
                if ta > R / v:
                    continue
                xx = x0 + (ta - d0 / v) * scale_t * v * 1.0
                if xx > x0 + 3.4:
                    continue
                hgt = 1.6 * d0 / dist
                ticks.append((xx, hgt))
            for xx, hgt in ticks:
                g.add(Line(V(xx, y0), V(xx, y0 + hgt), stroke_color=ICE, stroke_width=3, stroke_opacity=0.85 * lis))
            env = sm((t - w("line", "lingering") + 0.3) / 0.6) * lis
            if env > 0.01:
                pts = []
                for i in range(1, 120):
                    tt = d0 / v + 9.0 * i / 120
                    pts.append(V(x0 + (tt - d0 / v) * scale_t * v, y0 + min(1.9, 0.62 / math.sqrt(max(tt * tt - (d0 / v) ** 2, 1e-4)))))
                g.add(poly(pts, ROSE, env, 3))
                g.add(txt("NEVER QUITE STOPS", 18, ROSE, env).move_to(V(c[0] + 0.6, c[1] + 0.35)))
        rc = gate(t, w("line", "lingering") + 0.2, w("line", "lingering") + 0.7, b - 1.0, b - 0.4)
        if rc > 0.01:
            pc = V(-2.8, -2.45)
            g.add(panel(pc, 6.4, 0.6, 0.88 * rc))
            g.add(serif("a flat world  =  a line of claps in ours", 28, INK, rc, at=pc))

    # ---------------- odd: Huygens, Hadamard ----------------
    def fx_odd(self, t, g):
        a, b = PH["odd"], PH["time"]
        o = gate(t, a + 0.1, a + 0.7, b - 0.8, b - 0.2)
        if o <= 0:
            return
        S = V(-8.2, -0.3)
        hk = sm((t - w("odd", "Huygens") + 0.2) / 0.6) * o
        if hk > 0.01:
            R = 4.6 + 0.6 * ((t - a) % 2.4) / 2.4
            spread = 31 * DEGREES
            front = Arc(radius=R, start_angle=-spread, angle=2 * spread, stroke_color=ICE, stroke_width=5, stroke_opacity=hk).shift(S)
            g.add(front)
            cancel = sm((t - w("odd", "cancel")) / 1.0)
            r_w = 0.6 * ((t - a) % 2.4) / 2.4 + 0.15
            for i in range(9):
                ang = -spread + 2 * spread * i / 8
                p = S + R * V(math.cos(ang), math.sin(ang))
                g.add(disc(p, 0.05, ICE, hk))
                g.add(Arc(radius=r_w, start_angle=ang - PI / 2, angle=PI, stroke_color=ICE, stroke_width=2, stroke_opacity=0.6 * hk).shift(p))
                g.add(Arc(radius=r_w, start_angle=ang + PI / 2, angle=PI, stroke_color=ICE, stroke_width=2,
                          stroke_opacity=0.6 * hk * (1 - cancel)).shift(p))
            g.add(txt("WAVELETS", 20, DIM, hk).move_to(V(-1.6, 0.7)))
            if cancel > 0.01:
                g.add(txt("BEHIND THE FRONT: THEY CANCEL", 18, ICE, cancel * hk).move_to(V(-1.2, -0.9)))
        for label, word, y in (("CHRISTIAAN HUYGENS · 1690", "Huygens", 2.75), ("JACQUES HADAMARD · 1920s", "Hadamard", 2.2)):
            k = sm((t - w("odd", word) + 0.1) / 0.5) * o
            if k > 0.01:
                g.add(serif(label, 30, AMBER if word == "Hadamard" else INK, k).move_to(V(-0.4, y)))
        rc = gate(t, w("odd", "odd") - 0.1, w("odd", "odd") + 0.4, b - 1.0, b - 0.4)
        if rc > 0.01:
            pc = V(-3.0, -2.3)
            g.add(panel(pc, 6.2, 0.62, 0.88 * rc))
            g.add(serif("sound stays sharp only in 3, 5, 7 …", 28, INK, rc, at=pc))

    # ---------------- time: Tegmark's chart ----------------
    @staticmethod
    def cell_c(n, m):
        return V(-4.3 + 1.32 * n, -1.85 + 1.05 * m)

    def fx_time(self, t, g):
        a, b = PH["time"], PH["curled"]
        o = gate(t, a + 0.2, a + 0.8, 1e9, 1e9 + 1) * (1 - sm((t - b + 0.3) / 0.5))
        if o <= 0:
            return
        ck = sm((t - w("time", "Tegmark") + 0.1) / 0.5) * o * (1 - sm((t - w("time", "mapped") - 0.2) / 0.6))
        if ck > 0.01:
            g.add(serif("MAX TEGMARK · 1997", 34, AMBER, ck).move_to(V(0.3, 2.7)))
        go = sm((t - w("time", "mapped") - 0.4) / 1.0) * o
        if go <= 0.01:
            return
        regions = [
            (lambda n, m: m == 0, "next", DIM, "NO 'NEXT'"),
            (lambda n, m: m >= 2, "two", ROSE, "UNPREDICTABLE"),
            (lambda n, m: m == 1 and n < 3, "Fewer", ICE, "TOO SIMPLE"),
            (lambda n, m: m == 1 and n > 3, "unstable", ROSE, "UNSTABLE"),
        ]
        for n in range(7):
            for m in range(4):
                c = self.cell_c(n, m)
                g.add(Rectangle(width=1.24, height=0.97, stroke_color=AXIS, stroke_width=1.5, stroke_opacity=go,
                                fill_color=mix(BG, "#000000", 0.35), fill_opacity=0.7 * go).move_to(c))
                for f, word, col, _ in regions:
                    if f(n, m):
                        k = sm((t - w("time", word) + 0.1 - 0.04 * n) / 0.4) * go
                        if k > 0.01:
                            g.add(Rectangle(width=1.24, height=0.97, stroke_width=0, fill_color=col, fill_opacity=0.32 * k).move_to(c))
        for n in range(7):
            g.add(txt(str(n), 22, INK, go).move_to(self.cell_c(n, 0) + V(0, -0.72)))
        for m in range(4):
            g.add(txt(str(m), 22, INK, go).move_to(self.cell_c(0, m) + V(-0.9, 0)))
        g.add(txt("SPACE DIRECTIONS", 18, DIM, go).move_to(self.cell_c(3, 0) + V(0, -1.08)))
        g.add(txt("TIME", 18, DIM, go).move_to(self.cell_c(0, 3) + V(-0.95, 0.68)))
        g.add(txt("AFTER TEGMARK, 1997", 15, DIM, go).move_to(self.cell_c(6, 3) + V(0, 0.68)))
        labs = [("NO 'NEXT'", "next", V(1.8, -1.85 - 0.0)), ("UNPREDICTABLE", "two", (self.cell_c(3, 2) + self.cell_c(3, 3)) / 2),
                ("TOO SIMPLE", "Fewer", self.cell_c(1, 1)), ("UNSTABLE", "unstable", self.cell_c(5, 1))]
        zoom_out = 1 - sm((t - self.t_us + 0.6) / 0.5)
        for s_, word, pos in labs:
            k = sm((t - w("time", word) + 0.1) / 0.4) * go * zoom_out
            if k > 0.01:
                g.add(txt(s_, 20, INK, k).move_to(pos if word != "next" else self.cell_c(3, 0)))
        ei = gate(t, w("time", "Einstein's") - 0.1, w("time", "Einstein's") + 0.4, w("time", "More"), w("time", "More") + 0.4) * go
        if ei > 0.01:
            g.add(txt("EINSTEIN, 2 SPACE: NO PULL AT ALL", 16, ICE, ei).move_to(self.cell_c(1, 1) + V(0.25, -0.3)))
        us = sm((t - w("time", "square") + 0.1) / 0.5) * go
        if us > 0.01:
            c = self.cell_c(3, 1)
            g.add(halo(c, 1.0, AMBER, 0.45 * us))
            g.add(Rectangle(width=1.24, height=0.97, stroke_color=AMBER, stroke_width=5, stroke_opacity=us, fill_color=AMBER,
                            fill_opacity=0.22 * us).move_to(c))
            uk = sm((t - self.t_us + 0.1) / 0.4)
            if uk > 0.01:
                g.add(disc(c + V(-0.2, 0.02), 0.08, "#FFE7A8", uk))
                ang = (t - self.t_us) * 2.0
                g.add(Circle(radius=0.3, stroke_color=DIM, stroke_width=1, stroke_opacity=0.6 * uk).move_to(c + V(-0.2, 0.02)))
                g.add(disc(c + V(-0.2, 0.02) + 0.3 * V(math.cos(ang), math.sin(ang)), 0.045, EARTH, uk))
                g.add(txt("US", 18, AMBER, uk).move_to(c + V(0.36, 0.25)))
            else:
                g.add(txt("3 + 1", 22, AMBER, us).move_to(c))

    # ---------------- curled: a thread up close ----------------
    def fx_curled(self, t, g):
        a, b = PH["curled"], PH["ending"]
        o = gate(t, a - 0.1, a + 0.6, b - 0.8, b - 0.1)
        if o <= 0:
            return
        # magnification: a line -> a tube
        z = sm((t - w("curled", "thread") + 0.2) / 2.2)
        rad = 0.02 + 0.95 * z
        y0 = 0.55
        shrink = sm((t - w("curled", "extras") + 0.2) / 1.4)
        rad_c = rad * (1 - 0.93 * shrink)
        ct = gate(t, w("curled", "catch") - 0.3, w("curled", "catch") + 0.2, w("curled", "thread") - 0.4, w("curled", "thread")) * o
        if ct > 0.01:
            g.add(serif("ONE HONEST CATCH", 54, AMBER, ct, at=V(0, 2.45)))
        sl = gate(t, w("curled", "String") - 0.1, w("curled", "String") + 0.4, w("curled", "Everything") - 0.5, w("curled", "Everything")) * o
        if sl > 0.01:
            g.add(txt("STRING THEORY: 6 OR 7 EXTRA DIRECTIONS, CURLED UP SMALL", 20, LIME, sl).move_to(V(0, 1.75)))
            g.add(txt("(PROPOSED, NOT YET SEEN)", 17, DIM, sl).move_to(V(0, 1.4)))
        if z < 0.02:
            g.add(Line(V(-7.4, y0), V(7.4, y0), stroke_color=AMBER, stroke_width=14, stroke_opacity=0.12 * o))
            g.add(Line(V(-7.4, y0), V(7.4, y0), stroke_color=INK, stroke_width=4, stroke_opacity=o))
            g.add(txt("A THREAD", 20, INK, o).move_to(V(-4.8, y0 - 0.35)))
        else:
            top, bot = V(-7.4, y0 + rad_c), V(7.4, y0 + rad_c)
            g.add(Polygon(V(-7.4, y0 - rad_c), V(7.4, y0 - rad_c), V(7.4, y0 + rad_c), V(-7.4, y0 + rad_c), stroke_width=0,
                          fill_color=mix(BG, INK, 0.28), fill_opacity=o))
            g.add(Line(V(-7.4, y0 + rad_c), V(7.4, y0 + rad_c), stroke_color=INK, stroke_width=3, stroke_opacity=o),
                  Line(V(-7.4, y0 - rad_c), V(7.4, y0 - rad_c), stroke_color=mix(INK, BG, 0.5), stroke_width=3, stroke_opacity=o))
            for x in np.arange(-6.5, 7.0, 1.3):
                g.add(Ellipse(width=0.35 * rad_c * 2 / 1.9 + 0.02, height=2 * rad_c, stroke_color=mix(INK, BG, 0.45), stroke_width=1.5,
                              stroke_opacity=0.6 * o * z).move_to(V(x, y0)))
            # the mite walking around (hidden when behind)
            mk = sm((t - w("curled", "mite") + 0.1) / 0.5) * o * (1 - shrink)
            if mk > 0.01:
                ph = (t - w("curled", "mite")) * 2.2
                mx = -1.0 + 0.25 * math.sin(ph * 0.5)
                my = y0 + rad_c * math.cos(ph)
                front = math.sin(ph) > 0
                col = AMBER if front else mix(AMBER, BG, 0.65)
                g.add(Ellipse(width=0.56, height=0.32, stroke_width=0, fill_color=col, fill_opacity=mk).move_to(V(mx, my)))
                g.add(disc(V(mx + 0.3, my), 0.09, col, mk))
                for lx in (-0.16, 0.0, 0.16):
                    for sg in (1, -1):
                        g.add(Line(V(mx + lx, my), V(mx + lx * 1.5, my + sg * 0.24), stroke_color=col, stroke_width=2, stroke_opacity=mk))
                g.add(txt("A MITE", 20, AMBER, mk).move_to(V(mx, my + (0.5 if my > y0 else -0.5))))
        # big vs curled
        bk = sm((t - w("curled", "Everything") + 0.1) / 0.5) * o
        if bk > 0.01:
            g.add(arrow(V(1.2, y0 + rad_c + 0.5), V(4.6, y0 + rad_c + 0.5), ICE, 5, bk, 0.22))
            g.add(txt("BIG: ROOM TO MOVE", 20, ICE, bk).move_to(V(2.9, y0 + rad_c + 0.85)))
            g.add(Arc(radius=rad_c + 0.2, start_angle=-PI / 2 + 0.2, angle=PI - 0.4, stroke_color=LIME, stroke_width=4,
                      stroke_opacity=bk).shift(V(5.6, y0)))
            g.add(txt("CURLED", 20, LIME, bk).move_to(V(5.95 + rad_c * 0.6, y0 - rad_c - 0.42)))
        # gravity tested at ~0.05 mm, beside a hair
        gk = sm((t - w("curled", "Gravity") + 0.1) / 0.5) * o
        if gk > 0.01:
            c = V(-3.6, -1.95)
            g.add(panel(c + V(0.4, 0), 6.2, 1.25, 0.9 * gk))
            g.add(disc(c + V(-2.0, 0), 0.32, DIM, gk), disc(c + V(-0.55, 0), 0.32, DIM, gk))
            g.add(DoubleArrow(c + V(-1.68, 0), c + V(-0.87, 0), buff=0, stroke_width=2.5, tip_length=0.12, color=AMBER).set_opacity(gk))
            g.add(txt("GAP ≈ 0.05 mm", 20, AMBER, gk).move_to(c + V(-1.25, 0.5)))
            hk = sm((t - w("curled", "hair") + 0.1) / 0.5) * gk
            if hk > 0.01:
                g.add(disc(c + V(1.6, 0), 0.4, "#5A4632", hk), txt("A HAIR", 20, INK, hk).move_to(c + V(2.6, 0)))
            sk = sm((t - w("curled", "Still")) / 0.4) * gk
            if sk > 0.01:
                g.add(txt("STILL 3", 22, AMBER, sk).move_to(c + V(-1.25, -0.43)))

    # ---------------- ending ----------------
    def fx_ending(self, t, g):
        a = PH["ending"]
        o = gate(t, a, a + 0.5, w("ending", "Meanwhile") - 1.0, w("ending", "Meanwhile") - 0.2)
        if o <= 0:
            return
        for name, word, pos in (("THE EARTH FALLS", "falls", V(-4.6, 2.2)), ("THE KNOTS SLIP", "slip", V(4.6, 2.2)),
                                ("EVERY WORD DRAGS A WAKE", "wake", V(0, -2.35))):
            k = gate(t, w("ending", word) - 0.1, w("ending", word) + 0.3, w("ending", "Nobody", 2) + 1.0, w("ending", "Nobody", 2) + 1.5) * o
            if k > 0.01:
                g.add(txt(name, 24, ROSE, k).move_to(pos))
        an = gate(t, w("ending", "anthropic") - 0.2, w("ending", "anthropic") + 0.4, w("ending", "Meanwhile") - 1.3, w("ending", "Meanwhile") - 0.6)
        if an > 0.01:
            pc = V(0, -2.3)
            g.add(panel(pc, 5.6, 0.7, 0.88 * an))
            g.add(serif("THE ANTHROPIC ANSWER", 34, AMBER, an, at=pc))
            uk = sm((t - w("ending", "us") + 0.1) / 0.4) * an
            if uk > 0.01:
                g.add(serif("not why three  ·  why us, in three", 26, INK, uk, at=V(0, 2.6)))
