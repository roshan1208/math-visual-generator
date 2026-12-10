"""Ten balls in, one out, forever: the jar ends up empty (the Ross-Littlewood supertask).

Central device: the LIFELINE chart. Every ball gets a row; its bar runs from the step it goes in to the step it comes
out, on a step axis that converges on a glowing midnight wall. Whatever crosses the wall is in the jar at midnight
(that jar sits right of the wall). Act 1: every bar ends before the wall, so the jar is empty. Act 2: the same counts
with different exits: bars run through the wall and the jar fills; then exactly one bar crosses.
The physical world (layout B): a glass jar filled as a rack (row = one step's batch of ten, so WHICH balls leave shows
as holes), a shelf of numbered balls, a counter, and a halving dial for the last minute before midnight.
Everything that moves is a pure function of the clock (chunk-safe, peek-able). Camera: locked (identity).
"""
from __future__ import annotations

import numpy as np

from base import *

FW, FH = config.frame_width, config.frame_height


def w(sec: str, word: str, k: int = 1) -> float:
    return cue(sec, word, k)


def clip01(x: float) -> float:
    return min(max(x, 0.0), 1.0)


def mix(a, b, t):
    return interpolate_color(ManimColor(a), ManimColor(b), t)


CREAM = "#F4E6D2"
TONES = [CREAM, "#F8D9A6", "#F1C08C"]
PANEL = mix(BG, INK, 0.08)

# ---------------- text outlines for per-frame numbers (digits share one baseline) ----------------
_ATLAS: dict = {}


def _atlas(bold=True):
    key = bold
    if key not in _ATLAS:
        chars = "0123456789,.∞?n+−s<STOP"
        t = Text(chars, font=MATH_FONT, font_size=96, weight=BOLD if bold else NORMAL)
        subs = [m for m in t.submobjects]
        zero = subs[0]
        cap, base = zero.height, zero.get_bottom()[1]
        d = {}
        for ch, m in zip(chars, subs):
            pts = np.concatenate([sm.points for sm in m.family_members_with_points()])
            l = m.get_left()[0]
            p = (pts - np.array([l, base, 0])) / cap
            d[ch] = (p, m.width / cap)
        d["adv"] = max(d[c][1] for c in "0123456789") * 1.06
        _ATLAS[key] = d
    return _ATLAS[key]


def str_pts(s: str, h: float, center, bold=True) -> np.ndarray:
    """Outline points of s, cap height h, centred on `center` (vertically on the digits' cap box)."""
    A = _atlas(bold)
    adv = []
    for ch in s:
        if ch in "0123456789":
            adv.append(A["adv"])
        elif ch == " ":
            adv.append(0.32)
        else:
            adv.append(A[ch][1] + 0.1)
    total = sum(adv)
    x = -total / 2
    out = []
    for ch, a in zip(s, adv):
        if ch != " ":
            p, wd = A[ch]
            off = x + (a - wd) / 2 if ch in "0123456789" else x + 0.05
            out.append(p + np.array([off, -0.5, 0]))
        x += a
    if not out:
        return np.zeros((0, 3))
    return np.concatenate(out) * h + np.array([center[0], center[1], 0])


def str_width(s: str, h: float) -> float:
    A = _atlas(True)
    return h * sum(A["adv"] if c in "0123456789" else (0.32 if c == " " else A[c][1] + 0.1) for c in s)


def vm(pts, color, op=1.0) -> VMobject:
    m = VMobject(fill_color=color, fill_opacity=op, stroke_width=0)
    if len(pts):
        m.set_points(pts)
    return m


_C = Circle(radius=1.0, num_components=9).points.copy()


def disc_pts(cs: np.ndarray, r) -> np.ndarray:
    cs = np.asarray(cs, float).reshape(-1, 3)
    r = np.broadcast_to(np.asarray(r, float), (len(cs),))
    return (_C[None] * r[:, None, None] + cs[:, None, :]).reshape(-1, 3)


def label(s, size=22, color=DIM, bold=False, spacing=0) -> MarkupText:
    txt = f'<span letter_spacing="{spacing}">{s}</span>' if spacing else s
    if bold:
        txt = f"<b>{txt}</b>"
    return mt(txt, size, color)


def ball_tone(k: int):
    return TONES[(k * 7 + k // 10) % 3]


def draw_balls(items, r: float, numbers=True) -> VGroup:
    """items: (pos, color, label|None, alpha). One merged VMobject per layer and colour/alpha bucket."""
    g = VGroup()
    if not items:
        return g
    buckets: dict = {}
    for p, col, lab, a in items:
        if a <= 0.01:
            continue
        buckets.setdefault((col, round(a, 2)), []).append((p, lab))
    shd, rest = [], []
    for (col, a), lst in buckets.items():
        cs = np.array([p for p, _ in lst])
        shd.append(vm(disc_pts(cs + np.array([0.03 * r / 0.14, -0.05 * r / 0.14, 0]), r * 1.02), "#000000", 0.38 * a))
        rest.append(vm(disc_pts(cs, r), mix(col, BG, 0.42), a))
        rest.append(vm(disc_pts(cs + np.array([-0.13 * r, 0.13 * r, 0]), r * 0.8), col, a))
        rest.append(vm(disc_pts(cs + np.array([-0.36 * r, 0.38 * r, 0]), r * 0.2), WHITE, 0.55 * a))
        if numbers and r >= 0.085:
            pts = []
            for p, lab in lst:
                if lab:
                    h = r * (0.78 if len(lab) == 1 else 0.66 if len(lab) == 2 else 0.5)
                    pts.append(str_pts(lab, h, p + np.array([0.0, -0.01 * r, 0])))
            if pts:
                rest.append(vm(np.concatenate(pts), BG, 0.92 * a))
    g.add(*shd, *rest)
    return g


# ---------------- the glass jar ----------------
class Jar:
    def __init__(self, cx, by, W, H):
        self.cx, self.by, self.W, self.H = cx, by, W, H
        self.k = W / 3.1
        self.px = (W - 0.1) / 10
        self.r = self.px * 0.46
        self.py = self.px * 0.94
        self.x0 = cx - 4.5 * self.px
        self.y0 = by + self.r + 0.03
        self.top = by + H
        self.nw = 0.42 * W
        self.mouth = np.array([cx, self.top + 0.5 * self.k, 0.0])
        rng = np.random.default_rng(5)
        self.jit = rng.uniform(-1, 1, (512, 2)) * self.px * 0.05
        self.mass_tone = rng.integers(0, 3, 6000)

    def pos(self, k: int) -> np.ndarray:
        row, col = divmod(k - 1, 10)
        j = self.jit[k % 512]
        return np.array([self.x0 + col * self.px + (0.1 * self.px if row % 2 else -0.04 * self.px) + j[0],
                         self.y0 + row * self.py + 0.4 * j[1], 0.0])

    def outline_pts(self) -> np.ndarray:
        k, cx = self.k, self.cx
        L, R, bot, top, rad = cx - self.W / 2 - 0.15 * k, cx + self.W / 2 + 0.15 * k, self.by - 0.17 * k, self.top, 0.45 * k

        def arc(c, a0, a1, n=10):
            a = np.linspace(a0, a1, n)
            return [np.array([c[0] + rad * math.cos(t), c[1] + rad * math.sin(t), 0]) for t in a]

        pts = [np.array([cx - self.nw, top + 0.32 * k, 0]), np.array([cx - self.nw, top, 0]), np.array([L + rad, top, 0])]
        pts += arc((L + rad, top - rad), PI / 2, PI)
        pts += [np.array([L, bot + rad, 0])] + arc((L + rad, bot + rad), PI, 1.5 * PI)
        pts += [np.array([R - rad, bot, 0])] + arc((R - rad, bot + rad), 1.5 * PI, 2 * PI)
        pts += [np.array([R, top - rad, 0])] + arc((R - rad, top - rad), 0, PI / 2)
        pts += [np.array([cx + self.nw, top, 0]), np.array([cx + self.nw, top + 0.32 * k, 0])]
        return np.array(pts)

    def body(self) -> RoundedRectangle:
        k = self.k
        return RoundedRectangle(width=self.W + 0.3 * k, height=self.H + 0.17 * k, corner_radius=0.45 * k).move_to(
            [self.cx, self.by - 0.17 * k + (self.H + 0.17 * k) / 2, 0])

    def back(self) -> VGroup:
        k = self.k
        floor = Ellipse(width=self.W + 1.0 * k, height=0.34 * k).move_to([self.cx, self.by - 0.2 * k, 0])
        floor.set_fill("#000000", 0.0).set_stroke(width=0)
        sh = soft_halo(floor.copy().set_fill("#000000", 1), "#000000", 0.3 * k, 0.55)
        warm = soft_halo(Ellipse(width=self.W * 0.9, height=0.25 * k).move_to([self.cx, self.by - 0.16 * k, 0]).set_fill(AMBER, 1),
                         AMBER, 0.35 * k, 0.07)
        b = self.body().set_fill(INK, 0.035).set_stroke(width=0)
        return VGroup(sh, warm, b)

    def front(self) -> VGroup:
        k = self.k
        o = VMobject().set_points_as_corners(self.outline_pts())
        o.set_stroke(INK, 3.2 * max(k, 0.75), opacity=0.55).set_fill(opacity=0)
        halo = o.copy().set_stroke(INK, 12 * max(k, 0.75), opacity=0.05)
        lip = RoundedRectangle(width=2 * self.nw + 0.3 * k, height=0.17 * k, corner_radius=0.08 * k)
        lip.move_to([self.cx, self.top + 0.4 * k, 0]).set_fill(INK, 0.07).set_stroke(INK, 2.6 * max(k, 0.75), opacity=0.55)
        L = self.cx - self.W / 2 - 0.15 * k
        g1 = RoundedRectangle(width=0.1 * k, height=0.62 * self.H, corner_radius=0.05 * k).move_to(
            [L + 0.22 * k, self.by + 0.5 * self.H, 0]).set_fill(WHITE, 0.10).set_stroke(width=0)
        g2 = RoundedRectangle(width=0.05 * k, height=0.3 * self.H, corner_radius=0.025 * k).move_to(
            [L + 0.4 * k, self.by + 0.62 * self.H, 0]).set_fill(WHITE, 0.07).set_stroke(width=0)
        R = self.cx + self.W / 2 + 0.15 * k
        rim = Line([R - 0.06 * k, self.by + 0.15 * self.H, 0], [R - 0.06 * k, self.by + 0.8 * self.H, 0])
        rim.set_stroke(AMBER, 3 * max(k, 0.75), opacity=0.16)
        return VGroup(halo, o, lip, g1, g2, rim)

    def mass(self, C: float, tint=None, alpha=1.0) -> VGroup:
        """A packed jar holding C balls: balls shrink as C grows (to 0.42x), then the jar is simply full."""
        if C < 1 or alpha <= 0.01:
            return VGroup()
        s = clip01(math.sqrt(100.0 / C)) if C > 100 else 1.0
        s = max(s, 0.42)
        r, px, py = self.r * s, self.px * s, self.py * s
        cols = int((self.W - 0.1) / px)
        rows = int((self.H - 0.5 * self.k - 2 * r) / py) + 1
        n = min(int(C), cols * rows)
        idx = np.arange(n)
        row, col = np.divmod(idx, cols)
        x0 = self.cx - (cols - 1) / 2 * px
        xs = x0 + col * px + np.where(row % 2 == 1, 0.08 * px, -0.04 * px)
        ys = self.by + r + 0.03 + row * py
        cs = np.stack([xs, ys, np.zeros(n)], 1)
        items = []
        tones = self.mass_tone[:n]
        g = VGroup()
        for ti in range(3):
            sel = cs[tones == ti]
            if not len(sel):
                continue
            col_ = tint or TONES[ti]
            items.append((sel, col_))
        shd = vm(disc_pts(cs + np.array([0.2 * r, -0.33 * r, 0]), r * 1.02), "#000000", 0.35 * alpha)
        g.add(shd)
        for sel, col_ in items:
            g.add(vm(disc_pts(sel, r), mix(col_, BG, 0.42), alpha))
            g.add(vm(disc_pts(sel + np.array([-0.13 * r, 0.13 * r, 0]), r * 0.8), col_, alpha))
        g.add(vm(disc_pts(cs + np.array([-0.36 * r, 0.38 * r, 0]), r * 0.2), WHITE, 0.45 * alpha))
        return g


# ---------------- layout B: the physical world ----------------
JB = Jar(-3.9, -2.15, 3.1, 3.4)
SHELF_Y, SHELF_X0, SHELF_SP, SHELF_R = 2.62, -2.05, 0.31, 0.14
HEAD = np.array([SHELF_X0, SHELF_Y, 0.0])
EXIT = np.array([-7.9, 3.2, 0.0])
CNT_X, CNT_Y = -0.1, 0.42
DIAL_C, DIAL_R = np.array([3.75, 0.35, 0.0]), 1.55


def enter_pos(jar: Jar, k: int, a: float, head=HEAD) -> np.ndarray:
    slot, mouth = jar.pos(k), jar.mouth
    if a < 0.3:
        b = ease(a / 0.3)
        return head + (mouth - head) * b + np.array([0, 0.22 * math.sin(PI * b), 0])
    b = (a - 0.3) / 0.7
    return mouth + (slot - mouth) * (b * b)


def leave_pos(jar: Jar, k: int, a: float) -> np.ndarray:
    slot, up = jar.pos(k), jar.mouth + np.array([0, 0.35, 0])
    if a < 0.45:
        return slot + (up - slot) * ease(a / 0.45)
    b = (a - 0.45) / 0.55
    return up + (EXIT - up) * b ** 1.6


class Sim:
    """One run of the game in jar B: steps (n, t_in, dur, t_out), the removal rule, prior balls (with optional removal
    times), an optional race (ta, tb, n(u)) and the moment the jar empties."""

    def __init__(self, jar, steps=(), rm=lambda n: n, prior=(), outs=None, race=None, empty_at=None, base_off=1.0,
                 hl=None, out_color=ROSE):
        self.jar, self.ev, self.gaps = jar, {}, {}
        outs = outs or {}
        for k in prior:
            self.ev[k] = [-1e9, 0.0, outs.get(k, 1e9)]
        self.steps = list(steps)
        for n, t_in, dur, t_out in self.steps:
            gap = dur * 0.055
            fall = dur - 9 * gap
            for j in range(10):
                k = 10 * n - 9 + j
                self.ev[k] = [t_in + j * gap, fall, 1e9]
                self.gaps[k] = gap
            self.ev[rm(n)][2] = t_out
        self.race, self.empty_at, self.base_off = race, empty_at, base_off
        self.hl, self.out_color = hl or {}, out_color

    def n_race(self, t):
        ta, tb, fn = self.race
        return fn(clip01((t - ta) / (tb - ta)))

    def racing(self, t):
        return self.race is not None and self.race[0] <= t < self.race[1] and not self.gone(t)

    def post(self, t):
        return self.race is not None and t >= self.race[1] and not self.gone(t)

    def gone(self, t):
        return self.empty_at is not None and t >= self.empty_at

    def count(self, t) -> int:
        if self.gone(t):
            return 0
        if self.racing(t) or self.post(t):
            return int(9 * self.n_race(t))
        return sum(1 for te, fa, to in self.ev.values() if te + fa <= t < to + 0.3)

    def dial_f(self, t) -> float:
        if self.gone(t):
            return 1.0
        if self.post(t):
            return 1.0
        if self.racing(t):
            return 1 - 2.0 ** -(self.n_race(t) - 1)
        m = sum(ease((t - t_in) / 0.5) for n, t_in, _, _ in self.steps if n >= 2)
        return 1 - 2.0 ** -m

    def shelf_off(self, t) -> float:
        if self.gone(t):
            e = self.empty_at
            o = self._off(e - 1e-4)
            return o + (1 - o) * ease((t - e) / 0.9)
        return self._off(t)

    def _off(self, t):
        if self.racing(t) or self.post(t):
            return 10 * self.n_race(t) + 1
        off = self.base_off
        for k, g in self.gaps.items():
            off += clip01((t - self.ev[k][0]) / g)
        return off

    def entered(self, k, t) -> bool:
        e = self.ev.get(k)
        return e is not None and t >= e[0]

    def items(self, t):
        """(front?, item) list for the exact (rack) picture."""
        out = []
        fade = 1.0
        if self.gone(t):
            fade = 1 - clip01((t - self.empty_at) / 0.2)
            if fade <= 0 or self.race is not None:
                return out
        if self.post(t):
            return out
        for k, (te, fa, to) in self.ev.items():
            if t < te or t >= to + 0.85:
                continue
            col, lab = ball_tone(k), str(k)
            h = self.hl.get(k)
            if h and t >= h[2]:
                col, lab = h[0], h[1]
            a, front = fade, False
            if t < te + fa:
                p = enter_pos(self.jar, k, (t - te) / fa)
            elif t < to:
                p = self.jar.pos(k)
            else:
                u = (t - to) / 0.85
                p = leave_pos(self.jar, k, u)
                if not h:
                    col = mix(col, self.out_color, clip01(u / 0.15))
                a *= 1 - clip01((u - 0.7) / 0.3)
                front = True
            out.append((front, (p, col, lab, a)))
        return out


def zr(fn, z):
    return redraw(lambda: fn().set_z_index(z))


def race_fn(n0, decades, power=1.7):
    return lambda u: n0 * 10 ** (decades * u ** power)


# ---------------- the lifeline chart ----------------
M, LX, QS = 3.5, 9.2, 0.8
CJ = Jar(5.4, -2.0, 2.1, 2.75)


def X(n: float) -> float:
    return M - LX * QS ** (n - 1)


def dX(n: float) -> float:
    return 0.3 * LX * QS ** (n - 1) * (1 - QS)


def xout(n: float) -> float:
    return X(n) + dX(n)


def entry(k: int) -> int:
    return math.ceil(k / 10)


def xin(k: int) -> float:
    return X(entry(k))


ROWS = list(range(1, 31)) + [100]


def ry(k: int) -> float:
    return 2.2 - (k - 1) * 0.122 if k <= 30 else -1.95


def exit_x(k: int, game: int):
    if game == 1:
        return xout(k)
    if game == 2:
        return xout(k // 10) if k % 10 == 0 else None
    return None if k == 1 else xout(k - 1)


class InfiniteJar(BaseScene):
    def construct(self):
        self.init_stage()
        self.times()
        self.build_B()
        self.build_chart()
        self.build_hotel()
        self.camera_plan()
        self.run_to(END - 0.02)
        self.finish_stage()

    # ================= timing =================
    def times(self):
        self.T1 = w("follow", "Let's") - 1.05
        self.SW1 = self.T1 + 0.4
        self.T2 = w("act2", "Now") - 1.0
        self.SW2 = self.T2 + 0.4
        self.T3 = w("full", "Follow") - 1.0
        self.SW3 = self.T3 + 0.4
        self.T4 = w("hotel", "You've") - 0.65
        self.SW4 = self.T4 + 0.4
        self.HB = w("honest", "Could") - 0.7
        self.JARS = w("hotel", "Infinity") - 0.4
        self.t_empty = w("hook", "Zero")
        self.t_mid1 = w("fits", "midnight")

        g1 = lambda n: n
        g2 = lambda n: 10 * n
        self.s_hook = Sim(JB, [(1, w("hook", "Ten") - 0.05, 1.1, w("hook", "out")),
                               (2, w("hook", "again", 1) - 0.15, 0.45, w("hook", "again", 2) + 0.12),
                               (3, w("hook", "again", 2) + 0.22, 0.42, w("hook", "Nine") - 0.12)], g1,
                          race=(w("hook", "forever"), self.t_empty, race_fn(3, 7.2)), empty_at=self.t_empty)
        self.t_cnt_in = w("hook", "That's") - 0.3
        self.t_dial_in = w("hook", "Now") - 0.15
        self.t_fade_end = w("finale", "empty") + 2.0
        st = w("setup", "drop")
        self.s_game = Sim(JB, [(1, st, 1.45, w("setup", "take") + 0.1),
                               (2, w("clock", "balls", 1), 1.2, w("clock", "comes")),
                               (3, w("clock", "twenty-one"), 1.1, w("clock", "out", 2) - 0.1),
                               (4, w("fits", "then") - 0.05, 0.55, w("fits", "then") + 0.55),
                               (5, w("fits", "again", 1) - 0.08, 0.42, w("fits", "again", 1) + 0.42),
                               (6, w("fits", "again", 2) - 0.08, 0.42, w("fits", "again", 2) + 0.42)], g1,
                          race=(w("fits", "You"), self.t_mid1, race_fn(6, 6.0, 1.8)))
        self.s_act2 = Sim(JB, [(1, w("tens", "in", 1), 0.95, w("tens", "out", 2)),
                               (2, w("tens", "in", 2), 1.0, w("tens", "out", 3)),
                               (3, w("same", "Eighteen") - 0.05, 0.42, w("same", "Twenty-seven"))], g2)
        prior = [k for k in range(6, 51)]
        self.t_gone_n = w("honest", "Gone")
        outs = {37: self.t_gone_n}
        self.s_honest = Sim(JB, [], g1, prior=prior, outs=outs, base_off=51,
                            hl={37: (AMBER, "n", w("honest", "ball"))}, out_color=AMBER)
        # finale: the jar drains while the names come up, then the hook plays again
        d0 = w("finale", "Littlewood") + 0.05
        drain = [k for k in prior if k != 37][::-1]
        outs_f = {k: d0 + 0.12 * i for i, k in enumerate(drain)}
        self.drain_end = d0 + 0.12 * len(drain) + 0.9
        fs = w("finale", "Ten")
        self.s_fin_drain = Sim(JB, [], g1, prior=[k for k in prior if k != 37], outs=outs_f, base_off=51)
        self.s_fin = Sim(JB, [(1, fs, 1.0, w("finale", "out")),
                              (2, w("finale", "count") - 0.05, 0.4, w("finale", "count") + 0.42),
                              (3, w("finale", "count") + 0.5, 0.36, w("finale", "only") + 0.4)], g1,
                         race=(w("finale", "goes") , w("finale", "empty"), race_fn(3, 7.2)), empty_at=w("finale", "empty"))
        self.t_rewind = (self.drain_end, fs - 0.4)

    def sim_at(self, t):
        """The active jar-B run at time t (None in the gaps)."""
        if t < self.t_empty + 0.5:
            return self.s_hook
        if w("setup", "Here's") - 0.2 <= t < w("gut", "Here's") - 0.25:
            return self.s_game
        if self.SW2 <= t < self.SW3:
            return self.s_act2
        if self.HB - 0.6 <= t < w("finale", "Littlewood") + 0.05:
            return self.s_honest
        if w("finale", "Littlewood") + 0.05 <= t < w("finale", "Ten") - 0.3:
            return self.s_fin_drain
        if t >= w("finale", "Ten") - 0.3:
            return self.s_fin
        return None

    def B_on(self, t) -> float:
        if t < self.SW1:
            return 1.0
        if self.SW2 <= t < self.SW3:
            return 1.0
        if t >= self.HB - 0.4:
            return ease((t - (self.HB - 0.4)) / 0.8)
        return 0.0

    # ================= layout B =================
    def B_windows(self):
        return [(-1.0, self.SW1, 0.06), (self.SW2 - 0.06, self.SW3, 0.06), (self.HB - 0.4, None, 0.8)]

    def win_each(self, factory, windows, z=0):
        for a, b, f in windows:
            m = factory()
            m.set_z_index(z)
            self.win(m, a, b, fade=f)

    def build_B(self):
        wins = self.B_windows()
        self.win_each(JB.back, wins, 0)
        self.win_each(JB.front, wins, 3)

        def shelf_static():
            rail = Line([SHELF_X0 - 0.2, SHELF_Y - SHELF_R - 0.03, 0], [FW / 2 + 0.5, SHELF_Y - SHELF_R - 0.03, 0])
            rail.set_stroke(mix(INK, BG, 0.45), 5)
            lip = Line([SHELF_X0 - 0.2, SHELF_Y - SHELF_R - 0.03, 0], [JB.cx + JB.nw + 0.25, JB.top + 0.62, 0])
            lip.set_stroke(mix(INK, BG, 0.45), 5)
            sh = Line([SHELF_X0 - 0.2, SHELF_Y - SHELF_R - 0.1, 0], [FW / 2 + 0.5, SHELF_Y - SHELF_R - 0.1, 0]).set_stroke("#000000", 7, 0.35)
            return VGroup(sh, rail, lip)

        self.win_each(shelf_static, wins, 1)

        def counter_label():
            return label("IN THE JAR", 22, DIM, True, 3000).move_to([CNT_X, 1.25, 0])

        self.win_each(counter_label, [(self.t_cnt_in, w("question", "midnight"), 0.4), (w("gut", "Here's") - 0.2, self.SW1, 0.06),
                                      (self.SW2 - 0.06, w("same", "Check") - 0.2, 0.06),
                                      (self.HB - 0.4, w("honest", "By") - 0.3, 0.6),
                                      (w("honest", "But") + 0.2, self.t_fade_end + 0.8, 0.4)], 4)
        self.add(zr(self.B_shelf, 1))
        self.add(zr(self.B_contents, 2))
        self.add(zr(self.B_front, 4))
        self.add(zr(self.B_counter, 4))
        self.build_dial()
        self.build_walker()
        self.build_graph()
        self.build_B_cards()

    @property
    def shelf_bumps(self):
        if not hasattr(self, "_sb"):
            self._sb = {1: [w("setup", "one", 1), w("tens", "smallest")], 2: [w("setup", "two")],
                        3: [w("setup", "three")], 10: [w("tens", "biggest")]}
        return self._sb

    def B_shelf(self):
        t = self.t()
        a = self.B_on(t)
        s = self.sim_at(t)
        if a <= 0 or s is None and not (self.t_empty <= t < self.SW1):
            if a <= 0:
                return VGroup()
        off = s.shelf_off(t) if s is not None else 1.0
        if t < 1.8:
            off = 1 - 10 * (1 - ease(t / 1.8))
        if s is self.s_fin_drain:
            off = 51 + (1 - 51) * ease((t - self.t_rewind[0]) / max(0.3, self.t_rewind[1] - self.t_rewind[0]))
        items = []
        k0 = max(1, math.floor(off) - 1)
        for k in range(k0, k0 + 34):
            i = k - off
            if i < -0.02 or i > 31:
                continue
            if s is not None and s.entered(k, t) and not s.gone(t):
                continue
            x = SHELF_X0 + i * SHELF_SP
            if x > FW / 2 + 0.3:
                continue
            lab = str(k) if k < 1000 else None
            lift = 0.0
            for tb_ in self.shelf_bumps.get(k, ()):
                lift = max(lift, bump(t, tb_, 0.5))
            if k <= 31:
                lift = max(lift, 0.6 * bump(t, w("setup", "forever") + 0.035 * k, 0.45))
            if k <= 10:
                lift = max(lift, 0.8 * bump(t, w("act2", "Ten") + 0.06 * k, 0.45))
            items.append((np.array([x, SHELF_Y + 0.16 * lift, 0]), ball_tone(k), lab, a))
        g = draw_balls(items, SHELF_R)
        for k, col, t0, t1 in ((10, AMBER, w("tens", "biggest") - 0.1, w("tens", "Step") - 0.1),
                               (1, ROSE, w("tens", "smallest") - 0.1, w("tens", "Step") - 0.1)):
            ra = gate(t, t0, t0 + 0.25, t1 - 0.3, t1) * a
            if ra > 0 and self.SW2 <= t < self.SW3:
                p = np.array([SHELF_X0 + (k - off) * SHELF_SP, SHELF_Y, 0])
                g.add(Circle(radius=SHELF_R * 1.6).move_to(p).set_fill(opacity=0).set_stroke(col, 4, ra))
        t0, t1 = w("act2", "single"), w("tens", "This") - 0.2
        if t0 <= t < t1 and self.SW2 <= t < self.SW3:
            ph = (t - t0) / 1.6
            k = 1 + 9 * (0.5 - 0.5 * math.cos(PI * ph))
            p = np.array([SHELF_X0 + (k - off) * SHELF_SP, SHELF_Y, 0])
            ra = gate(t, t0, t0 + 0.3, t1 - 0.3, t1) * a
            g.add(Circle(radius=SHELF_R * 1.6).move_to(p).set_fill(opacity=0).set_stroke(AMBER, 4, ra),
                  Circle(radius=SHELF_R * 2.4).move_to(p).set_fill(opacity=0).set_stroke(AMBER, 10, 0.15 * ra))
        return self.world(g) if g.submobjects else g

    def B_contents(self):
        t = self.t()
        a = self.B_on(t)
        s = self.sim_at(t)
        g = VGroup()
        if a <= 0:
            return g
        # ghost preview: "I'll fill this same jar to infinity"
        tg0, tg1 = w("promise", "fill") - 0.1, w("promise", "count") + 0.6
        if tg0 <= t < tg1:
            u = clip01((t - tg0) / 1.8)
            ga = gate(t, tg0, tg0 + 0.4, tg1 - 0.8, tg1) * 0.42
            g.add(JB.mass(100 * 10 ** (3 * u) * u + 1, AMBER, ga))
        if s is None:
            # gut: the jar fills along the graph
            if w("gut", "Here's") - 0.25 <= t < self.SW1:
                g.add(JB.mass(9 * self.gut_n(t), None, a))
            return g
        racing = s.racing(t)
        ramp = clip01((t - s.race[0]) / 0.25) if racing else 0.0
        back = [it for fr, it in s.items(t) if not fr]
        if ramp < 1:
            g.add(draw_balls([(p, c, l, al * a * (1 - ramp)) for p, c, l, al in back], JB.r))
        if racing:
            g.add(JB.mass(9 * s.n_race(t), None, a * ramp))
            g.add(self.stream(s, t, a))
        elif s.post(t):
            g.add(JB.mass(9 * s.n_race(t), None, a))
        elif s.gone(t) and s.race is not None:
            fa = 1 - clip01((t - s.empty_at) / 0.22)
            if fa > 0:
                g.add(JB.mass(9 * s.n_race(s.empty_at - 1e-3), None, a * fa))
        return g

    def stream(self, s, t, a):
        ta, tb, _ = s.race
        u = clip01((t - ta) / (tb - ta))
        rate = 1.6 + 6 * u
        items = []
        for i in range(7):
            ph = ((t - ta) * rate + i / 7) % 1.0
            k = 3 + i * 7
            items.append((enter_pos(JB, 95 - (i % 4), ph), ball_tone(k), None, a))
        for i in range(3):
            ph = ((t - ta) * rate * 0.7 + i / 3 + 0.17) % 1.0
            p = leave_pos(JB, 92 + i, ph)
            items.append((p, ROSE, None, a * (1 - clip01((ph - 0.7) / 0.3))))
        return draw_balls(items, JB.r * 0.85, numbers=False)

    def glints(self, t, a):
        g = VGroup()
        L, R = JB.cx - JB.W / 2 - 0.05, JB.cx + JB.W / 2 + 0.05
        for tg in (w("hook", "empty"), w("promise", "lid"), w("promise", "Every"), w("promise", "Good"), w("setup", "game"), w("setup", "glass"), w("act2", "jar"), w("act2", "promise")):
            u = (t - tg) / 1.1
            if 0 <= u < 1:
                x = L + (R - L) * ease(u)
                op = math.sin(PI * u) * a
                band = Rectangle(width=0.22, height=JB.H * 0.86).move_to([x, JB.by + JB.H * 0.47, 0])
                g.add(band.set_fill(WHITE, 0.07 * op).set_stroke(width=0),
                      Rectangle(width=0.06, height=JB.H * 0.86).move_to([x, JB.by + JB.H * 0.47, 0]).set_fill(WHITE, 0.16 * op).set_stroke(width=0))
        return g

    def B_front(self):
        t = self.t()
        a = self.B_on(t)
        s = self.sim_at(t)
        if a <= 0:
            return VGroup()
        if s is None:
            return self.glints(t, a)
        fr = [it for f, it in s.items(t) if f]
        g = draw_balls([(p, c, l, al * a) for p, c, l, al in fr], JB.r)
        g.add(self.glints(t, a))
        # the "n" ball gets a ring of light while the narration asks about it
        if s is self.s_honest:
            tb = w("honest", "ball")
            tq = w("honest", "question")
            if tq <= t < tb:
                seq = [12, 44, 25, 8, 31, 47, 19, 40, 15]
                k = seq[int((t - tq) / 0.32) % len(seq)]
                g.add(Circle(radius=JB.r * 1.5).move_to(JB.pos(k)).set_fill(opacity=0).set_stroke(ICE, 3, 0.7 * a))
            if tb <= t < self.t_gone_n + 0.2:
                p = JB.pos(37)
                pulse = 0.5 + 0.5 * math.sin(6 * (t - tb))
                ring = Circle(radius=JB.r * (1.45 + 0.15 * pulse)).move_to(p).set_stroke(AMBER, 4, 0.85 * a).set_fill(opacity=0)
                g.add(ring, Circle(radius=JB.r * 2.1).move_to(p).set_stroke(AMBER, 10, 0.12 * a).set_fill(opacity=0))
        return g

    def gut_n(self, t):
        segs = [(w("gut", "Every"), 0.8, 0, 3, False), (w("gut", "ten") - 0.2, 1.0, 3, 10, False),
                (w("gut", "hundred") - 0.2, 1.3, 10, 100, False),
                (w("gut", "Endless"), w("gut", "balls", 2) - w("gut", "Endless"), 100, 1e6, True)]
        n = 0.0
        for t0, d, v0, v1, log in segs:
            if t < t0:
                break
            u = ease((t - t0) / d)
            n = v0 * (v1 / v0) ** u if log else v0 + (v1 - v0) * u
        return n

    def counter_value(self, t):
        """(text, colour, alpha) for the big counter."""
        if t < self.SW1:
            if t < self.t_empty:
                return f"{self.s_hook.count(t):,}", INK, ease((t - self.t_cnt_in) / 0.4)
            if t < w("setup", "Here's") - 0.2:
                g0, g1 = w("promise", "fill") - 0.1, w("promise", "count") + 0.6
                if g0 <= t < g1:
                    return "∞", AMBER, gate(t, g0, g0 + 0.35, g1 - 0.6, g1)
                return "0", mix(INK, AMBER, 1 - clip01((t - self.t_empty) / 2.5)), 1.0 - gate(t, g0 - 0.3, g0, g1 - 0.6, g1 - 0.2)
            if t < w("question", "midnight"):
                return f"{self.s_game.count(min(t, self.t_mid1)):,}", INK, 1.0
            if t < w("gut", "Here's") - 0.2:
                return "?", AMBER, 1.0
            return f"{int(9 * self.gut_n(t)):,}", INK, 1.0
        if self.SW2 <= t < self.SW3:
            if t < w("same", "Check") - 0.2:
                return f"{self.s_act2.count(t):,}", INK, 1.0
            if t >= w("same", "What's"):
                return "?", AMBER, ease((t - w("same", "What's")) / 0.3)
            return "", INK, 0.0
        if t >= self.HB - 0.4:
            a = ease((t - (self.HB - 0.4)) / 0.8)
            if w("honest", "By") - 0.3 <= t < w("honest", "But") + 0.2:
                return "", INK, 0.0
            s = self.sim_at(t)
            if s is None:
                return "0", INK, a
            if s is self.s_fin and s.gone(t):
                a *= 1 - ease((t - self.t_fade_end) / 0.8)
                return "0", mix(INK, AMBER, 1 - clip01((t - s.empty_at) / 2.5)), a
            return f"{s.count(t):,}", INK, a
        return "", INK, 0.0

    def B_counter(self):
        t = self.t()
        txt, col, a = self.counter_value(t)
        g = VGroup()
        if not txt or a <= 0.01:
            return g
        h = min(0.95, 3.6 / max(1e-6, str_width(txt, 1.0))) * (1 + 0.12 * bump(t, w("promise", "wrong"), 0.5))
        pts = str_pts(txt, h, (CNT_X, CNT_Y))
        m = vm(pts, col, a)
        hot = ManimColor(col).to_hex().upper() != ManimColor(INK).to_hex().upper()
        if hot:
            g.add(VMobject().set_points(pts.copy()).set_fill(AMBER, 0).set_stroke(AMBER, 26, 0.08 * a))
            g.add(VMobject().set_points(pts.copy()).set_fill(AMBER, 0).set_stroke(AMBER, 12, 0.12 * a))
        g.add(m)
        # +10 / -1 tags on the slow steps
        s = self.sim_at(t)
        if s is not None and self.B_on(t) > 0.5 and not s.racing(t):
            for n, t_in, dur, t_out in s.steps:
                if dur < 0.8:
                    continue
                for tt, txt2, c2 in ((t_in + dur, "+10", ICE), (t_out + 0.3, "−1", ROSE)):
                    u = (t - tt) / 1.2
                    if 0 <= u < 1:
                        aa = math.sin(PI * clip01(u * 1.6)) if u < 0.3125 else 1 - clip01((u - 0.55) / 0.45)
                        g.add(vm(str_pts(txt2, 0.34, (CNT_X + 1.5, CNT_Y + 0.05 + 0.4 * u)), c2, aa))
        return g

    # ---------- the halving dial ----------
    def dial_f(self, t):
        if t < self.t_empty:
            return self.s_hook.dial_f(t)
        if t < w("setup", "drop") - 0.1:
            return 1 - ease((t - w("promise", "Stay")) / 1.4)
        if t < self.SW1:
            return self.s_game.dial_f(min(t, self.t_mid1 + 5))
        if self.SW2 <= t < self.SW3:
            return self.s_act2.dial_f(t)
        if t >= self.HB - 0.4:
            fs = w("finale", "Ten") - 0.3
            if t >= fs:
                return self.s_fin.dial_f(t)
            f5 = 1 - 2 ** -4.0
            tb = w("honest", "fifty")
            f = f5 + (1 - 2 ** -49 - f5) * ease((t - tb + 0.6) / 0.8)
            r0, r1 = self.t_rewind
            if t >= r0:
                f = f * (1 - ease((t - r0) / (r1 - r0)))
            return f
        return 0.0

    def wedge_alpha(self, t):
        a = 1.0
        for t0 in (w("setup", "Here's") + 0.2, w("finale", "empty") + 0.6):
            if t0 - 0.0 <= t < t0 + 0.7:
                a = 1 - ease((t - t0) / 0.7)
        if w("finale", "empty") + 1.3 <= t:
            a = 0.0
        return a

    def build_dial(self):
        wins = [(self.t_dial_in, w("gut", "Here's") - 0.1, 0.5), (self.SW2 - 0.06, self.SW3, 0.06), (self.HB - 0.4, self.t_fade_end + 0.8, 0.8)]
        R_ = DIAL_R

        def face():
            disc = Circle(radius=R_).move_to(DIAL_C).set_fill(PANEL, 1).set_stroke(width=0)
            rim = Circle(radius=R_ + 0.06).move_to(DIAL_C).set_fill(opacity=0).set_stroke(mix(INK, BG, 0.35), 4)
            ang = np.linspace(0, TAU, 61)[:-1]
            a = np.stack([DIAL_C[0] + (R_ - 0.1) * np.cos(ang), DIAL_C[1] + (R_ - 0.1) * np.sin(ang), 0 * ang], 1)
            b = np.stack([DIAL_C[0] + (R_ - 0.02) * np.cos(ang), DIAL_C[1] + (R_ - 0.02) * np.sin(ang), 0 * ang], 1)
            ticks = segments(a, b, stroke_color=DIM, stroke_width=2, stroke_opacity=0.6)
            fs = np.array([1 - 2.0 ** -(n - 1) for n in range(2, 16)])
            th = PI / 2 - TAU * fs
            a2 = np.stack([DIAL_C[0] + 0.34 * R_ * np.cos(th), DIAL_C[1] + 0.34 * R_ * np.sin(th), 0 * th], 1)
            b2 = np.stack([DIAL_C[0] + R_ * np.cos(th), DIAL_C[1] + R_ * np.sin(th), 0 * th], 1)
            marks = segments(a2, b2, stroke_color=ICE, stroke_width=2, stroke_opacity=0.35)
            twelve = label("12", 20, INK, True).move_to(DIAL_C + np.array([0, R_ - 0.3, 0]))
            mid = label("MIDNIGHT", 20, ICE, True, 3000).move_to(DIAL_C + np.array([0, R_ + 0.32, 0]))
            return VGroup(shadow(disc, (0.05, -0.1), 0.25, 0.6), disc, ticks, marks, rim, twelve, mid)

        self.win_each(face, wins, 1)

        def fx():
            t = self.t()
            a = self.B_on(t)
            g = VGroup()
            if a <= 0 or w("gut", "Here's") - 0.1 <= t < self.SW2 - 0.06:
                if not (w("gut", "Here's") - 0.1 <= t < w("gut", "Here's") + 0.4):
                    return g
                a *= 1 - ease((t - (w("gut", "Here's") - 0.1)) / 0.5)
            a *= ease((t - self.t_dial_in) / 0.5) * (1 - ease((t - self.t_fade_end) / 0.8))
            if a <= 0.005:
                return g
            f = self.dial_f(t)
            wa = self.wedge_alpha(t) * a
            fl = [w("fits", "Half"), w("fits", "quarter"), w("fits", "eighth")]
            for i in range(0, 40):
                fa, fb = 1 - 2.0 ** -i, 1 - 2.0 ** -(i + 1)
                if fa >= f - 1e-9 or wa <= 0.01:
                    break
                fb = min(fb, f)
                m = max(2, int(80 * (fb - fa)) + 2)
                th = PI / 2 - TAU * np.linspace(fa, fb, m)
                ro, ri = DIAL_R - 0.12, 0.36 * DIAL_R
                outer = np.stack([DIAL_C[0] + ro * np.cos(th), DIAL_C[1] + ro * np.sin(th), 0 * th], 1)
                inner = np.stack([DIAL_C[0] + ri * np.cos(th[::-1]), DIAL_C[1] + ri * np.sin(th[::-1]), 0 * th], 1)
                boost = bump(t, fl[i], 0.7) if i < 3 else 0.0
                col = AMBER if i % 2 == 0 else ICE
                op = (0.34 if i % 2 == 0 else 0.22) + 0.4 * boost
                poly = VMobject().set_points_as_corners(np.concatenate([outer, inner, outer[:1]]))
                g.add(poly.set_fill(col, op * wa).set_stroke(width=0))
            th = PI / 2 - TAU * f
            tip = DIAL_C + (DIAL_R - 0.2) * np.array([math.cos(th), math.sin(th), 0])
            tail = DIAL_C - 0.22 * np.array([math.cos(th), math.sin(th), 0])
            g.add(Line(tail, tip).set_stroke("#000000", 9, 0.3 * a).shift([0.03, -0.05, 0]))
            g.add(Line(tail, tip).set_stroke(INK, 5, a))
            g.add(Dot(tip, radius=0.075, color=AMBER).set_opacity(a), Dot(DIAL_C, radius=0.1, color=INK).set_opacity(a))
            # midnight bell: a ring around the 12 when the hand arrives
            for tb, pw in ((w("setup", "midnight"), 0.6), (w("act2", "clock"), 0.6), (self.t_empty, 1.0), (self.t_mid1, 0.8), (w("question", "midnight"), 0.7), (w("finale", "empty"), 1.0)):
                u = (t - tb) / 0.9
                if 0 <= u < 1:
                    p12 = DIAL_C + np.array([0, DIAL_R - 0.3, 0])
                    g.add(Circle(radius=0.2 + 0.9 * ease(u) * pw).move_to(p12).set_fill(opacity=0).set_stroke(ICE, 6 * (1 - u) + 1, (1 - u) * a))
            # "what does midnight even mean?"
            tq0, tq1 = w("honest", "midnight") - 0.2, w("honest", "But") + 0.1
            qa = gate(t, tq0, tq0 + 0.3, tq1 - 0.3, tq1) * a
            if qa > 0:
                g.add(vm(str_pts("?", 0.42 + 0.05 * math.sin(7 * t), DIAL_C + np.array([0.48, DIAL_R + 0.3, 0])), AMBER, qa))
            return g

        self.add(zr(fx, 2))
        # wedge labels: the halving made visible
        for txt, fmid, t0 in (("30 s", 0.25, w("clock", "Thirty")), ("15 s", 0.625, w("clock", "Fifteen")),
                              ("7.5 s", 0.8125, w("clock", "half"))):
            th = PI / 2 - TAU * fmid
            r = 0.68 * DIAL_R if fmid < 0.8 else 0.7 * DIAL_R
            lab = label(txt, 20 if fmid < 0.8 else 15, INK, True).move_to(DIAL_C + r * np.array([math.cos(th), math.sin(th), 0]))
            lab.set_z_index(3)
            self.win(lab, t0, w("fits", "It's") - 0.2, fade=0.35)

    # ---------- walking halfway to a door ----------
    def build_walker(self):
        y0, x0, xd = -2.3, 1.7, 5.7
        t_in, t_out = w("fits", "It's") - 0.3, w("fits", "So") + 0.6
        path = Line([x0 - 0.2, y0, 0], [xd + 0.05, y0, 0]).set_stroke(mix(INK, BG, 0.5), 4)
        door = RoundedRectangle(width=0.5, height=0.86, corner_radius=0.06).move_to([xd + 0.27, y0 + 0.43, 0])
        door.set_fill(mix(BG, ICE, 0.18), 1).set_stroke(ICE, 3)
        knob = Dot([xd + 0.4, y0 + 0.4, 0], radius=0.035, color=ICE)
        g = VGroup(path, grounded(VGroup(door, knob), (0.03, -0.05), 0.08, 0.5)).set_z_index(1)
        self.win(g, t_in, t_out, fade=0.4)
        hops = [w("fits", "halfway"), w("fits", "then"), w("fits", "again", 1), w("fits", "again", 2)]
        tt = w("fits", "take")
        dt = 0.34
        for j in range(12):
            hops.append(tt + dt)
            tt += dt
            dt *= 0.8
        self.hops = hops

        def fx():
            t = self.t()
            a = gate(t, t_in, t_in + 0.4, t_out - 0.4, t_out)
            g = VGroup()
            if a <= 0:
                return g
            x, lift = x0, 0.0
            for j, th in enumerate(hops):
                d = 0.42 * 0.82 ** j
                if t >= th:
                    xa = xd - (xd - x0) * 0.5 ** j
                    xb = xd - (xd - x0) * 0.5 ** (j + 1)
                    u = clip01((t - th) / d)
                    x = xa + (xb - xa) * ease(u)
                    lift = 0.35 * (0.5 ** j) ** 0.5 * math.sin(PI * u)
            y = y0 + lift
            body = RoundedRectangle(width=0.16, height=0.36, corner_radius=0.07).move_to([x, y + 0.2, 0]).set_fill(INK, a).set_stroke(width=0)
            head = Circle(radius=0.085).move_to([x, y + 0.5, 0]).set_fill(INK, a).set_stroke(width=0)
            g.add(Ellipse(width=0.3, height=0.06).move_to([x, y0 - 0.02, 0]).set_fill("#000000", 0.4 * a).set_stroke(width=0), body, head)
            ga = gate(t, w("fits", "never") - 0.1, w("fits", "never") + 0.3, t_out - 0.6, t_out) * a
            if ga > 0:
                dr = RoundedRectangle(width=0.5, height=0.86, corner_radius=0.06).move_to([xd + 0.27, y0 + 0.43, 0])
                g.add(dr.set_fill(opacity=0).set_stroke(ICE, 16, 0.18 * ga), dr.copy().set_stroke(ICE, 30, 0.07 * ga))
            return g

        self.add(zr(fx, 3))

    # ---------- gut: the count only climbs ----------
    def build_graph(self):
        gx0, gx1, gy0, gy1 = 1.95, 6.55, -1.7, 1.55
        t_in, t_out = w("gut", "Here's") + 0.1, self.SW1
        ax = VGroup(Line([gx0, gy0, 0], [gx1 + 0.15, gy0, 0]), Line([gx0, gy0, 0], [gx0, gy1 + 0.1, 0])).set_stroke(DIM, 3)
        lx = label("STEPS", 17, DIM, True, 2000).next_to([gx1, gy0, 0], DOWN, 0.15).align_to([gx1 + 0.15, 0, 0], RIGHT)
        ly = label("BALLS IN THE JAR", 17, DIM, True, 2000).next_to([gx0, gy1 + 0.1, 0], RIGHT, 0.12).shift(UP * 0.02)
        g = VGroup(ax, lx, ly).set_z_index(2)
        self.win(g, t_in, t_out, fade=0.4)
        Xg = lambda n: gx0 + (gx1 - gx0) * n / 120
        Yg = lambda c: gy0 + (gy1 - gy0) * c / 1100

        for n, c, tw in ((10, 90, w("gut", "ninety")), (100, 900, w("gut", "nine", 2))):
            lab = label(f"{c}", 22, INK, True).next_to([Xg(n), Yg(c), 0], UL if n == 100 else UP, 0.12)
            lab.set_z_index(3)
            self.win(lab, tw, t_out, fade=0.3)

        def fx():
            t = self.t()
            a = gate(t, t_in, t_in + 0.4, t_out + 1, t_out + 2)
            g = VGroup()
            if a <= 0 or t >= t_out:
                return g
            n = self.gut_n(t)
            glow_ = gate(t, w("gut", "never") - 0.1, w("gut", "never") + 0.3, w("gut", "Endless") + 0.4, w("gut", "Endless") + 1.0)
            nn = min(n, 100)
            ns = np.linspace(0, nn, 60)
            pts = np.stack([Xg(ns), Yg(9 * np.floor(ns + 1e-9)), 0 * ns], 1) if nn > 0 else np.zeros((0, 3))
            if nn > 0:
                line = VMobject().set_points_as_corners(np.stack([Xg(ns), Yg(9 * ns), 0 * ns], 1))
                g.add(line.copy().set_stroke(AMBER, 14, (0.1 + 0.15 * glow_) * a), line.set_stroke(AMBER, 5, a))
                tip = np.array([Xg(nn), Yg(9 * nn), 0])
                g.add(Dot(tip, radius=0.07, color=AMBER).set_opacity(a))
            for n_, c_ in ((10, 90), (100, 900)):
                if n >= n_:
                    g.add(Dot([Xg(n_), Yg(c_), 0], radius=0.06, color=INK).set_opacity(a))
            if n > 100.5:
                u = clip01((t - w("gut", "Endless")) / (w("gut", "balls", 2) - w("gut", "Endless")))
                p0 = np.array([Xg(100), Yg(900), 0])
                p1 = np.array([Xg(110), 1.95, 0])
                q = p0 + (p1 - p0) * ease(u)
                ar = Arrow(p0, q, buff=0, stroke_width=6, max_tip_length_to_length_ratio=0.25, color=AMBER) if u > 0.08 else VGroup()
                g.add(ar.set_opacity(a) if u > 0.08 else ar)
                ia = clip01((t - w("gut", "balls", 2) + 0.2) / 0.4) * a
                if ia > 0:
                    g.add(vm(str_pts("∞", 0.5, (Xg(110) - 0.85, 2.05)), AMBER, ia))
                    qa = clip01((t - w("gut", "right")) / 0.3) * a
                    if qa > 0:
                        g.add(vm(str_pts("?", 0.42, (Xg(110) - 0.25, 2.07)), INK, qa))
            return g

        self.add(zr(fx, 3))

    # ---------- question cards, frost, readouts ----------
    def build_B_cards(self):
        def pills(t0, t1):
            for i, txt in enumerate(("INFINITELY MANY", "SOME NUMBER", "ZERO")):
                lab = label(txt, 22, INK, True, 1500)
                c = self.card(lab, pad=(0.6, 0.32))
                c.move_to([CNT_X, -0.85 - 0.62 * i, 0]).set_z_index(5)
                self.win(c, t0 + 0.22 * i, t1, fade=0.3)
                self.sfx("pop", at=t0 + 0.22 * i)

        pills(w("question", "Pause") - 0.1, w("gut", "Here's") - 0.2)
        pills(w("same", "Pause") - 0.1, self.SW3)

        def frost(t0, t1):
            b = JB.body().set_fill(INK, 0.5).set_stroke(width=0)
            q = label("?", 120, AMBER, True).move_to([JB.cx, JB.by + JB.H * 0.48, 0])
            self.win(VGroup(b, glow(q, AMBER, 0.3, 0.4), q).set_z_index(5), t0, t1, fade=0.4)

        frost(w("question", "midnight"), w("gut", "Here's") - 0.2)
        frost(w("same", "What's"), self.SW3)

        for j, (wd, v) in enumerate((("Nine", "9"), ("Eighteen", "18"), ("Twenty-seven", "27"))):
            d = label(v, 30, ICE, True).move_to([CNT_X - 1.15 + 1.15 * j, -0.75, 0]).set_z_index(5)
            self.win(d, w("hook", wd) - 0.05, w("hook", "forever"), fade=0.25)
            if j:
                ar = label("→", 24, DIM, True).move_to([CNT_X - 1.15 + 1.15 * j - 0.58, -0.75, 0]).set_z_index(5)
                self.win(ar, w("hook", wd) - 0.05, w("hook", "forever"), fade=0.25)
        up = label("only goes up", 20, ICE, True, 1500).move_to([CNT_X, -1.3, 0]).set_z_index(5)
        self.win(up, w("hook", "up") - 0.3, w("hook", "forever"), fade=0.3)
        # Act 2 rule card and the two identical count rows
        rc = self.card(label("+10   −1   every step", 24, INK, True), pad=(0.7, 0.34)).move_to([CNT_X, -1.0, 0])
        self.win(rc.set_z_index(5), w("act2", "Ten"), w("tens", "This") - 0.1, fade=0.3)
        wq = label("which one?", 26, AMBER, True).move_to([CNT_X, -1.75, 0]).set_z_index(5)
        self.win(wq, w("act2", "which"), w("tens", "This") - 0.1, fade=0.3)
        rc2 = self.card(label("TAKE OUT THE <span foreground='%s'>BIGGEST</span>" % AMBER, 22, INK, True), pad=(0.6, 0.34))
        rc2.move_to([CNT_X, -1.0, 0])
        self.win(rc2.set_z_index(5), w("tens", "biggest") - 0.2, w("same", "Check") - 0.2, fade=0.3)
        rows = [("SMALLEST OUT", INK, 0.55), ("BIGGEST OUT", AMBER, -0.35)]
        for name, col, y in rows:
            nm = label(name, 17, col, True, 1500).move_to([CNT_X, y + (0.42 if y > 0 else -0.42), 0]).set_z_index(5)
            self.win(nm, w("same", "Check"), w("same", "Pause") - 0.2, fade=0.3)
            for j, (wd, v) in enumerate((("Nine", "9"), ("Eighteen", "18"), ("Twenty-seven", "27"))):
                d = label(v, 40, col, True).move_to([CNT_X - 1.2 + 1.2 * j, y, 0]).set_z_index(5)
                self.win(d, w("same", wd) - 0.05, w("same", "Pause") - 0.2, fade=0.2)
        eq = VGroup(*[label("=", 34, ICE, True).move_to([CNT_X - 1.2 + 1.2 * j, 0.12, 0]) for j in range(3)]).set_z_index(5)
        self.win(eq, w("same", "Exactly"), w("same", "Pause") - 0.2, fade=0.3)

        # honest: a trillionth of a second, then the name
        st = label("STEP 50", 22, DIM, True, 3000).move_to([CNT_X, 1.25, 0]).set_z_index(5)
        self.win(st, w("honest", "By"), w("honest", "Philosophers") - 0.2, fade=0.3)
        tri = label("0.000000000001 s", 34, INK, True).move_to([CNT_X, 0.45, 0])
        less = label("less than", 22, DIM).next_to(tri, UP, 0.16)
        self.win(VGroup(less, tri).set_z_index(5), w("honest", "less"), w("honest", "Philosophers") - 0.2, fade=0.3)
        sup = label("SUPERTASK", 34, INK, True, 1500).move_to([CNT_X, 0.45, 0])
        sup_c = self.card(sup, pad=(0.7, 0.4))
        self.win(VGroup(glow(sup, AMBER, 0.25, 0.25), sup_c).set_z_index(5), w("honest", "supertask") - 0.1, w("honest", "But") + 0.1, fade=0.35)
        # finale credits
        c1 = label("J. E. LITTLEWOOD  ·  1953", 24, INK, True, 1500)
        c2 = label("SHELDON ROSS  ·  1976", 24, INK, True, 1500)
        VGroup(c1, c2).arrange(RIGHT, buff=0.9).move_to([0, 3.45, 0])
        self.win(self.card(c1, pad=(0.6, 0.3)).set_z_index(6), w("finale", "John") - 0.1, w("finale", "Ten") - 0.3, fade=0.35)
        self.win(self.card(c2, pad=(0.6, 0.3)).set_z_index(6), w("finale", "Sheldon") - 0.1, w("finale", "Ten") - 0.3, fade=0.35)

    # ================= the lifeline chart =================
    def chart_windows(self):
        return [(self.SW1 - 0.06, self.SW2, 0.06), (self.SW3 - 0.06, self.SW4, 0.06)]

    def build_chart(self):
        wins = self.chart_windows()
        self.win_each(CJ.back, wins, 0)
        self.win_each(CJ.front, wins, 4)

        def statics():
            ns = np.arange(1, 90)
            xs = np.array([X(n) for n in ns])
            hgt = 0.06 + 0.07 * QS ** ((ns - 1) * 0.5)
            a = np.stack([xs, 2.55 - hgt, 0 * xs], 1)
            b = np.stack([xs, 2.55 + hgt, 0 * xs], 1)
            comb = segments(a, b, stroke_color=DIM, stroke_width=2.5)
            axis = Line([X(1) - 0.25, 2.55, 0], [M, 2.55, 0]).set_stroke(DIM, 2)
            labs = VGroup(*[label(str(n), 18, DIM, True).move_to([X(n), 2.84, 0]) for n in (1, 2, 3, 4, 5, 6, 8, 10)])
            step = label("STEP", 17, DIM, True, 2000).move_to([-6.3, 2.84, 0])
            ball = label("BALL", 17, DIM, True, 2000).move_to([-6.3, 2.48, 0])
            wall = Line([M, 3.05, 0], [M, -2.25, 0]).set_stroke(ICE, 4)
            wglow = VGroup(Line([M, 3.05, 0], [M, -2.25, 0]).set_stroke(ICE, 18, 0.12), Line([M, 3.05, 0], [M, -2.25, 0]).set_stroke(ICE, 40, 0.05))
            mid = label("MIDNIGHT", 20, ICE, True, 3000).move_to([M, 3.35, 0])
            jl = label("IN THE JAR", 17, DIM, True, 2000).move_to([CJ.cx, 1.6, 0])
            jl2 = label("AT MIDNIGHT", 17, ICE, True, 2000).move_to([CJ.cx, 1.3, 0])
            nums = VGroup(*[label(str(k), 15, DIM, True).move_to([-6.3, ry(k), 0]) for k in (1, 5, 10, 15, 20, 25, 30, 100)])
            dots = VGroup(*[Dot([-6.3, -1.52 - 0.1 * i, 0], radius=0.022, color=DIM) for i in range(3)])
            note = label("STEPS NOT TO SCALE", 13, DIM, True, 1200).move_to([-1.2, 3.68, 0])
            return VGroup(comb, axis, labs, step, ball, wglow, wall, mid, jl, jl2, nums, dots, note)

        self.win_each(statics, wins, 1)
        self.add(zr(self.chart_bars, 2))
        self.add(zr(self.chart_jar, 3))
        self.add(zr(self.chart_fx, 5))
        self.build_chart_cards()

    def chart_game(self, t):
        if self.SW1 - 0.06 <= t < self.SW2:
            return 1
        if self.SW3 - 0.06 <= t < self.SW4:
            return 3 if t >= w("one", "watch") + 0.9 else 2
        return 0

    def rows_draw(self, t, game):
        """row -> (t0, t1) draw window for the current game."""
        d = {}
        if game == 1:
            d[1] = (w("follow", "Ball", 1) + 0.1, w("follow", "Out", 1) + 0.1)
            d[5] = (w("follow", "five", 1) + 0.3, w("follow", "five", 2))
            d[100] = (w("follow", "comes"), w("follow", "hundred", 2) + 0.1)
            others = [k for k in ROWS if k not in (1, 5, 100)]
            t0 = w("rule", "See")
            for i, k in enumerate(others):
                d[k] = (t0 + 0.055 * i, t0 + 0.055 * i + 0.7)
        elif game == 2:
            d[1] = (w("full", "When") - 0.2, w("full", "Never"))
            for i, k in enumerate((10, 20, 30, 100)):
                d[k] = (w("full", "remove") + 0.1 * i, w("full", "remove") + 0.1 * i + 0.5)
            d[2] = (w("full", "two"), w("full", "two") + 0.8)
            d[3] = (w("full", "three"), w("full", "three") + 0.8)
            rest = [k for k in ROWS if k not in (1, 2, 3, 10, 20, 30, 100)]
            t0 = w("full", "every")
            for i, k in enumerate(rest):
                d[k] = (t0 + 0.07 * i, t0 + 0.07 * i + 0.8)
        else:
            for k, wd in ((2, "two"), (3, "three"), (4, "four")):
                d[k] = (w("one", wd) - 0.1, w("one", wd) + 0.4)
            d[1] = (w("one", "never") - 0.6, w("one", "touched") + 0.4)
            rest = [k for k in ROWS if k not in (1, 2, 3, 4)]
            t0 = w("one", "every")
            for i, k in enumerate(rest):
                d[k] = (t0 + 0.05 * i, t0 + 0.05 * i + 0.6)
        return d

    def row_hl(self, k, t, game) -> float:
        h = 0.0
        if game == 1:
            if k == 1:
                h = gate(t, w("follow", "one", 1), w("follow", "ball", 1), w("follow", "Ball", 2) - 0.2, w("follow", "Ball", 2))
            if k == 5:
                h = gate(t, w("follow", "Ball", 2), w("follow", "five", 1), w("follow", "Ball", 3) - 0.2, w("follow", "Ball", 3))
            if k == 100:
                h = gate(t, w("follow", "Ball", 3), w("follow", "hundred", 1), w("rule", "See"), w("rule", "See") + 0.3)
                h = max(h, gate(t, w("rule", "It"), w("rule", "wait"), w("rule", "comes") + 0.6, w("rule", "comes") + 1.0))
            ts0, ts1 = w("why", "last"), w("why", "But")
            if 21 <= k <= 30:
                h = max(h, gate(t, ts0, ts0 + 0.4, ts1 + 0.3, ts1 + 0.7))
            # the count's scan: who is in the jar right now
            n = self.scan_n(t)
            if n is not None and entry(k) <= math.floor(n) < k and k <= 30:
                h = max(h, 1.0)
        elif game == 2:
            if k == 1:
                h = gate(t, w("full", "Follow"), w("full", "ball"), w("full", "stays") + 0.6, w("full", "stays") + 1.0)
        else:
            if k == 1:
                h = gate(t, w("one", "never") - 0.6, w("one", "never"), END, END + 1)
        return h

    def scan_n(self, t):
        t0, t1 = w("count", "So") + 0.1, w("count", "midnight")
        if not (t0 <= t < t1 + 0.5):
            return None
        keys = [(w("count", "tells"), 1, 2), (w("count", "how"), 2, 3), (w("count", "looked"), 3, 4)]
        n = 1.0
        for tk, a, b in keys:
            if t >= tk:
                n = a + (b - a) * ease((t - tk) / 0.45)
        tg = w("count", "does")
        if t >= tg:
            n = 4 + 56 * ease((t - tg) / 1.4) + 25 * clip01((t - tg - 1.4) / (t1 - tg - 1.4))
        if t >= t1:
            n = 85 + 200 * ease((t - t1) / 0.5)
        return n

    def chart_bars(self):
        t = self.t()
        game = self.chart_game(t)
        g = VGroup()
        if game == 0:
            return g
        a = 1.0
        if game == 2:
            a = 1 - gate(t, w("one", "watch"), w("one", "watch") + 0.7, END, END + 1)
        if game == 3:
            a = 1.0
        if game == 1:
            a = 1 - 0.55 * gate(t, w("reveal", "None"), w("reveal", "None") + 0.4, w("why", "In"), w("why", "In") + 0.5)
        A0 = np.array([[xin(k), ry(k), 0] for k in ROWS])
        B0 = np.array([[M, ry(k), 0] for k in ROWS])
        g.add(segments(A0, B0, stroke_color=INK, stroke_width=3, stroke_opacity=0.16))
        g.add(vm(disc_pts(A0, 0.038), DIM, 0.7))
        d = self.rows_draw(t, game)
        base, hot, glow_, marks, tokens, hot_tokens, arrows = [], [], [], [], [], [], []
        reveal0 = w("reveal", "Any") + 0.2
        others = [k for k in ROWS if k > 2]
        for k in ROWS:
            if k not in d:
                continue
            t0, t1 = d[k]
            if t < t0 - 0.25:
                continue
            x0, y = xin(k), ry(k)
            ex = exit_x(k, game)
            target = ex if ex is not None else M + 0.42
            p = ease(clip01((t - t0) / (t1 - t0)))
            x1 = x0 + (target - x0) * p
            h = self.row_hl(k, t, game)
            tok = (np.array([x0, y, 0]), h)
            (hot_tokens if h > 0.5 else tokens).append(tok[0])
            if x1 - x0 > 0.004:
                seg = (np.array([x0, y, 0]), np.array([x1, y, 0]))
                (hot if h > 0.5 else base).append(seg)
            if p >= 1 and ex is not None:
                marks.append((np.array([ex, y, 0]), k))
            if p > 0 and ex is None and x1 > M:
                arrows.append((y, x1))
        if base:
            A, B = np.array([s[0] for s in base]), np.array([s[1] for s in base])
            g.add(segments(A, B, stroke_color=mix(INK, BG, 0.38), stroke_width=5, stroke_opacity=a))
        if hot:
            A, B = np.array([s[0] for s in hot]), np.array([s[1] for s in hot])
            g.add(segments(A, B, stroke_color=AMBER, stroke_width=16, stroke_opacity=0.16 * a))
            g.add(segments(A, B, stroke_color=AMBER, stroke_width=6, stroke_opacity=a))
        if tokens:
            g.add(vm(disc_pts(np.array(tokens), 0.045), CREAM, a))
        if hot_tokens:
            g.add(vm(disc_pts(np.array(hot_tokens), 0.07), AMBER, a))
        if marks:
            ps = np.array([m[0] for m in marks])
            g.add(segments(ps + np.array([0, -0.055, 0]), ps + np.array([0, 0.055, 0]), stroke_color=ROSE, stroke_width=4, stroke_opacity=a))
            # pulses: the exits light up in a cascade
            puls = []
            for p_, k in marks:
                i = ROWS.index(k)
                e = max(bump(t, w("rule", "Every") + 0.06 * i, 0.5), bump(t, w("why", "every") + 0.05 * i, 0.5) if game == 1 else 0)
                if game == 1:
                    tr = {1: w("reveal", "Gone", 1), 2: w("reveal", "Gone", 2)}.get(k, reveal0 + 0.055 * i)
                    e = max(e, bump(t, tr - 0.1, 0.6))
                if e > 0.02:
                    puls.append((p_, e))
            for p_, e in puls:
                g.add(Circle(radius=0.05 + 0.1 * e).move_to(p_).set_fill(ROSE, 0.5 * e * a).set_stroke(width=0))
        for y, x1 in arrows:
            tip = np.array([min(x1, M + 0.42), y, 0])
            g.add(Triangle().scale(0.06).rotate(-PI / 2).move_to(tip).set_fill(AMBER, a).set_stroke(width=0))
        return g

    def chart_jar(self):
        """What is in the jar at midnight (or, during 'why' and the scan, at the step being looked at)."""
        t = self.t()
        game = self.chart_game(t)
        g = VGroup()
        if game == 0:
            return g
        items = []
        C = 0.0
        if game == 1:
            # why: a game that stops after step 3 keeps balls 4..30
            s0, s1 = w("why", "Stop"), w("why", "But") + 1.0
            if s0 <= t < s1 + 0.6:
                fa = 1 - clip01((t - s1) / 0.6)
                for i, k in enumerate(range(4, 31)):
                    td = s0 + 0.8 + 0.05 * i
                    if t < td:
                        continue
                    u = clip01((t - td) / 0.45)
                    p = CJ.mouth + (CJ.pos(k) - CJ.mouth) * (u * u)
                    col = AMBER if (k >= 21 and t >= w("why", "last")) else ball_tone(k)
                    items.append((p, col, str(k), fa))
            n = self.scan_n(t)
            if n is not None and t < w("count", "midnight"):
                nf = math.floor(n)
                if nf <= 3:
                    items += [(CJ.pos(k), AMBER, str(k), 1.0) for k in range(nf + 1, 10 * nf + 1)]
                else:
                    C = 9 * nf
        else:
            d = self.rows_draw(t, game)
            if game == 2:
                fa = 1 - gate(t, w("one", "watch"), w("one", "watch") + 0.7, END, END + 1)
                for k in ROWS:
                    if k in d and exit_x(k, 2) is None and k <= 30:
                        t1 = d[k][1]
                        if t >= t1:
                            u = clip01((t - t1) / 0.4)
                            p = CJ.mouth + (CJ.pos(k) - CJ.mouth) * (u * u)
                            items.append((p, AMBER if k == 1 else ball_tone(k), str(k), fa))
                tm = w("full", "midnight")
                if t >= tm:
                    C = (27 + 3000 * ease((t - tm) / 1.8)) if fa > 0 else 0
                    items = [(p, c, l, a * (1 - clip01((t - tm) / 0.4))) for p, c, l, a in items]
                    C *= fa
            else:
                t1 = d[1][1]
                if t >= t1:
                    u = clip01((t - t1) / 0.4)
                    items.append((CJ.mouth + (CJ.pos(1) - CJ.mouth) * (u * u), AMBER, "1", 1.0))
        g.add(draw_balls(items, CJ.r))
        if C > 0:
            g.add(CJ.mass(C, None, 1.0))
        return g

    def chart_fx(self):
        t = self.t()
        game = self.chart_game(t)
        g = VGroup()
        if game == 0:
            return g
        # a light runs along the step axis as each chart opens: the steps race toward midnight
        for ts in (w("follow", "Let's"), w("full", "Follow") - 0.2):
            u = (t - ts) / 1.6
            if 0 <= u < 1:
                x = X(1 + 40 * ease(u) ** 2.2)
                g.add(Dot([x, 2.55, 0], radius=0.07, color=ICE).set_opacity(1 - u * 0.5),
                      Dot([x, 2.55, 0], radius=0.18, color=ICE).set_opacity(0.2 * (1 - u)))
        if game == 2:
            ga = gate(t, w("full", "Never") - 0.1, w("full", "Never") + 0.2, w("full", "We"), w("full", "We") + 0.6)
            if ga > 0:
                g.add(CJ.body().set_fill(AMBER, 0.08 * ga).set_stroke(AMBER, 8, 0.3 * ga))
        # big result on the jar glass
        for txt, t0, t1, cond in (("0", w("reveal", "None"), w("why", "Stop") - 0.2, game == 1),
                                  ("0", w("count", "who", 2) - 0.2, END, game == 1),
                                  ("∞", w("full", "infinitely"), w("one", "watch") + 0.5, game == 2)):
            a = gate(t, t0, t0 + 0.35, t1 - 0.35, t1) if cond else 0
            if a > 0:
                pts = str_pts(txt, 0.75, (CJ.cx, CJ.by + 1.2))
                g.add(VMobject().set_points(pts.copy()).set_fill(opacity=0).set_stroke(BG, 22, 0.85 * a))
                g.add(VMobject().set_points(pts.copy()).set_fill(opacity=0).set_stroke(AMBER, 34, 0.08 * a))
                g.add(vm(pts, AMBER, a))
        if game == 3:
            ts = w("one", "exactly")
            a = clip01((t - ts) / 0.4)
            if a > 0:
                p = CJ.pos(1)
                g.add(Circle(radius=CJ.r * 1.6).move_to(p).set_fill(opacity=0).set_stroke(AMBER, 4, 0.8 * a))
                g.add(Circle(radius=CJ.r * 2.4).move_to(p).set_fill(opacity=0).set_stroke(AMBER, 12, 0.14 * a))
        if game == 1:
            # wall pulse at "midnight"s and "every exit comes before midnight"
            ga = max(bump(t, w("reveal", "midnight") - 0.1, 0.9), gate(t, w("why", "before") - 0.3, w("why", "before"), w("why", "midnight") + 0.6, w("why", "midnight") + 1.2),
                     gate(t, w("count", "midnight") - 0.2, w("count", "midnight") + 0.2, w("count", "who", 2), w("count", "who", 2) + 0.6))
            if ga > 0:
                ln = Line([M, 3.05, 0], [M, -2.25, 0])
                g.add(ln.copy().set_stroke(ICE, 14, 0.4 * ga), ln.set_stroke(WHITE, 4, 0.6 * ga))
            # spotlight on the jar while asking who is still inside
            sa = gate(t, w("reveal", "which") - 0.2, w("reveal", "which") + 0.3, w("reveal", "empty") + 0.5, w("reveal", "empty") + 1.0)
            if sa > 0:
                g.add(CJ.body().set_fill(ICE, 0.08 * sa).set_stroke(ICE, 8, 0.25 * sa))
            # "gone" tags on balls 1 and 2
            # the stop line of a normal game
            s0, s1 = w("why", "normal"), w("why", "But")
            sa = gate(t, s0, s0 + 0.5, s1 + 1.2, s1 + 1.6)
            if sa > 0:
                xs = xout(3) + 0.08 + (M - xout(3) - 0.08) * ease((t - s1 - 0.2) / 1.4)
                ln = Line([xs, 2.95, 0], [xs, -2.2, 0])
                g.add(ln.copy().set_stroke(ROSE, 14, 0.15 * sa), ln.set_stroke(ROSE, 4, sa))
                veil = Rectangle(width=max(0.01, M - xs - 0.02), height=4.6).move_to([(xs + M) / 2, 0.25, 0])
                g.add(veil.set_fill(BG, 0.72 * sa * (1 - clip01((t - s1 - 0.2) / 1.0))).set_stroke(width=0))
                g.add(vm(str_pts("STOP", 0.2, (xs, 3.2)), ROSE, sa))
            # staircases: entries (gold) and exits (red); the gap between is the waiting room
            e0, e1 = w("why", "exits") - 0.2, w("count", "So")
            ea = gate(t, e0, e0 + 0.5, e1 - 0.6, e1)
            if ea > 0:
                pr = clip01((t - e0) / 1.6)
                ks = list(range(1, 31))
                m = max(2, int(len(ks) * pr))
                ein = np.array([[xin(k), ry(k), 0] for k in ks[:m]])
                eout = np.array([[xout(k), ry(k), 0] for k in ks[:m]])
                band = VMobject().set_points_as_corners(np.concatenate([ein, eout[::-1], ein[:1]]))
                g.add(band.set_fill(AMBER, 0.08 * ea).set_stroke(width=0))
                g.add(VMobject().set_points_as_corners(ein).set_stroke(ICE, 4, ea))
                g.add(VMobject().set_points_as_corners(eout).set_stroke(ROSE, 4, ea))
            # the count's scan line
            n = self.scan_n(t)
            if n is not None:
                aa = clip01((t - w("count", "So")) / 0.4) * (1 - clip01((t - w("count", "midnight") - 0.3) / 0.4))
                xs = xout(n) + 0.03
                ln = Line([xs, 2.95, 0], [xs, -2.2, 0])
                g.add(ln.copy().set_stroke(ICE, 14, 0.15 * aa), ln.set_stroke(ICE, 3, aa))
                txt = f"{9 * math.floor(n):,}"
                pts = str_pts(txt, 0.28, (xs, -2.15))
                wdt = str_width(txt, 0.28)
                pill = RoundedRectangle(width=wdt + 0.4, height=0.46, corner_radius=0.2).move_to([xs, -2.15, 0])
                g.add(pill.set_fill(PANEL, 0.95 * aa).set_stroke(ICE, 2, aa), vm(pts, INK, aa))
        return g

    def build_chart_cards(self):
        # 'gone' tags (static text, so the clip check sees them)
        for k, wd, kk in ((1, "Gone", 1), (2, "Gone", 2)):
            tg = w("reveal", wd, kk)
            lab = label("gone", 17, ROSE, True).move_to([xout(k) + 0.35, ry(k), 0]).set_z_index(5)
            self.win(lab, tg - 0.1, w("reveal", "So"), fade=0.25)
        rule = self.card(label("ball <i>n</i>  →  leaves at step <i>n</i>", 30, INK, True), pad=(0.8, 0.36)).move_to([-1.2, -2.62, 0])
        self.win(rule.set_z_index(6), w("rule", "Ball") - 0.1, w("million", "Try") - 0.2, fade=0.3)
        stop = self.card(label("a normal game stops", 24, INK, True), pad=(0.7, 0.34)).move_to([-1.2, -2.62, 0])
        self.win(stop.set_z_index(6), w("why", "Stop"), w("why", "But") + 0.3, fade=0.3)
        nolast = self.card(label("this one has no last step", 24, AMBER, True), pad=(0.7, 0.34)).move_to([-1.2, -2.62, 0])
        self.win(nolast.set_z_index(6), w("why", "But") + 0.3, w("why", "exits") + 1.5, fade=0.3)
        cl = self.card(label("count:  how many, at each step", 24, INK, True), pad=(0.7, 0.34)).move_to([-2.4, -2.62, 0])
        self.win(cl.set_z_index(6), w("count", "tells") - 0.1, w("count", "But") - 0.1, fade=0.3)
        wh = self.card(label("never <span foreground='%s'>who</span>" % AMBER, 26, INK, True), pad=(0.7, 0.34)).move_to([-2.4, -2.62, 0])
        self.win(wh.set_z_index(6), w("count", "But"), self.SW2, fade=0.3)
        # Act 2 cards: same counts, opposite answers
        y = -2.62
        c1 = self.card(label("smallest out  →  0", 24, INK, True), pad=(0.6, 0.32)).move_to([-4.6, y, 0])
        c2 = self.card(label("biggest out  →  ∞", 24, INK, True), pad=(0.6, 0.32)).move_to([-1.1, y, 0])
        c3 = self.card(label("ball after 1 out  →  ?", 24, INK, True), pad=(0.6, 0.32)).move_to([2.6, y, 0])
        c3b = self.card(label("ball after 1 out  →  <span foreground='%s'>1</span>" % AMBER, 24, INK, True), pad=(0.6, 0.32)).move_to([2.6, y, 0])
        self.win(c1.set_z_index(6), w("one", "Same"), self.SW4, fade=0.3)
        self.win(c2.set_z_index(6), w("one", "Opposite"), self.SW4, fade=0.3)
        self.win(c3.set_z_index(6), w("one", "take"), w("one", "exactly"), fade=0.25)
        self.win(c3b.set_z_index(6), w("one", "exactly"), self.SW4, fade=0.25)
        rule2 = self.card(label("only the tens leave", 24, INK, True), pad=(0.7, 0.34)).move_to([-1.2, -2.62, 0])
        self.win(rule2.set_z_index(6), w("full", "We"), w("one", "Same") - 0.2, fade=0.3)
        # the million lens
        self.build_lens()

    def build_lens(self):
        t0, t1 = w("million", "A") - 0.1, w("million", "No") + 0.9
        LC, LR = np.array([0.25, 0.35, 0]), 1.45
        disc = Circle(radius=LR).move_to(LC).set_fill(PANEL, 1).set_stroke(width=0)
        ring = Circle(radius=LR).move_to(LC).set_fill(opacity=0).set_stroke(ICE, 4)
        conn = Line(LC + np.array([LR, 0, 0]), [M, LC[1], 0]).set_stroke(ICE, 2, 0.7)
        zl = label("ZOOMED IN", 14, DIM, True, 2000).move_to(LC + np.array([0, LR - 0.38, 0]))
        self.win(VGroup(shadow(disc, (0.05, -0.1), 0.25, 0.6), disc, conn, ring, zl).set_z_index(6), t0, t1, fade=0.35)
        wx = LC[0] + 0.85
        tl = label("step 1,000,000", 18, INK, True).move_to([wx - 0.75, LC[1] + 0.42, 0]).set_z_index(8)
        self.win(tl, w("million", "million", 2) - 0.2, t1, fade=0.3)
        bf = label("before midnight", 14, ICE, True).move_to([wx - 0.62, LC[1] - 0.62, 0]).set_z_index(8)
        self.win(bf, w("million", "before") - 0.2, t1, fade=0.3)

        def fx():
            t = self.t()
            a = gate(t, t0, t0 + 0.35, t1 - 0.35, t1)
            g = VGroup()
            if a <= 0:
                return g
            z = 1.0 + 30 * ease((t - t0 - 0.2) / 1.6)
            # a self-similar comb streaming outward: zooming in on the steps near midnight
            ticks = []
            for j in range(-6, 30):
                ph = math.log(z) / math.log(1 / 0.62)
                dd = 0.75 * 0.62 ** (j - ph % 1.0)
                x = wx - dd
                if x < LC[0] - LR + 0.15 or dd < 0.01:
                    continue
                hh = 0.1
                if (x - LC[0]) ** 2 + 0.0 > (LR - 0.1) ** 2:
                    continue
                ticks.append(x)
            ya = LC[1] + 0.12
            if ticks:
                xa = np.array(ticks)
                g.add(segments(np.stack([xa, ya - 0.1 + 0 * xa, 0 * xa], 1), np.stack([xa, ya + 0.1 + 0 * xa, 0 * xa], 1),
                               stroke_color=DIM, stroke_width=2.5, stroke_opacity=a))
            g.add(Line([LC[0] - LR + 0.2, ya, 0], [wx, ya, 0]).set_stroke(DIM, 2, a))
            wl = Line([wx, LC[1] + 1.05, 0], [wx, LC[1] - 1.0, 0])
            g.add(wl.copy().set_stroke(ICE, 14, 0.15 * a), wl.set_stroke(ICE, 4, a))
            # the million's bar and its exit
            xm = wx - 0.75
            ba = clip01((t - w("million", "leaves") + 0.1) / 0.6) * a
            if ba > 0:
                yb = LC[1] - 0.2
                x0 = LC[0] - LR + 0.12
                g.add(Line([x0, yb, 0], [x0 + (xm - x0) * ease(ba), yb, 0]).set_stroke(AMBER, 16, 0.16 * a))
                g.add(Line([x0, yb, 0], [x0 + (xm - x0) * ease(ba), yb, 0]).set_stroke(AMBER, 6, a))
                if ba >= 1:
                    g.add(Line([xm, yb - 0.08, 0], [xm, yb + 0.08, 0]).set_stroke(ROSE, 5, a))
                    g.add(Line([xm, ya + 0.12, 0], [xm, yb + 0.1, 0]).set_stroke(INK, 2, 0.5 * a))
                ga = gate(t, w("million", "before") - 0.2, w("million", "before") + 0.2, t1 - 0.3, t1)
                if ga > 0:
                    br = Rectangle(width=wx - xm - 0.04, height=0.1).move_to([(xm + wx) / 2, yb - 0.32, 0])
                    g.add(br.set_fill(ICE, 0.45 * ga).set_stroke(width=0))
                na = clip01((t - w("million", "No")) / 0.25) * a
                if na > 0:
                    g.add(Circle(radius=0.12 + 0.1 * clip01((t - w("million", "No")) / 0.4)).move_to([xm, yb, 0]).set_fill(opacity=0).set_stroke(ROSE, 5, na))
            return g

        self.add(zr(fx, 7))

    # ================= hotel callback and the three jars =================
    def build_hotel(self):
        t_in, t_out = self.SW4 - 0.06, self.JARS + 0.4
        xs = [-5.5 + 1.3 * i for i in range(13)]
        yb = -1.55
        wall = Rectangle(width=FW + 2, height=4.1).move_to([0, yb + 2.05, 0]).set_fill(mix(BG, INK, 0.07), 1).set_stroke(width=0)
        band = Rectangle(width=FW + 2, height=0.5).move_to([0, yb + 3.85, 0]).set_fill(mix(BG, INK, 0.12), 1).set_stroke(width=0)
        roof = Line([-FW / 2 - 1, yb + 4.1, 0], [FW / 2 + 1, yb + 4.1, 0]).set_stroke(mix(INK, BG, 0.4), 5)
        ground = Line([-FW / 2 - 1, yb, 0], [FW / 2 + 1, yb, 0]).set_stroke(mix(INK, BG, 0.4), 4)
        pave = Rectangle(width=FW + 2, height=0.9).move_to([0, yb - 0.45, 0]).set_fill("#000000", 0.25).set_stroke(width=0)
        doors, wins_ = VGroup(), VGroup()
        for i, x in enumerate(xs):
            d = RoundedRectangle(width=0.78, height=1.6, corner_radius=0.1).move_to([x, yb + 0.8, 0])
            d.set_fill(mix(BG, AMBER, 0.24), 1).set_stroke(mix(INK, BG, 0.3), 3)
            doors.add(grounded(d, (0.04, -0.06), 0.1, 0.45))
            wn = RoundedRectangle(width=0.62, height=0.62, corner_radius=0.06).move_to([x, yb + 2.85, 0])
            wins_.add(wn.set_fill(mix(BG, ICE, 0.3), 1).set_stroke(mix(INK, BG, 0.3), 2))
        nums = VGroup(*[self.world(label(str(i + 1), 22, INK, True).move_to([x, yb + 1.92, 0])) for i, x in enumerate(xs) if x < FW / 2 + 0.5])
        sign = label("HOTEL  ·  ∞ ROOMS", 26, ICE, True, 2500).move_to([0, yb + 3.85, 0])
        g = VGroup(pave, wall, band, roof, ground, wins_, doors, nums, sign).set_z_index(1)
        self.win(g, t_in, t_out, fade=0.4)
        # same number of guests, before and after
        tag = label("GUESTS:  ∞", 26, INK, True, 1500)
        tagc = self.card(tag, pad=(0.6, 0.3)).move_to([4.6, 3.45, 0]).set_z_index(5)
        self.win(tagc, w("hotel", "Not") - 0.2, t_out, fade=0.3)
        arcs = VGroup()
        for x in xs[:10]:
            arcs.add(ArcBetweenPoints([x + 0.08, yb + 2.25, 0], [x + 1.22, yb + 2.25, 0], angle=-PI / 2.2).set_stroke(AMBER, 4))
        self.win(arcs.set_z_index(3), w("hotel", "who") - 0.1, t_out, fade=0.3)
        tr = w("hotel", "guest") + 0.4

        def fx():
            t = self.t()
            a = gate(t, t_in, t_in + 0.4, t_out - 0.4, t_out)
            g = VGroup()
            if a <= 0:
                return g
            items = []
            tw = w("hotel", "Remember")
            for i, x in enumerate(xs):
                la = clip01((t - tw - 0.09 * i) / 0.3) * a
                if la > 0 and x < FW / 2 + 0.5:
                    wn = RoundedRectangle(width=0.62, height=0.62, corner_radius=0.06).move_to([x, yb + 2.85, 0])
                    g.add(wn.set_fill(ICE, 0.5 * la).set_stroke(width=0),
                          wn.copy().set_fill(opacity=0).set_stroke(ICE, 14, 0.12 * la))
            for i, x in enumerate(xs):
                tp = w("hotel", "every") + 0.06 * i
                if t < tp:
                    continue
                u = clip01((t - tr - 0.04 * i) / 0.7)
                xx = x + 1.3 * ease(u)
                yy = yb + 0.3 + 0.6 * math.sin(PI * u) + 0.3 * (1 - clip01((t - tp) / 0.3))
                items.append((np.array([xx, yy, 0]), ball_tone(i * 3 + 1), None, a))
            tn = w("hotel", "A")
            if t >= tn:
                u1 = clip01((t - tn) / 0.5)
                u2 = clip01((t - tr - 0.25) / 0.7)
                xx = -7.6 + 1.0 * ease(u1) + (xs[0] - (-6.6)) * ease(u2)
                yy = yb + 0.3 + 0.6 * math.sin(PI * u2)
                items.append((np.array([xx, yy, 0]), AMBER, None, a))
            g.add(draw_balls(items, 0.3, numbers=False))
            return g

        self.add(zr(fx, 2))
        # the three jars: identical counts, different contents
        jars = [Jar(x, -1.7, 2.0, 2.55) for x in (-4.4, 0.0, 4.4)]
        self.jars3 = jars
        j_in, j_out = self.JARS, self.HB + 0.3
        for J in jars:
            self.win(J.back().set_z_index(1), j_in, j_out, fade=0.5)
            self.win(J.front().set_z_index(4), j_in, j_out, fade=0.5)
        for J, txt in zip(jars, ("smallest out", "biggest out", "ball after 1 out")):
            lab = label(txt, 22, AMBER, True).move_to([J.cx, -2.35, 0]).set_z_index(5)
            self.win(lab, w("hotel", "which") - 0.15, j_out, fade=0.3)
        tc = w("hotel", "cares")

        def jfx():
            t = self.t()
            a = gate(t, j_in, j_in + 0.5, j_out - 0.5, j_out)
            g = VGroup()
            if a <= 0:
                return g
            n = 1 + 4 * clip01((t - j_in - 0.2) / 1.6)
            txt = f"{9 * math.floor(n)}"
            hm = gate(t, w("hotel", "how") - 0.2, w("hotel", "many") + 0.1, tc - 0.2, tc + 0.3)
            for J in jars:
                g.add(vm(str_pts(txt, 0.42, (J.cx, 1.75)), mix(INK, ICE, hm), a))
            ca = clip01((t - tc) / 0.45) * a
            if ca > 0:
                g.add(jars[1].mass(5000, None, ca))
                g.add(draw_balls([(jars[2].pos(1), AMBER, "1", ca)], jars[2].r))
                for J, r in zip(jars, ("0", "∞")):
                    pts = str_pts(r, 0.55, (J.cx, J.by + 1.35))
                    g.add(VMobject().set_points(pts.copy()).set_fill(opacity=0).set_stroke(BG, 22, 0.85 * ca), vm(pts, AMBER, ca))
                p1 = jars[2].pos(1)
                g.add(Circle(radius=jars[2].r * 1.7).move_to(p1).set_fill(opacity=0).set_stroke(AMBER, 4, 0.85 * ca),
                      Circle(radius=jars[2].r * 2.6).move_to(p1).set_fill(opacity=0).set_stroke(AMBER, 12, 0.14 * ca))
            return g

        self.add(zr(jfx, 3))

    # ================= camera, transitions, hits, sound =================
    def camera_plan(self):
        # the one camera move: open close on the jar, pull out as the counter arrives
        self.shot(-0.2, np.array([-2.6, -0.2, 0]), 1.35, dur=0.05)
        self.wide(w("hook", "That's") - 0.7, dur=1.4)
        self.shot(self.t_fade_end + 0.2, np.array([-2.6, -0.2, 0]), 1.35, dur=1.6)
        q = label("?", 150, AMBER, True).move_to([JB.cx, JB.by + JB.H * 0.5, 0])
        qg = VGroup(glow(q, AMBER, 0.35, 0.3), q.set_opacity(0.55)).set_z_index(2)
        self.win(qg, 0.3, w("hook", "Ten") + 0.3, fade=0.5)
        for T in (self.T1, self.T2, self.T3, self.T4):
            self.transition(T, dur=0.8, sfx="whoosh")
        hk = dict(sparks=False, punch=False)
        self.hit(self.t_empty, (CNT_X, CNT_Y + 0.1), AMBER, 0.9, sfx="chime", note="G6", **hk)
        self.hit(w("reveal", "None"), (CJ.cx, CJ.by + 1.2), AMBER, 1.1, sfx="thud", **hk)
        self.hit(w("full", "Never"), (M + 0.3, ry(1)), AMBER, 1.1, sfx="chime", note="D6", **hk)
        self.hit(w("one", "exactly"), CJ.pos(1), AMBER, 0.7, sfx="chime", note="G5", **hk)
        self.hit(w("finale", "Littlewood"), (JB.cx, JB.by + 1.2), ICE, 0.6, **hk)
        self.hit(w("question", "Pause"), (JB.cx, JB.by + 1.6), AMBER, 0.6, **hk)
        self.hit(w("act2", "promise"), (JB.cx, JB.by + 1.6), AMBER, 0.6, **hk)
        self.hit(w("finale", "empty"), (CNT_X, CNT_Y + 0.1), AMBER, 0.7, sfx="chime", note="G6", **hk)
        # sound: landings, removals, bells
        for s in (self.s_hook, self.s_game, self.s_act2, self.s_fin):
            for n, t_in, dur, t_out in s.steps:
                for j in range(0, 10, 1 if dur >= 0.8 else 3):
                    self.sfx("tick", at=t_in + j * dur * 0.055 + dur * 0.5, note=["G5", "A5", "D6"][j % 3], soft=True)
                self.sfx("pop", at=t_out + 0.05)
        for tb in (self.t_mid1, w("question", "midnight")):
            self.sfx("chime", at=tb, note="D6")
        for a, b in ((w("hook", "Keep"), self.t_empty), (w("fits", "You"), self.t_mid1), (w("finale", "goes"), w("finale", "empty"))):
            self.sfx("riser", at=a, dur=b - a)
        self.sfx("riser", at=w("reveal", "which") - 0.3, dur=w("reveal", "None") - w("reveal", "which") + 0.3)
        self.sfx("thud", at=w("million", "No"))
        for k in range(12):
            self.sfx("tick", at=self.hops[k] if k < len(self.hops) else 0, note="E6", soft=True)
        self.sfx("pop", at=self.t_gone_n)
        for k in range(10):
            self.sfx("tick", at=0.1 + 0.16 * k, note=["G5", "A5", "D6"][k % 3], soft=True)
        tt, dt = w("hook", "forever"), 0.5
        while tt < self.t_empty - 0.05:
            self.sfx("tick", at=tt, note="G5", soft=False)
            tt += dt
            dt = max(0.07, dt * 0.88)
        self.sfx("thud", at=self.t_empty)
