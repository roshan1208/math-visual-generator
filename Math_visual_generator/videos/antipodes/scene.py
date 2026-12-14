"""Two opposite places on Earth have the same temperature right now (antipodes).

The story's world is the globe (three.js shots: three/src/shots/antipodes_*.tsx replace hook→lifts,
equator→cross, anywhere→pressure, seam→level and ending→end; Manim is bare there and fades at the hand-offs).
The flat steps live here, each opened by an iris:
  LIFTS   two lifts that swap floors must pass each other (floor displays read the same floor) + the rule card
  DRUM    the central device: an old weather-station drum with two pens, one per skewer end. It records the half
          turn, then its paper unrolls into a flat chart where the two lines must cross (plus a town-walk inset)
  MAP     the flat weather map: isobars, highs and lows, the equator pair that matches temperature but not pressure
  DRUM 2  four pens: the temperature pens draw one line, the pressure pens cross → the double match
  THEOREM a shaded ball with its isotherms/isobars, the skewer through its double point, then wild weather
Roles: ROSE = this end, ICE = the other end, AMBER = a match (crossings, the payoff), LIME = pressure.
Every number comes from field.py (the one illustrative weather; verify.py checks them).
Everything is a pure function of the clock (chunk-safe, peek-able).
"""
from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image
from scipy.optimize import fsolve

from base import *

sys.path.insert(0, str(VIDEO))
import field as F  # noqa: E402

F.tune()
FJ = json.loads((VIDEO / "build" / "field.json").read_text(encoding="utf-8"))
FW, FH = config.frame_width, config.frame_height
NUM = "Segoe UI Semibold"
WORD = "Georgia"


def w(sec: str, word: str, k: int = 1) -> float:
    return cue(sec, word, k)


def c01(x):
    return min(max(x, 0.0), 1.0)


def sm(x):
    return ease(c01(x))


def mix(a, b, t):
    return interpolate_color(ManimColor(a), ManimColor(b), c01(t))


def V(x, y=0.0):
    return np.array([x, y, 0.0])


PANEL = mix(BG, INK, 0.09)
PAPER, PAPER_D = "#EDE3D6", "#B9A99A"
BRASS, BRASS_D = "#C9A36B", "#7A5C33"
INKP = "#2A1830"   # printed ink on the paper
RAMP = [(-40, "#2B2F7A"), (-15, "#5B6FE0"), (0, "#9FB6F0"), (12, "#E8D9C8"), (22, "#FFB27A"), (30, "#FF6A4D")]


def tcol(T):
    if T <= RAMP[0][0]:
        return RAMP[0][1]
    for (a, ca), (b, cb) in zip(RAMP, RAMP[1:]):
        if T <= b:
            return mix(ca, cb, (T - a) / (b - a))
    return RAMP[-1][1]


def txt(s, size=30, color=INK, font=NUM, weight=NORMAL):
    return Text(s, font=font, font_size=size, color=color, weight=weight)


def poly(pts, color, wdt=3.0, op=1.0):
    m = VMobject(stroke_color=color, stroke_width=wdt, stroke_opacity=op, fill_opacity=0)
    if len(pts) >= 2:
        m.set_points_as_corners(np.asarray(pts))
    return m


def soft_line(pts, color, wdt, op=1.0, glow_w=3.2, glow_op=0.16):
    return VGroup(poly(pts, color, wdt * glow_w, op * glow_op), poly(pts, color, wdt, op))


def disc(p, r, color, op=1.0):
    return Circle(radius=r, stroke_width=0, fill_color=color, fill_opacity=op).move_to(p)


def halo(p, r, color, op, n=6):
    return VGroup(*[disc(p, r * (1 - k / n) + 0.02, color, op / n) for k in range(n)])


def fmt(x, d=1):
    return f"{x:.{d}f}"


# ---------------- data ----------------
EQ_TURN = np.array(FJ["equator"]["turn"])
EQ_NEAR, EQ_FAR = np.array(FJ["equator"]["near"]), np.array(FJ["equator"]["far"])
TH_X = FJ["equator"]["cross_turn"]
T_X = FJ["equator"]["cross_T"]
WK = FJ["walk"]
WK_NT, WK_FT = np.array(WK["near_T"]), np.array(WK["far_T"])
WK_NP, WK_FP = np.array(WK["near_P"]), np.array(WK["far_P"])
WK_K = WK["cross_index"]
# exact pressure crossing along the walk (linear between the bracketing samples)
_g0, _g1 = WK_NP[WK_K] - WK_FP[WK_K], WK_NP[WK_K + 1] - WK_FP[WK_K + 1]
WK_X = (WK_K + _g0 / (_g0 - _g1)) / (len(WK_NP) - 1)
DP = FJ["double_point"]


class Antipodes(BaseScene):
    def construct(self):
        self.init_stage()
        self.times()
        self.build_lifts()
        self.build_drum1()
        self.build_map()
        self.build_drum2()
        self.build_theorem()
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

    def text(self, mob, t_in, t_out, z=20, fade=0.35):
        mob.set_z_index(z)
        return self.win(mob, t_in, t_out, fade)

    # ================= timing =================
    def times(self):
        self.A = (PH["lifts"], PH["equator"])
        self.B = (PH["cross"], PH["anywhere"])
        self.C = (PH["pressure"], PH["seam"])
        self.D = (PH["level"], PH["ending"])
        self.NAME_X = 16.0
        self.PAN = PH["name"] - 0.55

    # ================= LIFTS =================
    def build_lifts(self):
        t0, t1 = self.A[0] + 0.25, self.A[1] - 0.15
        BX, GY, FL, NF = -2.7, -2.45, 0.44, 12        # building centre x, ground y, floor height, top floor
        SX = (BX - 0.82, BX + 0.82)                    # shaft centres
        top = GY + NF * FL
        y_of = lambda f: GY + f * FL + 0.2

        # static building, built once
        body = RoundedRectangle(corner_radius=0.12, width=4.3, height=top - GY + 0.85, fill_color=mix(BG, INK, 0.075),
                                fill_opacity=1, stroke_color=mix(BG, INK, 0.22), stroke_width=2).move_to(V(BX, (GY + top) / 2 + 0.22))
        roof = Polygon(V(BX - 2.3, top + 0.64), V(BX + 2.3, top + 0.64), V(BX + 1.9, top + 0.92), V(BX - 1.9, top + 0.92),
                       fill_color=mix(BG, INK, 0.13), fill_opacity=1, stroke_width=0)
        shafts = VGroup(*[RoundedRectangle(corner_radius=0.05, width=0.96, height=top - GY + 0.48, fill_color=mix(BG, "#000000", 0.25),
                                           fill_opacity=1, stroke_color=mix(BG, INK, 0.3), stroke_width=1.5).move_to(V(x, (GY + top) / 2 + 0.2))
                          for x in SX])
        floors = VGroup(*[Line(V(BX - 2.05, GY + f * FL), V(BX + 2.05, GY + f * FL), stroke_color=mix(BG, INK, 0.16), stroke_width=1.2)
                          for f in range(NF + 1)])
        nums = VGroup(*[txt(str(f), 15, DIM).move_to(V(BX - 2.45, y_of(f))) for f in range(0, NF + 1, 2)])
        rng = np.random.default_rng(3)
        wins = VGroup()
        lit = []                                       # (window, time it switches on): the building wakes up floor by floor
        l0, l1 = t0 + 0.35, w("lifts", "building")
        for f in range(NF + 1):
            for x in (BX - 1.85, BX - 1.55, BX + 1.55, BX + 1.85):
                on = rng.random() < 0.55
                wins.add(Rectangle(width=0.18, height=0.22, stroke_width=0, fill_color=mix(BG, INK, 0.2),
                                   fill_opacity=0.6).move_to(V(x, y_of(f) - 0.02)))
                if on:
                    ton = l0 + (l1 - l0) * (f / NF * 0.85 + 0.15 * rng.random())
                    lit.append((Rectangle(width=0.18, height=0.22, stroke_width=0, fill_color="#FFD9A0",
                                          fill_opacity=0.85).move_to(V(x, y_of(f) - 0.02)), ton))
        cables = VGroup(*[Line(V(x, top + 0.42), V(x, GY), stroke_color=mix(BG, INK, 0.25), stroke_width=1) for x in SX])
        bld = VGroup(shadow(body, (0.08, -0.12), 0.18, 0.55), body, roof, shafts, floors, wins, cables, nums)
        bld.set_z_index(2)
        self.text(bld, t0, t1, z=2, fade=0.5)

        def lights():
            t = self.t()
            a = gate(t, t0, t0 + 0.5, t1 - 0.5, t1)
            g = VGroup()
            for r, ton in lit:
                k = a * sm((t - ton) / 0.12)
                if k > 0:
                    g.add(r.copy().set_fill(opacity=0.85 * k))
            return g
        self.zr(lights, z=3)

        # heights (in floors) of the two cabins, pure functions of the clock
        a_one, a_other = w("lifts", "One", 2), w("lifts", "other")
        in_r, in_i = w("lifts", "two"), w("lifts", "lifts")          # the cabins arrive on "two lifts"
        later, must = w("lifts", "A", 2), w("lifts", "must")
        r0, r1 = w("lifts", "To") - 0.3, w("lifts", "pass") + 0.25   # the replay: they pass on "pass"
        rule_a, rule_b = w("rule", "If") - 0.1, w("rule", "level") + 0.05

        def wig(u, amp, k):
            return amp * math.sin(k * math.pi * u) * math.sin(math.pi * u)

        def path_down(u):    # 12 -> 0 with a pause on the way (not a straight line)
            u = c01(u)
            return NF * (1 - (0.62 * sm(u / 0.55) + 0.38 * sm((u - 0.62) / 0.38))) + wig(u, 0.5, 3)

        def path_up(u):
            u = c01(u)
            return NF * (0.3 * sm(u / 0.3) + 0.7 * sm((u - 0.42) / 0.58)) + wig(u, -0.4, 2)

        # replay timing: u such that the cabins cross at r1
        def cross_u():
            us = np.linspace(0, 1, 2001)
            d = np.array([path_down(u) - path_up(u) for u in us])
            return us[np.nonzero(np.diff(np.sign(d)))[0][0]]
        UX = cross_u()
        rp0 = r1 - UX * (r1 - r0) / UX if UX else r0
        rp_dur = (r1 - r0) / UX           # the replay is paced so the crossing lands on "pass"

        # second swap (rule): back again, crossing on "level"
        def path_up2(u):
            u = c01(u)
            return NF * sm(u) ** 1.35 + wig(u, 0.6, 2)

        def path_down2(u):
            u = c01(u)
            return NF * (1 - sm(u) ** 0.8) + wig(u, -0.5, 3)
        us = np.linspace(0, 1, 2001)
        d2 = np.array([path_up2(u) - path_down2(u) for u in us])
        UX2 = us[np.nonzero(np.diff(np.sign(d2)))[0][0]]
        dur2 = (rule_b - rule_a) / UX2

        def heights(t):
            """(rose floor, ice floor, phase) at time t."""
            if t < later + 0.4:
                return float(NF), 0.0, "start"
            if t < must + 0.1:
                return 0.0, float(NF), "jump"
            if t < r0 - 0.35:
                return float(NF), 0.0, "reset"
            if t < r0 + rp_dur + 0.01:
                u = (t - r0) / rp_dur
                return path_down(u), path_up(u), "replay"
            if t < rule_a:
                return 0.0, float(NF), "rest"
            u = (t - rule_a) / dur2
            return path_up2(u), path_down2(u), "again"

        self.lift_heights = heights

        def cabin(x, f, col, a, ghost=False):
            y = y_of(f)
            box = RoundedRectangle(corner_radius=0.06, width=0.78, height=0.36, fill_color=mix(BG, col, 0.85),
                                   fill_opacity=(0.18 if ghost else 1) * a, stroke_color=col, stroke_width=2,
                                   stroke_opacity=a * (0.5 if ghost else 1)).move_to(V(x, y))
            g = VGroup(box)
            if not ghost:
                g.add_to_back(halo(V(x, y), 0.55, col, 0.35 * a))
                g.add(Line(V(x, y + 0.18), V(x, top + 0.42), stroke_color=col, stroke_width=1.4, stroke_opacity=0.5 * a))
            return g

        def fx():
            t = self.t()
            a = gate(t, t0, t0 + 0.6, t1 - 0.5, t1)
            g = VGroup()
            if a <= 0:
                return g
            fr, fi, ph = heights(t)
            ar = a * sm((t - (in_r - 0.25)) / 0.5)
            ai = a * sm((t - (in_i - 0.25)) / 0.5)
            drop_r = 0.6 * (1 - sm((t - (in_r - 0.25)) / 0.6))
            drop_i = 0.6 * (1 - sm((t - (in_i - 0.25)) / 0.6))
            for x, f, col, tp in ((SX[0], fr, ROSE, a_one), (SX[1], fi, ICE, a_other)):   # "One…", "the other…"
                pa = a * bump(t, tp - 0.1, 0.9)
                if pa > 0:
                    g.add(halo(V(x, y_of(f)), 0.95, col, 0.45 * pa))
            if ph in ("jump",):   # the jump cut: ghosts of where they were
                ga = a * gate(t, later + 0.4, later + 0.8, must - 0.2, must + 0.1)
                g.add(cabin(SX[0], NF, ROSE, ga, ghost=True), cabin(SX[1], 0, ICE, ga, ghost=True))
            g.add(cabin(SX[0], fr + drop_r, ROSE, ar), cabin(SX[1], fi - drop_i, ICE, ai))
            # the level line when they pass
            for tx, ft in ((r1, None), (rule_b, None)):
                la = gate(t, tx - 0.15, tx + 0.05, tx + 1.1, tx + 1.7) * a
                if la > 0:
                    fr2, _, _ = heights(tx)
                    y = y_of(fr2)
                    g.add(soft_line([V(BX - 2.15, y), V(BX + 2.15, y)], AMBER, 3.5, la, 4, 0.25))
            # teleport joke: a ghost blinks top -> bottom, crossed out
            tp = w("lifts", "Lifts", 2)
            ta = a * gate(t, tp - 0.1, tp + 0.2, tp + 1.2, tp + 1.6)
            if ta > 0:
                k = c01((t - tp) / 0.5)
                arc = ArcBetweenPoints(V(BX + 2.3, y_of(NF)), V(BX + 2.3, y_of(0)), angle=-PI * 0.6)
                pts = [arc.point_from_proportion(s) for s in np.linspace(0, k, 24)]
                for i in range(0, len(pts) - 1, 2):
                    g.add(Line(pts[i], pts[i + 1], stroke_color=ROSE, stroke_width=2.5, stroke_opacity=0.7 * ta))
                xa = ta * sm((t - tp - 0.45) / 0.25)
                c = V(BX + 3.05, (y_of(NF) + y_of(0)) / 2)
                g.add(Line(c + V(-0.22, -0.22), c + V(0.22, 0.22), stroke_color=ROSE, stroke_width=6, stroke_opacity=xa),
                      Line(c + V(-0.22, 0.22), c + V(0.22, -0.22), stroke_color=ROSE, stroke_width=6, stroke_opacity=xa))
            return g

        self.zr(fx, z=5)

        # floor displays (the everyday readout), right side
        DX, DY = (2.35, 4.75), 1.75
        frames = VGroup()
        for x, col, lab in ((DX[0], ROSE, "LIFT A"), (DX[1], ICE, "LIFT B")):
            box = RoundedRectangle(corner_radius=0.16, width=2.05, height=1.75, fill_color=mix(BG, "#000000", 0.35),
                                   fill_opacity=1, stroke_color=col, stroke_width=2.5).move_to(V(x, DY))
            frames.add(grounded(box, (0.06, -0.1), 0.15, 0.5), txt(lab, 18, col).next_to(box, UP, buff=0.12))
        self.text(frames, a_one - 0.2, t1, z=6, fade=0.4)
        q_t, q_end = w("lifts", "Were"), must

        def disp():
            t = self.t()
            a = gate(t, a_one - 0.2, a_one + 0.3, t1 - 0.5, t1)
            g = VGroup()
            if a <= 0:
                return g
            fr, fi, ph = heights(t)
            same = any(abs(t - tx) < 0.9 for tx in (r1, rule_b)) and round(fr) == round(fi)
            for x, f, col, on in ((DX[0], fr, ROSE, a_one), (DX[1], fi, ICE, a_other)):
                b = a * sm((t - on + 0.2) / 0.4)
                if b <= 0:
                    continue
                if q_t - 0.1 < t < q_end:
                    s, c = "?", DIM
                else:
                    s, c = str(int(round(min(max(f, 0), NF)))), (AMBER if same else col)
                m = glyphs(s, 64, c, NUM).move_to(V(x, DY - 0.05))
                m.set_fill(opacity=b)
                if same:
                    g.add(halo(V(x, DY), 0.9, AMBER, 0.3 * b))
                g.add(m)
                # up/down arrow
                v = (heights(t + 0.05)[0 if x == DX[0] else 1] - f)
                if ph in ("replay", "again") and abs(v) > 0.004:
                    tri = Triangle(fill_color=col, fill_opacity=0.8 * b, stroke_width=0).scale(0.11)
                    tri.rotate(0 if v > 0 else PI).move_to(V(x + 0.72, DY + 0.5))
                    g.add(tri)
            if same and a > 0:
                sa = a * max(gate(t, r1 - 0.1, r1 + 0.1, r1 + 0.8, r1 + 1.2), gate(t, rule_b - 0.1, rule_b + 0.1, rule_b + 0.7, rule_b + 1.0))
                lab = glyphs("SAME FLOOR", 26, AMBER, NUM).move_to(V(sum(DX) / 2, DY - 1.2))
                lab.set_fill(opacity=sa)
                g.add(lab)
            # "+1 minute" stamp on the jump cut
            ja = a * gate(t, later - 0.05, later + 0.3, must - 0.4, must)
            if ja > 0:
                st = glyphs("ONE MINUTE LATER", 24, INK, NUM).move_to(V(sum(DX) / 2, DY - 1.2))
                st.set_fill(opacity=ja)
                g.add(st)
            return g

        self.zr(disp, z=7)

        # rule card, after the action
        r_in = w("rule", "Hold") - 0.1
        lines = VGroup(
            txt("THE RULE", 18, DIM),
            txt("SWAP PLACES", 30, INK),
            txt("+  NO JUMPS", 30, INK),
            txt("=  LEVEL AT SOME MOMENT", 30, AMBER),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to(V(3.55, -0.95))
        card = self.card(lines, pad=(0.7, 0.45))
        card.set_z_index(8)
        self.win(card[0:2], r_in, t1, 0.4)
        for ln, tw in zip(lines, (r_in, w("rule", "swap") - 0.1, w("rule", "neither") - 0.1, w("rule", "level") - 0.15)):
            self.text(ln, tw, t1, z=9, fade=0.3)

    # ================= DRUM (shared by both recordings) =================
    def drum_mob(self, c, r, h, rot, tracks, a, bands=1, labels=()):
        """A thermograph drum seen from the front. rot: drum rotation (deg) so far. tracks: list of
        (samples_rot_deg, values (0..1 in its band), band index, colour, width) with ink up to `rot`."""
        g = VGroup()
        cx, cy = c[0], c[1]
        # base plate + shadow
        base = RoundedRectangle(corner_radius=0.1, width=2 * r + 1.1, height=0.32, fill_color=BRASS_D, fill_opacity=a,
                                stroke_width=0).move_to(V(cx, cy - h / 2 - 0.2))
        g.add(shadow(base, (0.05, -0.1), 0.2, 0.5 * a), base,
              RoundedRectangle(corner_radius=0.08, width=2 * r + 0.9, height=0.12, fill_color=BRASS, fill_opacity=a,
                               stroke_width=0).move_to(V(cx, cy - h / 2 - 0.08)))
        # paper: vertical shading bands (a cylinder lit from the upper left)
        n = 26
        for i in range(n):
            p0, p1 = -90 + 180 * i / n, -90 + 180 * (i + 1) / n
            x0, x1 = cx + r * math.sin(math.radians(p0)), cx + r * math.sin(math.radians(p1))
            sh = 0.55 + 0.45 * math.cos(math.radians((p0 + p1) / 2 + 25))
            g.add(Rectangle(width=x1 - x0 + 0.004, height=h, stroke_width=0, fill_color=mix(PAPER_D, PAPER, sh),
                            fill_opacity=a).move_to(V((x0 + x1) / 2, cy)))
        # ruled lines (bands), and hour lines that turn with the drum
        bh = h / bands
        for b in range(bands):
            yb = cy + h / 2 - (b + 1) * bh
            for k in range(1, 6):
                y = yb + bh * k / 6
                g.add(Line(V(cx - r, y), V(cx + r, y), stroke_color=INKP, stroke_width=0.8, stroke_opacity=0.22 * a))
            if b:
                g.add(Line(V(cx - r, yb + bh), V(cx + r, yb + bh), stroke_color=INKP, stroke_width=1.6, stroke_opacity=0.5 * a))
        for k in range(-12, 13):
            ph = k * 15 - (rot % 15)
            if -88 < ph < 88:
                x = cx + r * math.sin(math.radians(ph))
                g.add(Line(V(x, cy - h / 2), V(x, cy + h / 2), stroke_color=INKP, stroke_width=0.8,
                           stroke_opacity=0.25 * a * math.cos(math.radians(ph))))
        # caps
        g.add(Ellipse(width=2 * r, height=0.34, fill_color=BRASS, fill_opacity=a, stroke_color=BRASS_D, stroke_width=2,
                      stroke_opacity=a).move_to(V(cx, cy + h / 2)),
              Ellipse(width=2 * r * 0.25, height=0.08, fill_color=BRASS_D, fill_opacity=a, stroke_width=0).move_to(V(cx, cy + h / 2)))
        # ink
        PEN = 22.0
        for srot, vals, band, col, wd in tracks:
            m = srot <= rot
            if m.sum() < 2:
                continue
            ph = PEN - (rot - srot[m])
            vis = ph > -89
            ph, vv = ph[vis], vals[m][vis]
            if len(ph) < 2:
                continue
            xs = cx + r * np.sin(np.radians(ph))
            yb = cy + h / 2 - (band + 1) * bh
            ys = yb + bh * (0.1 + 0.8 * vv)
            pts = np.stack([xs, ys, np.zeros_like(xs)], 1)
            g.add(poly(pts, col, wd, a))
        # pens: arms from the right
        for (band, val, col) in labels:
            yb = cy + h / 2 - (band + 1) * bh
            y = yb + bh * (0.1 + 0.8 * val)
            tip = V(cx + r * math.sin(math.radians(PEN)), y)
            piv = V(cx + r + 1.15, y + 0.25)
            g.add(Line(piv, tip, stroke_color=mix(BRASS_D, INK, 0.2), stroke_width=4, stroke_opacity=a),
                  disc(tip, 0.07, col, a), disc(piv, 0.1, BRASS, a))
        return g

    def chart_frame(self, X0, Y0, W, H, a, rows=1, gap=0.4):
        g = VGroup()
        rh = (H - gap * (rows - 1)) / rows
        for k in range(rows):
            y0 = Y0 + H - (k + 1) * rh - k * gap
            box = Rectangle(width=W, height=rh, stroke_width=0, fill_color=PAPER, fill_opacity=0.95 * a).move_to(V(X0 + W / 2, y0 + rh / 2))
            g.add(shadow(box, (0.06, -0.1), 0.18, 0.5 * a), box)
            for i in range(1, 6):
                g.add(Line(V(X0, y0 + rh * i / 6), V(X0 + W, y0 + rh * i / 6), stroke_color=INKP, stroke_width=0.8, stroke_opacity=0.2 * a))
            for i in range(1, 12):
                g.add(Line(V(X0 + W * i / 12, y0), V(X0 + W * i / 12, y0 + rh), stroke_color=INKP, stroke_width=0.8, stroke_opacity=0.16 * a))
        return g

    # ================= DRUM 1: the equator record =================
    def build_drum1(self):
        t0, t1 = self.B[0] + 0.2, self.B[1] - 0.15
        C0, R0, H0 = V(-1.9, 0.3), 2.4, 4.0
        rec0, rec1 = w("cross", "Here's") + 0.2, w("cross", "drum") + 0.3        # the drum records the half turn
        un0, un1 = w("cross", "And") - 0.1, w("cross", "And") + 1.6               # unroll into the chart
        X0, Y0, W, H = -5.6, -1.55, 8.3, 4.1                                      # the flat chart
        TMIN, TMAX = 20.5, 29.5
        DRUM_PER = 120.0 / 180.0      # drum degrees per degree of skewer turn
        srot = EQ_TURN * DRUM_PER
        vn = (EQ_NEAR - TMIN) / (TMAX - TMIN)
        vf = (EQ_FAR - TMIN) / (TMAX - TMIN)
        px = lambda th: X0 + W * th / 180.0
        py = lambda T: Y0 + H * (0.1 + 0.8 * (T - TMIN) / (TMAX - TMIN))
        scan0, scan1 = w("cross", "Somewhere") - 0.05, w("cross", "cross") + 0.05
        right = w("cross", "Right")
        hit = w("cross", "One")

        def turn_at(t):
            return 180.0 * sm((t - rec0) / (rec1 - rec0)) if t < rec1 else 180.0

        def fx():
            t = self.t()
            a = gate(t, t0, t0 + 0.5, t1 - 0.5, t1)
            g = VGroup()
            if a <= 0:
                return g
            u = sm((t - un0) / (un1 - un0))
            th = turn_at(t)
            if u < 1:
                da = a * (1 - sm(u / 0.55))
                rot = th * DRUM_PER
                i = int(np.searchsorted(EQ_TURN, th))
                vnow_n = float(np.interp(th, EQ_TURN, vn))
                vnow_f = float(np.interp(th, EQ_TURN, vf))
                dm = self.drum_mob(C0, R0, H0, rot, [(srot, vn, 0, ROSE, 4.5), (srot, vf, 0, ICE, 4.5)], da,
                                   labels=[(0, vnow_n, ROSE), (0, vnow_f, ICE)])
                g.add(dm.shift(V(-3.0 * u, 0)).scale(1 - 0.25 * u, about_point=C0 + V(-3.0 * u, 0)))
                # live readouts by the pens
                for val, yv, col, lab, y in ((float(np.interp(th, EQ_TURN, EQ_NEAR)), vnow_n, ROSE, "THIS END", C0[1] + 0.75),
                                             (float(np.interp(th, EQ_TURN, EQ_FAR)), vnow_f, ICE, "OTHER END", C0[1] - 0.75)):
                    num = glyphs(fmt(val) + "°", 46, col, NUM).move_to(V(C0[0] + R0 + 2.9, y))
                    lb = glyphs(lab, 15, col, NUM).next_to(num, UP, buff=0.06)
                    num.set_fill(opacity=da)
                    lb.set_fill(opacity=da)
                    g.add(num, lb)
                tl = glyphs(f"SKEWER TURN  {th:5.1f}°", 20, DIM, NUM).move_to(C0 + V(0, H0 / 2 + 0.55))
                tl.set_fill(opacity=da)
                g.add(tl)
            if u > 0.4:
                ca = a * sm((u - 0.4) / 0.6)
                g.add(self.chart_frame(X0, Y0, W, H, ca))
                # axes labels
                for th_k in (0, 90, 180):
                    m = glyphs(f"{th_k}°", 18, DIM, NUM).move_to(V(px(th_k), Y0 - 0.25))
                    m.set_fill(opacity=ca)
                    g.add(m)
                lab = glyphs("SKEWER TURN", 16, DIM, NUM).move_to(V(px(45), Y0 - 0.25))
                lab.set_fill(opacity=ca)
                g.add(lab)
                for T in (22, 24, 26, 28):
                    m = glyphs(f"{T}°", 16, DIM, NUM).move_to(V(X0 - 0.35, py(T)))
                    m.set_fill(opacity=ca)
                    g.add(m)
                for vals, col in ((EQ_NEAR, ROSE), (EQ_FAR, ICE)):
                    pts = np.stack([px(EQ_TURN), Y0 + H * (0.1 + 0.8 * (vals - TMIN) / (TMAX - TMIN)), 0 * EQ_TURN], 1)
                    g.add(soft_line(pts, col, 4.5, ca, 3.0, 0.14))
                # ends: started apart, finished swapped
                ea = ca * gate(t, w("cross", "started") - 0.2, w("cross", "started") + 0.2, t1 - 0.6, t1)
                if ea > 0:
                    x = px(0) - 0.1
                    g.add(Line(V(x, py(22) + 0.05), V(x, py(27) - 0.05), stroke_color=AMBER, stroke_width=3, stroke_opacity=ea))
                    for T, col in ((27, ROSE), (22, ICE)):
                        m = glyphs(f"{T}.0", 22, col, NUM).move_to(V(px(0) + 0.45, py(T) + 0.25 * (1 if T == 27 else -1)))
                        m.set_fill(opacity=ea)
                        g.add(m)
                sa = ca * gate(t, w("cross", "swapped") - 0.2, w("cross", "swapped") + 0.2, t1 - 0.6, t1)
                if sa > 0:
                    for T, col in ((22, ROSE), (27, ICE)):
                        m = glyphs(f"{T}.0", 22, col, NUM).move_to(V(px(180) - 0.45, py(T) + 0.25 * (1 if T == 27 else -1)))
                        m.set_fill(opacity=sa)
                        g.add(m)
                # the scan
                if t > scan0:
                    k = sm((t - scan0) / (scan1 - scan0))
                    thc = TH_X * k
                    sa2 = ca * gate(t, scan0, scan0 + 0.2, t1 - 0.6, t1)
                    x = px(thc)
                    g.add(Line(V(x, Y0), V(x, Y0 + H), stroke_color=AMBER if k >= 1 else INKP, stroke_width=2.5,
                               stroke_opacity=sa2 * (0.9 if k >= 1 else 0.5)))
                    yn = py(float(np.interp(thc, EQ_TURN, EQ_NEAR)))
                    yf = py(float(np.interp(thc, EQ_TURN, EQ_FAR)))
                    g.add(disc(V(x, yn), 0.07, ROSE, sa2), disc(V(x, yf), 0.07, ICE, sa2))
                    if k >= 1:
                        pa = sa2 * sm((t - scan1) / 0.3)
                        P0 = V(px(TH_X), py(T_X))
                        g.add(halo(P0, 0.6 + 0.15 * self.beat_pulse(), AMBER, 0.5 * pa), disc(P0, 0.11, AMBER, pa))
                        ra = sa2 * sm((t - right + 0.1) / 0.35)
                        if ra > 0:
                            box = RoundedRectangle(corner_radius=0.14, width=3.5, height=0.72, fill_color=BG, fill_opacity=0.9 * ra,
                                                   stroke_color=AMBER, stroke_width=2, stroke_opacity=ra).move_to(P0 + V(-0.3, 1.0))
                            s1 = glyphs(fmt(T_X) + "°", 30, ROSE, NUM)
                            eq = glyphs("=", 30, AMBER, NUM)
                            s2 = glyphs(fmt(T_X) + "°", 30, ICE, NUM)
                            row = VGroup(s1, eq, s2).arrange(RIGHT, buff=0.22).move_to(box)
                            for m in row:
                                m.set_fill(opacity=ra)
                            g.add(box, row)
            return g

        self.zr(fx, z=6)

        # town-walk inset: a thermometer that can't skip a degree
        tw0, tw1 = w("cross", "Walk") - 0.2, w("cross", "So") + 0.2
        CX, CY, CWd, CHt = 4.85, 1.5, 3.3, 2.5
        cardbg = RoundedRectangle(corner_radius=0.18, width=CWd, height=CHt, fill_color=PANEL, fill_opacity=0.96,
                                  stroke_color=mix(BG, INK, 0.25), stroke_width=1.5).move_to(V(CX, CY))
        street = VGroup()
        rng = np.random.default_rng(5)
        x = CX - CWd / 2 + 0.25
        while x < CX + CWd / 2 - 1.0:
            hw, hh = rng.uniform(0.3, 0.5), rng.uniform(0.25, 0.5)
            street.add(Rectangle(width=hw, height=hh, stroke_width=0, fill_color=mix(BG, INK, rng.uniform(0.12, 0.2)),
                                 fill_opacity=1).move_to(V(x + hw / 2, CY - 0.55 + hh / 2)))
            x += hw + 0.05
        road = Line(V(CX - CWd / 2 + 0.2, CY - 0.6), V(CX + CWd / 2 - 0.85, CY - 0.6), stroke_color=DIM, stroke_width=2)
        cap = txt("A WALK ACROSS TOWN", 15, DIM).move_to(V(CX - 0.35, CY + CHt / 2 - 0.25))
        inset = VGroup(shadow(cardbg, (0.05, -0.09), 0.15, 0.5), cardbg, street, road, cap)
        self.text(inset, tw0, tw1, z=12, fade=0.35)
        tick_t = [w("cross", "21"), w("cross", "22"), w("cross", "23")]
        go0, go1 = w("cross", "leaps") - 0.2, w("cross", "way", 2) + 0.3

        def therm():
            t = self.t()
            a = gate(t, tw0, tw0 + 0.35, tw1 - 0.35, tw1)
            g = VGroup()
            if a <= 0:
                return g
            k = sm((t - go0) / (go1 - go0))
            # temperature follows the spoken ticks exactly: 20 -> 21 -> 22 -> 23 -> 25
            ks = [go0, tick_t[0], tick_t[1], tick_t[2], go1]
            T = float(np.interp(t, ks, [20, 21, 22, 23, 25]))
            wx = CX - CWd / 2 + 0.3 + (CWd - 1.4) * k
            g.add(disc(V(wx, CY - 0.45), 0.08, AMBER, a))
            tx, tb, tt = CX + CWd / 2 - 0.45, CY - 0.85, CY + 0.75
            g.add(RoundedRectangle(corner_radius=0.08, width=0.17, height=tt - tb, fill_color=mix(BG, INK, 0.2), fill_opacity=a,
                                   stroke_width=0).move_to(V(tx, (tb + tt) / 2)), disc(V(tx, tb), 0.15, ROSE, a))
            yv = tb + (tt - tb) * (0.15 + 0.8 * (T - 19) / 7)
            g.add(Rectangle(width=0.09, height=yv - tb, stroke_width=0, fill_color=ROSE, fill_opacity=a).move_to(V(tx, (tb + yv) / 2)))
            num = glyphs(f"{int(T)}°" if t < go1 else "25°", 40, INK, NUM).move_to(V(CX - 0.35, CY + 0.55))
            num.set_fill(opacity=a)
            g.add(num)
            return g

        self.zr(therm, z=13)

        # mini globe: the skewer at the matching turn
        self.mini_globe(V(px(TH_X) - 2.2, Y0 + H + 0.75), right + 0.6, t1, TH_X)
        self.hit(hit, at=V(px(TH_X), py(T_X)), color=AMBER, power=1.0, sparks=True, ring=True, flash=True)
        self.B_cross = V(px(TH_X), py(T_X))

    def mini_globe(self, p, t_in, t_out, ang):
        """A small Earth disc with its equator and the skewer at `ang` degrees of turn, ends glowing AMBER."""
        r = 0.62
        g = VGroup(halo(p, r * 1.35, ICE, 0.18), disc(p, r, mix(BG, "#3A2F7A", 0.75), 1),
                   Ellipse(width=2 * r, height=0.32 * r, stroke_color=DIM, stroke_width=1.5).move_to(p))
        a = math.radians(ang - 90)
        e1 = p + V(r * math.cos(a), 0.16 * r * math.sin(a))
        e2 = p - V(r * math.cos(a), 0.16 * r * math.sin(a))
        g.add(Line(e1, e2, stroke_color=INK, stroke_width=3), halo(e1, 0.2, AMBER, 0.6), disc(e1, 0.06, AMBER),
              halo(e2, 0.2, AMBER, 0.6), disc(e2, 0.06, AMBER))
        self.text(g, t_in, t_out, z=14, fade=0.35)

    # ================= MAP =================
    def build_map(self):
        t0, t1 = self.C[0] + 0.2, self.C[1] - 0.15
        MW, MH, MC = 11.4, 5.7, V(0, 0.42)
        mx = lambda lon: MC[0] - MW / 2 + MW * (lon + 180) / 360
        my = lambda lat: MC[1] - MH / 2 + MH * (lat + 90) / 180
        px_w, px_h = 1140, 570
        land = np.asarray(Image.open(VIDEO.parents[1] / "three" / "public" / "gt_land.png").convert("L").resize((px_w, px_h))) / 255.0
        lat = np.linspace(90, -90, px_h)[:, None] * np.ones((1, px_w))
        lon = np.linspace(-180, 180, px_w)[None, :] * np.ones((px_h, 1))
        Tm = F.T(lat, lon)
        bg = np.array(ManimColor(mix(BG, INK, 0.05)).to_rgb())
        ld = np.array(ManimColor(mix(BG, INK, 0.2)).to_rgb())
        base = bg * (1 - land[..., None]) + ld * land[..., None]
        stops = np.array([s for s, _ in RAMP])
        cols = np.array([ManimColor(c).to_rgb() for _, c in RAMP])
        tc = np.stack([np.interp(Tm, stops, cols[:, k]) for k in range(3)], -1)
        temp = base * 0.35 + tc * 0.65 * (0.75 + 0.25 * land[..., None])
        dark = base
        out = VIDEO / "build"
        rgba = lambda arr: np.dstack([(np.clip(arr, 0, 1) * 255).astype(np.uint8), np.full(arr.shape[:2], 255, np.uint8)])
        im_base = ImageMobject(rgba(dark)).stretch_to_fit_width(MW).stretch_to_fit_height(MH).move_to(MC)
        im_temp = ImageMobject(rgba(temp)).stretch_to_fit_width(MW).stretch_to_fit_height(MH).move_to(MC)
        frame = RoundedRectangle(corner_radius=0.06, width=MW + 0.06, height=MH + 0.06, stroke_color=mix(BG, INK, 0.35),
                                 stroke_width=2, fill_opacity=0).move_to(MC)
        sh = shadow(Rectangle(width=MW, height=MH).move_to(MC), (0.08, -0.12), 0.22, 0.6)
        temp_dim = w("pressure", "air") - 0.2
        for m, z in ((im_base, 1), (im_temp, 2)):
            m.set_z_index(z)

            def upd(mm, m=m):
                t = self.t()
                a = gate(t, t0, t0 + 0.5, t1 - 0.5, t1)
                if m is im_temp:
                    a *= 1 - 0.72 * sm((t - temp_dim) / 1.2)
                mm.set_opacity(a)
            m.add_updater(upd)
            upd(m)
            self.add(m)
        self.text(VGroup(sh, frame), t0, t1, z=1, fade=0.5)
        sh.set_z_index(0)

        # isobars (every 4 hPa), from the same field
        lats, lons = np.linspace(-88, 88, 89), np.linspace(-180, 180, 181)
        LA, LO = np.meshgrid(lats, lons, indexing="ij")
        Pg = F.P(LA, LO)
        iso = VGroup()
        for lev in range(992, 1036, 4):
            for ln in F.contours(Pg, lats, lons, lev):
                if len(ln) < 4:
                    continue
                pts = []
                for la_, lo_ in ln:
                    pts.append(V(mx(lo_), my(la_)))
                # break where a line wraps across the date line
                run = [pts[0]]
                for q in pts[1:]:
                    if abs(q[0] - run[-1][0]) > MW / 2:
                        if len(run) > 1:
                            iso.add(poly(run, LIME, 1.6, 0.85))
                        run = [q]
                    else:
                        run.append(q)
                if len(run) > 1:
                    iso.add(poly(run, LIME, 1.6, 0.85))
        iso.set_z_index(3)
        i0 = w("pressure", "pressure") - 0.1
        isos = list(iso)
        order = sorted(range(len(isos)), key=lambda k: isos[k].get_center()[0])
        for rank, k in enumerate(order):
            ti = i0 + 1.6 * rank / max(len(order), 1)
            self.win(isos[k], ti, t1, 0.4)
        # highs and lows (from the pressure systems)
        hl = []
        for la_, lo_, amp, kap in F.P_BUMPS:
            if abs(amp) >= 9:
                hl.append(("H" if amp > 0 else "L", la_, lo_))
        ht, lt = w("pressure", "highs"), w("pressure", "lows")
        for k, (s, la_, lo_) in enumerate(hl):
            col = INK
            m = Text(s, font=WORD, font_size=40, color=col, weight=BOLD).move_to(V(mx(lo_), my(la_)))
            g = VGroup(halo(m.get_center(), 0.34, LIME if s == "H" else ROSE, 0.35), m)
            self.text(g, (ht if s == "H" else lt) + 0.08 * k, t1, z=5, fade=0.3)

        # two opposite pins + live chips; then the equator trick
        q0, q1 = w("pressure", "Could") - 0.1, w("pressure", "That") - 0.3
        k0 = w("pressure", "our") - 0.1
        sl0, sl1 = w("pressure", "Turn") - 0.1, w("pressure", "agree") + 0.05
        off_t = w("pressure", "pressures") - 0.1
        l0 = FJ["equator"]["lon0"]
        MAD = (40.4168, -3.7038)

        def pins_at(t):
            if t < k0:
                return MAD, (-MAD[0], MAD[1] + 180)
            th = TH_X * sm((t - sl0) / (sl1 - sl0))
            lo = (l0 + th + 180) % 360 - 180
            return (0.0, lo), (0.0, (lo + 360) % 360 - 180)

        def chip(p, Tv, Pv, col, a, okT, okP, shake=0.0):
            g = VGroup()
            box = RoundedRectangle(corner_radius=0.12, width=2.25, height=0.95, fill_color=BG, fill_opacity=0.88 * a,
                                   stroke_color=col, stroke_width=2, stroke_opacity=a)
            l1 = glyphs(fmt(Tv) + "°C", 26, AMBER if okT else INK, NUM)
            l2 = glyphs(fmt(Pv) + " hPa", 22, LIME if not okP else AMBER, NUM)
            col_ = VGroup(l1, l2).arrange(DOWN, buff=0.1)
            c = p + V(0, 0.95 if p[1] < 2.0 else -0.95) + V(shake, 0)
            c[0] = min(max(c[0], MC[0] - MW / 2 + 1.25), MC[0] + MW / 2 - 1.25)
            box.move_to(c)
            col_.move_to(c)
            for m in col_:
                m.set_fill(opacity=a)
            g.add(box, col_)
            return g

        def fx():
            t = self.t()
            a = gate(t, q0, q0 + 0.4, t1 - 0.5, t1)
            g = VGroup()
            if a <= 0:
                return g
            pa, pb = pins_at(t)
            # a fade-swap when the pins jump to the equator
            sw = gate(t, k0 - 0.35, k0 - 0.05, 1e9, 1e9 + 1)
            aa = a * (1 - gate(t, k0 - 0.5, k0 - 0.15, k0 + 0.1, k0 + 0.45))
            PA, PB = V(mx(pa[1]), my(pa[0])), V(mx(pb[1]), my(pb[0]))
            Ta, Tb = float(F.T(*pa)), float(F.T(*pb))
            Pa, Pb = float(F.P(*pa)), float(F.P(*pb))
            okT = t >= sl1 - 0.02 and t > k0
            okP = False
            shake = 0.06 * math.sin(40 * t) * bump(t, off_t + 0.6, 0.6)
            if t > k0 - 0.1:   # the equator itself
                ea = aa * 0.8
                g.add(Line(V(mx(-180), my(0)), V(mx(180), my(0)), stroke_color=INK, stroke_width=1.5, stroke_opacity=0.35 * ea))
            for P0, col in ((PA, ROSE), (PB, ICE)):
                g.add(halo(P0, 0.3, col, 0.45 * aa), disc(P0, 0.08, col, aa))
            # the "opposite" link: an arc above the map
            mid = (PA + PB) / 2
            arc = ArcBetweenPoints(PA, PB, angle=-PI / 3 if PA[0] < PB[0] else PI / 3)
            arc.set_stroke(INK, 1.6, 0.45 * aa)
            g.add(arc)
            g.add(chip(PA, Ta, Pa, ROSE, aa, okT, okP), chip(PB, Tb, Pb, ICE, aa, okT, okP, shake))
            return g

        self.zr(fx, z=8)

        # the two "coincidences": stacked check boxes
        cb_in = w("pressure", "coincidences") - 0.2

        def boxes():
            t = self.t()
            a = gate(t, cb_in, cb_in + 0.4, t1 - 0.5, t1)
            g = VGroup()
            if a <= 0:
                return g
            rows = (("SAME TEMPERATURE", t >= sl1 - 0.02 and t > k0, AMBER), ("SAME PRESSURE", False, ROSE))
            for i, (s, ok, col) in enumerate(rows):
                y = 3.45 - 0.0 - i * 0.0
                x0 = -3.3 + i * 4.1
                b = Square(side_length=0.36, stroke_color=INK, stroke_width=2, stroke_opacity=a, fill_opacity=0).move_to(V(x0, 3.62))
                lab = glyphs(s, 22, INK, NUM).next_to(b, RIGHT, buff=0.16)
                lab.set_fill(opacity=a)
                g.add(b, lab)
                if i == 0 and ok:
                    k = sm((t - sl1) / 0.3)
                    g.add(poly([b.get_center() + V(-0.12, 0), b.get_center() + V(-0.02, -0.12), b.get_center() + V(0.16, 0.16)],
                               AMBER, 5, a * k))
                if i == 1 and t > off_t:
                    k = sm((t - off_t) / 0.3)
                    c = b.get_center()
                    g.add(Line(c + V(-0.13, -0.13), c + V(0.13, 0.13), stroke_color=ROSE, stroke_width=5, stroke_opacity=a * k),
                          Line(c + V(-0.13, 0.13), c + V(0.13, -0.13), stroke_color=ROSE, stroke_width=5, stroke_opacity=a * k))
            return g

        self.zr(boxes, z=9)

    # ================= DRUM 2: the walk along the matching line =================
    def build_drum2(self):
        t0, t1 = self.D[0] + 0.2, PH["name"] + 0.4
        C0, R0, H0 = V(-1.8, 0.35), 2.3, 4.2
        n = len(WK_NT)
        prog = np.linspace(0, 1, n)
        TMIN, TMAX = -1.0, 29.0
        PMIN, PMAX = 1003.0, 1022.0
        vt = (WK_NT - TMIN) / (TMAX - TMIN)
        vpn = (WK_NP - PMIN) / (PMAX - PMIN)
        vpf = (WK_FP - PMIN) / (PMAX - PMIN)
        DRUM_PER = 120.0
        srot = prog * DRUM_PER
        rec0, rec1 = w("level", "On") - 0.2, w("level", "agree") + 0.3
        un0, un1 = w("level", "But") - 0.2, w("level", "But") + 1.4
        X0, Y0, W, H = -6.2, -1.95, 9.1, 4.75
        GAP = 0.4
        rh = (H - GAP) / 2
        yT = lambda v: Y0 + H - rh + rh * (0.1 + 0.8 * v)
        yP = lambda v: Y0 + rh * (0.1 + 0.8 * v)
        px = lambda u: X0 + W * u
        scan0, scan1 = w("level", "somewhere") - 0.05, w("level", "cross") + 0.05
        every = w("level", "everything")
        sT, sP = w("level", "Same"), w("level", "Same", 2)
        hit = w("level", "Right")
        Tx = float(np.interp(WK_X, prog, WK_NT))
        Px = float(np.interp(WK_X, prog, WK_NP))

        def fx():
            t = self.t()
            a = gate(t, t0, t0 + 0.5, t1 - 0.6, t1)
            g = VGroup()
            if a <= 0:
                return g
            u = sm((t - un0) / (un1 - un0))
            k = sm((t - rec0) / (rec1 - rec0))
            if u < 1:
                da = a * (1 - u)
                rot = k * DRUM_PER
                vn = float(np.interp(k, prog, vt))
                dm = self.drum_mob(C0, R0, H0, rot, [(srot, vt, 0, ROSE, 6.0), (srot, vt, 0, ICE, 2.4),
                                                    (srot, vpn, 1, ROSE, 4.2), (srot, vpf, 1, ICE, 4.2)], da, bands=2,
                                   labels=[(0, vn, ROSE), (1, float(np.interp(k, prog, vpn)), ROSE),
                                           (1, float(np.interp(k, prog, vpf)), ICE)])
                g.add(dm.shift(V(-3.0 * u, 0)).scale(1 - 0.25 * u, about_point=C0 + V(-3.0 * u, 0)))
            # live readouts, right column: both phases
            if u < 1:
                cur, ra = k, a * (1 - sm(u / 0.5))
            else:
                cur, ra = WK_X * sm((t - scan0) / (scan1 - scan0)), a * sm((t - scan0 + 0.3) / 0.4)
            if ra > 0:
                nT, fT = float(np.interp(cur, prog, WK_NT)), float(np.interp(cur, prog, WK_FT))
                nP, fP = float(np.interp(cur, prog, WK_NP)), float(np.interp(cur, prog, WK_FP))
                matchP = u >= 1 and t > scan1 - 0.02
                for lab, y, a_, b_, eq_c, unit in (("TEMPERATURE", 1.55, nT, fT, AMBER, "°"), ("PRESSURE", -0.8, nP, fP, AMBER if matchP else DIM, "")):
                    hd = glyphs(lab, 17, DIM, NUM).move_to(V(4.85, y + 0.6))
                    n1 = glyphs(fmt(a_) + unit, 30, ROSE, NUM).move_to(V(3.95, y))
                    n2 = glyphs(fmt(b_) + unit, 30, ICE, NUM).move_to(V(5.75, y))
                    es = "=" if (lab == "TEMPERATURE" or matchP) else "≠"
                    eqm = glyphs(es, 28, eq_c, NUM).move_to(V(4.85, y))
                    for m in (hd, n1, n2, eqm):
                        m.set_fill(opacity=ra)
                    g.add(hd, n1, n2, eqm)
            if u > 0:
                ca = a * u
                g.add(self.chart_frame(X0, Y0, W, H, ca, rows=2, gap=GAP))
                for lab, y in (("TEMPERATURE  ·  BOTH ENDS", Y0 + H + 0.22), ("PRESSURE", Y0 + rh + 0.22)):
                    m = glyphs(lab, 17, DIM, NUM).move_to(V(X0 + 1.9 if "TEMP" in lab else X0 + 0.75, y))
                    m.set_fill(opacity=ca)
                    g.add(m)
                ptsT = np.stack([px(prog), yT(vt), 0 * prog], 1)
                g.add(soft_line(ptsT, ROSE, 6.0, ca, 2.6, 0.12), poly(ptsT, ICE, 2.4, ca))
                for vals, col in ((vpn, ROSE), (vpf, ICE)):
                    pts = np.stack([px(prog), yP(vals), 0 * prog], 1)
                    g.add(soft_line(pts, col, 4.2, ca, 3.0, 0.14))
                for P_ in (1005, 1010, 1015, 1020):
                    m = glyphs(str(P_), 14, DIM, NUM).move_to(V(X0 - 0.42, yP((P_ - PMIN) / (PMAX - PMIN))))
                    m.set_fill(opacity=ca)
                    g.add(m)
                if t > scan0:
                    kk = sm((t - scan0) / (scan1 - scan0))
                    ux = WK_X * kk
                    x = px(ux)
                    sa = ca
                    hit_c = kk >= 1
                    top_y = Y0 + H if hit_c and t > every - 0.1 else Y0 + rh
                    g.add(Line(V(x, Y0), V(x, top_y), stroke_color=AMBER if hit_c else INKP, stroke_width=2.5,
                               stroke_opacity=sa * (0.9 if hit_c else 0.5)))
                    g.add(disc(V(x, yP(float(np.interp(ux, prog, vpn)))), 0.07, ROSE, sa),
                          disc(V(x, yP(float(np.interp(ux, prog, vpf)))), 0.07, ICE, sa))
                    if hit_c:
                        PP = V(px(WK_X), yP((Px - PMIN) / (PMAX - PMIN)))
                        PT = V(px(WK_X), yT((Tx - TMIN) / (TMAX - TMIN)))
                        pa = sa * sm((t - scan1) / 0.3)
                        g.add(halo(PP, 0.55 + 0.12 * self.beat_pulse(), AMBER, 0.5 * pa), disc(PP, 0.1, AMBER, pa))
                        ta = sa * sm((t - every + 0.1) / 0.35)
                        if ta > 0:
                            g.add(halo(PT, 0.5, AMBER, 0.45 * ta), disc(PT, 0.1, AMBER, ta))
                        for (s, cc, y, tt_) in ((f"{fmt(Tx)}°  =  {fmt(Tx)}°", AMBER, PT[1] + 0.55, sT),
                                                (f"{fmt(Px)}  =  {fmt(Px)} hPa", AMBER, PP[1] + 0.55, sP)):
                            ra = sa * sm((t - tt_ + 0.15) / 0.3)
                            if ra <= 0:
                                continue
                            m = glyphs(s, 26, cc, NUM)
                            box = RoundedRectangle(corner_radius=0.12, width=m.width + 0.45, height=0.6, fill_color=BG,
                                                   fill_opacity=0.9 * ra, stroke_color=AMBER, stroke_width=2, stroke_opacity=ra)
                            box.move_to(V(min(px(WK_X) + m.width / 2 + 0.45, X0 + W - box.width / 2 - 0.05), y))
                            m.move_to(box)
                            m.set_fill(opacity=ra)
                            g.add(box, m)
            return g

        self.zr(fx, z=6)
        PPc = V(px(WK_X), yP((Px - PMIN) / (PMAX - PMIN)))
        lat, lon = DP["lat"], DP["lon"]
        self.hit(hit, at=PPc, color=AMBER, power=1.1, sparks=True, ring=True, flash=True)

    # ================= THEOREM: a ball, its weather, its double point =================
    def build_theorem(self):
        NX = self.NAME_X
        t0, t1 = PH["name"] - 0.2, self.D[1] - 0.15
        BC, BR = V(NX - 3.0, -0.35), 2.05
        # fields on the ball: the video's weather, then a wild one
        lats, lons = np.linspace(-89, 89, 90), np.linspace(-180, 180, 181)
        LA, LO = np.meshgrid(lats, lons, indexing="ij")
        rng = np.random.default_rng(12)
        WB = [(rng.uniform(-80, 80), rng.uniform(-180, 180), rng.uniform(-7, 7), rng.uniform(25, 70)) for _ in range(46)]
        WP = [(rng.uniform(-80, 80), rng.uniform(-180, 180), rng.uniform(-9, 9), rng.uniform(25, 70)) for _ in range(46)]

        def wildT(la, lo):
            return F.T(la, lo) + F._bumps(F.unit(la, lo), WB)

        def wildP(la, lo):
            return F.P(la, lo) + F._bumps(F.unit(la, lo), WP)

        def lines3d(Fg, levels):
            out = []
            for lev in levels:
                for ln in F.contours(Fg, lats, lons, lev):
                    if len(ln) > 3:
                        a = np.array(ln)
                        out.append(F.unit(a[:, 0], a[:, 1]))
            return out
        calm_T = lines3d(F.T(LA, LO), range(-40, 32, 6))
        calm_P = lines3d(F.P(LA, LO), range(994, 1034, 5))
        wild_T = lines3d(wildT(LA, LO), range(-40, 36, 6))
        wild_P = lines3d(wildP(LA, LO), range(980, 1046, 6))
        seam = F.unit(np.array(FJ["seam_loops"][0])[:, 0], np.array(FJ["seam_loops"][0])[:, 1])
        dp = F.unit(DP["lat"], DP["lon"])
        # the wild weather's own double point (same theorem, new place)
        g2 = lambda v: [wildT(v[0], v[1]) - wildT(-v[0], v[1] + 180), wildP(v[0], v[1]) - wildP(-v[0], v[1] + 180)]
        best = None
        for la0 in range(-60, 61, 30):
            for lo0 in range(-180, 180, 30):
                s, info, ok, _ = fsolve(g2, [la0, lo0], full_output=True)
                if ok == 1 and np.max(np.abs(g2(s))) < 1e-6 and abs(s[0]) < 85:
                    if best is None or abs(s[0] - 20) < abs(best[0] - 20):
                        best = s
        dp_w = F.unit(best[0], best[1]) if best is not None else -dp
        self.wild_dp = best

        def colT(lev):
            return tcol(lev)

        wild0 = w("name", "full") - 0.1
        seam0, seam1 = w("name", "Our", 2) - 0.2, w("name", "idea") + 0.2
        pair_t = w("name", "Some") - 0.1

        def rot_of(t):
            ang = 0.10 * (t - t0) + 1.2
            tilt = 0.35
            ca, sa, ct, st = math.cos(ang), math.sin(ang), math.cos(tilt), math.sin(tilt)
            Rz = np.array([[ca, -sa, 0], [sa, ca, 0], [0, 0, 1]])
            Rx = np.array([[1, 0, 0], [0, ct, -st], [0, st, ct]])
            # math frame (z up) -> screen: x right, y up = z, depth = y
            S = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]])
            return Rx @ S @ Rz

        def proj(P3, Rm):
            Q = P3 @ Rm.T
            return BC + np.stack([Q[:, 0] * BR, Q[:, 1] * BR, 0 * Q[:, 0]], 1), Q[:, 2]

        def draw_lines(ls, Rm, colfn, wd, op, g):
            for k, P3 in enumerate(ls):
                xy, dep = proj(P3, Rm)
                vis = dep > 0.02
                a, b = xy[:-1][vis[:-1] & vis[1:]], xy[1:][vis[:-1] & vis[1:]]
                if len(a):
                    c = colfn(k)
                    g.add(segments(a, b, stroke_color=c, stroke_width=wd, stroke_opacity=op))

        calm_cols = [tcol(-40 + 6 * (k % 12)) for k in range(400)]
        ball = VGroup()
        for k in range(14, 0, -1):    # a lit sphere: offset discs toward the light
            f = k / 14
            ball.add(disc(BC + V(-0.35, 0.4) * (1 - f), BR * f, mix(BG, "#5A4A8A", 0.25 + 0.6 * (1 - f) ** 1.6), 1))
        rim = Circle(radius=BR, stroke_color=ICE, stroke_width=3, stroke_opacity=0.5).move_to(BC)
        ballg = VGroup(halo(BC, BR * 1.3, ICE, 0.14), shadow(Circle(radius=BR).move_to(BC), (0.1, -0.18), 0.3, 0.6), ball, rim)
        self.text(ballg, t0, t1, z=3, fade=0.5)

        def fx():
            t = self.t()
            a = gate(t, t0, t0 + 0.5, t1 - 0.5, t1)
            g = VGroup()
            if a <= 0:
                return g
            Rm = rot_of(t)
            wk = sm((t - wild0) / 1.2)
            if wk < 1:
                lc = sm((t - (w("name", "Take") - 0.2)) / 1.0)
                draw_lines(calm_T, Rm, lambda k: tcol(-40 + 6 * (k % 12)), 2.2, 0.85 * a * (1 - wk) * (0.35 + 0.65 * lc), g)
                draw_lines(calm_P, Rm, lambda k: LIME, 1.6, 0.75 * a * (1 - wk) * lc, g)
            if wk > 0:
                draw_lines(wild_T, Rm, lambda k: tcol(-40 + 6 * (k % 13)), 2.0, 0.85 * a * wk, g)
                draw_lines(wild_P, Rm, lambda k: LIME, 1.5, 0.7 * a * wk, g)
            # the seam (our weather only)
            sa = a * gate(t, seam0, seam0 + 0.5, wild0, wild0 + 0.6)
            if sa > 0:
                kk = sm((t - seam0) / (seam1 - seam0))
                m = max(3, int(len(seam) * kk))
                P3 = seam[:m]
                xy, dep = proj(np.vstack([P3, -P3]), Rm)
                vis = dep > 0.02
                ok = vis[:-1] & vis[1:]
                ok[m - 1] = False
                g.add(segments(xy[:-1][ok], xy[1:][ok], stroke_color=AMBER, stroke_width=4.5, stroke_opacity=sa))
            # the skewer through the double point (jumps to the wild one)
            pa = a * sm((t - pair_t) / 0.5)
            if pa > 0:
                d3 = dp if wk < 0.5 else dp_w
                fa = pa * (1 - bump(t, wild0 + 0.3, 0.6))
                xy, dep = proj(np.array([d3, -d3]), Rm)
                front, back = (0, 1) if dep[0] > dep[1] else (1, 0)
                # rod: dim inside the ball, bright outside
                ext = [xy[front] + (xy[front] - BC) * 0.22, xy[back] + (xy[back] - BC) * 0.22]
                g.add(Line(xy[back], xy[front], stroke_color=INK, stroke_width=3, stroke_opacity=0.35 * fa))
                g.add(Line(xy[front], ext[0], stroke_color=INK, stroke_width=4, stroke_opacity=fa))
                for i in (front, back):
                    op = fa * (1.0 if i == front else 0.55)
                    g.add(halo(xy[i], 0.32 + 0.06 * self.beat_pulse(), AMBER, 0.5 * op), disc(xy[i], 0.08, AMBER, op))
            return g

        self.zr(fx, z=5)

        # title + statement + limit, on the right
        x_r = NX + 2.75
        title = VGroup(Text("BORSUK–ULAM", font=WORD, font_size=46, color=INK), Text("THEOREM", font=NUM, font_size=24, color=DIM))
        title.arrange(DOWN, buff=0.12).move_to(V(x_r, 2.75))
        ttl_t = w("name", "Borsuk-Ulam") - 0.2
        self.text(title, ttl_t, t1, z=10, fade=0.4)
        yr_t = w("name", "1933") - 0.25

        def year():
            t = self.t()
            a = gate(t, yr_t, yr_t + 0.3, t1 - 0.5, t1)
            if a <= 0:
                return VGroup()
            y = int(round(1900 + 33 * sm((t - yr_t) / 0.8)))
            m = glyphs(f"PROVED {y}", 26, AMBER, NUM).move_to(V(x_r, 1.82))
            m.set_fill(opacity=a)
            return VGroup(m)

        self.zr(year, z=10)
        rows = [("ANY 2 QUANTITIES", w("name", "two") - 0.15, INK),
                ("NO JUMPS, ON A BALL", w("name", "without") - 0.15, INK),
                ("SOME OPPOSITE PAIR", w("name", "Some") - 0.15, AMBER),
                ("MATCHES IN BOTH", w("name", "both") - 0.15, AMBER)]
        for k, (s, tt, c) in enumerate(rows):
            m = txt(s, 30, c).move_to(V(x_r, 1.05 - 0.5 * k))
            self.text(m, tt, t1, z=10, fade=0.3)
        # the limit: 2 yes, 3 no
        lim_t = w("name", "limit") - 0.3
        three_t = w("name", "three") - 0.15
        no_t = w("name", "no") - 0.1

        def limit():
            t = self.t()
            a = gate(t, lim_t, lim_t + 0.4, t1 - 0.5, t1)
            g = VGroup()
            if a <= 0:
                return g
            y = -1.75
            box = RoundedRectangle(corner_radius=0.16, width=5.7, height=1.45 if t > three_t else 0.95, fill_color=PANEL,
                                   fill_opacity=0.95 * a, stroke_width=0).move_to(V(x_r, y - (0.05 if t > three_t else 0)))
            g.add(box)
            L = x_r - 2.55
            two = glyphs("2 QUANTITIES:", 26, INK, NUM)
            ok = glyphs("ALWAYS", 26, AMBER, NUM)
            yy = y + (0.22 if t > three_t else 0)
            two.move_to(V(L + two.width / 2, yy))
            ok.next_to(two, RIGHT, buff=0.2)
            for m in (two, ok):
                m.set_fill(opacity=a)
            g.add(two, ok)
            ta = a * sm((t - three_t) / 0.35)
            if ta > 0:
                th = glyphs("3 QUANTITIES:", 26, INK, NUM)
                th.move_to(V(L + th.width / 2, y - 0.32))
                no = glyphs("NOT ALWAYS", 26, ROSE, NUM).next_to(th, RIGHT, buff=0.2)
                th.set_fill(opacity=ta)
                no.set_fill(opacity=ta * sm((t - no_t) / 0.3))
                g.add(th, no)
            return g

        self.zr(limit, z=11)

    # ================= notes =================
    def build_notes(self):
        def note(s, t_in, t_out):
            m = Text(s, font=NUM, font_size=17, color=DIM).to_corner(UR, buff=0.3)
            m.set_z_index(40)
            self.pin(m)
            self.win(m, t_in, t_out, 0.3)

        note("ILLUSTRATIVE WEATHER", self.B[0] + 0.6, self.B[1] - 0.2)
        note("ILLUSTRATIVE WEATHER", self.C[0] + 0.6, self.C[1] - 0.2)
        note("ILLUSTRATIVE WEATHER", self.D[0] + 0.6, self.PAN - 0.1)

    # ================= camera, transitions, hits =================
    def camera_plan(self):
        # iris opens each flat stretch out of the 3D dissolve
        for s in (self.A, self.B, self.C, self.D):
            self.transition(s[0] - 0.42, "iris", dur=1.1, sfx=None)
        A, B = self.A, self.B
        # lifts: push to the building as the cabins arrive, to the displays for the question
        self.shot(A[0] - 0.6, (-2.7, 0.25), 1.08, 0.05)                 # open close on the building (under the 3D dissolve)
        self.shot(A[0] + 0.1, (-2.7, 0.25), 1.12, w("lifts", "One", 2) - A[0] - 0.4)
        self.shot(w("lifts", "One", 2) - 0.15, (0.0, 0.3), 1.03, 1.5)     # pull back as the floor displays arrive
        self.shot(w("lifts", "Were") - 0.3, (0.6, 0.5), 1.05, 1.2)
        self.shot(w("lifts", "must") - 0.1, (0.0, 0.0), 1.0, 1.0)
        self.shot(w("rule", "Hold") - 0.2, (0.6, -0.2), 1.05, 1.4)
        self.shot(A[1] - 0.9, (0.0, 0.0), 1.0, 0.6)
        # drum: settle on the drum, open to the chart, push on the crossing
        self.shot(B[0] + 0.3, (-0.6, 0.3), 1.05, 0.02)
        self.shot(w("cross", "And") - 0.2, (0.0, 0.2), 1.0, 1.6)
        self.shot(w("cross", "Somewhere") - 0.2, (-1.0, 0.55), 1.06, 1.8)
        self.shot(w("cross", "Two", 3) - 0.2, (-1.0, 0.65), 1.1, 1.4)
        self.shot(B[1] - 0.6, (0.0, 0.0), 1.0, 0.4)
        # map: slow creep in, then back
        C = self.C
        self.shot(C[0] + 0.3, (0.0, 0.3), 1.0, 0.02)
        self.shot(w("pressure", "Could") - 0.4, (0.0, 0.55), 1.05, 2.5)
        self.shot(w("pressure", "our") - 0.3, (0.0, 0.2), 1.0, 1.0)
        # drum 2 -> the theorem stage
        D = self.D
        self.shot(D[0] + 0.3, (-0.3, 0.3), 1.03, 0.02)
        self.shot(w("level", "But") - 0.2, (0.0, 0.25), 1.0, 1.4)
        self.shot(w("level", "everything") - 0.4, (-0.15, 0.3), 1.03, 1.6)
        self.shot(self.PAN, (self.NAME_X - 3.0, -0.3), 1.45, 1.4)
        self.shot(w("name", "theorem") - 0.3, (self.NAME_X, 0.0), 1.0, 1.6)
        self.shot(w("name", "Some") - 0.4, (self.NAME_X - 0.6, 0.0), 1.05, 2.0)
        self.shot(w("name", "limit") - 0.6, (self.NAME_X, 0.0), 1.0, 1.4)

    def sound_plan(self):
        # cold open + hook (3D)
        self.sfx("chime", at=0.25, note="D6")
        self.sfx("whoosh", at=2.0, dur=0.5)
        self.sfx("pop", at=w("hook", "two"))
        for k in range(6):
            self.sfx("tick", at=w("hook", "Exactly") + 0.07 * k, note="E6", soft=True)
        for k in range(10):   # a clock that speeds up under "every second of every day"
            self.sfx("tick", at=w("hook", "every") - 0.6 + 0.24 * k - 0.006 * k * k, note="G5", soft=True)
        self.sfx("thud", at=w("hook", "thermometer") + 0.3)
        self.sfx("chime", at=w("promise", "twice"), note="G6")
        self.sfx("whoosh", at=w("skewer", "Push") + 0.2, dur=0.6)
        self.sfx("pop", at=w("skewer", "Madrid"))
        self.sfx("pop", at=w("skewer", "Zealand"))
        self.sfx("pop", at=w("skewer", "States"))
        self.sfx("thud", at=w("skewer", "Ocean"))
        self.sfx("chime", at=w("problem", "agree"), note="A5")
        # lifts
        self.sfx("chime", at=w("lifts", "top"), note="D6")
        self.sfx("chime", at=w("lifts", "ground"), note="G5")
        self.sfx("whoosh", at=w("lifts", "A", 2) + 0.1, dur=0.5)
        self.sfx("chime", at=w("lifts", "pass"), note="B5")
        self.sfx("pop", at=w("lifts", "teleport"))
        self.sfx("chime", at=w("rule", "level"), note="D6")
        # equator turn + swap (3D)
        self.sfx("pop", at=w("equator", "27"))
        self.sfx("pop", at=w("equator", "22"))
        self.sfx("whoosh", at=w("equator", "turn") + 0.2, dur=1.2)
        self.sfx("tick", at=w("swap", "Pause"), note="G5", soft=True)
        self.sfx("riser", at=w("swap", "swapped") - 1.4, dur=1.4)
        self.sfx("impact", at=w("swap", "swapped"))
        # drum
        for k in range(14):
            self.sfx("click", at=w("cross", "Here's") + 0.3 + 0.5 * k)
        self.sfx("whoosh", at=w("cross", "And") + 0.1, dur=0.8)
        for wd in ("21", "22", "23"):
            self.sfx("tick", at=w("cross", wd), note="E6", soft=True)
        self.sfx("chime", at=w("cross", "cross"), note="D6")
        self.sfx("riser", at=w("cross", "One") - 1.3, dur=1.3)
        self.sfx("impact", at=w("cross", "One"), big=True)
        # circles / catch (3D)
        for k in range(5):
            self.sfx("tick", at=w("anywhere", "matches") + 0.12 * k, note=("D5", "G5", "A5", "B5", "D6")[k], soft=True)
        self.sfx("thud", at=w("catch", "map"))
        # map
        self.sfx("whoosh", at=w("pressure", "pressure") - 0.1, dur=1.2)
        self.sfx("pop", at=w("pressure", "highs"))
        self.sfx("pop", at=w("pressure", "lows"))
        self.sfx("chime", at=w("pressure", "agree"), note="G6")
        self.sfx("thud", at=w("pressure", "off"))
        # seam + walk (3D)
        self.sfx("whoosh", at=w("seam", "Light") + 0.1, dur=1.4)
        self.sfx("chime", at=w("seam", "antipode", 2), note="B5")
        self.sfx("impact", at=w("walk", "swapped"))
        # drum 2 + payoff
        for k in range(10):
            self.sfx("click", at=w("level", "On") + 0.5 * k)
        self.sfx("chime", at=w("level", "cross"), note="D6")
        self.sfx("chime", at=w("level", "Same"), note="G5")
        self.sfx("chime", at=w("level", "Same", 2), note="B5")
        self.sfx("riser", at=w("level", "Right") - 1.5, dur=1.5)
        self.sfx("impact", at=w("level", "Right"), big=True)
        # theorem
        self.sfx("whoosh", at=self.PAN + 0.4, dur=0.9)
        self.sfx("chime", at=w("name", "1933"), note="D6")
        self.sfx("whoosh", at=w("name", "full"), dur=0.7)
        self.sfx("pop", at=w("name", "limit"))
        self.sfx("thud", at=w("name", "match"))
        # ending (3D)
        self.sfx("chime", at=w("ending", "watch"), note="G5")
        self.sfx("chime", at=w("ending", "there", 1), note="D6")
