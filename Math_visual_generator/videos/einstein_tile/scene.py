"""One tile that never repeats (einstein_tile).

The world is a tiling table seen from above: a sheet of paper where floors get laid, and the central device, a
TRACING SHEET (vellum with the floor's outlines traced in amber), slides over a floor to test whether it repeats:
it snaps into place on a repeating floor and never finds a match on the hat floor.
three.js shots (three/src/shots/einstein_tile_*.tsx) replace hook+twist, flipped, the spectre floor and the ending;
Manim keeps a calm floor under them and cross-fades at the hand-offs.
Every tiling is generated: hat.py (the authors' metatile substitution), geo.py (floors, Wang tiles, Penrose
deflation, diffraction), spectre.py (the spectre and Tile(1,1)); verify.py checks them.
Roles: AMBER = the tracing / a match / the payoff, ICE = mirror (flipped) hats, ROSE = a failed match / overlap.
Everything is a pure function of the clock (chunk-safe, peek-able).
"""
from __future__ import annotations

import sys

import numpy as np

from base import *

sys.path.insert(0, str(VIDEO))
import geo as G  # noqa: E402
import hat as HT  # noqa: E402

FW, FH = config.frame_width, config.frame_height
WORD = MATH_FONT          # Baskerville Old Face: titles, numbers
LAB = MONO                # Tahoma: small labels


def w(sec, word, k=1):
    return cue(sec, word, k)


def c01(x):
    return min(max(x, 0.0), 1.0)


def sm(x):
    return ease(c01(x))


def mix(a, b, t):
    return interpolate_color(ManimColor(a), ManimColor(b), c01(t)).to_hex()


def V(x, y=0.0):
    return np.array([x, y, 0.0])


IVORY = "#F8F3E8"          # the glaze
SAND = "#E3D3B4"
TERRA = "#D9A27C"
SAGE = "#A9C7BE"
MIRROR = mix(ICE, INK, 0.18)
GROUT = mix(INK, BG, 0.25)
VELLUM = "#FFFFFF"


def txt(s, size=30, color=INK, font=LAB, weight=NORMAL, slant=NORMAL):
    return Text(s, font=font, font_size=size, color=color, weight=weight, slant=slant)


CELL = 7.0                 # floors are merged per CELL x CELL square, so off-screen cells are skipped (see cull)


def _merged(polys, fill, fop, stroke, sw, sop):
    m = VMobject()
    for P in polys:
        pts = np.c_[P, np.zeros(len(P))]
        m.start_new_path(pts[0])
        m.add_points_as_corners(np.vstack([pts[1:], pts[:1]]))
    m.set_fill(fill if fill else BG, opacity=fop if fill else 0.0)
    m.set_stroke(stroke, sw, sop)
    return m


def polys_mob(polys, fill=None, fop=1.0, stroke=GROUT, sw=1.0, sop=1.0):
    """Many polygons merged into a few VMobjects: one per spatial cell (big floors), one draw call each."""
    if len(polys) < 120:
        return _merged(polys, fill, fop, stroke, sw, sop)
    cells = {}
    for P in polys:
        c = P.mean(0)
        cells.setdefault((int(c[0] // CELL), int(c[1] // CELL)), []).append(P)
    return VGroup(*[_merged(ps, fill, fop, stroke, sw, sop) for ps in cells.values()])


def tiles_mob(polys, fills, sw=1.0, shadow_op=0.13, stroke=GROUT, sop=1.0):
    """A floor: a soft merged shadow, one merged fill per colour, then the grout lines on top."""
    g = VGroup()
    if shadow_op > 0:
        sh = polys_mob([P + [0.022, -0.035] for P in polys], INK, shadow_op, stroke=INK, sw=0, sop=0)
        g.add(sh)
    for col in dict.fromkeys(fills):
        g.add(polys_mob([P for P, f in zip(polys, fills) if f == col], col, 1.0, stroke=col, sw=0, sop=0))
    g.add(polys_mob(polys, None, 0, stroke=stroke, sw=sw, sop=sop))
    return g


def poly_line(P, color, wdt=3.0, op=1.0, closed=True):
    m = VMobject(stroke_color=color, stroke_width=wdt, stroke_opacity=op, fill_opacity=0)
    pts = np.c_[P, np.zeros(len(P))]
    if closed:
        pts = np.vstack([pts, pts[:1]])
    m.set_points_as_corners(pts)
    return m


def poly_fill(P, color, op=1.0, stroke=None, wdt=0.0):
    m = Polygon(*[V(*p) for p in P], fill_color=color, fill_opacity=op,
                stroke_color=stroke or color, stroke_width=wdt)
    return m


def pt_in(Q, p):
    x, y = p
    c = False
    for i in range(len(Q)):
        (x1, y1), (x2, y2) = Q[i], Q[(i + 1) % len(Q)]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def inside_rect(P, cx, cy, hw, hh):
    return np.all((np.abs(P[:, 0] - cx) <= hw) & (np.abs(P[:, 1] - cy) <= hh))


def bands(polys, fills, centre, nb, rmax, **kw):
    """Split a floor into nb radial bands (merged), for a clock-driven grow-out."""
    d = np.array([np.linalg.norm(P.mean(0) - centre) for P in polys])
    edges = np.linspace(0, rmax, nb + 1)
    out = []
    for k in range(nb):
        sel = [i for i in range(len(polys)) if edges[k] <= d[i] < edges[k + 1]]
        if sel:
            out.append((k, tiles_mob([polys[i] for i in sel], [fills[i] for i in sel], **kw)))
    return out


# ---------------- hat data: precomputed by prep.py (level-4 H supertile, 7,921 hats; cropped) ----------
import pickle  # noqa: E402

D = pickle.loads((VIDEO / "build" / "et_data.pkl").read_bytes())
HS = D["HS"]
HPOLY = list(D["poly"])
HCEN = D["cen"]
HREF = D["ref"]
HTYPE = D["type"]
HPATH = D["path"]
HT_T = D["T"]
I0, C0 = D["I0"], D["C0"]
RING = D["ring"]
CL_COL = {"H": SAND, "T": AMBER, "P": SAGE, "F": TERRA}


def super_outlines(k):
    """Level-k cluster outlines inside the level-4 floor, in scene coords: [(type, poly)]."""
    return D["outlines"][k]


def near(rad, centre=(0, 0)):
    return [i for i in range(len(HPOLY)) if np.linalg.norm(HCEN[i] - centre) < rad]


def hat_rings(n):
    """{hat: ring index} for rings 0..n around the central hat (shared edges; see prep.py)."""
    return {i: int(r) for i, r in enumerate(RING) if 0 <= r <= n}


class EinsteinTile(BaseScene):
    def construct(self):
        self.init_stage()
        self.cull()
        self.times()
        self.build_under3d()
        self.build_myth()
        self.build_messy()
        self.build_problem()
        self.build_wang()
        self.build_shrink()
        self.build_einstein()
        self.build_smith()
        self.build_kaplan()
        self.build_floor()
        self.build_glove()
        self.build_family()
        self.build_tile11()
        self.camera_plan()
        self.run_to(END - 0.02)
        self.finish_stage()

    # ---------------- helpers ----------------
    def cull(self):
        """Pixel-identical speed-up: the camera skips VMobjects that are fully transparent (every floor waits in
        the scene at opacity 0 until its cue) or wholly outside the frame, and images faded to 0."""
        cam = self.camera
        dv, di = cam.display_vectorized, cam.display_image_mobject

        def shown(vm):
            if np.any(vm.get_fill_opacities() > 0):
                return True
            for bg in (False, True):
                if vm.get_stroke_width(background=bg) > 0 and np.any(vm.get_stroke_opacities(background=bg) > 0):
                    return True
            return False

        def on_frame(vm):
            pts = vm.points
            if len(pts) == 0:
                return False
            lo, hi = pts.min(0), pts.max(0)
            c = cam.frame_center
            hw, hh = cam.frame_width * 0.6 + 0.4, cam.frame_height * 0.6 + 0.4
            return hi[0] > c[0] - hw and lo[0] < c[0] + hw and hi[1] > c[1] - hh and lo[1] < c[1] + hh

        def display_vectorized(vm, ctx):
            if shown(vm) and on_frame(vm):
                dv(vm, ctx)
            return cam

        def display_image_mobject(im, pixel_array):
            if getattr(im, "et_alpha", 1.0) > 0:
                di(im, pixel_array)
        cam.display_vectorized = display_vectorized
        cam.display_image_mobject = display_image_mobject

    def zr(self, fn, z=10):
        return redraw(lambda: fn().set_z_index(z))

    def times(self):
        ids = [p["id"] for p in NARR["phrases"]]
        self.S = {}
        for a, b in zip(ids, ids[1:] + [None]):
            self.S[a] = (PH[a], PH[b] if b else END)

    def shifted(self, mob, fn):
        """Move mob by the clock: fn(t) -> offset (np 3-vector); cheap (shifts by the change only)."""
        last = [np.zeros(3)]

        def upd(m):
            o = fn(self.t())
            d = o - last[0]
            if np.any(np.abs(d) > 1e-6):
                m.shift(d)
                last[0] = o
        mob.add_updater(upd)
        return mob

    def label(self, s, pos, t_in, t_out, size=22, color=DIM, font=LAB, z=20, pin=False):
        m = txt(s, size, color, font).move_to(pos).set_z_index(z)
        if pin:
            self.pin(m)
        return self.win(m, t_in, t_out)

    def title_card(self, s, pos, t_in, t_out, color=INK, size=26, font=WORD):
        """A pinned title on a soft card (titles over a busy floor stay readable)."""
        c = self.card(txt(s, size, color, font), pad=(0.6, 0.28)).move_to(pos).set_z_index(30)
        self.pin(c)
        return self.win(c, t_in, t_out)

    def name_card(self, line1, line2, pos, t_in, t_out):
        a = txt(line1, 30, INK, WORD)
        b = txt(line2, 19, DIM, LAB)
        g = VGroup(a, b).arrange(DOWN, buff=0.12)
        c = self.card(g, pad=(0.7, 0.36)).move_to(pos).set_z_index(30)
        self.pin(c)
        return self.win(c, t_in, t_out)

    def alpha(self, t_in, t_out, fade=0.35):
        t = self.t()
        a = ease((t - t_in) / fade)
        if t_out is not None:
            a = min(a, ease((t_out - t) / fade))
        return a

    def rwin(self, fn, t_in, t_out, z=10, fade=0.35):
        """A clock-gated redraw: fn() is only built inside [t_in, t_out], its parts faded by their own opacity
        (win() can't fade a redraw: its children are new every frame)."""
        def g():
            a = self.alpha(t_in, t_out, fade)
            if a <= 0.002:
                return VGroup()
            m = fn()
            if a < 0.998:
                for sm in m.get_family():
                    if isinstance(sm, VMobject):
                        sm.set_fill(opacity=sm.get_fill_opacity() * a, family=False)
                        sm.set_stroke(opacity=sm.get_stroke_opacity() * a, family=False)
            return m
        m = self.zr(g, z)
        self.add(m)
        return m

    def iwin(self, mob, t_in, t_out, fade=0.35):
        """win() for groups holding ImageMobjects (win() fades VMobjects only)."""
        imgs = [m for m in mob.get_family() if isinstance(m, ImageMobject)]
        vm = [m for m in mob.get_family() if isinstance(m, VMobject)]
        base = [(m.get_fill_opacity(), m.get_stroke_opacity()) for m in vm]
        last = [None]

        def upd(m):
            a = round(self.alpha(t_in, t_out, fade), 3)
            if a != last[0]:
                last[0] = a
                for im in imgs:
                    im.set_opacity(a)
                    im.et_alpha = a
                for sm, (f, s_) in zip(vm, base):
                    sm.set_fill(opacity=f * a, family=False)
                    sm.set_stroke(opacity=s_ * a, family=False)
        mob.add_updater(upd)
        upd(mob)
        self.add(mob)
        return mob

    def tracing(self, polys, cx, cy, hw, hh, t_in, t_out, offset_fn, bad_fn=None, z=40):
        """The tracing sheet: vellum over a patch with its tiles traced in amber; slides by offset_fn(t).
        bad_fn(t) in 0..1 tints the traced lines rose (no match)."""
        traced = [P for P in polys if inside_rect(P, cx, cy, hw - 0.05, hh - 0.05)]
        sheet = RoundedRectangle(corner_radius=0.08, width=2 * hw, height=2 * hh, fill_color=VELLUM, fill_opacity=0.42,
                                 stroke_color=DIM, stroke_width=1.6).move_to(V(cx, cy))
        pins = VGroup(*[Circle(radius=0.045, fill_color=AMBER, fill_opacity=1, stroke_width=0).move_to(
            V(cx + sx * (hw - 0.14), cy + sy * (hh - 0.14))) for sx in (-1, 1) for sy in (-1, 1)])
        lines = polys_mob(traced, None, 0, stroke=AMBER, sw=2.6, sop=1.0)
        g = VGroup(shadow(sheet, (0.04, -0.07), 0.1, 0.18), sheet, lines, pins).set_z_index(z)
        if bad_fn is not None:
            last = [None]

            def tint(m):
                b = round(bad_fn(self.t()), 2)
                if b != last[0]:
                    last[0] = b
                    lines.set_stroke(mix(AMBER, ROSE, b))
            lines.add_updater(tint)
        self.shifted(g, offset_fn)
        return self.win(g, t_in, t_out)

    def counter(self, pos, t_in, t_out, value_fn, size=96, color=INK, sub=None, z=30, pin=True):
        def fn():
            v = value_fn(self.t())
            g = VGroup(glyphs(f"{int(round(v)):,}", size, color, WORD))
            if sub:
                g.add(glyphs(sub, 22, DIM, LAB).next_to(g[0], DOWN, buff=0.16))
            g.move_to(pos)
            return self.screen(g) if pin else g
        return self.rwin(fn, t_in, t_out, z)

    # ---------------- under the 3D hook: a calm hat floor (seen only through the dissolve) -------------
    def build_under3d(self):
        t1 = self.S["myth"][0] + 0.6
        # the 3D glide dissolves straight onto bare paper and the first panel (a top-down floor under it read as clutter)
        f = self.S["flipped"]
        self.under_flip = (f[0] - 0.6, f[1] + 0.6)
        # the ending is 3D to the last frame (spectre -> finale meet there): the paper stays bare under it
        sp = self.S["spectre"]
        self.spectre_3d = w("spectre", "posted")

    # ---------------- MYTH: squares, hexagons, bricks; the tracing finds the repeat ----------------------
    def build_myth(self):
        t0, t1 = self.S["myth"][0] - 0.6, self.S["messy"][0] + 0.9
        X = [-4.5, 0.0, 4.5]
        hw, hh = 2.0, 2.25
        self.panel = {}
        floors = [
            ("SQUARES", [P * 0.55 for P in G.square_floor(10, 10)], w("myth", "Squares"), IVORY),
            ("HEXAGONS", [P for P in G.hex_floor(6, 6, 0.33)], w("myth", "Hexagons"), SAND),
            ("BRICKS", [P for P in G.brick_floor(14, 7, 0.62, 0.31)], w("myth", "Bricks"), TERRA),
        ]
        for k, (name, polys, tk, col) in enumerate(floors):
            cx = X[k]
            sel = [P + [cx, 0.0] for P in polys if inside_rect(P + [cx, 0.0], cx, 0.0, hw, hh)]
            board = RoundedRectangle(corner_radius=0.12, width=2 * hw + 0.3, height=2 * hh + 0.3,
                                     fill_color=mix(BG, INK, 0.06), fill_opacity=1, stroke_width=0).move_to(V(cx, 0.0))
            g = VGroup(shadow(board, (0.05, -0.09), 0.14, 0.28), board, tiles_mob(sel, [col] * len(sel), sw=1.4))
            tin = t0 if k == 0 else tk - 0.35
            tout = t1 if k == 2 else self.S["messy"][0] + 0.4
            self.win(g.set_z_index(2), tin, tout)
            self.label(name, V(cx, 2.78), tin + 0.2, tout if k == 1 else w("myth", "Trace") - 0.2, 22, DIM)  # captions own the bottom
            self.panel[name] = (sel, cx)
        # the tracing over the hexagons: slides, misses, then lands exactly two hexagons along
        sel, cx = self.panel["HEXAGONS"]
        per = math.sqrt(3) * 0.33
        a, b = w("myth", "slide"), w("myth", "exactly")
        self.myth_trace = (w("myth", "Trace"), a, b)

        def off(t):
            u = sm((t - a) / (b - a))
            wob = 0.18 * math.sin(math.pi * u) * math.sin(5 * math.pi * u)
            return V(2 * per * u + wob, 0)
        bad = lambda t: 0.85 * gate(t, a + 0.2, a + 0.5, b - 0.5, b - 0.15)
        self.tracing(sel, cx - per, 0.4, 0.95, 0.8, w("myth", "Trace") - 0.2, self.S["messy"][0] + 0.3, off, bad)
        # the match: an amber flare where the sheet lands
        self.hit_soft(b + 0.1, V(cx + per, 0.4))
        tick = txt("✓", 54, AMBER, LAB).move_to(V(cx + per + 1.2, 1.5)).set_z_index(45)
        self.win(tick, b + 0.15, self.S["messy"][0] + 0.3)
        # "the whole floor lines up with itself": a ghost of the whole board slides one step onto itself
        g0 = w("myth", "whole")
        ghost = polys_mob(sel, None, 0, stroke=AMBER, sw=1.6, sop=0.75).set_z_index(35)
        self.shifted(ghost, lambda t: V(-per * (1 - sm((t - g0) / 1.4)), 0))
        self.win(ghost, g0 - 0.1, self.S["messy"][0] + 0.3)

    def hit_soft(self, t, at, color=AMBER, power=0.55):
        self.hit(t, at=at, color=color, power=power, sparks=False, flash=False, punch=False)

    # ---------------- MESSY: bricks shuffled by choice, then neat again; the question ----------------------
    def build_messy(self):
        t0, t1 = self.S["messy"][0], self.S["problem"][0] + 0.6
        rng = np.random.default_rng(7)
        nrows, bw, bh = 15, 1.1, 0.55
        rand = rng.uniform(0, bw, nrows)
        a, b = w("messy", "Shift"), w("messy", "random") + 0.6
        back0 = w("messy", "same")
        back1 = back0 + 1.6
        q = w("messy", "harder")
        rows = []
        for r in range(nrows):
            y = (r - nrows / 2) * bh + 0.3
            polys = [np.array([[x, y], [x + bw, y], [x + bw, y + bh], [x, y + bh]]) for x in
                     np.arange(-9.5, 9.6, bw) + (r % 2) * bw / 2]
            m = tiles_mob(polys, [TERRA if (r * 7 + k) % 5 else mix(TERRA, SAND, 0.5) for k in range(len(polys))],
                          sw=1.6, shadow_op=0.1).set_z_index(3)
            d = rand[r] - (r % 2) * bw / 2

            def off(t, d=d, r=r):
                k = sm((t - a - 0.06 * r) / 1.1) - sm((t - back0 - 0.05 * r) / 1.3)
                return V(d * k, 0)
            self.shifted(m, off)
            rows.append(self.win(m, t0 - 0.2, t1))
        # the tracing tries the messy wall: it never matches
        c, d_ = w("messy", "won't"), w("messy", "choice")
        polys0 = [np.array([[x, y], [x + bw, y], [x + bw, y + bh], [x, y + bh]]) + [rand[r] - 0, 0]
                  for r in range(nrows) for y in [(r - nrows / 2) * bh + 0.3] for x in np.arange(-9.5, 9.6, bw)]
        self.tracing(polys0, -1.4, 0.55, 1.5, 0.85, c - 0.3, d_ + 0.2,
                     lambda t: V(1.1 * 1.0 * sm((t - c) / (d_ - c)) * 2.2, 0),
                     lambda t: 0.9 * sm((t - c - 0.4) / 0.5))
        self.label("YOUR CHOICE", V(0, 2.95), d_ - 0.2, back1 + 0.6, 26, INK, WORD, pin=True)
        # the wall dims; one unknown tile asks the question
        dim = Rectangle(width=40, height=30, fill_color=BG, fill_opacity=0.82, stroke_width=0).set_z_index(8)
        self.win(dim, q, t1)
        hatP = HT.poly(HT.IDENT)
        hatP = (hatP - hatP.mean(0)) * 0.95
        sil = poly_fill(hatP, mix(BG, INK, 0.1), 1.0, stroke=DIM, wdt=2.5)
        qm = txt("?", 80, AMBER, WORD).move_to(V(0, 0.05))
        g = VGroup(shadow(sil, (0.05, -0.09), 0.14, 0.25), sil, qm).move_to(V(0, 0.4)).set_z_index(12)
        self.win(g, w("messy", "shape") - 0.3, t1)
        self.q_tile = g

    # ---------------- PROBLEM: a handful of ways to meet neighbours; the naive copy-forever -------------
    def build_problem(self):
        t0, t1 = self.S["problem"][0], self.S["wang"][0] + 0.45
        # the real neighbours of the central hat, shown big, one by one
        sc = 6.0
        ring = self.rings1 = hat_rings(1)
        nbrs = [i for i, r in ring.items() if r == 1]
        nbrs.sort(key=lambda i: math.atan2(HCEN[i][1], HCEN[i][0]))
        cen = poly_fill(HPOLY[I0] * sc, IVORY, 1.0, stroke=GROUT, wdt=2.2)
        cg = VGroup(shadow(cen, (0.05, -0.09), 0.14, 0.3), cen).shift(V(0, 0.35)).set_z_index(14)
        self.win(cg, t0 + 0.1, t1)
        a, b = w("problem", "meet"), w("problem", "ways") + 0.4
        for k, i in enumerate(nbrs):
            col = MIRROR if HREF[i] else SAND
            m = poly_fill(HPOLY[i] * sc, col, 0.9, stroke=GROUT, wdt=1.8).shift(V(0, 0.35)).set_z_index(13)
            tk = a + (b - a) * k / max(1, len(nbrs) - 1)
            self.win(m, tk, t1, fade=0.25)
        # "surely some arrangement comes round again": the patch gets copied (dashed ghosts) across the table
        r0, r1 = w("problem", "surely"), w("problem", "forever")
        patch = [HPOLY[I0] * sc] + [HPOLY[i] * sc for i in nbrs]
        hull = np.vstack(patch)
        span = np.ptp(hull, 0)
        k = 0
        for gx in range(-2, 3):
            for gy in range(-2, 3):
                if gx == 0 and gy == 0:
                    continue
                v = np.array([gx * span[0] * 0.98 + gy * span[0] * 0.49, gy * span[1] * 0.86])
                if abs(v[0]) > 9 or abs(v[1]) > 5.5:
                    continue
                gm = DashedVMobject(poly_line(np.vstack(patch[:1]) + v + [0, 0.35], AMBER, 3.6, 1.0),
                                    num_dashes=26).set_z_index(11)
                ring_m = polys_mob([P + v + [0, 0.35] for P in patch[1:]], None, 0, stroke=AMBER, sw=2.4, sop=0.8)
                g = VGroup(gm, ring_m).set_z_index(11)
                dist = np.linalg.norm(v)
                self.win(g, r0 + 0.25 * dist / 3 + (r1 - r0) * 0.15 * (dist > 5), t1, fade=0.4)
                k += 1
        self.problem_hit = w("problem", "impossible")

    # ---------------- WANG: coloured squares; the guess; 20,426 tiles -----------------------------------
    def build_wang(self):
        t0, t1 = self.S["wang"][0], self.S["shrink"][0] + 0.5
        cols = [AMBER, ICE, mix(SAND, INK, 0.12)]
        s = 0.82
        nx, ny = 7, 4
        tiles = G.wang_patch(nx, ny, 3, period=(2, 2), seed=5)
        ox, oy = -nx * s / 2, -ny * s / 2 + 0.55
        a = t0 + 0.7
        groups = []
        for (i, j), (n, e, so, we) in tiles:
            x, y = ox + i * s, oy + j * s
            c = np.array([x + s / 2, y + s / 2])
            corners = [np.array([x, y + s]), np.array([x + s, y + s]), np.array([x + s, y]), np.array([x, y])]
            tris = [(corners[0], corners[1], n), (corners[1], corners[2], e), (corners[2], corners[3], so),
                    (corners[3], corners[0], we)]
            g = VGroup(*[poly_fill(np.array([p, q, c]), mix(cols[ci], IVORY, 0.25), 1.0, stroke=GROUT, wdt=0.8)
                         for p, q, ci in tris])
            g.add(poly_line(np.array(corners), INK, 1.6))
            g.set_z_index(10)
            tk = a + 0.11 * (i + j * nx)
            self.win(g, tk, w("wang", "catch"), fade=0.3)
            groups.append(g)
        self.label("HAO WANG, 1961", V(0, 2.95), t0 + 0.4, w("wang", "student") - 0.2, 24, INK, WORD, pin=True)
        # the guess: the tracing finds a repeat on these tiles
        polys = [np.array([[ox + i * s, oy + j * s], [ox + (i + 1) * s, oy + j * s], [ox + (i + 1) * s, oy + (j + 1) * s],
                           [ox + i * s, oy + (j + 1) * s]]) for (i, j), _ in tiles]
        g0, g1 = w("wang", "guess"), w("wang", "repeating") + 0.3
        self.tracing(polys, ox + 2 * s, oy + 2 * s, s * 1.0, s * 1.0, g0, w("wang", "Five") + 0.2,
                     lambda t: V(2 * s * sm((t - g0 - 0.6) / (g1 - g0 - 0.6)), 0))
        self.wang_hit = w("wang", "wrong")
        self.label("ROBERT BERGER, 1966", V(0, 2.95), w("wang", "student"), w("wang", "different") + 0.6, 24, INK,
                   WORD, pin=True)
        # 20,426 different tiles: a mosaic image, every tile its own colouring
        m0 = w("wang", "needed") - 0.2
        N = 20426
        ncol = 148
        nrow = -(-N // ncol)
        px = 6
        rng = np.random.default_rng(11)
        img = np.zeros((nrow * px, ncol * px, 4), np.uint8)
        pal = np.array([ManimColor(mix(c, IVORY, 0.2)).to_rgb() for c in cols + [mix(ROSE, IVORY, 0.3), LIME]]) * 255
        yy, xx = np.mgrid[0:px, 0:px] + 0.5
        tri = np.where(yy < xx, np.where(yy < px - xx, 0, 1), np.where(yy < px - xx, 3, 2))
        for k in range(N):
            r, c = divmod(k, ncol)
            cc = rng.integers(0, len(pal), 4)
            block = pal[cc[tri]]
            img[r * px:(r + 1) * px, c * px:(c + 1) * px, :3] = block
            img[r * px:(r + 1) * px, c * px:(c + 1) * px, 3] = 255
            img[r * px, c * px:(c + 1) * px, :3] = 60
            img[r * px:(r + 1) * px, c * px, :3] = 60
        im = ImageMobject(img).set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
        im.height = 5.2
        im.move_to(V(0, 0.15)).set_z_index(9)
        self.iwin(im, m0, self.S["shrink"][0] + 1.6)
        self.mosaic = im
        self.counter(V(4.9, 1.7), m0 - 0.1, self.S["shrink"][0] + 1.5,
                     lambda t: 1 + (N - 1) * sm((t - m0) / 2.4) ** 1.6, 110, AMBER, "DIFFERENT TILES")
        self.label("ILLUSTRATION: THE REAL SET, NOT ITS COLOURS", V(-4.3, -2.68), m0 + 0.6, self.S["shrink"][0] + 1.2,
                   15, DIM)

    # ---------------- SHRINK: 6, then Penrose's two; quasicrystals --------------------------------------
    def build_shrink(self):
        t0, t1 = self.S["shrink"][0], self.S["einstein"][0] + 6.0
        six = w("shrink", "Six")
        p2 = w("shrink", "two")
        # counter keeps going down from 20,426
        self.counter(V(4.9, 1.7), t0 + 1.5, p2 - 0.1,
                     lambda t: 20426 - (20426 - 6) * sm((t - t0 - 1.0) / max(0.6, six - t0 - 0.6)) ** 0.5,
                     110, AMBER, "TILES")
        self.label("1971", V(4.9, 0.55), six, p2 - 0.1, 28, INK, WORD, pin=True)
        sq = VGroup(*[RoundedRectangle(corner_radius=0.08, width=1.25, height=1.25, fill_color=mix(SAND, IVORY, 0.4),
                                       fill_opacity=1, stroke_color=GROUT, stroke_width=2.2) for _ in range(6)]).arrange(RIGHT, buff=0.3)
        sq.move_to(V(-1.7, 0.4)).set_z_index(10)
        self.win(VGroup(*[VGroup(shadow(m, (0.03, -0.06), 0.1, 0.2), m) for m in sq]).set_z_index(10), six - 0.2,
                 p2 - 0.1)
        # Penrose: the two shapes, then their tiling growing out of a sun
        tiles = [(k, P * (10.2 / 4.4)) for k, P in D["penrose"]]   # radius 10.2: fills every frame here
        kite = next(P for k, P in tiles if k == 0)
        dart = next(P for k, P in tiles if k == 1)

        def show(P, pos, col):
            ax = P[2] - P[0]
            a = math.pi / 2 - math.atan2(ax[1], ax[0])
            R_ = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
            P = (P - P.mean(0)) @ R_.T
            P = P * (2.6 / np.ptp(P, 0).max())
            m = poly_fill(P, col, 1.0, stroke=GROUT, wdt=2.0)
            return VGroup(shadow(m, (0.04, -0.08), 0.12, 0.25), m).move_to(pos).set_z_index(15)
        k0 = w("shrink", "kite")
        self.win(show(kite, V(-3.2, 0.6), IVORY), p2 - 0.1, k0 + 2.6)
        self.win(show(dart, V(-0.6, 0.6), AMBER), p2 + 0.15, k0 + 2.6)
        self.label("KITE", V(-3.2, -1.3), k0, k0 + 2.6, 20, DIM)
        self.label("DART", V(-0.6, -1.3), w("shrink", "dart"), k0 + 2.6, 20, DIM)
        self.counter(V(4.9, 1.7), p2 - 0.1, k0 + 2.6, lambda t: 2, 110, AMBER, "TILES")
        self.label("ROGER PENROSE, 1970s", V(0, 2.95), p2 - 0.3, k0 + 2.6, 24, INK, WORD, pin=True)
        g0 = k0 + 1.8
        polys = [P for _, P in tiles]
        fills = [IVORY if k == 0 else mix(AMBER, IVORY, 0.25) for k, _ in tiles]
        keep = [i for i, P in enumerate(polys) if np.all(np.abs(P[:, 0]) < 11.5) and np.all(np.abs(P[:, 1]) < 7.0)]
        polys = [polys[i] for i in keep]
        fills = [fills[i] for i in keep]
        for kb, m in bands(polys, fills, np.zeros(2), 14, 13.0, sw=1.1, shadow_op=0.1):
            self.win(m.set_z_index(5), g0 + 0.22 * kb, t1, fade=0.45)
        # quasicrystals: the computed X-ray pattern of this very tiling
        q0 = w("shrink", "metal")
        I = D["diffraction"]
        n_ = I.shape[0]
        yy_, xx_ = np.mgrid[-1:1:n_ * 1j, -1:1:n_ * 1j]
        I = I.copy()
        I[np.hypot(xx_, yy_) < 0.04] = 0            # the central (undiffracted) beam
        I = np.log1p(I / I.max() * 1e4) / np.log1p(1e4)
        I = np.clip((I - 0.25) / 0.75, 0, 1) ** 0.75
        ink = np.array(ManimColor(mix(INK, ICE, 0.25)).to_rgb())
        hot = np.array(ManimColor("#FFF3D6").to_rgb())
        yy, xx = np.mgrid[-1:1:361j, -1:1:361j]
        disc = (xx ** 2 + yy ** 2) < 1
        rgb = ink[None, None] * (1 - I[..., None]) + hot[None, None] * I[..., None]
        rgba = np.dstack([rgb * 255, disc * 255]).astype(np.uint8)
        im = ImageMobject(rgba)
        im.height = 4.0
        ring = Circle(radius=2.0, stroke_color=INK, stroke_width=3, fill_opacity=0)
        dg = Group(Circle(radius=2.07, fill_color=INK, fill_opacity=0.2, stroke_width=0).shift(V(0.05, -0.08)), im,
                   ring).move_to(V(3.9, 0.55)).set_z_index(25)
        q1 = self.S["einstein"][0] + 0.4
        self.iwin(dg, q0 - 0.2, q1)
        xl = self.card(txt("X-RAY PATTERN OF THIS TILING (COMPUTED)", 15, INK, LAB), pad=(0.4, 0.2))
        self.win(xl.move_to(V(3.9, -1.85)).set_z_index(26), q0 + 0.6, q1)
        nb = w("shrink", "Quasicrystals")
        qt = self.card(VGroup(txt("QUASICRYSTALS", 34, INK, WORD),
                              txt("SHECHTMAN · 8 APRIL 1982 · NOBEL PRIZE IN CHEMISTRY 2011", 15, DIM, LAB))
                       .arrange(DOWN, buff=0.14), pad=(0.6, 0.3)).move_to(V(3.9, 3.3)).set_z_index(26)
        self.win(qt, nb - 0.1, q1)
        self.penrose_end = t1

    # ---------------- EINSTEIN: one stone ----------------------------------------------------------------
    def build_einstein(self):
        t0, t1 = self.S["einstein"][0], self.S["smith"][0] + 0.45
        dim = Rectangle(width=40, height=30, fill_color=BG, fill_opacity=0.8, stroke_width=0).set_z_index(18)
        self.win(dim, t0 + 0.2, t1, fade=0.6)
        one = w("einstein", "one")
        self.counter(V(0, 1.2), t0 + 0.3, w("einstein", "called") + 0.2,
                     lambda t: 2 - sm((t - one + 0.2) / 0.6), 150, AMBER, "TILES?")
        word = txt("einstein", 140, INK, WORD, slant=ITALIC).move_to(V(0, 1.0)).set_z_index(30)
        self.win(word, w("einstein", "einstein") - 0.2, w("einstein", "decades") - 0.2)
        e1, e2 = w("einstein", "ein"), w("einstein", "stone")
        g = VGroup(txt("ein Stein", 60, AMBER, WORD), txt("=", 52, DIM, WORD), txt("one stone", 60, INK, WORD)) \
            .arrange(RIGHT, buff=0.4).move_to(V(0, -0.75)).set_z_index(30)
        self.win(g[0], e1 - 0.2, w("einstein", "decades") - 0.2)
        self.win(g[1:], e2 - 0.4, w("einstein", "decades") - 0.2)
        # for decades: the pair (kite + dart) beside an empty slot
        d0 = w("einstein", "decades")
        tiles = G.penrose_tiles(3, scale=1.0)
        kite = next(P for k, P in tiles if k == 0)
        dart = next(P for k, P in tiles if k == 1)
        for P, x, col in ((kite, -3.3, IVORY), (dart, -0.9, AMBER)):
            P = (P - P.mean(0)) / np.ptp(P, 0).max() * 2.2
            m = poly_fill(P, col, 1.0, stroke=GROUT, wdt=2)
            self.win(VGroup(shadow(m, (0.04, -0.08), 0.12, 0.25), m).move_to(V(x, 0.5)).set_z_index(30), d0 - 0.2, t1)
        slot = DashedVMobject(RoundedRectangle(corner_radius=0.15, width=2.5, height=2.5, stroke_color=DIM,
                                               stroke_width=2.5), num_dashes=34).move_to(V(2.6, 0.5)).set_z_index(30)
        self.win(VGroup(slot, txt("1 ?", 60, AMBER, WORD).move_to(V(2.6, 0.5))).set_z_index(30), d0 + 0.3, t1)
        self.label("TWO TILES", V(-2.1, -1.35), d0 + 0.6, t1, 20, DIM)
        self.label("ONE TILE?", V(2.6, -1.35), d0 + 0.9, t1, 20, DIM)

    # ---------------- SMITH: eight kites, the hat, copy after copy -------------------------------------
    def build_smith(self):
        t0, t1 = self.S["smith"][0], self.S["kaplan"][0] + 1.0
        self.name_card("David Smith", "YORKSHIRE, ENGLAND · NOVEMBER 2022", V(0, 2.85), t0 + 0.5, w("smith", "eight") - 0.3)
        sc = 5.0
        # the kite grid (Laves [3.4.6.4]) faintly over the table, aligned with the central hat
        T0 = HT_T[I0]
        Mx = lambda p: (np.array(HT.tpt(T0, p)) * HS - C0) * sc
        segs = []
        for i in range(-16, 17):
            for j in range(-16 - abs(i), 17 + abs(i)):
                c = np.array([3 * i, math.sqrt(3) * i + 2 * math.sqrt(3) * j])
                if np.linalg.norm(c) > 46:
                    continue
                vs = [c + 2 * np.array([math.cos(k * math.pi / 3), math.sin(k * math.pi / 3)]) for k in range(6)]
                ms = [c + math.sqrt(3) * np.array([math.cos(math.pi / 6 + k * math.pi / 3),
                                                   math.sin(math.pi / 6 + k * math.pi / 3)]) for k in range(6)]
                for k in range(6):
                    segs.append((Mx(vs[k]), Mx(vs[(k + 1) % 6])))
                    segs.append((Mx(c), Mx(ms[k])))
        a = np.array([np.r_[p, 0] for p, _ in segs])
        b = np.array([np.r_[q, 0] for _, q in segs])
        grid = segments(a, b, stroke_color=AXIS, stroke_width=1.4, stroke_opacity=0.85).set_z_index(6)
        self.win(grid, t0 + 0.9, w("smith", "copy") + 1.0, fade=1.2)   # his puzzle program's grid, from the start
        # the 8 kites light up one by one, then the hat's outline
        grid8 = []
        for i in range(-5, 6):
            for j in range(-6, 7):
                c = np.array([3 * i, math.sqrt(3) * i + 2 * math.sqrt(3) * j])
                for k in range(6):
                    v = c + 2 * np.array([math.cos(k * math.pi / 3), math.sin(k * math.pi / 3)])
                    m1 = c + math.sqrt(3) * np.array([math.cos(-math.pi / 6 + k * math.pi / 3),
                                                      math.sin(-math.pi / 6 + k * math.pi / 3)])
                    m2 = c + math.sqrt(3) * np.array([math.cos(math.pi / 6 + k * math.pi / 3),
                                                      math.sin(math.pi / 6 + k * math.pi / 3)])
                    grid8.append(np.array([c, m1, v, m2]))
        H0 = np.array(HT.HAT)
        mine = []
        for K in grid8:
            p = K.mean(0)
            x, y = p
            inside = False
            for q in range(13):
                (x1, y1), (x2, y2) = H0[q], H0[(q + 1) % 13]
                if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                    inside = not inside
            if inside:
                mine.append(K)
        assert len(mine) == 8
        mine.sort(key=lambda K: (K.mean(0)[0], K.mean(0)[1]))
        # "trying shapes": other polykites light up on the grid and are dropped, before the hat
        key = lambda p: (round(p[0], 3), round(p[1], 3))
        edge_of = {}
        for n, K in enumerate(grid8):
            for q in range(4):
                edge_of.setdefault(tuple(sorted((key(K[q]), key(K[(q + 1) % 4])))), []).append(n)
        nbr = {n: set() for n in range(len(grid8))}
        for ns in edge_of.values():
            if len(ns) == 2:
                nbr[ns[0]].add(ns[1])
                nbr[ns[1]].add(ns[0])
        kc = [np.array(Mx(K.mean(0))) for K in grid8]
        rng = np.random.default_rng(3)
        tr0 = w("smith", "trying") - 0.4
        for n_, ((x, y), size) in enumerate(zip([(-4.0, 0.9), (3.9, -0.6), (-2.6, -1.4), (3.4, 1.4)], [5, 6, 4, 7])):
            got = [min(range(len(grid8)), key=lambda i: np.linalg.norm(kc[i] - [x, y]))]
            while len(got) < size:
                cand = sorted({j for i in got for j in nbr[i]} - set(got))
                got.append(cand[int(rng.integers(len(cand)))])
            P = [np.array([Mx(p) for p in grid8[i]]) for i in got]
            m = tiles_mob(P, [mix(SAND, IVORY, 0.3)] * len(P), sw=1.6, shadow_op=0.18, stroke=AMBER).set_z_index(11)
            ta = tr0 + 0.95 * n_
            self.win(m, ta, ta + 1.9, fade=0.3)
        k0, k1 = w("smith", "eight"), w("smith", "kites") + 0.5
        for n, K in enumerate(mine):
            P = np.array([Mx(p) for p in K])
            m = poly_fill(P, mix(AMBER, IVORY, 0.35), 1.0, stroke=AMBER, wdt=2.0).set_z_index(12)
            self.win(m, k0 + (k1 - k0) * n / 7, w("smith", "hat") + 0.6, fade=0.2)
        hatP = HPOLY[I0] * sc
        h0 = w("smith", "hat")
        hm = poly_fill(hatP, IVORY, 1.0, stroke=INK, wdt=3.0)
        self.win(VGroup(shadow(hm, (0.05, -0.1), 0.16, 0.3), hm).set_z_index(14), h0 - 0.3, t1)
        self.label("THE HAT", V(hatP[:, 0].mean(), hatP[:, 1].max() + 0.45), h0, w("smith", "copy") + 0.6, 24, INK, WORD)
        # copy after copy: the real tiling grows out ring by ring
        c0 = w("smith", "copy")
        ring = self.rings_s = hat_rings(10)
        for r in range(1, 11):
            ids = [i for i, rr in ring.items() if rr == r]
            m = tiles_mob([HPOLY[i] * sc for i in ids], [MIRROR if HREF[i] else IVORY for i in ids], sw=1.3,
                          shadow_op=0.12).set_z_index(13)
            self.win(m, c0 + 0.42 * r, t1, fade=0.3)
        # couldn't find a repeat: the tracing slides and fails
        f0, f1 = w("smith", "find"), w("smith", "stuck")
        ids = [i for i, rr in ring.items() if rr <= 10]
        self.tracing([HPOLY[i] * sc for i in ids], -1.2, 0.3, 1.6, 1.1, f0 - 0.2, f1 + 0.4,
                     lambda t: V(3.2 * sm((t - f0) / (f1 - f0)), 0.4 * sm((t - f0) / (f1 - f0))),
                     lambda t: 0.9 * sm((t - f0 - 0.3) / 0.5))
        self.smith_scale = sc

    # ---------------- KAPLAN: sixteen rings; the proof posted -------------------------------------------
    def build_kaplan(self):
        t0, t1 = self.S["kaplan"][0], self.S["clusters"][0] + 0.8
        self.name_card("Craig Kaplan", "COMPUTER SCIENTIST · UNIVERSITY OF WATERLOO, CANADA", V(0, 2.85), t0 + 0.3,
                       w("kaplan", "wrapped") + 0.6)
        r0 = w("kaplan", "wrapped")
        ring = hat_rings(16)
        self.ring16 = ring
        for r in range(0, 17):
            ids = [i for i, rr in ring.items() if rr == r]
            col = AMBER if r == 0 else (IVORY if r % 2 else SAND)
            m = tiles_mob([HPOLY[i] for i in ids], [MIRROR if HREF[i] and r else col for i in ids], sw=0.9,
                          shadow_op=0.08).set_z_index(16)
            self.win(m, (t0 + 0.6) if r == 0 else r0 + 0.2 * r, t1, fade=0.25)   # the hat waits under the name card
        self.counter(V(5.2, 1.6), r0, w("kaplan", "proof") + 0.4,
                     lambda t: min(16, max(0, (t - r0) / 0.2)), 100, AMBER, "RINGS")
        # beyond the rings, the rest of the floor (for the pull-back)
        rest = [i for i in range(len(HPOLY)) if i not in ring and np.linalg.norm(HCEN[i]) < 26]
        m = tiles_mob([HPOLY[i] for i in rest], [MIRROR if HREF[i] else IVORY for i in rest], sw=0.7, shadow_op=0.0)
        self.win(m.set_z_index(15), w("kaplan", "mile") - 1.0, t1)
        # the paper, posted 20 March 2023
        p0 = w("kaplan", "joined")
        title = txt("An aperiodic monotile", 46, INK, WORD)
        names = txt("David Smith · Joseph Samuel Myers · Craig S. Kaplan · Chaim Goodman-Strauss", 18, INK, LAB)
        when = txt("POSTED ONLINE · 20 MARCH 2023", 18, AMBER, LAB)
        lines = VGroup(*[Line(LEFT * 3.2, RIGHT * (3.2 - (k % 3) * 0.6), stroke_color=AXIS, stroke_width=3)
                         for k in range(5)]).arrange(DOWN, buff=0.18, aligned_edge=LEFT)
        body = VGroup(title, names, when, lines).arrange(DOWN, buff=0.28)
        page = self.card(body, pad=(1.0, 0.7), fill=IVORY).move_to(V(0, 0.35)).set_z_index(35)
        self.pin(page)
        self.win(page, p0 - 0.2, t1 + 0.2)

    # ---------------- CLUSTERS / SUPERS / PROOF / PAYOFF: one floor, one idea per picture ---------------
    def chain(self, i):
        """The level-0..3 cluster outlines around hat i (innermost first): [(type, poly)]."""
        out = []
        for k in range(4):
            out.append(next((lp for lp in super_outlines(k) if pt_in(lp[1], HCEN[i])), None))
        return out

    def build_floor(self):
        S = self.S
        t0, t1 = S["clusters"][0], S["flipped"][0] + 0.7
        shots = self.floor_shots = []
        ids = list(range(len(HPOLY)))
        polys = [HPOLY[i] for i in ids]
        base = tiles_mob(polys, [MIRROR if HREF[i] else IVORY for i in ids], sw=0.8, shadow_op=0.06)
        col_t = w("clusters", "loners") + 0.7                     # the colour spreads after the four are named
        self.win(base.set_z_index(4), t0 - 0.3, col_t + 2.0)
        # ---- CLUSTERS: close on four real clusters, each lifts out of the floor as it is named --------------
        ex = []
        for lab in "HPFT":
            cand = [i for i in ids if HTYPE[i] == lab]
            j = min(cand, key=lambda i: np.linalg.norm(HCEN[i]))
            mem = [i for i in ids if HPATH[i][:-1] == HPATH[j][:-1]]
            ex.append((lab, mem, np.vstack([HPOLY[i] for i in mem]).mean(0)))
        spot = np.mean([c for _, _, c in ex], axis=0)
        ZC = 3.0
        shots += [(t0 - 0.2, (0.0, 0.0), 1.35, 0.6), (w("clusters", "see") - 0.3, tuple(spot), ZC, 2.4)]
        # "how they sit together": the cluster outlines draw on round the close-up
        c_out = w("clusters", "Colour")
        # (each group's outline follows its own hats' edges: the paper's cluster shapes would cut through hats)
        ea_, eb_ = [], []
        for _, mem, _ in ex:                    # only the four example groups: outlining every group reads as a maze
            cnt = {}
            for i in mem:
                P = HPOLY[i]
                for q in range(len(P)):
                    a_, b_ = P[q], P[(q + 1) % len(P)]
                    k_ = tuple(sorted([(round(a_[0], 4), round(a_[1], 4)), (round(b_[0], 4), round(b_[1], 4))]))
                    cnt[k_] = cnt.get(k_, 0) + 1
            for (pa, pb), n_ in cnt.items():
                if n_ == 1:
                    ea_.append(V(*pa))
                    eb_.append(V(*pb))
        gl_ = segments(np.array(ea_), np.array(eb_), stroke_color=INK, stroke_width=3.2, stroke_opacity=0.9)
        self.win(gl_.set_z_index(20), c_out + 0.3, w("supers", "bigger") - 0.2, fade=0.6)
        names = {"H": ("CLUSTER OF 4", w("clusters", "four", 2) - 0.5), "P": ("PAIR", w("clusters", "kinds") - 0.2),
                 "F": ("PAIR", w("clusters", "pairs") - 0.1), "T": ("LONER", w("clusters", "loners") - 0.2)}
        settle = w("supers", "step")
        for lab, mem, c in ex:
            cap, tk = names[lab]
            col = CL_COL[lab]

            def lifted(mem=mem, c=c, col=col, tk=tk):
                u = sm((self.t() - tk) / 0.45) * (1 - sm((self.t() - settle) / 0.6))
                g = VGroup()
                for i in mem:
                    P = (HPOLY[i] - c) * (1 + 0.1 * u) + c + [0, 0.035 * u]
                    g.add(poly_fill(P + [0.02 + 0.03 * u, -0.03 - 0.045 * u], INK, 0.28 * u))
                for i in mem:
                    P = (HPOLY[i] - c) * (1 + 0.1 * u) + c + [0, 0.035 * u]
                    g.add(poly_fill(P, MIRROR if HREF[i] else mix(IVORY, col, sm((self.t() - tk) / 0.45)), 1.0,
                                    stroke=GROUT, wdt=1.6))
                return g
            self.rwin(lifted, tk - 0.05, settle + 0.7, 30)
            d = c - spot
            d = d / (np.linalg.norm(d) + 1e-9)
            lp = c + d * 0.62 + [0, 0.05]
            # set at full size, then scaled down: Pango's kerning breaks at tiny font sizes
            card = self.card(txt(cap, 24, INK, LAB).scale(1 / ZC), pad=(0.16, 0.09)).move_to(V(*lp)).set_z_index(35)
            self.win(card, tk + 0.15, settle + 0.3)
        # the colour spreads out from the close-up over the whole floor
        cc = [MIRROR if HREF[i] else CL_COL[HTYPE[i]] for i in ids]
        for kb, m in bands(polys, cc, spot, 12, 22, sw=0.8, shadow_op=0.0):
            self.win(m.set_z_index(5), col_t + 0.1 * kb, t1, fade=0.4)
        # the colour code stays on screen while the clusters grow
        xs = [-4.5, -1.5, 1.5, 4.5]
        for (lab, mem, c), x in zip(ex, xs):
            P = [(HPOLY[i] - c) * 2.0 for i in mem]
            m = tiles_mob(P, [MIRROR if HREF[i] else CL_COL[lab] for i in mem], sw=1.4, shadow_op=0.2)
            g = self.card(VGroup(m, txt(names[lab][0], 15, INK, LAB).next_to(m, RIGHT, buff=0.15)), pad=(0.4, 0.22))
            g.move_to(V(x, 3.2)).set_z_index(40)
            self.pin(g)
            self.win(g, settle + 0.1 + 0.12 * xs.index(x), w("supers", "each") - 0.2)
        # ---- SUPERS: one hat followed outward; each level's clusters in the same four colours ---------------
        J = min([i for i in ids if np.linalg.norm(HCEN[i]) < 2 and
                 [lp[0] if lp else None for lp in self.chain(i)][:3] == ["H", "H", "H"]],
                key=lambda i: np.linalg.norm(HCEN[i]))
        ch = self.chain(J)
        self.chainJ = ch
        scrim = Rectangle(width=80, height=50, fill_color=BG, fill_opacity=0.5, stroke_width=0).set_z_index(7)
        sc0 = w("supers", "bigger") - 0.4
        self.win(scrim, sc0, S["payoff"][0] + 0.6, fade=0.8)

        def patches(k, fop, sw):
            outs = [(lab, P) for lab, P in super_outlines(k) if np.linalg.norm(P.mean(0)) < 30]
            g = VGroup()
            for lab in "HPFT":
                ps = [P for l_, P in outs if l_ == lab]
                if ps:
                    g.add(polys_mob(ps, CL_COL[lab], fop, stroke=INK, sw=0, sop=0))
            g.add(polys_mob([P for _, P in outs], None, 0, stroke=INK, sw=sw, sop=0.9))
            return g
        ag = w("supers", "again")
        self.win(patches(1, 0.62, 2.4).set_z_index(8), sc0, ag + 0.9, fade=0.7)
        self.win(patches(2, 0.62, 3.4).set_z_index(9), ag - 0.1, S["proof"][0] + 0.8, fade=0.7)
        lv2 = [P for _, P in super_outlines(2) if np.linalg.norm(P.mean(0)) < 30]
        self.win(polys_mob(lv2, None, 0, stroke=INK, sw=2.6, sop=0.8).set_z_index(9), S["proof"][0] + 0.3, t1)
        self.supers_hit = w("supers", "bigger")
        # "each time about two and a half times wider": the followed hat's own clusters, in bold
        ea = w("supers", "each")
        for k in range(3):
            m = poly_line(ch[k][1], AMBER, 4 + 2 * k)
            self.win(m.set_z_index(12 + k), ea - 0.1 + 0.5 * k, S["proof"][0] + 0.3)
        hatJ = poly_fill(HPOLY[J], AMBER, 1.0, stroke=INK, wdt=1.4).set_z_index(15)
        self.win(hatJ, ea - 0.3, S["proof"][0] + 0.3)
        wl = self.card(txt("each step about 2.6× wider", 30, INK, WORD), pad=(0.6, 0.3)).move_to(V(0, 3.1))
        self.pin(wl.set_z_index(40))
        self.win(wl, ea + 0.3, S["proof"][0] + 0.2)
        nv = w("supers", "never")
        self.win(poly_line(ch[3][1], AMBER, 9).set_z_index(16), nv - 0.2, S["proof"][0] + 0.3)
        cJ = ch[0][1].mean(0)
        shots += [(settle - 0.1, tuple(ch[1][1].mean(0)), 1.5, 2.0),
                  (ag - 0.2, tuple(ch[2][1].mean(0)), 0.95, 2.2),
                  (ea - 0.3, tuple(ch[2][1].mean(0) + [0, 0.3]), 0.95, 1.0),
                  (nv - 0.4, tuple(ch[3][1].mean(0) + [0, 0.4]), 0.66, 2.4)]
        # ---- PROOF: a 10 m slide; a cluster wider than 10 m lands on its own copy ---------------------------
        big = ch[2][1]
        bigc = big.mean(0)
        L10 = 2.6
        top = big[:, 1].max()
        focus = (bigc[0] + L10 / 2, bigc[1] + 0.55)
        ZP = 1.05
        shots += [(S["proof"][0] + 0.2, focus, ZP, 2.2)]
        a0 = w("proof", "Suppose")
        arr = Arrow(V(bigc[0], top + 0.45), V(bigc[0] + L10, top + 0.45), buff=0, stroke_width=12, color=AMBER,
                    max_tip_length_to_length_ratio=0.16, max_stroke_width_to_length_ratio=12).set_z_index(42)
        lab10 = self.card(txt("10 m", 40, AMBER, WORD), pad=(0.34, 0.14)).next_to(arr, UP, buff=0.08).set_z_index(42)
        self.win(VGroup(arr, lab10), a0 + 0.5, S["payoff"][0] + 0.6)
        s0, s1 = w("proof", "Slide"), w("proof", "itself")
        gpol = [HPOLY[i] for i in ids if np.linalg.norm(HCEN[i] - np.array(focus)) < 6.5]
        ghost = polys_mob(gpol, None, 0, stroke=AMBER, sw=1.6, sop=0.85).set_z_index(30)
        self.shifted(ghost, lambda t: V(L10 * sm((t - s0) / (s1 - s0 + 0.4)), 0))
        self.win(ghost, s0 - 0.2, w("proof", "few") - 0.4)
        f0 = w("proof", "few")
        bm = VGroup(poly_fill(big + [0.05, -0.08], INK, 0.25), poly_fill(big, mix(SAND, IVORY, 0.2), 0.92, stroke=INK, wdt=6))
        self.win(bm.set_z_index(32), f0, S["payoff"][0] + 0.8)
        hb = poly_fill(HPOLY[J], AMBER, 1.0, stroke=INK, wdt=1.2).set_z_index(33)
        self.win(hb, f0 + 0.2, S["payoff"][0] + 0.8)
        o0 = w("proof", "land")
        cp = poly_fill(big, mix(AMBER, IVORY, 0.35), 0.75, stroke=AMBER, wdt=6).set_z_index(34)
        self.shifted(cp, lambda t: V(L10 * sm((t - o0) / 1.6), 0))
        self.win(cp, o0 - 0.2, S["payoff"][0] + 0.8)
        ov = w("proof", "overlapping")
        inter = Intersection(Polygon(*[V(*p) for p in big]), Polygon(*[V(*p) for p in big + [L10, 0]]))
        inter.set_fill(ROSE, 0.85).set_stroke(ROSE, 5).set_z_index(36)
        self.win(inter, ov - 0.15, S["payoff"][0] + 0.8, fade=0.2)
        oc = inter.get_center()
        stamp = self.card(txt("OVERLAP: IMPOSSIBLE", 34, ROSE, WORD), pad=(0.5, 0.24)).move_to(oc).set_z_index(44)
        self.win(stamp, w("proof", "Tiles") - 0.2, S["payoff"][0] + 0.8)
        self.proof_hit = (ov, oc)
        # ---- PAYOFF: no slide works; small patches recur; clusters inside clusters, forever ------------------
        n0 = w("payoff", "slide")
        shots += [(S["payoff"][0] + 0.3, (0.0, 0.3), 0.9, 1.6)]
        self.tracing(polys, 0, 0.3, 2.6, 1.6, n0 - 0.2, w("payoff", "Small") - 0.2,
                     lambda t: V(5.0 * sm((t - n0) / 3.2) - 2.6 * sm((t - n0 - 1.2) / 1.6), 0.7 * math.sin(2 * (t - n0))),
                     lambda t: 0.9 * sm((t - n0 - 0.2) / 0.4))
        sp = w("payoff", "Small")
        Hs = [i for i in ids if HREF[i]]
        ref = min(Hs, key=lambda i: np.linalg.norm(HCEN[i] - [-3, 0.5]))
        Tm = HT_T[ref]
        twin = [i for i in Hs if i != ref and abs(HT_T[i][0] - Tm[0]) < 1e-6 and abs(HT_T[i][1] - Tm[1]) < 1e-6
                and 3 < np.linalg.norm(HCEN[i] - HCEN[ref]) < 6.5]
        wh = w("payoff", "whole")
        if twin:
            j = min(twin, key=lambda i: abs(HCEN[i][1] - HCEN[ref][1]))
            for i in (ref, j):
                mem = [k for k in ids if HPATH[k][:-1] == HPATH[i][:-1]]
                m = polys_mob([HPOLY[k] for k in mem], mix(AMBER, IVORY, 0.25), 1.0, stroke=AMBER, sw=3)
                self.win(m.set_z_index(36), sp - 0.1, wh + 0.4)
            mid_ = (HCEN[ref] + HCEN[j]) / 2
            dd = np.linalg.norm(HCEN[j] - HCEN[ref])
            sl = self.card(txt("THE SAME PATCH", 30, INK, WORD), pad=(0.5, 0.26))
            self.win(sl.move_to(V(*mid_) + V(0, 1.5)).set_z_index(40), sp + 0.3, wh + 0.4)
            shots += [(sp - 0.4, (mid_[0], mid_[1] + 0.5), min(1.7, 11.0 / (dd + 2.5)), 1.2),
                      (wh - 0.2, (0.0, 0.3), 0.85, 1.4)]
        gh = polys_mob([HPOLY[i] for i in ids if np.linalg.norm(HCEN[i]) < 9], None, 0, stroke=ROSE, sw=1.8, sop=0.85)
        self.shifted(gh, lambda t: V(1.3 * math.sin(1.3 * (t - wh)), 0.9 * math.sin(0.9 * (t - wh))))
        self.win(gh.set_z_index(30), wh - 0.1, w("payoff", "proved") - 0.2)
        # the proof's picture: from one hat, out through its clusters, level after level
        tm, bu = w("payoff", "team"), w("payoff", "built")
        shots += [(tm - 0.3, tuple(cJ), 3.2, 1.8), (bu + 0.1, tuple(ch[3][1].mean(0) + [0, 0.5]), 0.66, 3.8)]
        self.win(poly_fill(HPOLY[J], AMBER, 1.0, stroke=INK, wdt=1.2).set_z_index(24), tm - 0.2, t1)
        for k in range(4):
            self.win(poly_line(ch[k][1], AMBER, 4 + 2 * k).set_z_index(20 + k), bu + 0.15 + 0.75 * k, t1, fade=0.4)
        il = self.card(txt("CLUSTERS INSIDE CLUSTERS, FOREVER", 30, INK, WORD), pad=(0.6, 0.3)).move_to(V(0, 3.0))
        self.pin(il.set_z_index(40))
        self.win(il, w("payoff", "Clusters") - 0.3, t1)

    # ---------------- GLOVE: a flipped card, two gloves, two moulds ------------------------------------
    def build_glove(self):
        t0, t1 = self.S["glove"][0] - 0.5, self.S["family"][0] + 0.45
        hatP = HT.poly(HT.IDENT)
        hatP = (hatP - hatP.mean(0)) / np.ptp(hatP, 0).max()
        # one beat per idea, centre stage: the card flips; two gloves; two moulds
        f0, gl0, m0 = w("glove", "Flip"), w("glove", "left") - 0.3, w("glove", "moulds") - 0.3

        def card():
            u = sm((self.t() - f0) / 1.0)
            sx = math.cos(math.pi * u)
            P = hatP * 3.4 * [sx if abs(sx) > 0.02 else 0.02, 1]
            col = IVORY if sx > 0 else mix(SAND, INK, 0.08)
            m = poly_fill(P, col, 1.0, stroke=GROUT, wdt=2.6)
            return VGroup(shadow(m, (0.06, -0.1), 0.14, 0.28), m).move_to(V(0, 0.45))
        self.rwin(card, t0, gl0, 12)
        self.label("ON CARD", V(0, -1.75), t0 + 0.2, gl0, 22, DIM)
        # gloves: left and right; the right one tries to sit on the left and can't
        glove = np.array([[0, 0], [1.3, 0], [1.35, 0.9], [1.55, 1.6], [1.4, 1.65], [1.2, 1.05], [1.1, 2.1], [0.92, 2.15],
                          [0.85, 1.15], [0.7, 2.35], [0.52, 2.35], [0.48, 1.15], [0.32, 2.2], [0.15, 2.15], [0.15, 1.0],
                          [-0.05, 1.7], [-0.25, 1.55], [-0.08, 0.6]]) * 1.45
        G0 = glove - glove.mean(0)
        L = poly_fill(G0, SAGE, 1.0, stroke=GROUT, wdt=2.4)
        Rg = poly_fill(G0 * [-1, 1], TERRA, 1.0, stroke=GROUT, wdt=2.4)
        gl = VGroup(shadow(L, (0.05, -0.08), 0.12, 0.25), L).move_to(V(-1.7, 0.45)).set_z_index(12)
        gr = VGroup(shadow(Rg, (0.05, -0.08), 0.12, 0.25), Rg).move_to(V(1.7, 0.45)).set_z_index(13)
        self.win(gl, gl0, m0)
        self.win(gr, w("glove", "right") - 0.3, m0)
        sa = w("glove", "Same")
        self.shifted(gr, lambda t: V(-3.4 * (sm((t - sa) / 0.9) - sm((t - sa - 1.6) / 0.8)), 0))
        self.label("LEFT", V(-1.7, -1.75), gl0 + 0.3, m0, 22, DIM)
        self.label("RIGHT", V(1.7, -1.75), w("glove", "right"), m0, 22, DIM)
        # two moulds for ceramic
        for k, (x, flip, cap) in enumerate(((-1.9, 1, "MOULD 1 · HAT"), (1.9, -1, "MOULD 2 · MIRROR HAT"))):
            tray = RoundedRectangle(corner_radius=0.16, width=3.2, height=3.2, fill_color=mix(TERRA, INK, 0.3),
                                    fill_opacity=1, stroke_width=0)
            cav = poly_fill(hatP * 2.5 * [flip, 1], mix(TERRA, INK, 0.55), 1.0, stroke=mix(TERRA, BG, 0.3), wdt=2.4)
            g = VGroup(shadow(tray, (0.05, -0.09), 0.14, 0.3), tray, cav).move_to(V(x, 0.45)).set_z_index(12)
            self.win(g, m0 + 0.5 * k, t1)
            self.label(cap, V(x, -1.6), m0 + 0.3 + 0.5 * k, t1, 18, INK)
        qn = w("glove", "never")
        self.label("?", V(4.6, 0.45), qn - 0.2, t1, 96, AMBER, WORD)

    # ---------------- FAMILY: the edge lengths slide; the turtle; Tile(1,1) ----------------------------
    def build_family(self):
        t0, t1 = self.S["family"][0], self.S["tile11"][0] + 0.45
        H0 = np.array(HT.HAT)
        E = [H0[(i + 1) % 13] - H0[i] for i in range(13)]

        def tile_ab(a, b):
            pts = [np.zeros(2)]
            kinds = []
            for e in E:
                n = np.linalg.norm(e)
                if abs(n - math.sqrt(3)) < 1e-6:
                    pts.append(pts[-1] + e / n * b)
                    kinds.append(1)
                elif abs(n - 2) < 1e-6:
                    for _ in range(2):
                        pts.append(pts[-1] + e / n * a)
                        kinds.append(0)
                else:
                    pts.append(pts[-1] + e / n * a)
                    kinds.append(0)
            P = np.array(pts[:-1])
            return P - P.mean(0), kinds

        # theta: hat 60 deg (a=1, b=sqrt3) -> turtle 30 deg -> Tile(1,1) 45 deg
        c0, tu, mid = w("family", "Change"), w("family", "turtle"), w("family", "middle")

        def theta(t):
            th = 60 - 30 * sm((t - c0) / 2.6)
            th = th + 15 * sm((t - mid) / 1.6)
            return math.radians(th)

        def shape():
            th = theta(self.t())
            a, b = math.cos(th), math.sin(th)
            s = 2.0 / math.sqrt(a * a + b * b * 0.6 + 0.3)
            P, kinds = tile_ab(a * s, b * s)
            P = P * 1.0
            m = poly_fill(P, IVORY, 1.0, stroke=GROUT, wdt=0)
            g = VGroup(shadow(m, (0.05, -0.09), 0.14, 0.28), m)
            n = len(P)
            eq = gate(self.t(), mid + 0.8, mid + 1.6, 1e9, 1e9 + 1)
            for i in range(n):
                col = mix(AMBER if kinds[i] == 0 else ICE, INK, eq)
                g.add(Line(V(*P[i]), V(*P[(i + 1) % n]), stroke_color=col, stroke_width=7))
            return g.move_to(V(-3.0, 0.3))
        self.rwin(shape, t0 - 0.4, t1, 12)
        e0 = w("family", "lengths")
        self.label("SHORT EDGES", V(-3.0, -2.0), e0 - 0.2, c0 + 0.4, 20, AMBER)
        self.label("LONG EDGES", V(-3.0, -2.4), e0 + 0.2, c0 + 0.4, 20, ICE)
        self.label("THE TURTLE, DECEMBER 2022", V(-3.0, 2.75), tu - 0.2, mid - 0.2, 26, INK, WORD)
        self.label("ALL EDGES EQUAL", V(-3.0, 2.75), mid + 0.9, t1, 26, INK, WORD)
        # the family strip: shapes across the dial, the periodic exceptions marked
        st = w("family", "Almost")
        for k, deg in enumerate([0, 15, 30, 45, 60, 75, 90]):
            a, b = math.cos(math.radians(deg)), math.sin(math.radians(deg))
            P, _ = tile_ab(a * 0.5, b * 0.5)
            per = deg in (0, 45, 90)
            m = poly_fill(P, mix(BG, INK, 0.12) if per else SAND, 1.0, stroke=GROUT, wdt=1.4)
            x = 0.5 + k * 1.0
            g = VGroup(m).move_to(V(x, 0.5)).set_z_index(12)
            self.win(g, st - 0.2 + 0.12 * k, t1)
        self.label("REPEATS", V(0.5, -0.6), st + 0.8, mid - 0.2, 17, DIM)
        self.label("REPEATS", V(6.5, -0.6), st + 0.8, mid - 0.2, 17, DIM)
        self.label("NEVER REPEATS", V(3.5, 1.65), st + 0.4, t1, 20, INK)
        marker = Triangle(fill_color=AMBER, fill_opacity=1, stroke_width=0).scale(0.12).rotate(PI)
        self.rwin(lambda: marker.copy().move_to(V(0.5 + 1.0 * (math.degrees(theta(self.t())) / 15), 1.25)), st, t1, 14)

    # ---------------- TILE11 / SPECTRE (2D part): filled in once spectre.py exists ---------------------
    def build_tile11(self):
        import spectre as SP
        S = self.S
        t0, t1 = S["tile11"][0] - 0.4, S["spectre"][0] + 0.5
        k = 0.46                                   # scene units per Tile(1,1) edge
        per, (u, v) = SP.tile11_periodic(radius=26)
        cen = np.mean([P.mean(0) for _, P in per], axis=0)
        per = [(mir, (P - cen) * k) for mir, P in per]
        per = [(mir, P) for mir, P in per if np.all(np.abs(P[:, 0]) < 9.5) and np.all(np.abs(P[:, 1]) < 6)]
        left = [P for mir, P in per if not mir]
        right = [P for mir, P in per if mir]
        ban = w("tile11", "Ban")
        only = w("tile11", "only")
        self.win(tiles_mob(left, [IVORY] * len(left), sw=1.4).set_z_index(5), t0, only + 0.6)
        mirm = tiles_mob(right, [MIRROR] * len(right), sw=1.4).set_z_index(6)
        self.shifted(mirm, lambda t: V(0, 0.6 * sm((t - ban - 0.3) / 1.2)))
        self.win(mirm, t0, ban + 1.2, fade=0.6)
        self.title_card("MIRROR COPIES ALLOWED", V(0, 3.0), t0 + 0.4, ban - 0.1, INK)
        self.title_card("MIRROR COPIES BANNED", V(0, 3.0), ban + 0.1, S["tile11"][1] - 0.3, ROSE)
        # the repeat: the tracing slides one period and snaps
        r0, r1 = w("tile11", "boring"), w("tile11", "floor") + 0.4
        uu = np.array(u) * k
        self.tracing([P for _, P in per], -1.2, 0.2, 1.7, 1.25, w("tile11", "tiles") - 0.3, ban - 0.1,
                     lambda t: V(*(uu * sm((t - r0) / (r1 - r0)))))
        # banned mirrors: the only floors left never repeat (the spectre tiling, straight edges)
        sp = SP.spectres(3)
        T11 = SP.tile11()
        polys = [np.array([SP.tpt(T, p) for p in T11]) * k for _, T in sp]
        polys = [P for P in polys if np.all(np.abs(P[:, 0]) < 10.5) and np.all(np.abs(P[:, 1]) < 6.5)]
        for kb, m in bands(polys, [IVORY] * len(polys), np.zeros(2), 10, 11.5, sw=1.4, shadow_op=0.1):
            self.win(m.set_z_index(7), only + 0.1 + 0.18 * kb, t1, fade=0.4)
        self.title_card("A FEW DAYS AFTER 20 MARCH 2023 · SMITH WRITES AGAIN", V(0, 2.2), w("tile11", "Days") - 0.2,
                        S["tile11"][1] + 0.3, INK, size=18, font=LAB)
        # SPECTRE (2D): one big tile; its edges bend; a mirror copy no longer fits
        s0 = S["spectre"][0]
        hand3d = w("spectre", "twenty-eighth") + 0.6
        dim = Rectangle(width=40, height=30, fill_color=BG, fill_opacity=0.88, stroke_width=0).set_z_index(18)
        self.win(dim, s0 - 0.2, hand3d)
        n = 14
        straight = []
        for i in range(14):
            p, q = T11[i - 1], T11[i]
            for j in range(n):
                straight.append(p + (q - p) * j / n)
        straight = np.array(straight)
        curved = SP.spectre_outline(n)
        c11 = straight.mean(0)
        b0, b1 = w("spectre", "Bend"), w("spectre", "curve") + 0.3
        K = 0.95

        def big():
            bb = sm((self.t() - b0) / (b1 - b0))
            P = ((1 - bb) * straight + bb * curved - c11) * K
            m = poly_fill(P, mix(IVORY, TERRA, 0.75 * bb), 1.0, stroke=mix(GROUT, mix(TERRA, INK, 0.3), bb), wdt=3.5)
            return VGroup(shadow(m, (0.06, -0.1), 0.16, 0.3), m).shift(V(-2.3, 0.3))
        self.rwin(big, s0 - 0.1, hand3d, 20)
        m0, f0 = w("spectre", "mirror"), w("spectre", "fits")
        mir = (curved - c11) * [-1, 1] * K

        def mirror():
            t = self.t()
            x = 4.2 - 2.0 * sm((t - m0) / 1.2) + 1.2 * sm((t - f0 - 0.5) / 0.9)
            bump_ = bump(t, f0 - 0.15, 0.6)
            m = poly_fill(mir, MIRROR, 1.0, stroke=mix(GROUT, ROSE, bump_), wdt=3 + 4 * bump_)
            return VGroup(shadow(m, (0.06, -0.1), 0.16, 0.3), m).shift(V(x - 2.3 + 2.2, 0.3))
        self.rwin(mirror, m0 - 0.5, hand3d, 19)
        self.label("MIRROR COPY", V(3.3, -1.95), m0, hand3d, 20, DIM)
        self.label("DOESN'T FIT", V(0.6, 2.85), f0, hand3d, 30, ROSE, LAB)   # the serif face has no apostrophe glyph

    # ---------------- camera, transitions, hits ----------------------------------------------------------
    def camera_plan(self):
        S = self.S
        # transitions at the big section changes (wipe_up), never on a hit word
        for sec in ("wang", "smith", "family"):
            self.transition(S[sec][0] - 0.42, "wipe_up", dur=0.9, sfx=None)
        # myth: open close on the squares, step back as the other floors arrive, push into the tracing
        m = S["myth"][0]
        self.shot(m - 0.7, (-4.5, 0.2), 1.3, 0.05)
        self.shot(w("myth", "Hexagons") - 0.4, (-2.25, 0.15), 1.15, 0.9)
        self.shot(w("myth", "Bricks") - 0.5, (0.0, 0.1), 0.95, 0.9)
        a, s, b = self.myth_trace
        self.shot(a - 0.3, (0.2, 0.35), 1.45, 1.2)
        self.shot(w("myth", "whole") - 0.2, (0.0, 0.15), 1.2, 1.2)
        # messy: the whole wall, then the question tile
        self.shot(S["messy"][0] - 0.1, (0.0, 0.2), 1.0, 0.9)
        self.shot(w("messy", "won't") - 0.3, (-0.4, 0.5), 1.2, 1.0)
        self.shot(w("messy", "harder") - 0.2, (0.0, 0.4), 1.35, 1.6)
        # problem: close on the tile, then wide for the copies
        self.shot(S["problem"][0], (0.0, 0.35), 1.45, 1.0)
        self.shot(w("problem", "surely") - 0.2, (0.0, 0.2), 0.85, 2.4)
        self.hit(self.problem_hit, at=V(0, 0.35), color=AMBER, power=0.8, sparks=False, flash=False, punch=True)
        # wang
        self.shot(S["wang"][0] - 0.2, (0.0, 0.5), 1.1, 0.05)
        self.hit(self.wang_hit, at=V(0, 0.5), color=ROSE, power=1.0, sparks=False, flash=False, punch=True)
        self.shot(w("wang", "needed") - 0.3, (0.0, 0.3), 1.0, 1.6)
        # shrink: wide on the Penrose floor, then to the X-ray
        self.shot(w("shrink", "kite") + 1.6, (-1.0, 0.2), 0.95, 3.0)
        self.shot(w("shrink", "metal") - 0.3, (1.6, 0.6), 1.12, 1.6)
        self.shot(S["einstein"][0] + 0.2, (0.0, 0.5), 1.0, 1.2)
        # smith: close on the kites, back as copies spread
        sm_ = S["smith"][0]
        self.shot(sm_ - 0.2, (0.0, 0.3), 1.0, 0.05)
        self.shot(w("smith", "eight") - 0.3, (0.0, 0.2), 1.35, 1.4)
        self.shot(w("smith", "copy") - 0.1, (0.0, 0.2), 0.95, 4.5)
        # kaplan: step back as the rings grow, far back for "a mile further on"
        self.shot(S["kaplan"][0] - 0.1, (0.0, -0.3), 3.4, 1.0)
        self.shot(w("kaplan", "wrapped") - 0.1, (0.0, 0.0), 0.62, 4.2, rate=smooth)
        self.shot(w("kaplan", "mile") - 0.6, (0.0, 0.0), 0.65, 3.0)
        self.shot(w("kaplan", "joined") - 0.4, (0.0, 0.0), 0.62, 1.2)
        # clusters .. payoff: shots planned with the floor (build_floor)
        for sh in self.floor_shots:
            self.shot(*sh)
        self.hit(self.supers_hit, at=V(*self.chainJ[1][1].mean(0)), color=AMBER, power=1.0, sparks=False, flash=False,
                 punch=True)
        t_h, at_h = self.proof_hit
        self.hit(t_h, at=at_h, color=ROSE, power=1.3, sparks=False, flash=False, punch=True)
        # glove, family: steady
        self.shot(S["glove"][0] - 0.5, (0.0, 0.3), 1.0, 0.05)
        self.shot(S["family"][0] - 0.2, (0.0, 0.3), 1.0, 0.05)
        # tile11: in on the tracing, back for the banned floor; spectre: close on the bending tile
        self.shot(w("tile11", "tiles") - 0.3, (-0.6, 0.3), 1.3, 1.2)
        self.shot(w("tile11", "Ban") - 0.2, (0.0, 0.2), 1.0, 1.4)
        self.shot(S["spectre"][0] - 0.3, (0.0, 0.35), 1.0, 1.0)
