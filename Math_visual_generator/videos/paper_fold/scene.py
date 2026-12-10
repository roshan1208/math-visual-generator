"""Fold paper 42 times and it reaches the Moon (v2 rebuild).

Central device: a decade dial. Each mark on its rim is ten times the last, so every fold
(×2) is the same small click, and the red arc creeps from 0.1 mm to the Moon. A side
panel shows the same fold in the real world. Locked camera: the objects do the moving.
Everything is a pure function of the clock (n(t), span(t), win/redraw), so it is chunk-safe.
"""
from __future__ import annotations

import math

import numpy as np

from base import *

T0 = 1e-4                       # sheet thickness (m)
MOON = 384_400e3
C = np.array([-2.55, 0.05, 0.0])  # dial centre
R = 2.6
PX = 4.45                        # right panel centre x
RED, WHITE_, GREY, DARK = AMBER, INK, DIM, "#262626"
SUP = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")
LOG2 = math.log10(2)


def h(n: float) -> float:
    return T0 * 2 ** n


def ease(x: float) -> float:
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def fmt(m: float) -> str:
    """Thickness to 3 significant figures, in the unit a person would use."""
    if m < 0.01:
        return f"{m * 1000:.1f} mm"
    if m < 1:
        return f"{m * 100:.3g} cm"
    if m < 1000:
        return f"{m:.3g} m"
    km = m / 1000
    if km < 1e12:
        e = int(math.floor(math.log10(km)))
        r = round(km, -(e - 2)) if e >= 2 else round(km, 2 - e)
        return f"{int(r):,} km" if r >= 100 else f"{r:.3g} km"
    e = int(math.floor(math.log10(km)))
    return f"{km / 10 ** e:.1f} × 10{str(e).translate(SUP)} km"


def shimmer(x: float, y0: float, hh: float, w: float, t: float, a: float) -> VGroup:
    """A soft light band travelling up a bar: held frames keep moving."""
    g = VGroup()
    if hh < 0.6:
        return g
    y = y0 + ((t * 1.4) % (hh + 0.6)) - 0.3
    for k, (bh, op) in enumerate(((0.5, 0.12), (0.26, 0.22))):
        lo, hi = max(y0, y - bh / 2), min(y0 + hh, y + bh / 2)
        if hi > lo:
            g.add(Rectangle(width=w, height=hi - lo).move_to([x, (lo + hi) / 2, 0]).set_fill(WHITE, op * a).set_stroke(width=0))
    return g


def ang(d: float, S: float) -> float:
    return math.radians(225 - 270 * d / S)


def pol(r: float, a: float) -> np.ndarray:
    return C + np.array([r * math.cos(a), r * math.sin(a), 0.0])


# ---------------- pictograms: one filled VMobject each (holes = reversed paths) ----------------
def _oriented(m: VMobject, ccw: bool = True) -> np.ndarray:
    p = m.points.copy()
    a = p[::4]
    area = np.sum(a[:, 0] * np.roll(a[:, 1], -1) - np.roll(a[:, 0], -1) * a[:, 1])
    return p if (area > 0) == ccw else p[::-1].copy()


def _poly(*pts) -> VMobject:
    return Polygon(*[[x, y, 0] for x, y in pts])


_PICT: dict = {}


def _build(name: str) -> np.ndarray:
    solid, holes = [], []
    if name == "notebook":
        solid = [Rectangle(width=0.74, height=1.0)]
        holes = [Circle(radius=0.045).move_to([-0.24, y, 0]) for y in np.linspace(-0.36, 0.36, 5)]
        holes += [Rectangle(width=0.32, height=0.04).move_to([0.08, y, 0]) for y in (0.2, 0.05, -0.1)]
    elif name == "person":
        solid = [Circle(radius=0.15).move_to([0, 0.84, 0]), RoundedRectangle(corner_radius=0.14, width=0.42, height=0.62).move_to([0, 0.33, 0]),
                 Rectangle(width=0.15, height=0.42).move_to([-0.1, -0.2, 0]), Rectangle(width=0.15, height=0.42).move_to([0.1, -0.2, 0])]
    elif name == "burj":
        solid = [_poly((-0.17, -0.5), (0.17, -0.5), (0.11, -0.1), (0.07, 0.2), (0.035, 0.36), (0.008, 0.5), (-0.008, 0.5), (-0.035, 0.36), (-0.07, 0.2), (-0.11, -0.1))]
    elif name == "everest":
        solid = [_poly((-0.7, -0.5), (-0.3, 0.05), (-0.18, -0.05), (0.08, 0.5), (0.7, -0.5))]
        holes = [_poly((-0.02, 0.3), (0.08, 0.38), (0.2, 0.18), (0.1, 0.24))]
    elif name == "space":
        solid = [_poly((0, 0.5), (0.13, 0.26), (0.13, -0.18), (0.28, -0.46), (0.08, -0.34), (-0.08, -0.34), (-0.28, -0.46), (-0.13, -0.18), (-0.13, 0.26))]
        holes = [Circle(radius=0.06).move_to([0, 0.12, 0])]
    elif name == "iss":
        solid = [Rectangle(width=1.3, height=0.05), Rectangle(width=0.2, height=0.2), Rectangle(width=0.06, height=0.5)]
        solid += [Rectangle(width=0.15, height=0.3).move_to([x, y, 0]) for x in (-0.55, -0.36, 0.36, 0.55) for y in (0.2, -0.2)]
    elif name == "moon":
        solid = [Circle(radius=0.5)]
        holes = [Circle(radius=r).move_to([x, y, 0]) for x, y, r in ((-0.17, 0.14, 0.11), (0.18, -0.12, 0.08), (0.05, 0.27, 0.05), (-0.08, -0.25, 0.06))]
    elif name == "earth":
        solid = [Circle(radius=0.5)]
        holes = [Circle(radius=0.43)]
        solid += [_poly((-0.25, 0.25), (0.05, 0.32), (0.1, 0.05), (-0.12, -0.15), (-0.3, 0.0)), _poly((0.15, -0.1), (0.32, -0.02), (0.25, -0.3), (0.1, -0.33))]
    elif name == "sun":
        solid = [Circle(radius=0.3)]
        solid += [Rectangle(width=0.06, height=0.16).move_to([0, 0.42, 0]).rotate(k * TAU / 12, about_point=ORIGIN) for k in range(12)]
    elif name == "galaxy":
        solid = [Circle(radius=0.09)]
        for arm in (0, PI):
            for i in range(12):
                th = arm + i * 0.42
                r = 0.1 + 0.035 * i
                solid.append(Circle(radius=0.045 - 0.0025 * i).move_to([r * math.cos(th), r * math.sin(th), 0]))
    pts = [_oriented(m, True) for m in solid] + [_oriented(m, False) for m in holes]
    p = np.concatenate(pts)
    lo, hi = p.min(0), p.max(0)
    return (p - (lo + hi) / 2) / (hi[1] - lo[1])


def pict(name: str, height: float, color, opacity: float = 1.0) -> VMobject:
    if name not in _PICT:
        _PICT[name] = _build(name)
    m = VMobject(fill_color=color, fill_opacity=opacity, stroke_width=0)
    m.set_points(_PICT[name] * height)
    return m


# name, fold that passes it, decade value d = log10(size / 0.1 mm), label
MARKS = [("notebook", 7, math.log10(0.013 / T0), "NOTEBOOK"), ("person", 14, math.log10(1.7 / T0), "YOU"),
         ("burj", 23, math.log10(828 / T0), "BURJ"), ("everest", 27, math.log10(8849 / T0), "EVEREST"),
         ("space", 30, math.log10(1e5 / T0), "SPACE"), ("iss", 32, math.log10(4.2e5 / T0), "ISS"),
         ("moon", 42, math.log10(MOON / T0), "MOON"), ("sun", 51, math.log10(1.496e11 / T0), "SUN"),
         ("galaxy", 103, math.log10(8.8e26 / T0), "UNIVERSE")]
NEAR = {"notebook", "person", "burj", "everest", "space", "iss"}   # crowd the cosmic dial: fade them out
LAB1 = {0: "0.1 mm", 1: "1 mm", 2: "1 cm", 3: "10 cm", 4: "1 m", 5: "10 m", 6: "100 m", 7: "1 km", 8: "10 km",
        9: "100 km", 10: "10³ km", 11: "10⁴ km", 12: "10⁵ km", 13: "10⁶ km"}
LAB2 = {0: "0.1 mm", 4: "1 m", 7: "1 km", 13: "10⁶ km", 19: "10¹² km", 25: "10¹⁸ km", 31: "10²⁴ km"}


class PaperFold(BaseScene):
    def construct(self):
        self.init_stage()
        self.ev: list[tuple] = []        # (t0, start, target, dur, rate) for n(t)
        self.pings: list[tuple] = []
        self.plan()
        self.add_dial()
        self.panel_hook()
        self.panel_sheet()
        self.panel_record()
        self.panel_double()
        self.panel_ten()
        self.panel_cards()
        self.panel_moonbar()
        self.panel_bacterium()
        self.panel_cosmic()
        self.panel_curve()
        self.ending()
        self.camera_plan()
        while self.now() + 1.0 < END:     # short plays so the parallel renderer can split anywhere
            self.till(self.now() + 1.0)
        self.finish_stage()

    # ================= timeline =================
    def go(self, t, target, dur=0.16, rate=None, sound=True):
        start = self.ev[-1][2] if self.ev else 0.0
        self.ev.append((t, start, float(target), dur, rate or rate_functions.ease_out_back))
        if sound and target > start:
            self.sfx("click", at=t)

    def clicks(self, a, b, t0, t1, dur=0.16, rate=None):
        for k in range(a + 1, b + 1):
            self.go(t0 + (t1 - t0) * (k - a - 1) / max(1, b - a - 1), k, dur, rate)

    def n(self, t: float) -> float:
        val = 0.0
        for t0, s, e, dur, rate in self.ev:
            if t < t0:
                break
            val = s + (e - s) * float(rate(min(1.0, (t - t0) / dur)))
        return val

    def span(self, t: float) -> float:
        return 13 + 18 * ease((t - self.t_rs) / 1.3)

    def plan(self):
        sm = rate_functions.smooth
        self.t_marks = cue("ten", "every") - 0.1
        self.t_notch = cue("ten", "same") - 0.3
        self.t_ten = cue("suspense", "ten") - 0.2
        self.t_rec = cue("seven", "twelve") - 0.1
        self.t_plus = cue("double", "four") - 0.2
        self.t_bact = cue("finale", "Could") - 1.6
        self.go(0.0, 42, 1.85, rate_functions.ease_out_cubic, sound=False)       # the counter races to the Moon
        self.sfx("riser", at=0.0, dur=1.8)
        self.t_reset = 9.70
        self.go(self.t_reset, 0, 0.01, rate_functions.linear)
        for w, k in (("once", 1), ("Twice", 2), ("Three", 3)):
            self.go(cue("fold", w) - 0.2, k, 0.45, sm)
        self.clicks(3, 7, 20.5, cue("seven", "notebook") - 0.35, 0.4, sm)
        self.clicks(7, 10, 40.55, cue("ten", "centimeters") - 0.2)
        self.clicks(10, 13, cue("ten", "Keep"), cue("ten", "Keep") + 1.3)
        self.go(cue("drop", "Fourteen"), 14)
        self.clicks(14, 23, cue("drop", "folds") + 0.4, cue("drop", "Twenty-three"))
        self.clicks(23, 27, cue("drop", "Twenty-three") + 0.6, cue("drop", "Twenty-seven"))
        self.clicks(27, 30, cue("drop", "jets") - 0.3, cue("drop", "Thirty"))
        self.clicks(30, 32, cue("suspense", "Thirty-two") - 0.45, cue("suspense", "Thirty-two"))
        self.clicks(32, 38, cue("suspense", "But"), cue("suspense", "remain") + 0.05)
        for w in ("Thirty-nine", "Forty", "Forty-one"):
            self.go(cue("suspense", w), self.ev[-1][2] + 1, 0.3)
        self.t42 = cue("reveal", "Forty-two")
        self.go(self.t42, 42, 0.35)
        self.t_rs = cue("finale", "math") - 0.3
        self.clicks(42, 51, cue("finale", "Fifty-one"), cue("finale", "Sun") - 0.1, 0.14)
        self.go(cue("finale", "hundred") - 0.1, 103, 2.6, rate_functions.ease_in_out_cubic, sound=False)
        self.sfx("riser", at=cue("finale", "hundred") - 0.1, dur=2.6)
        # landmark pings: when the arc passes a mark
        for name, fold, d, lab in MARKS:
            hits = [e[0] + e[3] * (0.5 if fold < e[2] else 0.7) for e in self.ev if e[1] < fold <= e[2] and e[0] > 1.0]
            if hits and name != "moon":
                self.pings.append((hits[0], name))
                self.sfx("chime", at=hits[0], note="E6" if fold < 30 else "G6")

    def camera_plan(self):
        """Locked camera: three shutters at act changes, ring hits on the hit words."""
        self.transition(self.t_reset - 0.4, "shutter", dur=0.8, sfx="whoosh")
        self.transition(40.15 - 0.4, "shutter", dur=0.8, sfx="whoosh")
        self.transition(self.t_bact - 0.4, "shutter", dur=0.8, sfx="whoosh")
        ring = dict(sparks=False, flash=False)
        self.hit(cue("hook", "Moon"), (PX, 0.75), RED, 1.0, **ring)
        self.hit(cue("double", "doubles"), (3.35, -1.0), RED, 0.6, punch=False, **ring)
        self.hit(cue("drop", "space"), (PX, 1.6), RED, 0.9, **ring)
        self.hit(self.t42, (PX, 2.75), RED, 1.25, **ring)
        self.hit(cue("finale", "everything"), (6.4, 2.5), RED, 1.0, **ring)
        for w in ("Thirty-nine", "Forty", "Forty-one"):
            self.punch(cue("suspense", w), 0.018)
        self.sfx("impact", at=self.t42, big=True)
        self.sfx("chime", at=cue("hook", "Moon"), note="D6")

    # ================= the dial =================
    def add_dial(self):
        a0, a1 = ang(0, 1), ang(1, 1)
        track = Arc(radius=R, start_angle=a0, angle=a1 - a0, arc_center=C).set_stroke(DARK, 18)
        inner = Circle(radius=1.62).move_to(C).set_stroke(GREY, 1.2, opacity=0.35)
        face = Circle(radius=R + 0.1).move_to(C).set_fill("#121212", 0.9).set_stroke(width=0)
        folds_lab = glyphs("F O L D S", 18, GREY).move_to(C + UP * 1.08)
        self.add(grounded(face, (0.08, -0.14), 0.35, 0.6), track, inner, folds_lab)
        self.add(redraw(self.dial_fx))

    def dial_fx(self) -> VGroup:
        t = self.t()
        n, S = self.n(t), self.span(t)
        k = (S - 13) / 18
        g = VGroup()
        # ticks: majors per decade, minor log subdivisions
        a_in, a_out, b_in, b_out = [], [], [], []
        for d in range(int(S) + 1):
            a = ang(d, S)
            a_in.append(pol(R - 0.14, a)); a_out.append(pol(R - 0.36, a))
            if d < int(S) and S < 20:
                for m in range(2, 10):
                    am = ang(d + math.log10(m), S)
                    b_in.append(pol(R - 0.14, am)); b_out.append(pol(R - 0.23, am))
        g.add(segments(np.array(a_in), np.array(a_out), stroke_color=GREY, stroke_width=2.2))
        if b_in:
            g.add(segments(np.array(b_in), np.array(b_out), stroke_color=GREY, stroke_width=1.1, stroke_opacity=0.7 * (1 - k)))
        # decade labels (and the "every mark ×10" sweep)
        t_ev = self.t_marks
        for labs, op in ((LAB1, 1 - k), (LAB2, k)):
            for d, s in labs.items():
                o = op if not (d in LAB1 and d in LAB2) else 1.0
                if o < 0.02:
                    continue
                age = t - (t_ev + 0.17 * d)
                col = RED if labs is LAB1 and 0 <= age < 0.5 else "#9A9A9A"
                lab = glyphs(s, 15, col).move_to(pol(R - 0.62, ang(d, S)))
                g.add(lab.set_fill(opacity=o))
        # fold ladder: one notch per fold, all the same size (appears on "same")
        if t > self.t_notch and k < 1:
            pts_r, pts_d = ([], []), ([], [])
            for j in range(0, 44):
                if t < self.t_notch + 0.025 * j:
                    break
                a = ang(j * LOG2, S)
                hot = 33 <= j <= 42 and self.t_ten <= t <= self.t_ten + 1.6
                length = 0.2 if hot else 0.11
                tgt = pts_r if (j <= n + 0.01 or hot) else pts_d
                tgt[0].append(pol(R + 0.12, a)); tgt[1].append(pol(R + 0.12 + length, a))
            for (pa, pb), col in ((pts_r, RED), (pts_d, GREY)):
                if pa:
                    g.add(segments(np.array(pa), np.array(pb), stroke_color=col, stroke_width=2.4, stroke_opacity=1 - k))
        # landmarks around the rim
        for name, fold, d, lab in MARKS:
            o = (1 - k) if name in NEAR else (k if fold > 42 else 1.0)
            if o < 0.02 or d > S + 0.01:
                continue
            a = ang(d, S)
            on = n >= fold - 0.02
            col = (RED if name == "moon" else WHITE_) if on else GREY
            ic = pict(name, 0.36, col, (1.0 if on else 0.55) * o).move_to(pol(R + 0.55, a))
            u = np.array([math.cos(a), math.sin(a), 0])
            tx = glyphs(lab, 14, col).set_fill(opacity=(1.0 if on else 0.6) * o)
            off = 0.3 + 0.5 * tx.width * abs(u[0]) + 0.5 * tx.height * abs(u[1])
            g.add(ic, tx.move_to(pol(R + 0.55, a) + u * off))
        # the red arc: the stack's thickness, in decades
        d = min(n * LOG2, S)
        a0 = ang(0, S)
        a = ang(d, S)
        if d > 0.005:
            arc = Arc(radius=R, start_angle=a0, angle=a - a0, arc_center=C).set_stroke(RED, 18)
            g.add(glow(arc, RED, 0.18, 0.4), arc)
        tip = Dot(pol(R, a), radius=0.15 * (1 + 0.25 * (self.beat_pulse(0.6) - 1)), color=RED)
        g.add(glow(tip, RED, 0.25, 0.5), tip, Dot(pol(R, a), radius=0.055, color=WHITE_))
        # inner bezel: slowly turning ticks, so the frame is never dead
        th = np.linspace(0, TAU, 60, endpoint=False) + 0.06 * t
        ca, sa = np.cos(th), np.sin(th)
        p1 = C + np.stack([1.62 * ca, 1.62 * sa, 0 * ca], 1)
        p2 = C + np.stack([1.52 * ca, 1.52 * sa, 0 * ca], 1)
        g.add(segments(p1, p2, stroke_color=GREY, stroke_width=1.4, stroke_opacity=0.45))
        # centre readouts
        ni = int(n + 0.5)
        num = glyphs(str(ni), 120, WHITE_, MATH_FONT).move_to(C + UP * 0.3)
        val = glyphs(fmt(h(ni)), 40, RED)
        if val.width > 2.7:
            val.scale_to_fit_width(2.7)
        g.add(num, val.move_to(C + DOWN * 0.8))
        # ghost markers: the 2002 record and the "+1 sheet" stack
        if self.t_rec - 0.2 < t < 40.15:
            o = ease((t - self.t_rec) / 0.4) * (1 if t < self.t_plus - 2 else max(0.0, 1 - (t - self.t_plus + 2) / 0.4))
            if o > 0.01:
                p = pol(R + 0.2, ang(12 * LOG2, S))
                tri = Triangle().scale(0.12).rotate(ang(12 * LOG2, S) + PI / 2).move_to(p)
                tri.set_fill(WHITE_, o).set_stroke(width=0)
                g.add(tri)
        if self.t_plus < t < 40.15:
            dd = math.log10(43 * T0 / T0) * ease((t - self.t_plus) / 0.8)
            if dd > 0.01:
                ghost = Arc(radius=R - 0.0, start_angle=a0, angle=ang(dd, S) - a0, arc_center=C).set_stroke(WHITE_, 6, opacity=0.8)
                g.add(ghost)
        return g

    # ================= helpers =================
    def win(self, mob: Mobject, t_in: float, t_out: float | None = None, fade: float = 0.35) -> Mobject:
        fam = [m for m in mob.get_family() if isinstance(m, VMobject)]
        base = [(m.get_fill_opacity(), m.get_stroke_opacity()) for m in fam]
        last = [None]

        def upd(m):
            t = self.t()
            a = ease((t - t_in) / fade)
            if t_out is not None:
                a = min(a, ease((t_out - t) / fade))
            a = round(a, 3)
            if a != last[0]:
                last[0] = a
                for sm, (f, s) in zip(fam, base):
                    sm.set_fill(opacity=f * a, family=False)
                    sm.set_stroke(opacity=s * a, family=False)
            if t_out is not None and t > t_out + fade:
                m.clear_updaters()
                self.dead.append(m)

        mob.add_updater(upd)
        upd(mob)
        self.add(mob)
        return mob

    def gated(self, fn, t_in, t_out):
        """A redraw that only builds inside [t_in, t_out]; fn(t, a) gets the fade level a."""
        def f():
            t = self.t()
            if not t_in - 0.4 < t < t_out + 0.4:
                return VGroup()
            a = min(ease((t - t_in) / 0.35), ease((t_out - t) / 0.35))
            return fn(t, a) if a > 0.005 else VGroup()
        self.add(redraw(f))

    def text(self, s, size, color, pos, t_in, t_out, font=None, fade=0.35, lit_=False):
        m = glyphs(s, size, color, font or MONO).move_to(pos)
        if lit_:
            m = lit(m, color, 0.16, 0.3)
        return self.win(m, t_in, t_out, fade)

    def ping_fx(self):
        def f():
            t = self.t()
            g = VGroup()
            for t0, name in self.pings:
                age = t - t0
                if 0 <= age < 0.7:
                    S = self.span(t)
                    d = next(m[2] for m in MARKS if m[0] == name)
                    a = age / 0.7
                    g.add(Circle(radius=0.2 + 0.5 * rate_functions.ease_out_cubic(a)).move_to(pol(R + 0.55, ang(d, S)))
                          .set_stroke(RED, 4 * (1 - a) + 0.5, opacity=1 - a))
            return g
        self.add(redraw(f))

    # ================= right panel, act by act =================
    def panel_hook(self):
        self.ping_fx()
        out = self.t_reset
        moon = pict("moon", 2.5, "#E8E8E8").move_to([PX, 0.75, 0])
        self.win(VGroup(glow(moon, WHITE_, 0.3, 0.18), shadow(moon, (0.1, -0.16), 0.3, 0.6), moon), 0.0, out, 0.05)
        self.text("THE MOON", 26, WHITE_, [PX, -1.05, 0], 0.3, out, fade=0.05)
        self.text("384,400 km away", 22, GREY, [PX, -1.5, 0], 0.5, out, fade=0.05)
        rim = Circle(radius=1.33).move_to([PX, 0.75, 0]).set_stroke(RED, 5)
        self.win(lit(rim, RED, 0.22, 0.45), 1.85, out, 0.3)

    def panel_sheet(self):
        t_in, t_out = self.t_reset, self.t_rec - 0.3
        cy = 0.55

        def sheet(t, a):
            n = min(self.n(t), 7.0)
            k, p = int(n), n - int(n)
            if k == 7:
                p = 0.0
            W, H = 2.3, 3.25
            for i in range(k):
                if i % 2 == 0:
                    H /= 2
                else:
                    W /= 2
            g = VGroup()
            horiz = k % 2 == 0                   # fold the top half down / the right half over
            c = math.cos(PI * p)
            if p < 1e-3:
                base = Rectangle(width=W, height=H)
                flap = None
            elif horiz:
                base = Rectangle(width=W, height=H / 2).move_to([0, -H / 4, 0])
                flap = Rectangle(width=W, height=max(1e-3, abs(c) * H / 2)).move_to([0, c * H / 4, 0])
            else:
                base = Rectangle(width=W / 2, height=H).move_to([-W / 4, 0, 0])
                flap = Rectangle(width=max(1e-3, abs(c) * W / 2), height=H).move_to([c * W / 4, 0, 0])
            base.set_fill("#F2F2F2", a).set_stroke("#BDBDBD", 1.5, opacity=a)
            parts = VGroup(base)
            if flap is not None:
                flap.set_fill("#FFFFFF" if c > 0 else "#CFCFCF", a).set_stroke("#9E9E9E", 1.5, opacity=a)
                parts.add(flap)
            parts.move_to([PX, cy, 0])
            g.add(shadow(base, (0.07, -0.12), 0.18, 0.55 * a), parts)
            layers = glyphs(f"{2 ** k:,}", 64, RED, MATH_FONT).set_fill(opacity=a)
            word = glyphs("LAYER" if k == 0 else "LAYERS", 22, GREY).set_fill(opacity=a)
            row = VGroup(layers, word).arrange(RIGHT, buff=0.22, aligned_edge=DOWN).move_to([PX, -2.15, 0])
            g.add(row)
            return g

        self.gated(sheet, t_in, t_out)
        self.text("0.1 mm", 26, WHITE_, [PX, 2.75, 0], cue("fold", "tenth"), cue("fold", "Fold"))
        self.text("× 2", 64, RED, [PX + 1.75, 0.55, 0], cue("fold", "doubles") - 0.1, cue("fold", "doubles") + 1.4, MATH_FONT, lit_=True)
        nb = pict("notebook", 1.2, WHITE_).move_to([PX + 1.7, 0.55, 0])
        self.win(nb, cue("seven", "notebook"), t_out)
        self.text("≈ 1.3 cm", 24, GREY, [PX + 1.7, -0.3, 0], cue("seven", "notebook") + 0.2, t_out)

    def panel_record(self):
        t_in, t_out = self.t_rec - 0.3, cue("double", "added") - 0.1
        self.text("2002", 28, GREY, [PX, 2.5, 0], cue("seven", "2002") - 0.2, t_out)
        self.text("12", 150, WHITE_, [PX, 1.05, 0], cue("seven", "twelve"), t_out, MATH_FONT)
        self.text("FOLDS", 24, GREY, [PX, -0.2, 0], cue("seven", "twelve") + 0.15, t_out)
        t_s = cue("seven", "strip") - 0.1

        def strip(t, a):
            p = rate_functions.ease_out_cubic(min(1.0, max(0.0, (t - t_s) / 1.4)))
            g = VGroup()
            if p > 0.002:
                x0 = 2.2
                ln = Line([x0, -1.15, 0], [x0 + 4.5 * p, -1.15, 0]).set_stroke(WHITE_, 5, opacity=a)
                g.add(ln)
                if p > 0.5:
                    g.add(glyphs("a strip over 1 km long", 22, GREY).set_fill(opacity=a * min(1, (p - 0.5) * 3)).move_to([PX, -1.6, 0]))
            return g

        self.gated(strip, t_s, t_out)

    def panel_double(self):
        t_out = 40.15
        ta, tb = cue("double", "added") - 0.1, cue("double", "doubles") - 0.05
        self.text("+1", 140, GREY, [3.0, 1.05, 0], ta, t_out, MATH_FONT, fade=0.4)
        self.text("sheet per fold", 22, GREY, [3.0, 0.05, 0], ta + 0.2, t_out)
        self.text("×2", 140, RED, [3.0, -1.0, 0], tb, t_out, MATH_FONT, fade=0.25, lit_=True)
        self.text("per fold", 22, GREY, [3.0, -2.0, 0], tb + 0.15, t_out)
        self.text("440,000 km", 46, RED, [5.5, -0.9, 0], tb + 0.35, t_out, lit_=True)
        self.win(Line([2.2, 0.05, 0], [6.7, 0.05, 0]).set_stroke(DARK, 2), ta, t_out)
        tm = cue("double", "millimeters") - 0.3

        def bars(t, a):
            g = VGroup()
            p1 = rate_functions.ease_out_cubic(min(1.0, max(0.0, (t - tm) / 0.6)))
            p2 = rate_functions.ease_out_cubic(min(1.0, max(0.0, (t - tb - 0.2) / 1.0)))
            kk = int(42 * min(1.0, max(0.0, (t - ta - 0.3) / 3.4)))
            g.add(glyphs(f"{0.1 * (1 + kk):.1f} mm", 46, WHITE_).set_fill(opacity=a).move_to([5.5, 1.15, 0]))
            g.add(glyphs(f"fold {kk}", 18, GREY).set_fill(opacity=a).move_to([5.5, 1.75, 0]))
            if p1 > 0:
                r = Rectangle(width=0.08 * p1 + 1e-3, height=0.55).set_fill(GREY, a).set_stroke(width=0)
                g.add(r.move_to([4.25, 0.45, 0], aligned_edge=LEFT))
            if p2 > 0:
                r = Rectangle(width=2.5 * p2 + 1e-3, height=0.55).set_fill(RED, a).set_stroke(width=0)
                r.move_to([4.25, -1.6, 0], aligned_edge=LEFT)
                x = 4.25 + ((t * 1.6) % 3.1) - 0.3
                lo, hi = max(4.25, x - 0.2), min(4.25 + r.width, x + 0.2)
                g.add(glow(r, RED, 0.15, 0.35 * a), r)
                if hi > lo:
                    g.add(Rectangle(width=hi - lo, height=0.55).move_to([(lo + hi) / 2, -1.6, 0]).set_fill(WHITE, 0.22 * a).set_stroke(width=0))
            return g

        self.gated(bars, ta, t_out)

    def panel_ten(self):
        t_in, t_out = 40.15, cue("drop", "Fourteen") - 0.25
        y1, y2 = 1.0, -0.6
        self.text("each mark", 26, GREY, [PX, y1 + 0.75, 0], cue("ten", "mark") - 0.2, t_out)
        self.text("× 10", 96, WHITE_, [PX, y1 - 0.15, 0], cue("ten", "ten", 3) - 0.1, t_out, MATH_FONT)
        self.text("each fold", 26, GREY, [PX, y2 - 0.1, 0], cue("ten", "fold") - 0.2, t_out)
        self.text("× 2", 96, RED, [PX, y2 - 1.0, 0], cue("ten", "same") - 0.1, t_out, MATH_FONT, lit_=True)
        t_b = cue("ten", "mark") - 0.3
        blk = Rectangle(width=1.3, height=2.6).set_fill("#EDEDED", 1).set_stroke("#BDBDBD", 1.5)
        lines = segments(np.array([[-0.65, y, 0] for y in np.linspace(-1.25, 1.25, 26)]),
                         np.array([[0.65, y, 0] for y in np.linspace(-1.25, 1.25, 26)]), stroke_color="#9E9E9E", stroke_width=1)
        stack = VGroup(blk, lines).move_to([PX - 0.9, 0.5, 0])
        self.win(VGroup(shadow(blk.copy().move_to(stack), (0.08, -0.12), 0.2, 0.55), stack), 40.15, t_b, 0.3)
        self.text("10 cm", 48, WHITE_, [PX + 1.0, 0.85, 0], cue("ten", "centimeters") - 0.1, t_b, MATH_FONT)
        self.text("1,024 layers", 24, RED, [PX + 1.0, 0.15, 0], cue("ten", "centimeters") + 0.1, t_b)

    def panel_cards(self):
        HC, yg, xb, xi = 3.3, -1.95, 3.35, 5.45
        cards = [("person", 1.7, "YOU", "≈ 1.7 m", cue("drop", "Fourteen") - 0.25),
                 ("burj", 828, "BURJ KHALIFA", "828 m", cue("drop", "folds") + 0.35),
                 ("everest", 8849, "EVEREST", "8,849 m", cue("drop", "Twenty-three") + 0.45),
                 ("space", 1e5, "SPACE", "100 km", cue("drop", "jets") - 0.35),
                 ("iss", 4.2e5, "SPACE STATION", "≈ 420 km", cue("suspense", "Thirty-two") - 0.6)]
        t_end = cue("suspense", "Station") + 0.9
        bounds = [c[4] for c in cards] + [t_end]
        self.win(Line([2.5, yg, 0], [6.6, yg, 0]).set_stroke(GREY, 2), cards[0][4], t_end)
        for i, (name, L, lab, size, t0) in enumerate(cards):
            t1 = bounds[i + 1]
            if name == "everest":
                ic = pict(name, HC, "#E6E6E6").stretch_to_fit_width(2.7).move_to([xi, yg + HC / 2, 0])
                self.win(VGroup(shadow(ic, (0.08, -0.06), 0.2, 0.5), ic), t0, t1, 0.2)
            elif name in ("space", "iss"):
                y = yg + HC
                dash = DashedLine([2.5, y, 0], [6.6, y, 0], dash_length=0.12).set_stroke(WHITE_, 2)
                ic = pict(name, 0.9, WHITE_).move_to([xi, y + 0.7, 0])
                self.win(VGroup(dash, ic), t0, t1, 0.2)
            else:
                ic = pict(name, HC, "#E6E6E6")
                ic.move_to([xi, yg + HC / 2, 0])
                self.win(VGroup(shadow(ic, (0.08, -0.06), 0.2, 0.5), ic), t0, t1, 0.2)
            self.text(lab, 22, WHITE_, [xi, yg - 0.32, 0], t0, t1, fade=0.2)
            self.text(size, 20, GREY, [xi, yg - 0.68, 0], t0, t1, fade=0.2)
            if name == "everest":
                y = yg + HC * 11000 / 8849
                dash = DashedLine([2.5, y, 0], [6.6, y, 0], dash_length=0.1).set_stroke(GREY, 1.6)
                self.win(VGroup(dash, glyphs("JETS ≈ 11 km", 16, GREY).move_to([6.0, y + 0.2, 0])), cue("drop", "jets") - 0.4, t1, 0.2)

        def bar(t, a):
            i = max(j for j in range(len(cards)) if t >= bounds[j] - 1e-6) if t >= bounds[0] else 0
            L = cards[i][1]
            hh = min(HC * h(self.n(t)) / L, HC * 1.32)
            g = VGroup()
            if hh > 0.004:
                r = Rectangle(width=0.46, height=hh).move_to([xb, yg + hh / 2, 0]).set_fill(RED, a).set_stroke(width=0)
                g.add(glow(r, RED, 0.15, 0.35 * a), r)
            g.add(glyphs(fmt(h(int(self.n(t) + 0.5))), 26, WHITE_).set_fill(opacity=a).move_to([xb, yg + hh + 0.3, 0]))
            return g

        self.gated(bar, bounds[0], t_end)

    def panel_moonbar(self):
        t_in, t_out = cue("suspense", "Station") + 0.9, self.t_bact
        y0, y1 = -1.95, 2.35
        Lt = y1 - y0
        earth = pict("earth", 0.64, "#BDBDBD").move_to([PX, y0 - 0.33, 0])
        moon = pict("moon", 0.78, "#E8E8E8").move_to([PX, y1 + 0.4, 0])
        track = Line([PX, y0, 0], [PX, y1, 0]).set_stroke(DARK, 10)
        self.win(VGroup(track, earth, moon), t_in, t_out)
        self.text("EARTH", 18, GREY, [PX + 0.85, y0 - 0.33, 0], t_in, t_out)
        self.text("MOON", 18, GREY, [PX + 0.85, y1 + 0.4, 0], t_in, t_out)
        moon_red = pict("moon", 0.78, RED).move_to([PX, y1 + 0.4, 0])
        self.win(lit(moon_red, RED, 0.3, 0.5), self.t42, t_out, 0.2)
        t9 = cue("suspense", "nine") - 0.1
        br = VGroup(Line([PX + 0.45, y0 + 0.05, 0], [PX + 0.45, y1, 0]), Line([PX + 0.35, y1, 0], [PX + 0.55, y1, 0]),
                    Line([PX + 0.35, y0 + 0.05, 0], [PX + 0.55, y0 + 0.05, 0])).set_stroke(GREY, 2)
        self.win(br, t9, cue("suspense", "Thirty-nine"))
        self.text("still ×900", 34, WHITE_, [PX + 1.45, 0.2, 0], t9, cue("suspense", "Thirty-nine"), MATH_FONT)
        t_last = cue("reveal", "last") - 0.1
        yh = y0 + Lt * h(41) / MOON
        ytop = y0 + Lt * h(42) / MOON

        def bar(t, a):
            n = self.n(t)
            hh = Lt * h(n) / MOON
            g = VGroup()
            if hh > 0.003:
                r = Rectangle(width=0.24, height=hh).move_to([PX, y0 + hh / 2, 0]).set_fill(RED, a).set_stroke(width=0)
                g.add(glow(r, RED, 0.16, 0.4 * a), r, shimmer(PX, y0, hh, 0.24, t, a))
            if t < t_last:
                v = glyphs(fmt(h(int(n + 0.5))), 40 if n > 41.9 else 28, RED if n > 41.9 else WHITE_).set_fill(opacity=a)
                g.add(v.next_to([PX - 0.25, min(y0 + hh, y1 + 0.2), 0], LEFT, buff=0.15))
            else:
                b = min(1.0, (t - t_last) / 0.5)
                lo = VGroup(Line([PX - 0.4, y0, 0], [PX - 0.4, yh - 0.04, 0]), Line([PX - 0.5, y0, 0], [PX - 0.3, y0, 0]),
                            Line([PX - 0.5, yh - 0.04, 0], [PX - 0.3, yh - 0.04, 0])).set_stroke(GREY, 2.5, opacity=a * b)
                hi = VGroup(Line([PX - 0.4, yh + 0.04, 0], [PX - 0.4, ytop, 0]), Line([PX - 0.5, yh + 0.04, 0], [PX - 0.3, yh + 0.04, 0]),
                            Line([PX - 0.5, ytop, 0], [PX - 0.3, ytop, 0])).set_stroke(RED, 3, opacity=a * b)
                g.add(lo, hi)
                g.add(glyphs("folds 1–41", 22, GREY).set_fill(opacity=a * b).next_to([PX - 0.55, (y0 + yh) / 2, 0], LEFT, buff=0.1))
                g.add(glyphs("fold 42", 26, RED).set_fill(opacity=a * b).next_to([PX - 0.55, (yh + ytop) / 2, 0], LEFT, buff=0.1))
            return g

        self.gated(bar, t_in, t_out)
        self.text("half the trip", 30, WHITE_, [PX + 1.35, 1.25, 0], cue("reveal", "half") - 0.1, t_out, MATH_FONT)

    def panel_bacterium(self):
        t_in, t_out = self.t_bact, self.t_rs - 0.1
        cell = RoundedRectangle(corner_radius=0.55, width=3.2, height=1.1).move_to([PX, 1.0, 0])
        cell.set_fill("#1C1C1C", 1).set_stroke(GREY, 3)
        tail = VMobject().set_points_smoothly([[PX + 1.6, 1.0, 0], [PX + 2.0, 1.25, 0], [PX + 2.25, 0.85, 0], [PX + 2.5, 1.1, 0]]).set_stroke(GREY, 2.5)
        self.win(VGroup(shadow(cell, (0.06, -0.1), 0.2, 0.5), cell, tail), t_in, t_out)
        self.text("bacterium ≈ 1 µm", 22, GREY, [PX, 0.05, 0], t_in + 0.2, t_out)
        tn = cue("finale", "narrower") - 0.1
        sq = Square(0.33).move_to([PX, 1.0, 0]).set_fill(RED, 1).set_stroke(width=0)
        self.win(lit(sq, RED, 0.18, 0.5), tn, t_out, 0.25)
        self.text("your folded sheet: 0.1 µm", 26, RED, [PX, -0.95, 0], tn + 0.2, t_out)
        self.text("No.", 72, WHITE_, [PX, 2.6, 0], cue("finale", "No") - 0.05, t_out, MATH_FONT)

    def panel_cosmic(self):
        t_out = cue("finale", "That's") - 0.15
        ts, tu = cue("finale", "Sun") - 0.15, cue("finale", "universe") - 0.3
        sun = pict("sun", 2.3, WHITE_).move_to([PX, 0.85, 0])
        self.win(VGroup(glow(sun, WHITE_, 0.35, 0.25), sun), ts, tu - 0.1)
        self.text("51 folds: past the Sun", 26, WHITE_, [PX, -0.85, 0], ts + 0.1, tu - 0.1)
        gal = pict("galaxy", 2.5, WHITE_).move_to([PX, 0.85, 0])
        self.win(VGroup(glow(gal, WHITE_, 0.3, 0.25), gal), tu, t_out)
        self.text("103 folds", 30, RED, [PX, -0.75, 0], tu + 0.1, t_out)
        self.text("wider than the observable universe", 23, GREY, [PX, -1.25, 0], tu + 0.2, t_out)

    def panel_curve(self):
        t_in = cue("finale", "That's") - 0.15
        ox, oy, W, H = 2.35, -2.05, 4.3, 4.55
        tn = [cue("finale", "Nothing", k) for k in (1, 2, 3)]
        te = cue("finale", "everything")
        keys = [(t_in, 0.0), (tn[0], 10.0), (tn[1], 20.0), (tn[2], 30.0), (te, 30.0), (te + 0.5, 42.0)]
        self.t_end_card = te + 1.6
        xs = np.linspace(0, 42, 220)

        def nc(t):
            for (ta, va), (tb, vb) in zip(keys, keys[1:]):
                if t < tb:
                    return va + (vb - va) * ease((t - ta) / (tb - ta)) if t >= ta else va
            return keys[-1][1]

        def curve(t, a):
            g = VGroup()
            ax = VGroup(Line([ox, oy, 0], [ox + W + 0.2, oy, 0]), Line([ox, oy, 0], [ox, oy + H + 0.2, 0])).set_stroke(GREY, 2, opacity=a)
            g.add(ax)
            g.add(glyphs("folds", 18, GREY).set_fill(opacity=a).move_to([ox + W - 0.3, oy - 0.3, 0]))
            g.add(glyphs("42", 18, GREY).set_fill(opacity=a).move_to([ox + W, oy - 0.3, 0 ]).shift(RIGHT * 0.25))
            g.add(glyphs("thickness", 18, GREY).set_fill(opacity=a).move_to([ox + 0.75, oy + H + 0.35, 0]))
            m = nc(t)
            sel = xs[xs <= m]
            if len(sel) > 1:
                pts = np.stack([ox + W * sel / 42, oy + H * (2 ** sel) / 2 ** 42, 0 * sel], 1)
                c = VMobject().set_points_as_corners(pts).set_stroke(RED, 6, opacity=a)
                g.add(glow(c, RED, 0.14, 0.35 * a), c)
            p = np.array([ox + W * m / 42, oy + H * 2 ** m / 2 ** 42, 0])
            g.add(Dot(p, radius=0.11, color=WHITE_).set_fill(opacity=a))
            for tk in tn:
                age = t - tk
                if 0 <= age < 0.5:
                    g.add(Circle(radius=0.12 + 0.5 * age).move_to(p).set_stroke(WHITE_, 3 * (1 - 2 * age), opacity=a * (1 - 2 * age)))
            return g

        self.gated(curve, t_in, END + 1)

    def ending(self):
        """Freeze on the payoff with a one-line title card, then fade to the background."""
        t0 = self.t_end_card
        t_f = END - 1.6
        scrim = Rectangle(width=16, height=9.2).set_fill(BG, 0).set_stroke(width=0)
        scrim.add_updater(lambda m: m.set_fill(opacity=0.88 * ease((self.t() - t0) / 0.6) + 0.12 * ease((self.t() - t_f) / 1.2)))
        self.add(scrim)
        line = VGroup(glyphs("0.1 mm × 2", 64, WHITE_, MATH_FONT), glyphs("42", 38, WHITE_, MATH_FONT),
                      glyphs("≈ 440,000 km", 64, RED, MATH_FONT))
        line[1].next_to(line[0], RIGHT, buff=0.06).align_to(line[0], UP).shift(UP * 0.18)
        line[2].next_to(line[1], RIGHT, buff=0.3).align_to(line[0], DOWN)
        line.move_to([0, 0.35, 0])
        rule = Line([-3.2, -0.45, 0], [3.2, -0.45, 0]).set_stroke(RED, 3)
        self.win(VGroup(lit(line, WHITE_, 0.1, 0.12), rule), t0 + 0.2, END - 0.35, 0.6)
