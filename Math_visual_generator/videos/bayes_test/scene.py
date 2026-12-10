"""A 99% accurate test says you're sick. You probably aren't. (Bayes), guess_first / awe.

One persistent night world the camera travels across, left to right: the question desk (a typed question, the
result letter and a 0-100 likelihood meter), the hillside town (every person one window light; central device:
the lighthouse test, whose beam sweeps the town and hands each flagged window an amber letter), the room where the
positives gather, and the common-illness town. Wipes swap in the 10,000-person town with its second, ice-blue
lighthouse, the stadium scanner, and finally the callback to the first town.
Colour roles: amber = positive letter (accent), rose = really sick, ice = healthy / the second test.
"""
from __future__ import annotations

from base import *  # noqa: F401,F403

QX, TX, RX, CX, SX = -16.0, 0.0, 13.6, 27.2, 44.0   # desk, town, room, common town, stadium (world x)
WIN = "#F3D9A4"                                     # an ordinary lit window
HILL0, HILL1, HILL2 = "#0D121C", "#111827", "#151D2C"
PAPER = "#E9E4DA"
LAMP = np.array([-6.55, 1.12, 0.0])                 # the lighthouse lamp
LAMP2 = np.array([7.75, 1.55, 0.0])
NX, NY = 4.2, 2.05                                  # the opening's number in the sky                 # the second (ice) lighthouse, beside the room


def w(sec, word, k=1):
    return cue(sec, word, k)


def se(sec):
    return speech_end(sec)


_REF = {}


def _ref(kind, font):
    key = (kind, font)
    if key not in _REF:
        _REF[key] = (Text("Hg", font=font, font_size=48) if kind == "t" else glyphs("Hg", 48, INK, font)).height
    return _REF[key]


def txt(s, h, color=INK, font=None) -> Text:
    """Static text whose line height (an "Hg") is h."""
    font = font or MONO
    return Text(s, font=font, color=color, font_size=48).scale(h / _ref("t", font))


def big(s, h, color=INK) -> Text:
    return txt(s, h, color, MATH_FONT)


def gl(s, h, color=INK, font=None) -> VMobject:
    font = font or MONO
    return glyphs(s, 48, color, font).scale(h / _ref("g", font))


def ramp(t, a, dur):
    return ease((t - a) / dur)


# ---------- many small shapes as one VMobject ----------
_SQ = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1], [-1, -1]], float) / 2


def squares(P, s, color, op=1.0) -> VMobject:
    m = VMobject(fill_color=color, fill_opacity=op, stroke_width=0)
    P = np.asarray(P, float).reshape(-1, 2)
    if len(P):
        s = np.broadcast_to(np.asarray(s, float), (len(P),))[:, None, None]
        a = P[:, None, :] + _SQ[None, :-1] * s
        b = P[:, None, :] + _SQ[None, 1:] * s
        q = np.stack([a, a + (b - a) / 3, a + 2 * (b - a) / 3, b], axis=2).reshape(-1, 2)
        m.set_points(np.c_[q, np.zeros(len(q))])
    return m


def halo_sq(P, s, color, op=0.5):
    """A soft glow around little squares: three growing translucent squares."""
    return VGroup(*[squares(P, s * k, color, op * f) for k, f in ((4.2, 0.10), (2.6, 0.22), (1.7, 0.4))])


def _pts(mob):
    return np.concatenate([m.points for m in mob.family_members_with_points()])


_FIG = None
_LET = None


def fig_pts():
    global _FIG, _LET
    if _FIG is None:
        head = Circle(radius=0.135).move_to([0, 0.33, 0])
        body = RoundedRectangle(width=0.4, height=0.42, corner_radius=0.17).move_to([0, -0.08, 0])
        _FIG = np.concatenate([_pts(head), _pts(body)])
        _LET = _pts(Rectangle(width=0.22, height=0.15).rotate(0.18).move_to([0.27, -0.1, 0]))
    return _FIG, _LET


def figures(P, scale, color, op=1.0, letters=None) -> VGroup:
    """People (head + body) at points P, as one VMobject; letters: colour of the letter each holds (or None)."""
    F, L = fig_pts()
    P = np.asarray(P, float).reshape(-1, 2)
    g = VGroup()
    if not len(P):
        return g
    body = VMobject(fill_color=color, fill_opacity=op, stroke_width=0)
    body.set_points(np.concatenate([F * scale + [p[0], p[1], 0] for p in P]))
    g.add(body)
    if letters:
        let = VMobject(fill_color=letters, fill_opacity=op, stroke_color=BG, stroke_width=1.2 * scale, stroke_opacity=op)
        let.set_points(np.concatenate([L * scale + [p[0], p[1], 0] for p in P]))
        g.add(let)
    return g


def ridge(x):
    return 0.42 + 0.42 * np.sin(0.5 * x + 0.6) + 0.18 * np.sin(1.27 * x + 2.0)


def town_points(n, spacing, seed):
    rng = np.random.default_rng(seed)
    xs = np.arange(-5.2, 5.9, spacing)
    ys = np.arange(-2.45, 1.4, spacing)
    X, Y = np.meshgrid(xs, ys)
    P = np.c_[X.ravel(), Y.ravel()] + rng.uniform(-0.3, 0.3, (X.size, 2)) * spacing
    top = ridge(P[:, 0]) - 0.22
    P = P[P[:, 1] < top]
    # a town thins out up the slope and toward its edges: weight by depth below the ridge and by distance to centre
    depth = np.clip((ridge(P[:, 0]) - 0.22 - P[:, 1]) / 1.2, 0, 1)
    edge = np.clip(1.25 - np.abs(P[:, 0] - 0.3) / 5.2, 0, 1)
    wgt = (0.25 + 0.75 * depth) * (0.35 + 0.65 * edge) + 1e-6
    assert len(P) >= n, (len(P), n)
    return P[np.sort(rng.choice(len(P), n, replace=False, p=wgt / wgt.sum()))]


def beam(apex, theta, color, length=15.0, k=1.0):
    g = VGroup()
    for hw, op in ((0.2, 0.035), (0.11, 0.07), (0.05, 0.13)):
        d0 = np.array([math.cos(theta - hw), math.sin(theta - hw), 0])
        d1 = np.array([math.cos(theta + hw), math.sin(theta + hw), 0])
        g.add(Polygon(apex, apex + d0 * length, apex + d1 * length, stroke_width=0, fill_color=color, fill_opacity=op * k))
    core = Line(apex, apex + np.array([math.cos(theta), math.sin(theta), 0]) * length)
    g.add(core.set_stroke(color, 2, opacity=0.35 * k))
    return g


class BayesTest(BaseScene):
    def construct(self):
        self.init_stage(); self.times(); self.data()
        self.build_world()
        self.build_opening()
        self.build_town()
        self.build_room()
        self.build_common()
        self.build_big()
        self.build_stadium()
        self.build_finale()
        self.camera_plan()
        self.moments()
        self.run_to(END)
        self.finish_stage()

    # ================= timing =================
    def times(self):
        self.TR1 = (se("turn") + w("bigtown", "Let's")) / 2 - 0.45
        self.TR2 = (se("why2") + w("scanner", "And")) / 2 - 0.45
        self.TR3 = w("finale", "So") - 0.75
        self.M1, self.M2, self.M3 = self.TR1 + 0.45, self.TR2 + 0.45, self.TR3 + 0.45   # covered: swap content here
        self.ON = w("town", "Look")
        self.TB0, self.TB1 = 0.0, w("hook", "sick") - 0.15   # the teaser sweep finds "you"
        self.TEND = w("town", "Look") - 0.2
        self.SW0, self.SWS, self.SW1 = w("sweep", "test") , w("sweep", "caught"), w("sweep", "ten") + 0.2
        self.FLY = w("room", "bring")
        self.REV = w("reveal", "One")
        self.BACK = w("why", "Notice")
        self.MORPH = w("why", "outnumber") - 0.4

    def data(self):
        rng = np.random.default_rng(5)
        P = town_points(1000, 0.168, 3)
        self.P = P
        self.SZ = rng.uniform(0.06, 0.1, len(P))
        ang = np.arctan2(P[:, 1] - LAMP[1], P[:, 0] - LAMP[0])
        self.ang = ang
        self.S = int(np.argmin(np.hypot(P[:, 0] + 1.6, P[:, 1] + 1.0)))
        thS = ang[self.S]
        lo, hi = ang.min() - 0.03, ang.max() + 0.03
        self.th_k = [lo, thS, thS + 0.03, hi]
        self.th_t = [self.SW0 + 0.3, self.SWS - 0.05, self.SWS + 1.4, self.SW1]
        healthy = np.array([i for i in np.argsort(ang) if i != self.S and ang[i] > thS + 0.06])
        self.FP = healthy[np.linspace(4, len(healthy) - 6, 10).astype(int)]
        self.POS = np.r_[self.S, self.FP]
        self.YOU = int(self.FP[np.argmin(np.hypot(P[self.FP, 0] - 1.4, P[self.FP, 1] + 0.9))])
        self.tflag = np.interp(ang, self.th_k, self.th_t)
        self.ton = np.full(len(P), -1.0)   # lit from the first frame
        # room seats (the sick person sits 7th)
        order = [1, 2, 3, 4, 5, 6, 0, 7, 8, 9, 10]
        self.seat = {int(self.POS[k]): s for s, k in enumerate(order)}
        self.seat_xy = np.array([[RX + (s - 5) * 0.84, -0.55] for s in range(11)])
        self.tfly = {int(i): self.FLY + 0.25 + 0.2 * s for i, s in self.seat.items()}
        # the morph into a block: 989 told healthy, the 10 false alarms stacked, the sick one alone
        gx, gy = np.meshgrid(np.arange(43), np.arange(23))
        block = np.c_[-4.55 + gx.ravel() * 0.16, -2.3 + gy.ravel() * 0.165]
        G = np.zeros_like(P)
        rest = [i for i in range(len(P)) if i not in set(self.POS.tolist())]
        G[rest] = block[:len(rest)]
        for k, i in enumerate(self.FP):
            G[i] = [3.35, -2.3 + 0.2 * k]
        G[self.S] = [4.45, -2.3]
        self.G = G
        self.rest = np.array(rest)
        # big town: 10,000 people, 10 sick, ~100 false alarms
        PB = town_points(10000, 0.052, 9)
        self.PB = PB
        angB = np.arctan2(PB[:, 1] - LAMP[1], PB[:, 0] - LAMP[0])
        self.SB = np.sort(rng.choice(len(PB), 10, replace=False))
        others = np.setdiff1d(np.arange(len(PB)), self.SB)
        self.FPB = np.sort(rng.choice(others, 100, replace=False))
        b0, b1 = w("bigtown", "Test"), w("bigtown", "alarms") + 0.4
        self.tflagB = np.interp(angB, [angB.min() - 0.02, angB.max() + 0.02], [b0 + 0.2, b1])
        # big room: 22 x 5 seats; the 10 sick are scattered among them
        cols, rows = np.meshgrid(np.arange(22), np.arange(5))
        self.bseat = np.c_[RX + (cols.ravel() - 10.5) * 0.42, 0.95 - rows.ravel() * 0.58]
        perm = rng.permutation(110)
        self.bsick = perm[:10]                          # seats of the really sick
        self.bfp = perm[10]                             # the one healthy person flagged twice
        self.bsrc = np.r_[PB[self.SB], PB[self.FPB]][np.argsort(perm)]   # where each seat's person lives
        angS = np.arctan2(self.bseat[:, 1] - LAMP2[1], self.bseat[:, 0] - LAMP2[0])
        c0, c1 = w("sweep2", "sick") - 0.2, w("sweep2", "alarm") + 0.3
        self.tflag2 = np.interp(angS, [angS.min() - 0.02, angS.max() + 0.02], [c0, c1])
        self.final11 = np.r_[np.sort(self.bsick), self.bfp]
        self.row_xy = np.array([[RX + (s - 5) * 0.84, -0.4] for s in range(11)])

    # ================= the world =================
    def build_world(self):
        rng = np.random.default_rng(1)
        stars = np.c_[rng.uniform(-26, 50, 900), rng.uniform(1.2, 4.6, 900)]
        st = squares(stars, rng.uniform(0.012, 0.03, 900), INK, 0.28)
        self.add(st)
        xs = np.linspace(-28, 56, 700)
        inside = np.clip(np.minimum(xs + 9.5, 8.7 - xs) / 2.2, 0, 1)
        inside = inside * inside * (3 - 2 * inside)       # the town's hill rises out of a low far country
        far = -2.3 + 0.35 * np.sin(0.23 * xs) + 0.2 * np.sin(0.61 * xs + 1)
        yb = far + (ridge(xs) + 0.55 + 0.25 * np.sin(0.8 * xs) - far) * inside
        yf = (far - 0.5) + (ridge(xs) - far + 0.5) * inside
        back = Polygon(*[[x, y, 0] for x, y in zip(xs, yb)], [56, -4.6, 0], [-28, -4.6, 0],
                       stroke_width=0, fill_color=HILL0, fill_opacity=1)
        front = Polygon(*[[x, y, 0] for x, y in zip(xs, yf)], [56, -4.6, 0], [-28, -4.6, 0],
                        stroke_width=0, fill_color=HILL1, fill_opacity=1)
        rim = VMobject().set_points_as_corners([[x, y, 0] for x, y in zip(xs, yf)]).set_stroke(AXIS, 1.6, 0.6)
        mound = Ellipse(width=3.4, height=2.6, fill_color=HILL2, fill_opacity=1, stroke_width=0).move_to([-6.6, -1.4, 0])
        tower = Polygon([-6.85, -0.35, 0], [-6.25, -0.35, 0], [-6.4, 0.95, 0], [-6.7, 0.95, 0],
                        stroke_width=0, fill_color="#2A3244", fill_opacity=1)
        bands = VGroup(*[Line([-6.83 + 0.025 * k, y, 0], [-6.27 - 0.025 * k, y, 0]).set_stroke(ROSE, 5, 0.55)
                         for k, y in enumerate([-0.1, 0.35])])
        cap = Polygon([-6.78, 1.25, 0], [-6.32, 1.25, 0], [-6.55, 1.5, 0], stroke_width=0, fill_color="#2A3244", fill_opacity=1)
        lampbox = Rectangle(width=0.34, height=0.3, stroke_width=0, fill_color=AMBER, fill_opacity=0.9).move_to(LAMP)
        self.add(back, front, rim, mound, tower, bands, cap, lit(lampbox, AMBER, 0.3, 0.45))
        # the room: a warm hall at the town's edge
        hall = RoundedRectangle(width=10.4, height=3.75, corner_radius=0.3, fill_color="#182133", fill_opacity=1,
                                stroke_color=AXIS, stroke_width=2).move_to([RX, -0.55, 0])
        pool = VGroup(*[Ellipse(width=9 * k, height=1.2 * k, fill_color=AMBER, fill_opacity=0.04, stroke_width=0)
                        .move_to([RX, -0.85, 0]) for k in (1.0, 0.7, 0.45)])
        self.add(grounded(hall, (0.06, -0.12), 0.25, 0.6), pool)

    # ================= the opening: inside the town from the first frame =================
    def mx(self, v):
        return NX - 2.4 + 4.8 * v / 100

    def build_opening(self):
        s = self
        t_end = s.TEND
        py = s.P[s.YOU]

        def typed(text, x, y, h, color, t0, t1, t_out):
            def fx():
                t = s.t()
                if t < t0 or t > t_out + 0.4:
                    return VGroup()
                n = len(text) if t >= t1 else int(len(text) * (t - t0) / (t1 - t0))
                a = min(1.0, (t_out + 0.4 - t) / 0.4)
                m = gl(text[:max(n, 1)], h, color, MATH_FONT)
                m.move_to([x, y, 0], aligned_edge=LEFT).set_fill(opacity=a)
                caret = Rectangle(width=0.04, height=h * 1.1, stroke_width=0, fill_color=AMBER,
                                  fill_opacity=a * (1 if n < len(text) or int(t * 2) % 2 else 0))
                caret.next_to(m, RIGHT, buff=0.06)
                return VGroup(m, caret)
            s.add(redraw(fx))

        typed("A 99% accurate test.", -3.6, 2.95, 0.52, INK, 0.25, w("hook", "accurate") + 0.3, w("guess", "So") - 0.3)
        typed("How worried should you be?", -3.6, 2.95, 0.52, INK, w("guess", "So"), w("guess", "be") + 0.3,
              w("stamp", "The") - 0.3)
        # "you": a marker over one window, and the letter it just got
        t_you = s.TB1 + 0.1
        paper = RoundedRectangle(width=0.95, height=0.62, corner_radius=0.05, fill_color=PAPER, fill_opacity=1, stroke_width=0)
        stamp = VGroup(RoundedRectangle(width=0.78, height=0.22, corner_radius=0.03, fill_opacity=0, stroke_color=AMBER,
                                        stroke_width=2.5), gl("POSITIVE", 0.12, AMBER)).rotate(-0.1).move_to([0, -0.1, 0])
        note = VGroup(shadow(paper, (0.03, -0.05), 0.08, 0.5), paper,
                      Line([-0.33, 0.16, 0], [0.33, 0.16, 0]).set_stroke("#B9B1A2", 2), stamp)

        def you_fx():
            t = s.t()
            if t < t_you or t > t_end + 0.4:
                return VGroup()
            a = min(ramp(t, t_you, 0.35), (t_end + 0.4 - t) / 0.4)
            hop = 0.1 * abs(math.sin(2.2 * (t - t_you))) + 0.12 * bump(t, w("wonder", "right"), 0.5)
            tri = Triangle(fill_color=INK, fill_opacity=a, stroke_width=0).scale(0.11).rotate(PI)
            tri.move_to([py[0], py[1] + 0.32 + hop, 0])
            lab = gl("you", 0.3, INK).move_to([py[0], py[1] + 0.62 + hop, 0]).set_fill(opacity=a)
            b = rate_functions.ease_out_back(min(1, max(0, (t - t_you - 0.25) / 0.5)))
            g = VGroup(tri, lab)
            if b > 0:
                n = note.copy().scale(max(0.05, 0.3 + 0.7 * b)).move_to([py[0] + 0.95, py[1] + 0.75, 0])
                for m in n.family_members_with_points():
                    m.set_fill(opacity=m.get_fill_opacity() * a, family=False)
                    m.set_stroke(opacity=m.get_stroke_opacity() * a, family=False)
                g.add(n)
            return g
        s.add(redraw(you_fx))
        s.sfx("thud", at=t_you + 0.3)
        # the number in the sky: ? -> 99% (the guess) -> 9% (the answer)
        t_q, t99 = w("guess", "guess") - 0.1, w("guess", "ninety-nine") - 0.05
        t_down, t_nine = w("stamp", "about") - 0.1, w("stamp", "nine")

        def num_fx():
            t = s.t()
            if t < t_q or t > t_end + 0.5:
                return VGroup()
            a = min(ramp(t, t_q, 0.4), (t_end + 0.5 - t) / 0.5)
            g = VGroup()
            if t < t99:
                q = gl("?", 1.1, ICE, MATH_FONT).move_to([NX, NY, 0]).scale(1 + 0.06 * math.sin(5 * t))
                return VGroup(glow(q, ICE, 0.18, 0.35 * a), q.set_fill(opacity=a))
            v = 99 if t < t_down else 99 - 90 * rate_functions.ease_in_out_cubic(min(1, (t - t_down) / (t_nine - t_down)))
            col = AMBER if t >= t_nine else INK
            lab = gl(f"{round(v)}%", 1.1, col, MATH_FONT).move_to([NX, NY, 0])
            if t >= t_nine:
                g.add(glow(lab, AMBER, 0.24, 0.5 * a))
            g.add(lab.set_fill(opacity=a * ramp(t, t99, 0.3)))
            if t < t_down:
                sure = gl("sure?", 0.3, DIM).next_to(lab, RIGHT, 0.2).align_to(lab, DOWN)
                g.add(sure.set_fill(opacity=a * ramp(t, t99 + 0.4, 0.3)))
            return g
        s.add(redraw(num_fx))
        # the slot under the number, used in turn: the study, the promise, the test's record, the missing 90%
        SY = NY - 1.05
        t_doc = w("stamp", "study") - 0.3
        docs = figures([[NX - 1.0 + 0.5 * k, SY + 0.1] for k in range(5)], 0.75, DIM, 0.75)
        right = figures([[NX - 1.0, SY + 0.1]], 0.75, AMBER)
        cap = txt("most doctors got it wrong too", 0.22, INK).move_to([NX, SY - 0.42, 0])
        s.win(VGroup(docs, lit(right, AMBER, 0.1, 0.35), cap), t_doc, w("promise", "By") - 0.2)
        arr = Arrow([NX - 2.0, SY, 0], [NX - 1.1, SY, 0], buff=0, color=ICE, stroke_width=4,
                    max_tip_length_to_length_ratio=0.25)
        s.win(VGroup(txt("9%", 0.42, AMBER, MATH_FONT).next_to(arr, LEFT, 0.15), arr,
                     txt("more than 90%?", 0.42, ICE, MATH_FONT).next_to(arr, RIGHT, 0.15)),
              w("promise", "move") + 0.3, w("wonder", "But") - 0.3)
        s.win(txt("the test: right 99 times in 100", 0.26, ICE).move_to([NX, SY, 0]), w("wonder", "right") - 0.1,
              w("wonder", "where") - 0.3)

        def gap_fx():
            t = s.t()
            q0 = w("wonder", "where") - 0.2
            if t < q0 or t > t_end + 0.5:
                return VGroup()
            a = min(ramp(t, q0, 0.5), (t_end + 0.5 - t) / 0.5)
            x0, x9, x99, x1 = s.mx(0), s.mx(9), s.mx(99), s.mx(100)
            track = RoundedRectangle(width=x1 - x0, height=0.16, corner_radius=0.08, fill_color=GRID, fill_opacity=a,
                                     stroke_color=AXIS, stroke_width=1.2, stroke_opacity=a).move_to([NX, SY, 0])
            fill = Rectangle(width=x9 - x0, height=0.16, stroke_width=0, fill_color=AMBER,
                             fill_opacity=0.9 * a).move_to([(x0 + x9) / 2, SY, 0])
            gap = Rectangle(width=x99 - x9, height=0.4, stroke_color=ROSE, stroke_width=2.5, stroke_opacity=a,
                            fill_color=ROSE, fill_opacity=0.12 * a).move_to([(x9 + x99) / 2, SY, 0])
            q = gl("the other 90%?", 0.26, ROSE).move_to([(x9 + x99) / 2, SY - 0.42, 0]).set_fill(opacity=a)
            return VGroup(track, fill, gap, q)
        s.add(redraw(gap_fx))

    # ================= the town (act 1) and the callback =================
    def light_state(self, t):
        """Positions, colours and glows of the 1,000 windows at time t (act 1 town)."""
        P = self.P
        a = rate_functions.ease_in_out_cubic(min(1, max(0, (t - self.MORPH) / 2.4)))
        X = P + (self.G - P) * a
        on = np.clip((t - self.ton) / 0.35, 0, 1)
        return X, on

    def build_town(self):
        s = self
        POS = set(int(i) for i in s.POS)
        t_sick = w("town", "sick") - 0.2
        t_ice = w("why", "right") - 0.2
        t_why_end = s.M1

        def fx():
            t = s.t()
            if (s.M1 <= t < s.M3) or t > END:
                return VGroup()
            if t >= s.M3:
                return s.callback(t)
            X, on = s.light_state(t)
            g = VGroup()
            base_col = interpolate_color(ManimColor(WIN), ManimColor(ICE), ramp(t, t_ice, 2.0))
            flagged = s.tflag <= t
            away = np.zeros(len(X), bool)
            for i in s.POS:
                if s.tfly[int(i)] <= t < s.BACK:
                    away[i] = True
            normal = np.array([i not in POS or (not flagged[i] and not away[i]) for i in range(len(X))])
            normal[s.S] = normal[s.S] and t < t_sick
            tease = s.TB1 <= t < s.TEND
            if tease:
                normal[s.YOU] = False
            idx = np.where(normal & (on > 0))[0]
            for lvl in (0.35, 0.7, 1.0):
                sel = idx[(on[idx] > lvl - 0.35) & (on[idx] <= lvl)]
                g.add(squares(X[sel], s.SZ[sel], base_col, min(1, 0.55 * lvl * (1 + 0.6 * bump(t, s.ON, 1.4)))))
            # dark windows of the people who left for the room
            dk = np.where(away)[0]
            g.add(squares(X[dk], 0.085, "#2A3244", 0.9))
            # the sick one (before the test, and after the reveal)
            if (t_sick <= t < s.tflag[s.S]) or t >= s.BACK:
                pu = 0.75 + 0.25 * math.sin(4 * t)
                zs = 0.1 + 0.08 * ramp(t, s.MORPH, 2.4)
                g.add(halo_sq(X[[s.S]], zs, ROSE, 0.8 * pu), squares(X[[s.S]], zs, ROSE))
            # flagged windows: amber letters
            fl = [i for i in s.POS if flagged[i] and not away[i] and not (i == s.S and t >= s.BACK)]
            if fl:
                Xf = X[fl]
                pop = np.array([1 + 0.8 * bump(t, s.tflag[i], 0.45) for i in fl])
                g.add(halo_sq(Xf, 0.085, AMBER, 0.7), squares(Xf, 0.1 * pop, AMBER))
            if tease:
                pop = 1 + 0.8 * bump(t, s.TB1, 0.45)
                g.add(halo_sq(X[[s.YOU]], 0.085, AMBER, 0.8), squares(X[[s.YOU]], 0.1 * pop, AMBER))
            t_g = w('guess', 'guess')
            if s.TB0 - 0.4 <= t <= t_g + 0.8:   # the teaser sweep: one window, yours
                th = float(np.interp(t, [s.TB0, s.TB1], [s.ang.min() - 0.03, s.ang[s.YOU]]))
                k = min(ramp(t, s.TB0 - 0.4, 0.4), 1 - ramp(t, t_g, 0.8))
                g.add_to_back(beam(LAMP, th, AMBER, 13.5, k))
            t_mv = w('promise', 'move') - 0.2
            if t_mv <= t <= t_mv + 1.9:
                th = float(np.interp(t, [t_mv, t_mv + 1.5], [s.ang.min() - 0.03, s.ang.max() + 0.03]))
                k = min(ramp(t, t_mv, 0.25), 1 - ramp(t, t_mv + 1.4, 0.5))
                g.add_to_back(beam(LAMP, th, ICE, 13.5, 1.3 * k))
            # the beam
            if s.th_t[0] - 0.6 <= t <= s.th_t[-1] + 0.8:
                th = float(np.interp(t, s.th_t, s.th_k))
                k = min(ramp(t, s.th_t[0] - 0.6, 0.6), 1 - ramp(t, s.th_t[-1], 0.8))
                g.add_to_back(beam(LAMP, th, AMBER, 13.5, k))
            return g
        s.add(redraw(fx))
        for i in s.POS:
            s.sfx("tick", at=float(s.tflag[i]), note="D6" if i == s.S else "A5", soft=bool(i != s.S))
        # counters over the town
        def counters():
            t = s.t()
            if not (s.SW0 <= t < s.BACK):
                return VGroup()
            a = min(ramp(t, s.SW0, 0.5), 1 - ramp(t, s.BACK - 0.6, 0.5))
            caught = int(s.tflag[s.S] <= t)
            fa = int(sum(s.tflag[i] <= t for i in s.FP))
            g = VGroup(gl("sick, caught", 0.24, DIM), gl(f"{caught}", 0.5, ROSE if caught else DIM),
                       gl("false alarms", 0.24, DIM), gl(f"{fa}", 0.5, AMBER if fa else DIM))
            g[0].move_to([-1.6, 2.75, 0]); g[1].move_to([-1.6, 2.25, 0])
            g[2].move_to([1.6, 2.75, 0]); g[3].move_to([1.6, 2.25, 0])
            return g.set_fill(opacity=a)
        s.add(redraw(counters))
        s.win(txt("1,000 people", 0.3, INK).move_to([TX, 2.55, 0]), w("town", "thousand") - 0.2, w("town", "rare") - 0.3)
        s.win(txt("1 in 1,000 is sick", 0.3, ROSE).move_to([TX, 2.55, 0]), w("town", "rare"), w("accurate", "Now") - 0.2)
        # what 99% accurate means: two rules, pinned
        def rule(sym_col, head, res_col, words, col):
            sq = squares([[0, 0]], 0.26, sym_col)
            arr = Arrow(LEFT * 0.35, RIGHT * 0.35, buff=0, stroke_width=4, max_tip_length_to_length_ratio=0.3, color=DIM)
            let = squares([[0, 0]], 0.0, res_col)
            let = Rectangle(width=0.36, height=0.25, stroke_width=0, fill_color=res_col, fill_opacity=1)
            row = VGroup(sq, arr, let, txt(words, 0.26, col)).arrange(RIGHT, buff=0.22)
            return VGroup(txt(head, 0.22, DIM), row).arrange(DOWN, buff=0.14)
        r1 = rule(ROSE, "if you're sick", AMBER, "caught 99 in 100", INK).move_to([-3.4, 2.95, 0])
        r2 = rule(WIN, "if you're healthy", AMBER, "false alarm 1 in 100", INK).move_to([3.4, 2.95, 0])
        s.hud(r1, w("accurate", "catches") - 0.2, w("sweep", "test") - 0.2)
        s.hud(r2, w("accurate", "false") - 0.2, w("sweep", "test") - 0.2)
        # why: the block of the healthy, the stack of false alarms, the lonely sick one
        tb, te = s.MORPH + 1.8, w("common", "Watch") - 0.3
        s.win(txt("989 healthy: told \"healthy\"", 0.28, ICE).move_to([-1.2, 1.75, 0]), w("why", "Nine"), te)
        s.win(txt("10 false\nalarms", 0.24, AMBER).move_to([3.35, -0.05, 0]), w("why", "error"), te)
        s.win(txt("1 sick", 0.24, ROSE).move_to([4.45, -1.75, 0]), tb, te)

    def callback(self, t):
        """The finale: the first town again, lit, with its eleven letters and one sick person."""
        s = self
        P = s.P
        g = VGroup(squares(np.delete(P, s.POS, 0), np.delete(s.SZ, s.POS), WIN, 0.55 * ramp(t, s.M3, 0.3)))
        k1 = ramp(t, w("finale", "Eleven") - 0.1, 0.5)
        k2 = ramp(t, w("finale", "one") - 0.1, 0.5) if True else 0
        Xf = P[s.FP]
        g.add(squares(Xf, 0.085, WIN, 0.55 * (1 - k1)))
        g.add(halo_sq(Xf, 0.085, AMBER, 0.8 * k1), squares(Xf, 0.1, AMBER, k1))
        g.add(halo_sq(P[[s.S]], 0.085, AMBER, 0.8 * k1 * (1 - k2)), squares(P[[s.S]], 0.1, AMBER, k1 * (1 - k2)))
        g.add(squares(P[[s.S]], 0.085, WIN, 0.55 * (1 - k1)))
        pu = 0.8 + 0.2 * math.sin(4 * t)
        g.add(halo_sq(P[[s.S]], 0.11, ROSE, k2 * pu), squares(P[[s.S]], 0.12, ROSE, k2))
        return g

    # ================= the room =================
    def build_room(self):
        s = self
        t_end = s.M1

        def fx():
            t = s.t()
            if t < s.FLY or t >= t_end:
                return VGroup()
            g = VGroup()
            amber_pts, rose_pts, ice_pts, dots = [], [], [], []
            rev = ramp(t, s.REV, 0.5)
            for i, seat in s.seat.items():
                t0 = s.tfly[i]
                if t < t0:
                    continue
                a = (t - t0) / 1.5
                src, dst = s.P[i], s.seat_xy[seat] + [0, -0.05]
                if a < 1:
                    e = rate_functions.ease_in_out_cubic(a)
                    p = src + (dst - src) * e + np.array([0, 1.4 * math.sin(PI * e)])
                    dots.append(p)
                    continue
                dst = dst + np.array([0, 0.035 * math.sin(2.1 * t + 1.7 * seat)])   # seated people breathe
                if i == s.S and rev > 0:
                    rose_pts.append(dst)
                elif rev > 0:
                    ice_pts.append(dst)
                else:
                    amber_pts.append(dst)
            if dots:
                g.add(halo_sq(dots, 0.09, AMBER, 0.8), squares(dots, 0.1, AMBER))
            fcol = interpolate_color(ManimColor(AMBER), ManimColor(ICE), rev)
            g.add(figures(amber_pts, 1.0, AMBER, 0.95, letters=PAPER))
            g.add(figures(ice_pts, 1.0, fcol, 0.9, letters=AMBER))
            if rose_pts:
                pu = 0.8 + 0.2 * math.sin(4 * t)
                body = figures(rose_pts, 1.0, interpolate_color(ManimColor(AMBER), ManimColor(ROSE), rev), 1, letters=AMBER)
                g.add(glow(body[0], ROSE, 0.22, 0.45 * rev * pu), body)
            # "that's you": a marker hopping between the eleven
            y0, y1 = w("reveal", "you") - 0.1, s.BACK - 0.4
            if y0 <= t < y1:
                hops = [3, 9, 1, 6, 4, s.seat[int(s.YOU)]]
                k = min(len(hops) - 1, int((t - y0) / 0.42))
                x = s.seat_xy[hops[k]][0]
                a = min(ramp(t, y0, 0.3), 1 - ramp(t, y1 - 0.4, 0.4))
                hop = 0.12 * abs(math.sin(PI * (t - y0) / 0.42)) if k < len(hops) - 1 else 0
                tri = Triangle(fill_color=INK, fill_opacity=a, stroke_width=0).scale(0.12).rotate(PI).move_to([x, 0.32 + hop, 0])
                g.add(tri, gl("you?", 0.26, INK).move_to([x, 0.62 + hop, 0]).set_fill(opacity=a))
            return g
        s.add(redraw(fx))
        for i, t0 in s.tfly.items():
            s.sfx("pop", at=t0 + 1.5)
        s.win(txt("11 positive letters", 0.32, AMBER).move_to([RX, 2.35, 0]), w("room", "Eleven") - 0.2, s.REV - 0.3)
        s.win(txt("only one is sick", 0.3, INK).move_to([RX, 1.8, 0]), w("room", "only") - 0.1, s.REV - 0.3)
        one = big("1 in 11", 1.0, INK).move_to([RX - 1.6, 2.25, 0])
        pct = big("about 9%", 0.6, AMBER).move_to([RX + 2.3, 2.2, 0])
        s.win(one, s.REV, w("why", "Notice") - 0.3)
        s.win(lit(pct, AMBER, 0.25, 0.4), w("reveal", "nine") - 0.1, w("why", "Notice") - 0.3)
        # the turn: "No." and the second lighthouse
        no = big("No.", 1.2, INK).move_to([RX, 2.25, 0])
        s.win(lit(no, ICE, 0.3, 0.35), w("turn", "No") - 0.05, s.M1)
        q = txt("ignore it?", 0.34, DIM).move_to([RX, 2.2, 0])
        s.win(q, w("turn", "ignore") - 0.1, w("turn", "No") - 0.25)
        tw = w("turn", "second") - 0.3
        tower = Polygon(LAMP2 + [-0.25, -2.6, 0], LAMP2 + [0.25, -2.6, 0], LAMP2 + [0.13, -0.15, 0], LAMP2 + [-0.13, -0.15, 0],
                        stroke_width=0, fill_color="#2A3244", fill_opacity=1)
        box = Rectangle(width=0.3, height=0.28, stroke_width=0, fill_color=ICE, fill_opacity=0.95).move_to(LAMP2)
        self.lamp2 = VGroup(tower, lit(box, ICE, 0.3, 0.5))
        s.win(self.lamp2, tw, s.M2)

    # ================= the common town =================
    def build_common(self):
        s = self
        rng = np.random.default_rng(21)
        gx, gy = np.meshgrid(np.arange(40), np.arange(25))
        C = np.c_[CX - 2.6 + gx.ravel() * 0.133, -2.3 + gy.ravel() * 0.133]
        sick = np.sort(rng.choice(1000, 100, replace=False))
        caught = sick[np.sort(rng.choice(100, 99, replace=False))]
        healthy = np.setdiff1d(np.arange(1000), sick)
        fa = np.sort(rng.choice(healthy, 9, replace=False))
        t0, t1 = w("common", "test") - 0.1, w("common", "alarms") + 0.4
        scan = lambda t: CX - 2.8 + 5.7 * ramp(t, t0, t1 - t0) if t1 > t0 else CX
        t_in = w("common", "Watch") - 0.6
        t_sick = w("common", "hundred") - 0.2

        def fx():
            t = s.t()
            if t < t_in or t >= s.M1:
                return VGroup()
            a = ramp(t, t_in, 0.6)
            x = scan(t)
            hit = lambda idx: idx[C[idx, 0] <= x] if t >= t0 else idx[:0]
            rs = ramp(t, t_sick, 0.8)
            g = VGroup(squares(C[np.setdiff1d(healthy, hit(fa))], 0.09, WIN, 0.45 * a))
            g.add(squares(C[sick], 0.09, interpolate_color(ManimColor(WIN), ManimColor(ROSE), rs), (0.45 + 0.5 * rs) * a))
            c = hit(caught)
            g.add(VGroup(*[Square(0.13).move_to([*p, 0]) for p in C[c]]).set_stroke(AMBER, 1.6, a) if len(c) else VGroup())
            f = hit(fa)
            g.add(halo_sq(C[f], 0.09, AMBER, 0.7 * a), squares(C[f], 0.1, AMBER, a))
            if t0 - 0.3 <= t <= t1 + 0.5:
                k = min(ramp(t, t0 - 0.3, 0.3), 1 - ramp(t, t1, 0.5))
                g.add(Line([x, -2.5, 0], [x, 1.1, 0]).set_stroke(AMBER, 3, 0.8 * k),
                      Rectangle(width=0.6, height=3.6, stroke_width=0, fill_color=AMBER, fill_opacity=0.08 * k).move_to([x - 0.3, -0.7, 0]))
            return g
        s.add(redraw(fx))
        s.win(txt("1 in 10 is sick", 0.3, ROSE).move_to([CX, 3.0, 0]), w("common", "Say"), s.M1)
        # 99 sick letters vs 9 false alarms: a bar, then the number
        tb = w("common", "means") - 0.3
        bar_r = Rectangle(width=6.0 * 99 / 108, height=0.32, stroke_width=0, fill_color=ROSE, fill_opacity=0.9)
        bar_a = Rectangle(width=6.0 * 9 / 108, height=0.32, stroke_width=0, fill_color=AMBER, fill_opacity=0.95)
        bar = VGroup(bar_r, bar_a).arrange(RIGHT, buff=0.03).move_to([CX, 1.45, 0])
        s.win(VGroup(bar, txt("99 sick", 0.22, ROSE).next_to(bar_r, UP, 0.1), txt("9", 0.22, AMBER).next_to(bar_a, UP, 0.1)),
              w("common", "alarms") + 0.3, s.M1)
        s.win(lit(big("about 92%", 0.6, AMBER).move_to([CX, 2.3, 0]), AMBER, 0.25, 0.4), tb + 0.4, s.M1)
        # same test, only the town changed: labels big enough for the pull-out
        s.win(big("1 in 1,000 sick: 9%", 0.95, INK).move_to([TX + 1.5, 3.4, 0]), w("common", "Same") - 0.2, w("turn", "So") + 0.6)
        s.win(big("1 in 10 sick: 92%", 0.95, INK).move_to([CX - 1.5, 4.4, 0]), w("common", "Same") - 0.2, w("turn", "So") + 0.6)
        s.win(big("same test", 1.1, AMBER).move_to([RX, 3.4, 0]), w("common", "Same") - 0.2, w("turn", "So") + 0.6)

    # ================= act 2: the big town, the second test =================
    def build_big(self):
        s = self
        base = squares(s.PB, np.random.default_rng(4).uniform(0.024, 0.04, len(s.PB)), WIN, 0.5)
        s.win(base, w("bigtown", "bigger") - 0.2, s.M2, fade=0.8)
        t_sick = w("bigtown", "sick") - 0.2
        t_go = w("guess2", "give") - 0.1
        tflyB = t_go + 0.2 + 1.8 * np.arange(110) / 110

        def fx():
            t = s.t()
            if t < s.M1 or t >= s.M2:
                return VGroup()
            g = VGroup()
            fl = s.tflagB <= t
            sick = [i for i in s.SB if not fl[i]] if t >= t_sick else []
            if sick:
                g.add(halo_sq(s.PB[sick], 0.04, ROSE, 0.8), squares(s.PB[sick], 0.05, ROSE))
            pos = [i for i in np.r_[s.SB, s.FPB] if fl[i]]
            if t < t_go and pos:
                g.add(halo_sq(s.PB[pos], 0.04, AMBER, 0.55), squares(s.PB[pos], 0.05, AMBER))
            b0, b1 = s.tflagB.min() - 0.5, s.tflagB.max() + 0.6
            if b0 <= t <= b1:
                th0 = np.arctan2(s.PB[:, 1] - LAMP[1], s.PB[:, 0] - LAMP[0])
                th = float(np.interp(t, [s.tflagB.min(), s.tflagB.max()], [th0.min() - 0.02, th0.max() + 0.02]))
                g.add_to_back(beam(LAMP, th, AMBER, 13.5, min(ramp(t, b0, 0.5), 1 - ramp(t, b1 - 0.6, 0.6))))
            # the flight to the big room, then the people there
            sel = np.arange(110)
            if t >= t_go:
                a = np.clip((t - tflyB) / 1.4, 0, 1)
                e = a * a * (3 - 2 * a)
                X = s.bsrc + (s.bseat - s.bsrc) * e[:, None] + np.c_[np.zeros(110), 1.6 * np.sin(PI * e)]
                fly = sel[(a > 0) & (a < 1)]
                if len(fly):
                    g.add(squares(X[fly], 0.07, AMBER))
                landed = sel[a >= 1]
                g.add(s.big_room(t, landed))
            return g
        s.add(redraw(fx))
        s.sfx("riser", at=s.tflagB.min(), dur=s.tflagB.max() - s.tflagB.min())
        for i in s.SB:
            s.sfx("tick", at=float(s.tflagB[i]), note="D6")
        # counters and labels
        def count():
            t = s.t()
            if not (s.M1 + 0.3 <= t < w("guess2", "give")):
                return VGroup()
            a = min(ramp(t, s.M1 + 0.3, 0.4), 1 - ramp(t, w("guess2", "give") - 0.5, 0.5))
            n = int(sum(s.tflagB[np.r_[s.SB, s.FPB]] <= t))
            g = VGroup(gl("10,000 people", 0.3, INK), gl("letters", 0.24, DIM), gl(f"{n}", 0.5, AMBER if n else DIM))
            g[0].move_to([-2.6, 2.6, 0]); g[1].move_to([2.2, 2.85, 0]); g[2].move_to([2.2, 2.35, 0])
            return g.set_fill(opacity=a)
        s.add(redraw(count))
        s.win(txt("10 sick", 0.28, ROSE).move_to([-2.6, 2.1, 0]), w("bigtown", "sick") - 0.1, w("guess2", "give") - 0.5)
        s.win(txt("about 9% of the letters are real", 0.28, INK).move_to([TX, 1.6, 0]), w("bigtown", "Still") - 0.2,
              w("guess2", "give") - 0.5)
        # the guess, again
        s.win(txt("second test: a different kind, also 99%", 0.28, ICE).move_to([RX, 2.25, 0]),
              w("guess2", "different") - 0.2, w("guess2", "Guess") - 0.3)
        s.win(big("positive twice?", 0.62, INK).move_to([RX, 2.15, 0]), w("guess2", "Guess"), w("sweep2", "The") - 0.3)
        t10 = w("reveal2", "Ten")
        s.win(big("10 in 11", 1.0, INK).move_to([RX - 1.7, 2.25, 0]), t10, w("why2", "crowd") - 0.3)
        s.win(lit(big("about 91%", 0.6, AMBER).move_to([RX + 2.4, 2.2, 0]), AMBER, 0.25, 0.4),
              w("reveal2", "About") - 0.1, w("why2", "crowd") - 0.3)
        # why: the funnel 10,000 -> 110 -> 11
        chips = [("10,000 people", "1 in 1,000 sick", w("why2", "crowd")), ("110 letters", "1 in 11 sick", w("why2", "cleared")),
                 ("11 twice", "10 in 11 sick", w("why2", "second") - 0.1)]
        for k, (a, b, t0) in enumerate(chips):
            c = VGroup(txt(a, 0.3, INK), txt(b, 0.26, ROSE if k else DIM)).arrange(DOWN, buff=0.14)
            c.move_to([RX - 4.3 + 4.3 * k, 2.45, 0])
            s.win(s.card(c), t0 - 0.15, s.M2)
            if k:
                s.win(Arrow([RX - 4.3 + 4.3 * k - 2.55, 2.45, 0], [RX - 4.3 + 4.3 * k - 1.75, 2.45, 0], buff=0, color=DIM,
                            stroke_width=4, max_tip_length_to_length_ratio=0.3), t0 - 0.15, s.M2)
        ring = RoundedRectangle(width=3.4, height=1.25, corner_radius=0.2).set_stroke(AMBER, 3).move_to([RX, 2.45, 0])
        s.win(lit(ring, AMBER, 0.15, 0.4), w("why2", "eleven") - 0.1, s.M2)
        s.hud(txt("rare became common", 0.36, AMBER).move_to([0, 1.0, 0]), w("why2", "Rare") - 0.1, s.M2)

    def big_room(self, t, landed):
        """The 110 in the big room, the ice beam of the second test, then the eleven in a row."""
        s = self
        g = VGroup()
        sick, fp = set(int(i) for i in s.bsick), int(s.bfp)
        f2 = s.tflag2 <= t
        t_row = w("sweep2", "Eleven") - 0.2
        rowk = ramp(t, t_row, 1.2)
        gone = ramp(t, t_row - 0.3, 0.6)
        keep = list(s.final11)
        X = s.bseat.copy()
        for k, i in enumerate(keep):
            X[i] = s.bseat[i] + (s.row_xy[k] - s.bseat[i]) * rowk
        X[:, 1] += 0.03 * np.sin(2.1 * t + 1.3 * np.arange(110))   # seated people breathe
        sc = np.full(110, 0.5)
        sc[keep] = 0.5 + 0.5 * rowk
        groups = {"amber": [], "dim": [], "rose": [], "ice": []}
        for i in landed:
            i = int(i)
            if not f2[i]:
                groups["amber"].append(i)
            elif i in sick:
                groups["rose"].append(i)
            elif i == fp:
                groups["ice"].append(i)
            else:
                groups["dim"].append(i)
        for name, col, op, let in (("amber", AMBER, 0.95, PAPER), ("dim", DIM, 0.35 * (1 - gone), None),
                                   ("ice", ICE, 1.0, AMBER), ("rose", ROSE, 1.0, AMBER)):
            idx = groups[name]
            if not idx or op <= 0.01:
                continue
            for scale in sorted(set(sc[idx])):
                part = [i for i in idx if sc[i] == scale]
                body = figures(X[part], scale, col, op, letters=let)
                if name in ("rose", "ice"):
                    g.add(glow(body[0], col, 0.12, 0.35))
                g.add(body)
        # the second lighthouse's beam
        c0, c1 = s.tflag2.min() - 0.5, s.tflag2.max() + 0.6
        if c0 <= t <= c1:
            th0 = np.arctan2(s.bseat[:, 1] - LAMP2[1], s.bseat[:, 0] - LAMP2[0])
            th = float(np.interp(t, [s.tflag2.min(), s.tflag2.max()], [th0.min() - 0.02, th0.max() + 0.02]))
            g.add_to_back(beam(LAMP2, th, ICE, 11.5, min(ramp(t, c0, 0.5), 1 - ramp(t, c1 - 0.6, 0.6))))
        return g

    # ================= the stadium =================
    def build_stadium(self):
        s = self
        rng = np.random.default_rng(33)
        n = 8000
        r = np.sqrt(rng.uniform(0.42 ** 2, 1, n))
        a = rng.uniform(0, TAU, n)
        Pst = np.c_[SX + 6.0 * r * np.cos(a), -0.35 + 2.55 * r * np.sin(a)]
        field = Ellipse(width=5.0, height=2.1, fill_color="#123026", fill_opacity=1, stroke_color=LIME, stroke_width=1.5,
                        stroke_opacity=0.4).move_to([SX, -0.35, 0])
        bowl = Ellipse(width=12.9, height=5.6, fill_color="#121A28", fill_opacity=1, stroke_color=AXIS, stroke_width=2).move_to([SX, -0.35, 0])
        crowd = squares(Pst, 0.04, INK, 0.38)
        st = VGroup(grounded(bowl, (0.06, -0.14), 0.3, 0.6), field, crowd)
        s.win(st, s.M2, s.M3, fade=0.05)
        wanted = int(np.argmin(np.hypot(Pst[:, 0] - SX - 3.6, Pst[:, 1] + 1.6)))
        fa = rng.choice(np.setdiff1d(np.arange(n), [wanted]), 80, replace=False)
        t0, t1 = w("scanner", "raise") - 1.2, w("scanner", "alarms") + 0.4
        tf = t0 + (t1 - t0) * np.sort(rng.uniform(0, 1, 80))
        cam = np.array([SX, 3.05, 0])

        def fx():
            t = s.t()
            if t < s.M2 or t >= s.M3:
                return VGroup()
            g = VGroup()
            tw = w("scanner", "wanted") - 0.2
            if t >= tw:
                p = Pst[wanted]
                k = ramp(t, tw, 0.5)
                br = VGroup(*[VMobject().set_points_as_corners([[p[0] + sx * 0.34, p[1] + sy * 0.14, 0], [p[0] + sx * 0.34, p[1] + sy * 0.34, 0],
                                                                 [p[0] + sx * 0.14, p[1] + sy * 0.34, 0]]) for sx in (-1, 1) for sy in (-1, 1)])
                g.add(br.set_stroke(ROSE, 4, k), halo_sq([p], 0.05, ROSE, 0.9 * k), squares([p], 0.07, ROSE, k))
            on = fa[tf <= t]
            if len(on):
                pop = 1 + 1.2 * np.exp(-np.maximum(0, t - tf[tf <= t]) * 5)
                g.add(halo_sq(Pst[on], 0.05, AMBER, 0.7), squares(Pst[on], 0.06 * pop, AMBER))
            if t0 - 0.5 <= t <= t1 + 0.6:
                th = -PI / 2 + 1.0 * math.sin(PI * 2.5 * ramp(t, t0, t1 - t0))
                g.add_to_back(beam(cam, th, AMBER, 7.0, min(ramp(t, t0 - 0.5, 0.5), 1 - ramp(t, t1, 0.6))))
            n_on = len(on)
            g.add(gl("false alarms", 0.24, DIM).move_to([SX + 4.9, 2.9, 0]),
                  gl(f"{round(500 * n_on / 80)}", 0.55, AMBER if n_on else DIM).move_to([SX + 4.9, 2.35, 0]))
            return g
        s.add(redraw(fx))
        lens = VGroup(RoundedRectangle(width=0.7, height=0.42, corner_radius=0.08, fill_color="#2A3244", fill_opacity=1, stroke_width=0),
                      Circle(radius=0.12, fill_color=AMBER, fill_opacity=0.9, stroke_width=0)).move_to(cam + UP * 0.1)
        s.win(VGroup(lens, txt("50,000 fans, 1 wanted", 0.28, INK).move_to([SX - 4.4, 2.9, 0])), s.M2, s.M3, fade=0.05)
        s.hud(txt("the rarer the target, the more alarms are wrong", 0.32, AMBER).move_to([0, -2.2, 0]),
              w("scanner", "rarer") - 0.1, w("finale", "Bayes") - 0.4)
        for x in tf[::8]:
            s.sfx("tick", at=float(x), note="G5", soft=True)

    # ================= finale =================
    def build_finale(self):
        s = self
        name = VGroup(big("Thomas Bayes", 0.8, INK), txt("his rule was published in 1763", 0.26, DIM)).arrange(DOWN, buff=0.22)
        s.hud(name.move_to([0, 1.7, 0]), w("finale", "Bayes") - 0.1, w("finale", "Today") - 0.2)
        rule = VGroup(big("Bayes' rule", 0.8, AMBER), txt("How rare was it, before you looked?", 0.3, INK)).arrange(DOWN, buff=0.25)
        s.hud(rule.move_to([0, 1.6, 0]), w("finale", "Today"), s.TR3 + 0.3)
        # the closing card over the town
        t_card = w("finale", "person") + 0.6
        card = VGroup(big("1 in 11", 1.1, INK), txt("a 99% test, a rare disease", 0.3, DIM)).arrange(DOWN, buff=0.22)
        s.win(s.pin(lit(card.move_to([0, 2.55, 0]), AMBER, 0.2, 0.25)), t_card, END - 0.9, fade=0.8)
        s.win(txt("1,000 lights", 0.28, INK).move_to([-2.6, 1.7, 0]), w("finale", "thousand") - 0.1, t_card - 0.3)
        s.win(txt("11 letters", 0.28, AMBER).move_to([0.6, 1.7, 0]), w("finale", "Eleven") - 0.1, t_card - 0.3)
        s.win(txt("1 sick", 0.28, ROSE).move_to([3.3, 1.7, 0]), w("finale", "one") - 0.1, t_card - 0.3)

    # ================= camera =================
    def camera_plan(self):
        S = self.shot
        sine = rate_functions.ease_in_out_sine
        S(0.0, (-0.75, 0.45), 1.12, dur=0.01)
        S(w("hook", "says") - 0.6, (1.4, 0.35), 1.25, dur=2.0, rate=sine)            # find "you"
        S(w("guess", "guess") - 0.3, (1.2, 0.45), 1.15, dur=1.4)
        S(w("stamp", "about") - 0.2, (2.4, 0.9), 1.3, dur=1.4)                     # the answer
        S(w("promise", "By") - 0.3, (1.2, 0.45), 1.12, dur=1.6)
        S(w("wonder", "wait") - 0.2, (1.4, 0.35), 1.25, dur=1.0)
        S(w("wonder", "where") - 0.3, (TX + 0.6, 0.3), 1.02, dur=3.4, rate=sine)      # pull back: the whole town
        S(w("town", "see") - 0.2, (TX, 0.2), 1.0, dur=1.6, rate=sine)
        S(w("town", "sick") - 0.6, (-0.8, -0.6), 1.35, dur=1.6)
        S(w("accurate", "Now") - 0.3, (TX, 0.2), 1.0, dur=1.6)
        S(self.SWS - 1.0, (-1.2, -0.3), 1.2, dur=1.4)
        S(self.SWS + 1.2, (TX, 0.2), 1.0, dur=1.8)
        S(self.FLY + 0.4, (RX, 0.25), 1.0, dur=2.6, rate=sine)                      # follow them to the room
        S(self.REV - 0.4, (RX, 0.0), 1.12, dur=1.0)
        S(self.BACK - 0.2, (TX, 0.2), 1.0, dur=2.6, rate=sine)
        S(w("common", "Watch") - 0.4, (CX, 0.25), 1.0, dur=3.0, rate=sine)
        S(w("common", "means") - 0.4, (CX, 0.5), 1.05, dur=1.2)
        S(w("common", "Same") - 0.4, (13.6, 1.0), 0.38, dur=2.4, rate=sine)            # all three side by side
        S(w("turn", "So") - 0.3, (RX, 0.25), 1.0, dur=2.0, rate=sine)
        S(w("turn", "second") - 0.4, (RX - 1.6, 0.25), 1.0, dur=1.4)
        S(self.M1, (TX, 0.05), 0.95, dur=0.01)                                      # under the wipe
        S(w("bigtown", "sick") - 0.4, (-0.4, -0.4), 1.15, dur=1.6)
        S(w("bigtown", "Test") - 0.4, (TX, 0.05), 0.95, dur=1.4)
        S(w("guess2", "give") + 0.1, (RX, 0.2), 1.0, dur=2.6, rate=sine)
        S(w("reveal2", "Ten") - 0.4, (RX, 0.0), 1.12, dur=1.0)
        S(w("why2", "crowd") - 0.4, (RX, 0.4), 1.0, dur=1.2)
        S(self.M2, (SX, 0.2), 1.0, dur=0.01)
        S(w("scanner", "wanted") - 0.3, (SX + 2.0, -0.9), 1.5, dur=1.6)
        S(w("scanner", "raise") - 0.4, (SX, 0.2), 1.0, dur=1.6)
        S(self.M3, (TX, 0.6), 1.2, dur=0.01)
        S(self.M3 + 0.1, (TX, 0.3), 1.0, dur=4.0, rate=sine)

    # ================= hits, transitions, sound =================
    def moments(self):
        H = self.hit
        H(w("stamp", "nine"), (NX, NY), AMBER, 1.0, sfx="impact")
        H(self.ON + 0.4, (TX, -0.6), AMBER, 1.2, sparks=False, ring=False, punch=False, sfx="chime", note="D6")
        H(self.REV, self.seat_xy[6] + [0, 0.1], ROSE, 1.0, sfx="impact", big=True)
        H(w("turn", "No"), (RX, 2.25), ICE, 0.9, sparks=False, sfx="impact")
        H(w("reveal2", "Ten"), (RX, -0.3), ROSE, 1.1, sfx="impact", big=True)
        H(w("finale", "Bayes"), (0, 1.7), AMBER, 0.8, sparks=False, ring=False, punch=False, sfx="chime", note="G6")
        for t in (self.TR1, self.TR2, self.TR3):
            self.transition(t, "wipe", dur=0.9, sfx="whoosh")
        self.sfx("riser", at=self.SW0, dur=self.SW1 - self.SW0)
        self.sfx("whoosh", at=w("promise", "move") + 0.4)
        self.sfx("riser", at=self.tflag2.min(), dur=self.tflag2.max() - self.tflag2.min())
