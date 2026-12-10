"""Why sunflowers turn 137.5 degrees: a race of turning angles on one flower head.

Central device: the TURN NEEDLE. At the centre of one persistent flower head, a needle turns by the contender's
angle and drops a seed; its trail arc winds round as the turns add up (so a quarter turn visibly closes the circle
after four seeds, and pi's turn falls 3.2 degrees short after seven). Older seeds drift out on r = c*sqrt(age),
so the head grows live from the centre. A pie dial on the right shows the turn as a slice; a results row collects
each contender's finished flower. Everything is a pure function of the clock (chunk-safe).
"""
from __future__ import annotations

from base import *

PHI = (1 + 5 ** 0.5) / 2
GF = 1 / PHI ** 2          # golden turn, 0.381966 of a turn = 137.5 deg
PIF = math.pi - 3          # pi's leftover, 0.14159 of a turn
FC = np.array([-2.4, 0.4, 0.0])   # flower centre
RH = 2.55                          # head radius
DC = np.array([4.35, 1.75, 0.0])   # pie dial centre
DR = 1.0
SPIN = 0.03                        # the whole head turns slowly: no frame is ever still

W = lambda s, w, k=1: cue(s, w, k)

GOLD = ("#FFE6A8", "#F4AE3F", "#B4661F")
ICES = ("#D3F4FF", ICE, "#3C8DB6")
ROSES = ("#FFC6CE", ROSE, "#B0344A")
GREYS = (INK, "#A6ADB9", DIM)
BED = "#16130E"

# unit circle as 4 cubic Beziers (16 points), for numpy-built seed ellipses
_K = 0.5523
_U = np.array([[1, 0], [1, _K], [_K, 1], [0, 1], [0, 1], [-_K, 1], [-1, _K], [-1, 0],
               [-1, 0], [-1, -_K], [-_K, -1], [0, -1], [0, -1], [_K, -1], [1, -_K], [1, 0]], float)


def ellipses(cx, cy, ang, a, b, **style) -> VMobject:
    """Many filled ellipses (radial semi-axis a, tangential b) as one multi-path VMobject."""
    m = VMobject(**style)
    if len(cx) == 0:
        return m
    ux, uy = _U[None, :, 0] * np.asarray(a)[..., None], _U[None, :, 1] * np.asarray(b)[..., None]
    c, s = np.cos(ang)[:, None], np.sin(ang)[:, None]
    x = cx[:, None] + ux * c - uy * s
    y = cy[:, None] + ux * s + uy * c
    m.set_points(np.stack([x, y, np.zeros_like(x)], -1).reshape(-1, 3))
    return m


def steps(t0, dt, count, start=0, ramp=0.32):
    """Keys for seeds placed one at a time: seed i lands at t0 + i*dt."""
    keys = []
    for i in range(count):
        keys += [(t0 + i * dt, start + i), (t0 + i * dt + ramp, start + i + 1)]
    return keys


class Round:
    """One flower grown at turn fraction f: N(t) seeds from the keyframes, seed k at angle 2*pi*f*k."""

    def __init__(self, f, keys, shades, t_in, t_out, n_full=None, c=None, fade=0.25, dim=()):
        self.f, self.shades, self.t_in, self.t_out, self.fade, self.dim = f, shades, t_in, t_out, fade, dim
        self.ts = np.array([k[0] for k in keys])
        self.ns = np.array([k[1] for k in keys], float)
        self.n_full = n_full or self.ns.max()
        self.c = c or RH / math.sqrt(self.n_full)

    def N(self, t):
        return float(np.interp(t, self.ts, self.ns))

    def alpha(self, t):
        a = gate(t, self.t_in - 1e-3, self.t_in + self.fade, self.t_out, self.t_out + self.fade)
        for t0, t1, lev in self.dim:
            a *= 1 - (1 - lev) * gate(t, t0, t0 + 0.3, t1, t1 + 0.3)
        return a

    def state(self, t):
        n = self.N(t)
        k = np.arange(int(math.ceil(n - 1e-6)))
        age = n - k
        r = self.c * np.sqrt(age + 0.25)
        th = TAU * self.f * k
        grow = np.clip(age / 1.0, 0, 1)
        grow = grow * grow * (3 - 2 * grow)
        return k, r, th, grow

    def mobs(self, t):
        a = self.alpha(t)
        if a <= 0.01:
            return []
        k, r, th, grow = self.state(t)
        if len(k) == 0:
            return []
        x, y = FC[0] + r * np.cos(th), FC[1] + r * np.sin(th)
        sa, sb = 0.62 * self.c * grow, 0.5 * self.c * grow
        out = [ellipses(x + 0.03, y - 0.045, th, sa * 1.12, sb * 1.12, fill_color="#000000", fill_opacity=0.5 * a, stroke_width=0)]
        rel = r / (self.c * math.sqrt(self.n_full))
        band = np.digitize(rel, [0.38, 0.72])
        for i, col in enumerate(self.shades):
            sel = band == i
            if sel.any():
                out.append(ellipses(x[sel], y[sel], th[sel], sa[sel], sb[sel], fill_color=col, fill_opacity=a, stroke_width=0))
        return out

    def pos(self, t, k):
        n = self.N(t)
        r = self.c * math.sqrt(n - k + 0.25)
        th = TAU * self.f * k
        return FC + r * np.array([math.cos(th), math.sin(th), 0.0])


def family_lines(rnd: Round, t, m, rmin, progress, color, width, ks=None, opacity=1.0):
    """Polyline segments joining seed k to k+m (a spiral family), drawn outward to `progress` of the head."""
    k, r, th, _ = rnd.state(t)
    if len(k) <= m:
        return []
    a, b = np.arange(len(k) - m), np.arange(m, len(k))
    sel = (r[a] >= rmin) & (np.maximum(r[a], r[b]) <= rmin + progress * (RH + 0.3 - rmin))
    if ks is not None:
        sel &= np.isin(a % m, ks)
    a, b = a[sel], b[sel]
    if len(a) == 0:
        return []
    P = lambda i: np.stack([FC[0] + r[i] * np.cos(th[i]), FC[1] + r[i] * np.sin(th[i]), np.zeros(len(i))], 1)
    pa, pb = P(a), P(b)
    under = segments(pa, pb, stroke_color=BG, stroke_width=width + 3.5, stroke_opacity=0.55 * opacity)
    return [under, segments(pa, pb, stroke_color=color, stroke_width=width, stroke_opacity=opacity)]


def sector(r0, r1, a0, da, color, op):
    return AnnularSector(inner_radius=r0, outer_radius=r1, angle=da, start_angle=a0, fill_color=color,
                         fill_opacity=op, stroke_width=0).shift(FC)


class Sunflower(BaseScene):
    def construct(self):
        self.init_stage()
        self.times()
        self.cast()
        self.camera_plan()
        self.build_world()
        self.build_panel()
        self.cards()
        self.run_to(END - 0.05)
        self.finish_stage()

    def hit(self, *a, **k):
        super().hit(*a, **k)
        self.mobjects[-1].add_updater(lambda m: m.set_z_index(50))

    # ---------------- timing ----------------
    def times(self):
        T = self.T = {}
        T["snap"] = R(2.2)
        T["collapse"] = W("hook", "And")
        T["rule0"] = W("rule", "seed")
        T["q"] = W("question", "How")
        T["wonder"] = W("wonder", "endless")
        T["gaps"] = W("wonder", "gaps")
        T["waste"] = W("wonder", "Wasted")
        T["tr1"] = speech_end("wonder") + 0.3
        T["race"] = T["tr1"] + 0.4
        T["half"] = W("half", "half")
        T["quarter"] = W("quarter", "quarter")
        T["third"] = W("fractions", "third")
        T["tenth"] = W("fractions", "tenth")
        T["sooner"] = W("fractions", "Sooner")
        T["pi"] = W("irrational", "pi")
        T["piturn"] = W("irrational", "Turn")
        T["closer"] = W("arms", "closer")
        T["seven"] = W("arms", "Seven")
        T["why"] = W("arms", "Here's")
        T["walk"] = W("arms", "after")
        T["short"] = W("arms", "Just")
        T["isnt"] = W("arms", "isn't")
        T["needs"] = W("arms", "It", 3)
        T["golden"] = W("reveal", "golden")
        T["deg"] = W("reveal", "about")
        T["nospk"] = W("reveal", "No")
        T["gwalk"] = W("reveal", "Every")
        T["fin"] = W("finale", "Fractions")
        T["f35"] = W("finale", "Three")
        T["f58"] = W("finale", "Five")
        T["f813"] = W("finale", "Eight")
        T["irr"] = W("finale", "mathematicians")
        T["measure"] = W("finale", "And", 2)
        T["gangle"] = W("finale", "golden")
        T["tr2"] = W("finale", "Now") - 0.5
        T["count"] = W("finale", "spirals")
        T["34"] = W("finale", "thirty-four")
        T["other"] = W("finale", "other")
        T["55"] = W("finale", "fifty-five")
        T["misses"] = W("finale", "Those")
        T["tiny"] = W("finale", "One", 3)
        T["catch"] = W("finale", "catch")
        # camera cut times (the panel shows only in the wide shots)
        T["hs"] = (W("half", "One") - 0.3, W("half", "Two") - 0.1)
        T["qs"] = (W("quarter", "After") - 0.3, W("quarter", "So") - 0.1)
        T["ps"] = (T["piturn"] - 0.3, W("arms", "It") - 0.1)
        T["cut_close"] = T["closer"] - 0.2
        T["cut_why"] = T["why"] - 0.15
        T["cut_walk"] = T["walk"] - 0.15
        T["cut_back"] = T["isnt"] - 0.35
        T["cut_gwalk"] = T["gwalk"] - 0.25
        T["cut_fin"] = T["fin"] - 0.3
        T["cut_end"] = T["tr2"] + 0.4

    def panel_alpha(self, t):
        T = self.T
        if not T["race"] <= t < T["cut_end"]:
            return 0.0
        for a, b in (T["hs"], T["qs"], T["ps"], (T["cut_close"], T["cut_why"]), (T["cut_walk"], T["cut_back"]),
                     (T["cut_gwalk"], T["cut_fin"])):
            if a <= t < b:
                return 0.0
        return ease((t - T["race"]) / 0.35)

    def rot(self, t):
        return SPIN * t

    # ---------------- cast: every flower that ever grows ----------------
    def cast(self):
        T = self.T
        rs = self.rounds = {}
        c0 = W("hook", "with")
        rs["cold"] = Round(GF, [(0, 500), (c0, 500), (c0 + 3.4, 0)], GOLD, -1, c0 + 3.4)
        rk = steps(T["rule0"], 0.0, 1, ramp=0.6) + steps(W("rule", "turns"), 0, 1, 1, ramp=1.6) +             steps(W("rule", "Turn"), 0, 1, 2, ramp=1.6)
        rk += [(W("rule", "Older"), 3), (speech_end("rule"), 18)]
        rs["rule"] = Round(0.27, rk, GOLD, T["rule0"] - 0.05, T["wonder"] - 0.3, c=0.32)
        fl = [0.2, 0.37, 0.125, 0.3, 0.45, 0.083]
        t0 = T["wonder"]
        for i, f in enumerate(fl):
            a = t0 + i * (T["gaps"] - t0) / len(fl)
            b = t0 + (i + 1) * (T["gaps"] - t0) / len(fl)
            rs[f"fl{i}"] = Round(f, [(a, 0), (a + 0.4, 220)], GREYS, a, b - 0.08, fade=0.08)
        a = T["gaps"]
        rs["fl9"] = Round(2 / 9, [(a, 0), (a + 0.6, 220)], GREYS, a, T["tr1"] + 0.3, fade=0.1)
        # race: a dim preview while the dial idles
        rs["preview"] = Round(0.29, [(T["race"] + 0.3, 0), (T["race"] + 3.0, 200)], GREYS, T["race"],
                              W("half", "One") - 0.2, dim=[(-10, END + 9, 0.4)])
        h = T["half"]
        rs["half"] = Round(0.5, steps(W("half", "One"), 0, 1) + steps(W("half", "opposite"), 0, 1, 1)
                           + steps(W("half", "back"), 0, 1, 2) + [(W("half", "Two") - 0.4, 3), (W("half", "lines"), 160)],
                           ICES, h - 0.2, W("quarter", "A") - 0.3)
        q0 = W("quarter", "After")
        rs["quarter"] = Round(0.25, steps(q0, 0.38, 5) + [(W("quarter", "So"), 5), (W("quarter", "spokes"), 160)],
                              ICES, T["quarter"] - 0.2, W("fractions", "Any") + 0.6)
        rs["third"] = Round(1 / 3, [(T["third"], 0), (T["third"] + 1.1, 160)], ICES, T["third"] - 0.1, T["tenth"] - 0.15)
        rs["tenth"] = Round(0.1, [(T["tenth"], 0), (T["tenth"] + 0.9, 160)], ICES, T["tenth"] - 0.1, T["sooner"] - 0.15)
        rs["f513"] = Round(5 / 13, [(T["sooner"], 0), (W("fractions", "spots"), 420)], ICES, T["sooner"] - 0.1,
                           T["piturn"] - 0.5, dim=[(T["pi"] - 0.15, END + 9, 0.25)])
        pk = steps(T["piturn"], 0.45, 8) + [(W("arms", "spokes"), 120), (T["seven"], 500)]
        rs["pi"] = Round(PIF, pk, ROSES, T["piturn"] - 0.1, T["golden"] - 0.5,
                         dim=[(T["cut_walk"] - 0.3, T["cut_back"] - 0.3, 0.08)])
        rs["walk"] = Round(PIF, steps(T["walk"] + 0.1, 0.5, 8), ROSES, T["walk"] - 0.1, T["cut_back"] - 0.1, c=0.2)
        g = T["golden"]
        rs["gold"] = Round(GF, [(g, 0), (g + 0.8, 6), (g + 2.6, 60), (T["nospk"] - 0.2, 500),
                                (T["measure"], 500), (T["tr2"], 540)], GOLD, g - 0.05, T["cut_end"] - 0.02, n_full=500,
                           dim=[(T["cut_gwalk"] - 0.3, T["cut_fin"] - 0.3, 0.1)])
        rs["gwalk"] = Round(GF, steps(T["gwalk"] + 0.1, 0.27, 13), GOLD, T["gwalk"] - 0.1, T["cut_fin"] - 0.1, c=0.2)
        rs["end"] = Round(GF, [(0, 500)], GOLD, T["cut_end"] - 0.05, END + 5)

    # ---------------- camera: locked; cuts only at act changes ----------------
    def camera_plan(self):
        T = self.T
        cut = lambda t, z, f=FC: self.shot(t, f, z, dur=0.01)
        cut(0.0, 1.0)
        cut(T["rule0"] - 0.5, 1.5)
        cut(T["wonder"] - 0.15, 1.0)
        self.transition(T["tr1"], dur=0.8, sfx="whoosh")
        self.shot(T["race"], ORIGIN, 1.0, dur=0.01)
        for a, b in (T["hs"], T["qs"], T["ps"]):
            cut(a, 2.4)
            self.shot(b, ORIGIN, 1.0, dur=0.01)
        cut(T["cut_close"], 1.2, FC + DOWN * 0.3)
        self.shot(T["cut_why"], ORIGIN, 1.0, dur=0.01)
        cut(T["cut_walk"], 2.6)
        self.shot(T["cut_back"], ORIGIN, 1.0, dur=0.01)
        cut(T["cut_gwalk"], 2.5)
        self.shot(T["cut_fin"], ORIGIN, 1.0, dur=0.01)
        self.transition(T["tr2"], dur=0.8, sfx="whoosh")
        cut(T["cut_end"], 1.0)
        self.hit(T["pi"], DC, ROSE, 0.7, sparks=False, punch=False, sfx="chime", note="A5")
        self.hit(T["golden"], FC, AMBER, 1.0, sparks=False, sfx="chime", note="D6")
        self.hit(T["count"], FC, AMBER, 0.8, sparks=False, punch=False, sfx="chime", note="G5")
        self.hit(T["55"], FC, ICE, 0.6, sparks=False, punch=False)

    # ---------------- the flower head: bed, petals, seeds, needle ----------------
    def build_world(self):
        T = self.T
        bed = Circle(radius=RH + 0.2, fill_color=BED, fill_opacity=1, stroke_color="#2C2619", stroke_width=3).move_to(FC)
        rings = VGroup(*[Circle(radius=(RH + 0.2) * k / 6, fill_color=interpolate_color(ManimColor(BED), ManimColor("#3A2C14"), (6 - k) / 6),
                               fill_opacity=0.55, stroke_width=0).move_to(FC) for k in range(6, 0, -1)])
        fl = VGroup(*[Circle(radius=(RH + 0.05) * k / 9, stroke_color="#3B2F1B", stroke_width=1.2, stroke_opacity=0.6,
                             fill_opacity=0).move_to(FC) for k in range(1, 10)])
        self.add(VGroup(glow(bed, AMBER, 0.6, 0.10), shadow(bed, (0.08, -0.14), 0.35, 0.6), bed, rings, fl))
        for t_in, t_out in ((-1, W("hook", "with") + 1.4), (T["nospk"] - 0.3, T["cut_gwalk"]),
                            (T["cut_end"] - 0.05, None)):
            p = self.petals()
            self.win(p, t_in, t_out, fade=0.6 if t_in > 0 else 0.01)
            p.add_updater(lambda m, last=[0.0]: (m.rotate(self.rot(self.t()) - last[0], about_point=FC),
                                                 last.__setitem__(0, self.rot(self.t()))))
        self.add(redraw(self.flower_fx))
        self.add(redraw(self.labels_fx))

    def petals(self) -> VGroup:
        g = VGroup()
        for ring, n, L, wdt, col, off in ((0, 21, 0.9, 0.46, "#C77A16", PI / 21), (1, 34, 0.8, 0.33, "#FFC23D", 0.0)):
            for i in range(n):
                a = off + TAU * i / n
                e = Ellipse(width=L, height=wdt, fill_color=col, fill_opacity=1, stroke_color="#7A4508",
                            stroke_width=1.2).rotate(a)
                e.move_to(FC + (RH + 0.3 + 0.1 * ring) * np.array([math.cos(a), math.sin(a), 0]))
                g.add(e)
        return VGroup(glow(g, AMBER, 0.35, 0.14), g)

    def needle(self, t, rnd: Round, r_len, trail_r, alpha, cap=TAU * 1.02):
        n = rnd.N(t)
        ang = TAU * rnd.f * max(n - 1, 0)
        d = np.array([math.cos(ang), math.sin(ang), 0])
        out = [Line(FC, FC + d * r_len, stroke_color=AMBER, stroke_width=11, stroke_opacity=0.18 * alpha),
               Line(FC, FC + d * r_len, stroke_color=AMBER, stroke_width=3.5, stroke_opacity=alpha),
               Dot(FC + d * r_len, radius=0.045, fill_color=AMBER, fill_opacity=alpha),
               Dot(FC, radius=0.06, fill_color=INK, fill_opacity=alpha)]
        tot = min(ang, cap)
        if tot > 0.02:
            out.insert(0, Arc(radius=trail_r, start_angle=0, angle=tot, arc_center=FC, stroke_color=AMBER,
                              stroke_width=3, stroke_opacity=0.75 * alpha))
        return out

    def flower_fx(self):
        t = self.t()
        T, rs = self.T, self.rounds
        g = VGroup()
        for rnd in rs.values():
            for m in rnd.mobs(t):
                g.add(m)
        # the growing point: where every new seed is born (rule and question)
        a = gate(t, W("hook", "over"), T["rule0"] - 0.2, T["wonder"] - 0.6, T["wonder"] - 0.2)
        if a > 0:
            pulse = 1 + 0.08 * math.sin(2.2 * t)
            for k in range(5, 0, -1):
                g.add(Circle(radius=0.32 * k * pulse, stroke_width=0, fill_color=AMBER,
                             fill_opacity=0.045 * a).move_to(FC))
        # wasted space: the empty wedges between spokes
        a = gate(t, T["waste"], T["waste"] + 0.5, T["tr1"], T["tr1"] + 0.3)
        if a > 0:
            for j in range(9):
                g.add(sector(0.35, RH, TAU * j / 9 + 0.12, TAU / 9 - 0.24, ROSE, 0.16 * a))
        a = gate(t, W("half", "Empty"), W("half", "Empty") + 0.5, W("quarter", "A") - 0.4, W("quarter", "A") - 0.1)
        if a > 0:
            for j in range(2):
                g.add(sector(0.3, RH, PI * j + 0.1, PI - 0.2, ROSE, 0.15 * a))
        # quarter: the fifth seed lands back on the first seed's spoke
        b = W("quarter", "back")
        a = gate(t, b - 0.1, b + 0.2, W("quarter", "So"), W("quarter", "So") + 0.4)
        if a > 0:
            g.add(Line(FC, FC + RIGHT * 1.2, stroke_color=ICE, stroke_width=4, stroke_opacity=0.8 * a))
        # needles
        for key, t0, t1, rl, tr in (("rule", T["rule0"] - 0.3, T["q"] - 0.3, 1.15, 1.6),
                                    ("half", W("half", "One") - 0.3, W("half", "Two") - 0.2, 0.9, 1.05),
                                    ("quarter", W("quarter", "After") - 0.3, W("quarter", "So") + 0.3, 0.9, 1.05),
                                    ("pi", T["piturn"] - 0.3, W("arms", "starts"), 0.9, 1.05),
                                    ("walk", T["walk"] - 0.1, T["cut_back"] - 0.1, 0.62, 0.72),
                                    ("gwalk", T["gwalk"] - 0.1, T["cut_fin"] - 0.1, 0.62, 0.72),
                                    ("end", T["tiny"] - 0.2, END + 5, 0.9, 1.05)):
            a = gate(t, t0, t0 + 0.3, t1, t1 + 0.3)
            if a > 0:
                rnd = rs[key]
                if key == "end":  # the closing needle keeps turning by the golden angle, one seed a beat
                    rnd = Round(GF, [(T["tiny"], 1), (END, 1 + (END - T["tiny"]) / 0.9)], GOLD, 0, END + 5)
                if key == "quarter":
                    for m in self.needle(t, rnd, rl, tr, a, cap=TAU):
                        g.add(m)
                else:
                    for m in self.needle(t, rnd, rl, tr, a):
                        g.add(m)
        # question: the needle hunts back and forth
        a = gate(t, T["q"] - 0.2, T["q"] + 0.3, T["wonder"] - 0.4, T["wonder"] - 0.1)
        if a > 0:
            ang = 0.27 * TAU * 2 + 1.2 * math.sin(2.4 * (t - T["q"]))
            d = np.array([math.cos(ang), math.sin(ang), 0])
            g.add(Line(FC, FC + d * 1.15, stroke_color=AMBER, stroke_width=11, stroke_opacity=0.18 * a),
                  Line(FC, FC + d * 1.15, stroke_color=AMBER, stroke_width=3.5, stroke_opacity=a),
                  Dot(FC + d * 1.15, radius=0.045, fill_color=AMBER, fill_opacity=a))
        # walk: the start ray, then the 3.2-degree shortfall
        a = gate(t, W("arms", "land"), W("arms", "land") + 0.4, T["cut_back"] - 0.4, T["cut_back"] - 0.1)
        if a > 0:
            g.add(Line(FC, FC + RIGHT * 1.35, stroke_color=ICE, stroke_width=3, stroke_opacity=0.9 * a))
        a = gate(t, T["short"], T["short"] + 0.4, T["cut_back"] - 0.4, T["cut_back"] - 0.1)
        if a > 0:
            sh = TAU * (7 * PIF % 1) - TAU
            g.add(sector(0.2, 1.35, sh, -sh, ROSE, 0.55 * a))
            d = np.array([math.cos(sh), math.sin(sh), 0])
            g.add(Line(FC, FC + d * 1.35, stroke_color=ROSE, stroke_width=3, stroke_opacity=a))
        # gwalk: the biggest gap lights up before each seed drops into it
        a = gate(t, T["gwalk"] + 0.3, T["gwalk"] + 0.5, T["cut_fin"] - 0.5, T["cut_fin"] - 0.2)
        if a > 0:
            n = rs["gwalk"].N(t)
            k = int(math.floor(n + 1e-6))
            if k >= 2:
                angs = sorted((GF * j) % 1 for j in range(k))
                gaps = [(angs[i + 1] - angs[i], angs[i]) for i in range(k - 1)] + [(1 - angs[-1] + angs[0], angs[-1])]
                wdt, s0 = max(gaps)
                frac = n - k
                g.add(sector(0.18, 1.3, TAU * s0, TAU * wdt, AMBER, (0.28 - 0.2 * frac) * a))
        # spiral families
        a = gate(t, T["seven"] - 0.1, T["seven"] + 0.3, T["cut_walk"] - 0.4, T["cut_walk"] - 0.1) + \
            gate(t, T["cut_back"], T["cut_back"] + 0.3, T["golden"] - 0.8, T["golden"] - 0.4)
        if a > 0:
            p = ease((t - T["seven"]) / 0.9)
            for m in family_lines(rs["pi"], t, 7, 0.7, p, "#FFD9DF", 3.2, opacity=a):
                g.add(m)
        cold = 1.0 if t < T["snap"] else 0.0
        if cold:
            for m in family_lines(rs["cold"], t, 34, 0.9, 1.0, "#FFF2CC", 2.6) + \
                    family_lines(rs["cold"], t, 55, 0.9, 1.0, ICE, 2.2, opacity=0.8):
                g.add(m)
        if t >= T["count"] - 0.1:
            n34 = min(34, int(34 * ease((t - T["count"]) / (T["34"] + 0.4 - T["count"])) + 0.999))
            for m in family_lines(rs["end"], t, 34, 0.9, 1.0, "#FFF2CC", 2.8, ks=self.order(34)[:n34]):
                g.add(m)
        if t >= T["other"] - 0.1:
            n55 = min(55, int(55 * ease((t - T["other"]) / (T["55"] + 0.4 - T["other"])) + 0.999))
            for m in family_lines(rs["end"], t, 55, 0.9, 1.0, ICE, 2.3, ks=self.order(55)[:n55], opacity=0.9):
                g.add(m)
        return g.rotate(self.rot(t), about_point=FC)

    @functools.lru_cache(maxsize=None)
    def order(self, m):
        """Spiral families in order round the rim (so the count sweeps like a finger counting)."""
        rnd = self.rounds["end"]
        n = 500
        js = list(range(m))
        last = {j: max(k for k in range(n) if k % m == j) for j in js}
        ang = {j: (rnd.f * last[j]) % 1 for j in js}
        return sorted(js, key=lambda j: ang[j])

    def labels_fx(self):
        """Text that sits in the flower world (it turns with the head's position but stays upright)."""
        t = self.t()
        T = self.T
        g = VGroup()
        a = gate(t, T["q"] + 0.3, T["q"] + 0.6, T["wonder"] - 0.4, T["wonder"] - 0.1)
        if a > 0:
            q = glyphs("?", 80, AMBER, MATH_FONT).move_to(FC + np.array([1.35, 1.2, 0]))
            g.add(q.set_opacity(a))
        a = gate(t, T["short"] + 0.2, T["short"] + 0.5, T["cut_back"] - 0.4, T["cut_back"] - 0.1)
        if a > 0:
            sh = TAU * (7 * PIF % 1) - TAU + self.rot(t)
            lab = glyphs("3.2° short", 24, ROSE, MONO)
            lab.move_to(FC + 1.6 * np.array([math.cos(sh - 0.5), math.sin(sh - 0.5), 0]))
            g.add(lab.set_opacity(a))
        for key, col, x, y in (("34", "#FFF2CC", 3.55, 1.1), ("55", ICE, 3.55, -0.55)):
            t0 = T["count"] if key == "34" else T["other"]
            t1 = T[key] + 0.4
            a = gate(t, t0 - 0.1, t0 + 0.2, END + 1, END + 2)
            if a > 0:
                v = min(int(key), int(int(key) * ease((t - t0) / (t1 - t0)) + 0.999))
                num = glyphs(str(max(v, 1)), 110, col, MATH_FONT).move_to(FC + np.array([x + 1.25, y, 0]))
                g.add(num.set_opacity(a))
                cap = glyphs("SPIRALS ONE WAY" if key == "34" else "THE OTHER WAY", 22, DIM, MONO)
                g.add(cap.next_to(num, DOWN, buff=0.12).set_opacity(a))
        a = gate(t, T["tiny"], T["tiny"] + 0.6, END + 1, END + 2)
        if a > 0:
            lab = glyphs("137.5°", 64, AMBER, MATH_FONT).move_to(FC + np.array([4.8, 2.55, 0]))
            g.add(VGroup(glow(lab, AMBER, 0.15, 0.3 * a), lab.set_opacity(a)))
        return g

    # ---------------- the right panel: pie dial + results row ----------------
    def contender(self, t):
        """(label, fraction or None, colour, readout string) of the dial at time t."""
        T = self.T

        def count(v0, v1, t0, fmt, dur=0.7):
            return fmt.format(v0 + (v1 - v0) * ease((t - t0) / dur))

        if t < T["half"]:
            return "THE TURN", None, AMBER, "?"
        if t < T["quarter"]:
            return "HALF A TURN", 0.5, ICE, count(0, 180, T["half"], "{:.0f}°")
        if t < T["third"]:
            return "A QUARTER TURN", 0.25, ICE, count(180, 90, T["quarter"], "{:.0f}°")
        if t < T["tenth"]:
            return "A THIRD", 1 / 3, ICE, count(90, 120, T["third"], "{:.0f}°")
        if t < T["sooner"]:
            return "A TENTH", 0.1, ICE, count(120, 36, T["tenth"], "{:.0f}°")
        if t < T["pi"]:
            return "5/13 OF A TURN", 5 / 13, ICE, count(36, 138.5, T["sooner"], "{:.1f}°")
        if t < T["golden"]:
            digits = [("0.1", W("irrational", "Point")), ("0.14", W("irrational", "four")),
                      ("0.141", W("irrational", "one", 2)), ("0.1415", W("irrational", "five")),
                      ("0.14159", W("irrational", "nine")), ("0.14159…", W("irrational", "forever"))]
            s = "π − 3"
            for txt, tt in digits:
                if t >= tt:
                    s = txt
            return "PI'S LEFTOVER", PIF, ROSE, s
        if t < T["deg"]:
            return "THE GOLDEN RATIO", GF, AMBER, "1.618…"
        if t < T["fin"]:
            return "GOLDEN ANGLE", GF, AMBER, count(0.0, 137.5, T["deg"], "{:.1f}°", 2.4)
        return "GOLDEN ANGLE", GF, AMBER, "0.618…  of a turn" if t < T["measure"] else "137.5°"

    def build_panel(self):
        T = self.T
        self.thumbs = []
        specs = ((0.5, ICES, "1/2", W("half", "else")), (0.25, ICES, "1/4", W("quarter", "spokes") + 0.3),
                 (1 / 3, ICES, "1/3", T["third"] + 1.2), (0.1, ICES, "1/10", T["tenth"] + 1.0),
                 (PIF, ROSES, "π − 3", W("arms", "So", 3)), (GF, GOLD, "137.5°", T["nospk"]))
        for i, (f, sh, lab, t_in) in enumerate(specs):
            c = np.array([1.55 + i * 0.98, -2.05, 0])
            n = 150
            k = np.arange(n)
            r = 0.36 * np.sqrt(n - k + 0.25) / math.sqrt(n)
            th = TAU * f * k
            cc = 0.36 / math.sqrt(n)
            pts = (c[0] + r * np.cos(th), c[1] + r * np.sin(th), th, 0.62 * cc * np.ones(n), 0.5 * cc * np.ones(n))
            self.thumbs.append((c, pts, sh[1], lab, t_in))
        self.add(redraw(self.panel_fx))

    def panel_fx(self):
        t = self.t()
        T = self.T
        pa = self.panel_alpha(t)
        g = VGroup()
        if pa <= 0.01:
            return g
        label, f, col, readout = self.contender(t)
        face = Circle(radius=DR, fill_color=interpolate_color(ManimColor(BG), ManimColor(INK), 0.06), fill_opacity=pa,
                      stroke_color=AXIS, stroke_width=2.5, stroke_opacity=pa).move_to(DC)
        g.add(shadow(face, (0.04, -0.08), 0.18, 0.5 * pa), face)
        # fraction ticks (for 'farthest from every fraction'), longer for simpler fractions
        a = gate(t, T["needs"], T["needs"] + 0.8, END + 1, END + 2) * (0.35 if t > T["golden"] + 1 else 1.0)
        if a > 0:
            A, B = [], []
            for q in range(2, 14):
                for p in range(1, q):
                    if math.gcd(p, q) == 1:
                        ang = TAU * p / q
                        d = np.array([math.cos(ang), math.sin(ang), 0])
                        L = 0.42 / q ** 0.75
                        A.append(DC + d * DR)
                        B.append(DC + d * (DR - L))
            g.add(segments(np.array(A), np.array(B), stroke_color=ICE, stroke_width=2.2, stroke_opacity=0.9 * a * pa))
        if f is None:  # race intro: the needle idles round
            ang = 0.8 * (t - T["race"])
            show = None
        else:
            ang = TAU * f
            show = f
        # the hunt for the number farthest from every fraction
        if T["needs"] <= t < T["golden"]:
            u = ease((t - T["needs"]) / (W("arms", "fraction", 3) + 0.3 - T["needs"]))
            ang = TAU * (PIF + (GF - PIF) * u + 0.05 * math.sin(9 * u) * (1 - u))
            show, col = None, INK
            label, readout = "FAR FROM ALL FRACTIONS", "?"
        if show is not None:
            if t >= T["fin"]:  # the same turn, read the other way round: 0.618 of a turn
                g.add(Sector(radius=DR * 0.9, angle=-(TAU - ang), start_angle=0, fill_color=col,
                             fill_opacity=0.35 * pa, stroke_width=0).shift(DC))
            else:
                g.add(Sector(radius=DR * 0.9, angle=ang, start_angle=0, fill_color=col, fill_opacity=0.4 * pa,
                             stroke_width=0).shift(DC))
        # pi vs one seventh
        a = gate(t, W("arms", "seventh") - 0.3, W("arms", "seventh"), T["cut_walk"] - 0.1, T["cut_walk"])
        if a > 0:
            g.add(Sector(radius=DR * 0.9, angle=TAU / 7, start_angle=0, fill_opacity=0, stroke_color=ICE,
                         stroke_width=3, stroke_opacity=a * pa).shift(DC))
        d = np.array([math.cos(ang), math.sin(ang), 0])
        g.add(Line(DC, DC + d * DR * 0.95, stroke_color=col, stroke_width=4, stroke_opacity=pa),
              Line(DC, DC + RIGHT * DR * 0.95, stroke_color=DIM, stroke_width=2, stroke_opacity=0.8 * pa),
              Dot(DC, radius=0.05, fill_color=INK, fill_opacity=pa))
        # finale: fractions closing in on the golden needle, each one missing
        if T["f35"] - 0.1 <= t < T["irr"]:
            fr = [(3, 5, T["f35"]), (5, 8, T["f58"]), (8, 13, T["f813"])]
            p, q, t0 = [x for x in fr if t >= x[2] - 0.1][-1]
            fa = TAU * (1 - p / q)
            u = ease((t - t0 + 0.1) / 0.5)
            prev = [x for x in fr if x[2] < t0]
            fa0 = TAU * (1 - prev[-1][0] / prev[-1][1]) if prev else 0.0
            fa = fa0 + (fa - fa0) * u if prev else fa
            dd = np.array([math.cos(fa), math.sin(fa), 0])
            g.add(Sector(radius=DR * 0.98, angle=fa - ang, start_angle=ang, fill_color=ROSE, fill_opacity=0.6 * pa,
                         stroke_width=0).shift(DC))
            g.add(Line(DC, DC + dd * DR * 1.08, stroke_color=ICE, stroke_width=3.5, stroke_opacity=pa))
            miss = abs(1 - p / q - GF) * 360
            sub = glyphs(f"{p}/{q} = {p / q:.3f}    misses by {miss:.1f}°", 26, ICE, MONO)
            g.add(sub.move_to(DC + DOWN * 2.12).set_opacity(pa))
        if W("arms", "seventh") <= t < T["cut_walk"]:
            g.add(glyphs("1/7 = 0.14286", 28, ICE, MONO).move_to(DC + DOWN * 2.12).set_opacity(pa))
        top = glyphs(label, 26, DIM, MONO).move_to(DC + UP * 1.36)
        num = glyphs(readout, 66 if len(readout) < 9 else 50, col if col != INK else AMBER, MATH_FONT)
        num.move_to(DC + DOWN * 1.45)
        g.add(top.set_opacity(pa), num.set_opacity(pa))
        # results row
        for i, (c, pts, colr, lab, t_in) in enumerate(self.thumbs):
            slot = Circle(radius=0.42, stroke_color=AXIS, stroke_width=1.6, stroke_opacity=0.7 * pa,
                          fill_color=BED, fill_opacity=0.9 * pa).move_to(c)
            g.add(slot)
            a = ease((t - t_in) / 0.5) * pa
            if a > 0.01:
                g.add(ellipses(*pts, fill_color=colr, fill_opacity=a, stroke_width=0))
                g.add(glyphs(lab, 22, colr, MATH_FONT).move_to(c + DOWN * 0.66).set_opacity(a))
                if i == 5:
                    ring = Circle(radius=0.48, stroke_color=AMBER, stroke_width=3, stroke_opacity=a).move_to(c)
                    g.add(glow(ring, AMBER, 0.15, 0.4 * a), ring)
            else:
                g.add(glyphs("?", 26, DIM, MATH_FONT).move_to(c).set_opacity(0.8 * pa))
        return g

    # ---------------- rule cards: after the action ----------------
    def cards(self):
        T = self.T
        pos = np.array([4.35, -0.85, 0])
        self.hud(glyphs("turn p/q  →  q spokes", 30, ICE, MONO).move_to(pos), W("fractions", "So") + 0.2,
                 W("irrational", "The") - 0.3)
        self.hud(glyphs("π − 3  ≈  1/7", 34, ROSE, MATH_FONT).move_to(pos), W("arms", "close"), T["cut_walk"] - 0.05)
        k = np.arange(150)
        f7 = 1 / 7
        r = 0.45 * np.sqrt(150 - k + 0.25) / math.sqrt(150)
        cc = 0.45 / math.sqrt(150)
        th = TAU * f7 * k
        mini = ellipses(r * np.cos(th), r * np.sin(th), th, 0.62 * cc * np.ones(150), 0.5 * cc * np.ones(150),
                        fill_color=ICE, fill_opacity=1, stroke_width=0)
        cap = glyphs("1/7: straight spokes", 22, ICE, MONO).next_to(mini, RIGHT, buff=0.3)
        self.hud(VGroup(mini, cap).move_to(pos), W("arms", "But", 2) - 0.2, W("arms", "So", 3))
        self.hud(glyphs("turn 137.5° each seed", 30, AMBER, MONO).move_to(pos), T["deg"] + 1.6, T["cut_gwalk"] - 0.05)
        self.hud(glyphs("the most irrational number", 28, AMBER, MONO).move_to(pos), T["irr"] + 0.4,
                 T["measure"] + 2.5)
