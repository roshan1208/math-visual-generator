"""0.999... is exactly 1: the endless nines on trial.

Central device: one luminous number line and a pair of caliper JAWS. Each nine closes the jaws tenfold while the
line dives tenfold, so every level looks the same (self-similar) and one jaw stays pressed against 1. Points are
posts; names are tags hung on posts. Why two names: a decimal is a set of directions into slices, and 1 is a wall
(a fence post) between slices, reachable from both sides. Act 2 travels right along the canvas: halves (a glass)
and thirds (a three-slice ruler) have walls and twins too.

The line is drawn relative to the number 1 (screen x = x1 + (x - 1)·S0·10^z, with 10^(z-k) computed as one power),
so a zoom of a million decades never overflows. Every layer is a pure function of the clock (chunk-safe).
"""
from __future__ import annotations

from base import *

YL = -1.0                  # the number line's height at place A
S0 = 10.4                  # screen units per number unit at zoom 0
XMIN, XMAX = -9.8, 9.8     # place A's drawable span
STEEL, STEEL_D = "#C9D3E6", "#8592AE"
PANEL = interpolate_color(ManimColor(BG), ManimColor(INK), 0.09)
SLAB, SLAB2 = "#263C66", "#2C3672"   # the ruler body: this unit, the next unit
ACC = AMBER                # the accent (cyan in this palette): truth, the post, the endless nines
CI, CG, CT = np.array([-17.0, 0, 0]), np.array([17.0, 0, 0]), np.array([34.0, 0, 0])
GX, GB, GTOP = 14.5, -2.2, 2.35            # the glass (place G)
TX0, TLEN, TY = 28.5, 11.0, -0.9            # the thirds ruler (place T)
SNAP = 1.35                                 # cold open: the end image, then snap back to the start


def w(sec: str, word: str, k: int = 1) -> float:
    return cue(sec, word, k)


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def vis(t, t_in, t_out=None, f=0.35):
    a = ease((t - t_in) / f)
    if t_out is not None:
        a = min(a, ease((t_out - t) / f))
    return a


def fade(m: Mobject, op: float) -> Mobject:
    """Scale every part's own opacity (fresh mobjects only)."""
    if op >= 0.999:
        return m
    for sm in m.family_members_with_points():
        sm.set_fill(opacity=sm.get_fill_opacity() * op, family=False)
        sm.set_stroke(opacity=sm.get_stroke_opacity() * op, family=False)
    return m


def txt(s: str, size=36, color=INK, font=MATH_FONT) -> VMobject:
    return glyphs(s, size, color, font)


def halo(m: Mobject, color, reach=0.16, strength=0.4) -> VGroup:
    return soft_halo(m, color, reach, strength, layers=4)


class Track:
    """A keyframed value, pure function of time. .to(t0, dur, v) eases from the current value to v;
    .fn(t0, t1, f) follows f(t) inside [t0, t1] and holds f(t1) after."""

    def __init__(self, v0):
        self.v0, self.keys = v0, []

    def to(self, t0, dur, v, rate=None):
        self.keys.append((t0, max(dur, 1e-3), v, rate or rate_functions.ease_in_out_sine, None))
        self.keys.sort(key=lambda k: k[0])
        return self

    def set(self, t0, v):
        return self.to(t0, 1e-3, v, rate_functions.linear)

    def fn(self, t0, t1, f):
        self.keys.append((t0, t1 - t0, None, None, f))
        self.keys.sort(key=lambda k: k[0])
        return self

    def __call__(self, t):
        v = self.v0
        for t0, d, val, rate, f in self.keys:
            if t < t0:
                break
            if f is not None:
                v = f(min(t, t0 + d))
            else:
                v = v + (val - v) * rate(min(1.0, (t - t0) / d))
        return v


class Tag:
    def __init__(self, f, side, y, text, color, t_in, t_out=None, sub=None, size=32, bar=None, emph=None, dim=None,
                 pinx=None):
        self.f, self.side, self.y, self.text, self.color = f, side, y, text, color
        self.t_in, self.t_out, self.sub, self.size, self.bar, self.emph, self.dim = t_in, t_out, sub, size, bar, emph, dim
        self.pinx = pinx  # optional fixed screen x for the post (tags on another place's ruler)


class Row:
    """A line of characters that arrive one by one (rise + fade). Left-aligned at x0; mono=True puts every char in a
    fixed column (so digit columns line up between rows)."""

    def __init__(self, y, size, x0, chars, t_out=None, mono=None, glow=False, center=False):
        self.y, self.size, self.x0, self.chars, self.t_out, self.mono, self.glow = y, size, x0, chars, t_out, mono, glow
        self.center = center

    def mob(self, t, f=0.2):
        if self.t_out is not None and t > self.t_out + 0.4:
            return VGroup(), []
        out, pos, x = VGroup(), [], self.x0
        items = []
        for c, color, t_in in self.chars:
            g = txt(c, self.size, color)
            adv = self.mono if self.mono else (g.width + 0.05 * self.size / 48 if c not in " " else 0.28 * self.size / 48)
            items.append((g, x, adv, t_in, color, c))
            x += adv
        shift = -(x - self.x0) / 2 if self.center else 0.0
        for g, x, adv, t_in, color, c in items:
            if t < t_in or c == " ":
                pos.append(None)
                continue
            a = ease((t - t_in) / f)
            if self.t_out is not None:
                a = min(a, ease((self.t_out - t) / 0.4))
            cx = x + shift + (adv / 2 if self.mono else g.width / 2)
            g.move_to([cx, self.y + (1 - a) * 0.14, 0], aligned_edge=ORIGIN)
            if c in ".,":
                g.align_to([0, self.y - txt("0", self.size).height / 2 + (1 - a) * 0.14, 0], DOWN)
            pos.append(np.array([cx, self.y, 0]))
            fade(g, a)
            if self.glow and a > 0.05 and color == ACC:
                out.add(fade(halo(g, color, 0.12, 0.35), a))
            out.add(g)
        return out, pos


class PointNine(BaseScene):
    def construct(self):
        self.init_stage()
        self.plan()
        self.camera_plan()
        self.add(redraw(self.layer_line), redraw(self.layer_thirds), redraw(self.layer_glass),
                 redraw(self.layer_ruler3), redraw(self.layer_hud))
        self.effects()
        self.run_to(END)
        self.finish_stage()

    # ================================ the plan (every keyframe, from word cues) ================================
    def plan(self):
        S = {}
        self.S = S
        # ---- view of the line at place A: F (focus, number - 1), XF (focus screen x), Z (zoom, decades) ----
        # S*: the end image (cold open and the last frames): post at x = 1.5, zoom 1.2
        self.F, self.XF, self.Z = Track(0.0), Track(1.5), Track(1.2)
        self.XF.set(SNAP, 4.6)
        self.Z.set(SNAP, 0.0)
        # belief: the gaps a tenth, a hundredth, a thousandth (zoom so each looks the same)
        self.Z.to(w("belief", "hundredth") - 0.1, 0.8, 1.0).to(w("belief", "thousandth") - 0.1, 0.8, 2.0)
        self.Z.to(w("belief", "Surely"), 4.0, 3.2, rate_functions.ease_in_out_sine)
        self.Z.to(w("trial", "So"), 1.4, 0.0)
        # jaws: dive one decade per nine (Z = n keeps the jaws the same size on screen; x1 = 4.8 for that frame)
        self.XF.to(w("jaws", "pair") - 0.4, 0.8, 4.8)
        nine_t = [w("jaws", "close"), w("jaws", "nine", 2) + 0.9, w("jaws", "again") - 0.6,
                  w("jaws", "squeezes"), w("jaws", "every") + 0.1, w("jaws", "pressed") - 0.4]
        self.J_n = Track(0.0)
        for i, tn in enumerate(nine_t):
            dur = 0.9 if i < 4 else 0.45
            self.J_n.to(tn, dur, float(i + 1), rate_functions.ease_in_out_cubic)
            dive = tn + dur + (0.15 if i < 3 else (0.9 if i == 3 else 0.1))
            self.Z.to(dive, 0.7 if i < 4 else 0.45, float(i + 1), rate_functions.ease_in_out_cubic)
        # gap: four more nines, then a continuous self-similar dive while the COUNT runs away (geometry only needs Z = n)
        t10 = w("gap", "After")
        for i in range(4):
            tn = t10 + 0.05 + 0.38 * i
            self.J_n.to(tn, 0.2, 7.0 + i, rate_functions.ease_in_out_cubic)
            self.Z.to(tn + 0.18, 0.2, 7.0 + i, rate_functions.ease_in_out_cubic)
        tflow0, tflow1 = w("gap", "don't"), w("gap", "smaller") - 0.2
        flow = lambda t: 10.0 + 1.6 * (t - tflow0) - 0.6 * max(0.0, t - (tflow1 - 2.0)) ** 2 / 2
        self.J_n.fn(tflow0, tflow1, flow)
        self.Z.fn(tflow0, tflow1, flow)
        self.J_cl = Track(1.0)  # 1 = closed (S*)
        self.J_cl.set(SNAP, 0.0)
        self.J_cl.to(w("gap", "no") - 0.1, 1.1, 1.0, rate_functions.ease_in_out_cubic)
        self.J_cl.set(w("turn", "Not") + 1.2, 0.0)
        self.J_op = lambda t: vis(t, w("jaws", "jaws") - 0.2, w("turn", "Not") + 0.6, 0.5)
        tj, tnot, tans = w("jaws", "jaws"), w("turn", "Not"), w("ending", "answering")

        def lift(t):
            if t < SNAP:
                return 0.0
            if t < tnot - 1:
                return (1 - ease((t - tj + 0.2) / 0.7)) * 1.6
            if t < tans - 1:
                return ease((t - tnot) / 0.6) * 1.2
            return (1 - ease((t - tans + 0.3) / 0.7)) * 1.4
        self.J_lift = lift
        self.J_n.set(tans - 0.5, 1.0)
        self.J_cl.set(tans - 0.5, 0.0)
        self.J_cl.to(w("ending", "two") + 0.1, 0.9, 1.0, rate_functions.ease_in_out_cubic)
        # turn: back out to the whole line
        tback = w("turn", "Not") + 0.2
        self.Z.to(tback, 1.6, 0.0, rate_functions.ease_in_out_cubic)
        self.XF.to(tback, 1.6, 4.6)
        # between: 0.9 .. 1 fills the line
        self.Z.to(w("between", "Between") - 0.3, 1.0, 1.0)
        self.XF.to(w("between", "Between") - 0.3, 1.0, 5.2)
        self.Z.to(w("between", "Can") - 0.2, 1.2, 0.0)
        self.XF.to(w("between", "Can") - 0.2, 1.2, 4.6)
        # fence: slices; dive into slice 6 (0.6..0.7), then 0.62..0.63, back out; then the routes to the post
        tf = w("fence", "Because")
        self.XF.to(tf, 1.0, 3.5)
        tn = w("fence", "next") - 0.2
        self.F.to(tn, 1.1, -0.35, rate_functions.ease_in_out_cubic)
        self.XF.to(tn, 1.1, 0.0, rate_functions.ease_in_out_cubic)
        self.Z.to(tn, 1.1, 1.0, rate_functions.ease_in_out_cubic)
        te = w("fence", "And", 1) - 0.1
        self.F.to(te, 0.9, -0.375, rate_functions.ease_in_out_cubic)
        self.Z.to(te, 0.9, 2.0, rate_functions.ease_in_out_cubic)
        tm = w("fence", "Most") - 0.1
        self.F.to(tm, 1.4, 0.0, rate_functions.ease_in_out_cubic)
        self.XF.to(tm, 1.4, 3.5, rate_functions.ease_in_out_cubic)
        self.Z.to(tm, 1.4, 0.0, rate_functions.ease_in_out_cubic)
        tl = w("fence", "Come") - 0.1
        self.XF.to(tl, 1.0, 2.6)
        self.ls = [w("fence", "last", 1), w("fence", "last", 2), w("fence", "last", 3)]
        for i, t0 in enumerate(self.ls[1:]):
            self.Z.to(t0 - 0.15, 0.55, float(i + 1), rate_functions.ease_in_out_cubic)
        self.Z.to(w("fence", "Nine") - 0.1, 1.2, 3.0, rate_functions.ease_in_out_cubic)
        tr = w("fence", "Come", 2) - 0.1
        self.XF.to(tr, 1.0, -2.6)
        self.rs = [w("fence", "first", 2), w("fence", "every") - 0.05, w("fence", "time") + 0.15]
        self.Z.to(w("fence", "every") - 0.2, 0.5, 4.0, rate_functions.ease_in_out_cubic)
        self.Z.to(w("fence", "time") + 0.05, 0.5, 5.0, rate_functions.ease_in_out_cubic)
        self.XF.to(w("fence", "Two", 4) - 0.2, 1.0, 0.0)
        # twins: whole line again
        tw = w("twins", "And") - 0.1
        self.XF.to(tw, 1.5, 3.5, rate_functions.ease_in_out_cubic)
        self.Z.to(tw, 1.5, 0.0, rate_functions.ease_in_out_cubic)
        # close (after the iris into place A): two different numbers 0.700 and 0.704, zoom in on them
        self.tI1, self.tI2 = w("ruler", "halves") - 0.75, w("close", "One") - 0.85
        tci = self.tI2 + 0.4
        self.F.set(tci, -0.298)
        self.XF.set(tci, 0.0)
        self.Z.set(tci, 0.0)
        self.Z.to(w("close", "Zoom") - 0.1, 1.0, 1.0, rate_functions.ease_in_out_cubic)
        self.Z.to(w("close", "Zoom", 2) - 0.1, 1.0, 2.0, rate_functions.ease_in_out_cubic)
        tn1 = w("close", "Now") - 0.1
        self.F.to(tn1, 1.3, 0.0, rate_functions.ease_in_out_cubic)
        self.Z.to(tn1, 1.3, 0.0, rate_functions.ease_in_out_cubic)
        self.Z.to(w("close", "Ten") - 0.05, 0.7, 1.0, rate_functions.ease_in_out_cubic)
        self.Z.to(w("close", "million") - 0.1, 1.0, 6.0, rate_functions.ease_in_out_cubic)
        tfe0, tfe1 = w("close", "Forever"), w("close", "Still", 2) - 0.1
        self.Z.fn(tfe0, tfe1, lambda t: 6.0 + 9.0 * (t - tfe0) - 2.0 * (t - tfe0) ** 2)
        tz0 = w("close", "On", 3) - 0.1
        self.Z.to(tz0, 1.6, 0.0, rate_functions.ease_in_out_cubic)
        self.XF.to(tz0, 1.6, 4.6, rate_functions.ease_in_out_cubic)
        # ending: back to the start, then ease into S*
        tz1 = w("ending", "names") + 0.3
        self.XF.to(tz1, 2.2, 1.5, rate_functions.ease_in_out_cubic)
        self.Z.to(tz1, 2.2, 1.2, rate_functions.ease_in_out_cubic)

        # ---- the marker (hook and ending): f = -10^-m, snapping into the post ----
        self.M_m, self.M_snap = Track(0.0), Track(0.0)
        hooks = [("cold", ["Nine", "nine", "nine"], "end", "It", "exact"), ("ending", ["Nine", "nine", "nine"], "end", "It", None)]
        tc = w("cold", "And")
        for i, k in enumerate((1, 2, 3)):
            self.M_m.to(w("cold", "nine", k) - 0.05 if k > 1 else w("cold", "Nine") - 0.05, 0.4, float(k), rate_functions.ease_out_cubic)
        # the nines never end: an accelerating chase; the ruler dives behind the marker (lagging), so it never arrives
        tmo = w("cold", "Most")
        flow_m = lambda t: 3.0 + 2.2 * (t - tc) + 1.4 * (t - tc) ** 2
        self.M_m.fn(tc, tmo, flow_m)
        self.M_m.to(tmo, 2.5, flow_m(tmo) + 0.6, rate_functions.ease_out_sine)
        tce = w("ending", "and") - 0.05
        # single hops: the ruler dives just after the marker jumps; the stream: locked, the marker stays ~2 units short
        lagZ = lambda t: max(0.0, self.M_m(t if (tc <= t < 60 or t >= tce) else t - 0.35) - 0.7)
        self.Z.fn(w("cold", "Nine") - 0.05, w("exact", "one") - 0.1, lagZ)
        self.Z.to(w("exact", "one") - 0.1, 1.1, 0.0, rate_functions.ease_in_out_cubic)
        self.M_snap.to(w("exact", "one") - 0.1, 0.6, 1.0, rate_functions.ease_in_cubic)
        self.M_m.set(w("exact", "Exactly") + 1.0, 0.0)
        self.M_snap.set(w("exact", "Exactly") + 1.0, 0.0)
        te0 = w("ending", "Zero")
        self.M_m.to(w("ending", "Nine") - 0.05, 0.4, 1.0, rate_functions.ease_out_cubic)
        self.M_m.to(w("ending", "nine", 2) - 0.05, 0.4, 2.0, rate_functions.ease_out_cubic)
        self.M_m.to(w("ending", "nine", 3) - 0.05, 0.4, 3.0, rate_functions.ease_out_cubic)
        tea, ten = w("ending", "and") - 0.05, w("ending", "Not") - 0.2
        flow_e = lambda t: 3.0 + 2.2 * (t - tea) + 1.4 * (t - tea) ** 2
        self.M_m.fn(tea, ten, flow_e)
        self.Z.fn(w("ending", "Nine") - 0.05, w("ending", "never", 2) - 0.1, lagZ)
        self.Z.to(w("ending", "never", 2) - 0.1, 1.1, 0.0, rate_functions.ease_in_out_cubic)
        self.M_snap.to(w("ending", "never", 2) - 0.1, 0.6, 1.0, rate_functions.ease_in_cubic)
        self.M_op = lambda t: max(vis(t, w("cold", "Zero") - 0.1, w("exact", "Exactly") + 0.5, 0.3),
                                  vis(t, te0 - 0.1, w("ending", "Now") - 0.3, 0.3))
        self.hair = [(w("cold", "hair") - 0.3, w("cold", "doesn't") + 0.2), (w("ending", "Not") - 0.2, w("ending", "never", 2) + 0.2)]

        # ---- the post at 1 (height) ----
        self.P_h = Track(2.6)
        self.P_h.set(SNAP, 0.55)
        self.P_h.to(w("exact", "one") + 0.2, 0.6, 1.2, rate_functions.ease_out_back)
        self.P_h.to(w("trial", "So"), 0.8, 0.55)
        self.P_h.to(w("names", "Can") - 0.2, 0.7, 2.6, rate_functions.ease_out_back)
        self.P_h.to(w("thirds", "Test") + 1.0, 0.5, 0.55)
        self.P_h.to(w("verdict", "Point") - 0.2, 0.8, 2.6, rate_functions.ease_out_back)
        self.P_h.to(w("fence", "Because"), 0.8, 0.55)
        self.P_h.to(w("fence", "wall") - 0.2, 0.8, 2.6, rate_functions.ease_out_back)
        self.P_h.to(w("twins", "Point") - 0.3, 0.8, 1.6)
        self.P_h.to(w("ruler", "Cut"), 0.8, 0.55)
        self.P_h.to(w("close", "Now") + 0.6, 0.8, 1.6, rate_functions.ease_out_back)
        self.P_h.to(w("close", "On", 3) - 0.1, 0.8, 0.55)
        self.P_h.to(w("ending", "wall") - 0.4, 0.8, 2.6, rate_functions.ease_out_back)
        self.P_lit = lambda t: max(vis(t, -1, SNAP, 0.05), vis(t, w("exact", "one") + 0.3, w("belief", "Look"), 0.4),
                                   vis(t, w("verdict", "One") - 0.3, w("fence", "Because"), 0.4),
                                   vis(t, w("fence", "fence") - 0.2, w("twins", "Point"), 0.4),
                                   vis(t, w("close", "Now") + 0.6, w("close", "On", 3), 0.4),
                                   vis(t, w("ending", "wall") - 0.3))

        # ---- other posts: (f, color, t_in, t_out, height, lit) ----
        self.posts = [(-0.5, ICE, w("names", "One") - 0.2, w("names", "Can") + 0.3, 3.3, False),
                      (-0.5, ACC, w("twins", "Point") - 0.2, w("ruler", "disappear"), 2.4, True),
                      (-0.75, ACC, w("twins", "two") - 0.3, w("ruler", "disappear"), 1.5, True)]
        # walls of tenths that light up (trial teaser, twins, ending): (t_in, t_out, pennants)
        self.walls = [(w("trial", "spots") - 0.3, w("names", "First"), 1.1),
                      (w("twins", "twin") - 0.1, w("ruler", "Cut") + 0.4, 0.5),
                      (w("ending", "Now"), w("ending", "names") + 0.7, 1.1)]

        # ---- tags ----
        T = []
        hide_star = SNAP - 0.05
        tstar = w("ending", "two", 1) - 0.1
        for t0, t1 in ((0.05, hide_star), (tstar, None)):
            T.append(Tag(0.0, -1, YL + 2.45, "0.999…", ACC, t0, t1, size=40))
            T.append(Tag(0.0, +1, YL + 2.45, "1", ICE, t0 + 0.25, t1, size=40))
        # names: 1/2, 2/4, 0.5 on the 0.5 post (right side), then the "true name"
        tt = w("names", "true")
        emph = lambda t: 1 + 0.14 * ease((t - tt) / 0.5)
        dimf = lambda t: 1 - 0.65 * ease((t - tt) / 0.5)
        tout = w("names", "Can") + 0.3
        T += [Tag(-0.5, +1, YL + 3.0, "1/2", ICE, w("names", "half") - 0.1, tout, bar=(2, 1), dim=dimf),
              Tag(-0.5, +1, YL + 2.05, "2/4", ICE, w("names", "quarters") - 0.1, tout, bar=(4, 2), dim=dimf),
              Tag(-0.5, +1, YL + 1.1, "0.5", ACC, w("names", "five") - 0.1, tout, bar=(10, 5), emph=emph)]
        T += [Tag(0.0, +1, YL + 2.45, "1", ICE, w("names", "one", 4) - 0.1, w("thirds", "Test") + 0.6),
              Tag(0.0, -1, YL + 2.45, "?", ROSE, w("names", "two", 2) - 0.1, w("thirds", "Test") + 0.6)]
        # verdict: two names
        T += [Tag(0.0, -1, YL + 2.45, "0.999…", ACC, w("verdict", "names") - 0.25, w("fence", "Because")),
              Tag(0.0, +1, YL + 2.45, "1", ICE, w("verdict", "names") - 0.05, w("fence", "Because"))]
        # fence: the route tags grow digit by digit
        tL = [w("fence", "nine", 1), w("fence", "nine", 2), w("fence", "nine", 3)]
        for i, s in enumerate(("0.9", "0.99", "0.999…")):
            T.append(Tag(0.0, -1, YL + 2.45, s, ACC, tL[i] - 0.1 if i else tL[0] - 0.1, tL[i + 1] - 0.1 if i < 2 else w("twins", "Point")))
        tR = [w("fence", "one", 4), w("fence", "point", 2), w("fence", "zero", 1), w("fence", "zero", 2), w("fence", "zero", 3)]
        for i, s in enumerate(("1", "1.", "1.0", "1.00", "1.000…")):
            T.append(Tag(0.0, +1, YL + 2.45, s, ICE, tR[i] - 0.1, tR[i + 1] - 0.1 if i < 4 else w("twins", "Point")))
        # twins: 0.5 and 0.25
        tq = w("ruler", "disappear")
        T += [Tag(-0.5, -1, YL + 2.2, "0.4999…", ACC, w("twins", "forever") - 0.1, tq),
              Tag(-0.5, +1, YL + 2.2, "0.5", ICE, w("twins", "half") - 0.2, tq),
              Tag(-0.75, -1, YL + 1.3, "0.24999…", ACC, w("twins", "twin") - 0.2, tq, size=28),
              Tag(-0.75, +1, YL + 1.3, "0.25", ICE, w("twins", "two") - 0.1, tq, size=28)]
        # close: two different numbers, named
        tw0 = w("close", "Watch")
        T += [Tag(-0.300, -1, YL + 1.0, "0.700", ROSE, tw0 + 0.1, w("close", "Now"), size=30),
              Tag(-0.296, +1, YL + 1.0, "0.704", ICE, tw0 + 0.3, w("close", "Now"), size=30)]
        # close: the two names on the point while we zoom
        T += [Tag(0.0, -1, YL + 1.45, "0.999…", ACC, w("close", "nines") - 0.1, w("close", "On", 3) - 0.2, size=30),
              Tag(0.0, +1, YL + 1.45, "1", ICE, w("close", "one", 2) - 0.1, w("close", "On", 3) - 0.2, size=30)]
        self.tags = T

        # ---- the hair gap and the belief brackets ----
        self.brackets = [(1, w("belief", "tenth"), "0.1"), (2, w("belief", "hundredth"), "0.01"),
                         (3, w("belief", "thousandth"), "0.001"), (4, w("belief", "Surely") + 1.0, "0.0001")]
        self.br_out = w("trial", "So") + 0.3
        self.sliver = (w("belief", "sliver") - 0.3, w("trial", "So") + 0.2)

        # ---- slices (fence/twins/ruler): (level, t_in, t_out, digits) ----
        self.slices = [(1, w("fence", "ten") - 0.1, w("fence", "next") + 0.2, True),
                       (2, w("fence", "inside") - 0.6, w("fence", "Most") + 0.6, True),
                       (3, w("fence", "on", 1) - 0.1, w("fence", "Most") + 0.4, False),
                       (1, w("fence", "Most") + 0.6, w("fence", "Come") - 0.1, True),
                       ("route", w("fence", "Come") - 0.1, w("twins", "And") + 0.3, True),
                       (1, w("twins", "And") + 0.3, w("twins", "twin") - 0.2, True),
                       (1, w("twins", "twin") - 0.2, w("ruler", "Cut") + 0.3, False)]
        # highlighted slices: (level, j, color, t_in, t_out)
        H = [(1, -4, ACC, w("fence", "picks") - 0.1, w("fence", "Most") + 2.5),
             (2, -38, ACC, w("fence", "inside") - 0.1, w("fence", "Most") + 2.5),
             (3, -375, ACC, w("fence", "forever") - 0.4, w("fence", "Most") + 2.5)]
        lt = self.ls + [w("fence", "Nine") - 0.1]
        for i, t0 in enumerate(lt):
            H.append((i + 1, -1, ACC, t0, lt[i + 1] + 0.35 if i + 1 < len(lt) else w("twins", "And")))
        for i, t0 in enumerate(self.rs):
            H.append((i + 3, 0, ICE, t0, self.rs[i + 1] + 0.35 if i + 1 < len(self.rs) else w("twins", "And")))
        self.hl = H
        self.fields = (w("fence", "fields") - 0.4, w("twins", "And"))
        self.route_tag = [("0.6", w("fence", "picks") - 0.1, w("fence", "inside") - 0.2),
                          ("0.62", w("fence", "inside") - 0.2, w("fence", "on", 1) - 0.1),
                          ("0.62…", w("fence", "on", 1) - 0.1, w("fence", "But", 2) + 0.2)]

        # ---- generic dots on the line: (f_fn, color, t_in, t_out, r) ----
        D = []
        D.append((lambda t: -0.7, ICE, w("jaws", "different") - 0.1, w("jaws", "measure"), 0.09))
        D.append((lambda t: -0.4, ICE, w("jaws", "different") + 0.1, w("jaws", "measure"), 0.09))
        tb = w("between", "Between")
        D += [(lambda t: -0.1, ICE, tb, w("between", "Can"), 0.1), (lambda t: 0.0, ICE, tb + 0.1, w("between", "Can"), 0.1)]
        for i, v in enumerate((-0.05, -0.075, -0.025, -0.0875, -0.0625, -0.0375, -0.0125)):
            D.append((lambda t, v=v: v, DIM if i else ACC, w("between", "room") + 0.12 * i, w("between", "five") + (2.0 if i == 0 else 0.0), 0.07 if i else 0.1))
        tw0 = w("close", "Watch")
        D += [(lambda t: -0.300, ROSE, tw0, w("close", "Now"), 0.1), (lambda t: -0.296, ICE, tw0 + 0.15, w("close", "Now"), 0.1)]
        D.append((lambda t: 0.0, ACC, w("close", "Now"), w("close", "On", 3) + 0.2, 0.12))
        for i in range(7):
            D.append((lambda t, i=i: -(10.0 ** -(i + 1)), ACC, w("close", "every") + 0.13 * i - 0.6, w("ending", "So") + 0.2, 0.075))
        self.dots = D
        self.gap_pair = (w("jaws", "gap", 2) - 0.2, w("jaws", "measure"))
        self.close_gap = (w("close", "Zoom") + 0.3, w("close", "Now"))

        # ---- runner (turn): rose dot hopping toward 1 ----
        tr0 = w("turn", "racing")
        self.R_m = Track(0.0)
        for i in range(7):
            self.R_m.to(tr0 - 0.5 + 0.42 * i, 0.32, float(i + 1), rate_functions.ease_out_cubic)
        self.R_op = lambda t: vis(t, tr0 - 0.7, w("turn", "And") + 0.3)
        # turn: finite decimals fall short (tags at fixed screen spots, strings to their points)
        self.short = [("0.9", -1, w("turn", "Point") - 0.1, (-4.6, 1.5)), ("0.99", -2, w("turn", "Point", 2) - 0.1, (-0.9, 1.5)),
                      ("a billion 9s", -9, w("turn", "billion") - 0.1, (2.7, 1.5))]
        self.short_out = w("turn", "But")
        self.sits = (w("turn", "sits") - 0.2, w("between", "Test") + 0.3)
        # between: the candidate dot that falls behind
        self.C_f = Track(-1e-7)
        self.C_f.to(w("between", "falls") - 0.1, 1.0, -0.25, rate_functions.ease_in_out_cubic)
        self.C_op = lambda t: vis(t, w("between", "Any") - 0.2, w("between", "Nothing") + 0.3)

        # ---- hud: rows of characters (screen space) ----
        R = []
        s84 = 84
        def chars(seq):
            return [(c, col, t) for c, col, t in seq]
        # S* title (cold and the very end)
        star = [("0", INK, -1), (".", INK, -1), ("9", ACC, -1), ("9", ACC, -1), ("9", ACC, -1), ("…", ACC, -1), (" ", INK, -1),
                ("=", INK, -1), (" ", INK, -1), ("1", ICE, -1)]
        R.append(Row(2.7, s84, -2.9, star, t_out=SNAP - 0.25, glow=True))
        # hook
        hk = [("0", INK, w("cold", "Zero")), (".", INK, w("cold", "Point")), ("9", ACC, w("cold", "Nine")),
              ("9", ACC, w("cold", "nine", 2)), ("9", ACC, w("cold", "nine", 3))]
        hk += [("9", ACC, tc + 0.3 + 0.14 * i) for i in range(5)]
        hk += [("…", ACC, w("cold", "end") - 0.1), (" ", INK, 0), ("=", INK, w("exact", "one") - 0.05), (" ", INK, 0),
               ("1", ICE, w("exact", "Exactly") - 0.1)]
        R.append(Row(2.7, s84, -3.75, hk, t_out=w("trial", "So"), glow=True))
        # jaws: the nines being counted
        jn = [("0", INK, w("jaws", "nine") - 0.1), (".", INK, w("jaws", "nine") - 0.1)]
        jt = [w("jaws", "nine"), w("jaws", "nine", 2), w("jaws", "third")] + nine_t[3:] + [t10 + 0.05 + 0.38 * i for i in range(4)]
        jn += [("9", ACC, t) for t in jt]
        R.append(Row(2.45, 72, -3.4, jn, t_out=tflow0 + 0.05))
        ti = tflow0 + 0.05
        R.append(Row(2.45, 72, -1.4, [("0", INK, ti), (".", INK, ti), ("9", ACC, ti), ("9", ACC, ti), ("9", ACC, ti), ("…", ACC, ti)],
                     t_out=w("turn", "Not")))
        self.row_jaws_inf = (tflow0 + 0.05, w("turn", "Not"))
        # turn: keep writing (a cursor), then all at once
        kw = [("0", INK, w("turn", "three") - 0.2), (".", INK, w("turn", "three") - 0.2)] + \
             [("9", ACC, w("turn", "three") - 0.1 + 0.08 * i) for i in range(3)] + \
             [("9", ACC, w("turn", "keep") + 0.28 * i) for i in range(6)]
        self.kw_row = Row(2.45, 72, -3.4, kw, t_out=w("turn", "already") - 0.05)
        R.append(self.kw_row)
        self.cursor = (w("turn", "three") - 0.1, w("turn", "already") - 0.05)
        self.allrow = (w("turn", "already") - 0.05, w("between", "Test") + 0.3)
        # between: the challenge
        tcan = w("between", "Can")
        R.append(Row(2.45, 64, -4.4, [("0", INK, tcan), (".", INK, tcan), ("9", ACC, tcan), ("9", ACC, tcan), ("9", ACC, tcan),
                                   ("…", ACC, tcan), (" ", INK, 0), ("<", DIM, tcan + 0.3)], t_out=w("verdict", "Three"), center=False))
        self.box = (tcan + 0.5, w("between", "Nothing") + 0.2, w("between", "all") + 0.1)
        R.append(Row(2.45, 64, 0.7, [("<", DIM, tcan + 0.7), (" ", INK, 0), ("1", ICE, tcan + 0.9)], t_out=w("verdict", "Three")))
        # between: digit rows (mono columns)
        tany = w("between", "Any")
        nines = "0.99999999…"
        cand = "0.99999979…"
        R.append(Row(1.45, 58, -3.2, [(c, ACC if c == "9" else INK, tany - 0.4 + 0.03 * i) for i, c in enumerate(nines)],
                     t_out=w("between", "Nothing", 2), mono=0.56))
        R.append(Row(0.55, 58, -3.2, [(c, INK, tany + 0.2 + 0.03 * i) for i, c in enumerate(cand)],
                     t_out=w("between", "Nothing", 2), mono=0.56))
        self.scan = (tany + 0.6, w("between", "somewhere"), 8)  # column 8 holds the 7
        self.dip = (w("between", "eight") - 0.5, w("between", "Nothing", 2))
        self.ghosts = [("0.98…", 3, w("between", "falls") + 0.9), ("0.999995…", 7, w("between", "falls") + 1.5),
                       ("0.9999999989…", 11, w("between", "endless", 2) + 0.6)]
        # ending: the same row as the hook, then = 1
        te = w("ending", "Zero")
        en = [("0", INK, te), (".", INK, w("ending", "Point")), ("9", ACC, w("ending", "Nine")), ("9", ACC, w("ending", "nine", 2)),
              ("9", ACC, w("ending", "nine", 3))]
        en += [("9", ACC, w("ending", "and") + 0.25 + 0.14 * i) for i in range(5)]
        en += [("…", ACC, w("ending", "end") - 0.1)]
        R.append(Row(2.7, s84, -3.75, en, t_out=w("ending", "names") + 0.2, glow=True))
        star2 = [(c, col, w("ending", "names") + 0.4 + (0.35 if c in "=1" else 0)) for c, col, _ in star]
        R.append(Row(2.7, s84, -2.9, star2, glow=True))
        self.phrases_top = [("infinitely close, yet different?", INK, w("close", "Couldn't"), w("close", "never") + 0.3),
                            ("still one point", ACC, w("close", "Still", 2), w("close", "limit") - 0.3)]
        # the big moments get a designed card (Text test): picture dimmed, centred, held >= 2 s
        self.big_cards = [("0.999… = 1", "ONE NUMBER  ·  TWO NAMES", w("verdict", "names") + 0.6, w("fence", "Because") - 0.2),
                          ("never about nines", "EVERY WAY OF SLICING HAS WALLS", w("thirds3", "never") - 0.25,
                           w("close", "One") - 0.5)]
        self.rows = R
        self.doubt = (w("belief", "wrong") - 0.1, w("trial", "So"))
        self.under = [(w("belief", "zero") - 0.1, ROSE, 0), (w("belief", "one") - 0.1, ICE, 1)]

        # ---- docket (the claim on trial) ----
        self.dk = (w("trial", "trial") - 0.1, w("fence", "But") - 0.3)
        self.dk_claim = w("trial", "claim") - 0.1
        self.pip_in = [w("trial", "Three") + 0.15 * i for i in range(3)]
        self.pip_on = [w("thirds", "Test"), w("jaws", "Test"), w("between", "Test")]
        self.pip_ok = [w("thirds", "one", 4), w("gap", "Zero") + 0.3, w("between", "Nothing") + 0.4]
        self.pip_q = (w("thirds", "speck") - 0.1, w("verdict", "Three"))
        self.pip_all = w("verdict", "Three")
        self.strike = w("verdict", "same") - 0.1
        self.swap = w("verdict", "point", 2)

        # ---- readout (gap) and atom ----
        self.ro = (w("gap", "metre") - 0.1, w("turn", "Not") + 0.3)
        self.atom = (w("gap", "atom") - 0.4, w("gap", "don't"))
        self.ro_lines = [(w("gap", "how") - 0.1, "gap ?"), (w("gap", "tenth") - 0.1, "gap < 0.1"),
                         (w("gap", "millionth") - 0.1, "gap < 0.000001"), (w("gap", "any") - 0.1, "gap < any size"),
                         (w("gap", "Zero") - 0.05, "gap = 0")]
        self.zoomro = [(w("close", "Zoom") - 0.1, w("close", "Now") + 0.3), (w("close", "Ten") - 0.1, w("close", "On", 3) + 0.2)]

    # ================================ camera ================================
    def camera_plan(self):
        sh = self.shot
        io = rate_functions.ease_in_out_sine
        star = ((1.3, 0.45), 1.55)
        sh(0, (1.3, 0.55), 1.8, 0.01)
        sh(0.02, *star, 1.3, rate_functions.ease_out_cubic)
        sh(SNAP, (0, 0), 1.0, 0.01)
        sh(w("cold", "Nine") - 0.1, (3.0, -0.4), 1.25, 0.8)
        sh(w("cold", "nine", 3) - 0.1, (3.3, -0.5), 1.5, 0.8)
        sh(w("cold", "And"), (3.4, -0.5), 1.75, 2.2, io)
        sh(w("exact", "Exactly") + 0.2, (0, 0), 1.0, 1.4)
        sh(w("exact", "Exactly") + 1.7, (0.3, 0.1), 1.1, 4.5, io)
        sh(w("belief", "And"), (2.2, -0.3), 1.3, 1.2)
        sh(w("belief", "Surely"), (3.9, -0.55), 2.0, 3.6, io)
        sh(w("trial", "So"), (0, 0), 1.0, 1.2)
        sh(w("names", "First"), (-0.9, 0.35), 1.25, 1.2)
        sh(w("names", "Can") - 0.3, (3.0, 0.45), 1.45, 1.0)
        sh(w("thirds", "Test") - 0.3, CI, 1.0, 1.8)
        sh(w("jaws", "Test") - 0.3, (0, 0), 1.0, 1.8)
        sh(w("jaws", "pair") - 0.3, (-0.2, -0.3), 1.1, 1.4)
        sh(w("gap", "smaller") - 0.2 - 0.3, (1.0, -0.5), 1.25, 4.0, io)
        sh(w("turn", "Case") - 0.2, (0, 0), 1.0, 1.2)
        sh(w("turn", "racing") - 0.6, (3.4, -0.55), 2.2, 1.4)
        sh(w("turn", "And") - 0.1, (0, 0), 1.0, 1.2)
        sh(w("turn", "sits") - 0.3, (3.2, -0.2), 1.6, 1.5)
        sh(w("between", "Test") - 0.2, (0, 0), 1.0, 1.2)
        sh(w("between", "Between") - 0.2, (0.6, -0.3), 1.15, 5.5, io)
        sh(w("between", "Can") - 0.2, (0.2, 0.2), 1.08, 5.5, io)
        sh(w("between", "Nothing") - 0.4, (0, 0), 1.0, 1.2)
        sh(w("verdict", "One") - 0.5, (3.2, 0.1), 1.5, 1.4)
        sh(w("fence", "But") - 0.2, (0, 0), 1.0, 1.2)
        sh(w("fence", "Come") - 0.2, (0.6, 0.0), 1.25, 1.2)
        sh(w("fence", "Come", 2) - 0.2, (-0.6, 0.0), 1.25, 1.2)
        sh(w("fence", "Two", 4) - 0.3, (0, 0.2), 1.35, 1.2)
        sh(w("twins", "And") - 0.1, (0, 0), 1.0, 1.4)
        sh(w("twins", "Point") - 0.3, (-1.6, 0.25), 1.2, 1.2)
        sh(w("twins", "Every") - 0.2, (-2.2, 0.1), 1.12, 1.4)
        sh(w("ruler", "So") - 0.1, (0, 0), 1.0, 1.2)
        sh(self.tI1 + 0.4, CG + np.array([-1.0, 0, 0]), 1.15, 0.01)
        sh(w("glass", "Soon") - 0.2, (GX + 0.2, 1.95), 2.8, 2.4, io)
        sh(w("glass", "Make") - 0.2, CG + np.array([-1.0, 0, 0]), 1.15, 1.2)
        sh(w("binary", "Written") - 0.3, CG + np.array([1.6, 0.25, 0]), 1.12, 1.2)
        sh(w("thirds3", "Thirds") - 0.6, CT + np.array([0, 0.1, 0]), 1.25, 2.0)
        sh(w("thirds3", "endless") - 0.2, CT + np.array([-0.9, 0.05, 0]), 1.45, 4.5, io)
        sh(w("thirds3", "point", 2) - 0.6, (TX0 + TLEN / 3 - 0.7, TY + 0.6), 2.0, 2.0, io)
        sh(w("thirds3", "Every") - 0.3, CT + np.array([0, 0.45, 0]), 1.0, 1.4)
        sh(self.tI2 + 0.4, (0, 0), 1.0, 0.01)
        sh(w("close", "Still", 2) - 0.4, (0, -0.4), 1.3, 0.8)
        sh(w("close", "On", 3) - 0.1, (0, 0), 1.0, 1.2)
        sh(w("close", "On", 3) + 1.3, (2.0, -0.3), 1.25, 3.8, io)
        sh(w("close", "every") - 0.8, (3.6, -0.55), 2.4, 2.0, io)
        sh(w("ending", "So") - 0.2, (0, 0), 1.0, 1.2)
        sh(w("ending", "Nine") - 0.1, (3.0, -0.4), 1.25, 0.8)
        sh(w("ending", "nine", 3) - 0.1, (3.3, -0.5), 1.5, 0.8)
        sh(w("ending", "and") - 0.1, (3.4, -0.5), 1.75, 1.8, io)
        sh(w("ending", "Now") - 0.2, (0, 0), 1.0, 1.6)
        sh(w("ending", "names") + 0.3, *star, 2.2)
        sh(END - 1.7, (1.3, 0.55), 1.8, 1.7, rate_functions.ease_in_cubic)

    def effects(self):
        hit = lambda t, at, p=0.8: self.hit(t, at, ACC, p, sparks=False, punch=False)
        self.hit(w("exact", "Exactly"), (4.6, YL + 0.6), ACC, 1.0, sparks=False, punch=True)
        hit(w("gap", "Zero"), (4.8, YL + 0.6), 0.8)
        hit(w("verdict", "names"), (4.6, YL + 1.3), 0.9)
        hit(w("glass", "full", 2), (GX, GTOP - 0.1), 0.9)
        hit(w("close", "point"), (0.0, YL), 0.8)
        self.transition(SNAP - 0.35, "iris", dur=0.7, at=(1.5, YL))
        self.transition(self.tI1, "iris", dur=0.8, at=(-0.0, YL))
        self.transition(self.tI2, "iris", dur=0.8, at=(0.0, YL))

    # ================================ helpers ================================
    def near(self, x, reach):
        return abs(self.frame_cam.get_center()[0] - x) < reach

    def view(self, t):
        z = self.Z(t)
        s = S0 * 10.0 ** z
        return self.XF(t) - self.F(t) * s, z, s

    def tag_mob(self, X, tg: Tag, t):
        a = vis(t, tg.t_in, tg.t_out, 0.3)
        if a <= 0.01:
            return None
        age = max(0.0, t - tg.t_in)
        lab = txt(tg.text, tg.size, tg.color)
        body = VGroup(lab)
        if tg.sub:
            sub = txt(tg.sub, tg.size * 0.55, tg.color)
            sub.next_to(lab, RIGHT, buff=0.03, aligned_edge=DOWN).shift(DOWN * 0.07)
            body.add(sub)
        if tg.bar:
            n, k = tg.bar
            L = 1.15
            segs = VGroup()
            for i in range(n):
                r = Rectangle(width=L / n - 0.025, height=0.2, stroke_width=0,
                              fill_color=tg.color if i < k else DIM, fill_opacity=0.9 if i < k else 0.25)
                r.move_to([i * L / n + L / (2 * n), 0, 0])
                segs.add(r)
            segs.next_to(body, RIGHT, buff=0.22)
            body.add(segs)
        rect = RoundedRectangle(corner_radius=0.12, width=body.width + 0.38, height=max(body.height, 0.36) + 0.26,
                                fill_color=PANEL, fill_opacity=0.97, stroke_color=tg.color, stroke_width=2.4).move_to(body)
        card = VGroup(shadow(rect, (0.03, -0.06), 0.08, 0.45), rect, body)
        A = np.array([X + tg.side * 0.07, tg.y, 0])
        corner = rect.get_corner(UL if tg.side > 0 else UR)
        hang = A + np.array([tg.side * 0.16, -0.18, 0])
        card.shift(hang - corner)
        full = VGroup(card, Line(A, hang, stroke_color=tg.color, stroke_width=2),
                      Circle(radius=0.045, stroke_color=tg.color, stroke_width=2.2).move_to(A))
        theta = -tg.side * 0.2 * math.exp(-3.2 * age) * math.sin(7.5 * age)
        full.rotate(theta, about_point=A)
        if age < 0.45:
            full.shift(UP * (1 - ease(age / 0.45)) * 0.45)
        if tg.emph:
            full.scale(tg.emph(t), about_point=A)
        if tg.emph and tg.emph(t) > 1.01:
            full.add_to_back(fade(halo(full[0][1], tg.color, 0.2, 0.35),
                                  (tg.emph(t) - 1) / 0.14))
        op = a * (tg.dim(t) if tg.dim else 1.0)
        return fade(full, op)

    def post_mob(self, X, h, color, lit, op=1.0, width=6):
        if h <= 0.02 or op <= 0.01:
            return VGroup()
        ln = Line([X, YL, 0], [X, YL + h, 0], stroke_color=color, stroke_width=width)
        cap = Dot([X, YL + h, 0], radius=0.07, color=color)
        g = VGroup(ln, cap)
        if lit > 0.01:
            g.add_to_back(fade(halo(ln, color, 0.1, 0.3), lit))
        return fade(g, op)

    def pennants(self, X, y, op, s=1.0):
        a = Polygon([X - 0.03, y, 0], [X - 0.03, y - 0.26 * s, 0], [X - 0.3 * s, y - 0.13 * s, 0], stroke_width=0,
                    fill_color=ACC, fill_opacity=0.9)
        b = Polygon([X + 0.03, y, 0], [X + 0.03, y - 0.26 * s, 0], [X + 0.3 * s, y - 0.13 * s, 0], stroke_width=0,
                    fill_color=ICE, fill_opacity=0.9)
        return fade(VGroup(a, b), op)

    def jaws_mob(self, xl, xr, op, lift, contact):
        yb = YL + 1.22 + lift
        top = yb + 0.11
        beam = Rectangle(width=(xr - xl) + 1.5, height=0.22, stroke_width=0, fill_color=STEEL, fill_opacity=0.95)
        beam.move_to([(xl + xr) / 2 + 0.2, yb, 0])
        beam_sh = Rectangle(width=(xr - xl) + 1.5, height=0.05, stroke_width=0, fill_color=STEEL_D, fill_opacity=0.95)
        beam_sh.move_to(beam.get_bottom() + UP * 0.025)
        tip = YL + 0.03 + lift
        L = Polygon([xl - 0.36, top, 0], [xl, top, 0], [xl, tip, 0], [xl - 0.06, tip, 0], [xl - 0.36, tip + 0.62, 0],
                    stroke_width=0, fill_color=STEEL, fill_opacity=0.97)
        Rr = Polygon([xr + 0.36, top, 0], [xr, top, 0], [xr, tip, 0], [xr + 0.06, tip, 0], [xr + 0.36, tip + 0.62, 0],
                     stroke_width=0, fill_color=STEEL, fill_opacity=0.97)
        eL = Line([xl, top - 0.12, 0], [xl, tip, 0], stroke_color=ACC, stroke_width=3)
        eR = Line([xr, top - 0.12, 0], [xr, tip, 0], stroke_color=ACC, stroke_width=3)
        knob = RoundedRectangle(corner_radius=0.06, width=0.5, height=0.36, stroke_width=0, fill_color=STEEL_D,
                                fill_opacity=0.95).move_to([xl - 0.2, yb + 0.25, 0])
        g = VGroup(shadow(VGroup(beam, L, Rr), (0.06, -0.1), 0.12, 0.45), beam, beam_sh, L, Rr, knob,
                   halo(eL, ACC, 0.12, 0.35), halo(eR, ACC, 0.12, 0.35 + 0.4 * contact), eL, eR)
        return fade(g, op)

    # ================================ layer: the line at place A ================================
    def layer_line(self):
        t = self.t()
        g = VGroup()
        if not self.near(0, 16.0):
            return g
        x1, z, s = self.view(t)
        X = lambda f: x1 + f * s
        xa, xb = max(XMIN, x1 - s), min(XMAX, x1 + 0.3 * s)
        # fields (fence): left field cyan, right field ice
        fa = vis(t, *self.fields, 0.6)
        if fa > 0.01:
            if x1 > xa:
                g.add(Rectangle(width=x1 - xa, height=1.7, stroke_width=0, fill_color=ACC, fill_opacity=0.07 * fa)
                      .move_to([(xa + x1) / 2, YL + 0.85, 0]))
            if xb > x1:
                g.add(Rectangle(width=xb - x1, height=1.7, stroke_width=0, fill_color=ICE, fill_opacity=0.07 * fa)
                      .move_to([(x1 + xb) / 2, YL + 0.85, 0]))
        # slices (bands, walls, digits)
        for k, t0, t1, digits in self.slices:
            a = vis(t, t0, t1, 0.45)
            if a <= 0.01:
                continue
            if k == "route":
                k = int(math.floor(z + 1e-6)) + 1
            sp = S0 * 10.0 ** (z - k)
            if sp < 0.25:
                continue
            jlo, jhi = math.ceil((xa - x1) / sp) - 1, math.floor((xb - x1) / sp)
            if jhi - jlo > 200:
                continue
            for j in range(jlo, jhi + 1):
                l, r = max(xa, x1 + j * sp), min(xb, x1 + (j + 1) * sp)
                if r - l < 0.01:
                    continue
                if j % 2 == 0:
                    g.add(Rectangle(width=r - l, height=0.95, stroke_width=0, fill_color=INK, fill_opacity=0.045 * a)
                          .move_to([(l + r) / 2, YL + 0.475, 0]))
                if digits and sp > 0.55 and r - l > 0.3 and (k > 10 or 10 ** k + j >= 0):
                    d = (10 ** k + j) % 10 if k < 12 else j % 10
                    lab = self.world(txt(str(d), 24, DIM, MONO).move_to([x1 + (j + 0.5) * sp, YL + 1.12, 0]))
                    if XMIN + 0.3 < lab.get_x() < XMAX - 0.3:
                        g.add(fade(lab, 0.8 * a))
            xs = np.array([x1 + j * sp for j in range(jlo, jhi + 2) if xa <= x1 + j * sp <= xb])
            if len(xs):
                pa, pb = np.stack([xs, np.full(len(xs), YL - 0.12), np.zeros(len(xs))], 1), \
                    np.stack([xs, np.full(len(xs), YL + 0.95), np.zeros(len(xs))], 1)
                g.add(segments(pa, pb, stroke_color=ICE, stroke_width=2, stroke_opacity=0.45 * a))
        # highlighted slices
        for k, j, col, t0, t1 in self.hl:
            a = vis(t, t0, t1, 0.3)
            if a <= 0.01:
                continue
            sp = S0 * 10.0 ** (z - k)
            l, r = max(xa, x1 + j * sp), min(xb, x1 + (j + 1) * sp)
            if r - l < 0.004:
                continue
            g.add(Rectangle(width=r - l, height=0.95, stroke_width=0, fill_color=col, fill_opacity=0.2 * a)
                  .move_to([(l + r) / 2, YL + 0.475, 0]))
            g.add(Line([l, YL + 0.95, 0], [r, YL + 0.95, 0], stroke_color=col, stroke_width=3, stroke_opacity=0.9 * a))
        # the ruler body: a solid slab under the line, carrying the ticks (left of 1: this unit; right: the next)
        if xb > xa:
            for l, r, col in ((xa, min(x1, xb), SLAB), (max(xa, x1), xb, SLAB2)):
                if r - l > 0.01:
                    sl = Rectangle(width=r - l, height=0.86, stroke_width=0, fill_color=col, fill_opacity=0.96)
                    sl.move_to([(l + r) / 2, YL - 0.43, 0])
                    g.add(shadow(sl, (0.04, -0.1), 0.16, 0.5), sl)
                    g.add(Line([l, YL - 0.86, 0], [r, YL - 0.86, 0], stroke_color=BG, stroke_width=3, stroke_opacity=0.6))
        # base line
        if xb > xa:
            if x1 > xa:
                ln = Line([xa, YL, 0], [min(x1, xb), YL, 0], stroke_color=INK, stroke_width=3.2, stroke_opacity=0.85)
                g.add(ln)
            if xb > x1:
                g.add(Line([max(xa, x1), YL, 0], [xb, YL, 0], stroke_color=ICE, stroke_width=3.2, stroke_opacity=0.55))
        # sweep along 0..1 ("the line from zero to one")
        ts0 = w("jaws", "zero")
        if ts0 - 0.1 < t < ts0 + 1.6:
            a = clamp((t - ts0) / 1.1)
            xe = xa + (min(x1, xb) - xa) * rate_functions.ease_in_out_sine(a)
            sw = Line([xa, YL, 0], [max(xa + 0.01, xe), YL, 0], stroke_color=ACC, stroke_width=5)
            g.add(fade(VGroup(halo(sw, ACC, 0.14, 0.5), sw), 1 - clamp((t - ts0 - 1.1) / 0.5)))
        # ticks (self-similar ruler, measured from 1)
        kmin = max(0, int(math.floor(z)) - 2)
        kmax = int(math.floor(z + math.log10(S0 / 0.06)))
        lab_on = 1.0
        for k in range(kmin, kmax + 1):
            sp = S0 * 10.0 ** (z - k)
            if sp < 0.06:
                break
            q = clamp(math.log10(sp / 0.06) / 2.2)
            fi = clamp(math.log10(sp / 0.06) / 0.45)
            jlo, jhi = math.ceil((xa - x1) / sp), math.floor((xb - x1) / sp)
            if k < 12:
                jlo = max(jlo, -(10 ** k))
            if jhi - jlo > 420 or jhi < jlo:
                continue
            js = [j for j in range(jlo, jhi + 1) if k == kmin or j % 10 != 0]
            if not js:
                continue
            xs = np.array([x1 + j * sp for j in js])
            h = 0.06 + 0.3 * q
            pa = np.stack([xs, np.full(len(xs), YL), np.zeros(len(xs))], 1)
            pb = np.stack([xs, np.full(len(xs), YL - h), np.zeros(len(xs))], 1)
            g.add(segments(pa, pb, stroke_color=INK, stroke_width=1.4 + 1.6 * q, stroke_opacity=(0.25 + 0.6 * q) * fi))
            if lab_on and 1.5 <= sp <= 40 and k <= 5:
                for j in js:
                    x = x1 + j * sp
                    N = 10 ** k + j
                    if N < 0 or abs(x) > 6.6:
                        continue
                    if k == 0:
                        st = str(N)
                    else:
                        ip, fp = divmod(N, 10 ** k)
                        st = f"{ip}.{fp:0{k}d}".rstrip("0").rstrip(".")
                    lab = self.world(txt(st, 22 + 6 * q, INK, MONO).move_to([x, YL - 0.64, 0]))
                    g.add(fade(lab, 0.75 * clamp((sp - 1.5) / 1.2)))
        # belief: gap brackets [1 - 10^-k, 1]
        for k, t0, lab in self.brackets:
            a = vis(t, t0 - 0.1, self.br_out, 0.3)
            if a <= 0.01:
                continue
            wd = S0 * 10.0 ** (z - k)
            l = max(xa, x1 - wd)
            if x1 - l < 0.01:
                continue
            g.add(fade(Rectangle(width=x1 - l, height=0.34, stroke_width=0, fill_color=ROSE, fill_opacity=0.35)
                       .move_to([(l + x1) / 2, YL + 0.17 + 0.0 * k, 0]), a))
            g.add(fade(Line([l, YL + 0.34, 0], [x1, YL + 0.34, 0], stroke_color=ROSE, stroke_width=3), a))
            if wd > 0.6 and (x1 - wd / 2) > XMIN + 0.5:
                g.add(fade(txt(lab, 30, ROSE, MONO).move_to([x1 - wd / 2, YL + 0.62, 0]), a))
        da = vis(t, w("belief", "wrong") - 0.3, w("belief", "Look") + 0.3, 0.4)
        if da > 0.01:
            xg = x1 - 1.2 - 0.08 * math.sin(2.2 * t)
            band = Rectangle(width=x1 - xg, height=0.36, stroke_width=0, fill_color=ROSE, fill_opacity=0.35 + 0.15 * math.sin(5 * t))
            band.move_to([(xg + x1) / 2, YL + 0.18, 0])
            ring = Circle(radius=0.13, stroke_color=ROSE, stroke_width=3).move_to([xg, YL, 0])
            q = txt("?", 48, ROSE).move_to([(xg + x1) / 2, YL + 0.75 + 0.05 * math.sin(3 * t), 0])
            g.add(fade(VGroup(halo(band, ROSE, 0.1, 0.35), band, ring, q), da))
        sa = vis(t, *self.sliver, 0.4)
        if sa > 0.01:
            pulse = 0.75 + 0.25 * math.sin(6 * t)
            sl = Rectangle(width=0.07, height=0.55, stroke_width=0, fill_color=ROSE, fill_opacity=0.9).move_to([x1 - 0.05, YL + 0.3, 0])
            q = txt("?", 44, ROSE).move_to([x1 - 0.05, YL + 0.95, 0])
            g.add(fade(VGroup(halo(sl, ROSE, 0.12, 0.5), sl, q), sa * pulse))
        # two-number gaps (jaws intro, close)
        for (t0, t1), (fa_, fb_) in ((self.gap_pair, (-0.7, -0.4)), (self.close_gap, (-0.300, -0.296))):
            a = vis(t, t0, t1, 0.3)
            if a > 0.01:
                l, r = X(fa_), X(fb_)
                if r - l > 0.02:
                    g.add(fade(Rectangle(width=r - l, height=0.3, stroke_width=0, fill_color=ROSE, fill_opacity=0.32)
                               .move_to([(l + r) / 2, YL + 0.15, 0]), a))
                    if r - l > 1.2:
                        g.add(fade(txt("gap", 28, ROSE, MONO).move_to([(l + r) / 2, YL + 0.55, 0]), a))
        # trial: the three tests, previewed as emblems
        e0, e1 = w("trial", "Three"), w("trial", "Every") - 0.2
        if e0 - 0.2 < t < e1 + 0.5:
            for i in range(3):
                a = vis(t, e0 + 0.35 * i, e1 - 0.1 * (2 - i), 0.35)
                if a <= 0.01:
                    continue
                c = np.array([-4.6 + 4.6 * i, 0.75, 0])
                if i == 0:
                    ic = VGroup(*[RoundedRectangle(corner_radius=0.05, width=0.62, height=0.3, stroke_width=0, fill_color=ICE,
                                                   fill_opacity=0.85).move_to(c + np.array([-0.7 + 0.7 * k, 0.2, 0])) for k in range(3)])
                elif i == 1:
                    ic = VGroup(Rectangle(width=1.7, height=0.1, stroke_width=0, fill_color=STEEL, fill_opacity=0.95).move_to(c + UP * 0.42),
                                Polygon(c + np.array([-0.75, 0.42, 0]), c + np.array([-0.6, 0.42, 0]), c + np.array([-0.6, -0.05, 0]),
                                        c + np.array([-0.78, 0.2, 0]), stroke_width=0, fill_color=STEEL, fill_opacity=0.95),
                                Polygon(c + np.array([0.75, 0.42, 0]), c + np.array([0.6, 0.42, 0]), c + np.array([0.6, -0.05, 0]),
                                        c + np.array([0.78, 0.2, 0]), stroke_width=0, fill_color=STEEL, fill_opacity=0.95),
                                Rectangle(width=1.2, height=0.08, stroke_width=0, fill_color=ROSE, fill_opacity=0.7).move_to(c + DOWN * 0.02))
                else:
                    ic = VGroup(Dot(c + np.array([-0.6, 0.1, 0]), radius=0.1, color=ACC), Dot(c + np.array([0.6, 0.1, 0]), radius=0.1, color=ICE),
                                txt("?", 40, ROSE).move_to(c + UP * 0.2))
                num = txt(["I", "II", "III"][i], 40, ACC, MONO).move_to(c + np.array([0, 1.0, 0]))
                lab = txt(["thirds", "measure the gap", "find one between"][i], 40, INK, MONO).move_to(c + DOWN * 0.55)
                card = RoundedRectangle(corner_radius=0.18, width=4.3, height=2.5, fill_color=PANEL, fill_opacity=0.95,
                                        stroke_color=AXIS, stroke_width=1.5).move_to(c + UP * 0.2)
                rise = (1 - ease((t - e0 - 0.35 * i) / 0.5)) * 0.3
                g.add(fade(VGroup(shadow(card, (0.04, -0.08), 0.12, 0.45), card, ic, num, lab).shift(UP * -rise), a))
        # walls of tenths, with twin pennants
        for t0, t1, pen in self.walls:
            a = vis(t, t0, t1, 0.4)
            if a <= 0.01:
                continue
            for i in range(1, 10):
                x = X(-i / 10)
                if not XMIN < x < XMAX:
                    continue
                ai = a * ease((t - t0 - 0.06 * (9 - i)) / 0.35)
                if ai <= 0.01:
                    continue
                if abs(i / 10 - 0.5) < 1e-9 and pen < 1:
                    continue
                g.add(self.post_mob(x, pen, ACC, 0.6 * ai, 0.85 * ai, 3))
                g.add(self.pennants(x, YL + pen, ai, 1.15 if pen > 1 else 0.8))
        # posts
        for f, col, t0, t1, hh, lit in self.posts:
            a = vis(t, t0, t1, 0.35)
            if a > 0.01:
                x = X(f)
                grow = ease((t - t0) / 0.6)
                g.add(self.post_mob(x, hh * grow, col, 1.0 if lit else 0.0, a))
        ph = self.P_h(t)
        if xa - 0.1 <= x1 <= xb + 0.1:
            g.add(self.post_mob(x1, ph, ACC if self.P_lit(t) > 0.05 else INK, self.P_lit(t), 1.0, 6))
        # dots
        for ff, col, t0, t1, r in self.dots:
            a = vis(t, t0, t1, 0.3)
            if a <= 0.01:
                continue
            x = X(ff(t))
            if not XMIN < x < XMAX:
                continue
            d = Dot([x, YL, 0], radius=r * (0.6 + 0.4 * ease((t - t0) / 0.3)), color=col)
            g.add(fade(VGroup(halo(d, col, 0.12, 0.45), d), a))
        # between: the candidate number's dot (falls behind)
        ca = self.C_op(t)
        if ca > 0.01:
            x = X(self.C_f(t)) - (0.0 if t > w("between", "falls") else 0.32)
            d = Dot([x, YL, 0], radius=0.1, color=ROSE)
            g.add(fade(VGroup(halo(d, ROSE, 0.12, 0.45), d), ca))
        # the marker (hook / ending) and the hair gap
        ma = self.M_op(t)
        if ma > 0.01:
            m, sn = self.M_m(t), self.M_snap(t)
            fm = -(10.0 ** -m) * (1 - sn)
            xm = X(fm)
            hairy = any(a0 < t < a1 for a0, a1 in self.hair)
            if hairy and sn < 0.5:
                xm = min(xm, x1 - 0.09)
            d = Dot([xm, YL, 0], radius=0.11, color=ACC)
            stem = Line([xm, YL, 0], [xm, YL + 0.5, 0], stroke_color=ACC, stroke_width=3)
            g.add(fade(VGroup(halo(d, ACC, 0.16, 0.6), stem, d), ma))
            for a0, a1 in self.hair:
                ha = vis(t, a0, a1, 0.3)
                if ha > 0.01 and sn < 0.5:
                    blink = 1.0 if t < a1 - 0.6 else 0.5 + 0.5 * math.cos(30 * t)
                    gap = Rectangle(width=max(0.05, x1 - xm - 0.02), height=0.4, stroke_width=0, fill_color=ROSE,
                                    fill_opacity=0.85).move_to([(xm + x1) / 2, YL + 0.2, 0])
                    lab = txt("a hair  short?", 30, ROSE, MONO).move_to([(xm + x1) / 2, YL + 0.78, 0])
                    g.add(fade(VGroup(halo(gap, ROSE, 0.1, 0.4), gap, lab), ha * blink))
        # runner (turn)
        ra = self.R_op(t)
        if ra > 0.01:
            m = self.R_m(t)
            xr = X(-(10.0 ** -m))
            xr = min(xr, x1 - 0.22)
            trail = Line([xr - 1.4, YL + 0.12, 0], [xr, YL + 0.12, 0], stroke_color=ROSE, stroke_width=5, stroke_opacity=0.25)
            d = Dot([xr, YL + 0.12, 0], radius=0.1, color=ROSE)
            g.add(fade(VGroup(trail, halo(d, ROSE, 0.14, 0.5), d), ra))
        # turn: finite decimals with strings to their points, each "< 1"
        for s_, e, t0, (tx, ty) in self.short:
            a = vis(t, t0, self.short_out, 0.3)
            if a <= 0.01:
                continue
            xp = X(-(10.0 ** e)) if e > -9 else x1 - 0.04
            lab = txt(s_, 34, INK)
            tail = txt("< 1", 30, ROSE)
            row = VGroup(lab, tail.next_to(lab, RIGHT, buff=0.18))
            tail_a = ease((t - w("turn", "short") + 0.2) / 0.35)
            fade(tail, tail_a)
            card = self.card(row, pad=(0.4, 0.3))
            card.move_to([tx, ty, 0])
            strg = Line(card.get_bottom(), [xp, YL + 0.05, 0], stroke_color=DIM, stroke_width=1.6)
            pd = Dot([xp, YL, 0], radius=0.06, color=INK)
            g.add(fade(VGroup(strg, pd, card), a))
        # turn: the number that sits still, with its question
        sa = vis(t, *self.sits, 0.4)
        if sa > 0.01:
            bob = 0.06 * math.sin(3 * t)
            d = Dot([x1 - 0.25, YL, 0], radius=0.11, color=ACC)
            q = txt("?", 48, ACC).move_to([x1 - 0.25, YL + 0.7 + bob, 0])
            g.add(fade(VGroup(halo(d, ACC, 0.16, 0.6), d, q), sa))
        # jaws
        ja = self.J_op(t)
        if ja > 0.01:
            n, cl = self.J_n(t), self.J_cl(t)
            wd = S0 * 10.0 ** (z - n) if n < 1e5 else S0
            xl = x1 - wd * (1 - cl)
            contact = bump(t, w("jaws", "pressed") - 0.1, 0.9) + 0.6 * vis(t, w("gap", "Zero") - 0.1, w("turn", "Not"))
            gapa = vis(t, w("jaws", "close") - 0.2, w("gap", "no") + 0.6, 0.4) * (0.7 + 0.3 * math.sin(5 * t)
                                                                                    if t > w("gap", "smaller") - 0.2 else 1)
            if gapa > 0.01 and x1 - xl > 0.03:
                gf = Rectangle(width=x1 - xl, height=0.24, stroke_width=0, fill_color=ROSE, fill_opacity=0.5)
                gf.move_to([(xl + x1) / 2, YL + 0.12, 0])
                g.add(fade(VGroup(halo(gf, ROSE, 0.1, 0.3), gf), gapa * ja))
            aa = vis(t, *self.atom, 0.4)
            if aa > 0.01:
                c = np.array([(xl + x1) / 2, YL + 0.5, 0])
                at = VGroup()
                for i, ang in enumerate((-0.16, 0.0, 0.16)):
                    e = Ellipse(width=0.85 * (x1 - xl), height=0.62, stroke_color=ICE, stroke_width=2.2, stroke_opacity=0.75)
                    e.rotate(ang + 0.05 * math.sin(1.3 * t + i), about_point=ORIGIN).move_to(c)
                    at.add(e)
                for i in range(3):
                    ph = 1.7 * t + 2.1 * i
                    pe = c + np.array([0.425 * (x1 - xl) * math.cos(ph), 0.31 * math.sin(ph), 0])
                    at.add(Dot(pe, radius=0.06, color=ICE))
                nuc = Dot(c, radius=0.17, color=ACC)
                at.add(halo(nuc, ACC, 0.2, 0.6), nuc)
                g.add(fade(at, aa))
            g.add(self.jaws_mob(xl, x1, ja, self.J_lift(t), contact))
            # readout above the beam
            ra_ = vis(t, *self.ro, 0.35) * ja
            if ra_ > 0.01:
                lines = self.readout(t)
                parts = []
                for s_, col in lines:
                    if parts:
                        parts.append(txt("·", 42, DIM, MONO))
                    parts.append(txt(s_, 42, col, MONO))
                grp = VGroup(*parts).arrange(RIGHT, buff=0.22)
                if x1 - xl > 2:
                    grp.move_to([(xl + x1) / 2, YL + 1.72, 0])
                else:
                    grp.move_to([x1 - 0.7 - grp.width / 2, YL + 0.95, 0])
                g.add(fade(grp, ra_))
        # tags
        for tg in self.tags:
            if tg.t_in - 0.1 > t or (tg.t_out is not None and t > tg.t_out + 0.5):
                continue
            m = self.tag_mob(X(tg.f), tg, t)
            if m is not None:
                g.add(m)
        # route tag (fence example point 0.62)
        for s_, t0, t1 in self.route_tag:
            a = vis(t, t0, t1, 0.25)
            if a > 0.01:
                lab = txt(s_, 40, ACC)
                card = self.card(lab, pad=(0.45, 0.3))
                card.move_to([0, 2.1, 0])
                g.add(fade(card, a))
        # "limit" under the post (close)
        la = vis(t, w("close", "limit") - 0.15, w("ending", "So"), 0.35)
        if la > 0.01:
            g.add(fade(txt("limit", 34, ACC).move_to([x1 - 0.75, YL + 0.75, 0]), la))
        # close: zoom readout near the point
        for k_, (z0, z1) in enumerate(self.zoomro):
            za = vis(t, z0, z1, 0.3)
            if za > 0.01:
                zz = self.Z(t)
                st = f"zoom ×{int(round(10 ** round(zz))):,}" if zz < 6.5 else None
                mob = txt(st, 44, ICE, MONO) if st else VGroup(txt("zoom ", 44, ICE, MONO), self.pow10(zz, 44, ICE, "×")).arrange(RIGHT, buff=0.1)
                g.add(fade(mob.move_to([self.XF(t), YL - 1.0, 0]), za))
        return g

    def pow10(self, e, size, color, prefix=""):
        base = txt(prefix + "10", size, color, MONO)
        ex = txt(f"{int(e):,}", size * 0.6, color, MONO).next_to(base, RIGHT, buff=0.04).align_to(base, UP).shift(UP * 0.12)
        return VGroup(base, ex)

    def readout(self, t):
        n = self.J_n(t)
        units = ["1 m", "10 cm", "1 cm", "1 mm", "0.1 mm", "10 µm", "1 µm", "100 nm", "10 nm", "1 nm", "0.1 nm"]
        last = [s_ for t0, s_ in self.ro_lines if t >= t0]
        if last:
            col = ACC if last[-1] == "gap = 0" else ROSE
            cnt = self.count(t)
            return [(cnt, DIM), (last[-1], col)]
        k = int(round(n))
        out = [(f"{k} nines", DIM), (f"jaw width {units[min(k, 10)]}", ICE)]
        if t > self.atom[0] + 0.3 and k >= 10:
            out.append(("≈ an atom", ACC))
        return out

    def count(self, t):
        t0 = w("gap", "don't")
        t1 = w("gap", "million") + 0.3
        if t < t0:
            return f"{int(round(self.J_n(t)))} nines"
        a = clamp((t - t0) / (t1 - t0))
        n = 10 ** (1 + 5 * a * a)
        if a < 1:
            return f"{int(n):,} nines"
        return "1,000,000 nines" if t < w("gap", "any") else "endless nines"

    # ================================ layer: hud (screen space) ================================
    def layer_hud(self):
        t = self.t()
        g = VGroup()
        if self.near(0, 9.0) or t < SNAP + 0.5:
            for r in self.rows:
                if r is self.kw_row and t > self.kw_row.t_out + 0.5:
                    continue
                m, pos = r.mob(t)
                g.add(m)
                if r.chars and r.chars[0][2] == w("cold", "Zero") and pos:
                    self.hook_pos = pos
            self.hud_extras(t, g)
        for s_, col, t0, t1 in self.phrases_top:
            a = vis(t, t0, t1, 0.35)
            if a > 0.01:
                m = txt(s_, 60, col).move_to([0, 2.45 + (1 - ease((t - t0) / 0.4)) * 0.12, 0])
                if s_.endswith("?"):
                    q = txt("?", 60, ROSE)
                    m = txt(s_[:-1], 60, col).move_to([-0.2, 2.45, 0])
                    q.next_to(m, RIGHT, buff=0.06).align_to(m, DOWN)
                    m = VGroup(m, q)
                g.add(fade(VGroup(halo(m, ACC, 0.12, 0.3), m) if col == ACC else m, a))
        self.docket(t, g)
        for big, sub, t0, t1 in self.big_cards:
            a = vis(t, t0, t1, 0.4)
            if a <= 0.01:
                continue
            rise = (1 - ease((t - t0) / 0.5)) * 0.15
            scrim = Rectangle(width=config.frame_width * 1.3, height=config.frame_height * 1.3, stroke_width=0,
                              fill_color=BG, fill_opacity=0.68)
            m = txt(big, 104, ACC)
            sub_m = txt(sub, 46, INK, MONO).next_to(m, DOWN, buff=0.5)
            body = VGroup(m, sub_m).move_to([0, 0.45 - rise, 0])
            half = max(m.width, sub_m.width) / 2 + 0.6
            rules = VGroup(*[Line([-half, yy, 0], [half, yy, 0], stroke_color=ACC, stroke_width=2.5, stroke_opacity=0.7)
                             for yy in (body.get_top()[1] + 0.45, body.get_bottom()[1] - 0.45)])
            panel = RoundedRectangle(corner_radius=0.25, width=2 * half + 0.6, height=body.height + 1.6, stroke_width=0,
                                     fill_color=BG, fill_opacity=0.9).move_to(body)
            g.add(fade(scrim, a), fade(VGroup(panel, halo(m, ACC, 0.14, 0.35), m, sub_m, rules), a))
        return self.screen(g)

    def hud_extras(self, t, g):
        # belief: doubt over "=", underlines under 0 and 1
        da = vis(t, *self.doubt, 0.3)
        pos = getattr(self, "hook_pos", None)
        if pos and len(pos) > 13:
            if da > 0.01 and pos[12] is not None:
                q = txt("?", 54, ROSE).move_to(pos[12] + UP * 0.78)
                g.add(fade(q, da))
            for t0, col, which in self.under:
                a = vis(t, t0, self.doubt[1], 0.3)
                p = pos[0] if which == 0 else pos[14]
                if a > 0.01 and p is not None:
                    u = Line(p + np.array([-0.26, -0.55, 0]), p + np.array([-0.26 + 0.52 * ease((t - t0) / 0.4), -0.55, 0]),
                             stroke_color=col, stroke_width=5)
                    g.add(fade(VGroup(halo(u, col, 0.1, 0.4), u), a))
        # turn: the cursor (keep writing), then every nine at once
        ca = vis(t, *self.cursor, 0.15)
        if ca > 0.01:
            _, kp = self.kw_row.mob(t)
            pts = [p for p in kp if p is not None]
            if pts:
                blink = 1.0 if (t * 2.2) % 1 < 0.6 else 0.15
                cur = Rectangle(width=0.06, height=0.75, stroke_width=0, fill_color=ROSE, fill_opacity=0.9)
                cur.move_to(pts[-1] + RIGHT * 0.42)
                g.add(fade(cur, ca * blink))
        aa = vis(t, *self.allrow, 0.3)
        if aa > 0.01:
            t0 = self.allrow[0]
            row = VGroup(txt("0", 72, INK), txt(".", 72, INK))
            row[0].move_to([-3.1, 2.45, 0])
            row[1].next_to(row[0], RIGHT, buff=0.05).align_to(row[0], DOWN)
            x, sc = row[1].get_right()[0] + 0.05, 1.0
            for i in range(44):
                if t < t0 + 0.025 * i:
                    break
                nine = txt("9", 72, ACC).scale(sc)
                nine.move_to([x + nine.width / 2, 2.45 - (1 - sc) * 0.27, 0])
                x += nine.width + 0.05 * sc
                sc *= 0.88
                row.add(nine)
            lim = Dot([x + 0.06, 2.2, 0], radius=0.05, color=ACC)
            row.add(lim)
            g.add(fade(VGroup(halo(row, ACC, 0.1, 0.25), row), aa))
            if t > w("turn", "All"):
                lab = txt("every nine, all at once", 46, ICE, MONO).move_to([0.2, 1.6, 0])
                g.add(fade(lab, aa * ease((t - w("turn", "All")) / 0.4)))
        # between: the empty slot, then it collapses
        b0, b1, b2 = self.box
        ba = vis(t, b0, b2 + 0.3, 0.3)
        if ba > 0.01:
            sq = 1 - ease((t - b1) / (b2 - b1)) if t > b1 else 1.0
            bx = Rectangle(width=max(0.02, 0.95 * sq), height=0.95, stroke_color=ACC, stroke_width=3, fill_opacity=0)
            bx.move_to([0.0, 2.45, 0])
            q = txt("?", 54, ACC).move_to(bx)
            pul = 0.7 + 0.3 * math.sin(5 * t)
            g.add(fade(VGroup(halo(bx, ACC, 0.12, 0.4 * pul), bx, fade(q, sq)), ba))
        # between: scanning highlight down the digit columns, then the dip
        s0, s1, col = self.scan
        if s0 < t < self.dip[1] + 0.3:
            c = min(col, int((t - s0) / (s1 - s0) * col)) if t < s1 else col
            x = -3.2 + 0.56 * (c + 0.5)
            hl = RoundedRectangle(corner_radius=0.08, width=0.54, height=1.85, stroke_width=0,
                                  fill_color=ROSE if t > s1 else ACC, fill_opacity=0.16).move_to([x, 1.0, 0])
            g.add(fade(hl, vis(t, s0, self.dip[1], 0.3)))
            da2 = vis(t, *self.dip, 0.3)
            if da2 > 0.01:
                g.add(fade(txt("≤ 8", 46, ROSE, MONO).move_to([x, -0.2, 0]), da2))
        for s_, colk, t0 in self.ghosts:
            a = vis(t, t0, t0 + 1.3, 0.25)
            if a > 0.01:
                row = VGroup(*[txt(c, 40, ROSE if i == colk else DIM) for i, c in enumerate(s_)])
                for i, m in enumerate(row):
                    m.move_to([-3.2 + 0.4 * (i + 0.5), 0, 0])
                    if s_[i] == ".":
                        m.shift(DOWN * 0.12)
                row.shift(DOWN * 0.3)
                g.add(fade(row, a * 0.8))

    def docket(self, t, g):
        a = vis(t, *self.dk, 0.4)
        if a <= 0.01:
            return
        y = 3.56
        swapped = t > self.swap
        claim = txt("0.999… = 1" if swapped else "0.999… < 1", 42, ACC if swapped else ROSE)
        ca = ease((t - self.dk_claim) / 0.4)
        sw_a = ease((t - self.swap) / 0.4) if swapped else 1.0
        fade(claim, ca * sw_a)
        pips = VGroup()
        for i in range(3):
            st = ["I", "II", "III"][i]
            on = t > self.pip_on[i]
            ok = t > self.pip_ok[i] or t > self.pip_all
            col = ACC if ok else (INK if on else DIM)
            c = Circle(radius=0.2, stroke_color=col, stroke_width=2.5,
                       fill_color=ACC if ok else BG, fill_opacity=0.9 if ok else 0.0)
            lab = txt(st, 22, BG if ok else col, MONO).move_to(c)
            p = VGroup(c, lab)
            if i == 0 and self.pip_q[0] < t < self.pip_q[1]:
                p.add(txt("?", 26, ROSE).next_to(c, UR, buff=-0.05))
            pa = ease((t - self.pip_in[i]) / 0.35)
            if on and not ok:
                p.add_to_back(fade(halo(c, INK, 0.1, 0.3), 0.6 + 0.4 * math.sin(4 * t)))
            pulse = bump(t, self.pip_all + 0.25 * i, 0.5)
            p.scale(1 + 0.25 * pulse)
            pips.add(fade(p, pa))
        pips.arrange(RIGHT, buff=0.22)
        body = VGroup(claim, pips).arrange(RIGHT, buff=0.38)
        card = self.card(body, pad=(0.6, 0.32))
        card.move_to([0, y, 0])
        if t > self.strike and not swapped:
            k = ease((t - self.strike) / 0.35)
            cl = claim
            st = Line(cl.get_left() + LEFT * 0.05, cl.get_left() + RIGHT * (cl.width + 0.1) * k + LEFT * 0.05,
                      stroke_color=ROSE, stroke_width=4)
            card.add(st)
        if swapped:
            card.add_to_back(fade(halo(card[1], ACC, 0.18, 0.35), sw_a))
        g.add(fade(card, a))

    # ================================ layer: place I (thirds) ================================
    def layer_thirds(self):
        t = self.t()
        g = VGroup()
        if not self.near(CI[0], 15.0) or not (w("names", "Can") < t < w("gap", "Make")):
            return g
        ox = CI[0]
        t_div, t_whole = w("thirds", "Divide"), w("thirds", "make") - 0.3
        sep = 0.4 * ease((t - t_div) / 0.6) * (1 - ease((t - t_whole) / 0.7))
        bar_a = vis(t, w("thirds", "Test") - 0.2)
        BY, PW = 1.75, 2.8
        for k in range(3):
            x = ox - PW + PW * k + (k - 1) * sep
            pc = RoundedRectangle(corner_radius=0.1, width=PW - 0.04, height=0.72, stroke_width=0, fill_color=ICE, fill_opacity=0.85)
            pc.move_to([x, BY, 0])
            lab = txt("1/3", 34, BG).move_to(pc)
            la = vis(t, w("thirds", "three", 1) - 0.1, t_whole + 0.1, 0.25)
            g.add(fade(VGroup(shadow(pc, (0.04, -0.07), 0.1, 0.4), pc), bar_a), fade(lab, la * bar_a))
        g.add(fade(txt("1", 46, BG).move_to([ox, BY, 0]), vis(t, w("thirds", "whole") - 0.1, None, 0.3)))
        size = 72
        advs = [0.62, 0.36, 0.62, 0.62, 0.62, 0.78]
        x0 = ox - sum(advs) / 2 - 0.2
        cx = [x0 + sum(advs[:i]) + advs[i] / 2 for i in range(6)]
        xend = x0 + sum(advs)
        base = lambda y: y - txt("0", size).height / 2
        ys = [0.72, -0.02, -0.76]
        appear = [[w("thirds", "Point"), w("thirds", "Point"), w("thirds", "three", 2), w("thirds", "three", 3),
                   w("thirds", "three", 4), w("thirds", "threes")]]
        t_st = w("thirds", "stack")
        appear += [[t_st + 0.3] * 6, [t_st + 0.65] * 6]
        chars = "0.333…"
        for r in range(3):
            for i, c in enumerate(chars):
                ta = appear[r][i] - 0.05
                if t < ta:
                    continue
                a = ease((t - ta) / 0.25)
                fly = 0.0 if r == 0 else (1 - ease((t - ta) / 0.6))
                src = np.array([ox - PW + PW * r, BY, 0])
                dst = np.array([cx[i], ys[r], 0])
                m = txt(c, size, ICE if c == "3" else INK).move_to(dst + (src - dst) * fly)
                if c == ".":
                    m.align_to([0, base(ys[r]) + (src - dst)[1] * fly, 0], DOWN)
                g.add(fade(m, a))
            if r > 0 and t > appear[r][0]:
                g.add(fade(txt("+", 54, DIM).move_to([x0 - 0.45, ys[r], 0]), ease((t - appear[r][0]) / 0.3)))
        sp_t = w("thirds", "speck") - 0.15
        if t > sp_t:
            a = vis(t, sp_t, w("jaws", "Test"), 0.3)
            for r in range(3):
                d = Dot([xend + 0.22, ys[r] + 0.05, 0], radius=0.07, color=ROSE)
                g.add(fade(VGroup(halo(d, ROSE, 0.1, 0.5), d), a))
            g.add(fade(txt("+ a speck?", 30, ROSE, MONO).move_to([xend + 1.55, ys[0] + 0.05, 0]), a))
        tl = w("thirds", "times") - 0.2
        if t > tl:
            ln = Line([x0 - 0.75, -1.2, 0], [xend + 0.1, -1.2, 0], stroke_color=INK, stroke_width=3)
            g.add(fade(ln, ease((t - tl) / 0.4)))
        res_t = [w("thirds", "is"), w("thirds", "is"), w("thirds", "nine", 1), w("thirds", "nine", 2), w("thirds", "nine", 3),
                 w("thirds", "nine", 3) + 0.4]
        walk0 = w("thirds", "digit", 1)
        RY = -1.72
        for i in range(2, 5):
            ta = walk0 + 0.25 * (i - 2)
            a = vis(t, ta, res_t[i] + 0.35, 0.15)
            if a > 0.01:
                col = RoundedRectangle(corner_radius=0.08, width=0.56, height=3.05, stroke_width=0, fill_color=ACC,
                                       fill_opacity=0.15).move_to([cx[i], -0.5, 0])
                g.add(fade(col, a))
        for i, c in enumerate("0.999…"):
            if t < res_t[i]:
                continue
            a = ease((t - res_t[i]) / 0.25)
            m = txt(c, size, ACC if c in "9…" else INK).move_to([cx[i], RY + (1 - a) * 0.12, 0])
            if c == ".":
                m.align_to([0, base(RY), 0], DOWN)
            g.add(fade(VGroup(halo(m, ACC, 0.1, 0.3) if c in "9…" else VGroup(), m), a))
        te = w("thirds", "So", 1)
        if t > te:
            eq = VGroup(txt("=", 60, INK), txt("1", 68, ICE)).arrange(RIGHT, buff=0.25)
            eq.move_to([xend + 0.95, RY, 0])
            q = vis(t, w("thirds", "doubter") - 0.1, None, 0.3)
            g.add(fade(eq, ease((t - te) / 0.35)))
            if q > 0.01:
                g.add(fade(txt("?", 48, ROSE).move_to(eq[0].get_center() + UP * 0.62), q))
        return g

    # ================================ layer: place G (the glass, binary) ================================
    def level(self, t):
        if not hasattr(self, "_lev"):
            tg = lambda wd, k=1: w("glass", wd, k)
            L = Track(0.0)
            L.to(tg("pour") - 0.05, 0.75, 0.5, rate_functions.ease_out_cubic)
            L.to(tg("fill") - 0.05, 0.8, 0.75, rate_functions.ease_out_cubic)
            L.to(tg("half", 3) - 0.1, 0.8, 0.875, rate_functions.ease_out_cubic)
            L.to(tg("sixteenth") - 0.1, 0.6, 0.9375, rate_functions.ease_out_cubic)
            a0, a1 = tg("sixteenth") + 0.7, tg("Make") - 0.2
            L.fn(a0, a1, lambda t: 1 - 2.0 ** -(4 + (t - a0) * 1.15))
            L.to(tg("and", 2) - 0.1, 1.0, 1.0, rate_functions.ease_in_out_sine)
            self._lev = L
            self._pours = [(tg("pour") - 0.1, tg("pour") + 0.75), (tg("fill") - 0.1, tg("fill") + 0.8),
                           (tg("half", 3) - 0.15, tg("half", 3) + 0.75), (tg("sixteenth") - 0.15, tg("sixteenth") + 0.55)]
            self._pours += [(a0 + (k - 4) / 1.15 - 0.15, a0 + (k - 4) / 1.15 + 0.25) for k in range(5, 12)]
        return self._lev(t)

    def layer_glass(self):
        t = self.t()
        g = VGroup()
        if not self.near(CG[0], 15.0) or not (w("ruler", "halves") - 1.0 < t < w("close", "One")):
            return g
        ga = vis(t, w("ruler", "halves") - 0.6)
        yfull = GTOP - 0.12
        H = yfull - GB
        hw = lambda y: 1.05 + 0.25 * (y - GB) / (GTOP - GB)
        yl = lambda L: GB + H * L
        L = self.level(t)
        y = yl(L)
        # water
        if L > 0.002:
            water = Polygon([GX - hw(GB), GB, 0], [GX + hw(GB), GB, 0], [GX + hw(y), y, 0], [GX - hw(y), y, 0],
                            stroke_width=0, fill_color=ACC, fill_opacity=0.28)
            deep = Polygon([GX - hw(GB), GB, 0], [GX + hw(GB), GB, 0], [GX + hw(GB + (y - GB) * 0.5), GB + (y - GB) * 0.5, 0],
                           [GX - hw(GB + (y - GB) * 0.5), GB + (y - GB) * 0.5, 0], stroke_width=0, fill_color=ACC, fill_opacity=0.12)
            surf = Line([GX - hw(y), y, 0], [GX + hw(y), y, 0], stroke_color=ACC, stroke_width=4)
            g.add(water, deep, halo(surf, ACC, 0.14, 0.55), surf)
        # the space left (rose), shrinking
        sa = vis(t, w("glass", "fill") - 0.2, w("glass", "full", 2) + 0.2, 0.3)
        if sa > 0.01 and yfull - y > 0.004:
            sp = Polygon([GX - hw(y), y, 0], [GX + hw(y), y, 0], [GX + hw(yfull), yfull, 0], [GX - hw(yfull), yfull, 0],
                         stroke_width=0, fill_color=ROSE, fill_opacity=0.28)
            g.add(fade(sp, sa))
        # pour streams
        for p0, p1 in getattr(self, "_pours", []):
            a = vis(t, p0, p1, 0.12)
            if a > 0.01:
                st = Line([GX + 0.6, 4.3, 0], [GX + 0.6, y, 0], stroke_color=ACC, stroke_width=7, stroke_opacity=0.6)
                g.add(fade(VGroup(halo(st, ACC, 0.1, 0.35), st), a))
        # the glass itself
        wall_l = Line([GX - hw(GB) - 0.06, GB, 0], [GX - hw(GTOP) - 0.06, GTOP, 0], stroke_color=INK, stroke_width=4, stroke_opacity=0.75)
        wall_r = Line([GX + hw(GB) + 0.06, GB, 0], [GX + hw(GTOP) + 0.06, GTOP, 0], stroke_color=INK, stroke_width=4, stroke_opacity=0.75)
        base = Polygon([GX - hw(GB) - 0.06, GB, 0], [GX + hw(GB) + 0.06, GB, 0], [GX + hw(GB) + 0.02, GB - 0.24, 0],
                       [GX - hw(GB) - 0.02, GB - 0.24, 0], stroke_color=INK, stroke_width=2, stroke_opacity=0.5,
                       fill_color=INK, fill_opacity=0.12)
        shine = Line([GX - hw(GB) + 0.2, GB + 0.3, 0], [GX - hw(GTOP) + 0.22, GTOP - 0.35, 0], stroke_color=WHITE,
                     stroke_width=8, stroke_opacity=0.1)
        rim = VGroup(Line([GX - hw(GTOP) - 0.14, GTOP, 0], [GX - hw(GTOP) + 0.05, GTOP, 0]),
                     Line([GX + hw(GTOP) - 0.05, GTOP, 0], [GX + hw(GTOP) + 0.14, GTOP, 0])).set_stroke(INK, 4, 0.75)
        glass = VGroup(shadow(VGroup(wall_l, wall_r, base), (0.08, -0.12), 0.16, 0.5), base, wall_l, wall_r, rim, shine)
        g.add(fade(glass, ga))
        # brackets: the size of each pour (right side)
        labs = [("1/2", w("glass", "half", 1)), ("1/4", w("glass", "quarter")), ("1/8", w("glass", "eighth")),
                ("1/16", w("glass", "sixteenth"))]
        for k, (s_, t0) in enumerate(labs, 1):
            a = vis(t, t0 - 0.1, w("binary", "Halves"), 0.3)
            if a <= 0.01:
                continue
            y0, y1 = yl(1 - 2.0 ** -(k - 1)), yl(1 - 2.0 ** -k)
            xb = GX + hw(GTOP) + 0.35
            br = VGroup(Line([xb, y0 + 0.03, 0], [xb + 0.18, y0 + 0.03, 0]), Line([xb + 0.18, y0 + 0.03, 0], [xb + 0.18, y1 - 0.03, 0]),
                        Line([xb, y1 - 0.03, 0], [xb + 0.18, y1 - 0.03, 0])).set_stroke(ACC, 2.5)
            lab = self.world(txt(s_, 36, ACC, MONO).move_to([xb + 0.65, (y0 + y1) / 2, 0]))
            g.add(fade(VGroup(br, lab), a))
        # what's left (left side)
        la = vis(t, w("glass", "fill") - 0.2, w("binary", "Written"), 0.3)
        if la > 0.01:
            if t >= w("glass", "full", 2) - 0.1:
                s_, col = "space left: 0", ACC
            else:
                k = max(1, int(math.floor(-math.log2(max(1e-12, 1 - L)) + 1e-6)))
                s_, col = f"space left: 1/{2 ** k:,}", ROSE
            lab = txt(s_, 38, col, MONO)
            lab.move_to([GX + 0.1, GTOP + 0.45, 0])
            g.add(fade(lab, la))
        # binary: 0.111... = 1 (in halves), and the old twin 0.999...
        tb = w("binary", "point")
        bt = [tb, tb, w("binary", "one", 1), w("binary", "one", 2), w("binary", "one", 3), w("binary", "forever")]
        bx0, by = 17.6, 1.45
        for i, c in enumerate("0.111…"):
            if t < bt[i] - 0.05:
                continue
            a = ease((t - bt[i] + 0.05) / 0.25)
            flash = 1 + 0.25 * bump(t, w("binary", "endless") + 0.12 * i, 0.5)
            m = txt(c, 80, ACC if c in "1…" else INK).scale(flash).move_to([bx0 + 0.62 * (i + 0.5), by, 0])
            if c == ".":
                m.shift(DOWN * 0.24)
            g.add(fade(VGroup(halo(m, ACC, 0.1, 0.3) if c in "1…" else VGroup(), m), a))
        te = w("binary", "forever") + 0.4
        if t > te:
            a = ease((t - te) / 0.35)
            eq = VGroup(txt("=", 64, INK), txt("1", 72, ICE)).arrange(RIGHT, buff=0.25).move_to([bx0 + 0.62 * 6 + 0.85, by, 0])
            g.add(fade(eq, a))
            g.add(fade(txt("in halves", 38, ICE, MONO).move_to([bx0 + 1.85, by - 0.85, 0]), a))
        ts = w("binary", "same") - 0.1
        if t > ts:
            a = ease((t - ts) / 0.4)
            row = VGroup(*[txt(c, 80, ACC if c in "9…" else INK) for c in "0.999…"])
            for i, m in enumerate(row):
                m.move_to([bx0 + 0.62 * (i + 0.5), by - 2.1, 0])
                if i == 1:
                    m.shift(DOWN * 0.24)
            eq = VGroup(txt("=", 64, INK), txt("1", 72, ICE)).arrange(RIGHT, buff=0.25).move_to([bx0 + 0.62 * 6 + 0.85, by - 2.1, 0])
            lab = txt("in tens", 38, ICE, MONO).move_to([bx0 + 1.85, by - 2.95, 0])
            brace = VGroup(Line([bx0 + 5.4, by + 0.35, 0], [bx0 + 5.6, by + 0.35, 0]),
                           Line([bx0 + 5.6, by + 0.35, 0], [bx0 + 5.6, by - 2.45, 0]),
                           Line([bx0 + 5.4, by - 2.45, 0], [bx0 + 5.6, by - 2.45, 0])).set_stroke(ACC, 3)
            tw_ = txt("twins", 40, ACC, MONO).rotate(-PI / 2).move_to([bx0 + 5.95, by - 1.05, 0])
            ba = ease((t - w("binary", "twin")) / 0.4)
            g.add(fade(VGroup(row, eq, lab), a), fade(VGroup(halo(brace, ACC, 0.1, 0.4), brace, tw_), ba))
        return g

    # ================================ layer: place T (thirds ruler, three rulers) ================================
    def layer_ruler3(self):
        t = self.t()
        g = VGroup()
        if not self.near(CT[0], 15.0) or not (w("binary", "Halves") < t < w("close", "Watch")):
            return g
        X = lambda u: TX0 + TLEN * u
        t0 = w("thirds3", "Thirds") - 0.3
        a = vis(t, t0)
        # three rulers: tens (top), halves (middle), thirds (bottom)
        tm = w("thirds3", "Every") - 0.2
        specs = [(TY, 3, "thirds", a), (TY + 1.45, 2, "halves", vis(t, tm + 0.2)), (TY + 2.9, 10, "tens", vis(t, tm))]
        tn = w("thirds3", "names") - 0.4
        for y, n, name, ra in specs:
            if ra <= 0.01:
                continue
            for i in range(n):
                if i % 2 == 0:
                    g.add(fade(Rectangle(width=TLEN / n, height=0.8, stroke_width=0, fill_color=INK, fill_opacity=0.05)
                               .move_to([X((i + 0.5) / n), y + 0.4, 0]), ra))
                if n == 3 and t < tm + 0.4:
                    g.add(fade(txt(str(i), 26, DIM, MONO).move_to([X((i + 0.5) / n), y + 1.05, 0]), ra))
            body = Rectangle(width=TLEN, height=0.5, stroke_width=0, fill_color=SLAB, fill_opacity=0.96).move_to([X(0.5), y - 0.25, 0])
            g.add(fade(VGroup(shadow(body, (0.04, -0.08), 0.12, 0.45), body), ra))
            ln = Line([X(0), y, 0], [X(1), y, 0], stroke_color=INK, stroke_width=3.2, stroke_opacity=0.85)
            ends = VGroup(Line([X(0), y - 0.2, 0], [X(0), y + 0.2, 0]), Line([X(1), y - 0.2, 0], [X(1), y + 0.2, 0])).set_stroke(INK, 3)
            g.add(fade(VGroup(ln, ends), ra))
            g.add(fade(txt(name, 36, ICE, MONO).move_to([X(0) - 0.95, y + 0.3, 0]), ra * vis(t, tm + 1.3)))
            for i in range(1, n):
                lit_ = (n == 3 and i == 1)
                wall = Line([X(i / n), y - 0.12, 0], [X(i / n), y + 0.85, 0], stroke_color=ICE, stroke_width=2.4, stroke_opacity=0.6)
                g.add(fade(wall, ra))
                pa = ra * ease((t - tn - 0.05 * i - (0.4 if n == 10 else 0.2 if n == 2 else 0)) / 0.35)
                if pa > 0.01 and not (lit_ and t < w("thirds3", "names") + 2):
                    g.add(self.pennants(X(i / n), y + 0.85, pa, 0.75))
        # the post at 1/3, its names
        xp = X(1 / 3)
        ph = 2.3 * ease((t - (w("thirds3", "third", 1) - 0.3)) / 0.6) * (1 - 0.55 * ease((t - tm) / 0.8))
        g.add(self.post_mob(xp, ph + (TY - YL) * 0, ACC, vis(t, w("thirds3", "third", 1)), a).shift(UP * (TY - YL)))
        ty = TY + 2.05
        tags = [Tag(0, +1, ty, "0.1", ICE, w("thirds3", "point") - 0.1, tm, sub="3"),
                Tag(0, -1, ty, "0.0222…", ACC, w("thirds3", "forever") - 0.1, tm, sub="3")]
        for tg in tags:
            m = self.tag_mob(xp, tg, t)
            if m is not None:
                g.add(m)
        # the old name from test one, gone
        ga = vis(t, w("thirds3", "endless") - 0.2, w("thirds3", "gone") + 0.5, 0.3)
        if ga > 0.01:
            old = txt("0.333…", 34, ROSE).move_to([xp + 1.3, ty + 0.85, 0])
            k = ease((t - w("thirds3", "gone") + 0.1) / 0.35)
            st = Line(old.get_left() + LEFT * 0.05, old.get_left() + RIGHT * (old.width + 0.1) * k, stroke_color=ROSE, stroke_width=4)
            g.add(fade(VGroup(old, st), ga))
            g.add(fade(txt("(in tens)", 32, DIM, MONO).next_to(old, RIGHT, buff=0.15), ga))
        # route from below: 0.0222..._3 = nested last-thirds closing on the wall at 1/3
        rts = [w("thirds3", "zero"), w("thirds3", "two", 1), w("thirds3", "two", 2), w("thirds3", "two", 3)]
        rts += [w("thirds3", "forever") + 0.15 * i for i in range(4)]
        ra = vis(t, rts[0] - 0.2, tm, 0.3)
        for k, tk in enumerate(rts):
            if t < tk - 0.05 or ra <= 0.01:
                continue
            lo = 0.0 if k == 0 else 1 / 3 - 3.0 ** -(k + 1)
            hi = 1 / 3
            bk = ease((t - tk + 0.05) / 0.25)
            hh = 0.8 - 0.06 * k
            band = Rectangle(width=max(0.004, X(hi) - X(lo)), height=hh, stroke_width=0, fill_color=ACC, fill_opacity=0.16)
            band.move_to([(X(lo) + X(hi)) / 2, TY + hh / 2, 0])
            edge = Line([X(lo), TY + hh, 0], [X(hi), TY + hh, 0], stroke_color=ACC, stroke_width=2.5)
            g.add(fade(VGroup(band, edge), bk * ra))
            # the sub-walls inside the chosen slice
            if X(hi) - X(lo) > 0.12:
                sw = VGroup(*[Line([X(lo + (hi - lo) * j / 3), TY - 0.1, 0], [X(lo + (hi - lo) * j / 3), TY + 0.5, 0])
                              for j in (1, 2)]).set_stroke(ICE, 1.6, 0.5)
                g.add(fade(sw, bk * ra))
        # "slice a line": a light sweeping across the rulers
        sw0 = w("thirds3", "slice") - 0.6
        if sw0 < t < sw0 + 1.6:
            k = rate_functions.ease_in_out_sine(clamp((t - sw0) / 1.4))
            x = X(-0.05 + 1.1 * k)
            beam = Line([x, TY - 0.3, 0], [x, TY + 3.9, 0], stroke_color=ACC, stroke_width=4)
            g.add(fade(VGroup(halo(beam, ACC, 0.2, 0.5), beam), bump(t, sw0, 1.6)))
        return g
