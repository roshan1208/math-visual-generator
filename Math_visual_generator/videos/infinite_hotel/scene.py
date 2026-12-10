"""The hotel that's full, and still has room (Hilbert's hotel -> Cantor's diagonal), v2: the slow, story-first cut.

Central device: one wall of doors in true one-point perspective, room s at depth Q^(s-1), so infinitely many
rooms fit on screen and converge on the vanishing point. It starts as an ORDINARY hotel (six rooms and an end
wall); the wall dissolves into infinity. Guests live in "slot space": a guest at slot s stands in front of door
s, so n -> n+1 or n -> 2n is just interpolating s. Act two is a ledger of endless 0/1 names; the flipped
diagonal builds the guest who never gets a room. Everything that moves is a pure function of the clock.
"""
from __future__ import annotations

import numpy as np

from base import *

# ---------------- perspective corridor ----------------
Q, VX, VY = 0.8, 6.6, 0.55
D, T, B, TC = 8.05, 1.0, 1.55, 1.5
NDOOR, NEAR = 70, 6
WALL, FLOOR, CEIL = "#E3D8C5", "#C9B99D", "#F3EDE2"
FRAME, PANEL, INSET, BRASS, CREAM = "#2E2922", "#0F766E", "#178A80", "#C8A96A", "#F7F1E5"
LIT = "#F59E5B"
FW, FH = config.frame_width, config.frame_height


def w(sec: str, word: str, k: int = 1) -> float:
    return cue(sec, word, k)


# The scene's fixed times were laid out on build/layout_ref.json; R() maps them onto the current narration
# word by word, so a re-narration (new pacing) keeps every camera move and swap on its words.
def _warp():
    ref = json.loads((VIDEO / "build" / "layout_ref.json").read_text(encoding="utf-8"))
    xs, ys = [0.0], [0.0]
    for p, q in zip(ref["phrases"], NARR["phrases"]):
        for u, v in zip(p["words"], q["words"]):
            if u["start"] > xs[-1] and v["start"] > ys[-1]:
                xs.append(u["start"]); ys.append(v["start"])
    xs.append(ref["end"]); ys.append(END)
    return np.array(xs), np.array(ys)


_WX, _WY = _warp()


def R(t: float) -> float:
    return float(np.interp(t, _WX, _WY))


DIP1, DIP2 = R(140.0), R(218.0)           # the two dips: hotel -> ledger -> hotel (covered at +0.42..+0.58 of 0.9 s)
SWAP1, SWAP2 = DIP1 + 0.45, DIP2 + 0.45


def F(s: float) -> float:
    return Q ** (s - 1)


def wx(s: float) -> float:
    return VX - D * F(s)


def wpt(s: float, h: float) -> np.ndarray:
    f = F(s)
    return np.array([VX - D * f, VY + h * f, 0.0])


def slot(s: float):
    f = F(s)
    return VX - D * f, VY - (B + 0.12) * f, 1.2 * f


def ease(x: float) -> float:
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def gate(t, a, b, c, d) -> float:
    if t <= a or t >= d:
        return 0.0
    return ease((t - a) / (b - a)) if t < b else (ease((d - t) / (d - c)) if t > c else 1.0)


def bump(t, t0, dur=0.5) -> float:
    a = (t - t0) / dur
    return math.sin(PI * a) if 0 < a < 1 else 0.0


def polys(quads, **style) -> VMobject:
    pts = []
    for c in quads:
        c = [np.array([p[0], p[1], 0.0]) for p in c]
        for i in range(len(c)):
            a, b = c[i], c[(i + 1) % len(c)]
            pts += [a, a + (b - a) / 3, a + 2 * (b - a) / 3, b]
    m = VMobject(**style)
    if pts:
        m.set_points(np.array(pts))
    return m


def door_quad(k: float, ds: float, h0: float, h1: float):
    return [wpt(k - ds, h0), wpt(k + ds, h0), wpt(k + ds, h1), wpt(k - ds, h1)]


def word(s: str, h: float, color=INK, font=MATH_FONT) -> VMobject:
    return Text(s, font=font, font_size=48, color=color).scale_to_fit_height(h)


_TPL = np.concatenate([Circle(radius=0.15, num_components=9).move_to([0, 0.84, 0]).points,
                       RoundedRectangle(width=0.46, height=0.66, corner_radius=0.21).move_to([0, 0.33, 0]).points])
_SHD = Ellipse(width=0.62, height=0.1).points


def figure(x, y, h, color=INK) -> VMobject:
    m = VMobject(fill_color=color, fill_opacity=1, stroke_width=0)
    m.set_points(_TPL * h + np.array([x, y, 0]))
    return m


def resolve(p, t):
    if callable(p):
        return p(t)
    if isinstance(p, (int, float)):
        return slot(float(p))
    return p


class Guest:
    def __init__(self, pos, color=INK, appear=-1.0):
        self.p0, self.appear, self.moves, self.colors = pos, appear, [], [(-1e9, color)]

    def mv(self, t0, t1, to, lift=0.3):
        self.moves.append((t0, t1, to, lift))
        return self

    def tint(self, t, color):
        self.colors.append((t, color))
        return self

    def color(self, t):
        return [c for tc, c in self.colors if tc <= t][-1]

    def at(self, t):
        p = self.p0
        for t0, t1, to, lift in self.moves:
            if t < t0:
                break
            if t >= t1:
                p = to
                continue
            a = ease((t - t0) / (t1 - t0))
            if isinstance(p, (int, float)) and isinstance(to, (int, float)):
                x, y, h = slot(p + (to - p) * a)
            else:
                (x0, y0, h0), (x1, y1, h1) = resolve(p, t), resolve(to, t)
                x, y, h = x0 + (x1 - x0) * a, y0 + (y1 - y0) * a, h0 * (h1 / h0) ** a
            return x, y + lift * math.sin(PI * a) * h, h
        return resolve(p, t)


# ---------------- ledger (act two) ----------------
ROWS, COLS = 7, 11
RX0, RDX, RY0, RDY = -3.3, 0.6, 2.6, -0.62
NEW_Y = -2.35
NAMES = np.random.default_rng(2026).integers(0, 2, (ROWS, COLS))
NAMES[0, :4] = [0, 1, 1, 0]          # "zero, one, one, zero"
PERM1 = [3, 0, 5, 1, 6, 2, 4]
PERM2 = [5, 2, 0, 6, 3, 4, 1]


def cell(r, c, y=None):
    return np.array([RX0 + RDX * c, RY0 + RDY * r if y is None else y, 0.0])


DESK_X = -6.35


class InfiniteHotel(BaseScene):
    def construct(self):
        self.init_stage()
        self.precompute()
        self.cast()
        self.build_hotel()
        self.camera_plan()
        self.act_hotel()
        self.act_ledger()
        self.act_finale()
        self.finish_stage()

    def hit(self, *a, **k):
        super().hit(*a, **k)
        self.mobjects[-1].add_updater(lambda m: m.set_z_index(50))

    def precompute(self):
        """Cue times used inside per-frame functions (cue() scans the word list)."""
        self.T = {
            "inf": w("infinite", "infinitely"), "full": w("infinite", "every"),
            "p1": w("infinite", "one"), "p2": w("infinite", "two"), "p3": w("infinite", "three"),
            "s1": w("sizes", "one", 2), "s2": w("sizes", "two"), "s3": w("sizes", "three"), "counting": w("sizes", "counting"),
            "room1": w("why", "room", 3), "empty": w("why", "empty"),
            "tt": w("crowd", "Everyone") + 0.1, "ti": w("crowd", "ten", 2) + 0.2,
            "odd": w("double", "odd"), "bus": w("bus", "bus"),
            "sorry": w("hook", "sorry"), "smiles": w("smile", "smiles"),
        }

    # ================= camera =================
    def camera_plan(self):
        no = np.array([-4.95, 1.97, 0])
        home = (-2.2, 0.1)
        self.shot(R(0.0), no, 5.2, dur=0.01)
        self.shot(R(0.4), no + DOWN * 0.05, 4.4, dur=1.2, rate=rate_functions.ease_out_sine)
        self.shot(R(1.7), home, 1.12, dur=2.4)                                  # an ordinary hotel
        self.shot(R(4.6), (-4.6, -0.5), 1.5, dur=0.5)
        self.shot(R(6.9), (-5.3, 0.6), 1.7, dur=0.5)                            # the manager: sorry
        self.shot(R(9.4), home, 1.12, dur=0.9)
        self.wide(self.T["inf"] - 0.2, dur=1.4)                              # the wall dissolves
        self.shot(R(15.2), (-1.0, 0.45), 1.8, dur=0.5)                          # room one, two, three
        self.shot(w("infinite", "on") - 0.1, (4.3, 0.45), 2.6, dur=1.3)      # on and on, forever
        self.wide(R(19.7), dur=0.8)
        self.shot(R(23.0), (-4.0, -0.4), 1.45, dur=0.6)                         # a new guest
        self.shot(R(25.3), (-3.2, -0.15), 1.9, dur=0.5)                         # can they get a room?
        self.shot(R(29.0), (-2.9, -0.05), 1.7, dur=2.8, rate=rate_functions.ease_in_out_sine)              # think about it
        self.wide(R(31.9), dur=0.9)
        self.shot(R(32.4), (2.0, 0.35), 1.45, dur=1.4)                          # nobody checking out
        self.wide(R(34.0), dur=0.8)
        self.shot(R(37.0), (-3.4, -0.3), 1.6, dur=0.6)
        self.shot(R(38.3), (5.95, 0.52), 4.2, dur=2.6, rate=rate_functions.ease_in_out_sine)               # the last room... none
        self.wide(R(41.7), dur=1.6)
        self.shot(R(45.0), (-5.2, 0.3), 1.6, dur=0.6)                           # the manager smiles
        self.hit(w("smile", "problem"), np.array([-4.95, 1.47, 0]), AMBER, 0.6, sparks=False, sfx="chime", note="D6")
        self.wide(R(51.0), dur=0.9)
        self.shot(R(55.9), (-0.9, -0.1), 1.9, dur=0.5)                          # room one -> two
        self.shot(R(58.2), (0.2, 0.0), 1.9, dur=0.5)                            # room two -> three
        self.shot(R(60.6), (5.3, 0.5), 3.2, dur=0.9)                            # one hundred
        self.wide(R(63.4), dur=0.8)
        self.shot(R(70.3), (5.7, 0.5), 3.0, dur=1.3)                            # no last room
        self.wide(R(72.5), dur=0.6)
        self.shot(R(75.6), (-1.6, -0.2), 1.8, dur=0.5)                          # room one is empty
        self.hit(self.T["empty"], slot(1.0)[:2] + np.array([0, 0.9]), AMBER, 0.7, sparks=False, sfx="chime", note="G5")
        self.wide(R(79.0), dur=0.6)
        self.shot(R(79.8), (-4.8, -1.4), 1.45, dur=0.5)                         # ten new guests
        self.wide(R(81.1), dur=0.5)
        self.shot(R(83.0), (4.2, 0.5), 2.0, dur=0.5)                            # a million
        self.wide(R(84.6), dur=0.8)
        self.punch(w("crowd", "fits"), 0.035)
        self.shot(R(91.1), (-3.4, -1.4), 1.35, dur=0.55)                        # the bus
        self.shot(R(92.4), (-11.5, -1.5), 1.5, dur=1.9)                         # ...and it never ends
        self.wide(R(94.5), dur=1.0)
        self.shot(R(107.3), (0.0, -0.3), 1.6, dur=0.5)                          # doubling
        self.wide(R(111.8), dur=0.6)
        self.hit(w("double", "free"), slot(1.0)[:2] + np.array([0, 0.9]), AMBER, 0.8, sparks=False, sfx="chime", note="D6")
        self.punch(w("double", "passenger"), 0.03)
        self.shot(R(127.4), (-0.2, 0.0), 0.96, dur=2.0)                         # it can take anything
        self.wide(R(131.0), dur=0.8)
        self.punch(w("notquite", "Not"), 0.05, shake=0.02)
        self.shot(R(136.4), (-2.6, -1.4), 1.35, dur=0.7)                        # the bus it can never fit
        self.transition(DIP1, dur=0.9, sfx="whoosh")
        self.shot(SWAP1, (0, 0), 1.0, dur=0.01)
        self.shot(R(142.0), (-0.2, 2.35), 1.7, dur=0.6)                         # one name
        self.shot(R(150.3), (2.3, 2.35), 2.0, dur=1.0)                          # ...that never ends
        self.wide(R(152.0), dur=0.8)
        self.shot(R(155.0), (-0.6, -1.4), 1.4, dur=0.6)                         # any pattern
        self.wide(R(158.6), dur=0.6)
        self.shot(R(164.2), (-4.0, 2.0), 1.7, dur=0.5)                          # room one's guest...
        self.wide(R(167.3), dur=0.6)
        self.shot(R(170.3), (-1.0, -1.6), 1.5, dur=0.5)                         # a new name
        self.shot(R(171.8), (-2.4, 1.3), 1.6, dur=0.5)                          # the diagonal
        self.shot(R(176.2), (-1.8, 0.6), 1.6, dur=0.5)
        self.shot(R(178.7), (-1.2, 0.0), 1.6, dur=0.5)
        self.wide(R(180.9), dur=0.7)
        self.shot(R(186.5), (-2.4, 0.4), 1.5, dur=0.6)                          # not guest one, not two
        self.wide(R(194.1), dur=0.7)
        self.shot(R(202.2), (-3.8, -1.7), 1.7, dur=0.5)                         # this passenger
        self.hit(w("reveal", "room"), (-4.65, -2.0), AMBER, 0.8, sparks=False, sfx="thud")
        self.wide(R(207.2), dur=0.8)
        self.shot(R(212.0), (-3.6, -1.6), 1.6, dur=0.5)
        self.wide(R(213.5), dur=0.6)
        self.shot(R(215.6), (-0.4, 0.2), 0.95, dur=1.8)                         # no list can hold them all
        self.transition(DIP2, dur=0.9)
        self.shot(SWAP2, (-4.6, -1.2), 1.9, dur=0.01)
        self.shot(R(218.6), (-4.4, -1.1), 2.0, dur=2.6, rate=rate_functions.ease_in_out_sine)
        self.shot(R(221.6), (-0.5, 0.7), 1.5, dur=0.6)                          # one, two, three
        self.shot(R(225.6), (5.4, 0.5), 2.8, dur=1.6, rate=rate_functions.ease_in_out_sine)                # exactly enough
        self.wide(R(227.8), dur=0.6)
        self.shot(R(228.3), (-4.5, -1.5), 1.45, dur=0.5)                        # endless strings
        self.shot(R(232.2), (-3.8, -1.1), 1.15, dur=1.0)
        self.shot(R(234.6), (-1.0, -0.4), 1.05, dur=0.8)
        self.hit(w("finale", "everyone"), (-5.3, -1.2), AMBER, 0.9, sparks=False, sfx="chime", note="G6")
        self.shot(R(246.0), (-0.3, 0.1), 0.93, dur=3.4)                         # pull out, hold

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

    def card(self, mob: Mobject, pad=(0.8, 0.42)) -> VGroup:
        c = RoundedRectangle(corner_radius=0.2, width=mob.width + pad[0], height=mob.height + pad[1],
                             fill_color=CREAM, fill_opacity=0.94, stroke_width=0).move_to(mob)
        return VGroup(shadow(c, (0.03, -0.06), 0.1, 0.25), c, mob)

    def hud(self, s, y, h, t_in, t_out, color=INK, font=MATH_FONT, x=0.0):
        g = self.card(word(s, h, color, font).move_to([x, y, 0]))
        return self.win(self.pin(g), t_in, t_out, fade=0.25)

    def screen(self, g: VGroup) -> VGroup:
        """Map a screen-space group onto the frame camera (for redraws that must stay on screen)."""
        f = self.frame_cam
        return g.scale(f.width / FW, about_point=ORIGIN).shift(f.get_center())

    def bus_x(self, t: float) -> float:
        return -9.5 + 8.1 * ease((t - (self.T["bus"] - 0.25)) / 1.3)

    def bus_y(self, t: float) -> float:
        return -3.3 * ease((t - R(121.0)) / 0.9)

    def hotel_on(self, t: float) -> bool:
        return not (SWAP1 <= t < SWAP2)

    # ================= the cast =================
    def cast(self):
        t_full = self.T["full"]
        G = [Guest(float(k), appear=-1.0 if k <= NEAR else t_full + 0.035 * (k - NEAR - 1)) for k in range(1, 61)]
        # the guest: turned away by the ordinary hotel, back for the infinite one, into room one
        a0 = Guest(-1.6, AMBER, appear=w("hook", "A") - 0.1)
        a0.mv(w("hook", "A"), w("hook", "in") + 0.6, 0.25, 0.06)
        a0.mv(w("hook", "Fair") + 0.1, w("hook", "Fair") + 1.4, -1.7, 0.06)
        a0.mv(w("question", "Then"), w("question", "in") + 0.4, 0.25, 0.06)
        te = self.T["empty"]
        a0.mv(te + 0.3, te + 1.1, 1.0, 0.12).tint(w("crowd", "Ten") - 0.5, INK)
        # n -> n+1: one, two on the words; everyone else on "Every guest always finds a next door"
        G[0].mv(w("trick", "goes", 1), w("trick", "two") + 0.2, 2.0, 0.5)
        G[1].mv(w("trick", "goes", 2), w("trick", "three") + 0.2, 3.0, 0.5)
        tw = w("why", "Every")
        for k in range(3, 61):
            t0 = tw + 0.03 * (k - 3)
            G[k - 1].mv(t0, t0 + 0.6, k + 1.0, 0.45)
        # ten new guests, then a million
        here = [(a0, 1.0)] + [(g, k + 1.0) for k, g in enumerate(G, start=1)]
        tt, ti = self.T["tt"], self.T["ti"]
        for g, s in here:
            t0 = tt + 0.03 * s
            g.mv(t0, t0 + 0.75, s + 10, 0.4)
        ten = []
        tq = w("crowd", "Ten")
        for j in range(1, 11):
            n = Guest((-6.75 + 0.38 * (j - 1), -2.45, 0.78), AMBER, appear=tq + 0.06 * j)
            n.mv(ti + 0.06 * j, ti + 0.06 * j + 0.8, float(j), 0.35)
            ten.append((n, float(j)))
        tm = w("crowd", "up", 2)
        for g, s in [(g, s + 10) for g, s in here] + ten:
            t0 = tm + 0.015 * s
            g.mv(t0, t0 + 1.0, s + 1000, 0.0)
        stream = []
        tf = w("crowd", "fits") + 0.3
        for m in range(1, 61):
            t0 = tm + 0.6 + 0.028 * m
            stream.append(Guest(-0.5, AMBER, appear=t0).mv(t0, t0 + 1.1, float(m), 0.08).tint(tf + 0.012 * m, INK))
        # the bus: n -> 2n on the words, then passenger j -> room 2j - 1
        moves = {1: (w("double", "goes", 1), w("double", "two") + 0.25),
                 2: (w("double", "goes", 2), w("double", "four") + 0.25),
                 3: (w("double", "goes", 3), w("double", "six") + 0.25)}
        te2 = w("double", "Every")
        for m, g in enumerate(stream, start=1):
            if m in moves:
                g.mv(*moves[m], 2.0 * m, 0.55)
            else:
                t0 = te2 + 0.025 * (m - 4)
                g.mv(t0, t0 + 0.7, 2.0 * m, 0.4)
        self.land = {}
        pas = []
        tp = w("double", "Infinitely") + 0.3
        for j in range(1, 31):
            wxj = -0.95 - 0.62 * (j - 1)
            p = Guest(lambda t, q=wxj: (self.bus_x(t) + q, -2.3 + self.bus_y(t), 0.62), AMBER)
            t0 = tp + 0.06 * j
            p.mv(t0, t0 + 0.95, 2.0 * j - 1, 0.6).tint(w("buses", "Infinitely") - 0.3, INK)
            self.land[2 * j - 1] = t0 + 0.95
            pas.append(p)
        self.guests = G + [a0] + [n for n, _ in ten] + stream + pas

    def guest_layer(self):
        def fn():
            t = self.t()
            g = VGroup()
            if not self.hotel_on(t):
                return g
            body = {INK: [], AMBER: []}
            shd = []
            for gu in self.guests:
                if t < gu.appear:
                    continue
                x, y, h = gu.at(t)
                if h < 0.006 or x > VX - 0.01:
                    continue
                body[gu.color(t)].append(_TPL * h + np.array([x, y, 0]))
                shd.append(_SHD * h + np.array([x, y, 0]))
            if shd:
                m = VMobject(fill_color=INK, fill_opacity=0.16, stroke_width=0)
                m.set_points(np.concatenate(shd))
                g.add(m)
            for col, parts in body.items():
                if parts:
                    m = VMobject(fill_color=col, fill_opacity=1, stroke_width=0)
                    m.set_points(np.concatenate(parts))
                    g.add(m)
            return g

        return redraw(fn)

    # ================= the hotel (built once) =================
    def doors(self, ks) -> VGroup:
        ks = list(ks)
        sh = polys([[p + np.array([0.05 * F(k), -0.04 * F(k), 0]) for p in door_quad(k, 0.34, -B, T + 0.08)] for k in ks],
                   fill_color=INK, fill_opacity=0.14, stroke_width=0)
        frame = polys([door_quad(k, 0.34, -B, T + 0.08) for k in ks], fill_color=FRAME, fill_opacity=1, stroke_width=0)
        panel = polys([door_quad(k, 0.28, -B, T) for k in ks], fill_color=PANEL, fill_opacity=1, stroke_width=0)
        inset = polys([door_quad(k, 0.19, 0.0, T - 0.12) for k in ks] + [door_quad(k, 0.19, -B + 0.15, -0.14) for k in ks],
                      fill_color=INSET, fill_opacity=1, stroke_width=0)
        knob = VMobject(fill_color=BRASS, fill_opacity=1, stroke_width=0)
        knob.set_points(np.concatenate([Circle(radius=0.05 * F(k), num_components=5).move_to(wpt(k + 0.19, -0.42)).points for k in ks]))
        plaque = polys([door_quad(k, 0.14, T + 0.16, T + 0.42) for k in ks], fill_color=CREAM, fill_opacity=1, stroke_width=0)
        nums = VGroup(*[word(str(k), 0.18 * F(k), INK, MONO).move_to(wpt(k, T + 0.29)) for k in ks if k <= 16])
        return VGroup(sh, frame, panel, inset, knob, plaque, nums)

    def build_hotel(self):
        fx = (VX + 30) / D
        wall = polys([[(-30, VY - B * fx), (VX, VY), (-30, VY + TC * fx)]], fill_color=WALL, fill_opacity=0.6, stroke_width=0)
        floor = polys([[(-30, VY - B * fx), (VX, VY), (10, VY), (10, -9), (-30, -9)]], fill_color=FLOOR, fill_opacity=0.55, stroke_width=0)
        ceil = polys([[(-30, VY + TC * fx), (VX, VY), (10, VY), (10, 9), (-30, 9)]], fill_color=CEIL, fill_opacity=0.5, stroke_width=0)
        a = np.array([[VX, VY, 0]] * 5)
        b = np.array([[x, -6, 0] for x in (-16, -9, -3, 2.5, 7)])
        planks = segments(a, b, stroke_color=AXIS, stroke_width=1.0, stroke_opacity=0.5)
        base_ln = Line([-30, VY - B * fx, 0], [VX, VY, 0], stroke_color=FRAME, stroke_width=1.3, stroke_opacity=0.45)
        ceil_ln = Line([-30, VY + TC * fx, 0], [VX, VY, 0], stroke_color=AXIS, stroke_width=1.0, stroke_opacity=0.6)
        near = self.doors(range(1, NEAR + 1))
        far = self.doors(range(NEAR + 1, NDOOR + 1))
        t_inf = self.T["inf"]
        # the ordinary hotel's end wall: it dissolves on "infinitely", and the far doors arrive
        xe = wx(NEAR + 0.62)
        endw = VGroup(Rectangle(width=12, height=20, fill_color="#D8CCB6", fill_opacity=1, stroke_width=0).move_to([xe + 6, 0, 0]),
                      Rectangle(width=0.06, height=20, fill_color=FRAME, fill_opacity=0.35, stroke_width=0).move_to([xe + 0.03, 0, 0]))
        self.win(far, t_inf + 0.2, None, fade=1.4)
        self.win(endw, -1, t_inf, fade=0.7)

        # the sign, hanging from the ceiling
        cx, cy = -4.95, 1.7
        board = RoundedRectangle(corner_radius=0.12, width=2.5, height=1.2, fill_color="#26221C", fill_opacity=1, stroke_width=0).move_to([cx, cy, 0])
        rim = RoundedRectangle(corner_radius=0.09, width=2.32, height=1.02, fill_opacity=0, stroke_color=BRASS, stroke_width=1.4).move_to(board)
        ropes = VGroup(*[Line([cx + dx, cy + 0.6, 0], [cx + dx, VY + TC * (VX - cx - dx) / D, 0], stroke_color=FRAME, stroke_width=1.2) for dx in (-0.9, 0.9)])
        self.no = word("NO", 0.36, ROSE, MATH_FONT).move_to([cx, cy + 0.25, 0])
        self.vac = word("VACANCY", 0.27, CREAM, MATH_FONT).move_to([cx, cy - 0.22, 0])
        self.vac_lit = word("VACANCY", 0.27, LIT, MATH_FONT).move_to(self.vac)
        self.sign = VGroup(ropes, shadow(board, (0.06, -0.1), 0.16, 0.35), board, rim, self.no, self.vac)
        self.vac_glow = VGroup(glow(self.vac_lit, LIT, 0.12, 0.35), self.vac_lit)
        self.win(self.vac_glow, w("smile", "problem") - 0.05, None, fade=0.3)

        # reception: a desk, a bell and the manager (teal), who shakes his head and smiles on the words
        desk_top = RoundedRectangle(corner_radius=0.04, width=1.5, height=0.1, fill_color=CREAM, fill_opacity=1, stroke_width=0).move_to([DESK_X, -1.32, 0])
        desk = Rectangle(width=1.38, height=0.72, fill_color="#5A4632", fill_opacity=1, stroke_width=0).move_to([DESK_X, -1.73, 0])
        bell = VGroup(Arc(radius=0.09, start_angle=0, angle=PI, fill_color=BRASS, fill_opacity=1, stroke_width=0).move_to([DESK_X + 0.45, -1.22, 0]),
                      Rectangle(width=0.22, height=0.025, fill_color=FRAME, fill_opacity=1, stroke_width=0).move_to([DESK_X + 0.45, -1.265, 0]))
        front = VGroup(shadow(desk, (0.05, -0.08), 0.12, 0.3), desk, desk_top, bell)
        ts, tsm = self.T["sorry"], self.T["smiles"]

        def manager():
            t = self.t()
            g = VGroup()
            if not self.hotel_on(t):
                return g
            dx = 0.05 * math.sin(28 * (t - ts)) * (1 - (t - ts) / 0.7) if 0 < t - ts < 0.7 else 0.0
            dy = 0.1 * bump(t, tsm, 0.45) + 0.06 * bump(t, tsm + 0.45, 0.35)
            g.add(figure(DESK_X - 0.1 + dx, -2.05 + dy, 1.3, PANEL))
            if 0 < t - tsm < 2.5:  # the smile
                a = gate(t, tsm, tsm + 0.2, tsm + 2.2, tsm + 2.5)
                g.add(Arc(radius=0.07, start_angle=PI + 0.5, angle=PI - 1.0, stroke_color=CREAM, stroke_width=2.2,
                          stroke_opacity=a).move_to([DESK_X - 0.1 + dx, -2.05 + dy + 1.3 * 0.8, 0]))
            return g

        def glow_fn():
            t = self.t()
            g = VGroup()
            if not self.hotel_on(t):
                return g
            for k, a in self.free_doors(t):
                g.add(polys([door_quad(k, 0.28, -B, T)], fill_color=AMBER, fill_opacity=0.85 * a, stroke_width=0))
                x, y, h = slot(k)
                g.add(Ellipse(width=1.3 * h, height=0.2 * h, fill_color=AMBER, fill_opacity=0.22 * a, stroke_width=0).move_to([x, y, 0]))
            for k, a in self.plaques_lit(t):
                g.add(polys([door_quad(k, 0.14, T + 0.16, T + 0.42)], fill_color=AMBER, fill_opacity=a, stroke_width=0))
                g.add(glyphs(str(k), 40, CREAM, MONO).scale_to_fit_height(0.18 * F(k)).move_to(wpt(k, T + 0.29)).set_opacity(a))
            return g

        self.bus_back, self.bus_front = self.build_bus()
        self.reception = [redraw(manager), front]
        self.hotel = [ceil, wall, floor, planks, base_ln, ceil_ln, far, near, redraw(glow_fn), endw, self.sign, self.vac_glow,
                      *self.reception, self.bus_back, self.guest_layer(), self.bus_front]
        self.remove(far, endw, self.vac_glow)
        self.add(*self.hotel)

    def plaques_lit(self, t: float):
        T_ = self.T
        out = []
        for k, key in ((1, "p1"), (2, "p2"), (3, "p3")):
            a = gate(t, T_[key] - 0.05, T_[key] + 0.15, R(19.3), R(19.8))
            if a > 0:
                out.append((k, a))
        if t > T_["counting"]:
            for k in range(1, 17):
                t1 = {1: T_["s1"], 2: T_["s2"], 3: T_["s3"]}.get(k, T_["s3"] + 0.35 + 0.08 * (k - 3))
                a = gate(t, t1 - 0.05, t1 + 0.15, R(233.2), R(234.0))
                if a > 0:
                    out.append((k, a))
        return out

    def free_doors(self, t: float):
        T_ = self.T
        out = []
        a = gate(t, T_["room1"] - 0.1, T_["room1"] + 0.25, T_["empty"] + 0.9, T_["empty"] + 1.2)
        if a > 0:
            out.append((1, a))
        tt, ti = T_["tt"], T_["ti"]
        for j in range(1, 11):
            a = gate(t, tt + 0.03 * j + 0.3, tt + 0.03 * j + 0.6, ti + 0.06 * j + 0.55, ti + 0.06 * j + 0.85)
            if a > 0:
                out.append((j, a))
        to = T_["odd"]
        for j in range(1, 31):
            k = 2 * j - 1
            a = gate(t, to + 0.035 * j, to + 0.035 * j + 0.3, self.land[k] - 0.3, self.land[k])
            if a > 0:
                out.append((k, a))
        return out

    def build_bus(self):
        L = 40.0
        y0, y1 = -2.95, -1.45
        body = RoundedRectangle(corner_radius=0.22, width=L, height=y1 - y0, fill_color="#2B2721", fill_opacity=1, stroke_width=0)
        body.move_to([-L / 2, (y0 + y1) / 2, 0])
        glass = VGroup(*[RoundedRectangle(corner_radius=0.06, width=0.5, height=0.5, fill_color="#F3E7CF", fill_opacity=1, stroke_width=0)
                         .move_to([-0.95 - 0.62 * i, -1.86, 0]) for i in range(64)])
        back = VGroup(shadow(body, (0.08, -0.12), 0.2, 0.3), body, glass)
        low = Rectangle(width=L, height=0.86, fill_color="#2B2721", fill_opacity=1, stroke_width=0).move_to([-L / 2, y0 + 0.43, 0])
        stripe = Rectangle(width=L, height=0.07, fill_color=AMBER, fill_opacity=1, stroke_width=0).move_to([-L / 2, -2.25, 0])
        inf = Text("∞", font="Segoe UI Symbol", font_size=48, color=LIT).scale_to_fit_height(0.32).move_to([-2.2, -2.62, 0])
        lamp = Circle(radius=0.09, fill_color="#F6D58E", fill_opacity=1, stroke_width=0).move_to([-0.25, -2.6, 0])
        front = VGroup(low, stripe, inf, lamp)
        for grp in (back, front):
            grp.shift([-9.5, 0, 0])
            st = {"x": -9.5, "y": 0.0}

            def upd(mm, st=st):
                t = self.t()
                x, y = self.bus_x(t), self.bus_y(t)
                mm.shift([x - st["x"], y - st["y"], 0])
                st["x"], st["y"] = x, y

            grp.add_updater(upd)
        return back, front

    def set_hotel(self, on: bool):
        if on:
            self.add(*self.hotel)
        else:
            self.remove(*self.hotel)

    # ================= act one: the hotel =================
    def act_hotel(self):
        for k in range(5):
            self.sfx("tick", at=w("hook", "A") + 0.1 + 0.28 * k, note="G5", soft=True)
        self.sfx("chime", at=w("hook", "in") + 0.3, note="G6")
        self.run_to(w("hook", "No") - 0.05)
        self.flash(self.no, ROSE, 0.7, 1.35)
        self.sfx("thud")
        for k in range(4):
            self.sfx("tick", at=w("hook", "Fair") + 0.2 + 0.3 * k, note="D5", soft=True)
        # the wall dissolves into infinity; the rooms fill on "every single room is full"
        self.sfx("riser", at=self.T["inf"] - 0.2, dur=1.6)
        for k, key in ((1, "p1"), (2, "p2"), (3, "p3")):
            self.sfx("tick", at=self.T[key], note=["D6", "E6", "G6"][k - 1])
        for k in range(0, 50, 6):
            self.sfx("tick", at=self.T["full"] + 0.035 * k, note="G6", soft=True)
        # the question
        q = word("?", 0.5, AMBER, MATH_FONT)
        q.add_updater(lambda m: m.move_to(np.array([slot(0.25)[0], slot(0.25)[1] + 1.2 * 1.18 + 0.45 + 0.05 * math.sin(3 * self.t()), 0])))
        self.win(q, w("question", "Can"), w("smile", "It") + 0.5, fade=0.3)
        for k in range(4):
            self.sfx("tick", at=w("question", "Then") + 0.1 + 0.28 * k, note="G5", soft=True)
        # wonder (silence): a scan finds no empty room; a path toward the last room that isn't there
        tsc = w("wonder", "Nobody")

        def scan():
            t = self.t()
            a = (t - tsc) / 1.8
            g = VGroup()
            if 0 < a < 1:
                s = 0.6 + 26 * rate_functions.ease_in_out_sine(a)
                g.add(polys([door_quad(s, 0.42, -B - 0.15, T + 0.5)], fill_color=ICE, fill_opacity=0.22 * math.sin(PI * a), stroke_width=0))
            return g

        self.add(redraw(scan))
        for k in range(6):
            self.sfx("tick", at=tsc + 0.25 * k, note="E6", soft=True)
        self.hud("empty rooms:  0", 3.2, 0.4, w("wonder", "empty"), w("wonder", "because") - 0.2)
        tp, tr = w("wonder", "to", 1), w("wonder", "room", 3)

        def path():
            t = self.t()
            a = gate(t, tp, tp + 0.2, tr + 0.6, tr + 1.2)
            g = VGroup()
            if a > 0:
                ss = np.linspace(0.25, 0.25 + 60 * ease((t - tp) / 2.4), 120)
                f = Q ** (ss - 1)
                pts = np.stack([VX - D * f, VY - (B + 0.05) * f, np.zeros_like(f)], 1)
                g.add(segments(pts[:-1:2], pts[1::2], stroke_color=AMBER, stroke_width=3, stroke_opacity=0.8 * a))
            return g

        self.add(redraw(path))
        self.sfx("whoosh", at=w("wonder", "last", 1) + 0.6)
        self.sfx("tick", at=tr, note="D5")
        # "no problem": the sign switches, the music arrives
        t = w("smile", "problem")
        self.run_to(t - 0.05)
        self.play(self.no.animate.set_fill(opacity=0.12), run_time=0.3)
        # n -> n+1
        self.hud("n  →  n + 1", 3.2, 0.42, w("trick", "Everyone"), w("why", "In") - 0.3)
        self.sfx("pop", at=w("trick", "two") + 0.2)
        self.sfx("pop", at=w("trick", "three") + 0.2)
        self.hud("100  →  101", 2.3, 0.4, w("trick", "hundred", 1) - 0.1, w("why", "In") - 0.3, color=AMBER)
        self.act_inset()
        for k in range(12):
            self.sfx("tick", at=w("why", "Every") + 0.05 * k, note=["D6", "E6", "G6"][k % 3], soft=True)
        self.sfx("pop", at=self.T["empty"] + 1.1)
        # crowds
        self.hud("n  →  n + 10", 3.2, 0.42, w("crowd", "Everyone"), w("crowd", "A") - 0.1)
        self.hud("n  →  n + 1,000,000", 3.2, 0.42, w("crowd", "million"), w("crowd", "fits") + 0.6)
        for j in range(10):
            self.sfx("tick", at=self.T["ti"] + 0.06 * (j + 1) + 0.8, note="E6", soft=True)
        self.sfx("whoosh", at=w("crowd", "up", 2) + 0.4)
        # the bus; n + infinity is no room number
        self.sfx("whoosh", at=self.T["bus"] + 0.5)
        tinf = w("bus", "Moving")
        self.hud("n  →  n + ∞", 3.2, 0.42, tinf, w("double", "So") - 0.3, font="Segoe UI Symbol")
        strike = Line([-1.3, 3.2, 0], [1.3, 3.2, 0], stroke_color=ROSE, stroke_width=5)
        tn = w("bus", "not")
        self.win(self.pin(strike), tn, w("double", "So") - 0.3, fade=0.2)
        self.sfx("tick", at=tn, note="D5")
        # n -> 2n, odd rooms, passengers
        self.hud("n  →  2n", 3.2, 0.46, w("double", "double"), w("buses", "Infinitely") - 0.4)
        for wd in ("two", "four", "six"):
            self.sfx("pop", at=w("double", wd) + 0.25)
        for j in range(1, 30, 3):
            self.sfx("tick", at=self.land[2 * j - 1], note=["D6", "E6", "G6"][j % 3], soft=True)
        self.act_buses()
        self.act_notquite()

    def act_inset(self):
        """'In a normal hotel, this fails': a small ordinary hotel, the last guest bumps the end wall."""
        t0, t1 = w("why", "In") - 0.1, w("why", "But") + 0.2
        th = w("why", "The")
        xs = [-2.3 + 0.95 * i for i in range(5)]
        wall_x = 2.45

        def fx():
            t = self.t()
            a = gate(t, t0, t0 + 0.3, t1, t1 + 0.35)
            g = VGroup()
            if a <= 0:
                return g
            g.add(RoundedRectangle(corner_radius=0.2, width=6.6, height=2.0, fill_color=CREAM, fill_opacity=0.96 * a, stroke_width=0).move_to([0, 2.35, 0]))
            g.add(glyphs("an ordinary hotel", 40, DIM, MATH_FONT).scale_to_fit_height(0.24).move_to([-1.7, 3.05, 0]).set_opacity(a))
            g.add(Rectangle(width=5.6, height=0.03, fill_color=AXIS, fill_opacity=a, stroke_width=0).move_to([0, 1.72, 0]))
            for x in xs:
                g.add(Rectangle(width=0.5, height=0.86, fill_color=PANEL, fill_opacity=a, stroke_width=0).move_to([x, 2.16, 0]))
            g.add(Rectangle(width=0.14, height=1.25, fill_color=FRAME, fill_opacity=a, stroke_width=0).move_to([wall_x, 2.3, 0]))
            hop = ease((t - th - 0.3) / 0.7)
            for i, x in enumerate(xs):
                if i < 4:
                    g.add(figure(x + 0.95 * hop, 1.74 + 0.25 * math.sin(PI * hop), 0.55).set_opacity(a))
                else:  # the last guest: into the wall, bounce, and out
                    if t < th + 0.65:
                        fxp, fy = x + (wall_x - 0.2 - x) * ease((t - th - 0.3) / 0.35), 1.74
                    else:
                        b = ease((t - th - 0.75) / 0.9)
                        fxp, fy = wall_x - 0.2 - 0.35 * b, 1.74 - 1.1 * b * b
                    op = a * (1 - ease((t - th - 1.4) / 0.5))
                    if op > 0:
                        g.add(figure(fxp, fy, 0.55, ROSE if t > th + 0.65 else INK).set_opacity(op))
            xa = gate(t, th + 0.7, th + 0.85, t1, t1 + 0.3)
            if xa > 0:
                g.add(glyphs("✕", 40, ROSE, "Segoe UI Symbol").scale_to_fit_height(0.3).move_to([wall_x - 0.2, 2.85, 0]).set_opacity(xa))
            self.screen(g)
            g.set_z_index(40)
            return g

        self.add(redraw(fx))
        self.sfx("thud", at=th + 0.65)
        self.sfx("pop", at=th + 0.95)

    def act_buses(self):
        """Infinitely many buses: a receding row of buses, each with its own prime's powers."""
        t0, t1 = w("buses", "Infinitely"), w("buses", "Infinity") - 0.2
        g = VGroup()
        cols = [AMBER, PANEL, ROSE, LIME, "#7C5E9E"]
        x = -2.4
        for i in range(5):
            s = 0.82 ** i
            body = RoundedRectangle(corner_radius=0.08, width=1.15, height=0.42, fill_color="#2B2721", fill_opacity=1, stroke_width=0)
            win_ = VGroup(*[Square(0.13, fill_color=cols[i], fill_opacity=1, stroke_width=0).move_to([-0.4 + 0.2 * j, 0.05, 0]) for j in range(5)])
            g.add(VGroup(body, win_).scale(s).move_to([x, 2.8, 0]))
            x += 1.35 * s
        g.add(word("…", 0.08, DIM, MONO).move_to([x - 0.2, 2.72, 0]))
        lab = VGroup(*[Text(f"{p}ⁿ", font="Segoe UI", font_size=48, color=c).scale_to_fit_height(0.26) for p, c in zip((2, 3, 5, 7, 11), cols)])
        for i, m in enumerate(lab):
            m.move_to([g[i].get_center()[0], 2.2, 0])
        crd = self.card(VGroup(g, lab), pad=(0.7, 0.4))
        self.win(self.pin(VGroup(crd[0], crd[1])), t0, t1, fade=0.3)
        self.win(self.pin(g), t0, t1, fade=0.3)
        self.win(self.pin(lab), w("buses", "trick") - 0.1, t1, fade=0.3)
        for i in range(5):
            self.sfx("tick", at=t0 + 0.12 * i, note=["D6", "E6", "G6", "A5", "B5"][i], soft=True)
        self.hud("∞  =  ∞  ?", 3.2, 0.5, w("buses", "Infinity"), w("notquite", "Not") + 0.05, font="Segoe UI Symbol")

    def act_notquite(self):
        tn = w("notquite", "Not")
        self.hud("∞  ≠  ∞", 3.2, 0.5, tn, DIP1 + 0.3, color=ROSE, font="Segoe UI Symbol")
        self.sfx("thud", at=tn)

        def dim():
            a = gate(self.t(), tn, tn + 0.9, DIP1 + 0.3, DIP1 + 0.5)
            g = VGroup()
            if a > 0:
                g.add(Rectangle(width=FW + 1, height=FH + 1, fill_color=INK, fill_opacity=0.2 * a, stroke_width=0))
                self.screen(g)
                g.set_z_index(30)
            return g

        self.add(redraw(dim))
        # the bus it can never fit: windows full of zeros and ones
        rng = np.random.default_rng(9)
        body = RoundedRectangle(corner_radius=0.2, width=30, height=1.3, fill_color="#1E1B16", fill_opacity=1, stroke_width=0).move_to([-15, -2.25, 0])
        stripe = Rectangle(width=30, height=0.06, fill_color=ROSE, fill_opacity=1, stroke_width=0).move_to([-15, -2.62, 0])
        wins = VGroup()
        for i in range(24):
            x = -0.9 - 0.95 * i
            wins.add(RoundedRectangle(corner_radius=0.05, width=0.82, height=0.48, fill_color="#F3E7CF", fill_opacity=1, stroke_width=0).move_to([x, -2.0, 0]))
            wins.add(word(" ".join(str(v) for v in rng.integers(0, 2, 4)), 0.14, INK, MONO).move_to([x, -2.0, 0]))
        bus2 = VGroup(shadow(body, (0.08, -0.12), 0.2, 0.3), body, stripe, wins).shift(LEFT * 9)
        self.run_to(w("notquite", "There's") + 0.1)
        self.add(bus2)
        self.play(bus2.animate.shift(RIGHT * 9.2), run_time=1.5, rate_func=rate_functions.ease_out_cubic)
        self.sfx("whoosh", at=self.now() - 1.0)
        self.run_to(SWAP1)                     # inside the dip: swap the hotel for the ledger
        self.remove(bus2)
        self.set_hotel(False)

    # ================= act two: the ledger =================
    def act_ledger(self):
        bars, digs, doors = [], [], []
        for r in range(ROWS):
            bar = RoundedRectangle(corner_radius=0.18, width=7.6, height=0.5, fill_color=CREAM, fill_opacity=1, stroke_width=0)
            bar.move_to([RX0 + 3.25, RY0 + RDY * r, 0])
            bars.append(VGroup(shadow(bar, (0.03, -0.05), 0.08, 0.22), bar))
            row = VGroup(*[word(str(NAMES[r, c]), 0.3, INK, MONO).move_to(cell(r, c)) for c in range(COLS)])
            row.add(word("…", 0.08, DIM, MONO).move_to(cell(r, COLS) + RIGHT * 0.05 + DOWN * 0.08))
            for d in row:
                d.set_opacity(0)
            digs.append(row)
            dr = VGroup(RoundedRectangle(corner_radius=0.04, width=0.34, height=0.46, fill_color=PANEL, fill_opacity=1, stroke_width=0),
                        Circle(radius=0.025, fill_color=BRASS, fill_opacity=1, stroke_width=0).shift([0.09, -0.02, 0]))
            dr.move_to([-4.55, RY0 + RDY * r, 0])
            num = word(str(r + 1), 0.26, DIM, MONO).move_to([-5.15, RY0 + RDY * r, 0])
            doors.append(VGroup(dr, num))
        dots = lambda x: VGroup(*[Dot([x, -1.42 - 0.13 * i, 0], radius=0.035, color=DIM) for i in range(3)])
        vdots, vdots2 = dots(0.0), dots(-4.55)
        # one name, that never ends
        bars[0].shift(LEFT * 13)
        self.add(bars[0], digs[0])
        self.till(SWAP1 + 0.02)
        self.play(bars[0].animate.shift(RIGHT * 13), run_time=1.1, rate_func=rate_functions.ease_out_cubic)
        tg0, tg1 = w("names", "name") - 0.2, w("names", "Zero") - 0.1

        def ghost():
            t = self.t()
            a = gate(t, tg0, tg0 + 0.4, tg1 - 0.3, tg1)
            g = VGroup()
            if a <= 0:
                return g
            rr = np.random.default_rng(int(t * 9))
            s_ = " ".join(str(v) for v in rr.integers(0, 2, COLS))
            g.add(glyphs(s_, 40, DIM, MONO).scale_to_fit_height(0.24).move_to([RX0 + 3.0, RY0, 0]).set_opacity(0.55 * a))
            return g

        self.add(redraw(ghost))
        for k in range(10):
            self.sfx("tick", at=tg0 + 0.35 * k, note="E6", soft=True)
        for c, wd, k in ((0, "Zero", 1), (1, "one", 1), (2, "one", 2), (3, "zero", 2)):
            self.run_to(w("names", wd, k) - 0.05)
            self.play(digs[0][c].animate.set_opacity(1), run_time=0.2)
            self.sfx("click")
        self.run_to(w("names", "so") - 0.1)
        self.play(LaggedStart(*[d.animate.set_opacity(1) for d in digs[0][4:]], lag_ratio=0.12), run_time=1.0)
        # every possible name
        for b in bars[1:]:
            b.shift(LEFT * 13)
        self.add(*bars[1:], *digs[1:])
        self.run_to(w("names", "bus", 2) - 0.1)
        self.play(LaggedStart(*[b.animate.shift(RIGHT * 13) for b in bars[1:]], lag_ratio=0.12),
                  run_time=1.2, rate_func=rate_functions.ease_out_cubic)
        self.sfx("whoosh", at=self.now() - 0.8)
        flat = [d for r in range(1, ROWS) for d in digs[r]]
        self.play(LaggedStart(*[d.animate.set_opacity(1) for d in flat], lag_ratio=0.02), run_time=1.5)
        for k in range(6):
            self.sfx("click", at=self.now() - 1.5 + 0.25 * k)
        # any pattern you could ever write: names keep streaming past, forever
        tsc = w("names", "Any")
        tend = w("attempt", "Suppose")
        rng = np.random.default_rng(4)
        strs = [" ".join(str(v) for v in rng.integers(0, 2, COLS)) + "  …" for _ in range(40)]

        def scroll():
            t = self.t()
            a = gate(t, tsc, tsc + 0.4, tend - 0.3, tend)
            g = VGroup()
            if a <= 0:
                return g
            off = (t - tsc) * 1.6
            for i in range(40):
                y = -1.35 - 0.38 * i + off
                if -2.85 < y < -1.3:
                    op = a * min(1, (y + 2.85) / 0.6) * min(1, (-1.3 - y) / 0.25)
                    g.add(glyphs(strs[i], 40, DIM, MONO).scale_to_fit_height(0.2).move_to([RX0 + 3.2, y, 0]).set_opacity(0.8 * op))
            return g

        self.add(redraw(scroll))
        self.run_to(tsc + 1.5)
        self.play(FadeIn(vdots, shift=DOWN * 0.2), run_time=0.5)
        # the list: rooms one, two, three...
        frame = RoundedRectangle(corner_radius=0.25, width=10.1, height=5.15, fill_opacity=0, stroke_color=FRAME, stroke_width=2.5).move_to([-0.55, 0.7, 0])
        self.run_to(w("attempt", "Write") - 0.1)
        self.play(Create(frame), run_time=0.8)
        self.sfx("tick", note="G5")
        for r, wd in enumerate(("one's", "two's", "three's")):
            self.run_to(w("attempt", wd) - 0.15)
            self.play(FadeIn(doors[r], shift=RIGHT * 0.3), run_time=0.3)
            self.sfx("tick", note=["D6", "E6", "G6"][r])
        self.play(LaggedStart(*[FadeIn(d, shift=RIGHT * 0.3) for d in doors[3:]], lag_ratio=0.15), run_time=0.6)
        self.run_to(w("attempt", "forever") - 0.05)
        self.play(FadeIn(vdots2, shift=DOWN * 0.2), run_time=0.4)
        # the new name: an empty amber slot, and its owner
        newbar = RoundedRectangle(corner_radius=0.18, width=7.6, height=0.56, fill_color=CREAM, fill_opacity=1,
                                  stroke_color=AMBER, stroke_width=2.5).move_to([RX0 + 3.25, NEW_Y, 0])
        who = figure(-4.65, NEW_Y - 0.4, 0.78, AMBER)
        tag = word("new name", 0.2, AMBER, MATH_FONT).next_to(newbar, UP, buff=0.06).align_to(newbar, LEFT).shift(RIGHT * 0.2)
        self.run_to(w("diagonal", "build") - 0.1)
        self.play(FadeIn(newbar, scale=0.95), FadeIn(who, shift=UP * 0.2), FadeIn(tag), run_time=0.6)
        self.new = VGroup(newbar, who, tag)
        # the diagonal
        boxes, newd = [], []
        plan = [(w("diagonal", "first"), w("diagonal", "flip", 1), 0.6),
                (w("diagonal", "second"), w("diagonal", "flip", 2), 0.55),
                (w("diagonal", "third"), w("diagonal", "flip", 3), 0.5)]
        ta = w("diagonal", "All")
        plan += [(ta + 0.25 * i, ta + 0.25 * i + 0.01, 0.22) for i in range(4)]
        for r, (tb, tf, dur) in enumerate(plan):
            box = RoundedRectangle(corner_radius=0.08, width=0.46, height=0.46, fill_color=AMBER, fill_opacity=0.16,
                                   stroke_color=AMBER, stroke_width=2.5).move_to(cell(r, r))
            boxes.append(box)
            nd = word(str(1 - NAMES[r, r]), 0.32, AMBER, MONO).move_to(cell(r, r, NEW_Y))
            newd.append(nd)
            src = digs[r][r].copy()
            self.run_to(tb - 0.1)
            if r < 3:
                self.play(Create(box), digs[r][r].animate.set_color(AMBER), run_time=0.3)
                self.sfx("tick", note="E6")
                self.run_to(tf)
                self.play(ReplacementTransform(src, nd, path_arc=-0.6), run_time=dur, rate_func=rate_functions.ease_in_out_cubic)
                self.sfx("click")
                if r == 0:  # "zero becomes one"
                    self.run_to(w("diagonal", "becomes") - 0.1)
                    self.play(nd.animate.scale(1.35), run_time=0.3)
                    self.play(nd.animate.scale(1 / 1.35), run_time=0.35, rate_func=rate_functions.ease_out_back)
            else:
                self.play(Create(box), digs[r][r].animate.set_color(AMBER), ReplacementTransform(src, nd, path_arc=-0.5),
                          run_time=dur, rate_func=rate_functions.ease_in_out_cubic)
                self.sfx("click")
        diag = DashedLine(cell(0, 0) + UL * 0.3, cell(6, 6) + DR * 0.55, dash_length=0.08, stroke_color=AMBER, stroke_width=2)
        nd_more = word("…", 0.08, AMBER, MONO).move_to(cell(0, COLS, NEW_Y) + RIGHT * 0.05 + DOWN * 0.08)
        self.play(Create(diag), FadeIn(nd_more), run_time=0.5)
        # check: not guest one, not guest two, not anyone
        self.run_to(w("check", "Is") - 0.1)
        halo = glow(newbar, AMBER, 0.2, 0.3)
        self.play(FadeIn(halo), who.animate.shift(UP * 0.08), run_time=0.35)
        self.play(who.animate.shift(DOWN * 0.08), run_time=0.3, rate_func=rate_functions.ease_out_bounce)
        scan = Rectangle(width=8.8, height=0.06, fill_color=ICE, fill_opacity=0.8, stroke_width=0).move_to([-0.3, 2.95, 0])
        self.run_to(w("check", "list") - 0.2)
        self.add(scan)
        self.play(scan.animate.move_to([-0.3, -1.35, 0]), run_time=1.0, rate_func=rate_functions.ease_in_out_sine)
        self.remove(scan)
        rings = []
        times = [w("check", "first"), w("check", "second")] + [w("check", "every") + 0.2 * i for i in range(5)]
        for r, t in enumerate(times):
            rg = VGroup(Circle(radius=0.27, stroke_color=ROSE, stroke_width=3).move_to(cell(r, r)),
                        Circle(radius=0.27, stroke_color=ROSE, stroke_width=3).move_to(cell(r, r, NEW_Y)))
            rings.append(rg)
            self.run_to(t - 0.05)
            self.play(FadeIn(rg, scale=1.4), run_time=0.3 if r < 2 else 0.15)
            self.sfx("tick", note=["G5", "A5", "B5", "D6", "E6", "G6", "G6"][r], soft=r > 1)
        # reveal: a real passenger, with no room
        nm = VGroup(newbar, halo, tag, nd_more, *newd, who)
        self.run_to(w("reveal", "passenger") - 0.1)
        self.play(who.animate.scale(1.18, about_edge=DOWN), run_time=0.35)
        self.play(who.animate.scale(1 / 1.18, about_edge=DOWN), run_time=0.4, rate_func=rate_functions.ease_out_back)
        self.run_to(w("reveal", "room") - 0.25)
        self.play(frame.animate.set_stroke(width=5), nm.animate.shift(DOWN * 0.12 + LEFT * 0.25), run_time=0.25)
        self.play(nm.animate.shift(UP * 0.12 + RIGHT * 0.25), run_time=0.45, rate_func=rate_functions.ease_out_back)
        # reshuffle, twice: always someone new outside
        state = list(range(ROWS))   # state[r] = current position of original row r
        old_boxes = []
        self.run_to(w("reshuffle", "Reorder") - 0.1)
        self.play(*[FadeOut(m) for m in rings + boxes + [diag]], *[d.animate.set_color(INK) for row in digs for d in row[:COLS]], run_time=0.3)
        for n_, (perm, tw_, tf_) in enumerate(((PERM1, w("reshuffle", "list"), w("reshuffle", "trick")),
                                                (PERM2, w("reshuffle", "not") - 0.2, w("reshuffle", "manager") - 0.2))):
            self.run_to(tw_)
            new_state = [perm[state[r]] for r in range(ROWS)]
            self.play(*[m.animate.shift(UP * RDY * (new_state[r] - state[r])) for r in range(ROWS) for m in (bars[r], digs[r])],
                      run_time=0.8, rate_func=rate_functions.ease_in_out_cubic)
            self.sfx("whoosh", at=self.now() - 0.5)
            state = new_state
            self.run_to(tf_)
            nb, anims = [], []
            for r in range(ROWS):
                p = state[r]
                nb.append(RoundedRectangle(corner_radius=0.08, width=0.46, height=0.46, fill_color=AMBER, fill_opacity=0.16,
                                           stroke_color=AMBER, stroke_width=2.5).move_to(cell(p, p)))
                anims.append(Transform(newd[p], word(str(1 - NAMES[r, p]), 0.32, AMBER, MONO).move_to(cell(p, p, NEW_Y))))
                anims += [digs[r][c].animate.set_color(AMBER if c == p else INK) for c in range(COLS)]
            self.play(LaggedStart(*[Create(b) for b in nb], lag_ratio=0.08), *anims, *[FadeOut(b) for b in old_boxes], run_time=0.55)
            self.sfx("click")
            old_boxes = nb
            if n_ == 0:
                self.run_to(w("reshuffle", "outside") - 0.2)
                self.play(nm.animate.shift(LEFT * 0.12), run_time=0.2)
                self.play(nm.animate.shift(RIGHT * 0.12), run_time=0.35, rate_func=rate_functions.ease_out_back)
        self.run_to(w("reshuffle", "No") - 0.1)
        self.play(Indicate(VGroup(vdots, vdots2), color=AMBER, scale_factor=1.3), run_time=0.8)
        self.run_to(SWAP2)                     # inside the dip: back to the corridor
        self.remove(*bars, *digs, *doors, *old_boxes, *newd, vdots, vdots2, nd_more, self.new, newbar, who, tag, halo, frame)
        self.set_hotel(True)
        self.remove(*self.reception)

    # ================= finale =================
    def act_finale(self):
        who = figure(-5.3, -2.05, 1.35, AMBER)
        shd = Ellipse(width=0.84, height=0.13, fill_color=INK, fill_opacity=0.18, stroke_width=0).move_to([-5.3, -2.05, 0])
        name = word("1 0 0 1 0 1 1 …", 0.2, AMBER, MONO)
        crd = RoundedRectangle(corner_radius=0.1, width=name.width + 0.4, height=0.42, fill_color=CREAM, fill_opacity=1, stroke_width=0)
        tag = VGroup(shadow(crd, (0.02, -0.04), 0.06, 0.25), crd, name.move_to(crd)).move_to([-5.3, -0.25, 0])
        self.add(shd, who, tag)
        for k, key in ((1, "s1"), (2, "s2"), (3, "s3")):
            self.sfx("tick", at=self.T[key], note=["D6", "E6", "G6"][k - 1])
        # the crowd no hotel can hold
        rng = np.random.default_rng(5)
        n = 110
        pts = np.stack([rng.uniform(-9.5, -2.9, n), rng.uniform(-2.9, -1.2, n)], 1)
        pts = pts[np.argsort(-pts[:, 1])]
        hs = 0.35 + 0.45 * (-1.2 - pts[:, 1]) / 1.7
        keep = np.abs(pts[:, 0] + 5.3) > 0.45
        pts, hs = pts[keep], hs[keep]
        tc, ttoo = w("sizes", "Endless"), w("sizes", "Too")

        def crowd():
            t = self.t()
            k = int(len(pts) * (0.6 * ease((t - tc) / 2.0) + 0.4 * ease((t - ttoo) / 1.5)))
            g = VGroup()
            for i in range(k):
                (x, y), h = pts[i], hs[i]
                m = VMobject(fill_color=["#E58A4E", "#D9703A"][i % 2], fill_opacity=0.95, stroke_color=CREAM, stroke_width=1.6)
                m.set_points(_TPL * h + np.array([x, y, 0]))
                g.add(m)
            return g

        self.add(redraw(crowd))
        self.bring_to_front(shd, who, tag)
        self.sfx("riser", at=tc, dur=1.8)
        # countable / uncountable
        c1 = self.card(word("countable", 0.3, PANEL), pad=(0.5, 0.3)).move_to([2.4, -1.45, 0])
        c2 = self.card(word("uncountable", 0.3, AMBER), pad=(0.5, 0.3)).move_to([-5.3, 0.55, 0])
        self.win(c1, w("finale", "countable") - 0.1, None, fade=0.4)
        self.win(c2, w("finale", "uncountable") - 0.05, None, fade=0.4)
        self.sfx("tick", at=w("finale", "countable"), note="D6")
        self.sfx("tick", at=w("finale", "uncountable") + 0.2, note="G6")
        # the sign breathes on "always has room"
        self.run_to(w("finale", "room") - 0.1)
        self.play(self.vac_glow.animate.scale(1.15), run_time=0.3)
        self.play(self.vac_glow.animate.scale(1 / 1.15), run_time=0.5, rate_func=rate_functions.ease_out_back)
        # the closing line
        ta = w("finale", "everyone") + 0.6
        a1 = word("∞", 0.55, INK, "Segoe UI Symbol")
        lt = word("<", 0.45, DIM, MATH_FONT)
        a2 = word("∞", 0.95, AMBER, "Segoe UI Symbol")
        line = VGroup(a1, lt, a2).arrange(RIGHT, buff=0.35)
        g = self.card(line, pad=(1.0, 0.5)).move_to([1.2, 2.75, 0])
        self.win(self.pin(g), ta, None, fade=0.5)
        self.sfx("tick", at=ta, note="G6")
