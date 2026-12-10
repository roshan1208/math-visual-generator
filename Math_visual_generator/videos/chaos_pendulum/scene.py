"""Two pendulums, a billionth of a degree apart (chaos), mystery / deadpan.

One persistent world: a long clockmaker's bench the camera travels along. Left to right: the single-pendulum stand
(the contrast case, with a coin jar for a gap that only adds), the twin double pendulums (cyan and rose, hung on one
pivot so they read as one until they split), the gap thermometer (central device: a log-scale glass tube whose
mercury is the live gap between the twins, so steady doubling climbs at a steady pace, with a tick per doubling),
the crowd of 1,000 pendulums, and Lorenz's wall chart, which becomes the forecast. The ending pulls out over all of it.
All motion is the real simulation in sim.py (same model as verify.py), read as a pure function of the clock.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import sim  # noqa: E402

from base import *  # noqa: E402,F401

TW, SI, CR = sim.load()
START = sim.START
FPS = config.frame_rate
CY, RO, IC = AMBER, ROSE, ICE                 # accent cyan; rose and ice support
XB, XA, XR, XD, XE = -9.0, 0.0, 6.2, 18.0, 34.0
PY, LA, LS, BENCH = 1.0, 1.42, 2.4, -2.45
RY0, RY1 = -1.5, 3.3                           # gap thermometer, bottom and top (world y)
HI = math.log10(180)
PLATE, GLASS = "#0F1A31", "#1B2A4A"


def w(sec, word, k=1):
    return cue(sec, word, k)


_REF = {}


def _ref(kind):
    if kind not in _REF:
        _REF[kind] = (Text("Hg", font=MONO, font_size=48) if kind == "t" else glyphs("Hg", 48, INK, MONO)).height
    return _REF[kind]


def txt(s, h, color=INK) -> Text:
    """Text whose line height (an "Hg") is h, so every label of one size matches."""
    return Text(s, font=MONO, color=color, font_size=48).scale(h / _ref("t"))


def gl(s, h, color=INK) -> VMobject:
    return glyphs(s, 48, color, MONO).scale(h / _ref("g"))


def wrap(a):
    return (a + PI) % TAU - PI


def fmt_gap(g):
    if g >= 1:
        return f"{g:.1f}°"
    if g >= 1e-9 * 0.999:
        return f"{g:.9f}°"
    return f"{g:.12f}°"


def clock(knots):
    """Sim time from scene time for a run whose speed is piecewise linear through knots [(t, v)]; s = 0 at knots[0]."""
    ts = [k[0] for k in knots]
    vs = [k[1] for k in knots]
    acc = [0.0]
    for i in range(1, len(ts)):
        acc.append(acc[-1] + (vs[i - 1] + vs[i]) / 2 * (ts[i] - ts[i - 1]))

    def s(t):
        if t <= ts[0]:
            return 0.0
        for i in range(1, len(ts)):
            if t < ts[i]:
                u = t - ts[i - 1]
                v = vs[i - 1] + (vs[i] - vs[i - 1]) * u / (ts[i] - ts[i - 1])
                return acc[i - 1] + (vs[i - 1] + v) / 2 * u
        return acc[-1] + vs[-1] * (t - ts[-1])

    def v(t):
        if t <= ts[0]:
            return 0.0
        return float(np.interp(t, ts, vs))
    return s, v


def first_cross(gap_deg, thr=1.0, hz=sim.HZ):
    return float(np.argmax(gap_deg > thr) / hz)


GAP9 = np.degrees(np.abs(wrap(TW[:, 1, 1] - TW[:, 1, 0])))
GAP12 = np.degrees(np.abs(wrap(TW[:, 1, 2] - TW[:, 1, 0])))
X9, X12 = first_cross(GAP9), first_cross(GAP12)       # 15.06 s and 18.80 s (verify.py)
SGAP = np.maximum.accumulate(np.degrees(np.abs(SI[:, 0, 1] - SI[:, 0, 0])))


def lorenz_runs():
    def f(s):
        x, y, z = s
        return np.array([10 * (y - x), x * (28 - z) - y, x * y - 8 / 3 * z])
    out = []
    for x0 in (5.06127, 5.06):
        s, h, xs = np.array([x0, 5.0, 20.0]), 0.004, []
        for _ in range(9000):
            k1 = f(s); k2 = f(s + h / 2 * k1); k3 = f(s + h / 2 * k2); k4 = f(s + h * k3)
            s = s + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
            xs.append(s[0])
        out.append(np.array(xs))
    d = np.abs(out[0] - out[1])
    td = int(np.argmax(d > 4.0))
    n = int(td / 0.72)
    return out[0][:n], out[1][:n]


class ChaosPendulum(BaseScene):
    def construct(self):
        self.init_stage()
        self.precompute()
        self.build_world()
        self.build_singles()
        self.build_twins()
        self.build_plates()
        self.build_ruler()
        self.build_crowd()
        self.build_wall()
        self.build_words()
        self.camera_plan()
        self.moments()
        self.run_to(END)
        self.finish_stage()

    # ================= timing =================
    def precompute(self):
        self.TR1 = speech_end("thousand") + 0.15
        self.TR2 = speech_end("forecast") + 0.2
        self.CUT1, self.CUT2 = self.TR1 + 0.45, self.TR2 + 0.45
        self.PULL = w("finale", "chaos") - 0.1
        # the twin runs on stand A: (release, glide start, glide end, clock)
        r0 = w("problem", "this") - 16.8                                   # split lands on "this"
        r1 = w("clue2", "elbow") - 0.1                                     # slow motion for the elbow
        r2 = w("rule", "fifteen") - 15.0                                   # real time: 15 s lands on "fifteen"
        r3 = w("closer", "trillionth") + 1.6
        t_ice = w("closer", "Less") - 0.3                                  # the trillionth pair splits here
        k3 = X12 / (t_ice - r3)
        r4 = w("finale", "strangers") - 16.8
        self.k3 = k3
        self.runs = [
            dict(start=-1e9, rel=r0, glide=None, clk=clock([(r0, 1.0)])),
            dict(start=w("clue2", "Clue") - 0.1, rel=r1, glide=(w("clue2", "Clue") - 0.1, r1 - 0.15),
                 clk=clock([(r1, 0.5)])),
            dict(start=w("clue3", "ruler") + 0.2, rel=r2, glide=(w("clue3", "ruler") + 0.2, r2 - 0.5),
                 clk=clock([(r2, 1.0)])),
            dict(start=w("closer", "trillionth") + 0.7, rel=r3, glide=(w("closer", "trillionth") + 0.7, r3 - 0.1),
                 clk=clock([(r3, k3), (t_ice + 0.3, k3), (t_ice + 1.5, 1.0)])),
            dict(start=self.CUT2, rel=r4, glide=None, clk=clock([(r4 - 20, 1.0)])),
        ]
        self.runs[4]["clk"] = (lambda t, r4=r4: t - r4, lambda t: 1.0)
        self.runs[0]["clk"] = (lambda t, r0=r0: t - r0, lambda t: 1.0)
        # singles: fast-forward so the plate reads 1:00 on "After a minute"
        a, b, c = w("clue1", "arm"), w("clue1", "A"), w("clue1", "minute", 2) - 0.1
        k = 1 + (60 - (c - a)) / (c - b - 0.8)
        self.sclk = clock([(a, 1.0), (b, 1.0), (b + 0.8, k), (c - 0.8, k), (c, 1.0)])
        self.crowd_rel = w("thousand", "everything") - 15.2
        self.L1, self.L2 = lorenz_runs()

    def run_of(self, t):
        i = 0
        for j, r in enumerate(self.runs):
            if t >= r["start"]:
                i = j
        return i

    def twin_state(self, t, i=None):
        """(a1[3], a2[3], speed) of stand A at time t."""
        i = self.run_of(t) if i is None else i
        r = self.runs[i]
        if r["glide"] and t < r["rel"]:
            g0, g1 = r["glide"]
            prev = self.twin_state(g0 - 1e-6, i - 1)
            a = ease((t - g0) / (g1 - g0))
            tgt1 = START + TAU * np.round((prev[0] - START) / TAU)
            tgt2 = START + TAU * np.round((prev[1] - START) / TAU)
            return prev[0] + (tgt1 - prev[0]) * a, prev[1] + (tgt2 - prev[1]) * a, 0.0
        s_fn, v_fn = r["clk"]
        st = sim.sample(TW, max(0.0, s_fn(t)))
        return st[0], st[1], v_fn(t)

    def twin_sim_time(self, t):
        r = self.runs[self.run_of(t)]
        return max(0.0, r["clk"][0](t)) if t >= r["rel"] else 0.0

    def twin_gap(self, t, body=1):
        a1, a2, _ = self.twin_state(t)
        r = self.runs[self.run_of(t)]
        if t < r["rel"] and r["glide"]:
            return 1e-9 if body == 1 else 1e-12
        s = self.twin_sim_time(t)
        arr = GAP9 if body == 1 else GAP12
        return max(float(sim.sample(arr, s)), 1e-9 if body == 1 else 1e-12) if s > 0 else (1e-9 if body == 1 else 1e-12)

    def visible(self, t, station):
        if t >= self.PULL - 0.2:
            return True
        win = {"B": [(0, w("clue2", "Clue") + 1.0)],
               "A": [(0, w("thousand", "Now") - 0.2), (self.CUT2 - 0.1, END)],
               "D": [(w("closer", "fast") - 0.5, self.CUT1 + 0.05)],
               "E": [(self.CUT1 - 0.05, self.CUT2 + 0.05)]}[station]
        return any(a <= t <= b for a, b in win)

    # ================= the bench =================
    def gantry(self, x, half=3.3):
        posts = VGroup(*[RoundedRectangle(corner_radius=0.05, width=0.16, height=PY + 0.38 - BENCH, fill_color=AXIS,
                                          fill_opacity=1, stroke_width=0).move_to([x + sx * half, (PY + 0.38 + BENCH) / 2, 0])
                         for sx in (-1, 1)])
        bar = RoundedRectangle(corner_radius=0.06, width=2 * half + 0.36, height=0.16, fill_color=AXIS, fill_opacity=1,
                               stroke_width=0).move_to([x, PY + 0.3, 0])
        edge = Line([x - half - 0.15, PY + 0.37, 0], [x + half + 0.15, PY + 0.37, 0], stroke_color=IC, stroke_width=1.5,
                    stroke_opacity=0.35)
        hanger = Rectangle(width=0.08, height=0.28, fill_color=DIM, fill_opacity=1, stroke_width=0).move_to([x, PY + 0.15, 0])
        feet = VGroup(*[RoundedRectangle(corner_radius=0.04, width=0.6, height=0.1, fill_color=AXIS, fill_opacity=1,
                                         stroke_width=0).move_to([x + sx * half, BENCH + 0.05, 0]) for sx in (-1, 1)])
        frame = VGroup(posts, bar, feet, hanger)
        return VGroup(shadow(frame, (0.06, -0.1), 0.16, 0.45), frame, edge)

    def build_world(self):
        top = Rectangle(width=58, height=2.4, fill_color="#0C1426", fill_opacity=1, stroke_width=0)
        top.move_to([15, BENCH - 1.2, 0])
        lip = Line([-14, BENCH, 0], [44, BENCH, 0], stroke_color=AXIS, stroke_width=4)
        sheen = Line([-14, BENCH - 0.06, 0], [44, BENCH - 0.06, 0], stroke_color=IC, stroke_width=1, stroke_opacity=0.18)
        pools = VGroup(*[Ellipse(width=7 * k, height=0.9 * k, fill_color=c, fill_opacity=0.05, stroke_width=0)
                         .move_to([x, BENCH + 0.05, 0]) for x, c in [(XB, IC), (XA, CY), (XR, CY), (XD, RO), (XE, IC)]
                         for k in (1.0, 0.7, 0.45)])
        self.add(top, pools, lip, sheen)
        for x, h in [(XB, 2.5), (XA, 3.3), (XD, 3.3)]:
            self.add(self.gantry(x, h))

    # ================= drawing =================
    @staticmethod
    def bob(p, color, r, op=1.0):
        g = VGroup()
        for k, (rr, oo) in enumerate([(2.6, 0.07), (1.8, 0.14), (1.3, 0.3)]):
            g.add(Circle(radius=r * rr, stroke_width=0, fill_color=color, fill_opacity=oo * op).move_to(p))
        g.add(Circle(radius=r, stroke_width=0, fill_color=color, fill_opacity=op).move_to(p))
        g.add(Circle(radius=r * 0.4, stroke_width=0, fill_color=WHITE, fill_opacity=0.7 * op).move_to(p + np.array([-r * 0.25, r * 0.25, 0])))
        return g

    def double(self, piv, a1, a2, color, wd, r, op=1.0, L=LA):
        p1 = piv + L * np.array([math.sin(a1), -math.cos(a1), 0])
        p2 = p1 + L * np.array([math.sin(a2), -math.cos(a2), 0])
        arm = VMobject().set_points_as_corners([piv, p1, p2]).set_stroke(color, wd, op)
        arm.joint_type = LineJointType.ROUND
        return VGroup(arm, self.bob(p1, color, r * 0.62, op), self.bob(p2, color, r, op)), p1, p2

    @staticmethod
    def trail(pts, color, width, op=0.9, pieces=5):
        g = VGroup()
        n = len(pts)
        for k in range(pieces):
            a, b = k * (n - 1) // pieces, (k + 1) * (n - 1) // pieces + 1
            seg = VMobject().set_points_smoothly(pts[a:b]) if b - a > 2 else VMobject().set_points_as_corners(pts[a:b])
            g.add(seg.set_stroke(color, width * (0.4 + 0.6 * (k + 1) / pieces), op * ((k + 1) / pieces) ** 1.6))
        return g

    # ================= stand B: single pendulums + coin jar =================
    def build_singles(self):
        piv = np.array([XB, PY, 0])
        s_fn, v_fn = self.sclk
        jx, jb, jh = -4.9, BENCH + 0.02, 1.45

        def fx():
            t = self.t()
            g = VGroup()
            if not self.visible(t, "B"):
                return g
            v = v_fn(t)
            for body, color, wd, r in ((1, RO, 9, 0.16), (0, CY, 4.5, 0.12)):
                pts = []
                for j in range(16):
                    tt = t - 0.6 * j / 15 / max(1.0, v ** 0.7)
                    a = sim.sample(SI, s_fn(tt), sim.SHZ)[0][body]
                    pts.append(piv + LS * np.array([math.sin(a), -math.cos(a), 0]))
                g.add(self.trail(pts[::-1], color, 6 if body else 3, 0.5))
                K = 5 if v > 2 else 1
                for j in range(K):
                    a = sim.sample(SI, s_fn(t) - v * j / K / FPS, sim.SHZ)[0][body]
                    p = piv + LS * np.array([math.sin(a), -math.cos(a), 0])
                    op = 1.0 if K == 1 else 1.6 / K
                    arm = Line(piv, p).set_stroke(color, wd, op)
                    g.add(arm, self.bob(p, color, r, op))
            g.add(Circle(radius=0.07, fill_color=INK, fill_opacity=1, stroke_width=0).move_to(piv))
            # the coin jar: one coin per full swing, the gap adds a little each time
            sv = s_fn(t)
            n_f = sv / 2.75
            n = min(int(n_f), 24)
            for i in range(n):
                y = jb + 0.08 + i * 0.054
                if i == n - 1 and n_f - int(n_f) < 0.25 and n < 24 and v < 2:
                    y += (jh - 0.1) * (1 - ease((n_f - int(n_f)) / 0.25))
                g.add(Ellipse(width=0.42, height=0.1, fill_color=CY, fill_opacity=0.85, stroke_color=WHITE,
                              stroke_width=0.8, stroke_opacity=0.5).move_to([jx, y, 0]))
            return g

        self.add(redraw(fx))
        jar = RoundedRectangle(corner_radius=0.12, width=0.6, height=jh, fill_color=GLASS, fill_opacity=0.35,
                               stroke_color=IC, stroke_width=2, stroke_opacity=0.55).move_to([jx, jb + jh / 2, 0])
        rim = Line([jx - 0.34, jb + jh, 0], [jx + 0.34, jb + jh, 0], stroke_color=IC, stroke_width=3, stroke_opacity=0.6)
        self.win(grounded(VGroup(jar, rim), (0.04, -0.06), 0.1, 0.35), w("clue1", "Clue") - 0.6, None, fade=0.5)
        self.win(txt("the gap", 0.2, DIM).move_to([jx, jb + jh + 0.25, 0]), w("clue1", "gap") - 0.2, w("clue2", "Clue"))

    # ================= stand A: the twins =================
    def build_twins(self):
        piv = np.array([XA, PY, 0])
        bodies = [(2, IC, 12, 0.19), (1, RO, 8.5, 0.155), (0, CY, 4.5, 0.12)]

        def fx():
            t = self.t()
            g = VGroup()
            if not self.visible(t, "A"):
                return g
            i = self.run_of(t)
            a1, a2, v = self.twin_state(t)
            show = [b for b in bodies if b[0] != 2 or i == 3]
            # trails of the lower bobs
            for b, color, wd, r in show:
                pts = []
                for j in range(20):
                    tt = t - 0.9 * j / 19 / max(1.0, v ** 0.6)
                    q1, q2, _ = self.twin_state(tt)
                    p1 = piv + LA * np.array([math.sin(q1[b]), -math.cos(q1[b]), 0])
                    pts.append(p1 + LA * np.array([math.sin(q2[b]), -math.cos(q2[b]), 0]))
                g.add(self.trail(pts[::-1], color, 7 if b else 3.5, 0.55))
            K = 4 if v > 2 else 1
            for b, color, wd, r in show:
                for j in range(K):
                    q1, q2 = (a1, a2) if j == 0 else self.twin_state(t - j / K / FPS)[:2]
                    m, _, _ = self.double(piv, q1[b], q2[b], color, wd, r, 1.0 if K == 1 else 1.5 / K)
                    g.add(m)
            g.add(Circle(radius=0.075, fill_color=INK, fill_opacity=1, stroke_width=0).move_to(piv))
            return g

        self.add(redraw(fx))
        self.build_elbow()

    def build_elbow(self):
        piv = np.array([XA, PY, 0])
        t_in, t_out = w("clue2", "elbow"), speech_end("clue2") + 0.4
        fl, ya, ft = w("clue2", "flings"), w("clue2", "yanks"), w("clue2", "mistake")

        def pts(t):
            a1, a2, _ = self.twin_state(t)
            p1 = piv + LA * np.array([math.sin(a1[0]), -math.cos(a1[0]), 0])
            p2 = p1 + LA * np.array([math.sin(a2[0]), -math.cos(a2[0]), 0])
            return p1, p2

        def fx():
            t = self.t()
            g = VGroup()
            a = gate(t, t_in, t_in + 0.4, t_out - 0.4, t_out)
            if a <= 0:
                return g
            p1, p2 = pts(t)
            g.add(Circle(radius=0.3, stroke_color=INK, stroke_width=3, stroke_opacity=0.9 * a).move_to(p1))
            g.add(Circle(radius=0.42, stroke_color=CY, stroke_width=8, stroke_opacity=0.18 * a).move_to(p1))
            fa = gate(t, fl, fl + 0.3, fl + 1.5, fl + 1.9)
            if fa > 0:
                q1, q2 = pts(t - 0.05)
                d = p2 - q2
                n = np.linalg.norm(d)
                if n > 1e-4:
                    g.add(Arrow(p2, p2 + d / n * 0.95, buff=0, stroke_width=6, color=INK,
                                max_tip_length_to_length_ratio=0.3).set_opacity(fa))
            yb = gate(t, ya, ya + 0.3, ya + 1.5, ya + 1.9)
            if yb > 0:
                d = p2 - p1
                g.add(Arrow(p1, p1 + d / np.linalg.norm(d) * 0.8, buff=0, stroke_width=6, color=RO,
                            max_tip_length_to_length_ratio=0.3).set_opacity(yb))
            fb = gate(t, ft, ft + 0.4, t_out - 0.4, t_out)
            if fb > 0:
                arc = Arc(radius=0.55, start_angle=3 * (t - ft), angle=1.55 * PI, stroke_color=CY, stroke_width=4,
                          arc_center=p1)
                arc.add_tip(tip_length=0.16, tip_width=0.16)
                arc.set_stroke(opacity=fb)
                arc.tip.set_fill(CY, opacity=fb)
                g.add(arc)
            return g

        self.add(redraw(fx))
        speed = gl("slow motion  ½×", 0.2, DIM).move_to([XA, PY + 0.7, 0])
        self.win(speed, self.runs[1]["rel"], self.runs[2]["start"])

        def ff():
            t = self.t()
            g = VGroup()
            if self.run_of(t) == 3 and self.runs[3]["rel"] <= t and self.runs[3]["clk"][1](t) > 1.5:
                g.add(gl(f"fast-forward  {self.k3:.1f}×", 0.2, DIM).move_to([XA, PY + 0.7, 0]))
            return g
        self.add(redraw(ff))

    # ================= plates (live readouts on the bench) =================
    def plate(self, x, wd):
        p = RoundedRectangle(corner_radius=0.1, width=wd, height=0.66, fill_color=PLATE, fill_opacity=1,
                             stroke_color=AXIS, stroke_width=2).move_to([x, BENCH + 0.37, 0])
        return grounded(p, (0.04, -0.06), 0.1, 0.4)

    def rows(self, x, wd, items, op=1.0):
        g = VGroup()
        for k, (lab, val, col) in enumerate(items):
            y = BENCH + 0.52 - 0.3 * k
            if lab:
                g.add(gl(lab, 0.15, DIM).move_to([x - wd / 2 + 0.25, y, 0], aligned_edge=LEFT).set_opacity(op))
            if val:
                g.add(gl(val, 0.19, col).move_to([x + wd / 2 - 0.25, y, 0], aligned_edge=RIGHT).set_opacity(op))
        return g

    def build_plates(self):
        self.add(self.plate(XA, 5.4), self.plate(XB, 4.6), self.plate(XD, 6.2))
        bill = w("hook", "billionth")
        r = self.runs

        def plate_a():
            t = self.t()
            if not self.visible(t, "A"):
                return VGroup()
            i = self.run_of(t)
            g9 = fmt_gap(self.twin_gap(t, 1))
            if i in (0, 4):
                t0 = bill if i == 0 else w("finale", "billionth")
                t1 = w("problem", "They") if i == 0 else w("finale", "Fifteen")
                items = []
                if t >= t0:
                    items.append(("START GAP", "0.000000001°", RO))
                if t >= t1:
                    items.append(("GAP NOW", g9, CY))
                return self.rows(XA, 5.4, items, min(1, (t - t0) / 0.3) if t >= t0 else 0)
            if i == 1:
                return self.rows(XA, 5.4, [("START GAP", "0.000000001°", RO), ("GAP NOW", g9, CY)])
            if i == 2:
                s = self.twin_sim_time(t)
                return self.rows(XA, 5.4, [("TIME", f"{s:.1f} s", INK), ("GAP", g9, CY)])
            s = self.twin_sim_time(t)
            v1 = f"{min(s, X9):.1f} s"
            v2 = f"{min(s, X12):.1f} s"
            return self.rows(XA, 5.4, [("BILLIONTH", v1, CY), ("TRILLIONTH", v2, IC)])

        def plate_b():
            t = self.t()
            if not self.visible(t, "B") or t < w("clue1", "Clue") - 0.6:
                return VGroup()
            s = self.sclk[0](t)
            m, sec = divmod(int(s), 60)
            return self.rows(XB, 4.6, [("TIME", f"{m}:{sec:02d}", INK),
                                       ("GAP", fmt_gap(max(1e-9, float(sim.sample(SGAP, s, sim.SHZ)))), CY)])

        self.add(redraw(plate_a), redraw(plate_b))
        lab = VGroup(gl("1,000 PENDULUMS", 0.15, DIM).move_to([XD - 2.85, BENCH + 0.52, 0], aligned_edge=LEFT),
                     gl("each 0.000000001° from the next", 0.19, RO).move_to([XD + 2.85, BENCH + 0.22, 0], aligned_edge=RIGHT))
        self.win(lab, w("thousand", "drop"), None)

    # ================= the gap thermometer =================
    def build_ruler(self):
        t_in = w("clue3", "ruler") - 0.2
        lo0, lo1 = w("closer", "thousand"), w("closer", "trillionth") + 0.3
        walk = [(w("clue3", "Twice"), "×2"), (w("clue3", "Four"), "×4"), (w("clue3", "Eight"), "×8"),
                (w("clue3", "Sixteen"), "×16")]
        walk_out = w("clue3", "On") - 0.1
        all30 = w("rule", "Thirty")
        bil = w("rule", "billion")
        ten = w("closer", "ten") - 0.5
        decades = [(-12, "a trillionth°"), (-9, "a billionth°"), (-6, "a millionth°"), (-3, "a thousandth°"),
                   (0, "1°"), (HI, "180°")]

        def lo(t):
            return -9 - 3 * ease((t - lo0) / (lo1 - lo0))

        def Y(lg, t):
            return RY0 + (lg - lo(t)) / (HI - lo(t)) * (RY1 - RY0)

        tube = RoundedRectangle(corner_radius=0.17, width=0.36, height=RY1 - RY0 + 0.4, fill_color=GLASS, fill_opacity=0.5,
                                stroke_color=IC, stroke_width=2.2, stroke_opacity=0.6).move_to([XR, (RY0 + RY1) / 2, 0])
        bulb = Circle(radius=0.3, fill_color=GLASS, fill_opacity=0.6, stroke_color=IC, stroke_width=2.2,
                      stroke_opacity=0.6).move_to([XR, RY0 - 0.42, 0])
        base = RoundedRectangle(corner_radius=0.05, width=1.1, height=0.12, fill_color=AXIS, fill_opacity=1,
                                stroke_width=0).move_to([XR, BENCH + 0.06, 0])
        stem = Rectangle(width=0.08, height=0.25, fill_color=AXIS, fill_opacity=1, stroke_width=0).move_to([XR, BENCH + 0.22, 0])
        body = VGroup(base, stem, tube, bulb)
        self.win(grounded(body, (0.05, -0.08), 0.14, 0.45), t_in, None, fade=0.5)

        def fx():
            t = self.t()
            g = VGroup()
            a = ease((t - t_in) / 0.5)
            if a <= 0 or not (self.visible(t, "A") or t >= self.PULL - 0.2):
                return g
            i = self.run_of(t)
            # decade ticks and labels
            for lg, name in decades:
                y = Y(lg, t)
                if y < RY0 - 0.01:
                    continue
                op = a * min(1.0, (y - RY0 + 0.02) / 0.3) if lg == -12 else a
                g.add(Line([XR + 0.2, y, 0], [XR + 0.42, y, 0], stroke_color=INK, stroke_width=2.5, stroke_opacity=op))
                g.add(gl(name, 0.2, INK if lg >= -9 else IC).move_to([XR + 0.52, y, 0], aligned_edge=LEFT).set_opacity(op))
            # a tick per doubling (left side)
            ks = list(range(1, 31)) + (list(range(-10, 0)) if t > lo0 else [])
            lit_n = 0 if t < all30 else int(30 * min(1, (t - all30) / 1.3)) + 1
            tops, bots, hot_t, hot_b = [], [], [], []
            for k in ks:
                y = Y(math.log10(1e-9 * 2 ** k), t)
                if y < RY0 - 0.01:
                    continue
                hot = (1 <= k <= len([1 for tw, _ in walk if t >= tw]) and t < walk_out) or (1 <= k < lit_n) or \
                      (k < 0 and t >= ten + 0.08 * (10 + k))
                L = 0.26 if hot else 0.13
                (hot_t if hot else tops).append([XR - 0.2 - L, y, 0])
                (hot_b if hot else bots).append([XR - 0.2, y, 0])
            if tops:
                g.add(segments(np.array(tops), np.array(bots), stroke_color=DIM, stroke_width=1.6, stroke_opacity=0.8 * a))
            if hot_t:
                g.add(segments(np.array(hot_t), np.array(hot_b), stroke_color=CY, stroke_width=7, stroke_opacity=0.18 * a))
                g.add(segments(np.array(hot_t), np.array(hot_b), stroke_color=CY, stroke_width=2.6, stroke_opacity=a))
            for k, (tw, lab) in enumerate(walk):
                if tw <= t < walk_out + 0.3:
                    o = a * min(1, (t - tw) / 0.25) * min(1, (walk_out + 0.3 - t) / 0.3)
                    g.add(gl(lab, 0.22, CY).move_to([XR - 0.56, Y(math.log10(1e-9 * 2 ** (k + 1)), t), 0],
                                                     aligned_edge=RIGHT).set_opacity(o))
            # the mercury: the live gap between the twins
            cols = [(1, CY, 0.0, 0.16)] if i != 3 else [(1, CY, -0.07, 0.11), (2, IC, 0.07, 0.11)]
            for body, col, dx, wd in cols:
                gap = self.twin_gap(t, body)
                y = min(Y(math.log10(gap), t), RY1 + 0.1)
                h = y - (RY0 - 0.3)
                if h > 0:
                    for ww, oo in ((wd * 2.6, 0.12), (wd * 1.7, 0.22), (wd, 1.0)):
                        g.add(Rectangle(width=ww, height=h, stroke_width=0, fill_color=col, fill_opacity=oo * a)
                              .move_to([XR + dx, RY0 - 0.3 + h / 2, 0]))
                    g.add(self.bob(np.array([XR + dx, y, 0]), col, 0.07, a))
            g.add(self.bob(np.array([XR, RY0 - 0.42, 0]), CY, 0.2, a * 0.9))
            # readouts
            ra = gate(t, walk_out, walk_out + 0.3, all30 - 0.4, all30)
            if ra > 0:
                n = self.twin_gap(t, 1) / 1e-9
                g.add(gl(f"×{n:,.0f}", 0.24, INK).move_to([XR - 0.5, min(Y(math.log10(n * 1e-9), t), RY1), 0],
                                                         aligned_edge=RIGHT).set_opacity(ra))
            ba = gate(t, bil, bil + 0.35, lo0 - 0.5, lo0)
            if ba > 0:
                g.add(gl("×1,000,000,000", 0.24, CY).move_to([XR - 0.6, Y(math.log10(1e-9 * 2 ** 30), t), 0],
                                                            aligned_edge=RIGHT).set_opacity(ba))
                g.add(gl("30 doublings", 0.17, DIM).move_to([XR - 0.6, Y(math.log10(1e-9 * 2 ** 30), t) - 0.3, 0],
                                                           aligned_edge=RIGHT).set_opacity(ba))
            ta = gate(t, ten + 0.8, ten + 1.1, w("thousand", "Now") - 1.5, w("thousand", "Now") - 1.1)
            if ta > 0:
                y0, y1 = Y(-12, t), Y(-9, t)
                g.add(segments(np.array([[XR - 0.62, y0, 0], [XR - 0.62, y0, 0], [XR - 0.62, y1, 0]]),
                               np.array([[XR - 0.62, y1, 0], [XR - 0.5, y0, 0], [XR - 0.5, y1, 0]]),
                               stroke_color=CY, stroke_width=3, stroke_opacity=ta))
                g.add(gl("10 doublings", 0.22, CY).move_to([XR - 0.8, (y0 + y1) / 2, 0], aligned_edge=RIGHT).set_opacity(ta))
            return g

        self.add(redraw(fx))
        plus = gl("+3.7 s", 0.5, CY).move_to([XR - 1.75, 2.75, 0])
        self.plus = plus
        self.win(lit(plus, CY, 0.25, 0.4), w("closer", "four") - 0.05, w("closer", "fast") + 0.2)

    # ================= stand D: the crowd =================
    def build_crowd(self):
        piv = np.array([XD, PY, 0])
        n, bins = CR.shape[2], 8
        cols = [interpolate_color(ManimColor(CY), ManimColor(IC), min(1, 2 * k / (bins - 1))) if k < bins / 2 else
                interpolate_color(ManimColor(IC), ManimColor(RO), (k - bins / 2 + 0.5) / (bins / 2 - 0.5)) for k in range(bins)]
        idx = np.array_split(np.arange(n), bins)

        def pos(s):
            st = sim.sample(CR, max(0.0, s), sim.CHZ)
            a1, a2 = st[0], st[1]
            p1 = np.stack([XD + LA * np.sin(a1), PY - LA * np.cos(a1), np.zeros(n)], 1)
            p2 = p1 + np.stack([LA * np.sin(a2), -LA * np.cos(a2), np.zeros(n)], 1)
            return p1, p2

        def fx():
            t = self.t()
            g = VGroup()
            if not self.visible(t, "D"):
                return g
            s = t - self.crowd_rel
            p1, p2 = pos(s)
            far = t >= self.PULL + 1.0                    # tiny in the pull-out: arms and heads only
            hist = [] if far else [pos(s - 0.05 * j)[1] for j in range(1, 4)]
            P0 = np.repeat(piv[None], n, 0)
            for k, ii in enumerate(idx):
                c = cols[k]
                g.add(segments(np.concatenate([P0[ii], p1[ii]]), np.concatenate([p1[ii], p2[ii]]),
                               stroke_color=c, stroke_width=2.2, stroke_opacity=0.3 if not far else 0.5))
                prev = p2[ii]
                for j, h in enumerate(hist):
                    g.add(segments(h[ii], prev, stroke_color=c, stroke_width=4.5 - 0.9 * j, stroke_opacity=0.8 * (1 - j / 3.5)))
                    prev = h[ii]
                g.add(segments(p2[ii] - np.array([0.012, 0, 0]), p2[ii] + np.array([0.012, 0, 0]), stroke_color=WHITE,
                               stroke_width=3, stroke_opacity=0.5))
            g.add(Circle(radius=0.075, fill_color=INK, fill_opacity=1, stroke_width=0).move_to(piv))
            return g

        self.add(redraw(fx))
        self.crowd_pos = pos
        self.crowd_cols = cols

    # ================= wall E: Lorenz's printout, then the forecast =================
    def build_wall(self):
        cx, cy, W, H = XE, 1.05, 11.2, 4.0
        panel = RoundedRectangle(corner_radius=0.16, width=W, height=H, fill_color=PLATE, fill_opacity=1,
                                 stroke_color=AXIS, stroke_width=3).move_to([cx, cy, 0])
        self.add(grounded(panel, (0.06, -0.1), 0.18, 0.5))
        x0, x1, yc, yh = cx - W / 2 + 0.6, cx + W / 2 - 0.6, 0.72, 1.3
        lor_in, lor_out = self.CUT1, w("forecast", "air") - 0.2
        grid = VGroup(*[Line([x, yc - yh - 0.1, 0], [x, yc + yh + 0.1, 0]) for x in np.linspace(x0, x1, 11)],
                      *[Line([x0, y, 0], [x1, y, 0]) for y in np.linspace(yc - yh, yc + yh, 5)])
        grid.set_stroke(GRID, 1.5)
        head = VGroup(gl("WEATHER RUN  ·  E. LORENZ  ·  1961", 0.2, DIM).move_to([x0, cy + H / 2 - 0.3, 0], aligned_edge=LEFT))
        self.win(VGroup(grid, head), lor_in, lor_out)
        L1, L2 = self.L1, self.L2
        n = len(L1)
        X = np.linspace(x0, x1, n)
        sc = yh / 20.0
        p1a, p1b = self.CUT1 + 0.3, w("lorenz", "computer") + 0.6
        year = txt("1961", 0.9, IC).move_to([cx + W / 2 - 1.3, cy + H / 2 - 0.65, 0])
        self.win(lit(year, IC, 0.25, 0.25), w("lorenz", "1961") - 0.1, w("lorenz", "To") - 0.2)
        p2a, p2b = w("lorenz", "An"), w("lorenz", "sky") + 0.4

        def curve(L, frac, color, wd, op):
            m = max(2, int(n * frac))
            pts = np.stack([X[:m], yc + L[:m] * sc, np.zeros(m)], 1)[::3]
            if len(pts) < 2:
                return VGroup()
            c = VMobject(fill_opacity=0).set_points_as_corners(pts)
            return VGroup(c.copy().set_stroke(color, wd * 3.5, 0.15 * op), c.set_stroke(color, wd, op))

        def fx():
            t = self.t()
            g = VGroup()
            a = gate(t, lor_in, lor_in + 0.4, lor_out - 0.4, lor_out)
            if a <= 0:
                return g
            f1 = min(1.0, max(0.0, (t - p1a) / (p1b - p1a)))
            f2 = (t - p2a) / (p2b - p2a)
            if f1 > 0:
                g.add(curve(L1, f1, CY, 5, a))
            if f2 > 0:
                g.add(curve(L2, min(1, f2), RO, 4, a))
            return g

        self.add(redraw(fx))
        # the typed inputs
        ry1, ry2, rx = -1.35, -1.85, cx - W / 2 + 0.6
        typed1 = w("lorenz", "typed") - 0.4
        r1 = VGroup(gl("RUN 1", 0.17, DIM).move_to([rx, ry1, 0], aligned_edge=LEFT),
                    gl("0.506127", 0.26, CY).move_to([rx + 1.0, ry1, 0], aligned_edge=LEFT))
        self.win(r1, typed1, lor_out)
        lab2 = gl("RUN 2", 0.17, DIM).move_to([rx, ry2, 0], aligned_edge=LEFT)
        self.win(lab2, w("lorenz", "point", 1) - 0.3, lor_out)
        keys = [(w("lorenz", "point", 1), "0."), (w("lorenz", "five", 1), "0.5"), (w("lorenz", "oh", 1), "0.50"),
                (w("lorenz", "six", 1), "0.506")]
        ghost = [(w("lorenz", "one", 2), "1"), (w("lorenz", "two"), "12"), (w("lorenz", "seven"), "127")]
        cut = w("lorenz", "seven") + 0.35
        for tw, _ in keys:
            self.sfx("tick", at=tw, note="A5", soft=True)

        def typed():
            t = self.t()
            g = VGroup()
            if not (keys[0][0] <= t < lor_out + 0.3):
                return g
            o = min(1.0, (lor_out + 0.3 - t) / 0.3)
            s2 = [v for tw, v in keys if t >= tw][-1]
            m = gl(s2, 0.26, RO).move_to([rx + 1.0, ry2, 0], aligned_edge=LEFT).set_opacity(o)
            g.add(m)
            gs = [v for tw, v in ghost if t >= tw]
            if gs:
                gh = gl(gs[-1], 0.26, DIM).next_to(m, RIGHT, buff=0.03).set_opacity(o)
                g.add(gh)
                if t >= cut:
                    a = min(1.0, (t - cut) / 0.25)
                    x0 = gh.get_left()[0] - 0.04
                    g.add(Line([x0, ry2, 0], [x0 + (gh.width + 0.08) * a, ry2, 0], stroke_color=RO, stroke_width=3,
                               stroke_opacity=o))
            return g

        self.add(redraw(typed))
        part = gl("≈ 1 part in 4,000", 0.26, INK).move_to([cx + 1.3, (ry1 + ry2) / 2, 0])
        self.win(part, w("lorenz", "About"), lor_out)
        # coffee
        cup = VGroup(RoundedRectangle(corner_radius=0.06, width=0.36, height=0.34, fill_color=INK, fill_opacity=0.9,
                                      stroke_width=0),
                     Arc(radius=0.1, start_angle=-PI / 2, angle=PI, stroke_color=INK, stroke_width=4).shift(RIGHT * 0.2))
        cup.move_to([cx + 4.4, BENCH + 0.2, 0])
        cin, cout = w("lorenz", "coffee") - 0.3, lor_out

        def steam():
            t = self.t()
            g = VGroup()
            a = gate(t, cin, cin + 0.3, cout - 0.3, cout)
            if a <= 0:
                return g
            for k in range(3):
                ph = (t * 0.7 + k / 3) % 1
                ys = np.linspace(0, 0.5, 12)
                pts = np.stack([cx + 4.3 + 0.1 * k + 0.05 * np.sin(ys * 12 + t * 3 + k), BENCH + 0.42 + ys + ph * 0.2,
                                np.zeros(12)], 1)
                g.add(VMobject().set_points_smoothly(pts).set_stroke(INK, 2, 0.4 * a * (1 - ph)))
            return g

        self.win(cup, cin, cout)
        self.add(redraw(steam))
        later = gl("1 hour later", 0.2, DIM).move_to([cx + 4.25, BENCH + 1.05, 0])
        self.win(later, w("lorenz", "hour") - 0.1, cout)
        self.build_forecast(cx, cy, W, H)

    def build_forecast(self, cx, cy, W, H):
        f_in = w("forecast", "air") - 0.2
        e_in = w("forecast", "Every") - 0.1
        dbl, two, chaos = w("forecast", "doubles"), w("forecast", "two"), w("forecast", "Chaos")
        # the air: a field of tiny double pendulums over faint isobars
        iso = VGroup()
        for k, (ex, ey, rx, ry) in enumerate([(-2.6, 0.9, 2.3, 1.1), (-2.6, 0.9, 1.4, 0.65), (2.4, 0.5, 2.6, 1.2),
                                              (2.4, 0.5, 1.5, 0.7), (2.4, 0.5, 0.6, 0.3)]):
            th = np.linspace(0, TAU, 60)
            pts = np.stack([cx + ex + rx * np.cos(th) * (1 + 0.08 * np.sin(3 * th + k)),
                            cy + ey - 0.3 + ry * np.sin(th) * (1 + 0.1 * np.cos(2 * th)), np.zeros(60)], 1)
            iso.add(VMobject().set_points_smoothly(pts).set_stroke(AXIS, 2, 0.7))
        self.win(iso, f_in, None, fade=0.6)
        gx = np.linspace(cx - W / 2 + 0.8, cx + W / 2 - 0.8, 12)
        gy = np.linspace(cy + H / 2 - 0.55, cy - H / 2 + 1.25, 4)
        sel = np.arange(48) * 20 + 7
        piv = np.array([[x, y, 0] for y in gy for x in gx])
        l = 0.27

        def air():
            t = self.t()
            g = VGroup()
            a = ease((t - f_in + 0.4) / 0.6)
            if a <= 0 or not (self.visible(t, "E") or t >= self.PULL - 0.2):
                return g
            st = sim.sample(CR, max(0.0, t - self.crowd_rel), sim.CHZ)
            a1, a2 = st[0][sel], st[1][sel]
            p1 = piv + np.stack([l * np.sin(a1), -l * np.cos(a1), np.zeros(48)], 1)
            p2 = p1 + np.stack([l * np.sin(a2), -l * np.cos(a2), np.zeros(48)], 1)
            for k, ii in enumerate(np.array_split(np.arange(48), 3)):
                c = [CY, IC, RO][k]
                g.add(segments(np.concatenate([piv[ii], p1[ii]]), np.concatenate([p1[ii], p2[ii]]), stroke_color=c,
                               stroke_width=3.2, stroke_opacity=0.85 * a))
                g.add(segments(p2[ii] - np.array([0.03, 0, 0]), p2[ii] + np.array([0.03, 0, 0]), stroke_color=c,
                               stroke_width=11, stroke_opacity=a))
            return g

        self.add(redraw(air))
        # the forecast: 16 day tiles; the error doubles and eats them from the far end
        icons = ["sun", "cloud", "sun", "rain", "cloud", "sun", "sun", "rain", "cloud", "sun", "rain", "sun", "cloud",
                 "sun", "rain", "cloud"]
        tx = np.linspace(cx - W / 2 + 0.35, cx + W / 2 - 0.35, 16)
        ty = -1.58

        def icon(kind, p, s=0.17):
            g = VGroup()
            if kind == "sun":
                g.add(Circle(radius=s * 0.55, fill_color=CY, fill_opacity=1, stroke_width=0).move_to(p))
                ang = np.linspace(0, TAU, 8, endpoint=False)
                d = np.stack([np.cos(ang), np.sin(ang), np.zeros(8)], 1)
                g.add(segments(p + d * s * 0.8, p + d * s * 1.1, stroke_color=CY, stroke_width=2))
            else:
                for dx, dy, r in ((-0.35, -0.1, 0.42), (0.1, 0.12, 0.55), (0.45, -0.1, 0.38)):
                    g.add(Circle(radius=r * s, fill_color=IC, fill_opacity=1, stroke_width=0).move_to(p + np.array([dx * s, dy * s, 0])))
                if kind == "rain":
                    xs = np.array([-0.3, 0.1, 0.5]) * s
                    a = np.stack([p[0] + xs, np.full(3, p[1] - 0.45 * s), np.zeros(3)], 1)
                    g.add(segments(a, a + np.array([-0.08, -0.25, 0]) * s * 2, stroke_color=RO, stroke_width=2))
            return g

        def tiles():
            t = self.t()
            g = VGroup()
            a = gate(t, e_in, e_in + 0.5, self.CUT2 - 0.2, self.CUT2 + 0.2) if t < self.PULL - 0.2 else 0.6
            if a <= 0:
                return g
            for k in range(16):
                tk = e_in + 0.07 * k
                o = a * ease((t - tk) / 0.3)
                if o <= 0:
                    continue
                # error after day k+1 doubles every ~2 days; fog = how much of the tile it has eaten
                err = 2 ** ((k + 1 - 14.5) / 1.9)
                grow = ease((t - dbl) / max(0.1, two - dbl))
                fog = min(1.0, err * grow * 1.4) if t >= dbl else 0.0
                p = np.array([tx[k], ty, 0])
                g.add(RoundedRectangle(corner_radius=0.08, width=0.6, height=0.6, fill_color=GLASS, fill_opacity=0.9 * o,
                                       stroke_color=AXIS, stroke_width=1.5, stroke_opacity=o).move_to(p))
                if fog < 0.98:
                    g.add(icon(icons[k], p + np.array([0, 0.03, 0])).set_opacity(o * (1 - fog)))
                if fog > 0.6:
                    g.add(gl("?", 0.26, DIM).move_to(p).set_opacity(o * (fog - 0.6) / 0.4))
                g.add(gl(str(k + 1), 0.09, DIM).move_to(p + np.array([-0.2, 0.21, 0])).set_opacity(o))
            ba = gate(t, two - 0.3, two + 0.1, self.CUT2 - 0.3, self.CUT2) if t < self.PULL - 0.2 else 0
            if ba > 0:
                xl, xr, yb = tx[0] - 0.3, tx[13] + 0.3, ty - 0.42
                g.add(segments(np.array([[xl, yb, 0], [xl, yb, 0], [xr, yb, 0]]),
                               np.array([[xr, yb, 0], [xl, yb + 0.1, 0], [xr, yb + 0.1, 0]]),
                               stroke_color=CY, stroke_width=3, stroke_opacity=ba))
                g.add(gl("about 2 weeks", 0.17, CY).move_to([(xl + xr) / 2, yb - 0.17, 0]).set_opacity(ba))
            return g

        self.add(redraw(tiles))
        self.chaos_t = chaos

    # ================= words on the bench =================
    def build_words(self):
        for sec, t_out in (("hook", w("problem", "For") - 0.4), ("finale", w("finale", "Fifteen") - 0.2)):
            for k, word in enumerate(["arms", "weights", "drop"]):
                tw = w(sec, word) - 0.15
                lab = txt(f"same {word}", 0.3, INK if k < 2 else CY).move_to([-3.6, 1.6 - 0.5 * k, 0], aligned_edge=RIGHT)
                self.win(lab, tw, t_out)
        for k, (word, s) in enumerate([("wind", "no wind"), ("friction", "no friction"), ("Nobody", "nobody touched them")]):
            tw = w("problem", word) - 0.1
            lab = txt(s, 0.24, DIM).move_to([3.75, 1.6 - 0.5 * k, 0], aligned_edge=LEFT)
            self.win(lab, tw, w("problem", "So") - 0.3)
        q = txt("?", 0.9, CY).move_to([4.6, 0.9, 0])
        self.win(lit(q, CY, 0.3, 0.35), w("problem", "difference"), w("clue1", "Clue") - 0.2)
        # rule card, after the action
        rule = mt('the gap <span foreground="%s">multiplies</span>, it doesn\'t add' % CY, 38).move_to([0, 3.15, 0])
        self.hud(rule, w("rule", "multiplies") + 0.25, w("closer", "trillionth") - 0.2)
        last = txt("the gap multiplies.", 0.7, CY).move_to([0, 2.6, 0])
        self.win(self.pin(lit(last, CY, 0.3, 0.4)), w("finale", "Because") - 0.1, None, fade=0.6)
        name = txt("chaos", 0.6, INK).move_to([0, -1.2, 0])
        self.win(self.pin(lit(name, IC, 0.25, 0.3)), w("finale", "chaos") - 0.05, w("finale", "Not") - 0.3, fade=0.4)

    # ================= camera =================
    def camera_plan(self):
        S = self.shot
        S(0.0, (0.0, 1.2), 1.9, dur=0.01)
        S(0.3, (0.0, 0.25), 1.15, dur=1.6, rate=rate_functions.ease_in_out_sine)
        S(w("problem", "Then") - 0.3, (0.0, 0.6), 1.0, dur=1.4)
        S(w("clue1", "Clue") - 0.6, (-4.1, 0.5), 0.85, dur=2.2, rate=rate_functions.ease_in_out_sine)
        S(w("clue1", "coins") - 0.4, (-7.4, -1.0), 1.5, dur=1.2)
        S(w("clue1", "Still") - 0.4, (-4.1, 0.5), 0.85, dur=1.2)
        S(w("clue2", "Clue") - 0.5, (0.0, 0.2), 1.2, dur=1.8, rate=rate_functions.ease_in_out_sine)
        S(w("clue3", "ruler") - 0.6, (2.6, 0.6), 1.0, dur=1.4)
        S(w("rule", "Thirty") - 0.3, (5.0, 0.7), 1.25, dur=1.2)
        S(w("rule", "fifteen") - 0.8, (2.6, 0.6), 1.0, dur=1.2)
        S(w("closer", "thousand") - 0.4, (2.9, 0.5), 0.95, dur=1.4)
        S(w("closer", "thousand", 2) - 0.3, (5.8, 0.0), 1.3, dur=1.0)
        S(w("closer", "fast") + 0.2, (XD, 0.6), 1.0, dur=1.9, rate=rate_functions.ease_in_out_sine)
        S(w("thousand", "drop") - 0.2, (XD, -0.1), 1.3, dur=2.4)
        S(w("thousand", "Then") - 0.2, (XD, 0.7), 1.05, dur=2.2)
        S(self.CUT1, (XE, 0.7), 1.0, dur=0.01)
        S(w("lorenz", "point", 1) - 0.4, (XE - 1.0, -0.9), 1.6, dur=1.0)
        S(w("lorenz", "coffee") - 0.5, (XE, 0.7), 1.0, dur=1.1)
        S(w("forecast", "Every") - 0.3, (XE, 0.2), 1.05, dur=1.0)
        S(self.CUT2, (0.0, 0.25), 1.15, dur=0.01)
        S(self.PULL, (15.0, 0.6), 0.26, dur=5.0, rate=rate_functions.ease_in_out_sine)

    # ================= hits, transitions, sound =================
    def moments(self):
        H = self.hit
        H(w("problem", "this"), (XA, -0.6), CY, 1.0, sparks=False, ring=False, sfx="impact")
        H(w("rule", "multiplies"), (XR, RY1 - 0.2), CY, 0.9, sparks=False, ring=False, sfx="chime", note="D6")
        H(w("closer", "four"), self.plus, CY, 0.8, sparks=False, ring=False, sfx="chime", note="A5")
        H(w("thousand", "everything"), (XD, 0.3), RO, 1.3, sparks=False, ring=False, sfx="impact", big=True)
        self.transition(self.TR1, "wipe", dur=0.9, sfx="whoosh")
        self.transition(self.TR2, "wipe", dur=0.9, sfx="whoosh")
        for r in self.runs[1:4]:
            self.sfx("click", at=r["rel"])
        self.sfx("riser", at=w("rule", "Thirty"), dur=1.4)
