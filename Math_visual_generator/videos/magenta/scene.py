"""magenta: "Magenta isn't in the rainbow" (episode 2 of How pictures really work).

World: a dark indigo room (3D shots, three/src/shots/magenta_*.tsx) with one white beam, a glass prism and the rainbow
on the wall. This Manim scene draws the flat explanations between them:
  cones/walk/missing  the CONE TRIANGLE (this video's device): long, middle and short cones at its corners; a light's
                      three readings put a glowing dot inside it. Walking the rainbow (the measured cone curves, left)
                      traces an arch from LONG to SHORT that never touches the floor (long + short, no middle).
  turn                the same triangle: a colourless wave becomes "red" only as a name for a pattern; every colour
                      gets a name tag; magenta's is the one that got caught.
  birds               a fourth corner (ultraviolet) lifts the triangle into a tetrahedron; a hummingbird at two
                      feeders; ultraviolet + green sits off our face of it.
3D shots replace 0 -> cones, mix -> turn, brown -> birds, ending -> end; those stretches are bare background here.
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
        self.zr(self.world_fx, 5)
        self.zr(self.hud_fx, 40)
        self.run_to(END - 0.02)
        self.finish_stage()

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
        sf("whoosh", at=w("hook", "room") + 0.2)
        sf("chime", at=w("hook", "rainbow"), note="G6")
        for k, (word, note) in enumerate(zip(["Red", "Orange", "Yellow", "Green", "Blue", "Violet"], ["G5", "A5", "B5", "D6", "E6", "G6"])):
            sf("tick", at=w("search", word), note=note, soft=True)
        sf("whoosh", at=w("claim", "Nobody"))
        sf("impact", at=w("claim", "invents"), big=False)
        sf("slice", at=w("claim", "bend"), note="A5", dur=1.0)
        sf("whoosh", at=w("sort", "bends"))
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
        sf("whoosh", at=w("tryit", "Tilt"))
        sf("chime", at=w("tryit", "purple"), note="E6")
        sf("chime", at=w("turn", "invented"), note="D6")
        sf("impact", at=w("brown", "Brown"), big=False)
        sf("riser", at=w("brown", "room") - 0.2, dur=2.6)
        sf("whoosh", at=w("birds", "fourth"))
        sf("riser", at=w("ending", "It") - 0.6, dur=w("ending", "eyes") - w("ending", "It") + 0.6)
        sf("impact", at=w("ending", "eyes"), big=True)
        sf("chime", at=w("ending", "eyes") + 0.05, note="G6")

    # ================= frame =================
    def world_fx(self):
        t = self.t()
        S, E = self.S, self.E
        g = VGroup()
        if S["cones"] - 0.5 <= t < S["mix"] + 0.7:
            g.add(self.cones_walk(t))
        if S["turn"] - 0.5 <= t < S["brown"] + 0.7:
            g.add(self.turn(t))
        if S["birds"] - 0.5 <= t < S["ending"] + 0.5:
            g.add(self.birds(t))
        return g

    def hud_fx(self):
        t = self.t()
        g = VGroup()
        notes = [((self.S["walk"], self.S["mix"]), "CONE CURVES: STOCKMAN & SHARPE (2000)"),
                 ((w("birds", "2020"), self.S["ending"] - 0.6), "STODDARD ET AL., PNAS (2020)")]
        for (a, b), s in notes:
            o = fade(t, a, b, 0.4)
            if o > 0.01:
                g.add(txt(s, 17, DIM, 0.9 * o, ORIGIN).to_corner(UR, buff=0.35))
        return g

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
                    col = CL if u < 0.58 else (CM if u < 0.9 else CS)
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
                        g.add(txt(label, 30, wl_rgb(nn), lo, pp + outward * (0.95 if label in ('red', 'violet', 'blue') else 0.6), SERIF))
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
                g.add(self.tag(name, pp + d * (1.05 if name in ('red', 'violet', 'blue') else 0.7) + (V(-0.35, 0.25) if name == 'red' else (V(-0.25, 0.5) if name == 'violet' else ORIGIN)), wl_rgb(nm), lo))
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
        # the hummingbird and its two feeders (right)
        bo = fade(t, tHum - 0.4, S["ending"] + 0.3, 0.5) * o
        if bo > 0.01:
            g.add(self.feeders(t, bo, tLights, tPick, tUV2, tGreen))
        return g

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
        # the bird: hovers between, then picks the UV + green feeder
        k = sm((t - tPick + 0.2) / 1.4)
        bx = 3.6 + (fx[1] - 0.55 - 3.6) * k
        by = 0.6 - 1.1 * k + 0.08 * math.sin(9 * t)
        g.add(self.hummingbird(V(bx, by), o, t, facing=1 if k > 0.05 else 1))
        if k > 0.95:
            g.add(halo(V(fx[1], -1.1), 0.5, "#FFD75A", 0.6 * o * sm((t - tGreen) / 0.5)))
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
