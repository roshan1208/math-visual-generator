"""Why moving clocks run slow (time dilation), v2: the story-first cut.

One wide canvas; the camera travels from station to station (identity: "travelling", hard cuts only).
  HOME (0, 0)          two wristwatches / a person with muon streaks passing through / the finale
  SKY  x = 0, up       a 15 km atmosphere column above HOME (1.6 units per km): the muon's impossible trip
  RUN  (20, 9)         one lap vs a marathon
  CLOCK (16, 0) -> RULE (32, 0) -> MOVE (49, 0) -> WHY (66, 0) -> DERIVE (82, 0) -> SPEEDS (98, 0)
  TWIST (-24, 0)       split view: ground's story vs the muon's story
  GPS  (-44, 0)        satellite clock drift and a drifting map pin
Central device: the muon's survival glow, a strip beside the column whose brightness is exp(-d / range):
it dies within 660 m, then stretches x16 and still glows at the ground. Everything is a pure function of
the clock (redraws gated by time windows), so the parallel renderer can split anywhere.
"""
from __future__ import annotations

import numpy as np

from base import *

FW, FH = config.frame_width, config.frame_height
SHIP, HULL, FACE, CASE = ROSE, "#2A1830", "#1C1024", "#2E1D38"
MINT = LIME


def w(sec: str, word: str, k: int = 1) -> float:
    return cue(sec, word, k)


# ---------------- geometry ----------------
GROUND = -2.8
KM = 1.6
TOP = GROUND + 15 * KM                 # 21.2
MU = np.array([0.0, TOP - 0.45, 0.0])  # where the muon is born
D660 = 0.66 * KM
GAM_MU = 15.82
HOME = (0.0, 0.25)
WL, WR, WY, WRAD = -2.3, 2.3, 0.3, 1.55   # the two watches
RUNC = (20.0, 9.0)
CLK = (16.0, 0.15)
RULE_X = 32.0
MOVE_X = 49.0
WHY_X = 66.0
DER_X = 82.0
SPD_X = 98.0
TW_X = -24.0
GPS_X = -44.0
PERSON_Y = -1.95                       # the person stands on a small rise under the sky
SUS_X, SUS_Y = 3.4, 2.75               # the third suspect (the clock)


# ---------------- small drawing kit ----------------
_REF: dict = {}


def lab(s: str, h: float, color=INK, font=MATH_FONT) -> VMobject:
    """Cached glyph text scaled so a capital letter is h units tall."""
    if font not in _REF:
        _REF[font] = glyphs("H", 48, INK, font).height
    return glyphs(s, 48, color, font).scale(h / _REF[font])


def circ(c, r, color, op=1.0, stroke=0.0, scol=None, sop=1.0) -> Circle:
    m = Circle(radius=r, num_components=9 if r < 0.3 else 17).move_to([c[0], c[1], 0])
    m.set_fill(color, op).set_stroke(scol or color, stroke, opacity=sop)
    return m


def spark(c, color, r=0.08, a=1.0) -> VGroup:
    """A glowing point (photon, muon): cheap concentric discs, no halo stack."""
    if a <= 0.01:
        return VGroup()
    return VGroup(circ(c, r * 4.0, color, 0.06 * a), circ(c, r * 2.2, color, 0.16 * a),
                  circ(c, r, color, a), circ(c, r * 0.45, WHITE, 0.9 * a))


def line(a, b, color, width, op=1.0) -> Line:
    return Line([a[0], a[1], 0], [b[0], b[1], 0], stroke_color=color, stroke_width=width, stroke_opacity=op)


def path(pts, color, width, op=1.0) -> VMobject:
    m = VMobject(stroke_color=color, stroke_width=width, stroke_opacity=op, fill_opacity=0)
    m.set_points_as_corners([[p[0], p[1], 0] for p in pts])
    return m


def dashes(a, b, color, width, op=1.0, n=14) -> VMobject:
    a, b = np.array([a[0], a[1], 0.0]), np.array([b[0], b[1], 0.0])
    s = np.linspace(0, 1, 2 * n + 1)
    p = a + (b - a) * s[:, None]
    return segments(p[0:-1:2], p[1::2], stroke_color=color, stroke_width=width, stroke_opacity=op)


def rect(c, wd, ht, color, op=1.0, r=0.0, stroke=0.0, scol=None, sop=1.0) -> VMobject:
    m = RoundedRectangle(corner_radius=r, width=wd, height=ht) if r > 0 else Rectangle(width=wd, height=ht)
    return m.move_to([c[0], c[1], 0]).set_fill(color, op).set_stroke(scol or color, stroke, opacity=sop)


def dial(c, r, ang, color=INK, hand=AMBER, op=1.0, ghost=None) -> VGroup:
    """A small clock face; ang = hand angle (radians, clockwise from 12). ghost: a faint second hand angle."""
    g = VGroup(circ(c, r, FACE, 0.95 * op, 2.5, color, op))
    k = np.arange(12) * TAU / 12
    d = np.stack([np.sin(k), np.cos(k), 0 * k], 1)
    cc = np.array([c[0], c[1], 0])
    g.add(segments(cc + d * r * 0.78, cc + d * r * 0.92, stroke_color=color, stroke_width=2, stroke_opacity=0.7 * op))
    if ghost is not None:
        g.add(line(c, (c[0] + 0.72 * r * math.sin(ghost), c[1] + 0.72 * r * math.cos(ghost)), DIM, 3, 0.6 * op))
    g.add(line(c, (c[0] + 0.78 * r * math.sin(ang), c[1] + 0.78 * r * math.cos(ang)), hand, 4, op))
    g.add(circ(c, 0.06 * max(r, 0.6), hand, op))
    return g


def figure(x, y_feet, h, color, op=1.0, stroke=None) -> VGroup:
    """A simple standing person: head, rounded torso, legs."""
    head = circ((x, y_feet + 0.86 * h), 0.12 * h, color, op)
    body = RoundedRectangle(corner_radius=0.12 * h, width=0.36 * h, height=0.42 * h).move_to([x, y_feet + 0.53 * h, 0])
    body.set_fill(color, op).set_stroke(stroke or color, 1.5, opacity=op if stroke else 0)
    legs = VGroup(*[RoundedRectangle(corner_radius=0.05 * h, width=0.13 * h, height=0.36 * h)
                    .move_to([x + s * 0.09 * h, y_feet + 0.18 * h, 0]).set_fill(color, op).set_stroke(width=0) for s in (-1, 1)])
    return VGroup(legs, body, head)


def tickpos(t: float) -> float:
    """A wristwatch seconds count: a crisp step each second with a little overshoot."""
    k = math.floor(t)
    a = min(1.0, (t - k) / 0.14)
    return k + ease(a) + 0.18 * math.sin(PI * a) * (1 - a)


def gam(b: float) -> float:
    return 1 / math.sqrt(1 - b * b)


# ---------------- muon streaks (question, wonder, finale) ----------------
_TG = np.arange(0, 400, 0.01)


def _rate(t):
    a = np.clip((t - R(51.0)) / 0.9, 0, 1)
    b = np.clip((R(62.8) - t) / 1.0, 0, 1)
    sm = lambda x: x * x * (3 - 2 * x)
    return 1 - 0.88 * np.minimum(sm(a), sm(b))


_TAU = np.concatenate([[0], np.cumsum(_rate(_TG[:-1]) * 0.01)])


def tau(t: float) -> float:
    return float(np.interp(t, _TG, _TAU))


V_ST, Y_TOP, Y_BOT, L_ST = 15.0, 6.2, -4.8, 1.7


def _spawns():
    rng = np.random.default_rng(17)
    out = []
    # hook: one streak between the watches, passing watch height on "checking"
    tc = w("hook", "checking") + 0.15
    out.append((tc - (Y_TOP - WY) / V_ST, 0.05))
    for a, b in ((tau(w("question", "every") - 0.6), tau(R(63.6))), (tau(w("finale", "And", 2) - 0.8), tau(END + 1))):
        s, i = a, 0
        while s < b:
            s += rng.exponential(1 / 11.0)
            x = rng.uniform(-0.45, 0.45) if i % 4 == 0 else rng.uniform(-7.4, 7.4)
            out.append((s, x))
            i += 1
    return np.array(out)


SPAWN = _spawns()


# ---------------- the scene ----------------
class TimeDilation(BaseScene):
    def construct(self):
        self.init_stage()
        self.camera_plan()
        self.build_static()
        self.add_layers()
        self.sounds()
        self.run_to(END, step=2.0)
        self.finish_stage()

    # ================= camera =================
    def camera_plan(self):
        S, Wd = self.shot, rate_functions.ease_in_out_sine
        S(0.0, HOME, 1.12, dur=0.01)
        S(0.02, HOME, 1.3, dur=1.6, rate=rate_functions.ease_out_cubic)          # open moving in on the watches
        S(R(1.7), (0, 0.3), 1.42, dur=5.0, rate=Wd)
        S(w("hook", "But") - 0.1, (0, 0.6), 1.25, dur=1.2)
        S(w("hook", "Right", 2) - 0.2, (0, TOP - 1.4), 1.5, dur=3.2)             # tilt up the sky
        S(w("problem", "muons") - 0.4, (0, MU[1] - 0.3), 1.6, dur=1.0)           # a muon is born
        S(w("problem", "Then") - 0.3, (0, MU[1] - 0.7), 1.7, dur=1.0)
        S(w("impossible", "Even") - 0.2, (0, MU[1] - 0.6), 1.55, dur=1.2)
        S(w("impossible", "Not") - 0.3, (0, 9.4), 0.29, dur=1.8)                 # the whole 15 km
        S(w("impossible", "Six", 2) - 0.2, (-1.5, 15.5), 0.45, dur=1.2)
        S(w("impossible", "Like") - 0.25, RUNC, 1.0, dur=1.6)                    # one lap vs a marathon
        S(w("impossible", "finishing") - 0.2, (21.5, 8.6), 0.95, dur=1.0)
        S(w("question", "And") - 0.2, (0, 0.55), 1.2, dur=1.6)                  # a person, muons passing through
        S(w("wonder", "Think") - 0.1, (0, 0.75), 1.32, dur=6.0, rate=Wd)
        S(w("wonder", "So") - 0.1, (0, 1.0), 1.15, dur=1.0)
        S(w("turn", "time") - 0.35, (SUS_X, SUS_Y), 1.9, dur=0.45)              # ... time itself
        S(w("clock", "To") - 0.1, CLK, 1.12, dur=1.8)                            # the light clock
        S(w("clock", "Up") - 0.3, (CLK[0] + 0.6, CLK[1]), 1.25, dur=1.2)
        S(w("rule", "Now") - 0.2, (RULE_X + 0.4, 0.2), 1.12, dur=1.6)            # ball vs light
        S(w("moving", "So") - 0.2, (MOVE_X, 0.1), 0.92, dur=1.6)                 # the clock flies past
        S(w("moving", "So", 2) - 0.2, (MOVE_X + 1.0, 0.1), 0.98, dur=1.2)
        S(w("why", "Longer") - 0.2, (WHY_X, 0.1), 1.0, dur=1.5)                  # longer path, same speed
        S(w("why", "On", 2) - 0.2, (WHY_X + 2.4, 0.35), 1.3, dur=1.4)            # on the ship, nothing feels different
        S(w("derive", "How") - 0.2, (DER_X, 0.1), 1.0, dur=1.5)                  # the triangle
        S(w("speeds", "At") - 0.2, (SPD_X, 0.2), 1.0, dur=1.5)                   # the curve
        S(w("speeds", "closer") - 0.2, (SPD_X + 1.0, 3.3), 0.74, dur=2.4)        # ... it runs away, off the top
        S(w("back", "Now") - 0.25, (2.5, 16.0), 0.5, dur=0.01)                   # match cut: back to the sky
        S(w("back", "flies") - 0.2, (2.5, 15.2), 0.46, dur=1.4)
        S(w("reveal", "Enough") - 0.3, (0, 9.4), 0.29, dur=1.4)
        S(w("twist", "wait") + 0.1, (TW_X, 0.25), 1.0, dur=1.9)                  # two stories
        S(w("twist", "For") - 0.2, (TW_X + 1.2, 0.35), 1.12, dur=1.2)
        S(w("agree", "Two") - 0.15, (TW_X, 0.25), 1.0, dur=0.8)
        S(w("proof", "GPS") - 0.5, (GPS_X, 0.2), 1.0, dur=1.6)                   # satellites
        S(w("proof", "Left") - 0.2, (GPS_X + 0.4, 0.2), 1.06, dur=1.2)
        S(w("finale", "So") - 0.25, HOME, 1.3, dur=1.8)                          # home: the watches again
        S(w("finale", "never") - 0.2, (0.0, WY + 0.5), 1.5, dur=1.2)             # out of sync by a hair
        S(w("finale", "The", 2) - 0.2, HOME, 1.25, dur=1.4)
        S(w("finale", "And", 2) - 0.2, (0, 0.15), 1.0, dur=2.2)                  # pull out: the muons passing through
        S(END - 4.6, HOME, 1.12, dur=3.6, rate=Wd)                               # settle on the opening frame (loop)

        ring = dict(sparks=False, flash=False)
        self.hit(w("wonder", "Think"), (0, PERSON_Y + 3.15), ICE, 0.5, punch=False, **ring)
        self.hit(w("turn", "time"), (SUS_X, SUS_Y), AMBER, 0.8, sfx="impact", **ring)
        self.hit(w("back", "muon"), MU, AMBER, 3.0, sfx="chime", note="D6", **ring)
        self.hit(w("reveal", "thirty-five"), (-3.0, MU[1] - 6), AMBER, 3.4, sfx="impact", big=True, **ring)
        self.hit(w("agree", "Two"), (TW_X, 0.3), ICE, 1.2, sfx="chime", note="G5", **ring)
        self.hit(w("finale", "proof"), (0, WY), AMBER, 1.2, sfx="chime", note="G6", **ring)

    # ================= static pieces (built once, faded by the clock) =================
    def build_static(self):
        self.build_watches()
        self.build_sky()
        self.build_derive_text()

    def watch_parts(self) -> VGroup:
        parts = VGroup()
        for x in (WL, WR):
            c = np.array([x, WY, 0])
            strap = VGroup(*[rect((x, WY + s * (WRAD + 0.3)), 1.25, 0.62, CASE, 1, r=0.16, stroke=1.5, scol=AXIS) for s in (1, -1)])
            case = circ(c, WRAD * 1.1, CASE, 1, 4, DIM)
            face = circ(c, WRAD, FACE, 1, 1.5, AXIS)
            k = np.arange(60) * TAU / 60
            d = np.stack([np.sin(k), np.cos(k), 0 * k], 1)
            minor = segments(c + d * WRAD * 0.9, c + d * WRAD * 0.95, stroke_color=DIM, stroke_width=1.5)
            kk = np.arange(12) * TAU / 12
            dd = np.stack([np.sin(kk), np.cos(kk), 0 * kk], 1)
            major = segments(c + dd * WRAD * 0.8, c + dd * WRAD * 0.95, stroke_color=INK, stroke_width=4)
            nums = VGroup(*[lab(s, 0.2, INK).move_to(c + np.array([math.sin(a), math.cos(a), 0]) * WRAD * 0.64)
                            for s, a in (("12", 0), ("3", PI / 2), ("6", PI), ("9", 3 * PI / 2))])
            parts.add(VGroup(grounded(strap, (0.06, -0.1), 0.15, 0.45), lit(case, ICE, 0.25, 0.2), face, minor, major, nums))
        return parts

    def build_watches(self):
        self.win(self.watch_parts(), -1, w("hook", "Right", 2) + 2.6, fade=0.6)
        self.win(self.watch_parts(), w("finale", "So") - 0.6, None, fade=0.8)
        for x, word_, sec, txt in ((WL, "watch", "hook", "your watch"), (WR, "my", "hook", "my watch")):
            self.win(lab(txt, 0.17, DIM).move_to([x, WY - WRAD - 1.12, 0]), w(sec, word_), w("hook", "Right", 2) + 1.5, fade=0.4)
        for x, word_, txt in ((WL, "your", "your watch"), (WR, "mine", "my watch")):
            self.win(lab(txt, 0.17, DIM).move_to([x, WY - WRAD - 1.12, 0]), w("finale", word_), w("finale", "And", 2), fade=0.4)

    def sky_parts(self, wide_labels: bool) -> VGroup:
        # the atmosphere: a tall band of air, denser near the ground, with soft sides
        n = 24
        band = VGroup()
        for i in range(n):
            y0 = GROUND + (TOP - GROUND) * i / n
            a = 0.14 * (1 - i / n) ** 1.6 + 0.03
            for wd, k in ((12.0, 0.35), (8.0, 0.35), (4.6, 0.45)):
                band.add(rect((0, y0 + (TOP - GROUND) / n / 2), wd, (TOP - GROUND) / n + 0.01, ICE, a * k))
        rng = np.random.default_rng(5)
        st = VGroup(*[circ((rng.uniform(-24, 24), rng.uniform(TOP + 0.4, TOP + 9)), rng.uniform(0.02, 0.06), INK,
                           rng.uniform(0.25, 0.8)) for _ in range(110)])
        rim = VGroup(*[rect((0, TOP - hh / 2), 64.0, hh, col, op) for hh, col, op in
                       ((2.6, ICE, 0.035), (1.3, ICE, 0.05), (0.55, AMBER, 0.05), (0.22, ICE, 0.12))],
                     line((-32.0, TOP), (32.0, TOP), ICE, 2.5, 0.55))
        ticks = VGroup()
        for k in range(16):
            y = GROUND + k * KM
            L = 0.45 if k % 5 == 0 else 0.22
            ticks.add(line((2.4, y), (2.4 + L, y), DIM, 2 if k % 5 else 3))
        ruler = VGroup(line((2.4, GROUND), (2.4, TOP), DIM, 2.5), ticks)
        g = VGroup(st, band, rim, ruler)
        if wide_labels:
            g.add(VGroup(*[lab(s, 0.85, DIM).move_to([3.2 + 0.36 * len(s), GROUND + k * 5 * KM, 0])
                           for k, s in ((1, "5 km"), (2, "10 km"), (3, "15 km"))]))
        return g

    def build_sky(self):
        ground = VGroup(rect((0, GROUND - 2.5), 30, 5.0, "#0E0712", 1), line((-15, GROUND), (15, GROUND), AXIS, 2.5))
        t_up = w("hook", "Right", 2)
        self.add(ground)
        self.win(self.sky_parts(False), t_up - 0.3, w("question", "And") + 0.4, fade=1.0)
        self.win(lab("15 km", 0.24, DIM).move_to([3.3, TOP, 0]), t_up + 2.2, w("impossible", "Not") - 0.2)
        wide_in, wide_out = w("impossible", "Not"), w("impossible", "Like") + 0.4
        self.win(VGroup(*[lab(s, 0.85, DIM).move_to([3.2 + 0.36 * len(s), GROUND + k * 5 * KM, 0])
                          for k, s in ((1, "5 km"), (2, "10 km"), (3, "15 km"))]), wide_in, wide_out, fade=0.6)
        # the second visit (back / reveal): a fresh copy, cut in
        self.win(self.sky_parts(True), w("back", "Now") - 0.3, w("twist", "wait") + 1.2, fade=0.01)

    def build_derive_text(self):
        x0 = DER_X + 3.9
        tp = w("derive", "Pythagoras")
        e1 = [mt("(<i>ct</i>)²", 44, ICE), mt("=", 44, INK), mt("(<i>ct</i><sub>0</sub>)²", 44, INK), mt("+", 44, INK), mt("(<i>vt</i>)²", 44, SHIP)]
        row = VGroup(*e1).arrange(RIGHT, buff=0.2).move_to([x0, 0.9, 0])
        for k, m in enumerate(e1):
            self.win(m, tp + 0.18 * k, w("speeds", "At") + 0.4, fade=0.3)
        e2 = mt("<i>t</i>  =  <i>t</i><sub>0</sub> / √(1 – <i>v</i>²/<i>c</i>²)", 50, AMBER).move_to([x0, -0.5, 0])
        self.win(lit(e2, AMBER, 0.18, 0.3), w("derive", "rest", 2) - 0.1, w("speeds", "At") + 0.4, fade=0.4)
        sub = lab("slower by this factor", 0.17, DIM).move_to([x0, -1.35, 0])
        self.win(sub, w("derive", "rest", 2) + 0.6, w("speeds", "At") + 0.4, fade=0.4)
        f2 = mt("1 / √(1 – <i>v</i>²/<i>c</i>²)", 34, AMBER).move_to([SPD_X - 2.6, 2.65, 0])
        self.win(f2, w("speeds", "At") + 0.2, w("back", "Now") - 0.3, fade=0.4)

    # ================= clock-driven layers =================
    def add_layers(self):
        for fn in (self.lay_streaks_back, self.lay_person, self.lay_watches, self.lay_sky, self.lay_run, self.lay_suspects,
                   self.lay_clock, self.lay_rule, self.lay_move, self.lay_why, self.lay_derive, self.lay_speeds,
                   self.lay_twist, self.lay_gps, self.lay_streaks_front):
            self.add(redraw(fn))

    # ---- streaks ----
    def streaks(self, front: bool):
        t = self.t()
        a = max(gate(t, w("hook", "But"), w("hook", "But") + 0.1, R(12.0), R(12.5)),
                gate(t, w("question", "every") - 0.6, w("question", "every") - 0.2, R(63.0), R(64.0)),
                gate(t, w("finale", "And", 2) - 0.8, w("finale", "And", 2) - 0.3, END + 5, END + 6))
        g = VGroup()
        if a <= 0:
            return g
        tt = tau(t)
        yh = Y_TOP - V_ST * (tt - SPAWN[:, 0])
        sel = (yh > Y_BOT) & (yh < Y_TOP + 0.01) & (tt >= SPAWN[:, 0])
        # back layer: odd streaks (behind the person); front: even (through the person)
        idx = np.nonzero(sel)[0]
        idx = idx[(idx % 2 == 0) == front]
        if not len(idx):
            return g
        x, y = SPAWN[idx, 1], yh[idx]
        head = np.stack([x, y, 0 * x], 1)
        tail_f = np.stack([x, np.minimum(y + L_ST, Y_TOP), 0 * x], 1)
        tail_m = np.stack([x, np.minimum(y + 0.55 * L_ST, Y_TOP), 0 * x], 1)
        tail_s = np.stack([x, y + 0.16, 0 * x], 1)
        g.add(segments(head, tail_f, stroke_color=AMBER, stroke_width=14, stroke_opacity=0.07 * a))
        g.add(segments(head, tail_f, stroke_color=AMBER, stroke_width=3, stroke_opacity=0.3 * a))
        g.add(segments(head, tail_m, stroke_color=AMBER, stroke_width=4.5, stroke_opacity=0.55 * a))
        g.add(segments(head, tail_s, stroke_color=WHITE, stroke_width=4, stroke_opacity=0.9 * a))
        return g

    def lay_streaks_back(self):
        return self.streaks(False)

    def lay_streaks_front(self):
        return self.streaks(True).set_z_index(5)

    # ---- the watches (hook, finale) ----
    def lay_watches(self):
        t = self.t()
        g = VGroup()
        t_end = w("hook", "Right", 2) + 2.6
        tf = w("finale", "So") - 0.6
        a = gate(t, -1, 0, t_end - 0.6, t_end) if t < 100 else gate(t, tf, tf + 0.8, END + 5, END + 6)
        if a <= 0:
            return g
        lag = 0.0
        if t > 100:  # finale: my watch falls behind by a hair, and slows while "moving fast"
            td = w("finale", "don't")
            ts0, ts1 = w("finale", "faster"), w("finale", "time")
            lag = 0.35 * ease((t - td) / 1.2) + 0.45 * ease((t - ts0) / (ts1 - ts0))
        for x, lg in ((WL, 0.0), (WR, lag)):
            c = np.array([x, WY])
            ph = (t - lg) % 1.0
            if ph < 0.6:  # each tick sends a faint ring out of the watch
                k = ease(ph / 0.6)
                g.add(circ(c, WRAD * (1.12 + 0.35 * k), ICE, 0, 2.5, ICE, 0.35 * (1 - k) * a))
            s = 36 + tickpos(t - lg)
            mnt = 8 + s / 60
            hr = 10 + mnt / 60
            for ang, L, wd, col in ((hr * TAU / 12, 0.5, 7, INK), (mnt * TAU / 60, 0.78, 5, INK), (s * TAU / 60, 0.88, 2.5, AMBER)):
                d = np.array([math.sin(ang), math.cos(ang)])
                g.add(line(c - d * 0.14 * WRAD, c + d * L * WRAD, col, wd, a))
            g.add(circ(c, 0.07, AMBER, a), circ(c, 0.03, FACE, a))
        if t > 100:  # the hair-wide gap, marked
            tg = w("finale", "never")
            b = gate(t, tg, tg + 0.4, w("finale", "The", 2) - 0.1, w("finale", "The", 2) + 0.4) * a
            if b > 0:
                s1, s2 = 36 + tickpos(t), 36 + tickpos(t - lag)
                for x, s in ((WL, s1), (WR, s2)):
                    ang = s * TAU / 60
                    p = np.array([x + math.sin(ang) * WRAD * 0.98, WY + math.cos(ang) * WRAD * 0.98])
                    g.add(circ(p, 0.09, AMBER, 0.0, 3, AMBER, b))
                g.add(lab("out of sync", 0.17, AMBER).move_to([0, WY + WRAD + 0.35, 0]).set_opacity(b))
        return g

    # ---- the person under the sky (question, wonder) ----
    def lay_person(self):
        t = self.t()
        a = gate(t, w("question", "And") - 0.6, w("question", "And"), R(63.6), R(64.6))
        g = VGroup()
        if a <= 0:
            return g
        hill = Ellipse(width=16, height=1.9).move_to([0, PERSON_Y - 0.95, 0]).set_fill("#120914", a).set_stroke(AXIS, 2.5, opacity=a)
        g.add(hill)
        g.add(Ellipse(width=1.6, height=0.18).move_to([0, PERSON_Y + 0.02, 0]).set_fill(BLACK, 0.4 * a).set_stroke(width=0))
        g.add(figure(0, PERSON_Y, 2.5, AXIS, a, stroke=DIM))
        th = w("question", "How")
        q = gate(t, th - 0.05, th + 0.25, w("wonder", "They") - 0.3, w("wonder", "They") + 0.2) * a
        if q > 0:
            m = lab("?", 0.75, AMBER).move_to([0, PERSON_Y + 3.15 + 0.06 * math.sin(2.2 * t), 0]).set_opacity(q)
            g.add(m)
        return g

    # ---- the sky column: birth, death, range, reveal ----
    def lay_sky(self):
        t = self.t()
        g = VGroup()
        tb = w("problem", "muons")
        t_out1 = w("impossible", "Like") + 0.6
        b0, b1 = w("back", "Now") - 0.3, w("twist", "wait") + 1.2
        if not (w("problem", "cosmic") - 0.5 < t < t_out1 or b0 < t < b1):
            return g
        # a steady drizzle of faint cosmic-ray strikes along the top of the air
        rng = np.random.default_rng(int(t / 0.45))
        for j in range(2):
            k0 = math.floor(t / 0.45) - j
            r2 = np.random.default_rng(1000 + k0)
            xs_, t_s = r2.uniform(-11, 11), k0 * 0.45 + r2.uniform(0, 0.45)
            age = t - t_s
            if 0 < age < 0.9 and abs(xs_) > 0.8:
                p_ = ease(age / 0.35)
                A_, B_ = np.array([xs_ + 2.2, TOP + 3.0]), np.array([xs_, TOP])
                h_ = A_ + (B_ - A_) * p_
                fo = 1 - ease((age - 0.35) / 0.55)
                g.add(line(A_ + (h_ - A_) * 0.4, h_, ICE, 2, 0.35 * fo))
                if age > 0.35:
                    rr = 0.1 + 0.5 * ease((age - 0.35) / 0.55)
                    g.add(circ(B_, rr, ICE, 0, 2, ICE, 0.4 * fo))
        if t < t_out1:
            # cosmic ray strikes the top of the air
            tc0, tc1 = w("problem", "cosmic"), w("problem", "smash") + 0.2
            if tc0 < t < tc1 + 1.6:
                p = ease((t - tc0) / (tc1 - tc0))
                A, B = np.array([6.0, TOP + 4.0]), np.array([0.15, TOP - 0.1])
                h = A + (B - A) * p
                op = 1 - ease((t - tc1) / 1.2)
                g.add(line(A + (h - A) * 0.55, h, ICE, 3, 0.6 * op), spark(h, ICE, 0.07, op))
                if t > tc1:
                    r = 0.2 + 1.4 * ease((t - tc1) / 0.8)
                    g.add(circ(B, r, ICE, 0, 3, ICE, 0.8 * (1 - ease((t - tc1) / 0.8))))
            # a small shower; the muon among the fragments
            ts = w("problem", "create")
            if ts < t < tb + 3:
                for k, (dx, dy) in enumerate(((-1.3, -0.9), (1.1, -1.2), (-0.5, -1.5), (1.6, -0.5), (-1.7, -0.3))):
                    p = ease((t - ts - 0.08 * k) / 1.2)
                    op = 0.8 * (1 - ease((t - ts - 0.6) / 1.4))
                    if p > 0 and op > 0:
                        P = np.array([0.15 + dx * p, TOP - 0.1 + dy * p])
                        g.add(line(np.array([0.15, TOP - 0.1]) + (P - np.array([0.15, TOP - 0.1])) * 0.6, P, DIM, 2, op))
            # the muon: born, lives 2.2 us, gone after ~660 m
            g0, g1 = w("problem", "Then"), w("problem", "gone") + 0.45
            if tb - 0.1 < t < g1 + 0.3:
                p = ease((t - g0) / (g1 - g0))
                op = min(ease((t - tb + 0.1) / 0.3), 1 - ease((p - 0.7) / 0.3))
                pos = MU + DOWN * D660 * p
                g.add(spark(pos, AMBER, 0.13, op))
                if t > g1 - 0.1:
                    r = 0.1 + 0.6 * ease((t - g1 + 0.1) / 0.4)
                    g.add(circ(pos, r, AMBER, 0, 2, AMBER, 0.7 * (1 - ease((t - g1 + 0.1) / 0.4))))
            # its lifetime bar
            tl = w("problem", "muon", 1)
            la = gate(t, tl, tl + 0.3, w("impossible", "Not") - 0.4, w("impossible", "Not"))
            if la > 0:
                left = 1 - ease((t - g0) / (g1 - g0))
                bx, by = -2.4, MU[1] + 0.05
                g.add(rect((bx, by), 2.0, 0.2, AXIS, la, r=0.08))
                if left > 0.01:
                    g.add(rect((bx - 1.0 + left, by), 2.0 * left, 0.2, AMBER, la, r=0.08))
                g.add(lab("lifetime  2.2 µs", 0.17, INK).move_to([bx, by + 0.38, 0]).set_opacity(la))
            # even at light speed: 660 m (a dashed replay with a bracket)
            te = w("impossible", "Even")
            ra = gate(t, te, te + 0.3, t_out1 - 0.8, t_out1)
            if ra > 0:
                p = ease((t - w("impossible", "fly")) / 1.4)
                if t > te:
                    g.add(spark(MU + DOWN * D660 * p, ICE, 0.07, ra * (1 - ease((p - 0.85) / 0.15)) if p < 1 else 0))
                g.add(dashes(MU, MU + DOWN * D660 * p, ICE, 3, ra, 6))
                tn = w("impossible", "six")
                ba = gate(t, tn - 0.1, tn + 0.3, w("impossible", "Not") - 0.3, w("impossible", "Not")) * ra
                if ba > 0:
                    x = -0.55
                    g.add(line((x, MU[1]), (x, MU[1] - D660), INK, 2.5, ba), line((x, MU[1]), (x + 0.15, MU[1]), INK, 2.5, ba),
                          line((x, MU[1] - D660), (x + 0.15, MU[1] - D660), INK, 2.5, ba))
                    g.add(lab("660 m", 0.22, INK).move_to([x - 0.65, MU[1] - D660 / 2, 0]).set_opacity(ba))
                # wide: the sliver it can cover vs the 15 km it must
                tw_ = w("impossible", "Not")
                wa = gate(t, tw_ + 0.6, tw_ + 1.2, t_out1 - 0.8, t_out1)
                if wa > 0:
                    g.add(dashes(MU + DOWN * D660, (0, GROUND + 0.1), DIM, 6, 0.8 * wa, 30))
                    g.add(lab("needs 15 km", 0.9, DIM).move_to([-8.2, 9.0, 0]).set_opacity(wa))
                    s6 = w("impossible", "Six", 2)
                    sa = gate(t, s6 - 0.1, s6 + 0.3, t_out1 - 0.8, t_out1)
                    if sa > 0:
                        pulse = 0.75 + 0.25 * math.sin(6 * (t - s6))
                        g.add(rect((0, MU[1] - D660 / 2), 1.0, D660, AMBER, 0.85 * sa * pulse))
                        g.add(rect((0, MU[1] - D660 / 2), 2.4, D660 + 1.2, AMBER, 0.12 * sa * pulse))
                        g.add(lab("660 m", 1.0, AMBER).move_to([-5.6, MU[1] - 0.6, 0]).set_opacity(sa))
                        g.add(line((-3.4, MU[1] - 0.6), (-1.0, MU[1] - D660 / 2), AMBER, 4, sa))
            return g
        # ---- second visit: the muon, its survival glow, x16, the ground ----
        tm = w("back", "muon")
        t35 = w("reveal", "thirty-five")
        tf0, tf1 = w("reveal", "Enough") - 0.1, w("reveal", "ground") + 0.05
        twist = w("twist", "wait")
        fa = 1 - ease((t - twist - 0.4) / 0.8)
        stretch = ease((t - t35 + 0.1) / 1.4)
        L = D660 * (1 + (GAM_MU - 1) * stretch)
        # survival glow: brightness exp(-d / L) down the column
        n = 60
        ys = np.linspace(MU[1], GROUND, n + 1)
        d = MU[1] - ys
        op = np.exp(-d / L)
        x = -3.0
        for i in range(n):
            if op[i] > 0.012:
                yy, hh = (ys[i] + ys[i + 1]) / 2, ys[i] - ys[i + 1] + 0.005
                g.add(rect((x, yy), 3.4, hh, AMBER, 0.12 * op[i] * fa), rect((x, yy), 1.7, hh, AMBER, 0.85 * op[i] * fa))
        g.add(line((x - 1.0, MU[1]), (x + 1.0, MU[1]), AMBER, 5, fa))
        # the lifetime counter
        val = 2.2 + (34.8 - 2.2) * ease((t - t35 + 0.05) / 1.2)
        txt = f"{val:.1f} µs" if val < 10 else f"{val:.0f} µs"
        ca = fa * ease((t - (w("back", "Now") + 0.2)) / 0.4)
        g.add(lab(txt, 1.5 if val < 30 else 1.8, AMBER if val > 30 else INK).move_to([-7.8, MU[1] - 2.2, 0]).set_opacity(ca))
        g.add(lab("lifetime", 0.75, DIM).move_to([-7.8, MU[1] - 0.2, 0]).set_opacity(ca))
        # its speed, and its clock running x16 slow
        tv = w("back", "ninety-nine")
        va = gate(t, tv, tv + 0.4, tf0, tf0 + 0.4) * fa
        if va > 0:
            g.add(lab("99.8% of c", 1.0, INK).move_to([11.6, MU[1] - 0.6, 0]).set_opacity(va))
        tk = w("back", "So")
        ka = gate(t, tk - 0.1, tk + 0.4, tf0, tf0 + 0.4) * fa
        if ka > 0:
            c = (11.6, MU[1] - 4.4)
            g.add(dial(c, 1.8, (t - tk) * TAU / 16 * 1.5, INK, AMBER, ka, ghost=(t - tk) * TAU * 1.5))
            t16 = w("back", "sixteen")
            g.add(lab("16 × slower", 0.9, AMBER).move_to([11.6, MU[1] - 7.1, 0]).set_opacity(ka * ease((t - t16) / 0.4)))
        # over ten kilometres
        t10 = w("reveal", "ten")
        ta = gate(t, t10 - 0.1, t10 + 0.3, twist, twist + 0.5)
        if ta > 0:
            y10 = MU[1] - 10.4 * KM
            g.add(line((x - 2.2, MU[1]), (x - 2.2, y10), INK, 4, ta), line((x - 2.2, y10), (x - 1.6, y10), INK, 4, ta))
            g.add(lab("over 10 km", 1.0, INK).move_to([x - 6.0, y10 + 0.2, 0]).set_opacity(ta))
        # the muon itself, and its flight to the ground
        p = ease((t - tf0) / (tf1 - tf0)) if t > tf0 else 0.0
        pos = MU + DOWN * (MU[1] - GROUND - 0.15) * p
        ma = ease((t - w("back", "Now")) / 0.4) * fa
        if 0 < p < 1:
            g.add(line(pos, pos + UP * min(4.0, (MU[1] - GROUND) * p), AMBER, 6, 0.35 * ma))
        g.add(spark(pos, AMBER, 0.22, ma))
        if t > tf1:
            r = 0.4 + 5 * ease((t - tf1) / 0.8)
            g.add(circ((0, GROUND), r, AMBER, 0, 5, AMBER, (1 - ease((t - tf1) / 0.8)) * fa))
        return g

    # ---- one lap vs a marathon ----
    def lay_run(self):
        t = self.t()
        t0, t1 = w("impossible", "Like") - 0.4, w("question", "And") + 0.6
        a = gate(t, t0, t0 + 0.5, t1 - 0.6, t1)
        g = VGroup()
        if a <= 0:
            return g
        cx, cy = RUNC[0] - 2.6, RUNC[1] + 1.15
        g.add(Ellipse(width=6.6, height=3.4).move_to([cx, cy, 0]).set_fill("#3A1E33", 0.5 * a).set_stroke(SHIP, 22, opacity=0.4 * a))
        g.add(Ellipse(width=6.6, height=3.4).move_to([cx, cy, 0]).set_fill(opacity=0).set_stroke(INK, 1.5, opacity=0.45 * a))
        g.add(Ellipse(width=5.6, height=2.5).move_to([cx, cy, 0]).set_fill("#1F3A33", 0.55 * a).set_stroke(MINT, 1.5, opacity=0.35 * a))
        l0, l1 = w("impossible", "run", 1), w("impossible", "lap") + 0.5
        p = ease((t - l0) / (l1 - l0))
        ang = -PI / 2 - TAU * p
        rp = np.array([cx + 3.3 * math.cos(ang), cy + 1.7 * math.sin(ang) - 0.2])
        if t > w("impossible", "one"):
            g.add(lab("one lap", 0.34, INK).move_to([cx, cy, 0]).set_opacity(a * ease((t - w("impossible", "one")) / 0.3)))
        # the marathon road
        ry, rx0, rx1 = RUNC[1] - 1.9, RUNC[0] - 5.9, RUNC[0] + 6.4
        tf = w("impossible", "finishing")
        rp_ = ease((t - tf + 0.2) / 1.2)
        g.add(dashes((rx0, ry), (rx1, ry), DIM, 2, 0.35 * a * (1 - rp_), 30))
        if rp_ > 0:
            xe = rx0 + (rx1 - rx0) * rp_
            g.add(line((rx0, ry), (xe, ry), AXIS, 10, a), dashes((rx0, ry), (xe, ry), DIM, 2, a, int(30 * rp_) + 1))
            lap = (rx1 - rx0) * 0.4 / 42.2
            g.add(line((rx0, ry), (rx0 + lap, ry), AMBER, 10, a))
            if rp_ > 0.95:
                fx = rx1
                g.add(line((fx, ry), (fx, ry + 1.0), INK, 3, a))
                for i in range(3):
                    for j in range(2):
                        g.add(rect((fx + 0.12 + 0.2 * i, ry + 0.9 - 0.2 * j), 0.2, 0.2, INK if (i + j) % 2 == 0 else BG, a))
                g.add(lab("marathon, 42 km", 0.3, INK).move_to([fx - 1.4, ry - 0.6, 0]).set_opacity(a * ease((t - tf - 0.9) / 0.4)))
            # the runner: one lap, then stuck at the start of the road
            rp = np.array([rx0 + lap, ry]) if t > tf + 0.3 else rp
            if t > tf + 0.3:
                g.add(lab("one lap", 0.26, AMBER).move_to([rx0 + 0.55, ry - 0.6, 0]).set_opacity(a))
        g.add(figure(rp[0], rp[1] + 0.05, 0.8, MINT, a))
        return g

    # ---- wonder: the three suspects ----
    def lay_suspects(self):
        t = self.t()
        g = VGroup()
        t_end = w("clock", "To") + 0.6
        if not (w("wonder", "They") - 0.3 < t < t_end):
            return g
        y = SUS_Y
        fade_all = 1 - ease((t - w("clock", "To") + 0.2) / 0.6)
        dim_ = 1 - 0.7 * ease((t - w("turn", "what")) / 0.5)
        # 1: the lifetime (fixed)
        a1 = ease((t - w("wonder", "They")) / 0.4) * fade_all * dim_
        if a1 > 0:
            g.add(rect((-SUS_X, y), 2.2, 0.3, AMBER, a1, r=0.1), rect((-SUS_X, y), 2.6, 0.7, AMBER, 0.08 * a1, r=0.2))
            g.add(line((-SUS_X - 1.2, y - 0.35), (-SUS_X - 1.2, y + 0.35), INK, 4, a1),
                  line((-SUS_X + 1.2, y - 0.35), (-SUS_X + 1.2, y + 0.35), INK, 4, a1))
            g.add(lab("2.2 µs, fixed", 0.22, INK).move_to([-SUS_X, y - 0.7, 0]).set_opacity(a1))
        # 2: the speed limit
        a2 = ease((t - w("wonder", "Nothing")) / 0.4) * fade_all * dim_
        if a2 > 0:
            push = 0.1 * math.sin(5 * t)
            g.add(Arrow([-1.1, y, 0], [0.55 + push, y, 0], buff=0, stroke_width=7, color=ICE, max_tip_length_to_length_ratio=0.3).set_opacity(a2))
            g.add(line((0.75, y - 0.5), (0.75, y + 0.5), INK, 5, a2))
            g.add(lab("c", 0.3, ICE, MATH_FONT).move_to([0.75, y + 0.75, 0]).set_opacity(a2))
            g.add(lab("nothing faster", 0.22, INK).move_to([0, y - 0.7, 0]).set_opacity(a2))
        # 3: the clock, which gives
        a3 = ease((t - w("wonder", "something")) / 0.4) * fade_all
        if a3 > 0:
            tg = w("wonder", "give")
            wob = 0.25 * math.sin(16 * (t - tg)) * math.exp(-2.5 * (t - tg)) if t > tg else 0.0
            tt = w("turn", "time")
            slow = 1 - 0.85 * ease((t - tt) / 0.6)
            sx = 1 + 0.25 * ease((t - tt) / 0.5) * (1 - ease((t - tt - 1.0) / 1.5))
            dl = dial((SUS_X, y), 0.6, (t * 2.0) * slow + wob * 3, INK, AMBER, a3)
            dl.rotate(wob, about_point=[SUS_X, y, 0]).stretch(sx, 0, about_point=[SUS_X, y, 0])
            g.add(dl)
            ta = gate(t, tt - 0.05, tt + 0.3, t_end - 0.8, t_end - 0.3)
            if ta > 0:
                g.add(lab("time", 0.3, AMBER).move_to([SUS_X, y - 0.95, 0]).set_opacity(ta))
            else:
                g.add(lab("?", 0.3, AMBER).move_to([SUS_X, y - 0.95, 0]).set_opacity(a3 * ease((t - tg) / 0.3)))
        return g

    # ---- the light clock ----
    def light_clock(self, cx, cy, H, wd, frac, op=1.0, mir=(1.0, 1.0), photon=1.0, trail=0.0) -> VGroup:
        """Two mirrors H apart; frac in [0, 1] is the photon's height between them."""
        g = VGroup()
        for k, yy in enumerate((cy - H / 2, cy + H / 2)):
            m = mir[k] * op
            if m > 0:
                g.add(rect((cx, yy + (-0.08 if k == 0 else 0.08)), wd + 0.25, 0.42, ICE, 0.07 * m, r=0.15))
                g.add(rect((cx, yy + (-0.06 if k == 0 else 0.06)), wd, 0.12, INK, m, r=0.05))
        if trail > 0:
            g.add(line((cx, cy - H / 2), (cx, cy + H / 2), ICE, 2, 0.22 * trail * op))
        if photon > 0:
            g.add(spark((cx, cy - H / 2 + 0.12 + (H - 0.24) * frac), ICE, 0.08, photon * op))
        return g

    def lay_clock(self):
        t = self.t()
        t0, t1 = w("clock", "To") - 0.4, w("rule", "Now") + 1.2
        a = gate(t, t0, t0 + 0.6, t1 - 0.6, t1)
        g = VGroup()
        if a <= 0:
            return g
        cx, cy = CLK
        H = 3.6
        tfl = w("clock", "flash")
        m1 = ease((t - w("clock", "two") + 0.1) / 0.35)
        m2 = ease((t - w("clock", "mirrors") + 0.1) / 0.35)
        ph = ease((t - tfl) / 0.25)
        u0, u1, b1 = w("clock", "Up"), w("clock", "and", 1) + 0.0, w("clock", "back") + 0.55
        P = 1.5
        if t < u0:
            frac = 0.0
        elif t < u1:
            frac = ease((t - u0) / (u1 - u0))
        elif t < b1:
            frac = 1 - ease((t - u1) / (b1 - u1))
        else:
            s = ((t - b1) / P) % 1
            frac = 1 - abs(1 - 2 * s)
        # blueprint first (dashed outline), then the housing on "build"
        bp = a * (1 - 0.6 * ease((t - w("clock", "two")) / 0.6))
        x0, x1, y0, y1 = cx - 1.7, cx + 1.7, cy - H / 2 - 0.45, cy + H / 2 + 0.45
        bd = ease((t - t0 - 0.2) / 1.4)
        if bd > 0:
            for Pa, Qa in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
                Qp = (Pa[0] + (Qa[0] - Pa[0]) * bd, Pa[1] + (Qa[1] - Pa[1]) * bd)
                g.add(dashes(Pa, Qp, ICE, 3, 0.8 * bp, 9))
            g.add(dashes((cx, y0 + 0.2), (cx, y0 + 0.2 + (y1 - y0 - 0.4) * bd), DIM, 1.5, 0.5 * bp, 12))
        hb = ease((t - w("clock", "build")) / 0.8) * a
        if hb > 0:
            g.add(rect((cx, y0 - 0.12), 3.6 * hb, 0.3, CASE, hb, r=0.1, stroke=2, scol=DIM, sop=hb))
            for sx in (-1, 1):
                g.add(line((cx + sx * 1.55, y0), (cx + sx * 1.55, y0 + (y1 - y0) * hb), DIM, 4, hb))
            g.add(rect((cx, cy), 3.1, H + 0.6, ICE, 0.05 * hb, r=0.1))
        g.add(self.light_clock(cx, cy, H, 2.6, frac, a, (m1, m2), ph, trail=ease((t - u0) / 0.5)))
        if tfl < t < tfl + 0.6:
            r = 0.1 + 0.8 * ease((t - tfl) / 0.6)
            g.add(circ((cx, cy - H / 2 + 0.12), r, ICE, 0, 3, ICE, a * (1 - ease((t - tfl) / 0.6))))
        tt = w("clock", "one")
        if t > tt:
            n = 1 + int(max(0.0, t - b1) // P)
            pop_ = 1 + 0.25 * bump(t, b1 + (n - 1) * P if n > 1 else tt, 0.3)
            g.add(lab(str(n), 1.2 * pop_, AMBER).move_to([cx + 3.3, cy + 0.25, 0]).set_opacity(a))
            g.add(lab("ticks", 0.3, DIM).move_to([cx + 3.3, cy - 1.0, 0]).set_opacity(a))
        return g

    # ---- the rule: a ball adds speeds, light does not ----
    def train(self, x, y, op, light=False) -> VGroup:
        g = VGroup()
        g.add(rect((x, y + 0.05), 2.9, 1.1, HULL, op, r=0.24, stroke=3.5, scol=SHIP, sop=op))
        g.add(rect((x, y - 0.38), 2.9, 0.12, SHIP, 0.7 * op))
        for k in range(4):
            g.add(rect((x - 0.99 + 0.66 * k, y + 0.2), 0.44, 0.38, INK, 0.8 * op, r=0.06))
        for k in (-0.9, 0.9):
            g.add(circ((x + k, y - 0.55), 0.17, DIM, op, 2, INK, 0.5 * op))
        if light:
            g.add(circ((x + 1.5, y), 0.11, ICE, op), circ((x + 1.5, y), 0.3, ICE, 0.15 * op))
        return g

    def lay_rule(self):
        t = self.t()
        t0, t1 = w("rule", "Now") - 0.4, w("moving", "So") + 1.2
        a = gate(t, t0, t0 + 0.6, t1 - 0.6, t1)
        g = VGroup()
        if a <= 0:
            return g
        X = RULE_X
        v, u, c = 0.45, 0.6, 1.9
        ytop, ybot = 1.55, -1.35
        for y in (ytop, ybot):
            g.add(line((X - 8, y - 0.72), (X + 8, y - 0.72), AXIS, 3, a))
        # top lane: the ball
        top_a = a * (1 - 0.6 * ease((t - w("rule", "But")) / 0.5))
        tth = w("rule", "Throw")
        xt = X - 3.6 + v * (t - tth)
        g.add(self.train(xt, ytop, top_a))
        tb = w("rule", "ball") + 0.2
        if t > tb and xt + 1.45 + u * (t - tb) < X + 6.6:
            xb = xt + 1.45 + u * (t - tb)
            g.add(circ((xb, ytop + 0.05), 0.17, MINT, top_a))
            if t > w("rule", "forward"):
                aa = top_a * ease((t - w("rule", "forward")) / 0.3)
                g.add(Arrow([xt - 0.6, ytop + 0.85, 0], [xt - 0.6 + 1.1 * v * 1.6, ytop + 0.85, 0], buff=0, stroke_width=4, color=SHIP,
                            max_tip_length_to_length_ratio=0.3).set_opacity(aa))
                g.add(lab("v", 0.3, SHIP).move_to([xt - 0.85, ytop + 0.85, 0]).set_opacity(aa))
                g.add(Arrow([xb - 0.1, ytop + 0.5, 0], [xb - 0.1 + u * 1.6, ytop + 0.5, 0], buff=0, stroke_width=4, color=MINT,
                            max_tip_length_to_length_ratio=0.3).set_opacity(aa))
                g.add(lab("u", 0.3, MINT).move_to([xb - 0.35, ytop + 0.5, 0]).set_opacity(aa))
            ta = w("rule", "adds")
            if t > ta - 0.2:
                aa = top_a * ease((t - ta + 0.2) / 0.3)
                g.add(lab("v + u", 0.4, AMBER).move_to([min(xb + 0.2, X + 5.2), ytop + 1.15, 0]).set_opacity(aa))
        # bottom lane: the light, from a train and from a lamp on the ground
        tl = w("rule", "From")
        xb_ = X - 1.3 - 1.35 + v * (t - tl)      # train front at the lamp (X - 1.3) on "From"
        ba = a * ease((t - w("rule", "But") + 0.6) / 0.5)
        if ba > 0:
            lamp_x = X - 1.3
            g.add(line((lamp_x, ybot - 0.72), (lamp_x, ybot - 0.1), DIM, 4, ba), circ((lamp_x, ybot - 0.05), 0.12, ICE, ba),
                  circ((lamp_x, ybot - 0.05), 0.32, ICE, 0.15 * ba))
            g.add(self.train(xb_, ybot + 0.25, ba, light=True))
            if t > tl:
                # a pulse every 1.1 s from both sources; the first pair (emitted together) stays side by side
                for k in range(int((t - tl) / 1.1) + 1):
                    te_ = tl + 1.1 * k
                    xt_e = X - 1.3 + v * (te_ - tl)          # the train front when it fired
                    for x_e, yy in ((xt_e, ybot + 0.25), (lamp_x, ybot - 0.05)):
                        xf = x_e + c * (t - te_)
                        if xf < X + 7.2:
                            op = ba * (1.0 if k == 0 else 0.45)
                            g.add(line((max(x_e, xf - 1.4), yy), (xf, yy), ICE, 3, 0.4 * op), spark((xf, yy), ICE, 0.08 if k == 0 else 0.05, op))
                ts = w("rule", "same")
                if t > w("rule", "always"):
                    la = ba * ease((t - w("rule", "always")) / 0.4)
                    g.add(lab("c", 0.36, ICE).move_to([X + 5.9, ybot + 0.62, 0]).set_opacity(la))
                    g.add(lab("c", 0.36, ICE).move_to([X + 5.9, ybot - 0.42, 0]).set_opacity(la))
                if t > ts:
                    sa = ba * ease((t - ts) / 0.4)
                    g.add(lab("always c", 0.42, ICE).move_to([X + 4.6, ybot + 1.3, 0]).set_opacity(sa))
                te = w("rule", "Every")
                if t > te:
                    ea = ba * ease((t - te) / 0.4)
                    for k in range(5):
                        kk = ease((t - te - 0.15 * k) / 0.25)
                        if kk > 0:
                            cxk = X + 3.6 + 0.5 * k
                            g.add(path([(cxk - 0.13, ybot + 1.75), (cxk - 0.03, ybot + 1.63), (cxk + 0.15, ybot + 1.9)], MINT, 4, ea * kk))
        return g

    # ---- the ship flies past: the slanted path ----
    def ship(self, x, y, op, Wd=3.0, Hd=4.0, flame=0.0, t=0.0) -> VGroup:
        g = VGroup()
        if flame > 0:
            fl = 0.7 + 0.25 * math.sin(23 * t) + 0.1 * math.sin(41 * t)
            g.add(Polygon([x - Wd / 2, y + 0.6, 0], [x - Wd / 2 - 1.1 * fl, y, 0], [x - Wd / 2, y - 0.6, 0])
                  .set_fill(AMBER, 0.55 * op * flame).set_stroke(width=0))
            g.add(Polygon([x - Wd / 2, y + 0.3, 0], [x - Wd / 2 - 0.6 * fl, y, 0], [x - Wd / 2, y - 0.3, 0])
                  .set_fill(WHITE, 0.6 * op * flame).set_stroke(width=0))
        g.add(Polygon([x + Wd / 2 - 0.05, y + Hd * 0.32, 0], [x + Wd / 2 + 1.0, y, 0], [x + Wd / 2 - 0.05, y - Hd * 0.32, 0])
              .set_fill(SHIP, 0.85 * op).set_stroke(width=0))
        g.add(rect((x, y), Wd, Hd, HULL, 0.92 * op, r=0.35, stroke=3, scol=SHIP, sop=op))
        return g

    def lay_move(self):
        t = self.t()
        t0, t1 = w("moving", "So") - 0.4, w("why", "Longer") + 1.0
        a = gate(t, t0, t0 + 0.6, t1 - 0.6, t1)
        g = VGroup()
        if a <= 0:
            return g
        X = MOVE_X
        H, yc = 3.0, 0.25
        tstart = w("moving", "While")
        half = 1.9
        vz = (H - 0.24) / half                     # photon's vertical speed (world)
        v = 0.75 * vz                              # beta = 0.6 -> vertical share 0.8
        xs = lambda tt: X - 5.6 + v * (tt - tstart)
        # ground and the observer
        gy = -2.35
        g.add(line((X - 9, gy), (X + 9, gy), AXIS, 3, a))
        posts = np.arange(X - 9, X + 9.1, 1.5)
        g.add(segments(np.stack([posts, posts * 0 + gy, posts * 0], 1), np.stack([posts, posts * 0 + gy + 0.18, posts * 0], 1),
                       stroke_color=DIM, stroke_width=2, stroke_opacity=a))
        oa = a * (0.55 + 0.45 * ease((t - w("moving", "where")) / 0.4))
        g.add(figure(X + 0.2, gy, 1.0, MINT, oa))
        xsh = xs(t)
        g.add(self.ship(xsh, yc, a, 2.4, 3.9, flame=1.0, t=t))
        # photon: rests until "While", then bounces; the world path is traced behind it
        if t < tstart:
            frac = 0.0
        else:
            s = (t - tstart) / half
            frac = 1 - abs(1 - (s % 2))
        g.add(self.light_clock(xsh, yc, H, 1.9, frac, a, trail=0.6))
        if t > tstart:
            n = int((t - tstart) / half)
            pts = [(xs(tstart + k * half), yc - H / 2 + 0.12 + (H - 0.24) * (k % 2)) for k in range(n + 1)]
            pts.append((xsh, yc - H / 2 + 0.12 + (H - 0.24) * frac))
            ts = w("moving", "slant")
            hi = 1 + 1.2 * ease((t - ts) / 0.4)
            g.add(path(pts, ICE, 10, 0.12 * a * hi), path(pts, ICE, 3.5, 0.85 * a))
            # the mirror moves forward
            tm = w("moving", "moves")
            ma = gate(t, tm - 0.2, tm + 0.2, tm + 1.4, tm + 1.9) * a
            if ma > 0:
                g.add(Arrow([xsh - 0.2, yc + H / 2 + 0.45, 0], [xsh + 1.2, yc + H / 2 + 0.45, 0], buff=0, stroke_width=4, color=SHIP,
                            max_tip_length_to_length_ratio=0.3).set_opacity(ma))
            tl = w("moving", "longer")
            la = ease((t - tl) / 0.4) * a
            if la > 0 and len(pts) > 2:
                g.add(lab("longer path", 0.34, ICE).move_to([(pts[0][0] + pts[1][0]) / 2 - 0.9, yc + 0.3, 0]).set_opacity(la))
        return g

    # ---- why: longer path, same speed, every tick takes longer ----
    def lay_why(self):
        t = self.t()
        t0, t1 = w("why", "Longer") - 0.4, w("derive", "How") + 1.0
        a = gate(t, t0, t0 + 0.6, t1 - 0.6, t1)
        g = VGroup()
        if a <= 0:
            return g
        X = WHY_X
        # 1) the two paths, side by side, raced at the same speed
        t_c = w("why", "The")
        pa = gate(t, t0, t0 + 0.6, t_c - 0.6, t_c) * a
        if pa > 0:
            y0, H, base = -1.4, 3.2, 2.4
            A1, B1 = np.array([X - 2.5, y0]), np.array([X - 2.5, y0 + H])
            A2, B2 = np.array([X + 0.6, y0]), np.array([X + 0.6 + base, y0 + H])
            L1, L2 = H, math.hypot(base, H)
            for P_, Q_, col in ((A1, B1, MINT), (A2, B2, ICE)):
                g.add(line(P_, Q_, col, 14, 0.12 * pa), line(P_, Q_, col, 5, pa))
            for mx in (A1, B1, A2, B2):
                g.add(rect((mx[0], mx[1] + (-0.1 if mx[1] < 0 else 0.1)), 1.4, 0.12, INK, 0.8 * pa, r=0.05))
            g.add(lab("at rest", 0.3, MINT).move_to([X - 2.5, y0 - 0.45, 0]).set_opacity(pa))
            g.add(lab("moving", 0.3, ICE).move_to([X + 0.6 + base / 2, y0 - 0.45, 0]).set_opacity(pa))
            tr = w("why", "Same")
            cspeed = 1.8
            if t > tr:
                d = cspeed * (t - tr)
                g.add(spark(A1 + (B1 - A1) * min(1, d / L1), MINT, 0.12, pa))
                g.add(spark(A2 + (B2 - A2) * min(1, d / L2), ICE, 0.12, pa))
                if d > L1:
                    g.add(lab("tick", 0.3, MINT).move_to([X - 2.5, y0 + H + 0.4, 0]).set_opacity(pa * ease((d - L1) / 0.4)))
                if d > L2:
                    g.add(lab("tick", 0.3, ICE).move_to([B2[0], y0 + H + 0.4, 0]).set_opacity(pa * ease((d - L2) / 0.4)))
                    g.add(lab("later", 0.28, AMBER).move_to([B2[0] + 0.75, y0 + H + 0.4, 0]).set_opacity(pa * ease((d - L2) / 0.4)))
        # 2) a ground clock and a ship clock, ticking out of step
        ca = ease((t - t_c + 0.3) / 0.6) * a
        if ca <= 0:
            return g
        H = 2.6
        P0, P1 = 1.2, 1.5
        tc = t_c
        def fr(P):
            s = max(0.0, t - tc) / P
            return 1 - abs(1 - 2 * (s % 1)), int(s)
        f0, n0 = fr(P0)
        f1, n1 = fr(P1)
        gx, sx, yc = X - 4.4, X + 1.6, 0.35
        g.add(line((gx - 1.6, yc - H / 2 - 0.25), (gx + 2.3, yc - H / 2 - 0.25), AXIS, 3, ca))
        g.add(self.light_clock(gx, yc, H, 1.7, f0, ca, trail=0.5))
        g.add(lab(str(n0), 0.7, MINT).move_to([gx, yc - H / 2 - 0.8, 0]).set_opacity(ca))
        g.add(lab("on the ground", 0.26, DIM).move_to([gx, yc + H / 2 + 0.5, 0]).set_opacity(ca))
        # the ship (motion streaks around it)
        sh = VGroup()
        rng = np.random.default_rng(3)
        for k in range(9):
            yy = yc - 2.2 + 4.4 * rng.random()
            ph = (t * 3.2 + rng.random() * 6) % 6
            x0 = sx + 4.0 - ph * 1.6
            sh.add(line((x0, yy), (x0 + 1.0, yy), DIM, 2, 0.35 * ca))
        g.add(sh)
        g.add(self.ship(sx + 0.8, yc, ca, 4.6, 3.9, flame=ease((t - w("why", "engines")) / 0.3), t=t * (P0 / P1)))
        g.add(self.light_clock(sx, yc, H, 1.5, f1, ca, trail=0.5))
        g.add(lab(str(n1), 0.7, SHIP).move_to([sx, yc - H / 2 - 0.8, 0]).set_opacity(ca))
        g.add(lab("on the ship", 0.26, DIM).move_to([sx + 0.8, yc + H / 2 + 0.5, 0]).set_opacity(ca))
        # on board: heart and thoughts, at the ship's slower pace; a ground heart for comparison
        th = w("why", "heartbeats")
        ha = ease((t - th + 0.2) / 0.3) * ca
        if ha > 0:
            for (hx, hy, per, col) in ((gx + 1.5, yc + 0.6, 0.8, MINT), (sx + 1.9, yc + 0.7, 1.0, AMBER)):
                beat = 1 + 0.35 * math.exp(-((t - th) % per) / 0.12)
                g.add(lab("♥", 0.32 * beat, col, "Segoe UI Symbol").move_to([hx, hy, 0]).set_opacity(ha))
        tt = w("why", "thoughts")
        ta = ease((t - tt + 0.1) / 0.3) * ca
        if ta > 0:
            k = int(((t - tt) / 1.0) % 4)
            for i in range(3):
                g.add(circ((sx + 1.55 + 0.32 * i, yc - 0.55), 0.08, INK, ta * (1.0 if i < k else 0.25)))
        return g

    # ---- derive: the tick is a right triangle ----
    def lay_derive(self):
        t = self.t()
        t0, t1 = w("derive", "How") - 0.4, w("speeds", "At") + 0.8
        a = gate(t, t0, t0 + 0.6, t1 - 0.6, t1)
        g = VGroup()
        if a <= 0:
            return g
        X = DER_X
        A, B, C = np.array([X - 5.4, -1.9]), np.array([X - 2.4, -1.9]), np.array([X - 2.4, 2.1])
        # ghost of the ship's mirrors at the start and the end of the tick
        ga = ease((t - t0 - 0.5) / 0.6) * a
        if ga > 0:
            for (mx, my) in ((A[0], A[1]), (A[0], C[1]), (C[0], A[1]), (C[0], C[1])):
                g.add(rect((mx, my), 1.3, 0.1, INK, 0.35 * ga, r=0.04))
            g.add(dashes((A[0], A[1]), (A[0], C[1]), DIM, 2, 0.5 * ga, 10))
            zz = [(A[0] - 3.0, C[1]), tuple(A), tuple(C), (C[0] + 3.0, A[1])]
            g.add(path(zz, ICE, 3, 0.35 * ga * (1 - 0.6 * ease((t - w("derive", "triangle")) / 0.5))))
            q = (t - t0 - 0.5) / 1.6 % 1
            g.add(spark((A[0] + (C[0] - A[0]) * q, A[1] + (C[1] - A[1]) * q), ICE, 0.08, ga * gate(t, t0, t0 + 0.5, w("derive", "triangle") - 0.4, w("derive", "triangle"))))
        def seg(P, Q, t_a, col, label, lp, word_t):
            p = ease((t - t_a) / 0.7)
            if p > 0:
                E = P + (Q - P) * p
                g.add(line(P, E, col, 10, 0.12 * a), line(P, E, col, 4.5, a))
            la = ease((t - word_t) / 0.35) * a
            if la > 0:
                g.add(mt(label, 52, col).move_to([lp[0], lp[1], 0]).set_opacity(la))
        seg(A, C, w("derive", "triangle") - 0.2, ICE, "<i>ct</i>", (X - 4.5, 0.55), w("derive", "slanted"))
        seg(A, B, w("derive", "ship's"), SHIP, "<i>vt</i>", (X - 3.9, -2.45), w("derive", "motion"))
        seg(B, C, w("derive", "tick", 2) - 0.1, INK, "<i>ct</i><sub>0</sub>", (X - 1.7, 0.1), w("derive", "rest", 1))
        if t > w("derive", "height"):
            ra = ease((t - w("derive", "height")) / 0.3) * a
            g.add(path([(B[0] - 0.3, B[1]), (B[0] - 0.3, B[1] + 0.3), (B[0], B[1] + 0.3)], INK, 2, ra))
        # the photon runs the long side, once, on "long side"
        tl = w("derive", "long")
        if t > tl:  # the photon keeps running the long side, the ship keeps sliding along the bottom
            p = ((t - tl) / 1.8) % 1
            g.add(spark(A + (C - A) * ease(p), ICE, 0.1, a * gate(p, 0, 0.08, 0.9, 1.0)))
        if t > w("derive", "motion"):
            p = ((t - w("derive", "motion")) / 1.8) % 1
            g.add(spark(A + (B - A) * ease(p), SHIP, 0.08, a * gate(p, 0, 0.08, 0.9, 1.0)))
        if t > w("derive", "height"):
            p = ((t - w("derive", "height")) / 1.8) % 1
            g.add(spark(B + (C - B) * ease(p), INK, 0.07, a * gate(p, 0, 0.08, 0.9, 1.0)))
        return g

    # ---- speeds: the slow-down factor runs away near c ----
    def lay_speeds(self):
        t = self.t()
        t0, t1 = w("speeds", "At") - 0.4, w("back", "Now") - 0.3
        a = gate(t, t0, t0 + 0.6, t1 - 0.05, t1)
        g = VGroup()
        if a <= 0:
            return g
        X0, Y0, XW, YK = SPD_X - 4.6, -2.2, 9.2, 0.714
        px = lambda b: X0 + XW * b
        py = lambda gm: Y0 + (gm - 1) * YK
        g.add(line((X0, Y0), (X0 + XW + 0.4, Y0), DIM, 3, a), line((X0, Y0), (X0, py(8.2)), DIM, 3, a))
        g.add(dashes((px(1), Y0), (px(1), py(24)), ICE, 2.5, 0.6 * a, 40))
        g.add(lab("c", 0.3, ICE).move_to([px(1), Y0 - 0.4, 0]).set_opacity(a))
        g.add(lab("speed", 0.26, DIM).move_to([X0 + XW / 2, Y0 - 0.45, 0]).set_opacity(a))
        for gm in (2, 4, 6, 8):
            g.add(lab(f"×{gm}", 0.24, DIM).move_to([X0 - 0.55, py(gm), 0]).set_opacity(a))
        # how far the curve has been drawn
        keys = [(w("speeds", "At", 1) - 0.1, 0.0), (w("speeds", "half") + 0.4, 0.5), (w("speeds", "At", 2), 0.5),
                (w("speeds", "ninety") + 0.4, 0.9), (w("speeds", "At", 3), 0.9), (w("speeds", "ninety-nine") + 0.6, 0.99),
                (w("speeds", "closer"), 0.99), (w("speeds", "away") + 0.4, 0.9992)]
        bt = 0.0
        for (ta, ba), (tb, bb) in zip(keys, keys[1:]):
            if t >= ta:
                bt = ba + (bb - ba) * ease((t - ta) / max(tb - ta, 1e-3))
        if bt > 0.002:
            q = np.linspace(0, 1, 160)
            bs = 1 - (1 - q * bt) if bt < 0.95 else np.concatenate([np.linspace(0, 0.95, 80), 1 - np.geomspace(0.05, 1 - bt, 80)])
            pts = [(px(b), py(gam(b))) for b in bs]
            g.add(path(pts, AMBER, 12, 0.12 * a), path(pts, AMBER, 4.5, a))
            g.add(spark(pts[-1], AMBER, 0.08 * (1 + 0.35 * math.sin(5 * t)), a))
            q = ((t - t0) / 2.4) % 1  # a glint travelling up the drawn curve
            g.add(spark(pts[int(q * (len(pts) - 1))], WHITE, 0.06, a * 0.8 * gate(q, 0, 0.1, 0.85, 1.0)))
        for b, word_, k, txt in ((0.5, "fifteen", 1, "×1.15"), (0.9, "twice", 1, "×2.3"), (0.99, "seven", 1, "×7")):
            tw_ = w("speeds", word_, k)
            ma = ease((t - tw_ + 0.15) / 0.35) * a
            if ma > 0:
                P = (px(b), py(gam(b)))
                g.add(dashes((P[0], Y0), P, DIM, 2, 0.7 * ma, 8), circ(P, 0.1, INK, ma, 3, AMBER, ma))
                g.add(lab(f"{int(b * 100)}%", 0.24, INK).move_to([P[0], Y0 - 0.85, 0]).set_opacity(ma))
                g.add(lab(txt, 0.4, AMBER).move_to([P[0] - 0.9, P[1] + 0.35, 0]).set_opacity(ma))
        return g

    # ---- twist / agree: two stories, one answer ----
    def lay_twist(self):
        t = self.t()
        t0, t1 = w("twist", "wait"), w("proof", "GPS") + 0.6
        a = gate(t, t0 + 0.2, t0 + 0.9, t1 - 0.6, t1)
        g = VGroup()
        if a <= 0:
            return g
        X = TW_X
        gy, top = -2.4, 2.45
        LX, RX = X - 3.7, X + 3.7
        my0 = top - 0.1
        g.add(line((X, -2.9), (X, 3.7), DIM, 2, 0.45 * a))
        tr = w("twist", "From")
        ra = ease((t - tr + 0.2) / 0.5) * a
        g.add(lab("seen from the ground", 0.26, DIM).move_to([LX, 3.4, 0]).set_opacity(a))
        tgo, tgd = w("agree", "both") - 0.1, w("agree", "ground") + 0.05
        u = (t - tgo) / (tgd - tgo)
        go = 0.0 if u <= 0 else (1.0 if u >= 1 else u)

        def air(x, y_lo, y_hi, op, squash=1.0):
            n = 12
            for i in range(n):
                y0 = y_lo + (y_hi - y_lo) * i / n
                dens = (0.13 * (1 - i / n) ** 1.6 + 0.03) * squash
                for wd, k in ((3.4, 0.4), (2.2, 0.6)):
                    g.add(rect((x, y0 + (y_hi - y_lo) / n / 2), wd, (y_hi - y_lo) / n + 0.01, ICE, min(0.5, dens * k) * op))

        def ground(x, y, op):
            g.add(rect((x, y - 1.6), 6.6, 3.2, "#120914", op), line((x - 3.3, y), (x + 3.3, y), MINT, 3, 0.7 * op))

        # left: tall air, a slow clock, the muon falls the full 15 km
        air(LX, gy, top, a)
        ground(LX, gy, a)
        my = my0 - (my0 - gy - 0.12) * go
        if 0 < go < 1:
            g.add(line((LX, my), (LX, min(top, my + 1.6)), AMBER, 6, 0.35 * a))
        g.add(spark((LX, my), AMBER, 0.12, a))
        lo = gate(t, w("agree", "One") - 0.1, w("agree", "One") + 0.3, w("agree", "or") - 0.1, w("agree", "or") + 0.4)
        dc = (LX - 2.3, 1.2)
        g.add(dial(dc, 0.62, (t - t0) * TAU / 8, INK, AMBER, a))
        if lo > 0:
            g.add(circ(dc, 0.9, AMBER, 0, 5, AMBER, lo * a))
        g.add(lab("slow clock", 0.24, AMBER).move_to([dc[0], dc[1] - 0.95, 0]).set_opacity(a))
        g.add(line((LX + 1.85, gy), (LX + 1.85, my0), DIM, 2.5, a))
        g.add(lab("15 km", 0.28, INK).move_to([LX + 2.65, (gy + my0) / 2, 0]).set_opacity(a))
        # right: the muon's view. Its clock is normal; the ground rushes up, and the air is squashed thin
        if ra > 0:
            g.add(lab("seen by the muon", 0.26, DIM).move_to([RX, 3.4, 0]).set_opacity(ra))
            s0, s1 = w("twist", "shrinks") - 0.2, w("twist", "one") + 0.2
            sq = ease((t - s0) / (s1 - s0))
            squashed = my0 - 0.95 * (my0 - gy) / 15
            gt = gy + (squashed - gy) * sq + (my0 - 0.12 - squashed) * go
            air(RX, gt, my0 + 0.1, ra, 1 + 4 * sq)
            ground(RX, gt, ra)
            g.add(spark((RX, my0), AMBER, 0.12, ra))
            dc2 = (RX + 2.3, 1.2)
            g.add(dial(dc2, 0.62, (t - t0) * TAU / 1.2, INK, AMBER, ra))
            tn = w("twist", "normal")
            g.add(lab("normal clock", 0.24, MINT).move_to([dc2[0], dc2[1] - 0.95, 0]).set_opacity(ra * ease((t - tn) / 0.4)))
            ro = gate(t, w("agree", "road") - 0.1, w("agree", "road") + 0.3, w("agree", "And") - 0.1, w("agree", "And") + 0.4)
            if ro > 0:
                g.add(rect((RX, (gt + my0) / 2), 3.6, my0 - gt + 0.5, AMBER, 0.0, r=0.15, stroke=5, scol=AMBER, sop=ro * ra))
            xl = RX - 1.85
            if my0 - gt > 0.05:
                g.add(line((xl, gt), (xl, my0), DIM, 2.5, ra))
            km = 15 - (15 - 0.95) * sq
            ttxt = "15 km" if sq < 0.02 else (f"{km:.0f} km" if km > 1.5 else "0.95 km")
            ly = (gt + my0) / 2 if sq < 0.9 else my0 + 0.45
            g.add(lab(ttxt, 0.28, AMBER if sq > 0.98 else INK).move_to([xl - 0.8, ly, 0]).set_opacity(ra))
            q = gate(t, w("twist", "So", 1), w("twist", "So", 1) + 0.3, w("twist", "For") - 0.2, w("twist", "For") + 0.2)
            if q > 0:
                g.add(lab("?", 0.6, AMBER).move_to([RX, 0.4, 0]).set_opacity(q * ra))
        # arrival, together
        if t > tgd:
            k = ease((t - tgd) / 0.8)
            for x, y in ((LX, gy), (RX, my0)):
                g.add(circ((x, y), 0.3 + 1.6 * k, AMBER, 0, 5, AMBER, (1 - k) * a))
        return g

    # ---- GPS: a satellite clock drifts, a map pin drifts ----
    def lay_gps(self):
        t = self.t()
        t0, t1 = w("proof", "And") - 0.5, w("finale", "So") + 1.0
        a = gate(t, t0, t0 + 0.6, t1 - 0.8, t1)
        g = VGroup()
        if a <= 0:
            return g
        X = GPS_X
        E, Re, Ro = np.array([X - 3.0, 0.05]), 1.6, 2.6
        # earth
        g.add(circ(E, Re * 1.25, MINT, 0.06 * a), circ(E, Re, interpolate_color(ManimColor(BG), ManimColor(MINT), 0.28), a, 2.5, MINT, a))
        for k in (-0.5, 0.0, 0.5):
            g.add(Ellipse(width=2 * Re * math.sqrt(1 - k * k), height=0.35 * Re).move_to([E[0], E[1] + k * Re, 0])
                  .set_fill(opacity=0).set_stroke(MINT, 1.2, opacity=0.35 * a))
        sp = (t - t0) * 0.42
        for k in range(3):
            ph = (sp + k * TAU / 3) % TAU
            if ph < PI:
                g.add(Ellipse(width=2 * Re * abs(math.cos(ph)) + 0.01, height=2 * Re).move_to([E[0], E[1], 0])
                      .set_fill(opacity=0).set_stroke(MINT, 1.2, opacity=0.35 * a))
        orb = Circle(radius=Ro).move_to([E[0], E[1], 0]).set_fill(opacity=0).set_stroke(DIM, 1.5, opacity=0.5 * a)
        g.add(orb)
        tg = w("proof", "GPS")
        sa = ease((t - tg + 0.3) / 0.5) * a
        th = PI / 2 + 0.55 - 0.32 * (t - tg)
        S = E + Ro * np.array([math.cos(th), math.sin(th)])
        if sa > 0:
            g.add(rect(S, 0.34, 0.34, INK, sa, r=0.05))
            for s in (-1, 1):
                g.add(rect(S + np.array([s * 0.5, 0]), 0.5, 0.2, ICE, sa))
            g.add(dial(S + np.array([0.0, 0.62]), 0.26, (t - tg) * TAU / 1.3, INK, AMBER, sa))
        # the drift counter
        tc = w("proof", "clocks")
        ca = ease((t - tc) / 0.4) * a
        if ca > 0:
            v = 7.2 * ease((t - w("proof", "seven") + 0.2) / 1.6)
            g.add(lab(f"–{v:.1f} µs", 0.46, AMBER).move_to([E[0] + 0.2, 3.3, 0]).set_opacity(ca))
            g.add(lab("satellite clock, each day", 0.22, DIM).move_to([E[0] + 0.2, 2.65, 0]).set_opacity(ca))
        # the map
        tm = w("proof", "Left")
        ma = ease((t - tm + 0.2) / 0.5) * a
        if ma > 0:
            M = np.array([X + 3.5, 0.3])
            g.add(rect(M, 5.0, 4.0, "#24152C", ma, r=0.2, stroke=2, scol=AXIS, sop=ma))
            xs = M[0] + np.array([-1.7, -0.6, 0.5, 1.6])
            ys = M[1] + np.array([-1.3, -0.4, 0.5, 1.4])
            g.add(segments(np.stack([xs, xs * 0 + M[1] - 1.9, xs * 0], 1), np.stack([xs, xs * 0 + M[1] + 1.9, xs * 0], 1),
                           stroke_color=AXIS, stroke_width=5, stroke_opacity=ma))
            g.add(segments(np.stack([ys * 0 + M[0] - 2.4, ys, ys * 0], 1), np.stack([ys * 0 + M[0] + 2.4, ys, ys * 0], 1),
                           stroke_color=AXIS, stroke_width=5, stroke_opacity=ma))
            g.add(path([(M[0] - 2.4, M[1] + 1.0), (M[0] - 1.0, M[1] + 0.7), (M[0] + 0.3, M[1] + 1.2), (M[0] + 2.4, M[1] + 0.9)], ICE, 6, 0.4 * ma))
            true_p = M + np.array([-0.6, -0.4])
            d0, d1 = w("proof", "add"), w("proof", "day", 2) + 0.2
            c0, c1 = w("proof", "correct") - 0.1, w("proof", "it", 1) + 0.6
            drift = ease((t - d0) / (d1 - d0)) * (1 - ease((t - c0) / (c1 - c0)))
            off = np.array([1.75, 1.45]) * drift
            pin = true_p + off
            g.add(circ(true_p, 0.12, MINT, 0, 3, MINT, ma))
            if drift > 0.02:
                g.add(dashes(true_p, pin, AMBER, 3, ma, 8))
            g.add(Polygon([pin[0] - 0.18, pin[1] + 0.4, 0], [pin[0] + 0.18, pin[1] + 0.4, 0], [pin[0], pin[1], 0]).set_fill(AMBER, ma).set_stroke(width=0))
            g.add(circ((pin[0], pin[1] + 0.48), 0.22, AMBER, ma), circ((pin[0], pin[1] + 0.48), 0.08, BG, ma))
            ka = gate(t, w("proof", "two") - 0.1, w("proof", "two") + 0.3, c0, c0 + 0.4) * ma
            if ka > 0:
                g.add(lab("about 2 km off", 0.3, AMBER).move_to([M[0] + 0.9, M[1] - 1.45, 0]).set_opacity(ka))
            if t > c1 - 0.3:
                k = ease((t - c1 + 0.3) / 0.8)
                g.add(circ(true_p, 0.2 + 0.9 * k, MINT, 0, 4, MINT, (1 - k) * ma))
                g.add(lab("corrected", 0.3, MINT).move_to([M[0] + 0.9, M[1] - 1.45, 0]).set_opacity(ma * ease((t - c1 + 0.3) / 0.4)))
        return g

    # ================= sound =================
    def sounds(self):
        S = self.sfx
        for k in range(1, 11):  # the watches tick together
            S("tick", at=float(k), note="G5", soft=True)
        S("whoosh", at=w("hook", "Right", 2) + 0.6)
        S("whoosh", at=w("problem", "smash"))
        S("pop", at=w("problem", "muons"))
        S("thud", at=w("problem", "gone") + 0.45)
        S("whoosh", at=w("impossible", "Not") + 0.3)
        S("chime", at=w("impossible", "Six", 2), note="D5")
        S("whoosh", at=w("impossible", "Like") + 0.4)
        S("tick", at=w("impossible", "lap") + 0.5, note="E6")
        S("whoosh", at=w("question", "And") + 0.5)
        S("pop", at=w("question", "How"))
        S("tick", at=w("wonder", "They"), note="D5", soft=True)
        S("tick", at=w("wonder", "Nothing"), note="D5", soft=True)
        S("tick", at=w("wonder", "something"), note="D5", soft=True)
        S("whoosh", at=w("clock", "To") + 0.5)
        S("pop", at=w("clock", "flash"))
        S("click", at=w("clock", "two"))
        S("click", at=w("clock", "mirrors"))
        S("tick", at=w("clock", "and", 1), note="G6")
        S("tick", at=w("clock", "back") + 0.55, note="D6")
        S("chime", at=w("clock", "one"), note="G5")
        S("whoosh", at=w("rule", "Now") + 0.5)
        S("pop", at=w("rule", "ball") + 0.2)
        S("chime", at=w("rule", "same"), note="D6")
        S("whoosh", at=w("moving", "So") + 0.5)
        S("whoosh", at=w("moving", "fly"), dur=0.9)
        S("whoosh", at=w("why", "Longer") + 0.4)
        S("tick", at=w("why", "Same") + 3.2 / 1.8, note="G6")
        S("tick", at=w("why", "Same") + 4.0 / 1.8, note="D6")
        S("whoosh", at=w("derive", "How") + 0.4)
        S("click", at=w("derive", "slanted"))
        S("click", at=w("derive", "motion"))
        S("click", at=w("derive", "rest", 1))
        S("chime", at=w("derive", "rest", 2), note="G5")
        S("whoosh", at=w("speeds", "At") + 0.4)
        for wd in ("fifteen", "twice", "seven"):
            S("tick", at=w("speeds", wd), note="E6")
        S("riser", at=w("speeds", "closer"), dur=2.4)
        S("riser", at=w("reveal", "become") - 1.2, dur=1.4)
        S("whoosh", at=w("reveal", "Enough"), dur=0.9)
        S("impact", at=w("reveal", "ground") + 0.05)
        S("whoosh", at=w("twist", "wait") + 0.6)
        S("riser", at=w("twist", "shrinks") - 0.2, dur=3.8)
        S("impact", at=w("agree", "ground") + 0.05, big=True)
        S("whoosh", at=w("proof", "GPS"))
        S("chime", at=w("proof", "correct") + 0.6, note="D6")
        S("whoosh", at=w("finale", "So") + 0.3, dur=1.2)
        tf = w("finale", "So")
        for k in range(int(tf) + 2, int(END)):
            S("tick", at=float(k), note="G5", soft=True)
