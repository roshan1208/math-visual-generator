"""Every shuffle you've made has never happened before: 52! on green felt.

Cards are built once and moved with .animate; everything that appears or
disappears on a cue is driven by the clock (win / gate), so render chunks
starting mid-video draw exactly what a full render would.
"""
from __future__ import annotations

import math

import numpy as np

from base import *

SUIT_FONT = "Segoe UI Symbol"
SUITS = "♠♥♦♣"
RANKS = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]
CARD_RED, CARD_BLK, EDGE, BACK_C = "#D9534F", "#1B1B1F", "#CBBFAE", "#7A1F2B"
DECK_Y, DW, RW = 0.2, 1.25, 1.1          # deck centre y, deck card width, ribbon card width
SW = 0.62                                # card width inside a counting slot
ROWY = [1.75, 0.5, -0.75, -2.0]
FACT = math.factorial(52)

_rng = np.random.default_rng(52)
ORDER = [int(x) for x in _rng.permutation(52)]          # "your shuffle"
ORDER2 = [int(x) for x in np.random.default_rng(7).permutation(52)]
_i = ORDER2.index(ORDER[0]); ORDER2[0], ORDER2[_i] = ORDER2[_i], ORDER2[0]
if ORDER2[1] == ORDER[1]:
    ORDER2[1], ORDER2[2] = ORDER2[2], ORDER2[1]


def _one_riffle(seed=11) -> list[int]:
    """A brand-new (sorted) deck after one riffle shuffle: still two interleaved runs."""
    r = np.random.default_rng(seed)
    a, b = list(range(26)), list(range(26, 52))
    out = []
    while a or b:
        out.append((a if r.random() < len(a) / (len(a) + len(b)) else b).pop(0))
    return out


SORTED = list(range(52))
ORDER_ONE = _one_riffle()


# ---------------- pure helpers ----------------
def ease(x: float) -> float:
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def gate(t, a, b, c, d) -> float:
    """0 → 1 over a..b, hold, 1 → 0 over c..d."""
    if t <= a or t >= d:
        return 0.0
    return ease((t - a) / (b - a)) if t < b else (ease((d - t) / (d - c)) if t > c else 1.0)


_CARDS: dict = {}
_REF: list = []


def _build_card(idx: int) -> VGroup:
    r, s = idx % 13, idx // 13
    col = CARD_RED if s in (1, 2) else CARD_BLK
    if not _REF:
        _REF.append(glyphs("8", 40, INK, MATH_FONT).height)
    rect = RoundedRectangle(corner_radius=0.08, width=1, height=1.4, fill_color=INK, fill_opacity=1,
                            stroke_color=EDGE, stroke_width=1.2)
    rank = glyphs(RANKS[r], 40, col, MATH_FONT)
    rank.scale(0.2 / _REF[0]).move_to([-0.36, 0.52, 0])
    ss = glyphs(SUITS[s], 40, col, SUIT_FONT).scale_to_fit_height(0.17).move_to([-0.36, 0.3, 0])
    sb = glyphs(SUITS[s], 40, col, SUIT_FONT).scale_to_fit_height(0.52).move_to([0.04, -0.12, 0])
    return VGroup(shadow(rect, (0.03, -0.06), 0.09, 0.42), rect, rank, ss, sb)


def card(idx: int, w: float = 1.0) -> VGroup:
    if idx not in _CARDS:
        _CARDS[idx] = _build_card(idx)
    return _CARDS[idx].copy().scale(w)


DECK_SHADE = 1 - (1 - 0.45) ** (1 / 52)   # 52 stacked faint shadows add up to one soft deck shadow


def back(w: float = 1.0, shade: float = 0.42) -> VGroup:
    key = ("back", round(shade, 4))
    if key not in _CARDS:
        rect = RoundedRectangle(corner_radius=0.08, width=1, height=1.4, fill_color=BACK_C, fill_opacity=1,
                                stroke_color="#4A1019", stroke_width=1.2)
        inner = RoundedRectangle(corner_radius=0.05, width=0.84, height=1.24, stroke_color=AMBER, stroke_width=1.3,
                                 fill_opacity=0)
        d1 = Square(0.46, stroke_color=AMBER, stroke_width=1.3, fill_opacity=0).rotate(PI / 4)
        d2 = Square(0.26, stroke_color=AMBER, stroke_width=1.3, fill_opacity=0).rotate(PI / 4)
        _CARDS[key] = VGroup(shadow(rect, (0.03, -0.06), 0.09, shade), rect, inner, d1, d2)
    return _CARDS[key].copy().scale(w)


def stack(k: int) -> np.ndarray:
    return np.array([0.0, DECK_Y + 0.005 * k, 0.0])


def rib(i: int) -> tuple[np.ndarray, float]:
    u = (i - 25.5) / 25.5
    return np.array([5.75 * u, 0.55 - 0.75 * u * u, 0.0]), -0.30 * u


def slot_xy(n: int) -> np.ndarray:
    return np.array([-6.0 + n % 13, ROWY[n // 13], 0.0])


def big_number() -> VGroup:
    g = FACT.__format__(",").split(",")
    lines = [",".join(g[0:8]) + ",", ",".join(g[8:16]) + ",", ",".join(g[16:])]
    grp = VGroup(*[mono(s, 54, AMBER) for s in lines]).arrange(DOWN, buff=0.28)
    if grp.width > 12.6:
        grp.scale_to_fit_width(12.6)
    grp.move_to([0, 0.55, 0])
    return lit(grp, AMBER, 0.2, 0.3)


def sci(m: float, e: int, size: float, color) -> VGroup:
    base = glyphs(f"{m:.1f} × 10", size, color)
    ex = glyphs(str(e), int(size * 0.62), color).next_to(base, RIGHT, buff=0.05)
    ex.shift(UP * base.height * 0.55)
    return VGroup(base, ex)


def blob(cx, cy, r, rng) -> VMobject:
    k = 9
    th = np.linspace(0, 2 * np.pi, k, endpoint=False)
    rr = r * (0.7 + 0.5 * rng.random(k))
    pts = np.stack([cx + rr * np.cos(th), cy + rr * np.sin(th), np.zeros(k)], 1)
    m = VMobject(fill_color="#3E8F5C", fill_opacity=1, stroke_width=0)
    m.set_points_smoothly(np.vstack([pts, pts[:1]]))
    return m


def check_mark(x, y, color=ICE) -> VMobject:
    return VMobject(stroke_color=color, stroke_width=7, fill_opacity=0).set_points_as_corners(
        [[x - 0.17, y, 0], [x - 0.05, y - 0.13, 0], [x + 0.2, y + 0.15, 0]])


def cross(x, y, color=ROSE) -> VGroup:
    return VGroup(Line([x - 0.15, y - 0.15, 0], [x + 0.15, y + 0.15, 0], color=color, stroke_width=7),
                  Line([x - 0.15, y + 0.15, 0], [x + 0.15, y - 0.15, 0], color=color, stroke_width=7))


def it(s: str, size: float, color=INK) -> Mobject:
    m = mt(f"<i>{s}</i>", size, color)
    return lit(m, color, 0.18, 0.28) if color == AMBER else m   # gold lines carry light


class CardShuffle(BaseScene):
    """v2: the story-first cut. Every time below is a cue() word or derived from one."""

    def construct(self):
        self.init_stage()
        self.camera_plan()
        self.cards: list[Mobject] = []
        self.act_hook()
        self.act_count()
        self.act_why()
        self.act_five()
        self.act_all()
        self.act_name()
        self.act_everyone()
        self.act_fraction()
        self.act_bigger()
        self.act_still()
        self.act_repeat()
        self.act_catch()
        self.act_finale()
        self.finish_stage()

    # ================= section boundaries (transition windows) =================
    @property
    def T(self):
        if not hasattr(self, "_T"):
            self._T = {
                "wipe1": (speech_end("everyone") + cue("fraction", "Sounds")) / 2 - 0.45,
                "iris": (speech_end("bigger") + cue("still", "Still")) / 2 - 0.4,
                "wipe2": (speech_end("repeat") + cue("catch", "One")) / 2 - 0.45,
            }
            self._T["E_end"] = self._T["wipe1"] + 0.45
            self._T["B_end"] = self._T["iris"] + 0.4
            self._T["R_end"] = self._T["wipe2"] + 0.45
        return self._T

    # ================= camera & hits =================
    def camera_plan(self):
        deck = np.array([0.0, DECK_Y, 0.0])
        T = self.T
        self.shot(0.0, deck, 1.6, dur=0.01)
        self.shot(0.0, deck, 2.4, dur=2.0, rate=rate_functions.ease_out_sine)       # opening push-in
        self.wide(cue("hook", "order") - 0.1, dur=1.0)                                 # ribbon spreads
        self.shot(cue("guess", "People"), (0, 0.2), 1.12, dur=4.0, rate=rate_functions.ease_in_out_sine)
        self.wide(cue("guess", "Surely") - 0.3, dur=1.0)
        self.shot(cue("wonder", "Think"), (0, 0.45), 1.3, dur=5.0, rate=rate_functions.ease_in_out_sine)
        self.wide(cue("wonder", "A", 1) - 0.4, dur=1.0)
        self.hit(cue("answer", "never"), (0, 0.55), AMBER, 1.0, sfx="impact")         # the music arrives
        self.shot(cue("count", "top") - 0.2, (-3.6, 2.0), 1.7, dur=1.2)               # the first slots
        self.wide(speech_end("count") + 0.2, dur=1.0)
        self.shot(cue("five", "Third") - 0.3, (-3.2, 1.6), 1.5, dur=0.8)
        self.wide(cue("all", "Keep"), dur=1.6)                                         # cards fill the board
        self.hit(cue("all", "sixty-eight"), (0, 0.55), AMBER, 1.1)                    # 52! slams in
        self.shot(cue("all", "digits") + 1.2, (0, 0.3), 1.22, dur=5.5, rate=rate_functions.ease_in_out_sine)
        E = np.array([-4.0, 0.7, 0.0])
        t_e = cue("name", "feel") + 0.6
        self.shot(t_e, E + DOWN * 0.5, 1.45, dur=0.01)
        self.shot(t_e, E + DOWN * 0.5 + RIGHT * 0.15, 1.6, dur=2.6, rate=rate_functions.ease_out_sine)
        self.wide(cue("everyone", "Big") - 1.3, dur=1.2)
        self.transition(T["wipe1"], "wipe", dur=0.9, sfx="flick")                     # Earth → the bar
        self.shot(cue("fraction", "Less") - 0.2, (-3.4, 0.6), 1.9, dur=1.0)           # into the lens
        for k in (1, 2, 3):
            self.punch(cue("fraction", "trillionth", k), 0.05)
        self.wide(cue("fraction", "them") - 0.2, dur=0.9)
        self.shot(cue("bigger", "Okay"), (2.0, 0.5), 1.45, dur=T["B_end"] - cue("bigger", "Okay") - 0.5,
                  rate=rate_functions.ease_in_out_sine)                                # slow drift over the stars
        self.hit(cue("bigger", "bigger", 1), (0, 0.3), ICE, 0.8, sparks=False, punch=False)
        self.transition(T["iris"], "iris", dur=0.8, at=(0, 0.5))                      # stars close, the bar opens
        self.wide(T["B_end"], dur=0.01)
        self.hit(cue("still", "Still"), (0, 0.5), AMBER, 0.85)
        self.shot(cue("repeat", "Even"), (-4.4, 0.6), 2.2, dur=0.9)                   # first two cards up close
        self.wide(cue("repeat", "since") - 0.4, dur=1.1)
        self.transition(T["wipe2"], "wipe", dur=0.9, sfx="flick")                     # hides the cut to the deck
        self.shot(T["R_end"], deck, 2.0, dur=0.01)
        self.hit(cue("catch", "catch"), deck, AMBER, 0.6, sparks=False)
        self.wide(cue("catch", "brand") - 0.2, dur=0.9)
        self.shot(cue("catch", "seven") - 0.5, (1.7, 0.3), 1.8, dur=0.6)              # deck + riffle counter
        self.wide(cue("finale", "every") - 0.1, dur=0.9)
        self.hit(cue("finale", "history"), deck + UP * 0.2, AMBER, 0.6, ring=False, punch=False)
        self.shot(cue("finale", "You") - 0.2, deck, 1.6, dur=3.0)                     # back to the opening frame

    # ================= clock-driven helpers =================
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

    def shade(self, a, b, c, d, amax, color="#03100A") -> Rectangle:
        r = Rectangle(width=40, height=24, fill_color=color, fill_opacity=0, stroke_width=0)
        r.add_updater(lambda m: m.set_fill(opacity=amax * gate(self.t(), a, b, c, d)))
        self.add(r)
        return r

    def line(self, s, y, size, color, t_in, t_out, x=0.0, fade=0.3):
        return self.win(self.pin(mono(s, size, color).move_to([x, y, 0])), t_in, t_out, fade)

    # ================= card moves =================
    def riffle(self, backs, split=0.45, merge=0.6, sx=1.0):
        self.sfx("riffle", dur=split + merge)
        L, R = backs[:26], backs[26:]
        a = [b.animate.move_to([-sx, DECK_Y + 0.005 * j, 0]).rotate(0.12) for j, b in enumerate(L)]
        a += [b.animate.move_to([sx, DECK_Y + 0.005 * j, 0]).rotate(-0.12) for j, b in enumerate(R)]
        self.play(*a, run_time=split)
        order = [x for pair in zip(L, R) for x in pair]
        rot = {id(b): 0.12 for b in L} | {id(b): -0.12 for b in R}
        m = [b.animate.move_to(stack(k)).rotate(-rot[id(b)]) for k, b in enumerate(order)]
        self.play(LaggedStart(*m, lag_ratio=0.03, run_time=merge))

    def spread(self, backs, move=1.0, flip=0.5, order=ORDER):
        faces, anims = [], []
        for i, b in enumerate(backs):
            p, ang = rib(i)
            anims.append(b.animate.move_to(p).rotate(ang).scale(RW / DW))
            faces.append(card(order[i], RW).rotate(ang).move_to(p))
        self.sfx("flick")
        self.play(LaggedStart(*anims, lag_ratio=0.02, run_time=move))
        self.play(LaggedStart(*[FadeIn(f) for f in faces], lag_ratio=0.02),
                  LaggedStart(*[FadeOut(b) for b in backs], lag_ratio=0.02), run_time=flip)
        return faces

    def gather(self, faces, fade=0.3, move=0.6):
        backs = []
        for i in range(52):
            p, ang = rib(i)
            backs.append(back(RW, DECK_SHADE).rotate(ang).move_to(p))
        self.play(LaggedStart(*[FadeIn(b) for b in backs], lag_ratio=0.01),
                  LaggedStart(*[FadeOut(f) for f in faces], lag_ratio=0.01), run_time=fade)
        m = [b.animate.rotate(-rib(i)[1]).scale(DW / RW).move_to(stack(i)) for i, b in enumerate(backs)]
        self.play(LaggedStart(*m, lag_ratio=0.02, run_time=move))
        return backs

    # ================= hook, guess, wonder, answer =================
    def act_hook(self):
        backs = [back(DW, DECK_SHADE).move_to(stack(k)) for k in range(52)]
        self.add(*backs)
        self.run_to(cue("hook", "shuffle") - 0.1)
        self.riffle(backs)
        self.run_to(cue("hook", "order") - 0.1)
        faces = self.spread(backs)
        tq, t_end = cue("hook", "has"), cue("answer", "Here's") - 0.3
        self.win(self.pin(it("ever been in this order before?", 46, INK).move_to([0, 2.75, 0])), tq - 0.1, t_end)
        self.sfx("tick", at=tq, note="E6")
        # guess: five centuries of card players
        t5, tb = cue("guess", "five"), cue("guess", "Billions")
        X0, X1, BY = -5.0, 5.0, -2.05
        tl = cue("guess", "Surely") - 0.3
        self.win(Rectangle(width=10, height=0.12, fill_color="#123528", fill_opacity=1, stroke_color=AXIS, stroke_width=1.2)
                 .move_to([0, BY, 0]), t5 - 0.3, tl)
        self.win(mono("1400s", 24, DIM).move_to([X0 + 0.4, BY - 0.36, 0]), t5 - 0.3, tl)
        self.win(mono("today", 24, DIM).move_to([X1 - 0.4, BY - 0.36, 0]), t5 - 0.3, tl)

        def years():
            t = self.t()
            p = ease((t - t5) / 1.8)
            a = gate(t, t5 - 0.1, t5 + 0.1, tl, tl + 0.35)
            if a <= 0 or p <= 0:
                return VGroup()
            return Rectangle(width=10 * p, height=0.12, fill_color=AMBER, fill_opacity=a, stroke_width=0).move_to([X0 + 5 * p, BY, 0])

        self.add(redraw(years))
        for k, (wd, lab, x) in enumerate((("casino", "casinos", -4.0), ("kitchen", "kitchen tables", 0.0), ("game", "game nights", 4.0))):
            t = cue("guess", wd)
            self.win(mt(lab, 34, INK).move_to([x, -1.35, 0]), t - 0.1, tl)
            self.sfx("flick", at=t)
        # "surely every order has come up": decks pile up across the felt
        ts = cue("guess", "Surely")
        rng = np.random.default_rng(8)
        N = 260
        P = np.stack([rng.uniform(-6.8, 6.8, N), rng.uniform(-3.4, -1.0, N)], 1)
        rect_pts = Rectangle(width=0.16, height=0.22).points

        def piles():
            t = self.t()
            a = gate(t, ts, ts + 0.3, cue("wonder", "How") - 0.2, cue("wonder", "How") + 0.4)
            k = int(N * ease((t - ts) / 3.6))
            g = VGroup()
            if a <= 0 or k <= 0:
                return g
            m = VMobject(fill_color=BACK_C, fill_opacity=0.95 * a, stroke_color=AMBER, stroke_width=0.8, stroke_opacity=0.6 * a)
            m.set_points(np.concatenate([rect_pts + np.array([x, y, 0]) for x, y in P[:k]]))
            g.add(m)
            return g

        self.add(redraw(piles))
        for k in range(8):
            self.sfx("flick", at=ts + 0.4 * k)
        # wonder (silent): the room dims, cards trade places, the guesses
        tw = cue("wonder", "Think")
        self.shade(tw - 0.2, tw + 0.6, cue("answer", "never") - 0.6, cue("answer", "never"), 0.42)
        th = cue("wonder", "How")
        swaps = [(3, 40), (17, 29), (8, 46), (22, 33)]
        for k, (i, j) in enumerate(swaps):
            self.run_to(th + 0.25 + 0.9 * k)
            pi, ai = rib(i)
            pj, aj = rib(j)
            self.play(faces[i].animate(path_arc=0.8).move_to(pj).rotate(aj - ai),
                      faces[j].animate(path_arc=0.8).move_to(pi).rotate(ai - aj), run_time=0.7)
            faces[i], faces[j] = faces[j], faces[i]
            self.sfx("flick")
        for wd, k, x in (("million", 1, -2.6), ("billion", 1, 2.6)):
            t = cue("wonder", wd)
            self.line(f"a {wd}?", 1.85, 44, ICE, t - 0.15, cue("answer", "never") - 0.4, x=x)
            self.sfx("tick", at=t, note="G5")
        # the answer
        tn = cue("answer", "never")
        self.win(self.pin(it("never existed before", 56, AMBER).move_to([0, 2.75, 0])), tn - 0.2, cue("count", "To") - 0.2)
        for w_, (wd, lab, x) in enumerate((("casino", "any casino", -4.2), ("game", "any game", 0.0), ("history", "all of history", 4.2))):
            t = cue("answer", wd)
            m = mt(lab, 42, INK).move_to([x, -1.95, 0])
            t_off = cue("count", "To") - 0.2
            self.win(m, t - 0.25, t_off)
            self.win(Line(m.get_left() + LEFT * 0.12, m.get_right() + RIGHT * 0.12, color=ROSE, stroke_width=5),
                     t + 0.35, t_off, fade=0.2)
            self.sfx("flick", at=t + 0.35)
        self.run_to(cue("count", "To") - 0.3)
        self.play(FadeOut(VGroup(*faces)), run_time=0.5)

    # ================= counting =================
    def cycler(self, n: int, t1: float):
        xy = slot_xy(n)
        t0 = self.now()

        def fn():
            t = self.t()
            idx = ORDER[n] if t >= t1 else (int(t * 14) * 17 + 3 * n) % 52
            return card(idx, SW).move_to(xy)

        box = redraw(fn)
        ring = RoundedRectangle(corner_radius=0.07, width=SW + 0.1, height=SW * 1.4 + 0.1, stroke_color=AMBER,
                                stroke_width=3.5, fill_opacity=0).move_to(xy)
        self.win(ring, t0, t1 + 0.3)
        self.add(box)
        self.run_to(t1)
        box.clear_updaters()
        self.remove(box)
        c = card(ORDER[n], SW).move_to(xy)
        self.add(c)
        self.cards.append(c)
        self.sfx("flick")

    def act_count(self):
        slot_t = DashedVMobject(RoundedRectangle(corner_radius=0.07, width=SW + 0.04, height=SW * 1.4 + 0.04,
                                                 stroke_color=DIM, stroke_width=2.2, fill_opacity=0), num_dashes=14)
        self.slots = VGroup(*[slot_t.copy().move_to(slot_xy(n)) for n in range(52)])
        self.run_to(cue("count", "To") - 0.25)
        self.play(LaggedStart(*[FadeIn(s) for s in self.slots], lag_ratio=0.02, run_time=1.0))
        self.t_board_end = cue("all", "sixty-eight") + 0.3
        self.run_to(cue("count", "top"))
        t52 = cue("count", "fifty-two") + 0.4
        t51 = cue("count", "fifty-one")
        self.win(mono("52", 24, DIM).move_to(slot_xy(0) + DOWN * 0.62), t52 - 0.1, self.t_board_end)
        self.line("52", 3.3, 48, INK, t52, cue("why", "That's") - 0.1)
        self.win(mono("51", 24, DIM).move_to(slot_xy(1) + DOWN * 0.62), t51 + 0.4, self.t_board_end)
        self.cycler(0, t52 + 0.4)
        self.run_to(cue("count", "second") - 0.1)
        self.cycler(1, t51 + 0.6)

    def act_why(self):
        """Not 52 + 51: every first card opens 51 branches. A tree of 52 × 51 = 2,652 leaves."""
        t0, t1 = cue("why", "That's"), speech_end("why") + 0.3
        self.shade(t0 + 0.6, t0 + 1.2, t1 - 0.3, t1 + 0.2, 0.86)
        self.line("52 + 51 ?", 3.3, 48, INK, t0, cue("why", "Every") - 0.2)
        tp = cue("why", "plus")
        self.win(self.pin(Line([-1.25, 3.3, 0], [1.25, 3.3, 0], color=ROSE, stroke_width=5)), tp + 0.3, cue("why", "Every") - 0.2, fade=0.15)
        self.sfx("tick", at=tp + 0.3, note="D5")
        R0 = np.array([-6.0, 0.35, 0])
        X1, X2 = -3.4, 1.2
        y1 = 2.45 - 4.3 * np.arange(52) / 51
        j = (np.arange(51) - 25) / 25
        L2a = np.repeat(np.stack([np.full(52, X1), y1, np.zeros(52)], 1), 51, axis=0)
        L2b = np.stack([np.full(52 * 51, X2), (y1[:, None] + 0.34 * j[None, :]).ravel(), np.zeros(52 * 51)], 1)
        L1a = np.repeat(R0[None, :], 52, axis=0)
        L1b = np.stack([np.full(52, X1), y1, np.zeros(52)], 1)
        te, tb, tm = cue("why", "Every"), cue("why", "opens"), cue("why", "multiply")

        def tree():
            t = self.t()
            a = gate(t, te - 0.3, te, t1 - 0.4, t1)
            g = VGroup()
            if a <= 0:
                return g
            p1 = ease((t - te) / 0.8)
            p2 = ease((t - tb) / 1.8)
            hot = ease((t - tm) / 0.6)
            if p1 > 0:
                g.add(segments(L1a, L1a + (L1b - L1a) * p1, stroke_color=INK, stroke_width=1.6, stroke_opacity=0.8 * a))
            if p2 > 0:
                col = interpolate_color(ManimColor(ICE), ManimColor(AMBER), hot)
                g.add(segments(L2a, L2a + (L2b - L2a) * p2, stroke_color=col, stroke_width=0.7, stroke_opacity=(0.35 + 0.3 * hot) * a))
            g.add(Dot(R0, radius=0.09, color=AMBER).set_opacity(a))
            if p1 > 0.99:
                m = VMobject(fill_color=INK, fill_opacity=a, stroke_width=0)
                m.set_points(np.concatenate([Circle(radius=0.035, num_components=5).move_to(p).points for p in L1b]))
                g.add(m)
            return g

        self.add(redraw(tree))
        self.win(mono("1st card: 52", 26, INK).move_to([X1, 2.95, 0]), te, t1 - 0.3)
        self.win(mono("2nd card: 51 each", 26, ICE).move_to([X2, 2.95, 0]), tb, t1 - 0.3)
        for k in range(6):
            self.sfx("tick", at=tb + 0.3 * k, note=["D6", "E6", "G6"][k % 3], soft=True)
        tx = cue("why", "Fifty-two", 2)
        self.line("52 × 51", 1.2, 56, INK, tx - 0.1, t1, x=4.6)
        tw = cue("why", "thousand")
        self.win(self.pin(lit(mono("= 2,652", 60, AMBER).move_to([4.6, 0.1, 0]), AMBER, 0.2, 0.3)), tw - 0.2, t1)
        self.sfx("chime", at=tw, note="E6")
        self.win(it("for just two cards", 32, DIM).move_to([4.6, -0.9, 0]), cue("why", "For") - 0.1, t1)
        self.run_to(t1)

    def act_five(self):
        tend = cue("all", "Keep") - 0.1
        steps = [(cue("five", "fifty"), 2, "50"), (cue("five", "forty-nine"), 3, "49"), (cue("five", "fifth"), 4, "48")]
        self.line("52 × 51", 3.3, 44, INK, speech_end("why") + 0.3, steps[0][0] - 0.05)
        hud = ["52 × 51 × 50", "52 × 51 × 50 × 49", "52 × 51 × 50 × 49 × 48"]
        for k, (t, n, lab) in enumerate(steps):
            self.run_to(t - 0.35)
            c = card(ORDER[n], SW).move_to(slot_xy(n))
            self.cards.append(c)
            self.play(FadeIn(c, shift=DOWN * 0.6), run_time=0.35)
            self.sfx("flick")
            self.win(mono(lab, 24, DIM).move_to(slot_xy(n) + DOWN * 0.62), t - 0.1, self.t_board_end)
            self.line(hud[k], 3.3, 44, INK, t - 0.05, steps[k + 1][0] - 0.05 if k < 2 else tend)
        t3 = cue("five", "three")
        self.line("= 311,875,200", 2.6, 40, AMBER, t3, tend)
        self.sfx("chime", at=t3, note="G5")

    # ================= 52! =================
    def act_all(self):
        tk, t68 = cue("all", "Keep"), cue("all", "sixty-eight")
        self.run_to(tk)
        rest = [card(ORDER[n], SW).move_to(slot_xy(n)) for n in range(5, 52)]
        self.cards += rest
        self.line("52 × 51 × 50 × … × 3 × 2 × 1", 3.3, 40, INK, tk + 0.1, t68 - 0.3)

        def digits():
            t = self.t()
            if not tk + 0.5 <= t < t68 - 0.3:
                return VGroup()
            k = int(9 + 59 * ease((t - tk - 0.5) / (t68 - tk - 1.2)))
            return glyphs(f"{k} digits", 40, AMBER).move_to([0, 2.6, 0])

        self.add(redraw(digits))
        t0 = self.now()
        for i in range(0, 47, 3):
            self.sfx("flick", at=t0 + i * 0.06 + 0.2)
        self.play(LaggedStart(*[FadeIn(c, shift=DOWN * 0.7) for c in rest], lag_ratio=0.1, run_time=3.0))
        self.run_to(t68)
        self.shade(t68, t68 + 0.4, t68 + 1.6, t68 + 2.3, 0.88)
        num = big_number()
        self.num = num
        self.sfx("thud")
        self.sfx("chime", note="D6")
        self.win(mt("52!  =", 46, DIM).move_to([0, 2.65, 0]), t68 + 0.2, cue("name", "Mathematicians") + 1.5)
        self.win(mono("68 digits", 34, ICE).move_to([0, -1.55, 0]), t68 + 0.6, cue("name", "Fifty-two") - 0.35)
        self.play(FadeIn(num, scale=1.35), run_time=0.45)
        self.board = VGroup(self.slots, *self.cards)

    def act_name(self):
        self.run_to(cue("all", "digits") + 1.4)
        self.play(FadeOut(self.board), run_time=0.7)
        tf = cue("name", "Fifty-two")
        self.win(it("fifty-two factorial", 36, ICE).move_to([0, -1.55, 0]), tf - 0.1, cue("name", "eighty") - 0.3)
        self.run_to(cue("name", "eighty"))
        name = it("eighty unvigintillion", 40, INK).move_to([0, -1.6, 0])
        self.play(FadeIn(name, shift=UP * 0.15), run_time=0.5)
        self.run_to(cue("name", "nobody"))
        self.play(Wiggle(name, n_wiggles=3, rotation_angle=0.05 * TAU), run_time=0.55)
        self.play(FadeOut(name), run_time=0.4)
        self.run_to(cue("name", "feel"))
        self.play(FadeOut(self.num), run_time=0.6)

    # ================= everyone =================
    def act_everyone(self):
        rng = np.random.default_rng(5)
        E = np.array([-4.0, 0.7, 0.0])
        R = 1.75
        tE = self.T["E_end"]
        disc = Circle(radius=R, fill_color="#16506B", fill_opacity=1, stroke_color=ICE, stroke_width=3).move_to(E)
        lands = VGroup(*[blob(E[0] + 0.62 * R * math.cos(a), E[1] + 0.62 * R * math.sin(a), 0.28 + 0.18 * rng.random(), rng)
                         for a in np.linspace(0.4, 6.68, 5, endpoint=False)])
        pts = []
        while len(pts) < 140:
            p = rng.uniform(-R, R, 2)
            if np.hypot(*p) < R * 0.96:
                pts.append(p)
        pop = VGroup(*[Dot([E[0] + x, E[1] + y, 0], radius=0.022, color="#E9E0C8") for x, y in pts])
        self.win(VGroup(glow(disc, ICE, 0.35, 0.3), disc, lands, pop), cue("name", "feel") + 0.55, tE, fade=0.5)
        ts = cue("everyone", "shuffling")

        def sparkles():
            t = self.t()
            a = gate(t, ts - 0.2, ts + 0.4, tE - 0.6, tE)
            if a <= 0:
                return VGroup()
            r = np.random.default_rng(int(t * 12))
            g = VGroup()
            for _ in range(26):
                x, y = pts[r.integers(len(pts))]
                p = [E[0] + x, E[1] + y, 0]
                g.add(Dot(p, radius=0.11, color="#4A4220"), Dot(p, radius=0.045, color=AMBER))
            return g.set_opacity(a)

        self.add(redraw(sparkles))
        self.win(it("every sparkle: one shuffle", 28, DIM).move_to([E[0], E[1] - R - 0.3, 0]), ts, tE)
        t_bb = cue("everyone", "Big")
        t_end = cue("everyone", "billion", 3) + 0.6
        X0, X1, BY = -5.5, 5.5, -1.95
        self.win(Rectangle(width=11, height=0.16, fill_color="#123528", fill_opacity=1, stroke_color=AXIS, stroke_width=1.5)
                 .move_to([0, BY, 0]), t_bb - 0.5, tE)
        self.win(mono("Big Bang", 24, DIM).move_to([X0 + 0.7, BY - 0.42, 0]), t_bb - 0.5, tE)
        self.win(mono("now", 24, DIM).move_to([X1 - 0.3, BY - 0.42, 0]), t_bb - 0.5, tE)
        self.win(it("13.8 billion years", 30, INK).move_to([0, BY + 0.45, 0]), t_bb - 0.5, tE)

        def fill():
            t = self.t()
            p = ease((t - t_bb) / (t_end - t_bb))
            a = gate(t, t_bb - 0.5, t_bb - 0.2, tE - 0.4, tE)
            if a <= 0 or p <= 0:
                return VGroup()
            r = Rectangle(width=11 * p, height=0.16, fill_color=AMBER, fill_opacity=a, stroke_width=0)
            return VGroup(r.move_to([X0 + 5.5 * p, BY, 0]), Dot([X0 + 11 * p, BY, 0], radius=0.14, color=AMBER).set_opacity(a))

        self.add(redraw(fill))

        def counter():
            t = self.t()
            a = gate(t, t_bb, t_bb + 0.3, tE - 0.4, tE)
            if a <= 0:
                return VGroup()
            L = 3 + 24.544 * ease((t - t_bb) / (t_end - t_bb))
            e = int(L)
            g = VGroup(glyphs(f"{int(10 ** L):,}", 64, AMBER)) if e < 6 else sci(10 ** (L - e), e, 64, AMBER)
            return g.move_to([3.0, 1.35, 0]).set_opacity(a)

        self.add(redraw(counter))
        self.win(it("shuffles", 38, INK).move_to([3.0, 0.45, 0]), t_bb + 0.3, tE)
        self.sfx("chime", at=t_end, note="E6")
        self.run_to(tE)

    # ================= fraction =================
    def bar_group(self) -> VGroup:
        rect = Rectangle(width=11.5, height=0.9, fill_color="#3D3519", fill_opacity=1, stroke_color=AMBER, stroke_width=4)
        rect = VGroup(glow(rect.copy().set_fill(opacity=0), AMBER, 0.22, 0.25), rect)
        lab = self.pin(mt("all 8 × 10<sup>67</sup> orders", 40, INK).move_to([0, 1.5, 0]))
        return VGroup(rect.move_to([0, 0.5, 0]), lab)

    def act_fraction(self):
        tF = cue("bigger", "Okay") - 0.4
        self.win(self.bar_group(), self.T["E_end"], tF)
        C = np.array([-5.75, 0.5, 0.0])
        lens = VGroup(
            Circle(radius=0.95, fill_color="#0A2219", fill_opacity=1, stroke_color=ICE, stroke_width=6),
            Sector(radius=0.92, angle=PI, start_angle=-PI / 2, fill_color="#4D4420", fill_opacity=1, stroke_width=0),
            Line([0, -0.92, 0], [0, 0.92, 0], color=AMBER, stroke_width=5),
            Line([-0.67, -0.67, 0], [-1.3, -1.3, 0], color=ICE, stroke_width=9),
        ).move_to(C)
        lens[0].move_to(C)
        tn = cue("fraction", "nothing")
        self.win(it("nothing", 56, AMBER).move_to([0, -1.6, 0]), tn - 0.1, cue("fraction", "Less") - 0.2)
        self.sfx("chime", at=tn, note="D6")
        self.win(lens, cue("fraction", "Less") - 0.2, tF)
        steps = [(cue("fraction", "trillionth", 1), 12), (cue("fraction", "trillionth", 2), 24), (cue("fraction", "trillionth", 3), 36)]
        for k, (t, e) in enumerate(steps):
            t_out = steps[k + 1][0] if k < 2 else tF
            self.win(mt(f"×10<sup>{e}</sup>", 40, ICE).move_to([-5.75, 2.05, 0]), t - 0.05, t_out, fade=0.15)
            self.sfx("tick", at=t, note=["G5", "B5", "D6"][k])
            self.timeline_flash(lens[0].copy().move_to(C), t)
        th = cue("fraction", "them")
        self.win(mt("one part in 10<sup>36</sup>... still nothing", 34, DIM).move_to([0, -0.6, 0]), th - 0.3, tF)
        self.run_to(tF)

    def timeline_flash(self, ring, t):
        ring.set_fill(opacity=0).set_stroke(ICE, 4)
        base = ring.copy()

        def upd(m):
            a = (self.t() - t) / 0.5
            if 0 <= a <= 1:
                m.become(base.copy().scale(1 + 0.3 * ease(a)).set_stroke(opacity=1 - a))
            else:
                m.set_stroke(opacity=0)

        ring.add_updater(upd)
        self.add(ring)

    # ================= bigger =================
    def act_bigger(self):
        tO, tB = cue("bigger", "Okay"), self.T["B_end"]
        self.shade(tO - 0.3, tO + 0.3, tB - 0.45, tB, 0.6)
        rng = np.random.default_rng(3)
        stars = VGroup(*[Dot([rng.uniform(-7, 7), rng.uniform(-3.8, 3.6), 0], radius=rng.uniform(0.008, 0.028),
                             color=interpolate_color(ManimColor("#2A4A3D"), ManimColor(INK), float(rng.uniform(0.3, 1))))
                         for _ in range(320)])
        self.win(stars, tO, tB - 0.1, fade=0.4)
        S = np.array([3.7, 0.6, 0.0])
        t_star = cue("bigger", "star")
        sun = Dot(S, radius=0.14, color=AMBER)
        self.win(VGroup(glow(sun, AMBER, 0.45, 0.45), sun), t_star, tB - 0.1)
        radii = [0.6, 1.05, 1.5]
        t_pl = cue("bigger", "planets")
        self.win(VGroup(*[Circle(radius=r, stroke_color=AXIS, stroke_width=1.5, fill_opacity=0).move_to(S) for r in radii]), t_pl, tB - 0.1)

        def planets():
            a = gate(self.t(), t_pl, t_pl + 0.5, tB - 0.5, tB)
            if a <= 0:
                return VGroup()
            t = self.t()
            g = VGroup()
            for r, w_, c in zip(radii, (1.3, 0.8, 0.5), (ICE, ROSE, LIME)):
                g.add(Dot(S + r * np.array([math.cos(w_ * t + r * 3), math.sin(w_ * t + r * 3), 0]), radius=0.09, color=c))
            return g.set_opacity(a)

        self.add(redraw(planets))
        X = -6.6
        rows = [("~10<sup>23</sup> stars", 2.4, t_star), ("× 10<sup>9</sup> planets", 1.5, t_pl),
                ("× 8 × 10<sup>9</sup> people", 0.6, cue("bigger", "people")),
                ("× 4.4 × 10<sup>17</sup> seconds", -0.3, cue("bigger", "second"))]
        for s, y, t in rows:
            self.win(self.pin(mt(s, 40, INK).move_to([X, y, 0], aligned_edge=LEFT)), t, tB - 0.4)
            self.sfx("tick", at=t, note="G5")
        t_r = cue("bigger", "Bang") + 0.5
        self.win(self.pin(Line([X, -0.85, 0], [-1.2, -0.85, 0], color=DIM, stroke_width=2)), t_r, tB - 0.4)
        self.win(self.pin(mt("≈ 3.5 × 10<sup>59</sup> shuffles", 46, AMBER).move_to([X, -1.55, 0], aligned_edge=LEFT)), t_r, tB - 0.4)
        self.sfx("chime", at=t_r, note="E6")
        self.run_to(tB)

    # ================= still =================
    def act_still(self):
        t0, tS = cue("still", "Still"), cue("repeat", "So") - 0.2
        bar = self.bar_group()
        self.win(bar, t0 - 0.3, tS)
        self.timeline_flash(bar[0][1].copy(), t0)
        t1 = cue("still", "one")
        self.win(lit(mono("< 1 in 100,000,000", 62, AMBER).move_to([0, -0.9, 0]), AMBER, 0.2, 0.3), t1 - 0.2, tS)
        self.sfx("chime", at=t1, note="G5")
        self.win(mt("3.5 × 10<sup>59</sup>  ÷  8 × 10<sup>67</sup>", 32, DIM).move_to([0, -1.95, 0]), t1 + 0.6, tS)
        self.run_to(tS)

    # ================= repeat =================
    def act_repeat(self):
        RA, RB, CW = 1.45, -0.2, 0.98
        xs = [-5.88 + CW * i for i in range(13)]
        A = [card(ORDER[i], 0.78).move_to([xs[i], RA, 0]) for i in range(13)]
        B = [card(ORDER2[i], 0.78).move_to([xs[i], RB, 0]) for i in range(13)]
        tR = self.T["R_end"]
        self.run_to(cue("repeat", "So"))
        self.play(LaggedStart(*[FadeIn(c, shift=DOWN * 0.4) for c in A], lag_ratio=0.06),
                  LaggedStart(*[FadeIn(c, shift=UP * 0.4) for c in B], lag_ratio=0.06), run_time=1.3)
        self.win(it("two shuffles in history: the same order?", 36, DIM).move_to([0, 2.85, 0]), cue("repeat", "repeated"), tR - 0.5)
        self.run_to(cue("repeat", "Even") + 0.2)
        MY = (RA + RB) / 2
        ok = lit(check_mark(xs[0], MY), ICE, 0.15, 0.4)
        self.sfx("tick", note="B5")
        self.play(Create(ok), run_time=0.35)
        self.run_to(cue("repeat", "Earth"))
        x2 = cross(xs[1], MY)
        self.sfx("flick")
        self.play(Create(x2), run_time=0.3)
        self.run_to(cue("repeat", "since") - 0.2)
        rest = [cross(xs[i], MY) for i in range(2, 13)]
        t0 = self.now()
        for i in range(0, 11, 2):
            self.sfx("flick", at=t0 + i * 0.07)
        self.play(LaggedStart(*[Create(c) for c in rest], lag_ratio=0.12, run_time=1.2))
        self.win(mt("chance that any two shuffles in history ever matched:", 32, INK).move_to([0, -1.4, 0]),
                 cue("repeat", "chance") - 0.2, tR - 0.5)
        self.win(lit(mono("< 1 in 10 trillion", 58, AMBER).move_to([0, -2.35, 0]), AMBER, 0.2, 0.3), cue("repeat", "less"), tR - 0.5)
        self.sfx("chime", at=cue("repeat", "ten"), note="D6")
        self.run_to(tR - 0.6)
        self.play(FadeOut(VGroup(*A, *B, ok, x2, *rest)), run_time=0.5)

    # ================= the catch: a real shuffle =================
    def act_catch(self):
        self.run_to(self.T["R_end"])
        backs = [back(DW, DECK_SHADE).move_to(stack(k)) for k in range(52)]
        self.add(*backs)
        self.sfx("thud", at=self.now() + 0.2)
        # a brand-new deck: every card in order
        self.run_to(cue("catch", "brand") - 0.2)
        faces = self.spread(backs, 0.8, 0.45, order=SORTED)
        self.win(it("a brand-new deck", 36, DIM).move_to([0, 2.7, 0]), cue("catch", "brand"), cue("catch", "shuffled") - 0.1)
        # shuffled once: still two neat runs, one inside the other
        self.run_to(cue("catch", "shuffled") - 0.2)
        backs = self.gather(faces, 0.25, 0.5)
        self.riffle(backs, 0.3, 0.4)
        faces = self.spread(backs, 0.7, 0.4, order=ORDER_ONE)
        tm = cue("catch", "mostly")

        def runs():
            t = self.t()
            a = gate(t, tm - 0.2, tm + 0.3, cue("catch", "seven") - 0.9, cue("catch", "seven") - 0.5)
            g = VGroup()
            if a <= 0:
                return g
            for i, c in enumerate(ORDER_ONE):
                p, _ = rib(i)
                g.add(Dot(p + DOWN * 0.95, radius=0.06, color=AMBER if c < 26 else ICE).set_opacity(a))
            return g

        self.add(redraw(runs))
        self.win(it("still mostly in order", 40, AMBER).move_to([0, 2.7, 0]), tm - 0.1, cue("catch", "seven") - 0.5)
        self.sfx("tick", at=tm, note="G5")
        # seven riffles
        t7 = cue("catch", "seven") - 0.45
        self.run_to(t7)
        backs = self.gather(faces, 0.2, 0.45)
        t_a = self.now()

        def counter():
            t = self.t()
            k = min(int((t - t_a) / 0.26) + 1, 7)
            a = gate(t, t_a - 0.05, t_a + 0.15, t_a + 7 * 0.26 + 0.8, t_a + 7 * 0.26 + 1.2)
            if a <= 0:
                return VGroup()
            g = glyphs(str(k), 110, AMBER if k == 7 else INK).move_to([3.4, 0.35, 0])
            if k == 7 and a > 0.999:
                return lit(g, AMBER, 0.25, 0.35)
            return g.set_opacity(a)

        self.add(redraw(counter))
        self.win(it("riffles", 40, DIM).move_to([3.4, -0.65, 0]), t_a, t_a + 7 * 0.26 + 0.8)
        for _ in range(7):
            self.riffle(backs, 0.1, 0.16, sx=0.8)
        self.sfx("chime", note="D6")
        self.win(it("truly mixed", 40, AMBER).move_to([0, 2.7, 0]), cue("catch", "mix") - 0.1, cue("finale", "every") - 0.2)
        self.backs = backs

    # ================= finale =================
    def act_finale(self):
        backs = self.backs
        self.run_to(cue("finale", "every") - 0.05)
        faces = self.spread(backs, 0.8, 0.5)
        tf = cue("finale", "first")
        self.win(self.pin(it("a first. every time.", 54, AMBER).move_to([0, 2.7, 0])), tf - 0.2, cue("finale", "You") - 0.3)
        self.sfx("chime", at=tf, note="G5")
        self.run_to(cue("finale", "Go"))
        backs = self.gather(faces, 0.25, 0.55)
        self.run_to(cue("finale", "again") - 0.1)
        self.riffle(backs, 0.35, 0.45)
        self.sfx("thud")
        th = cue("finale", "history")
        self.win(self.pin(it("You just made history.", 62, AMBER).move_to([0, 2.7, 0])), cue("finale", "You") - 0.1, END - 1.2, fade=0.6)
        self.sfx("chime", at=th, note="D6")
        self.run_to(END)
