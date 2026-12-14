"""Five free parking spots in space: the Lagrange points.

World: THE RIDE-ALONG MAP, one wide canvas the camera travels across. Places (world x): the running track that
becomes the orbits (-16), the solar map (0) where the five parking beacons live, the chart near Earth (+16). Later
the same places host the merry-go-round (-16), the hilltop contour map (0) and the side-by-side panels + the ratio
ruler (+16). The central device is the PARKING BEACON: a glowing ring with a "P" sign at each Lagrange point.
Roles: cyan (palette AMBER) = beacons / the hero craft; ICE = Earth and lanes; warm SUN_C = the Sun and its pull;
ROSE = sliding off / failure; LIME = the safe loop.
3D shots (three/src/shots/lagrange_points_*.tsx) replace landscape→webb, turn→why and trojans→end: Manim is bare
there and fades at the hand-offs. All motion is real: Kepler periods, CR3BP trajectories, exact contours (verify.py).
Everything is a pure function of the clock (chunk-safe, peek-able).
"""
from __future__ import annotations

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from base import *

FW, FH = config.frame_width, config.frame_height


def w(sec: str, word: str, k: int = 1) -> float:
    return cue(sec, word, k)


def c01(x: float) -> float:
    return min(max(x, 0.0), 1.0)


def sm(x: float) -> float:
    return ease(c01(x))


def mix(a, b, t):
    return interpolate_color(ManimColor(a), ManimColor(b), c01(t))


def V(x, y=0.0):
    return np.array([x, y, 0.0])


def rot2(p, a):
    c, s = math.cos(a), math.sin(a)
    return np.array([c * p[0] - s * p[1], s * p[0] + c * p[1], 0.0])


CY = AMBER  # the accent: cyan
SUN_C, SUN_CORE = "#FFD58A", "#FFF5DE"
EARTH_C, MERC_C, MARS_C, JUP_C = "#3E86E8", "#B9B3A8", "#E07A5F", "#D8B48C"
GOLD, SHIELD = "#E9C46A", "#C9B8E6"
NIGHT = "#04070F"
PANEL = mix(BG, INK, 0.09)

# places (world), and the frame centres the camera visits
MAP, TRK, FRC, MGR, HILL, SIDE = V(0, 0.35), V(-16, 0.3), V(16, 0.15), V(-16, 0.25), V(0, 0.2), V(16, 0.2)
RE, DL = 2.9, 0.56          # map: Earth's lane radius; L1/L2 offset (compressed: true would be 0.029)
RJ = 4.15                   # Jupiter's lane on the map (not to scale)


# ================= physics (circular restricted three-body problem, rotating frame; as in verify.py) =================
def rhs(mu, cor=1.0):
    def f(t, s):
        x, y, vx, vy = s
        r1 = math.hypot(x + mu, y) ** 3
        r2 = math.hypot(x - 1 + mu, y) ** 3
        ax = x - (1 - mu) * (x + mu) / r1 - mu * (x - 1 + mu) / r2 + 2 * vy * cor
        ay = y - (1 - mu) * y / r1 - mu * y / r2 - 2 * vx * cor
        return [vx, vy, ax, ay]
    return f


def phi(mu, X, Y):
    return -(1 - mu) / np.hypot(X + mu, Y) - mu / np.hypot(X - 1 + mu, Y) - (X ** 2 + Y ** 2) / 2


def grad_omega(mu, x, y):
    r1 = math.hypot(x + mu, y) ** 3
    r2 = math.hypot(x - 1 + mu, y) ** 3
    return np.array([x - (1 - mu) * (x + mu) / r1 - mu * (x - 1 + mu) / r2, y - (1 - mu) * y / r1 - mu * y / r2])


def l1x(mu):
    fx = lambda x: x - (1 - mu) * (x + mu) / abs(x + mu) ** 3 - mu * (x - 1 + mu) / abs(x - 1 + mu) ** 3
    return brentq(fx, -mu + 1e-6, 1 - mu - 1e-6)


def lin(mu, x, y, h=1e-6):
    J = np.zeros((2, 2))
    for i in range(2):
        e = np.zeros(2)
        e[i] = h
        J[:, i] = (grad_omega(mu, *(np.array([x, y]) + e)) - grad_omega(mu, *(np.array([x, y]) - e))) / (2 * h)
    A = np.zeros((4, 4))
    A[0, 2] = A[1, 3] = 1
    A[2:, :2] = J
    A[2, 3], A[3, 2] = 2, -2
    return A


def slow_mode_start(mu, amp):
    x4, y4 = 0.5 - mu, math.sqrt(3) / 2
    ev, Vv = np.linalg.eig(lin(mu, x4, y4))
    i = int(np.argsort(np.abs(ev.imag) + 10 * (ev.real < -1e-9))[0])
    v = np.real(Vv[:, i] * 1j)
    v = v / np.linalg.norm(v[:2]) * amp
    return np.array([x4, y4, 0, 0]) + v


def run(mu, s0, T, n=2400):
    sol = solve_ivp(rhs(mu), [0, T], s0, rtol=1e-10, atol=1e-12, dense_output=True)
    tt = np.linspace(0, T, n)
    return tt, sol.sol(tt)


def march(F, xs, ys, level):
    """Marching squares: contour segments of F (rows = ys) at level -> (a, b) arrays of 2D points."""
    G = F - level
    s = (G > 0)
    c = s[:-1, :-1] * 1 + s[:-1, 1:] * 2 + s[1:, 1:] * 4 + s[1:, :-1] * 8
    J, I = np.nonzero((c > 0) & (c < 15))
    A, B = [], []
    for j, i in zip(J, I):
        v = (G[j, i], G[j, i + 1], G[j + 1, i + 1], G[j + 1, i])
        p = ((xs[i], ys[j]), (xs[i + 1], ys[j]), (xs[i + 1], ys[j + 1]), (xs[i], ys[j + 1]))
        pts = []
        for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
            if (v[a] > 0) != (v[b] > 0):
                t = v[a] / (v[a] - v[b])
                pts.append((p[a][0] + t * (p[b][0] - p[a][0]), p[a][1] + t * (p[b][1] - p[a][1])))
        for k in range(0, len(pts) - 1, 2):
            A.append(pts[k])
            B.append(pts[k + 1])
    return np.array(A).reshape(-1, 2), np.array(B).reshape(-1, 2)


TH4 = math.radians(60)
TN = np.array([math.sin(TH4), -math.cos(TH4)])  # screen x at L4: along the orbit (backwards); with RN a right-handed pair
RN = np.array([math.cos(TH4), math.sin(TH4)])   # screen y at L4: outward (the Sun is below)


def l4_frame(mu):
    return np.array([0.5 - mu, math.sqrt(3) / 2])


def local_field(mu, us, ws, centre):
    U, W = np.meshgrid(us, ws)
    X = centre[0] + U * TN[0] + W * RN[0]
    Y = centre[1] + U * TN[1] + W * RN[1]
    return phi(mu, X, Y)


MU_S = 0.025      # steer / panels (exaggerated, still < 0.0385)
MU_X = 0.045      # limit: too evenly matched
SC_H = 52.0       # hill map: screen units per orbit radius
U_R, W_LO, W_HI = 0.15, -0.052, 0.073


def hill_contours(mu, levels_abs, n_u=150, n_w=86, u_r=U_R, w_lo=W_LO, w_hi=W_HI):
    us, ws = np.linspace(-u_r, u_r, n_u), np.linspace(w_lo, w_hi, n_w)
    F = local_field(mu, us, ws, l4_frame(mu))
    top = F.max()
    out = []
    for lev in levels_abs:
        a, b = march(F, us, ws, top - lev)
        out.append((a, b))
    return out


HILL_LEVELS = [0.00012, 0.0005, 0.0011, 0.002, 0.0032, 0.0047, 0.0065, 0.0087]


def local_traj(mu, S):
    c = l4_frame(mu)
    d = S[:2] - c[:, None]
    return np.stack([TN @ d, RN @ d], 1)


# precomputed trajectories (all exact integrations)
_c4 = l4_frame(MU_S)
_tt, _S = run(MU_S, [_c4[0], _c4[1], 0.006 * RN[0], 0.006 * RN[1]], 44.0)
STEER_T, STEER_P = _tt, local_traj(MU_S, _S)
STEER_V = np.stack([TN @ _S[2:], RN @ _S[2:]], 1)
STEER_G = np.array([[TN @ grad_omega(MU_S, x, y), RN @ grad_omega(MU_S, x, y)] for x, y in zip(_S[0], _S[1])])
G_MAX = float(np.linalg.norm(STEER_G, axis=1).max())
C_MAX = float(2 * np.linalg.norm(STEER_V, axis=1).max())
_tt, _S = run(MU_X, slow_mode_start(MU_X, 0.0022), 62.0)
ESC_T, ESC_P = _tt, local_traj(MU_X, _S)
_L1 = l1x(MU_S)
_tt, _S = run(MU_S, [_L1 + 0.0015, 0.0025, 0, 0], 6.0, 1200)
PASS_P = np.stack([_S[0] - _L1, _S[1]], 1)


# ================= drawing kit (fresh mobjects every call: safe inside redraw) =================
def disc(p, r, color, op=1.0):
    return Circle(radius=r, stroke_width=0, fill_color=color, fill_opacity=op).move_to(p)


def halo(p, r, color, op, n=5, reach=3.0):
    g = VGroup()
    for k in range(n, 0, -1):
        f = k / n
        g.add(disc(p, r * (1 + (reach - 1) * f), color, op * (1 - f) ** 1.6 + op * 0.06))
    return g


def wash(p, r0, r1, color, op, n=22):
    """A smooth radial light falloff (many faint discs: no visible bands)."""
    g = VGroup()
    for k in range(n):
        f = k / (n - 1)
        g.add(disc(p, r1 - (r1 - r0) * f, color, op / n * 3.0 * f * f))
    return g


def sun_mob(p, r, t, a=1.0):
    pul = 1 + 0.03 * math.sin(2.1 * t)
    return VGroup(halo(p, r * pul, SUN_C, 0.2 * a, 7, 4.2), disc(p, r * 1.06, SUN_C, 0.95 * a),
                  disc(p, r * 0.78, SUN_CORE, a))


def planet(p, r, color, light_to, a=1.0, rim=ICE):
    """A lit sphere: soft terminator (stacked night layers), limb glow on the lit side, a faint highlight."""
    th = math.atan2(light_to[1], light_to[0])
    g = VGroup(halo(p, r, rim, 0.16 * a, 3, 1.55), disc(p, r, color, a))
    ys = np.linspace(-1, 1, 25)
    for f in np.linspace(-0.45, 0.8, 16):
        arc = [V(-math.sqrt(1 - y * y), y) for y in ys]          # the night limb (light comes from +x)
        term = [V(-f * math.sqrt(1 - y * y), y) for y in ys[::-1]]  # the terminator, an ellipse
        pts = [p + r * rot2(q, th) for q in arc + term]
        g.add(Polygon(*pts, stroke_width=0, fill_color=NIGHT, fill_opacity=0.054 * a))
    g.add(Arc(radius=r * 0.97, start_angle=th - 1.15, angle=2.3, arc_center=p,
              stroke_color=rim, stroke_width=2.2, stroke_opacity=0.75 * a))
    return g


def beacon(p, s, t, a=1.0, color=CY, sign=True):
    """The parking beacon: ring + 'P' sign + a slow outward pulse."""
    if a <= 0.01:
        return VGroup()
    ph = ((t * 0.62) % 1.0)
    g = VGroup(halo(p, 0.16 * s, color, 0.3 * a, 4, 2.6),
               Circle(radius=0.2 * s * (1 + 0.9 * ph), stroke_color=color, stroke_width=2.2,
                      stroke_opacity=0.55 * a * (1 - ph)).move_to(p),
               Circle(radius=0.2 * s, stroke_color=color, stroke_width=3.2, stroke_opacity=a).move_to(p))
    if sign:
        sq = RoundedRectangle(corner_radius=0.035 * s, width=0.2 * s, height=0.2 * s, stroke_width=0,
                              fill_color=color, fill_opacity=0.95 * a).move_to(p)
        pg = glyphs("P", 30 * s, BG).move_to(p)
        pg.set_fill(BG, a)
        g.add(sq, pg)
    return g


def craft(p, s, ang=0.0, a=1.0, col=INK, glowc=CY):
    if a <= 0.01:
        return VGroup()
    body = Rectangle(width=0.1 * s, height=0.075 * s, stroke_width=0, fill_color=col, fill_opacity=a)
    pl = Rectangle(width=0.15 * s, height=0.06 * s, stroke_color=ICE, stroke_width=1.2, stroke_opacity=0.7 * a,
                   fill_color="#244A80", fill_opacity=a).shift(LEFT * 0.135 * s)
    pr = pl.copy().shift(RIGHT * 0.27 * s)
    g = VGroup(pl, pr, body).rotate(ang).move_to(p)
    return VGroup(halo(p, 0.08 * s, glowc, 0.35 * a, 3, 2.4), g)


def webb(p, s, a=1.0):
    kite = Polygon(V(-0.5 * s, 0), V(0, 0.2 * s), V(0.5 * s, 0), V(0, -0.2 * s), stroke_width=0,
                   fill_color=SHIELD, fill_opacity=0.8 * a).move_to(p + V(0, -0.06 * s))
    hexes = VGroup()
    r = 0.055 * s
    for (i, j) in [(0, 0), (1, 0), (-1, 0), (0.5, 0.87), (-0.5, 0.87), (0.5, -0.87), (-0.5, -0.87)]:
        hexes.add(RegularPolygon(6, radius=r, stroke_width=0, fill_color=GOLD, fill_opacity=a)
                  .move_to(p + V(i * 1.9 * r, j * 1.9 * r + 0.07 * s)))
    return VGroup(halo(p, 0.15 * s, GOLD, 0.25 * a, 3, 2.2), kite, hexes)


def arrow(a, b, color, wdt=6, op=1.0, tip=0.22):
    L = np.linalg.norm(b - a)
    if L < 0.04 or op <= 0.01:
        return VGroup()
    ar = Arrow(a, b, buff=0, stroke_width=wdt, color=color, max_tip_length_to_length_ratio=min(0.5, tip / L),
               max_stroke_width_to_length_ratio=40)
    ar.set_opacity(op)
    glow_ = Line(a, b, stroke_color=color, stroke_width=wdt * 3.2, stroke_opacity=0.12 * op)
    return VGroup(glow_, ar)


def dashed(a, b, color, wdt=2.5, op=1.0, dash=0.12, gap=0.09, phase=0.0):
    L = np.linalg.norm(b - a)
    if L < 1e-3 or op <= 0.01:
        return VGroup()
    u = (b - a) / L
    starts = np.arange(-phase % (dash + gap) - (dash + gap), L, dash + gap)
    s0 = np.clip(starts, 0, L)
    s1 = np.clip(starts + dash, 0, L)
    keep = s1 - s0 > 1e-3
    return segments(a + np.outer(s0[keep], u), a + np.outer(s1[keep], u), stroke_color=color, stroke_width=wdt,
                    stroke_opacity=op)


def poly(pts, color, wdt=3, op=1.0):
    if len(pts) < 2 or op <= 0.01:
        return VMobject()
    m = VMobject(stroke_color=color, stroke_width=wdt, stroke_opacity=op)
    m.set_points_as_corners([V(*q[:2]) if len(q) == 2 else q for q in pts])
    return m


def trail(pts, color, wdt=4, op=1.0, n=6):
    """A glowing polyline whose tail fades: n chunks with rising opacity."""
    g = VGroup()
    if len(pts) < 2 or op <= 0.01:
        return g
    pts = np.asarray(pts)
    idx = np.linspace(0, len(pts) - 1, n + 1).astype(int)
    for k in range(n):
        seg = pts[idx[k]:idx[k + 1] + 1]
        f = (k + 1) / n
        g.add(poly(seg, color, wdt * 3, 0.1 * op * f), poly(seg, color, wdt, op * (0.25 + 0.75 * f)))
    return g


def ring_clock(p, r, frac, color, a=1.0):
    g = VGroup(Circle(radius=r, stroke_color=DIM, stroke_width=3, stroke_opacity=0.35 * a).move_to(p))
    if frac > 0.005:
        g.add(Arc(radius=r, start_angle=PI / 2, angle=-TAU * min(frac, 1.0), arc_center=p, stroke_color=color,
                  stroke_width=5, stroke_opacity=a))
    return g


def label(s, p, size=26, color=INK, a=1.0, font=None):
    g = glyphs(s, size, color, font or MONO).move_to(p)
    g.set_fill(color, a)
    return g


def banana(c_ang, r0, dang, h, n=48):
    """A closed banana outline along a circular lane (the contour of a Lagrange hill on the map)."""
    s = np.linspace(-1, 1, n)
    up = [V(*(r0 + h * math.sqrt(max(0, 1 - q * q))) * np.array([math.cos(c_ang + q * dang), math.sin(c_ang + q * dang)]))
          for q in s]
    dn = [V(*(r0 - h * math.sqrt(max(0, 1 - q * q))) * np.array([math.cos(c_ang + q * dang), math.sin(c_ang + q * dang)]))
          for q in s[::-1]]
    return up + dn + [up[0]]


class LagrangePoints(BaseScene):
    def construct(self):
        self.init_stage()
        self.times()
        self.build_map()
        self.build_hook_text()
        self.build_track()
        self.build_force()
        self.build_webb()
        self.build_mgr()
        self.build_hill()
        self.build_side()
        self.build_notes()
        self.camera_plan()
        self.sound_plan()
        self.run_to(END - 0.02)
        self.finish_stage()

    def zr(self, fn, z=10):
        m = redraw(lambda: fn().set_z_index(z))
        m.set_z_index(z)
        self.add(m)
        return m

    def text(self, mob, t_in, t_out, z=20, fade=0.35, pin=False):
        mob.set_z_index(z)
        if pin:
            self.pin(mob)
        return self.win(mob, t_in, t_out, fade)

    # ================= timing =================
    def times(self):
        self.S1 = (PH["landscape"], PH["webb"])
        self.S2 = (PH["turn"], PH["why"])
        self.S3 = (PH["trojans"], END)
        self.TR1 = PH["l1"] - 1.55        # wonder -> l1 transition start (covered ~ +0.38 .. +0.52)
        self.TR2 = PH["limit"] - 0.65     # coriolis -> limit
        self.PAN1 = w("promise", "Stick") + 2.2   # map -> track
        self.PAN2 = PH["l3"] - 0.25              # chart -> map
        self.PAN3 = PH["steer"] - 0.45           # merry-go-round -> hill
        self.PAN4 = w("coriolis", "And", 1) - 0.1  # hill -> panels
        self.PAN5 = PH["routh"] - 0.25           # hill -> ruler

    # ================= the solar map (hook, claim, promise; l3, l45, name) =================
    def view(self, t):
        E = np.array([RE, 0.0])
        keys = [(0.0, E, MAP + V(1.9, -0.75), 8.2), (w("hook", "off") + 0.6, E, MAP + V(1.6, -0.6), 6.4), (w("hook", "Sounds") - 0.5, E, MAP + V(1.4, -0.5), 5.4),
                (w("hook", "Sun") + 0.8, np.zeros(2), MAP, 1.0), (w("promise", "Jupiter") - 1.0, np.zeros(2), MAP, 1.0),
                (w("promise", "rocks") + 0.4, np.zeros(2), MAP + V(0, -0.2), 0.70),
                (PH["track"] + 1.0, np.zeros(2), MAP + V(0, -0.2), 0.70), (PH["track"] + 1.01, np.zeros(2), MAP, 1.0)]
        if t >= keys[-1][0]:
            return keys[-1][1], keys[-1][2], keys[-1][3]
        for (t0, F0, S0, k0), (t1, F1, S1, k1) in zip(keys, keys[1:]):
            if t0 <= t < t1:
                a = sm((t - t0) / (t1 - t0))
                return F0 + (F1 - F0) * a, S0 + (S1 - S0) * a, math.exp(math.log(k0) + (math.log(k1) - math.log(k0)) * a)
        return keys[0][1], keys[0][2], keys[0][3]

    def spin(self, t):
        a, b = w("l3", "just") - 0.2, w("l3", "We'll") + 1.4
        return TAU * sm((t - a) / (b - a))

    def mp(self, p, t):
        F, S, k = self.view(t)
        q = rot2(p, self.spin(t))
        return S + k * (q - V(F[0], F[1]))

    def map_on(self, t):
        return t < self.PAN1 + 1.9 or self.PAN2 - 0.2 <= t < self.S1[0] + 0.5

    def build_map(self):
        rng = np.random.default_rng(7)
        n = 110
        dr = rng.uniform(0.75, 5.2, n)
        da = rng.uniform(0, TAU, n)
        dcol = rng.integers(0, 3, n)
        dw = (dr / RE) ** -1.5 - 1.0  # drift in the frame turning with Earth (one lap per 'year')
        E = V(RE, 0)
        B = {1: V(RE - DL, 0), 2: V(RE + DL, 0), 3: V(-RE, 0), 4: RE * V(math.cos(TH4), math.sin(TH4)),
             5: RE * V(math.cos(TH4), -math.sin(TH4))}
        self.B = B
        t5 = w("claim", "five")
        pop = {1: t5, 2: t5 + 0.12, 3: t5 + 0.24, 4: t5 + 0.36, 5: t5 + 0.48}
        tP = w("claim", "five", 2)
        tw = w("claim", "telescope")
        tTwo, tHills, tRoll, tSafe = w("promise", "Two"), w("promise", "hills"), w("promise", "roll"), w("promise", "safest")
        tJ, tSee = w("promise", "Jupiter"), w("promise", "see")
        t3, tPull, tNever = w("l3", "hides"), w("l3", "reaches"), w("l3", "never")
        tDraw, tEq, tPt = w("l45", "Draw"), w("l45", "equal"), w("l45", "point")
        tTwoPl, t60a, t60b = w("l45", "two", 2), w("l45", "Sixty"), w("l45", "sixty", 2)
        tBlend, tAim, tLap = w("l45", "blend"), w("l45", "aimed"), w("l45", "lap")
        tFive, tYear, tL = w("name", "Five"), w("name", "year"), w("name", "L1")
        out = self.S1[0] + 0.05
        jang = math.radians(150)
        swarm = []
        for c in (jang + TH4, jang - TH4):
            m = 420
            da_ = np.clip(rng.normal(0, 0.2, m), -0.48, 0.48)
            dr_ = rng.normal(0, 0.11, m) * np.sqrt(1 - (da_ / 0.5) ** 2)
            swarm.append((c + da_, RJ + dr_, rng.uniform(0, 1, m)))
        self.swarm = swarm

        def fx():
            t = self.t()
            g = VGroup()
            if not self.map_on(t):
                return g
            a_all = gate(t, -1, 0, out - 0.45, out) if t > 60 else 1.0
            F, S, k = self.view(t)
            P = lambda p: self.mp(p, t)
            sunp = P(V(0, 0))
            # orbit-flow dust: everything is falling around the Sun
            ang = da + 0.075 * dw * t
            pts = np.stack([dr * np.cos(ang), dr * np.sin(ang), np.zeros(n)], 1)
            scr = np.array([P(q) for q in pts])
            tail = np.array([P(rot2(q, -0.07 * dw[i] - 0.004)) for i, q in enumerate(pts)])
            ad = a_all * sm((t - 9.0) / 3.0)
            for ci, col in enumerate((DIM, ICE, INK)):
                sel = dcol == ci
                g.add(segments(tail[sel], scr[sel], stroke_color=col, stroke_width=2.4, stroke_opacity=0.35 * ad))
            # Earth's lane
            lane_a = a_all * (0.35 + 0.65 * sm((t - 10.4) / 2.0))
            lane = Circle(radius=RE * k, stroke_color=ICE, stroke_width=2.0 * min(k, 1.6),
                          stroke_opacity=0.3 * lane_a).move_to(P(V(0, 0)))
            g.add(lane)
            # Jupiter's lane + swarms (promise)
            aj = a_all * gate(t, tJ - 0.6, tJ + 0.4, self.PAN1, self.PAN1 + 1.2)
            if aj > 0:
                g.add(Circle(radius=RJ * k, stroke_color=JUP_C, stroke_width=1.6, stroke_opacity=0.28 * aj).move_to(sunp))
                jp = P(RJ * V(math.cos(jang), math.sin(jang)))
                g.add(planet(jp, 0.24 * k * 1.4, JUP_C, sunp - jp, aj, rim=JUP_C))
                g.add(label("JUPITER", jp + V(0, -0.42), 20, JUP_C, aj))
                grow = sm((t - w("promise", "keeps")) / 1.6)
                for angs, rads, rr in swarm:
                    sel = rr < grow
                    pp = np.stack([rads[sel] * np.cos(angs[sel]), rads[sel] * np.sin(angs[sel]), 0 * rads[sel]], 1)
                    if len(pp):
                        sp = np.array([P(q) for q in pp])
                        g.add(segments(sp, sp + V(0.012, 0.008), stroke_color=INK, stroke_width=3.2,
                                       stroke_opacity=0.7 * aj))
                aq = aj * gate(t, tSee - 0.3, tSee + 0.2, self.PAN1, self.PAN1 + 0.6)
                if aq > 0:
                    for c in (jang + TH4, jang - TH4):
                        qp = P(RJ * V(math.cos(c), math.sin(c)))
                        g.add(halo(qp, 0.2, CY, 0.25 * aq, 4, 2.2), label("?", qp, 44, CY, aq, MATH_FONT))
            # the Sun (and, in the close-up, its light washing in from the left)
            if k > 1.3:
                g.add(wash(sunp, 2.4 * k, 24.0, SUN_C, 0.1 * min(1, (k - 1.3) / 2), 40))
            g.add(sun_mob(sunp, 0.36 * min(k, 1.35), t, a_all))
            # Earth
            ep = P(E)
            g.add(planet(ep, 0.17 * k, EARTH_C, sunp - ep, a_all))
            # hook: the craft beside Earth, engines off, parked... then falling away
            ah = gate(t, -1, 0, w("hook", "falling"), w("claim", "five") - 0.2)
            if ah > 0:
                c0 = E + V(-0.2, 0.19)
                u = sm((t - w("hook", "Sounds") - 0.2) / 6.5)
                arr = sm(t / (w("hook", "off") + 0.4))  # flying in, braking to a stop beside Earth
                fly = V(-0.55, -0.16) * (1 - arr) ** 2
                cp = c0 + fly + V(-0.33, 0.5) * u + V(-0.22, 0.75) * u * u
                if u > 0:
                    path = [P(c0 + V(-0.33, 0.5) * v + V(-0.22, 0.75) * v * v) for v in np.linspace(0, u, 30)]
                    g.add(trail(path, ROSE, 3.5, ah * 0.9))
                ex = gate(t, -1, 0, w("hook", "off") + 0.05, w("hook", "off") + 0.55)
                if ex > 0:
                    dirn = np.array([0.96, 0.27, 0.0])
                    base = P(cp) - dirn * 0.07 * k
                    fl = 1 + 0.15 * math.sin(37 * t)
                    for j in range(16):
                        g.add(disc(base - dirn * 0.0125 * k * j * fl, 0.0042 * k * (16 - j) ** 0.6, CY, 0.16 * ex * ah))
                g.add(craft(P(cp), 0.62 * k / 2, 0.27 * (1 - arr) + 0.35 * u, ah))
                ab = gate(t, w("hook", "one") - 0.1, w("hook", "spot"), w("hook", "Sounds") + 0.3, w("hook", "Sounds") + 0.9)
                if ab > 0:
                    col = mix(CY, ROSE, sm((t - w("hook", "Sounds")) / 0.3))
                    cc = P(c0)
                    hs = 0.13 * k * (1 + 0.06 * math.sin(6 * t) * (t > w("hook", "Forever")))
                    for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                        corner = cc + V(sx * hs, sy * hs)
                        g.add(poly([corner + V(-sx * hs * 0.45, 0), corner, corner + V(0, -sy * hs * 0.45)], col, 3, ab))
            # beacons
            for i in range(1, 6):
                if t < pop[i]:
                    continue
                ab = a_all * sm((t - pop[i]) / 0.3)
                if 42.0 < t < self.PAN2:
                    continue
                if self.PAN2 - 0.2 <= t < self.S1[0] + 1:  # second visit: L1, L2 known; L3 then L4/L5 return
                    ab = a_all * {1: 1.0, 2: 1.0, 3: sm((t - t3) / 0.6), 4: sm((t - tPt) / 0.4), 5: sm((t - tTwoPl - 0.6) / 0.4)}[i]
                elif t < 43:
                    if i in (1, 2, 3):
                        ab *= 1 - 0.55 * sm((t - tTwo) / 0.6)
                sz = 1.0 + 0.45 * bump(t, pop[i], 0.45) + 0.3 * bump(t, tP + 0.15 * i, 0.5)
                if t < 43 and i in (4, 5):
                    sz += 0.3 * sm((t - tTwo) / 0.6)
                if t >= self.PAN2:
                    sz += 0.35 * bump(t, tFive + 0.1 * i, 0.5)
                col = CY
                if t < 43 and i in (4, 5):
                    col = mix(CY, LIME, gate(t, tSafe - 0.2, tSafe + 0.4, tJ - 0.2, tJ + 0.6))
                g.add(beacon(P(B[i]), sz, t, ab, col))
                if t >= tL - 0.1 and t > 120:
                    off = {1: V(-0.05, 0.36), 2: V(0.12, 0.36), 3: V(-0.42, 0.0), 4: V(0.42, 0.12), 5: V(0.42, -0.12)}[i]
                    al = ab * sm((t - (tL + 0.14 * (i - 1))) / 0.3)
                    g.add(label(f"L{i}", P(B[i]) + rot2(off, 0), 30, CY, al))
                if tYear - 0.2 <= t and t > 120:
                    fr = sm((t - tYear + 0.1) / 1.1)
                    ar_ = ab * gate(t, tYear - 0.3, tYear, tYear + 2.4, tYear + 3.0)
                    if ar_ > 0:
                        g.add(ring_clock(P(B[i]), 0.3, fr, CY, ar_))
            # Webb by L2 (claim)
            aw = a_all * gate(t, tw - 0.3, tw + 0.3, tTwo, tTwo + 0.6)
            if aw > 0:
                wp = P(B[2] + V(0.32, -0.36))
                g.add(webb(wp, 0.62 + 0.1 * bump(t, tw, 0.6), aw), label("WEBB", wp + V(0.0, -0.36), 20, GOLD, aw))
            # promise: the two hills
            ahl = a_all * gate(t, tHills - 0.3, tHills + 0.5, self.PAN1, self.PAN1 + 1.2)
            if ahl > 0:
                hc = mix(ICE, LIME, sm((t - tSafe) / 0.5))
                for c in (TH4, -TH4):
                    for j, (dang, h) in enumerate(((0.12, 0.09), (0.22, 0.17), (0.33, 0.25), (0.45, 0.33))):
                        grow = sm((t - tHills - 0.12 * j) / 0.5)
                        if grow > 0:
                            pts = [P(q) for q in banana(c, RE, dang * grow, h * grow)]
                            g.add(poly(pts, hc, 2.2, ahl * (0.65 - 0.12 * j)))
                # a marble that 'should' roll off
                um = sm((t - tRoll + 0.25) / 1.1)
                am = ahl * gate(t, tRoll - 0.6, tRoll - 0.3, tSafe - 0.3, tSafe + 0.2)
                if am > 0:
                    mp0 = B[4]
                    mp1 = B[4] + V(*(RN * 0.62)) + V(*(TN * 0.1))
                    q = mp0 + (mp1 - mp0) * um * um
                    g.add(disc(P(q), 0.07, INK, am), disc(P(q) + V(-0.02, 0.02), 0.025, WHITE, am))
                    if um > 0.05:
                        g.add(trail([P(mp0 + (mp1 - mp0) * v * v) for v in np.linspace(0, um, 12)], ROSE, 3, am))
            # l3: the far side, Earth's faint pull across, the blocked view
            if t > 100:
                ap = a_all * gate(t, tPull - 0.2, tPull + 0.6, tNever + 0.2, tNever + 0.8)
                if ap > 0:
                    a3, e3 = P(B[3]), ep
                    ph = (t * 1.3) % 1.0
                    g.add(dashed(e3, a3, ICE, 2.2, 0.55 * ap, phase=t * 0.6))
                    g.add(disc(e3 + (a3 - e3) * ph, 0.05, ICE, ap * (1 - ph)))
                ae = a_all * gate(t, tNever - 0.2, tNever + 0.3, PH["l45"], PH["l45"] + 0.5)
                if ae > 0:
                    d = (sunp - ep)
                    d = d / np.linalg.norm(d)
                    hit = sunp - d * 0.42
                    g.add(dashed(ep + d * 0.22, hit, INK, 2.4, 0.8 * ae, phase=-t))
                    x = 0.12
                    g.add(Line(hit + V(-x, -x), hit + V(x, x), stroke_color=ROSE, stroke_width=5, stroke_opacity=ae),
                          Line(hit + V(-x, x), hit + V(x, -x), stroke_color=ROSE, stroke_width=5, stroke_opacity=ae))
                # l45: the equal triangles, 60 degrees, the two pulls
                at_ = a_all * gate(t, tDraw - 0.2, tDraw, tLap + 0.9, tLap + 1.5)
                if at_ > 0:
                    S0, E0, L4, L5 = V(0, 0), E, B[4], B[5]
                    sides = [(S0, E0, tDraw), (E0, L4, tDraw + 0.45), (L4, S0, tDraw + 0.9)]
                    for a_, b_, ts in sides:
                        u = sm((t - ts) / 0.5)
                        if u > 0:
                            g.add(poly([P(a_), P(a_ + (b_ - a_) * u)], INK, 3, 0.75 * at_))
                    am5 = sm((t - tTwoPl) / 0.8)
                    if am5 > 0:
                        L5m = V(L4[0], L4[1] * (1 - 2 * am5))
                        g.add(poly([P(E0), P(L5m), P(S0)], INK, 3, 0.6 * at_))
                    atk = at_ * sm((t - tEq) / 0.4)
                    for a_, b_ in ((S0, E0), (E0, L4), (L4, S0)):
                        mid, d = (a_ + b_) / 2, (b_ - a_) / np.linalg.norm(b_ - a_)
                        nrm = V(-d[1], d[0]) * 0.13
                        g.add(poly([P(mid - nrm), P(mid + nrm)], CY, 4, atk))
                    for k_, (ta, sgn, word) in enumerate(((t60a, 1, "AHEAD"), (t60b, -1, "BEHIND"))):
                        aa = at_ * sm((t - ta) / 0.5)
                        if aa > 0:
                            arc = [P(0.85 * V(math.cos(q), math.sin(q))) for q in np.linspace(0, sgn * TH4 * aa, 20)]
                            g.add(poly(arc, CY, 4, aa))
                            lp = P(1.62 * V(math.cos(sgn * TH4 / 2), math.sin(sgn * TH4 / 2)))
                            g.add(label("60°", lp, 30, CY, aa), label(word, lp + V(0.0, 0.32 * sgn), 18, CY, 0.8 * aa))
                    ab_ = at_ * sm((t - tBlend + 0.4) / 0.5)
                    if ab_ > 0:
                        p4 = P(L4)
                        ds = (sunp - p4) / np.linalg.norm(sunp - p4) * 1.35
                        de = (ep - p4) / np.linalg.norm(ep - p4) * 0.55
                        bl = sm((t - tBlend - 0.3) / 0.9)
                        g.add(arrow(p4, p4 + ds, SUN_C, 6, ab_ * (1 - 0.6 * bl)), arrow(p4, p4 + de, ICE, 6, ab_ * (1 - 0.6 * bl)))
                        if bl > 0:
                            g.add(dashed(p4 + ds, p4 + ds + de, DIM, 2, 0.6 * bl * ab_), dashed(p4 + de, p4 + ds + de, DIM, 2, 0.6 * bl * ab_))
                            g.add(arrow(p4, p4 + (ds + de) * bl, CY, 7, ab_))
                        aim = at_ * sm((t - tAim) / 0.6)
                        if aim > 0:
                            res = ds + de
                            # the resultant points at the balance point of the (exaggerated) pair, on the Sun-Earth line
                            s_ = -p4[1] / res[1] if abs(res[1]) > 1e-6 else 1.0
                            tgt = p4 + res * s_
                            g.add(dashed(p4 + res, tgt, CY, 2.4, 0.8 * aim, phase=-t))
                            g.add(halo(tgt, 0.06, CY, 0.4 * aim, 3, 2.5), disc(tgt, 0.05, CY, aim))
                        alp = at_ * sm((t - tLap + 0.5) / 0.4)
                        if alp > 0:
                            cp = p4 + V(0.62, 0.05)
                            g.add(ring_clock(cp, 0.22, sm((t - tLap + 0.4) / 1.0), CY, alp),
                                  label("365 DAYS", cp + V(0.82, 0), 22, CY, alp))
            return g

        self.zr(fx, 5)

    def build_hook_text(self):
        words = ["Can", "you", "park", "in", "space?"]
        full = Text(" ".join(words), font=MATH_FONT, font_size=58, color=INK).to_corner(UL, buff=0.55)
        row, i0 = VGroup(), 0
        for s_ in words:
            row.add(VGroup(*full[i0:i0 + len(s_)]))
            i0 += len(s_)
        for k, m in enumerate(row):
            t0 = w("hook", words[k].strip("?"))
            m.set_z_index(30)
            self.pin(m)
            self.win(VGroup(glow(m, CY, 0.12, 0.18), m), t0 - 0.05, w("claim", "five") - 0.05, 0.12)
        cursor = Rectangle(width=0.06, height=0.7, stroke_width=0, fill_color=CY, fill_opacity=1)

        def cur():
            t = self.t()
            g = VGroup()
            if t > w("hook", "Switch"):
                return g
            k = sum(1 for wd in words if w("hook", wd.strip("?")) <= t)
            x = row[k - 1].get_right()[0] + 0.12 if k else row[0].get_left()[0]
            if int(t * 2.4) % 2 == 0 or (k and t - w("hook", words[k - 1].strip("?")) < 0.3):
                c = cursor.copy().move_to(V(x, row.get_center()[1]))
                g.add(self.screen(c))
            return g

        self.zr(cur, 31)
        title = Text("Lagrange points", font=MATH_FONT, font_size=64, color=INK)
        sub = Text("after Joseph-Louis Lagrange, 1772", font=MATH_FONT, font_size=30, color=DIM, slant=ITALIC)
        card = VGroup(title, sub).arrange(DOWN, aligned_edge=LEFT, buff=0.16).to_corner(UL, buff=0.6)
        self.text(VGroup(glow(title, CY, 0.14, 0.2), card), w("name", "named") - 0.1, self.S1[0] - 0.3, z=30)

    # ================= the running track -> the orbits (track, wonder) =================
    def build_track(self):
        lanes_r = [1.25, 1.85, 2.45]
        bounds = [0.95, 1.55, 2.15, 2.75]
        Ls0 = 2.6
        t_run, t_orb, t_morph0, t_morph1 = w("track", "Runners"), w("track", "closer"), w("track", "Orbits"), w("track", "closer") - 0.2
        YRS = 7.0
        T = [0.2408, 1.0, 1.8808]
        vrun = 1.65
        cols = [MERC_C, EARTH_C, MARS_C]
        names = ["MERCURY", "EARTH", "MARS"]
        tMerc, tMars = w("track", "Mercury"), w("track", "Mars")
        tOne, tHow = w("wonder", "one"), w("wonder", "How")
        tCl, tFar, tTak, tBy = w("wonder", "closer"), w("wonder", "farther"), w("wonder", "taken"), w("wonder", "Earth", 2)
        t_end = self.TR1 + 0.5

        def Ls(t):
            return Ls0 * (1 - sm((t - t_morph0) / (t_morph1 - t_morph0)))

        def stadium(prog, r, L):
            per = 4 * L + TAU * r
            s = (prog % 1.0) * per
            # start at the bottom-left of the lower straight, running anticlockwise (to the right)
            if s < 2 * L:
                return V(-L + s, -r)
            s -= 2 * L
            if s < PI * r:
                a = -PI / 2 + s / r
                return V(L + r * math.cos(a), r * math.sin(a))
            s -= PI * r
            if s < 2 * L:
                return V(L - s, r)
            s -= 2 * L
            a = PI / 2 + s / r
            return V(-L + r * math.cos(a), r * math.sin(a))

        def prog(i, t):
            r = lanes_r[i]
            per0 = 4 * Ls0 + TAU * r
            p0 = 0.0
            rate_run = vrun / per0
            if t < t_run:
                return p0
            tm = min(t, t_morph0)
            p = p0 + (tm - t_run) * rate_run
            if t <= t_morph0:
                return p
            tk = min(t, t_orb)
            p += (tk - t_morph0) * rate_run
            if t <= t_orb:
                return p
            # blend into Kepler rates
            kep = 1.0 / (YRS * T[i])
            dt = t - t_orb
            blend = min(dt, 1.0)
            return p + rate_run * blend * (1 - blend / 2) + kep * (dt - blend * (1 - blend / 2))

        p_orb = [prog(i, t_orb) for i in range(3)]

        def fx():
            t = self.t()
            g = VGroup()
            if not (self.PAN1 - 0.2 <= t <= t_end):
                return g
            L = Ls(t)
            surf = 1 - sm((t - t_morph0) / 1.2)
            c = TRK
            if surf > 0:
                outer = [c + stadium(q, bounds[-1], L) for q in np.linspace(0, 1, 90)]
                inner = [c + stadium(q, bounds[0], L) for q in np.linspace(0, 1, 90)]
                g.add(Polygon(*outer, stroke_width=0, fill_color=mix(BG, ROSE, 0.3), fill_opacity=0.85 * surf),
                      Polygon(*inner, stroke_width=0, fill_color=mix(BG, ICE, 0.07), fill_opacity=0.9 * surf))
                for b in bounds:
                    g.add(poly([c + stadium(q, b, L) for q in np.linspace(0, 1, 90)], INK, 2.2, 0.75 * surf))
                g.add(poly([c + V(-L, -bounds[0]), c + V(-L, -bounds[-1])], INK, 5, surf))
            lane_a = sm((t - t_morph0) / 1.5)
            if lane_a > 0:
                for i, r in enumerate(lanes_r):
                    hl = 0.0
                    if i == 1:
                        hl = gate(t, tOne - 0.4, tOne + 0.2, t_end - 0.4, t_end)
                    colr = mix(ICE, CY, hl)
                    dim = 1.0 if t < tOne else (1.0 if i == 1 else 0.45)
                    g.add(Circle(radius=r, stroke_color=colr, stroke_width=2 + 3 * hl, stroke_opacity=(0.3 + 0.5 * hl) * lane_a * dim).move_to(c))
                    if hl > 0:
                        g.add(Circle(radius=r, stroke_color=CY, stroke_width=14, stroke_opacity=0.08 * hl).move_to(c))
                g.add(sun_mob(c, 0.34, t, sm((t - t_orb) / 0.8)))
            for i, r in enumerate(lanes_r):
                p = prog(i, t)
                pos = c + stadium(p, r, L)
                pl = sm((t - t_orb) / 0.8)
                dim = 1.0 if t < tOne else (1.0 if i == 1 else 0.4)
                if pl < 1:
                    hist = [c + stadium(p - 0.012 * j, r, L) for j in range(8)]
                    g.add(trail(hist[::-1], ICE, 3, (1 - pl) * 0.8))
                    g.add(disc(pos, 0.085, INK, 1 - pl), disc(pos + V(0, 0.0), 0.05, ICE, 1 - pl))
                if pl > 0:
                    rr = [0.09, 0.15, 0.12][i]
                    hist = [c + stadium(p - 0.02 * j, r, 0.0) for j in range(10)]
                    g.add(trail(hist[::-1], cols[i], 3, 0.6 * pl * dim))
                    g.add(planet(pos, rr, cols[i], c - pos, pl * dim))
                    if i == 0:
                        al = gate(t, tMerc - 0.3, tMerc + 0.1, tOne, tOne + 0.5)
                        if al > 0:
                            g.add(label("MERCURY", pos + V(0, 0.27), 18, MERC_C, al))
                    if i == 2:
                        al = gate(t, tMars - 0.3, tMars + 0.1, tOne, tOne + 0.5)
                        if al > 0:
                            g.add(label("MARS", pos + V(0, 0.3), 18, MARS_C, al))
                    if i == 1:
                        al = gate(t, tMerc - 0.3, tMerc + 0.1, tHow - 0.6, tHow - 0.2)
                        if al > 0:
                            g.add(label("EARTH", pos + V(0, 0.32), 18, ICE, al))
            # lap counters (sped up): Mercury four laps to Earth's one
            al = gate(t, tMerc - 0.3, tMerc + 0.2, tOne - 0.2, tOne + 0.4)
            if al > 0:
                box = c + V(4.75, 1.8)
                laps = [prog(i, t) - p_orb[i] for i in range(3)]
                rows = [("MERCURY", f"{max(0, int(laps[0] + 1e-6))}", MERC_C, 1.0),
                        ("EARTH", f"{max(0, int(laps[1] + 1e-6))}", ICE, 1.0),
                        ("MARS", "1.9 YEARS" if t > tMars else f"{max(0, int(laps[2]))}", MARS_C, 1.0)]
                g.add(RoundedRectangle(corner_radius=0.15, width=3.1, height=1.75, stroke_width=0, fill_color=PANEL,
                                       fill_opacity=0.9 * al).move_to(box + V(0.25, -0.55)))
                g.add(label("LAPS", box + V(1.3, 0.05), 16, DIM, al))
                for j, (nm, v, colr, _) in enumerate(rows):
                    y = -0.42 * (j + 1) + 0.05
                    g.add(disc(box + V(-0.95, y), 0.07, colr, al), label(nm, box + V(-0.2, y), 20, INK, al)
                          .align_to(box + V(-0.75, y), LEFT))
                    vv = label(v, box + V(1.45, y), 22 if len(v) < 3 else 18, colr, al)
                    vv.align_to(box + V(1.62, y), RIGHT)
                    g.add(vv)
            # wonder: the one-year lane, the question craft, the two that fail, FULL
            ay = gate(t, tOne - 0.2, tOne + 0.3, tHow + 0.4, tHow + 0.9)
            if ay > 0:
                ep = c + stadium(prog(1, t), lanes_r[1], 0.0)
                g.add(label("1 YEAR", c + V(0, lanes_r[1] + 0.32), 26, CY, ay))
            if t > tHow - 0.3:
                pe = prog(1, t)
                ang_e = -PI / 2 + TAU * pe
                aq = gate(t, tHow - 0.2, tHow + 0.3, tCl - 0.1, tCl + 0.4)
                if aq > 0:
                    qp = c + 1.62 * V(math.cos(ang_e + 0.2), math.sin(ang_e + 0.2))
                    rg = (t - w("wonder", "could")) / 0.8
                    if 0 <= rg < 1:
                        g.add(Circle(radius=0.2 + 0.9 * rg, stroke_color=CY, stroke_width=5 * (1 - rg) + 0.5,
                                     stroke_opacity=1 - rg).move_to(qp), halo(qp, 0.3, CY, 0.35 * (1 - rg), 4, 2.5))
                    g.add(craft(qp, 1.2, ang_e, aq), label("?", qp + V(0, 0.33), 40, CY, aq, MATH_FONT))
                for (tt0, r_to, sgn) in ((tCl, 1.52, 1), (tFar, 2.18, -1)):
                    a2 = gate(t, tt0 - 0.2, tt0 + 0.2, t_end - 0.5, t_end)
                    if a2 <= 0:
                        continue
                    a0 = -PI / 2 + TAU * prog(1, tt0) + 0.2 * (sgn > 0) - 0.2 * (sgn < 0)
                    kep = TAU / (YRS * (r_to / lanes_r[1]) ** 1.5)
                    angs = [a0 + kep * max(0, tt - tt0) for tt in np.linspace(max(tt0, t - 1.6), t, 14)]
                    hist = [c + r_to * V(math.cos(q), math.sin(q)) for q in angs]
                    g.add(trail(hist, ROSE, 3, 0.8 * a2), craft(hist[-1], 1.0, angs[-1], a2, glowc=ROSE))
                af = gate(t, tTak - 0.2, tTak + 0.1, t_end - 0.4, t_end)
                if af > 0:
                    ep = c + stadium(pe, lanes_r[1], 0.0)
                    d = (ep - c) / np.linalg.norm(ep - c)
                    sp = ep + d * 0.55
                    sc = 1 + 0.35 * bump(t, tTak, 0.4) + 0.2 * bump(t, tBy, 0.4)
                    sign = RoundedRectangle(corner_radius=0.06, width=0.95 * sc, height=0.42 * sc, stroke_color=INK,
                                            stroke_width=2, fill_color=ROSE, fill_opacity=0.95 * af,
                                            stroke_opacity=af).move_to(sp)
                    g.add(halo(sp, 0.25, ROSE, 0.2 * af, 3, 2.2), sign, label("FULL", sp, 24 * sc, INK, af))
            return g

        self.zr(fx, 6)

    # ================= the chart near Earth: the force balance (l1, l2) =================
    def build_force(self):
        c = FRC
        E2, P1, P2 = c + V(1.7, 0), c + V(-0.9, 0), c + V(4.3, 0)
        on0, on1 = self.TR1 + 0.4, self.PAN2 + 1.9
        tWatch = w("l1", "Watch")
        tPark, tSun, tOwn, tTug, tWeak, tSlow, tPace = (w("l1", "Park"), w("l1", "Sun"), w("l1", "On"), w("l1", "tugs"),
                                                        w("l1", "weaken"), w("l1", "slow"), w("l1", "pace"))
        tTry, tAl, tHere, tExtra, tAgain = w("l2", "try"), w("l2", "Alone"), w("l2", "here"), w("l2", "extra"), w("l2", "lap")
        tBoth, tMil, tMoon = w("l2", "Both"), w("l2", "million"), w("l2", "four")
        SL1, SL2, EA = 2.3, 2.12, 0.85

        def fx():
            t = self.t()
            g = VGroup()
            if not (on0 <= t <= on1):
                return g
            # the Sun's light from far off the left edge
            g.add(wash(c + V(-13.6, 0), 3.0, 11.5, SUN_C, 0.26 * gate(t, on0, on0 + 0.3, self.PAN2 - 0.3, self.PAN2 + 0.2)))
            sl = gate(t, PH["l1"] - 0.3, PH["l1"] + 0.5, tBoth - 0.6, tBoth - 0.1)
            if sl > 0:
                lab = label("TO THE SUN, 100× FARTHER", c, 20, SUN_C, 0.85 * sl)
                lab.align_to(c + V(-5.05, 0), LEFT).set_y(c[1] + 2.85)
                g.add(arrow(c + V(-5.25, 2.85), c + V(-6.45, 2.85), SUN_C, 4, 0.8 * sl), lab)
            # lanes with chevrons flowing 'up' (the direction of orbit)
            for x in (P1[0], E2[0], P2[0]):
                g.add(poly([V(x, c[1] - 2.55), V(x, c[1] + 3.3)], ICE, 1.6, 0.16))
                for j in range(7):
                    y = c[1] - 2.4 + ((j * 0.85 + 0.55 * t) % 5.6)
                    g.add(poly([V(x - 0.09, y - 0.07), V(x, y), V(x + 0.09, y - 0.07)], ICE, 2, 0.28))
            # Moon's orbit + 'about four times'
            am = sm((t - tMoon + 0.4) / 0.6)
            rm = 2.6 / 3.92
            if am > 0:
                g.add(Circle(radius=rm, stroke_color=INK, stroke_width=1.6, stroke_opacity=0.45 * am).move_to(E2))
                mo = E2 + rm * V(math.cos(0.9 * t), math.sin(0.9 * t))
                g.add(disc(mo, 0.06, "#CFCBC4", am))
            g.add(planet(E2, 0.55, EARTH_C, V(-1, 0)), label("EARTH", E2 + V(0, -0.88), 20, ICE, 0.9))
            aw = gate(t, tWatch - 0.3, tWatch + 0.3, on1 - 1.0, on1 - 0.4)
            if aw > 0:
                for p_ in (P1, P2):
                    g.add(beacon(p_, 0.9, t, 0.55 * aw * (1 - sm((t - tPark - 1.2) / 0.6)), CY, sign=False))
            # the L1 craft
            ar1 = sm((t - tPark) / 1.3)
            if ar1 > 0:
                cp = P1 + V(0, 3.4) * (1 - sm((t - tPark) / 1.3))
                g.add(craft(cp, 1.9, 0, ar1))
                # alone: races ahead (360 days)
                ag = gate(t, tOwn - 0.1, tOwn + 0.3, tTug, tTug + 0.6)
                if ag > 0:
                    u = sm((t - tOwn) / 2.4)
                    gp = P1 + V(0, 2.4 * u)
                    g.add(trail([P1 + V(0, 2.4 * v) for v in np.linspace(0, u, 12)], ROSE, 3, ag),
                          craft(gp, 1.5, 0, 0.55 * ag, glowc=ROSE))
                # Sun pull, weakened by Earth's tug
                asn = sm((t - tSun) / 0.5) * gate(t, -1, 0, on1 - 1.0, on1 - 0.4)
                we = sm((t - tWeak) / 1.0)
                L_s = SL1 - EA * we
                g.add(arrow(P1, P1 + V(-L_s, 0), SUN_C, 7, asn))
                if we > 0 and we < 1:
                    g.add(dashed(P1 + V(-L_s, 0), P1 + V(-SL1, 0), SUN_C, 2, 0.6 * (1 - we)))
                ae = sm((t - tTug) / 0.5) * gate(t, -1, 0, on1 - 1.0, on1 - 0.4)
                g.add(arrow(P1 + V(0, 0.22), P1 + V(EA * (1 - 0.0 * we), 0.22), ICE, 6, ae * (1 - 0.5 * we)))
                if ae > 0:
                    g.add(label("SUN", P1 + V(-L_s * 0.55, 0.3), 18, SUN_C, asn), label("EARTH", P1 + V(0.45, 0.48), 18, ICE, ae))
                # lap clock
                ac = sm((t - tOwn - 0.3) / 0.4) * gate(t, -1, 0, on1 - 1.0, on1 - 0.4)
                if ac > 0:
                    days = 365 - 5 * sm((t - tOwn - 0.3) / 0.8) + 5 * sm((t - tSlow) / 1.4)
                    colr = mix(ROSE, CY, sm((t - tSlow - 1.0) / 0.4))
                    cc = P1 + V(-0.75, -1.2)
                    lab = label(f"{days:.0f} DAYS", cc, 26, colr, ac)
                    g.add(ring_clock(cc, 0.3, days / 371, colr, ac), lab.align_to(cc + V(0.45, 0), LEFT))
            # the L2 craft
            ar2 = sm((t - tTry) / 1.3)
            if ar2 > 0:
                cp = P2 + V(0, 3.4) * (1 - sm((t - tTry) / 1.3))
                g.add(craft(cp, 1.5, 0, ar2))
                ag = gate(t, tAl - 0.1, tAl + 0.3, tHere, tHere + 0.6)
                if ag > 0:
                    u = sm((t - tAl) / 2.2)
                    gp = P2 + V(0, -2.0 * u)
                    g.add(trail([P2 + V(0, -2.0 * v) for v in np.linspace(0, u, 12)], ROSE, 3, ag),
                          craft(gp, 1.5, 0, 0.55 * ag, glowc=ROSE))
                asn = sm((t - tHere) / 0.5) * gate(t, -1, 0, on1 - 1.0, on1 - 0.4)
                ex = sm((t - tExtra) / 0.9)
                g.add(arrow(P2, P2 + V(-SL2, 0), SUN_C, 7, asn))
                ae = sm((t - tHere - 0.4) / 0.5) * gate(t, -1, 0, on1 - 1.0, on1 - 0.4)
                a0 = P2 + V(0, 0.22) + (V(-SL2, -0.22)) * ex
                g.add(arrow(a0, a0 + V(-EA, 0), ICE, 6, ae))
                ac = sm((t - tAl - 0.3) / 0.4) * gate(t, -1, 0, on1 - 1.0, on1 - 0.4)
                if ac > 0:
                    days = 365 + 6 * sm((t - tAl - 0.3) / 0.8) - 6 * sm((t - tAgain + 0.6) / 1.2)
                    colr = mix(ROSE, CY, sm((t - tAgain + 0.2) / 0.4))
                    cc = P2 + V(-0.75, -1.2)
                    lab = label(f"{days:.0f} DAYS", cc, 26, colr, ac)
                    g.add(ring_clock(cc, 0.3, days / 371, colr, ac), lab.align_to(cc + V(0.45, 0), LEFT))
            # keeping pace: a level line
            lv1 = sm((t - tPace + 0.2) / 0.6) * gate(t, -1, 0, on1 - 1.0, on1 - 0.4)
            lv2 = sm((t - tAgain) / 0.6) * gate(t, -1, 0, on1 - 1.0, on1 - 0.4)
            if lv1 > 0:
                g.add(dashed(P1 + V(0.2, 0), E2 + V(-0.45, 0), CY, 3, 0.9 * lv1, phase=-0.4 * t))
            if lv2 > 0:
                g.add(dashed(E2 + V(0.45, 0), P2 + V(-0.2, 0), CY, 3, 0.9 * lv2, phase=-0.4 * t))
            # distances
            ad = sm((t - tBoth) / 0.6) * gate(t, -1, 0, on1 - 1.0, on1 - 0.4)
            if ad > 0:
                y = -2.25
                for a_, b_ in ((P1, E2), (E2, P2)):
                    g.add(poly([V(a_[0], c[1] + y), V(b_[0], c[1] + y)], INK, 2.2, 0.8 * ad))
                    for x in (a_[0], b_[0]):
                        g.add(poly([V(x, c[1] + y - 0.12), V(x, c[1] + y + 0.12)], INK, 2.2, 0.8 * ad))
                    num = 1.5 * sm((t - tMil + 0.6) / 1.0)
                    g.add(label(f"{num:.1f} MILLION KM", V((a_[0] + b_[0]) / 2, c[1] + y - 0.32), 20, INK, ad))
                if am > 0:
                    for j in range(1, 5):
                        x = max(E2[0] - rm * j, P1[0])
                        aj = am * sm((t - tMoon - 0.15 * j) / 0.3)
                        g.add(poly([V(x, c[1] + y - 0.2), V(x, c[1] + y + 0.2)], "#CFCBC4", 3, aj))
                        g.add(label(f"{j}", V(x, c[1] + y + 0.36), 18, "#CFCBC4", aj))
                    ml = label("4 MOON DISTANCES", c, 18, "#CFCBC4", am)
                    g.add(ml.align_to(V(P1[0] - 0.25, 0), RIGHT).set_y(c[1] + y))
            return g

        self.zr(fx, 6)

    # ================= Webb: circling L2, burns, the broom (webb) =================
    def build_webb(self):
        c = FRC
        t0, t1 = self.S1[1], self.S2[0] + 0.5
        L2p = c + V(1.6, 0.35)
        Ep = c + V(-4.6, -0.6)
        tCirc, tFire, tWeeks, tBroom, tThree, tBrake = (w("webb", "circles"), w("webb", "fires"), w("webb", "weeks"),
                                                       w("webb", "broom"), w("webb", "Three"), w("webb", "Parking"))
        burns = [tFire + 0.15 + 1.45 * k for k in range(6)]

        def halo_pt(q):
            return L2p + rot2(V(1.75 * math.cos(q), 0.72 * math.sin(q)), -0.18)

        def fx():
            t = self.t()
            g = VGroup()
            if not (t0 <= t <= t1):
                return g
            a = gate(t, t0, t0 + 0.5, t1 - 0.5, t1)
            g.add(planet(Ep, 0.5, EARTH_C, V(-1, 0.2), a), label("EARTH", Ep + V(0, -0.78), 20, ICE, a))
            g.add(dashed(Ep + V(0.5, 0.05), L2p + V(-0.3, 0), DIM, 2, 0.35 * a, phase=-0.3 * t))
            g.add(beacon(L2p, 1.25, t, a), label("L2", L2p + V(0.0, 0.48), 26, CY, a))
            ah = a
            if ah > 0:
                pts = [halo_pt(q) for q in np.linspace(0, TAU, 80)]
                g.add(poly(pts, ICE, 9, 0.08 * ah), poly(pts, ICE, 2.4, 0.55 * ah))
                q = 1.2 * (t - tCirc)
                wp = halo_pt(q)
                hist = [halo_pt(q - 0.05 * j) for j in range(16)][::-1]
                g.add(trail(hist, GOLD, 3, 0.8 * ah), webb(wp, 1.25, ah))
                for tb in burns:
                    age = t - tb
                    if 0 <= age < 0.7:
                        f = age / 0.7
                        g.add(Circle(radius=0.08 + 0.4 * f, stroke_color=CY, stroke_width=4 * (1 - f) + 0.5,
                                     stroke_opacity=(1 - f) * ah).move_to(halo_pt(1.2 * (tb - tCirc))))
                        g.add(disc(halo_pt(1.2 * (tb - tCirc)), 0.09 * (1 - f), WHITE, (1 - f) * ah))
            ak = a * sm((t - tWeeks + 0.5) / 0.5)
            if ak > 0:
                g.add(label("SMALL BURN ABOUT EVERY 6 WEEKS", L2p + V(0, -1.35), 22, CY, ak))
            # the broom on a hand: tilts, gets caught, again
            ab = a * gate(t, tBroom - 0.9, tBroom - 0.4, t1 - 0.6, t1)
            if ab > 0:
                bc = c + V(-4.3, 1.55)
                g.add(RoundedRectangle(corner_radius=0.2, width=2.6, height=2.7, stroke_width=0, fill_color=PANEL,
                                       fill_opacity=0.92 * ab).move_to(bc + V(0, 0.05)))
                ph = (t - tBroom + 0.9) % 1.45
                tilt = 0.32 * math.sin(PI * min(ph / 1.0, 1.0)) * (1 if int((t - tBroom) / 1.45) % 2 else -1)
                hx = 0.55 * tilt
                hand = bc + V(hx, -0.95)
                top = hand + 1.7 * V(math.sin(tilt), math.cos(tilt))
                g.add(Ellipse(width=0.55, height=0.22, stroke_width=0, fill_color=INK, fill_opacity=0.85 * ab).move_to(hand))
                g.add(Line(hand + V(0, 0.08), top, stroke_color=mix(GOLD, INK, 0.3), stroke_width=6, stroke_opacity=ab))
                br = [top + rot2(V(-0.1, 0.0), -tilt), top + rot2(V(0.1, 0.0), -tilt), top + rot2(V(0.26, 0.42), -tilt),
                      top + rot2(V(-0.26, 0.42), -tilt)]
                g.add(Polygon(*br, stroke_width=0, fill_color=GOLD, fill_opacity=0.9 * ab))
                for q in np.linspace(-0.2, 0.2, 5):
                    g.add(Line(top + rot2(V(q * 0.45, 0.05), -tilt), top + rot2(V(q, 0.42), -tilt),
                               stroke_color=mix(GOLD, BG, 0.45), stroke_width=1.5, stroke_opacity=ab))
                g.add(label("BALANCING", bc + V(0, -1.2), 16, DIM, ab))
            a3 = a * sm((t - tThree + 0.3) / 0.5)
            if a3 > 0:
                y = c[1] - 2.3
                for k, nm in enumerate(("L1", "L2", "L3")):
                    p = V(c[0] - 1.6 + 1.6 * k + 0.0, y) + V(0.06 * math.sin(5 * t + k), 0)
                    g.add(beacon(p, 0.9, t + k * 0.3, a3, ROSE), label(nm, p + V(0.42, 0), 22, ROSE, a3))
                ap = a * sm((t - tBrake) / 0.5)
                if ap > 0:
                    g.add(label("KEEP CORRECTING", V(c[0] + 4.3, y), 22, ROSE, ap))
            return g

        self.zr(fx, 6)

    # ================= the merry-go-round (why) =================
    def build_mgr(self):
        c = MGR
        t0, t1 = self.S2[1], self.PAN3 + 1.9
        R = 2.35
        tSpin, tPic, tRoll, tRiders, tOut, tBent = (w("why", "spinning"), w("why", "Picture"), w("why", "Roll"),
                                                   w("why", "riders"), w("why", "Out"), w("why", "bent"))
        om = 0.95

        def alpha_(t):  # disc rotation angle (ground view); in the riders' view it is frozen
            return om * (min(t, tRiders) - tSpin)

        q_a = alpha_(tRoll) + PI + 0.15
        q_f = alpha_(tRiders) + PI + 0.15
        p0_ = (R - 0.25) * V(math.cos(q_a), math.sin(q_a))
        v_ = rot2(-p0_ / np.linalg.norm(p0_) * 2.45, 0.22)

        def throw(tau):  # ground frame: a straight roll from rider A's hands, across the disc
            return p0_ + v_ * tau

        def seen(tau):  # the same roll in the riders' (turning) frame, drawn on the frozen disc
            return rot2(rot2(throw(tau), -om * tau), q_f - q_a)

        T_THROW = 1.85

        def fx():
            t = self.t()
            g = VGroup()
            if not (t0 <= t <= t1):
                return g
            a = gate(t, t0, t0 + 0.5, t1 - 0.6, t1)
            rider = t >= tRiders - 0.05
            al = alpha_(t) if not rider else alpha_(tRiders)
            disc_c = mix(BG, ICE, 0.3)
            g.add(halo(c, R, ICE, 0.05 * a, 3, 1.12), disc(c, R, disc_c, a),
                  Circle(radius=R, stroke_color=ICE, stroke_width=3, stroke_opacity=0.7 * a).move_to(c),
                  Circle(radius=0.32, stroke_color=ICE, stroke_width=3, stroke_opacity=0.7 * a, fill_color=PANEL,
                         fill_opacity=a).move_to(c))
            for k in range(6):
                q = al + k * TAU / 6
                g.add(Line(c + 0.32 * V(math.cos(q), math.sin(q)), c + (R - 0.05) * V(math.cos(q), math.sin(q)),
                           stroke_color=mix(BG, ICE, 0.12), stroke_width=4, stroke_opacity=0.8 * a))
            for k, colr in ((0, CY), (3, INK)):
                q = al + PI + 0.15 + k * TAU / 6
                rp = c + (R - 0.25) * V(math.cos(q), math.sin(q))
                g.add(disc(rp, 0.15, colr, a), disc(rp, 0.08, BG, 0.5 * a))
            # throw 1: ground view
            t_a = tRoll
            if t_a <= t < tRiders + 0.6:
                tau = min(t - t_a, T_THROW)
                pts = [c + throw(s) for s in np.linspace(0, tau, 20)]
                af = a * gate(t, t_a, t_a + 0.1, tRiders, tRiders + 0.5)
                g.add(trail(pts, ICE, 4, af), disc(pts[-1], 0.11, INK, af))
            # throw 2: the riders' view (the same throw, seen from the turning disc)
            t_b = tRiders + 0.15
            if t >= t_b:
                tau = min(t - t_b, T_THROW)
                path = [c + seen(s) for s in np.linspace(0, tau, 40)]
                af = a
                g.add(dashed(c + rot2(throw(0), q_f - q_a), c + rot2(throw(T_THROW), q_f - q_a), DIM, 2, 0.5 * af))
                g.add(trail(path, CY, 4.5, af), disc(path[-1], 0.11, INK, af))
                # the sideways push along the curve
                ab_ = a * sm((t - tOut) / 0.6)
                if ab_ > 0:
                    for s in np.linspace(0.25, T_THROW - 0.15, 5):
                        p = c + seen(s)
                        p2 = c + seen(s + 0.01)
                        d = (p2 - p) / np.linalg.norm(p2 - p)
                        rgt = V(d[1], -d[0])
                        k = 0.55 + 0.25 * bump(t, tBent, 0.7)
                        g.add(arrow(p, p + rgt * k, CY, 5, ab_))
            tag = "SEEN FROM ABOVE" if not rider else "WHAT THE RIDERS SEE"
            at_ = a * (gate(t, tPic - 0.3, tPic, tRiders - 0.3, tRiders) + sm((t - tRiders) / 0.3))
            if at_ > 0:
                g.add(label(tag, c + V(0, R + 0.5), 24, INK if not rider else CY, at_))
            return g

        self.zr(fx, 6)

    # ================= the hilltop contour map (steer, coriolis, limit) =================
    def build_hill(self):
        c = HILL
        t0, t1 = self.PAN3 - 0.2, self.TR2 + 0.45
        tL0, tL1 = self.TR2 + 0.45, self.PAN5 + 1.9
        steer0 = w("steer", "slides") - 0.2
        steer1 = w("steer", "back") + 0.6
        tFast, tNever, tPeak, tThrow, tBack = (w("steer", "faster"), w("steer", "never"), w("steer", "around"),
                                               w("steer", "throw"), w("steer", "turning"))
        tCor, tHur = w("coriolis", "Coriolis"), w("coriolis", "hurricanes")
        tDep, tEven, tSharp, tToo, tLoops = (w("limit", "depends"), w("limit", "evenly"), w("limit", "sharper"),
                                             w("limit", "Too"), w("limit", "loops"))
        cont_s = hill_contours(MU_S, HILL_LEVELS)
        mus = np.linspace(0.006, MU_X, 22)
        cont_mu = [hill_contours(m, HILL_LEVELS, 120, 70) for m in mus]
        self.mus = mus

        def to_scr(uv):
            return c + V(uv[0] * SC_H, uv[1] * SC_H)

        def contour_mob(cs, a):
            g = VGroup()
            for k, (A, B) in enumerate(cs):
                if len(A) == 0:
                    continue
                f = 1 - k / len(cs)
                aa = np.c_[A * SC_H, np.zeros(len(A))] + c
                bb = np.c_[B * SC_H, np.zeros(len(B))] + c
                colr = mix(ICE, CY, f * 0.7)
                g.add(segments(aa, bb, stroke_color=colr, stroke_width=7, stroke_opacity=0.06 * a * f))
                g.add(segments(aa, bb, stroke_color=colr, stroke_width=2.0, stroke_opacity=(0.25 + 0.5 * f) * a))
            return g

        def steer_state(t):
            u = (t - steer0) / (steer1 - steer0)
            i = int(np.clip(u, 0, 1) * (len(STEER_T) - 1) * 0.92)
            return i

        def fx():
            t = self.t()
            g = VGroup()
            if t0 <= t <= t1:
                a = gate(t, t0, t0 + 0.6, t1 - 0.45, t1)
                g.add(contour_mob(cont_s, a))
                g.add(beacon(c, 1.1, t, a, LIME), label("L4", c + V(0.5, 0.42), 26, LIME, a))
                ttl = label("THE HILLTOP, SEEN FROM ABOVE", c, 22, DIM, a * gate(t, t0, t0 + 0.6, tCor - 0.5, tCor))
                g.add(ttl.align_to(c + V(-6.6, 0), LEFT).set_y(c[1] + 3.3))
                g.add(label("← ALONG THE ORBIT →", c + V(4.6, -2.45), 16, DIM, a), label("SUN ↓", c + V(-5.9, -2.45), 16, SUN_C, a))
                i = steer_state(t)
                pts = [to_scr(p) for p in STEER_P[: i + 1: 3]]
                if t > steer0:
                    g.add(trail(pts, LIME, 4, a, 8))
                p = to_scr(STEER_P[i])
                g.add(craft(p, 1.2, 0, a))
                av = a * sm((t - tFast + 0.6) / 0.5) * gate(t, -1, 0, tCor + 1.0, tCor + 1.6)
                if av > 0:
                    v = STEER_V[i]
                    gd = STEER_G[i]
                    cor = np.array([2 * v[1], -2 * v[0]])  # Coriolis, in the right-handed (TN, RN) basis
                    pg = p + V(*(gd / G_MAX * 1.7)) * (1 + 0.35 * bump(t, tThrow, 0.8))
                    pc = p + V(*(cor / C_MAX * 1.7)) * (1 + 0.35 * bump(t, tBack, 0.8))
                    g.add(arrow(p, pg, ROSE, 6, av), arrow(p, pc, CY, 6, av))
                    lg, lc = np.linalg.norm(pg - p), np.linalg.norm(pc - p)
                    ug, uc = (pg - p) / (lg + 1e-9), (pc - p) / (lc + 1e-9)
                    g.add(label("DOWNHILL", pg + ug * 0.3, 18, ROSE, av * sm((lg - 0.5) / 0.3)),
                          label("SPIN'S PUSH", pc + uc * 0.3, 18, CY, av * sm((lc - 0.5) / 0.3)))
                an = a * gate(t, tNever - 0.2, tNever + 0.2, tPeak + 0.4, tPeak + 1.0)
                if an > 0:
                    p0 = to_scr(STEER_P[steer_state(tNever)])
                    gd = STEER_G[steer_state(tNever)]
                    d = V(*gd) / (np.linalg.norm(gd) + 1e-12)
                    g.add(dashed(p0, p0 + d * 1.8, ROSE, 3, 0.8 * an))
                    q = p0 + d * 1.95
                    x = 0.16
                    g.add(Line(q + V(-x, -x), q + V(x, x), stroke_color=ROSE, stroke_width=6, stroke_opacity=an),
                          Line(q + V(-x, x), q + V(x, -x), stroke_color=ROSE, stroke_width=6, stroke_opacity=an))
                # the name + hurricanes
                ah = a * gate(t, tHur - 0.6, tHur - 0.2, self.PAN4 + 0.6, self.PAN4 + 1.2)
                if ah > 0:
                    hc = c + V(4.6, 1.25)
                    g.add(RoundedRectangle(corner_radius=0.2, width=3.0, height=2.6, stroke_width=0, fill_color=PANEL,
                                           fill_opacity=0.93 * ah).move_to(hc))
                    for k in range(3):
                        sp = []
                        for r in np.linspace(0.12, 1.0, 28):
                            q = 0.9 * t + k * TAU / 3 + 2.3 * math.log(r / 0.12)
                            sp.append(hc + V(0, 0.12) + r * V(math.cos(q), math.sin(q)))
                        g.add(poly(sp, INK, 9, 0.08 * ah), poly(sp, INK, 3, 0.55 * ah))
                    g.add(disc(hc + V(0, 0.12), 0.09, BG, ah))
                    g.add(label("HURRICANE", hc + V(0, -1.05), 18, DIM, ah))
            # limit: the hilltop sharpens; past the line the loop grows and escapes
            if tL0 <= t <= tL1:
                a = gate(t, tL0, tL0 + 0.3, tL1 - 0.6, tL1)
                mu = 0.006 + (MU_X - 0.006) * sm((t - tEven) / (tSharp + 0.8 - tEven))
                k = int(round((mu - mus[0]) / (mus[-1] - mus[0]) * (len(mus) - 1)))
                g.add(contour_mob(cont_mu[k], a))
                apk = a * gate(t, -1, 0, tToo + 3.6, tToo + 4.4)
                g.add(beacon(c, 1.1, t, apk, mix(LIME, ROSE, sm((t - tToo) / 0.6))))
                # the pair, top-left
                ap = a * sm((t - tDep + 0.3) / 0.5)
                if ap > 0:
                    pc = c + V(-5.1, 2.55)
                    g.add(RoundedRectangle(corner_radius=0.2, width=3.4, height=1.6, stroke_width=0, fill_color=PANEL,
                                           fill_opacity=0.92 * ap).move_to(pc + V(0.55, -0.1)))
                    g.add(disc(pc + V(-0.4, 0), 0.45, SUN_C, ap))
                    rs = 0.45 * (mu / (1 - mu)) ** (1 / 3) * 1.4
                    g.add(disc(pc + V(0.55 + rs, 0), rs, ICE, ap))
                    ratio = (1 - mu) / mu
                    g.add(label(f"{ratio:.0f} : 1", pc + V(1.55, 0), 26, INK, ap))
                    g.add(label("HEAVY : LIGHT", pc + V(0.55, -0.68), 16, DIM, ap))
                if t > tToo + 0.4:
                    u = (t - tToo - 0.4) / (tL1 - 0.8 - tToo - 0.4)
                    i = int(np.clip(u, 0, 1) * (len(ESC_T) - 1))
                    pts = [to_scr(p) for p in ESC_P[: i + 1: 2]]
                    pts = [q for q in pts if abs(q[0] - c[0]) < 9 and abs(q[1] - c[1]) < 6]
                    g.add(trail(pts, ROSE, 4, a, 8))
                    p = to_scr(ESC_P[i])
                    if abs(p[0] - c[0]) < 8 and abs(p[1] - c[1]) < 5:
                        g.add(craft(p, 1.2, 0, a, glowc=ROSE))
            return g

        self.zr(fx, 6)
        cor_t = Text("The Coriolis effect", font=MATH_FONT, font_size=56, color=CY).to_corner(UL, buff=0.5)
        self.text(VGroup(glow(cor_t, CY, 0.14, 0.2), cor_t), tCor - 0.1, self.PAN4 + 0.2, z=30, pin=True)

    # ================= side panels: hilltop vs pass; the ratio ruler (coriolis, routh) =================
    def build_side(self):
        c = SIDE
        t0, t1 = self.PAN4 - 0.2, self.TR2 + 0.45
        tR0, tR1 = self.PAN5 - 0.2, self.S3[0] + 0.5
        tRes, tPass, tSafe = w("coriolis", "rescue"), w("coriolis", "pass"), w("coriolis", "safe")
        tL4 = w("coriolis", "L4")
        H0, P0 = c + V(-3.5, 0.15), c + V(3.5, 0.15)
        s_h = 26.0
        cont = hill_contours(MU_S, HILL_LEVELS[:6], 110, 64, u_r=0.112, w_lo=-0.075, w_hi=0.075)
        L1 = l1x(MU_S)
        us = np.linspace(-0.07, 0.07, 110)
        F = phi(MU_S, *np.meshgrid(L1 + us, us))
        top = phi(MU_S, np.array([L1]), np.array([0.0]))[0]
        pass_c = [march(F, us, us, top + d) for d in (-0.012, -0.006, -0.0025, 0.0025, 0.006, 0.012, 0.02)]
        s_p = 30.0
        tw5, tHvy, t25, t2496, tRo, tPl, tHold, tSJ, tSolid = (w("routh", "outweigh"), w("routh", "heavier"),
                                                               w("routh", "twenty-five"), w("routh", "point"),
                                                               w("routh", "Routh's"), w("routh", "Pluto"),
                                                               w("routh", "hold"), w("routh", "Jupiter"),
                                                               w("routh", "solid"))
        X = lambda ratio: c[0] - 6.0 + 12.0 * math.log10(ratio) / 6.0
        yR = c[1] + 0.3

        def fx():
            t = self.t()
            g = VGroup()
            if t0 <= t <= t1:
                a = gate(t, t0, t0 + 0.5, t1 - 0.45, t1)
                for cen, nm, colr, tl in ((H0, "HILLTOP", LIME, tRes), (P0, "PASS", ROSE, tPass)):
                    g.add(RoundedRectangle(corner_radius=0.25, width=6.2, height=4.6, stroke_width=0, fill_color=PANEL,
                                           fill_opacity=0.7 * a).move_to(cen + V(0, 0.05)))
                    g.add(label(nm, cen + V(0, 1.95), 30, colr, a * sm((t - tl + 0.4) / 0.4)))
                for k, (A, B) in enumerate(cont):
                    if len(A):
                        f = 1 - k / len(cont)
                        g.add(segments(np.c_[A * s_h, 0 * A[:, 0]] + H0, np.c_[B * s_h, 0 * B[:, 0]] + H0,
                                       stroke_color=mix(ICE, CY, 0.6 * f), stroke_width=1.8, stroke_opacity=(0.25 + 0.5 * f) * a))
                for k, (A, B) in enumerate(pass_c):
                    if len(A):
                        g.add(segments(np.c_[A * s_p, 0 * A[:, 0]] + P0, np.c_[B * s_p, 0 * B[:, 0]] + P0,
                                       stroke_color=ICE, stroke_width=1.8, stroke_opacity=0.5 * a))
                g.add(beacon(H0, 0.8, t, a, LIME), beacon(P0, 0.8, t, a, ROSE))
                uh = sm((t - tRes + 0.6) / 2.6)
                i = int(uh * (len(STEER_P) - 1) * 0.92)
                if i > 1:
                    pts = [H0 + V(*(q * s_h)) for q in STEER_P[: i + 1: 3]]
                    g.add(trail(pts, LIME, 3.5, a, 6), craft(pts[-1], 0.9, 0, a))
                    g.add(label("STAYS", H0 + V(0, -1.95), 24, LIME, a * sm((t - tRes - 1.6) / 0.4)))
                up = sm((t - tPass + 0.2) / 2.2)
                j = int(up * (len(PASS_P) - 1))
                if j > 1:
                    pts = []
                    for q in PASS_P[: j + 1]:
                        p_ = P0 + V(*(q * s_p))
                        if abs(p_[0] - P0[0]) > 2.9 or abs(p_[1] - P0[1]) > 2.05:
                            break
                        pts.append(p_)
                    if len(pts) > 1:
                        g.add(trail(pts, ROSE, 3.5, a, 6), craft(pts[-1], 0.9, 0, a, glowc=ROSE))
                    g.add(label("ESCAPES", P0 + V(0, -1.95), 24, ROSE, a * sm((t - tPass - 1.2) / 0.4)))
                g.add(label("BOTH SPINNING WITH THE PAIR", c + V(0, 2.95), 18, DIM, a))
                ar = a * sm((t - tSafe + 1.8) / 0.5)
                if ar > 0:
                    for k in range(5):
                        p = c + V(-2.4 + 1.2 * k, -2.55)
                        colr = LIME if k >= 3 else ROSE
                        g.add(beacon(p, 0.7, t + 0.2 * k, ar, colr), label(f"L{k + 1}", p + V(0.36, 0), 18, colr, ar))
            if tR0 <= t <= tR1:
                a = gate(t, tR0, tR0 + 0.5, tR1 - 0.5, tR1)
                draw = sm((t - tHvy + 0.3) / 1.0)
                xl, xr = c[0] - 6.0, c[0] + 6.0
                xc = X(24.96)
                # zones
                az = a * sm((t - t25 - 0.6) / 0.6)
                g.add(Rectangle(width=(xr - xl) * draw, height=1.1, stroke_width=0, fill_color=ICE, fill_opacity=0.1 * a * (1 - az))
                      .move_to(V(xl + (xr - xl) * draw / 2, yR)))
                if az > 0:
                    g.add(Rectangle(width=xc - xl, height=1.1, stroke_width=0, fill_color=ROSE, fill_opacity=0.24 * az)
                          .move_to(V((xl + xc) / 2, yR)))
                    g.add(Rectangle(width=xr - xc, height=1.1, stroke_width=0, fill_color=LIME, fill_opacity=0.16 * az)
                          .move_to(V((xc + xr) / 2, yR)))
                    g.add(label("HILLTOPS FAIL", V((xl + xc) / 2, yR - 0.35), 18, ROSE, az),
                          label("HILLTOPS HOLD", V((xc + xr) / 2 + 1.4, yR - 0.35), 18, LIME, az))
                g.add(poly([V(xl, yR), V(xl + (xr - xl) * draw, yR)], INK, 3, a))
                for k in range(7):
                    x = xl + 2.0 * k
                    ak = a * sm((t - tHvy - 0.12 * k) / 0.3)
                    if ak > 0:
                        g.add(poly([V(x, yR - 0.12), V(x, yR + 0.12)], INK, 2.5, ak))
                        g.add(label(f"{10 ** k:,}", V(x, yR + 0.33), 16, DIM, ak))
                g.add(label("HOW MANY TIMES HEAVIER THE BIG ONE IS", V(c[0], yR + 0.85), 18, DIM, a * draw))
                # the cut-off
                at_ = a * sm((t - t25 + 0.4) / 0.4)
                if at_ > 0:
                    u = sm((t - t25 + 0.4) / 1.0)
                    r_ = 10 ** (math.log10(24.96) * u)
                    x = X(r_)
                    g.add(halo(V(x, yR), 0.1, CY, 0.4 * at_, 4, 3), poly([V(x, yR - 0.75), V(x, yR + 0.6)], CY, 5, at_))
                    txt = f"×{r_:.0f}" if t < t2496 else "24.96"
                    big = label(txt, V(x, yR - 1.25), 46, CY, at_)
                    g.add(glow(big, CY, 0.12, 0.25 * at_), big)
                    ar_ = a * sm((t - tRo) / 0.4)
                    if ar_ > 0:
                        g.add(label("ROUTH'S RATIO", V(x, yR - 1.82), 20, CY, ar_))
                # markers
                for (ratio, tm, colr, nm, bodies, ok) in ((8.22, tPl, ROSE, "PLUTO : CHARON   8 : 1",
                                                          (("#CDBBA7", 0.24), ("#9C9A97", 0.12)), False),
                                                         (1047.6, tSJ, LIME, "SUN : JUPITER   1,000 : 1",
                                                          ((SUN_C, 0.3), (JUP_C, 0.13)), True)):
                    am = a * sm((t - tm + 0.2) / 0.5)
                    if am <= 0:
                        continue
                    x = X(ratio)
                    drop = 0.6 * (1 - sm((t - tm + 0.2) / 0.5))
                    yb = yR + 1.75 + drop
                    g.add(poly([V(x, yR + 0.12), V(x, yb - 0.35)], colr, 3, am))
                    g.add(disc(V(x, yR), 0.09, colr, am))
                    (c1, r1), (c2, r2) = bodies
                    g.add(disc(V(x - 0.25, yb), r1, c1, am), disc(V(x + 0.22 + r2, yb + 0.05), r2, c2, am))
                    g.add(label(nm, V(x + (1.2 if ok else 0.1), yR + 2.45), 20, colr, am))
                    ic = V(x + 0.95, yb)
                    if not ok:
                        ai = am * sm((t - tHold + 0.4) / 0.4)
                        if ai > 0:
                            u = (t - tHold + 0.4) % 2.4 / 2.4
                            sp = [ic + 0.04 * math.exp(2.4 * s) * V(math.cos(9 * s), math.sin(9 * s)) for s in np.linspace(0, u, 40)]
                            g.add(trail(sp, ROSE, 2.5, ai))
                    else:
                        ai = am * sm((t - tSolid + 0.6) / 0.4)
                        if ai > 0:
                            q = 3.0 * t
                            g.add(Ellipse(width=0.62, height=0.32, stroke_color=LIME, stroke_width=2.5, stroke_opacity=ai).move_to(ic),
                                  disc(ic + V(0.31 * math.cos(q), 0.16 * math.sin(q)), 0.06, LIME, ai))
                ae = a * sm((t - tSJ - 0.6) / 0.5)
                if ae > 0:
                    x = X(328900)
                    g.add(disc(V(x, yR), 0.06, DIM, ae), label("SUN : EARTH", V(x, yR - 0.35), 16, DIM, 0.8 * ae))
            return g

        self.zr(fx, 6)

    # ================= honest notes (small, top-right, pinned) =================
    def build_notes(self):
        def note(s, t_in, t_out):
            m = Text(s, font=MONO, font_size=18, color=DIM).to_corner(UR, buff=0.32)
            m.set_z_index(40)
            self.pin(m)
            self.win(m, t_in, t_out, 0.3)

        note("NOT TO SCALE · DISTANCES COMPRESSED", w("claim", "five") + 0.6, self.PAN1 + 0.8)
        note("NOT TO SCALE · SPED UP", w("track", "Orbits"), self.TR1 + 0.3)
        note("EARTH'S PULL EXAGGERATED · SPED UP", w("l1", "Sun"), self.PAN2 + 0.6)
        note("NOT TO SCALE · DISTANCES COMPRESSED", self.PAN2 + 1.0, self.S1[0] - 0.1)
        note("SCHEMATIC · SPED UP", PH["webb"] + 0.6, self.S2[0] - 0.1)
        note("SIMULATED · EARTH'S MASS EXAGGERATED", w("steer", "So") + 0.3, self.PAN4 + 0.4)
        note("SIMULATED · SAME SPIN, SAME MASSES", self.PAN4 + 1.0, self.TR2 + 0.3)
        note("SIMULATED", self.TR2 + 0.9, self.PAN5 + 0.4)

    # ================= camera, transitions, hits =================
    def camera_plan(self):
        f = lambda p: (p[0], 0.0)
        self.shot(self.PAN1, f(TRK), 1.0, 1.7)
        self.transition(self.TR1, dur=0.9, sfx="whoosh")
        self.shot(self.TR1 + 0.45, f(FRC), 1.0, 0.02)
        self.hit(w("l1", "Watch"), at=FRC + V(-0.9, 0), color=CY, power=0.6, sparks=False, punch=False)
        self.shot(w("l2", "Both") - 0.3, (17.6, -0.25), 1.06, 2.5)
        self.shot(self.PAN2, (0.0, 0.0), 1.0, 1.8)
        self.shot(self.S1[0] + 5.0, f(FRC), 1.0, 0.02)
        self.shot(w("webb", "broom") - 1.2, (15.2, 0.2), 1.04, 2.0)
        self.shot(self.S2[0] + 5.0, f(MGR), 1.0, 0.02)
        self.shot(w("why", "riders") - 0.2, (-16, 0.1), 1.07, 1.2)
        self.shot(self.PAN3, f(HILL), 1.0, 1.8)
        self.shot(self.PAN4, f(SIDE), 1.0, 1.5)
        self.transition(self.TR2, dur=0.9, sfx="whoosh")
        self.shot(self.TR2 + 0.45, f(HILL), 1.0, 0.02)
        self.shot(self.PAN5, f(SIDE), 1.0, 1.6)
        self.hit(w("claim", "five") + 0.3, at=MAP, color=CY, power=1.0, sparks=False)
        self.hit(w("limit", "Not"), at=HILL, color=ROSE, power=0.9, sparks=False)
        self.hit(w("routh", "twenty-five") + 0.6, at=(16 - 6 + 12 * math.log10(24.96) / 6, 0.5), color=CY, power=0.6,
                 sparks=False, punch=False)

    def sound_plan(self):
        for wd in ("Can", "you", "park", "in", "space"):
            self.sfx("tick", at=w("hook", wd), note="E6", soft=True)
        self.sfx("thud", at=w("hook", "off"))
        self.sfx("riser", at=w("claim", "five") - 1.6, dur=1.6)
        for k, nt in enumerate(("D5", "G5", "A5", "B5", "D6")):
            self.sfx("chime", at=w("claim", "five") + 0.12 * k, note=nt)
        self.sfx("pop", at=w("claim", "telescope"))
        self.sfx("whoosh", at=self.PAN1 + 0.9)
        self.sfx("tick", at=w("wonder", "could"), note="G5", soft=True)
        self.sfx("pop", at=w("wonder", "taken"))
        self.sfx("chime", at=w("l1", "pace"), note="A5")
        self.sfx("chime", at=w("l2", "again"), note="D6")
        self.sfx("whoosh", at=self.PAN2 + 0.9)
        self.sfx("chime", at=w("l45", "point"), note="G5")
        for k, nt in enumerate(("D5", "G5", "A5", "B5", "D6")):
            self.sfx("tick", at=w("name", "L1") + 0.14 * k, note=nt, soft=True)
        # 3D stretches
        for k, nt in enumerate(("D5", "G5", "A5", "B5", "D6")):
            self.sfx("chime", at=w("flat", "flat") + 0.25 * k, note=nt)
        self.sfx("whoosh", at=w("saddle", "slides") + 0.3)
        self.sfx("chime", at=w("drift", "loop"), note="G6")
        # webb burns
        for k in range(6):
            self.sfx("click", at=w("webb", "fires") + 0.15 + 1.45 * k)
        self.sfx("whoosh", at=self.PAN3 + 0.9)
        self.sfx("whoosh", at=self.PAN4 + 0.8)
        self.sfx("riser", at=w("limit", "Not") - 1.4, dur=1.4)
        self.sfx("impact", at=w("limit", "Not"))
        self.sfx("whoosh", at=w("limit", "escapes"))
        self.sfx("whoosh", at=self.PAN5 + 0.8)
        self.sfx("chime", at=w("routh", "point") + 0.3, note="D6")
        self.sfx("thud", at=w("routh", "Pluto"))
        self.sfx("thud", at=w("routh", "Jupiter"))
        self.sfx("chime", at=w("routh", "solid"), note="G6")
        self.sfx("riser", at=w("trojans", "Today") - 0.5, dur=1.6)
        self.sfx("impact", at=w("trojans", "thousand"), big=True)
        self.sfx("chime", at=w("swarm", "Achilles"), note="E6")
        self.sfx("chime", at=w("ending", "five"), note="D6")
