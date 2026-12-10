"""Why car wheels spin backwards on camera (the wagon-wheel effect -> strobes -> aliasing).

Central device: the blink. The camera only sees photos; between photos it is blind. On the stage wheel, the last
photo's spokes stay as faint lavender ghosts, and a pink thread snaps from each ghost to the NEAREST spoke of the
new photo: the brain's lazy match, drawn. Short thread forward = forwards, short thread back = backwards, no
thread = frozen; at half a gap both threads flicker (the coin toss). Lavender always means what really happened,
pink always means what the camera shows.
World: one night street (a car, lamp posts, a skyline) seen through a camera viewfinder; the stage is that car's
wheel, close up; Act 2 keeps the same viewfinder over a helicopter, a strobe-lit fan, a record player and a lathe.
Everything that moves is a pure function of the clock (chunk-safe).
"""
from __future__ import annotations

import numpy as np

from base import *

FW, FH = config.frame_width, config.frame_height
TYRE, FACE, METAL, ROAD, BODY = "#0D0610", "#2A1736", "#CDBBD8", "#1A0F21", "#3B2249"
GAP = 72.0
CIRC = 1.985                     # a 205/55 R16 tyre, metres (verify.py)
WC, WR = np.array([-3.0, 0.25, 0]), 2.35       # stage wheel
AC = np.array([-2.7, 0.3, 0])                   # act-2 object centre
FRONT, REAR, RW = np.array([1.45, -0.93, 0]), np.array([-2.0, -0.93, 0]), 0.62
ROAD_Y = -1.55


def w(sec: str, word: str, k: int = 1) -> float:
    return cue(sec, word, k)


def seen(step: float, gap: float = GAP) -> float:
    r = step % gap
    return r - gap if r > gap / 2 else r


def tip(c, r, ang):
    """Point on a wheel; ang in degrees, 0 = straight up, positive = clockwise (forward for a car going right)."""
    a = math.radians(90 - ang)
    return np.array([c[0] + r * math.cos(a), c[1] + r * math.sin(a), 0.0])


def arc_pts(c, r, a0, a1, n=28):
    a = np.radians(90 - np.linspace(a0, a1, n))
    return np.stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a), np.zeros(n)], 1)


def polyline(pts, **st) -> VMobject:
    return segments(pts[:-1], pts[1:], **st)


def polys(shapes, **style) -> VMobject:
    pts = []
    for c in shapes:
        c = [np.array([p[0], p[1], 0.0]) for p in c]
        for i in range(len(c)):
            a, b = c[i], c[(i + 1) % len(c)]
            pts += [a, a + (b - a) / 3, a + 2 * (b - a) / 3, b]
    m = VMobject(**style)
    if pts:
        m.set_points(np.array(pts))
    return m


def head(p, d, size, color, op=1.0) -> VMobject:
    d = d / (np.linalg.norm(d) + 1e-9)
    n = np.array([-d[1], d[0], 0])
    return polys([[p + d * size, p - d * size * 0.6 + n * size * 0.7, p - d * size * 0.6 - n * size * 0.7]],
                 fill_color=color, fill_opacity=op, stroke_width=0)


def spokes(c, r, ang, n, color=INK, width=9.0, op=1.0, r0=0.15, r1=0.8, dashed=False) -> VMobject:
    a = np.radians(90 - ang - np.arange(n) * 360 / n)
    d = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
    if dashed:
        ks = np.linspace(r0, r1, 9)
        A = np.concatenate([c + d * r * ks[i] for i in range(0, 8, 2)])
        B = np.concatenate([c + d * r * ks[i + 1] for i in range(0, 8, 2)])
        return segments(A, B, stroke_color=color, stroke_width=width, stroke_opacity=op)
    return segments(c + d * r * r0, c + d * r * r1, stroke_color=color, stroke_width=width, stroke_opacity=op)


def blur(c, r, ang, n, spread, color=INK, width=9.0, op=0.8, k=7) -> VGroup:
    """Motion blur: trailing copies behind the true angle (what continuous eyes see)."""
    g = VGroup()
    for i in range(k):
        g.add(spokes(c, r, ang - spread * i / (k - 1), n, color, width, op * (1 - i / k) ** 1.4 / 2.2))
    return g


def wheel_body(c, r) -> VGroup:
    s = r / WR
    tyre = Annulus(inner_radius=0.8 * r, outer_radius=r, fill_color=TYRE, fill_opacity=1, stroke_width=0).move_to(c)
    edge = Circle(radius=r).move_to(c).set_stroke(AXIS, 2.5 * s + 0.8)
    face = Circle(radius=0.8 * r).move_to(c).set_fill(FACE, 1).set_stroke(METAL, 7 * s + 1.5)
    inner = Circle(radius=0.72 * r).move_to(c).set_stroke(DIM, 1.2, opacity=0.5)
    return VGroup(shadow(VGroup(tyre), (0.06 * s, -0.12 * s), 0.18 * s + 0.03, 0.55), tyre, edge, face, inner)


def hub(c, r) -> VGroup:
    s = r / WR
    return VGroup(Circle(radius=0.15 * r).move_to(c).set_fill(METAL, 1).set_stroke(DIM, 2 * s + 0.5),
                  Dot(c, radius=0.045 * r, color=FACE))


class Reel:
    """True angle as linear keyframes; photo windows show the angle at the last photo."""

    def __init__(self, a0=0.0):
        self.kt, self.ka, self.pt, self.pa, self.win = [-10.0], [a0], [], [], []

    def _key(self, t, a):
        if t <= self.kt[-1]:
            t = self.kt[-1] + 1e-4
        self.kt.append(t)
        self.ka.append(a)

    def spin(self, t0, t1, rate):
        self._key(t0, self.ka[-1])
        self._key(t1, self.ka[-1] + rate * (t1 - t0))

    def snaps(self, times, step, t_end):
        a = self.ka[-1]
        self._key(times[0], a)
        for i, tt in enumerate(times):
            if i:
                a += step
                self._key(tt, a)
            self.pt.append(tt)
            self.pa.append(a)
        per = times[-1] - times[-2] if len(times) > 1 else 1.0
        self._key(t_end, a + step * (t_end - times[-1]) / per)
        self.win.append((times[0], t_end))

    def done(self):
        self.kt, self.ka = np.array(self.kt), np.array(self.ka)
        self.pt, self.pa = np.array(self.pt), np.array(self.pa)

    def true(self, t):
        return float(np.interp(t, self.kt, self.ka))

    def photo(self, t):
        """(in a photo window, shown angle, previous photo angle, time of this photo)."""
        if not any(a <= t < b for a, b in self.win):
            a = self.true(t)
            return False, a, a, -10.0
        i = int(np.searchsorted(self.pt, t, side="right")) - 1
        j = max(i - 1, 0)
        same = any(a <= self.pt[j] < b and a <= self.pt[i] < b for a, b in self.win)
        return True, self.pa[i], self.pa[j] if same else self.pa[i], self.pt[i]


def every(t0, t1, per):
    n = max(1, int((t1 - t0) / per))
    return list(t0 + per * np.arange(n + 1))


class WagonWheel(BaseScene):
    def construct(self):
        self.init_stage()
        self.times()
        self.reels()
        self.road_world()
        self.stage_world()
        self.act2_world()
        self.hud_layer()
        self.camera_plan()
        self.sounds()
        self.run_to(END)
        self.finish_stage()

    # ================= helpers =================
    def gated(self, fn, t_in, t_out, fin=0.35, fout=0.35):
        def f():
            t = self.t()
            if not t_in - 0.05 < t < t_out + fout + 0.05:
                return VGroup()
            a = min(ease((t - t_in) / fin), ease((t_out - t) / fout))
            return fn(t, a) if a > 0.005 else VGroup()
        self.add(redraw(f))

    def text(self, s, size, color, pos, t_in, t_out, font=None, fade=0.3, glow_=False, pin=False):
        m = glyphs(s, size, color, font or MATH_FONT).move_to(pos)
        if glow_:
            m = lit(m, color, 0.16, 0.32)
        if pin:
            self.pin(m)
        return self.win(m, t_in, t_out, fade)

    def chip(self, s, pos, t_in, t_out, color=INK, size=40):
        m = glyphs(s, size, color, MONO).move_to(pos)
        return self.win(self.card(m, pad=(0.55, 0.32)), t_in, t_out, 0.3)

    # ================= timeline =================
    def times(self):
        P = PH
        self.SW = {}
        T = {}
        # four shutters (the screen is covered from t+0.38 to t+0.52 of a 0.9 s shutter): road -> stage -> road -> act 2 -> road
        for name, sec in (("stage", "flipbook"), ("road2", "real_car"), ("act2", "helicopter"), ("road3", "finale")):
            sw = P[sec] - 0.25
            T[name] = sw - 0.45
            self.SW[name] = sw
        self.T = T
        self.road1 = (0.0, self.SW["stage"])
        self.stage = (self.SW["stage"], self.SW["road2"])
        self.road2 = (self.SW["road2"], self.SW["act2"])
        self.act2 = (self.SW["act2"], self.SW["road3"])
        self.road3 = (self.SW["road3"], END + 1)

    # ================= motion =================
    def reels(self):
        st = Reel(0.0)
        a, b = self.stage
        # flipbook: one pink spoke turning smoothly, then photos with blind gaps
        tb = w("flipbook", "between")
        st.spin(a, tb, 40.0)
        st.snaps(every(tb, PH["one_spoke"], 1.1), 30.0, PH["one_spoke"])
        # one spoke: photo one, two, three, then a steady flip book
        t1, t2, t3 = w("one_spoke", "Photo"), w("one_spoke", "photo", 2), w("one_spoke", "photo", 3)
        st.snaps([t1, t2, t3] + every(t3 + 0.9, PH["five_spokes"], 0.9)[: -1] or [t1, t2, t3], 28.0, PH["five_spokes"])
        # five identical spokes: small steps, nearest match
        st.snaps(every(w("five_spokes", "lazy"), w("guess_one", "show"), 1.0), 14.0, w("guess_one", "show"))
        # guess one: the shutter stays shut; the unseen wheel keeps turning a full gap per beat
        st.spin(w("guess_one", "show"), PH["frozen"] + 0.4, 72 / 0.9)
        # frozen: photos one gap apart
        st.snaps(every(w("frozen", "Nothing"), PH["guess_two"] + 0.4, 0.9), 72.0, PH["guess_two"] + 0.4)
        st.spin(PH["guess_two"] + 0.4, w("backwards", "Each") - 0.2, 62 / 1.0)
        # backwards: almost a gap per photo
        st.snaps(every(w("backwards", "Each") - 0.2, w("why_eyes", "eyes"), 1.25), 62.0, w("why_eyes", "eyes"))
        # your eyes: smooth, fast, forward
        st.spin(w("why_eyes", "eyes") + 0.01, PH["dial"], 420.0)
        # the rule, step by step
        d = [w("dial", "Almost"), w("dial", "Exactly"), w("dial", "more"), w("dial", "half"), w("dial", "tell") + 0.6]
        for (ta, tb_), stp in zip(zip(d[:-1], d[1:]), (64.0, 72.0, 80.0, 36.0)):
            st.snaps(every(ta, tb_ - 0.02, 0.7), stp, tb_ - 0.02)
        st.done()
        self.reel = st
        self.dial_steps = list(zip(d[:-1], (64.0, 72.0, 80.0, 36.0)))

        # ---- the road: speed profile in km/h ----
        kt, kv = [0.0], [32.0]
        def key(t, v):
            kt.append(max(t, kt[-1] + 1e-3)); kv.append(v)
        key(self.SW["stage"], 32.0)
        key(self.SW["road2"], 0.0)
        key(w("real_car", "freeze"), 0.0)
        key(w("real_car", "freeze") + 2.4, 34.3)
        key(w("speedo", "Watch") - 0.6, 34.3)
        key(w("speedo", "Watch"), 0.0)
        key(w("speedo", "Forwards"), 9.0)
        key(w("speedo", "backwards"), 22.0)
        key(w("speedo", "Slower"), 28.0)
        key(w("speedo", "Slower", 2), 31.5)
        key(w("speedo", "Frozen"), 34.3)
        key(w("speedo", "Frozen") + 1.3, 34.3)
        key(w("speedo", "repeats"), 52.0)
        key(w("speedo", "Frozen", 2), 68.6)
        key(self.SW["act2"], 68.6)
        key(self.SW["road3"], 32.0)
        key(w("finale", "blinked"), 32.0)
        key(w("finale", "blinked") + 0.02, 0.0)
        self.kt, self.kv = np.array(kt), np.array(kv)
        ts = np.arange(0, END + 2, 1 / 240)
        v = np.interp(ts, self.kt, self.kv)
        rps = v / 3.6 / CIRC
        step = rps * 360 / 24
        app = 24 * np.array([seen(s) for s in step])
        app[ts >= w("finale", "blinked")] = 0.0
        self.ts = ts
        self.app = np.cumsum(app) / 240
        self.tru = np.cumsum(rps * 360) / 240
        self.scroll = np.cumsum(v * 0.16) / 240
        self.scroll[ts >= w("finale", "blinked")] = self.scroll[np.searchsorted(ts, w("finale", "blinked"))]

    def road_at(self, t):
        return (float(np.interp(t, self.ts, self.app)), float(np.interp(t, self.ts, self.tru)),
                float(np.interp(t, self.ts, self.scroll)), float(np.interp(t, self.kt, self.kv)))

    def road_on(self, t):
        return any(a <= t < b for a, b in (self.road1, self.road2, self.road3))

    # ================= the street =================
    def road_world(self):
        spans = (self.road1, self.road2, self.road3)
        for a, b in spans:
            sky = polys([[(-8, ROAD_Y), (8, ROAD_Y), (8, ROAD_Y + 0.08), (-8, ROAD_Y + 0.08)]], fill_color=AXIS, fill_opacity=0.9,
                        stroke_width=0)
            road = Rectangle(width=17, height=4.0).move_to([0, ROAD_Y - 2.0, 0]).set_fill(ROAD, 1).set_stroke(width=0)
            self.win(VGroup(road, sky), a, b, 0.01)
        sk = np.random.default_rng(4)
        blocks, x = [], -14.0
        while x < 14:
            bw, bh = sk.uniform(0.6, 1.6), sk.uniform(0.8, 3.0)
            blocks.append((x, bw, bh))
            x += bw + sk.uniform(0.05, 0.4)
        wins = [(x0 + 0.15 + 0.3 * i, ROAD_Y + 0.4 + 0.45 * j) for x0, bw, bh in blocks for i in range(int(bw / 0.3) - 1)
                for j in range(int(bh / 0.45) - 1) if sk.random() < 0.18]

        def street(t, a):
            if not self.road_on(t):
                return VGroup()
            _, _, sx, _ = self.road_at(t)
            g = VGroup()
            off = -(sx * 0.12) % 28.0
            shapes = [[(x0 + off - 14, ROAD_Y), (x0 + bw + off - 14, ROAD_Y), (x0 + bw + off - 14, ROAD_Y + bh),
                       (x0 + off - 14, ROAD_Y + bh)] for x0, bw, bh in blocks]
            shapes = [[(((p[0] + 14) % 28) - 14 if False else p[0], p[1]) for p in s] for s in shapes]
            g.add(polys([s for s in shapes if -8 < s[0][0] < 8] +
                        [[(p[0] - 28, p[1]) for p in s] for s in shapes if -8 < s[0][0] - 28 < 8] +
                        [[(p[0] + 28, p[1]) for p in s] for s in shapes if -8 < s[0][0] + 28 < 8],
                        fill_color="#21122B", fill_opacity=a, stroke_width=0))
            wx = np.array([((p[0] + off) % 28) - 14 for p in wins])
            wy = np.array([p[1] for p in wins])
            keep = np.abs(wx) < 7.6
            A = np.stack([wx[keep], wy[keep], 0 * wy[keep]], 1)
            g.add(segments(A, A + np.array([0.12, 0, 0]), stroke_color="#7A4E86", stroke_width=5, stroke_opacity=0.6 * a))
            # lamp posts (parallax 1) and their pools of light
            for k in range(-2, 4):
                px = ((k * 5.2 - sx) % 31.2) - 9.0
                if -8 < px < 8:
                    g.add(Circle(radius=1.2).stretch(0.22, 1).move_to([px + 0.55, ROAD_Y - 0.12, 0])
                          .set_fill(AMBER, 0.06 * a).set_stroke(width=0))
                    g.add(polyline(np.array([[px, ROAD_Y, 0], [px, 2.3, 0], [px + 0.55, 2.45, 0]]), stroke_color="#4E3260",
                                   stroke_width=6, stroke_opacity=a))
                    g.add(Dot([px + 0.6, 2.38, 0], radius=0.09, color="#FFD9EC").set_opacity(a))
                    g.add(Dot([px + 0.6, 2.38, 0], radius=0.32, color=AMBER).set_opacity(0.12 * a))
            # lane dashes
            xs = ((np.arange(-1, 11) * 1.6 - sx) % 17.6) - 8.8
            A = np.stack([xs, np.full_like(xs, -2.55), 0 * xs], 1)
            g.add(segments(A, A + np.array([0.75, 0, 0]), stroke_color=DIM, stroke_width=7, stroke_opacity=0.55 * a))
            return g

        for a, b in spans:
            self.gated(street, a, b, 0.01, 0.01)
        # the car (static on screen; the street scrolls past)
        body_pts = [(-3.45, -0.62), (-3.35, -0.98), (2.75, -0.98), (2.82, -0.6), (2.6, -0.3), (1.35, -0.12), (0.45, 0.55),
                    (-1.55, 0.6), (-2.6, -0.02), (-3.3, -0.18)]
        body = polys([body_pts], fill_color=BODY, fill_opacity=1, stroke_color="#6A4580", stroke_width=2.5)
        shine = polyline(np.array([[-3.2, -0.45, 0], [2.5, -0.45, 0]]), stroke_color="#7C5592", stroke_width=2, stroke_opacity=0.7)
        winf = polys([[(0.42, 0.44), (1.08, -0.08), (-0.45, -0.08), (-0.45, 0.47)]], fill_color=ICE, fill_opacity=0.22, stroke_width=0)
        winr = polys([[(-0.62, 0.47), (-0.62, -0.08), (-2.32, -0.08), (-1.55, 0.47)]], fill_color=ICE, fill_opacity=0.18, stroke_width=0)
        arches = VGroup(*[Circle(radius=0.74).move_to(p).set_fill("#0A050C", 1).set_stroke(width=0) for p in (FRONT, REAR)])
        lamp = Dot([2.72, -0.5, 0], radius=0.07, color="#FFE3F1")
        beam = polys([[(2.75, -0.5), (6.0, -0.9), (6.0, -0.15)]], fill_color=AMBER, fill_opacity=0.07, stroke_width=0)
        tail = Dot([-3.38, -0.4, 0], radius=0.06, color=ROSE)
        ground = Ellipse(width=6.8, height=0.35).move_to([-0.3, ROAD_Y - 0.02, 0]).set_fill("#000000", 0.45).set_stroke(width=0)
        car = VGroup(ground, beam, shadow(body, (0.05, -0.1), 0.15, 0.5), body, shine, winf, winr, arches, glow(lamp, AMBER, 0.2, 0.5),
                     lamp, tail)
        wheels = VGroup(wheel_body(FRONT, RW), wheel_body(REAR, RW))
        hubs = VGroup(hub(FRONT, RW), hub(REAR, RW))
        for a, b in spans:
            self.win(car.copy(), a, b, 0.01)
            self.win(wheels.copy(), a, b, 0.01)

        def wheel_spokes(t, a):
            if not self.road_on(t):
                return VGroup()
            app, tru, _, _ = self.road_at(t)
            e = self.eyes(t)
            g = VGroup()
            for c in (FRONT, REAR):
                if e < 1:
                    g.add(spokes(c, RW, app, 5, METAL, 5.5, a * (1 - e)))
                if e > 0:
                    g.add(blur(c, RW, tru, 5, 50, ICE, 5.5, a * e, 6))
            return g

        for a, b in spans:
            self.gated(wheel_spokes, a, b, 0.01, 0.01)
            self.win(hubs.copy(), a, b, 0.01)

    def eyes(self, t):
        """0 = the camera's view, 1 = your own eyes (smooth, true motion)."""
        return gate(t, w("problem", "stand"), w("problem", "stand") + 0.6, PH["promise"] + 0.2, PH["promise"] + 0.8) + \
            gate(t, w("finale", "wheel"), w("finale", "wheel") + 0.4, w("finale", "camera") - 0.1, w("finale", "camera") + 0.3)

    # ================= the stage: one wheel, close up =================
    def stage_world(self):
        a, b = self.stage
        rl = self.reel
        ring = Circle(radius=WR * 1.17).move_to(WC).set_stroke(AXIS, 3)
        ang_ = np.radians(np.arange(72) * 5)
        d_ = np.stack([np.cos(ang_), np.sin(ang_), 0 * ang_], 1)
        ln = np.where(np.arange(72) % 6 == 0, 0.07, 0.035)[:, None]
        ticks = segments(WC + d_ * WR * 1.17, WC + d_ * WR * (1.17 + ln), stroke_color=DIM, stroke_width=2, stroke_opacity=0.6)
        self.win(VGroup(glow(Circle(radius=WR).move_to(WC).set_stroke(ICE, 4), ICE, 0.45, 0.22), ring, ticks), a, b, 0.01)
        self.win(wheel_body(WC, WR), a, b, 0.01)
        self.photo_log()
        n_of = lambda t: 1 if t < w("five_spokes", "Five") else 5
        t5 = w("five_spokes", "Five")
        t_same = w("five_spokes", "same")
        shut = [(w("flipbook", "between"), PH["one_spoke"]), (w("guess_one", "show"), w("frozen", "Nothing")),
                (w("guess_two", "Which"), w("backwards", "Each") - 0.2)]
        ghost_on = (w("five_spokes", "lazy"), w("why_eyes", "eyes"))
        trail_on = (w("one_spoke", "Photo"), PH["five_spokes"])
        mark_on = (w("backwards", "Each") - 0.2, w("why_eyes", "eyes"))

        def blind(t):
            for s0, s1 in shut:
                if s0 <= t < s1:
                    if s0 == shut[0][0]:  # flip book: blind between photos only
                        _, _, _, tp = rl.photo(t)
                        x = t - tp
                        return 0.0 if x < 0.28 else min(1.0, (x - 0.28) / 0.12)
                    return min(ease((t - s0) / 0.3), ease((s1 - t) / 0.15))
            return 0.0

        def stage(t, al):
            g = VGroup()
            inph, ang, prev, tp = rl.photo(t)
            n = n_of(t)
            gp = 360.0 / n
            age = t - tp
            # extra spokes arrive on "Five"
            if n == 5 and t < t5 + 0.6:
                k = ease((t - t5) / 0.6)
                g.add(spokes(WC, WR, ang + 72, 4, INK, 11, al * k))
                g.add(spokes(WC, WR, ang, 1, AMBER, 11, al))
            else:
                col = AMBER if (n == 1 or t < t_same) else INK
                # ghosts of the previous photo (lavender)
                if ghost_on[0] <= t < ghost_on[1] or (self.dial_steps[0][0] <= t < self.stage[1]):
                    g.add(spokes(WC, WR, prev, n, ICE, 11, 0.32 * al))
                if trail_on[0] <= t < trail_on[1]:
                    past = [x for x in rl.pa[(rl.pt >= trail_on[0]) & (rl.pt <= t)]][-5:-1]
                    for i, pa in enumerate(past):
                        g.add(spokes(WC, WR, pa, 1, AMBER, 11, al * 0.12 * (i + 1)))
                # threads: ghost tip -> nearest new tip
                thr = (trail_on[0] <= t < trail_on[1]) or (ghost_on[0] <= t < ghost_on[1]) or (self.dial_steps[0][0] <= t)
                if inph and thr and age >= 0 and prev != ang:
                    d = seen(ang - prev, gp)
                    grow = ease((age - 0.08) / 0.3)
                    op = al * (1 - ease((age - 0.85) / 0.25)) if t >= ghost_on[1] else al
                    two = abs(abs(d) - gp / 2) < 1e-6
                    for k in range(n):
                        base = prev + k * gp
                        for dd in ((d, -d) if two else (d,)):
                            if abs(dd) < 0.5:
                                continue
                            flick = 0.5 + 0.5 * math.sin(14 * t + (dd > 0) * PI) if two else 1.0
                            pts = arc_pts(WC, WR * 0.84, base, base + dd * grow, 16)
                            g.add(polyline(pts, stroke_color=AMBER, stroke_width=13, stroke_opacity=0.18 * op * flick))
                            g.add(polyline(pts, stroke_color=AMBER, stroke_width=5, stroke_opacity=op * flick))
                            if grow > 0.2:
                                g.add(head(pts[-1], pts[-1] - pts[-3], 0.17, AMBER, op * flick))
                if inph and thr and abs(seen(ang - prev, gp)) < 0.5 and prev != ang and age < 0.6:
                    for k in range(n):  # matched in place: a little ring at each tip
                        r = 0.1 + 0.35 * ease(age / 0.6)
                        g.add(Circle(radius=r).move_to(tip(WC, WR * 0.8, ang + k * gp)).set_stroke(AMBER, 4, opacity=al * (1 - age / 0.6)))
                g.add(spokes(WC, WR, ang, n, col, 11, al))
                # the secretly marked spoke: its long true path (lavender)
                if mark_on[0] <= t < mark_on[1] or w("why_eyes", "long") - 0.3 <= t < w("why_eyes", "eyes"):
                    p = tip(WC, WR * 0.8, ang)
                    g.add(Dot(p, radius=0.13, color=ICE).set_opacity(al), Dot(p, radius=0.3, color=ICE).set_opacity(0.18 * al))
                    if inph and age > 0.35 and prev != ang:
                        k2 = ease((age - 0.35) / 0.4)
                        pts = arc_pts(WC, WR * 1.1, prev, prev + (ang - prev) * k2, 30)
                        g.add(polyline(pts, stroke_color=ICE, stroke_width=4, stroke_opacity=0.85 * al))
                        if k2 > 0.3:
                            g.add(head(pts[-1], pts[-1] - pts[-3], 0.15, ICE, al))
            # photo flash on the rim
            if inph and 0 <= age < 0.3:
                g.add(Circle(radius=WR * 1.02).move_to(WC).set_stroke(WHITE, 10 * (1 - age / 0.3), opacity=0.5 * (1 - age / 0.3) * al))
            # the blind shutter: dark face + the unseen true wheel, dashed lavender
            bl = blind(t)
            if bl > 0:
                g.add(Circle(radius=WR * 1.03).move_to(WC).set_fill(BG, 0.82 * bl * al).set_stroke(width=0))
                g.add(spokes(WC, WR, rl.true(t), n, ICE, 6, 0.75 * bl * al, dashed=True))
            # your eyes: smooth forward blur
            if w("why_eyes", "eyes") <= t < PH["dial"]:
                k = gate(t, w("why_eyes", "eyes"), w("why_eyes", "eyes") + 0.4, PH["dial"] - 0.4, PH["dial"])
                g.add(blur(WC, WR, rl.true(t), 5, 60, ICE, 11, al * k))
            return g

        self.gated(stage, a, b, 0.01, 0.01)
        self.win(hub(WC, WR), a, b, 0.01)
        # gap wedge for guess one / two
        def wedge(t, al):
            _, ang, _, _ = rl.photo(t)
            fr = 1.0 if t < PH["guess_two"] else 62 / 72
            pts = np.concatenate([[WC], arc_pts(WC, WR * 0.8, ang, ang + 72 * fr, 24)])
            return VGroup(polys([pts], fill_color=AMBER, fill_opacity=0.16 * al, stroke_color=AMBER, stroke_width=3, stroke_opacity=al))
        self.gated(wedge, w("guess_one", "gap"), w("guess_one", "show"))
        self.gated(wedge, w("guess_two", "almost"), w("guess_two", "Which"))
        self.stage_panel()

    def photo_log(self):
        """The camera's memory: its last three photos, newest on top. All it has to go on."""
        rl = self.reel
        t_from = w("flipbook", "between")
        t_to = PH["dial"] - 0.2
        LX, Y0, DY, SZ = 5.75, 1.15, 1.45, 1.25
        sel = np.where(rl.pt >= t_from - 1e-6)[0]
        pts_, pas_ = rl.pt[sel], rl.pa[sel]

        def fx(t, al):
            g = VGroup(glyphs("last photos", 24, DIM, MONO).move_to([LX, Y0 + 0.9, 0]).set_opacity(al))
            idx = int(np.searchsorted(pts_, t, side="right"))
            if idx == 0:
                return self.screen(g)
            k = ease((t - pts_[idx - 1]) / 0.35)
            n = 1 if t < w("five_spokes", "Five") else 5
            for j in range(4):
                i = idx - 1 - j
                if i < 0:
                    break
                y = Y0 if j == 0 else Y0 - DY * (j - (1 - k))
                op = al * (k if j == 0 else 1.0) * (1 - k if j == 3 else 1.0)
                if op <= 0.01:
                    continue
                c = np.array([LX, y, 0])
                g.add(RoundedRectangle(corner_radius=0.1, width=SZ, height=SZ).move_to(c).set_fill(FACE, op).set_stroke(INK, 2, opacity=0.6 * op))
                g.add(Circle(radius=SZ * 0.38).move_to(c).set_stroke(METAL, 2.5, opacity=op))
                g.add(spokes(c, SZ * 0.4, pas_[i], n, AMBER if n == 1 else INK, 3.5, op, 0.1, 0.9))
            return self.screen(g)
        self.gated(fx, t_from - 0.3, t_to)

    def stage_panel(self):
        X = 2.55
        a, b = self.stage
        # flip book: one second, twenty-four photos
        te = w("flipbook", "photos")
        def strip(t, al):
            g = VGroup()
            for i in range(24):
                x = X - 2.2 + i * 4.4 / 23
                on = ease((t - te - i * 0.045) / 0.12)
                r = Rectangle(width=0.17, height=0.26).move_to([x, 1.25, 0])
                r.set_fill(AMBER if on > 0.5 else FACE, (0.3 + 0.7 * on) * al).set_stroke(INK, 1.5, opacity=0.6 * al)
                g.add(r)
            n = int(np.clip((t - te) / 0.045 + 1, 0, 24))
            g.add(glyphs(f"{n}", 92, AMBER, MATH_FONT).move_to([X, 2.25, 0]).set_opacity(al))
            g.add(glyphs("photos in 1 second", 30, DIM, MONO).move_to([X, 0.65, 0]).set_opacity(al))
            return g
        self.gated(strip, PH["flipbook"] + 0.3, w("flipbook", "between") + 0.3)
        self.text("not seen", 40, ICE, [X, 0.6, 0], w("flipbook", "nothing"), PH["one_spoke"] - 0.2)
        self.text("between photos:", 30, DIM, [X, 1.3, 0], w("flipbook", "between") + 0.4, PH["one_spoke"] - 0.2, font=MONO)
        # one spoke: photo counter
        def counter(t, al):
            tt = [w("one_spoke", "Photo"), w("one_spoke", "photo", 2), w("one_spoke", "photo", 3)]
            n = sum(t >= x for x in tt)
            g = VGroup(glyphs("photo", 34, DIM, MONO).move_to([X, 1.9, 0]))
            if n:
                k = ease((t - tt[n - 1]) / 0.25)
                g.add(glyphs(str(n), 110, AMBER, MATH_FONT).move_to([X, 0.75 + 0.2 * (1 - k), 0]).set_opacity(k))
            return g.set_opacity(al) if al < 1 else g
        self.gated(counter, w("one_spoke", "Photo") - 0.3, w("one_spoke", "joins") - 0.2)
        self.text("forward", 56, AMBER, [X, 0.9, 0], w("one_spoke", "forward"), PH["five_spokes"] - 0.1, glow_=True)
        self.text("identical", 50, INK, [X, 1.0, 0], w("five_spokes", "apart"), w("five_spokes", "lazy") - 0.1)
        self.text("nearest match", 46, AMBER, [X, 1.0, 0], w("five_spokes", "nearest"), PH["guess_one"] - 0.1, glow_=True)
        # guesses
        for sec, big, small, t0, t1 in (("guess_one", "1 gap", "per photo", w("guess_one", "gap"), PH["frozen"] - 0.05),
                                        ("guess_two", "almost 1 gap", "per photo", w("guess_two", "almost"), PH["backwards"] - 0.05)):
            self.text(big, 64, AMBER, [X, 1.5, 0], t0, t1, glow_=True)
            self.text(small, 34, DIM, [X, 0.75, 0], t0 + 0.2, t1, font=MONO)
        self.text("?", 150, INK, [X, -0.6, 0], w("guess_one", "show"), PH["frozen"] - 0.05)
        self.text("?", 150, INK, [X, -0.6, 0], w("guess_two", "Which"), PH["backwards"] - 0.05)
        self.text("frozen", 92, AMBER, [X, 0.6, 0], w("frozen", "frozen"), PH["guess_two"] - 0.1, glow_=True)
        self.text("spinning fast", 36, ICE, [X, -0.5, 0], w("frozen", "spinning"), PH["guess_two"] - 0.1, font=MONO)
        self.text("backwards", 72, AMBER, [X, 0.6, 0], w("backwards", "backwards"), PH["why_eyes"] + 1.0, glow_=True)
        self.text("what really happened", 28, ICE, [X - 0.3, -0.7, 0], w("backwards", "Each"), w("why_eyes", "eyes"), font=MONO)
        self.text("the long way", 46, ICE, [X, 1.4, 0], w("why_eyes", "long"), w("why_eyes", "eyes"))
        self.text("the short way", 46, AMBER, [X, 0.5, 0], w("why_eyes", "short"), w("why_eyes", "eyes"))
        # an eye: no photos, no gaps
        eye = VGroup(ArcBetweenPoints([-0.9, 0, 0], [0.9, 0, 0], angle=-1.4), ArcBetweenPoints([-0.9, 0, 0], [0.9, 0, 0], angle=1.4))
        eye.set_stroke(INK, 5)
        iris_ = VGroup(Circle(radius=0.36).set_fill(ICE, 0.9).set_stroke(width=0), Dot(radius=0.14, color=BG))
        eyeg = VGroup(eye, iris_).move_to([X, 1.2, 0])
        self.win(lit(eyeg, ICE, 0.2, 0.25), w("why_eyes", "eyes"), PH["dial"] - 0.1)
        self.text("no photos", 40, ICE, [X, 0.0, 0], w("why_eyes", "street"), PH["dial"] - 0.1)
        self.dial_graph(X)

    def dial_graph(self, X):
        """The rule as a picture: true turn per photo (x) -> what the camera shows (y). A sawtooth."""
        t0, t1 = PH["dial"], self.stage[1]
        ox, oy, sx, sy = X - 2.0, 0.35, 2.3, 1.55 / 0.5    # x: 0..2 gaps -> 5.2 units; y: +-1/2 gap -> +-1.9 units
        P = lambda gx, gy: np.array([ox + gx * sx, oy + gy * sy, 0])
        axes = VGroup(polyline(np.array([P(0, 0), P(2.05, 0)]), stroke_color=AXIS, stroke_width=3),
                      polyline(np.array([P(0, -0.5), P(0, 0.5)]), stroke_color=AXIS, stroke_width=3))
        for gx, s in ((0.5, "½"), (1, "1 gap"), (1.5, "1½"), (2, "2")):
            axes.add(polyline(np.array([P(gx, -0.04), P(gx, 0.04)]), stroke_color=AXIS, stroke_width=3))
            axes.add(glyphs(s, 26, DIM, MONO).move_to(P(gx, -0.5) + np.array([0, -0.3, 0])))
        axes.add(glyphs("forwards", 26, INK, MONO).next_to(P(2.0, 0.4), LEFT, buff=0.0))
        axes.add(glyphs("backwards", 23, INK, MONO).next_to(P(0.02, -0.4), RIGHT, buff=0.0))
        axes.add(glyphs("real turn per photo", 26, DIM, MONO).move_to(P(1.0, -0.5) + np.array([0, -0.72, 0])))
        self.win(self.card(axes, pad=(0.7, 0.6)), t0 + 0.1, t1, 0.35)
        tr = w("dial", "rule") + 0.2

        def saw(t, al):
            g = VGroup()
            k = ease((t - tr) / 2.2)
            for a0 in (0, 0.5, 1.5):
                a1 = min(a0 + (0.5 if a0 == 0 else 1.0), 2.0)
                xs = np.linspace(a0, a1, 30)
                xs = xs[xs <= 2.0 * k + 1e-9]
                if len(xs) < 2:
                    continue
                pts = np.array([P(x, seen(x * 72) / 72) for x in xs[:-1]] + [P(xs[-1], (xs[-1] - round(xs[-1] + 1e-9 if xs[-1] % 1 != 0.5 else xs[-1] - 0.5) if True else 0))])
                pts = np.array([P(x, (x - math.floor(x + 0.5)) if abs((x % 1) - 0.5) > 1e-6 else (0.5 if x == a1 else -0.5)) for x in xs])
                g.add(polyline(pts, stroke_color=AMBER, stroke_width=12, stroke_opacity=0.15 * al))
                g.add(polyline(pts, stroke_color=AMBER, stroke_width=4.5, stroke_opacity=al))
            # the marker: which rule we are on
            cur = [s for ta, s in self.dial_steps if t >= ta]
            if cur:
                gx = cur[-1] / 72
                ta = [ta for ta, s in self.dial_steps if t >= ta][-1]
                kk = ease((t - ta) / 0.35)
                if abs(gx - 0.5) < 1e-6:
                    fl = 0.5 + 0.5 * math.sin(14 * t)
                    for gy, o in ((0.5, fl), (-0.5, 1 - fl)):
                        g.add(Dot(P(gx, gy), radius=0.13, color=INK).set_opacity(al * kk * (0.3 + 0.7 * o)))
                    g.add(glyphs("coin toss", 34, AMBER, MONO).move_to(P(gx, 0.5) + np.array([0.0, 0.45, 0])).set_opacity(al * kk))
                else:
                    gy = seen(cur[-1]) / 72
                    p = P(gx, gy)
                    g.add(polyline(np.array([P(gx, 0), p]), stroke_color=INK, stroke_width=2, stroke_opacity=0.5 * al))
                    g.add(Dot(p, radius=0.3, color=AMBER).set_opacity(0.2 * al * kk), Dot(p, radius=0.13, color=INK).set_opacity(al * kk))
            return g

        self.gated(saw, tr, t1)

    # ================= act 2: on purpose =================
    def act2_world(self):
        a, b = self.act2
        C = AC
        # sky (helicopter): clouds drift past
        th0, th1 = a, PH["strobe"] + 0.3
        rng = np.random.default_rng(9)
        clouds = [(rng.uniform(-9, 9), rng.uniform(-2.6, 3.2), rng.uniform(1.2, 3.0)) for _ in range(9)]

        def sky(t, al):
            g = VGroup()
            for x, y, s in clouds:
                xx = ((x - 3.0 * (t - a) * (0.5 + s / 3)) + 9) % 18 - 9
                g.add(Ellipse(width=s * 1.6, height=s * 0.5).move_to([xx, y, 0]).set_fill("#2C1838", 0.55 * al).set_stroke(width=0))
            return g
        self.gated(sky, th0, th1, 0.01, 0.4)
        # helicopter seen from above (body static; the rotor is the subject)
        bodyh = VGroup(
            polys([[(-0.0, 0.0), (4.6, 0.12), (4.6, -0.12)]], fill_color=BODY, fill_opacity=1, stroke_color="#6A4580", stroke_width=2),
            Ellipse(width=2.6, height=1.25).set_fill(BODY, 1).set_stroke("#6A4580", 2.5),
            Ellipse(width=0.9, height=0.75).shift(LEFT * 0.75).set_fill(ICE, 0.25).set_stroke(width=0),
            polyline(np.array([[4.45, -0.45, 0], [4.45, 0.45, 0]]), stroke_color=METAL, stroke_width=4),
        ).rotate(PI - 0.35).move_to(C + np.array([-1.55, -0.55, 0]))
        heli = VGroup(shadow(bodyh, (0.4, -0.6), 0.3, 0.45), bodyh)
        self.win(heli, a, th1 - 0.3, 0.01)
        tc = w("guess_three", "creeping")

        def rotor_ang(t):
            return 17.0 + 9.0 * max(0.0, t - tc)

        def rotor(t, al):
            g = VGroup()
            r = 2.75
            g.add(Circle(radius=r).move_to(C).set_fill(ICE, 0.06 * al).set_stroke(ICE, 2, opacity=0.35 * al))  # the real blur disc
            g.add(blur(C, r, 360 * 5 * t, 5, 40, ICE, 9, 0.22 * al, 5))
            ang = rotor_ang(t)
            for k in range(5):
                p0, p1 = tip(C, 0.15, ang + 72 * k), tip(C, r * 0.98, ang + 72 * k)
                g.add(polyline(np.array([p0, p1]), stroke_color="#000000", stroke_width=22, stroke_opacity=0.25 * al).shift([0.25, -0.4, 0]))
                g.add(polyline(np.array([p0, p1]), stroke_color=METAL, stroke_width=15, stroke_opacity=al))
            g.add(Circle(radius=0.22).move_to(C).set_fill(METAL, al).set_stroke(DIM, 2, opacity=al))
            return g
        self.gated(rotor, a, th1 - 0.3, 0.01, 0.3)
        X = 3.9
        self.text("no edit", 64, INK, [X, 0.9, 0], w("helicopter", "edit"), w("helicopter", "Five") - 0.1)
        self.chip("5 blades", [X, 2.2, 0], w("helicopter", "Five"), PH["guess_three"] - 0.1)
        self.chip("25 photos / s", [X, 1.25, 0], w("helicopter", "photos"), PH["guess_three"] - 0.1)
        self.chip("5 turns / s", [X, 0.3, 0], w("helicopter", "times"), PH["guess_three"] - 0.1, ICE)
        self.text("1 blade gap per photo", 36, AMBER, [X, -0.75, 0], w("helicopter", "Each"), PH["guess_three"] - 0.1, glow_=True)
        self.text("frozen", 84, AMBER, [X, 0.9, 0], w("helicopter", "Frozen", 2), PH["guess_three"] - 0.1, glow_=True)
        self.text("a little faster", 44, INK, [X, 1.6, 0], w("guess_three", "speeds"), PH["strobe"] - 0.1)
        self.text("?", 140, INK, [X, 0.2, 0], w("guess_three", "see"), tc - 0.05)
        self.text("creeps forward", 50, AMBER, [X, 0.3, 0], tc, PH["strobe"] - 0.1, glow_=True)
        self.text("really: 5 turns / s", 32, ICE, [X, -0.6, 0], w("guess_three", "whipping"), PH["strobe"] - 0.1, font=MONO)
        self.strobe_room()

    def strobe_room(self):
        a, b = self.act2
        C = AC
        s0 = PH["strobe"]
        s1 = PH["turntable"]
        tflash = w("strobe", "Flash")
        dark_t = w("strobe", "dark")
        lamp = np.array([2.2, 2.7, 0])
        FAN_R = 2.3

        def flash_at(t, start, per=0.5):
            if t < start:
                return 1.0
            x = (t - start) % per
            return math.exp(-x / 0.2)

        def room(t, al):
            g = VGroup()
            dk = ease((t - dark_t) / 0.6)
            # the lamp on its arm
            g.add(polyline(np.array([[lamp[0] + 0.6, 4.2, 0], lamp + np.array([0.3, 0.2, 0])]), stroke_color="#4E3260", stroke_width=6,
                           stroke_opacity=al))
            lit_k = flash_at(t, tflash) if t >= tflash else (1 - 0.85 * dk)
            g.add(Circle(radius=0.32).move_to(lamp).set_fill("#FFE6F3", al * (0.25 + 0.75 * lit_k)).set_stroke(METAL, 3, opacity=al))
            g.add(Circle(radius=0.9).move_to(lamp).set_fill(AMBER, 0.16 * al * lit_k).set_stroke(width=0))
            cone = polys([[lamp, C + np.array([-FAN_R - 0.6, -0.4, 0]), C + np.array([FAN_R * 0.3, -FAN_R - 0.4, 0])]],
                         fill_color="#FFE6F3", fill_opacity=0.07 * al * lit_k, stroke_width=0)
            g.add(cone)
            # the fan: blur under steady light, crisp and still under the strobe
            vis = (1 - 0.75 * dk) if t < tflash else (0.3 + 0.7 * lit_k)
            g.add(RoundedRectangle(corner_radius=0.4, width=FAN_R * 2.5, height=FAN_R * 2.5).move_to(C).set_fill("#20112A", al)
                  .set_stroke("#4E3260", 4, opacity=al))
            ring = Circle(radius=FAN_R * 1.05).move_to(C).set_fill("#120914", al).set_stroke(METAL, 6, opacity=al * (0.35 + 0.5 * vis))
            g.add(ring)
            if t < tflash:
                g.add(blur(C, FAN_R, 900 * t, 3, 80, METAL, 26, al * vis, 7))
            else:
                ang = 30.0
                for k in range(3):
                    blade = polys([[tip(C, 0.2, ang + 120 * k - 6), tip(C, FAN_R, ang + 120 * k - 14), tip(C, FAN_R, ang + 120 * k + 14),
                                    tip(C, 0.2, ang + 120 * k + 6)]], fill_color=METAL, fill_opacity=al * vis, stroke_width=0)
                    g.add(blade)
                if t >= w("inspect", "crack"):  # the crack the strobe lets you see
                    pts = np.array([tip(C, FAN_R * f, ang + 3 * math.sin(40 * f)) for f in np.linspace(0.55, 0.8, 7)])
                    g.add(polyline(pts, stroke_color=ROSE, stroke_width=4, stroke_opacity=al * vis))
                if t >= w("inspect", "label"):
                    g.add(glyphs("A7", 30, BG, MONO).move_to(tip(C, FAN_R * 0.55, ang + 120)).set_opacity(al * vis))
            g.add(Circle(radius=0.3).move_to(C).set_fill(FACE, al).set_stroke(METAL, 3, opacity=al))
            return g
        self.gated(room, s0 + 0.2, s1 - 0.1, 0.4, 0.3)
        X = 3.7
        self.text("steady light", 50, INK, [X, 0.9, 0], s0 + 0.4, dark_t - 0.1)
        self.text("now: darkness", 50, ICE, [X, 0.9, 0], dark_t, w("strobe", "flash") - 0.1)
        self.text("a flash = a photo", 46, AMBER, [X, 0.9, 0], w("strobe", "flash"), w("strobe", "Flash", 2) - 0.1, glow_=True)
        self.text("1 flash per turn", 46, AMBER, [X, 0.9, 0], w("strobe", "Flash", 2), PH["inspect"] - 0.1, glow_=True)
        self.text("still", 84, INK, [X, -0.2, 0], w("strobe", "still"), PH["inspect"] - 0.1)
        self.text("at full speed", 46, INK, [X, 0.9, 0], w("inspect", "freezes"), PH["turntable"] - 0.2)
        ring = Circle(radius=0.75).move_to(tip(C, FAN_R * 0.67, 30)).set_stroke(AMBER, 5)
        self.win(lit(ring, AMBER, 0.15, 0.4), w("inspect", "crack"), PH["turntable"] - 0.2)
        self.text("a crack", 40, ROSE, [X, -0.1, 0], w("inspect", "crack"), PH["turntable"] - 0.2)
        self.turntable(lamp)

    def turntable(self, lamp):
        C = AC
        s0, s1 = PH["turntable"], PH["danger"]
        TR = 2.35
        rng = np.arange(180)
        ang = np.radians(rng * 2.0)
        A = np.stack([np.cos(ang) * TR * 1.0, np.sin(ang) * TR * 1.0, 0 * ang], 1)
        Bd = np.stack([np.cos(ang) * TR * 1.07, np.sin(ang) * TR * 1.07, 0 * ang], 1)
        ts_slow = w("turntable", "slow")
        tstill = w("turntable", "still")

        def dots_ang(t):
            # before "right speed" a little off, then still, then too slow: drifting back
            if t < tstill:
                return -6.0 * (t - tstill)
            if t < ts_slow:
                return 0.0
            return -14.0 * (t - ts_slow)

        def deck(t, al):
            g = VGroup()
            plinth = RoundedRectangle(corner_radius=0.25, width=6.2, height=5.4).move_to(C + np.array([0.3, 0, 0]))
            g.add(plinth.set_fill("#24132D", al).set_stroke("#4E3260", 3, opacity=al))
            g.add(Circle(radius=TR * 1.1).move_to(C).set_fill("#160B1B", al).set_stroke(METAL, 3, opacity=al))
            th = math.radians(dots_ang(t))
            rot = np.array([[math.cos(th), -math.sin(th), 0], [math.sin(th), math.cos(th), 0], [0, 0, 1]])
            g.add(segments(A @ rot.T + C, Bd @ rot.T + C, stroke_color=METAL, stroke_width=3.2, stroke_opacity=al))
            g.add(Circle(radius=TR * 0.93).move_to(C).set_fill("#0B060D", al).set_stroke(width=0))
            for k in range(1, 6):
                g.add(Circle(radius=TR * (0.4 + 0.1 * k)).move_to(C).set_stroke("#2A1A30", 2, opacity=al))
            # the label spins for real (33 1/3 rpm = 200 degrees a second)
            la = 200.0 * t
            g.add(Circle(radius=TR * 0.32).move_to(C).set_fill(AMBER, 0.85 * al).set_stroke(width=0))
            g.add(blur(C, TR * 0.32, la, 2, 60, BG, 6, al, 5))
            g.add(Dot(C, radius=0.06, color=METAL).set_opacity(al))
            return g
        self.gated(deck, s0 + 0.1, s1 + 0.2, 0.45, 0.4)
        # the room light flickers (a bulb)
        bulb = np.array([3.3, 2.5, 0])

        def light(t, al):
            fl = 0.65 + 0.35 * math.sin(2 * PI * 7.0 * t) ** 2  # a hint of flicker (100 Hz is far too fast to draw)
            return VGroup(Circle(radius=0.75).move_to(bulb).set_fill("#FFE6F3", 0.12 * al * fl).set_stroke(width=0),
                          Circle(radius=0.28).move_to(bulb).set_fill("#FFE6F3", al * fl).set_stroke(METAL, 2, opacity=al))
        self.gated(light, w("turntable", "Indoor"), s1 + 0.2)
        X = 4.0
        self.text("the same trick", 56, INK, [X, 0.9, 0], w("turntable", "trick"), w("turntable", "eighty") - 0.1)
        self.text("180 dots", 64, INK, [X, 0.9, 0], w("turntable", "eighty"), w("turntable", "fifty") - 0.2)
        self.chip("100 flickers / s", [X, 1.25, 0], w("turntable", "flicker"), s1 - 0.1)
        self.text("still", 84, AMBER, [X, 0.1, 0], tstill, ts_slow - 0.1, glow_=True)
        self.text("drifting back", 50, AMBER, [X, 0.1, 0], w("turntable", "backwards"), s1 - 0.1, glow_=True)
        self.lathe()

    def lathe(self):
        C = AC
        s0, s1 = PH["danger"], PH["name"] - 0.1
        tisnt = w("danger", "isn't")
        tube = (np.array([-5.4, 3.0, 0]), np.array([0.2, 3.0, 0]))
        CR = 1.9

        def tube_k(t):
            if s0 + 0.5 < t < tisnt:
                return 0.55 + 0.45 * abs(math.sin(2 * PI * 5.5 * t))
            return 1.0

        def shop(t, al):
            g = VGroup()
            g.add(Rectangle(width=6.5, height=0.5).move_to(C + np.array([0.6, -2.4, 0])).set_fill("#24132D", al).set_stroke("#4E3260", 2, opacity=al))
            k = tube_k(t)
            g.add(polyline(np.array(tube), stroke_color="#FFE6F3", stroke_width=14, stroke_opacity=al * k))
            g.add(polyline(np.array(tube), stroke_color="#FFE6F3", stroke_width=40, stroke_opacity=0.08 * al * k))
            # headstock and the spinning chuck
            g.add(RoundedRectangle(corner_radius=0.2, width=2.4, height=3.6).move_to(C + np.array([-2.9, -0.4, 0])).set_fill("#2D1838", al)
                  .set_stroke("#4E3260", 2, opacity=al))
            g.add(Circle(radius=CR).move_to(C).set_fill(FACE, al).set_stroke(METAL, 6, opacity=al))
            frozen = t < tisnt or t >= PH["safety"] + 99
            for kk in range(2):
                if frozen:
                    a0 = 20.0 + 180 * kk
                    jaw = polys([[tip(C, 0.45, a0 - 14), tip(C, CR * 0.95, a0 - 9), tip(C, CR * 0.95, a0 + 9), tip(C, 0.45, a0 + 14)]],
                                fill_color=METAL, fill_opacity=al, stroke_width=0)
                    g.add(jaw)
            if not frozen:
                rev = ease((t - tisnt) / 0.3)
                g.add(Circle(radius=CR * 0.95).move_to(C).set_fill(METAL, 0.28 * al * rev).set_stroke(width=0))
                g.add(blur(C, CR * 0.9, 18000 * t, 2, 170, METAL, 18, al * rev, 7))
                for rr in (0.7, 1.15, 1.6):
                    g.add(Circle(radius=rr).move_to(C).set_stroke(ROSE, 3, opacity=0.45 * al * rev))
            g.add(Circle(radius=0.42).move_to(C).set_fill(BG, al).set_stroke(METAL, 3, opacity=al))
            return g
        self.gated(shop, s0 + 0.3, w("name", "Aliasing") + 0.3, 0.45, 0.4)
        X = 3.7
        self.text("flickering light", 50, INK, [X, 0.9, 0], w("danger", "flickering"), w("danger", "fifty") - 0.1)
        self.chip("50 turns / s", [X, 1.9, 0], w("danger", "fifty"), PH["safety"] - 0.1, ROSE)
        self.text("looks still", 58, INK, [X, 0.7, 0], w("danger", "barely"), tisnt - 0.05)
        self.text("it isn't", 84, ROSE, [X, 0.5, 0], tisnt, PH["safety"] - 0.1, glow_=True)
        self.text("no flicker", 56, INK, [X, 0.7, 0], w("safety", "avoid"), w("safety", "fun") - 0.1)
        self.text("fun on film", 52, AMBER, [X, 0.9, 0], w("safety", "fun"), PH["name"] - 0.1)
        self.text("not at your fingers", 46, ROSE, [X, 0.0, 0], w("safety", "blade"), PH["name"] - 0.1)
        self.name_card()

    def name_card(self):
        t0, t1 = PH["name"], self.act2[1]
        self.text("aliasing", 120, AMBER, [0, 2.45, 0], w("name", "Aliasing"), t1 - 0.1, glow_=True)
        # fast pretends to be slow: three little wheels (slow, still, backwards)
        tw = [w("name", "slow"), w("name", "still"), w("name", "backwards")]
        rates = (60.0, 0.0, -60.0)
        cs = [np.array([x, -0.35, 0]) for x in (-4.2, 0, 4.2)]
        labels = ("slow", "still", "backwards")

        def trio(t, al):
            g = VGroup()
            fade = 1 - ease((t - (w("name", "rule") - 0.2)) / 0.4)
            for c, tt, rr, lab in zip(cs, tw, rates, labels):
                k = ease((t - tt) / 0.35) * fade * al
                if k <= 0.005:
                    continue
                g.add(Circle(radius=1.1).move_to(c).set_fill(FACE, k).set_stroke(METAL, 4, opacity=k))
                g.add(spokes(c, 1.1, rr * t, 5, INK, 6, k, r1=0.9))
                g.add(glyphs(lab, 34, INK, MONO).move_to(c + np.array([0, -1.5, 0])).set_opacity(k))
            return g
        self.gated(trio, tw[0] - 0.05, w("name", "rule") + 0.3)
        # the rule: at least two photos per gap
        tr = w("name", "rule")
        gc = np.array([-2.8, -2.3, 0])

        def gapfig(t, al):
            g = VGroup()
            R_ = 3.3
            g.add(polys([np.concatenate([[gc], arc_pts(gc, R_, -36, 36, 30)])], fill_color=FACE, fill_opacity=al, stroke_color=METAL,
                        stroke_width=3, stroke_opacity=al))
            g.add(spokes(gc, R_, -36, 1, INK, 7, al, 0.1, 1.0), spokes(gc, R_, 36, 1, INK, 7, al, 0.1, 1.0))
            g.add(glyphs("1 gap", 30, DIM, MONO).move_to(tip(gc, R_ + 0.35, 0)).set_opacity(al))
            for i, ta in enumerate((tr + 0.6, w("name", "two") + 0.1, w("name", "two") + 0.5)):
                k = ease((t - ta) / 0.25)
                p = tip(gc, R_ * 0.8, -36 + 36 * i * 0.98)
                g.add(Dot(p, radius=0.14, color=AMBER).set_opacity(al * k), Dot(p, radius=0.34, color=AMBER).set_opacity(0.16 * al * k))
            return g
        self.gated(gapfig, tr, t1 - 0.1)
        self.text("2 photos per gap", 50, AMBER, [2.6, 0.0, 0], w("name", "two"), t1 - 0.1, glow_=True)
        self.text("at least", 34, DIM, [2.6, 0.7, 0], w("name", "two") - 0.3, t1 - 0.1, font=MONO)
        self.text("or it can't tell", 38, INK, [2.6, -0.8, 0], w("name", "fewer"), t1 - 0.1)

    # ================= the viewfinder (HUD) =================
    def hud_layer(self):
        L, Rr, T, B = -6.75, 6.75, 3.72, -3.72
        s = 0.55
        corners = VGroup(*[polyline(np.array([[x + dx * s, y, 0], [x, y, 0], [x, y + dy * s, 0]]), stroke_color=INK, stroke_width=3,
                                    stroke_opacity=0.55)
                           for x, y, dx, dy in ((L, T, 1, -1), (Rr, T, -1, -1), (L, B, 1, 1), (Rr, B, -1, 1))])
        self.win(self.pin(corners), 0.0, END + 1, 0.3)
        rec = glyphs("REC", 26, INK, MONO).move_to([5.85, 3.3, 0])
        self.win(self.pin(rec), 0.0, END + 1, 0.3)

        def dot(t, al):
            on = (t % 1.0) < 0.6 and t < w("finale", "blinked")
            g = VGroup(Dot([5.32, 3.3, 0], radius=0.09, color=AMBER).set_opacity(al if on else 0.25 * al))
            return self.screen(g)
        self.gated(dot, 0.0, END + 1)
        self.text("24 photos / s", 24, DIM, [5.6, 2.92, 0], 0.0, self.SW["act2"], font=MONO, pin=True)
        self.text("25 photos / s", 24, DIM, [5.6, 2.92, 0], self.SW["act2"], PH["strobe"], font=MONO, pin=True)
        self.text("24 photos / s", 24, DIM, [5.6, 2.92, 0], self.SW["road3"], END + 1, font=MONO, pin=True)
        # the speed of the car (numbers roll, never pop)
        def speedo(t, al):
            _, _, _, v = self.road_at(t)
            g = VGroup(glyphs(f"{v:.0f}", 96, INK, MATH_FONT).move_to([4.3, 1.75, 0]),
                       glyphs("km/h", 30, DIM, MONO).move_to([4.3, 0.95, 0]))
            return g.set_opacity(al)
        self.gated(speedo, w("speedo", "normal"), PH["payoff"] + 0.3, 0.4, 0.4)
        self.chip("5 spokes", [-5.0, 2.2, 0], w("real_car", "five"), w("real_car", "turns") + 1.5)
        self.chip("24 photos / s", [-1.55, 2.2, 0], w("real_car", "photo"), w("real_car", "turns") + 1.5)
        self.chip("1/5 turn per photo", [3.6, 2.2, 0], w("real_car", "fifth"), w("real_car", "turns") - 0.1, AMBER)
        self.chip("about 5 turns / s", [3.6, 2.2, 0], w("real_car", "turns"), PH["speedo"] + 1.0, AMBER)
        for word_, k, lab, col in (("Forwards", 1, "forwards", INK), ("backwards", 1, "backwards", AMBER), ("Slower", 1, "slower", AMBER),
                                   ("Frozen", 1, "frozen", AMBER), ("repeats", 1, "forwards, backwards...", INK), ("Frozen", 2, "frozen again", AMBER)):
            t_in = w("speedo", word_, k)
            nxt = {"Forwards": w("speedo", "backwards"), "backwards": w("speedo", "Slower"), "Slower": w("speedo", "Frozen"),
                   "Frozen": w("speedo", "repeats") if k == 1 else PH["payoff"] - 0.1, "repeats": w("speedo", "Frozen", 2)}[word_]
            self.text(lab, 58 if col == AMBER else 50, col, [-3.6, 2.0, 0], t_in, nxt - 0.05, glow_=col == AMBER)
        # problem: the car or the wheel?
        self.arrows()
        self.text("never backwards", 66, ICE, [-2.4, 2.2, 0], w("payoff", "never"), w("payoff", "camera") - 0.1)
        self.text("bad timing", 66, AMBER, [-2.4, 2.2, 0], w("payoff", "blinks"), PH["act2"] + 0.4, glow_=True)
        self.text("on purpose?", 80, AMBER, [-2.4, 2.2, 0], w("act2", "purpose"), self.T["act2"] + 0.3, glow_=True)
        self.win(self.card(glyphs("The camera blinked.", 82, INK, MATH_FONT).move_to([0, 2.1, 0]), pad=(1.0, 0.5)), w("finale", "blinked") + 0.6, END - 1.2, 0.6)

    def arrows(self):
        """The cold open's contradiction: the car goes this way, the wheel turns that way."""
        t_open = 0.0
        tq = w("problem", "lying")

        def fx(t, al):
            g = VGroup()
            # car arrow (lavender, the truth)
            y = 1.35
            g.add(polyline(np.array([[-1.6, y, 0], [0.9, y, 0]]), stroke_color=ICE, stroke_width=7, stroke_opacity=al))
            g.add(head(np.array([1.15, y, 0]), RIGHT, 0.26, ICE, al))
            # wheel arrow (pink, what the camera shows), curling backwards above the front wheel
            pts = arc_pts(FRONT, RW + 0.32, 50, -50 + 6 * math.sin(3 * t), 24)
            g.add(polyline(pts, stroke_color=AMBER, stroke_width=7, stroke_opacity=al))
            g.add(head(pts[-1], pts[-1] - pts[-3], 0.22, AMBER, al))
            return g
        self.gated(fx, t_open + 0.3, w("problem", "fine") - 0.1)
        self.text("car", 40, ICE, [-0.35, 1.8, 0], tq, w("problem", "fine") - 0.1)
        self.text("wheel", 40, AMBER, [FRONT[0] + 1.35, 0.15, 0], w("problem", "wheel", 2), w("problem", "fine") - 0.1)
        self.text("?", 110, INK, [3.9, 1.6, 0], w("problem", "wheel", 2) + 0.3, w("problem", "road") - 0.1)
        self.text("road: fine", 40, INK, [3.9, 1.9, 0], w("problem", "road"), w("problem", "stand") - 0.1, font=MONO)
        self.text("wheel: fine", 40, INK, [3.9, 1.25, 0], w("problem", "wheel", 3), w("problem", "stand") - 0.1, font=MONO)
        self.text("your eyes: normal", 42, ICE, [3.6, 1.6, 0], w("problem", "stand"), PH["promise"] + 0.3)
        # the promise: a fan that will freeze, a warning that it can hurt
        tf = w("promise", "freeze")
        fc = np.array([4.3, 1.5, 0])

        def tease(t, al):
            g = VGroup(Circle(radius=1.05).move_to(fc).set_fill(FACE, 0.95 * al).set_stroke(METAL, 3, opacity=al))
            if t < tf:
                g.add(blur(fc, 1.0, 900 * t, 3, 80, METAL, 12, al, 6))
            else:
                g.add(spokes(fc, 1.0, 30, 3, METAL, 14, al, 0.2, 0.92))
            if t > w("promise", "dangerous"):
                k = ease((t - w("promise", "dangerous")) / 0.3)
                g.add(Circle(radius=1.2).move_to(fc).set_stroke(ROSE, 5, opacity=al * k))
            return g
        self.gated(tease, w("promise", "Stick"), self.T["stage"] + 0.4)

    # ================= camera =================
    def camera_plan(self):
        self.shot(0.0, FRONT + np.array([0.1, 0.25, 0]), 3.0, dur=0.01)                       # cold open: the impossible wheel
        self.shot(0.1, FRONT + np.array([0.1, 0.2, 0]), 2.7, dur=2.0, rate=rate_functions.ease_out_sine)
        self.shot(2.15, (0, 0), 1.0, dur=0.55)                                                 # snap back: the whole street
        self.shot(w("cold_open", "seen"), (0.4, 0.1), 1.05, dur=3.0, rate=rate_functions.ease_in_out_sine)
        self.shot(w("problem", "lying"), (0.2, 0.3), 1.12, dur=1.2)
        self.wide(w("problem", "stand"), dur=1.4)
        self.hit(w("promise", "freeze"), (4.3, 1.5), AMBER, 0.55, sparks=False, flash=False)
        self.transition(self.T["stage"], dur=0.9, sfx="whoosh")
        sw = self.SW["stage"]
        self.shot(sw, (0, 0), 1.0, dur=0.01)
        self.shot(w("one_spoke", "Watch"), (-0.5, 0.2), 1.08, dur=1.2)
        self.wide(PH["five_spokes"], dur=1.0)
        self.shot(w("five_spokes", "nearest"), (-0.6, 0.25), 1.12, dur=1.0)
        self.wide(PH["guess_one"], dur=0.9)
        self.shot(w("guess_one", "Look"), (-0.7, 0.25), 1.14, dur=1.8, rate=rate_functions.ease_in_out_sine)
        self.hit(w("frozen", "Nothing"), WC, AMBER, 0.9, sparks=False, flash=False)
        self.wide(w("frozen", "Every"), dur=1.2)
        self.shot(w("guess_two", "Which"), (-0.7, 0.25), 1.14, dur=1.6, rate=rate_functions.ease_in_out_sine)
        self.hit(w("backwards", "backwards"), WC, AMBER, 1.0, sparks=False, flash=False)
        self.wide(w("why_eyes", "trick"), dur=1.0)
        self.shot(w("dial", "rule"), (0.5, 0.3), 1.04, dur=1.4)
        self.shot(w("dial", "half"), (0.7, 0.25), 1.08, dur=0.9)
        self.wide(w("dial", "tell"), dur=1.0)
        self.transition(self.T["road2"], dur=0.9, sfx="whoosh")
        self.shot(self.SW["road2"], (0, 0), 1.0, dur=0.01)
        self.shot(w("real_car", "freeze"), (0.2, 0.3), 1.06, dur=1.6)
        self.wide(PH["speedo"], dur=1.0)
        self.hit(w("speedo", "Frozen"), FRONT, AMBER, 0.85, sparks=False, flash=False)
        self.shot(w("speedo", "repeats"), (0.6, 0.3), 1.08, dur=2.5, rate=rate_functions.ease_in_out_sine)
        self.shot(w("payoff", "never"), (-0.3, 0.35), 1.08, dur=1.6)
        self.wide(PH["act2"], dur=1.2)
        self.transition(self.T["act2"], dur=0.9, sfx="whoosh")
        self.shot(self.SW["act2"], (0.6, 0.1), 1.06, dur=0.01)
        self.shot(w("helicopter", "Five"), (0.4, 0.2), 1.0, dur=1.2)
        self.shot(w("guess_three", "creeping"), (0.3, 0.2), 1.1, dur=2.5, rate=rate_functions.ease_in_out_sine)
        self.wide(PH["strobe"], dur=1.0)
        self.shot(w("inspect", "crack"), (0.4, 0.2), 1.1, dur=1.4)
        self.wide(PH["turntable"], dur=1.0)
        self.shot(w("turntable", "still"), (0.4, 0.15), 1.08, dur=1.4)
        self.wide(PH["danger"], dur=1.0)
        self.shot(w("danger", "barely"), (0.2, 0.2), 1.12, dur=2.2, rate=rate_functions.ease_in_out_sine)
        self.hit(w("danger", "isn't"), AC, ROSE, 1.0, sparks=False, flash=False)
        self.wide(PH["safety"], dur=1.2)
        self.shot(w("name", "Aliasing"), (0, 1.0), 1.1, dur=1.2)
        self.wide(w("name", "slow"), dur=1.0)
        self.transition(self.T["road3"], dur=0.9, sfx="whoosh")
        self.shot(self.SW["road3"], (0, 0), 1.0, dur=0.01)
        self.shot(w("finale", "know"), (0.6, -0.1), 1.15, dur=2.0)
        self.shot(w("finale", "camera") - 0.2, (0, 0.6), 1.0, dur=1.2)

    # ================= sound =================
    def sounds(self):
        rl = self.reel
        for tp in rl.pt:
            if self.stage[0] < tp < self.stage[1]:
                self.sfx("click", at=float(tp))
        self.sfx("chime", at=w("frozen", "Nothing"), note="D6")
        self.sfx("thud", at=w("backwards", "backwards"))
        self.sfx("chime", at=w("speedo", "Frozen"), note="G6")
        self.sfx("impact", at=w("danger", "isn't"), big=True)
        self.sfx("chime", at=w("promise", "freeze"), note="D6")
        for k in range(8):
            self.sfx("tick", at=w("flipbook", "every") + 0.045 * 3 * k, note="G6", soft=True)
        t = w("strobe", "Flash", 2)
        while t < PH["inspect"] + 3.0:
            self.sfx("click", at=t)
            t += 0.5
        self.sfx("click", at=w("finale", "blinked"))
        self.sfx("pop", at=w("name", "Aliasing"))
