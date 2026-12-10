"""Every planet fits between the Earth and the Moon: a true-scale world.

The whole video is one world at one scale (13.2 units = Earth + the Moon's farthest gap + Moon); the frame
camera does the storytelling: Earth close-up -> the real gap -> each planet's slot -> back to Earth.
Central device: an elastic tape measure from Earth's surface to the Moon, stretching as the Moon swings,
filling amber as planets land. Everything that appears on a cue is clock-driven (win / redraw), so render
chunks starting mid-video draw exactly what a full render would.
"""
from __future__ import annotations

import numpy as np

from base import *

# ---------------- true scale ----------------
EARTH_D, MOON_D = 12742.0, 3474.8
AVG, PER, APO = 384400.0, 363300.0, 405500.0           # Moon centre distance, km
S = 13.2 / (EARTH_D + APO - EARTH_D / 2 - MOON_D / 2 + MOON_D)  # units per km
X0, Y0 = -6.6, 0.1
XE = X0 + EARTH_D * S / 2                               # Earth centre
G0 = X0 + EARTH_D * S                                   # Earth's surface: the gap starts here
MR = MOON_D * S / 2


def moon_x(dist: float) -> float:
    return XE + dist * S


PL = [("Mercury", 4879, "#A39486"), ("Venus", 12104, "#E6C793"), ("Mars", 6779, "#C8643B"),
      ("Jupiter", 139822, "#D9B48A"), ("Saturn", 116464, "#E3CC93"), ("Uranus", 50724, "#A9D6D2"),
      ("Neptune", 49244, "#5D80C4")]
SLOT, _c = {}, G0
for _n, _d, _ in PL:
    SLOT[_n] = np.array([_c + _d * S / 2, Y0, 0.0])
    _c += _d * S
N_RIGHT = _c                                            # Neptune's right edge, all seven in
SPARE_C = (N_RIGHT + moon_x(APO) - MR) / 2
GAP_AVG = AVG - EARTH_D / 2 - MOON_D / 2
F_OPEN = np.array([XE + 0.36, Y0 + 0.02, 0.0])          # the opening / closing frame
TB = np.array([XE + 0.62, Y0 + 0.05, 0.0])              # where "the picture" puts the Moon
Q, QY = 0.34, 3.02                                      # the queue: planets waiting, shrunk, along the top
TAPE_Y = -2.45


def ease(x: float) -> float:
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def gate(t, a, b, c, d) -> float:
    if t <= a or t >= d:
        return 0.0
    return ease((t - a) / (b - a)) if t < b else (ease((d - t) / (d - c)) if t > c else 1.0)


# ---------------- planets (built once at unit radius, then scaled) ----------------
def blob(cx, cy, r, rng, n=9) -> VMobject:
    a = np.sort(rng.uniform(0, TAU, n))
    rr = r * rng.uniform(0.65, 1.15, n)
    pts = [np.array([cx + q * np.cos(t), cy + q * np.sin(t), 0]) for t, q in zip(a, rr)]
    m = VMobject()
    m.set_points_smoothly(pts + [pts[0]])
    return m


def body(d_km: float, color, bands=(), extras=(), shade=0.55) -> VGroup:
    disc = Circle(radius=1, fill_color=color, fill_opacity=1, stroke_width=0)
    parts = [Circle(radius=k, fill_color=color, fill_opacity=o, stroke_width=0) for k, o in ((1.05, 0.05), (1.022, 0.09))]
    parts.append(disc)
    for a, b, c in bands:
        r = Rectangle(width=2.4, height=b - a).move_to([0, (a + b) / 2, 0])
        parts.append(Intersection(disc, r, fill_color=c, fill_opacity=0.9, stroke_width=0))
    for e in extras:
        parts.append(Intersection(disc, e, fill_color=e.get_fill_color(), fill_opacity=e.get_fill_opacity(), stroke_width=0))
    for r in (0.8, 0.55, 0.32):  # a soft highlight toward the Sun (upper left)
        o = (1 - r) * 0.75
        parts.append(Circle(radius=r, fill_color=WHITE, fill_opacity=0.05, stroke_width=0).move_to([-0.8 * o, 0.6 * o, 0]))
    for (dx, dy, k), op in (((-0.5, 0.3, 1.08), shade * 0.55), ((-0.36, 0.22, 1.04), shade * 0.4),
                            ((-0.22, 0.13, 1.0), shade * 0.3), ((-0.1, 0.06, 0.98), shade * 0.2)):
        parts.append(Difference(disc, Circle(radius=k).shift([dx, dy, 0]), fill_color="#050302", fill_opacity=op, stroke_width=0))
    return VGroup(*parts).scale(d_km * S / 2)


def earth() -> VGroup:
    rng = np.random.default_rng(3)
    land = [blob(x, y, r, rng).set_fill("#6F8A4E", 1) for x, y, r in ((-0.35, 0.3, 0.38), (0.3, -0.25, 0.3), (0.15, 0.55, 0.2), (-0.2, -0.5, 0.22))]
    cloud = [blob(x, y, r, rng, 7).set_fill(WHITE, 0.32) for x, y, r in ((0.1, 0.05, 0.25), (-0.5, -0.15, 0.16), (0.45, 0.4, 0.14))]
    return body(EARTH_D, "#2F5F8F", extras=land + cloud, shade=0.6)


def moon() -> VGroup:
    cr = [Circle(radius=r, fill_color="#9E968C", fill_opacity=0.7).move_to([x, y, 0])
          for x, y, r in ((-0.3, 0.25, 0.22), (0.25, -0.3, 0.16), (0.35, 0.4, 0.1))]
    return body(MOON_D, "#D2CAC0", extras=cr)


def planet(name: str) -> VGroup:
    d, c = next((d, c) for n, d, c in PL if n == name)
    if name == "Jupiter":
        spot = Ellipse(width=0.28, height=0.15, fill_color="#B5523B", fill_opacity=0.95).move_to([0.32, -0.27, 0])
        return body(d, c, [(0.55, 0.75, "#B98A5E"), (0.25, 0.4, "#C79A6B"), (-0.05, 0.12, "#EAD8BA"),
                           (-0.38, -0.18, "#B07A52"), (-0.68, -0.52, "#C9A27A")], [spot])
    if name == "Saturn":
        b = body(d, c, [(0.3, 0.45, "#CDB27A"), (-0.1, 0.05, "#D7BE86"), (-0.45, -0.3, "#C4A56E")])
        ring = VGroup(Annulus(inner_radius=1.24, outer_radius=1.95, fill_color="#D8C08A", fill_opacity=0.55, stroke_width=0),
                      Annulus(inner_radius=2.02, outer_radius=2.27, fill_color="#CDB583", fill_opacity=0.4, stroke_width=0))
        ring.stretch(0.26, 1)
        low = Rectangle(width=5, height=1).move_to([0, -0.5, 0])
        front = VGroup(*[Intersection(r, low, fill_color=r.get_fill_color(), fill_opacity=r.get_fill_opacity(), stroke_width=0) for r in ring])
        for g in (ring, front):
            g.rotate(0.22).scale(d * S / 2)
        return VGroup(ring, b, front)
    if name == "Mars":
        return body(d, c, extras=[Ellipse(width=0.5, height=0.2, fill_color=WHITE, fill_opacity=0.8).move_to([0, 0.95, 0])])
    if name == "Neptune":
        return body(d, c, [(0.1, 0.22, "#4C6DAE"), (-0.5, -0.4, "#6E90D0")],
                    [Ellipse(width=0.26, height=0.13, fill_color="#2E4A85", fill_opacity=0.9).move_to([-0.25, -0.2, 0])])
    if name == "Uranus":
        return body(d, c, [(0.2, 0.3, "#B9E0DC")])
    return body(d, c)


def stars() -> VGroup:
    rng = np.random.default_rng(11)
    g = VGroup()
    for n, rad, col, op in ((140, 0.012, INK, 0.35), (60, 0.018, ICE, 0.55), (18, 0.026, WHITE, 0.8)):
        pts = []
        for _ in range(n):
            p = np.array([rng.uniform(-7.3, 7.3), rng.uniform(-4.2, 4.2), 0])
            pts.append(Circle(radius=rad * rng.uniform(0.6, 1.0), num_components=5).move_to(p).points)
        m = VMobject(fill_color=col, fill_opacity=op, stroke_width=0)
        m.set_points(np.concatenate(pts))
        g.add(m)
    return g


def word(s: str, h: float, color=INK, font=MATH_FONT) -> VMobject:
    return Text(s, font=font, font_size=48, color=color).scale_to_fit_height(h)


def bracket(x0, x1, y, color, tick=0.09, up=True) -> VMobject:
    s = 1 if up else -1
    pts = [np.array(p) for p in ([x0, y + s * tick, 0], [x0, y, 0], [x1, y, 0], [x1, y + s * tick, 0])]
    return VMobject(stroke_color=color, stroke_width=1.6).set_points_as_corners(pts)


class PlanetsGap(BaseScene):
    def construct(self):
        self.init_stage()
        self.camera_plan()
        self.add(self.pin(stars()))
        self.used = ValueTracker(0.0)      # km of the gap covered by landed planets
        self.grow = ValueTracker(0.0)      # tape unroll 0..1
        self.earth = earth().move_to([XE, Y0, 0])
        self.moon = moon().move_to(TB)
        self.add(self.earth, self.moon)
        self.labels()
        self.add(redraw(self.tape), redraw(self.streak))
        self.corridor()
        self.pl = {n: planet(n) for n, _, _ in PL}
        self.act_hook()
        self.act_claim()
        self.act_rules()
        self.act_small()
        self.act_giants()
        self.act_suspense()
        self.act_reveal()
        self.act_finale()
        self.finish_stage()

    # ================= camera, hits, transitions =================
    def camera_plan(self):
        sine = rate_functions.ease_in_out_sine
        self.shot(0.0, F_OPEN, 11.0, dur=0.01)
        self.shot(0.0, F_OPEN, 8.6, dur=5.2, rate=rate_functions.ease_out_cubic)      # creep on "the picture"
        self.shot(5.85, (0, 0), 1.0, dur=2.4)                                          # the real gap: the journey out
        self.transition(27.45, "iris", dur=0.9, at=(G0, Y0), sfx="whoosh")            # into Mercury's slot
        self.shot(27.88, (G0 + 0.05, Y0 + 0.06), 7.0, dur=0.01)
        self.shot(30.85, (G0 + 0.25, Y0 + 0.1), 5.0, dur=1.0)
        self.shot(33.3, (G0 + 0.42, Y0 + 0.14), 3.8, dur=0.9)
        self.wide(35.5, dur=1.5)
        self.hit(cue("drop", "Jupiter"), SLOT["Jupiter"], AMBER, 1.0, sparks=False, ring=False, sfx="impact", big=True)
        self.shot(41.35, SLOT["Jupiter"] + UP * 0.1, 1.45, dur=0.9)                   # eleven Earths across it
        self.wide(43.55, dur=0.8)
        self.transition(50.3, "iris", dur=0.9, at=(4.6, Y0))                           # into the last slot
        self.shot(50.75, (4.75, 0.6), 1.8, dur=0.01)
        self.shot(53.0, (4.85, 0.6), 1.95, dur=7.5, rate=sine)
        self.punch(cue("suspense", "isn't"), 0.05, shake=0.03)
        self.shot(61.4, (5.25, 0.5), 2.35, dur=4.3, rate=sine)                         # lean in on the overlap
        self.shot(66.0, (4.7, 0.35), 1.8, dur=1.6)
        self.shot(67.8, (5.2, 0.35), 2.05, dur=6.5, rate=sine)                         # drift with the swinging Moon
        self.shot(74.5, (5.35, 0.35), 2.4, dur=5.5, rate=sine)                         # wait for it...
        self.hit(cue("reveal", "fits"), SLOT["Neptune"], AMBER, 0.75, sparks=False, ring=False, sfx="impact", big=True)
        self.wide(81.0, dur=1.4)
        self.shot(86.3, (SPARE_C, Y0 + 0.1), 4.0, dur=1.0)
        self.shot(88.8, (5.0, Y0 + 0.1), 2.3, dur=1.2)
        self.shot(90.0, (-3.3, Y0 + 0.1), 2.3, dur=5.0, rate=sine)                     # a slow pan along the row
        self.wide(95.1, dur=1.1)
        self.shot(101.3, F_OPEN, 7.4, dur=2.9)                                          # the journey back in
        self.shot(104.2, F_OPEN, 11.0, dur=END - 104.2, rate=sine)                       # ...ends on the opening frame
        self.hit(cue("finale", "between"), (G0 + 0.4, Y0), ICE, 0.12, sparks=False, ring=False, punch=False, sfx="chime", note="E6")

    # ================= helpers =================
    def run_to(self, t: float, step: float = 3.0):
        while self.now() + step < t:
            self.till(self.now() + step)
        self.till(t)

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

    def hud(self, s, pos, h, color, t_in, t_out, font=MATH_FONT):
        return self.win(self.pin(word(s, h, color, font).move_to([*pos, 0])), t_in, t_out)

    def moon_left(self) -> float:
        return self.moon.get_center()[0] - MR

    def tape(self) -> VGroup:
        t, g = self.t(), VGroup()
        k = self.grow.get_value()
        if k <= 0:
            return g
        x1 = G0 + (self.moon_left() - G0) * k
        a = gate(t, 20.2, 20.6, 1e9, 1e9 + 1)
        g.add(Rectangle(width=max(x1 - G0, 1e-3), height=0.07, fill_color=AXIS, fill_opacity=0.9 * a, stroke_width=0)
              .move_to([(G0 + x1) / 2, TAPE_Y, 0]))
        u = self.used.get_value() * S
        if u > 1e-3:
            g.add(Rectangle(width=u, height=0.07, fill_color=AMBER, fill_opacity=a, stroke_width=0).move_to([G0 + u / 2, TAPE_Y, 0]))
            g.add(Rectangle(width=0.025, height=0.2, fill_color=AMBER, fill_opacity=a, stroke_width=0).move_to([G0 + u, TAPE_Y, 0]))
        for x in (G0, x1):
            g.add(Rectangle(width=0.025, height=0.26, fill_color=INK, fill_opacity=a, stroke_width=0).move_to([x, TAPE_Y, 0]))
        pa = gate(t, 37.3, 37.6, 79.2, 79.6)
        if pa > 0:
            pct = f"{100 * self.used.get_value() / GAP_AVG:.0f}% used"
            g.add(glyphs(pct, 40, AMBER, MONO).scale_to_fit_height(0.15).set_opacity(pa)
                  .next_to([G0 + u, TAPE_Y + 0.14, 0], UR, buff=0.04))
        return g

    def streak(self) -> VGroup:
        a = gate(self.t(), 5.9, 6.3, 9.0, 10.0)
        x1 = self.moon_left()
        if a <= 0 or x1 - G0 < 0.05:
            return VGroup()
        fw, L = self.frame_cam.width, x1 - G0
        return VGroup(*[Rectangle(width=L, height=k * fw, fill_color=ICE, fill_opacity=o * a, stroke_width=0)
                        .move_to([(G0 + x1) / 2, Y0, 0]) for k, o in ((0.012, 0.1), (0.0035, 0.75))])

    def corridor(self):
        """The slot the planets must fill: a faint frame from Earth's surface to the Moon, Jupiter-tall."""
        h = 139822 * S + 0.2
        x1 = moon_x(AVG) - MR
        box = DashedVMobject(Rectangle(width=x1 - G0, height=h, stroke_color=ICE, stroke_width=1.6, stroke_opacity=0.45),
                             num_dashes=90).move_to([(G0 + x1) / 2, Y0, 0])
        self.win(box, cue("claim", "there") - 0.2, 27.3, fade=0.5)

    def labels(self):
        """Earth / Moon names in the wide shots; the Moon's follows the Moon."""
        e = word("Earth", 0.17, DIM).move_to([XE + 0.1, Y0 - 0.5, 0])
        m = word("Moon", 0.17, DIM)
        m.add_updater(lambda mob: mob.move_to([self.moon.get_center()[0], self.moon.get_center()[1] - 0.42, 0]))
        for w, a, b in ((e, 8.0, 27.3), (m, 8.0, 27.3)):
            self.win(w, a, b)
        for x, s in ((100000, "100,000 km"), (200000, "200,000 km"), (300000, "300,000 km")):
            xx = G0 + x * S
            self.win(VGroup(Rectangle(width=0.02, height=0.16, fill_color=DIM, fill_opacity=1, stroke_width=0).move_to([xx, TAPE_Y, 0]),
                            word(s, 0.12, DIM, MONO).move_to([xx, TAPE_Y - 0.25, 0])), 21.0, None)

    def fly(self, name: str, t0: float, t1: float, to=None, arc=-0.5, sfx="pop"):
        p = self.pl[name]
        self.run_to(t0)
        self.play(p.animate(path_arc=arc).scale(1 / Q).move_to(SLOT[name] if to is None else to),
                  run_time=t1 - t0, rate_func=rate_functions.ease_in_out_cubic)
        self.sfx(sfx)

    def land(self, name: str):
        """A small settle after landing, and the tape fills to the new edge."""
        p = self.pl[name]
        cum = sum(d for n, d, _ in PL[: [n for n, _, _ in PL].index(name) + 1])
        self.play(p.animate.scale(0.97), self.used.animate.set_value(cum), run_time=0.15)
        self.play(p.animate.scale(1 / 0.97), run_time=0.25, rate_func=rate_functions.ease_out_back)

    # ================= acts =================
    def act_hook(self):
        self.hud("the picture you know", (0, 3.15), 0.42, INK, 0.3, 5.6)
        self.play(Rotate(self.moon, -0.4, about_point=self.earth.get_center()), run_time=5.0, rate_func=rate_functions.ease_in_out_sine)
        t = cue("hook", "wrong")
        # fills only: stroke widths grow with the camera zoom (11x here)
        frame_ = Difference(RoundedRectangle(corner_radius=0.16, width=4.1, height=1.15),
                            RoundedRectangle(corner_radius=0.1, width=3.88, height=0.93),
                            fill_color=ROSE, fill_opacity=1, stroke_width=0)
        stamp = VGroup(frame_, word("WRONG", 0.66, ROSE, MATH_FONT)).rotate(-0.16).move_to([2.6, 1.2, 0])
        self.pin(stamp)
        self.run_to(t - 0.12)
        self.win(stamp, t - 0.12, 7.0, fade=0.12)
        self.sfx("thud", at=t)
        self.hit(t, TB, ROSE, 0.14, sparks=False, ring=False, punch=False)
        self.punch(t, 0.07, shake=0.03)
        # the real gap: the Moon flies to its true average distance while the camera pulls out
        self.run_to(5.9)
        self.sfx("whoosh", at=6.6)
        self.play(self.moon.animate.move_to([moon_x(AVG), Y0, 0]), run_time=2.3, rate_func=rate_functions.ease_in_out_cubic)
        ghosts = VGroup(*[Circle(radius=EARTH_D * S / 2, stroke_color=ICE, stroke_width=1.6, stroke_opacity=0.6, fill_color=ICE, fill_opacity=0.14)
                          .move_to([XE + k * EARTH_D * S, Y0, 0]) for k in range(1, 30)])
        self.run_to(cue("hook", "thirty") - 0.3)
        self.hud("≈ 30 Earths", (0, 1.25), 0.55, AMBER, cue("hook", "thirty"), 12.7)
        self.play(LaggedStart(*[FadeIn(g, scale=0.4) for g in ghosts], lag_ratio=0.12), run_time=1.3)
        for k in range(0, 29, 4):
            self.sfx("tick", at=cue("hook", "thirty") - 0.3 + k * 0.042, note="G5", soft=True)
        self.run_to(12.6)
        self.play(LaggedStart(*[FadeOut(g, scale=0.4) for g in ghosts], lag_ratio=0.05), run_time=0.9)

    def act_claim(self):
        names = [n for n, _, _ in PL]
        foot = {n: (2.3 * 2.27 if n == "Saturn" else 2) * d * S / 2 * Q for n, d, _ in PL}
        x = -(sum(foot.values()) + 0.28 * 6) / 2
        for n in names:
            self.pl[n].scale(Q).move_to([x + foot[n] / 2, QY, 0])
            x += foot[n] + 0.28
        t = cue("claim", "Every")
        self.run_to(t)
        self.play(LaggedStart(*[FadeIn(self.pl[n], shift=DOWN * 0.7) for n in names], lag_ratio=0.14),
                  run_time=1.6, rate_func=rate_functions.ease_out_cubic)
        for i in range(7):
            self.sfx("tick", at=t + 0.22 * i, note=["D5", "G5", "A5", "B5", "D6", "E6", "G6"][i], soft=True)
        tags = VGroup(*[word(str(i + 1), 0.16, AMBER, MONO).move_to(self.pl[n].get_center() + DOWN * 0.72) for i, n in enumerate(names)])
        ts = cue("claim", "seven")
        self.run_to(ts - 0.2)
        for i, g in enumerate(tags):
            self.win(g, ts - 0.2 + 0.09 * i, 19.0, fade=0.2)
        # side by side: the queue closes up
        self.run_to(cue("claim", "side") - 0.1)
        x = -(sum(foot.values()) + 0.1 * 6) / 2
        anims = []
        for n in names:
            anims.append(self.pl[n].animate.move_to([x + foot[n] / 2, QY, 0]))
            x += foot[n] + 0.1
        self.play(*anims, run_time=0.9, rate_func=rate_functions.ease_in_out_back)

    def act_rules(self):
        t = cue("rules", "True")
        self.run_to(t)
        self.flash(self.earth[2].copy().move_to(self.earth.get_center()), ICE, life=0.7)
        self.flash(self.moon[2].copy().move_to(self.moon.get_center()), ICE, life=0.7)
        self.sfx("tick", note="E6")
        self.run_to(cue("rules", "distance") - 0.1)
        self.sfx("riser", dur=1.0)
        self.play(self.grow.animate.set_value(1.0), run_time=1.1, rate_func=rate_functions.ease_out_cubic)
        # the gap measured: a bracket and a counter that rolls up to ~376,000 km
        ta, tb = cue("rules", "about"), cue("rules", "kilometers")
        arr = DoubleArrow([G0 + 0.04, Y0, 0], [moon_x(AVG) - MR - 0.04, Y0, 0], buff=0,
                          stroke_width=2.5, color=ICE, tip_length=0.18)
        self.win(arr, cue("rules", "Surface") - 0.1, 27.3)
        cnt = ValueTracker(0)

        def number():
            a = gate(self.t(), ta - 0.1, ta + 0.2, 26.9, 27.3)
            if a <= 0:
                return VGroup()
            v = round(cnt.get_value() / 1000) * 1000
            return VGroup(glyphs(f"{'≈ ' if v >= 376000 else ''}{v:,} km", 60, AMBER, MONO).scale_to_fit_height(0.62)
                          .move_to([0, Y0 + 0.5, 0]).set_opacity(a))

        self.add(redraw(number))
        self.run_to(ta)
        for k in range(8):
            self.sfx("tick", at=ta + k * (tb - ta) / 8, note="A5", soft=True)
        self.play(cnt.animate.set_value(GAP_AVG), run_time=tb - ta + 0.4, rate_func=rate_functions.ease_out_cubic)
        self.sfx("chime", note="G5")

    def act_small(self):
        self.fly("Mercury", 28.0, 28.75, arc=-0.4)
        self.land("Mercury")
        ring = Circle(radius=0.12, stroke_color=AMBER, stroke_width=0.9).move_to(SLOT["Mercury"])
        self.win(ring, cue("small", "speck") - 0.1, 30.8, fade=0.2)
        for name, t0, cmp, word_ in (("Venus", 30.8, "twin", "≈ Earth"), ("Mars", 33.25, "half", "≈ ½ Earth")):
            self.fly(name, t0, t0 + 0.7, arc=-0.4)
            self.land(name)
            tc = cue("small", cmp)
            ghost = Circle(radius=EARTH_D * S / 2, stroke_color=ICE, stroke_width=1.2).move_to(SLOT[name])
            self.win(ghost, tc - 0.2, tc + 1.3, fade=0.25)
            self.win(word(word_, 0.1, ICE, MATH_FONT).move_to(SLOT[name] + UP * 0.31), tc - 0.1, tc + 1.3, fade=0.25)
        tp = cue("small", "six")
        self.run_to(tp)
        self.sfx("chime", note="D6")
        self.flash(Rectangle(width=self.used.get_value() * S, height=0.07).move_to([G0 + self.used.get_value() * S / 2, TAPE_Y, 0]), AMBER)

    def act_giants(self):
        self.hud("now the giants", (0, 1.9), 0.38, ICE, cue("drop", "Now") - 0.1, cue("drop", "Jupiter") - 0.6)
        self.fly("Jupiter", cue("drop", "Jupiter") - 0.7, cue("drop", "Jupiter"), arc=-0.6, sfx="thud")
        self.land("Jupiter")
        te = cue("drop", "Eleven")
        J = SLOT["Jupiter"]
        L = J[0] - 139822 * S / 2
        ring11 = [Circle(radius=EARTH_D * S / 2, stroke_color=ICE, stroke_width=2.2).move_to([L + (k + 0.5) * EARTH_D * S, Y0, 0]) for k in range(11)]
        self.run_to(te - 0.15)
        for k, c in enumerate(ring11):
            self.win(c, te - 0.15 + 0.07 * k, 43.5, fade=0.15)
            if k % 2 == 0:
                self.sfx("tick", at=te - 0.15 + 0.07 * k, note="E6", soft=True)
        self.win(lit(word("11 Earths", 0.42, AMBER, MATH_FONT), AMBER, 0.06, 0.3).move_to(J + UP * 0.62), te + 0.4, 43.5)
        self.fly("Saturn", cue("drop", "Saturn") - 0.6, cue("drop", "Saturn") + 0.05, arc=-0.5, sfx="thud")
        self.land("Saturn")
        tr = cue("drop", "rings")
        self.run_to(tr - 0.05)
        sat = self.pl["Saturn"]
        self.sfx("whoosh", at=tr + 0.3)
        self.play(FadeOut(VGroup(sat[0], sat[2]), shift=UP * 2.4 + RIGHT * 0.6, scale=0.5), run_time=0.9, rate_func=rate_functions.ease_in_cubic)
        self.fly("Uranus", cue("drop", "Uranus") - 0.5, cue("drop", "Uranus") + 0.1, arc=-0.4)
        self.land("Uranus")
        tg = cue("drop", "gap")
        left0, left1 = SLOT["Uranus"][0] + 50724 * S / 2, moon_x(AVG) - MR
        self.win(bracket(left0, left1, Y0 - 0.5, AMBER), tg - 0.1, 66.0)
        self.win(word("45,500 km left", 0.12, AMBER, MONO).move_to([(left0 + left1) / 2, Y0 - 0.68, 0]), tg, 66.0)
        self.sfx("tick", at=tg, note="G5")
        # Neptune comes down to hover over the last slot (behind the iris cut)
        self.fly("Neptune", 51.3, 52.6, to=SLOT["Neptune"] + UP * 1.0, arc=-0.3, sfx="pop")

    def act_suspense(self):
        N = self.pl["Neptune"]
        tn = cue("suspense", "Neptune")
        self.run_to(tn)
        self.flash(N[2].copy().move_to(N.get_center()), ICE, life=0.8)
        tw = cue("suspense", "forty-nine")
        c = SLOT["Neptune"] + UP * 1.0
        self.win(bracket(c[0] - 49244 * S / 2, c[0] + 49244 * S / 2, c[1] + 0.92, ICE, up=False), tw - 0.1, 60.9)
        self.win(word("49,000 km", 0.14, ICE, MONO).move_to(c + UP * 1.12), tw, 60.9)
        self.sfx("tick", at=tw, note="E6")
        # the try: it drops in, overlaps the Moon, and is pushed back out
        ti = cue("suspense", "isn't")
        self.run_to(ti - 0.3)
        self.play(N.animate.move_to(SLOT["Neptune"]), run_time=0.3, rate_func=rate_functions.ease_in_quad)
        self.sfx("thud")
        over = Intersection(Circle(radius=49244 * S / 2).move_to(SLOT["Neptune"]),
                            Rectangle(width=1, height=2).move_to([moon_x(AVG) - MR + 0.5, Y0, 0]),
                            fill_color=ROSE, fill_opacity=0.75, stroke_color=ROSE, stroke_width=2)
        self.win(over, ti + 0.05, 65.6, fade=0.15)
        self.win(Circle(radius=49244 * S / 2, stroke_color=ROSE, stroke_width=3).move_to(SLOT["Neptune"]), ti, 62.4, fade=0.15)
        tf = cue("suspense", "four")
        self.win(word("≈ 4,000 km too wide", 0.14, ROSE, MONO).move_to(SLOT["Neptune"] + UP * 1.1 + RIGHT * 0.25), tf - 0.1, 65.6)
        self.play(self.moon.animate.shift(RIGHT * 0.03), run_time=0.12)
        self.play(self.moon.animate.shift(LEFT * 0.03), run_time=0.2)
        self.run_to(65.5)
        self.play(N.animate.move_to(SLOT["Neptune"] + UP * 1.0), run_time=0.8, rate_func=rate_functions.ease_out_back)
        # the oval orbit: the Moon swings in and out
        to = cue("suspense", "orbit")
        xp, xa = moon_x(PER), moon_x(APO)
        for x, s, t_in in ((xp, "closest", to), (xa, "farthest", to + 0.3)):
            self.win(VGroup(Rectangle(width=0.018, height=0.14, fill_color=DIM, fill_opacity=1, stroke_width=0).move_to([x, Y0 - 0.3, 0]),
                            word(s, 0.11, DIM, MATH_FONT).move_to([x, Y0 - 0.48, 0])), t_in, 79.4)
        ts = cue("suspense", "forty")
        self.win(bracket(xp, xa, Y0 - 0.7, ICE, up=True), ts - 0.4, 79.0)
        self.win(word("> 40,000 km", 0.12, ICE, MONO).move_to([(xp + xa) / 2, Y0 - 0.9, 0]), ts - 0.3, 79.0)
        self.run_to(to - 0.2)
        mv = lambda x, d, rf=rate_functions.ease_in_out_sine: self.play(self.moon.animate.move_to([x, Y0, 0]), run_time=d, rate_func=rf)
        mv(xp, 1.7)
        mv(xa, 2.6)
        mv(moon_x(AVG), 1.6)
        self.run_to(cue("suspense", "drift") - 0.3)
        self.sfx("riser", dur=3.6)
        mv(xa, 3.4)
        # it fits: Neptune drops in on "fits"
        tf = cue("reveal", "fits")
        self.run_to(tf - 0.55)
        self.play(N.animate.move_to(SLOT["Neptune"]), self.used.animate.set_value(380016),
                  run_time=0.55, rate_func=rate_functions.ease_in_cubic)
        self.sfx("chime", note="G6")

    def act_reveal(self):
        names = [n for n, _, _ in PL]
        t = cue("reveal", "Every")
        for i, n in enumerate(names):
            p = SLOT[n]
            r = next(d for m, d, _ in PL if m == n) * S / 2
            if i < 3:   # the small three: a stacked list with leader lines
                y = Y0 + 0.75 + 0.42 * i
                lab = word(n, 0.15, INK).next_to([p[0] - 0.05, y, 0], RIGHT, buff=0)
                line = Line(p + UP * (r + 0.04), [p[0], y - 0.1, 0], stroke_color=DIM, stroke_width=1.5)
                self.win(VGroup(line, lab), t + 0.12 * i, 100.6)
            else:
                self.win(word(n, 0.2, INK).move_to(p + DOWN * (r + 0.22) if n != "Jupiter" else p + UP * (r + 0.22)), t + 0.12 * i, 100.6)
        tb = cue("reveal", "between")
        self.win(lit(word("Earth", 0.19, ICE), ICE, 0.05, 0.3).move_to([XE, Y0 - 0.5, 0]), tb - 0.1, 100.6)
        mlab = lit(word("Moon", 0.19, ICE), ICE, 0.05, 0.3).move_to([moon_x(APO), Y0 - 0.5, 0])
        self.win(mlab, cue("reveal", "Moon") - 0.1, 100.6)
        ts = cue("reveal", "thousands")
        x0, x1 = N_RIGHT, moon_x(APO) - MR
        self.win(bracket(x0, x1, Y0 - 0.12, AMBER, up=True), ts - 0.1, 88.9)
        self.win(lit(word("≈ 17,000 km spare", 0.09, AMBER, MONO), AMBER, 0.03, 0.3).move_to([(x0 + x1) / 2, Y0 - 0.26, 0]), ts, 88.9)
        self.sfx("tick", at=ts, note="E6")
        self.run_to(95.4)

    def act_finale(self):
        ta, tb = cue("finale", "three"), cue("finale", "kilometers") + 0.2
        cnt = ValueTracker(0)

        def counter():
            a = gate(self.t(), ta - 0.2, ta + 0.1, 100.8, 101.3)
            if a <= 0:
                return VGroup()
            v = round(cnt.get_value() / 1000) * 1000
            g = glyphs(f"{v:,} km", 60, AMBER, MONO).scale_to_fit_height(0.6).move_to([0, 2.9, 0]).set_opacity(a)
            return g

        self.add(redraw(counter))
        self.hud("of planet", (0, 2.3), 0.36, INK, cue("finale", "planet") - 0.1, 101.0)
        self.run_to(ta - 0.2)
        self.play(self.used.animate.set_value(0), run_time=0.2)
        for k in range(8):
            self.sfx("tick", at=ta + k * (tb - ta) / 8, note="A5", soft=True)
        self.play(cnt.animate.set_value(380016), self.used.animate.set_value(380016), run_time=tb - ta, rate_func=rate_functions.ease_out_cubic)
        self.sfx("chime", note="G5")
        # callback: "the picture" Moon returns as a dashed ghost, then the planets that really sit there light up
        tm = cue("finale", "Moon")
        ghost = VGroup(Circle(radius=MR, fill_color=ROSE, fill_opacity=0.35, stroke_width=0),
                       DashedVMobject(Circle(radius=MR, stroke_color=ROSE, stroke_width=0.7), num_dashes=14)).move_to(TB + UP * 0.2)
        self.win(ghost, tm - 0.1, cue("finale", "remember"), fade=0.3)
        self.run_to(cue("finale", "remember") + 0.1)
        for i, n in enumerate(("Mercury", "Venus", "Mars")):
            p = self.pl[n]
            self.run_to(self.now() + 0.28)
            self.flash(p[2].copy().move_to(p.get_center()), ICE, life=0.7, grow=1.5)
            self.sfx("tick", note=["D6", "E6", "G6"][i], soft=True)
        self.run_to(cue("finale", "between") + 0.1)
        self.flash(Circle(radius=EARTH_D * S / 2 * 1.06, stroke_color=AMBER, stroke_width=0.6).move_to(self.earth.get_center()), AMBER, life=0.9, grow=1.5)
