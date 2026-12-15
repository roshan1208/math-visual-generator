"""sunlight_age: the 2D body (Manim). FIRST PASS for the stills sheet: crowd, hop (thread + line), tiles (+9 / -7 in
one square), ladder, and the corner Sun inset. The 3D sections (hook, bet, loop, sun/clock, escape, door, detector
switch-off) are three.js shots spliced in by core/shot3d.py; their 2D stretches here stay plain background.

Central device: the thread and the line. A warm INK thread is the path the light has flown; a taut ICE line is how
far it has actually got. Colours: AMBER = the answer only, ICE = distance gained, INK (warm glow) = path flown,
LIME = neutrinos, ROSE = wrong / lost. Everything is a pure function of the clock (redraw), so peek.py shows frames
exactly as rendered.
"""
from __future__ import annotations

import numpy as np

from base import *

LIGHT = "#FFF3D0"       # the light itself: a warm white dot
THREAD = "#F4E3C8"      # INK, warmed
K = 0.5523


def w(sec: str, word: str, k: int = 1) -> float:
    return cue(sec, word, k)


def discs(c: np.ndarray, r, color, opacity=1.0) -> VMobject:
    """Many filled circles as one VMobject (one path per circle)."""
    c = np.atleast_2d(c)
    r = np.broadcast_to(np.asarray(r, float), (len(c),))
    unit = []
    for q in range(4):
        a0, a1 = q * PI / 2, (q + 1) * PI / 2
        p0, p3 = np.array([np.cos(a0), np.sin(a0)]), np.array([np.cos(a1), np.sin(a1)])
        p1, p2 = p0 + K * np.array([-np.sin(a0), np.cos(a0)]), p3 - K * np.array([-np.sin(a1), np.cos(a1)])
        unit += [p0, p1, p2, p3]
    unit = np.array(unit)                                    # 16 x 2
    pts = (c[:, None, :2] + unit[None] * r[:, None, None]).reshape(-1, 2)
    m = VMobject(fill_color=color, fill_opacity=opacity, stroke_width=0)
    if len(pts):
        m.set_points(np.column_stack([pts, np.zeros(len(pts))]))
    return m


def poly(pts: np.ndarray, color, width, opacity=1.0) -> VMobject:
    pts = np.column_stack([pts[:, :2], np.zeros(len(pts))])
    return segments(pts[:-1], pts[1:], stroke_color=color, stroke_width=width, stroke_opacity=opacity)


def thread(pts: np.ndarray, o: float, width=2.2) -> VGroup:
    """The path flown: warm INK over a soft warm glow."""
    if len(pts) < 2 or o <= 0.01:
        return VGroup()
    return VGroup(poly(pts, "#FF9A4A", width * 4.5, 0.10 * o), poly(pts, "#FFB070", width * 2.2, 0.16 * o),
                  poly(pts, THREAD, width, 0.85 * o))


def light_dot(p, o=1.0, r=0.07) -> VGroup:
    p = np.array([p[0], p[1], 0])
    return VGroup(discs(p, r * 3.2, "#FFB070", 0.14 * o), discs(p, r * 1.8, "#FFD9A0", 0.3 * o), discs(p, r, LIGHT, o))


def label(s: str, p, size=34, color=INK, o=1.0, align="c") -> VMobject:
    m = glyphs(s, size, color, MATH_FONT).copy()
    m.set_fill(color, opacity=o)
    m.move_to([p[0], p[1], 0])
    if align == "l":
        m.align_to([p[0], 0, 0], LEFT)
    elif align == "r":
        m.align_to([p[0], 0, 0], RIGHT)
    return m


def rects(c: np.ndarray, size: float, color, opacity=1.0) -> VMobject:
    """Many filled squares as one VMobject."""
    c = np.atleast_2d(c)
    h = size / 2
    k = np.array([[-h, -h], [h, -h], [h, h], [-h, h], [-h, -h]])
    unit = np.array([p for a, b in zip(k[:-1], k[1:]) for p in (a, a + (b - a) / 3, a + 2 * (b - a) / 3, b)])
    m = VMobject(fill_color=color, fill_opacity=opacity, stroke_width=0)
    if len(c):
        pts = (c[:, None, :2] + unit[None]).reshape(-1, 2)
        m.set_points(np.column_stack([pts, np.zeros(len(pts))]))
    return m


def strike(m: VMobject, color=ROSE, o=1.0, k=1.0) -> VMobject:
    a, b = m.get_corner(DL) + np.array([-0.1, 0.05, 0]), m.get_corner(UR) + np.array([0.1, -0.05, 0])
    return Line(a, a + (b - a) * max(k, 1e-3)).set_stroke(color, 6, o)


def walk2d(n: int, seed: int, step=1.0) -> np.ndarray:
    a = np.random.default_rng(seed).uniform(0, TAU, n)
    return np.vstack([[0, 0], np.cumsum(np.column_stack([np.cos(a), np.sin(a)]) * step, axis=0)])


def glow_disc(c, R, inner, outer, bands=26, o=1.0) -> VGroup:
    """A felt-glow slice: concentric filled discs, outer -> inner colour (banding hidden by the grade's grain)."""
    g = VGroup()
    for i in range(bands):
        k = i / (bands - 1)
        g.add(discs(np.array([c]), R * (1 - 0.96 * k), interpolate_color(ManimColor(outer), ManimColor(inner), k ** 1.4), o))
    return g


class SunlightAge(BaseScene):
    def construct(self):
        self.init_stage()
        self.precompute()
        for fn in (self.answer, self.crowd, self.hop, self.coin, self.tiles, self.root, self.ladder, self.inset, self.real,
                   self.beam, self.honest, self.thumb, self.night):
            self.add(redraw(fn))
        # dips: out of the loop shot, into the coin, under the cuts into the sun and door shots
        for at in (PH["crowd"], PH["coin"], PH["sun"] - 0.1, PH["door"]):
            self.transition(at - 0.4)
        self.hit(w("answer", "ten") + 0.1, at=(0.4, 1.75), color=AMBER)
        self.hit(w("root", "root"), at=(2.7, -0.6), color=ICE)
        self.finish_stage()

    def precompute(self):
        T = self.T = {}
        T["lead"] = w("crowd", "lead"); T["dense"] = w("crowd", "packed"); T["picture"] = w("crowd", "Picture"); T["bump"] = w("crowd", "bump")
        T["slow"] = w("crowd", "slowing"); T["down"] = w("crowd", "down"); T["mid"] = w("crowd", "middle")
        T["fwd"] = w("crowd", "Forward"); T["left"] = w("crowd", "Left"); T["back"] = w("crowd", "Back")
        T["back2"] = w("crowd", "Back", 2)
        T["flies"] = w("hop", "flies"); T["packed"] = w("hop", "packed"); T["watch"] = w("hop", "Watch")
        T["tangled"] = w("hop", "tangled"); T["straight"] = w("hop", "straight")
        T["four"] = w("tiles", "four"); T["sixteen"] = w("tiles", "Sixteen"); T["five"] = w("tiles", "five")
        T["nine"] = w("tiles", "Nine"); T["three"] = w("tiles", "three"); T["seven"] = w("tiles", "Seven")
        T["average"] = w("tiles", "average"); T["ten"] = w("tiles", "ten", 2); T["any"] = w("tiles", "any"); T["exactly"] = w("tiles", "exactly"); T["again"] = w("tiles", "Again")
        T["l1"] = w("ladder", "hundred"); T["l2"] = w("ladder", "thousand"); T["l3"] = w("ladder", "million")
        T["random"] = w("ladder", "Random")
        T["a_least"] = w("answer", "least"); T["a_years"] = w("answer", "years"); T["a_hund"] = w("answer", "hundred")
        T["a_thou"] = w("answer", "thousand", 2); T["a_written"] = w("answer", "written")
        T["c_heads"] = w("coin", "Heads"); T["c_tails"] = w("coin", "Tails"); T["c_flip"] = w("coin", "Flip"); T["c_how"] = w("coin", "How")
        T["c_not"] = w("coin", "Not"); T["c_fifty"] = w("coin", "fifty"); T["c_usually"] = w("coin", "Usually"); T["c_ten"] = w("coin", "ten")
        T["c_fwd"] = w("coin", "forward", 2); T["c_back"] = w("coin", "back", 2); T["c_nowhere"] = w("coin", "nowhere")
        T["r_every"] = w("root", "every"); T["r_tiles"] = w("root", "tiles"); T["r_wide"] = w("root", "wide"); T["r_ten"] = w("root", "Ten")
        T["r_square"] = w("root", "square", 3)
        self.real_walks = (walk2d(40, 7, 0.3), walk2d(900, 11, 0.035))
        T["q_slower"] = w("real", "slower"); T["q_cm"] = w("real", "centimetre"); T["q_many"] = w("real", "many")
        T["q_ten"] = w("real", "ten"); T["q_seventy"] = w("real", "seventy"); T["q_foggy"] = w("real", "foggy"); T["q_pin"] = w("real", "pinning")
        T["e_straight"] = w("escape", "Straight"); T["e_eight"] = w("escape", "Eight"); T["e_your"] = w("escape", "Your")
        T["h_way"] = w("honest", "way"); T["h_swallowed"] = w("honest", "swallowed"); T["h_remade"] = w("honest", "re-made")
        T["h_xrays"] = w("honest", "X-rays"); T["h_sunlight"] = w("honest", "sunlight"); T["h_trip"] = w("honest", "trip")
        T["d_right"] = w("door", "Right"); T["d_tens"] = w("door", "tens"); T["d_thumb"] = w("door", "thumbnail"); T["d_night"] = w("door", "night")
        T["d_up"] = w("door", "up")
        rng = np.random.default_rng(3)
        # coin: a 100-flip walk that starts heads, tails and ends 10 out; 100 walkers' end points for the pile
        g = np.random.default_rng(7)
        while True:
            st = np.concatenate([[1, -1], g.choice([-1, 1], 98)])
            if st.sum() == 10:
                break
        self.coin_pos = np.concatenate([[0], np.cumsum(st)])
        ends = np.random.default_rng(8).choice([-1, 1], (100, 100)).sum(1)
        order = np.argsort(np.random.default_rng(9).uniform(size=100))
        seen: dict = {}
        self.pile = []
        for i in order:
            e = int(ends[i]); seen[e] = seen.get(e, 0) + 1
            self.pile.append((e, seen[e] - 1))
        # root: tiles fill ring by ring (the square grows from 4 wide to 10 wide)
        self.root_order = sorted(((i, j) for i in range(10) for j in range(10)), key=lambda q: (max(q), min(q), q[0]))
        # honest: a drifting 2D walk from the core (left) to the surface (right), illustration only
        hw = [np.array([-5.6, 0.3])]
        g = np.random.default_rng(12)
        while hw[-1][0] < 5.6:
            a = g.uniform(0, TAU)
            p = hw[-1] + 0.34 * np.array([np.cos(a), np.sin(a)]) + np.array([0.075, 0])
            p[1] = np.clip(p[1], -1.0, 1.6)
            hw.append(p)
        self.hon_walk = np.array(hw)
        # neutrino streaks for the thumbnail and the night Earth: (x offset, phase)
        self.nu = np.random.default_rng(14).uniform(0, 1, (60, 2))
        # stadium crowd: a jittered grid inside an oval, the walker's corner cleared
        xs, ys = np.meshgrid(np.arange(-6.8, 6.9, 0.3), np.arange(-2.6, 3.8, 0.3))
        P = np.column_stack([xs.ravel(), ys.ravel()]) + rng.normal(0, 0.05, (xs.size, 2))
        keep = ((P[:, 0] / 6.8) ** 2 + ((P[:, 1] - 0.5) / 3.4) ** 2 < 1)
        self.crowd_pts = P[keep]
        self.crowd_seed = rng.uniform(0, TAU, len(self.crowd_pts))
        # walker: 4 random bumps between "bump" and "Forward", then the spoken four
        dirs = [rng.uniform(0, TAU) for _ in range(4)] + [PI / 2, PI, -PI / 2, -PI / 2 + 0.25]
        ts = list(np.linspace(T["bump"] + 0.3, T["fwd"] - 0.6, 4)) + [T["fwd"], T["left"], T["back"], T["back2"]]
        p = [np.array([0.4, -0.3])]
        for a in dirs:
            p.append(p[-1] + 0.62 * np.array([np.cos(a), np.sin(a)]))
        self.walker = (np.array(ts), np.array(p))
        # hop: a 2D walk in the core slice; inset: a longer one that reaches the rim when the Sun returns
        self.hop_walk = walk2d(520, 11, 0.085)
        iw = walk2d(3000, 5, 1.0)
        r = np.hypot(iw[:, 0], iw[:, 1])
        n_out = int(np.argmax(r >= 45)) or len(iw) - 1
        self.inset_walk = iw[: n_out + 1] / 45

    # ---------------- crowd ----------------
    def crowd(self):
        t, T = self.t(), self.T
        o = gate(t, PH["crowd"] - 0.2, PH["crowd"] + 0.4, PH["hop"] - 0.6, PH["hop"] - 0.1)
        if o <= 0:
            return VGroup()
        g = VGroup()
        # "what's slowing the light down?": a dot shoots in and stalls; on "middle" it glides on and becomes the core block
        t0 = PH["crowd"] + 0.1
        def flight(tt):
            k = 1 - np.exp(-1.4 * max(tt - t0, 0))
            return np.array([-6.0 + 5.5 * k, 0.5 + 0.08 * np.sin((tt - t0) * 21) * k * k])
        q = gate(t, t0 - 0.1, t0 + 0.2, T["mid"] + 0.3, T["mid"] + 0.7)
        if q > 0:
            stall = flight(min(t, T["mid"]))
            me = stall + (np.array([3.0, 0.5]) - stall) * ease((t - T["mid"]) / 0.7)
            trail = np.array([flight(x) for x in np.linspace(t0, min(t, T["mid"]), 48)])
            g.add(thread(trail, q * (1 - ease((t - T["mid"]) / 0.4))))
            g.add(light_dot(me, q, 0.1))
            qm = gate(t, T["down"] - 0.15, T["down"] + 0.15, T["mid"] - 0.1, T["mid"] + 0.2)
            if qm > 0:
                g.add(label("?", stall + np.array([0.0, 0.75]), 72, INK, qm))
        # density: lead brick vs the same-size piece of the Sun's core
        dc = gate(t, T["mid"] + 0.4, T["mid"] + 0.9, T["picture"] - 0.5, T["picture"])
        db = gate(t, T["lead"] - 0.8, T["lead"] - 0.3, T["picture"] - 0.5, T["picture"])
        d = dc
        if dc > 0:
            core = RoundedRectangle(width=2.6, height=1.5, corner_radius=0.08).set_fill("#FFD28A", dc).set_stroke(LIGHT, 2, dc)
            core.scale(0.2 + 0.8 * ease((t - T["mid"] - 0.4) / 0.5)).move_to([3.0, 0.5, 0])
            g.add(core, glow(core, "#FFB070", 0.35, 0.35 * dc), label("Sun's core", (3.0, -0.65), 36, DIM, dc))
        if db > 0:
            brick = RoundedRectangle(width=2.6, height=1.5, corner_radius=0.08).set_fill("#7E8A90", db).set_stroke("#B8C2C6", 2, db)
            brick.move_to([-3.0, 0.5, 0])
            g.add(brick, label("lead", (-3.0, -0.65), 36, DIM, db))
            k = ease((t - T["lead"] + 0.2) / 1.2)
            g.add(label(f"× {1 + 12 * k:.0f} denser", (3.0, 2.0), 54, INK, d * ease((t - T["lead"] + 0.2) / 0.3)))
        c = gate(t, T["picture"] - 0.4, T["picture"] + 0.4, PH["hop"] - 0.6, PH["hop"] - 0.1)
        if c > 0:
            ts, P = self.walker
            i = int(np.searchsorted(ts, t))         # steps started so far
            pts = [P[0]]
            for j in range(min(i, len(ts))):
                pts.append(P[j] + (P[j + 1] - P[j]) * ease((t - ts[j]) / 0.35))
            me = pts[-1]
            # the crowd sways a little; the people the walker just bumped get pushed
            sway = 0.025 * np.column_stack([np.sin(t * 1.3 + self.crowd_seed), np.cos(t * 1.1 + self.crowd_seed)])
            C = self.crowd_pts + sway
            dv = C - me
            dist = np.hypot(dv[:, 0], dv[:, 1])[:, None]
            C = C + dv / np.maximum(dist, 1e-3) * np.clip(0.45 - dist, 0, None) * 0.7
            g.add(discs(C, 0.085, "#B9C9BE", 0.45 * c))
            g.add(thread(np.array(pts), c))
            g.add(light_dot(me, c, 0.1))
            nxt = list(ts[5:]) + [ts[-1] + 2.5]
            for j, (wd, ti) in enumerate(zip(["Forward", "Left", "Back", "Back again"], ts[4:])):
                lo = gate(t, ti - 0.05, ti + 0.2, nxt[j] - 0.15, nxt[j] + 0.1) * c
                if lo > 0:
                    a, b = P[4 + j], P[5 + j]
                    v = (b - a) / max(np.hypot(*(b - a)), 1e-6)
                    g.add(label(wd, b + v * 0.55 + np.array([0.0, 0.1]), 40, INK, lo))
            # a bump: a small ring where the step ended
            for ti, pnt in zip(ts, P[1:]):
                bo = bump(t, ti + 0.3, 0.45) * c
                if bo > 0:
                    g.add(Circle(radius=0.2 + 0.25 * (t - ti - 0.3)).move_to([*pnt, 0]).set_stroke("#FFB070", 3, 0.8 * bo))
        return g

    # ---------------- hop: the core slice, the thread and the line ----------------
    def hop(self):
        t, T = self.t(), self.T
        o = gate(t, PH["hop"] - 0.3, PH["hop"] + 0.3, PH["coin"] - 0.6, PH["coin"] - 0.1)
        if o <= 0:
            return VGroup()
        c = np.array([-1.3, 0.35])
        g = VGroup(glow_disc(c, 3.25, "#B4521E", "#2A1208", o=o))
        rng = np.random.default_rng(4)
        gas = c + rng.uniform(-3.1, 3.1, (420, 2))
        gas = gas[np.hypot(*(gas - c).T) < 3.1]
        packed = ease((t - T["packed"]) / 1.0)
        gas = c + (gas - c) * (1 - 0.15 * packed)
        g.add(discs(gas + 0.02 * np.sin(t * 3 + gas[:, ::-1] * 9), 0.035, "#FFD3A0", 0.35 * o))
        # hops: one at a time to "Watch", then the tangle fills in by "tangled"
        if t < T["watch"]:
            n = max(0.0, (t - T["flies"] + 0.2) / 0.75)
        else:
            n = min(len(self.hop_walk) - 1, (T["watch"] - T["flies"] + 0.2) / 0.75 + (len(self.hop_walk) - 10) * ease((t - T["watch"]) / (T["tangled"] - T["watch"] + 0.6)))
        n = min(n, len(self.hop_walk) - 1)
        j = int(n)
        P = c + self.hop_walk[: j + 1]
        tip = c + self.hop_walk[j] + (self.hop_walk[min(j + 1, len(self.hop_walk) - 1)] - self.hop_walk[j]) * ease(n - j)
        pts = np.vstack([P, tip])
        g.add(thread(pts, o))
        lo = ease((t - T["straight"] + 0.1) / 0.6) * o
        if lo > 0:
            g.add(Line([*c, 0], [*tip, 0]).set_stroke(ICE, 7, 0.95 * lo))
            g.add(discs(np.array([c]), 0.07, ICE, lo))
        g.add(light_dot(tip, o, 0.085))
        to = ease((t - T["tangled"] + 0.1) / 0.4) * o
        if to > 0:
            g.add(label("path flown", (3.6, 1.6), 44, THREAD, to, "l"))
            far = P[np.argmax(P[:, 0] + 0.3 * P[:, 1])]
            g.add(Line([3.5, 1.6, 0], [far[0] + 0.08, far[1], 0]).set_stroke(THREAD, 2.5, 0.6 * to))
        if lo > 0:
            g.add(label("distance got", (3.6, 0.2), 44, ICE, lo, "l"))
            mid = (c + tip) / 2
            g.add(Line([3.5, 0.2, 0], [*mid, 0]).set_stroke(ICE, 2.5, 0.6 * lo))
        g.add(label("NOT TO SCALE: real hops are far too small to see", (-6.75, 3.65), 20, DIM, 0.8 * o, "l"))
        return g

    # ---------------- tiles: +9 / -7 in one square ----------------
    def tiles(self):
        t, T = self.t(), self.T
        o = gate(t, PH["tiles"] - 0.3, PH["tiles"] + 0.3, PH["root"] - 0.6, PH["root"] - 0.1)
        if o <= 0:
            return VGroup()
        s, x0, yb = 0.6, -4.6, -1.25
        g = VGroup()
        big = ease((t - T["ten"] + 0.3) / 0.6)          # "From ten steps out": the 10-wide square replaces the 5-wide one
        g.add(self.tiles_ten(t, T, big * o, x0, yb))
        o_all = o
        o = o * (1 - big)
        # the row of paving stones; the walker stands at distance d
        for k in range(-4, 9):
            g.add(Rectangle(width=s - 0.06, height=0.26).move_to([x0 + (k - 0.5) * s, yb - 0.32, 0])
                  .set_fill("#2E5A47", 0.8 * o).set_stroke("#3E7A60", 1.5, o))
        g.add(label("start", (x0, yb - 0.75), 26, DIM, o))
        d = 4.0
        d = d + ease((t - T["five"]) / 0.5) * (1 if t < T["three"] - 0.3 else 0)
        if t >= T["three"] - 0.3:
            d = 5 - 2 * ease((t - T["three"]) / 0.6) if t < T["seven"] + 1.2 else 4.0
        if t >= T["seven"] + 1.2:
            d = 4.0
        g.add(light_dot((x0 + d * s, yb - 0.32), o, 0.1))
        g.add(Line([x0, yb - 0.08, 0], [x0 + d * s, yb - 0.08, 0]).set_stroke(ICE, 6, o))
        # tiles: 3x3 core solid, the 7 between 3 and 4 (lost when stepping back), the 9 between 4 and 5 (gained)
        sq_o = ease((t - w("tiles", "Draw")) / 0.8) * o
        plus = ease((t - T["nine"] + 0.4) / 0.4)
        minus = ease((t - T["seven"] + 0.4) / 0.4)
        stepped_back = (T["three"] - 0.1 < t < T["seven"] + 1.2)
        for i in range(5):
            for j in range(5):
                m = max(i, j) + 1           # which ring: 1..5
                if m > 5:
                    continue
                cx, cy = x0 + (i + 0.5) * s, yb + (j + 0.5) * s
                sq = Square(side_length=s - 0.05).move_to([cx, cy, 0])
                if m <= 3:
                    sq.set_fill(ICE, 0.42 * sq_o).set_stroke(ICE, 1.5, 0.6 * sq_o)
                elif m == 4:
                    if minus > 0:
                        fade = 0.15 if stepped_back else 0.42
                        sq.set_fill(interpolate_color(ManimColor(ICE), ManimColor(ROSE), minus), fade * sq_o).set_stroke(ROSE, 3, minus * sq_o)
                    else:
                        sq.set_fill(ICE, 0.42 * sq_o).set_stroke(ICE, 1.5, 0.6 * sq_o)
                else:
                    if plus <= 0:
                        continue
                    sq.set_fill(ICE, 0.85 * plus * o).set_stroke(LIGHT, 2, plus * o)
                g.add(sq)
        top = yb + 5 * s
        g.add(label("16 tiles", (x0 + 2 * s, yb + 4 * s + 0.3), 34, INK, ease((t - T["sixteen"]) / 0.4) * o * (1 - plus)))
        g.add(label("+9", (x0 + 5.6 * s, yb + 2.5 * s), 60, ICE, plus * o, "l"))
        g.add(label("−7", (x0 - 0.55, yb + 3.5 * s), 60, ROSE, minus * o, "r"))
        # the sum, one line at a time
        R0 = 0.2
        rows = [("step out to 5:", "+9 tiles", ICE, T["nine"]), ("step back to 3:", "−7 tiles", ROSE, T["seven"]),
                ("on average:", "+1 tile", INK, T["average"]), ("from 10:", "+21 / −19: avg +1", INK, T["ten"] + 1.5)]
        for k, (a, b, col, ti) in enumerate(rows):
            ro = ease((t - ti + 0.1) / 0.4) * (o_all if k == 3 else o)
            if ro > 0:
                y = top - 1.0 - k * 0.8
                g.add(label(a, (R0, y), 34, DIM, ro, "l"), label(b, (R0 + 3.35, y), 44 if k < 3 else 34, col, ro, "l"))
        return g

    def tiles_ten(self, t, T, o, x0, yb) -> VGroup:
        """10 steps out: ring 11 (21 tiles) gained by a step out, ring 10 (19 tiles) lost by a step back."""
        g = VGroup()
        if o <= 0:
            return g
        s = 0.33
        plus = ease((t - w("tiles", "twenty-one") + 0.3) / 0.4)
        minus = ease((t - w("tiles", "nineteen") + 0.3) / 0.4)
        for i in range(11):
            for j in range(11):
                m = max(i, j) + 1
                sq = Square(side_length=s - 0.04).move_to([x0 + (i + 0.5) * s, yb + (j + 0.5) * s, 0])
                if m <= 9:
                    sq.set_fill(ICE, 0.42 * o).set_stroke(ICE, 1, 0.5 * o)
                elif m == 10:
                    sq.set_fill(interpolate_color(ManimColor(ICE), ManimColor(ROSE), minus), 0.42 * o).set_stroke(ROSE if minus > 0 else ICE, 2, (0.5 + 0.5 * minus) * o)
                else:
                    if plus <= 0:
                        continue
                    sq.set_fill(ICE, 0.85 * plus * o).set_stroke(LIGHT, 1.5, plus * o)
                g.add(sq)
        g.add(label("10 steps out", (x0 + 5 * s, yb - 0.45), 30, DIM, o))
        g.add(label("+21", (x0 + 11.6 * s, yb + 5.5 * s), 56, ICE, plus * o, "l"))
        g.add(label("−19", (x0 - 0.3, yb + 9.5 * s), 56, ROSE, minus * o, "r"))
        # "From any distance, it's always exactly one": the +1 pops on each of those beats
        po = ease((t - T["again"] + 0.1) / 0.3)
        if po > 0:
            pulse = max(bump(t, T["again"], 0.6), bump(t, T["any"], 0.6), bump(t, T["exactly"], 0.6))
            g.add(label("+1", (x0 + 5.5 * s, yb + 11 * s + 0.5), int(60 + 22 * pulse), INK, po * o))
        return g

    # ---------------- ladder ----------------
    def ladder(self):
        t, T = self.t(), self.T
        o = gate(t, PH["ladder"] - 0.3, PH["ladder"] + 0.3, PH["sun"] - 0.6, PH["sun"] - 0.1)
        if o <= 0:
            return VGroup()
        g = VGroup()
        xs, xd = -3.2, 1.6
        g.add(label("STEPS", (xs, 2.45), 30, DIM, o), label("DISTANCE", (xd, 2.45), 30, DIM, o))
        rows = [("100", "10", T["l1"]), ("10,000", "100", T["l2"]), ("1,000,000", "1,000", T["l3"])]
        for k, (a, b, ti) in enumerate(rows):
            y = 1.35 - k * 1.45
            ro = ease((t - ti + 0.2) / 0.4) * o
            if ro <= 0:
                continue
            g.add(label(a, (xs, y), 64, INK, ro), label(b, (xd, y), 64, ICE, ro * ease((t - ti - 0.5) / 0.4)))
            if k:
                g.add(label("× 100", (xs + 2.0, y + 0.72), 28, DIM, ro, "l"), label("× 10", (xd + 1.4, y + 0.72), 28, ICE, 0.75 * ro, "l"))
        ro = ease((t - T["random"] + 0.1) / 0.5) * o
        if ro > 0:
            g.add(label("distance = √steps", (-0.8, -2.5), 46, ICE, ro))
        return g

    # ---------------- corner Sun inset: the thread keeps growing while we learn the rule ----------------
    def inset(self):
        t = self.t()
        o = gate(t, PH["coin"] + 1.0, PH["coin"] + 1.8, PH["sun"] - 0.8, PH["sun"] - 0.2)
        if o <= 0:
            return VGroup()
        c, R = np.array([5.55, 2.55]), 0.95
        g = VGroup(glow_disc(c, R, "#B4521E", "#2A1208", 14, o))
        g.add(Circle(radius=R).move_to([*c, 0]).set_stroke("#FFB070", 2, 0.6 * o))
        k = np.clip((t - PH["coin"]) / (PH["sun"] - PH["coin"]), 0, 1)
        n = max(2, int(len(self.inset_walk) * k))
        P = c + self.inset_walk[:n] * R
        g.add(poly(P, THREAD, 1.2, 0.7 * o), Line([*c, 0], [*P[-1], 0]).set_stroke(ICE, 3.5, o), light_dot(P[-1], o, 0.04))
        g.add(label("meanwhile, in the Sun", (c[0], c[1] - R - 0.25), 20, DIM, 0.85 * o))
        return g

    # ---------------- answer: 2 s -> 10,000 years, the range, older than writing ----------------
    def answer(self):
        t, T = self.t(), self.T
        o = gate(t, PH["answer"] - 0.2, PH["answer"] + 0.4, PH["loop"] - 0.4, PH["loop"] + 0.1)
        if o <= 0:
            return VGroup()
        g = VGroup()
        two = label("2 seconds?", (0, 3.0), 44, INK, o)
        g.add(two, strike(two, ROSE, o, ease((t - T["a_least"] + 0.3) / 0.4)))
        k = ease((t - T["a_least"] + 0.6) / (w("answer", "ten") + 0.1 - T["a_least"] + 0.6))
        if k > 0:
            yrs = 10 ** (4 * k)
            num = label(f"{yrs:,.0f} YEARS", (0.4, 1.75), 104, AMBER, o * ease(k * 4))
            g.add(num, label("at least", (0, 0), 34, DIM, o).next_to(num, LEFT, buff=0.3, aligned_edge=DOWN).shift(0.12 * UP))
        # the published range on a linear axis of "set off ... years ago"
        ax = gate(t, T["a_hund"] - 0.6, T["a_hund"] - 0.1, 99, 99) * o
        if ax > 0:
            X = lambda y: -5.5 + 11 * y / 180000
            g.add(Line([X(0), -1.0, 0], [X(180000), -1.0, 0]).set_stroke(AXIS, 3, ax))
            g.add(label("light set off ... years ago", (X(180000), -1.55), 26, DIM, ax, "r"), label("now", (X(0), -1.45), 26, DIM, ax))
            b = ease((t - T["a_hund"]) / (T["a_thou"] - T["a_hund"] + 0.4))
            g.add(Line([X(10000), -1.0, 0], [X(10000 + 160000 * b), -1.0, 0]).set_stroke(AMBER, 14, 0.9 * ax))
            g.add(label("10,000", (X(10000), -0.55), 30, AMBER, ax))
            g.add(label("170,000", (X(170000), -0.55), 30, AMBER, ax * ease((b - 0.85) / 0.15)))
            g.add(label("careful estimates", (0, -0.05), 30, DIM, ax * ease((b - 0.3) / 0.3)))
            # the first writing: a clay tablet, marks pressed in one by one
            wo = ease((t - T["a_written"] + 0.4) / 0.5) * ax
            if wo > 0:
                x = X(5200)
                tab = RoundedRectangle(width=0.62, height=0.82, corner_radius=0.12).move_to([x, -2.25, 0])
                g.add(tab.set_fill("#8A6E52", 0.9 * wo).set_stroke("#C9A880", 2, wo))
                n = int(9 * ease((t - T["a_written"]) / 0.9))
                for i in range(n):
                    cx, cy = x - 0.18 + 0.18 * (i % 3), -2.0 - 0.22 * (i // 3)
                    g.add(Polygon([cx - 0.06, cy + 0.05, 0], [cx + 0.06, cy + 0.05, 0], [cx, cy - 0.06, 0]).set_fill("#4A3624", wo).set_stroke(width=0))
                g.add(Line([x, -1.15, 0], [x, -1.8, 0]).set_stroke(INK, 2, 0.6 * wo))
                g.add(label("first writing, ~5,200 years ago", (x + 0.5, -2.3), 30, INK, wo, "l"))
        return g

    # ---------------- coin: heads forward, tails back; 100 flips land around 10 ----------------
    def coin(self):
        t, T = self.t(), self.T
        o = gate(t, PH["coin"] - 0.2, PH["coin"] + 0.4, PH["tiles"] - 0.6, PH["tiles"] - 0.1)
        if o <= 0:
            return VGroup()
        g = VGroup()
        yr = 1.0
        # step times: heads, tails, then 98 quick flips from "Flip" to just after "How"
        ts = np.concatenate([[T["c_heads"], T["c_tails"]], np.linspace(T["c_flip"] + 0.2, T["c_how"] + 0.9, 98)])
        i = int(np.searchsorted(ts, t, side="right"))
        x = self.coin_pos[i] if i == 0 else self.coin_pos[i - 1] + (self.coin_pos[i] - self.coin_pos[i - 1]) * ease((t - ts[i - 1]) / (0.3 if i <= 2 else 0.03))
        sc = 0.75 + (0.22 - 0.75) * ease((t - T["c_flip"]) / 1.0)
        # the row of paving stones (one thick dashed stroke)
        ks = np.arange(-30, 31)
        ks = ks[np.abs(ks * sc) < 6.6]
        a = np.column_stack([ks * sc - sc * 0.42, np.full(len(ks), yr), np.zeros(len(ks))])
        b = a + np.array([sc * 0.84, 0, 0])
        g.add(segments(a, b, stroke_color="#2E5A47", stroke_width=14, stroke_opacity=o))
        g.add(label("start", (0, yr + 0.45), 24, DIM, o * (1 - ease((t - T["c_usually"]) / 0.3))))
        # the coin (silver), flipping
        cy = 2.6
        flip = t < T["c_flip"] and (bump(t, T["c_heads"] - 0.25, 0.5) > 0 or bump(t, T["c_tails"] - 0.25, 0.5) > 0)
        spin = abs(np.cos(t * 14)) if T["c_flip"] < t < T["c_how"] + 0.9 or flip else 1.0
        face = "H" if t < T["c_tails"] - 0.05 else "T"
        if T["c_flip"] < t:
            face = "H" if self.coin_pos[min(i, 100)] - self.coin_pos[max(i - 1, 0)] >= 0 else "T"
        co = o * (1 - ease((t - T["c_usually"]) / 0.4))
        cn = VGroup(Circle(radius=0.48).set_fill("#B9C3C9", co).set_stroke("#E6ECEF", 3, co), label(face, (0, 0), 40, "#3B4A52", co))
        cn.move_to([-5.3, cy, 0]).stretch(max(spin, 0.05), 1)
        g.add(cn)
        for word, ti, dx in (("heads: forward", T["c_heads"], 1), ("tails: back", T["c_tails"], -1)):
            lo = gate(t, ti - 0.1, ti + 0.2, T["c_flip"] - 0.3, T["c_flip"])
            if lo > 0:
                g.add(label(word, (-4.55, cy + (0.25 if dx > 0 else -0.35)), 32, INK, lo * o, "l"))
        # the trace: position across, flips downwards (path flown); ICE line on the row = distance got
        dim = 1 - 0.6 * ease((t - T["c_usually"] + 0.3) / 0.6)
        if t > T["c_flip"]:
            n = min(i, 100)
            P = np.column_stack([self.coin_pos[: n + 1] * sc, yr - 0.25 - 0.036 * np.arange(n + 1)])
            g.add(thread(np.vstack([P, [x * sc, P[-1, 1]]]), o * dim * ease((t - T["c_flip"]) / 0.5), 2.0))
            g.add(label(f"flips: {n}", (-6.6, -2.3), 32, DIM, o, "l"))
        g.add(Line([0, yr, 0], [x * sc + 1e-3, yr, 0]).set_stroke(ICE, 7, o))
        g.add(light_dot((x * sc, yr), o, 0.09))
        qo = gate(t, T["c_how"] - 0.1, T["c_how"] + 0.3, T["c_not"] - 0.2, T["c_not"] + 0.2) * o
        if qo > 0:
            g.add(label("how far?", (x * sc / 2, yr + 0.45), 34, ICE, qo))
        # not 100, not 50
        for k, (txt, ti) in enumerate((("100 steps away?", T["c_not"]), ("50?", T["c_fifty"]))):
            lo = gate(t, ti - 0.1, ti + 0.3, T["c_usually"] - 0.4, T["c_usually"]) * o
            if lo > 0:
                m = label(txt, (4.0, -0.4 - 0.8 * k), 40, INK, lo)
                g.add(m, strike(m, ROSE, lo, ease((t - ti - 0.35) / 0.3)))
        # 100 walkers' end points drop into a pile around 0; spread ~10
        po = ease((t - T["c_usually"] + 0.2) / 0.4) * o
        if po > 0:
            pts = []
            for k, (e, h) in enumerate(self.pile):
                d = ease((t - T["c_usually"] - 0.012 * k) / 0.35)
                if d > 0:
                    pts.append([e * sc, yr + 0.22 + 0.17 * h + 2.5 * (1 - d)])
            if pts:
                g.add(discs(np.array(pts), 0.075, LIGHT, 0.9 * po))
            g.add(label("100 people, 100 flips each", (-6.6, 3.2), 30, DIM, po, "l"))
            to = ease((t - T["c_ten"] + 0.1) / 0.4) * o
            if to > 0:
                for sgn in (-1, 1):
                    g.add(Line([sgn * 10 * sc, yr - 0.15, 0], [sgn * 10 * sc, yr + 1.5, 0]).set_stroke(ICE, 4, to))
                g.add(label("≈ 10 either way", (2.6, yr - 0.6), 40, ICE, to, "l"))
        # one forward, one back
        for txt, ti, col, xx in (("+1", T["c_fwd"], ICE, 3.2), ("−1", T["c_back"], ROSE, 4.1), ("= 0", T["c_nowhere"], INK, 5.1)):
            lo = ease((t - ti + 0.1) / 0.3) * o
            if lo > 0:
                g.add(label(txt, (xx, -1.2), 56, col, lo))
        return g

    # ---------------- root: one tile per flip -> 100 tiles -> 10 wide = 10 steps ----------------
    def root(self):
        t, T = self.t(), self.T
        o = gate(t, PH["root"] - 0.3, PH["root"] + 0.3, PH["ladder"] - 0.6, PH["ladder"] - 0.1)
        if o <= 0:
            return VGroup()
        s, x0, yb = 0.42, -5.6, -1.6
        g = VGroup()
        k = ease((t - T["r_every"]) / (T["r_tiles"] - T["r_every"]))
        n = int(round(16 + 84 * k))
        C = np.array([[x0 + (i + 0.5) * s, yb + (j + 0.5) * s] for i, j in self.root_order[:n]])
        g.add(rects(C[:-4] if n > 20 else C, s - 0.05, ICE, 0.42 * o))
        if n > 20:
            g.add(rects(C[-4:], s - 0.05, LIGHT, 0.85 * o))
        g.add(label(f"flips: {int(round(100 * k))}", (0.2, 1.9), 44, INK, o, "l"))
        g.add(label(f"tiles: about {n}", (0.2, 1.05), 44, ICE, o, "l"))
        wo = ease((t - T["r_wide"] + 0.2) / 0.4) * o
        if wo > 0:
            g.add(Line([x0, yb + 10 * s + 0.2, 0], [x0 + 10 * s, yb + 10 * s + 0.2, 0]).set_stroke(ICE, 4, wo))
            g.add(label("10 wide", (x0 + 5 * s, yb + 10 * s + 0.55), 36, ICE, wo))
        so = ease((t - T["r_ten"] + 0.2) / 0.4) * o
        if so > 0:
            a = np.column_stack([x0 + (np.arange(-1, 12) + 0.06) * s, np.full(13, yb - 0.32), np.zeros(13)])
            g.add(segments(a, a + np.array([s * 0.88, 0, 0]), stroke_color="#2E5A47", stroke_width=12, stroke_opacity=so))
            g.add(Line([x0, yb - 0.08, 0], [x0 + 10 * s * ease((t - T["r_ten"]) / 0.6) + 1e-3, yb - 0.08, 0]).set_stroke(ICE, 6, so))
            g.add(light_dot((x0 + 10 * s * ease((t - T["r_ten"]) / 0.6), yb - 0.32), so, 0.09))
            g.add(label("10 steps from the start", (0.2, -2.1), 36, ICE, so, "l"))
        ro = ease((t - T["r_square"] + 0.1) / 0.4) * o
        if ro > 0:
            g.add(label("distance = √steps", (2.7, -0.45), 64, ICE, ro), label("√100 = 10", (2.7, -1.25), 40, INK, 0.85 * ro))
        return g

    # ---------------- real: slower still, a range, and the fog ----------------
    def real(self):
        t, T = self.t(), self.T
        o = gate(t, PH["real"] - 0.1, PH["real"] + 0.5, PH["escape"] - 0.4, PH["escape"] + 0.1)
        if o <= 0:
            return VGroup()
        g = VGroup()
        X = lambda y: -5.5 + 11 * y / 180000
        ya = 0.6
        g.add(Line([X(0), ya, 0], [X(180000), ya, 0]).set_stroke(AXIS, 3, o))
        g.add(label("years to get out", (X(180000), ya - 0.5), 26, DIM, o, "r"))
        # our generous sum, pushed right by shorter hops
        sh = ease((t - T["q_many"]) / 1.2)
        xs = X(5000 + 4000 * sh)
        g.add(Line([xs, ya - 0.2, 0], [xs, ya + 0.45, 0]).set_stroke(INK, 4, o * (1 - ease((t - T["q_ten"] + 0.3) / 0.4))))
        so = o * (1 - ease((t - T["q_many"]) / 0.5))
        g.add(label("our rough sum:", (X(5000), ya + 1.55), 30, DIM, so, "l"), label("5,000 years", (X(5000), ya + 0.85), 56, INK, so, "l"))
        # the same walk with real, tinier hops: many more steps for less ground (drawn as it goes)
        wo = gate(t, PH["real"] + 0.2, PH["real"] + 0.8, T["q_ten"] - 0.6, T["q_ten"] - 0.1) * o
        if wo > 0:
            cw = self.real_walks[0] + np.array([-3.6, -1.2])
            g.add(thread(cw, wo), light_dot(cw[-1], wo, 0.08), label("our hops (1 cm)", (-3.6, -2.4), 30, DIM, wo))
            fw = self.real_walks[1]
            k = int(2 + (len(fw) - 2) * ease((t - T["q_cm"] + 0.3) / (T["q_ten"] - T["q_cm"])))
            fo2 = wo * ease((t - T["q_cm"] + 0.5) / 0.4)
            if fo2 > 0:
                pw = fw[:k] + np.array([2.6, -1.2])
                g.add(thread(pw, fo2, 1.2), light_dot(pw[-1], fo2, 0.08), label("real hops: tinier, far more of them", (2.6, -2.4), 30, THREAD, fo2))
        mo = ease((t - T["q_many"]) / 0.4) * (1 - ease((t - T["q_ten"] + 0.3) / 0.4)) * o
        if mo > 0:
            g.add(label("shorter hops: more of them, slower", (X(5000), ya + 0.75), 30, INK, mo, "l"))
        # generous hop vs real hop
        ho = gate(t, T["q_cm"] - 0.8, T["q_cm"] - 0.2, T["q_ten"] - 0.6, T["q_ten"]) * o
        if ho > 0:
            g.add(Line([-0.5, 2.7, 0], [1.5, 2.7, 0]).set_stroke(INK, 8, ho), label("our hop: 1 cm", (1.8, 2.7), 32, INK, ho, "l"))
            g.add(Line([-0.5, 2.05, 0], [-0.38, 2.05, 0]).set_stroke(THREAD, 8, ho * ease((t - T["q_cm"] + 0.2) / 0.4)),
                  label("real, near the centre: under 1 mm", (-0.1, 2.05), 32, THREAD, ho * ease((t - T["q_cm"] + 0.2) / 0.4), "l"))
        # the models' range
        b = ease((t - T["q_ten"]) / (T["q_seventy"] - T["q_ten"] + 0.8))
        if b > 0:
            g.add(Line([X(10000), ya, 0], [X(10000 + 160000 * b), ya, 0]).set_stroke(AMBER, 16, 0.9 * o))
            g.add(label("10,000", (X(10000), ya + 0.5), 32, AMBER, o), label("170,000", (X(170000), ya + 0.5), 32, AMBER, o * ease((b - 0.85) / 0.15)))
            g.add(label("computer models of the Sun", (X(90000), ya + 1.25), 30, DIM, o * ease((b - 0.2) / 0.3)))
        # the fog: depth bands from the centre to the surface, each its own (uncertain) thickness
        fo = ease((t - T["q_foggy"] + 0.4) / 0.6) * o
        if fo > 0:
            edges = np.array([0, 0.1, 0.2, 0.3, 0.42, 0.55, 0.7, 0.82, 0.93, 1.0])
            dens = np.array([0.95, 0.88, 0.8, 0.7, 0.6, 0.48, 0.3, 0.2, 0.12])
            wob = 0.12 * ease((t - T["q_pin"]) / 0.5) * np.sin(t * 2.3 + np.arange(9) * 1.7)
            for k in range(9):
                xa, xb = -5.5 + 11 * edges[k], -5.5 + 11 * edges[k + 1]
                g.add(Rectangle(width=xb - xa - 0.04, height=1.0).move_to([(xa + xb) / 2, -1.75, 0])
                      .set_fill(interpolate_color(ManimColor("#FFB070"), ManimColor("#8A3A14"), k / 8), (dens[k] + wob[k]) * 0.75 * fo).set_stroke(width=0))
            g.add(label("centre", (-5.5, -2.55), 26, DIM, fo, "l"), label("surface", (5.5, -2.55), 26, DIM, fo, "r"))
            g.add(label("how foggy, at every depth?", (0, -0.85), 34, INK, fo))
        return g

    # ---------------- escape tail: straight line, eight minutes, you ----------------
    def beam(self):
        t, T = self.t(), self.T
        o = gate(t, T["e_straight"] - 0.5, T["e_straight"], PH["honest"] - 0.5, PH["honest"] - 0.05)
        if o <= 0:
            return VGroup()
        g = VGroup(glow_disc(np.array([-10.2, 0.3]), 5.0, "#FFE7B8", "#E0701E", o=o))
        e = np.array([5.0, 0.4])
        k = ease((t - T["e_straight"]) / 0.9)
        a = np.array([-5.25, 0.32])
        g.add(Line([*a, 0], [*(a + (e - a) * k), 0]).set_stroke("#FFB070", 16, 0.18 * o), Line([*a, 0], [*(a + (e - a) * k), 0]).set_stroke("#FFE2A8", 5, o))
        warm = ease((t - T["e_your"] + 0.2) / 0.5)
        g.add(discs(e, 0.34, "#2F6FA8", o), discs(e + np.array([0.08, 0.06]), 0.14, "#5DA86B", 0.8 * o))
        if warm > 0:
            g.add(glow(Circle(radius=0.34).move_to([*e, 0]), "#FFE2A8", 0.6, 0.6 * warm * o))
            g.add(label("you", (e[0], e[1] - 0.75), 40, INK, warm * o))
        g.add(label("8 minutes", (0, 1.1), 54, INK, ease((t - T["e_eight"] + 0.1) / 0.3) * o))
        g.add(label("NOT TO SCALE", (-6.75, 3.65), 20, DIM, 0.8 * o, "l"))
        return g

    # ---------------- honest: swallowed and re-made, X-rays in, sunlight out ----------------
    def honest(self):
        t, T = self.t(), self.T
        o = gate(t, PH["honest"] - 0.2, PH["honest"] + 0.4, PH["door"] - 0.5, PH["door"] - 0.05)
        if o <= 0:
            return VGroup()
        g = VGroup()
        W = self.hon_walk
        N = len(W) - 1
        # the opener: a faint core-to-surface track and the beat's title, so the lone dot has a place to be
        g.add(DashedLine([W[0][0], W[0][1], 0], [5.4, W[0][1], 0], dash_length=0.12).set_stroke(AXIS, 2, 0.6 * o * (1 - ease((t - T["h_remade"]) / 0.6))))
        g.add(label("one honest detail", (0, 2.45), 44, INK, gate(t, PH["honest"], PH["honest"] + 0.5, T["h_remade"], T["h_remade"] + 0.5) * o))
        X0, X1 = "#B9A6FF", "#FFD27A"
        if t < T["h_remade"]:
            n = ease((t - T["h_way"]) / (T["h_swallowed"] - T["h_way"]))
        else:
            n = 1 + (N - 1) * ease((t - T["h_remade"]) / (T["h_sunlight"] + 0.8 - T["h_remade"]))
        j = int(min(n, N))
        tip = W[j] + (W[min(j + 1, N)] - W[j]) * (n - j)
        P = np.vstack([W[: j + 1], tip])
        chunks = 12
        for c in range(chunks):
            lo, hi = int(len(P) * c / chunks), int(len(P) * (c + 1) / chunks) + 1
            if hi - lo >= 2:
                col = interpolate_color(ManimColor(X0), ManimColor(X1), (P[lo, 0] + 5.6) / 11.2)
                g.add(poly(P[lo:hi], col, 3.2, 0.9 * o))
        # each vertex is a particle that swallows the light and re-makes it: a small ring as it is reached
        if j >= 1:
            tv = T["h_remade"] + (np.arange(1, j + 1) - 1) / max(N - 1, 1) * (T["h_sunlight"] + 0.8 - T["h_remade"])
            ages = t - tv
            for v, age in zip(W[1: j + 1], ages):
                if 0 <= age < 0.5:
                    g.add(Circle(radius=0.08 + 0.3 * age).move_to([*v, 0]).set_stroke(INK, 2, 0.6 * (1 - age / 0.5) * o))
        # the first swallow, big: a particle, a flash, then the light leaves redder (plus two sibling hops)
        p1 = W[1]
        so = ease((t - T["h_swallowed"] + 0.3) / 0.3) * (1 - ease((t - T["h_remade"] - 1.5) / 0.6)) * o
        if so > 0:
            g.add(discs(p1, 0.12, "#86A898", so))
            b = bump(t, T["h_swallowed"] + 0.05, 0.6)
            if b > 0:
                g.add(Circle(radius=0.15 + 0.5 * b).move_to([*p1, 0]).set_stroke(X0, 4, b * o))
            for ang in (1.9, -1.3):
                k = ease((t - T["h_remade"]) / 0.5)
                if k > 0:
                    q = p1 + 0.5 * k * np.array([np.cos(ang), np.sin(ang)])
                    g.add(Line([*p1, 0], [*q, 0]).set_stroke("#E8B8FF", 3, so * (1 - 0.6 * k)))
            g.add(label("swallowed, re-made", (p1[0] + 0.3, p1[1] + 0.75), 32, INK, so, "l"))
        g.add(light_dot(tip, o, 0.08))
        g.add(label("X-RAYS IN", (-5.6, -1.9), 44, X0, ease((t - T["h_xrays"] + 0.1) / 0.3) * o, "l"))
        g.add(label("SUNLIGHT OUT", (5.6, -1.9), 44, X1, ease((t - T["h_sunlight"] + 0.1) / 0.3) * o, "r"))
        lo = ease((t - T["h_trip"]) / 0.6) * o
        if lo > 0:
            g.add(Line([*W[0], 0], [*tip, 0]).set_stroke(ICE, 6, lo), label("the trip is real", (0, 2.25), 36, ICE, lo))
        g.add(label("core", (-5.6, 2.6), 26, DIM, o, "l"), label("surface", (5.6, 2.6), 26, DIM, o, "r"))
        g.add(label("NOT TO SCALE", (-6.75, 3.65), 20, DIM, 0.8 * o, "l"))
        return g

    def streaks(self, x0, x1, y0, y1, t, o, n=40, speed=2.6, ln=0.55, ang=PI / 2) -> VMobject:
        """LIME neutrino streaks crossing a box, all parallel, endless."""
        d = np.array([np.cos(ang), np.sin(ang)])
        L = (y1 - y0) + 2 * ln
        q = self.nu[:n]
        base = np.column_stack([x0 + (x1 - x0) * q[:, 0], np.full(n, y0 - ln)])
        head = base + d[None] * ((q[:, 1] * L + t * speed) % L)[:, None]
        tail = head - d[None] * ln
        z = np.zeros((n, 1))
        return VGroup(segments(np.hstack([tail, z]), np.hstack([head, z]), stroke_color=LIME, stroke_width=9, stroke_opacity=0.18 * o),
                      segments(np.hstack([tail, z]), np.hstack([head, z]), stroke_color=LIME, stroke_width=3, stroke_opacity=0.9 * o))

    # ---------------- door: through your thumbnail ----------------
    def thumb(self):
        t, T = self.t(), self.T
        o = gate(t, T["d_right"] - 0.5, T["d_right"], T["d_night"] - 0.5, T["d_night"] - 0.1)
        if o <= 0:
            return VGroup()
        g = VGroup()
        c = np.array([-2.4, 0.2])
        finger = RoundedRectangle(width=2.4, height=4.6, corner_radius=1.15).move_to([c[0], c[1] - 0.6, 0])
        g.add(finger.set_fill("#C98B66", 0.95 * o).set_stroke("#E8B48F", 3, o))
        nail = RoundedRectangle(width=1.6, height=1.9, corner_radius=0.7).move_to([c[0], c[1] + 0.75, 0])
        g.add(nail.set_fill("#F1D2C0", 0.9 * o).set_stroke("#FFF0E6", 2, o))
        g.add(self.streaks(c[0] - 1.6, c[0] + 1.6, -2.6, 3.3, t, o, 34, 3.2, 0.6, PI / 2 + 0.12))
        lo = ease((t - T["d_tens"] + 0.1) / 0.4) * o
        if lo > 0:
            g.add(label("tens of billions", (1.0, 1.0), 64, LIME, lo, "l"), label("every second", (1.0, 0.15), 44, INK, lo, "l"))
            g.add(label("through about 1 cm² of nail", (1.0, -0.65), 32, DIM, lo * ease((t - T["d_thumb"]) / 0.4), "l"))
        g.add(label("NEUTRINOS SLOWED, NOT TO SCALE", (-6.75, 3.65), 20, DIM, 0.8 * o, "l"))
        return g

    # ---------------- door: at night they come up through the Earth ----------------
    def night(self):
        t, T = self.t(), self.T
        o = gate(t, T["d_night"] - 0.4, T["d_night"] + 0.2, PH["detector"] - 0.6, PH["detector"] - 0.1)
        if o <= 0:
            return VGroup()
        g = VGroup()
        e, r = np.array([0.0, 0.85]), 1.35
        g.add(glow_disc(np.array([0, -2.35]), 0.38, "#FFF0C8", "#E0701E", 10, o), label("the Sun", (0.75, -2.35), 28, DIM, o, "l"))
        g.add(discs(e, r, "#2F5E8C", o))
        g.add(Sector(radius=r, angle=PI, start_angle=0).move_arc_center_to([*e, 0]).set_fill("#0A1830", 0.72 * o).set_stroke(width=0))
        g.add(Circle(radius=r).move_to([*e, 0]).set_stroke("#8FB8D8", 2, 0.7 * o))
        top = e + np.array([0, r])
        g.add(Line([top[0], top[1], 0], [top[0], top[1] + 0.32, 0]).set_stroke(INK, 4, o), discs(top + np.array([0, 0.42]), 0.09, INK, o))
        g.add(label("you, at night", (0.35, top[1] + 0.3), 30, INK, o, "l"))
        g.add(self.streaks(-1.2, 1.2, -2.2, 3.6, t, o * ease((t - T["d_night"]) / 0.6), 30, 2.8, 0.5, PI / 2))
        g.add(label("NEUTRINOS SLOWED, NOT TO SCALE", (-6.75, 3.65), 20, DIM, 0.8 * o, "l"))
        return g
