"""The SAT question with no right answer (coin rotation paradox -> the sidereal year).

Central device: NORTH STAMPS. Every coin carries a painted arrow; each time a rolling coin's arrow points north
(the brass N at the top of the felt), it presses a faint ghost of itself onto the table. Turns are counted by
stamps, never by eye. In Act 2 the N becomes a distant star, the big coin becomes the Sun, the small coin the
Earth, and its 366 star-spins are laid as a ring of tiny stamps around the orbit.
Colour roles: amber = rolling coin, its arrow and stamps (accent); ice = the fixed coin / edge turns; lime = the
extra "+1" turn the loop gives; rose only for the SAT's wrong 3.
Everything that moves is a pure function of the clock (redraw / win / shot), so chunks and peek are exact.
"""
from __future__ import annotations

import numpy as np

from base import *

FW, FH = config.frame_width, config.frame_height
W = cue
SOFT = rate_functions.ease_in_out_sine

# ---------------- worlds (who is on screen when) ----------------
IR1, IR2, IR3, IR4 = (R(t) for t in (45.0, 102.2, 122.2, 160.2))          # iris transitions (dur 0.9, covered +0.38..+0.52)
SW1, SW2, SW3, SW4 = (t + 0.45 for t in (IR1, IR2, IR3, IR4))
SPACE_IN, SPACE_OUT = R(215.2), R(295.6)                      # scale journey out to the Sun, and back to the table

# config A: the SAT pair (small coin around a big one, 3x as wide)
OA, RA, ra = np.array([0.0, 0.15, 0]), 1.5, 0.5
# config B: the race lanes (equal coins)
rb = 0.8
OB = np.array([3.5, -0.35, 0])
ROAD_Y = OB[1] - rb
ROAD0 = np.array([-6.3, OB[1], 0])
NPOS = np.array([0.0, 3.3, 0])                           # the brass north mark
# space
SUN_R, ORBIT, EARTH_R = 1.5, 5.0, 0.42
DRIFT, DAY1 = 0.05, 0.32                                 # orbit drift between laps; "day 1" angle (not to scale)
STAR_DIR = np.array([-1.0, 0, 0])                        # the reference star sits far to the left
STAR_POS = np.array([-12.6, 0.15, 0])

COIN_FACE, COIN_RIM, COIN_INK = AMBER, "#9C7420", "#3B2A08"
EDGE = interpolate_color(ManimColor(ICE), ManimColor(WHITE), 0.55)
FIX_FACE = interpolate_color(ManimColor(ICE), ManimColor(BG), 0.45)
EARTH_FACE = interpolate_color(ManimColor(ICE), ManimColor("#2E6F9E"), 0.55)


def V(x, y=0.0):
    return np.array([x, y, 0.0])


def segp(t, segs):
    """Rolling progress from keyframed segments (t0, t1, p0, p1), eased like a hand pushing a coin."""
    p = segs[0][2]
    for t0, t1, p0, p1 in segs:
        if t < t0:
            break
        if t >= t1:
            p = p1
            continue
        return p0 + (p1 - p0) * float(SOFT((t - t0) / (t1 - t0)))
    return p


def mul(m: Mobject, a: float) -> Mobject:
    """Scale every part's own opacity (safe for halo/shadow stacks, unlike set_opacity)."""
    if a >= 0.999:
        return m
    for sm in m.family_members_with_points():
        sm.set_fill(opacity=sm.get_fill_opacity() * a, family=False)
        sm.set_stroke(opacity=sm.get_stroke_opacity() * a, family=False)
    return m


class Roller:
    """A coin rolling without slipping: along a line, around the outside of a fixed coin, or inside a ring."""

    def __init__(self, kind, O, R, r, segs, start=PI / 2, direction=-1):
        self.kind, self.O, self.R, self.r, self.segs = kind, np.array(O, float), R, r, segs
        self.start, self.dir = start, direction
        self.total = self.turns_at(1.0)
        self.stamp_t = self._stamp_times()

    def turns_at(self, p):
        if self.kind == "line":
            return p * self.R / (TAU * self.r)
        return p * (self.R + self.r if self.kind == "out" else self.R - self.r) / self.r

    def state(self, t, p=None):
        p = segp(t, self.segs) if p is None else p
        if self.kind == "line":
            c = self.O + V(p * self.R)
            return c, -p * self.R / self.r, c + V(0, -self.r), p
        phi = self.start + self.dir * TAU * p
        u = V(math.cos(phi), math.sin(phi))
        if self.kind == "out":
            c, th = self.O + (self.R + self.r) * u, self.dir * TAU * p * (self.R + self.r) / self.r
        else:
            c, th = self.O + (self.R - self.r) * u, -self.dir * TAU * p * (self.R - self.r) / self.r
        return c, th, self.O + self.R * u, p

    def _stamp_times(self):
        out, k = [], 1
        t0, t1 = self.segs[0][0], self.segs[-1][1]
        for t in np.arange(t0, t1 + 0.01, 0.004):
            if self.turns_at(segp(t, self.segs)) >= k - 1e-6:
                out.append(float(t))
                k += 1
        return out

    def stamps(self, t):
        """(position, age) of every stamp pressed by time t."""
        return [(self.state(ts)[0], t - ts) for ts in self.stamp_t if ts <= t]

    def turns(self, t):
        return self.turns_at(segp(t, self.segs))


# ---------------- reusable drawn pieces (built once, copied per frame) ----------------
def coin_parts(r, face=COIN_FACE, rim=COIN_RIM, ink=COIN_INK, arrow=True):
    body = Circle(radius=r).set_fill(face, 1).set_stroke(rim, 2.5)
    under = VGroup(shadow(body, (0.05, -0.08), 0.1 + 0.06 * r, 0.55), body)
    ring = Circle(radius=0.84 * r).set_fill(opacity=0).set_stroke(rim, 1.6, opacity=0.75)
    ang = np.linspace(0, TAU, 60, endpoint=False)
    dirs = np.stack([np.cos(ang), np.sin(ang), 0 * ang], 1)
    ticks = segments(dirs * 0.9 * r, dirs * 0.985 * r, stroke_color=rim, stroke_width=1.3, stroke_opacity=0.6)
    rot = VGroup(ring, ticks)
    if arrow:
        a = r
        pts = [V(-0.075 * a, -0.5 * a), V(0.075 * a, -0.5 * a), V(0.075 * a, 0.2 * a), V(0.25 * a, 0.2 * a),
               V(0, 0.62 * a), V(-0.25 * a, 0.2 * a), V(-0.075 * a, 0.2 * a)]
        rot.add(Polygon(*pts, stroke_width=0, fill_color=ink, fill_opacity=0.92))
    sheen = Arc(radius=0.7 * r, start_angle=1.75, angle=1.1).set_stroke(WHITE, 2.4 + 2 * r, opacity=0.22)
    return under, rot, VGroup(sheen)


def draw_coin(parts, c, th, a=1.0, scale=1.0):
    under, rot, over = parts
    g = VGroup(under.copy(), rot.copy().rotate(th, about_point=ORIGIN), over.copy())
    if scale != 1.0:
        g.scale(scale, about_point=ORIGIN)
    return mul(g.shift(c), a)


def stamp_base(r, color=AMBER):
    ring = Circle(radius=r).set_fill(color, 0.07).set_stroke(color, 2.2, opacity=0.6)
    a = r
    pts = [V(-0.06 * a, -0.45 * a), V(0.06 * a, -0.45 * a), V(0.06 * a, 0.18 * a), V(0.22 * a, 0.18 * a),
           V(0, 0.56 * a), V(-0.22 * a, 0.18 * a), V(-0.06 * a, 0.18 * a)]
    return VGroup(ring, Polygon(*pts, stroke_width=0, fill_color=color, fill_opacity=0.4))


def draw_stamp(base, pos, age, a=1.0):
    k = min(1.0, max(0.0, age / 0.35))
    s = 1.22 - 0.22 * float(rate_functions.ease_out_cubic(k))
    m = base.copy().scale(s).shift(pos)
    return mul(m, a * (0.55 + 0.45 * (1 - k) + 0.0) if age < 0.35 else a)


def press_flash(pos, r, age, color=AMBER):
    """The moment of pressing: a ring that leaves the stamp."""
    g = VGroup()
    if 0 <= age < 0.5:
        q = age / 0.5
        g.add(Circle(radius=r * (1 + 0.6 * q)).move_to(pos).set_fill(opacity=0)
              .set_stroke(color, 4 * (1 - q) + 0.4, opacity=(1 - q) * 0.9))
    return g


def num(v: str, size=72, color=AMBER) -> VMobject:
    return glyphs(v, size, color)


def label(s: str, size=22, color=DIM) -> VMobject:
    return glyphs(s, size, color)


def arc_pts(O, R, a0, a1, n=80):
    a = np.linspace(a0, a1, n)
    return np.stack([O[0] + R * np.cos(a), O[1] + R * np.sin(a), 0 * a], 1)


def polyline(pts, color, width, opacity=1.0) -> VMobject:
    m = VMobject().set_points_as_corners(pts)
    return m.set_stroke(color, width, opacity=opacity).set_fill(opacity=0)


def dashed(a, b, dash=0.12, color=INK, width=2, opacity=1.0) -> VMobject:
    """A dashed line as one multi-segment VMobject (DashedLine is too slow inside per-frame redraws)."""
    a, b = np.array(a, float), np.array(b, float)
    L = float(np.linalg.norm(b - a))
    n = max(1, int(L / (2 * dash)))
    u = (b - a) / max(L, 1e-9)
    s0 = np.arange(n) * 2 * dash
    return segments(a + np.outer(s0, u), a + np.outer(np.minimum(s0 + dash, L), u), stroke_color=color,
                    stroke_width=width, stroke_opacity=opacity)


def glow_line(pts, color, width, opacity=1.0):
    return VGroup(polyline(pts, color, width * 3.2, 0.16 * opacity), polyline(pts, color, width, opacity))


class CoinRotation(BaseScene):
    def construct(self):
        self.init_stage()
        self.cast()
        self.camera_plan()
        self.statics()
        self.add(redraw(self.world_fn))
        self.add(redraw(self.hud_fn).set_z_index(10))
        self.run_to(END)
        self.finish_stage()

    # ================= the cast: every roll, keyframed on its words =================
    def cast(self):
        # Act 1A: the SAT pair (hook): a teaser nudge, then the full lap that lands "four"
        self.satA = Roller("out", OA, RA, ra, [(W("hook", "rolls"), W("hook", "wide") + 0.5, 0, 0.14),
                                               (W("wrong", "But"), W("wrong", "four"), 0.14, 1.0)])
        # race: road and loop
        L = TAU * rb
        self.road = Roller("line", ROAD0, L, rb, [(W("bet", "Coin") + 0.1, W("bet", "once"), 0, 1.0)])
        self.loop = Roller("out", OB, rb, rb, [(W("run", "arrow"), W("run", "up"), 0, 0.5),
                                               (W("run", "And"), W("run", "twice"), 0.5, 1.0)])
        # the centre-path replay (a ghost coin)
        self.ghost = Roller("out", OB, rb, rb, [(W("centre", "The") + 0.1, W("centre", "Twice") , 0, 1.0)])
        # back to the SAT: the full lap lands on "Four"
        self.satB = Roller("out", OA, RA, ra, [(W("sat", "But"), W("sat", "Four"), 0, 1.0)])
        # inside the ring
        self.inner = Roller("in", OA, RA, ra, [(W("inside", "Now"), W("inside", "Two"), 0, 1.0)])
        # finale: the small coin's lap, counted from the table
        self.satC = Roller("out", OA, RA, ra, [(W("finale", "students") , W("finale", "four"), 0, 1.0)])

        self.coinA = coin_parts(ra)
        self.coinB = coin_parts(rb)
        self.fixB = coin_parts(rb, FIX_FACE, ICE, ICE, arrow=False)
        self.earth = coin_parts(EARTH_R, EARTH_FACE, ICE, AMBER)
        self.stA, self.stB = stamp_base(ra), stamp_base(rb)
        self.stA_l, self.stB_l = stamp_base(ra, LIME), stamp_base(rb, LIME)
        self.stE = stamp_base(EARTH_R)

    # ================= camera =================
    def camera_plan(self):
        top = OA + V(0, RA + ra)
        self.shot(0.0, top + V(0, 0.02), 6.0, dur=0.01)                      # extreme close-up: arrow and milled rim
        self.shot(0.5, top + V(0, -0.05), 4.6, dur=1.0, rate=rate_functions.ease_out_sine)
        self.shot(2.6, V(-0.9, 0.35), 1.0, dur=2.4)                          # pull out: two coins, one exam card
        self.shot(8.2, V(-0.9, 0.3), 1.12, dur=3.0, rate=SOFT)                # how many times?
        self.shot(W("wrong", "So"), V(-3.6, 0.5), 1.25, dur=1.0)             # the people who wrote the test
        self.shot(W("wrong", "But") - 0.2, V(-0.6, 0.3), 1.05, dur=1.0)       # the lap
        self.hit(W("wrong", "four"), OA + V(0, RA + ra), AMBER, 0.9, sparks=False, flash=False, sfx="chime", note="D6")
        self.shot(W("wrong", "Four", 2) - 0.1, V(-4.7, 0.2), 1.7, dur=0.8)     # not one of the choices
        self.shot(W("students", "About") - 0.3, V(-3.6, -0.3), 1.2, dur=0.8)
        self.shot(W("students", "So") - 0.1, V(2.2, 0.9), 1.5, dur=1.0)       # the extra turn
        self.shot(W("students", "And", 2) - 0.2, V(0, 0.3), 0.92, dur=2.4, rate=SOFT)   # a glimpse of the orbit
        self.transition(IR1, dur=0.9, at=V(0, 0.4), sfx="whoosh")

        # race
        self.shot(SW1, V(0, 0.3), 1.0, dur=0.01)
        self.shot(W("race", "Coin") - 0.1, V(-3.8, -0.2), 1.4, dur=0.9)        # coin one: the road
        self.shot(W("race", "Coin", 2) - 0.1, V(3.4, -0.2), 1.4, dur=1.0)      # coin two: the loop
        self.wide(W("race", "Both") - 0.1, dur=1.0)
        self.shot(W("bet", "Coin") - 0.3, V(-3.6, -0.2), 1.4, dur=0.8)         # coin one rolls
        self.wide(W("bet", "Coin", 2) - 0.2, dur=0.9)
        self.shot(W("bet", "So") - 0.2, V(3.4, 0.35), 1.2, dur=2.4, rate=SOFT)  # ...so once too. Right?
        self.shot(W("run", "Watch") - 0.1, V(3.5, -0.2), 1.45, dur=0.8)
        self.hit(W("run", "twice"), OB + V(0, rb * 2), AMBER, 0.9, sparks=False, flash=False, sfx="chime", note="G5")
        self.wide(W("problem", "That") - 0.2, dur=1.0)
        self.shot(W("problem", "So") - 0.2, V(3.5, 0.2), 1.4, dur=2.2, rate=SOFT)
        self.transition(IR2, dur=0.9, at=V(1.8, 0.9), sfx="whoosh")

        # the room (top-down): you, walking round a chair
        self.shot(SW2, V(0, 0.15), 1.1, dur=0.01)
        self.shot(W("chair", "Walk"), V(0, 0.15), 1.0, dur=2.5, rate=SOFT)
        self.shot(W("chair", "But"), V(0, 0.15), 0.95, dur=2.0, rate=SOFT)
        self.punch(W("chair", "once"), 0.035)
        self.transition(IR3, dur=0.9, at=V(0, 0.2), sfx="whoosh")

        # race again: one plus one; the centre's trip
        self.shot(SW3, V(0, 0.2), 1.0, dur=0.01)
        self.shot(W("both", "Rolling") - 0.1, V(-1.2, 0.0), 1.1, dur=1.0)
        self.shot(W("both", "Going") - 0.1, V(3.3, -0.2), 1.3, dur=1.0)
        self.shot(W("both", "One") - 0.2, V(3.0, 0.3), 1.2, dur=0.8)
        self.wide(W("centre", "Then") - 0.2, dur=0.9)
        self.shot(W("centre", "The", 2) - 0.2, V(3.3, -0.3), 1.25, dur=1.2)
        self.shot(W("centre", "On", 2) - 0.2, V(-3.6, -0.3), 1.45, dur=0.9)
        self.wide(W("centre", "That's") - 0.1, dur=1.0)
        self.transition(IR4, dur=0.9, at=V(0, 0.3), sfx="whoosh")

        # SAT again, the rule, the ring
        self.shot(SW4, V(-0.6, 0.3), 1.05, dur=0.01)
        self.shot(W("sat", "Rolling") - 0.1, V(-0.8, 0.3), 1.12, dur=1.0)
        self.shot(W("sat", "That's") - 0.1, V(-3.1, 0.5), 1.3, dur=0.9)
        self.shot(W("sat", "But") - 0.1, V(-0.6, 0.3), 1.05, dur=0.8)
        self.hit(W("sat", "Four"), OA + V(0, RA + ra), AMBER, 1.0, sparks=False, flash=False, sfx="chime", note="D6")
        self.shot(W("rule", "Count") - 0.2, V(0.3, 0.25), 1.0, dur=1.2)
        self.shot(W("rule", "It", 2) - 0.2, V(0.0, 0.0), 0.96, dur=2.4, rate=SOFT)
        self.punch(W("inside", "Not"), 0.05, shake=0.02)
        self.shot(W("inside", "Roll") - 0.1, V(0, 0.3), 1.3, dur=1.0)
        self.shot(W("inside", "Same") - 0.2, V(0.6, 0.3), 1.05, dur=1.0)

        # the scale journey: out to the Sun and the stars
        self.shot(SPACE_IN, V(0, 0.3), 0.5, dur=3.6, rate=SOFT)
        self.shot(W("earth", "sixty-five") + 0.3, V(2.2, 0.3), 0.64, dur=4.5, rate=SOFT)    # drift in toward the Earth
        self.shot(W("roll", "But") - 0.1, V(3.0, 0.3), 0.8, dur=3.0, rate=SOFT)
        self.shot(W("roll", "A", 3) - 0.2, V(4.2, 0.2), 1.25, dur=1.4)            # a day: one spin against the Sun
        self.shot(W("roll", "And") - 0.1, V(1.6, 0.2), 0.85, dur=1.2)
        self.shot(W("stars", "So") - 0.1, V(-2.0, 0.3), 0.5, dur=1.6)          # the distant star
        self.shot(W("stars", "like") - 0.1, V(-1.0, 0.3), 0.56, dur=2.6, rate=SOFT)
        self.hit(W("stars", "sixty-six"), V(0, 0.3), AMBER, 1.6, sparks=False, flash=False, sfx="chime", note="D6")
        self.shot(W("window", "A") - 0.2, V(3.4, 0.9), 1.15, dur=1.4)          # one day, not to scale
        self.shot(W("window", "After") - 0.2, V(2.0, 0.6), 0.9, dur=1.2)
        self.shot(W("moon", "And") - 0.1, V(5.4, 1.1), 1.9, dur=1.6)           # the Moon round the Earth
        self.shot(W("moon", "That") - 0.1, V(5.2, 1.0), 1.7, dur=1.2)
        # back to the table
        self.shot(SPACE_OUT - 0.4, V(-0.6, 0.3), 1.0, dur=2.6, rate=SOFT)
        self.shot(W("finale", "Your") - 0.2, V(0.0, 0.3), 0.97, dur=1.2)
        self.hit(W("finale", "There's") + 0.5, OA + V(0, RA + ra), LIME, 0.8, sparks=False, flash=True, ring=True,
                 punch=False, sfx="chime", note="G5")
        top = OA + V(0, RA + ra)
        self.shot(W("finale", "loop") - 0.2, top + V(0, -0.05), 4.6, dur=3.2, rate=SOFT)   # end on the opening frame

        # stamps tick softly as they are pressed
        for ro in (self.satA, self.road, self.loop, self.satB, self.inner, self.satC):
            for ts in ro.stamp_t:
                self.sfx("tick", at=ts, note="G5", soft=True)

    # ================= visibility =================
    def show_A(self, t):
        if t < SW1:
            return 1.0
        if SW4 <= t < SPACE_IN + 2.4:
            return 1.0 - ease((t - SPACE_IN - 0.6) / 1.8)
        if t >= SPACE_OUT - 1.6:
            return ease((t - SPACE_OUT + 1.6) / 1.8)
        return 0.0

    def show_B(self, t):
        return 1.0 if (SW1 <= t < SW2) or (SW3 <= t < SW4) else 0.0

    def space(self, t):
        return gate(t, SPACE_IN + 0.4, SPACE_IN + 2.6, SPACE_OUT - 1.8, SPACE_OUT + 0.2)

    # ================= static pieces (built once, faded by the clock) =================
    def statics(self):
        # the brass north mark at the top of the felt
        brass = "#C9A55A"
        nm = VGroup(Triangle().scale(0.13).set_fill(brass, 1).set_stroke(width=0).move_to(NPOS + V(0, -0.28)),
                    glyphs("N", 34, brass, MATH_FONT).move_to(NPOS + V(0, 0.02)))
        nm = lit(nm, brass, 0.18, 0.25)
        nm.set_z_index(2)
        nm2 = nm.copy()
        self.win(nm, 0.0, SPACE_IN + 1.2, fade=0.6)
        self.win(nm2, SPACE_OUT - 0.8, None, fade=0.8)

        # config A: big fixed coin
        big = coin_parts(RA, FIX_FACE, ICE, ICE, arrow=False)
        bigm = draw_coin(big, OA, 0.3)
        b2, b3 = bigm.copy(), bigm.copy()
        self.win(bigm, 0.0, SW1 + 0.0, fade=0.01)
        self.win(b2, SW4, W("inside", "Roll") + 0.4, fade=0.01)
        self.win(b3, SPACE_OUT - 1.2, None, fade=1.0)

        # the exam card (world)
        ex1 = self.exam_card()
        ex2 = ex1.copy()
        self.win(ex1, W("hook", "question") - 0.4, W("students", "And", 2) - 0.6, fade=0.5)
        self.win(ex2, SW4, W("sat", "Four") + 1.8, fade=0.4)

        # config B: road + twin
        x0, x1 = ROAD0[0], ROAD0[0] + TAU * rb
        road = VGroup(Line(V(x0 - 0.5, ROAD_Y), V(x1 + 0.4, ROAD_Y)).set_stroke(AXIS, 6),
                      Line(V(x0 - 0.5, ROAD_Y - 0.07), V(x1 + 0.4, ROAD_Y - 0.07)).set_stroke(BLACK, 4, opacity=0.3))
        start = Line(V(x0, ROAD_Y - 0.28), V(x0, ROAD_Y + 0.05)).set_stroke(DIM, 3)
        fin = VGroup(*[Square(0.12).set_fill(INK if (i + j) % 2 else BG, 0.9).set_stroke(width=0)
                       .move_to(V(x1 + 0.06 * (2 * j - 1), ROAD_Y - 0.14 - 0.12 * i)) for i in range(2) for j in range(2)])
        twin = draw_coin(self.fixB, OB, 0.0)
        pin = VGroup(Dot(OB, radius=0.07, color=INK), Dot(OB, radius=0.13, color=INK).set_opacity(0.18))
        laneB = VGroup(road, start, fin, twin)
        for a, b in ((SW1, SW2), (SW3, SW4)):
            self.win(laneB.copy(), a, b, fade=0.01)
        pin2 = pin.copy()
        self.win(pin, W("race", "glued"), SW2, fade=0.2)
        self.win(pin2, SW3, SW4, fade=0.01)

        # the room
        self.win(self.room(), SW2, SW3, fade=0.01)

        # space: night overlay, stars, Sun, orbit
        night = Rectangle(width=60, height=40).set_fill(BG, 0.82).set_stroke(width=0)
        rng = np.random.default_rng(7)
        stars = VGroup(*[Dot(V(x, y), radius=rr, color=INK).set_opacity(o) for x, y, rr, o in
                         zip(rng.uniform(-15, 15, 170), rng.uniform(-8.5, 8.8, 170), rng.uniform(0.012, 0.045, 170),
                             rng.uniform(0.15, 0.7, 170))])
        sun_disc = Circle(radius=SUN_R).set_fill("#FFE7B0", 1).set_stroke("#FFF4D6", 3).move_to(OA)
        sun = VGroup(glow(sun_disc, AMBER, 1.3, 0.55), sun_disc)
        orbit = Circle(radius=ORBIT).move_to(OA).set_stroke(DIM, 2, opacity=0.5)
        ref = Star(5, outer_radius=0.34, inner_radius=0.14).set_fill(INK, 1).set_stroke(width=0).move_to(STAR_POS)
        ref = lit(ref, AMBER, 0.5, 0.5)
        reflab = glyphs("N", 40, "#C9A55A", MATH_FONT).move_to(STAR_POS + V(0, 0.8))
        for m, a, b in ((night, SPACE_IN + 0.2, SPACE_OUT), (stars, SPACE_IN + 0.8, SPACE_OUT - 0.2),
                        (sun, SPACE_IN + 1.0, SPACE_OUT - 0.9), (orbit, SPACE_IN + 2.2, SPACE_OUT - 1.0)):
            self.win(m, a, b, fade=1.6)
        self.win(VGroup(ref, reflab), W("stars", "distant") - 0.2, SPACE_OUT - 1.0, fade=0.8)

    def exam_card(self) -> VGroup:
        head = glyphs("SAT  ·  MAY 1982", 26, INK).move_to(V(-4.7, 2.0))
        q = mt("How many turns?", 30, INK).move_to(V(-4.7, 1.45))
        mini = VGroup(Circle(radius=0.36).set_stroke(ICE, 2).move_to(V(-4.95, 0.62)),
                      Circle(radius=0.12).set_stroke(AMBER, 2).move_to(V(-4.95, 1.1)),
                      Arc(radius=0.62, start_angle=1.2, angle=-1.6, arc_center=V(-4.95, 0.62))
                      .set_stroke(DIM, 1.5).add_tip(tip_length=0.1, tip_width=0.1))
        rows = VGroup()
        for i, ch in enumerate("ABCDE"):
            x = -5.85 + 0.57 * i
            rows.add(Circle(radius=0.17).set_stroke(DIM, 2).move_to(V(x, -0.25)),
                     glyphs(ch, 18, DIM).move_to(V(x, -0.25)))
        body = VGroup(head, q, mini, rows)
        box = Rectangle(width=3.5, height=3.05).move_to(V(-4.7, 0.85)).set_stroke(width=0)
        card = self.card(VGroup(box, body), pad=(0.1, 0.1), fill=interpolate_color(ManimColor(BG), ManimColor(INK), 0.13))
        card.set_z_index(3)
        return card

    def room(self) -> VGroup:
        C = V(0, 0.15)
        s = 5.3
        floor = RoundedRectangle(corner_radius=0.15, width=s, height=s).move_to(C) \
            .set_fill(interpolate_color(ManimColor(BG), ManimColor(INK), 0.06), 0.92).set_stroke(width=0)
        walls = VGroup(*[Rectangle(width=s if k % 2 == 0 else 0.16, height=0.16 if k % 2 == 0 else s)
                         .move_to(C + V(*d) * (s / 2)).set_fill(AXIS, 1).set_stroke(width=0)
                         for k, d in enumerate(((0, 1), (1, 0), (0, -1), (-1, 0)))])
        tags = VGroup(label("FRONT").move_to(C + V(0, s / 2 - 0.35)), label("RIGHT").move_to(C + V(s / 2 - 0.55, 0)),
                      label("BACK").move_to(C + V(0, -s / 2 + 0.35)), label("LEFT").move_to(C + V(-s / 2 + 0.5, 0)))
        wood = interpolate_color(ManimColor(AMBER), ManimColor(BG), 0.55)
        seat = RoundedRectangle(corner_radius=0.1, width=0.85, height=0.8).move_to(C).set_fill(wood, 1).set_stroke(INK, 1.5, 0.4)
        back = RoundedRectangle(corner_radius=0.06, width=0.85, height=0.16).move_to(C + V(0, 0.48)).set_fill(wood, 1) \
            .set_stroke(INK, 1.5, 0.4)
        chair = grounded(VGroup(seat, back))
        g = VGroup(shadow(floor, (0.04, -0.08), 0.15, 0.4), floor, walls, tags, chair)
        self.room_tags = tags
        return g

    # ================= the world layer: coins, stamps, traces =================
    def world_fn(self):
        t = self.t()
        g = VGroup()
        a = self.show_A(t)
        if a > 0.01:
            g.add(self.layer_A(t, a))
        if self.show_B(t):
            g.add(self.layer_B(t))
        if SW2 <= t < SW3:
            g.add(self.layer_room(t))
        if self.space(t) > 0.01:
            g.add(self.layer_space(t, self.space(t)))
        return g

    # ---------- config A (hook, SAT, ring, finale) ----------
    def a_roller(self, t):
        if t < SW1:
            return self.satA
        if t < W("inside", "Roll"):
            return self.satB
        if t < SPACE_OUT:
            return self.inner
        return self.satC

    def layer_A(self, t, a):
        g = VGroup()
        ro = self.a_roller(t)
        # the edge the coin has rolled over glows ice (three small edges fit around the big one)
        c, th, contact, p = ro.state(t)
        if ro is not self.inner and p > 0.002:
            g.add(glow_line(arc_pts(OA, RA + 0.03, PI / 2, PI / 2 - TAU * p), EDGE, 4, 0.85 * a))
        # three ICE edge-lengths around the big coin (SAT and finale)
        e0 = W("sat", "Rolling") if ro is self.satB else (W("finale", "edge") if ro is self.satC else None)
        if e0 is not None and t > e0:
            for k in range(3):
                q = ease((t - e0 - 0.35 * k) / 0.5)
                if q > 0:
                    a0 = PI / 2 - k * TAU / 3
                    pts = arc_pts(OA, RA + 0.14, a0 - 0.05, a0 - 0.05 - (TAU / 3 - 0.1) * q, 40)
                    g.add(glow_line(pts, ICE, 5, a * q))
                    mid = OA + (RA - 0.32) * V(math.cos(a0 - TAU / 6), math.sin(a0 - TAU / 6))
                    g.add(mul(glyphs(str(k + 1), 30, EDGE).move_to(mid), a * q))
        # the loop's own turn: a lime sweep along the centre's path
        l0 = {self.satB: W("sat", "trip"), self.satC: W("finale", "students")}.get(ro)
        if l0 is not None and t > l0:
            q = ease((t - l0) / 2.2)
            pts = arc_pts(OA, RA + ra, PI / 2, PI / 2 - TAU * q, 90)
            g.add(glow_line(pts, LIME, 2.5, 0.55 * a * gate(t, l0, l0 + 0.3, l0 + 9, l0 + 10.5)))
        # the ring (inside section)
        if ro is self.inner:
            q = ease((t - W("inside", "Roll")) / 0.9)
            ring = Annulus(inner_radius=RA, outer_radius=RA + 0.24).move_to(OA).set_fill(FIX_FACE, 1).set_stroke(ICE, 2.5)
            g.add(mul(VGroup(shadow(ring, (0.04, -0.07), 0.12, 0.5), ring), a * q))
            # the four outside stamps stay, faint, for the comparison
            out_a = 0.22 + 0.6 * gate(t, W("inside", "four") - 0.2, W("inside", "four") + 0.2, END, END + 1)
            for k, (pos, age) in enumerate(self.satB.stamps(t)):
                g.add(draw_stamp(self.stA_l if k == 3 else self.stA, pos, 9, a * out_a))
        # stamps of the current lap
        for k, (pos, age) in enumerate(ro.stamps(t)):
            lime = (k == len(ro.stamp_t) - 1) and ro is not self.inner
            g.add(draw_stamp(self.stA_l if lime else self.stA, pos, age, a))
            g.add(press_flash(pos, ra, age, LIME if lime else AMBER))
        # the coin; inside: it hops from the outside to the inside of the ring
        if ro is self.inner:
            h0, h1 = W("inside", "Roll") + 0.3, W("inside", "ring") + 0.2
            if t < h1:
                q = ease((t - h0) / (h1 - h0))
                c = (OA + V(0, RA + ra)) * (1 - q) + (OA + V(0, RA - ra)) * q + V(0, 0.8 * math.sin(PI * q))
                th = 0.0
        if t >= SPACE_IN + 0.6 and t < SPACE_OUT:
            return g
        g.add(draw_coin(self.coinA, c, th, a))
        return g

    # ---------- config B (race) ----------
    def layer_B(self, t):
        g = VGroup()
        # the twin's edge peels off like tape (an involute), then slides onto the road: the same distance
        u0 = W("race", "exactly")
        Lt = TAU * rb
        n = 120
        sp = np.linspace(0, 1, n)
        line_road = np.stack([ROAD0[0] + Lt * sp, np.full(n, ROAD_Y + 0.03), 0 * sp], 1)
        if t > u0 - 0.1:
            q = ease((t - u0) / 1.5)
            T = OB + V(0, rb + 0.04)
            phi_p = PI / 2 - TAU * q
            Pp = OB + (rb + 0.04) * V(math.cos(phi_p), math.sin(phi_p))
            dirp = V(math.sin(phi_p), -math.cos(phi_p))
            sL = sp * Lt
            wound = OB + (rb + 0.04) * np.stack([np.cos(PI / 2 - sL / rb), np.sin(PI / 2 - sL / rb), 0 * sL], 1)
            straight = Pp - (q * Lt - sL)[:, None] * dirp
            pts = np.where((sL <= q * Lt)[:, None], straight, wound)
            m = ease((t - u0 - 1.6) / 1.0)
            shift = (line_road[0] - (T - V(Lt))) * m
            if t < u0 + 2.8:
                g.add(glow_line(pts + shift, EDGE, 4, 0.95))
            ring_a = 0.3 + 0.5 * gate(t, W("problem", "Every"), W("problem", "Every") + 0.4, W("problem", "once") + 0.4,
                                       W("problem", "once") + 1.0)
            g.add(glow_line(arc_pts(OB, rb + 0.04, PI / 2, PI / 2 - TAU, 120), EDGE, 2, ring_a * min(1.0, m * 3)))
            if t >= u0 + 2.6:
                lit_to = self.road.state(t)[0][0] - ROAD0[0]
                g.add(glow_line(line_road, EDGE, 2.5, ring_a))
                if lit_to > 0.01:
                    g.add(glow_line(line_road[line_road[:, 0] <= ROAD0[0] + lit_to + 1e-6], EDGE, 4, 0.95))
        # the edge already rolled around the twin
        cl, thl, ctl, pl = self.loop.state(t)
        if pl > 0.002:
            g.add(glow_line(arc_pts(OB, rb + 0.04, PI / 2, PI / 2 - TAU * pl), EDGE, 4, 0.9))
        # the centre path (centre section): the twin's edge (1x) vs the centre's circle (2x)
        c0 = W("centre", "follow")
        if t > c0:
            gc, thc, _, pc = self.ghost.state(t)
            if pc > 0.002:
                g.add(glow_line(arc_pts(OB, 2 * rb, PI / 2, PI / 2 - TAU * pc, 120), LIME, 3.5, 0.95))
            if W("centre", "The") < t < W("centre", "Twice") + 0.6:
                g.add(draw_coin(self.coinB, gc, thc, 0.45))
                g.add(Dot(gc, radius=0.07, color=LIME))
            d0 = W("centre", "circle")
            if t > d0:
                q = ease((t - d0) / 0.8)
                g.add(mul(VGroup(Line(OB + V(-2 * rb, 0), OB + V(2 * rb, 0)).set_stroke(LIME, 4),
                                 glyphs("2x", 32, LIME).move_to(OB + V(2 * rb + 0.45, 0))), q))
                g.add(mul(VGroup(Line(OB + V(-rb, 0), OB + V(rb, 0)).set_stroke(EDGE, 5),
                                 glyphs("1x", 28, EDGE).move_to(OB + V(0, -0.32))), q))
            r0 = W("centre", "On", 2)
            if t > r0:
                q = ease((t - r0) / 1.0)
                y = ROAD0[1]
                pts = np.array([[ROAD0[0], y, 0], [ROAD0[0] + TAU * rb * q, y, 0]])
                g.add(glow_line(pts, LIME, 3.5, 0.95))
                k = gate(t, r0 + 0.8, r0 + 1.2, END, END + 1)
                g.add(mul(VGroup(glyphs("1x", 28, EDGE).move_to(V(-3.8, ROAD_Y - 0.38)),
                                 glyphs("1x", 28, LIME).move_to(V(-3.8, ROAD0[1] + 0.38))), k))
        # start ghosts, stamps, coins
        for ro, st, stl in ((self.road, self.stB, self.stB), (self.loop, self.stB, self.stB_l)):
            c, th, contact, p = ro.state(ro.segs[0][0] - 1)
            g.add(mul(Circle(radius=rb).move_to(c).set_stroke(DIM, 1.5, opacity=0.5).set_fill(opacity=0), 1.0))
            for k, (pos, age) in enumerate(ro.stamps(t)):
                lime = ro is self.loop and k == 1
                g.add(draw_stamp(stl if lime else st, pos, age))
                g.add(press_flash(pos, rb, age, LIME if lime else AMBER))
        pop = ease((t - W("race", "two") + 0.2) / 0.5) if t < SW2 else 1.0
        for ro in (self.road, self.loop):
            c, th, _, _ = ro.state(t)
            if pop > 0.01:
                g.add(draw_coin(self.coinB, c + V(0, 0.4 * (1 - pop)), th, pop))
        # lanes light on their words
        for w0, x in ((W("race", "Coin"), -3.8), (W("race", "Coin", 2), 3.4)):
            k = bump(t, w0, 1.4)
            if k > 0:
                g.add(Ellipse(width=6.2, height=1.4).move_to(V(x, -1.0)).set_fill(AMBER, 0.06 * k).set_stroke(width=0))
        return g

    # ---------- the room ----------
    def walker(self, t):
        """You: angle round the chair (one lap, facing it all the way)."""
        a0, a1 = W("chair", "Walk") + 0.2, W("chair", "way") + 0.3
        q = float(SOFT(min(1.0, max(0.0, (t - a0) / (a1 - a0)))))
        alpha = -PI / 2 + TAU * q
        return alpha, q

    def layer_room(self, t):
        g = VGroup()
        C, Rw, s = V(0, 0.15), 1.65, 5.3
        alpha, q = self.walker(t)
        pos = C + Rw * V(math.cos(alpha), math.sin(alpha))
        face = alpha + PI
        fd = V(math.cos(face), math.sin(face))
        # the walls you have faced stay lit
        wall_ang = [PI / 2, 0.0, -PI / 2, PI]                          # front, right, back, left
        names = ["front", "right", "back", "left"]
        faced = (face - PI / 2) % TAU                                   # how far the facing has swung so far
        swung = TAU * q
        for k, wa in enumerate(wall_ang):
            need = (wa - PI / 2) % TAU                                  # front 0, left PI/2, back PI, right 3PI/2
            on = 1.0 if (k == 0 and q > 0) or (need > 0 and swung >= need - 0.05) else 0.0
            if k == 0 and t < W("chair", "Walk"):
                on = 0.0
            pulse = bump(t, W("chair", names[k]) - 0.05, 0.6)
            if on or pulse:
                d = V(math.cos(wa), math.sin(wa))
                bar = Rectangle(width=s if k % 2 == 0 else 0.16, height=0.16 if k % 2 == 0 else s).move_to(C + d * s / 2)
                bar.set_fill(AMBER, 0.55 * on + 0.45 * pulse).set_stroke(width=0)
                g.add(glow(bar, AMBER, 0.25, 0.3 * on + 0.4 * pulse), bar)
        # the facing beam: from you, through the chair, to the far wall
        if t > W("chair", "Walk") - 0.6:
            k = ease((t - W("chair", "Walk") + 0.6) / 0.6)
            far = pos + fd * (Rw + 1.0)
            side = V(-fd[1], fd[0]) * 0.55
            beam = Polygon(pos + fd * 0.3, far + side, far - side).set_fill(AMBER, 0.10 * k).set_stroke(width=0)
            g.add(beam)
        # the path you walk
        if t > W("chair", "circle") - 0.3:
            g.add(polyline(arc_pts(C, Rw, -PI / 2, -PI / 2 + TAU * max(q, 0.0001) if q > 0 else -PI / 2 + 0.001, 90),
                           LIME, 2.5, 0.6))
            g.add(Circle(radius=Rw).move_to(C).set_stroke(DIM, 1.2, opacity=0.35).set_fill(opacity=0))
        # start stamp and the stamp when you face front again
        st = VGroup(Circle(radius=0.36).set_stroke(AMBER, 2, 0.55).set_fill(AMBER, 0.06)).move_to(C + V(0, -Rw))
        if t > W("chair", "once") - 0.1:
            age = t - W("chair", "once") + 0.1
            g.add(draw_stamp(VGroup(st.copy().move_to(ORIGIN)), C + V(0, -Rw), age))
            g.add(press_flash(C + V(0, -Rw), 0.36, age, LIME))
        # you (top-down: shoulders, head, nose)
        body = VGroup(Ellipse(width=0.82, height=0.34).set_fill(interpolate_color(ManimColor(AMBER), ManimColor(BG), 0.3), 1)
                      .set_stroke(COIN_RIM, 2),
                      Circle(radius=0.22).set_fill(AMBER, 1).set_stroke(COIN_RIM, 2),
                      Triangle().scale(0.07).set_fill(COIN_INK, 1).set_stroke(width=0).move_to(V(0, 0.25)))
        body = VGroup(shadow(body[0], (0.04, -0.07), 0.1, 0.5), body)
        g.add(body.rotate(face - PI / 2, about_point=ORIGIN).shift(pos))
        return g

    # ---------- space ----------
    def earth_lap(self, t):
        """Earth's angle round the Sun (counter-clockwise from the right), and its spin state."""
        e1 = W("earth", "sixty-five")
        laps = [(W("earth", "How") + 0.2, e1, 0.0, 1.0),
                (e1, W("stars", "In"), 1.0, 1.0 + DRIFT),                  # between laps it keeps travelling
                (W("stars", "In"), W("stars", "sixty-six"), 1.0 + DRIFT, 2.0 + DAY1 / TAU)]
        return segp(t, laps)

    def lap2(self, t):
        return segp(t, [(W("stars", "In"), W("stars", "sixty-six"), 0.0, 1.0)])

    def layer_space(self, t, sa):
        g = VGroup()
        L = self.earth_lap(t)
        ang = TAU * L
        E = OA + ORBIT * V(math.cos(ang), math.sin(ang))
        # the small coin flies out to become the Earth
        f0, f1 = SPACE_IN + 0.8, SPACE_IN + 3.0
        if t < f1:
            q = ease((t - f0) / (f1 - f0))
            E = (OA + V(0, RA - ra)) * (1 - q) + E * q
            sc = (ra * (1 - q) + EARTH_R * q) / EARTH_R
        else:
            sc = 1.0
        # the ring of star-spin stamps laid during the second lap
        n = 0
        if t > W("stars", "In"):
            n = int(round(366 * self.lap2(t)))
        if n:
            aa = OA[0] + 0 * np.arange(n)
            k = np.arange(n) * TAU / 366
            dirs = np.stack([np.cos(k), np.sin(k), 0 * k], 1)
            g.add(segments(OA + dirs * (ORBIT + 0.55), OA + dirs * (ORBIT + 0.85), stroke_color=AMBER, stroke_width=2,
                           stroke_opacity=0.7 * sa))
        # star direction rays (parallel: the stars are the table)
        r0 = W("stars", "distant")
        if r0 < t < W("window", "A") + 1:
            k = gate(t, r0, r0 + 0.6, W("stars", "In") - 0.3, W("stars", "In") + 0.3)
            for a in np.linspace(0, TAU, 8, endpoint=False):
                P0 = OA + ORBIT * V(math.cos(a), math.sin(a))
                g.add(dashed(P0, P0 + STAR_DIR * 1.6, 0.12, AMBER, 2, 0.5 * k * sa)) if k > 0.01 else None
        # one day, not to scale: day 0 and day 1 with the extra sliver of spin
        d0 = W("window", "A")
        if d0 - 0.4 < t < W("moon", "And"):
            k = gate(t, d0 - 0.4, d0 + 0.4, W("moon", "And") - 0.6, W("moon", "And"))
            g.add(self.day_diagram(t, k * sa))
        # Earth itself
        if t < W("moon", "And") - 0.6 or True:
            spin_fast = (W("earth", "How") < t < W("earth", "sixty-five")) or (W("stars", "In") < t < W("stars", "sixty-six"))
            if t >= W("stars", "sixty-six") or t < W("earth", "How"):
                th = PI / 2                      # at rest: the arrow points at the star (left)
            else:
                th = PI / 2 + TAU * (t - W("earth", "How")) / 3.2   # between the fast laps it spins, slowly drawn
            if spin_fast:
                blur = VGroup(*[Arc(radius=EARTH_R * f, start_angle=(t * 9 + i) % TAU, angle=2.2)
                                .set_stroke(AMBER, 2, opacity=0.5) for i, f in enumerate((0.3, 0.5, 0.7))]).shift(E)
                g.add(draw_coin((self.earth[0], VGroup(self.earth[1][0], self.earth[1][1]), self.earth[2]), E, 0, sa, sc))
                g.add(mul(blur, sa))
            else:
                g.add(draw_coin(self.earth, E, th, sa, sc))
            # noon: a line to the Sun on "one spin against the Sun"
            n0 = W("roll", "day")
            if n0 < t < W("stars", "In"):
                k = gate(t, n0, n0 + 0.5, W("stars", "So"), W("stars", "So") + 0.6)
                g.add(dashed(E, OA + (E - OA) / ORBIT * (SUN_R + 0.15), 0.14, ICE, 3, 0.8 * k * sa))
        # the Sun is the coin in the middle
        s0 = W("roll", "Sun", 3)
        k = bump(t, s0 - 0.1, 1.6)
        if k > 0:
            g.add(Circle(radius=SUN_R + 0.12).move_to(OA).set_stroke(ICE, 5, opacity=0.9 * k * sa).set_fill(opacity=0))
        # travel and spin the same way
        tv = W("roll", "travels")
        if tv < t < W("roll", "A", 3) + 0.4:
            k = gate(t, tv, tv + 0.5, W("roll", "A", 3) - 0.2, W("roll", "A", 3) + 0.4) * sa
            g.add(mul(Arc(radius=ORBIT + 0.45, start_angle=ang + 0.25, angle=1.1, arc_center=OA).set_stroke(ICE, 4)
                      .add_tip(tip_length=0.3, tip_width=0.3), k))
            if t > W("roll", "spinning"):
                k2 = k * ease((t - W("roll", "spinning")) / 0.4)
                g.add(mul(Arc(radius=EARTH_R + 0.25, start_angle=0.3, angle=4.6, arc_center=E).set_stroke(LIME, 4)
                          .add_tip(tip_length=0.22, tip_width=0.22), k2))
        # the Moon
        m0 = W("moon", "Moon")
        if m0 - 0.5 < t < SPACE_OUT:
            g.add(self.moon(t, E, sa * gate(t, m0 - 0.5, m0 + 0.3, SPACE_OUT - 2.4, SPACE_OUT - 1.6)))
        return g

    def day_diagram(self, t, k):
        g = VGroup()
        a1 = DAY1
        E0 = OA + ORBIT * V(1, 0)
        E1 = OA + ORBIT * V(math.cos(a1), math.sin(a1))
        g.add(draw_coin(self.earth, E0, PI / 2, 0.35 * k))
        g.add(mul(Arc(radius=ORBIT, start_angle=0, angle=a1, arc_center=OA).set_stroke(INK, 3, opacity=0.6), k))
        # after one star-spin the arrow points at the star again (left)...
        s1 = W("window", "stars")
        if t > s1:
            q = ease((t - s1) / 0.5)
            g.add(mul(dashed(E1, E1 + STAR_DIR * 2.6, 0.12, AMBER, 3), k * q))
            g.add(mul(dashed(E0, E0 + STAR_DIR * 2.6, 0.12, AMBER, 2, 0.5), k * q))
        # ...but the Sun is a little further round: that sliver is the four minutes
        s2 = W("window", "four")
        if t > s2 - 0.6:
            q = ease((t - s2 + 0.6) / 0.6)
            to_sun = OA - E1
            sa = math.atan2(to_sun[1], to_sun[0]) % TAU                   # just past "left": the extra sliver
            wedge = AnnularSector(inner_radius=EARTH_R + 0.05, outer_radius=1.7, angle=sa - PI, start_angle=PI,
                                  arc_center=E1).set_fill(LIME, 0.45).set_stroke(LIME, 2)
            g.add(mul(wedge, k * q))
            g.add(mul(dashed(E1, E1 + to_sun / np.linalg.norm(to_sun) * 2.2, 0.12, ICE, 3), k * q))
            g.add(mul(glyphs("about 4 min", 30, LIME).move_to(E1 + V(-1.9, -0.75)), k * q))
            g.add(mul(glyphs("not to scale", 20, DIM).move_to(E1 + V(-1.9, -1.2)), k * q))
        return g

    def moon(self, t, E, a):
        g = VGroup()
        mr, mo = 0.17, 1.05
        t0, t1 = W("moon", "goes"), W("moon", "once")
        q = float(SOFT(min(1.0, max(0.0, (t - t0) / (t1 - t0)))))
        ang = TAU * q
        M = E + mo * V(math.cos(ang), math.sin(ang))
        g.add(Circle(radius=mo).move_to(E).set_stroke(DIM, 1.2, opacity=0.5 * a).set_fill(opacity=0))
        # faces the Earth all the way round, like you round the chair
        fd = (E - M) / mo
        side = V(-fd[1], fd[0]) * 0.16
        g.add(Polygon(M + fd * 0.15, E + side, E - side).set_fill(AMBER, 0.12 * a).set_stroke(width=0))
        if t > t1:
            age = t - t1
            g.add(draw_stamp(stamp_base(mr, LIME), E + V(mo, 0), age, a))
            g.add(press_flash(E + V(mo, 0), mr, age, LIME))
        body = Circle(radius=mr).move_to(M).set_fill("#D8D2C4", 1).set_stroke(INK, 1.5)
        nose = Dot(M + fd * mr * 0.55, radius=0.045, color=COIN_INK)
        g.add(mul(VGroup(shadow(body, (0.02, -0.04), 0.06, 0.5), body, nose), a))
        return g

    # ================= HUD layer (screen space): counters and cards =================
    def hud_fn(self):
        t = self.t()
        g = VGroup()
        self.scr = VGroup()                 # screen-space parts (pinned scoreboard), mapped at the end
        if t < SW1:
            g.add(self.hud_hook(t))
        elif t < SW2 or SW3 <= t < SW4:
            g.add(self.hud_race(t))
        elif t < SW3:
            g.add(self.hud_room(t))
        elif t < SPACE_IN + 2.0:
            g.add(self.hud_sat(t))
        elif t < SPACE_OUT - 1.0:
            g.add(self.hud_space(t))
        else:
            g.add(self.hud_finale(t))
        g.add(self.screen(self.scr))
        return g

    def turns_box(self, pos, value, color=AMBER, title="TURNS", a=1.0, size=88):
        return mul(VGroup(label(title, 22).move_to(pos + V(0, 0.72)), num(value, size, color).move_to(pos)), a)

    def hud_hook(self, t):
        """World-placed (not pinned): the counter beside the coins and the exam card's marks."""
        g = VGroup()
        P = V(5.6, 1.4)
        ro = self.satA
        if t > W("hook", "How"):
            n = int(ro.turns(t) + 1e-6)
            v = "?" if n == 0 else str(n)
            col = DIM if n == 0 else (AMBER if n < 4 else AMBER)
            vis = 1 - gate(t, W("wrong", "Four", 2) - 0.3, W("wrong", "Four", 2), W("students", "So") - 0.3, W("students", "So"))
            self.scr.add(self.turns_box(P, v, col, a=ease((t - W("hook", "How")) / 0.4) * vis))
        # exam card marks: the wrong key, struck; the bubble scan
        if t > W("wrong", "So"):
            q = ease((t - W("wrong", "So")) / 0.4)
            key = VGroup(glyphs("KEY:", 24, ROSE), glyphs("3", 40, ROSE)).arrange(RIGHT, buff=0.15).move_to(V(-3.6, -1.08))
            box = SurroundingRectangle(key, buff=0.1, corner_radius=0.08).set_stroke(ROSE, 2.5)
            g.add(mul(VGroup(key, box).rotate(0.06), q))
            if t > W("wrong", "wrong"):
                s = ease((t - W("wrong", "wrong")) / 0.35)
                L = Line(V(-4.4, -1.25), V(-4.4 + 1.6 * s, -0.91)).set_stroke(INK, 5)
                g.add(L)
        if t > W("wrong", "wasn't"):
            for i in range(5):
                ti = W("wrong", "wasn't") + 0.22 * i
                if t > ti:
                    x = -5.85 + 0.57 * i
                    q = ease((t - ti) / 0.2)
                    g.add(mul(VGroup(Line(V(x - 0.11, -0.36), V(x + 0.11, -0.14)), Line(V(x - 0.11, -0.14), V(x + 0.11, -0.36)))
                              .set_stroke(ROSE, 4), q * 0.9))
            q = ease((t - W("wrong", "choices")) / 0.4)
            if q > 0:
                g.add(mul(glyphs("no 4", 30, AMBER).move_to(V(-5.6, -1.08)), q))
        # three letters, then the rescored tests
        for i, wd in enumerate(("Three", "students", "noticed")):
            ti = W("students", wd)
            if t > ti:
                q = float(rate_functions.ease_out_back(min(1.0, (t - ti) / 0.5)))
                env = VGroup(Rectangle(width=0.5, height=0.34).set_fill(INK, 1).set_stroke(COIN_RIM, 1.5),
                             VMobject().set_points_as_corners([V(-0.25, 0.17), V(0, -0.02), V(0.25, 0.17)]).set_stroke(COIN_RIM, 1.5))
                tgt = V(-5.4 + 0.65 * i, 2.75)
                g.add(env.move_to(tgt + V(0, -1.5) * (1 - q)))
        if t > W("students", "About"):
            q = ease((t - W("students", "About")) / 1.6)
            v = int(round(300000 * q / 1000.0)) * 1000
            k = gate(t, W("students", "About"), W("students", "About") + 0.3, W("students", "So") + 1.5, W("students", "So") + 2.0)
            g.add(mul(VGroup(num(f"{v:,}", 56, INK), label("TESTS SCORED AGAIN", 20)).arrange(DOWN, buff=0.16)
                      .move_to(V(-4.7, -2.05)), k))
        # the extra turn: the fourth stamp is the lime one; tease the orbit
        if t > W("students", "So"):
            q = ease((t - W("students", "So")) / 0.5)
            row = VGroup(glyphs("3", 40, ICE), glyphs("+1", 40, LIME)).arrange(RIGHT, buff=0.2).move_to(P + V(0, -1.05))
            self.scr.add(mul(row, q * gate(t, 0, 0.1, IR1 - 0.6, IR1)))
        kc = 1 - ease((t - W("students", "And", 2) + 0.6) / 0.5)     # the card's marks leave with the card
        if kc < 1:
            g = mul(g, kc)
        if t > W("students", "And", 2):
            q = (t - W("students", "And", 2)) / 6.5
            k = gate(t, W("students", "And", 2), W("students", "And", 2) + 0.8, IR1, IR1 + 0.5)
            a = PI / 2 + TAU * q
            pE = OA + 3.6 * V(math.cos(a), math.sin(a) * 0.82)
            g.add(mul(Ellipse(width=7.2, height=5.9).move_to(OA).set_stroke(DIM, 1.2, opacity=0.5).set_fill(opacity=0), k))
            g.add(mul(VGroup(Dot(pE, radius=0.13, color=EARTH_FACE), Dot(pE, radius=0.22, color=ICE).set_opacity(0.25)), k))
            k2 = k * ease((t - W("students", "three", 2)) / 0.5)
            g.add(mul(glyphs("366", 44, LIME).move_to(pE + V(0.0, 0.45)), k2))
        return g

    def hud_race(self, t):
        """Pinned scoreboard: ROAD on the left, LOOP on the right; the loop's count becomes 1 + 1 = 2."""
        g = VGroup()
        Y = 2.95
        for ro, x, t_in, name in ((self.road, -4.9, W("race", "Coin"), "COIN 1  ·  ROAD"),
                                  (self.loop, 4.9, W("race", "Coin", 2), "COIN 2  ·  LOOP")):
            if t < t_in:
                continue
            a = ease((t - t_in) / 0.5)
            n = int(ro.turns(t) + 1e-6)
            v, col = str(n), AMBER
            if ro is self.loop and n == 0 and W("bet", "So") < t:
                v, col = "1?", DIM
            self.scr.add(mul(VGroup(label(name, 20).move_to(V(x, Y - 0.62)), num(v, 64, col).move_to(V(x, Y))), a))
        b0 = W("both", "Rolling")
        if b0 < t < SW4:
            fade = gate(t, 0, 1, W("centre", "That's") + 0.3, W("centre", "That's") + 1.0)
            q1 = ease((t - b0) / 0.6)
            src, dst = V(-4.9, Y - 1.05), V(2.55, Y)
            m = ease((t - b0 - 0.5) / 1.2)
            self.scr.add(mul(glyphs("1", 44, ICE).move_to(src + (dst - src) * m), q1 * fade))
            b1 = W("both", "Going")
            if t > b1:
                self.scr.add(mul(VGroup(glyphs("+", 40, INK).move_to(V(3.05, Y)), glyphs("1", 44, LIME).move_to(V(3.55, Y))),
                                 ease((t - b1 - 0.8) / 0.6) * fade))
                sw = ease((t - b1) / 2.0)
                g.add(glow_line(arc_pts(OB, 2 * rb, PI / 2, PI / 2 - TAU * sw, 90), LIME, 3,
                                0.9 * gate(t, b1, b1 + 0.2, W("centre", "Then"), W("centre", "Then") + 0.6)))
            b2 = W("both", "One")
            if t > b2:
                self.scr.add(mul(glyphs("=", 44, INK).move_to(V(4.15, Y)), ease((t - b2) / 0.5) * fade))
            # the road's one turn, lit as it is counted
            g.add(mul(glyphs("+1", 34, ICE).move_to(V(-3.8, OB[1] + 1.15)), bump(t, b0 + 0.1, 1.6)))
        p0 = W("problem", "So")
        if p0 < t < SW2:
            g.add(mul(glyphs("?", 64, LIME).move_to(OB + V(1.05, 2 * rb + 0.45)), ease((t - p0) / 0.5)))
        return g

    def hud_room(self, t):
        g = VGroup()
        P = V(4.9, 2.3)
        t0 = W("chair", "Walk")
        if t > t0:
            alpha, q = self.walker(t)
            k = ease((t - t0) / 0.5)
            # a small dial: which way you face (it sweeps a full circle)
            C = P + V(0, -1.3)
            dial = VGroup(Circle(radius=0.6).move_to(C).set_stroke(DIM, 2).set_fill(opacity=0),
                          glyphs("N", 22, "#C9A55A", MATH_FONT).move_to(C + V(0, 0.85)))
            face = alpha + PI
            sweep = polyline(arc_pts(C, 0.6, PI / 2, face if q > 0 else PI / 2 + 0.001, 60), LIME, 5, 0.9)
            hand = Arrow(C, C + 0.55 * V(math.cos(face), math.sin(face)), buff=0, stroke_width=5,
                         max_tip_length_to_length_ratio=0.3).set_color(AMBER)
            g.add(mul(VGroup(dial, sweep, hand), k))
            g.add(mul(label("WHICH WAY YOU FACE", 18).move_to(C + V(0, -0.9)), k))
        o = W("chair", "once")
        if t > o:
            q = ease((t - o) / 0.4)
            g.add(mul(self.turns_box(V(4.9, -1.0), "1", LIME, "YOU TURNED", size=60), q))
        return g

    def hud_sat(self, t):
        g = VGroup()
        P = V(5.6, 1.4)
        ro = self.satB if t < W("inside", "Roll") else self.inner
        if ro is self.satB:
            e0 = W("sat", "three", 2) if False else W("sat", "three")
            n = int(ro.turns(t) + 1e-6)
            v = str(n) if n else ("3?" if t > W("sat", "turns") else "")
            if v:
                self.scr.add(self.turns_box(P, v, AMBER if n else ICE))
            # the rule card: after the action
            r0 = W("rule", "Count")
            if t > r0:
                k = gate(t, r0, r0 + 0.5, W("inside", "Roll") - 0.2, W("inside", "Roll") + 0.3)
                row = VGroup(glyphs("turns", 34, INK), glyphs("=", 34, INK), glyphs("fits", 34, ICE),
                             glyphs("+ 1", 34, LIME)).arrange(RIGHT, buff=0.22)
                card = self.card(row, pad=(0.7, 0.45)).move_to(V(-4.5, 2.75))
                self.scr.add(mul(card, k))
                n0 = W("rule", "coin")
                if t > n0:
                    self.scr.add(mul(mt("the coin rotation paradox", 30, AMBER).move_to(V(-4.5, 1.95)),
                              k * ease((t - n0) / 0.6)))
            if t > W("rule", "fit"):
                k = gate(t, W("rule", "fit"), W("rule", "fit") + 0.4, W("inside", "Roll") - 0.2, W("inside", "Roll") + 0.3)
                self.scr.add(mul(VGroup(glyphs("3", 40, ICE), glyphs("+1", 40, LIME)).arrange(RIGHT, buff=0.2)
                                 .move_to(P + V(0, -1.05)), k))
        else:
            n = int(ro.turns(t) + 1e-6)
            if t > W("inside", "Now"):
                self.scr.add(self.turns_box(P, str(n), AMBER, "INSIDE"))
            if t > W("inside", "Three"):
                k = ease((t - W("inside", "Three")) / 0.5)
                row = VGroup(glyphs("3", 40, ICE), glyphs("- 1", 40, LIME)).arrange(RIGHT, buff=0.18).move_to(P + V(0, -1.05))
                self.scr.add(mul(row, k))
            if t > W("inside", "four") - 0.2:
                k = ease((t - W("inside", "four") + 0.2) / 0.5) * gate(t, 0, 1, SPACE_IN + 0.6, SPACE_IN + 1.4)
                self.scr.add(mul(self.turns_box(V(-5.3, 2.2), "4", AMBER, "OUTSIDE"), k))
        return g

    def hud_space(self, t):
        """Pinned on screen: the two counters."""
        g = VGroup()
        L = self.earth_lap(t)
        e0 = W("earth", "How")
        if t > e0:
            days = min(365, int(365 * min(L, 1.0) + 1e-6)) if t < W("stars", "In") else int(365 * self.lap2(t) + 1e-6)
            k = ease((t - e0) / 0.5) * gate(t, 0, 1, W("window", "You") - 0.4, W("window", "You") + 0.2) \
                if t < W("moon", "And") else 0
            c = V(5.2, 2.6)
            g.add(mul(VGroup(label("DAYS  (vs SUN)", 20).move_to(c + V(0, 0.6)), num(str(days), 64, ICE).move_to(c)), k))
            s0 = W("stars", "In")
            if t > W("stars", "distant"):
                sp = int(366 * self.lap2(t) + 1e-6)
                k2 = ease((t - W("stars", "distant")) / 0.5) * gate(t, 0, 1, W("window", "You") - 0.4, W("window", "You") + 0.2)
                col = LIME if t > W("stars", "sixty-six") else AMBER
                g.add(mul(VGroup(label("SPINS  (vs STARS)", 20).move_to(c + V(0, -0.9)), num(str(sp), 64, col).move_to(c + V(0, -1.5))), k2))
                if t > W("stars", "One", 2):
                    g.add(mul(glyphs("+1", 40, LIME).move_to(c + V(-1.55, -1.5)), k2 * ease((t - W("stars", "One", 2)) / 0.4)))
        # the window: a star rising four minutes earlier each night; then a year of minutes fills a day
        w0 = W("window", "So")
        if w0 - 0.3 < t < W("moon", "And"):
            k = gate(t, w0 - 0.3, w0 + 0.3, W("moon", "And") - 0.6, W("moon", "And"))
            g.add(self.window_card(t, k))
        # the Moon's two counts
        m0 = W("moon", "Against")
        if t > m0 and t < SPACE_OUT - 1.0:
            k = gate(t, m0, m0 + 0.4, SPACE_OUT - 2.4, SPACE_OUT - 1.6)
            g.add(mul(VGroup(label("TURNS vs EARTH", 20).move_to(V(-5.0, 2.95)), num("0", 60, ICE).move_to(V(-5.0, 2.35))), k))
            if t > W("moon", "Against", 2):
                v = "1" if t > W("moon", "once") else "0"
                k2 = k * ease((t - W("moon", "Against", 2)) / 0.4)
                g.add(mul(VGroup(label("TURNS vs STARS", 20).move_to(V(-5.0, 1.45)), num(v, 60, LIME).move_to(V(-5.0, 0.85))), k2))
        return self.screen(g)

    def window_card(self, t, k):
        g = VGroup()
        C = V(4.7, 1.55)
        frame = RoundedRectangle(corner_radius=0.12, width=3.5, height=2.4).move_to(C)
        sky = frame.copy().set_fill("#061410", 1).set_stroke(INK, 4)
        g.add(shadow(frame, (0.04, -0.08), 0.15, 0.5), sky)
        hor = C[1] - 0.55
        hill = Polygon(V(C[0] - 1.72, hor), V(C[0] - 0.6, hor + 0.18), V(C[0] + 0.5, hor + 0.06), V(C[0] + 1.72, hor + 0.2),
                       V(C[0] + 1.72, C[1] - 1.16), V(C[0] - 1.72, C[1] - 1.16)).set_fill("#0E2A20", 1).set_stroke(width=0)
        mull = VGroup(Line(V(C[0], C[1] + 1.2), V(C[0], C[1] - 1.2)), Line(V(C[0] - 1.75, C[1]), V(C[0] + 1.75, C[1]))) \
            .set_stroke(INK, 3, opacity=0.7)
        a0 = W("window", "So")
        y0 = W("window", "After")
        if t < y0:
            # night 1, 2, 3: same clock-face moment, the star a little higher each night (it rose earlier)
            night = min(2, int((t - a0) / 1.2)) if t > a0 else 0
            h = 0.15 + 0.32 * night
            star = Star(5, outer_radius=0.11, inner_radius=0.05).set_fill(INK, 1).set_stroke(width=0).move_to(V(C[0] - 0.8 + 0.3 * night, hor + h))
            g.add(hill, lit(star, AMBER, 0.15, 0.5), mull)
            clock = ["21:00", "20:56", "20:52"][night]
            g.add(glyphs(f"night {night + 1}", 20, DIM).move_to(C + V(-1.0, 1.45)))
            g.add(glyphs(f"star rises {clock}", 22, AMBER).move_to(C + V(0.55, 1.45)))
        else:
            # a year of four-minute slivers fills a whole 24-hour dial
            g.add(hill, mull)
            q = ease((t - y0 - 0.3) / 2.6)
            D = C + V(0, 0.05)
            g.add(Circle(radius=0.85).move_to(D).set_fill(BG, 0.9).set_stroke(DIM, 2))
            if q > 0.002:
                g.add(AnnularSector(inner_radius=0.0, outer_radius=0.85, angle=-TAU * q, start_angle=PI / 2, arc_center=D)
                      .set_fill(LIME if q > 0.999 else AMBER, 0.75).set_stroke(width=0))
            g.add(glyphs(f"{int(24 * q * 60 + 1e-6) // 60} h", 28, INK).move_to(D + V(1.3, 0)))
            g.add(glyphs("365 x 4 min", 22, DIM).move_to(C + V(0, 1.45)))
        return mul(g, k)

    def hud_finale(self, t):
        """World-placed beside the coins: three by the edge, four from the table; 365 vs 366."""
        g = VGroup()
        P = V(4.6, 1.15)
        if t > W("finale", "three"):
            k = ease((t - W("finale", "three")) / 0.4)
            g.add(mul(VGroup(label("THE TEST", 22).move_to(V(-4.6, 1.87)), num("3", 88, ICE).move_to(V(-4.6, 1.15))), k))
        if t > W("finale", "students"):
            n = int(self.satC.turns(t) + 1e-6)
            g.add(self.turns_box(P, str(n), AMBER, "THE TABLE", a=ease((t - W("finale", "students")) / 0.4)))
        if t > W("finale", "calendar"):
            k = ease((t - W("finale", "calendar")) / 0.5)
            g.add(mul(VGroup(label("CALENDAR", 20).move_to(V(-4.6, -0.55)), num("365", 60, ICE).move_to(V(-4.6, -1.15))), k))
        if t > W("finale", "stars"):
            k = ease((t - W("finale", "stars")) / 0.5)
            g.add(mul(VGroup(label("STARS", 20).move_to(V(4.6, -0.55)), num("366", 60, LIME).move_to(V(4.6, -1.15))), k))
        # fade the side numbers as the camera pushes into the coin
        f = 1 - ease((t - W("finale", "loop")) / 1.0)
        return mul(g, f)
