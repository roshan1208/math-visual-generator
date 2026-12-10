"""Jump into a tunnel through the Earth: 42 minutes, through any straight tunnel (the gravity train).

World: the cut-away Earth seen face-on (the same cut face as the 3D shots), a tunnel through it, the lime traveller
("you"), and the ORBIT CLOCK: an ICE ring around the planet whose lime arc fills with the trip's minutes. Its marker's
shadow on the tunnel is the traveller (revealed in 3D shot B). The right column holds the YOUR WEIGHT gauge; the right
panel holds the insets (cubes, springs, the formula, the London-Paris lens, the timing graph).
3D shots (three/src/shots/gravity_tunnel_*.tsx) replace 0-weightless, everywhere-shrink and finale-end; here those
stretches are bare background, and every 2D stretch fades in/out from the background (dip cuts).
Everything is a pure function of the clock (chunk-safe, peek-able).
"""
from __future__ import annotations

import numpy as np

from base import *

FW, FH = config.frame_width, config.frame_height


def w(sec: str, word: str, k: int = 1) -> float:
    return cue(sec, word, k)


def clip01(x: float) -> float:
    return min(max(x, 0.0), 1.0)


def sm(x: float) -> float:
    return ease(clip01(x))


def mix(a, b, t):
    return interpolate_color(ManimColor(a), ManimColor(b), t)


def V(x, y=0.0):
    return np.array([x, y, 0.0])


E0 = V(-3.1, 0.25)       # Earth centre
RR = 2.75                # Earth radius
RING = RR + 0.2          # orbit-clock ring
TRIP_S = 2531.7          # one way, seconds (pi*sqrt(R/g)); 42:12
TRIP = TRIP_S / 60
PX = 2.85                # right panel centre x
GX = 6.2                 # gauge x
G_Y0, G_H = -1.85, 4.0   # gauge bottom, height (0..120 %)
ROCK_OUT, ROCK_IN = "#232D36", "#4B5965"
SAGE = mix(BG, LIME, 0.35)
WARM = "#FFB13B"


def label(s, size=22, color=INK, bold=False, spacing=0) -> MarkupText:
    txt = f'<span letter_spacing="{spacing}">{s}</span>' if spacing else s
    if bold:
        txt = f"<b>{txt}</b>"
    return MarkupText(txt, font=MONO, font_size=size, color=color)


def serif(s, size=40, color=INK) -> MarkupText:
    return MarkupText(s, font=MATH_FONT, font_size=size, color=color)


def fmt(m: float) -> str:
    s = int(round(max(m, 0.0) * 60))
    return f"{s // 60:02d}:{s % 60:02d}"


def arrow(p0, p1, color, width=4.0, op=1.0, tip=0.17) -> VGroup:
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    d = p1 - p0
    L = float(np.linalg.norm(d))
    if L < 1e-3 or op <= 0.01:
        return VGroup()
    u = d / L
    n = V(-u[1], u[0])
    tip = min(tip, L * 0.6)
    base = p1 - u * tip
    return VGroup(Line(p0, base, stroke_color=color, stroke_width=width, stroke_opacity=op),
                  Polygon(p1, base + n * tip * 0.55, base - n * tip * 0.55, stroke_width=0, fill_color=color, fill_opacity=op))


def traveller(p, a=1.0, s=1.0, color=LIME) -> VGroup:
    g = VGroup()
    if a <= 0.01:
        return g
    for r, o in ((0.40, 0.05), (0.27, 0.09), (0.17, 0.16)):
        g.add(Circle(radius=r * s, stroke_width=0, fill_color=color, fill_opacity=o * a).move_to(p))
    g.add(RoundedRectangle(corner_radius=0.06 * s, width=0.13 * s, height=0.25 * s, stroke_width=0,
                           fill_color=color, fill_opacity=a).move_to(p))
    g.add(Circle(radius=0.028 * s, stroke_width=0, fill_color=WHITE, fill_opacity=0.85 * a).move_to(p + V(-0.02, 0.06) * s))
    return g


def disc(c, r, color, op=1.0, **kw) -> Circle:
    return Circle(radius=r, stroke_width=0, fill_color=color, fill_opacity=op, **kw).move_to(c)


def ring_pts(c, r, a0, a1, n=64) -> np.ndarray:
    a = np.linspace(a0, a1, n)
    return np.stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a), np.zeros(n)], 1)


def poly(pts, color, op=1.0, width=0.0, stroke=None, closed=False) -> VMobject:
    m = VMobject()
    m.set_points_as_corners(pts if not closed else np.vstack([pts, pts[:1]]))
    m.set_fill(color, op if closed else 0)
    m.set_stroke(stroke or color, width, opacity=op if width else 0)
    return m


def earth_static(c=E0, R=RR) -> VGroup:
    """The uniform-rock cut face: a lit radial gradient, faint strata, a crust line and an ICE atmosphere."""
    g = VGroup()
    for rr, o in ((1.13, 0.035), (1.08, 0.06), (1.04, 0.10), (1.015, 0.16)):
        g.add(disc(c, R * rr, ICE, o))
    n = 30
    for i in range(n):
        f = i / (n - 1)
        g.add(disc(c + V(-0.16, 0.18) * R * f, R * (1 - 0.93 * f), mix(ROCK_OUT, ROCK_IN, f ** 1.2)))
    for i in range(1, 9):
        g.add(Circle(radius=R * i / 9, stroke_color=INK, stroke_width=1.2, stroke_opacity=0.045).move_to(c))
    g.add(Circle(radius=R * 0.995, stroke_color=SAGE, stroke_width=5, stroke_opacity=0.9).move_to(c))
    g.add(Circle(radius=R, stroke_color=mix(ICE, INK, 0.3), stroke_width=1.6, stroke_opacity=0.8).move_to(c))
    return g


# ---------- real Earth: a PREM-like gravity profile (verify.py: 38.1 min, +9 % at the core boundary) ----------
RC = 0.546
G_CMB = 10.68 / 9.82


def g_real(f: float) -> float:
    f = abs(f)
    return 1 + (G_CMB - 1) * (1 - f) / (1 - RC) if f >= RC else G_CMB * f / RC


def _real_table():
    R, g0 = 6.371e6, 9.82
    x, v, t, dt = R, 0.0, 0.0, 0.5
    ts, xs = [0.0], [1.0]
    while x > 0:
        a = -g0 * g_real(x / R)
        v += a * dt
        x += v * dt
        t += dt
        ts.append(t)
        xs.append(x / R)
    ts, xs = np.array(ts), np.array(xs)
    T = ts[-1]
    return np.concatenate([ts, 2 * T - ts[::-1][1:]]) / 60, np.concatenate([xs, -xs[::-1][1:]]), 2 * T / 60


RT_M, RT_X, REAL_TRIP = _real_table()


M_CMB = float(np.interp(-RC, -RT_X[: len(RT_X) // 2 + 1], RT_M[: len(RT_X) // 2 + 1]))


def real_x(m: float) -> float:
    return float(np.interp(m, RT_M, RT_X))


def uni_x(m: float) -> float:
    return math.cos(math.pi * clip01(m / TRIP))


class GravityTunnel(BaseScene):
    def construct(self):
        self.init_stage()
        self.times()
        self.build_world()
        self.build_gauge()
        self.build_weightless()
        self.build_shell_half()
        self.build_spring_formula()
        self.build_attack()
        self.build_lens()
        self.build_graph()
        self.build_shrink()
        self.build_core()
        self.build_caveats()
        self.camera_plan()
        self.run_to(END - 0.02)
        self.finish_stage()

    # ================= timing =================
    def times(self):
        self.A1 = PH["weightless"]
        self.B0, self.B1 = PH["everywhere"], PH["shrink"]
        self.D0 = PH["finale"]
        self.M1 = (self.A1, self.B0)
        self.M2 = (self.B1, self.D0)
        # formula: sped-up swings that end back at the top on "Put", then one clean timed trip
        self.osc0 = w("formula", "You") + 0.2
        self.put = w("formula", "Put")
        self.osc_P = (self.put - self.osc0) / 3
        self.f_trip = (self.put + 0.3, w("formula", "forty-two"))
        self.e_trip = (w("attack", "pops") - 0.2, w("attack", "beside") + 0.5)
        self.p_trip = (w("paris", "go") + 0.1, w("paris", "Forty-two"))
        self.c_trip = (w("shrink", "so", 1) + 0.0, w("shrink", "Forty-two"))
        self.mo_trip = (w("shrink", "Through") - 0.2, w("shrink", "fifty-four") + 0.25)
        self.r_fall = (w("real", "fall"), w("real", "sooner") - 0.2)       # surface -> centre
        self.r_rest = (self.r_fall[1], w("real", "minutes"))               # centre -> far side
        self.t_again = w("paris", "Again")
        self.t_not = w("turn", "Not")
        self.t_38 = w("real", "minutes")

    def in_M(self, t) -> bool:
        return self.M1[0] <= t < self.M1[1] or self.M2[0] <= t < self.M2[1]

    def zr(self, fn, z):
        m = redraw(lambda: fn().set_z_index(z))
        m.set_z_index(z)
        self.add(m)
        return m

    # ================= the world =================
    def earth_scale(self, t) -> float:
        a = w("shrink", "Shrink") - 0.1
        b = w("turn", "So") - 0.6
        k = sm((t - a) / 1.6) * (1 - sm((t - b) / 1.4))
        return 1 + (0.13 - 1) * k

    def build_world(self):
        for (a, b) in (self.M1, self.M2):
            e = earth_static()
            last = [1.0]

            def scl(m, last=last):
                s = self.earth_scale(self.t())
                if abs(s - last[0]) > 1e-4:
                    m.scale(s / last[0], about_point=E0)
                    last[0] = s

            e.add_updater(scl)
            e.set_z_index(0)
            self.win(e, a, b, fade=0.5)
            ring = VGroup(Circle(radius=RING, stroke_color=ICE, stroke_width=1.6, stroke_opacity=0.45).move_to(E0))
            for k in range(24):
                ang = PI / 2 - k * TAU / 24
                u = V(math.cos(ang), math.sin(ang))
                L = 0.13 if k % 6 == 0 else 0.06
                ring.add(Line(E0 + u * RING, E0 + u * (RING + L), stroke_color=ICE, stroke_width=1.6, stroke_opacity=0.5))
            ring.set_z_index(1)
            self.win(ring, a, b if (a, b) == self.M1 else w("shrink", "Shrink") - 0.1, fade=0.5)
            if (a, b) == self.M2:
                ring2 = ring.copy().clear_updaters()
                self.win(ring2, w("turn", "So") + 0.4, b, fade=0.6)
        self.zr(self.world_fx, 2)
        self.zr(self.trav_fx, 8)
        # honest corner notes
        for txt, a, b in (("TIME SPED UP", self.osc0, self.f_trip[1] + 1.0),
                          ("TIME SPED UP", self.e_trip[0] - 0.3, self.e_trip[1] + 0.8),
                          ("DEPTH EXAGGERATED", w("paris", "barely"), w("slope", "spring") - 0.2),
                          ("SIZES NOT TO SCALE", w("shrink", "Shrink"), w("turn", "So")),
                          ("TIME SPED UP", self.r_fall[0], self.t_38 + 1.0)):
            n = label(txt, 15, DIM, spacing=2).move_to(V(FW / 2 - 1.35, FH / 2 - 0.32))
            self.win(self.pin(n), a, b, fade=0.3)

    def tunnel_on(self, t) -> float:
        if not self.in_M(t):
            return 0.0
        a1 = gate(t, self.M1[0], self.M1[0] + 0.5, w("paris", "Forget"), w("paris", "Forget") + 0.6)
        a2 = gate(t, w("slope", "spring") - 0.3, w("slope", "spring") + 0.3, self.B0 - 0.5, self.B0)
        a3 = gate(t, self.M2[0], self.M2[0] + 0.5, self.D0 - 0.5, self.D0)
        return max(a1, a2 * 0.0, a3)

    def world_fx(self):
        t = self.t()
        g = VGroup()
        a = self.tunnel_on(t)
        if a <= 0:
            return g
        s = self.earth_scale(t)
        top, bot = E0 + V(0, RR * s), E0 - V(0, RR * s)
        act = self.trip_active(t)
        g.add(Line(top, bot, stroke_color=BG, stroke_width=9 * max(s, 0.3), stroke_opacity=0.85 * a))
        g.add(Line(top, bot, stroke_color=INK, stroke_width=2.2, stroke_opacity=0.55 * a))
        if act > 0:
            g.add(Line(top, bot, stroke_color=LIME, stroke_width=10, stroke_opacity=0.10 * act * a))
            g.add(Line(top, bot, stroke_color=LIME, stroke_width=2.4, stroke_opacity=0.45 * act * a))
        # orbit clock: elapsed arc + marker
        m = self.clock_m(t)
        if m is not None and s > 0.9:
            frac = (m / TRIP) % 2.0 if m > TRIP * 1.001 and self.clock_loops(t) else min(m / TRIP, 1.0)
            ang = PI / 2 - PI * frac
            if frac > 0.002:
                pts = ring_pts(E0, RING, PI / 2, ang, max(4, int(80 * frac)))
                g.add(poly(pts, LIME, 0.18 * a, 9), poly(pts, LIME, 0.9 * a, 3))
            mk = E0 + RING * V(math.cos(ang), math.sin(ang))
            g.add(disc(mk, 0.13, ICE, 0.18 * a), disc(mk, 0.065, ICE, a))
        return g

    def clock_loops(self, t) -> bool:
        return self.osc0 <= t < self.put

    def trip_active(self, t) -> float:
        for a, b in (self.f_trip, self.e_trip, self.r_fall, self.r_rest):
            if a - 0.3 <= t <= b + 0.6:
                return gate(t, a - 0.3, a, b, b + 0.6)
        if self.osc0 <= t < self.put:
            return 0.7
        return 0.0

    def clock_m(self, t):
        """Story minutes on the orbit clock (None = ring idle)."""
        if self.osc0 <= t < self.put:
            return (t - self.osc0) / (self.osc_P / 2) * TRIP
        for a, b in (self.f_trip, self.e_trip):
            if a - 0.5 <= t <= b + 2.0:
                return TRIP * clip01((t - a) / (b - a))
        if self.r_fall[0] - 0.5 <= t <= self.r_rest[1] + 2.0:
            return self.real_m(t) * TRIP / REAL_TRIP
        return None

    def real_m(self, t) -> float:
        (a, b), (c, d) = self.r_fall, self.r_rest
        tc = w("real", "core", 2)
        if t < tc:
            return M_CMB * clip01((t - a) / (tc - a))
        if t < b:
            return M_CMB + (REAL_TRIP / 2 - M_CMB) * clip01((t - tc) / (b - tc))
        return REAL_TRIP / 2 * (1 + clip01((t - c) / (d - c)))

    def trav_r(self, t):
        """Traveller position on the main tunnel (fraction of R, + = up) and opacity."""
        if not self.in_M(t):
            return 0.0, 0.0
        if t < w("shell", "Picture"):
            return 0.0, gate(t, self.A1, self.A1 + 0.5, 1e9, 1e9 + 1)
        if t < w("half", "zero") - 0.2:
            return 0.5 * sm((t - w("shell", "Picture")) / 1.3), 1.0
        if t < self.osc0:
            return 0.5 * (1 - sm((t - (w("half", "zero") - 0.2)) / 0.9)), 1.0
        if t < self.put:
            return math.cos(TAU * (t - self.osc0) / self.osc_P), 1.0
        if t < w("attack", "Send") - 0.4:
            a, b = self.f_trip
            if t < a:
                return 1.0, 1.0
            return uni_x(TRIP * clip01((t - a) / (b - a))), 1.0 - sm((t - (w("attack", "rule") + 0.4)) / 0.5)
        if t < w("paris", "Test"):
            a, b = self.e_trip
            r = 0.9 if t < a else 0.9 * uni_x(TRIP * clip01((t - a) / (b - a)))
            return r, gate(t, w("attack", "Send") - 0.4, w("attack", "Send"), w("paris", "Test") - 0.6, w("paris", "Test"))
        if t < self.M2[0]:
            return 0.0, 0.0
        if t < w("real", "So"):
            return 0.0, 0.0
        m = self.real_m(t)
        return real_x(m), gate(t, w("real", "So"), w("real", "So") + 0.4, self.t_38 + 4.5, self.t_38 + 5.1)

    def trav_fx(self):
        t = self.t()
        r, a = self.trav_r(t)
        g = VGroup()
        if a <= 0.01:
            return g
        p = E0 + V(0, r * RR)
        # motion trail while moving fast
        r2, _ = self.trav_r(t - 0.08)
        if abs(r2 - r) > 0.01:
            q = E0 + V(0, r2 * RR)
            g.add(Line(q, p, stroke_color=LIME, stroke_width=7, stroke_opacity=0.25 * a))
        g.add(traveller(p, a))
        return g

    # ================= weight gauge =================
    def weight(self, t):
        """(value 0..1.2 or None for '?', opacity)."""
        a1 = gate(t, w("weightless", "weigh") - 0.3, w("weightless", "weigh"), w("shell", "Picture") - 0.3, w("shell", "Picture") + 0.2)
        if a1 > 0:
            return 0.0, a1
        h0 = w("half", "How") - 0.2
        a2 = gate(t, h0, h0 + 0.4, w("spring", "secret") - 0.3, w("spring", "secret") + 0.2)
        if a2 > 0:
            if t < w("half", "half", 2) - 0.1:
                return None, a2
            v = 0.5 * sm((t - (w("half", "half", 2) - 0.1)) / 0.9)
            v = v * (1 - sm((t - (w("half", "zero") - 0.2)) / 0.9))
            return v, a2
        a3 = gate(t, w("real", "So") - 0.3, w("real", "So") + 0.1, w("real", "trip") - 0.75, w("real", "trip") - 0.4)
        if a3 > 0:
            r, _ = self.trav_r(t)
            return g_real(r), a3
        return None, 0.0

    def build_gauge(self):
        bar = RoundedRectangle(corner_radius=0.16, width=0.36, height=G_H, stroke_color=INK, stroke_width=1.5,
                               stroke_opacity=0.35, fill_color=mix(BG, INK, 0.06), fill_opacity=0.9)
        bar.move_to(V(GX, G_Y0 + G_H / 2))
        y100 = G_Y0 + G_H / 1.2
        tick = Line(V(GX - 0.3, y100), V(GX + 0.3, y100), stroke_color=INK, stroke_width=1.5, stroke_opacity=0.5)
        t100 = label("100%", 15, DIM).next_to(tick, LEFT, buff=0.08)
        title = VGroup(label("YOUR", 17, DIM, spacing=2), label("WEIGHT", 17, DIM, spacing=2)).arrange(DOWN, buff=0.08)
        title.move_to(V(GX, G_Y0 + G_H + 0.42))
        self.gauge_static = VGroup(bar, tick, t100, title)
        for a, b in ((w("weightless", "weigh") - 0.3, w("shell", "Picture") + 0.2),
                     (w("half", "How") - 0.2, w("spring", "secret") + 0.2),
                     (w("real", "So") - 0.3, w("real", "trip") - 0.4)):
            self.win(self.gauge_static.copy().set_z_index(5), a, b, fade=0.35)

        def fx():
            t = self.t()
            v, a = self.weight(t)
            g = VGroup()
            if a <= 0.01:
                return g
            if v is None:
                g.add(glyphs("?", 40, AMBER if False else LIME).move_to(V(GX, G_Y0 - 0.42)).set_opacity(a))
                return g
            h = max(G_H * v / 1.2, 0.001)
            col = ROSE if v > 1.0005 else LIME
            fill = RoundedRectangle(corner_radius=min(0.13, h / 2), width=0.26, height=h, stroke_width=0,
                                    fill_color=col, fill_opacity=0.9 * a).move_to(V(GX, G_Y0 + 0.02 + h / 2))
            g.add(fill, fill.copy().set_fill(opacity=0.15 * a).scale([1.9, 1.0, 1]))
            g.add(glyphs(f"{int(round(v * 100))}%", 30, col).move_to(V(GX, G_Y0 - 0.42)).set_opacity(a))
            return g

        self.zr(fx, 6)

    # ================= weightless =================
    def build_weightless(self):
        q = serif("?", 120, LIME).move_to(E0 + V(0.55, 0.75))
        self.win(VGroup(glow(q, LIME, 0.3, 0.25), q).set_z_index(9), w("weightless", "Why") - 0.1, w("weightless", "You're") + 0.4, fade=0.4)
        t_arr = w("weightless", "surrounded")
        t_cancel = w("weightless", "weigh")

        def fx():
            t = self.t()
            g = VGroup()
            a = gate(t, t_arr - 0.2, t_arr + 0.2, w("shell", "Picture") - 0.2, w("shell", "Picture") + 0.3)
            if a <= 0:
                return g
            n = 16
            for k in range(n):
                ang = TAU * k / n + 0.12
                grow = sm((t - t_arr - 0.06 * k) / 0.5)
                shrink = 1 - 0.75 * sm((t - t_cancel) / 0.7)
                L = 1.55 * grow * shrink
                u = V(math.cos(ang), math.sin(ang))
                g.add(arrow(E0 + u * 0.28, E0 + u * (0.28 + L), ICE, 3.5, 0.85 * a * grow, 0.15))
            ca = sm((t - t_cancel - 0.4) / 0.5) * a
            if ca > 0:
                g.add(glyphs("NET PULL = 0", 26, LIME).move_to(E0 + V(0, -0.85)).set_opacity(ca))
            return g

        self.zr(fx, 7)
        # the mass counter: digits race in, group by group
        t0, t1 = w("weightless", "six") - 0.1, w("weightless", "kilograms") + 0.1

        def mass_fx():
            t = self.t()
            a = gate(t, t0 - 0.2, t0, w("shell", "Picture") - 0.3, w("shell", "Picture"))
            g = VGroup()
            if a <= 0:
                return g
            k = int(round(8 * clip01((t - t0) / (t1 - t0))))
            s = "6" + ",000" * k
            g.add(glyphs(s, 27, INK).move_to(V(PX - 0.45, 1.2)).set_opacity(a))
            g.add(glyphs("KILOGRAMS OF ROCK", 20, DIM).move_to(V(PX - 0.45, 0.7)).set_opacity(a * sm((t - t1) / 0.4)))
            return g

        self.zr(mass_fx, 6)

    # ================= shell + half =================
    def build_shell_half(self):
        T = E0 + V(0, 0.5 * RR)
        t_ball, t_shell = w("shell", "Rock"), w("shell", "thick")
        t_end = w("spring", "secret")
        inner = Circle(radius=RR / 2, stroke_color=LIME, stroke_width=2.5, stroke_opacity=0.8,
                       fill_color=LIME, fill_opacity=0.10).move_to(E0)
        self.win(inner.set_z_index(3), t_ball - 0.1, t_end, fade=0.5)
        shell = Annulus(inner_radius=RR / 2, outer_radius=RR, fill_color=ICE, fill_opacity=0.13, stroke_width=0).move_to(E0)
        self.win(shell.set_z_index(3), t_shell - 0.1, w("half", "only") + 0.4, fade=0.5)
        ghost = DashedVMobject(Circle(radius=RR / 2, stroke_color=INK, stroke_width=1.5, stroke_opacity=0.35).move_to(E0), 60)
        tug = w("shell", "tug")
        near, far = w("shell", "close"), w("shell", "far", 1)
        bal = w("shell", "balance")
        newton = w("shell", "Newton")

        def fx():
            t = self.t()
            g = VGroup()
            a = gate(t, tug - 0.2, tug + 0.3, w("half", "only") - 0.1, w("half", "only") + 0.4)
            if a <= 0:
                return g
            # every-side pulls: thin rays from you to the shell, sweeping
            ra = a * (1 - 0.65 * sm((t - near) / 0.6))
            for k in range(20):
                ang = TAU * k / 20 + 0.25 * (t - tug)
                u = V(math.cos(ang), math.sin(ang))
                # distance to the outer circle along u from T
                b = np.dot(T - E0, u)
                d = -b + math.sqrt(b * b - (np.dot(T - E0, T - E0) - RR * RR))
                L = min(0.75, 0.35 + 0.3 / max(d, 0.4))
                g.add(arrow(T + u * 0.25, T + u * (0.25 + L * sm((t - tug - 0.03 * k) / 0.4)), ICE, 2.2, 0.55 * ra, 0.11))
            # the double cone: a near patch (small, strong) vs a far patch (big, weak)
            ca = sm((t - near + 0.2) / 0.5) * a
            if ca > 0:
                spin = 0.6 * sm((t - w("shell", "Nobody")) / 1.8)
                axis = PI / 2 + spin * PI
                half = 0.26
                for sgn, t_on, col in ((1, near, LIME), (-1, far, ICE)):
                    on = sm((t - t_on + 0.1) / 0.5) * ca
                    if on <= 0:
                        continue
                    pts_patch = []
                    for j in range(25):
                        ang = axis + (PI if sgn < 0 else 0) + (j / 24 - 0.5) * 2 * half
                        u = V(math.cos(ang), math.sin(ang))
                        b = np.dot(T - E0, u)
                        d = -b + math.sqrt(b * b - (np.dot(T - E0, T - E0) - RR * RR))
                        pts_patch.append(T + u * d)
                    pts_patch = np.array(pts_patch)
                    wedge = np.vstack([T[None], pts_patch])
                    g.add(poly(wedge, col, 0.13 * on, closed=True))
                    g.add(poly(pts_patch, col, 0.95 * on, 7))
                    mid = pts_patch[12]
                    u = (mid - T) / np.linalg.norm(mid - T)
                    eq = sm((t - bal) / 0.6)
                    if sgn > 0:
                        L = 1.15 - 0.0 * eq
                        g.add(arrow(T + u * 0.22, T + u * (0.22 + L), LIME, 7, on, 0.24))
                    else:
                        n = V(-u[1], u[0])
                        for k in range(-2, 3):
                            L = 0.23 + (1.15 - 0.23) * eq / 1.0 if k == 0 else 0.23 * (1 - eq)
                            if k == 0:
                                g.add(arrow(T + u * 0.22, T + u * (0.22 + max(L, 0.23)), ICE, 7 if eq > 0.5 else 2.5, on, 0.24 if eq > 0.5 else 0.12))
                            elif L > 0.02:
                                g.add(arrow(T + u * 0.22 + n * 0.12 * k, T + u * (0.22 + L) + n * 0.12 * k, ICE, 2.5, on, 0.12))
            return g

        self.zr(fx, 7)
        # captions of the two patches (pinned to screen positions next to the Earth)
        tag1 = VGroup(label("STRONG PULL", 19, LIME, True, 1), label("very little rock", 17, DIM)).arrange(DOWN, buff=0.06)
        tag2 = VGroup(label("WEAK PULL", 19, ICE, True, 1), label("far more rock", 17, DIM)).arrange(DOWN, buff=0.06)
        tag1.move_to(V(1.5, 2.6))
        tag2.move_to(V(1.5, -1.9))
        self.win(tag1.set_z_index(9), near, w("half", "only"), fade=0.4)
        self.win(tag2.set_z_index(9), far, w("half", "only"), fade=0.4)
        bt = serif("They balance.", 50, INK).move_to(V(2.35, 0.6))
        self.win(bt.set_z_index(9), bal, w("half", "only"), fade=0.4)
        nc = self.card(VGroup(label("SHELL THEOREM", 18, DIM, spacing=2), serif("Isaac Newton, 1687", 30, INK)).arrange(DOWN, buff=0.1))
        nc.move_to(V(2.35, -0.55))
        self.win(nc.set_z_index(9), newton - 0.1, w("half", "How") - 0.3, fade=0.4)
        # half: ghost shell outline, radius bars, cubes, 2x closer, 1/8 x 4 = 1/2
        self.win(ghost.set_z_index(3), w("half", "only") + 0.2, t_end, fade=0.5)
        t_wide, t_8 = w("half", "half"), w("half", "eighth", 1)
        t_close, t_4 = w("half", "twice"), w("half", "four", 1)
        t_eq, t_halfw = w("half", "eighth", 2), w("half", "half", 2)
        yb = E0[1] - RR - 0.0
        bar1 = VGroup(Line(E0 + V(0, 0), E0 + V(-RR, 0), stroke_color=INK, stroke_width=2, stroke_opacity=0.5),
                      label("1", 22, DIM).move_to(E0 + V(-RR * 0.75, 0.22)))
        bar2 = VGroup(Line(E0, E0 + V(-RR / 2, 0), stroke_color=LIME, stroke_width=5),
                      label("½", 26, LIME, True).move_to(E0 + V(-RR * 0.25, 0.25)))
        self.win(bar1.set_z_index(6), t_wide - 0.2, t_eq, fade=0.4)
        self.win(bar2.set_z_index(6), t_wide, t_eq, fade=0.4)
        cubes = self.cube_stack(V(PX - 0.7, 1.35), 0.62)
        self.win(cubes.set_z_index(6), t_8 - 0.6, t_eq - 0.1, fade=0.5)
        ct = VGroup(label("HALF AS WIDE", 19, DIM, spacing=1), serif("1/8 of the rock", 36, LIME)).arrange(DOWN, buff=0.1)
        ct.move_to(V(PX - 0.7, -0.2))
        self.win(ct.set_z_index(6), t_8 - 0.1, t_eq - 0.1, fade=0.4)
        cl = VGroup(label("TWICE AS CLOSE", 19, DIM, spacing=1), serif("4× the pull", 36, ICE)).arrange(DOWN, buff=0.1)
        cl.move_to(V(PX - 0.7, -1.45))
        self.win(cl.set_z_index(6), t_4 - 0.4, t_eq - 0.1, fade=0.4)
        d_arr = VGroup(DoubleArrow(E0 + V(0.3, 0.05), E0 + V(0.3, RR / 2 - 0.15), buff=0, stroke_width=3, color=ICE,
                                   tip_length=0.15, max_tip_length_to_length_ratio=0.2))
        self.win(d_arr.set_z_index(6), t_close - 0.1, t_eq - 0.1, fade=0.4)
        eq = serif("1/8 × 4 = <span foreground='%s'>½</span>" % LIME, 64, INK).move_to(V(PX - 0.5, 0.55))
        self.win(VGroup(glow(eq, LIME, 0.25, 0.12), eq).set_z_index(7), t_eq - 0.1, t_end, fade=0.4)
        hw = label("HALF YOUR WEIGHT", 22, LIME, True, 2).move_to(V(PX - 0.5, -0.45))
        self.win(hw.set_z_index(7), t_halfw - 0.1, t_end, fade=0.4)

    def cube_stack(self, c, s) -> VGroup:
        """2x2x2 cubes in a light isometric view; the front-top cube is lime (one eighth)."""
        g = VGroup()
        ex, ey, ez = V(0.87 * s, -0.5 * s), V(-0.87 * s, -0.5 * s), V(0, s)
        cubes = [(i, j, k) for k in range(2) for j in range(2) for i in range(2)]
        cubes.sort(key=lambda q: (q[0] + q[1], q[2]))
        gap = 1.12
        for i, j, k in cubes:
            o = c + (ex * (i - 1) + ey * (j - 1) + ez * (k - 1)) * gap
            hi = (i, j, k) == (1, 1, 1)
            base = LIME if hi else mix(ROCK_IN, INK, 0.15)
            top = [o + ez, o + ez + ex, o + ez + ex + ey, o + ez + ey]
            left = [o + ex, o + ex + ey, o + ex + ey + ez, o + ex + ez]
            right = [o + ey, o + ey + ex, o + ey + ex + ez, o + ey + ez]
            for face, f in ((left, 0.55), (right, 0.75), (top, 1.0)):
                col = mix(BG, base, f if hi else f * 0.9)
                g.add(Polygon(*face, fill_color=col, fill_opacity=1, stroke_color=BG, stroke_width=2))
        return g

    # ================= spring + formula =================
    def build_spring_formula(self):
        t_comb, t_twice = w("spring", "grows"), w("spring", "Twice")
        t_end = w("formula", "You") - 0.2

        def comb():
            t = self.t()
            g = VGroup()
            a = gate(t, t_comb - 0.2, t_comb + 0.2, t_end, t_end + 0.5)
            if a <= 0:
                return g
            for k, r in enumerate((1.0, 0.75, 0.5, 0.25, -0.25, -0.5, -0.75, -1.0)):
                on = sm((t - t_comb - 0.12 * k) / 0.45) * a
                p = E0 + V(0.55, r * RR * 0.94)
                L = 0.85 * abs(r) * RR * 0.94 * 0.42
                hl = sm((t - t_twice) / 0.4) if abs(r) in (0.5, 1.0) and r > 0 else 0
                col = mix(ICE, LIME, hl)
                g.add(arrow(p, p - V(0, math.copysign(L, r)), col, 4.5 + 3 * hl, on, 0.17))
            for r, s, tt in ((0.5, "1×", t_twice), (1.0, "2×", w("spring", "twice", 2))):
                on = sm((t - tt) / 0.35) * a
                if on > 0:
                    g.add(glyphs(s, 28, LIME).move_to(E0 + V(1.15, r * RR * 0.94 - 0.2)).set_opacity(on))
            return g

        self.zr(comb, 7)
        # the springs inset
        t_in, t_a, t_b = w("spring", "That's"), w("spring", "little"), w("spring", "lot")
        t_go, t_same = w("spring", "go"), w("spring", "same")
        t_out = w("formula", "You") + 0.2
        P = 1.9
        bar_y, rest = 2.95, 1.95
        xs = (PX - 1.0, PX + 1.0)
        amp = (0.38, 1.25)

        def springs():
            t = self.t()
            g = VGroup()
            a = gate(t, t_in - 0.3, t_in + 0.2, t_out, t_out + 0.5)
            if a <= 0:
                return g
            g.add(Line(V(PX - 2.1, bar_y), V(PX + 2.1, bar_y), stroke_color=INK, stroke_width=5, stroke_opacity=0.6 * a))
            for i in range(14):
                x = PX - 2.0 + i * 0.3
                g.add(Line(V(x, bar_y), V(x + 0.18, bar_y + 0.18), stroke_color=INK, stroke_width=1.5, stroke_opacity=0.35 * a))
            tops = 0
            for i, (x, A, col) in enumerate(zip(xs, amp, (ICE, LIME))):
                pull = sm((t - (t_a if i == 0 else t_b) + 0.1) / 0.6)
                if t < t_go:
                    s = A * pull
                else:
                    s = A * math.cos(TAU * (t - t_go) / P)
                yw = bar_y - rest - s
                # coil
                n = 12
                ys = np.linspace(bar_y, yw + 0.22, n * 2 + 1)
                pts = np.array([[x + (0.16 if j % 2 else -0.16) * (0 < j < 2 * n), y, 0] for j, y in enumerate(ys)])
                g.add(poly(pts, INK, 0.75 * a, 2.5))
                box = RoundedRectangle(corner_radius=0.06, width=0.5, height=0.42, stroke_width=0, fill_color=col,
                                       fill_opacity=0.95 * a).move_to(V(x, yw))
                g.add(box.copy().set_fill(opacity=0.12 * a).scale(1.5), box)
                if t > t_go and (t - t_go) % P < 0.35:
                    tops += 1
                    k = ((t - t_go) % P) / 0.35
                    g.add(Circle(radius=0.3 + 0.5 * k, stroke_color=col, stroke_width=3 * (1 - k), stroke_opacity=a * (1 - k)).move_to(V(x, bar_y - rest - A)))
            for x, txt, tt in ((xs[0], "a little", t_a), (xs[1], "a lot", t_b)):
                on = sm((t - tt) / 0.3) * a * (1 - sm((t - t_go - 1.0) / 0.4))
                if on > 0:
                    g.add(glyphs(txt, 20, DIM, MATH_FONT).move_to(V(x, bar_y - rest - 1.25 - 0.55)).set_opacity(on))
            sa = sm((t - t_same + 0.1) / 0.4) * a
            if sa > 0:
                g.add(glyphs("SAME TIME", 28, LIME).move_to(V(PX, -1.95)).set_opacity(sa))
            return g

        self.zr(springs, 7)
        # formula: the coil from the centre to you, R and g, the card
        t_R, t_g = w("formula", "big"), w("formula", "hard")
        t_card = w("formula", "depends")
        t_42 = w("formula", "forty-two")
        t_off = w("attack", "rule") + 0.2

        def coil():
            t = self.t()
            g = VGroup()
            a = gate(t, self.osc0 - 0.3, self.osc0, self.put - 0.2, self.put + 0.2)
            if a > 0:
                r, _ = self.trav_r(t)
                top = E0 + V(0, r * RR)
                n = 14
                ys = np.linspace(E0[1], top[1], 2 * n + 1)
                pts = np.array([[E0[0] + (0.13 if j % 2 else -0.13) * (0 < j < 2 * n), y, 0] for j, y in enumerate(ys)])
                g.add(poly(pts, ICE, 0.8 * a, 2.2))
            ra = gate(t, t_R - 0.2, t_R + 0.3, t_off, t_off + 0.4)
            if ra > 0:
                g.add(Line(E0, E0 + V(RR, 0), stroke_color=INK, stroke_width=3, stroke_opacity=0.8 * ra))
                g.add(glyphs("R = 6,371 km", 22, INK).move_to(E0 + V(RR * 0.5, 0.25)).set_opacity(ra))
            ga = gate(t, t_g - 0.2, t_g + 0.3, t_off, t_off + 0.4)
            if ga > 0:
                p = E0 + V(-0.75, RR + 0.55)
                g.add(arrow(p, p - V(0, 0.6), ICE, 5, ga, 0.18))
                g.add(glyphs("g = 9.8 m/s²", 22, ICE).next_to(p - V(0, 0.3), LEFT, buff=0.15).set_opacity(ga))
            ta = gate(t, self.f_trip[0] - 0.2, self.f_trip[0], t_off, t_off + 0.4)
            if ta > 0:
                m = TRIP * clip01((t - self.f_trip[0]) / (self.f_trip[1] - self.f_trip[0]))
                g.add(glyphs(fmt(m), 46, LIME).move_to(V(-0.45, 3.35)).set_opacity(ta))
            return g

        self.zr(coil, 6)
        f1 = serif("one trip  =  π √( R ÷ g )", 36, INK)
        f2 = serif("≈ <span foreground='%s'>42 minutes</span>" % LIME, 52, INK)
        card = self.card(VGroup(label("THE TIME DEPENDS ONLY ON", 17, DIM, spacing=2), f1).arrange(DOWN, buff=0.22))
        card.move_to(V(PX + 0.45, 1.3))
        self.win(card.set_z_index(7), t_card - 0.1, t_off, fade=0.4)
        f2.move_to(V(PX + 0.45, -0.1))
        self.win(VGroup(glow(f2, LIME, 0.25, 0.12), f2).set_z_index(7), t_42 - 0.05, t_off, fade=0.35)

    # ================= attack: the elephant, the hammer and the feather =================
    def elephant(self, c, s=1.0, col="#A7B2BB") -> VGroup:
        g = VGroup()
        body = Ellipse(width=0.62 * s, height=0.4 * s, stroke_width=0, fill_color=col, fill_opacity=1).move_to(c)
        head = Circle(radius=0.16 * s, stroke_width=0, fill_color=col, fill_opacity=1).move_to(c + V(0.33, 0.1) * s)
        ear = Ellipse(width=0.17 * s, height=0.24 * s, stroke_width=0, fill_color=mix(col, BG, 0.25), fill_opacity=1).move_to(c + V(0.27, 0.1) * s)
        trunk = Arc(radius=0.14 * s, start_angle=PI / 2, angle=-PI * 0.9, stroke_color=col, stroke_width=9 * s).move_to(c + V(0.5, -0.05) * s)
        legs = VGroup(*[RoundedRectangle(corner_radius=0.03, width=0.1 * s, height=0.2 * s, stroke_width=0, fill_color=col,
                                         fill_opacity=1).move_to(c + V(dx, -0.2) * s) for dx in (-0.2, -0.07, 0.08, 0.2)])
        eye = Circle(radius=0.018 * s, stroke_width=0, fill_color=BG, fill_opacity=1).move_to(c + V(0.38, 0.15) * s)
        g.add(legs, body, trunk, head, ear, eye)
        return g

    def build_attack(self):
        t_test, t_send = w("attack", "Test"), w("attack", "Send")
        t_pull, t_hard, t_cancel = w("attack", "bigger"), w("attack", "harder"), w("attack", "cancel")
        t_ham, t_land = w("attack", "hammer"), w("attack", "landed")
        t_out = w("paris", "Test") - 0.2
        dx = 0.42
        stamp_specs = ((t_test, "TEST 1", w("paris", "Test") - 0.3), (w("paris", "Test"), "TEST 2", w("slope", "spring") - 0.3),
                       (w("shrink", "Test"), "TEST 3", w("turn", "So") - 0.2))
        for t0, txt, t1 in stamp_specs:
            st = self.card(label(txt, 26, LIME, True, 4), pad=(0.6, 0.3)).move_to(V(PX, 3.35))
            self.win(self.pin(st.set_z_index(9)), t0 - 0.1, t1, fade=0.3)
        el = self.elephant(ORIGIN, 0.85)

        def el_pos(t):
            a, b = self.e_trip
            r = 0.9 if t < a else 0.9 * uni_x(TRIP * clip01((t - a) / (b - a)))
            return E0 + V(dx + 0.12, r * RR)

        el.add_updater(lambda m: m.move_to(el_pos(self.t())))
        self.win(el.set_z_index(8), t_send - 0.1, t_out, fade=0.4)

        def fx():
            t = self.t()
            g = VGroup()
            a = gate(t, t_send - 0.2, t_send + 0.2, t_out - 0.3, t_out)
            if a <= 0:
                return g
            top, bot = E0 + V(dx, math.sqrt(RR ** 2 - dx ** 2)), E0 + V(dx, -math.sqrt(RR ** 2 - dx ** 2))
            g.add(Line(top, bot, stroke_color=BG, stroke_width=9, stroke_opacity=0.85 * a),
                  Line(top, bot, stroke_color=INK, stroke_width=2.2, stroke_opacity=0.45 * a))
            p = el_pos(t)
            pa = gate(t, t_pull - 0.1, t_pull + 0.3, t_cancel + 0.6, t_cancel + 1.0) * a
            if pa > 0:
                g.add(arrow(p + V(0.45, 0.1), p + V(0.45, -0.95), ICE, 8, pa, 0.24))
            et = gate(t, self.e_trip[1] - 0.05, self.e_trip[1] + 0.2, t_out - 0.4, t_out) * a
            if et > 0:
                g.add(glyphs("42:12", 30, LIME).move_to(E0 + V(-0.75, -RR * 0.86)).set_opacity(et))
            return g

        self.zr(fx, 7)
        chips = [(t_pull, "BIGGER PULL", ICE), (t_hard, "HARDER TO MOVE", INK), (t_cancel, "= THE SAME FALL", LIME)]
        for i, (tt, txt, col) in enumerate(chips):
            c = label(txt, 24, col, True, 2).move_to(V(PX, 2.4 - 0.62 * i))
            self.win(c.set_z_index(8), tt - 0.1, t_ham - 0.4, fade=0.35)
        # hammer + feather on the Moon (inset)
        gy, top_y = -1.3, 1.9

        def moon():
            t = self.t()
            g = VGroup()
            a = gate(t, t_ham - 0.5, t_ham, t_out - 0.4, t_out)
            if a <= 0:
                return g
            grd = Rectangle(width=4.2, height=0.5, stroke_width=0, fill_color=mix(BG, INK, 0.16), fill_opacity=a).move_to(V(PX, gy - 0.25))
            g.add(grd, Line(V(PX - 2.1, gy), V(PX + 2.1, gy), stroke_color=INK, stroke_width=1.5, stroke_opacity=0.5 * a))
            d0 = w("attack", "dropped") - 0.1
            fall = clip01((t - d0) / max(t_land - d0, 0.3)) ** 2
            y = top_y + (gy + 0.17 - top_y) * fall
            hx, fx_ = PX - 0.8, PX + 0.8
            g.add(Rectangle(width=0.06, height=0.42, stroke_width=0, fill_color="#C9A27A", fill_opacity=a).move_to(V(hx, y + 0.08)))
            g.add(RoundedRectangle(corner_radius=0.03, width=0.3, height=0.13, stroke_width=0, fill_color=INK, fill_opacity=a).move_to(V(hx, y + 0.3)))
            fe = Ellipse(width=0.13, height=0.42, stroke_width=0, fill_color=WHITE, fill_opacity=0.9 * a).rotate(-0.4).move_to(V(fx_, y + 0.1))
            g.add(fe, Line(V(fx_ + 0.05, y - 0.12), V(fx_ - 0.06, y + 0.3), stroke_color=BG, stroke_width=1.5, stroke_opacity=a))
            if fall >= 1:
                k = clip01((t - t_land) / 0.6)
                for x in (hx, fx_):
                    g.add(Ellipse(width=0.3 + 0.6 * k, height=0.08 + 0.1 * k, stroke_color=INK, stroke_width=2,
                                  stroke_opacity=a * (1 - k)).move_to(V(x, gy)))
            g.add(glyphs("ON THE MOON, 1971", 20, DIM).move_to(V(PX, top_y + 0.85)).set_opacity(a))
            return g

        self.zr(moon, 7)

    # ================= the London-Paris lens (paris + slope) =================
    def build_lens(self):
        LC, LR = V(PX + 0.35, 0.45), 2.55
        RL = 3.6                                  # exaggerated curvature in the lens
        CC = LC + V(0, 0.5 - RL)                 # its centre of curvature
        xl, xp = -1.85, 1.85

        def surf_y(x):
            return CC[1] + math.sqrt(max(RL * RL - x * x, 0))

        A = V(LC[0] + xl, surf_y(xl))
        B = V(LC[0] + xp, surf_y(xp))
        t_in = w("paris", "Dig") + 0.1
        t_out = w("slope", "spring") - 0.3
        mk_ang = 68 * DEGREES
        MK = E0 + RR * V(math.cos(mk_ang), math.sin(mk_ang))

        th = np.linspace(0, TAU, 241)
        circ = np.stack([LC[0] + LR * np.cos(th), LC[1] + LR * np.sin(th), 0 * th], 1)
        rock = circ.copy()
        for i, p in enumerate(rock):
            sy = surf_y(p[0] - LC[0])
            if p[1] > sy:
                rock[i, 1] = sy
        statics = VGroup()
        statics.add(Circle(radius=LR, stroke_width=0, fill_color=mix(BG, ICE, 0.05), fill_opacity=1).move_to(LC))
        statics.add(poly(rock, mix(ROCK_OUT, ROCK_IN, 0.5), 1.0, closed=True))
        surf = np.array([[LC[0] + x, surf_y(x), 0] for x in np.linspace(-LR, LR, 120) if np.hypot(x, surf_y(x) - LC[1]) < LR * 0.995])
        statics.add(poly(surf, SAGE, 1.0, 5), poly(surf, ICE, 0.6, 1.5))
        statics.add(Circle(radius=LR, stroke_color=INK, stroke_width=2.5, stroke_opacity=0.7).move_to(LC))
        statics.add(Circle(radius=0.13, stroke_color=INK, stroke_width=2, stroke_opacity=0.8).move_to(MK))
        for s in (1, -1):
            ang = math.atan2(MK[1] - LC[1], MK[0] - LC[0]) + s * PI / 2
            statics.add(Line(MK + 0.13 * V(math.cos(ang), math.sin(ang)), LC + LR * V(math.cos(ang), math.sin(ang)),
                             stroke_color=INK, stroke_width=1.2, stroke_opacity=0.3))
        for p, txt in ((A, "LONDON"), (B, "PARIS")):
            statics.add(disc(p, 0.06, INK), label(txt, 18, INK, True, 2).move_to(p + V(0, 0.32)))
        self.win(statics.set_z_index(10), t_in, t_out, fade=0.5)
        t_chord = w("paris", "instead")
        t_km, t_deep = w("paris", "About"), w("paris", "barely")
        ty, tx = (A + B) / 2 + V(0, -0.0), None

        def p_x(t):
            a, b = self.p_trip
            if t < w("slope", "Gravity") - 0.5:
                return xl * uni_x(TRIP * clip01((t - a) / (b - a))) if t >= a else xl
            # slope: you're back near London; creep off, then the ghost positions
            c0 = w("slope", "creep")
            return xl * 0.82 * (1 - 0.18 * sm((t - c0) / 2.2))

        def fx():
            t = self.t()
            g = VGroup()
            a = gate(t, t_in, t_in + 0.5, t_out - 0.5, t_out)
            if a <= 0:
                return g
            ca = sm((t - t_chord) / 0.8) * a
            if ca > 0:
                P = A + (B - A) * ca
                g.add(Line(A, P, stroke_color=LIME, stroke_width=9, stroke_opacity=0.12 * a),
                      Line(A, P, stroke_color=INK, stroke_width=2.5, stroke_opacity=0.9 * a))
            ka = sm((t - t_km) / 0.4) * a * (1 - sm((t - w("slope", "Gravity")) / 0.4))
            if ka > 0:
                g.add(glyphs("≈ 340 km", 22, INK).move_to((A + B) / 2 + V(0, 1.15)).set_opacity(ka))
            da = sm((t - t_deep) / 0.4) * a * (1 - sm((t - w("slope", "Gravity")) / 0.4))
            if da > 0:
                top = V(LC[0], surf_y(0))
                bot = V(LC[0], A[1])
                g.add(Line(top, bot, stroke_color=ICE, stroke_width=2.5, stroke_opacity=da))
                g.add(glyphs("2 km deep", 20, ICE).next_to(bot, DOWN, buff=0.12).set_opacity(da))
            # the traveller in the chord
            x = p_x(t)
            if t >= self.p_trip[0] - 0.6:
                ya = A[1]
                ta = gate(t, self.p_trip[0] - 0.6, self.p_trip[0] - 0.2, t_out - 0.5, t_out) * a
                P = V(LC[0] + x, ya)
                g.add(traveller(P, ta, 0.8))
                # the lens timer
                if t < w("slope", "Gravity") - 0.4:
                    m = TRIP * clip01((t - self.p_trip[0]) / (self.p_trip[1] - self.p_trip[0]))
                    tma = gate(t, self.p_trip[0] - 0.4, self.p_trip[0], w("slope", "Gravity") - 0.8, w("slope", "Gravity") - 0.4)
                    g.add(glyphs(fmt(m), 52, LIME).move_to(V(LC[0], LC[1] - 1.05)).set_opacity(tma * a))
                    q = gate(t, w("paris", "How") - 0.1, w("paris", "How") + 0.2, w("paris", "Forty-two") - 0.25, w("paris", "Forty-two"))
                    if q > 0:
                        g.add(glyphs("?", 50, INK, MATH_FONT).move_to(V(LC[0] + 1.35, LC[1] - 1.0)).set_opacity(q * a))
            # slope: gravity toward the centre of the Earth, its sliver along the tunnel
            sa = gate(t, w("slope", "Gravity") - 0.1, w("slope", "Gravity") + 0.4, t_out - 0.5, t_out) * a
            if sa > 0:
                ghosts = sm((t - w("slope", "grows")) / 0.6)
                xs = [x] + ([-1.65, -0.95, -0.4] if ghosts > 0 else [])
                for i, xx in enumerate(xs):
                    o = sa * ((1.0 - 0.75 * ghosts) if i == 0 else ghosts * 0.9)
                    P = V(LC[0] + xx, A[1])
                    to_c = (CC - P) / np.linalg.norm(CC - P)
                    G = to_c * 1.45
                    if i == 0:
                        g.add(arrow(P, P + G, ICE, 5, o, 0.18))
                        g.add(DashedLine(P + G, P + to_c * 1.5, dash_length=0.06, stroke_color=ICE, stroke_width=1.5, stroke_opacity=0.5 * o))
                        lab_a = sm((t - w("slope", "Gravity")) / 0.4) * o * (1 - sm((t - w("slope", "grows")) / 0.4))
                        if lab_a > 0:
                            g.add(glyphs("to the Earth's centre", 18, ICE, MATH_FONT).move_to(P + to_c * 1.5 + V(0.9, -0.12)).set_opacity(lab_a))
                    along = np.dot(G, V(1, 0)) * V(1, 0)
                    la = sm((t - w("slope", "sliver", 1)) / 0.5) * o
                    if i > 0 and la > 0:
                        row = V(0, -0.42 - 0.36 * (i - 1))
                        g.add(Line(P, P + row, stroke_color=LIME, stroke_width=1.2, stroke_opacity=0.4 * la))
                        g.add(arrow(P + row, P + row + along, LIME, 6, la, 0.14))
                    elif la > 0 and abs(along[0]) > 0.01:
                        g.add(arrow(P + V(0, 0.0), P + along, LIME, 6, la, 0.14))
                    elif la > 0:
                        g.add(disc(P, 0.05, LIME, la))
                    if i > 0:
                        g.add(traveller(P, o * 0.5, 0.6))
                if ghosts > 0:
                    g.add(glyphs("the sliver grows with the distance from the middle", 19, LIME, MATH_FONT).move_to(V(LC[0], LC[1] - LR - 0.3)).set_opacity(ghosts * sa))
            return g

        self.zr(fx, 11)

    # ================= the timing graph (slope end; real + shallow) =================
    def build_graph(self):
        GC = V(PX + 0.75, 0.45)
        GW, GH = 4.3, 3.2
        x0, y0 = GC[0] - GW / 2, GC[1] - GH / 2
        MX = 45.0

        def gp(m, f):  # minutes, position (1 = start, -1 = far end)
            return V(x0 + GW * m / MX, GC[1] + f * GH / 2 * 0.9)

        self.gp = gp

        wins = ((w("slope", "spring") - 0.2, self.B0), (w("real", "trip") - 0.6, self.D0))

        def axes():
            g = VGroup()
            g.add(RoundedRectangle(corner_radius=0.2, width=GW + 0.9, height=GH + 1.1, stroke_width=0,
                                   fill_color=mix(BG, INK, 0.05), fill_opacity=0.92).move_to(GC + V(-0.15, -0.1)))
            g.add(Line(V(x0, y0), V(x0 + GW, y0), stroke_color=INK, stroke_width=1.6, stroke_opacity=0.5))
            g.add(Line(V(x0, y0), V(x0, y0 + GH), stroke_color=INK, stroke_width=1.6, stroke_opacity=0.5))
            g.add(DashedLine(gp(0, 0), gp(MX, 0), dash_length=0.06, stroke_color=INK, stroke_width=1, stroke_opacity=0.25))
            for m, txt in ((0, "0"), (21, "21"), (42, "42")):
                g.add(Line(gp(m, -1.1) + V(0, -0.0), V(gp(m, 0)[0], y0 - 0.07), stroke_width=0))
                g.add(label(txt, 16, DIM).move_to(V(gp(m, 0)[0], y0 - 0.25)))
            g.add(label("MINUTES", 15, DIM, spacing=2).move_to(V(x0 + GW / 2 + 0.5, y0 - 0.55)))
            g.add(label("START", 15, DIM, spacing=1).next_to(gp(0, 1), LEFT, buff=0.12))
            g.add(label("FAR END", 15, DIM, spacing=1).next_to(gp(0, -1), LEFT, buff=0.12))
            g.add(label("CENTRE", 15, DIM, spacing=1).next_to(gp(0, 0), LEFT, buff=0.12))
            return g

        for a, b in wins:
            self.win(axes().set_z_index(12), a, b, fade=0.5)

        def curve(fn, m1, col, op, width, dash=False):
            ms = np.linspace(0, m1, max(3, int(80 * m1 / 42)))
            pts = np.array([gp(m, fn(m)) for m in ms])
            m = poly(pts, col, op, width)
            return m

        t_c, t_gentle = w("slope", "spring") + 0.1, w("slope", "gentler")
        t_short, t_same = w("slope", "shorter"), w("slope", "same")
        lp = 344 / 12742   # London-Paris tunnel length vs the diameter

        def fx():
            t = self.t()
            g = VGroup()
            a = max(gate(t, *wins[0][:1], wins[0][0] + 0.5, wins[0][1] - 0.5, wins[0][1]),
                    gate(t, wins[1][0], wins[1][0] + 0.5, wins[1][1] - 0.5, wins[1][1]))
            if a <= 0:
                return g
            if t < self.B0:
                k = sm((t - t_c) / 0.9)
                if k > 0:
                    g.add(curve(uni_x, TRIP * k, INK, 0.9 * a, 4))
                pk = sm((t - t_gentle) / 0.7)
                if pk > 0:
                    stretch = sm((t - t_short) / 0.9)
                    s = lp + (1 - lp) * stretch
                    fn = lambda m: 1 - (1 - uni_x(m)) * s
                    g.add(curve(fn, TRIP * pk, LIME, 0.95 * a, 5))
                    lab = "LONDON → PARIS" + ("" if stretch < 0.5 else "  (zoomed ×37)")
                    g.add(glyphs(lab, 17, LIME).move_to(gp(23, 1) + V(0, 0.28)).set_opacity(a * pk))
                if t > t_same - 0.1:
                    e = sm((t - t_same + 0.1) / 0.4) * a
                    g.add(disc(gp(TRIP, -1), 0.16, LIME, 0.2 * e), disc(gp(TRIP, -1), 0.08, LIME, e))
                    g.add(glyphs("same 42 min", 24, LIME).move_to(gp(33, 0.62)).set_opacity(e))
                return g
            # real + shallow
            t_draw = w("real", "trip")
            k = sm((t - t_draw) / 1.2)
            g.add(curve(uni_x, TRIP * max(k, 0.001), INK, 0.8 * a, 3.5))
            rk = sm((t - t_draw - 0.3) / 1.6)
            if rk > 0:
                g.add(curve(real_x, REAL_TRIP * rk, ROSE, 0.95 * a, 5))
            g.add(glyphs("SAME-ROCK EARTH: 42", 16, INK).move_to(gp(31, 0.9)).set_opacity(a * k * 0.8))
            ra = sm((t - self.t_38 + 0.1) / 0.4) * a
            if ra > 0:
                g.add(disc(gp(REAL_TRIP, -1), 0.17, ROSE, 0.22 * ra), disc(gp(REAL_TRIP, -1), 0.085, ROSE, ra))
                g.add(glyphs("REAL EARTH ≈ 38 min", 20, ROSE).move_to(gp(31, 0.62)).set_opacity(ra))
            pa = sm((t - w("shallow", "Paris")) / 0.8) * a * (1 - sm((t - w("shallow", "fair")) / 0.5))
            if pa > 0:
                g.add(curve(uni_x, TRIP * pa, LIME, 0.95 * pa * a, 3))
                fa = sm((t - w("shallow", "forty-two")) / 0.4)
                if fa > 0:
                    g.add(glyphs("LONDON → PARIS: still ≈ 42", 17, LIME).move_to(gp(22, 1) + V(0, 0.28)).set_opacity(fa * pa))
            # air: the swing dies down at the centre
            da = gate(t, w("shallow", "air") - 0.1, w("shallow", "air") + 0.3, w("shallow", "Strip"), w("shallow", "Strip") + 0.5) * a
            if da > 0:
                dk = sm((t - w("shallow", "air")) / 1.4)
                g.add(curve(lambda m: math.exp(-m / 18) * math.cos(math.pi * m / 9), MX * dk, ROSE, 0.85 * da, 2.5))
            return g

        self.zr(fx, 13)

    # ================= shrink: a city-sized planet, the Moon =================
    def build_shrink(self):
        t_city, t_42 = w("shrink", "city"), w("shrink", "Forty-two")
        t_moon = w("shrink", "Moon") - 0.6
        t_out = w("turn", "So") - 0.2
        ghost = DashedVMobject(Circle(radius=RR, stroke_color=INK, stroke_width=1.5, stroke_opacity=0.3).move_to(E0), 90)
        self.win(ghost.set_z_index(1), w("shrink", "Shrink") + 0.8, t_out, fade=0.5)
        MC, MR = V(PX - 0.2, 0.35), 1.15
        moon = VGroup(disc(MC, MR * 1.06, INK, 0.05), disc(MC, MR, mix(BG, INK, 0.30)))
        for i in range(8):
            f = i / 7
            moon.add(disc(MC + V(-0.1, 0.12) * f * MR, MR * (1 - 0.85 * f), mix(mix(BG, INK, 0.3), mix(BG, INK, 0.5), f)))
        for c, r in ((V(-0.4, 0.3), 0.18), (V(0.35, -0.4), 0.12), (V(0.1, 0.55), 0.09)):
            moon.add(Circle(radius=r * MR, stroke_color=mix(BG, INK, 0.2), stroke_width=2, fill_color=mix(BG, INK, 0.36), fill_opacity=1).move_to(MC + c * MR))
        moon.add(Line(MC + V(0, MR), MC - V(0, MR), stroke_color=BG, stroke_width=7), Line(MC + V(0, MR), MC - V(0, MR), stroke_color=INK, stroke_width=2, stroke_opacity=0.6))
        self.win(moon.set_z_index(3), t_moon, t_out, fade=0.5)
        ml = VGroup(label("THE MOON", 20, INK, True, 2), label("lighter rock", 17, DIM)).arrange(DOWN, buff=0.06).move_to(MC + V(0, MR + 0.55))
        self.win(ml.set_z_index(4), t_moon + 0.2, t_out, fade=0.4)
        cl = VGroup(label("A CITY-SIZED BALL", 19, INK, True, 2), label("of Earth rock", 17, DIM)).arrange(DOWN, buff=0.06)
        cl.move_to(E0 + V(0, 1.05))
        self.win(cl.set_z_index(4), t_city - 0.3, t_out, fade=0.4)
        MOON_TRIP = 54.2

        def fx():
            t = self.t()
            g = VGroup()
            a = gate(t, w("shrink", "Shrink") + 1.2, w("shrink", "Shrink") + 1.6, t_out - 0.3, t_out)
            if a <= 0:
                return g
            r = RR * 0.13
            a0, b0 = self.c_trip
            m = TRIP * clip01((t - a0) / (b0 - a0))
            p = E0 + V(0, r * uni_x(m))
            g.add(traveller(p, a, 0.55))
            pa = gate(t, w("shrink", "pull") - 0.1, w("shrink", "pull") + 0.2, w("shrink", "trip") + 0.4, w("shrink", "trip") + 0.8) * a
            if pa > 0:
                g.add(arrow(E0 + V(0.5, r), E0 + V(0.5, r - 0.18), ICE, 3, pa, 0.08))
                g.add(glyphs("tiny pull", 17, ICE, MATH_FONT).move_to(E0 + V(1.15, r - 0.05)).set_opacity(pa))
                g.add(glyphs("tiny trip", 17, INK, MATH_FONT).move_to(E0 + V(-1.15, -0.05)).set_opacity(pa * sm((t - w("shrink", "trip")) / 0.3)))
            ta = gate(t, a0 - 0.3, a0, t_out - 0.3, t_out) * a
            if ta > 0:
                g.add(glyphs(fmt(m), 40, LIME).move_to(E0 + V(0, -0.85)).set_opacity(ta))
            if t > self.mo_trip[0] - 0.4:
                a1, b1 = self.mo_trip
                mm = MOON_TRIP * clip01((t - a1) / (b1 - a1))
                mp = MC + V(0, MR * math.cos(math.pi * mm / MOON_TRIP))
                oa = gate(t, a1 - 0.4, a1, t_out - 0.3, t_out)
                g.add(traveller(mp, oa, 0.75))
                g.add(glyphs(fmt(mm), 40, INK).move_to(MC + V(0, -MR - 0.5)).set_opacity(oa))
            return g

        self.zr(fx, 8)
        t_pull, t_trip, t_can = w("shrink", "tiny"), w("shrink", "trip"), w("shrink", "cancel")
        t_bo = w("shrink", "Through") - 0.5

        def bars():
            t = self.t()
            g = VGroup()
            a = gate(t, w("shrink", "Shrink") + 0.2, w("shrink", "Shrink") + 0.7, t_bo - 0.4, t_bo)
            if a <= 0:
                return g
            x0, W = PX - 1.3, 3.6
            for i, (txt, col, tt) in enumerate((("pull, g", ICE, t_pull), ("trip, R", INK, t_trip))):
                y = 1.6 - 0.9 * i
                f = 1 - 0.87 * sm((t - tt) / 0.8)
                g.add(RoundedRectangle(corner_radius=0.1, width=W, height=0.26, stroke_width=1.5, stroke_color=INK,
                                       stroke_opacity=0.25 * a, fill_opacity=0).move_to(V(x0 + W / 2, y)))
                g.add(RoundedRectangle(corner_radius=0.1, width=max(W * f, 0.05), height=0.26, stroke_width=0, fill_color=col,
                                       fill_opacity=0.85 * a).move_to(V(x0 + W * f / 2, y)))
                g.add(glyphs(txt, 20, col, MATH_FONT).move_to(V(x0 - 0.75, y)).set_opacity(a))
            ca = sm((t - t_can + 0.1) / 0.4) * a
            if ca > 0:
                g.add(glyphs("R ÷ g  unchanged", 34, LIME, MATH_FONT).move_to(V(PX + 0.4, -0.35)).set_opacity(ca))
                g.add(glyphs("so the trip time is too", 20, DIM, MATH_FONT).move_to(V(PX + 0.4, -0.9)).set_opacity(ca))
            return g

        self.zr(bars, 8)

    # ================= turn + real: the core =================
    def build_core(self):
        t_chk = w("turn", "survives")
        t_heart = w("turn", "heart") - 0.2
        t_out = self.D0
        checks = [("ELEPHANT", LIME), ("LONDON → PARIS", LIME), ("CITY-SIZED PLANET", LIME)]
        for i, (txt, col) in enumerate(checks):
            row = VGroup(label("✓", 26, col, True), label(txt, 20, INK, True, 2)).arrange(RIGHT, buff=0.25)
            row.move_to(V(PX - 0.3, 1.9 - 0.6 * i)).align_to(V(PX - 1.8, 0), LEFT)
            self.win(row.set_z_index(8), t_chk + 0.25 * i, self.t_not + 0.15, fade=0.3)
        rq = serif("Right?", 48, INK).move_to(V(PX - 0.3, -0.25))
        self.win(rq.set_z_index(8), w("turn", "Right") - 0.1, self.t_not + 0.4, fade=0.3)
        nq = serif("Not quite.", 56, ROSE).move_to(V(PX - 0.3, -0.25))
        self.win(VGroup(glow(nq, ROSE, 0.25, 0.12), nq).set_z_index(8), self.t_not - 0.05, w("turn", "real") - 0.2, fade=0.3)
        layers = [(1.0, "#2B3640"), (0.88, "#3A3F45"), (RC, "#7A3A33"), (0.2, ROSE)]

        def fx():
            t = self.t()
            g = VGroup()
            a = gate(t, t_heart - 0.2, t_heart, t_out - 0.5, t_out)
            if a <= 0:
                return g
            k = sm((t - t_heart) / 1.8)
            # the shortcut glows first (the same rock), then the layers grow from the centre
            for i, (f, col) in enumerate(layers):
                r = RR * f * k if i >= 2 else RR * f
                if i < 2:
                    op = 0.0 if i == 0 else 0.55 * k
                    if op > 0:
                        g.add(Annulus(inner_radius=RR * RC * k, outer_radius=RR * 0.88, fill_color=col, fill_opacity=op * a,
                                      stroke_width=0).move_to(E0))
                    continue
                if r > 0.01:
                    if i == 2:
                        for j in range(6):
                            ff = j / 5
                            g.add(disc(E0, r * (1 - 0.6 * ff), mix("#5E2C2A", "#C04A3C", ff), a))
                    else:
                        for j in range(5):
                            ff = j / 4
                            g.add(disc(E0, r * (1 - 0.7 * ff), mix(ROSE, "#FFD2A8", ff), a))
                        g.add(disc(E0, r * 2.2, ROSE, 0.06 * a), disc(E0, r * 1.5, ROSE, 0.08 * a))
            # as you fall: the rock above you dims (it barely matters)
            r_you, ya = self.trav_r(t)
            if t > w("real", "light") - 0.3 and ya > 0:
                da = sm((t - (w("real", "light") - 0.3)) / 0.6) * (1 - sm((t - w("real", "Your")) / 0.6))
                ry = abs(r_you) * RR
                if ry < RR - 0.02 and da > 0:
                    g.add(Annulus(inner_radius=ry, outer_radius=RR, fill_color=BG, fill_opacity=0.45 * da * a, stroke_width=0).move_to(E0))
            return g

        self.zr(fx, 2)
        dens = [(w("turn", "metal") - 0.1, "CORE ≈ 11 g/cm³", ROSE, E0 + V(0, -0.15)),
                (w("turn", "ground") - 0.2, "SURFACE ROCK ≈ 3 g/cm³", INK, E0 + V(0, RR * 0.72))]
        for tt, txt, col, p in dens:
            lab = self.card(label(txt, 19, col, True, 1), pad=(0.4, 0.22)).move_to(p + V(0, 0.0))
            self.win(lab.set_z_index(9), tt, w("real", "So") + 0.6, fade=0.35)
        ten = label("NEARLY +10%", 20, ROSE, True, 2).move_to(V(GX - 0.85, G_Y0 + G_H + 0.95))
        self.win(ten.set_z_index(9), w("real", "nearly") - 0.1, w("real", "trip") - 0.4, fade=0.3)

    # ================= caveats =================
    def build_caveats(self):
        t0 = w("shallow", "fair")
        t_out = w("shallow", "Strip") + 0.4
        items = [(w("shallow", "hot"), "CORE ≈ AS HOT AS THE SUN'S SURFACE", ROSE),
                 (w("shallow", "air"), "AIR: YOU'D END UP STUCK AT THE CENTRE", ROSE),
                 (w("shallow", "spin"), "EARTH'S SPIN: SHOVED INTO THE WALL", ROSE)]
        for i, (tt, txt, col) in enumerate(items):
            c = self.card(label(txt, 18, col, True, 1), pad=(0.4, 0.22)).move_to(V(-3.1, 1.1 - 0.75 * i))
            self.win(c.set_z_index(14), tt - 0.15, t_out, fade=0.35)
        nb = label("THOUGHT EXPERIMENT", 15, DIM, spacing=2).move_to(V(FW / 2 - 1.5, FH / 2 - 0.32))
        self.win(self.pin(nb).set_z_index(14), t0 - 0.1, self.D0 - 0.2, fade=0.4)
        dim = disc(E0, RR * 1.05, BG, 0.55)
        self.win(dim.set_z_index(13), w("shallow", "hot") - 0.3, t_out, fade=0.4)
        # the spin: a curved arrow round the Earth
        spin = Arc(radius=RR + 0.42, start_angle=-PI * 0.3, angle=PI * 0.45, arc_center=E0, stroke_color=ROSE, stroke_width=4)
        spin.add_tip(tip_length=0.2)
        self.win(spin.set_z_index(4), w("shallow", "spin") - 0.1, t_out, fade=0.35)

    # ================= camera, cuts, hits, sound =================
    def camera_plan(self):
        A1 = self.A1
        self.shot(A1 - 0.3, E0, 1.22, dur=0.05)
        self.shot(w("weightless", "Something"), E0, 1.38, dur=3.0)
        self.wide(w("weightless", "You're") - 0.4, dur=1.4)
        self.shot(w("shell", "Picture"), E0 + V(1.4, 0.35), 1.12, dur=2.0)
        self.wide(w("half", "How") - 0.6, dur=1.4)
        self.shot(w("attack", "Send"), E0 + V(2.6, 0.55), 1.1, dur=1.6)
        self.wide(w("attack", "hammer") - 0.8, dur=1.2)
        self.shot(w("turn", "Remember"), E0 + V(1.2, 0.2), 1.1, dur=2.0)
        self.wide(w("real", "Your") - 0.5, dur=1.4)
        hk = dict(sparks=False, flash=False)
        self.hit(self.t_again, V(PX, 0.55 - 1.05), LIME, 1.0, sfx="thud", **hk)
        self.hit(self.t_not, E0, ROSE, 1.2, punch=False, sfx="thud", **hk)
        self.hit(self.t_38, self.gp(REAL_TRIP, -1), ROSE, 0.6, sfx="chime", note="D6", **hk)
        # cuts to and from the 3D shots (dips through the background) + the opening's sound
        for tc in (self.A1, self.B0, self.B1, self.D0):
            self.sfx("whoosh", at=tc - 0.35)
        tt, dt = 0.05, 0.22
        while tt < w("hook", "Forty-two") - 0.05:
            self.sfx("tick", at=tt, note="G5", soft=True)
            tt += dt
            dt = max(0.08, dt * 0.95)
        self.sfx("thud", at=w("hook", "Forty-two"))
        self.sfx("chime", at=w("hook", "Forty-two"), note="G6")
        self.sfx("riser", at=w("fall", "What") - 0.3, dur=w("fall", "centre") - w("fall", "What") + 0.3)
        self.sfx("thud", at=w("fall", "centre"))
        self.sfx("pop", at=w("overshoot", "surface"))
        self.sfx("thud", at=w("speed", "seven"))
        self.sfx("chime", at=w("speed", "seven"), note="D6")
        self.sfx("chime", at=w("everywhere", "together"), note="G6")
        self.sfx("chime", at=w("satellite", "step"), note="D6")
        self.sfx("chime", at=w("finale", "Forty-two"), note="G6")
        self.sfx("thud", at=w("finale", "Forty-two"))
        # 2D beats
        self.sfx("pop", at=w("weightless", "surrounded"))
        self.sfx("chime", at=w("half", "half", 2), note="G5")
        self.sfx("pop", at=w("spring", "go"))
        self.sfx("chime", at=w("formula", "forty-two"), note="G5")
        self.sfx("thud", at=self.e_trip[1])
        for i, tt in enumerate((w("attack", "Test"), w("paris", "Test"), w("shrink", "Test"))):
            self.sfx("pop", at=tt)
        self.sfx("riser", at=self.p_trip[0], dur=self.p_trip[1] - self.p_trip[0])
        self.sfx("chime", at=self.p_trip[1], note="D6")
        self.sfx("chime", at=w("shrink", "Forty-two"), note="G5")
        self.sfx("riser", at=self.r_fall[0], dur=self.t_38 - self.r_fall[0])
