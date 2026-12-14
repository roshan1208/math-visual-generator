"""Your screen has never shown you yellow.

World: a dark, starry editorial stage (slate & lime). The central device is the GLASS SLAB of averaged blocks (3D
shots: the hook's slicing beam, the finale); here in Manim the same blocks are flat tiles on the same layout grid,
so the cuts match. Act 1 (blocks): one block's pixels stirred into its average, the 1-4-16-64-256 staircase, the
squint, the blocks = soft shading + sharp edges split, Harmon's Lincoln (our reconstruction), familiar vs stranger,
the eye's averaging mosaic. Act 2 (screen): the phone dive is a 3D shot; then two averagings side by side, the piano
vs light contrast, the three cone curves with live meters, the yellow vs red+green "receipts", the anomaloscope dial,
and the three lamps with 256 levels each counting up to 16,777,216.
3D shots (three/src/shots/screen_yellow_*.tsx) replace 0 -> promise, screen -> same:Your, ending -> end. Those
stretches are bare background here, except the slab grid at the hook's end (matchCam) so the cut matches.
Camera: locked (identity); punches only on hits. Everything is a pure function of the clock (chunk-safe, peek-able).
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

from base import *

HERE = Path(__file__).parent
A = HERE / "assets"
MONA = json.loads((HERE.parent.parent / "three" / "src" / "shots" / "data" / "screen_yellow_mona.json").read_text())

RED, GREEN, BLUE, YELLOW = "#FF4B3E", "#4BE35A", "#5B7BFF", "#F2D21B"
SERIF = MATH_FONT


def w(sec: str, word: str, k: int = 1) -> float:
    return cue(sec, word, k)


def c01(x: float) -> float:
    return min(max(x, 0.0), 1.0)


def sm(x: float) -> float:
    return ease(c01(x))


def fade(t, a, b, f=0.4) -> float:
    """1 inside [a, b], eased fades of f at both ends."""
    return min(sm((t - a) / f), sm((b - t) / f))


def mix(a, b, k):
    return interpolate_color(ManimColor(a), ManimColor(b), c01(k))


def hexrgb(c):
    return "#%02X%02X%02X" % tuple(int(round(x)) for x in c)


def V(x, y=0.0):
    return np.array([x, y, 0.0])


def txt(s, size=28, color=INK, op=1.0, at=None, font=None):
    g = glyphs(s, size, color, font or MONO).set_fill(color, opacity=op)
    if at is not None:
        g.move_to(at)
    return g


def serif(s, size=40, color=INK, op=1.0, at=None):
    return txt(s, size, color, op, at, SERIF)


def sq(c, side, color, op=1.0, stroke=None, sw=0.0, sop=1.0):
    return Square(side, fill_color=color, fill_opacity=op, stroke_color=stroke or color, stroke_width=sw,
                  stroke_opacity=sop * op if stroke else 0).move_to(c)


def rect(c, wd, ht, color, op=1.0, r=0.0, stroke=None, sw=0.0, sop=1.0):
    m = RoundedRectangle(corner_radius=r, width=wd, height=ht, fill_color=color, fill_opacity=op,
                         stroke_color=stroke or color, stroke_width=sw, stroke_opacity=(sop * op) if stroke else 0) if r > 0 else \
        Rectangle(width=wd, height=ht, fill_color=color, fill_opacity=op, stroke_color=stroke or color, stroke_width=sw,
                  stroke_opacity=(sop * op) if stroke else 0)
    return m.move_to(c)


def outline(c, wd, ht, color, op=1.0, sw=4.0, r=0.0):
    return (RoundedRectangle(corner_radius=r, width=wd, height=ht) if r > 0 else Rectangle(width=wd, height=ht)) \
        .set_fill(opacity=0).set_stroke(color, sw, op).move_to(c)


def disc(c, r, color, op=1.0):
    return Circle(radius=r, stroke_width=0, fill_color=color, fill_opacity=op).move_to(c)


def halo(c, r, color, op=0.3, k=6):
    g = VGroup()
    for i in range(k, 0, -1):
        g.add(disc(c, r * i / k, color, op / k))
    return g


def poly(pts, color, op=1.0, width=3.0, closed=False, fill=None, fop=0.0):
    m = VMobject(stroke_color=color, stroke_width=width, stroke_opacity=op)
    pts = [np.asarray(p, float) for p in pts]
    if closed:
        pts = pts + [pts[0]]
    m.set_points_as_corners(pts)
    if fill is not None:
        m.set_fill(fill, fop)
    return m


def smooth_path(pts, color, op=1.0, width=3.0, fill=None, fop=0.0):
    m = VMobject(stroke_color=color, stroke_width=width, stroke_opacity=op)
    m.set_points_smoothly([np.asarray(p, float) for p in pts])
    if fill is not None:
        m.set_fill(fill, fop)
    return m


def arrow(p0, p1, color, width=4.0, op=1.0, tip=0.2):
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


def panel(c, wd, ht, op=0.85):
    r = RoundedRectangle(corner_radius=0.2, width=wd, height=ht, stroke_width=0, fill_color=mix(BG, "#000000", 0.35),
                         fill_opacity=op).move_to(c)
    return VGroup(shadow(r, (0.03, -0.07), 0.12, 0.4 * op), r)


def lin(c):
    c = np.asarray(c, float) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055) * 255


def avg(cols):
    return srgb(np.mean([lin(c) for c in cols], axis=0))


# ---- the block grid (same layout as the 3D slab's last frame: 5.0 units wide, centre (0, 0.35)) ----
G_C, G_S = V(0, 0.35), 5.0


def grid(n, c=G_C, side=G_S, op=1.0, gap=0.07, spread=0.0, seed=0, colors=None, rot=0.0):
    cell = side / n
    cols = colors if colors is not None else MONA[str(n)]
    g = VGroup()
    rng = np.random.default_rng(seed)
    jit = rng.uniform(-1, 1, (n * n, 3))
    for r in range(n):
        for k in range(n):
            col = hexrgb(cols[r * n + k])
            p = c + V(-side / 2 + (k + 0.5) * cell, side / 2 - (r + 0.5) * cell)
            p = p + V((k + 0.5 - n / 2) * cell, -(r + 0.5 - n / 2) * cell) * spread * 0.35 + V(jit[r * n + k, 0], jit[r * n + k, 1]) * spread * cell * 0.25
            s = sq(p, cell * (1 - gap), col, op)
            if spread > 0.01:
                s.rotate(jit[r * n + k, 2] * spread * 0.25)
            g.add(s)
    return g


def cell_c(n, r, k, c=G_C, side=G_S):
    cell = side / n
    return c + V(-side / 2 + (k + 0.5) * cell, side / 2 - (r + 0.5) * cell)


# ---- cone sensitivities: Govardovskii et al. (2000) A1 template (same model as verify.py) ----
def gov(lam, lmax):
    x = lmax / lam
    a = 0.8795 + 0.0459 * math.exp(-((lmax - 300) ** 2) / 11940)
    return 1 / (math.exp(69.7 * (a - x)) + math.exp(28.0 * (0.922 - x)) + math.exp(-14.9 * (1.104 - x)) + 0.674)


PEAK = {"L": 559, "M": 530, "S": 420}
cone = lambda lam: {k: gov(lam, v) for k, v in PEAK.items()}
CY, CR, CG = cone(580), cone(620), cone(530)
_det = CR["L"] * CG["M"] - CG["L"] * CR["M"]
MIX_R = (CY["L"] * CG["M"] - CG["L"] * CY["M"]) / _det
MIX_G = (CR["L"] * CY["M"] - CY["L"] * CR["M"]) / _det


def wl_rgb(lam):
    """Approximate display colour of a spectral wavelength (for the spectrum strip only)."""
    if lam < 440:
        r, g, b = -(lam - 440) / 60, 0, 1
    elif lam < 490:
        r, g, b = 0, (lam - 440) / 50, 1
    elif lam < 510:
        r, g, b = 0, 1, -(lam - 510) / 20
    elif lam < 580:
        r, g, b = (lam - 510) / 70, 1, 0
    elif lam < 645:
        r, g, b = 1, -(lam - 645) / 65, 0
    else:
        r, g, b = 1, 0, 0
    f = 0.35 + 0.65 * (lam - 380) / 40 if lam < 420 else (0.35 + 0.65 * (700 - lam) / 50 if lam > 650 else 1)
    return hexrgb([255 * (c * f) ** 0.8 for c in (r, g, b)])


class Img:
    """An image whose opacity / centre / height are functions of the clock."""

    def __init__(self, scene, path, fn, z=3):
        self.m = ImageMobject(str(path))
        blocky = Path(path).name in {"mona_1.png", "mona_2.png", "mona_4.png", "mona_8.png", "mona_16.png", "mona_32.png", "mona_64.png",
                                     "lincoln_16.png", "stranger_16.png"}
        self.m.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest" if blocky else "bilinear"])
        self.fn, self.h = fn, self.m.height
        self.m.set_z_index(z)
        self.last = None
        self.m.add_updater(lambda m: self.upd())
        scene.add(self.m)
        self.upd()

    def upd(self):
        op, c, h = self.fn(self.m_t())
        st = (round(op, 3), round(float(c[0]), 4), round(float(c[1]), 4), round(h, 4))
        if st == self.last:
            return
        self.last = st
        self.m.set_opacity(max(op, 0.0))
        if abs(h - self.h) > 1e-5 and h > 1e-3:
            self.m.scale(h / self.h)
            self.h = h
        self.m.move_to(c)

    def m_t(self):
        return Img.scene.t()


class ScreenYellow(BaseScene):
    def construct(self):
        Img.scene = self
        self.init_stage()
        self.times()
        self.images()
        self.zr(self.world_fx, 5)
        self.zr(self.hud_fx, 40)
        self.camera_plan()
        self.run_to(END - 0.02)
        self.finish_stage()

    def zr(self, fn, z):
        m = redraw(lambda: fn().set_z_index(z))
        m.set_z_index(z)
        self.add(m)
        return m

    # ================= timing =================
    def times(self):
        self.S = {k: PH[k] for k in PH}
        ids = [p["id"] for p in NARR["phrases"]]
        self.E = {a: PH[b] for a, b in zip(ids, ids[1:])}
        self.E[ids[-1]] = END
        self.t_dive0, self.t_dive1 = PH["screen"], w("same", "Your")
        self.t_avg = w("payoff", "averaging")
        self.t_same = w("match", "Same")
        self.t_16m = w("three", "Sixteen")
        self.hit(self.t_avg, at=V(3.9, 0.35), color=AMBER, power=1.0, sparks=False, flash=False)
        self.hit(self.t_same, at=V(4.6, 0.6), color=AMBER, power=0.9, sparks=False, flash=False)
        self.hit(self.t_16m, at=V(3.3, 0.8), color=AMBER, power=1.1, sparks=False, flash=False)
        # the beam's cuts (3D shots): a glassy slice per level, pitch climbing with the count
        for (sec, word, k, off), note in zip((("hook", "Four", 1, -0.15), ("hook", "Sixteen", 1, -0.15), ("hook", "Sixty-four", 1, -0.15),
                                              ("hook", "Two", 1, -0.1)), ("D5", "G5", "B5", "D6")):
            self.sfx("slice", at=w(sec, word, k) + off, note=note, dur=0.85)
        self.sfx("chime", at=w("name", "Mona"), note="G6")
        self.sfx("slice", at=w("ending", "Next") + 0.1, note="D6", dur=0.9)
        self.sfx("slice", at=w("ending", "Next") + 1.15, note="E6", dur=0.9)
        self.transition(PH["squint"] - 0.5, dur=0.9)
        self.transition(PH["chord"] - 0.5, dur=0.9)
        self.transition(PH["three"] - 0.5, dur=0.9)

    def camera_plan(self):
        pass  # locked camera (identity): the hits' punches are the only moves

    # ================= images =================
    def images(self):
        S, E = self.S, self.E
        # squint: blocks -> blurred, with a lean-back shrink
        t_sq, t_lean, t_what, t_clear = w("squint", "Squint"), w("squint", "lean"), w("squint", "What"), w("squint", "clearer")
        sq_c, sq_h = V(0, 0.3), 5.6

        def sq_h_at(t):
            return sq_h * (1 - 0.48 * sm((t - t_lean) / 1.0) * (1 - sm((t - t_clear + 0.4) / 1.0)))

        sq_in, sq_out = S["squint"] - 0.05, E["squint"] + 0.3
        Img(self, A / "mona_16.png", lambda t: (fade(t, sq_in, sq_out, 0.35), sq_c, sq_h_at(t)))
        Img(self, A / "mona_16_blur1.png", lambda t: (fade(t, sq_in, sq_out, 0.35) * sm((t - t_sq - 0.2) / 0.9) * (1 - sm((t - t_lean) / 0.6)), sq_c, sq_h_at(t)), z=4)
        Img(self, A / "mona_16_blur2.png", lambda t: (fade(t, sq_in, sq_out, 0.35) * sm((t - t_lean - 0.1) / 0.8), sq_c, sq_h_at(t)), z=5)
        # edges: blocks = soft + edges
        e0, e1 = S["edges"] - 0.1, E["edges"] + 0.2
        ex = [-4.7, 0.0, 4.7]
        ey, eh = 0.55, 3.5
        t_soft, t_melts = w("edges", "averages"), w("edges", "melts")
        Img(self, A / "mona_16.png", lambda t: (fade(t, e0, e1), V(ex[0], ey), eh))
        Img(self, A / "mona_16_soft.png", lambda t: (fade(t, e0, e1) * sm((t - t_soft + 0.3) / 0.8), V(ex[1], ey), eh))
        # harmon: Lincoln photo, his blocks, the blur
        h0, h1 = S["harmon"] - 0.1, E["harmon"] + 0.2
        t_bill, t_knew, t_blur = w("harmon", "Lincoln"), w("harmon", "knew"), w("harmon", "Blur")
        hk = lambda t: 4.3 * (1 + 0.007 * max(0.0, t - h0))
        Img(self, A / "lincoln_full.png", lambda t: (fade(t, h0, h1) * sm((t - t_bill + 0.6) / 0.6), V(-3.6, 0.45), hk(t)))
        Img(self, A / "lincoln_16_blur.png", lambda t: (fade(t, h0, h1) * sm((t - t_blur - 0.2) / 1.2), V(3.4, 0.45), hk(t)), z=4)
        # familiar: Mona from 64 down to 16; the stranger
        f0, f1 = S["familiar"] - 0.1, E["familiar"] + 0.2
        t_q, t_know, t_str = w("familiar", "how"), w("familiar", "know"), w("familiar", "stranger's")
        lv = [(A / "mona_full.png", -9), (A / "mona_64.png", t_q + 0.3), (A / "mona_32.png", t_q + 1.2), (A / "mona_16.png", t_q + 2.1)]
        fc = lambda t: V(-3.0 * sm((t - t_str + 0.6) / 0.9), 0.45)
        for i, (p, ta) in enumerate(lv):
            nxt = lv[i + 1][1] if i + 1 < len(lv) else 1e9
            Img(self, p, (lambda ta, nxt: lambda t: (fade(t, f0, f1) * sm((t - ta) / 0.25), fc(t), 4.3 * (1 + 0.006 * max(0.0, t - f0))))(ta, nxt), z=3 + i)
        Img(self, A / "stranger_16.png", lambda t: (fade(t, f0, f1) * sm((t - t_str + 0.3) / 0.6), V(3.0, 0.45), 4.3 * (1 + 0.006 * max(0.0, t - f0))))
        # payoff: the painting, seen by the eye
        p0, p1 = S["payoff"] - 0.1, self.t_dive0 + 0.6
        Img(self, A / "mona_full.png", lambda t: (fade(t, p0, p1), V(-4.3, 0.35), 4.2))

    # ================= world =================
    def world_fx(self):
        t = self.t()
        g = VGroup()
        S, E = self.S, self.E
        if t < S["promise"] + 0.05:
            g.add(grid(16))  # under the 3D hook: its last frame
        if S["promise"] - 0.1 <= t < E["promise"] + 0.5:
            g.add(self.promise(t))
        if S["problem"] - 0.4 <= t < E["problem"] + 0.4:
            g.add(self.problem(t))
        if S["stir"] - 0.4 <= t < E["stir"] + 0.4:
            g.add(self.stir(t))
        if S["ladder"] - 0.4 <= t < E["ladder"] + 0.4:
            g.add(self.ladder(t))
        if S["squint"] - 0.2 <= t < E["squint"] + 0.4:
            g.add(self.squint(t))
        if S["edges"] - 0.2 <= t < E["edges"] + 0.4:
            g.add(self.edges(t))
        if S["harmon"] - 0.2 <= t < E["harmon"] + 0.4:
            g.add(self.harmon(t))
        if S["familiar"] - 0.2 <= t < E["familiar"] + 0.4:
            g.add(self.familiar(t))
        if S["payoff"] - 0.2 <= t < self.t_dive0 + 0.8:
            g.add(self.payoff(t))
        if self.t_dive1 - 0.8 <= t < E["same"] + 0.4:
            g.add(self.same(t))
        if S["chord"] - 0.2 <= t < E["chord"] + 0.4:
            g.add(self.chord(t))
        if S["cones"] - 0.4 <= t < E["match"] + 0.4:
            g.add(self.cones(t))
        if S["doctors"] - 0.3 <= t < E["doctors"] + 0.4:
            g.add(self.doctors(t))
        if S["three"] - 0.2 <= t < E["three"] + 0.6:
            g.add(self.three(t))
        return g

    def hud_fx(self):
        t = self.t()
        g = VGroup()
        # honest corner notes
        notes = [((PH["payoff"], self.t_dive0), "NOT TO SCALE"), ((PH["cones"], w("match", "colour") - 0.3), "SENSITIVITIES: STANDARD MODEL, APPROX.")]
        for (a, b), s in notes:
            o = fade(t, a, b, 0.4)
            if o > 0.01:
                g.add(txt(s, 18, DIM, 0.9 * o).to_corner(UR, buff=0.35))
        return g

    # ---------------------------------------------------------------- promise
    def promise(self, t):
        S, E = self.S, self.E
        a, b = S["promise"], E["promise"]
        t_rem, t_screen, t_yel = w("promise", "Remember"), w("promise", "screen"), w("promise", "Yellow")
        t_inc = w("promise", "Including")
        g = VGroup()
        o = fade(t, a - 0.1, b + 0.3, 0.3)
        mv = sm((t - t_screen + 0.4) / 1.4)
        c = G_C + V(-3.3, -0.05) * mv
        side = G_S * (1 - 0.3 * mv)
        g.add(grid(16, c, side, o))
        # "Remember that number": the 256 tag under the grid's left
        k = sm((t - t_rem + 0.1) / 0.5) * o
        if k > 0.01:
            p = c + V(-0.55, side / 2 + 0.62)
            g.add(serif("256", 72, AMBER, k, p))
            g.add(txt("BLOCKS", 22, DIM, k, p + V(1.65, -0.12)))
        # the phone on the right: it cycles through colours, lands on yellow
        k2 = sm((t - t_screen + 0.2) / 0.8) * o
        if k2 > 0.01:
            pc = V(3.6, 0.3)
            body = RoundedRectangle(corner_radius=0.32, width=2.35, height=4.6, fill_color="#14191E", fill_opacity=k2,
                                    stroke_color=mix(DIM, INK, 0.3), stroke_width=3, stroke_opacity=k2).move_to(pc)
            g.add(shadow(body, (0.05, -0.1), 0.18, 0.45 * k2), body)
            hues = ["#E8E2D0", "#5FA8FF", "#FF6B5B", "#4BC46A", "#B27BFF", "#FF9E3D", "#6FD3FF"]
            ph = (t - t_screen) / 0.55
            yel = sm((t - t_yel + 0.35) / 0.4)
            i = int(max(ph, 0)) % len(hues)
            col = mix(mix(hues[i], hues[(i + 1) % len(hues)], sm((ph % 1) * 2 - 1)), YELLOW, yel)
            scr = RoundedRectangle(corner_radius=0.22, width=2.1, height=4.3, fill_color=col, fill_opacity=k2, stroke_width=0).move_to(pc)
            g.add(scr)
            if t > t_inc - 0.2:
                q = sm((t - t_inc) / 0.5) * k2
                g.add(serif("?", 150, BG, 0.75 * q, pc + V(0, 0.15)))
            if yel > 0.01:
                g.add(halo(pc, 2.0, YELLOW, 0.25 * yel * k2))
                g.add(txt("YELLOW", 26, YELLOW, yel * k2, pc + V(0, -2.65)))
        return g

    # ---------------------------------------------------------------- problem
    def problem(self, t):
        a, b = self.S["problem"], self.E["problem"]
        t_look, t_one, t_eye, t_smile, t_paper = w("problem", "Look"), w("problem", "One"), w("problem", "eye"), w("problem", "smile"), w("problem", "paper")
        o = fade(t, a - 0.3, b + 0.3, 0.35)
        g = VGroup()
        spread = sm((t - t_paper) / 1.6)
        mv = sm((t - t_look + 0.2) / 1.0) * (1 - sm((t - t_paper + 0.2) / 0.8))
        c = G_C + V(-2.2, 0) * mv
        side = G_S * (1 - 0.12 * mv)
        g.add(grid(16, c, side, o, spread=spread, seed=3))
        kq = sm((t - w("problem", "know") + 0.1) / 0.5) * (1 - sm((t - t_look + 0.3) / 0.5)) * o
        if kq > 0.01:
            g.add(halo(V(4.4, 0.4), 1.6, AMBER, 0.18 * kq), serif("?", 220, AMBER, kq, V(4.4, 0.4)))
        # one block lifted out and enlarged: a flat colour, nothing inside
        EYE, SMILE = (4, 6), [(7, 7), (7, 8)]
        k = sm((t - t_look) / 0.8) * (1 - sm((t - t_paper + 0.4) / 0.6)) * o
        if k > 0.01:
            src = cell_c(16, *EYE, c, side)
            dst = V(4.3, 0.55)
            p = src + (dst - src) * sm((t - t_look) / 0.9)
            s = 0.3 + 2.2 * sm((t - t_look) / 0.9)
            p = p + V(0, 0.07 * math.sin(1.7 * (t - t_look))) * sm((t - t_look - 0.9) / 0.5)
            col = hexrgb(MONA["16"][EYE[0] * 16 + EYE[1]])
            bl = sq(p, s, col, k)
            g.add(shadow(bl, (0.05, -0.1), 0.15, 0.5 * k), bl)
            g.add(Line(src, p, stroke_color=AMBER, stroke_width=2, stroke_opacity=0.5 * k))
            k3 = sm((t - t_one) / 0.4) * k
            if k3 > 0.01:
                g.add(txt("ONE COLOUR", 24, INK, k3, dst + V(0, -1.55)))
        # the eye and the smile
        ke = sm((t - t_eye + 0.1) / 0.3) * (1 - sm((t - t_paper) / 0.5)) * o
        if ke > 0.01:
            cs = side / 16
            g.add(outline(cell_c(16, *EYE, c, side), cs * 1.08, cs * 1.08, AMBER, ke, 4))
            g.add(txt("EYE", 20, AMBER, ke, cell_c(16, *EYE, c, side) + V(-0.75, 0.0)))
        ks = sm((t - t_smile + 0.1) / 0.3) * (1 - sm((t - t_paper) / 0.5)) * o
        if ks > 0.01:
            cs = side / 16
            p = (cell_c(16, *SMILE[0], c, side) + cell_c(16, *SMILE[1], c, side)) / 2
            g.add(outline(p, cs * 2.08, cs * 1.08, AMBER, ks, 4))
            g.add(txt("SMILE", 20, AMBER, ks, p + V(0, -0.42)))
        return g

    # ---------------------------------------------------------------- stir
    def stir(self, t):
        a, b = self.S["stir"], self.E["stir"]
        t_take, t_stir, t_dark, t_one, t_avg, t_slice = (w("stir", "Take"), w("stir", "stir"), w("stir", "Dark"), w("stir", "one", 2),
                                                          w("stir", "average"), w("stir", "slice"))
        t_pale, t_sky = w("stir", "pale"), w("stir", "sky")
        o = fade(t, a - 0.3, b + 0.3, 0.35)
        g = VGroup()
        patch = self.patch()
        pc, ps = V(-3.3, 0.45), 4.4
        cell = ps / 16
        # the source block zooms out of the (faded) grid
        z = sm((t - a) / 1.0)
        src_c, src_s = cell_c(16, 2, 5), G_S / 16
        c = src_c + (pc - src_c) * z
        s = src_s + (ps - src_s) * z
        if t < a + 1.0:
            g.add(grid(16, op=o * (1 - z) * 0.9))
        t_stirred = w("stir", "Stirred")
        stir_k = sm((t - t_stirred + 0.3) / 1.9)
        jig = math.exp(-((t - t_stir - 0.3) / 0.45) ** 2)  # "stir them together": the specks shiver
        dst, dside = V(3.4, 0.45), 2.6
        mean = avg(patch.reshape(-1, 3))
        cl = s / 16
        rng = np.random.default_rng(4)
        ang0 = rng.uniform(0, TAU, 256)
        for r in range(16):
            for k in range(16):
                p0 = c + V(-s / 2 + (k + 0.5) * cl, s / 2 - (r + 0.5) * cl)
                if stir_k > 0.001:
                    # swirl: spiral from the cell's home into the swatch centre
                    q = stir_k
                    rad = np.linalg.norm(p0 - c) * (1 - q) + 0.15 * math.sin(q * math.pi)
                    th = math.atan2(*(p0 - c)[1::-1]) + q * 4.5 + 0.2 * math.sin(ang0[r * 16 + k])
                    home = c + (dst - c) * sm((stir_k - 0.15) / 0.85)
                    p = home + V(math.cos(th), math.sin(th)) * rad * (1 + 0.0 * q)
                    sz = cl * (1 - 0.65 * q)
                    col = mix(hexrgb(patch[r, k]), hexrgb(mean), sm((q - 0.55) / 0.45))
                else:
                    p, sz, col = p0 + V(math.sin(ang0[r * 16 + k] * 7 + t * 23), math.cos(ang0[r * 16 + k] * 5 + t * 19)) * 0.035 * jig, cl, hexrgb(patch[r, k])
                g.add(sq(p, sz * 0.94, col, o * (1 - sm((stir_k - 0.85) / 0.15))))
        if stir_k < 0.05:
            g.add(outline(c, s + 0.06, s + 0.06, INK, 0.35 * o, 2))
        # labels on the patch before stirring
        lab = [(t_dark, "DARK HAIR", (11, 1.5), V(-1.6, -0.2)), (t_pale, "PALE SKIN", (9, 13), V(1.7, 0)), (t_sky, "A BIT OF SKY", (1, 1), V(-1.3, 0.75))]
        for tt, s_, (r, k), off in lab:
            kk = sm((t - tt + 0.1) / 0.35) * (1 - sm((t - t_stirred + 0.35) / 0.3)) * o
            if kk > 0.01 and z > 0.98:
                p = c + V(-s / 2 + (k + 0.5) * cl, s / 2 - (r + 0.5) * cl)
                g.add(disc(p, 0.09, AMBER, kk), Line(p, p + off * 0.55, stroke_color=AMBER, stroke_width=2.5, stroke_opacity=kk))
                g.add(txt(s_, 22, INK, kk, p + off * 0.55 + V(0, 0.22)))
        # context: where the block came from
        kx = sm((stir_k - 0.85) / 0.15) * (1 - sm((t - t_slice + 0.2) / 0.5)) * o
        if kx > 0.01:
            g.add(grid(16, pc, ps, kx * 0.9))
            g.add(outline(cell_c(16, 2, 5, pc, ps), ps / 16 * 1.25, ps / 16 * 1.25, AMBER, kx, 4))
            g.add(Line(cell_c(16, 2, 5, pc, ps) + V(ps / 32 * 1.25, 0), dst + V(-dside / 2, 0.6), stroke_color=AMBER, stroke_width=2.5, stroke_opacity=0.7 * kx))
        # the averaged swatch, then the 2x2 split
        ka = sm((stir_k - 0.8) / 0.2) * o
        split = sm((t - t_slice) / 0.8)
        if ka > 0.01:
            if split < 0.01:
                sw_ = sq(dst, dside, hexrgb(mean), ka)
                g.add(shadow(sw_, (0.05, -0.1), 0.16, 0.5 * ka), sw_)
            else:
                for i in range(2):
                    for j in range(2):
                        qm = avg(patch[i * 8:(i + 1) * 8, j * 8:(j + 1) * 8].reshape(-1, 3))
                        p = dst + V((j - 0.5), (0.5 - i)) * dside / 2 * (1 + 0.12 * split)
                        g.add(sq(p, dside / 2 * (1 - 0.04 * split), mix(hexrgb(mean), hexrgb(qm), sm((t - t_slice - 0.3) / 0.6)), ka))
            k4 = sm((t - t_avg + 0.15) / 0.4) * o * (1 - split)
            if k4 > 0.01:
                g.add(serif("its average", 40, AMBER, k4, dst + V(0, -1.75)))
            if split > 0.01:
                g.add(txt("FOUR SMALLER PATCHES", 22, INK, split * o, dst + V(0, -1.85)))
                # the patch reappears, quartered
                g.add(grid(16, pc, ps, split * o * 0.95, gap=0.0, colors=patch.reshape(-1, 3)))
                g.add(Line(pc + V(0, ps / 2), pc + V(0, -ps / 2), stroke_color=AMBER, stroke_width=3, stroke_opacity=split * o),
                      Line(pc + V(-ps / 2, 0), pc + V(ps / 2, 0), stroke_color=AMBER, stroke_width=3, stroke_opacity=split * o))
        return g

    def patch(self):
        if not hasattr(self, "_patch"):
            self._patch = np.load(A / "block_patch16.npy").astype(float)
        return self._patch

    # ---------------------------------------------------------------- ladder
    def ladder(self, t):
        a, b = self.S["ladder"], self.E["ladder"]
        words = [w("ladder", "One"), w("ladder", "Four"), w("ladder", "Sixteen"), w("ladder", "Sixty-four"), w("ladder", "Two")]
        t_no = w("ladder", "detail")
        o = fade(t, a - 0.3, b + 0.3, 0.35)
        g = VGroup()
        ns = [1, 2, 4, 8, 16]
        sz = 2.15
        for i, n in enumerate(ns):
            k = sm((t - words[i] + 0.25) / 0.45) * o
            if k < 0.01:
                continue
            cur = 1 if (i == 4 and t > words[4]) or (words[i] <= t < (words[i + 1] if i < 4 else 1e9)) else 0
            c = V(-5.3 + i * 2.65, -1.35 + i * 0.72 + 0.25 * (1 - sm((t - words[i] + 0.25) / 0.6)) + cur * 0.08 * math.sin(2.0 * (t - words[i])))
            fr = sq(c, sz + 0.12, mix(BG, INK, 0.12), k)
            g.add(shadow(fr, (0.04, -0.09), 0.14, 0.45 * k), fr)
            g.add(grid(n, c, sz, k, gap=0.04 if n > 1 else 0.0))
            g.add(outline(c, sz + 0.12, sz + 0.12, AMBER if cur else mix(DIM, BG, 0.3), k * (1 if cur else 0.6), 4 if cur else 2))
            g.add(serif(f"{n * n:,}", 44, AMBER if cur else INK, k, c + V(0, sz / 2 + 0.42)))
        # the step rail under the staircase
        kr = sm((t - words[0]) / 0.6) * o
        if kr > 0.01:
            pts = [V(-5.3 + i * 2.65 - 1.2, -1.35 + i * 0.72 - 1.2) for i in range(5)]
            st = []
            for i, p in enumerate(pts):
                st += [p, p + V(2.65, 0)] if i < 4 else [p, p + V(2.4, 0)]
                if i < 4:
                    st += [p + V(2.65, 0.72)]
            g.add(poly(st, mix(DIM, BG, 0.2), 0.5 * kr, 2))
        kn = sm((t - t_no + 0.1) / 0.5) * o
        if kn > 0.01:
            c = V(-5.3 + 4 * 2.65, -1.35 + 4 * 0.72)
            g.add(halo(c, 2.0, AMBER, 0.25 * kn))
        return g

    # ---------------------------------------------------------------- squint (images do the picture)
    def squint(self, t):
        a, b = self.S["squint"], self.E["squint"]
        t_sq, t_lean, t_clear, t_back = w("squint", "Squint"), w("squint", "lean"), w("squint", "clearer"), w("squint", "backwards")
        o = fade(t, a, b + 0.3, 0.35)
        g = VGroup()
        # eyelids: two dark soft arcs closing from above and below while squinting
        lid = sm((t - t_sq) / 0.6) * (1 - sm((t - t_lean) / 0.6)) * o
        if lid > 0.01:
            for sgn in (1, -1):
                for j in range(5):
                    h = 4.0 - 2.25 * lid + j * 0.12
                    pts = [V(x, sgn * (h - 0.35 * (1 - (x / 7.6) ** 2))) for x in np.linspace(-7.4, 7.4, 30)]
                    pts = pts + [V(7.4, sgn * 4.4), V(-7.4, sgn * 4.4)]
                    g.add(poly(pts, BG, 0, 0, closed=True, fill="#05070A", fop=lid * (0.55 if j == 0 else 0.1)).set_z_index(6))
        # labels
        ka = sm((t - t_clear + 0.1) / 0.4) * o
        if ka > 0.01:
            g.add(serif("clearer", 40, AMBER, ka, V(4.6, 2.2)))
        kb = sm((t - t_back + 0.1) / 0.4) * o
        if kb > 0.01:
            g.add(txt("LESS DETAIL, MORE FACE", 22, INK, kb, V(4.6, 1.6)))
        return g

    # ---------------------------------------------------------------- edges: blocks = soft shading + sharp edges
    def edges(self, t):
        a, b = self.S["edges"], self.E["edges"]
        t_soft, t_melt, t_prob, t_loud, t_drown = (w("edges", "averages"), w("edges", "melts"), w("edges", "problem"), w("edges", "loud"),
                                                   w("edges", "drown"))
        o = fade(t, a - 0.1, b + 0.2, 0.35)
        g = VGroup()
        ex, ey, eh = [-4.7, 0.0, 4.7], 0.55, 3.5
        for i, (c, k) in enumerate([(V(ex[0], ey), 1), (V(ex[1], ey), sm((t - t_soft + 0.3) / 0.8)), (V(ex[2], ey), sm((t - t_melt) / 0.8))]):
            if k * o > 0.01:
                g.add(outline(c, eh + 0.1, eh + 0.1, mix(DIM, BG, 0.2), 0.6 * k * o, 2))
        ks = sm((t - t_soft + 0.3) / 0.8) * o
        if ks > 0.01:
            g.add(serif("=", 64, INK, ks, V((ex[0] + ex[1]) / 2, ey)))
            g.add(txt("SOFT SHADING", 22, INK, ks, V(ex[1], ey - eh / 2 - 0.4)))
        g.add(txt("THE BLOCKS", 22, INK, o, V(ex[0], ey - eh / 2 - 0.4)))
        ke = sm((t - t_melt) / 0.8) * o
        if ke > 0.01:
            g.add(serif("+", 64, INK, ke, V((ex[1] + ex[2]) / 2, ey)))
            g.add(txt("SHARP EDGES", 22, AMBER, ke, V(ex[2], ey - eh / 2 - 0.4)))
            g.add(self.edge_lines(V(ex[2], ey), eh, ke * (1 + 0.6 * math.exp(-((t - t_loud) / 0.5) ** 2) + 0.5 * math.exp(-((t - t_prob) / 0.4) ** 2))))
        kd = sm((t - t_drown) / 0.5) * o
        if kd > 0.01:
            g.add(outline(V(ex[1], ey), eh + 0.22, eh + 0.22, AMBER, kd, 5))
            g.add(serif("the face", 34, AMBER, kd, V(ex[1], ey + eh / 2 + 0.45)))
            g.add(serif("not the face", 34, DIM, kd, V(ex[2], ey + eh / 2 + 0.45)))
        return g

    def edge_lines(self, c, side, k):
        """The block edges alone: a line wherever neighbouring blocks differ, brighter for bigger jumps."""
        cols = np.array(MONA["16"], float).reshape(16, 16, 3)
        cell = side / 16
        g = VGroup()
        for r in range(16):
            for q in range(16):
                p = c + V(-side / 2 + q * cell, side / 2 - r * cell)
                if q > 0:
                    d = float(np.abs(cols[r, q] - cols[r, q - 1]).mean()) / 60
                    wv = 0.55 + 0.45 * math.sin(0.9 * (q + r) - 3.2 * self.t())
                    if d > 0.05:
                        g.add(Line(p, p + V(0, -cell), stroke_color=AMBER, stroke_width=1.5 + 3 * min(d, 1), stroke_opacity=min(1, k * min(1, d) * wv)))
                if r > 0:
                    d = float(np.abs(cols[r, q] - cols[r - 1, q]).mean()) / 60
                    if d > 0.05:
                        g.add(Line(p, p + V(cell, 0), stroke_color=AMBER, stroke_width=1.5 + 3 * min(d, 1), stroke_opacity=min(1, k * min(1, d) * (0.55 + 0.45 * math.sin(0.9 * (q + r) - 3.2 * self.t())))))
        return g

    # ---------------------------------------------------------------- harmon
    def harmon(self, t):
        a, b = self.S["harmon"], self.E["harmon"]
        t_1973, t_bill, t_knew, t_blur, t_back = w("harmon", "1973"), w("harmon", "Lincoln"), w("harmon", "knew"), w("harmon", "Blur"), w("harmon", "back")
        o = fade(t, a - 0.1, b + 0.2, 0.35)
        g = VGroup()
        k = sm((t - t_1973 + 0.1) / 0.5) * o
        hk = 4.3 * (1 + 0.007 * max(0.0, t - (a - 0.1))) + 0.12
        g.add(outline(V(3.4, 0.45), hk, hk, mix(DIM, BG, 0.2), 0.6 * o, 2))
        if k > 0.01:
            g.add(serif("1973", 64, AMBER, k, V(0, 2.75)))
        if not hasattr(self, "_linc"):
            from PIL import Image
            im = np.asarray(Image.open(A / "lincoln_16.png").convert("RGB"), float)
            n_ = im.shape[0] // 16
            self._linc = [im[r * n_ + n_ // 2, q * n_ + n_ // 2] for r in range(16) for q in range(16)]
        side = 4.3 * (1 + 0.007 * max(0.0, t - (a - 0.1)))
        cell = side / 16
        for r in range(16):
            for q in range(16):
                kk = sm((t - a - 0.1 - 0.07 * (r + q)) / 0.3) * o * (1 - sm((t - w("harmon", "Blur") - 0.2) / 1.2))
                if kk > 0.01:
                    p = V(3.4, 0.45) + V(-side / 2 + (q + 0.5) * cell, side / 2 - (r + 0.5) * cell)
                    g.add(sq(p, cell * 1.01, hexrgb(self._linc[r * 16 + q]), kk))
        kc = sm((t - a - 0.3) / 0.6) * o
        g.add(txt("AFTER L. D. HARMON, 1973 · OUR RECONSTRUCTION", 18, DIM, kc, V(3.4, -1.95)))
        kb = sm((t - t_bill + 0.4) / 0.6) * o
        if kb > 0.01:
            g.add(outline(V(-3.6, 0.45), hk, hk, mix(DIM, BG, 0.2), 0.6 * kb, 2))
            g.add(txt("ABRAHAM LINCOLN · PHOTO: A. GARDNER, 1863", 18, DIM, kb, V(-3.6, -1.95)))
            g.add(arrow(V(-1.2, 0.45), V(1.0, 0.45), AMBER, 4, kb))
        kk = sm((t - t_knew) / 0.5) * o
        if kk > 0.01:
            g.add(serif("still him", 40, INK, kk, V(0, -0.35)))
        kl = sm((t - t_blur) / 0.5) * o
        if kl > 0.01:
            g.add(txt("BLURRED", 22, AMBER, kl, V(3.4, 2.95)))
        return g

    # ---------------------------------------------------------------- familiar
    def familiar(self, t):
        a, b = self.S["familiar"], self.E["familiar"]
        t_q, t_16, t_few, t_str, t_mem = w("familiar", "how"), w("familiar", "sixteen"), w("familiar", "few"), w("familiar", "stranger's"), w("familiar", "memory")
        o = fade(t, a - 0.1, b + 0.2, 0.35)
        g = VGroup()
        x = -3.0 * sm((t - t_str + 0.6) / 0.9)
        # counter racing down 4,096 -> 1,024 -> 256 (alongside the image steps)
        vals = [(t_q + 0.3, 4096), (t_q + 1.2, 1024), (t_q + 2.1, 256)]
        v = None
        for tt, vv in vals:
            if t >= tt:
                v = vv
        kc = sm((t - t_q) / 0.5) * o
        if kc > 0.01 and v is not None:
            g.add(serif(f"{v:,}", 60, AMBER, kc, V(x, 3.15)))
        k16 = sm((t - t_16 + 0.1) / 0.5) * o
        if k16 > 0.01:
            g.add(txt("ROUGHLY 16 × 16 · A FEW HUNDRED AVERAGES", 22, INK, k16 * (1 - sm((t - t_str) / 0.5)), V(x, -1.95)))
        ks = sm((t - t_str + 0.3) / 0.6) * o
        if ks > 0.01:
            g.add(txt("A FACE YOU KNOW", 22, AMBER, ks, V(-3.0, -1.95)))
            g.add(txt("A STRANGER", 22, INK, ks, V(3.0, -1.95)))
            g.add(txt("PETRUS CHRISTUS, PORTRAIT OF A YOUNG WOMAN, c. 1470", 16, DIM, ks * 0.9, V(3.0, -2.35)))
            g.add(serif("?", 110, INK, 0.7 * ks, V(3.0, 3.1)))
        km = sm((t - t_mem) / 0.6) * o
        if km > 0.01:
            g.add(halo(V(-3.0, 0.45), 3.0, AMBER, 0.22 * km))
            hh = 4.3 * (1 + 0.006 * max(0.0, t - a + 0.1)) + 0.15
            g.add(outline(V(-3.0, 0.45), hh, hh, AMBER, km, 4))
        return g

    # ---------------------------------------------------------------- payoff: the eye's averaging mosaic
    def mosaic(self):
        if hasattr(self, "_mosaic"):
            return self._mosaic
        from PIL import Image
        im = np.asarray(Image.open(A / "mona_full.png").convert("RGB"), float)
        Hh = im.shape[0]
        cells = []
        R = 0.205  # hex radius (scene units) in a 4.2-tall mosaic
        cy0, cx0, side = 0.35, 3.9, 4.2
        rows = int(side / (R * 1.5)) + 1
        for r in range(rows):
            y = side / 2 - r * R * 1.5
            for q in range(-12, 13):
                x = q * R * math.sqrt(3) + (R * math.sqrt(3) / 2 if r % 2 else 0)
                if abs(x) > side / 2 - R * 0.6 or abs(y) > side / 2 - R * 0.6:
                    continue
                u, v = (x + side / 2) / side, (side / 2 - y) / side
                px, py = int(u * Hh), int(v * Hh)
                rr = int(R / side * Hh)
                yy, xx = np.mgrid[max(0, py - rr):min(Hh, py + rr), max(0, px - rr):min(Hh, px + rr)]
                m = (yy - py) ** 2 + (xx - px) ** 2 <= rr * rr
                col = avg(im[yy[m], xx[m]])
                cells.append((V(cx0 + x, cy0 + y), hexrgb(col), u, v))
        self._mosaic = (cells, R)
        return self._mosaic

    def payoff(self, t):
        a = self.S["payoff"]
        t_col, t_avg2, t_pic, t_right, t_mach = w("payoff", "collects"), w("payoff", "averages"), w("payoff", "picture"), w("payoff", "right"), w("payoff", "averaging")
        o = fade(t, a - 0.1, self.t_dive0 + 0.6, 0.4)
        g = VGroup()
        cells, R = self.mosaic()
        n = len(cells)
        # scan order: by row; cells light up from t_col to t_right
        prog = c01((t - t_col) / (t_right - t_col))
        order = sorted(range(n), key=lambda i: (round(-cells[i][0][1], 2), cells[i][0][0]))
        lit = int(prog * n)
        img_c, img_h = V(-4.3, 0.35), 4.2
        for j, i in enumerate(order):
            p, col, u, v = cells[i]
            k = 1.0 if j < lit else 0.0
            hexm = RegularPolygon(6, start_angle=PI / 6).scale(R * 0.97).move_to(p)
            wv = 0.16 * max(0.0, math.sin(1.1 * p[0] - 0.8 * p[1] - 2.6 * t)) ** 3 * sm((t - t_right) / 1.0)
            hexm.set_fill(mix(col, "#FFFFFF", wv) if k else mix(BG, INK, 0.06), opacity=o).set_stroke(mix(BG, "#000000", 0.4), 1, o)
            g.add(hexm)
        # the beams: a few patches of the painting funnelling into their cells
        if 0 < prog < 1:
            for d in range(3):
                j = min(n - 1, lit + d * 3)
                p, col, u, v = cells[order[j]]
                src = img_c + V((u - 0.5) * img_h, (0.5 - v) * img_h)
                rr = R / 4.2 * img_h
                beam = Polygon(src + V(0, rr), p + V(0, R * 0.8), p + V(0, -R * 0.8), src + V(0, -rr), stroke_width=0,
                               fill_color=col, fill_opacity=0.32 * o)
                g.add(beam, outline(src, 2 * rr, 2 * rr, AMBER, 0.9 * o, 2.5), disc(p, R * 0.5, col, o))
        g.add(txt("THE PICTURE", 20, DIM, o, img_c + V(0, -img_h / 2 - 0.35)))
        g.add(txt("YOUR EYE: EACH SENSOR AVERAGES ITS PATCH", 20, DIM, o, V(3.9, 0.35 - 2.1 - 0.35)))
        km = sm((t - t_mach + 0.1) / 0.5) * o
        if km > 0.01:
            g.add(outline(V(3.9, 0.35), 4.35, 4.35, AMBER, km, 4))
        return g

    # ---------------------------------------------------------------- same: two averagings
    def same(self, t):
        a, b = self.t_dive1, self.E["same"]
        t_patch, t_two = w("same", "patch"), w("same", "two")
        o = fade(t, a - 0.6, b + 0.3, 0.5)
        g = VGroup()
        # top row: four blocks -> one
        y1, y2 = 1.35, -1.25
        q = [MONA["32"][r * 32 + k] for r, k in ((10, 14), (10, 15), (11, 14), (11, 15))]
        k1 = sm((t - a) / 0.6) * o
        for i in range(2):
            for j in range(2):
                g.add(sq(V(-3.6 + (j - 0.5) * 0.95, y1 + (0.5 - i) * 0.95), 0.88, hexrgb(q[i * 2 + j]), k1))
        g.add(arrow(V(-2.3, y1), V(1.6, y1), INK, 4, k1 * 0.8))
        m1 = sm((t - t_patch + 0.3) / 0.6)
        g.add(sq(V(3.4, y1), 1.9, hexrgb(avg(q)), k1 * m1))
        g.add(txt("A PATCH OF PICTURE → ONE COLOUR", 22, INK, k1, V(0, y1 + 1.3)))
        # bottom row: red + green -> yellow
        k2 = sm((t - t_two + 0.6) / 0.6) * o
        if k2 > 0.01:
            for j, col in enumerate((RED, GREEN, "#11151A")):
                g.add(rect(V(-4.1 + j * 0.5, y2), 0.36, 1.7, col, k2, 0.06))
                if j < 2:
                    g.add(halo(V(-4.1 + j * 0.5, y2), 0.6, col, 0.22 * k2))
            g.add(arrow(V(-2.3, y2), V(1.6, y2), INK, 4, k2 * 0.8))
            m2 = sm((t - w("same", "third") + 0.2) / 0.6)
            sw_ = sq(V(3.4, y2), 1.9, YELLOW, k2 * m2)
            g.add(halo(V(3.4, y2), 1.8, YELLOW, 0.25 * k2 * m2), sw_)
            g.add(txt("TWO COLOURS → A THIRD", 22, AMBER, k2, V(0, y2 - 1.3)))
        return g

    # ---------------------------------------------------------------- chord: ear keeps notes apart, eye merges lights
    def chord(self, t):
        a, b = self.S["chord"], self.E["chord"]
        t_play, t_both, t_shine, t_one, t_ear, t_eye, t_why = (w("chord", "Play"), w("chord", "both"), w("chord", "Shine"), w("chord", "neither"),
                                                               w("chord", "ear"), w("chord", "eye"), w("chord", "Why"))
        o = fade(t, a, b + 0.3, 0.35)
        g = VGroup()
        y1, y2 = 1.55, -1.15
        # keyboard
        kx, kw_ = -5.0, 0.36
        press = sm((t - t_play - 0.4) / 0.25)
        for i in range(10):
            on = press if i in (2, 6) else 0
            c = V(kx + (i - 4.5) * kw_, y1 - 0.05 * on)
            g.add(rect(c, kw_ * 0.92, 1.5, mix("#EDEAE2", AMBER, on * 0.7), o, 0.04))
        for i in (0, 1, 3, 4, 5, 7, 8):
            g.add(rect(V(kx + (i - 4.0) * kw_, y1 + 0.3), kw_ * 0.55, 0.9, "#14181C", o, 0.03))
        # two sound waves travelling right
        if press > 0.01:
            for f, col, dy in ((2.0, AMBER, 0.28), (3.0, ICE, -0.28)):
                pts = [V(x, y1 + dy + 0.18 * math.sin(f * (x * 3 - t * 6))) for x in np.linspace(-3.0, -3.0 + 4.6 * sm((t - t_play - 0.4) / 1.2), 60)]
                g.add(smooth_path(pts, col, o * press, 3))
        # the ear's readout: two separate peaks (both notes kept)
        kb = sm((t - t_both + 0.3) / 0.5) * o
        g.add(txt("SOUND", 22, DIM, o, V(kx - 1.25, y1 + 1.5)))
        if kb > 0.01:
            base = V(3.0, y1 - 0.55)
            g.add(Line(base, base + V(2.8, 0), stroke_color=DIM, stroke_width=2, stroke_opacity=kb))
            for xx, col, nm in ((0.8, AMBER, "NOTE 1"), (1.9, ICE, "NOTE 2")):
                pts = [base + V(x, 1.2 * math.exp(-((x - xx) / 0.12) ** 2)) for x in np.linspace(0, 2.8, 70)]
                g.add(smooth_path(pts, col, kb, 3))
                g.add(txt(nm, 16, col, kb, base + V(xx, 1.45)))
            g.add(serif("you hear both", 34, INK, kb, V(4.4, y1 - 0.8)))
        # lights
        ks = sm((t - t_shine + 0.2) / 0.5) * o
        g.add(txt("LIGHT", 22, DIM, o * sm((t - t_shine + 0.6) / 0.5), V(kx - 1.25, y2 + 1.5)))
        if ks > 0.01:
            for col, dy in ((RED, 0.45), (GREEN, -0.45)):
                src = V(kx, y2 + dy)
                g.add(halo(src, 0.45, col, 0.4 * ks), disc(src, 0.16, col, ks))
                tip = V(-3.0 + 5.4 * sm((t - t_shine) / 1.0), y2 + dy * (1 - sm((t - t_shine) / 1.0)))
                g.add(Polygon(src + V(0, 0.1), tip + V(0, 0.04), tip + V(0, -0.04), src + V(0, -0.1), stroke_width=0, fill_color=col,
                              fill_opacity=0.45 * ks))
            kn = sm((t - t_one + 0.6) / 0.6) * o
            if kn > 0.01:
                p = V(3.6, y2)
                g.add(halo(p, 1.2, YELLOW, 0.4 * kn), disc(p, 0.45, YELLOW, kn))
                g.add(serif("you see one", 34, INK, kn, V(5.55, y2)))
        ke = sm((t - t_ear) / 0.4) * (1 - sm((t - t_eye) / 0.4)) * o
        if ke > 0.01:
            g.add(outline(V(0.0, y1 + 0.1), 13.2, 2.3, AMBER, ke, 3, 0.2))
        ky = sm((t - t_eye) / 0.4) * o
        if ky > 0.01:
            g.add(outline(V(0.0, y2 + 0.1), 13.2, 2.3, AMBER, ky, 3, 0.2))
        kw = sm((t - t_why) / 0.4) * o
        if kw > 0.01:
            g.add(serif("why?", 56, AMBER, kw, V(0, 3.2)))
        return g

    # ---------------------------------------------------------------- cones + match
    SPEC_X0, SPEC_X1, SPEC_Y, SPEC_H = -6.2, 1.4, -1.55, 3.6

    def lx(self, lam):
        return self.SPEC_X0 + (lam - 400) / 300 * (self.SPEC_X1 - self.SPEC_X0)

    def cones(self, t):
        a, b = self.S["cones"], self.E["match"]
        o = fade(t, a - 0.3, b + 0.3, 0.4)
        g = VGroup()
        t_three, t_long, t_mid, t_short = w("cones", "Three"), w("cones", "long"), w("cones", "middle"), w("cones", "short")
        t_single, t_how, t_not, t_just = w("cones", "single"), w("cones", "strongly"), w("cones", "Not"), w("cones", "Just")
        t_real, t_mix, t_red, t_green, t_get, t_same, t_samec = (w("match", "Real"), w("match", "mix"), w("match", "Red"), w("match", "Green"),
                                                                 w("match", "Get"), w("match", "Same"), w("match", "colour"))
        X0, X1, Y, H = self.SPEC_X0, self.SPEC_X1, self.SPEC_Y, self.SPEC_H
        # spectrum strip
        n = 60
        for i in range(n):
            lam = 400 + 300 * (i + 0.5) / n
            g.add(rect(V(self.lx(lam), Y - 0.28), (X1 - X0) / n + 0.01, 0.22, wl_rgb(lam), o))
        for lam in (400, 500, 600, 700):
            g.add(txt(f"{lam} nm", 16, DIM, o, V(self.lx(lam), Y - 0.62)))
        # curves
        CC = {"S": BLUE, "M": GREEN, "L": RED}
        hl = {"L": t_long, "M": t_mid, "S": t_short}
        kc = sm((t - t_three + 0.1) / 1.0) * o
        for key in ("S", "M", "L"):
            if kc < 0.01:
                break
            lams = np.linspace(400, 700, 90)
            ys = [Y + H * gov(l, PEAK[key]) for l in lams]
            m = int(2 + 88 * kc)
            pts = [V(self.lx(l), y) for l, y in zip(lams[:m], ys[:m])]
            boost = math.exp(-((t - hl[key] - 0.3) / 0.6) ** 2)
            area = pts + [V(pts[-1][0], Y), V(pts[0][0], Y)]
            g.add(poly(area, CC[key], 0, 0, closed=True, fill=CC[key], fop=(0.10 + 0.25 * boost) * o))
            g.add(smooth_path(pts, CC[key], o, 3 + 3 * boost))
            kl = sm((t - hl[key] + 0.1) / 0.4) * o
            if kl > 0.01:
                pk = V(self.lx(PEAK[key]), Y + H + 0.3)
                g.add(txt({"L": "LONG", "M": "MIDDLE", "S": "SHORT"}[key], 20, CC[key], kl, pk + V(0.25 if key == "L" else (-0.25 if key == "M" else 0), 0)))
        # probe light(s)
        probes = []  # (lambda, strength)
        if t_how - 0.3 <= t < t_real:
            lam = 560 + 120 * math.sin((t - t_how) * 0.9 - 0.6)
            if t > t_not:
                lam = lam + (470 + 14 * math.sin(1.3 * (t - t_not)) - lam) * sm((t - t_not) / 1.0)
            probes = [(lam, sm((t - t_how + 0.3) / 0.4))]
        elif t_real <= t < t_mix:
            probes = [(580, sm((t - t_real) / 2.2))]
        elif t >= t_mix:
            rk = sm((t - t_red + 0.2) / 0.9) * (1 + 0 * t)
            gk = sm((t - t_green + 0.2) / 0.9)
            fit = sm((t - t_get) / 1.4)
            r_amt = rk * (0.55 + (MIX_R - 0.55) * fit)
            g_amt = gk * (0.75 + (MIX_G - 0.75) * fit)
            probes = [(620, r_amt), (530, g_amt)]
        resp = {"L": 0.0, "M": 0.0, "S": 0.0}
        for lam, s in probes:
            c_ = cone(lam)
            for key in resp:
                resp[key] += s * c_[key]
            col = wl_rgb(lam)
            vis = min(1.0, s)
            if vis > 0.01:
                g.add(Line(V(self.lx(lam), Y - 0.15), V(self.lx(lam), Y + H + 0.1), stroke_color=col, stroke_width=6, stroke_opacity=0.85 * vis * o))
                g.add(halo(V(self.lx(lam), Y + 0.6), 0.6 * (1 + 0.2 * math.sin(4 * t + lam)), col, 0.35 * vis * o))
                for q in range(3):  # photons streaming down to the strip
                    f = ((t * 0.9 + q / 3 + lam * 0.01) % 1.0)
                    g.add(halo(V(self.lx(lam), Y + H + 0.1 - f * (H + 0.25)), 0.16, col, vis * o * (1 - f) * 0.8, 3),
                          disc(V(self.lx(lam), Y + H + 0.1 - f * (H + 0.25)), 0.07, col, vis * o * (1 - f)))
                g.add(txt(f"{lam:.0f} nm", 20, col, vis * o, V(self.lx(lam), Y - 0.98)))
        # meters
        km = sm((t - t_single + 0.1) / 0.5) * o
        if km > 0.01:
            mx = [3.3, 4.5, 5.7]
            g.add(panel(V(4.5, 0.55), 4.4, 5.1, 0.8 * km))
            base_y, mh = -1.35, 3.4
            yel = (CY["L"], CY["M"], CY["S"])
            ghost = sm((t - t_real - 0.6) / 0.5) if t >= t_real else 0
            if t >= t_mix:
                ghost = 1.0
            for i, key in enumerate(("L", "M", "S")):
                v = resp[key] / max(CY["L"], 1e-6) * 0.9 * (1 + 0.025 * math.sin(5.3 * t + 2.1 * i))
                c = V(mx[i], base_y)
                g.add(rect(c + V(0, mh / 2), 0.62, mh, mix(BG, INK, 0.08), km, 0.08))
                g.add(rect(c + V(0, mh * min(v, 1.05) / 2), 0.62, max(mh * min(v, 1.05), 0.001), CC[key], km, 0.08))
                g.add(txt({"L": "LONG", "M": "MID", "S": "SHORT"}[key], 18, CC[key], km, c + V(0, -0.32)))
                if ghost > 0.01:
                    gv = yel[i] / max(CY["L"], 1e-6) * 0.9
                    g.add(Line(c + V(-0.42, mh * gv), c + V(0.42, mh * gv), stroke_color=YELLOW, stroke_width=4, stroke_opacity=ghost * km))
            if ghost > 0.01 and t < t_mix + 0.5:
                g.add(txt("YELLOW'S THREE NUMBERS", 18, YELLOW, ghost * km * (1 - sm((t - t_mix) / 0.5)), V(4.5, 2.75)))
            ksm = sm((t - t_same) / 0.4) * o
            if ksm > 0.01:
                g.add(serif("same", 44, AMBER, ksm, V(4.5, 2.75)))
        # same colour: two swatches
        ksc = sm((t - t_samec + 0.2) / 0.5) * o
        if ksc > 0.01:
            for i, (lab, sub) in enumerate((("580 nm", "ONE YELLOW LIGHT"), ("620 + 530 nm", "RED + GREEN"))):
                c = V(-5.0 + i * 5.0, 3.3)
                g.add(halo(c, 0.9, YELLOW, 0.2 * ksc), rect(c, 1.3, 0.6, YELLOW, ksc, 0.12))
                g.add(txt(sub, 18, INK, ksc, c + V(0.75, 0.12), ).align_to(c + V(0.8, 0), LEFT))
                g.add(txt(lab, 16, DIM, ksc, c + V(0.75, -0.2)).align_to(c + V(0.8, 0), LEFT))
            g.add(serif("=", 50, AMBER, ksc, V(-1.4, 3.3)))
        return g

    # ---------------------------------------------------------------- doctors: the anomaloscope
    def doctors(self, t):
        a, b = self.S["doctors"], self.E["doctors"]
        t_dial, t_most, t_else, t_test = w("doctors", "dial"), w("doctors", "Most"), w("doctors", "else"), w("doctors", "standard")
        o = fade(t, a - 0.2, b + 0.3, 0.35)
        g = VGroup()
        c, R = V(-2.6, 0.4), 2.0
        MATCH = 0.5
        # needle position: sweeps green -> red, settles on the match
        if t < t_dial:
            m = 0.2 + 0.14 * math.sin(1.1 * (t - a))
        else:
            s = (t - t_dial)
            m = 0.12 + (MATCH - 0.12) * sm(s / 2.6) + 0.22 * math.sin(s * 2.2) * math.exp(-s / 1.1) * sm(s / 0.3)
        mixc = srgb(lin([0x4B, 0xE3, 0x5A]) * (1 - m) * 1.15 + lin([0xFF, 0x4B, 0x3E]) * m * 1.15)
        target = srgb(lin([0x4B, 0xE3, 0x5A]) * (1 - MATCH) * 1.15 + lin([0xFF, 0x4B, 0x3E]) * MATCH * 1.15)
        top = AnnularSector(inner_radius=0, outer_radius=R, angle=PI, start_angle=0, fill_color=hexrgb(mixc), fill_opacity=o, stroke_width=0).move_arc_center_to(c)
        bot = AnnularSector(inner_radius=0, outer_radius=R, angle=PI, start_angle=PI, fill_color=hexrgb(target), fill_opacity=o, stroke_width=0).move_arc_center_to(c)
        ring = Circle(radius=R + 0.08, stroke_color=mix(DIM, INK, 0.3), stroke_width=6, stroke_opacity=o).move_to(c)
        g.add(shadow(ring, (0.05, -0.1), 0.2, 0.5 * o), top, bot, ring, Line(c + V(-R, 0), c + V(R, 0), stroke_color="#0A0C0F", stroke_width=3, stroke_opacity=o))
        g.add(txt("RED + GREEN MIX", 20, INK, o, c + V(0, R + 0.4)))
        g.add(txt("YELLOW", 20, INK, o, c + V(0, -R - 0.38)))
        # the dial
        dc, dr = V(3.6, 0.2), 1.75
        ang = lambda k: PI * (0.85 - 0.7 * k)
        arc = Arc(radius=dr, start_angle=ang(0), angle=ang(1) - ang(0), stroke_color=mix(DIM, INK, 0.2), stroke_width=8, stroke_opacity=o).shift(dc)
        g.add(disc(dc, dr + 0.35, mix(BG, "#000000", 0.4), 0.85 * o), arc)
        g.add(txt("GREEN", 18, GREEN, o, dc + V(math.cos(ang(0)), math.sin(ang(0))) * (dr + 0.55)))
        g.add(txt("RED", 18, RED, o, dc + V(math.cos(ang(1)), math.sin(ang(1))) * (dr + 0.5)))
        km = sm((t - t_most) / 0.6) * o
        if km > 0.01:
            rng = np.random.default_rng(5)
            for j, v in enumerate(rng.normal(MATCH, 0.025, 26)):
                if t < t_most + 0.09 * j:
                    continue
                p0 = dc + V(math.cos(ang(v)), math.sin(ang(v))) * (dr - 0.18)
                p1 = dc + V(math.cos(ang(v)), math.sin(ang(v))) * (dr + 0.18)
                g.add(Line(p0, p1, stroke_color=INK, stroke_width=2.5, stroke_opacity=0.7 * km))
            g.add(txt("MOST PEOPLE", 18, INK, km, dc + V(0, dr + 0.75)))
        kx = sm((t - t_else) / 0.5) * o
        if kx > 0.01:
            v = 0.78
            p0 = dc + V(math.cos(ang(v)), math.sin(ang(v))) * (dr - 0.25)
            p1 = dc + V(math.cos(ang(v)), math.sin(ang(v))) * (dr + 0.25)
            g.add(Line(p0, p1, stroke_color=ROSE, stroke_width=6, stroke_opacity=kx))
            g.add(txt("DIFFERENT CONES", 18, ROSE, kx, p1 + V(0.6, 0.35)))
        m = m + 0.008 * math.sin(3.1 * t) * sm((t - t_dial - 2.6) / 1.0)
        nd = dc + V(math.cos(ang(m)), math.sin(ang(m))) * (dr - 0.1)
        g.add(Line(dc, nd, stroke_color=AMBER, stroke_width=7, stroke_opacity=o), disc(dc, 0.16, AMBER, o))
        kt = sm((t - t_test) / 0.5) * o
        if kt > 0.01:
            g.add(txt("THE ANOMALOSCOPE (RAYLEIGH MATCH)", 20, DIM, kt, V(0.5, -2.35)))
        return g

    # ---------------------------------------------------------------- three lights, 256 levels, 16,777,216
    def three(self, t):
        a, b = self.S["three"], self.E["three"]
        t_set, t_most, t_again, t_times, t_16m, t_not = (w("three", "Set"), w("three", "most"), w("three", "again"), w("three", "times"),
                                                         w("three", "Sixteen"), w("three", "Not"))
        o = fade(t, a, b + 0.5, 0.4)
        g = VGroup()
        lx = [-5.2, -3.9, -2.6]
        cols = (RED, GREEN, BLUE)
        # lamp levels: cycle colours while "set those, and you set the colour", then park on yellow
        ph = max(0.0, t - t_set)
        lv = [0.5 + 0.5 * math.sin(ph * 1.7 + k * 2.1) for k in range(3)]
        park = sm((t - t_16m - 1.0) / 1.0) if t > t_16m else 0
        lv = [lv[0] + (1 - lv[0]) * park, lv[1] + (0.86 - lv[1]) * park, lv[2] * (1 - park)]
        lv = [lv[0] - 0.03 * park * (1 + math.sin(2.3 * t)), lv[1] - 0.03 * park * (1 + math.sin(2.3 * t + 1.1)), lv[2]]
        if t < t_set:
            lv = [0.6, 0.6, 0.6]
        base, hh = -1.5, 3.6
        k256 = sm((t - t_most) / 0.8)
        for i in range(3):
            c = V(lx[i], base)
            g.add(rect(c + V(0, hh / 2), 0.72, hh, mix(BG, INK, 0.07), o, 0.1))
            g.add(rect(c + V(0, hh * lv[i] / 2), 0.72, max(0.001, hh * lv[i]), cols[i], o, 0.1))
            g.add(halo(c + V(0, hh * lv[i]), 0.5, cols[i], 0.3 * o))
            if k256 > 0.01:  # the 256 notches
                pts = []
                for j in range(0, 256, 4):
                    y = base + hh * j / 255
                    pts += [V(lx[i] + 0.38, y), V(lx[i] + 0.5, y)]
                g.add(segments(np.array(pts[0::2]), np.array(pts[1::2]), stroke_color=INK, stroke_width=1, stroke_opacity=0.4 * k256 * o))
                g.add(serif("256", 30, AMBER, k256 * o, c + V(0, hh + 0.38)))
        # the colour they make
        mixc = hexrgb([255 * lv[0], 255 * lv[1] * 0.92, 255 * lv[2]])
        sw_c = V(-3.9, 2.9 - 0.0)
        kmix = o * (1 - k256 * 0.0)
        # count: 256 x 256 x 256 = 16,777,216
        kt = sm((t - t_times + 0.3) / 0.6) * o
        if kt > 0.01:
            g.add(serif("256 × 256 × 256", 64, INK, kt, V(3.3, 2.2)))
        k16 = sm((t - t_16m + 0.1) / 0.3) * o
        if k16 > 0.01:
            race = sm((t - t_16m) / 3.0)
            v = int(16_777_216 * race ** 0.5) if race < 1 else 16_777_216
            g.add(serif(f"{v:,}", 96, AMBER, k16, V(3.3, 0.8)))
            g.add(txt("COLOURS", 24, DIM, k16, V(3.3, -0.1)))
        # the swatch of what the lamps make, and the missing yellow lamp
        g.add(halo(V(3.3, -1.45), 1.1, mixc, 0.3 * o), rect(V(3.3, -1.45), 2.4, 0.8, mixc, o, 0.15))
        g.add(txt("WHAT YOU SEE", 18, DIM, o, V(3.3, -2.1)))
        kh = sm((t - a - 0.2) / 0.5) * (1 - sm((t - t_most + 0.2) / 0.5)) * o
        if kh > 0.01:
            for i, (nm, col) in enumerate((("LONG", RED), ("MIDDLE", GREEN), ("SHORT", BLUE))):
                y = 2.6 - i * 0.62
                g.add(txt(nm + " CONE", 20, col, kh, V(1.3, y)).align_to(V(0.4, y), LEFT))
                g.add(arrow(V(2.75, y), V(4.0, y), DIM, 3, kh, 0.15))
                g.add(txt(("RED", "GREEN", "BLUE")[i] + " LIGHT", 20, col, kh, V(5.2, y)).align_to(V(4.25, y), LEFT))
        kn = sm((t - t_not + 0.1) / 0.5) * o
        if kn > 0.01:
            c = V(-1.3, base)
            dashed = DashedVMobject(RoundedRectangle(corner_radius=0.1, width=0.72, height=hh).move_to(c + V(0, hh / 2)), num_dashes=24)
            dashed.set_stroke(YELLOW, 2.5, kn)
            g.add(dashed, txt("NO YELLOW LIGHT", 18, YELLOW, kn, c + V(0, hh + 0.38)))
        # "That number again": the 16 x 16 slab, small
        ka = sm((t - t_again + 0.3) / 0.4) * (1 - sm((t - t_times + 0.2) / 0.5)) * o
        if ka > 0.01:
            g.add(grid(16, V(3.3, 1.2), 2.4, ka, gap=0.06))
        return g
