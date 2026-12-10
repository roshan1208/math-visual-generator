"""The game show question that fooled mathematicians (Monty Hall), myth_buster / storyteller.

One persistent world: a game-show stage with three marquee doors and a big screen above them. Central device:
"chance sand": every door has a glass of glowing sand holding its share of the odds. When the host opens a goat
door, its sand pours into the door he left shut, so 1/3 vs 2/3 is a picture before it is a number. The 100-door
wall and the 1,000-game chart are sets swapped in under iris transitions. Everything is a pure function of the
clock (Track / Actor + redraw), so parallel chunks are seamless.
"""
from __future__ import annotations

import random

import numpy as np

from base import *

FW, FH = config.frame_width, config.frame_height
DX = [-3.7, 0.0, 3.7]
DW, DH, DY0 = 2.0, 3.3, -2.2
DY1 = DY0 + DH
VX = [x + 1.33 for x in DX]          # chance-sand glass beside each door
VW, VY0, VH = 0.34, -2.15, 3.0
SC = np.array([0.0, 2.85, 0])         # big screen centre
SW, SH = 6.6, 2.1
PANEL, PANEL_EDGE, INSET, INTERIOR = "#2A2366", "#463D9E", "#3B3390", "#07061A"
GOATC, SCREEN = "#D8D3F0", "#100D2E"
HOME = 6.3                            # host's mark, stage right
HOST_Y = DY0

ISTART, IEND = None, None             # set in precompute


def w(sec, word, k=1):
    return cue(sec, word, k)


class Track:
    """A value keyframed in time: to(t0, t1, v) eases to v over t0..t1."""

    def __init__(self, v0):
        self.k = [(-1e9, -1e9, v0)]

    def to(self, t0, t1, v):
        self.k.append((t0, max(t1, t0 + 1e-3), v))
        self.k.sort(key=lambda e: e[0])
        return self

    def __call__(self, t):
        v = self.k[0][2]
        for t0, t1, val in self.k[1:]:
            if t < t0:
                break
            if t >= t1:
                v = val
                continue
            return v + (val - v) * ease((t - t0) / (t1 - t0))
        return v


def steps(keys, t, default=""):
    """Piecewise-constant: the value of the last key at or before t."""
    v = default
    for tk, val in keys:
        if t >= tk:
            v = val
    return v


def polys(shapes, **style) -> VMobject:
    pts = []
    for q in shapes:
        q = np.asarray(q, float)
        if q.shape[1] == 2:
            q = np.c_[q, np.zeros(len(q))]
        n = len(q)
        for i in range(n):
            a, b = q[i], q[(i + 1) % n]
            pts += [a, a + (b - a) / 3, a + 2 * (b - a) / 3, b]
    m = VMobject(**style)
    if pts:
        m.set_points(np.array(pts))
    return m


def rect(cx, cy, w_, h_):
    return [(cx - w_ / 2, cy - h_ / 2), (cx + w_ / 2, cy - h_ / 2), (cx + w_ / 2, cy + h_ / 2), (cx - w_ / 2, cy + h_ / 2)]


def octo(cx, cy, r):
    return [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in np.linspace(0, TAU, 8, endpoint=False)]


def txt(s, h, color=INK, font=None, weight=NORMAL) -> Text:
    m = Text(s, font=font or MONO, color=color, weight=weight, font_size=48)
    return m.scale_to_fit_height(h)


def gl(s, h, color=INK, font=None) -> VMobject:
    return glyphs(s, 48, color, font or MONO).scale_to_fit_height(h)


# ---------------- icons ----------------
def car_icon(wd=1.7, color=AMBER) -> VGroup:
    s = wd / 1.7
    body = RoundedRectangle(corner_radius=0.14 * s, width=1.7 * s, height=0.42 * s, fill_color=color, fill_opacity=1,
                            stroke_width=0)
    cab = Polygon([-0.5 * s, 0.2 * s, 0], [-0.27 * s, 0.56 * s, 0], [0.3 * s, 0.56 * s, 0], [0.56 * s, 0.2 * s, 0],
                  fill_color=color, fill_opacity=1, stroke_width=0)
    win1 = Polygon([-0.42 * s, 0.23 * s, 0], [-0.24 * s, 0.5 * s, 0], [-0.03 * s, 0.5 * s, 0], [-0.03 * s, 0.23 * s, 0],
                   fill_color=SCREEN, fill_opacity=1, stroke_width=0)
    win2 = Polygon([0.03 * s, 0.23 * s, 0], [0.03 * s, 0.5 * s, 0], [0.27 * s, 0.5 * s, 0], [0.46 * s, 0.23 * s, 0],
                   fill_color=SCREEN, fill_opacity=1, stroke_width=0)
    wheels = VGroup(*[VGroup(Circle(0.19 * s, fill_color="#141130", fill_opacity=1, stroke_color=color, stroke_width=2 * s),
                             Circle(0.07 * s, fill_color=INK, fill_opacity=1, stroke_width=0)).move_to([x * s, -0.21 * s, 0])
                      for x in (-0.5, 0.5)])
    lamp = Circle(0.05 * s, fill_color=WHITE, fill_opacity=1, stroke_width=0).move_to([0.8 * s, 0.05 * s, 0])
    return VGroup(body, cab, win1, win2, wheels, lamp)


def goat_shapes(s=1.0):
    """Closed polygons only (they merge into one filled VMobject for the 100-door wall)."""
    sh = [octo(0, 0.1 * s, 1)]  # placeholder replaced below
    body = [(x * 0.48 * s, 0.1 * s + y * 0.24 * s) for x, y in
            [(math.cos(a), math.sin(a)) for a in np.linspace(0, TAU, 14, endpoint=False)]]
    head = [(0.56 * s + x * 0.2 * s, 0.42 * s + y * 0.13 * s) for x, y in
            [(math.cos(a), math.sin(a)) for a in np.linspace(0, TAU, 10, endpoint=False)]]
    neck = [(0.3 * s, 0.12 * s), (0.5 * s, 0.32 * s), (0.6 * s, 0.4 * s), (0.4 * s, 0.05 * s)]
    legs = [rect(x * s, -0.27 * s, 0.08 * s, 0.36 * s) for x in (-0.33, -0.19, 0.2, 0.33)]
    horn1 = [(0.5 * s, 0.52 * s), (0.42 * s, 0.75 * s), (0.36 * s, 0.78 * s), (0.45 * s, 0.53 * s)]
    horn2 = [(0.6 * s, 0.53 * s), (0.56 * s, 0.76 * s), (0.5 * s, 0.79 * s), (0.54 * s, 0.53 * s)]
    tail = [(-0.46 * s, 0.22 * s), (-0.62 * s, 0.36 * s), (-0.5 * s, 0.14 * s)]
    beard = [(0.66 * s, 0.32 * s), (0.7 * s, 0.16 * s), (0.6 * s, 0.3 * s)]
    sh = [body, head, neck, *legs, horn1, horn2, tail, beard]
    return sh


def goat_icon(wd=1.4, color=GOATC) -> VGroup:
    s = wd / 1.3
    g = polys(goat_shapes(s), fill_color=color, fill_opacity=1, stroke_width=0)
    eye = Circle(0.03 * s, fill_color=SCREEN, fill_opacity=1, stroke_width=0).move_to([0.6 * s, 0.45 * s, 0])
    return VGroup(g, eye)


GOAT_MINI = None


def mini_goats(centres, s=0.22, **style) -> VMobject:
    global GOAT_MINI
    if GOAT_MINI is None:
        GOAT_MINI = polys(goat_shapes(1.0)).points
    if not len(centres):
        return VMobject()
    pts = np.concatenate([GOAT_MINI * s + np.array([c[0], c[1], 0]) for c in centres])
    m = VMobject(**style)
    m.set_points(pts)
    return m


# ---------------- the chart data (verify.py: seed 29 -> stay 333, switch 667) ----------------
def play_game(rng, n=3):
    car, pick = rng.randrange(n), rng.randrange(n)
    shut = pick if pick != car else rng.choice([d for d in range(n) if d != pick])
    other = car if pick != car else shut
    return pick == car, other == car


_rng = random.Random(29)
GAMES = [play_game(_rng) for _ in range(1000)]
CUM_STAY = np.cumsum([g[0] for g in GAMES])
CUM_SW = np.cumsum([g[1] for g in GAMES])


class MontyHall(BaseScene):
    def construct(self):
        self.init_stage()
        self.precompute()
        self.build_stage()
        self.build_screen()
        self.build_doors()
        self.build_actors()
        self.build_cover()
        self.build_hundred()
        self.build_chart()
        self.build_cards()
        self.camera_plan()
        self.moments()
        self.run_to(END)
        self.finish_stage()

    def hit(self, *a, **k):
        super().hit(*a, **k)
        self.mobjects[-1].add_updater(lambda m: m.set_z_index(50))

    # ================= timing =================
    def precompute(self):
        self.IR1 = speech_end("contrast") + 0.75           # iris: stage -> 100 doors
        self.IR2 = speech_end("reveal") + 0.05             # iris: 100 doors -> chart
        self.IR3 = speech_end("machine") + 0.05            # iris: chart -> stage
        self.SW1, self.SW2, self.SW3 = self.IR1 + 0.4, self.IR2 + 0.4, self.IR3 + 0.4   # covered moments (dur 0.8)
        self.T = {k: v for k, v in {
            "walk": w("walk1", "Hide") - 0.3, "why": w("why", "Here's") - 0.4,
        }.items()}

    def stage_on(self, t):
        return not (self.SW1 <= t < self.SW3)

    # ================= world =================
    def build_stage(self):
        floor = VGroup(*[Ellipse(width=15 * k, height=1.9 * k, fill_color="#2A2470", fill_opacity=0.10, stroke_width=0)
                         .move_to([0, DY0 - 0.25, 0]) for k in (1.0, 0.8, 0.6, 0.42)])
        edge = Line([-7.4, DY0 - 0.02, 0], [7.4, DY0 - 0.02, 0], stroke_color=AXIS, stroke_width=3)
        lip = Rectangle(width=15, height=0.9, fill_color="#0A0920", fill_opacity=0.55, stroke_width=0).move_to([0, DY0 - 0.47, 0])
        beams = VGroup()
        for x, c in [(-5.6, ICE), (-1.9, AMBER), (1.9, AMBER), (5.6, ICE)]:
            beams.add(Polygon([x - 0.15, 4.2, 0], [x + 0.15, 4.2, 0], [x + 1.3, DY0, 0], [x - 1.3, DY0, 0],
                              fill_color=c, fill_opacity=0.035, stroke_width=0))
        self.add(beams, floor, lip, edge)

    def bulb_pts(self):
        pts = []
        for x in DX:
            for k in range(9):
                pts.append((x - 1.1 + k * 0.275, DY1 + 0.2))
            for k in range(11):
                y = DY0 + 0.3 + k * 0.3
                pts += [(x - 1.2, y), (x + 1.2, y)]
        for k in range(23):
            x = -SW / 2 - 0.1 + k * (SW + 0.2) / 22
            pts.append((x, SC[1] + SH / 2 + 0.1))
        return pts

    def build_screen(self):
        panel = RoundedRectangle(corner_radius=0.12, width=SW, height=SH, fill_color=SCREEN, fill_opacity=0.96,
                                 stroke_color=AXIS, stroke_width=3).move_to(SC)
        self.add(grounded(panel, (0.05, -0.1), 0.18, 0.5))

        # idle face: one car, two goats (several windows, so fresh copies)
        def idle():
            g = VGroup(car_icon(1.0), goat_icon(0.8), goat_icon(0.8)).arrange(RIGHT, buff=0.55).move_to(SC + DOWN * 0.05)
            return g
        q = self.pick_cue
        for a, b in [(0.0, w("myth", "Right") - 0.25), (w("test", "So") - 0.2, self.T["walk"] + 0.3),
                     (self.T["why"] + 0.2, w("why", "three", 1) - 0.3), (self.SW3, END)]:
            self.win(idle(), a, b)
        # hook: "people with PhDs" stamps pop across the screen
        for k, x in enumerate(np.linspace(-2.6, 2.6, 6)):
            tag = self.card_small("PhD", ROSE).move_to(SC + np.array([x, 0.55 * (-1) ** k, 0]))
            t0 = w("hook", "PhDs") + 0.07 * k
            self.pop(tag, t0)
            self.win(tag, t0, w("setup", "Here's") - 0.3, fade=0.2)
        # myth: the question mark
        qm = gl("?", 1.3, INK, MATH_FONT).move_to(SC)
        self.pop(qm, w("myth", "Right"))
        self.win(lit(qm, INK, 0.3, 0.3), w("myth", "Right"), w("history", "In") - 0.1)
        self.build_history()
        self.build_tally()
        # why: the other two doors bracket on the screen
        br = VGroup(segments(np.array([[0.2, 2.15, 0], [0.2, 2.15, 0], [3.1, 2.15, 0]]),
                             np.array([[3.1, 2.15, 0], [0.2, 2.45, 0], [3.1, 2.45, 0]]), stroke_color=AMBER, stroke_width=4),
                    txt("2/3", 0.62, AMBER, MATH_FONT).move_to([1.65, 3.05, 0]),
                    txt("the other two doors", 0.2, DIM).move_to([1.65, 2.55, 0]))
        mine = VGroup(txt("1/3", 0.62, ICE, MATH_FONT).move_to([-1.9, 3.05, 0]), txt("your door", 0.2, DIM).move_to([-1.9, 2.55, 0]))
        self.win(mine, w("why", "three", 1), w("contrast", "host") - 0.4)
        self.win(br, w("why", "chances"), w("contrast", "host") - 0.4)

    def card_small(self, s, color):
        lab = txt(s, 0.22, color, weight=BOLD)
        box = RoundedRectangle(corner_radius=0.08, width=lab.width + 0.3, height=lab.height + 0.2, fill_color=SCREEN,
                               fill_opacity=1, stroke_color=color, stroke_width=2).move_to(lab)
        return VGroup(box, lab)

    def pop(self, mob, t0, dur=0.45):
        last = [1.0]

        def upd(m):
            a = (self.t() - t0) / dur
            s = 0.35 + 0.65 * ease(a) + 0.18 * (math.sin(PI * a) if 0 < a < 1 else 0)
            s = max(s, 0.01)
            if abs(s - last[0]) > 1e-4:
                m.scale(s / last[0])
                last[0] = s
        mob.add_updater(upd)
        upd(mob)
        return mob

    def arrive(self, mob, t0, dv=(0, -0.5), dur=0.6):
        home = mob.get_center().copy()
        dv = np.array([dv[0], dv[1], 0.0])

        def upd(m):
            m.move_to(home + dv * (1 - ease((self.t() - t0) / dur)))
        mob.add_updater(upd)
        upd(mob)
        return mob

    def build_history(self):
        t_in, t_out = w("history", "In") - 0.1, w("test", "So") + 0.3
        # the year rolls in
        y0 = w("history", "1990")

        def year():
            t = self.t()
            if not (t_in <= t <= w("history", "Even") - 0.2):
                return VGroup()
            v = int(round(1950 + 40 * ease((t - y0) / 1.2)))
            a = min(ease((t - t_in) / 0.3), ease((w("history", "Even") - 0.2 - t) / 0.3))
            return gl(str(v), 0.62, INK, MATH_FONT).move_to([-2.25, 3.05, 0]).set_opacity(a)
        self.add(redraw(year))
        self.win(txt("a magazine column", 0.16, DIM).move_to([-2.25, 2.5, 0]), w("history", "magazine"),
                 w("history", "Even") - 0.2)
        # the column page
        paper = Polygon(*[np.array([x, y, 0]) for x, y in rect(-0.25, 2.85, 1.5, 1.8)], fill_color="#ECEBFF",
                        fill_opacity=1, stroke_width=0)
        lines = polys([rect(-0.25, 2.55 - 0.17 * k, 1.1 - 0.15 * (k % 3 == 2), 0.05) for k in range(6)],
                      fill_color="#B9B4DA", fill_opacity=1, stroke_width=0)
        mast = polys([rect(-0.25, 3.62, 1.5, 0.12)], fill_color=AXIS, fill_opacity=1, stroke_width=0)
        page = VGroup(shadow(paper, (0.04, -0.07), 0.1, 0.5), paper, lines, mast).rotate(2.5 * DEGREES)
        self.arrive(page, w("history", "magazine"), (0, -1.6), 0.7)
        self.win(page, w("history", "magazine"), w("history", "Even") - 0.2)
        head = VGroup(txt("ALWAYS SWITCH", 0.115, "#1B1640", weight=BOLD).move_to([-0.25, 3.27, 0]),
                      polys([rect(-0.25, 3.13, 1.15, 0.04)], fill_color=AMBER, fill_opacity=1, stroke_width=0)).rotate(2.5 * DEGREES, about_point=[-0.25, 2.85, 0])
        self.pop(head, w("history", "always"))
        self.win(head, w("history", "always"), w("history", "Even") - 0.2)
        cross = polys([[(-0.85, 2.75), (-0.75, 2.85), (0.4, 3.55), (0.3, 3.65)][::1],
                       [(-0.85, 3.6), (-0.75, 3.7), (0.38, 2.82), (0.28, 2.72)]],
                      fill_color=ROSE, fill_opacity=0.9, stroke_width=0)
        cross = polys([[(-0.85, 2.72), (-0.72, 2.66), (0.42, 3.62), (0.29, 3.68)],
                       [(-0.85, 3.62), (-0.72, 3.68), (0.42, 2.72), (0.29, 2.66)]], fill_color=ROSE, fill_opacity=0.9,
                      stroke_width=0)
        self.win(cross, w("history", "wrong"), w("history", "Even") - 0.2, fade=0.15)
        # letters pour in
        rng = np.random.default_rng(4)
        n = 46
        tgt = np.c_[rng.uniform(1.15, 2.95, n), rng.uniform(2.0, 2.95, n)]
        rot = rng.uniform(-0.5, 0.5, n)
        t_l = w("history", "Thousands") + np.sort(rng.uniform(0, 2.6, n))
        phd = rng.random(n) < 0.3
        t_end = w("history", "Even") - 0.2

        def letters():
            t = self.t()
            if not (t_l[0] <= t <= t_end + 0.4):
                return VGroup()
            a_out = ease((t_end + 0.35 - t) / 0.35)
            env = {False: [], True: []}
            flaps = []
            for i in range(n):
                a = (t - t_l[i]) / 0.55
                if a <= 0:
                    continue
                e = ease(a)
                c = np.array([4.2, 3.7]) + (tgt[i] - np.array([4.2, 3.7])) * e
                ang = rot[i] * e + (1 - e) * 1.5
                ca, sa = math.cos(ang), math.sin(ang)
                def P(x, y):
                    return (c[0] + x * ca - y * sa, c[1] + x * sa + y * ca)
                env[bool(phd[i]) and t > w("history", "PhDs")].append([P(-0.21, -0.14), P(0.21, -0.14), P(0.21, 0.14), P(-0.21, 0.14)])
                flaps.append([P(-0.21, 0.14), P(0, -0.02), P(0.21, 0.14), P(0, 0.0)])
            return VGroup(polys(env[False], fill_color=GOATC, fill_opacity=a_out, stroke_color=SCREEN, stroke_width=1.2, stroke_opacity=a_out),
                          polys(env[True], fill_color=ROSE, fill_opacity=a_out, stroke_color=SCREEN, stroke_width=1.2, stroke_opacity=a_out),
                          polys(flaps, fill_color="#8C89B8", fill_opacity=0.8 * a_out, stroke_width=0))
        self.add(redraw(letters))
        t0c, t1c = w("history", "Thousands"), w("history", "Even") - 0.2

        def counters():
            t = self.t()
            g = VGroup()
            if not (t0c <= t <= t1c + 0.3):
                return g
            a = min(ease((t - t0c) / 0.3), ease((t1c + 0.3 - t) / 0.3))
            v = int(round(10000 * ease((t - t0c) / 2.3) / 50) * 50)
            g.add(gl(f"{v:,}", 0.36, INK).move_to([2.05, 3.55, 0]).set_opacity(a))
            g.add(gl("letters", 0.15, DIM).move_to([2.05, 3.24, 0]).set_opacity(a))
            tp = w("history", "thousand")
            if t >= tp:
                v2 = int(round(1000 * ease((t - tp) / 1.0) / 10) * 10)
                g.add(gl(f"{v2:,}  PhDs", 0.24, ROSE).move_to([-2.25, 2.12, 0]).set_opacity(a))
            return g
        self.add(redraw(counters))
        # Erdős, then the computer
        te = w("history", "Paul")
        name = VGroup(txt("Paul Erdős", 0.5, INK, MATH_FONT).move_to([-1.2, 3.1, 0]),
                      txt("mathematician", 0.17, DIM).move_to([-1.2, 2.55, 0]))
        self.arrive(name, te - 0.2, (-0.4, 0), 0.6)
        self.win(name, te - 0.2, t_out)
        qm = txt("?", 0.6, ROSE, MATH_FONT).move_to([0.55, 3.15, 0])
        self.pop(qm, w("history", "buy"))
        self.win(qm, w("history", "buy"), w("history", "computer") + 0.2)
        mon = VGroup(RoundedRectangle(corner_radius=0.06, width=1.7, height=1.1, fill_color="#07061A", fill_opacity=1,
                                      stroke_color=AXIS, stroke_width=2).move_to([1.95, 3.0, 0]),
                     polys([rect(1.95, 2.33, 0.22, 0.2), rect(1.95, 2.2, 0.7, 0.06)], fill_color=AXIS, fill_opacity=1,
                           stroke_width=0))
        tm = w("history", "computer") - 0.3
        self.pop(mon, tm)
        self.win(mon, tm, t_out)

        def sim():
            t = self.t()
            if not (tm + 0.3 <= t <= t_out + 0.3):
                return VGroup()
            a = min(ease((t - tm - 0.3) / 0.3), ease((t_out + 0.3 - t) / 0.3))
            k = int((t - tm) / 0.22)
            r = random.Random(k)
            car, opened = r.randrange(3), r.randrange(3)
            g = VGroup()
            for j in range(3):
                x = 1.5 + 0.45 * j
                col = (AMBER if j == car else GOATC) if j == opened else PANEL
                g.add(polys([rect(x, 3.0, 0.32, 0.6)], fill_color=col, fill_opacity=a, stroke_color=PANEL_EDGE,
                            stroke_width=1, stroke_opacity=a))
            return g
        self.add(redraw(sim))

    def build_tally(self):
        self.tally_times = [w("walk1", "lose"), w("walk2", "car", 2), w("walk3", "win")]
        res = [False, True, True]
        t_in, t_out = self.T["walk"] + 0.3, self.T["why"] - 0.1
        self.tally(t_in, t_out, self.tally_times, res, pulse=[w("count", "Three"), w("count", "ways"), w("count", "start")])
        tt = w("contrast", "Ours")
        self.tally(tt, self.SW1, [tt] * 3, res, pulse=[w("contrast", "times") + d for d in (0.0, 0.0, 0.0)], dim_first=True)

    def tally(self, t_in, t_out, times, res, pulse, dim_first=False):
        heads = [w("walk1", "First"), w("walk2", "Second"), w("walk3", "Third")]
        for j, x in enumerate([-2.15, 0.0, 2.15]):
            cell = RoundedRectangle(corner_radius=0.1, width=1.95, height=1.78, fill_color="#16134A", fill_opacity=1,
                                    stroke_color=AXIS, stroke_width=2).move_to([x, SC[1], 0])
            hd = txt(f"start on door {j + 1}", 0.15, DIM).move_to([x, SC[1] + 0.68, 0])
            self.win(VGroup(cell, hd), t_in, t_out)
            ic = (car_icon(0.85) if res[j] else goat_icon(0.75)).move_to([x, SC[1] + 0.02, 0])
            word = txt("WIN" if res[j] else "LOSE", 0.24, AMBER if res[j] else ROSE, weight=BOLD).move_to([x, SC[1] - 0.58, 0])
            g = VGroup(ic, word)
            self.pop(g, times[j])
            self.win(g, times[j], t_out)

            def glow_fn(j=j, x=x):
                t = self.t()
                if not (t_in <= t <= t_out):
                    return VGroup()
                a = 0.0
                if t_in <= heads[0] and heads[j] <= t < times[j] + 0.8:
                    a = 0.7
                a = max(a, bump(t, pulse[j], 0.7))
                if res[j] and t >= w("count", "Switch") and t < self.T["why"] - 0.1:
                    a = max(a, 0.8)
                if dim_first and res[j] and t >= pulse[j]:
                    a = max(a, 0.9)
                if a < 0.02:
                    return VGroup()
                col = AMBER if (res[j] and (t >= w("count", "Switch") or dim_first)) else ICE
                r = RoundedRectangle(corner_radius=0.1, width=1.95, height=1.78, fill_opacity=0, stroke_color=col,
                                     stroke_width=4, stroke_opacity=a).move_to([x, SC[1], 0])
                return VGroup(r.copy().set_stroke(width=14, opacity=0.18 * a), r)
            self.add(redraw(glow_fn))

    # ---------------- doors ----------------
    def build_doors(self):
        q = self.pick_cue
        for x in DX:
            inter = Rectangle(width=DW, height=DH, fill_color=INTERIOR, fill_opacity=1, stroke_width=0).move_to([x, DY0 + DH / 2, 0])
            back = Ellipse(width=1.8, height=0.5, fill_color="#2A2470", fill_opacity=0.5, stroke_width=0).move_to([x, DY0 + 0.25, 0])
            self.add(inter, back)
        # contents per round: (t_in, t_out, car door)
        rounds = [(0.0, self.T["walk"] - 0.1, 1), (self.T["walk"] - 0.05, self.T["why"] - 0.3, 0),
                  (self.T["why"] - 0.25, self.SW1, 1), (self.SW3, END + 1, 1)]
        tw = w("walk1", "car")
        for k, (a, b, car) in enumerate(rounds):
            for d in range(3):
                ic = lit(car_icon(1.7), AMBER, 0.3, 0.3) if d == car else goat_icon(1.4)
                ic.move_to([DX[d], DY0 + 0.75, 0])
                if k == 1:  # walk: the car is hidden behind door one in front of you
                    self.arrive(ic, tw + (0.0 if d == car else 0.5 + 0.2 * d), (0, 1.2), 0.6)
                self.win(ic, a, b, fade=0.05)
        # door open intervals
        O = {0: [], 1: [], 2: []}
        O[2] += [(w("setup", "opens"), w("history", "In") - 0.2), (w("test", "opens"), self.T["walk"] - 0.55)]
        O[2] += [(w("walk1", "opens"), w("walk2", "Second") - 0.4)]
        O[1] += [(w("walk1", "and") + 0.0, w("walk2", "Second") - 0.4)]
        O[2] += [(w("walk2", "open"), w("walk3", "Third") - 0.4)]
        O[0] += [(w("walk2", "land"), w("walk3", "Third") - 0.4)]
        O[1] += [(w("walk3", "open"), w("count", "Count"))]
        O[0] += [(w("walk3", "and"), w("count", "Count"))]
        O[2] += [(w("why", "opens", 2), self.SW1 + 1)]
        O[2] += [(w("finale", "opens"), END + 5)]
        O[1] += [(w("finale", "without"), END + 5)]
        self.opens = O
        X = {0: [], 1: [], 2: []}  # x-ray: the panel turns to glass
        for d in range(3):
            X[d].append((w("hook", "One"), w("hook", "And") + 0.2))
            X[d].append((w("walk1", "car") - 0.1, w("walk1", "First") - 0.3))
        X[0].append((w("walk2", "Door"), w("walk2", "so") + 0.2))
        self.xr = X

        def opened(d, t):
            return max([gate(t, a, a + 0.55, b, b + 0.45) for a, b in O[d]] + [0.0])

        def xray(d, t):
            return max([gate(t, a, a + 0.35, b, b + 0.35) for a, b in X[d]] + [0.0])
        self.opened, self.xray = opened, xray

        def panels():
            t = self.t()
            g = VGroup()
            if not self.stage_on(t):
                return g
            for d, x in enumerate(DX):
                a, xr = opened(d, t), xray(d, t)
                xl = x - DW / 2
                wd = DW * (1 - 0.86 * a)
                dd = 0.24 * math.sin(a * PI / 2)

                def P(u, v):
                    return (xl + wd * u, (DY0 - dd * u) + ((DY1 + dd * u) - (DY0 - dd * u)) * v)
                op = 1 - 0.8 * xr
                g.add(polys([[P(0, 0), P(1, 0), P(1, 1), P(0, 1)]], fill_color=interpolate_color(ManimColor(PANEL), ManimColor("#1A1546"), a),
                            fill_opacity=op, stroke_color=PANEL_EDGE, stroke_width=2, stroke_opacity=0.5 + 0.5 * op))
                g.add(polys([[P(0.14, 0.55), P(0.86, 0.55), P(0.86, 0.9), P(0.14, 0.9)],
                             [P(0.14, 0.08), P(0.86, 0.08), P(0.86, 0.45), P(0.14, 0.45)]], fill_opacity=0,
                            stroke_color=INSET, stroke_width=2.5, stroke_opacity=op))
                kx, ky = P(0.87, 0.47)
                g.add(Circle(0.065 * (1 - 0.6 * a), fill_color="#C9A85A", fill_opacity=op, stroke_width=0).move_to([kx, ky, 0]))
            return g
        self.add(redraw(panels))
        for d, x in enumerate(DX):
            fr = RoundedRectangle(corner_radius=0.08, width=DW + 0.24, height=DH + 0.18, fill_opacity=0,
                                  stroke_color=AXIS, stroke_width=5).move_to([x, DY0 + DH / 2 + 0.07, 0])
            pl = txt(str(d + 1), 0.42, INK, MATH_FONT).move_to([x, DY1 + 0.55, 0])
            self.add(fr, lit(pl, INK, 0.12, 0.2))
        BP = np.array(self.bulb_pts())

        def bulbs():
            t = self.t()
            if not self.stage_on(t):
                return VGroup()
            ph = int(math.floor((t - ANCHOR) / BEAT)) % 2
            idx = np.arange(len(BP)) % 2 == ph
            return VGroup(polys([octo(x, y, 0.045) for x, y in BP[idx]], fill_color=AMBER, fill_opacity=0.95, stroke_width=0),
                          polys([octo(x, y, 0.04) for x, y in BP[~idx]], fill_color=AMBER, fill_opacity=0.25, stroke_width=0))
        self.add(redraw(bulbs))
        # highlights: (door, t0, t1, colour)
        HL = [(0, w("myth", "Two"), w("myth", "Right") + 0.6, INK), (1, w("myth", "doors"), w("myth", "Right") + 0.6, INK),
              (0, w("walk2", "Door"), w("walk2", "so") + 0.3, AMBER), (1, w("contrast", "point"), self.SW1, AMBER)]

        def highlights():
            t = self.t()
            g = VGroup()
            for d, a, b, c in HL:
                al = gate(t, a, a + 0.3, b, b + 0.4)
                if al > 0.02:
                    r = RoundedRectangle(corner_radius=0.1, width=DW + 0.5, height=DH + 0.42, fill_opacity=0,
                                         stroke_color=c, stroke_width=3, stroke_opacity=al).move_to([DX[d], DY0 + DH / 2 + 0.07, 0])
                    g.add(r.copy().set_stroke(width=16, opacity=0.15 * al), r)
            return g
        self.add(redraw(highlights))
        self.build_vials()

    def build_vials(self):
        L = [Track(0.0) for _ in range(3)]
        A = [Track(0.0) for _ in range(3)]
        lab = [[], [], []]
        tm = w("myth", "fifty-fifty")
        for d in (0, 1):
            A[d].to(tm - 0.3, tm, 1.0).to(w("history", "In") - 0.4, w("history", "In"), 0.0)
            L[d].to(tm - 0.1, tm + 0.7, 0.5)
            lab[d].append((tm, "1/2"))
        L[0].to(w("history", "In"), w("history", "In") + 0.1, 0.0)
        L[1].to(w("history", "In"), w("history", "In") + 0.1, 0.0)
        th = w("why", "Here's")
        for d in range(3):
            A[d].to(th, th + 0.4, 1.0).to(self.SW1 - 0.1, self.SW1, 0.0)
            L[d].to(th + 0.1 + 0.15 * d, th + 0.9 + 0.15 * d, 1 / 3)
            lab[d].append((th + 0.6, "1/3"))
        tp0 = w("why", "chance", 1)
        self.pour = (tp0, w("why", "shut") + 0.1)
        L[2].to(tp0, w("why", "shut"), 0.0)
        L[1].to(tp0 + 0.5, w("why", "shut") + 0.3, 2 / 3)
        lab[2].append((w("why", "shut"), "0"))
        lab[1].append((w("why", "shut") + 0.2, "2/3"))
        L[2].to(self.SW1 + 0.1, self.SW1 + 0.2, 1 / 3)  # reset unseen under the iris
        tf = w("finale", "Two", 1) + 0.0
        tf = w("finale", "fifty-fifty") - 1.6
        for d, v, s in [(0, 1 / 3, "1/3"), (1, 2 / 3, "2/3"), (2, 0.0, "0")]:
            L[d].to(self.SW3, self.SW3 + 0.05, 0.0)
            A[d].to(tf, tf + 0.4, 1.0)
            L[d].to(tf + 0.2, tf + 1.2, v)
            lab[d].append((tf + 0.5, s))
        self.vL, self.vA = L, A

        def vials():
            t = self.t()
            g = VGroup()
            if not self.stage_on(t):
                return g
            for d in range(3):
                a = A[d](t)
                if a < 0.02:
                    continue
                x = VX[d]
                lev = L[d](t)
                col = ICE if (d == 0 and t < self.SW3 + 1e9 and lab[d] and t > w("why", "Here's")) else AMBER
                col = AMBER
                glass = RoundedRectangle(corner_radius=0.1, width=VW, height=VH, fill_color=INK, fill_opacity=0.05 * a,
                                         stroke_color=INK, stroke_width=2, stroke_opacity=0.45 * a).move_to([x, VY0 + VH / 2, 0])
                g.add(glass)
                if lev > 0.004:
                    h = (VH - 0.08) * lev
                    shimmer = 0.02 * math.sin(6 * t + d)
                    top = VY0 + 0.04 + h
                    sand = polys([[(x - VW / 2 + 0.05, VY0 + 0.04), (x + VW / 2 - 0.05, VY0 + 0.04),
                                   (x + VW / 2 - 0.05, top + shimmer), (x - VW / 2 + 0.05, top - shimmer)]],
                                 fill_color=col, fill_opacity=0.95 * a, stroke_width=0)
                    halo = polys([rect(x, VY0 + 0.04 + h / 2, VW + 0.22, h + 0.2)], fill_color=col, fill_opacity=0.10 * a, stroke_width=0)
                    g.add(halo, sand)
                s = steps(lab[d], t)
                if s:
                    since = t - max(tk for tk, v in lab[d] if t >= tk)
                    la = a * ease(since / 0.3)
                    g.add(gl(s, 0.34, ICE if d == 0 and s == "1/3" else (AMBER if s == "2/3" else INK), MATH_FONT).move_to([x, DY1 + 0.55, 0]).set_opacity(la))
            # the pour: door 3's sand arcs over into door 2's glass
            p0, p1 = self.pour
            if p0 <= t <= p1 + 0.8:
                src = np.array([VX[2], VY0 + VH * L[2](t) + 0.1])
                dst = np.array([VX[1], VY0 + VH * L[1](t) + 0.05])
                ctrl = np.array([(VX[1] + VX[2]) / 2, 1.9])
                quads = []
                for i in range(46):
                    u = (t - p0 - i * 0.05) / 0.75
                    if 0 < u < 1:
                        p = (1 - u) ** 2 * src + 2 * (1 - u) * u * ctrl + u * u * dst
                        quads.append(rect(p[0] + 0.03 * math.sin(i * 7.3), p[1], 0.06, 0.06))
                g.add(polys(quads, fill_color=AMBER, fill_opacity=0.95, stroke_width=0))
            return g
        self.add(redraw(vials))

    # ---------------- host and you ----------------
    def build_actors(self):
        host = Actor((HOME + 2.5, HOST_Y))
        side = lambda d: DX[d] - 1.68
        host.mv(w("setup", "The") - 0.2, w("setup", "knows"), (HOME, HOST_Y))
        host.mv(w("setup", "walks"), w("setup", "opens") - 0.1, (side(2), HOST_Y), lift=0.12)
        host.mv(w("myth", "Most"), w("myth", "stay") + 0.6, (HOME, HOST_Y))
        for sec, a, op, back in [("test", "always", "opens", "goat"), ("walk1", "host", "opens", "switch"),
                                 ("walk2", "so", "open", "switch"), ("walk3", "He's", "open", "switch")]:
            dd = 1 if sec == "walk3" else 2
            host.mv(w(sec, op) - 1.3, w(sec, op) - 0.05, (side(dd), HOST_Y), lift=0.12)
            host.mv(w(sec, back) + 0.1, w(sec, back) + 1.0, (HOME, HOST_Y))
        host.mv(w("why", "opens", 2) - 1.3, w("why", "opens", 2) - 0.05, (side(2), HOST_Y), lift=0.12)
        host.mv(w("why", "moves"), w("why", "shut") + 0.4, (HOME, HOST_Y))
        host.mv(w("finale", "The") - 0.6, w("finale", "opens") - 0.05, (side(2), HOST_Y), lift=0.12)
        host.mv(w("finale", "And") , w("finale", "you", 2), (HOME, HOST_Y))
        ha = Track(0.0).to(w("setup", "The") - 0.2, w("setup", "host"), 1.0)
        ha.to(w("contrast", "host") - 0.2, w("contrast", "host") + 0.3, 0.3).to(w("contrast", "Ours") - 0.2, w("contrast", "Ours") + 0.2, 1.0)
        arm = Track(-90.0).to(w("contrast", "forced") - 0.2, w("contrast", "point"), 158.0).to(self.SW1, self.SW1 + 0.1, -90.0)
        lean = Track(0.0).to(w("setup", "leans"), w("setup", "in"), -8.0).to(w("myth", "Most") - 0.5, w("myth", "Most"), 0.0)

        def host_fn():
            t = self.t()
            a = ha(t)
            if a < 0.02 or not self.stage_on(t):
                return VGroup()
            x, y = host.at(t)[:2]
            g = VGroup()
            g.add(Ellipse(width=1.1, height=0.18, fill_color=BLACK, fill_opacity=0.35 * a, stroke_width=0).move_to([x, DY0, 0]))
            legs = polys([rect(x - 0.13, y + 0.25, 0.2, 0.5), rect(x + 0.13, y + 0.25, 0.2, 0.5)], fill_color="#1A1540",
                         fill_opacity=a, stroke_width=0)
            body = polys([[(x - 0.42, y + 0.48), (x + 0.42, y + 0.48), (x + 0.34, y + 1.62), (x - 0.34, y + 1.62)]],
                         fill_color=ROSE, fill_opacity=a, stroke_width=0)
            lap = polys([[(x - 0.1, y + 1.62), (x + 0.1, y + 1.62), (x, y + 1.1)]], fill_color="#FFE3E8", fill_opacity=a, stroke_width=0)
            tie = polys([[(x, y + 1.5), (x - 0.15, y + 1.6), (x - 0.15, y + 1.4)], [(x, y + 1.5), (x + 0.15, y + 1.6), (x + 0.15, y + 1.4)]],
                        fill_color=AMBER, fill_opacity=a, stroke_width=0)
            head = Circle(0.26, fill_color="#F2D7C9", fill_opacity=a, stroke_width=0).move_to([x, y + 1.95, 0])
            hair = polys([[(x - 0.27, y + 1.98), (x + 0.27, y + 1.98), (x + 0.22, y + 2.18), (x - 0.22, y + 2.18)]],
                         fill_color="#2B2140", fill_opacity=a, stroke_width=0)
            ang = math.radians(arm(t))
            sx, sy = x - 0.36, y + 1.5
            ex, ey = sx + 0.85 * math.cos(ang), sy + 0.85 * math.sin(ang)
            nx, ny = -math.sin(ang) * 0.08, math.cos(ang) * 0.08
            arm_m = polys([[(sx + nx, sy + ny), (ex + nx, ey + ny), (ex - nx, ey - ny), (sx - nx, sy - ny)]], fill_color=ROSE,
                          fill_opacity=a, stroke_width=0)
            hand = Circle(0.08, fill_color="#F2D7C9", fill_opacity=a, stroke_width=0).move_to([ex, ey, 0])
            fig = VGroup(legs, body, lap, tie, arm_m, hand, head, hair)
            fig.rotate(math.radians(lean(t)), about_point=[x, y, 0])
            g.add(fig)
            tp = w("contrast", "point")
            if t > tp:
                b = gate(t, tp, tp + 0.4, self.SW1 - 0.6, self.SW1)
                g.add(Line([ex, ey, 0], [DX[1] + 0.6, 0.0, 0], stroke_color=AMBER, stroke_width=3, stroke_opacity=0.6 * b))
            return g

        # you: an ICE spotlight on your door
        sel = Track(DX[0])
        sa = Track(0.0).to(w("setup", "pick"), w("setup", "pick") + 0.4, 1.0)
        for sec, word, d in [("walk1", "switch", 1), ("walk2", "pick", 1), ("walk2", "switch", 0), ("walk3", "pick", 2),
                             ("walk3", "switch", 0), ("why", "pick", 0), ("finale", "pick", 0), ("finale", "switch", 1)]:
            sel.to(w(sec, word), w(sec, word) + (0.35 if sec == "finale" else 0.7), DX[d])
        sa.to(w("walk2", "Second") - 0.6, w("walk2", "Second") - 0.3, 0.0).to(w("walk2", "pick"), w("walk2", "pick") + 0.3, 1.0)
        sa.to(w("walk3", "Third") - 0.6, w("walk3", "Third") - 0.3, 0.0).to(w("walk3", "pick"), w("walk3", "pick") + 0.3, 1.0)
        sa.to(w("count", "Count") - 0.3, w("count", "Count"), 0.0).to(w("why", "pick"), w("why", "pick") + 0.3, 1.0)
        sa.to(self.SW1 - 0.2, self.SW1, 0.0).to(w("finale", "pick"), w("finale", "pick") + 0.3, 1.0)

        def you_fn():
            t = self.t()
            a = sa(t)
            if a < 0.02 or not self.stage_on(t):
                return VGroup()
            x = sel(t)
            cone = Polygon([x - 0.3, 4.3, 0], [x + 0.3, 4.3, 0], [x + 1.35, DY0, 0], [x - 1.35, DY0, 0], fill_color=ICE,
                           fill_opacity=0.07 * a, stroke_width=0)
            pool = Ellipse(width=2.8, height=0.42, fill_color=ICE, fill_opacity=0.22 * a, stroke_width=0).move_to([x, DY0, 0])
            fr = RoundedRectangle(corner_radius=0.1, width=DW + 0.36, height=DH + 0.3, fill_opacity=0, stroke_color=ICE,
                                  stroke_width=4, stroke_opacity=a).move_to([x, DY0 + DH / 2 + 0.07, 0])
            tag = gl("YOU", 0.2, ICE).move_to([x - 0.62, DY1 + 0.55, 0]).set_opacity(a)
            return VGroup(cone, pool, fr.copy().set_stroke(width=18, opacity=0.14 * a), fr, tag)
        self.add(redraw(you_fn), redraw(host_fn))
        # "do you want to switch to door two?"
        arc = CurvedArrow([DX[0] + 0.3, DY1 + 0.95, 0], [DX[1] - 0.3, DY1 + 0.95, 0], angle=-0.9, color=ICE, stroke_width=5,
                          tip_length=0.22)
        self.win(lit(arc, ICE, 0.12, 0.3), w("setup", "switch"), w("myth", "Most") + 0.4)
        # test: never your door
        tx = w("test", "didn't")
        cross = polys([[(-0.22, -0.3), (-0.3, -0.22), (0.22, 0.3), (0.3, 0.22)], [(-0.3, 0.22), (-0.22, 0.3), (0.3, -0.22), (0.22, -0.3)]],
                      fill_color=ROSE, fill_opacity=0.95, stroke_width=0).move_to([DX[0], DY0 + DH / 2, 0])
        self.pop(cross, tx)
        self.win(cross, tx, self.T["walk"] - 0.6)

    # ---------------- sets under the iris ----------------
    def build_cover(self):
        img = ImageMobject(background_png()).scale_to_fit_width(FW * 1.3)
        sw1, sw3 = self.SW1, self.SW3
        t_fin = w("finale", "Switch", 2) if False else None

        def upd(m):
            t = self.t()
            m.set_opacity(1.0 if sw1 <= t < sw3 else 0.0)
            m.move_to(self.frame_cam.get_center())
        img.add_updater(upd)
        upd(img)
        self.add(img)
        self.cover = img

    def build_hundred(self):
        on0, on1 = self.SW1, self.SW2
        cx = lambda i: -6.3 + (i % 20) * 0.5
        cy = lambda i: 1.75 - (i // 20) * 0.9
        YOURS, OTHER = 22, 73
        rng = np.random.default_rng(11)
        rest = [i for i in range(100) if i not in (YOURS, OTHER)]
        first3 = [5, 47, 88]
        tail = [i for i in rest if i not in first3]
        tail.sort(key=lambda i: (i // 20) * 0.6 + (i % 20) * 0.1 + rng.uniform(0, 0.8))
        tg = [w("hundred", "Goat", 1), w("hundred", "Goat", 2), w("hundred", "Goat", 3)]
        t_tail0, t_tail1 = tg[2] + 0.3, w("hundred", "Two") - 0.4
        topen = {i: t for i, t in zip(first3, tg)}
        for k, i in enumerate(tail):
            topen[i] = t_tail0 + (t_tail1 - t_tail0) * (k / len(tail)) ** 0.8
        tin = w("hundred", "Then")
        tpop = {i: tin + 0.4 + 1.4 * (((i % 20) + (i // 20) * 2) / 27) for i in range(100)}
        tdim = w("hundred", "Two")
        t74 = w("hundred", "seventy-four")
        tpick = w("hundred", "pick")
        VXY, VX74 = 4.75, 6.15
        VH2, VB = 3.6, -2.1
        arrived = sorted(t + 0.75 for t in topen.values())
        L74 = lambda t: (1 + np.searchsorted(arrived, t)) / 100
        tyou = w("hundred", "chance")

        def hundred():
            t = self.t()
            g = VGroup()
            if not (on0 <= t < on1):
                return g
            closed, inter, goats, rims = [], [], [], []
            dim = 1 - 0.55 * ease((t - tdim) / 0.8)
            for i in range(100):
                if t < tpop[i]:
                    continue
                s = ease((t - tpop[i]) / 0.35)
                x, y = cx(i), cy(i)
                wd, hh = 0.36 * s, 0.62 * s
                a = ease((t - topen[i]) / 0.3) if i in topen else 0.0
                if a > 0:
                    inter.append(rect(x, y, wd, hh))
                    goats.append((x - 0.02, y - 0.2))
                    closed.append([(x - wd / 2, y - hh / 2), (x - wd / 2 + wd * (1 - 0.85 * a), y - hh / 2 - 0.04 * a),
                                   (x - wd / 2 + wd * (1 - 0.85 * a), y + hh / 2 + 0.04 * a), (x - wd / 2, y + hh / 2)])
                else:
                    closed.append(rect(x, y, wd, hh))
            g.add(polys(inter, fill_color=INTERIOR, fill_opacity=1, stroke_color=AXIS, stroke_width=1.5, stroke_opacity=dim))
            g.add(mini_goats(goats, 0.17, fill_color=GOATC, fill_opacity=0.85 * dim, stroke_width=0))
            g.add(polys(closed, fill_color=PANEL, fill_opacity=1, stroke_color=PANEL_EDGE, stroke_width=1.5))
            if t > tpick:
                a = ease((t - tpick) / 0.3)
                r = RoundedRectangle(corner_radius=0.05, width=0.5, height=0.78, fill_opacity=0, stroke_color=ICE,
                                     stroke_width=3.5, stroke_opacity=a).move_to([cx(YOURS), cy(YOURS), 0])
                g.add(r.copy().set_stroke(width=12, opacity=0.2 * a), r, gl("23", 0.2, ICE).move_to([cx(YOURS), cy(YOURS) + 0.55, 0]).set_opacity(a))
            if t > t74:
                a = ease((t - t74) / 0.3) * (0.75 + 0.25 * math.sin(5 * t))
                r = RoundedRectangle(corner_radius=0.05, width=0.5, height=0.78, fill_opacity=0, stroke_color=AMBER,
                                     stroke_width=3.5, stroke_opacity=a).move_to([cx(OTHER), cy(OTHER), 0])
                g.add(r.copy().set_stroke(width=12, opacity=0.25 * a), r, gl("74", 0.2, AMBER).move_to([cx(OTHER), cy(OTHER) + 0.55, 0]).set_opacity(a))
            # flying sand specks: every opened door sends its chance to door 74's glass
            quads = []
            for i, to in topen.items():
                u = (t - to - 0.1) / 0.65
                if 0 < u < 1:
                    p0 = np.array([cx(i), cy(i)])
                    p2 = np.array([VX74, VB + VH2 * L74(t)])
                    c1 = np.array([(p0[0] + p2[0]) / 2, 3.3])
                    p = (1 - u) ** 2 * p0 + 2 * (1 - u) * u * c1 + u * u * p2
                    quads.append(rect(p[0], p[1], 0.07, 0.07))
            g.add(polys(quads, fill_color=AMBER, fill_opacity=0.95, stroke_width=0))
            # the two glasses
            for x, lev, col, lab, ta, s in [(VXY, 0.01, ICE, "door 23", tyou, "1/100"), (VX74, L74(t) if t > tg[0] else 0.01, AMBER, "door 74", t74, "99/100")]:
                a = ease((t - tyou + 0.3) / 0.4) if x == VXY else ease((t - tg[0] + 0.6) / 0.4)
                if a <= 0:
                    continue
                g.add(RoundedRectangle(corner_radius=0.1, width=0.5, height=VH2, fill_color=INK, fill_opacity=0.05 * a,
                                       stroke_color=INK, stroke_width=2, stroke_opacity=0.45 * a).move_to([x, VB + VH2 / 2, 0]))
                h = (VH2 - 0.08) * lev
                g.add(polys([rect(x, VB + 0.04 + h / 2, 0.7, h + 0.2)], fill_color=col, fill_opacity=0.12 * a, stroke_width=0))
                g.add(polys([rect(x, VB + 0.04 + h / 2, 0.4, h)], fill_color=col, fill_opacity=0.95 * a, stroke_width=0))
                g.add(gl(lab, 0.17, DIM).move_to([x, VB - 0.3, 0]).set_opacity(a))
                tl = w("reveal", "hundred") if x == VXY else w("reveal", "holds")
                if x == VXY and t > tyou:
                    tl = min(tl, w("hundred", "hundred", 2))
                if t > tl:
                    la = ease((t - tl) / 0.35)
                    g.add(gl(s, 0.36, col, MATH_FONT).move_to([x, VB + VH2 + 0.35, 0]).set_opacity(la))
            return g
        self.add(redraw(hundred))
        q50 = VGroup(txt("50 / 50", 1.0, INK, MATH_FONT), txt("?", 1.0, ROSE, MATH_FONT)).arrange(RIGHT, buff=0.3)
        self.pop(q50, w("hundred", "Still") - 0.2, 0.35)
        self.win(q50, w("hundred", "Still") - 0.2, tin + 0.3, fade=0.15)
        same = txt("three doors: the same, with smaller numbers", 0.26, DIM).move_to([-1.55, -2.55, 0])
        self.win(same, w("reveal", "Three"), self.SW2)

    def build_chart(self):
        on0, on1 = self.SW2, self.SW3
        X0, X1, Y0, Y1 = -5.6, 5.0, -2.1, 2.5
        t0, t1 = w("machine", "machine") - 0.2, w("machine", "three", 2) + 0.2
        tax = on0 - 0.8

        def n_at(t):
            return int(1000 * ease((t - t0) / (t1 - t0)) ** 1.0) if t > t0 else 0

        def P(k, r):
            return np.array([X0 + (X1 - X0) * k / 1000, Y0 + (Y1 - Y0) * r, 0])

        def chart():
            t = self.t()
            g = VGroup()
            if not (on0 <= t < on1):
                return g
            a = ease((t - tax) / 0.8)
            g.add(RoundedRectangle(corner_radius=0.2, width=X1 - X0 + 1.6, height=Y1 - Y0 + 1.0, fill_color=INK,
                                   fill_opacity=0.07 * a, stroke_color=AXIS, stroke_width=2, stroke_opacity=0.6 * a)
                  .move_to([(X0 + X1) / 2 - 0.2, (Y0 + Y1) / 2 + 0.1, 0]))
            g.add(Line(P(0, 0), P(1000, 0), stroke_color=AXIS, stroke_width=3, stroke_opacity=a),
                  Line(P(0, 0), P(0, 1), stroke_color=AXIS, stroke_width=3, stroke_opacity=a))
            for r, s, c in [(1 / 3, "1/3", ICE), (2 / 3, "2/3", AMBER), (0.5, "1/2", DIM)]:
                xs = np.linspace(X0, X1, 60)
                A_ = np.c_[xs[:-1:2], np.full(30, P(0, r)[1]), np.zeros(30)]
                B_ = np.c_[xs[1::2], np.full(30, P(0, r)[1]), np.zeros(30)]
                g.add(segments(A_, B_, stroke_color=c, stroke_width=2, stroke_opacity=(0.35 if r != 0.5 else 0.2) * a))
                g.add(gl(s, 0.28, c, MATH_FONT).move_to(P(0, r) + LEFT * 0.45).set_opacity(a))
            g.add(gl("games played", 0.17, DIM).move_to(P(1000, 0) + DOWN * 0.3 + LEFT * 0.9).set_opacity(a))
            g.add(gl("wins", 0.17, DIM).move_to(P(0, 1) + UP * 0.25).set_opacity(a))
            n = n_at(t)
            if n >= 2:
                ks = np.unique(np.r_[np.arange(1, min(n, 60) + 1), np.linspace(1, n, min(n, 400)).astype(int)])
                for cum, c, tl in [(CUM_STAY, ICE, w("machine", "stays")), (CUM_SW, AMBER, w("machine", "switches"))]:
                    pts = np.array([P(k, cum[k - 1] / k) for k in ks])
                    line = VMobject(stroke_color=c, stroke_width=4).set_points_as_corners(pts)
                    g.add(line.copy().set_stroke(width=14, opacity=0.15), line)
                    tip = pts[-1]
                    g.add(Circle(0.16, fill_color=c, fill_opacity=0.25, stroke_width=0).move_to(tip),
                          Circle(0.07, fill_color=c, fill_opacity=1, stroke_width=0).move_to(tip))
            # tallies, numbers counting up
            for x, nm, cum, c, tl in [(-3.2, "ALWAYS STAY", CUM_STAY, ICE, w("machine", "stays")),
                                      (2.0, "ALWAYS SWITCH", CUM_SW, AMBER, w("machine", "switches"))]:
                la = ease((t - tax - 0.3) / 0.5) * (0.45 + 0.55 * ease((t - tl + 0.2) / 0.4))
                if la <= 0:
                    continue
                v = int(cum[n - 1]) if n else 0
                g.add(gl(nm, 0.2, c).move_to([x, 3.55, 0]).set_opacity(la))
                g.add(gl(f"{v} wins", 0.36, INK).move_to([x, 3.1, 0]).set_opacity(la))
            if n:
                g.add(gl(f"{n:,} games", 0.22, DIM).move_to([-0.6, 3.55, 0]).set_opacity(a))
            return g
        self.add(redraw(chart))

    # ---------------- cards (after the action) ----------------
    def build_cards(self):
        rule = VGroup(txt("switch", 0.36, INK, MATH_FONT), Arrow(LEFT * 0.4, RIGHT * 0.4, color=AMBER, buff=0, stroke_width=5,
                                                                   max_tip_length_to_length_ratio=0.35),
                      txt("win 2 of 3", 0.36, AMBER, MATH_FONT)).arrange(RIGHT, buff=0.25).move_to([0, -1.25, 0])
        self.hud(rule, w("count", "out"), w("count", "fifty-fifty") + 2.0)
        not50 = txt("not 50 / 50", 0.3, ROSE).move_to([0, -2.1, 0])
        self.hud(not50, w("count", "Not"), w("count", "fifty-fifty") + 2.0)
        rule2 = VGroup(txt("host: never your door, never the car", 0.3, INK, MATH_FONT)).move_to([0, 3.35, 0])
        self.hud(rule2, w("test", "it's") , self.T["walk"] - 0.3)
        # contrast inset: a host who doesn't know
        self.inset()
        # finale: the name, then the freeze on the payoff
        nm = txt("The Monty Hall problem", 0.42, INK, MATH_FONT).move_to([0, 3.0, 0])
        self.hud(nm, w("finale", "Monty"), w("finale", "switch", 2) - 0.2)
        tF = w("finale", "switch", 2)
        veil = Rectangle(width=FW * 1.3, height=FH * 1.3, fill_color=BG, fill_opacity=0.82, stroke_width=0)
        self.win(self.pin(veil), tF - 0.1, None, fade=0.6)
        big = txt("2/3", 2.0, AMBER, MATH_FONT).move_to([0, 0.5, 0])
        self.win(self.pin(lit(big, AMBER, 0.35, 0.4)), tF + 0.1, None, fade=0.5)
        sub = txt("Always switch.", 0.42, INK, MATH_FONT).move_to([0, -1.1, 0])
        self.win(self.pin(sub), w("finale", "three", 2), None, fade=0.5)
        fin = ImageMobject(background_png()).scale_to_fit_width(FW * 1.3)
        tz = END - 3.6

        def upd(m):
            m.set_opacity(ease((self.t() - tz) / 3.0))
            m.move_to(self.frame_cam.get_center())
        fin.add_updater(upd)
        upd(fin)
        self.add(fin)

    def inset(self):
        t_in, t_out = w("contrast", "host") - 0.3, w("contrast", "Ours") - 0.1
        C = np.array([3.55, 2.75, 0])
        panel = Rectangle(width=5.2, height=2.25, fill_opacity=0, stroke_width=0).move_to(C)
        title = txt("a host who doesn't know", 0.2, DIM).move_to(C + UP * 0.85)
        self.hud(VGroup(panel, title), t_in, t_out)
        tA, tB = w("contrast", "random"), w("contrast", "With")
        tcar = w("contrast", "car")
        t50 = w("contrast", "fifty-fifty")

        def fn():
            t = self.t()
            g = VGroup()
            a = gate(t, t_in + 0.1, t_in + 0.4, t_out - 0.2, t_out + 0.1)
            if a <= 0.01:
                return g
            for j in range(3):
                x = C[0] - 1.1 + 1.1 * j
                y = C[1] - 0.15
                if t < tB:
                    op = ease((t - tcar + 0.5) / 0.4) if j == 1 else 0.0
                    content = AMBER
                else:
                    op = ease((t - tB - 0.6) / 0.4) if j == 2 else 0.0
                    content = GOATC
                g.add(polys([rect(x, y, 0.55, 0.9)], fill_color=INTERIOR, fill_opacity=a, stroke_width=0))
                if op > 0:
                    if content == AMBER:
                        g.add(car_icon(0.5).move_to([x, y - 0.25, 0]).set_opacity(a * op))
                    else:
                        g.add(goat_icon(0.45).move_to([x, y - 0.25, 0]).set_opacity(a * op))
                wd = 0.55 * (1 - 0.85 * op)
                g.add(polys([[(x - 0.275, y - 0.45), (x - 0.275 + wd, y - 0.45 - 0.05 * op), (x - 0.275 + wd, y + 0.45 + 0.05 * op),
                              (x - 0.275, y + 0.45)]], fill_color=PANEL, fill_opacity=a, stroke_color=PANEL_EDGE, stroke_width=1.5,
                            stroke_opacity=a))
                if j == 0:
                    g.add(RoundedRectangle(corner_radius=0.05, width=0.7, height=1.05, fill_opacity=0, stroke_color=ICE,
                                           stroke_width=3, stroke_opacity=a).move_to([x, y, 0]))
            # the die: he picks at random
            dx = C[0] - 2.15
            spin = 40 * math.sin(3 * t) if t < tB + 1 else 0
            die = Square(0.42, fill_color=INK, fill_opacity=a, stroke_width=0).rotate(math.radians(spin)).move_to([dx, C[1] - 0.15, 0])
            g.add(die)
            for px, py in [(-0.1, 0.1), (0.1, -0.1), (0, 0)]:
                g.add(Circle(0.035, fill_color=SCREEN, fill_opacity=a, stroke_width=0).move_to(die.get_center() + np.array([px, py, 0])))
            if tcar + 0.3 < t < tB:
                b = a * ease((t - tcar - 0.3) / 0.3)
                g.add(gl("game ruined", 0.2, ROSE).move_to(C + DOWN * 0.85).set_opacity(b))
            if t > t50:
                b = a * ease((t - t50) / 0.3)
                g.add(gl("1/2", 0.26, INK, MATH_FONT).move_to([C[0] - 1.1, C[1] - 0.85, 0]).set_opacity(b),
                      gl("1/2", 0.26, INK, MATH_FONT).move_to([C[0], C[1] - 0.85, 0]).set_opacity(b))
            return self.screen(g)
        self.add(redraw(fn))

    # ================= camera =================
    def camera_plan(self):
        self.shot(0.0, (0.0, 1.0), 3.6, dur=0.01)                       # extreme close-up: plaque 2 and its bulbs
        self.shot(w("hook", "Three") + 0.1, (0.0, 0.55), 1.0, dur=2.6, rate=rate_functions.ease_in_out_sine)
        self.shot(w("setup", "pick") - 0.2, (-2.6, -0.2), 1.3, dur=1.0)
        self.shot(w("setup", "host") - 0.2, (1.2, 0.3), 1.1, dur=1.2)
        self.shot(w("setup", "opens") - 0.3, (2.6, -0.5), 1.45, dur=0.9)
        self.shot(w("setup", "Then") , (0.6, 0.4), 1.05, dur=1.2)
        self.shot(w("myth", "Two"), (-1.85, -0.3), 1.25, dur=1.0)
        self.shot(w("myth", "So") - 0.2, (-1.2, 0.6), 1.3, dur=2.6, rate=rate_functions.ease_in_out_sine)
        self.shot(w("history", "In") - 0.3, SC, 2.15, dur=1.4)
        self.wide(w("test", "So") - 0.1, dur=1.3)
        self.shot(w("walk1", "and") - 0.3, (0.0, -0.5), 1.3, dur=0.8)
        self.wide(w("walk1", "lose") + 0.8, dur=0.9)
        self.shot(w("walk2", "land") - 0.4, (-3.7, -0.5), 1.35, dur=0.8)
        self.wide(w("walk2", "car", 2) + 0.9, dur=0.9)
        self.shot(w("walk3", "and") - 0.4, (-3.7, -0.5), 1.35, dur=0.8)
        self.shot(w("count", "Count") - 0.4, SC + DOWN * 0.5, 1.75, dur=1.2)
        self.wide(w("count", "fifty-fifty") + 1.6, dur=1.4)
        self.shot(w("why", "other", 1) - 0.4, (1.5, 0.5), 1.12, dur=1.2)
        self.wide(w("why", "shut") + 1.0, dur=1.2)
        self.shot(self.SW1, ORIGIN, 1.0, dur=0.01)
        self.shot(self.SW3, (0.0, 1.0), 3.6, dur=0.01)                  # the finale opens on the same close-up
        self.shot(w("finale", "So") + 0.2, (0.0, 0.55), 1.0, dur=2.6, rate=rate_functions.ease_in_out_sine)
        self.shot(w("finale", "switch") - 0.3, (-1.85, -0.2), 1.2, dur=0.6)
        self.wide(w("finale", "Two", 2) - 0.2, dur=1.2)

    # ================= hits, transitions, sound =================
    def moments(self):
        self.hit(w("setup", "goat"), (DX[2], DY0 + 1.0), GOATC, 0.6, sparks=False, punch=False, sfx="thud")
        self.hit(w("count", "Switch"), SC + DOWN * 0.1, AMBER, 1.0, sfx="chime", note="G6")
        self.hit(w("hundred", "Still"), (0.0, 0.0), ROSE, 0.6, sparks=False, punch=False, sfx="thud")
        self.hit(w("reveal", "holds"), (6.15, 1.2), AMBER, 0.9, sfx="chime", note="D6")
        self.hit(w("finale", "without") + 0.35, (DX[1], DY0 + 1.0), AMBER, 1.0, sfx="chime", note="G6")
        for t in (self.IR1, self.IR2, self.IR3):
            self.transition(t, "iris", dur=0.8, at=ORIGIN, sfx="whoosh")
        # door opens
        for d, ivs in self.opens.items():
            for a, b in ivs:
                if a < END:
                    self.sfx("whoosh", at=a, soft=True)
        for sec, word in [("setup", "pick"), ("walk1", "switch"), ("walk2", "pick"), ("walk2", "switch"), ("walk3", "pick"),
                          ("walk3", "switch"), ("why", "pick"), ("finale", "pick"), ("finale", "switch")]:
            self.sfx("pop", at=w(sec, word) + 0.1)
        for k, t in enumerate(self.tally_times):
            self.sfx("tick", at=t, note=["D5", "E6", "G6"][k])
        self.sfx("thud", at=w("history", "wrong"))
        for k in range(6):
            self.sfx("tick", at=w("history", "Thousands") + 0.35 * k, note="B5", soft=True)
        for k in range(3):
            self.sfx("tick", at=w("hook", "PhDs") + 0.07 * k, note="D6", soft=True)
            self.sfx("thud", at=w("hundred", "Goat", k + 1), soft=True)
        self.sfx("riser", at=w("hundred", "Every") - 0.2, dur=2.2)
        self.sfx("riser", at=w("why", "chance", 1) - 0.4, dur=1.8)
        self.sfx("chime", at=w("why", "shut") + 0.2, note="E6")
        self.sfx("chime", at=w("machine", "three", 2), note="E6")

    pick_cue = None
