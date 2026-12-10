"""Spinning circles can draw anything (Fourier series).

One drawing board. A chain of spinning circles, tip to tip, traces each challenge (oval, square, cat), and the
pen-lift spike. New central device: the spin-art turntable (paper turning under the pen at one circle's speed:
the ink swirl's balance point is that circle's arm). Camera: a scale journey into the tiny fast circles and back.
Everything is a pure function of the clock (redraw + cue), so it is chunk-safe. Strokes are divided by the camera
zoom where the camera dives, so lines keep their on-screen weight.
"""
from __future__ import annotations

import sys

from pathlib import Path
sys.path.insert(0, str(Path.cwd()))  # cat.py lives next to this scene

from base import *
from cat import cat_path, cat_with_eyes, coeffs, dino_path, map_path, name_path, square

TAU = 2 * np.pi
FW = config.frame_width
w = cue
KAPPA = 0.5523
_UNIT = np.array([1, 1 + KAPPA * 1j, KAPPA + 1j, 1j,
                  1j, -KAPPA + 1j, -1 + KAPPA * 1j, -1,
                  -1, -1 - KAPPA * 1j, -KAPPA - 1j, -1j,
                  -1j, KAPPA - 1j, 1 - KAPPA * 1j, 1])


def V(z) -> np.ndarray:
    z = np.atleast_1d(np.asarray(z, complex))
    return np.stack([z.real, z.imag, np.zeros(len(z))], 1)


def v1(z) -> np.ndarray:
    return np.array([z.real, z.imag, 0.0])


def herm(t: float, keys) -> float:
    """Smooth curve through (time, value) keys: a cubic Hermite with averaged tangents; a repeated value holds."""
    ts, ps = zip(*keys)
    if t <= ts[0]:
        m = (ps[1] - ps[0]) / (ts[1] - ts[0]) if ps[1] != ps[0] else 0.0
        return ps[0] + m * (t - ts[0])
    if t >= ts[-1]:
        m = (ps[-1] - ps[-2]) / (ts[-1] - ts[-2]) if ps[-1] != ps[-2] else 0.0
        return ps[-1] + m * (t - ts[-1])
    i = int(np.searchsorted(ts, t)) - 1
    t0, t1, p0, p1 = ts[i], ts[i + 1], ps[i], ps[i + 1]

    def tan(j):
        if j <= 0 or j >= len(ts) - 1:
            return (ps[min(j + 1, len(ts) - 1)] - ps[max(j - 1, 0)]) / (ts[min(j + 1, len(ts) - 1)] - ts[max(j - 1, 0)])
        if ps[j] == ps[j - 1] or ps[j] == ps[j + 1]:
            return 0.0
        return (ps[j + 1] - ps[j - 1]) / (ts[j + 1] - ts[j - 1])

    h = t1 - t0
    s = (t - t0) / h
    m0, m1 = tan(i) * h, tan(i + 1) * h
    return (2 * s**3 - 3 * s**2 + 1) * p0 + (s**3 - 2 * s**2 + s) * m0 + (-2 * s**3 + 3 * s**2) * p1 + (s**3 - s**2) * m1


def nkeys(t: float, keys, dur: float = 1.1) -> float:
    """A circle count stepping between keys (morphing in log space over dur from each key's time)."""
    v = keys[0][1]
    for tk, vk in keys[1:]:
        a = ease((t - tk) / dur)
        if a > 0:
            v = math.exp(math.log(v) + (math.log(vk) - math.log(v)) * a)
    return v


class Chain:
    """Circles of a closed path z(s), biggest first, drawn at origin O with scale S."""

    def __init__(self, z, nmax, O=0j, S=1.0, M=2048):
        k, c = coeffs(z)
        dc = c[k == 0][0]
        keep = k != 0
        self.k, self.c = k[keep][:nmax], c[keep][:nmax] * S
        self.O = O + dc * S
        s = np.arange(M) / M
        self.s = s
        self.terms = self.c[:, None] * np.exp(1j * TAU * self.k[:, None] * s[None, :])
        self.cum = np.vstack([np.zeros(M, complex), np.cumsum(self.terms, 0)]) + self.O

    def curve(self, n: float) -> np.ndarray:
        i = min(int(n), len(self.k))
        f = n - i
        out = self.cum[i]
        return out + f * self.terms[i] if f > 1e-4 and i < len(self.k) else out

    def weights(self, n):
        return np.clip(n - np.arange(len(self.k)), 0, 1)

    def joints(self, n: float, s: float) -> np.ndarray:
        m = min(len(self.k), int(math.ceil(n)))
        v = self.c[:m] * self.weights(n)[:m] * np.exp(1j * TAU * self.k[:m] * s)
        return self.O + np.concatenate([[0], np.cumsum(v)])

    def pen(self, n, s) -> complex:
        return self.joints(n, s)[-1]


def circles_vm(centers, radii, color, width, opacity) -> VMobject:
    m = VMobject(stroke_color=color, stroke_width=width, stroke_opacity=opacity, fill_opacity=0)
    if len(centers):
        pts = (centers[:, None] + radii[:, None] * _UNIT[None, :]).reshape(-1)
        m.set_points(V(pts))
    return m


def trail_vm(z, color, width, opacity, glow_=True, fill=0.0) -> VGroup:
    g = VGroup()
    if fill > 0 and len(z) > 2:  # a soft colour-in: mass for the drawing (closed paths only)
        f = VMobject(stroke_width=0, fill_color=color, fill_opacity=fill * opacity)
        f.set_points_as_corners(np.r_[V(z), V(z[:1])])
        g.add(f)
    if len(z) < 2:
        return g
    pts = V(z)
    layers = ((width * 5, 0.07), (width * 2.4, 0.16), (width, 1.0)) if glow_ else ((width, 1.0),)
    for wd, op in layers:
        m = VMobject(stroke_color=color, stroke_width=wd, stroke_opacity=op * opacity, fill_opacity=0)
        m.set_points_as_corners(pts)
        m.joint_type = LineJointType.ROUND
        g.add(m)
    return g


def pen_dot(z, color, r, a=1.0) -> VGroup:
    p = v1(z)
    g = VGroup(*[Circle(radius=r * q, stroke_width=0, fill_color=color, fill_opacity=a * o).move_to(p)
                 for q, o in ((3.2, 0.06), (2.0, 0.14), (1.0, 1.0))])
    g.add(Circle(radius=r * 0.45, stroke_width=0, fill_color=WHITE, fill_opacity=a).move_to(p))
    return g


def label(s, size=30, color=DIM, font=MATH_FONT, at=ORIGIN, a=1.0):
    g = glyphs(s, size, color, font)
    g.move_to(at)
    g.set_fill(opacity=a)
    return g


def dashed(z, on=0.09, off=0.07, **style) -> VMobject:
    """A dashed closed polyline as one segments() mobject (DashedLine is too slow in redraws)."""
    d = np.r_[0, np.cumsum(np.abs(np.diff(np.r_[z, z[:1]])))]
    L = d[-1]
    starts = np.arange(0, L, on + off)
    zz = np.r_[z, z[:1]]
    xa = np.interp(starts, d, zz.real) + 1j * np.interp(starts, d, zz.imag)
    e = np.minimum(starts + on, L)
    xb = np.interp(e, d, zz.real) + 1j * np.interp(e, d, zz.imag)
    return segments(V(xa), V(xb), **style)


# ---------------- layout ----------------
O_MAIN = -1.35 + 0.28j     # the drawing board's centre
S_CAT = 0.78
O_INSET = 3.95 + 0.45j     # right column
O_TEA = -1.6 + 0.25j
O_SQ = -1.35 + 0.25j
S_SQ = 1.75
O_P = -1.7 + 0.15j          # spin-art paper
R_P = R_PAPER = 2.55
S_SP = 1.25


class FourierDraw(BaseScene):
    def construct(self):
        self.init_stage()
        self.times()
        self.build()
        self.camera_plan()
        self.add(redraw(self.stage))
        self.add(redraw(self.overlay).set_z_index(30))
        self.effects()
        self.run_to(END)
        self.finish_stage()

    def hit(self, *a, **k):
        super().hit(*a, **k)
        self.mobjects[-1].add_updater(lambda m: m.set_z_index(50))

    # ================= times =================
    def times(self):
        T = {}
        T["three"] = w("hook", "three")
        T["tr1"], T["tr2"], T["tr4"] = (PH[x] - 0.95 for x in ("teacup", "square", "cat"))
        T["tr3"] = w("recipe", "trick") - 1.3
        T["sw1"], T["sw2"], T["sw3"], T["sw4"] = (T[f"tr{i}"] + 0.4 for i in (1, 2, 3, 4))
        self.T = T
        self.zf = lambda: self.frame_cam.width / FW  # stroke scale under the camera zoom

    def build(self):
        self.cat = Chain(cat_path(), 300, O_MAIN, S_CAT)
        self.cat2 = Chain(cat_with_eyes(), 300, O_MAIN, S_CAT)
        self.sq = Chain(square(), 60, O_SQ, S_SQ)
        self.sqp = Chain(square(), 9, 0j, S_SP)            # the square on the spin-art paper (centred on it)
        self.minis = [Chain(f(), 90, o, 1.0) for f, o in ((name_path, -4.6 + 0.55j), (map_path, -0.1 + 0.55j),
                                                            (dino_path, 4.4 + 0.35j))]
        # the pen-lift leaps (sample ranges where the path jumps) and the first landing, for the spike close-up
        z = cat_with_eyes() * S_CAT + O_MAIN
        n = len(z)
        dz = np.abs(np.diff(np.r_[z, z[:1]]))
        self.jumps = [i for i in range(n) if dz[i] > 0.05]           # leap i -> i+1
        # the close-up uses a high-resolution copy and standard partial sums (speeds -m..m), where the
        # overshoot settles at ~9% (verify.py: 8.2%, 8.8%, 9.0% for 1000, 3000, 8000 circles)
        hi = cat_with_eyes(65536) * S_CAT + O_MAIN
        dh = np.abs(np.diff(np.r_[hi, hi[:1]]))
        j = int(np.argmax(dh > 0.05))
        self.A, self.B = hi[j], hi[j + 1]
        self.sB = (j + 1) / len(hi)
        self.hf = np.fft.fft(hi) / len(hi)
        self.hk = np.fft.fftfreq(len(hi), 1 / len(hi))
        self.spike_dir = 0.06 * (self.B - self.A) / abs(self.B - self.A)
        self.zfull = z
        self.spike_cache = {}
        self.ttarget = z  # ghost target with eyes
        # tau (drawing turns) for each act
        T = self.T
        self.tau_hook = lambda t: herm(t, [(0, 0.0), (T["three"], 0.42 * T["three"]), (T["three"] + 2.5, 0.42 * T["three"] + 0.6),
                                            (PH["claim"], 0.42 * T["three"] + 0.6 + 0.11 * (PH["claim"] - T["three"] - 2.5))])
        self.n_hook = lambda t: 300 ** (min(1.0, max(0.0, t / T["three"])) ** 1.6)

    def spike_curve(self, n):
        """The path near the first landing, densely sampled, with the n biggest circles."""
        if n not in self.spike_cache:
            m = np.abs(self.hk) <= n // 2
            s = self.sB + np.linspace(-0.0025, 0.004, 2600)
            z = (self.hf[m, None] * np.exp(1j * TAU * self.hk[m, None] * s[None, :])).sum(0)
            self.spike_cache[n] = z
        return self.spike_cache[n]

    # ================= camera =================
    def camera_plan(self):
        T = self.T
        p0 = self.cat.pen(1, 0.0)
        self.p0 = p0
        self.home0 = v1(O_MAIN + 1.75 + 0.3j)
        self.shot(-1.0, self.home0, 1.9, dur=0.01)
        self.shot(0.25, v1(O_MAIN + 0.9 + 0.05j), 1.0, dur=T["three"], rate=rate_functions.ease_in_out_sine)
        self.shot(w("hook", "spins") - 0.2, v1(O_MAIN + 0.35j), 1.55, dur=1.6)
        self.wide(w("hook", "together") - 0.2, dur=1.4)
        self.shot(w("wonder", "think") - 0.1, v1(O_INSET), 1.7, dur=2.2, rate=rate_functions.ease_in_out_sine)
        self.wide(w("wonder", "stack") - 0.4, dur=1.2)
        # challenge 1: push in on the teacups while the oval forms
        self.shot(w("oval", "backwards") - 0.3, v1(O_TEA + 0.5), 1.25, dur=1.6)
        self.wide(PH["square"] - 1.5, dur=0.9)
        # challenge 2: the dive to the pen tip, among the tiny circles
        self.pen_marker = Dot(radius=0.001, fill_opacity=0).add_updater(lambda m: m.move_to(v1(self.sq_pen(self.t()))))
        self.add(self.pen_marker)
        self.shot(w("sketch", "tiny") - 0.2, self.pen_marker, 4.2, dur=1.8, track=True)
        self.shot(w("sketch", "hard") + 0.3, v1(O_SQ), 1.0, dur=1.6)
        self.wide(w("sketch", "hard") + 1.95, dur=0.01)
        # the spin-art station
        self.shot(w("recipe", "balance") - 0.3, v1(O_P + 0.4 + 0.15j), 1.2, dur=1.4)
        self.wide(w("freeze", "every", 2) - 0.3, dur=1.2)
        # challenge 3 and the spike close-up
        self.shot(w("victory", "anything") - 0.6, v1(O_MAIN + 0.3j), 1.18, dur=2.4, rate=rate_functions.ease_in_out_sine)
        self.wide(w("lift", "eye") - 0.4, dur=1.0)
        mid = (self.A + self.B) / 2
        self.shot(w("spike", "lands") - 0.4, v1(mid), 2.2, dur=1.2)
        self.shot(w("spike", "overshoots") - 0.4, v1(self.B + 0.6 * self.spike_dir), 15.0, dur=1.6)
        self.shot(w("answer", "honest") - 0.6, v1(O_MAIN + 0.15j), 1.0, dur=2.2, rate=rate_functions.ease_in_out_sine)
        self.wide(w("answer", "circles") + 1.5, dur=1.0)
        # the loop back to frame 0: dive into the pen at n = 1
        te = END - 3.2
        self.shot(te, self.home0, 1.9, dur=3.1, rate=rate_functions.ease_in_out_sine)

    # ================= helpers per act =================
    def sq_n(self, t):
        return nkeys(t, [(0, 1), (w("build", "add") + 0.2, 2), (w("build", "five"), 5), (w("build", "fifty"), 50)])

    def sq_tau(self, t):
        T0 = w("build", "one") - 1.0
        corner = w("sketch", "same")
        base = 0.17 * (t - T0)
        k0 = round(0.17 * (corner - T0)) + 0.0
        # slow down into the corner (s = integer: the square's corner) and swing round it
        return herm(t, [(T0, 0.0), (corner - 6.0, 0.17 * (corner - 6.0 - T0)), (corner - 0.9, k0 - 0.035),
                        (corner + 0.9, k0 + 0.035), (corner + 5.0, k0 + 0.035 + 0.17 * 4.1), (corner + 20, k0 + 0.035 + 0.17 * 19.1)]) \
            if t > corner - 6.0 else base

    def sq_pen(self, t):
        return self.sq.pen(self.sq_n(t), self.sq_tau(t))

    def cat_n(self, t):
        return nkeys(t, [(0, 10), (w("cat", "fifty"), 50), (w("cat", "hundred") - 0.3, 300)], dur=1.3)

    # ================= the world =================
    def stage(self):
        t = self.t()
        T = self.T
        zf = self.zf()
        g = VGroup()
        # ---- hook: the cat, sharpening as the circle count races up; then a ghost to point at ----
        if t < w("claim", "name") + 0.2 or t > END - 9.0:
            g.add(self.hook_cat(t, zf))
        if PH["alone"] - 0.3 < t < PH["claim"] + 0.8:
            g.add(self.inset(t, zf))
        if PH["question"] < t < PH["claim"] + 0.6:
            g.add(self.features(t))
        if w("claim", "name") - 0.6 < t < T["sw1"]:
            g.add(self.montage(t, zf))
        if T["sw1"] < t < T["sw2"]:
            g.add(self.teacups(t, zf))
        if T["sw2"] < t < T["sw3"]:
            g.add(self.square_act(t, zf))
        if T["sw3"] < t < T["sw4"]:
            g.add(self.spinart(t, zf))
        if T["sw4"] < t < END - 8.0:
            g.add(self.cat_act(t, zf))
        return g

    def hook_cat(self, t, zf):
        g = VGroup()
        T = self.T
        end_t0 = END - 9.0
        if t > end_t0:  # finale: the cat again, its count racing back down to one circle as the camera dives in
            x = max(0.0, (END - t) / 3.0)
            n = 300 ** (min(1.0, x) ** 1.6)
            tau = herm(t, [(end_t0, 0.0), (END - 3.2, 0.11 * (5.8)), (END, round(0.11 * 5.8 + 0.6) * 1.0)])
            a = ease((t - end_t0) / 1.2)
            ghost = 0.0
        else:
            n, tau = self.n_hook(t), self.tau_hook(t)
            a = 1.0
            ghost = ease((t - w("alone", "circle", 2) + 0.3) / 1.0) * (1 - ease((t - PH["claim"] - 0.3) / 1.0))  # a ghost while pointed at
            if t > w("claim", "name") - 0.6:
                a = 1 - ease((t - w("claim", "name") + 0.6) / 0.6)
        ch = self.cat
        curve = ch.curve(n)
        bright = 1 + 0.6 * bump(t, w("hook", "cat") - 0.1, 1.4)
        ca = a * (1 - 0.72 * ghost)
        g.add(trail_vm(curve, AMBER, 3.2 * zf * min(1.3, bright), ca, fill=0.25))
        ca2 = a * (1 - ghost)
        if ca2 > 0.01:
            g.add(self.chain_mob(ch, n, tau, zf, ca2))
        return g

    def chain_mob(self, ch, n, s, zf, a=1.0, arm_color=INK, tint=None) -> VGroup:
        """Circles (three tiers, fading with size), arms and the pen."""
        j = ch.joints(n, s)
        r = np.abs(np.diff(j))
        keep = r > 0.003 * zf
        cen, rad = j[:-1][keep], r[keep]
        g = VGroup()
        tiers = ((0, 3, 0.55, 2.2), (3, 20, 0.38, 1.6), (20, 10**6, 0.26, 1.1))
        for lo, hi, op, wd in tiers:
            col = ICE if tint is None else tint(lo)
            g.add(circles_vm(cen[lo:hi], rad[lo:hi], col, wd * zf, op * a))
        if len(j) > 1:
            g.add(segments(V(j[:-1]), V(j[1:]), stroke_color=arm_color, stroke_width=1.8 * zf, stroke_opacity=0.85 * a))
        g.add(pen_dot(j[-1], AMBER, 0.055 * zf, a))
        return g

    def inset(self, t, zf):
        """Contrast: one circle alone draws only a circle (then a second, smooth one stacked on it)."""
        a = gate(t, PH["alone"] - 0.3, PH["alone"] + 0.5, PH["claim"] - 0.2, PH["claim"] + 0.6)
        s = 0.3 * (t - PH["alone"])
        r1, r2 = 1.05, 0.26
        b = ease((t - w("wonder", "stack")) / 1.2)
        O = O_INSET
        arm1 = O + r1 * np.exp(1j * TAU * s)
        pen = arm1 + b * r2 * np.exp(1j * TAU * 3 * s)
        ss = np.linspace(0, 1, 400)
        curve = O + r1 * np.exp(1j * TAU * ss) + b * r2 * np.exp(1j * TAU * 3 * ss)
        frac = min(1.0, max(0.0, (t - PH["alone"] - 0.4) * 0.2))
        shown = curve[: max(2, int(400 * frac))] if b < 0.01 else curve
        g = VGroup()
        disc = Circle(radius=r1, stroke_width=0, fill_color=ICE, fill_opacity=0.24 * a).move_to(v1(O))
        g.add(disc, circles_vm(np.array([O]), np.array([r1]), ICE, 2.4, 0.6 * a))
        if b > 0.01:
            g.add(circles_vm(np.array([arm1]), np.array([r2 * b]), ICE, 1.8, 0.5 * a))
        g.add(trail_vm(shown, AMBER, 3.2, a, fill=0.25 if b > 0.01 or frac >= 1 else 0.0))
        g.add(segments(V(np.array([O, arm1])), V(np.array([arm1, pen])), stroke_color=INK, stroke_width=2.2, stroke_opacity=0.9 * a))
        g.add(pen_dot(pen, AMBER, 0.06, a))
        la = a * ease((t - w("alone", "circle", 2) + 0.1) / 0.4) * (1 - b)
        if la > 0.01:
            g.add(label("one circle  →  a circle", 30, INK, at=v1(O - 1.55j), a=la))
        if b > 0.01:
            g.add(label("smooth + smooth = smooth?", 26, INK, at=v1(O - 1.55j), a=a * b))
        return g

    def features(self, t):
        """The cat's hard parts, ringed as they're named: ears, whiskers, the tail's corner."""
        g = VGroup()
        end = PH["claim"] + 0.3
        pts = {"ears": [(1.0, 1.95), (-1.0, 1.95)], "whiskers": [(2.1, 0.5), (-2.1, 0.5)], "corner": [(2.42, -0.8)]}
        for word, ps in pts.items():
            t0 = w("question", word)
            a = gate(t, t0 - 0.1, t0 + 0.25, end - 0.4, end)
            if a <= 0:
                continue
            for x, y in ps:
                p = O_MAIN + complex(x, y) * 1.05 * S_CAT
                r = 0.28 + 0.12 * bump(t, t0 - 0.1, 0.6)
                g.add(Circle(radius=r, stroke_color=ROSE, stroke_width=3.2, stroke_opacity=a, fill_color=ROSE,
                             fill_opacity=0.1 * a).move_to(v1(p)))
        return g

    def montage(self, t, zf):
        g = VGroup()
        names = ("your name", "a map", "a dinosaur")
        for ch, word, nm in zip(self.minis, ("name", "map", "dinosaur"), names):
            t0 = w("claim", word) - 0.5
            a = gate(t, t0, t0 + 0.4, self.T["tr1"] + 0.2, self.T["sw1"])
            if a <= 0:
                continue
            s = 0.3 * (t - t0)
            n = 90
            curve = ch.curve(n)
            frac = min(1.0, s)
            shown = curve[: max(2, int(len(curve) * frac))]
            g.add(trail_vm(shown, AMBER, 3.0, a, fill=0.25 * ease((frac - 0.97) / 0.03)))
            g.add(self.chain_mob(ch, n, s, 1.0, a * 0.9))
            g.add(label(nm, 32, INK, at=np.array([ch.O.real, -1.45, 0]), a=a))
        return g

    def teacups(self, t, zf):
        """Challenge one: a cup on a spinning floor. Fast forward: loops. Backwards at the same speed: an oval."""
        T = self.T
        R1, r2 = 1.55, 0.55
        tb = w("oval", "backwards") + 0.3
        s = self.tea_tau(t)
        b = ease((t - tb) / 0.8)                       # 0: cup spins forward fast (k = 5), 1: backwards (k = -1)
        k2 = 5 if b < 0.5 else -1
        floor = O_TEA + R1 * np.exp(1j * TAU * s)
        pen = floor + r2 * np.exp(1j * TAU * k2 * s)
        g = VGroup()
        g.add(Circle(radius=R1, stroke_width=0, fill_color=ICE, fill_opacity=0.24).move_to(v1(O_TEA)))
        g.add(circles_vm(np.array([O_TEA]), np.array([R1]), ICE, 2.6, 0.6))
        g.add(Circle(radius=r2, stroke_width=0, fill_color=AMBER, fill_opacity=0.22).move_to(v1(floor)))
        g.add(circles_vm(np.array([floor]), np.array([r2]), AMBER, 2.2, 0.7))
        # the trace since "Follow the tip" (loops), then since "backwards" (the oval)
        tf = w("teacup", "follow")
        if t > tf and b < 0.5:
            s0 = self.tea_tau(tf)
            ss = np.linspace(s0, s, max(2, int((s - s0) * 900)))
            z = O_TEA + R1 * np.exp(1j * TAU * ss) + r2 * np.exp(1j * TAU * 5 * ss)
            g.add(trail_vm(z, AMBER, 3.0, 1 - 2 * b))
        if b >= 0.5:
            s0 = self.tea_tau(tb)
            ss = np.linspace(s0, s, max(2, int(min(1.0, s - s0) * 900)))
            if s - s0 > 1:
                ss = np.linspace(0, 1, 900)
            z = O_TEA + R1 * np.exp(1j * TAU * ss) + r2 * np.exp(-1j * TAU * ss)
            g.add(trail_vm(z, AMBER, 3.2 * (1 + 0.5 * bump(t, w("oval", "oval") - 0.1, 1.2)), 1.0, fill=0.25 * ease((s - s0 - 0.9) / 0.2)))
        # arms: coloured by agreement in the arrows section
        ta = PH["arrows"] - 0.2
        if t > ta:
            d1, d2 = floor - O_TEA, pen - floor
            agree = (np.real(d1 * np.conj(d2)) / (abs(d1) * abs(d2)) + 1) / 2
            col = interpolate_color(ManimColor(ROSE), ManimColor(AMBER), agree)
            wd = 2.2 + 3.2 * ease((t - ta) / 0.6)
            g.add(Line(v1(O_TEA), v1(floor), stroke_color=col, stroke_width=wd).add_tip(tip_length=0.18, tip_width=0.16))
            g.add(Line(v1(floor), v1(pen), stroke_color=col, stroke_width=wd).add_tip(tip_length=0.18, tip_width=0.16))
            # the reach: centre to pen, labelled long / short
            for word, txt, t_end in (("long", "long", w("arrows", "top") - 0.75), ("short", "short", PH["square"] - 1.4)):
                t0 = w("arrows", word) - 0.25
                la = gate(t, t0, t0 + 0.3, t_end - 0.3, t_end)
                if la > 0:
                    g.add(DashedLine(v1(O_TEA), v1(pen), dash_length=0.08, stroke_color=INK, stroke_width=2, stroke_opacity=la))
                    mid = (O_TEA + pen) / 2
                    off = 0.78j if txt == "long" else 0.85 + 0.15j
                    g.add(label(txt, 34, INK, at=v1(mid + off), a=la))
        else:
            g.add(segments(V(np.array([O_TEA, floor])), V(np.array([floor, pen])), stroke_color=INK, stroke_width=2.2))
        g.add(pen_dot(pen, AMBER, 0.06))
        return g

    def tea_tau(self, t):
        t0 = self.T["sw1"]
        tb = w("oval", "backwards") + 0.3
        k = [(t0, 0.0), (tb - 0.4, 0.15 * (tb - 0.4 - t0)), (tb + 0.8, 0.15 * (tb - 0.4 - t0) + 0.12)]
        s1 = k[-1][1]
        same, opp, sides, top = (w("arrows", x) for x in ("same", "opposite", "sides", "top"))
        # glide on, then park the arms: together (s = whole), opposed (s + 1/4), side, top
        base = math.ceil(s1 + 0.16 * (same - 1.6 - tb - 0.8) + 0.3)
        k += [(same - 1.6, s1 + 0.16 * (same - 1.6 - tb - 0.8)), (same, base), (same + 0.9, base),
              (opp, base + 0.25), (opp + 0.9, base + 0.25), (sides, base + 1.0), (max(sides + 0.9, top - 0.75), base + 1.0),
              (top, base + 1.25), (top + 1.6, base + 1.25), (top + 6.0, base + 1.25 + 0.6), (top + 30, base + 1.25 + 4.0)]
        return herm(t, k)

    def square_act(self, t, zf):
        """Challenge two: a square. 1 -> 2 -> 5 -> 50 circles; then the dive among the tiny ones at a corner."""
        T = self.T
        g = VGroup()
        tgt = square() * S_SQ + O_SQ
        g.add(dashed(tgt[::8], stroke_color=DIM, stroke_width=2.2 * zf, stroke_opacity=0.75))
        t1 = w("build", "one") - 0.4
        ti = T["sw2"] + 0.2
        if t < t1 + 0.6:  # the challenge, drawn in ink: the outline, its corners, its straight sides
            fo = 1 - ease((t - t1) / 0.6)
            fr = ease((t - ti) / 1.4)
            g.add(trail_vm(tgt[: max(2, int(len(tgt) * fr))], INK, 3.0, fo, glow_=False, fill=0.25 * ease((fr - 0.97) / 0.03)))
            if fr >= 1:
                g.add(pen_dot(tgt[int(((t - ti - 1.4) * 0.3 % 1) * len(tgt))], INK, 0.06, fo))
            tc, tsd = w("square", "corners"), w("square", "sides")
            for q in range(4):
                p = O_SQ + S_SQ * (1 + 1j) * 1j ** q
                ac = gate(t, tc - 0.1 + 0.12 * q, tc + 0.2 + 0.12 * q, t1, t1 + 0.4)
                if ac > 0:
                    g.add(Circle(radius=0.26 + 0.1 * bump(t, tc + 0.12 * q, 0.5), stroke_color=ROSE, stroke_width=3.2, stroke_opacity=ac,
                                 fill_color=ROSE, fill_opacity=0.12 * ac).move_to(v1(p)))
                asd = gate(t, tsd - 0.1 + 0.12 * q, tsd + 0.2 + 0.12 * q, t1, t1 + 0.4)
                if asd > 0:
                    p2 = O_SQ + S_SQ * (1 + 1j) * 1j ** (q + 1)
                    u = (p2 - p) / abs(p2 - p)
                    g.add(Line(v1(p + 0.12 * u), v1(p2 - 0.12 * u), stroke_color=ICE, stroke_width=6, stroke_opacity=asd))
        if t > t1:
            a = ease((t - t1) / 0.5)
            n, s = self.sq_n(t), self.sq_tau(t)
            wob = gate(t, PH["recipe"] - 0.2, PH["recipe"] + 0.6, T["tr3"] + 0.2, T["sw3"]) * 0.35
            if wob > 0:  # "how do the circles know what size to be?": sizes wobble, the square falls apart
                f = 1 + wob * np.sin(2.4 * t + 1.7 * np.arange(len(self.sq.k)))
                wn = self.sq.weights(n) * f
                curve = self.sq.O + (wn[:, None] * self.sq.terms).sum(0)
                g.add(trail_vm(curve, AMBER, 3.2 * zf, a, fill=0.25))
                j = self.sq.O + np.concatenate([[0], np.cumsum(self.sq.c * wn * np.exp(1j * TAU * self.sq.k * s))])
                g.add(circles_vm(j[:-1][:12], np.abs(np.diff(j))[:12], ROSE, 2.2, 0.7 * a))
                g.add(segments(V(j[:-2]), V(j[1:-1]), stroke_color=INK, stroke_width=1.8, stroke_opacity=0.8 * a))
                g.add(pen_dot(j[-1], AMBER, 0.055, a))
                return g
            g.add(trail_vm(self.sq.curve(n), AMBER, 3.2 * zf, a, fill=0.25))
            corner = w("sketch", "same")
            al = gate(t, corner - 1.2, corner - 0.6, corner + 1.0, corner + 1.6)

            def tint(lo):
                return interpolate_color(ManimColor(ICE), ManimColor(AMBER), al) if lo >= 3 else ICE
            g.add(self.chain_mob(self.sq, n, s, zf, a, tint=tint))
            # tier highlight: big, slow circles block out the shape
            tb = w("sketch", "big")
            hb = gate(t, tb - 0.2, tb + 0.3, tb + 2.0, tb + 2.5)
            if hb > 0:
                j = self.sq.joints(n, s)
                g.add(circles_vm(j[:2], np.abs(np.diff(j))[:2], AMBER, 5 * zf, hb))
        return g

    def spinart(self, t, zf):
        """The turntable: the pen traces the square while the paper turns once per drawing underneath.
        The ink lands wound back on the paper (a swirl); its balance point is circle 1's arm."""
        g = VGroup()
        T = self.T
        ttr = w("recipe", "trace") - 0.2
        tr = w("recipe", "trick")
        # the pen traces from "Trace" at one drawing per ~8.7 s; the paper turns with it (idle-turning before)
        sp = herm(t, [(ttr, 0.0), (ttr + 1.5, 0.06), (ttr + 30, 0.06 + 0.115 * 28.5)]) if t > ttr else 0.0
        phT = 0.035 * max(0.0, ttr - tr)
        phi = 0.035 * (min(t, ttr) - tr) * (t > tr) + sp
        rot = np.exp(1j * TAU * (phi - phT))           # the paper's turn since the pen started
        # paper
        pop = 1 - 0.12 * (1 - ease((t - tr + 0.5) / 0.7)) + 0.03 * bump(t, tr, 0.6)
        R_P = R_PAPER * pop
        sh = Circle(radius=R_P, stroke_width=0, fill_color=BLACK, fill_opacity=0.35).move_to(v1(O_P + 0.06 - 0.1j))
        paper = Circle(radius=R_P, stroke_width=0, fill_color=INK, fill_opacity=0.11).move_to(v1(O_P))
        rim = Circle(radius=R_P, stroke_color=INK, stroke_width=3.0, stroke_opacity=0.55 + 0.45 * bump(t, tr - 0.1, 1.0)).move_to(v1(O_P))
        g.add(sh, paper, rim)
        ticks = np.exp(1j * TAU * (np.arange(24) / 24 + phi))
        g.add(segments(V(O_P + ticks * (R_P - 0.16)), V(O_P + ticks * (R_P - 0.04)), stroke_color=DIM, stroke_width=2,
                       stroke_opacity=0.8))
        g.add(Dot(v1(O_P), radius=0.05, color=DIM))
        # the drawing being traced (fixed in the room)
        tgt = square() * S_SP + O_P
        g.add(dashed(tgt[::8], stroke_color=ICE, stroke_width=2.6, stroke_opacity=0.8))
        g.add(Polygon(*V(tgt[::256]), stroke_width=0, fill_color=ICE, fill_opacity=0.2))
        # ink: points traced at times s_ ≤ sp, wound back by the paper's turn since then
        k1 = self.sqp.k
        c1 = self.sqp.c
        if sp > 0.002:
            ss = np.linspace(0, min(sp, 1.0), max(2, int(min(sp, 1.0) * 1600)))
            zpen = np.interp(ss % 1, self.sqp.s, self.sqp.cum[-1].real) + 1j * np.interp(ss % 1, self.sqp.s, self.sqp.cum[-1].imag)
            ink = O_P + zpen * np.exp(-1j * TAU * ss) * rot
            g.add(trail_vm(ink, AMBER, 4.0, 1.0))
            pen = O_P + np.interp(sp % 1, self.sqp.s, self.sqp.cum[-1].real) + 1j * np.interp(sp % 1, self.sqp.s, self.sqp.cum[-1].imag)
            g.add(pen_dot(pen, INK, 0.06))
        # balance point -> the arm of circle 1
        bal = O_P + c1[k1 == 1][0] * rot
        tb = w("recipe", "balance")
        ab = ease((t - tb) / 0.5)
        if ab > 0:
            g.add(pen_dot(bal, AMBER, 0.09 * (1 + 0.5 * bump(t, tb, 0.8)), ab))
            for d in (1, 1j):
                g.add(Line(v1(bal - 0.3 * d), v1(bal + 0.3 * d), stroke_color=AMBER, stroke_width=2, stroke_opacity=0.7 * ab))
        ta = w("recipe", "arm") - 0.1
        aa = ease((t - ta) / 0.5)
        if aa > 0:
            g.add(Line(v1(O_P), v1(bal), stroke_color=AMBER, stroke_width=6, stroke_opacity=aa, buff=0).add_tip(tip_length=0.22, tip_width=0.2))
        tsz = w("recipe", "size", 2)
        az = ease((t - tsz) / 0.6)
        if az > 0:
            g.add(circles_vm(np.array([O_P]), np.array([abs(c1[0])]), AMBER, 2.6, 0.75 * az))
        # freeze: the whole chain on the paper; circle 1 stands still, the others whirl past
        tf = w("freeze", "frozen") - 1.2
        af = gate(t, tf, tf + 0.6, T["tr4"], T["sw4"])
        if af > 0:
            m = len(k1)
            v = c1 * np.exp(1j * TAU * (k1 - 1) * sp) * rot
            j = O_P + np.concatenate([[0], np.cumsum(v)])
            g.add(circles_vm(j[1:-1], np.abs(np.diff(j))[1:], ROSE, 2.0, 0.75 * af))
            g.add(segments(V(j[1:-1]), V(j[2:]), stroke_color=ROSE, stroke_width=2.4, stroke_opacity=af))
        # every speed gets its own circle: the first five, found one by one, in a column
        te = w("freeze", "every", 2) + 0.9
        for i in range(5):
            ai = gate(t, te + 0.32 * i, te + 0.32 * i + 0.4, T["tr4"], T["sw4"])
            if ai <= 0:
                continue
            y = 2.1 - 1.0 * i
            ctr = 3.45 + 1j * y
            rr = 0.62 * (abs(c1[i]) / abs(c1[0])) ** 0.5
            ang = np.exp(1j * TAU * k1[i] * (t - te) * 0.25) * c1[i] / abs(c1[i])
            g.add(circles_vm(np.array([ctr]), np.array([rr]), ICE, 2.2, 0.8 * ai))
            g.add(Line(v1(ctr), v1(ctr + rr * ang), stroke_color=AMBER, stroke_width=3.2, stroke_opacity=ai))
            g.add(label(f"speed {k1[i]:+d}".replace("+", "+ ").replace("-", "– "), 28, INK, MONO, at=np.array([5.3, y, 0]), a=ai))
        return g

    def cat_act(self, t, zf):
        """Challenge three (the cat), the pen lift, the spike close-up, the answer, the finale."""
        g = VGroup()
        T = self.T
        tl = w("lift", "leap") - 0.3                 # switch to the chain that also draws the eyes
        lift = ease((t - tl) / 0.8)
        tgt = (self.zfull if lift > 0.5 else (cat_path() * S_CAT + O_MAIN))
        tten = w("cat", "ten") - 0.4
        g.add(dashed(tgt[::6] if lift <= 0.5 else tgt[::6], stroke_color=DIM, stroke_width=2.0 * zf, stroke_opacity=0.6 * (1 - ease((t - w("cat", "hundred")) / 1.5)) + 0.0))
        # hand-drawn eyes (the pen lifted) before the circles try
        te = w("lift", "eye") - 0.2
        if te < t < tl + 0.8:
            for e in (self.zfull[self.jumps[0] + 1: self.jumps[1] + 1], self.zfull[self.jumps[1] + 1: self.jumps[2] + 1]):
                frac = min(1.0, (t - te) / 1.0)
                g.add(trail_vm(e[: max(2, int(len(e) * frac))], INK, 3.0, 1 - lift))
        if t > tten:
            a = ease((t - tten) / 0.5) * (1 - ease((t - (END - 9.0)) / 1.0))
            n = self.cat_n(t)
            s = 0.11 * (t - tten)
            ch = self.cat if lift < 0.5 else self.cat2
            al = abs(2 * lift - 1) if 0 < lift < 1 else 1.0
            curve = ch.curve(n)
            glow_ = 1 + 0.6 * bump(t, w("cat", "cat", 2) - 0.1, 1.4) + 0.6 * bump(t, w("answer", "circles") - 0.1, 1.4)
            dim = 1 - 0.7 * gate(t, w('spike', 'overshoots') - 0.4, w('spike', 'overshoots') + 0.6, w('answer', 'honest') - 0.6, w('answer', 'honest'))
            g.add(trail_vm(curve, AMBER, 3.2 * zf * min(1.4, glow_), a * al * dim, fill=0.25 if lift < 0.5 else 0.0))
            if lift >= 0.5:
                g.add(trail_vm(self.cat.curve(min(n, 300)), AMBER, 0.0, a * al * dim ** 4, glow_=False, fill=0.25))
                # the leaps in rose
                sa = gate(t, tl + 0.5, tl + 1.2, END - 9.5, END - 9.0) * (0.55 + 0.45 * bump(t, w("answer", "scar") - 0.2, 1.2))
                for jx in self.jumps:
                    i0 = int((jx / len(self.zfull)) * len(curve))
                    seg = curve[max(0, i0 - 6): i0 + 8]
                    g.add(trail_vm(seg, ROSE, 3.6 * zf, sa * a * dim))
            tsp = w("spike", "lands") - 0.4
            hide = gate(t, tsp + 0.6, tsp + 1.6, w("answer", "honest") - 0.6, w("answer", "honest") + 0.6)
            if hide < 0.99:
                tb = w("answer", "big")
                ts = w("answer", "small")
                hb = gate(t, tb - 0.2, tb + 0.3, tb + 1.8, tb + 2.2)
                hs = gate(t, ts - 0.2, ts + 0.3, ts + 1.8, ts + 2.2)

                def tint(lo):
                    if lo == 0:
                        return interpolate_color(ManimColor(ICE), ManimColor(AMBER), hb)
                    return interpolate_color(ManimColor(ICE), ManimColor(WHITE), hs) if lo >= 20 else ICE
                g.add(self.chain_mob(ch, n, s, zf, a * al * (1 - hide), tint=tint))
            if hide > 0.01:
                g.add(self.spike(t, zf, hide))
        return g

    def spike(self, t, zf, a):
        """Close-up of the first landing: the overshoot spike, thinner with more circles but never shorter."""
        g = VGroup()
        ta, tt = w("spike", "add"), w("spike", "thinner")
        ns = [(1000, -1e9, ta + 0.3), (3000, ta + 0.3, tt), (8000, tt, 1e9)]
        A, B = self.A, self.B
        d = (B - A) / abs(B - A)
        L = abs(B - A)
        for n, t0, t1 in ns:
            b = gate(t, t0, t0 + 0.35, t1, t1 + 0.35) * a
            if b > 0.01:
                zc = self.spike_curve(n)
                g.add(trail_vm(zc, AMBER, 3.4 * zf, b))
                # the pen racing through the leap and its overshoot, again and again
                near = np.nonzero(np.abs(zc - self.B) < 0.1)[0]
                u = ((t - t0) * 0.45) % 1.0
                i = int(near[0] + u * (near[-1] - near[0]))
                g.add(trail_vm(zc[max(0, i - 120): i + 1], WHITE, 3.0 * zf, 0.8 * b, glow_=False))
                g.add(pen_dot(zc[i], AMBER, 0.008, b))
        # the ideal path: the leap arriving at B, then the eye
        g.add(segments(V(np.array([A])), V(np.array([B])), stroke_color=DIM, stroke_width=1.6 * zf, stroke_opacity=0.7 * a))
        # the 9% level: a line across the leap direction at B + 0.09 L
        tn = w("spike", "shorter") - 0.3
        al = ease((t - w("spike", "spike") + 0.2) / 0.5) * a
        if al > 0:
            tip = B + d * 0.0895 * L
            perp = d * 1j
            g.add(segments(V(np.array([tip - perp * 0.09])), V(np.array([tip + perp * 0.09])), stroke_color=ROSE,
                           stroke_width=4.0 * zf, stroke_opacity=al * (0.5 + 0.5 * ease((t - tn) / 0.4))))
            g.add(segments(V(np.array([B - perp * 0.05])), V(np.array([B + perp * 0.05])), stroke_color=DIM,
                           stroke_width=1.6 * zf, stroke_opacity=al))
        return g

    # ================= screen-space overlay: headings, counters, cards =================
    def overlay(self):
        t = self.t()
        T = self.T
        g = VGroup()
        # the circle counter (hook / square / cat / the loop back)
        n, a = None, 0.0
        if t < PH["alone"] + 0.5:
            n, a = self.n_hook(t), 1 - ease((t - w("hook", "spins") + 0.4) / 0.5)
        elif w("build", "one") - 0.5 < t < T["tr3"] + 0.4:
            n, a = self.sq_n(t), gate(t, w("build", "one") - 0.5, w("build", "one"), w("sketch", "tiny") - 0.6, w("sketch", "tiny"))
        elif w("cat", "ten") - 0.5 < t < w("victory", "right"):
            n, a = self.cat_n(t), gate(t, w("cat", "ten") - 0.5, w("cat", "ten"), w("victory", "right") - 0.6, w("victory", "right"))
        elif t > END - 3.3:
            n, a = 300 ** (min(1.0, max(0.0, (END - t) / 3.0)) ** 1.6), ease((t - END + 3.3) / 0.3)
        if n is not None and a > 0.01:
            num = glyphs(f"{int(round(n))}", 120, AMBER, MONO).move_to([4.7, 0.95, 0])
            sub = glyphs("circles" if round(n) != 1 else "circle", 40, INK, MATH_FONT).next_to(num, DOWN, buff=0.22)
            grp = VGroup(glow(num, AMBER, 0.18, 0.3), num, sub)
            for m in grp.get_family():
                if isinstance(m, VMobject):
                    m.set_fill(opacity=m.get_fill_opacity() * a, family=False)
                    m.set_stroke(opacity=m.get_stroke_opacity() * a, family=False)
            g.add(grp)
        if not len(g):
            g.add(VMobject())
        return self.screen(g)

    def effects(self):
        T = self.T
        # challenge headings, pinned
        for i, (title, sub, t0, t1) in enumerate((
                ("Challenge 1", "anything that isn't a circle", T["sw1"], PH["arrows"] - 0.3),
                ("Challenge 2", "a square", T["sw2"], PH["sketch"] - 0.2),
                ("Challenge 3", "the cat", T["sw4"], PH["victory"]))):
            hd = VGroup(glyphs(title.upper(), 30, AMBER, MONO), glyphs(sub, 38, INK, MATH_FONT)).arrange(RIGHT, buff=0.4)
            hd.move_to([0, 3.35, 0])
            self.hud(hd, t0 + 0.3, t1)
        hd = VGroup(glyphs("SPIN ART", 30, AMBER, MONO), glyphs("the paper turns once per drawing", 38, INK, MATH_FONT)).arrange(RIGHT, buff=0.4)
        self.hud(hd.move_to([0, 3.35, 0]), w("recipe", "trace") - 0.2, w("freeze", "every", 2) - 0.4)
        # the rule card, after the square is built
        rule = VGroup(glyphs("shape", 46, INK, MATH_FONT), glyphs("=", 46, DIM, MATH_FONT),
                      *[m for _ in range(3) for m in (glyphs("◯", 40, ICE, "Segoe UI Symbol"), glyphs("+", 46, DIM, MATH_FONT))],
                      glyphs("…", 46, DIM, MATH_FONT)).arrange(RIGHT, buff=0.22).move_to([0, 3.3, 0])
        self.hud(rule, PH["sketch"] + 0.2, w("sketch", "tiny") - 0.4)
        # the spike readout, pinned while the camera is close
        sp = VGroup(glyphs("≈ 9%", 64, ROSE, MONO), glyphs("of the leap, every time", 32, INK, MATH_FONT)).arrange(DOWN, buff=0.18)
        sp.move_to([4.2, 2.3, 0])
        self.hud(sp, w("spike", "nine") - 0.2, w("answer", "honest") - 0.6)
        nsp = lambda: None
        # the name, only once it's understood
        nm = VGroup(glyphs("Fourier series", 64, AMBER, MATH_FONT), glyphs("Joseph Fourier · 1807 · heat", 30, DIM, MATH_FONT)).arrange(DOWN, buff=0.2)
        nm.move_to([3.85, 2.55, 0])
        self.hud(nm, w("finale", "fourier") - 0.2, w("finale", "doodle") - 0.4)
        # waves: a photo row or a sound, kept as a list of waves
        self.add(redraw(self.waves).set_z_index(25))
        # transitions between the stations
        for i in (1, 2, 3, 4):
            self.transition(T[f"tr{i}"], dur=0.8, sfx="whoosh")
        # hits (light: soft flash and ring)
        self.hit(w("wonder", "think"), v1(O_INSET), ICE, 0.6, sparks=False, punch=False, sfx="chime", note="G5")
        self.hit(w("oval", "oval"), v1(O_TEA), AMBER, 0.8, sparks=False, sfx="chime", note="D6")
        self.hit(w("build", "fifty") + 0.6, v1(O_SQ), AMBER, 0.8, sparks=False, sfx="chime", note="A5")
        self.hit(w("recipe", "trick"), v1(O_P), ICE, 0.9, sparks=False, sfx="chime", note="B5")
        self.hit(w("lift", "not"), v1(O_MAIN + 0.9j), ROSE, 0.7, sparks=False, sfx="chime", note="D5")
        self.hit(w("answer", "circles"), v1(O_MAIN), AMBER, 1.0, sparks=False, sfx="chime", note="D6")
        self.hit(w("finale", "fourier"), np.array([3.85, 2.55, 0]), AMBER, 0.7, sparks=False, punch=False, sfx="chime", note="G6")

    def waves(self):
        t = self.t()
        t0, t1 = w("finale", "phone") - 0.3, w("finale", "doodle") - 0.4
        a = gate(t, t0, t0 + 0.5, t1 - 0.4, t1)
        g = VGroup()
        if a > 0:
            x = np.linspace(2.0, 6.0, 260)
            comps = [(0.32, 1.0, 0.0), (0.16, 3.0, 1.1), (0.09, 7.0, 2.0)]
            for i, (am, f, ph) in enumerate(comps):
                bi = ease((t - t0 - 0.25 * i) / 0.4)
                y = 0.55 - 0.42 * i + am * np.sin(f * 2.2 * (x - 2) + ph - 2.5 * t)
                g.add(trail_vm(x + 1j * y, ICE, 2.0, a * bi * 0.8, glow_=False))
            ys = -0.95 + sum(am * np.sin(f * 2.2 * (x - 2) + ph - 2.5 * t) for am, f, ph in comps)
            g.add(trail_vm(x + 1j * ys, AMBER, 3.0, a * ease((t - t0 - 0.9) / 0.5)))
        if not len(g):
            g.add(VMobject())
        return self.screen(g)
