"""23 people, a 50% chance two share a birthday.

Central device: the handshake loom. 23 guests sit in a ring inside a 365-day calendar dial; every pair of guests is
a thread (253 of them). A coin on the right is the probability meter: its orange wedge is the chance of a match,
its teal face the chance that everyone is different. Act two empties the room and the guests walk back in one at a
time, each one's threads to the seated guests (the birthdays it must dodge) lighting up, while the coin drains
through half. Everything is a pure function of the clock (chunk-safe).
"""
from __future__ import annotations

import numpy as np

from base import *

RC = np.array([-2.3, 0.3, 0.0])     # ring centre
RG, RD = 2.0, 2.62                   # guest ring radius, dial inner radius
CC = np.array([4.35, 0.62, 0.0])     # coin centre
CR = 1.42
READ = np.array([4.35, -1.18, 0.0])
LABEL = np.array([4.35, 2.42, 0.0])
HUDP = np.array([3.6, 3.3, 0.0])
BODY, HEAD = "#3A342C", "#8A7F6D"
CREAM = "#F7F1E5"
TEAL, ORANGE = ICE, AMBER
NDAY = 365
MONTHS = "JFMAMJJASOND"
_rng = np.random.default_rng(23)
DAYS = list(_rng.choice(NDAY, 23, replace=False)) + list(_rng.integers(0, NDAY, 47))
SKEW = np.array([1 + 0.5 * math.cos(2 * math.pi * (d - 255) / NDAY) + 0.18 * math.cos(4 * math.pi * (d - 20) / NDAY)
                 for d in range(NDAY)])
_UC = Circle(radius=1).points.copy()
ANA, BEN = 6, 15


def w(sec: str, word: str, k: int = 1) -> float:
    return cue(sec, word, k)


def nm(n: float) -> float:
    """Chance n people all have different birthdays."""
    return math.prod((NDAY - k) / NDAY for k in range(int(n)))


def lay(n: int, i: int) -> np.ndarray:
    th = -PI / 2 + TAU * i / n
    return RC + RG * np.array([math.cos(th), math.sin(th), 0.0])


def rr(n: int) -> float:
    return min(0.17, 0.4 * TAU * RG / n)


def day_dir(d: float) -> np.ndarray:
    ph = PI / 2 - TAU * d / NDAY
    return np.array([math.cos(ph), math.sin(ph), 0.0])


def discs(items) -> VGroup:
    """items: (centre, radius, colour, opacity). Same colour+opacity merge into one VMobject (cheap)."""
    buckets: dict = {}
    for c, r, col, op in items:
        if op <= 0.004 or r <= 0:
            continue
        buckets.setdefault((str(col), round(op, 2)), []).append(_UC * r + c)
    g = VGroup()
    for (col, op), pts in buckets.items():
        m = VMobject(fill_color=col, fill_opacity=op, stroke_width=0)
        m.set_points(np.concatenate(pts))
        g.add(m)
    return g


def rings(items, width=2.0) -> VGroup:
    buckets: dict = {}
    for c, r, col, op in items:
        if op > 0.004:
            buckets.setdefault((str(col), round(op, 2)), []).append(_UC * r + c)
    g = VGroup()
    for (col, op), pts in buckets.items():
        m = VMobject(stroke_color=col, stroke_width=width, stroke_opacity=op, fill_opacity=0)
        m.set_points(np.concatenate(pts))
        g.add(m)
    return g


def lines(items) -> VGroup:
    """items: (a, b, colour, opacity, width): grouped into segments() calls."""
    buckets: dict = {}
    for a, b, col, op, wd in items:
        if op > 0.004:
            buckets.setdefault((str(col), round(op, 2), round(wd, 1)), []).append((a, b))
    g = VGroup()
    for (col, op, wd), ab in buckets.items():
        A = np.array([x[0] for x in ab])
        B = np.array([x[1] for x in ab])
        g.add(segments(A, B, stroke_color=col, stroke_width=wd, stroke_opacity=op))
    return g


def txt(s: str, size: float, color, at, op: float = 1.0, font=MONO) -> VMobject:
    m = glyphs(s, size, color, font).move_to(at)
    if op < 1:
        m.set_fill(opacity=op)
    return m


def mix(c1, c2, a: float):
    return interpolate_color(ManimColor(c1), ManimColor(c2), max(0.0, min(1.0, a)))


class Birthday(BaseScene):
    def construct(self):
        self.init_stage()
        self.precompute()
        self.camera_plan()
        self.build()
        self.run_to(END)
        self.finish_stage()

    # ---------------- timing ----------------
    def precompute(self):
        T = {}
        T["type1"] = [0.15, w("hook", "people") - 0.05, w("hook", "one") - 0.05, w("hook", "room") - 0.05]
        T["type2"] = [w("hook", "two") - 0.05, w("hook", "share") - 0.05, w("hook", "a") - 0.05, w("hook", "birthday") - 0.05]
        T["up"] = w("hook", "About") - 0.55
        T["land"] = w("hook", "fifty-fifty")
        T["dial"] = w("problem", "year")
        T["bdays"] = w("problem", "birthdays")
        T["team"], T["team_out"] = w("problem", "Picture"), w("you", "step")
        T["you"] = w("you", "step")
        T["ask0"], T["ask1"] = w("you", "Ask"), w("you", "Twenty-two") + 0.8
        T["your"] = w("you", "Your")
        T["wrong"] = w("turn", "wrong")
        T["any"] = w("turn", "Anyone")
        T["first"] = w("pairs", "first")
        T["g1"], T["g2"] = w("pairs", "next"), w("pairs", "Then")
        T["gA"], T["gB"] = w("pairs", "All"), w("pairs", "one") + 0.2
        T["shakes"] = w("total", "handshakes")
        T["ana0"], T["ana1"] = w("total", "Ana") - 0.15, w("total", "Every")
        T["youre"], T["other"], T["room"] = w("contrast", "You're"), w("contrast", "other"), w("contrast", "room")
        T["chances"], T["seventy"] = w("false", "chances"), w("false", "seventy")
        T["try"], T["thirty"], T["nope"] = w("false", "Try"), w("false", "thirty"), w("false", "Chances", 2)
        T["dip1"] = speech_end("false") + 0.12
        T["sw1"] = T["dip1"] + 0.45
        T["flip"] = w("flip", "flip")
        # arrivals: guest c lands (sits) at L[c]
        L = {1: w("walk", "first"), 2: w("walk", "second"), 3: w("walk", "third"), 4: w("walk", "fourth")}
        for k, x in enumerate(np.linspace(w("walk", "Every"), w("walk", "risk"), 4)):
            L[5 + k] = float(x)
        L[9] = w("multiply", "together")
        L[10] = w("board", "Ten")
        for k, x in enumerate(np.linspace(w("board", "eighty-eight") + 0.7, w("board", "Fifteen"), 5)):
            L[11 + k] = float(x)
        for k, x in enumerate(np.linspace(w("board", "seventy-five") + 0.7, w("board", "Twenty"), 5)):
            L[16 + k] = float(x)
        L[21] = w("board", "falls")
        L[22] = w("payoff", "twenty-two")
        L[23] = w("payoff", "Forty-nine")
        self.L = L
        self.G = {c: (1.5 if c == 23 else 0.6) for c in L}
        T["below"], T["shared"] = w("payoff", "Below"), w("payoff", "shared")
        T["n30"], T["n50"], T["n70"] = w("more", "Thirty") - 0.3, w("more", "Fifty") - 0.3, w("more", "Seventy") - 0.3
        T["certain"], T["s66"] = w("more", "certain"), w("more", "sixty-six")
        T["dip2"] = speech_end("more") + 0.1
        T["sw2"] = T["dip2"] + 0.45
        T["equal"], T["bunch"], T["morelikely"] = w("caveat", "equally"), w("caveat", "bunch"), w("caveat", "That")
        T["twin"], T["even"], T["others"], T["same"] = w("twin", "twin"), w("twin", "even"), w("twin", "other"), w("twin", "same")
        T["math"], T["isnt"], T["hide"] = w("finale", "Mathematicians"), w("finale", "isn't"), w("finale", "hide")
        T["football"], T["pitch"] = w("finale", "football"), w("finale", "pitch")
        T["cflip"], T["coin"] = w("finale", "flip"), w("finale", "coin")
        T["dice0"], T["dice1"] = w("multiply", "Like"), w("board", "Watch") + 0.2
        T["streak"] = w("multiply", "streak")
        self.T = T

    # ---------------- camera ----------------
    def camera_plan(self):
        T = self.T
        ring, coin, you = np.array([-2.95, 0.15, 0]), np.array([4.2, 0.6, 0]), lay(23, 0)
        RZ, CZ = 1.22, 1.45
        self.shot(0.0, (0, 0.3), 1.0, dur=0.01)
        self.shot(T["up"], (0.75, 0.25), 0.98, dur=0.9)
        self.shot(T["dial"] - 0.2, ring, RZ, dur=0.6)
        self.shot(T["team"], ring, RZ, dur=0.5)
        self.shot(w("problem", "Nobody"), (0.75, 0.25), 1.0, dur=0.6)
        self.shot(T["you"], you + UP * 0.6, 1.9, dur=0.5)
        self.shot(T["ask0"], ring, RZ, dur=0.6)
        self.shot(T["your"] - 0.2, coin, CZ, dur=0.5)
        self.shot(T["wrong"] - 0.15, (0.75, 0.25), 1.0, dur=0.45)
        self.shot(w("pairs", "count"), ring, RZ, dur=0.55)
        self.shot(T["shakes"] - 0.1, (0.75, 0.25), 1.0, dur=0.4)
        self.shot(T["ana0"], (lay(23, ANA) + lay(23, BEN)) / 2, 1.55, dur=0.55)
        self.shot(T["ana1"], (0.75, 0.25), 1.0, dur=0.6)
        self.shot(T["youre"], you + UP * 0.9, 1.7, dur=0.5)
        self.shot(T["other"], ring, RZ, dur=0.6)
        self.shot(T["chances"] - 0.2, coin, CZ, dur=0.5)
        self.shot(T["try"], (0.75, 0.25), 1.0, dur=0.5)
        self.shot(T["sw1"], (0.75, 0.25), 1.0, dur=0.01)
        self.shot(T["flip"] - 0.3, coin, CZ, dur=0.45)
        self.shot(w("flip", "Find"), (0.75, 0.25), 1.0, dur=0.6)
        self.shot(self.L[1] - 0.8, RC + np.array([0.45, -0.55, 0]), 1.9, dur=0.55)
        self.shot(self.L[2] - 0.6, lay(23, 1) * 0.55 + ring * 0.45, 1.7, dur=0.5)
        self.shot(w("walk", "Three"), RC + np.array([0.7, -0.3, 0]), 1.5, dur=0.6)
        self.shot(w("walk", "Every") - 0.2, (0.75, 0.25), 1.0, dur=0.6)
        self.shot(w("multiply", "multiply") - 0.2, (2.4, 0.6), 1.15, dur=0.5)
        self.shot(T["dice0"], (3.7, 1.9), 1.55, dur=0.6)
        self.shot(T["dice1"] - 0.2, (0.75, 0.25), 1.0, dur=0.6)
        self.shot(w("payoff", "Then"), coin + RIGHT * 0.2, 1.35, dur=1.6, rate=rate_functions.ease_in_out_sine)
        self.shot(T["shared"], (0.75, 0.25), 1.0, dur=0.6)
        self.shot(T["n70"] - 0.2, ring, RZ, dur=0.6)
        self.shot(T["certain"], (0.75, 0.25), 1.0, dur=0.6)
        self.shot(T["sw2"], ring, RZ, dur=0.01)
        self.shot(T["morelikely"] - 0.2, coin, CZ, dur=0.5)
        self.shot(T["twin"], you + UP * 0.6, 1.9, dur=0.5)
        self.shot(T["even"] + 0.2, (0.75, 0.25), 1.0, dur=0.7)
        self.shot(T["same"], ring, RZ, dur=0.6)
        self.shot(T["math"] - 0.3, (0.75, 0.25), 1.0, dur=0.5)
        self.shot(T["football"], ring, RZ, dur=0.6)
        self.shot(T["cflip"] - 0.2, coin, CZ, dur=0.5)
        self.shot(T["coin"] + 1.4, (0.75, 0.25), 0.97, dur=2.6, rate=rate_functions.ease_in_out_sine)

    # ---------------- build ----------------
    def build(self):
        T = self.T
        self.add(redraw(self.dial_layer))
        self.months()
        self.add(redraw(self.thread_layer))
        self.add(redraw(self.guest_layer))
        self.add(redraw(self.center_layer))
        self.add(redraw(self.coin_layer))
        self.add(redraw(self.readout_layer))
        self.add(redraw(self.dice_layer))
        self.add(redraw(self.queue_layer))
        self.add(redraw(self.type_layer))
        self.cards()
        self.transition(T["dip1"], dur=0.9, sfx="whoosh")
        self.transition(T["dip2"], dur=0.9, sfx="whoosh")
        self.hit(T["wrong"], lay(23, 0), ORANGE, 0.7, sfx="chime", note="D6")
        self.hit(T["shakes"], RC, ORANGE, 1.0, sfx="thud")
        self.hit(T["flip"], CC, TEAL, 0.6, sparks=False, punch=False)
        self.hit(T["below"], CC, ORANGE, 1.1, sfx="thud")
        self.hit(T["math"], (0, 3.3), ORANGE, 0.7, sparks=False, sfx="chime", note="G6")
        for c, t in self.L.items():
            self.sfx("tick", at=t, note="G5", soft=True)
        self.sfx("pop", at=T["land"])
        for k in range(8):
            self.sfx("click", at=self.die_t(k) + 0.32)

    def months(self):
        g = VGroup()
        for m, ch in enumerate(MONTHS):
            d = (m + 0.5) * NDAY / 12
            g.add(self.world(Text(ch, font=MATH_FONT, font_size=19, color=DIM).move_to(RC + (RD + 0.42) * day_dir(d))))
        self.win(g, self.T["dial"] + 0.8, None, fade=0.6)

    def cards(self):
        T = self.T

        def card(s, t_in, t_out, color=INK, pos=HUDP, size=30, font=MONO):
            m = Text(s, font=font, font_size=size, color=color).move_to(pos)
            self.hud(m, t_in, t_out)
            return m

        card("11 + 11 + 1 = 23", w("problem", "referee"), w("problem", "Nobody") + 1.4)
        card("1 in 365, each", w("you", "Each"), T["your"] - 0.1)
        card("23 × 22 ÷ 2 = 253", w("total", "halved") - 0.4, T["ana0"] + 0.2, ORANGE)
        card("you: 22    the room: 231", T["other"], speech_end("contrast") + 0.5)
        card("253 ÷ 365 ≈ 70%", T["seventy"], T["try"] - 0.1)
        m = card("435 ÷ 365 = 119%", T["thirty"] + 0.4, T["dip1"] + 0.3, ROSE)
        strike = Line(m.get_left() + LEFT * 0.1, m.get_right() + RIGHT * 0.1).set_stroke(ROSE, 5)
        self.win(self.pin(strike), T["nope"], T["dip1"] + 0.3, fade=0.2)
        card("364 / 365 safe", w("walk", "Three"), T["g1"] * 0 + self.L[3] - 0.1, TEAL)
        card("363 / 365 safe", self.L[3], self.L[4] - 0.1, TEAL)
        card("362 / 365 safe", self.L[4], w("walk", "Every") + 0.4, TEAL)
        card("364/365 × 363/365 × 362/365 × …", w("multiply", "multiply"), T["dice0"] - 0.1, size=26)
        card("366 people > 365 days", T["s66"], T["dip2"] + 0.3, ORANGE)
        card("uneven days → more matches", T["morelikely"], speech_end("caveat") + 0.6)
        # finale title: THE BIRTHDAY PARADOX, and PARADOX struck through on "It isn't one"
        a = Text("THE BIRTHDAY", font=MATH_FONT, font_size=46, color=INK)
        b = Text("PARADOX", font=MATH_FONT, font_size=46, color=ORANGE).next_to(a, RIGHT, buff=0.3)
        title = VGroup(a, b).move_to([0, 3.25, 0])
        self.hud(title, T["math"], None, fade=0.4)
        st = Line(b.get_left() + LEFT * 0.12, b.get_right() + RIGHT * 0.12).set_stroke(INK, 6)
        self.win(self.pin(st), T["isnt"], None, fade=0.25)

    # ---------------- state ----------------
    def phase(self, t):
        return "A" if t < self.T["sw1"] else ("B" if t < self.T["sw2"] else "C")

    def count(self, t) -> float:
        """Phase B: guests seated (fractional while the latest one is gliding in)."""
        c = 0.0
        for k, Lk in self.L.items():
            g = self.G[k]
            c += ease((t - (Lk - g)) / g)
        return c

    def ring_n(self, t):
        """(n_from, n_to, a): the ring layout, which grows in 'more' (phase B) and for the 30-guest test (phase A)."""
        T = self.T
        if self.phase(t) == "A":
            a1, a2 = ease((t - T["thirty"] + 0.3) / 0.8), ease((t - T["nope"]) / 0.8)
            if a2 > 0:
                return 30, 23, a2
            return 23, 30, a1
        if self.phase(t) == "B":
            for t0, n0, n1 in ((T["n70"], 50, 70), (T["n50"], 30, 50), (T["n30"], 23, 30)):
                if t >= t0:
                    return n0, n1, ease((t - t0) / 0.9)
        return 23, 23, 1.0

    def positions(self, t):
        """[(pos, radius, alpha, index)] for every visible guest."""
        T = self.T
        ph = self.phase(t)
        n0, n1, a = self.ring_n(t)
        out = []
        r = rr(n0) + (rr(n1) - rr(n0)) * a
        for i in range(max(n0, n1)):
            if i < min(n0, n1):
                p, al = lay(n0, i) + (lay(n1, i) - lay(n0, i)) * a, 1.0
            elif n1 > n0:
                p, al = lay(n1, i), a
            else:
                p, al = lay(n0, i), 1 - a
            if ph == "A":
                ap = 0.02 + 0.03 * i
                al *= ease((t - ap) / 0.3)
                gm = ease((t - T["up"]) / 0.9)
                if gm < 1 and i < 23:
                    th = -PI / 2 + TAU * i / 23
                    p0 = np.array([5.45 * math.cos(th), 0.3 + 3.1 * math.sin(th), 0.0])
                    p = p0 + (p - p0) * gm
                if i >= 23:
                    al *= 0.55
                r_i = r * (1 + 0.35 * bump(t, ap, 0.45)) * (1 + 0.45 * (1 - ease((t - T["up"]) / 0.9)))
            elif ph == "B":
                if i < 23:
                    Lk, g = self.L[i + 1], self.G[i + 1]
                    s = ease((t - (Lk - g)) / g)
                    if s <= 0:
                        continue
                    p = p + (p - RC) / RG * 1.9 * (1 - s)
                    al *= min(1.0, s * 1.6)
                r_i = r
            else:
                r_i = r
            if al > 0.004:
                out.append((p, r_i, al, i))
        return out

    def guest_color(self, t, i):
        T = self.T
        ph = self.phase(t)
        team = 0.0
        if ph == "A":
            team = gate(t, T["team"], T["team"] + 0.45, T["team_out"] - 0.2, T["team_out"] + 0.25)
        elif ph == "C":
            team = ease((t - T["football"]) / 0.5)
        you = 0.0
        if ph == "A":
            you = ease((t - T["you"]) / 0.4)
        elif ph == "C":
            you = gate(t, T["twin"] - 0.2, T["twin"] + 0.2, T["math"] - 0.3, T["math"] + 0.1)
        body, head = BODY, HEAD
        if team > 0 and i < 23:
            if i <= 10:
                body, head = mix(BODY, TEAL, team), mix(HEAD, "#6FC2B6", team)
            elif i == 22:
                body, head = mix(BODY, CREAM, team), mix(HEAD, INK, team)
        if i == 0 and you > 0:
            body, head = mix(body, TEAL, you), mix(head, "#7FD0C4", you)
        if ph == "B" and i < 23:  # a newcomer glows teal as it sits, then settles
            Lk = self.L[i + 1]
            k = gate(t, Lk - 0.4, Lk, Lk + 0.5, Lk + 1.1)
            body = mix(body, TEAL, k)
        return body, head

    # ---------------- layers ----------------
    def guest_layer(self):
        t = self.t()
        ph = self.phase(t)
        pos = self.positions(t)
        sh, body, head, rim = [], [], [], []
        if ph == "B" and t < self.T["n30"] + 0.5:  # empty seats waiting for their guests
            seats = [(lay(23, i), rr(23), DIM, 0.45 * (1 - ease((t - self.T["n30"]) / 0.5))) for i in range(23)]
        else:
            seats = []
        for p, r, al, i in pos:
            b, h = self.guest_color(t, i)
            sh.append((p + np.array([0.04, -0.07, 0]), r * 1.22, "#000000", 0.08 * al))
            sh.append((p + np.array([0.03, -0.05, 0]), r * 1.06, "#000000", 0.10 * al))
            if i == 22 and str(b) != str(BODY):
                rim.append((p, r * 1.1, INK, al))
            body.append((p, r, b, al))
            head.append((p + np.array([0, 0.012, 0]), r * 0.52, h, al))
        g = VGroup(discs([(c, r, DIM, op * 0.3) for c, r, _, op in seats]), rings(seats, 1.6), discs(sh), discs(rim), discs(body), discs(head))
        # labels: YOU, the birthday tags you collect, Ana and Ben
        T = self.T
        you_a = 0.0
        if ph == "A":
            you_a = gate(t, T["you"] + 0.2, T["you"] + 0.6, T["dip1"], T["dip1"] + 0.3)
        elif ph == "C":
            you_a = gate(t, T["twin"], T["twin"] + 0.4, T["math"] - 0.3, T["math"])
        if you_a > 0:
            g.add(txt("YOU", 22, TEAL, lay(23, 0) + DOWN * 0.42, you_a, MATH_FONT))
        if ph == "A":
            tag_a = gate(t, T["ask0"], T["ask0"] + 0.2, T["wrong"] - 0.3, T["wrong"])
            if tag_a > 0:
                for j in range(1, 23):
                    tj = self.ask_t(j) + 0.3
                    a = tag_a * ease((t - tj) / 0.25)
                    if a > 0:
                        d = int(DAYS[j])
                        lab = f"{'JFMAMJJASOND'[min(11, d * 12 // NDAY)]}{1 + d % 30}"
                        out = (lay(23, j) - RC) / RG
                        g.add(self.world(txt(lab, 15, DIM, lay(23, j) - out * 0.42, a)))
            na = gate(t, T["ana0"], T["ana0"] + 0.3, T["ana1"] + 0.3, T["ana1"] + 0.7)
            if na > 0:
                for i, nm_ in ((ANA, "Ana"), (BEN, "Ben")):
                    out = (lay(23, i) - RC) / RG
                    g.add(txt(nm_, 26, ORANGE, lay(23, i) - out * 0.5, na, MATH_FONT))
        return g

    def ask_t(self, j):
        T = self.T
        return T["ask0"] + (T["ask1"] - T["ask0"]) * (j - 1) / 21

    def group_t(self, g):
        T = self.T
        if g == 1:
            return T["g1"]
        if g == 2:
            return T["g2"]
        return T["gA"] + (T["gB"] - T["gA"]) * ((g - 3) / 18) ** 0.75

    def thread_layer(self):
        t = self.t()
        T = self.T
        ph = self.phase(t)
        pos = {i: p for p, r, al, i in self.positions(t)}
        al_of = {i: al for p, r, al, i in self.positions(t)}
        items, top = [], []
        if ph == "A":
            first = bump(t, T["first"] - 0.1, 1.0)
            flash = bump(t, T["shakes"] - 0.05, 1.3)
            yw = 2.2 + 1.2 * gate(t, T["youre"], T["youre"] + 0.4, T["room"] + 1.0, T["room"] + 1.6)
            oth = gate(t, T["other"], T["other"] + 0.6, T["room"] + 1.0, T["room"] + 1.6)
            fade_out = 1 - ease((t - T["dip1"]) / 0.4)
            for j in range(1, 23):  # your threads
                f = ease((t - self.ask_t(j)) / 0.35)
                if f > 0 and 0 in pos and j in pos:
                    a, b = pos[0], pos[j]
                    items.append((a, a + (b - a) * f, mix(TEAL, ORANGE, first), 0.8 * fade_out, yw))
            for g in range(1, 22):  # the handshake walk: guest g's new threads
                tg = self.group_t(g)
                sweep = 0.7 if g <= 2 else 0.32
                for j in range(g + 1, 23):
                    f = ease((t - tg - 0.025 * (j - g)) / sweep)
                    if f <= 0 or g not in pos or j not in pos:
                        continue
                    a, b = pos[g], pos[j]
                    hot = 1 - ease((t - tg - sweep - 0.3) / 0.6)
                    col = mix(mix(INK, ORANGE, max(hot, oth * 0.7)), ORANGE, flash)
                    items.append((a, a + (b - a) * f, col, (0.3 + 0.5 * max(hot, flash, oth * 0.6)) * fade_out,
                                  1.4 + 1.2 * max(hot, flash)))
            if 0 in pos:  # the turn: anyone and anyone
                rng = np.random.default_rng(5)
                for k in range(6):
                    i, j = rng.choice(np.arange(1, 23), 2, replace=False)
                    a_ = gate(t, T["any"] - 0.6 + 0.42 * k, T["any"] - 0.45 + 0.42 * k, T["any"] - 0.1 + 0.42 * k,
                              T["any"] + 0.25 + 0.42 * k)
                    if a_ > 0:
                        top.append((pos[i], pos[j], ORANGE, 0.9 * a_, 3.2))
            na = gate(t, T["ana0"], T["ana0"] + 0.3, T["ana1"] + 0.3, T["ana1"] + 0.7)
            if na > 0:
                top.append((pos[ANA], pos[BEN], ORANGE, na, 5.5))
            n0, n1, a = self.ring_n(t)  # the 30-guest test: the extra threads, in rose
            if max(n0, n1) > 23:
                for i in range(30):
                    for j in range(max(i + 1, 23), 30):
                        if i in pos and j in pos:
                            top.append((pos[i], pos[j], ROSE, 0.35 * min(al_of[i], al_of[j]), 1.3))
        elif ph == "B":
            n0, n1, a = self.ring_n(t)
            big = max(n0, n1) > 23
            keys = sorted(pos)
            for x, i in enumerate(keys):
                for j in keys[x + 1:]:
                    if big:
                        al = 0.38 * 23 / max(n0, n1) * min(al_of[i], al_of[j])
                        items.append((pos[i], pos[j], INK, al, 1.0))
                        continue
                    late = max(i, j)  # the newcomer draws a thread to everyone already seated
                    Lk = self.L[late + 1]
                    f = ease((t - Lk + 0.15) / 0.45)
                    if f <= 0:
                        continue
                    hot = 1 - ease((t - Lk - 0.6) / 0.8)
                    a_, b_ = (pos[late], pos[min(i, j)])
                    items.append((a_, a_ + (b_ - a_) * f, mix(INK, ORANGE, hot), 0.28 + 0.5 * hot, 1.3 + 1.4 * hot))
        else:
            flash = max(bump(t, T["same"] - 0.1, 1.4), 0.8 * bump(t, T["hide"] - 0.1, 1.6))
            a0 = ease((t - T["sw2"]) / 0.5)
            for i in range(23):
                for j in range(i + 1, 23):
                    col = mix(INK, ORANGE, flash)
                    if i == 0 and T["twin"] < t < T["math"]:
                        col = TEAL
                    items.append((pos[i], pos[j], col, (0.26 + 0.5 * flash) * a0, 1.3 + 1.4 * flash))
        return VGroup(lines(items), lines(top))

    def dial_layer(self):
        t = self.t()
        T = self.T
        ph = self.phase(t)
        sweep = ease((t - T["dial"]) / 1.4)
        if sweep <= 0:
            return VGroup()
        taken, fresh = {}, {}
        if ph == "A":
            for i in range(23):
                a = ease((t - T["bdays"] - 0.05 * i) / 0.3)
                if a > 0:
                    taken[int(DAYS[i])] = a
        elif ph == "B":
            n0, n1, a = self.ring_n(t)
            n = max(n0, n1)
            for i in range(n):
                if i < 23:
                    Lk = self.L[i + 1]
                    s = ease((t - Lk + 0.1) / 0.3)
                    if s > 0:
                        taken[int(DAYS[i])] = s
                        fr = gate(t, Lk - 0.1, Lk + 0.15, Lk + 0.6, Lk + 1.2)
                        if fr > 0:
                            fresh[int(DAYS[i])] = fr
                else:
                    taken[int(DAYS[i])] = a if i >= min(n0, n1) else 1.0
            allin = ease((t - T["certain"]) / 1.3)
        else:
            for i in range(23):
                taken[int(DAYS[i])] = 1.0
        allin = ease((t - T["certain"]) / 1.3) if ph == "B" else 0.0
        skew = gate(t, T["bunch"] - 0.2, T["bunch"] + 0.8, T["twin"] - 0.5, T["twin"]) if ph == "C" else 0.0
        dodge = 0.0
        if ph == "B" and t < T["n30"]:  # while a guest walks in, the days it must dodge flash rose
            for k, Lk in self.L.items():
                dodge = max(dodge, gate(t, Lk - 0.55, Lk - 0.3, Lk - 0.05, Lk + 0.25) if k > 1 else 0.0)
        items = []
        for d in range(NDAY):
            if d / NDAY > sweep:
                break
            u = day_dir(d)
            base = 0.11 * (1 + (SKEW[d] - 1) * 3.2 * skew)
            tk = taken.get(d, 0.0)
            col, op, ln, wd = DIM, 0.5, base, 2.0
            if allin > d / NDAY:
                col, op, ln, wd = ORANGE, 0.85, 0.2, 2.6
            if tk > 0:
                col = mix(DIM, ROSE if dodge > 0.5 and d not in fresh else ORANGE, tk)
                op, ln, wd = 0.5 + 0.45 * tk, base + 0.17 * tk, 2.0 + 1.6 * tk
            if d in fresh:
                col, ln, wd = mix(col, TEAL, fresh[d]), ln + 0.12 * fresh[d], wd + 1.2 * fresh[d]
            items.append((RC + RD * u, RC + (RD + ln) * u, col, op, wd))
        g = VGroup(lines(items))
        rim = Circle(radius=RD - 0.06).move_to(RC).set_stroke(DIM, 1.4, opacity=0.35 * sweep).set_fill(opacity=0)
        g.add_to_back(rim)
        if ph == "B":  # leader from a newcomer to its day
            for k, Lk in self.L.items():
                a = gate(t, Lk - 0.1, Lk + 0.15, Lk + 0.5, Lk + 0.9)
                if a > 0:
                    d = int(DAYS[k - 1])
                    p = lay(23, k - 1)
                    g.add(DashedLine(p, RC + RD * day_dir(d), dash_length=0.06).set_stroke(TEAL, 2.2, opacity=a)
                          if False else segments(np.array([p]), np.array([RC + RD * day_dir(d)]),
                                                 stroke_color=TEAL, stroke_width=2.4, stroke_opacity=a))
        return g

    def center_layer(self):
        t = self.t()
        T = self.T
        ph = self.phase(t)
        g = VGroup()
        if ph == "A":
            a = gate(t, T["first"] - 0.2, T["first"] + 0.1, T["dip1"], T["dip1"] + 0.3)
            if a <= 0:
                return g
            n = 22 * ease((t - T["first"] + 0.2) / 0.3)
            for k in range(1, 22):
                tg = self.group_t(k)
                n += (22 - k) * ease((t - tg) / (0.7 if k <= 2 else 0.32))
            n = int(round(n))
            hot = bump(t, T["shakes"] - 0.05, 1.0)
            col = mix(INK, ORANGE, max(hot, 1.0 if n == 253 else 0.0))
            g.add(txt(f"{n}", 58 + 14 * hot, col, RC + UP * 0.12, a))
            g.add(txt("handshakes", 22, DIM, RC + DOWN * 0.48, a * ease((t - T["first"]) / 0.4), MATH_FONT))
        elif ph == "B":
            a = ease((t - self.L[1] + 0.4) / 0.4) * (1 - ease((t - T["dip2"]) / 0.3))
            if a <= 0:
                return g
            n0, n1, s = self.ring_n(t)
            n = int(round(self.count(t))) if n1 == 23 else int(round(n0 + (n1 - n0) * s))
            if t > T["s66"]:
                n = 366
            g.add(txt(f"{n}", 84, ORANGE if n >= 366 else INK, RC + UP * 0.18, a))
            g.add(txt("in the room", 26, DIM, RC + DOWN * 0.55, a, MATH_FONT))
        else:
            a = ease((t - T["same"] + 0.2) / 0.4)
            if a > 0:
                hot = max(bump(t, T["same"] - 0.05, 1.0), bump(t, T["hide"], 1.2))
                g.add(txt("253", 58 + 12 * hot, ORANGE, RC + UP * 0.12, a))
                g.add(txt("handshakes", 22, DIM, RC + DOWN * 0.48, a, MATH_FONT))
        return g

    # the coin: p = chance of a match (orange wedge, clockwise from the top)
    def coin_state(self, t):
        """(visible, lift y, flip angle, p_match, face)"""
        T = self.T
        ph = self.phase(t)
        vis = ease((t - T["up"]) / 0.2)
        y = 0.0
        if t < T["land"] + 0.5:  # the drop: falls, then a small bounce
            a = (t - T["up"]) / (T["land"] - T["up"])
            y = 5.0 * (1 - min(1, max(0, a)) ** 2) if a < 1 else 0.22 * math.sin(PI * min(1, (t - T["land"]) / 0.35))
        flip, face, p = 0.0, True, 0.5
        if ph == "A":
            p = 0.5 + (0.0586 - 0.5) * ease((t - T["your"] - 0.1) / 0.8)
            if t > T["wrong"] - 0.2:
                flip = PI * ease((t - T["wrong"] + 0.2) / 0.55)
            if t > T["chances"] - 0.2:
                flip = PI + PI * ease((t - T["chances"] + 0.2) / 0.55)
                p = 0.6931 * ease((t - T["chances"] - 0.2) / (T["seventy"] - T["chances"]))
                p += (1.1918 - 0.6931) * ease((t - T["thirty"] - 0.1) / 0.9)
            if t > T["nope"]:
                flip = TAU + PI * ease((t - T["nope"] - 0.4) / 0.55)
            y += 0.12 * math.sin(TAU * 7 * (t - w("false", "Not"))) * bump(t, w("false", "Not"), 0.6)
        elif ph == "B":
            flip = PI * (1 + 3 * ease((t - T["flip"] + 0.15) / 0.9))  # lands face up: everyone different, 100%
            y = 0.9 * bump(t, T["flip"] - 0.15, 0.9)
            p = 1 - self.p_diff(t)
            n0, n1, s = self.ring_n(t)
            if n1 > 23:
                p = (1 - nm(n0)) + ((1 - nm(n1)) - (1 - nm(n0))) * s
            if t > T["certain"]:
                p = p + (1 - p) * ease((t - T["s66"]) / 0.8)
        else:
            p = 1 - nm(23)
            vis = 1 - ease((t - T["even"] + 0.3) / 0.4)
            back = ease((t - speech_end("twin") - 0.4) / 0.4)
            vis = max(vis, back)
            if t > speech_end("twin"):
                flip = PI if t < T["cflip"] - 0.1 else PI + 3 * PI * ease((t - T["cflip"] + 0.1) / (T["coin"] + 0.5 - T["cflip"]))
                y = 1.3 * bump(t, T["cflip"] - 0.1, T["coin"] + 0.6 - T["cflip"])
        face = math.cos(flip) >= 0
        vis *= 1 - 0.8 * gate(t, T["dice0"], T["dice0"] + 0.4, T["dice1"] - 0.4, T["dice1"])
        return vis, y, flip, p, face

    def p_diff(self, t):
        c, p = 0, 1.0
        for k, Lk in self.L.items():
            g = self.G[k]
            s = ease((t - (Lk - 0.5 * g)) / (0.5 * g))
            p = nm(k - 1) + (nm(k) - nm(k - 1)) * s if s < 1 else nm(k)
            if s < 1:
                return p
        return p

    def coin_layer(self):
        t = self.t()
        vis, y, flip, p, face = self.coin_state(t)
        if vis <= 0.004:
            return VGroup()
        sx = max(0.03, abs(math.cos(flip)))
        c = CC + UP * y
        g = VGroup()
        h = max(0.0, y)
        for k, (rk, op) in enumerate(((1.16, 0.07), (1.06, 0.09), (0.98, 0.1))):
            sh = Ellipse(width=2 * CR * rk * max(sx, 0.35), height=0.5 * CR * rk, stroke_width=0, fill_color="#000000",
                         fill_opacity=op * vis / (1 + 0.5 * h)).move_to(CC + np.array([0.12 + 0.05 * h, -CR * 0.98 - 0.02, 0]))
            g.add(sh)
        coin = VGroup()
        edge = Circle(radius=CR).set_fill("#5B4E3C", 1).set_stroke(width=0).shift(DOWN * 0.07)
        coin.add(edge)
        if face:
            base = Circle(radius=CR).set_fill(TEAL, 1).set_stroke(width=0)
            coin.add(base)
            pm = min(p, 1.0)
            if pm > 0.001:
                coin.add(AnnularSector(inner_radius=0, outer_radius=CR, angle=-TAU * pm, start_angle=PI / 2,
                                       fill_color=ORANGE, fill_opacity=1, stroke_width=0))
            if p > 1.0:  # overflow past 100 %: a rose band wrapping around the outside
                coin.add(AnnularSector(inner_radius=CR + 0.08, outer_radius=CR + 0.26, angle=-TAU * (p - 1),
                                       start_angle=PI / 2, fill_color=ROSE, fill_opacity=1, stroke_width=0))
            half = Line(UP * CR, DOWN * CR).set_stroke(CREAM, 2.5, opacity=0.6)
            coin.add(half)
        else:
            coin.add(Circle(radius=CR).set_fill("#2E2922", 1).set_stroke(width=0))
            coin.add(glyphs("?", 120, CREAM, MATH_FONT).move_to(ORIGIN))
        coin.add(Circle(radius=CR * 0.88).set_stroke(CREAM, 2.0, opacity=0.45).set_fill(opacity=0))
        coin.add(Circle(radius=CR).set_stroke(INK, 4.5).set_fill(opacity=0))
        coin.add(Arc(radius=CR * 0.8, start_angle=PI * 0.6, angle=PI * 0.28).set_stroke(WHITE, 5, opacity=0.35))
        coin.stretch(sx, 0, about_point=ORIGIN).shift(c)
        g.add(coin)
        if vis < 1:
            for m in g.family_members_with_points():
                m.set_fill(opacity=m.get_fill_opacity() * vis, family=False)
                m.set_stroke(opacity=m.get_stroke_opacity() * vis, family=False)
        return g

    def readout_layer(self):
        t = self.t()
        T = self.T
        ph = self.phase(t)
        vis, y, flip, p, face = self.coin_state(t)
        a = vis * ease((t - T["land"] + 0.1) / 0.3)
        if a <= 0.004:
            return VGroup()
        s, col, lab = "", ORANGE, ""
        if ph == "A":
            if t < T["your"]:
                s, lab = "≈50/50", "a shared birthday"
            elif t < T["wrong"]:
                s, lab = f"{p * 100:.0f}%", "your own twin"
            elif t < T["chances"]:
                s, lab, col = "?", "any two people", INK
            elif t < T["nope"] + 0.4:
                s, lab = (f"{p * 100:.0f}%" if t < T["seventy"] + 0.2 or t > T["thirty"] else "≈ 70%"), "adding the chances"
                if p > 1.0:
                    col = ROSE
            else:
                s, lab, col = "?", "any two people", INK
        elif ph == "B":
            if t < T["shared"]:
                q = 1 - p
                s, lab, col = f"{q * 100:.0f}%", "all different", TEAL
            else:
                s, lab = (f"{p * 100:.1f}%" if p > 0.99 else f"{p * 100:.0f}%"), "a shared birthday"
        else:
            if t < speech_end("twin"):
                s, lab = f"{p * 100:.0f}%", "a shared birthday"
            elif t < T["coin"] + 0.5:
                s, lab, col = "?", "", INK
            else:
                s, lab = f"{p * 100:.1f}%", ""
        g = VGroup()
        pop = bump(t, T["below"], 0.6) + bump(t, T["land"], 0.4)
        if s != "?":
            g.add(txt(s, 50 * (1 + 0.18 * pop), col, READ, a))
        la = a * (1 - gate(t, T["dice0"] - 0.3, T["dice0"], T["dice1"] - 0.3, T["dice1"]))
        if lab and la > 0.004:
            g.add(txt(lab, 21, DIM, LABEL, la, MATH_FONT))
        return g

    # dice: dodging the six, roll after roll
    def die_t(self, k):
        return self.T["dice0"] + 0.4 + 0.42 * k

    def dice_layer(self):
        t = self.t()
        T = self.T
        a = gate(t, T["dice0"], T["dice0"] + 0.3, T["dice1"] - 0.3, T["dice1"])
        if a <= 0:
            return VGroup()
        faces = [3, 1, 5, 2, 4, 2, 5, 3]
        pips = {1: [(0, 0)], 2: [(-1, 1), (1, -1)], 3: [(-1, 1), (0, 0), (1, -1)], 4: [(-1, 1), (1, 1), (-1, -1), (1, -1)],
                5: [(-1, 1), (1, 1), (0, 0), (-1, -1), (1, -1)], 6: [(-1, 1), (1, 1), (-1, 0), (1, 0), (-1, -1), (1, -1)]}
        g, landed = VGroup(), 0
        S = 0.5
        for k in range(8):
            t0 = self.die_t(k)
            s = (t - t0) / 0.35
            if s <= 0:
                continue
            x = 1.15 + 0.72 * k
            c = np.array([x, 3.25, 0])
            rolling = s < 1
            f = faces[k] if not rolling else 1 + int((t * 23 + k * 3) % 6)
            ang = (1 - ease(s)) * PI * 1.5 if rolling else 0.0
            c = c + UP * 0.35 * math.sin(PI * min(1, s)) * (1 if rolling else 0)
            sq = RoundedRectangle(corner_radius=0.08, width=S, height=S).set_fill(CREAM, a).set_stroke(INK, 2.5, opacity=a)
            shd = RoundedRectangle(corner_radius=0.08, width=S, height=S).set_fill("#000000", 0.12 * a).set_stroke(width=0)
            shd.shift(np.array([0.04, -0.07, 0]))
            pc = TEAL if not rolling else INK
            pp = discs([(np.array([u * 0.14, v * 0.14, 0]), 0.045, pc, a) for u, v in pips[f]])
            die = VGroup(sq, pp).rotate(ang)
            g.add(shd.move_to(c + np.array([0.04, -0.07, 0])), die.move_to(c))
            if not rolling:
                landed += 1
        if landed:
            hot = ease((t - T["streak"]) / 0.4)
            g.add(txt(f"{landed} safe in a row: {100 * (5 / 6) ** landed:.0f}%", 24, mix(INK, ORANGE, hot),
                      np.array([3.67, 2.55, 0]), a))
        return g

    # twin: 253 other people queue out of you
    def queue_layer(self):
        t = self.t()
        T = self.T
        if self.phase(t) != "C":
            return VGroup()
        a_out = 1 - ease((t - speech_end("twin") - 0.2) / 0.5)
        if t < T["even"] or a_out <= 0:
            return VGroup()
        src = lay(23, 0)
        items, n = [], 0
        for i in range(253):
            ti = T["even"] + (T["others"] - T["even"] + 0.3) * i / 252
            s = ease((t - ti) / 0.6)
            if s <= 0:
                break
            row, col = divmod(i, 23)
            if row % 2:
                col = 22 - col
            slot = np.array([1.05 + col * 0.25, 2.75 - row * 0.5, 0])
            p = src + (slot - src) * s + UP * 0.6 * math.sin(PI * s)
            items.append((p, 0.075, mix(TEAL, BODY, s), a_out))
            n += 1 if s > 0.5 else 0
        hot = bump(t, T["same"] - 0.05, 1.0)
        g = VGroup(discs(items))
        g.add(txt(f"{n} others", 30 + 6 * hot, mix(INK, ORANGE, max(hot, 1.0 if n == 253 else 0.0)),
                  np.array([4.3, 3.45, 0]), a_out))
        return g

    # the opening question, typed word by word
    def type_layer(self):
        t = self.t()
        T = self.T
        out = ease((t - T["dial"] + 0.3) / 0.5)
        if out >= 1:
            return VGroup()
        up = ease((t - T["up"]) / 0.8)
        g = VGroup()
        for line, times, y0 in ((["23", "people.", "One", "room."], T["type1"], 0.95),
                                (["Two", "share", "a", "birthday?"], T["type2"], -0.3)):
            size = 64
            ws = [glyphs(s, size, INK, MATH_FONT) for s in line]
            gap = 0.28
            total = sum(m.width for m in ws) + gap * (len(ws) - 1)
            x = -total / 2
            for m, s, tw in zip(ws, line, times):
                a = ease((t - tw) / 0.18) * (1 - out)
                if a > 0:
                    col = ORANGE if s in ("23", "birthday?") else INK
                    m.set_fill(col, a)
                    m.move_to([x + m.width / 2, y0 - 0.12 * (1 - ease((t - tw) / 0.25)), 0])
                    g.add(m)
                x += m.width + gap
        if len(g):
            cur_on = (int(t * 2.4) % 2 == 0) and t < T["up"]
            last = g[-1]
            if cur_on:
                g.add(Rectangle(width=0.06, height=0.75, stroke_width=0, fill_color=ORANGE, fill_opacity=1)
                      .next_to(last, RIGHT, buff=0.12))
        g.scale(1 - 0.48 * up, about_point=ORIGIN).shift(UP * 3.0 * up + RIGHT * 0.75 * up)
        return g
