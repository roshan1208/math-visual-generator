"""magenta: "Magenta isn't in the rainbow" (episode 2 of How pictures really work).

World: a dark indigo room (3D shots, three/src/shots/magenta_*.tsx) with one white beam, a glass prism and the rainbow
on the wall. This Manim scene draws the flat explanations between them:
  cones/walk/missing  the CONE TRIANGLE (this video's device): long, middle and short cones at its corners; a light's
                      three readings put a glowing dot inside it. Walking the rainbow (the measured cone curves, left)
                      traces an arch from LONG to SHORT that never touches the floor (long + short, no middle).
  turn                the same triangle: a colourless wave becomes "red" only as a name for a pattern; every colour
                      gets a name tag; magenta's is the one that got caught.
  printer (v2)        a real photo of C/M/Y ink cartridges; magenta ink swallows the middle (green) light and throws
                      back red and blue; the triangle's floor again.
  birds               a fourth corner (ultraviolet) lifts the triangle into a tetrahedron; a real broad-tailed
                      hummingbird photo, two feeders; ultraviolet + green sits off our face of it.
v2: the 2D sits on the room's lit wall (style bg_plaster + bg_band), real photos are framed prints with a soft shadow
and a slow push-in, small checked numbers (verify.py) on pills, the running FIND card (top left) drawn exactly like
magenta_common.tsx's Chip, and the camera always moves.
3D shots replace 0 -> cones, mix -> printer, tryit -> turn, brown -> birds, ending -> end (bare background here).
The wipes at 3D <-> 2D seams are drawn identically by both sides (magenta_common.tsx Wipe), so the cut hides inside.
Everything is a pure function of the clock (chunk-safe, peek-able). Cone data: Stockman & Sharpe (2000), via verify.py.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

from base import *

HERE = Path(__file__).parent
SS = json.loads((HERE.parent.parent / "three" / "src" / "shots" / "data" / "magenta_ss2.json").read_text())
_NM = np.array([r[0] for r in SS], float)
_LMS = np.array([r[1:] for r in SS], float)

MAG = "#FF3FD2"
CL, CM, CS = "#FF6A45", "#6EF09A", "#7B7CFF"
UVC = "#D9C9FF"
SERIF, LABEL = MATH_FONT, MONO
STOPS = [(380, (26, 0, 51)), (400, (75, 10, 140)), (420, (111, 28, 255)), (445, (58, 61, 255)), (470, (31, 123, 255)),
         (490, (0, 208, 255)), (505, (0, 255, 160)), (525, (44, 255, 58)), (555, (184, 255, 26)), (575, (255, 240, 0)),
         (595, (255, 174, 0)), (615, (255, 106, 0)), (640, (255, 42, 10)), (680, (216, 0, 0)), (720, (58, 0, 0))]


def lms(nm: float) -> np.ndarray:
    return np.array([np.interp(nm, _NM, _LMS[:, k]) for k in range(3)])


def wl_rgb(nm: float) -> str:
    for (a, ca), (b, cb) in zip(STOPS, STOPS[1:]):
        if nm <= b:
            k = min(max((nm - a) / (b - a), 0), 1)
            return "#%02X%02X%02X" % tuple(int(round(x + (y - x) * k)) for x, y in zip(ca, cb))
    return "#3A0000"


def w(sec: str, word: str, k: int = 1) -> float:
    return cue(sec, word, k)


def c01(x):
    return min(max(x, 0.0), 1.0)


def sm(x):
    return ease(c01(x))


def fade(t, a, b, f=0.4):
    return min(sm((t - a) / f), sm((b - t) / f))


def V(x, y=0.0):
    return np.array([x, y, 0.0])


def txt(s, size, color, op, pos, font=None):
    m = glyphs(s, size, color, font or LABEL)
    m.set_fill(color, opacity=op).move_to(pos)
    return m


def disc(pos, r, color, op):
    return Circle(radius=r, stroke_width=0, fill_color=color, fill_opacity=op).move_to(pos)


def halo(pos, r, color, op, n=5):
    g = VGroup()
    for k in range(n, 0, -1):
        g.add(Circle(radius=r * k / n, stroke_width=0, fill_color=color, fill_opacity=op * 0.22).move_to(pos))
    return g


def path(pts, color, op, width):
    m = VMobject(stroke_color=color, stroke_opacity=op, stroke_width=width)
    m.set_points_smoothly([np.array(p) for p in pts]) if len(pts) > 2 else m.set_points_as_corners([np.array(p) for p in pts])
    return m


def seg(a, b, color, op, width):
    return Line(a, b, stroke_color=color, stroke_opacity=op, stroke_width=width)


U = 8 / 1080                 # scene units per 1080p pixel (the 3D HUD is laid out in 1080p px)
PHOTOS = HERE / "media" / "photos"


def px(x, y):
    """1080p screen pixel (x right, y down) -> scene point (frame centre = origin)."""
    return V((x - 960) * U, (540 - y) * U)


_H40: dict = {}


def ptxt(s, size_px, color, op, font=None):
    """Text whose capitals are ~0.7 * size_px tall (matches CSS font-size in the 3D HUD)."""
    f = font or LABEL
    if f not in _H40:
        _H40[f] = glyphs("H", 40, INK, f).height
    m = glyphs(s, 40, color, f)
    m.scale(0.7 * size_px * U / _H40[f])
    return m.set_fill(color, opacity=op)


def rrect(x0, y0, x1, y1, r, fill, fo, stroke=None, so=0.0, sw=0.0):
    """Rounded rectangle from 1080p pixel corners."""
    a, b = px(x0, y0), px(x1, y1)
    m = RoundedRectangle(corner_radius=r * U, width=abs(b[0] - a[0]), height=abs(a[1] - b[1]), fill_color=fill, fill_opacity=fo,
                         stroke_color=stroke or fill, stroke_opacity=so, stroke_width=sw)
    return m.move_to((a + b) / 2)


def pill(s, cx, cy, o, color=None, size=24, anchor="c"):
    """A small credibility number on a soft pill (magenta_common.tsx Fact). cx, cy in 1080p px."""
    t = ptxt(s, size, color or INK, o)
    w, h = t.width / U + 32, 0.7 * size + 22
    x0 = cx - w / 2 if anchor == "c" else (cx - w if anchor == "r" else cx)
    dy = (1 - o) * 6
    box = rrect(x0, cy - h / 2 + dy, x0 + w, cy + h / 2 + dy, h / 2, "#0C0A1E", 0.66 * o)
    t.move_to(box.get_center())
    return VGroup(box, t)


def print_frame(c, h, aspect, o):
    """White border + soft shadow behind a photo print (photo centre c, photo height h, scene units)."""
    w, b = h * aspect, h * 0.045
    g = VGroup()
    for k in range(6, 0, -1):   # soft shadow, offset down-right
        e = 0.05 * k
        g.add(RoundedRectangle(corner_radius=0.05 + e, width=w + 2 * b + 2 * e, height=h + 2 * b + 2 * e, stroke_width=0,
                               fill_color=BLACK, fill_opacity=0.11 * o).move_to(c + V(0.07, -0.1)))
    g.add(Rectangle(width=w + 2 * b, height=h + 2 * b, stroke_width=0, fill_color="#F2EEE6", fill_opacity=o).move_to(c))
    return g


# ---------------------------------------------------------------- layout
TC = V(3.35, 0.1)            # triangle centre (of its bounding box)
TS = 5.0                     # side
TL, TM, TSr = TC + V(-TS / 2, -TS * 0.433), TC + V(0, TS * 0.433), TC + V(TS / 2, -TS * 0.433)
GX0, GX1, GY0, GH = -6.45, -0.95, -1.35, 3.85    # graph: x from 700 nm (left) to 400 nm (right); baseline y; height


def tri_pt(r3) -> np.ndarray:
    l, m, s = r3
    n = max(1e-6, l + m + s)
    return (l * TL + m * TM + s * TSr) / n


def gx(nm):
    return GX0 + (700 - nm) / 300 * (GX1 - GX0)


def gy(v):
    return GY0 + GH * v


ARCH = [(nm, tri_pt(lms(nm))) for nm in np.arange(700, 404, -2.5)]


class Magenta(BaseScene):
    def construct(self):
        self.init_stage()
        self.times()
        self.camera_plan()
        self.zr(self.world_fx, 5)
        S, E = self.S, self.E
        self.photo("inks", self.inks_at, 6)
        self.photo("hummingbird", self.bird_at, 6)
        self.photo("highlighter", self.chip_img_at, 41, screen=True)
        self.zr(self.hud_fx, 40)
        self.run_to(END - 0.02)
        self.finish_stage()

    # ================= screen space, photos, camera =================
    def scr(self, g):
        """Pin a freshly built HUD group to the screen (the frame camera moves; HUD must not)."""
        f = self.frame_cam
        s = f.width / config.frame_width
        return g.scale(s, about_point=ORIGIN).shift(f.get_center())

    def photo(self, key, fn, z, screen=False):
        """A real photo as one ImageMobject, placed every frame by fn(t) -> (centre, height, opacity) or None."""
        from PIL import Image
        im = Image.open(PHOTOS / f"{key}.jpg").convert("RGBA")
        cap = 1600 if config.pixel_width >= 1900 else 700
        if im.width > cap:
            im = im.resize((cap, round(im.height * cap / im.width)), Image.LANCZOS)
        m = ImageMobject(np.array(im))
        m.set_z_index(z)
        m.aspect = im.width / im.height

        def upd(mm):
            st = fn(self.t())
            if st is None or st[2] <= 0.01:
                mm.set_opacity(0).set_height(0.01).move_to(V(40, 40))
                return
            c, h, o = st
            if screen:
                f = self.frame_cam
                sc = f.width / config.frame_width
                c, h = f.get_center() + c * sc, h * sc
            mm.set_height(h).move_to(c).set_opacity(min(1.0, o))

        m.add_updater(upd)
        upd(m)
        self.add(m)
        return m

    def camera_plan(self):
        """The 2D camera always moves: slow push-ins on what the narration names, gentle releases (+ drift)."""
        S = self.S
        self.shot(S["cones"] - 0.2, V(-1.0, 0.6), 1.08, dur=4.5)                  # into the retina
        self.shot(w("cones", "long") - 0.3, V(0.4, 0.15), 1.0, dur=2.2)            # out for the triangle
        self.shot(w("cones", "All"), V(1.6, 0.1), 1.07, dur=5.5)                   # the readings
        self.shot(S["walk"] - 0.6, ORIGIN, 1.0, dur=1.6)                          # graph + triangle together
        self.shot(w("walk", "Green"), V(0.0, 0.05), 1.012, dur=6.0)
        self.shot(w("missing", "See"), V(0.1, -0.05), 1.01, dur=3.0)            # (no crop: the graph's labels stay in frame)
        self.shot(w("missing", "No") - 0.2, ORIGIN, 1.0, dur=1.8)
        self.shot(w("missing", "between"), V(0.0, 0.05), 1.012, dur=6)
        self.shot(S["printer"] - 0.7, V(-1.2, 0.3), 1.1, dur=0.01)
        self.shot(S["printer"] - 0.6, V(-0.7, 0.25), 1.05, dur=5.5)               # the photo, slowly
        self.shot(w("printer", "Magenta"), V(0.3, 0.1), 1.04, dur=2.2)             # the ink on paper
        self.shot(w("printer", "Long") - 0.2, V(0.2, 0.1), 1.02, dur=2.5)
        self.shot(S["turn"] - 0.1, V(0.4, 0.05), 1.0, dur=0.01)
        self.shot(S["turn"], V(0.9, -0.35), 1.05, dur=4.0)
        self.shot(w("turn", "What") - 0.3, V(0.1, -0.4), 1.045, dur=2.4)           # "what about red?": onto the red end
        self.shot(w("turn", "real"), V(-0.1, -0.15), 1.025, dur=3.0)                 # the colourless wave
        self.shot(w("turn", "Every"), V(0.8, -0.35), 1.04, dur=4.0)                  # every colour gets a name
        self.shot(S["birds"] - 0.1, V(0.6, 0.0), 1.0, dur=0.01)
        self.shot(S["birds"] + 0.4, V(1.6, 0.2), 1.06, dur=3.5)
        self.shot(w("birds", "hummingbirds") - 0.2, V(2.2, 0.3), 1.04, dur=2.5)
        self.shot(w("birds", "own") - 0.5, V(0.2, 0.2), 1.03, dur=4.0)

    def zr(self, fn, z):
        m = redraw(lambda: fn().set_z_index(z))
        m.set_z_index(z)
        self.add(m)
        return m

    # ================= timing, transitions, sound =================
    def times(self):
        self.S = dict(PH)
        ids = [p["id"] for p in NARR["phrases"]]
        self.E = {a: PH[b] for a, b in zip(ids, ids[1:])}
        self.E[ids[-1]] = END
        S = self.S
        for seam in (S["cones"], S["turn"], S["birds"], S["ending"]):
            self.transition(seam - 0.45, "wipe", dur=0.9, sfx="whoosh")
        sf = self.sfx
        # the room (3D): glass, pull-out, the rainbow, one note per colour, the invention, the curl
        sf("slice", at=0.25, note="E6", dur=1.2)
        sf("whoosh", at=w("hook", "glass") - 0.6)
        sf("chime", at=w("hook", "rainbow"), note="G6")
        sf("click", at=w("hook", "magenta"))
        sf("whoosh", at=w("hook", "Point") + 0.3)
        for k, (word, note) in enumerate(zip(["Red", "Orange", "Yellow", "Green", "Blue", "Violet"], ["G5", "A5", "B5", "D6", "E6", "G6"])):
            sf("tick", at=w("search", word), note=note, soft=True)
        sf("whoosh", at=w("claim", "Nobody"))
        sf("impact", at=w("claim", "invents"), big=False)
        sf("slice", at=w("claim", "bend"), note="A5", dur=1.0)
        sf("whoosh", at=w("sort", "bends"))
        sf("click", at=w("sort", "Every"))
        sf("click", at=w("sort", "flower") - 0.2)
        # 2D
        for word, note in (("long", "G5"), ("middle", "B5"), ("short", "D6")):
            sf("tick", at=w("cones", word), note=note)
        for word, note in (("Red", "G5"), ("Yellow", "B5"), ("Green", "D6"), ("Blue", "E6"), ("Violet", "G6")):
            sf("tick", at=w("walk", word), note=note, soft=True)
        sf("chime", at=w("missing", "Long"), note="D6")
        # payoff (3D)
        sf("click", at=w("mix", "red"))
        sf("click", at=w("mix", "violet"))
        sf("impact", at=w("mix", "Magenta"), big=True)
        sf("chime", at=w("mix", "Magenta") + 0.05, note="G6")
        sf("riser", at=w("ring", "bend"), dur=w("ring", "gap") - w("ring", "bend"))
        sf("impact", at=w("ring", "gap"), big=True)
        sf("chime", at=w("ring", "gap") + 0.05, note="G6")
        sf("whoosh", at=w("screen", "Zoom") + 0.3)
        for word, note in (("red", "E6"), ("blue", "G6"), ("green", "D5")):
            sf("tick", at=w("screen", word), note=note, soft=True)
        sf("whoosh", at=self.S["printer"] - 0.4)
        for word, note in (("cyan", "E6"), ("yellow", "B5"), ("magenta", "G6")):
            sf("tick", at=w("printer", word), note=note, soft=True)
        sf("slice", at=w("printer", "swallows"), note="D5", dur=0.8)
        sf("tick", at=w("printer", "red"), note="G5", soft=True)
        sf("tick", at=w("printer", "blue"), note="D6", soft=True)
        sf("chime", at=w("printer", "paper"), note="E6")
        sf("whoosh", at=w("tryit", "Tilt"))
        sf("chime", at=w("tryit", "purple"), note="E6")
        sf("chime", at=w("turn", "invented"), note="D6")
        sf("impact", at=w("brown", "Brown"), big=False)
        sf("riser", at=w("brown", "room") - 0.2, dur=2.6)
        sf("whoosh", at=w("birds", "fourth"))
        sf("whoosh", at=w("ending", "Except") - 0.3)
        sf("riser", at=w("ending", "beam", 2) - 0.2, dur=w("ending", "you") - w("ending", "beam", 2) + 0.2)
        sf("impact", at=w("ending", "you"), big=True)
        sf("chime", at=w("ending", "you") + 0.05, note="G6")
        sf("click", at=w("ending", "you") + 0.15)

    # ================= frame =================
    def world_fx(self):
        t = self.t()
        S, E = self.S, self.E
        g = VGroup()
        if S["cones"] - 0.5 <= t < S["mix"] + 0.7:
            g.add(self.cones_walk(t))
        if S["printer"] - 0.8 <= t < S["tryit"] + 0.8:
            g.add(self.printer(t))
        if S["turn"] - 0.5 <= t < S["brown"] + 0.7:
            g.add(self.turn(t))
        if S["birds"] - 0.5 <= t < S["ending"] + 0.5:
            g.add(self.birds(t))
        return g

    def twod(self, t):
        """1 while the Manim picture is on screen (between 3D shots, incl. the cross-fade margins), else 0."""
        S = self.S
        spans = [(S["cones"] - 0.5, S["mix"] + 0.7), (S["printer"] - 0.7, S["tryit"] + 0.7), (S["turn"] - 0.5, S["brown"] + 0.7),
                 (S["birds"] - 0.5, S["ending"] + 0.5)]
        return 1.0 if any(a <= t < b for a, b in spans) else 0.0

    def chip_state(self, t):
        return "find" if t < w("mix", "Magenta") else "found"

    def chip_img_at(self, t):
        if not self.twod(t):
            return None
        c = (px(84, 78) + px(254, 128)) / 2
        return c, 50 * U, 1.0

    def chip(self, t):
        """The running FIND card, exactly as magenta_common.tsx Chip (big = 0, no HERE swatch)."""
        found = self.chip_state(t) == "found"
        g = VGroup()
        for k in range(4, 0, -1):     # its drop shadow
            g.add(rrect(70 - 3 * k, 64 + 8 - 2 * k, 268 + 3 * k, 172 + 8 + 3 * k, 16 + 3 * k, BLACK, 0.06))
        g.add(rrect(70, 64, 268, 172, 16, "#0C0A1E", 0.72, MAG, 0.75 if found else 0.15, 1.6))
        g.add(halo((px(84, 78) + px(254, 128)) / 2, 0.75, MAG, 0.16))
        lab = ptxt("FOUND" if found else "FIND THIS", 17, "#FFB8EC" if found else INK, 1.0)
        lab.move_to(px(84, 137 + 0.35 * 17), aligned_edge=LEFT)
        g.add(lab)
        if found:   # a drawn check mark (Gill Sans has no glyph for it)
            x0 = (lab.get_right()[0] / U) + 960 + 10
            a, b, c = px(x0, 143), px(x0 + 4, 147), px(x0 + 11, 137)
            g.add(seg(a, b, "#FFB8EC", 1, 2.4), seg(b, c, "#FFB8EC", 1, 2.4))
        return g

    def hud_fx(self):
        t = self.t()
        g = VGroup()
        S = self.S
        notes = [((S["walk"], S["mix"]), "CONE CURVES: STOCKMAN & SHARPE (2000)"),
                 ((w("printer", "Magenta"), S["tryit"] + 0.4), "PHOTO: RANDY HEINITZ, CC BY 2.0"),
                 ((w("birds", "hummingbirds") - 0.3, S["ending"] - 0.6), "STODDARD ET AL., PNAS (2020) · PHOTO: M. L. REYNOLDS, CC BY-SA 3.0")]
        for (a, b), s in notes:
            o = fade(t, a, b, 0.4)
            if o > 0.01:
                n = ptxt(s, 17, DIM, 0.9 * o)
                g.add(n.move_to(px(1920 - 46, 40 + 7)).shift(LEFT * n.width / 2))
        facts = [(w("cones", "cones") - 0.1, w("cones", "long") + 0.6, "about 4.6 million cones in each eye", 960, 120, "c", INK),
                 (w("cones", "short") + 0.2, w("cones", "Only") + 0.4, "short cones: fewer than 1 in 10", 1920 - 70, 905, "r", "#B9BAFF"),
                 (w("printer", "inks") - 0.1, w("printer", "Long") - 0.2, "C · M · Y (+ black)", 590, 905, "c", INK),
                 (w("printer", "swallows"), S["tryit"] + 0.6, "magenta ink absorbs green", 1400, 905, "c", "#FFB8EC"),
                 (w("birds", "own") - 0.3, S["ending"] + 0.3, "the study also scored ≈ 3,300 plumage and plant colours", 330, 120, "l", INK)]
        for a, b, s, x, y, anc, col in facts:
            o = fade(t, a, b, 0.4)
            if o > 0.01:
                g.add(pill(s, x, y, o, col, 24, anc))
        if self.twod(t):
            g.add(self.chip(t))
        return self.scr(g)

    # ---------------------------------------------------------------- the triangle (shared drawing)
    def triangle(self, t, o, lit=(0.0, 0.0, 0.0), labels=1.0, floor=0.0, edges_k=1.0, centre=TC, scale=1.0):
        g = VGroup()
        P = lambda p: centre + (p - TC) * scale
        A, B, C = P(TL), P(TM), P(TSr)
        if edges_k > 0.01:
            for a, b in ((A, B), (B, C)):
                g.add(seg(a, a + (b - a) * edges_k, INK, 0.28 * o, 2.2))
            fl = A + (C - A) * edges_k
            g.add(seg(A, fl, INK, 0.28 * o * (1 - floor), 2.2))
            if floor > 0.01:
                g.add(seg(A, C, MAG, 0.25 * floor * o, 16), seg(A, C, MAG, 0.95 * floor * o, 3.2))
        for p, col, k, name, off in ((A, CL, 0, "LONG", V(-0.15, -0.5)), (B, CM, 1, "MIDDLE", V(0, 0.48)), (C, CS, 2, "SHORT", V(0.15, -0.5))):
            g.add(halo(p, 0.55 * scale * (0.6 + 0.6 * lit[k]), col, (0.25 + 0.75 * lit[k]) * o))
            g.add(self.cone_cell(p, 0.36 * scale, col, (0.45 + 0.55 * lit[k]) * o))
            if labels > 0.01:
                g.add(txt(name, 22, col, (0.55 + 0.45 * lit[k]) * o * labels, p + off * scale))
        return g

    def cone_cell(self, p, s, col, o):
        """A cone photoreceptor, drawn as a rounded, tapering cell (outer segment up)."""
        body = VMobject(fill_color=col, fill_opacity=0.85 * o, stroke_color=WHITE, stroke_opacity=0.35 * o, stroke_width=1.5)
        pts = [V(-0.42, -0.55), V(-0.36, 0.0), V(-0.12, 0.55), V(0.12, 0.55), V(0.36, 0.0), V(0.42, -0.55), V(0.0, -0.75)]
        body.set_points_smoothly([p + q * s for q in pts] + [p + pts[0] * s])
        shine = disc(p + V(-0.12, 0.1) * s, 0.13 * s, WHITE, 0.35 * o)
        return VGroup(body, shine)

    def dot(self, p, color, o, r=0.11):
        return VGroup(halo(p, 0.5, color, 0.9 * o), disc(p, r, WHITE, o))

    # ---------------------------------------------------------------- cones + walk + missing
    def cones_walk(self, t):
        S, E = self.S, self.E
        g = VGroup()
        tHap, tThree, tCells, tCones = w("cones", "happens"), w("cones", "three"), w("cones", "cell"), w("cones", "cones")
        tL, tM, tS = w("cones", "long"), w("cones", "middle"), w("cones", "short")
        tAll, tHit, tNever, tOnly, tRead = w("cones", "All"), w("cones", "hit"), w("cones", "never"), w("cones", "Only"), w("cones", "readings")
        tWalk, tWatch = w("walk", "Walk"), w("walk", "watch")
        stops = [(w("walk", "Red"), 680), (w("walk", "Yellow"), 580), (w("walk", "Green"), 530), (w("walk", "Blue"), 470), (w("walk", "Violet"), 420)]
        tSee, tPair, tLong2, tQuiet, tNo, tMid, tBetween, tBoth, tToo = (w("missing", "See"), w("missing", "pair"), w("missing", "Long"),
            w("missing", "quiet"), w("missing", "No"), w("missing", "middle"), w("missing", "between"), w("missing", "both"), w("missing", "too"))
        o = fade(t, S["cones"] - 0.3, S["mix"] + 0.5, 0.35)

        # --- the retina mosaic (It happens inside you ... called cones), then three cells fly to the corners
        mos = fade(t, S["cones"] - 0.2, tOnly + 0.4, 0.6) * o * (1 - 0.6 * sm((t - tL - 0.6) / 1.0))
        fly = [sm((t - tt + 0.1) / 0.9) for tt in (tL, tM, tS)]
        if mos > 0.01:
            rng = np.random.default_rng(3)
            cx = V(-1.2, 0.6)
            zoom = 1 + 0.08 * sm((t - S["cones"]) / 6)
            for i in range(-7, 8):
                for j in range(-5, 6):
                    p = cx + V((i + 0.5 * (j % 2)) * 0.62, j * 0.54) * zoom
                    d = np.linalg.norm(p - cx)
                    if d > 3.6:
                        continue
                    u = rng.random()
                    col = CL if u < 0.6 else (CM if u < 0.93 else CS)
                    flick = 0.55 + 0.45 * math.sin(2.1 * t + 7 * u + i)
                    oo = mos * sm((3.6 - d) / 1.2) * sm((t - S["cones"] - 0.2 + d * 0.12) / 0.6)
                    g.add(halo(p, 0.32, col, 0.35 * oo * flick, 3), self.cone_cell(p, 0.2, col, 0.75 * oo))
            if t < tCones + 1.0:
                g.add(txt("YOUR RETINA, MAGNIFIED", 20, DIM, mos * fade(t, tHap, tL, 0.4), cx + V(0, 3.25)))
        # --- the three representatives and the triangle
        tri_o = o * sm((t - tL + 0.3) / 0.6)
        edges_k = sm((t - tOnly) / 1.2)
        lit = [0.0, 0.0, 0.0]
        nm = None
        if tAll - 0.3 < t < tWalk:       # a wandering light tickles them: readings change
            nm = 560 + 120 * math.sin((t - tAll) * 0.7 - 0.4)
        walk_k = 0.0
        if t >= tWalk:                   # the walk: 700 -> each named stop -> 405
            nm = 700.0
            for tt, target in stops:
                nm += (target - nm) * sm((t - tt + 0.55) / 0.75)
            nm += (405 - nm) * sm((t - stops[-1][0] - 0.8) / 0.8)
            walk_k = 1.0
        # missing: sweep again fast on "No rainbow light", then rest at 490 nm (between the ends)
        if t >= tNo - 0.3:
            k = sm((t - tNo + 0.3) / 1.6)
            nm = 700 + (405 - 700) * k
            nm += (490 - nm) * sm((t - tBetween + 0.2) / 0.9)
        if t >= tSee - 0.2 and t < tNo - 0.3:
            nm = None
        if nm is not None:
            lit = list(lms(nm))
        if tLong2 - 0.2 < t < tNo - 0.3:  # long and short together, middle quiet
            lit = [sm((t - tLong2) / 0.4), 0.05, sm((t - w("missing", "short")) / 0.4)]
        floor = sm((t - tLong2) / 0.6) * o
        if tri_o > 0.01:
            # the three cells fly from the mosaic to the corners
            g.add(self.triangle(t, tri_o, lit, labels=sm((t - tL) / 0.5), floor=floor, edges_k=edges_k))
            # readings next to each cone while the light wanders
            ro = fade(t, tAll - 0.2, tWalk + 0.3, 0.4) * tri_o
            if ro > 0.01 and nm is not None:
                for k, (p, col, off) in enumerate(((TL, CL, V(-0.95, 0.15)), (TM, CM, V(0.95, 0.0)), (TSr, CS, V(-0.2, 0.85)))):
                    g.add(txt(f"{lit[k]:.2f}", 30, col, ro, p + off))
                # photons raining on the cones
                for k, p in enumerate((TL, TM, TSr)):
                    for q in range(4):
                        f = (t * 0.8 + q / 4 + k * 0.13) % 1.0
                        g.add(disc(p + V(0.0, 1.6 * (1 - f) + 0.3), 0.045, WHITE, ro * (1 - f) * 0.8))
            # the dot (needs the edges first)
            if nm is not None and edges_k > 0.3:
                dp = tri_pt(lit)
                g.add(self.dot(dp, wl_rgb(nm), tri_o * edges_k))
            # the arch traced so far (walk), and after
            if t >= tWalk:
                hi = nm if (nm is not None and t < tSee) else 405
                pts = [(n, p) for n, p in ARCH if n >= hi - 0.01]
                ao = tri_o * (1 - 0.0 * sm((t - tSee) / 0.5))
                for (n0, p0), (n1, p1) in zip(pts, pts[1:]):
                    g.add(seg(p0, p1, wl_rgb(n0), 0.95 * ao, 6))
                names = [(680, "red"), (580, "yellow"), (530, "green"), (470, "blue"), (420, "violet")]
                for (tt, nn), (_, label) in zip(stops, names):
                    lo = sm((t - tt) / 0.4) * tri_o * (1 - sm((t - tSee) / 0.5))
                    if lo > 0.01:
                        pp = tri_pt(lms(nn))
                        outward = pp - (TC + V(0, -0.2))
                        outward = outward / max(1e-6, np.linalg.norm(outward))
                        at = pp + V(-1.0, 0.45) if label == "red" else pp + outward * (0.95 if label in ('violet', 'blue') else 0.6)
                        g.add(txt(label, 30, wl_rgb(nn), lo, at, SERIF))
            # missing: the edges that do get used glow, then the floor waits with a "?"
            if tSee - 0.2 <= t:
                e1 = fade(t, tSee, tPair + 0.6, 0.3) * tri_o
                e2 = fade(t, tPair - 0.2, tLong2 - 0.2, 0.3) * tri_o
                if e1 > 0.01:
                    g.add(seg(TL, TM, "#FFD75A", 0.6 * e1, 7))
                if e2 > 0.01:
                    g.add(seg(TM, TSr, "#5AD8FF", 0.6 * e2, 7))
                q = fade(t, tPair + 0.2, tLong2 + 0.2, 0.3) * tri_o
                mid = (TL + TSr) / 2
                if q > 0.01:
                    dashed = DashedLine(TL, TSr, dash_length=0.18, stroke_color=MAG, stroke_opacity=0.9 * q, stroke_width=3)
                    g.add(dashed, txt("?", 64, MAG, q, mid + V(0, -0.55), SERIF))
                if floor > 0.01:
                    g.add(self.dot(mid, MAG, floor * (1 - sm((t - tNo + 0.4) / 0.5)) * tri_o, 0.1))
                    g.add(txt("long + short, no middle", 24, "#FFB8EC", floor * tri_o * (1 - sm((t - tNo) / 0.5)), mid + V(0, -0.6)))
                # the gap between the arch and the floor, once the sweep has run
                gap = fade(t, tNo + 1.4, S["mix"] + 0.6, 0.5) * tri_o
                if gap > 0.01:
                    apex = tri_pt(lms(560))
                    lowest = min(p[1] for _, p in ARCH)
                    g.add(txt("never touches", 22, "#FFB8EC", gap, mid + V(0, -0.6)))
                    g.add(seg(mid + V(0, 0.08), V(mid[0], lowest - 0.06), "#FFB8EC", 0.5 * gap, 2))
                    _ = apex

        # --- the cone curves (left): the walk's ruler
        go = o * sm((t - tWalk + 0.4) / 0.8)
        if go > 0.01:
            g.add(self.graph(t, go, nm, tMid, tBetween, tBoth))
        return g

    def graph(self, t, o, nm, tMid, tBetween, tBoth):
        g = VGroup()
        grow = sm((t - w("walk", "Walk") + 0.2) / 1.4)
        # spectrum strip under the curves
        n = 60
        for i in range(n):
            lam = 700 - 300 * (i + 0.5) / n
            g.add(Rectangle(width=(GX1 - GX0) / n + 0.012, height=0.26, stroke_width=0, fill_color=wl_rgb(lam), fill_opacity=o * 0.95)
                  .move_to(V(gx(lam), GY0 - 0.25)))
        g.add(txt("700 nm", 18, DIM, o, V(GX0, GY0 - 0.6)), txt("400 nm", 18, DIM, o, V(GX1, GY0 - 0.6)))
        mid_hi = sm((t - tMid + 0.1) / 0.5) * (1 - sm((t - self.S["mix"] + 0.6) / 0.5))
        zone = sm((t - tBoth + 0.4) / 0.6) * (1 - sm((t - self.S["mix"] + 0.6) / 0.5))
        if zone > 0.01:   # where long AND short both respond (>2% of their peak): 422-524 nm (verify.py)
            g.add(Rectangle(width=gx(422) - gx(524), height=GH + 0.1, stroke_width=0, fill_color=MAG, fill_opacity=0.10 * zone * o)
                  .move_to(V((gx(422) + gx(524)) / 2, GY0 + GH / 2)))
            g.add(txt("long and short both respond", 18, "#FFB8EC", zone * o, V((gx(422) + gx(524)) / 2, GY0 - 1.0)))
        lams = np.linspace(700, 400, 121)
        m = max(2, int(len(lams) * grow))
        for k, col in ((2, CS), (1, CM), (0, CL)):
            hi = mid_hi if k == 1 else 0.0
            pts = [V(gx(l), gy(lms(l)[k])) for l in lams[:m]]
            area = VMobject(stroke_width=0, fill_color=col, fill_opacity=(0.10 + 0.25 * hi + (0.2 * zone if k == 1 else 0)) * o)
            area.set_points_as_corners(pts + [V(pts[-1][0], GY0), V(pts[0][0], GY0), pts[0]])
            g.add(area, path(pts, col, o * (1 - 0.45 * mid_hi * (k != 1)), 3.5 + 3 * hi))
        for k, (col, name, pk) in enumerate(((CL, "LONG", 566), (CM, "MIDDLE", 541), (CS, "SHORT", 442))):
            lo = o * sm((t - w("walk", "Walk") - 0.6) / 0.5)
            off = {0: V(-0.35, 0.3), 1: V(0.5, 0.42), 2: V(0, 0.3)}[k]
            g.add(txt(name, 18, col, lo, V(gx(pk), gy(1.0)) + off))
        if mid_hi > 0.01:
            g.add(txt("in between", 22, CM, mid_hi * o, V(gx(541) + 0.6, gy(1.0) + 0.95)))
        if nm is not None:
            x = gx(nm)
            g.add(seg(V(x, GY0 - 0.4), V(x, GY0 + GH + 0.05), WHITE, 0.35 * o, 2))
            g.add(Circle(radius=0.17, stroke_color=WHITE, stroke_width=3, stroke_opacity=o).move_to(V(x, GY0 - 0.25)))
            for k, col in enumerate((CL, CM, CS)):
                v = lms(nm)[k]
                if v > 0.01:
                    g.add(halo(V(x, gy(v)), 0.22, col, 0.8 * o, 3), disc(V(x, gy(v)), 0.07, col, o))
        return g

    # ---------------------------------------------------------------- printer (v2): long plus short, on paper
    INK_CIRCLES = {"cyan": (0.252, 0.762, "#4FB8FF"), "magenta": (0.516, 0.766, MAG), "yellow": (0.703, 0.758, "#FFD23A")}

    def inks_at(self, t):
        S, E = self.S, self.E
        o = fade(t, S["printer"] - 0.75, E["printer"] + 0.7, 0.45)
        if o <= 0.01:
            return None
        k = sm((t - S["printer"] + 0.75) / 0.9)
        grow = sm((t - S["printer"]) / (E["printer"] - S["printer"]))
        return V(-2.6 + 0.15 * grow, 0.3 + 0.3 * (1 - k)), 3.6 + 0.3 * grow, o

    def printer(self, t):
        S, E = self.S, self.E
        g = VGroup()
        st = self.inks_at(t)
        if st is None:
            return g
        c, h, o = st
        aspect = 1920 / 1293
        g.add(print_frame(c, h, aspect, o))
        # the three inks, called out on their words: a ring pops on each cartridge's letter
        for word, (fx, fy, col) in self.INK_CIRCLES.items():
            tw = w("printer", word)
            k = sm((t - tw + 0.05) / 0.3)
            if k > 0.01:
                p = c + V((fx - 0.5) * h * aspect, (0.5 - fy) * h)
                pop = 1 + 0.35 * math.exp(-max(0.0, t - tw) * 6)
                lo = k * o
                g.add(halo(p, 0.55 * pop, col, 0.55 * lo), Circle(radius=0.3 * pop, stroke_color=WHITE, stroke_width=3.5, stroke_opacity=lo).move_to(p))
                top = V(p[0], c[1] + h / 2 + 0.06)
                lift = 0.95 if word == "magenta" else 0.42
                g.add(seg(top, top + V(0, lift - 0.2), col, 0.6 * lo, 2), txt(word, 26, col, lo, top + V(0, lift), SERIF))
        # ink on paper: white light in, the middle (green) swallowed, red and blue thrown back
        tMag, tSw, tMid, tThrow, tRed, tBlue, tLong, tPaper = (w("printer", "Magenta"), w("printer", "swallows"), w("printer", "middle"),
            w("printer", "throws"), w("printer", "red"), w("printer", "blue"), w("printer", "Long"), w("printer", "paper"))
        do = fade(t, tMag - 0.5, tLong + 0.3, 0.45) * o
        if do > 0.01:
            pc, pw = V(3.75, -1.25), 4.6
            sheet = RoundedRectangle(corner_radius=0.06, width=pw, height=0.42, stroke_width=0, fill_color="#F4F0E8", fill_opacity=0.95 * do).move_to(pc + V(0, -0.1))
            inkl = RoundedRectangle(corner_radius=0.05, width=pw * 0.86 * sm((t - tMag + 0.3) / 0.7), height=0.2, stroke_width=0,
                                    fill_color=MAG, fill_opacity=do).move_to(pc + V(0, 0.0))
            g.add(VGroup(*[RoundedRectangle(corner_radius=0.1, width=pw + 0.2 * k, height=0.6 + 0.2 * k, stroke_width=0, fill_color=BLACK,
                                            fill_opacity=0.12 * do).move_to(pc + V(0.06, -0.2)) for k in range(4)]), sheet, inkl)
            g.add(txt("magenta ink", 20, "#FFB8EC", do * sm((t - tMag) / 0.5), pc + V(0, -0.62)))
            src = V(1.3, 2.75)
            hit = pc + V(-0.4, 0.08)
            rays = (("#FF3A2A", -0.18, tRed), ("#46F07A", 0.0, None), ("#4A6BFF", 0.18, tBlue))
            for col, dx, tb in rays:
                a, b = src + V(dx, 0), hit + V(dx * 0.6, 0)
                k_in = sm((t - tMag - 0.2 + abs(dx)) / 0.8)
                if k_in <= 0.01:
                    continue
                if col == "#46F07A":    # the middle light: swallowed into the ink
                    fade_g = 1 - sm((t - tMid + 0.1) / 0.6)
                    tip = a + (b - a) * k_in
                    g.add(seg(a, tip, col, 0.95 * do * (0.25 + 0.75 * fade_g), 5), seg(a, tip, col, 0.18 * do * fade_g, 16))
                    sw = math.exp(-max(0.0, t - tSw - 0.3) * 3) * sm((t - tSw - 0.25) / 0.15)
                    if sw > 0.01:
                        g.add(halo(b, 0.7, col, 0.6 * sw * do), txt("swallowed", 20, "#9BF6B0", do * fade(t, tSw + 0.2, tLong, 0.4), b + V(-1.15, 0.35)))
                else:
                    tip = a + (b - a) * k_in
                    g.add(seg(a, tip, col, 0.95 * do, 5), seg(a, tip, col, 0.2 * do, 16))
                    k_out = sm((t - tb + 0.35) / 0.7)
                    if k_out > 0.01:   # thrown back up and to the right
                        out = b + (V(6.4 + dx * 2, 2.6) - b) * k_out
                        g.add(seg(b, out, col, 0.95 * do, 5), seg(b, out, col, 0.2 * do, 16), disc(out, 0.07, WHITE, do))
            g.add(txt("white light", 20, INK, do * sm((t - tMag) / 0.5), src + V(-0.1, 0.32)))
            bo = do * sm((t - tBlue - 0.1) / 0.4)
            if bo > 0.01:
                g.add(txt("red + blue back", 22, "#FFB8EC", bo, V(5.6, 2.95)))
        # long + short again: the triangle drawn by a travelling light, the dot on the floor
        to = fade(t, tLong - 0.35, E["printer"] + 0.7, 0.4) * o
        if to > 0.01:
            cen, sc = V(3.7, 0.15), 0.78
            ek = sm((t - tLong + 0.3) / 1.1)
            g.add(self.triangle(t, to, (sm((t - tLong) / 0.4), 0.05, sm((t - w("printer", "short")) / 0.4)), floor=sm((t - tPaper + 0.4) / 0.5) * to,
                                edges_k=ek, centre=cen, scale=sc))
            if 0.01 < ek < 0.995:
                P = lambda q: cen + (q - TC) * sc
                for a_, b_ in ((TL, TM), (TM, TSr), (TL, TSr)):
                    hp = P(a_) + (P(b_) - P(a_)) * ek
                    g.add(halo(hp, 0.35, WHITE, 0.9 * to), disc(hp, 0.05, WHITE, to))
            mid = cen + ((TL + TSr) / 2 - TC) * sc
            fo = sm((t - tPaper + 0.4) / 0.5) * to
            if fo > 0.01:
                g.add(self.dot(mid, MAG, fo, 0.1), txt("on paper", 28, "#FFB8EC", fo, mid + V(0, -0.62), SERIF))
        return g

    # ---------------------------------------------------------------- turn: every colour is a name
    def turn(self, t):
        S = self.S
        g = VGroup()
        o = fade(t, S["turn"] - 0.3, S["brown"] + 0.5, 0.35)
        tWhat, tRed, tReal, tWave, tLength, tNothing, tColoured = (w("turn", "What"), w("turn", "red"), w("turn", "real"), w("turn", "wave"),
            w("turn", "length"), w("turn", "nothing"), w("turn", "coloured"))
        tName, tPattern, tEvery, tInv, tMag, tCaught = (w("turn", "name"), w("turn", "pattern"), w("turn", "Every"), w("turn", "invented"),
            w("turn", "Magenta"), w("turn", "caught"))
        red_lit = lms(680) / lms(680).max() if t > tName - 0.5 else np.zeros(3)
        lit = tuple(red_lit * sm((t - tName + 0.4) / 0.5)) if t > tName - 0.5 else (0, 0, 0)
        g.add(self.triangle(t, o, lit, floor=o * (1 - 0.6 * sm((t - tWhat) / 0.5)) + 0.6 * sm((t - tMag) / 0.5) * o))
        for (n0, p0), (n1, p1) in zip(ARCH, ARCH[1:]):
            g.add(seg(p0, p1, wl_rgb(n0), 0.9 * o, 6))
        mid = (TL + TSr) / 2
        g.add(self.dot(mid, MAG, o * (1 - sm((t - tWhat) / 0.5)) + o * sm((t - tMag) / 0.4)))
        if t < tWhat:
            g.add(txt("magenta", 30, "#FFB8EC", o * (1 - sm((t - tWhat + 0.4) / 0.4)), mid + V(0, -0.6), SERIF))
        # red end pulses on "What about red?"
        rp = tri_pt(lms(680))
        pulse = sm((t - tRed + 0.2) / 0.4) * (0.6 + 0.4 * math.sin(6 * (t - tRed)))
        if t > tRed - 0.2:
            g.add(halo(rp, 0.7, wl_rgb(680), 0.9 * pulse * o * (1 - sm((t - tName) / 0.6))))
            g.add(txt("?", 54, wl_rgb(680), pulse * o * (1 - sm((t - tReal) / 0.5)), rp + V(-0.55, 0.45), SERIF))
        # a colourless wave of a certain length, travelling in from the left to the cones
        wo = fade(t, tReal - 0.4, tPattern + 0.8, 0.5) * o
        if wo > 0.01:
            x0, x1, y = -6.6, -0.2, 1.6
            reach = sm((t - tReal + 0.4) / 1.4)
            lw = 1.15
            xs = np.linspace(x0, x0 + (x1 - x0) * reach, 160)
            pts = [V(x, y + 0.42 * math.sin(2 * math.pi * (x / lw - 0.6 * t))) for x in xs]
            g.add(path(pts, "#B9B6D8", 0.9 * wo, 4))
            lo = fade(t, tWave, tColoured + 1.0, 0.4) * wo
            if lo > 0.01:
                a, b = V(-5.0, y + 0.75), V(-5.0 + lw, y + 0.75)
                g.add(seg(a, b, INK, lo, 2), seg(a + V(0, -0.12), a + V(0, 0.12), INK, lo, 2), seg(b + V(0, -0.12), b + V(0, 0.12), INK, lo, 2))
                g.add(txt("one wavelength", 20, INK, lo, (a + b) / 2 + V(0, 0.32)))
            no = fade(t, tNothing, tName + 0.4, 0.4) * wo
            if no > 0.01:
                g.add(txt("no colour on it. just a length.", 24, DIM, no, V(-3.4, y - 0.95)))
            # the readings it produces, and the name the brain writes
            nr = fade(t, tName - 0.4, tEvery + 0.3, 0.4) * o
            if nr > 0.01:
                rl = lms(680) / lms(680).max()
                g.add(txt(f"LONG {rl[0]:.2f}   MIDDLE {rl[1]:.2f}   SHORT {rl[2]:.2f}", 22, INK, nr, V(-3.4, 0.3)))
                g.add(seg(V(-1.2, 0.3), rp + V(-0.3, 0.1), INK, 0.35 * nr, 2))
        # name tags: red first, then everywhere on Every colour / invented
        tags = [(680, "red"), (610, "orange"), (578, "yellow"), (530, "green"), (495, "cyan"), (465, "blue"), (425, "violet")]
        for i, (nm, name) in enumerate(tags):
            t0 = tName if name == "red" else tEvery + 0.12 * i
            lo = sm((t - t0) / 0.35) * o
            if lo > 0.01:
                pp = tri_pt(lms(nm))
                d = pp - (TC + V(0, -0.2))
                d = d / max(1e-6, np.linalg.norm(d))
                g.add(self.tag(name, pp + d * (1.05 if name in ('red', 'violet', 'blue') else 0.7) + (V(-0.35, 0.25) if name == 'red' else (V(-0.8, 0.8) if name == 'violet' else ORIGIN)), wl_rgb(nm), lo))
        inside = [(TC + V(0, -0.25), "white", "#F4F2FF"), (TC + V(-0.9, -0.85), "pink", "#FFB3C8")]
        for i, (pp, name, col) in enumerate(inside):
            lo = sm((t - tInv - 0.1 * i) / 0.35) * o
            if lo > 0.01:
                g.add(self.tag(name, pp, col, lo))
        mo = sm((t - tMag + 0.1) / 0.35) * o
        if mo > 0.01:
            g.add(self.tag("magenta", mid + V(0, -0.65), MAG, mo, caught=sm((t - tCaught + 0.3) / 0.4)))
        return g

    def tag(self, s, pos, col, o, caught=0.0):
        lab = glyphs(s, 30, col, SERIF).set_fill(col, opacity=o).move_to(pos)
        box = RoundedRectangle(corner_radius=0.12, width=lab.width + 0.36, height=lab.height + 0.24, stroke_color=col,
                               stroke_opacity=0.55 * o, stroke_width=1.6, fill_color=BG, fill_opacity=0.72 * o).move_to(pos)
        g = VGroup(box, lab)
        if caught > 0.01:
            ring = RoundedRectangle(corner_radius=0.16, width=lab.width + 0.36 + 0.3 * (1 - caught) + 0.12,
                                    height=lab.height + 0.24 + 0.3 * (1 - caught) + 0.12, stroke_color=MAG,
                                    stroke_opacity=caught * o, stroke_width=4).move_to(pos)
            g.add(halo(pos, 1.0, MAG, 0.5 * caught * o), ring)
            g.add(txt("CAUGHT", 18, MAG, caught * o, pos + V(0, 0.55)))
        return g

    # ---------------------------------------------------------------- birds: a fourth corner
    def birds(self, t):
        S = self.S
        g = VGroup()
        o = fade(t, S["birds"] - 0.3, S["ending"] + 0.3, 0.35)
        tFourth, tUV, t2020, tHum, tFeed, tLights = (w("birds", "fourth"), w("birds", "ultraviolet"), w("birds", "2020"),
            w("birds", "hummingbirds"), w("birds", "feeders"), w("birds", "lights"))
        tPick, tUV2, tGreen, tOwn, tOne, tPic = (w("birds", "pick"), w("birds", "ultraviolet", 2), w("birds", "green"), w("birds", "own"),
            w("birds", "One"), w("birds", "picture"))
        lift = sm((t - tFourth + 0.2) / 1.6)
        slide = sm((t - t2020 + 0.4) / 1.4)
        cx = V(3.35 - 4.9 * slide, 0.0)
        sc = 1.0 - 0.18 * slide
        # 3D tetrahedron: our triangle in the z=0 plane, the UV corner above its centre; slow turn, projected
        ang = 0.12 * math.sin(0.35 * (t - S["birds"])) + 0.6 * lift + 0.35 * sm((t - tOwn + 1.0) / 2.0)
        tilt = 0.45 * lift
        base = {"L": np.array([-TS / 2, -TS * 0.433 + 0.3, 0.0]), "M": np.array([0, TS * 0.433 + 0.3, 0.0]), "S": np.array([TS / 2, -TS * 0.433 + 0.3, 0.0])}
        cen = (base["L"] + base["M"] + base["S"]) / 3
        top = cen + np.array([0, 0, 3.4 * lift])

        def proj(p):
            q = p - cen
            x = q[0] * math.cos(ang) + q[2] * math.sin(ang)
            z = -q[0] * math.sin(ang) + q[2] * math.cos(ang)
            y = q[1] * math.cos(tilt) + z * math.sin(tilt)
            return cx + V(x, y + 0.2) * sc

        P = {k: proj(v) for k, v in base.items()}
        P["U"] = proj(top)
        face = fade(t, tOwn - 0.3, S["ending"] + 0.2, 0.5) * o
        g.add(Polygon(P["L"], P["M"], P["S"], stroke_width=0, fill_color=INK, fill_opacity=(0.06 + 0.06 * face) * o))
        if face > 0.01:
            g.add(txt("the colours you can see", 22, DIM, face, (P["L"] + P["S"]) / 2 + V(-0.9, -0.95)))
        for a, b in (("L", "M"), ("M", "S"), ("S", "L")):
            g.add(seg(P[a], P[b], INK, 0.3 * o, 2.2))
        if lift > 0.01:
            for a in ("L", "M", "S"):
                g.add(DashedLine(P[a], P["U"], dash_length=0.14, stroke_color=UVC, stroke_opacity=0.65 * lift * o, stroke_width=2.4))
            g.add(halo(P["U"], 0.6 * sc, UVC, 0.7 * lift * o), self.cone_cell(P["U"], 0.34 * sc, UVC, 0.9 * lift * o))
            g.add(txt("ULTRAVIOLET", 20, UVC, lift * o, P["U"] + V(0, 0.6)))
        for k, col, name in (("L", CL, "LONG"), ("M", CM, "MIDDLE"), ("S", CS, "SHORT")):
            g.add(halo(P[k], 0.5 * sc, col, 0.5 * o), self.cone_cell(P[k], 0.32 * sc, col, 0.85 * o))
            g.add(txt(name, 18, col, o, P[k] + V(0, -0.5 if k != "M" else 0.5)))
        # the arch on our face
        pts = [proj(np.array([(tri_pt(lms(nm)) - TC)[0], (tri_pt(lms(nm)) - TC)[1] + 0.3, 0.0])) for nm in np.arange(700, 404, -5)]
        for (n0, p0), p1 in zip([(nm, p) for nm, p in zip(np.arange(700, 404, -5), pts)], pts[1:]):
            g.add(seg(p0, p1, wl_rgb(n0), 0.85 * o, 4.5))
        # UV + green: a point on the UV-middle edge, off our face
        uvg = sm((t - tGreen + 0.2) / 0.6) * o
        if uvg > 0.01:
            q = P["M"] + (P["U"] - P["M"]) * 0.5
            shimmer = 0.6 + 0.4 * math.sin(7 * t)
            g.add(halo(q, 0.65, WHITE, 0.55 * uvg * shimmer), Circle(radius=0.16, stroke_color=WHITE, stroke_width=3,
                  stroke_opacity=uvg).move_to(q), disc(q, 0.07, WHITE, uvg))
            g.add(txt("UV + GREEN", 20, INK, uvg, q + V(-1.25, 0.0)))
            qo = fade(t, tOne - 0.2, S["ending"] + 0.2, 0.4) * o
            if qo > 0.01:
                g.add(txt("?", 60, WHITE, qo, q + V(0, 0.6), SERIF))
        # the real hummingbird (a framed print), then its two feeders below it
        st = self.bird_at(t)
        if st is not None:
            g.add(print_frame(st[0], st[1], 1920 / 1728, st[2] * o))
            below = 1 - sm((t - tFeed + 0.3) / 0.8)
            g.add(txt("broad-tailed hummingbird", 18, DIM, st[2] * o * sm((t - tHum) / 0.6), st[0] + V(0, (-st[1] / 2 - 0.3) * below + (st[1] / 2 + 0.28) * (1 - below))))
        bo = fade(t, tFeed - 0.1, S["ending"] + 0.3, 0.5) * o
        if bo > 0.01:
            g.add(self.feeders(t, bo, tLights, tPick, tUV2, tGreen))
        return g

    def bird_at(self, t):
        S = self.S
        tHum, tFeed = w("birds", "hummingbirds"), w("birds", "feeders")
        o = fade(t, tHum - 0.35, S["ending"] + 0.3, 0.4)
        if o <= 0.01:
            return None
        k = sm((t - tFeed + 0.3) / 1.2)
        c = V(3.7, 0.25) + (V(3.6, 2.35) - V(3.7, 0.25)) * k
        h = 3.3 + (1.55 - 3.3) * k + 0.08 * sm((t - tHum) / 6)
        return c + V(0, 0.25 * (1 - sm((t - tHum + 0.35) / 0.8))), h, o

    def feeders(self, t, o, tLights, tPick, tUV2, tGreen):
        g = VGroup()
        fx = [2.0, 5.2]
        lit = sm((t - tLights + 0.3) / 0.5)
        labels = ["GREEN", "UV + GREEN"]
        for i, x in enumerate(fx):
            base = V(x, -1.3)
            # light cone from a lamp above
            lamp = V(x, 2.9)
            col = "#6EF09A"
            cone = Polygon(lamp + V(-0.12, 0), lamp + V(0.12, 0), base + V(0.75, 0.2), base + V(-0.75, 0.2), stroke_width=0,
                           fill_color=col, fill_opacity=0.16 * lit * o)
            g.add(cone, disc(lamp, 0.12, col, o * (0.4 + 0.6 * lit)))
            if i == 1:   # the ultraviolet part can't be shown: a dashed violet outline marks it
                g.add(DashedVMobject(Polygon(lamp + V(-0.2, 0), lamp + V(0.2, 0), base + V(0.95, 0.15), base + V(-0.95, 0.15)),
                                     num_dashes=40).set_stroke(UVC, 2, opacity=0.7 * lit * o))
            # feeder: a small flower-like cup on a stem
            g.add(seg(base, base + V(0, -0.9), DIM, 0.8 * o, 3))
            cup = Polygon(base + V(-0.35, 0.18), base + V(0.35, 0.18), base + V(0.16, -0.18), base + V(-0.16, -0.18), stroke_color=INK,
                          stroke_width=2, stroke_opacity=0.7 * o, fill_color="#2a2650", fill_opacity=0.9 * o)
            g.add(cup)
            g.add(txt(labels[i], 18, UVC if i == 1 else CM, o * lit, base + V(0, -1.2)))
        # the birds' pick: the UV + green feeder rings and stays lit (their choice, from the study)
        k = sm((t - tPick + 0.2) / 0.6)
        if k > 0.01:
            p = V(fx[1], -1.15)
            pulse = 1 + 0.3 * math.exp(-max(0.0, t - tPick) * 4)
            g.add(halo(p, 0.75 * pulse, "#FFD75A", 0.6 * o * k), Circle(radius=0.48 * pulse, stroke_color="#FFD75A", stroke_width=3,
                  stroke_opacity=o * k).move_to(p), txt("picked", 20, "#FFD75A", o * k, p + V(0, 0.75)))
        return g

    def hummingbird(self, p, o, t, facing=1):
        """A stylised hummingbird in profile: body, head, long beak, forked tail, a blurred wing beat."""
        s = 0.8
        f = facing
        g = VGroup()
        body = Ellipse(width=1.05 * s, height=0.5 * s, stroke_width=0, fill_color="#1E7A5A", fill_opacity=o).rotate(-0.35 * f).move_to(p)
        belly = Ellipse(width=0.7 * s, height=0.26 * s, stroke_width=0, fill_color="#D8F2E0", fill_opacity=0.8 * o).rotate(-0.35 * f).move_to(p + V(0.05 * f, -0.08) * s)
        head = Circle(radius=0.2 * s, stroke_width=0, fill_color="#1E7A5A", fill_opacity=o).move_to(p + V(0.48 * f, 0.22) * s)
        throat = Circle(radius=0.11 * s, stroke_width=0, fill_color=MAG, fill_opacity=0.9 * o).move_to(p + V(0.48 * f, 0.08) * s)
        eye = disc(p + V(0.55 * f, 0.27) * s, 0.035 * s, WHITE, o)
        beak = seg(p + V(0.66 * f, 0.2) * s, p + V(1.35 * f, 0.0) * s, INK, o, 3)
        tail = Polygon(p + V(-0.45 * f, -0.12) * s, p + V(-1.0 * f, -0.05) * s, p + V(-0.8 * f, -0.2) * s, p + V(-1.0 * f, -0.38) * s,
                       stroke_width=0, fill_color="#155a42", fill_opacity=o)
        g.add(tail, body, belly)
        for k in range(3):   # the wing, smeared over its beat
            a = -0.9 + 0.9 * k + 0.25 * math.sin(40 * t)
            wing = Ellipse(width=0.95 * s, height=0.22 * s, stroke_width=0, fill_color="#9FE3C4", fill_opacity=0.28 * o).rotate(a * f)
            wing.move_to(p + V(-0.05 * f, 0.18) * s + V(math.cos(a) * 0.32 * f, math.sin(a) * 0.32) * s)
            g.add(wing)
        g.add(head, throat, eye, beak)
        return g
