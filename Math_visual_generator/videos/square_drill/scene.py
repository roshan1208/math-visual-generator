"""A drill that makes square holes: the Reuleaux triangle, constant width, and Barbier's theorem.

World: a machinist's bench of brushed steel. The central device is THE GAUGE: two steel jaws that clamp any shape and
read its width. It returns as the four-jaw box (the drill's guide), the rolling lanes (a floor and a ceiling one width
apart), and the coin chute. Role colours: AMBER = the Reuleaux shapes (hero), ICE = circle/coin, ROSE = what fails,
LIME = measurements. 3D shots (three/src/shots/square_drill_*.tsx) replace 0-promise:shape, wander:Its-corners and
ending-end; here those stretches are bare background, and the 2D content cross-fades at the hand-offs.
Every shape is exact: rolling poses come from arc length (no slip), the bit's pose in the box pushes it flush
against two walls (constant width does the rest), and the cut area is the exact swept region.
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
    return interpolate_color(ManimColor(a), ManimColor(b), clip01(t))


def V(x, y=0.0):
    return np.array([x, y, 0.0])


STEEL = mix(BG, INK, 0.30)
STEEL_HI = mix(BG, INK, 0.56)
STEEL_LO = mix(BG, INK, 0.15)
SILVER = mix(DIM, INK, 0.55)
HOLE = "#070504"


# ================= exact geometry (unit width, centred) =================
def rotp(P, a):
    c, s = math.cos(a), math.sin(a)
    return P @ np.array([[c, s], [-s, c]])


def reul(n=3, wd=1.0, m=600, rot=PI / 2):
    """Regular Reuleaux n-gon of width wd, counter-clockwise; vertex 0 at angle rot. Returns (boundary, vertices)."""
    R = wd / (2 * math.cos(PI / (2 * n)))
    vs = np.array([[R * math.cos(rot + TAU * k / n), R * math.sin(rot + TAU * k / n)] for k in range(n)])
    out, per = [], m // n
    for k in range(n):
        c, a, b = vs[k], vs[(k + (n - 1) // 2) % n], vs[(k + (n + 1) // 2) % n]
        t0 = math.atan2(a[1] - c[1], a[0] - c[0])
        t1 = math.atan2(b[1] - c[1], b[0] - c[0])
        d = (t1 - t0 + PI) % TAU - PI
        for t in np.linspace(t0, t0 + d, per, endpoint=False):
            out.append(c + wd * np.array([math.cos(t), math.sin(t)]))
    return np.array(out), vs


def lumpy(wd=1.0, m=600):
    """A constant-width curve with no symmetry (support function w/2 + odd harmonics), as in verify.py."""
    t = np.linspace(0, TAU, m, endpoint=False)
    a3, b5, a7 = 0.03, 0.005, 0.0015
    h = 0.5 + a3 * np.cos(3 * t + 0.4) + b5 * np.sin(5 * t + 1.1) + a7 * np.cos(7 * t + 2.0)
    hp = -3 * a3 * np.sin(3 * t + 0.4) + 5 * b5 * np.cos(5 * t + 1.1) - 7 * a7 * np.sin(7 * t + 2.0)
    return wd * np.c_[h * np.cos(t) - hp * np.sin(t), h * np.sin(t) + hp * np.cos(t)]


def circ(wd=1.0, m=360):
    t = np.linspace(-PI / 2, 3 * PI / 2, m, endpoint=False)
    return 0.5 * wd * np.c_[np.cos(t), np.sin(t)]


def square(side=1.0, m=400):
    c = side / 2 * np.array([[-1, -1], [1, -1], [1, 1], [-1, 1], [-1, -1]])
    return np.concatenate([np.linspace(c[k], c[k + 1], m // 4, endpoint=False) for k in range(4)])


def tri(side=1.0, m=399):
    R = side / math.sqrt(3)
    c = np.array([[R * math.cos(PI / 2 + TAU * k / 3), R * math.sin(PI / 2 + TAU * k / 3)] for k in range(4)])
    c = c[[1, 2, 0, 1]]
    return np.concatenate([np.linspace(c[k], c[k + 1], m // 3, endpoint=False) for k in range(3)])


class Roller:
    """Rolls a convex boundary along a floor without slipping: rotate clockwise by phi, then translate so the lowest
    point sits on the floor at x = (arc length rolled). pose(phi) is in roller units, contact starts at x = 0."""

    def __init__(self, P, turns=1.6, steps=2400):
        self.P = P
        seg = np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1)
        cum = np.concatenate([[0], np.cumsum(seg)])
        per = cum[-1]
        self.per = per
        self.ph = np.linspace(0, TAU * turns, steps)
        cx, cy, top = np.zeros(steps), np.zeros(steps), np.zeros(steps)
        s, prev = 0.0, None
        for i, a in enumerate(self.ph):
            Q = rotp(P, -a)
            j = int(np.argmin(Q[:, 1]))
            if prev is not None:
                s += ((cum[j] - cum[prev] + per / 2) % per) - per / 2
            prev = j
            cx[i], cy[i] = s - Q[j, 0], -Q[j, 1]
            top[i] = Q[:, 1].max() + cy[i]
        self.cx, self.cy, self.top = cx, cy, top

    def centre(self, phi):
        return np.array([np.interp(phi, self.ph, self.cx), np.interp(phi, self.ph, self.cy)])

    def pose(self, phi):
        return rotp(self.P, -phi) + self.centre(phi)

    def plank(self, phi):
        return float(np.interp(phi, self.ph, self.top))


def box_pose(P, th, bc, side):
    """The shape turned by th, pushed flush into the box's lower-left walls; returns (points, centre)."""
    Q = rotp(P, th)
    off = np.array([bc[0] - side / 2, bc[1] - side / 2]) - Q.min(axis=0)
    return Q + off, off


def sweep_table():
    """Cut region of a width-1 Reuleaux bit turning in a unit box, as a radial function from the box centre,
    accumulated over the turn (complete after 120 degrees)."""
    P, _ = reul(3, 1.0, 1200)
    K = 900
    ang = np.linspace(-PI, PI, K, endpoint=False)
    th = np.linspace(0, TAU / 3, 721)
    Rr = np.zeros((len(th), K))
    for i, a in enumerate(th):
        Q, _ = box_pose(P, a, (0, 0), 1.0)
        pa, pr = np.arctan2(Q[:, 1], Q[:, 0]), np.hypot(Q[:, 0], Q[:, 1])
        o = np.argsort(pa)
        Rr[i] = np.interp(ang, pa[o], pr[o], period=TAU)
    C = np.maximum.accumulate(Rr, axis=0)
    area = 0.5 * (C ** 2).sum(axis=1) * (TAU / K)
    area *= (2 * math.sqrt(3) + PI / 6 - 3) / area[-1]  # pin the ray-sampled total to the exact 0.98770
    return th, ang, C, area


TH, ANG, CUT, CUT_AREA = sweep_table()
EXACT = 2 * math.sqrt(3) + PI / 6 - 3


def cut_region(th, side, bc):
    i = int(np.clip(np.searchsorted(TH, min(th, TAU / 3)), 0, len(TH) - 1))
    r = CUT[i] * side
    return np.c_[bc[0] + r * np.cos(ANG), bc[1] + r * np.sin(ANG)], CUT_AREA[i]


def sq_ray(side):
    """Distance from the box centre to the box wall along each ray in ANG."""
    c, s = np.abs(np.cos(ANG)), np.abs(np.sin(ANG))
    return side / 2 / np.maximum(c, s)


# ================= drawing =================
def pv(P2):
    return np.c_[P2, np.zeros(len(P2))]


def shp(P2, stroke=BLACK, sw=0.0, so=1.0, fill=BLACK, fo=0.0, closed=True) -> VMobject:
    m = VMobject()
    pts = np.vstack([P2, P2[:1]]) if closed else P2
    m.set_points_as_corners(pv(pts))
    m.set_fill(fill, fo)
    m.set_stroke(stroke, sw, so)
    m.joint_type = LineJointType.ROUND
    return m


def glowline(P2, color, sw, op=1.0, closed=True) -> VGroup:
    return VGroup(shp(P2, color, sw * 5.5, 0.07 * op, closed=closed), shp(P2, color, sw * 2.4, 0.2 * op, closed=closed),
                  shp(P2, color, sw, op, closed=closed))


def body(P2, edge, fill, a=1.0, fo=0.9, sw=3.0, glow=0.0, shadow_=True) -> VGroup:
    """A solid object: soft shadow, fill, lit edge (+ optional glow of the edge colour)."""
    g = VGroup()
    if shadow_:
        g.add(shp(P2 + np.array([0.05, -0.08]), fill=BLACK, fo=0.35 * a))
    if glow:
        g.add(shp(P2, edge, sw * 7, 0.06 * glow * a), shp(P2, edge, sw * 3, 0.16 * glow * a))
    g.add(shp(P2, edge, sw, a, fill, fo * a))
    return g


def rect(x0, y0, x1, y1):
    return np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]])


def bar(x0, y0, x1, y1, a=1.0, col=STEEL, hi=STEEL_HI) -> VGroup:
    """A steel bar with a bright top edge and a soft shadow."""
    P = rect(x0, y0, x1, y1)
    return VGroup(shp(P + np.array([0.04, -0.07]), fill=BLACK, fo=0.4 * a),
                  shp(P, hi, 1.4, 0.8 * a, col, 0.97 * a),
                  shp(np.array([[x0 + 0.02, y1 - 0.025], [x1 - 0.02, y1 - 0.025]]), INK, 1.6, 0.35 * a, closed=False))


def dashed(a, b, color, sw=2.0, op=1.0, dash=0.12, gap=0.09) -> VMobject:
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    if L < 1e-6:
        return VMobject()
    u = (b - a) / L
    s = np.arange(0, L, dash + gap)
    e = np.minimum(s + dash, L)
    return segments(pv(a + np.outer(s, u)), pv(a + np.outer(e, u)), stroke_color=color, stroke_width=sw, stroke_opacity=op)


def dashed_loop(P2, color, sw=2.0, op=1.0, every=2) -> VMobject:
    A = P2[::every]
    B = np.roll(A, -1, axis=0)
    keep = np.arange(len(A)) % 2 == 0
    return segments(pv(A[keep]), pv(B[keep]), stroke_color=color, stroke_width=sw, stroke_opacity=op)


def dot(p, r, color, op=1.0) -> VGroup:
    return VGroup(Circle(radius=r * 2.6, stroke_width=0, fill_color=color, fill_opacity=0.16 * op).move_to(V(*p)),
                  Circle(radius=r, stroke_width=0, fill_color=color, fill_opacity=op).move_to(V(*p)))


def g(s, size=26, color=INK, op=1.0) -> VMobject:
    m = glyphs(s, size, color, font=MATH_FONT)
    m.set_fill(color, op)
    return m


def label(s, size=26, color=INK, spacing=0) -> MarkupText:
    txt = f'<span letter_spacing="{spacing}">{s}</span>' if spacing else s
    return MarkupText(txt, font=MATH_FONT, font_size=size, color=color)


def arc_pts(c, r, a0, a1, n=48):
    t = np.linspace(a0, a1, n)
    return np.c_[c[0] + r * np.cos(t), c[1] + r * np.sin(t)]


def wedge(c, r, a0, a1, n=40):
    return np.vstack([[c], arc_pts(c, r, a0, a1, n)])


def jaws(cx, cy, gap, h, a=1.0, read=None, rcol=LIME, live=1.0) -> VGroup:
    """THE GAUGE: two steel jaws whose inner faces sit gap apart, hung from a rail with a width readout."""
    gr = VGroup()
    if a <= 0:
        return gr
    jw = 0.34
    top = cy + h / 2
    gr.add(bar(cx - 3.3, top + 0.12, cx + 3.3, top + 0.44, a))
    for sgn in (-1, 1):
        xi = cx + sgn * gap / 2
        xo = xi + sgn * jw
        gr.add(bar(min(xi, xo), cy - h / 2, max(xi, xo), top + 0.12, a))
        gr.add(shp(np.array([[xi, cy - h / 2 + 0.05], [xi, top + 0.05]]), LIME, 2.2, 0.55 * a * live, closed=False))
    if read is not None:
        txt = g(read, 30, rcol, a)
        pad = shp(rect(-txt.width / 2 - 0.22, -0.2, txt.width / 2 + 0.22, 0.2) + np.array([cx, top + 0.28]),
                  rcol, 1.5, 0.5 * a, BG, 0.92 * a)
        gr.add(pad, txt.move_to(V(cx, top + 0.28)))
    return gr


def box4(cx, cy, S, a=1.0, cross=1.0) -> VGroup:
    """The four-jaw box (inner side S). cross < 1 slides the crosswise jaws in from outside."""
    gr = VGroup()
    if a <= 0:
        return gr
    t = 0.36
    off = (1 - cross) * 3.0
    gr.add(shp(rect(cx - S / 2, cy - S / 2, cx + S / 2, cy + S / 2), fill=HOLE, fo=0.55 * a * cross))
    if cross > 0:
        gr.add(bar(cx - S / 2 - t, cy + S / 2 + off, cx + S / 2 + t, cy + S / 2 + t + off, a * cross))
        gr.add(bar(cx - S / 2 - t, cy - S / 2 - t - off, cx + S / 2 + t, cy - S / 2 - off, a * cross))
    gr.add(bar(cx - S / 2 - t, cy - S / 2 - t, cx - S / 2, cy + S / 2 + t, a))
    gr.add(bar(cx + S / 2, cy - S / 2 - t, cx + S / 2 + t, cy + S / 2 + t, a))
    return gr


def compass(pivot, pencil, a=1.0) -> VGroup:
    p, q = np.asarray(pivot, float), np.asarray(pencil, float)
    d = q - p
    L = np.linalg.norm(d)
    if L < 1e-6:
        return VGroup()
    n = np.array([-d[1], d[0]]) / L
    hinge = (p + q) / 2 + n * max(0.9, 0.55 * L)
    gr = VGroup(shp(np.array([p, hinge]), STEEL_HI, 5, a, closed=False), shp(np.array([hinge, q]), STEEL_HI, 5, a, closed=False),
                shp(np.array([p, hinge]), INK, 1.4, 0.5 * a, closed=False))
    gr.add(dot(hinge, 0.07, INK, a), dot(q, 0.05, AMBER, a))
    return gr


# ================= the scene =================
class SquareDrill(BaseScene):
    def construct(self):
        self.init_stage()
        self.times()
        self.build_promise()
        self.build_rollers()
        self.build_race1()
        self.build_jaws()
        self.build_build()
        self.build_wheel()
        self.build_box()
        self.build_corners()
        self.build_race3()
        self.build_slices()
        self.build_fence()
        self.build_coins()
        self.build_manhole()
        self.camera_plan()
        self.sound_plan()
        self.run_to(END - 0.02)
        self.finish_stage()

    def zr(self, fn, z):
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
        self.M1 = (w("promise", "shape") - 0.05, w("wander", "Its") + 0.5)
        self.M2 = (PH["corners"] - 0.55, PH["ending"] + 0.5)
        self.S = 3.2  # the hand-off width: 432 px at 1080p

    def on(self, t) -> bool:
        return self.M1[0] <= t <= self.M1[1] or self.M2[0] <= t <= self.M2[1]

    # ================= promise: not a circle, acts like one; the race teaser =================
    def build_promise(self):
        P, _ = reul(3, self.S)
        C = circ(self.S)
        t0, t1 = self.M1[0], PH["rollers"] - 0.2
        tc, tb, tr = w("promise", "circle"), w("promise", "but"), w("promise", "race")
        t5, ttie = w("promise", "five"), w("promise", "tie")
        small = 0.92
        shapes = [circ(small), reul(3, small)[0], reul(5, small)[0], reul(7, small)[0], lumpy(small)]
        rolls = [Roller(s / small, turns=1.05, steps=900) for s in shapes]
        cols = [ICE, AMBER, AMBER, AMBER, AMBER]
        ys = [2.3, 1.15, 0.0, -1.15, -2.3]
        x0 = -1.9

        def fx():
            t = self.t()
            gr = VGroup()
            if not t0 - 0.1 <= t <= t1 + 0.6:
                return gr
            out = 1 - sm((t - tr) / 0.6)
            sep = sm((t - tb) / 1.0)
            spin = max(0.0, t - tb) * 0.7
            # hero pair
            if out > 0:
                a_r = sm((t - t0) / 0.3) * out
                cR = np.array([2.1 * sep, 0.0])
                Q = rotp(P, spin) + cR
                gr.add(body(Q, AMBER, mix(BG, AMBER, 0.48), a_r, 0.95, 4, glow=1.0))
                a_c = sm((t - tc) / 0.5) * out
                if a_c > 0:
                    cC = np.array([-2.1 * sep, 0.0])
                    if sep < 0.05:
                        gr.add(dashed_loop(C + cC, ICE, 2.6, 0.9 * a_c))
                    else:
                        gr.add(body(rotp(C, spin) + cC, ICE, mix(BG, ICE, 0.16), a_c * sep, 0.95, 3.5, glow=0.6))
                        gr.add(shp(np.array([cC, cC + rotp(np.array([[0, self.S / 2]]), spin)[0]]), ICE, 2, 0.6 * a_c * sep, closed=False))
                    # support lines: the same width under and over both
                    for cx in (-2.1, 2.1):
                        for yy in (-self.S / 2, self.S / 2):
                            gr.add(shp(np.array([[cx - 2.0, yy], [cx + 2.0, yy]]), LIME, 2.2, 0.7 * a_c * sep, closed=False))
            # the race teaser: five shapes, one turn each, a tie
            a5 = sm((t - (tr - 0.1)) / 0.6) * (1 - sm((t - t1) / 0.5))
            if a5 > 0:
                xf = x0 + PI * small
                for k in range(5):
                    y = ys[k] - small / 2
                    gr.add(shp(np.array([[x0 - 0.6, y], [xf + 1.6, y]]), STEEL_HI, 2, 0.6 * a5, closed=False))
                    gr.add(shp(np.array([[x0 - 0.6, y + small], [xf + 1.6, y + small]]), STEEL_HI, 2, 0.6 * a5, closed=False))
                    u = sm((t - t5 - 0.15 * k) / max(0.5, ttie - t5 - 0.35))
                    phi = TAU * u
                    Q = rolls[k].pose(phi) * small + np.array([x0, y])
                    gr.add(body(Q, cols[k], mix(BG, cols[k], 0.36), a5, 0.95, 2.4, glow=0.5, shadow_=False))
                    mk = rotp(shapes[k][:1] / small, -phi)[0] * small + rolls[k].centre(phi) * small + np.array([x0, y])
                    gr.add(dot(mk, 0.035, INK, a5))
                fin = sm((t - ttie + 0.25) / 0.4)
                if fin > 0:
                    gr.add(glowline(np.array([[xf, ys[0] + small / 2 + 0.2], [xf, ys[-1] - small / 2 - 0.2]]), LIME, 3, a5 * fin, closed=False))
            return gr

        self.zr(fx, 5)

    # ================= rollers: logs under a plank =================
    def build_rollers(self):
        t0, t1 = PH["rollers"] - 0.3, PH["race1"] - 0.3
        fl = -1.7
        r = 0.5
        tw, tl = w("rollers", "same"), w("rollers", "rises")

        def fx():
            t = self.t()
            gr = VGroup()
            if not t0 <= t <= t1 + 0.6:
                return gr
            a = sm((t - t0) / 0.6) * (1 - sm((t - t1) / 0.5))
            v = 0.2 * max(0.0, t - (t0 + 0.6))
            gr.add(bar(-7.6, fl - 0.5, 7.6, fl, a, STEEL_LO, STEEL))
            px = -1.4 + v
            top = fl + 2 * r
            for k, x in enumerate((-1.3, 0.3, 1.9)):
                xc = -1.4 + x + v / 2
                ang = -(v / 2) / r + k
                Q = circ(2 * r) + np.array([xc, fl + r])
                gr.add(body(Q, ICE, mix(BG, ICE, 0.36), a, 0.95, 2.5))
                for s in (0, PI / 2):
                    d = np.array([math.cos(ang + s), math.sin(ang + s)]) * r * 0.85
                    gr.add(shp(np.array([[xc, fl + r] - d, [xc, fl + r] + d]), ICE, 1.6, 0.45 * a, closed=False))
                if k == 1:
                    aw = sm((t - tw) / 0.5) * (1 - sm((t - tl + 0.3) / 0.5))
                    if aw > 0:
                        d = np.array([math.cos(ang * 1.0), math.sin(ang * 1.0)]) * r
                        gr.add(glowline(np.array([[xc, fl + r] - d, [xc, fl + r] + d]), LIME, 3, a * aw, closed=False))
            gr.add(bar(px - 2.75, top, px + 2.75, top + 0.16, a, mix(BG, AMBER, 0.32), mix(BG, AMBER, 0.55)))
            stone = np.array([[px - 1.5, top + 0.16], [px + 1.45, top + 0.16], [px + 1.3, top + 1.55], [px + 0.4, top + 1.85],
                              [px - 1.2, top + 1.7]])
            gr.add(body(stone, mix(BG, DIM, 0.8), mix(BG, DIM, 0.55), a, 0.97, 2))
            al = sm((t - tl) / 0.5)
            if al > 0:
                gr.add(glowline(np.array([[-7, top + 0.16], [7, top + 0.16]]), LIME, 2.2, 0.8 * a * al, closed=False))
            return gr

        self.zr(fx, 4)
        for txt, ta in (("SAME WIDTH, EVERY WAY", tw), ("NEVER RISES, NEVER DIPS", tl)):
            lab = label(txt, 26, LIME, 3).move_to(V(0, 2.9))
            self.text(lab, ta, (tl - 0.2) if ta == tw else t1, fade=0.3, pin=True)

    # ================= race 1: which planks stay flat =================
    def build_race1(self):
        t0, t1 = PH["race1"] - 0.3, PH["jaws"] - 0.3
        LW = 0.85
        floors = [2.05, 0.72, -0.61, -1.94]
        names = ["CIRCLE", "SQUARE", "TRIANGLE", "?"]
        cols = [ICE, ROSE, ROSE, AMBER]
        shapes = [circ(1.0), square(0.8), tri(1.0), reul(3, 1.0)[0]]
        rolls = [Roller(s, turns=1.4, steps=2000) for s in shapes]
        intro = [w("race1", "circle"), w("race1", "square"), w("race1", "triangle", 1), w("race1", "puffy")]
        runs = [(w("result1", "circle") - 0.2, w("result1", "circle") + 3.2),
                (w("result1", "square"), w("result1", "square") + 3.4),
                (w("result1", "triangle"), w("result1", "triangle") + 3.2),
                (w("result1", "puffy"), w("result1", "way") + 0.4)]
        self.r1_runs = runs
        tq = w("race1", "Which")
        x0 = -3.3
        self.puffy_level = (runs[3], rolls[3], floors[3], LW, x0)

        def fx():
            t = self.t()
            gr = VGroup()
            if not t0 <= t <= t1 + 0.6:
                return gr
            A = sm((t - t0) / 0.5) * (1 - sm((t - t1) / 0.5))
            for k in range(4):
                fl = floors[k]
                gr.add(bar(-4.6, fl - 0.14, 5.4, fl, A, STEEL_LO, STEEL))
                a = A * max(0.6 * sm((t - t0 - 0.6 - 0.2 * k) / 0.5), sm((t - intro[k] + 0.1) / 0.4))
                if a <= 0:
                    continue
                u = sm((t - runs[k][0]) / (runs[k][1] - runs[k][0]))
                phi = TAU * 1.25 * u
                rl = rolls[k]
                Q = rl.pose(phi) * LW + np.array([x0, fl])
                cpos = rl.centre(phi) * LW + np.array([x0, fl])
                gr.add(body(Q, cols[k], mix(BG, cols[k], 0.36), a, 0.95, 2.6, glow=0.6 if k == 3 else 0.0))
                mk = rotp(shapes[k][:1], -phi)[0] * LW + cpos
                gr.add(shp(np.array([cpos, mk]), INK, 1.6, 0.5 * a, closed=False))
                ytop = rl.plank(phi) * LW + fl
                # the plank's trail: its height history
                if u > 0:
                    us = np.linspace(0, phi, 90)
                    tr = np.c_[[rl.centre(p)[0] * LW + x0 for p in us], [rl.plank(p) * LW + fl + 0.2 for p in us]]
                    flat = k in (0, 3)
                    gr.add(glowline(tr, LIME if flat else ROSE, 2.2, 0.85 * a, closed=False))
                gr.add(bar(cpos[0] - 0.95, ytop, cpos[0] + 0.95, ytop + 0.09, a, mix(BG, AMBER, 0.32), mix(BG, AMBER, 0.6)))
                gq = sm((t - tq) / 0.4) * (1 - sm((t - runs[1][0] + 0.3) / 0.4))
                if gq > 0:
                    yl = rl.plank(0) * LW + fl + 0.09
                    gr.add(dashed([x0 - 1.2, yl], [4.6, yl], LIME, 1.6, 0.55 * a * gq))
                    q = g("?", 34, AMBER, a * gq * (0.75 + 0.25 * math.sin(6 * t + k)))
                    gr.add(q.move_to(V(4.9, fl + 0.5)))
            return gr

        self.zr(fx, 4)
        for k in range(4):
            lab = label(names[k], 20, cols[k] if k else ICE, 2).move_to(V(-5.6, floors[k] + 0.42))
            self.text(lab, intro[k], t1)
        self.hit(w("result1", "level"), at=V(0.6, floors[3] + 0.95), color=LIME, power=0.75, sparks=False, punch=False)

    # ================= the jaws: same width every way =================
    def build_jaws(self):
        t0, t1 = PH["jaws"] - 0.3, PH["build"] - 0.3
        S = self.S
        P, _ = reul(3, S)
        Sq = square(S / 1.0)
        tg, tt, tci, ttr, t41 = (w("jaws", "Grip"), w("jaws", "turn"), w("jaws", "circle"), w("jaws", "Try"),
                                 w("jaws", "forty-one"))
        cy = -0.25

        def fx():
            t = self.t()
            gr = VGroup()
            if not t0 <= t <= t1 + 0.6:
                return gr
            A = sm((t - t0) / 0.5) * (1 - sm((t - t1) / 0.5))
            swap = sm((t - ttr) / 0.6)
            th = 0.55 * max(0.0, t - tt) if swap < 1 else 0.0
            shapes = []
            if swap < 1:
                Q = rotp(P, th)
                Q = Q - np.array([(Q[:, 0].max() + Q[:, 0].min()) / 2, (Q[:, 1].max() + Q[:, 1].min()) / 2 - cy])
                shapes.append((Q, AMBER, 1 - swap))
            if swap > 0:
                ths = (PI / 4) * sm((t - ttr - 0.4) / max(0.6, t41 - ttr - 0.4)) + 0.25 * max(0.0, t - t41 - 0.6)
                Q2 = rotp(Sq, ths)
                Q2 = Q2 + np.array([0, cy])
                shapes.append((Q2, ROSE, swap))
            gap = 0.0
            for Q, col, a in shapes:
                gr.add(body(Q, col, mix(BG, col, 0.36), A * a, 0.95, 4, glow=0.8 if col == AMBER else 0.3))
                gap = max(gap, (Q[:, 0].max() - Q[:, 0].min())) if a > 0.5 else gap
            if swap > 0.5:
                gap = shapes[-1][0][:, 0].max() - shapes[-1][0][:, 0].min()
            else:
                gap = S
            inn = sm((t - tg) / 1.3)
            gap_draw = gap + (1 - inn) * 9
            ac = sm((t - tci) / 0.5) * (1 - sm((t - ttr + 0.4) / 0.5))
            if ac > 0:
                gr.add(dashed_loop(circ(S) + np.array([0, cy]), ICE, 2.6, 0.85 * A * ac))
            col = ROSE if gap > S * 1.02 else LIME
            gr.add(jaws(0, cy, gap_draw, S + 0.5, A * sm((t - tg) / 0.4), read=f"WIDTH  {gap / S:.2f}", rcol=col))
            return gr

        self.zr(fx, 6)
        lab = label("+41%", 40, ROSE).move_to(V(4.6, -0.25))
        self.text(lab, t41, t1)

    # ================= build: the compass construction =================
    def build_build(self):
        t0, t1 = PH["build"] - 0.3, PH["wheel"] - 0.3
        S = 3.9
        cy = 0.0
        P, vs = reul(3, S)
        P, vs = P + np.array([0, cy]), vs + np.array([0, cy])
        per = len(P) // 3
        arcs = [P[k * per:(k + 1) * per + 1] if k < 2 else np.vstack([P[2 * per:], P[:1]]) for k in range(3)]
        tT = w("build", "triangle")
        tP, tS, tD, tR = w("build", "Put"), w("build", "stretch"), w("build", "draw", 2), w("build", "Repeat")
        tE, tW, tC = w("build", "Every"), w("build", "width"), w("build", "called")
        draw_t = [(tR + 1.25, tR + 2.35), (tD, tD + 1.4), (tR, tR + 1.15)]  # arc k centred at vertex k

        def fx():
            t = self.t()
            gr = VGroup()
            if not t0 <= t <= t1 + 0.6:
                return gr
            A = sm((t - t0) / 0.5) * (1 - sm((t - t1) / 0.5))
            ag = A * (1 - sm((t - tT - 0.3) / 0.8))
            if ag > 0:
                gr.add(body(rotp(P - np.array([0, cy]), 0.5 * (t - t0)) + np.array([0, cy]), AMBER, mix(BG, AMBER, 0.3),
                            ag * 0.85, 0.9, 3, glow=0.5))
            # the equilateral triangle, drawn edge by edge
            for k in range(3):
                u = clip01((t - tT - 0.35 * k) / 0.45)
                if u > 0:
                    a, b = vs[(k + 1) % 3], vs[(k + 2) % 3]
                    gr.add(shp(np.array([a, a + (b - a) * ease(u)]), INK, 2.4, 0.65 * A, closed=False))
            atf = A * sm((t - tT - 0.6) / 0.6)
            if atf > 0:
                gr.add(shp(vs, fill=mix(BG, INK, 0.42), fo=0.7 * atf))
            for k in range(3):
                gr.add(dot(vs[k], 0.06, INK, A * sm((t - tT) / 0.3)))
            done = sm((t - draw_t[0][1]) / 0.6)
            if done > 0:
                gr.add(shp(P, fill=AMBER, fo=0.3 * A * done))
            for k in range(3):
                u = clip01((t - draw_t[k][0]) / (draw_t[k][1] - draw_t[k][0]))
                if u > 0:
                    n = max(2, int(len(arcs[k]) * ease(u)))
                    gr.add(glowline(arcs[k][:n], AMBER, 4, A, closed=False))
                    if u < 1:
                        gr.add(dot(arcs[k][n - 1], 0.06, AMBER, A))
            # the compass, on vertex 1 (bottom-left), drawing the right-hand arc
            ac = sm((t - tP) / 0.5) * (1 - sm((t - tR - 2.6) / 0.6))
            if ac > 0:
                piv = vs[1]
                if t < tD:
                    st = piv + np.array([0.9, 0.5])
                    pen = st + (vs[2] - st) * sm((t - tS) / max(0.3, tD - tS))
                else:
                    kk = None
                    for k in (1, 2, 0):
                        if draw_t[k][0] <= t <= draw_t[k][1] + 0.3:
                            kk = k
                    if kk is None:
                        kk = 1 if t < tR else 0
                        u = 1.0
                    else:
                        u = clip01((t - draw_t[kk][0]) / (draw_t[kk][1] - draw_t[kk][0]))
                    piv = vs[kk]
                    n = max(1, int(len(arcs[kk]) * ease(u)))
                    pen = arcs[kk][min(n, len(arcs[kk]) - 1)]
                gr.add(compass(piv, pen, A * ac))
            # every point of an arc is one width from its corner: the radius and its two jaws
            ae = sm((t - tE) / 0.5) * (1 - sm((t - tC + 0.2) / 0.5))
            if ae > 0:
                s = 0.5 + 0.48 * math.sin(1.3 * (t - tE))
                q = arcs[1][int(s * (len(arcs[1]) - 1))]
                piv = vs[1]
                d = (q - piv) / np.linalg.norm(q - piv)
                nrm = np.array([-d[1], d[0]])
                gr.add(glowline(np.array([piv, q]), LIME, 3, A * ae, closed=False))
                lw = 1.0 + 0.6 * sm((t - tW) / 0.5)
                for p0 in (piv, q):
                    gr.add(shp(np.array([p0 - nrm * 1.6, p0 + nrm * 1.6]), LIME, 2.0 * lw, 0.75 * A * ae, closed=False))
                gr.add(g("w", 34, LIME, A * ae).move_to(V(*((piv + q) / 2 + nrm * 0.3))))
            return gr

        self.zr(fx, 6)
        lab = label("REULEAUX TRIANGLE", 34, AMBER, 6).move_to(V(0, 3.3))
        self.text(VGroup(glow(lab, AMBER, 0.18, 0.3), lab), tC, t1)
        side = label("w", 30, LIME).move_to(V(0, vs[1][1] - 0.38))
        self.text(side, w("build", "side-length"), tE)

    # ================= wheel: the wobble =================
    def build_wheel(self):
        t0, t1 = PH["wheel"] - 0.3, PH["box"] - 0.75
        fl = -1.8
        RW = 1.25
        roll_c = Roller(reul(3, 1.0)[0], turns=3.2, steps=4000)
        tW, tPut, tWob, tRem = w("wheel", "Watch"), w("wheel", "Put"), w("wheel", "wobble"), w("wheel", "Remember")
        tNQ = w("wheel", "Not")
        big = 2.1

        def cart(t, x_start, speed, ta, a, bob_col):
            gr = VGroup()
            d = max(0.0, t - ta) * speed
            phi = d / (PI * RW) * TAU  # distance rolled = perimeter * phi / 2pi
            cs = []
            for k, dx in enumerate((-1.35, 1.35)):
                c = roll_c.centre(phi) * RW + np.array([x_start + dx, fl])
                Q = roll_c.pose(phi) * RW + np.array([x_start + dx, fl])
                gr.add(body(Q, AMBER, mix(BG, AMBER, 0.36), a, 0.95, 3, glow=0.4))
                gr.add(dot(c, 0.07, bob_col, a))
                cs.append(c)
            yb = (cs[0][1] + cs[1][1]) / 2
            xb = (cs[0][0] + cs[1][0]) / 2
            bodyP = np.array([[xb - 2.1, yb + 0.8], [xb + 2.1, yb + 0.8], [xb + 1.8, yb + 1.85], [xb - 1.9, yb + 1.85]])
            gr.add(body(bodyP, STEEL_HI, STEEL, a, 0.97, 2.5))
            for c in cs:
                gr.add(shp(np.array([c, [c[0], yb + 0.85]]), STEEL_HI, 5, a, closed=False))
            return gr, yb

        def fx():
            t = self.t()
            gr = VGroup()
            if not t0 <= t <= t1 + 0.6:
                return gr
            A = sm((t - t0) / 0.5) * (1 - sm((t - t1) / 0.5))
            gr.add(bar(-7.6, fl - 0.5, 7.6, fl, A, STEEL_LO, STEEL))
            a1 = A * (1 - sm((t - tW + 0.2) / 0.5))
            if a1 > 0:
                cg, _ = cart(t, -3.6, 0.75, tNQ - 0.4, a1, INK)
                gr.add(cg)
            # one big roller under a level plank: its middle bobs three times per turn
            a2 = A * sm((t - tW) / 0.5) * (1 - sm((t - tPut + 0.2) / 0.5))
            if a2 > 0:
                ts = tW + 0.5
                u = clip01((t - ts) / (tPut - 0.6 - ts))
                phi = TAU * u
                x0 = -3.2
                Q = roll_c.pose(phi) * big + np.array([x0, fl])
                c = roll_c.centre(phi) * big + np.array([x0, fl])
                gr.add(body(Q, AMBER, mix(BG, AMBER, 0.36), a2, 0.95, 4, glow=0.6))
                top = fl + big
                gr.add(bar(c[0] - 1.7, top, c[0] + 1.7, top + 0.13, a2, mix(BG, AMBER, 0.32), mix(BG, AMBER, 0.6)))
                gr.add(dashed([-7, top + 0.13], [7, top + 0.13], LIME, 1.6, 0.6 * a2))
                us = np.linspace(0, phi, 160)
                tr = np.array([roll_c.centre(p) * big + np.array([x0, fl]) for p in us])
                if len(tr) > 1:
                    gr.add(glowline(tr, ROSE, 3, a2, closed=False))
                gr.add(dot(c, 0.09, ROSE, a2))
            # the cart again, bouncing
            a3 = A * sm((t - tPut) / 0.5)
            if a3 > 0:
                cg, yb = cart(t, -3.8, 0.8, tPut, a3, ROSE)
                gr.add(cg)
                aw = sm((t - tWob) / 0.6)
                if aw > 0:
                    col = mix(ROSE, AMBER, sm((t - tRem) / 0.8))
                    xs = np.linspace(-6.5, 6.5, 300)
                    hh = np.array([roll_c.centre(x / (PI * RW) * TAU)[1] for x in (xs + 6.5)])
                    tr = np.c_[xs, 2.35 + (hh - hh.mean()) * RW * 2.2]
                    gr.add(glowline(tr, col, 3, a3 * aw, closed=False))
            return gr

        self.zr(fx, 5)
        # count the bobs: peaks of the centre's height during the slow turn
        ts = tW + 0.5
        tp = tPut - 0.6
        us = np.linspace(0, 1, 3001)
        hs = np.array([roll_c.centre(TAU * u)[1] for u in us])
        peaks = [us[i] for i in range(1, len(us) - 1) if hs[i] > hs[i - 1] and hs[i] >= hs[i + 1] and hs[i] > 0.55]
        for k, u in enumerate(peaks[:3]):
            tk = ts + u * (tp - ts)
            c = roll_c.centre(TAU * u) * big + np.array([-3.2, fl])
            lab = label(str(k + 1), 38, ROSE).move_to(V(c[0], c[1] + 0.55))
            self.text(lab, tk, tPut - 0.3, fade=0.2)
        for txt, ta, tb, col in (("BOUNCES", tPut + 0.8, tWob - 0.2, ROSE), ("THE DRILL NEEDS IT", tRem + 0.6, t1, AMBER)):
            lab = label(txt, 26, col, 4).move_to(V(0, 3.2))
            self.text(lab, ta, tb)

    # ================= box: two more jaws; the carve race; the fixed point =================
    def build_box(self):
        t0, t1 = PH["box"] - 0.45, self.M1[1]
        S = 3.0
        cy = 0.35
        P, _ = reul(3, S)
        Cc = circ(S)
        tA, tX, tCo, tPu, tTu = (w("box", "add"), w("box", "crosswise"), w("box", "coin"), w("box", "puffy"),
                                 w("box", "turns"))
        tRace, tRo, tCor, t79 = w("carve", "race"), w("carve", "round"), w("carve", "corners"), w("carve", "seventy-nine")
        tTri, t99 = w("carve", "triangle's"), w("carve", "ninety-nine")
        tN, tThis, tIts = w("wander", "normal"), w("wander", "This"), w("wander", "Its")
        coin_cut = (tRo - 0.3, t79 + 0.2)
        tri_cut = (tTri, t99 - 0.1)
        self.box_c = (S, cy)

        m120 = max(1, round(0.6 * (tRace - tTu) / (TAU / 3)))
        spd = m120 * TAU / 3 / (tRace - tTu)  # the showcase stops on a pose identical to the start

        def theta(t):
            """The bit's turn: slow showcase in the box, then one carve, then steady."""
            if t < tTri:
                return spd * min(max(0.0, t - tTu), tRace - tTu)
            base = m120 * TAU / 3
            u = clip01((t - tri_cut[0]) / (tri_cut[1] - tri_cut[0]))
            return base + TAU / 3 * u + 0.7 * max(0.0, t - tri_cut[1])

        def fx():
            t = self.t()
            gr = VGroup()
            if not t0 <= t <= t1 + 0.1:
                return gr
            A = sm((t - t0) / 0.5) * (1 - sm((t - t1 + 0.5) / 0.5))
            split = sm((t - tPu) / 1.0)
            xL = -3.4 * split
            xR = 3.4 + (1 - split) * 8
            cross = sm((t - tA) / max(0.5, w("box", "across") - tA))
            # left box: the coin
            gr.add(box4(xL, cy, S, A, cross))
            ac = A * sm((t - tCo) / 0.5)
            if ac > 0:
                spin = 1.2 * max(0.0, t - tRo) if t > tRo else 0.0
                # carved area of the round bit: the disc, swept in as it turns
                uc = clip01((t - coin_cut[0]) / (coin_cut[1] - coin_cut[0]))
                if uc > 0:
                    gr.add(shp(wedge((xL, cy), S / 2, PI / 2, PI / 2 - TAU * ease(uc), 90), fill=ICE, fo=0.42 * ac))
                gr.add(body(rotp(Cc, -spin) + np.array([xL, cy]), ICE, mix(BG, ICE, 0.36), ac, 0.95 - 0.8 * sm(uc * 8), 3.5, glow=0.5))
                mk = rotp(np.array([[0, S / 2 - 0.15]]), -spin)[0] + np.array([xL, cy])
                gr.add(shp(np.array([[xL, cy], mk]), ICE, 2, 0.6 * ac, closed=False))
                for p in ((xL - S / 2, cy), (xL + S / 2, cy), (xL, cy - S / 2), (xL, cy + S / 2)):
                    gr.add(dot(p, 0.07, ICE, ac * sm((t - tCo - 0.8) / 0.4) * (1 - sm((t - tRace) / 0.5))))
                acr = A * sm((t - tCor) / 0.4) * (1 - sm((t - tN + 0.5) / 0.6))
                if acr > 0:
                    for sx in (-1, 1):
                        for sy in (-1, 1):
                            a0 = 0.0 if sx > 0 else PI
                            a1 = PI / 2 if sy > 0 else (-PI / 2 if sx > 0 else 3 * PI / 2)
                            Pq = np.vstack([[xL + sx * S / 2, cy + sy * S / 2], arc_pts((xL, cy), S / 2, a0, a1, 24)])
                            gr.add(shp(Pq, ROSE, 2, 0.8 * acr, ROSE, 0.35 * acr))
                # the fixed centre
                af = A * sm((t - tN) / 0.4)
                if af > 0:
                    gr.add(dot((xL, cy), 0.09, ICE, af))
                    gr.add(Circle(radius=0.28, stroke_color=ICE, stroke_width=2, stroke_opacity=0.7 * af).move_to(V(xL, cy)))
            # right box: the Reuleaux bit
            ar = A * sm((t - tPu) / 0.6)
            if ar > 0:
                gr.add(box4(xR, cy, S, ar, 1.0))
                th = theta(t)
                if t >= tri_cut[0]:
                    cut_th = th - (theta(tri_cut[0]))
                    reg, _ = cut_region(cut_th, S, (xR, cy))
                    gr.add(shp(reg, AMBER, 1.5, 0.6 * ar, AMBER, 0.4 * ar))
                Q, cpos = box_pose(P, th, (xR, cy), S)
                gr.add(body(Q, AMBER, mix(BG, AMBER, 0.36), ar, 0.35 if t >= tri_cut[0] else 0.95, 4, glow=0.9))
                at = ar * sm((t - tTu) / 0.4) * (1 - sm((t - tRace) / 0.5))
                if at > 0:
                    for j in (np.argmin(Q[:, 0]), np.argmax(Q[:, 0]), np.argmin(Q[:, 1]), np.argmax(Q[:, 1])):
                        gr.add(dot(Q[j], 0.08, LIME, at))
                # its wandering centre
                aw = A * sm((t - tThis) / 0.4)
                if aw > 0:
                    ts = np.linspace(max(tThis, t - 3.0), t, 80)
                    tr = np.array([box_pose(P, theta(x), (xR, cy), S)[1] for x in ts])
                    if len(tr) > 1:
                        gr.add(glowline(tr, LIME, 3, aw, closed=False))
                    gr.add(dot(cpos, 0.08, LIME, aw))
            return gr

        self.zr(fx, 5)
        # labels and counters
        for txt, x, col, ta in (("ROUND BIT", -3.4, ICE, tPu + 0.4), ("REULEAUX BIT", 3.4, AMBER, tPu + 0.6)):
            lab = label(txt, 22, col, 4).move_to(V(x, cy + S / 2 + 0.75))
            self.text(lab, ta, t1 - 0.4)

        def counters():
            t = self.t()
            gr = VGroup()
            a = sm((t - tRace) / 0.4) * (1 - sm((t - t1 + 0.6) / 0.5))
            if a <= 0 or not t0 <= t <= t1:
                return gr
            uc = clip01((t - coin_cut[0]) / (coin_cut[1] - coin_cut[0]))
            vc = 100 * PI / 4 * ease(uc)
            th = theta(t) - theta(tri_cut[0]) if t >= tri_cut[0] else 0.0
            _, ar = cut_region(th, 1.0, (0, 0))
            vr = 100 * ar if t >= tri_cut[0] else 0.0
            for x, v, col in ((-3.4, vc, ICE), (3.4, vr, AMBER)):
                gr.add(g(f"{v:.1f}%", 46, col, a).move_to(V(x, cy - S / 2 - 0.82)))
                gr.add(g("OF THE SQUARE CUT", 18, DIM, a).move_to(V(x, cy - S / 2 - 1.3)))
            return gr

        self.zr(counters, 21)
        self.hit(t99, at=V(3.4, cy - S / 2 - 0.8), color=AMBER, power=0.8, sparks=False, punch=False)
        self.hit(w("box", "touching"), at=V(3.4, cy), color=LIME, power=0.7, sparks=False, punch=False)

    # ================= corners: the sliver =================
    def build_corners(self):
        t0, t1 = self.M2[0], PH["race3"] - 0.35
        S = self.S
        P, _ = reul(3, S)
        tC, tH, tN, tSl, tP = (w("corners", "Close"), w("corners", "hundred"), w("corners", "ninety"),
                               w("corners", "sliver"), w("corners", "percent"))
        tStop0, tStop1 = w("corners", "triangle's") - 0.4, w("corners", "So", 2) + 0.2
        # the pose with a vertex deepest in the top-right corner
        _, vs = reul(3, S)
        best, th_star = 9, 0.0
        sgn = -1.0  # clockwise, like the 3D bit it continues from
        for th in np.linspace(0, -TAU / 3, 2401):
            Q, c = box_pose(vs, th, (0, 0), S)
            d = np.min(np.hypot(Q[:, 0] - S / 2, Q[:, 1] - S / 2))
            if d < best:
                best, th_star = d, th
        sp = 0.85
        tc0 = PH["corners"]  # theta = 0 at the hand-off, matching the 3D shot's last frame
        th_a = sgn * sp * (tStop0 - 1.2 - tc0)
        th_goal = th_star + sgn * TAU / 3 * math.ceil(sgn * (th_a - th_star) / (TAU / 3) + 0.25)

        def theta(t):
            if t < tStop0 - 1.2:
                return sgn * sp * max(0.0, t - tc0)
            if t < tStop0:
                u = (t - (tStop0 - 1.2)) / 1.2
                return th_a + (th_goal - th_a) * (1 - (1 - u) ** 2)
            if t < tStop1:
                return th_goal
            return th_goal + sgn * sp * 0.6 * (t - tStop1)

        rays = sq_ray(S)
        reg_full, _ = cut_region(TAU / 3, S, (0, 0))
        r_full = np.hypot(reg_full[:, 0], reg_full[:, 1])
        unc = rays - r_full > 1e-4

        def slivers():
            out = []
            idx = np.where(unc)[0]
            if not len(idx):
                return out
            groups, cur = [], [idx[0]]
            for i in idx[1:]:
                if i == cur[-1] + 1:
                    cur.append(i)
                else:
                    groups.append(cur)
                    cur = [i]
            groups.append(cur)
            if len(groups) > 4 and groups[0][0] == 0 and groups[-1][-1] == len(ANG) - 1:
                groups[0] = groups[-1] + groups[0]
                groups.pop()
            for gidx in groups:
                gi = np.array(gidx)
                wall = np.c_[rays[gi] * np.cos(ANG[gi]), rays[gi] * np.sin(ANG[gi])]
                cutb = np.c_[r_full[gi] * np.cos(ANG[gi]), r_full[gi] * np.sin(ANG[gi])]
                out.append(np.vstack([wall, cutb[::-1]]))
            return out

        SL = slivers()

        def fx():
            t = self.t()
            gr = VGroup()
            if not t0 <= t <= t1 + 0.6:
                return gr
            A = sm((t - t0) / 0.4) * (1 - sm((t - t1) / 0.5))
            gr.add(box4(0, 0, S, A))
            gr.add(shp(reg_full, AMBER, 1.5, 0.5 * A, AMBER, 0.22 * A))
            th = theta(t)
            Q, c = box_pose(P, th, (0, 0), S)
            gr.add(body(Q, AMBER, mix(BG, AMBER, 0.36), A, 0.4, 4, glow=0.8))
            ah = A * sm((t - tH) / 0.4) * (1 - sm((t - tSl - 0.6) / 0.5))
            if ah > 0:
                Qv, _ = box_pose(vs, th, (0, 0), S)
                j = int(np.argmin(np.hypot(Qv[:, 0] - S / 2, Qv[:, 1] - S / 2)))
                v = Qv[j]
                o1, o2 = Qv[(j + 1) % 3], Qv[(j + 2) % 3]
                # tangents at the tip: perpendicular to the radii from the other two corners, pointing inward
                d1, d2 = v - o1, v - o2
                t1v = np.array([-d1[1], d1[0]])
                t2v = np.array([d2[1], -d2[0]])
                inward = (o1 + o2) / 2 - v
                if t1v @ inward < 0:
                    t1v = -t1v
                if t2v @ inward < 0:
                    t2v = -t2v
                a1, a2 = math.atan2(t1v[1], t1v[0]), math.atan2(t2v[1], t2v[0])
                if (a2 - a1) % TAU > PI:
                    a1, a2 = a2, a1
                aa = arc_pts(v, 0.32, a1, a1 + (a2 - a1) % TAU, 30)
                gr.add(glowline(np.vstack([[v], aa, [v]]), AMBER, 2.2, ah, closed=False))
                gr.add(g("120°", 15, AMBER, ah).move_to(V(*(v + 0.62 * (inward / np.linalg.norm(inward))))))
            an = A * sm((t - tN) / 0.4) * (1 - sm((t - tSl - 0.6) / 0.5))
            if an > 0:
                cc = np.array([S / 2, S / 2])
                gr.add(glowline(np.vstack([cc, arc_pts(cc, 0.3, PI, 1.5 * PI, 20), cc]), LIME, 2.2, an, closed=False))
                gr.add(g("90°", 15, LIME, an).move_to(V(S / 2 - 0.55, S / 2 + 0.22)))
            asl = A * sm((t - tSl) / 0.5)
            if asl > 0:
                for k, Pq in enumerate(SL):
                    ak = asl if (Pq[:, 0].mean() > 0 and Pq[:, 1].mean() > 0) else asl * sm((t - tP + 1.2) / 0.5)
                    if ak > 0:
                        gr.add(shp(Pq, ROSE, 2.5, ak, ROSE, 0.75 * ak))
                        gr.add(shp(Pq, ROSE, 12, 0.12 * ak))
            return gr

        self.zr(fx, 5)
        lab = label("ABOUT 1.2% NEVER CUT", 26, ROSE, 3).move_to(V(0, -2.35))
        self.text(lab, tP, t1)
        self.corner_focus = (S / 2 - 0.6, S / 2 - 0.55)
        self.corners_t = (tC, w("corners", "little", 2))

    # ================= race 3: five shapes, one turn each; the tape; Barbier =================
    def build_race3(self):
        t0 = PH["race3"] - 0.35
        t_out1 = PH["slices"] - 0.4
        t_in2, t_out2 = PH["barbier"] - 0.45, PH["fence"] - 0.4
        LW = 0.9
        floors = [2.3, 1.18, 0.06, -1.06, -2.18]
        names = ["COIN", "TRIANGLE", "FIVE-SIDED", "SEVEN-SIDED", "LUMPY"]
        cols = [ICE, AMBER, AMBER, AMBER, AMBER]
        shapes = [circ(1.0), reul(3, 1.0)[0], reul(5, 1.0)[0], reul(7, 1.0)[0], lumpy(1.0)]
        rolls = [Roller(s, turns=1.05, steps=2400) for s in shapes]
        x0 = -4.4
        xf = x0 + PI * LW
        intro = [w("race3", "coin"), w("race3", "triangle"), w("race3", "five-sided"), w("race3", "seven-sided"),
                 w("race3", "lumpy")]
        tWd, tRo, tQ = w("race3", "width"), w("race3", "rolls"), w("race3", "furthest")
        tTips, tSm, tSee = w("doubts", "tips"), w("doubts", "smooth"), w("doubts", "see")
        tStop, tLine = w("tie", "stop"), w("tie", "line")
        go = (tSee + 0.15, tStop + 0.25)
        tOne, tMeas, tPer = w("tape", "One"), w("tape", "measure"), w("tape", "perimeter")
        t3, tWid, tPi, tFive, tWhy = (w("tape", "three"), w("tape", "width"), w("tape", "Pi"), w("tape", "five"),
                                      w("tape", "Why"))
        rew = (tOne - 0.1, tOne + 0.5)
        replay = (tOne + 0.6, tMeas + 0.6)
        tLum, tPiB, tEx = w("barbier", "lumpy"), w("barbier", "pi"), w("barbier", "exceptions")
        lrew = (tLum - 0.4, tLum + 0.15)
        lrep = (tLum + 0.25, tLum + 2.6)

        def phi_of(k, t):
            u = sm((t - go[0]) / (go[1] - go[0]))
            if k == 0 and t >= rew[0]:
                if t < rew[1]:
                    u = 1 - sm((t - rew[0]) / (rew[1] - rew[0]))
                else:
                    u = sm((t - replay[0]) / (replay[1] - replay[0]))
            if k == 4 and t >= lrew[0]:
                if t < lrew[1]:
                    u = 1 - sm((t - lrew[0]) / (lrew[1] - lrew[0]))
                else:
                    u = sm((t - lrep[0]) / (lrep[1] - lrep[0]))
            return TAU * u

        def visible(t):
            if t0 <= t <= t_out1 + 0.6:
                return sm((t - t0) / 0.5) * (1 - sm((t - t_out1) / 0.5))
            if t_in2 <= t <= t_out2 + 0.6:
                return sm((t - t_in2) / 0.5) * (1 - sm((t - t_out2) / 0.5))
            return 0.0

        def fx():
            t = self.t()
            gr = VGroup()
            A = visible(t)
            if A <= 0:
                return gr
            focus_coin = sm((t - tOne + 0.4) / 0.5) * (1 - sm((t - tFive) / 0.5))
            focus_lumpy = sm((t - tLum + 0.6) / 0.5) * (1 - sm((t - tPiB) / 0.6))
            glow_w = sm((t - tWd) / 0.3) * (1 - sm((t - tWd - 1.4) / 0.6))
            for k in range(5):
                fl = floors[k]
                dim = 1 - 0.7 * (focus_coin if k else 0) - 0.7 * (focus_lumpy if k != 4 else 0)
                a = A * max(0.4 * sm((t - t0 - 0.5 - 0.2 * k) / 0.5), sm((t - intro[k] + 0.15) / 0.4)) if t < t_in2 else A
                for yy in (fl, fl + LW):
                    gr.add(bar(-5.3, yy - (0.1 if yy == fl else 0), 1.3, yy + (0 if yy == fl else 0.1), A * 0.85, STEEL_LO, STEEL))
                    if glow_w > 0:
                        gr.add(shp(np.array([[-5.3, yy], [1.3, yy]]), LIME, 2.5, 0.8 * glow_w * A, closed=False))
                if a <= 0:
                    continue
                phi = phi_of(k, t)
                rl = rolls[k]
                Q = rl.pose(phi) * LW + np.array([x0, fl])
                c = rl.centre(phi) * LW + np.array([x0, fl])
                gr.add(body(Q, cols[k], mix(BG, cols[k], 0.36), a * dim, 0.95, 3, glow=0.5 * dim, shadow_=False))
                mk = rotp(shapes[k][:1], -phi)[0] * LW + c
                gr.add(dot(mk, 0.045, INK, a * dim * sm((t - tRo) / 0.4)))
                if k == 1:
                    atp = a * sm((t - tTips) / 0.3) * (1 - sm((t - tSm) / 0.4))
                    if atp > 0:
                        _, vs = reul(3, 1.0)
                        for v in rotp(vs, -phi) * LW + c:
                            gr.add(dot(v, 0.07, ROSE, atp))
                if k == 0:
                    asm_ = a * sm((t - tSm) / 0.3) * (1 - sm((t - tSee) / 0.4))
                    if asm_ > 0:
                        gr.add(shp(Q, ICE, 10, 0.25 * asm_))
                # the tape: the rolled edge laid on the floor
                tape_on = 0.0
                if k == 0 and t >= replay[0] - 0.05:
                    tape_on = 1.0
                if t >= tFive:
                    tape_on = max(tape_on, sm((t - tFive - 0.15 * k) / 0.5))
                if tape_on > 0 and t < t_in2:
                    L = min(phi, TAU) / TAU * rl.per * LW
                    if k == 0 and t < tFive:
                        L = (phi / TAU) * PI * LW
                    else:
                        L = PI * LW * tape_on
                    col = ICE if k == 0 else AMBER
                    gr.add(glowline(np.array([[x0, fl + 0.05], [x0 + L, fl + 0.05]]), col, 4, a, closed=False))
            # finish line
            af = A * sm((t - tLine + 0.3) / 0.4)
            if af > 0:
                gr.add(glowline(np.array([[xf, floors[0] + LW + 0.25], [xf, floors[-1] - 0.25]]), LIME, 3.2, af, closed=False))
            # 3.14 widths on the coin's tape
            if t0 <= t <= t_out1:
                for j in range(4):
                    aj = A * sm((t - t3 - 0.35 * j) / 0.3) * (1 - sm((t - tFive) / 0.5))
                    if aj > 0:
                        L = LW if j < 3 else (PI - 3) * LW
                        xa = x0 + j * LW
                        y = floors[0] + LW + 0.32
                        gr.add(shp(np.array([[xa + 0.02, y], [xa + L - 0.02, y]]), LIME, 5, aj, closed=False))
                        gr.add(shp(np.array([[xa + 0.02, y - 0.1], [xa + 0.02, y + 0.1]]), LIME, 2, aj, closed=False))
            return gr

        self.zr(fx, 5)
        for k in range(5):
            lab = label(names[k], 17, cols[k], 2).move_to(V(-6.35, floors[k] + LW / 2))
            self.text(lab, intro[k], t_out1)
            lab2 = lab.copy()
            self.text(lab2, t_in2, t_out2)
        tag = label("UK 50p SHAPE", 15, DIM, 2).move_to(V(-6.35, floors[3] + LW / 2 - 0.3))
        self.text(tag, intro[3] + 0.6, tOne - 0.3)
        self.text(label("ONE FULL TURN EACH", 22, INK, 3).move_to(V(2.5, 2.75)), tRo, tLine - 0.3)
        self.text(label("WHICH GOES FURTHEST?", 26, AMBER, 2).move_to(V(2.5, 1.9)), tQ, tSee)
        self.text(label("SAME LINE", 34, LIME, 4).move_to(V(2.5, 1.9)), tLine, tOne - 0.2)
        self.text(label("PERIMETER", 24, ICE, 4).move_to(V(-2.9, 3.95)), tPer, t3 - 0.1)
        self.text(label("3.14 × WIDTH", 24, LIME, 2).move_to(V(-2.9, 3.95)), tWid, tPi - 0.35)
        pi = label("π", 150, AMBER).move_to(V(2.9, 0.4))
        self.text(VGroup(glow(pi, AMBER, 0.3, 0.35), pi), tPi, tWhy + 1.0)
        self.text(label("WHY?", 34, INK, 4).move_to(V(2.9, -1.3)), tWhy, t_out1)
        self.hit(tLine, at=V(xf, 0.4), color=LIME, power=0.9, sparks=False, punch=True)
        # Barbier
        card = VGroup(label("JOSEPH BARBIER", 26, INK, 4), label("1860", 22, DIM, 4)).arrange(DOWN, buff=0.14)
        self.text(self.card(card).move_to(V(4.4, 2.6)), t_in2 + 0.3, t_out2)
        self.text(label("π × WIDTH", 30, LIME, 2).move_to(V(xf, floors[0] + LW + 0.6)), tPiB, t_out2)
        rule = label("perimeter = π × width", 30, INK)
        self.text(self.card(rule).move_to(V(4.1, 0.6)), tEx - 0.1, t_out2)
        self.hit(tEx, at=V(xf, 0.6), color=LIME, power=0.9, sparks=False, punch=False)
        self.race_focus = ((-0.3, 0.45), (t0, t_out1), (t_in2, t_out2))

    # ================= slices: three sixths, seven fourteenths =================
    def build_slices(self):
        t0, t1 = PH["slices"] - 0.4, PH["barbier"] - 0.45
        W2 = 2.4
        C0 = np.array([-3.7, 0.35])
        C2 = np.array([2.7, -0.15])
        tArcs, tComp, tSl, tSix = w("slices", "arcs"), w("slices", "compass"), w("slices", "slice"), w("slices", "one-sixth")
        tGa, tHalf, tEdge, tCoin, tWhole = (w("slices", "Gather"), w("slices", "half"), w("slices", "edge", 2),
                                            w("slices", "coin"), w("slices", "whole"))
        tFifty, tSeven = w("fifty", "fifty"), w("fifty", "arcs")
        tHow, tFour, tSevF, tHalfA = w("fifty", "how"), w("fifty", "One-fourteenth"), w("fifty", "Seven", 2), w("fifty", "Half")
        tFive, tAlw, tMatch = w("fifty", "five-sided"), w("fifty", "always"), w("fifty", "match")

        def setup(n):
            P, vs = reul(n, W2)
            per = len(P) // n
            arcs = []
            for k in range(n):
                seg = P[k * per:(k + 1) * per]
                nxt = P[((k + 1) * per) % len(P)]
                arcs.append(np.vstack([seg, [nxt]]))
            # arc k is centred on vertex k; its angular span seen from vertex k
            spans = []
            for k in range(n):
                a0 = math.atan2(*(arcs[k][0] - vs[k])[::-1])
                a1 = math.atan2(*(arcs[k][-1] - vs[k])[::-1])
                d = (a1 - a0 + PI) % TAU - PI
                spans.append((a0, d))
            return P, vs, arcs, spans

        G = {n: setup(n) for n in (3, 5, 7)}

        def piece(n, k, u, place):
            """Wedge k of the n-gon: at its vertex (u=0) or gathered into the half disc at C2 (u=1)."""
            P, vs, arcs, spans = G[n]
            a0, d = spans[k]
            src_c = vs[k] + C0
            dst = PI - (k + 1) * PI / n  # fan the slices across the upper half, left to right
            r = dst - (a0 if d > 0 else a0 + d)
            e = ease(u) if place == "gather" else 0.0
            c = src_c + (C2 - src_c) * e
            return rotp(wedge((0, 0), W2, a0, a0 + d, 40), r * e) + c

        def scene_n(t):
            if t < tFifty - 0.3:
                return 3
            if t < tFive - 0.2:
                return 7
            return 5

        def fx():
            t = self.t()
            gr = VGroup()
            if not t0 <= t <= t1 + 0.6:
                return gr
            A = sm((t - t0) / 0.5) * (1 - sm((t - t1) / 0.5))
            n = scene_n(t)
            P, vs, arcs, spans = G[n]
            tn = t0 if n == 3 else (tFifty - 0.3 if n == 7 else tFive - 0.2)
            an = A * sm((t - tn) / 0.4) * (1 - (sm((t - tFifty + 0.6) / 0.3) if n == 3 else 0)) * \
                (1 - (sm((t - tFive + 0.5) / 0.3) if n == 7 else 0))
            fillc = mix(BG, SILVER, 0.55) if n == 7 else mix(BG, AMBER, 0.36)
            spin = (TAU / n) * (1 - sm((t - tn) / max(1.5, tArcs - tn - 0.1))) if n == 3 else (TAU / n) * (1 - sm((t - tn) / 1.5))
            gr.add(body(rotp(P, spin) + C0, AMBER, fillc, an, 0.95, 3, glow=0.55 + 0.35 * math.sin(2.4 * t)))
            if n == 7:
                gr.add(shp(P * 0.86 + C0, SILVER, 1.5, 0.5 * an))
            # arcs lit one by one
            ta = tArcs if n == 3 else (tSeven if n == 7 else tFive)
            for k in range(n):
                ak = an * sm((t - ta - 0.22 * k) / 0.25)
                if ak > 0:
                    gr.add(glowline(arcs[k] + C0, AMBER, 4.5, ak, closed=False))
            if n == 3:
                # the compass on arc 0, opened to the full width
                acp = an * sm((t - tComp) / 0.4) * (1 - sm((t - tSl - 0.2) / 0.4))
                if acp > 0:
                    u = clip01((t - tComp - 0.3) / 1.4)
                    q = arcs[0][int(ease(u) * (len(arcs[0]) - 1))] + C0
                    gr.add(compass(vs[0] + C0, q, acp))
                    gr.add(glowline(np.array([vs[0] + C0, q]), LIME, 2.5, acp, closed=False))
                    gr.add(g("w", 30, LIME, acp).move_to(V(*((vs[0] + C0 + q) / 2 + np.array([0.3, 0.0])))))
                # the slice of the big circle around vertex 0
                asl = an * sm((t - tSl) / 0.5) * (1 - sm((t - tGa) / 0.5))
                if asl > 0:
                    gc = vs[0] + C0
                    gr.add(dashed_loop(circ(2 * W2) + gc, DIM, 1.6, 0.6 * asl))
                    a6 = sm((t - tSix) / 0.4)
                    for j in range(6):
                        aa = PI / 2 + j * TAU / 6 + PI / 6
                        p1 = gc + W2 * np.array([math.cos(aa), math.sin(aa)])
                        gr.add(shp(np.array([gc + (p1 - gc) * 0.92, p1]), INK, 2, 0.6 * asl * a6, closed=False))
            if n == 7:
                a14 = an * sm((t - tFour) / 0.4) * (1 - sm((t - tSevF - 0.4) / 0.5))
                if a14 > 0:
                    gc = vs[0] + C0
                    gr.add(dashed_loop(circ(2 * W2) + gc, DIM, 1.6, 0.6 * a14))
                    for j in range(14):
                        aa = -PI / 2 + j * TAU / 14 + PI / 14
                        p1 = gc + W2 * np.array([math.cos(aa), math.sin(aa)])
                        gr.add(shp(np.array([gc + (p1 - gc) * 0.92, p1]), INK, 2, 0.6 * a14, closed=False))
            # wedges: at home, then gathered
            if n == 3:
                tw0, tg = tSl, tGa
            elif n == 7:
                tw0, tg = tHow, tSevF
            else:
                tw0, tg = tFive + 0.3, tFive + 1.2
            for k in range(n):
                if n == 3:
                    ak = an * sm((t - tw0 - (0 if k == 0 else 0.9 + 0.3 * k)) / 0.4)
                elif n == 7:
                    ak = an * sm((t - tw0 - 0.0) / 0.35) if k == 0 else an * sm((t - tg + 0.35 - 0.12 * k) / 0.3)
                else:
                    ak = an * sm((t - tw0 - 0.1 * k) / 0.3)
                if ak <= 0:
                    continue
                u = clip01((t - tg - (0.12 if n == 3 else 0.05) * k) / (1.3 if n == 3 else 1.0))
                Wd = piece(n, k, u, "gather")
                col = AMBER if k % 2 == 0 else mix(AMBER, ICE, 0.35)
                gr.add(shp(Wd, col, 2, 0.9 * ak, col, 0.42 * ak))
            # the big circle at C2: half of it
            ah = A * sm((t - (tGa + 1.2 if n == 3 else tg + 1.2)) / 0.5)
            if ah > 0:
                gr.add(dashed_loop(circ(2 * W2) + C2, DIM, 1.6, 0.55 * ah))
                if n == 7:
                    for j in range(14):
                        aa = j * TAU / 14
                        p1 = C2 + W2 * np.array([math.cos(aa), math.sin(aa)])
                        gr.add(shp(np.array([C2 + (p1 - C2) * 0.9, p1]), INK, 2, 0.6 * ah, closed=False))
            # half the big circle's edge = the coin's whole edge (two equal bars)
            ab = A * sm((t - tEdge) / 0.5) * (1 - sm((t - tFifty + 0.6) / 0.4)) + A * sm((t - tMatch) / 0.4)
            ab = min(ab, A)
            if ab > 0:
                L = PI * W2
                xa = -L / 2 + 0.4
                y1, y2 = -2.0, -2.45
                if t < tFifty:
                    u = clip01((t - tEdge) / 1.6)
                    s = np.linspace(0, 1, 80)
                    arc = np.c_[C2[0] + W2 * np.cos(PI * (1 - s)), C2[1] + W2 * np.sin(PI * (1 - s))]
                    line = np.c_[xa + L * s, np.full_like(s, y1)]
                    e = ease(u)
                    gr.add(glowline(arc * (1 - e) + line * e, AMBER, 4, ab, closed=False))
                else:
                    gr.add(glowline(np.array([[xa, y1], [xa + L, y1]]), AMBER, 4, ab, closed=False))
                ac = sm((t - tCoin) / 0.4) if t < tFifty else 1.0
                coin_c = np.array([-0.9, 2.55])
                if ac > 0:
                    uw = clip01((t - tWhole + 0.2) / 1.4) if t < tFifty else 1.0
                    gr.add(body(circ(W2 * 0.5) + coin_c, ICE, mix(BG, ICE, 0.36), ab * ac * (1 - 0.6 * uw), 0.95, 3, glow=0.4))
                    if uw > 0:
                        gr.add(glowline(np.array([[xa, y2], [xa + L * ease(uw), y2]]), ICE, 4, ab * ac, closed=False))
                    if uw >= 1:
                        for x in (xa, xa + L):
                            gr.add(shp(np.array([[x, y2 - 0.18], [x, y1 + 0.18]]), LIME, 3, ab, closed=False))
            return gr

        self.zr(fx, 5)
        self.text(label("HALF", 34, INK, 6).move_to(V(C2[0], C2[1] - 0.6)), tHalf + 0.2, tFifty - 0.4)
        self.text(label("HALF THE EDGE OF THE BIG CIRCLE", 17, AMBER, 2).move_to(V(-3.2, -1.72)), tEdge + 1.2, tFifty - 0.4)
        self.text(label("THE COIN'S WHOLE EDGE", 17, ICE, 2).move_to(V(-3.2, -2.75)), tWhole + 1.0, tFifty - 0.4)
        self.text(label("1/14 OF A TURN", 24, AMBER, 3).move_to(V(-3.7, 3.0)), tFour, tSevF + 0.3)
        self.text(label("?", 60, AMBER).move_to(V(-0.2, 2.5)), tHow + 0.3, tFour)
        self.text(label("7/14 = HALF", 30, INK, 3).move_to(V(C2[0], C2[1] - 0.6)), tHalfA, tFive - 0.4)
        self.text(label("5/10 = HALF", 30, INK, 3).move_to(V(C2[0], C2[1] - 0.6)), tFive + 2.0, tMatch - 0.3)
        self.text(label("1/6 OF A TURN", 24, AMBER, 3).move_to(V(-3.7, 3.25)), tSix, tGa + 0.5)

    # ================= fence: same fence, different field =================
    def build_fence(self):
        t0, t1 = PH["fence"] - 0.4, PH["coins"] - 0.45
        W3 = 3.0
        cy = 0.6
        tSame, tMost, tLeast, tTen = w("fence", "Same"), w("fence", "most"), w("fence", "least"), w("fence", "ten")
        Pc, Pt = circ(W3, 480), reul(3, W3, 600)[0]
        items = [(Pc + np.array([-3.2, cy]), ICE, PI / 4), (Pt + np.array([3.2, cy]), AMBER, (PI - math.sqrt(3)) / 2)]

        def posts(P2, n=30):
            seg = np.linalg.norm(np.diff(np.vstack([P2, P2[:1]]), axis=0), axis=1)
            cum = np.concatenate([[0], np.cumsum(seg)])
            idx = [int(np.searchsorted(cum, cum[-1] * k / n)) % len(P2) for k in range(n)]
            return P2[idx]

        def fx():
            t = self.t()
            gr = VGroup()
            if not t0 <= t <= t1 + 0.6:
                return gr
            A = sm((t - t0) / 0.5) * (1 - sm((t - t1) / 0.5))
            for k, (P2, col, area) in enumerate(items):
                af = A * max(0.45, sm((t - tSame - 0.6) / 0.6))
                gr.add(shp(P2, fill=mix(BG, LIME, 0.35), fo=0.75 * af))
                gr.add(glowline(P2, col, 3.5, A, closed=True))
                for p in posts(P2):
                    gr.add(dot(p, 0.05, INK, A))
                # area bar
                ab = A * sm((t - (tMost if k == 0 else tLeast)) / 0.6)
                if ab > 0:
                    x = -3.2 if k == 0 else 3.2
                    L = 3.0 * area / (PI / 4)
                    gr.add(bar(x - 1.5, -1.95, x - 1.5 + L * ease(ab), -1.7, A, mix(BG, LIME, 0.4), LIME))
            return gr

        self.zr(fx, 5)
        self.text(label("SAME LENGTH OF FENCE", 26, INK, 4).move_to(V(0, 3.0)), tSame, t1)
        self.text(label("MOST", 22, LIME, 4).move_to(V(-3.2, -2.3)), tMost, t1)
        self.text(label("LEAST · ABOUT 10% LESS", 22, LIME, 3).move_to(V(3.2, -2.3)), tTen - 0.3, t1)

    # ================= coins: the width gauge in a coin machine =================
    def build_coins(self):
        t0, t1 = PH["coins"] - 0.4, PH["manhole"] - 0.4
        Wc = 1.7
        P, vs = reul(7, Wc)
        tS, tM = w("coins", "seven-sided"), w("coins", "measure")

        def fx():
            t = self.t()
            gr = VGroup()
            if not t0 <= t <= t1 + 0.6:
                return gr
            A = sm((t - t0) / 0.5) * (1 - sm((t - t1) / 0.5))
            # the chute: two rails one coin-width apart
            for sgn in (-1, 1):
                xi = sgn * Wc / 2
                gr.add(bar(min(xi, xi + sgn * 0.3), -2.0, max(xi, xi + sgn * 0.3), 3.3, A))
                gr.add(shp(np.array([[xi, -2.0], [xi, 3.3]]), LIME, 2.2, 0.5 * A * sm((t - tM) / 0.4), closed=False))
            u = clip01((t - tS + 0.4) / (t1 - tS + 0.2))
            y = 4.6 - 6.6 * u
            th = 3.4 * u * TAU / 3
            Q = rotp(P, th)
            Q = Q - np.array([(Q[:, 0].max() + Q[:, 0].min()) / 2, (Q[:, 1].max() + Q[:, 1].min()) / 2 - y])
            gr.add(body(Q, INK, mix(BG, SILVER, 0.7), A, 0.97, 2.2, glow=0.25))
            gr.add(shp((Q - Q.mean(axis=0)) * 0.84 + Q.mean(axis=0), DIM, 1.4, 0.7 * A))
            gr.add(g("50", 34, mix(BG, INK, 0.75), A).move_to(V(*Q.mean(axis=0))))
            am = A * sm((t - tM) / 0.4)
            if am > 0:
                for j in (np.argmin(Q[:, 0]), np.argmax(Q[:, 0])):
                    gr.add(dot(Q[j], 0.08, LIME, am))
            return gr

        self.zr(fx, 5)
        self.text(label("COIN MACHINE", 24, DIM, 6).move_to(V(-4.4, 2.6)), t0 + 0.3, t1)
        self.text(label("WIDTH OK", 30, LIME, 4).move_to(V(4.2, 0.4)), tM + 0.6, t1)
        self.text(label("EVERY WAY IT FALLS", 20, LIME, 3).move_to(V(4.2, -0.15)), w("coins", "tumbles"), t1)

    # ================= manhole: lids that can't fall in =================
    def build_manhole(self):
        t0, t1 = PH["manhole"] - 0.4, self.M2[1]
        Wl = 2.2
        k_hole = 0.88
        xs = [-4.5, 0.0, 4.5]
        cy = 0.35
        lids = [square(Wl), circ(Wl), reul(3, Wl)[0]]
        tSq, tDiag, tRo, tLid = (w("manhole", "square"), w("manhole", "diagonal"), w("manhole", "round", 2),
                                 w("manhole", "lid", 2))
        tNar = w("manhole", "narrower")
        starts = [tSq + 0.3, tRo, tLid - 0.3]

        def fx():
            t = self.t()
            gr = VGroup()
            if not t0 <= t <= t1:
                return gr
            A = sm((t - t0) / 0.5) * (1 - sm((t - t1 + 0.5) / 0.5))
            for k in range(3):
                x = xs[k]
                ak = A * sm((t - t0 - 0.25 * k) / 0.5)
                if ak <= 0:
                    continue
                gr.add(shp(rect(x - 1.85, cy - 1.85, x + 1.85, cy + 1.85), STEEL_HI, 1.5, 0.7 * ak, STEEL, 0.9 * ak))
                hole = lids[k] * k_hole + np.array([x, cy])
                gr.add(shp(hole, BLACK, 2, 0.8 * ak, HOLE, ak))
                # the lid tips up onto its edge (seen from above: it squashes into a bar)
                tip = sm((t - starts[k]) / 1.0)
                ang = PI / 4 if k == 0 else 0.35 + 0.9 * max(0.0, t - starts[k] - 1.0)
                L = lids[k]
                if k == 0:
                    dirv = np.array([math.cos(ang), math.sin(ang)])
                    proj = L @ dirv
                    perp = L @ np.array([-dirv[1], dirv[0]])
                    Lb = np.outer(proj, dirv) + np.outer(perp * (1 - 0.94 * tip), [-dirv[1], dirv[0]])
                    drop = sm((t - tDiag - 0.2) / 1.0)
                    Lb = Lb * (1 - 0.55 * drop)
                    al = ak * (1 - 0.85 * drop)
                    gr.add(body(Lb + np.array([x, cy]), INK if drop < 0.5 else ROSE, mix(BG, SILVER, 0.6), al, 0.97, 2.2))
                else:
                    dirv = np.array([math.cos(ang), math.sin(ang)])
                    rot_t = tip
                    proj = L @ dirv
                    perp = L @ np.array([-dirv[1], dirv[0]])
                    Lb = np.outer(proj, dirv) + np.outer(perp * (1 - 0.94 * rot_t), [-dirv[1], dirv[0]])
                    if tip >= 1:
                        # an edge-on lid is a bar as long as its width in that direction: never shorter than the hole
                        span = L @ dirv
                        mid = (span.max() + span.min()) / 2
                        Lb = Lb - dirv * mid
                    gr.add(body(Lb + np.array([x, cy]), INK, mix(BG, SILVER, 0.6), ak, 0.97, 2.2))
                    if tip > 0.9:
                        span = L @ dirv
                        for e in (span.max(), span.min()):
                            p = np.array([x, cy]) + dirv * (e - (span.max() + span.min()) / 2)
                            gr.add(dot(p, 0.08, LIME, ak))
            return gr

        self.zr(fx, 5)
        for k, (txt, col, ta, tb) in enumerate((("FALLS THROUGH", ROSE, tDiag + 0.8, t1), ("CAN'T FALL", LIME, tNar, t1),
                                                ("CAN'T FALL", LIME, tLid + 1.2, t1))):
            self.text(label(txt, 22, col, 3).move_to(V(xs[k], cy - 2.3)), ta, tb - 0.5)
        for k, txt in enumerate(("SQUARE LID", "ROUND LID", "REULEAUX LID")):
            self.text(label(txt, 18, DIM, 3).move_to(V(xs[k], cy + 2.2)), t0 + 0.3 + 0.25 * k, t1 - 0.5)

    # ================= camera =================
    def camera_plan(self):
        # promise → rollers: a slow push on the hero, then wide
        self.shot(self.M1[0], (0, 0), 1.0, 0.1)
        self.shot(w("promise", "acts"), (0, 0), 1.06, 3.0)
        self.wide(PH["rollers"] - 0.3, 1.0)
        self.shot(w("rollers", "same"), (-0.6, -0.6), 1.18, 2.0)
        self.wide(PH["race1"] - 0.3, 1.2)
        self.shot(w("result1", "puffy"), (0.0, -0.8), 1.1, 1.5)
        self.wide(PH["jaws"] - 0.3, 1.0)
        self.shot(w("jaws", "turn"), (0, 0.2), 1.1, 3.0)
        self.wide(w("jaws", "Try"), 1.4)
        self.shot(w("build", "Put"), (-0.6, -0.3), 1.15, 2.0)
        self.shot(w("build", "Every"), (-0.2, -0.1), 1.08, 2.0)
        self.wide(w("build", "called"), 1.2)
        self.shot(w("wheel", "Watch"), (-0.5, -0.4), 1.12, 1.5)
        self.wide(w("wheel", "Put"), 1.2)
        self.shot(w("box", "coin"), (0, 0.3), 1.2, 1.5)
        self.wide(w("box", "puffy"), 1.2)
        self.shot(w("carve", "triangle's") - 0.3, (0.9, -0.2), 1.1, 1.4)
        self.wide(w("carve", "ninety-nine") + 0.8, 1.2)
        # corners: into the top-right corner, then wide for all four slivers
        self.shot(self.M2[0], (0, 0), 1.0, 0.1)
        self.shot(self.corners_t[0], self.corner_focus, 2.2, 1.6)
        self.wide(self.corners_t[1] - 0.6, 1.4)
        (fx_, fy_), (a1, b1), (a2, b2) = self.race_focus
        self.shot(a1 + 0.4, (fx_ - 0.6, fy_), 1.12, 1.4)
        self.shot(w("tape", "One"), (-2.6, 1.6), 1.35, 1.4)
        self.shot(w("tape", "Pi") - 0.3, (fx_ - 0.6, fy_), 1.12, 1.4)
        self.wide(PH["slices"] - 0.4, 0.6)
        self.wide(a2, 0.6)
        self.shot(PH["fence"] - 0.4, (0, 0.2), 1.0, 0.5)
        self.shot(PH["coins"] - 0.4, (0, 0.6), 1.12, 0.5)
        self.wide(PH["manhole"] - 0.4, 0.6)
        # dip transitions at the big section changes
        self.transition(PH["box"] - 0.75, "dip", 0.8, sfx="whoosh")
        self.transition(PH["race3"] - 0.75, "dip", 0.8, sfx="whoosh")
        self.transition(PH["slices"] - 0.8, "dip", 0.8)
        self.transition(PH["coins"] - 0.85, "dip", 0.8)

    # ================= sound =================
    def sound_plan(self):
        for wd in ("Can", "drill", "make", "square", "hole"):
            self.sfx("tick", at=w("hook", wd), note="E6", soft=True)
        self.sfx("riser", at=w("hook", "watch") - 0.2, dur=3.6)
        self.sfx("impact", at=w("reveal", "square"), big=True)
        for k, (a, b) in enumerate(self.r1_runs[1:3]):
            n = 5 if k == 0 else 4
            for j in range(n):
                self.sfx("thud", at=a + (b - a) * (j + 0.5) / n)
        self.sfx("chime", at=w("result1", "level"), note="D6")
        self.sfx("click", at=w("jaws", "Grip") + 1.2)
        self.sfx("chime", at=w("box", "touching"), note="A5")
        self.sfx("chime", at=w("carve", "ninety-nine"), note="D6")
        self.sfx("impact", at=w("tie", "line"))
        self.sfx("chime", at=w("barbier", "exceptions"), note="G6")
        self.sfx("thud", at=w("manhole", "diagonal") + 0.9)


def ease_inv(u: float) -> float:
    """Inverse of base.ease on [0, 1] (bisection): the time fraction at which ease reaches u."""
    lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if ease(mid) < u:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2
