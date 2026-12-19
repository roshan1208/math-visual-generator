"""tv_4k: "Your eyes can't see 4K from your couch".

World: one living room at night (3D: three/src/shots/tv4k_room.tsx, shots hook, magnifier, net, walk, matters, ending).
This Manim scene draws the flat explanations between them:
  case        the room plan seen from straight above (projected with the 3D TOP camera, so the iris cut matches):
              tape 9 FT, 8,294,400 pixels, '?' at the sofa, a searching line on the floor, the tape-measure icon.
  thumb       side view: eye, arm, thumb, the 2-degree wedge; a coin and a plate in the same wedge; two dots merging.
  old_rule    the eye chart (20/20 = 1/60 degree), the thumb ruler: 120 holes vs Full HD's 151 pixels; CASE CLOSED.
  not_quite   the stamp falls (hit); the 2025 rail test (ILLUSTRATION); 94 per degree; 188 holes; 4K's 302 pixels.
  recap       one picture: the TV from the sofa, a thumb held up, its width magnified into the two rulers.
  switch_off  real pixels (tv4k_px.png), one 1.6-pixel hole, every hole blending ~2.6 pixels; the real frame rebuilt
              from 2391 x 1345 pixels; both seen at 94 per degree: SAME (hit). Images from prep_assets.py.
  colour      black/white vs yellow/violet gratings (53 vs 94 per degree); real pixels split into brightness and
              one colour per 2x2 block (4:2:0), recombined.
  try_it      the plan again: tape DISTANCE and WIDTH, a dial of distance / width, band from 1.5, our needle 2.25.
Device colours (shots.json): AMBER = what the eye resolves, ICE = the screen's pixels, ROSE = wrong / thrown away,
LIME = colour detail. Everything is a pure function of the clock (chunk-safe, peek-able); numbers are in verify.py.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

from base import *

HERE = Path(__file__).parent
PUB = HERE.parent.parent / "three" / "public"
ASSETS = HERE / "assets"
STATS = json.loads((ASSETS / "sw_stats.json").read_text(encoding="utf-8"))
SERIF, LABEL = MATH_FONT, "Segoe UI Variable Display"   # labels: clean modern sans, semibold (user pick 2026-12-17)
FW, FH = config.frame_width, config.frame_height

# ---------------------------------------------------------------- the room (metres), as tv4k_common.tsx
TVW, TVH = 55 * 0.0254 * 16 / math.sqrt(337), 55 * 0.0254 * 9 / math.sqrt(337)
S_Z, SCREEN_BOTTOM = 0.34, 0.66
CY = SCREEN_BOTTOM + TVH / 2
SEAT = 9 * 0.3048
EYE3 = np.array([0.0, 1.12, S_Z + SEAT])
D4K = TVW / 3840 / math.tan(math.radians(1 / 94))
SOFA_ZF, SOFA_ZB, SOFA_W = 2.86, 3.86, 2.24
TOP = (np.array([0.0, 7.2, 2.35]), np.array([0.0, 0.0, 2.2]), 40.0)
ZONE_CRANE = (np.array([1.55, 4.6, 5.25]), np.array([0.0, 0.0, 1.75]), 40.0)


def proj(cam, p) -> np.ndarray:
    """three.js perspective projection (up = +y) -> Manim screen coords (frame centre = origin)."""
    pos, look, fov = cam
    f = look - pos
    f = f / np.linalg.norm(f)
    r = np.cross(f, [0.0, 1.0, 0.0])
    r = r / np.linalg.norm(r)
    u = np.cross(r, f)
    d = np.asarray(p, float) - pos
    x, y, z = d @ r, d @ u, d @ f
    t = math.tan(math.radians(fov) / 2)
    return np.array([x / (z * t * FW / FH) * FW / 2, y / (z * t) * FH / 2, 0.0])


def P(x, z, y=0.0):
    """The plan: the TOP view, scaled into the frame (the iris covers the 3D -> 2D cut, so it needn't match exactly)."""
    return proj(TOP, [x, y, z]) * 0.8 + V(0, -0.3)


# ---------------------------------------------------------------- small drawing helpers
def c01(x):
    return min(max(x, 0.0), 1.0)


def sm(x):
    return ease(c01(x))


def fade(t, a, b, f=0.4):
    return min(sm((t - a) / f), sm((b - t) / f))


def lerp(a, b, k):
    return a + (b - a) * k


def V(x, y=0.0):
    return np.array([x, y, 0.0])


def txt(s, size, color, op, pos, font=None, edge=None):
    f = font or LABEL
    m = glyphs(s, size, color, f, weight=SEMIBOLD if f == LABEL else None)
    m.set_fill(color, opacity=op)
    if edge is None:
        m.move_to(pos)
    else:
        m.move_to(pos, aligned_edge=edge)
    return m


def disc(pos, r, color, op):
    return Circle(radius=r, stroke_width=0, fill_color=color, fill_opacity=op).move_to(pos)


def halo(pos, r, color, op, n=5):
    g = VGroup()
    for k in range(n, 0, -1):
        g.add(Circle(radius=r * k / n, stroke_width=0, fill_color=color, fill_opacity=op * 0.22).move_to(pos))
    return g


def seg(a, b, color, op, width):
    return Line(a, b, stroke_color=color, stroke_opacity=op, stroke_width=width)


def poly(pts, fill, fo, stroke=None, so=0.0, sw=0.0, r=0.0):
    m = Polygon(*[np.asarray(p) for p in pts], fill_color=fill, fill_opacity=fo, stroke_color=stroke or fill,
                stroke_opacity=so, stroke_width=sw)
    return m.round_corners(r) if r > 0 else m


def box(c, w, h, fill, fo, stroke=None, so=0.0, sw=0.0, r=0.06):
    return RoundedRectangle(corner_radius=r, width=w, height=h, fill_color=fill, fill_opacity=fo,
                            stroke_color=stroke or fill, stroke_opacity=so, stroke_width=sw).move_to(c)


def pill(s, c, o, color=INK, size=22):
    t = txt(s, size, color, o, c)
    b = box(c, t.width + 0.42, t.height + 0.3, "#08101E", 0.78 * o, AXIS, 0.6 * o, 1.2, r=(t.height + 0.3) / 2)
    return VGroup(b, t)


def ticks(x0, x1, y, n, h, color, op, width, k=1.0):
    """n equal cells across [x0, x1] at height y: their n + 1 edges (the first k share drawn)."""
    m = int(round(n * c01(k)))
    if m <= 0 or op <= 0.01:
        return VGroup()
    xs = x0 + (x1 - x0) * np.arange(m + 1) / n
    a = np.stack([xs, np.full_like(xs, y - h / 2), np.zeros_like(xs)], 1)
    b = a.copy()
    b[:, 1] = y + h / 2
    return segments(a, b, stroke_color=color, stroke_width=width, stroke_opacity=op)


def dashed(a, b, color, op, width, dash=0.16, gap=0.11):
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    if L < 1e-3 or op <= 0.01:
        return VGroup()
    u = (b - a) / L
    s = np.arange(0, L, dash + gap)
    e = np.minimum(s + dash, L)
    return segments(a + np.outer(s, u), a + np.outer(e, u), stroke_color=color, stroke_width=width, stroke_opacity=op)


def hexc(rgb):
    return "#%02X%02X%02X" % tuple(int(max(0, min(255, round(v)))) for v in rgb)


# ---------------------------------------------------------------- real pixels (prep_assets.py)
_PX = np.asarray(Image.open(PUB / "tv4k_px.png").convert("RGB"), np.float32)   # 48 x 27 native 4K pixels
PATCH = _PX[10:17, 18:30]                                                          # 7 rows x 12 pixels, the centre
HOLE = 1.61                                                                        # hole width in pixels, from the sofa


def hole_avg(img, a, b, h):
    """Area-weighted mean of the pixels under [a, a+h) x [b, b+h) (pixel units, clamped to the image)."""
    acc, ws = np.zeros(3), 0.0
    H, W = img.shape[:2]
    for j in range(int(math.floor(b)), int(math.ceil(b + h))):
        for i in range(int(math.floor(a)), int(math.ceil(a + h))):
            wx = min(i + 1, a + h) - max(i, a)
            wy = min(j + 1, b + h) - max(j, b)
            if wx <= 0 or wy <= 0:
                continue
            acc += img[min(max(j, 0), H - 1), min(max(i, 0), W - 1)] * wx * wy
            ws += wx * wy
    return acc / ws


# switch_off hole grid: centred on the patch centre (6, 3.5) like the 3D lens
_HX0 = 6 - math.ceil(6 / HOLE) * HOLE
_HY0 = 3.5 - math.ceil(3.5 / HOLE) * HOLE
HOLES = [(a, b, hole_avg(PATCH, a, b, HOLE)) for b in np.arange(_HY0, 7, HOLE) for a in np.arange(_HX0, 12, HOLE)]


def _ycc():
    """8 x 8 real pixels -> brightness layer, one colour per 2x2 block, and the 4:2:0 recombination (BT.601 via PIL)."""
    rgb = _PX[9:17, 20:28].astype(np.uint8)
    ycc = np.asarray(Image.fromarray(rgb).convert("YCbCr"), np.float32)
    blk = ycc.reshape(4, 2, 4, 2, 3).mean((1, 3))
    up = np.repeat(np.repeat(blk, 2, 0), 2, 1)
    luma = np.repeat(ycc[:, :, :1], 3, 2)
    chroma = up.copy()
    chroma[:, :, 0] = 150
    rec = up.copy()
    rec[:, :, 0] = ycc[:, :, 0]
    back = lambda a: np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "YCbCr").convert("RGB"), np.float32)
    return rgb.astype(np.float32), luma, back(chroma), back(rec)


C_RGB, C_LUMA, C_CHROMA, C_REC = _ycc()


def grating(fc_frac, colours, w=1400, h=180):
    """A chirp grating, coarse (left) to fine (right), whose contrast fades past fc_frac of the way (eye-limit sketch)."""
    x = np.linspace(0, 1, w)
    f0, f1 = 1 / 90, 1 / 3.2
    f = f0 * (f1 / f0) ** x
    phase = 2 * np.pi * np.cumsum(f)
    fc = f0 * (f1 / f0) ** fc_frac
    c = np.exp(-(f / fc) ** 2 * math.log(2))
    s = 0.5 + 0.5 * c * np.sin(phase)
    a, b = np.array(colours[0], np.float32), np.array(colours[1], np.float32)
    row = a[None, :] * s[:, None] + b[None, :] * (1 - s[:, None])
    img = np.repeat(row[None], h, 0)
    return np.dstack([img, np.full((h, w), 255)]).astype(np.uint8)


FC_BW = 0.72
FC_YV = FC_BW + math.log(53 / 94) / math.log((1 / 3.2) / (1 / 90))   # 53/94 of the black/white cut-off frequency
GRATE_BW = grating(FC_BW, [(245, 245, 245), (12, 12, 12)])
GRATE_YV = grating(FC_YV, [(240, 222, 40), (110, 70, 220)])

# ---------------------------------------------------------------- the eye chart (our own letters)
CHART = ["E", "F P", "T O Z", "L P E D", "P E C F D", "E D F C Z P", "F E L O P Z D", "D E F P O T E C"]


class TV4K(BaseScene):
    def construct(self):
        self.init_stage()
        self.times()
        self.camera_plan()
        self.images()
        self.zr(self.world_fx, 5)
        self.zr(self.hud_fx, 40)
        self.hits()
        self.run_to(END - 0.02)
        self.finish_stage()

    # ================= infrastructure =================
    def zr(self, fn, z):
        m = redraw(lambda: fn().set_z_index(z))
        m.set_z_index(z)
        self.add(m)
        return m

    def scr(self, g):
        f = self.frame_cam
        s = f.width / FW
        return g.scale(s, about_point=ORIGIN).shift(f.get_center())

    def image(self, arr_or_path, fn, z, nearest=False, cap=1600):
        """One ImageMobject placed every frame by fn(t) -> (centre, height, opacity) or None (world coordinates)."""
        if isinstance(arr_or_path, (str, Path)):
            im = Image.open(arr_or_path).convert("RGBA")
            cap = cap if config.pixel_width >= 1900 else min(cap, 800)
            if im.width > cap:
                im = im.resize((cap, round(im.height * cap / im.width)), Image.LANCZOS)
            arr = np.array(im)
        else:
            arr = arr_or_path
        m = ImageMobject(arr)
        if nearest:
            m.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
        m.set_z_index(z)

        def upd(mm):
            st = fn(self.t())
            if st is None or st[2] <= 0.01:
                mm.set_opacity(0).set_height(0.01).move_to(V(60, 60))
                return
            c, h, o = st
            mm.set_height(h).move_to(c).set_opacity(min(1.0, o))

        m.add_updater(upd)
        upd(m)
        self.add(m)
        return m

    # ================= timing, transitions, sound =================
    def times(self):
        self.S = dict(PH)
        ids = [p["id"] for p in NARR["phrases"]]
        self.E = {a: PH[b] for a, b in zip(ids, ids[1:])}
        self.E[ids[-1]] = END
        S, w = self.S, cue
        # 2D spans (3D shots cover the rest; margins = the shots' cross-fades)
        self.spans = {"case": (w("case", "fifty-five") - 0.6, S["magnifier"] + 0.6),
                      "thumb": (w("thumb", "Clue") - 0.6, S["net"] + 0.6),
                      "rule": (S["old_rule"] - 0.6, S["walk"] + 0.6),
                      "colour": (w("colour", "your") - 0.6, S["matters"] + 0.6),
                      "try": (S["try_it"] - 0.6, S["ending"] + 0.7)}
        # irises: the 3D shots close theirs at the same screen point (tv4k_room.tsx), Manim opens
        zone = proj(ZONE_CRANE, [0, 0, S_Z + D4K * 0.55])
        lens = V((1500 - 960) * FH / 1080, (540 - 370) * FH / 1080)
        for t0, at in ((w("case", "fifty-five"), P(0, S_Z, CY)), (w("thumb", "Clue"), lens), (w("colour", "your"), zone)):
            self.transition(t0 - 0.55, "iris", dur=1.1, at=at)
        self.transition(S["recap"] - 0.5, "iris", dur=1.1, at=V(4.3, 2.9), sfx="whoosh")
        self.sounds()

    def sounds(self):
        sf, w = self.sfx, cue
        # hook (3D)
        sf("whoosh", at=0.15)
        sf("click", at=w("hook", "box"))
        sf("impact", at=w("hook", "wrong"), big=False)
        sf("chime", at=w("hook", "never"), note="E6")
        sf("whoosh", at=w("case", "Here's") - 0.4)
        # case
        sf("tick", at=w("case", "nine"), note="G5", soft=True)
        sf("chime", at=w("case", "eight"), note="B5")
        sf("click", at=w("case", "actually"))
        sf("slice", at=w("case", "where"), note="D5", dur=1.2)
        sf("click", at=w("case", "tape"))
        sf("riser", at=w("case", "test") + 0.1, dur=w("magnifier", "Clue") - w("case", "test") - 0.1)   # bed under the gap into the walk-up
        # magnifier (3D)
        sf("whoosh", at=w("magnifier", "Walk"))
        sf("chime", at=w("magnifier", "there"), note="E6")
        sf("tick", at=w("magnifier", "third"), note="G6", soft=True)
        sf("whoosh", at=w("magnifier", "Step"))
        sf("slice", at=w("magnifier", "melt"), note="A5", dur=1.0)
        # thumb
        sf("whoosh", at=w("thumb", "Hold"))
        sf("tick", at=w("thumb", "two", 2), note="G5")
        sf("chime", at=w("thumb", "angle"), note="D6")
        sf("slice", at=w("thumb", "split"), note="D5", dur=0.9)
        # net (3D)
        sf("whoosh", at=w("net", "net"))
        sf("chime", at=w("net", "melt"), note="B5")
        sf("tick", at=w("net", "Near"), note="E6", soft=True)
        sf("slice", at=w("net", "swallow"), note="D5", dur=1.0)
        # old rule / not quite
        sf("click", at=w("old_rule", "chart"))
        sf("tick", at=w("old_rule", "sixtieth"), note="G5")
        sf("chime", at=w("old_rule", "twenty"), note="B5")
        sf("tick", at=w("old_rule", "coarser"), note="D6", soft=True)
        sf("impact", at=w("old_rule", "Case"), big=False)
        sf("impact", at=w("not_quite", "Not"), big=True)
        sf("whoosh", at=w("not_quite", "tested"))
        sf("chime", at=w("not_quite", "ninety-four"), note="E6")
        sf("tick", at=w("not_quite", "hundred"), note="G6", soft=True)
        sf("whoosh", at=w("not_quite", "4K"))
        # recap
        sf("chime", at=w("recap", "hundred"), note="D6")
        sf("tick", at=w("recap", "three"), note="G6", soft=True)
        # switch off
        sf("tick", at=w("switch_off", "half"), note="E6", soft=True)
        sf("slice", at=w("switch_off", "blends"), note="D5", dur=1.0)
        sf("riser", at=w("switch_off", "Watch"), dur=w("switch_off", "nothing") - w("switch_off", "Watch"), gain=0.45)
        sf("slice", at=w("switch_off", "four"), note="A5", dur=0.8)
        sf("impact", at=w("switch_off", "nothing"), big=True)
        sf("chime", at=w("switch_off", "nothing") + 0.05, note="G6")
        # walk (3D)
        sf("whoosh", at=w("walk", "walk"))
        sf("tick", at=w("walk", "five"), note="E6")
        sf("impact", at=w("walk", "Cross"), big=False)
        sf("chime", at=w("walk", "zone"), note="G6")
        # colour
        sf("chime", at=w("colour", "yellow"), note="B5")
        sf("tick", at=w("colour", "fifty-three"), note="E6", soft=True)
        sf("slice", at=w("colour", "block"), note="D5", dur=0.9)
        sf("chime", at=w("colour", "Full"), note="G6")
        # matters (3D)
        sf("whoosh", at=w("matters", "bigger"))
        sf("tick", at=w("matters", "seventy-five"), note="E6")
        sf("chime", at=w("matters", "night"), note="G6")
        # try it
        sf("click", at=w("try_it", "Measure"))
        sf("click", at=w("try_it", "width"))
        sf("chime", at=w("try_it", "Divide"), note="D6")
        sf("riser", at=w("try_it", "sofa") - 0.2, dur=w("try_it", "two") - w("try_it", "sofa") + 0.2, gain=0.45)
        sf("chime", at=w("try_it", "two"), note="G6")
        # ending (3D)
        sf("whoosh", at=w("ending", "Back"))
        sf("chime", at=w("ending", "three"), note="E6")
        sf("riser", at=w("ending", "From") - 0.2, dur=w("ending", "4K") - w("ending", "From") + 0.2, gain=0.45)
        sf("chime", at=w("ending", "4K") + 0.05, note="G6")
        sf("click", at=w("ending", "yellow"))

    def hits(self):
        # the identity's "light" hits: soft flash + ring, no sparks (the 3D shots draw hook:wrong and walk:Cross)
        self.hit(cue("not_quite", "Not"), V(0.0, 0.7), ROSE, power=0.9, sparks=False)
        self.hit(cue("switch_off", "nothing"), V(0.0, 0.6), AMBER, power=1.0, sparks=False)

    def on(self, t, key):
        a, b = self.spans[key]
        return a <= t < b

    # ================= camera =================
    def camera_plan(self):
        w, S = cue, self.S
        sh = self.shot
        # case: the plan, breathing in on what is named
        sh(w("case", "fifty-five") - 0.1, V(0, 0.2), 1.0, dur=0.01)
        sh(w("case", "fifty-five"), V(0, 0.2), 1.02, dur=3.0)
        sh(w("case", "eight") - 0.4, V(-0.8, 0.9), 1.1, dur=1.6)                 # the screen's pixels
        sh(w("case", "actually") - 0.5, V(0, -0.1), 1.06, dur=1.6)                # the sofa
        sh(w("case", "where") - 0.3, V(0, 0.2), 1.0, dur=1.6)
        sh(w("case", "tape") - 0.3, V(-0.3, 0.2), 1.03, dur=4.0)
        # thumb
        sh(w("thumb", "Clue") - 0.1, V(-0.6, 0.2), 1.06, dur=0.01)
        sh(w("thumb", "Clue"), V(-0.9, 0.2), 1.1, dur=3.5)
        sh(w("thumb", "two", 2) - 0.6, V(-1.6, 0.3), 1.14, dur=1.8)               # the wedge at the eye
        sh(w("thumb", "doesn't") - 0.4, V(0.4, 0.2), 1.0, dur=1.8)                 # coin + plate
        sh(w("thumb", "How") - 0.4, V(-0.6, 0.3), 1.12, dur=2.0)
        # old rule
        sh(S["old_rule"] - 0.6, V(0, 0.2), 1.0, dur=0.01)
        sh(S["old_rule"], V(0.3, 0.2), 1.05, dur=2.5)
        sh(w("old_rule", "chart") - 0.5, V(-2.2, 0.4), 1.12, dur=1.6)
        sh(w("old_rule", "sixtieth") - 0.3, V(-1.4, 0.7), 1.18, dur=1.4)
        sh(w("old_rule", "That's") - 0.3, V(0, 0.3), 1.0, dur=1.6)
        sh(w("old_rule", "coarser") - 0.2, V(1.0, 0.3), 1.08, dur=1.6)               # compare the spacing, right end
        sh(w("old_rule", "Case") - 0.5, V(0, 0.3), 1.0, dur=1.2)
        # not quite
        sh(w("not_quite", "tested") - 0.4, V(0, 0.2), 1.06, dur=2.0)
        sh(w("not_quite", "ninety-four") - 0.4, V(0, 0.3), 1.0, dur=1.4)
        sh(w("not_quite", "Nearly") - 0.3, V(0, 0.3), 1.02, dur=1.4)
        sh(w("not_quite", "past") - 0.3, V(1.0, 0.2), 1.06, dur=1.6)
        sh(w("not_quite", "So") - 0.3, V(0, 0.4), 1.0, dur=1.3)
        # recap: one picture
        sh(S["recap"] + 0.05, V(0, -0.2), 1.08, dur=0.01)
        sh(S["recap"] + 0.1, V(0, 0.4), 1.0, dur=4.5)
        sh(w("recap", "4K") - 0.3, V(0, 0.6), 1.04, dur=3.0)
        # switch off
        sh(S["switch_off"] - 0.2, V(0, 0.4), 1.0, dur=1.0)
        sh(w("switch_off", "Each") - 0.3, V(0, 0.5), 1.18, dur=1.8)
        sh(w("switch_off", "every") - 0.3, V(0, 0.5), 1.04, dur=1.5)
        sh(w("switch_off", "Watch") - 0.3, V(0, 0.4), 1.0, dur=1.2)
        sh(w("switch_off", "From") - 0.4, V(0, 0.4), 1.03, dur=1.6)
        sh(w("switch_off", "That's"), V(0, 0.5), 1.08, dur=4.0)
        # colour
        sh(w("colour", "your") - 0.1, V(0, 0.4), 1.06, dur=0.01)
        sh(w("colour", "your"), V(0, 0.4), 1.0, dur=3.5)
        sh(w("colour", "found") - 0.4, V(0.6, 0.5), 1.05, dur=2.0)                  # where yellow/violet fades
        sh(w("colour", "Video") - 0.4, V(0, 0.4), 1.0, dur=1.4)
        sh(w("colour", "So") - 0.4, V(0, 0.5), 1.05, dur=3.5)
        # try it
        sh(S["try_it"] - 0.6, V(0, 0.2), 1.0, dur=0.01)
        sh(S["try_it"], V(0, 0.0), 1.05, dur=2.5)
        sh(w("try_it", "Divide") - 0.4, V(0, 0.2), 1.0, dur=1.4)
        sh(w("try_it", "Above") - 0.4, V(0.3, 0.2), 1.03, dur=1.6)
        sh(w("try_it", "sofa") - 0.3, V(0.6, 0.0), 1.06, dur=2.4)

    # ================= frame =================
    def world_fx(self):
        t = self.t()
        g = VGroup()
        if self.on(t, "case"):
            g.add(self.case(t))
        if self.on(t, "thumb"):
            g.add(self.thumb(t))
        if self.on(t, "rule"):
            S = self.S
            if t < S["recap"] + 0.1:
                g.add(self.rule(t))
            elif t < S["switch_off"] + 0.9:
                g.add(self.recap(t))
            if t >= S["switch_off"] - 0.5:
                g.add(self.switch(t))
        if self.on(t, "colour"):
            g.add(self.colour(t))
        if self.on(t, "try"):
            g.add(self.try_it(t))
        return g

    def hud_fx(self):
        """Screen-pinned: honest corner notes, the source pill, the tape-measure reminder."""
        t, w, S = self.t(), cue, self.S
        g = VGroup()
        notes = [((w("case", "fifty-five") - 0.6, S["magnifier"] + 0.6), "55-INCH TV, 9 FT AWAY", self.on(t, "case")),
                 ((w("thumb", "Clue") - 0.6, S["net"] + 0.6), "ANGLES ENLARGED", True),
                 ((w("not_quite", "In"), w("not_quite", "Nearly") - 0.3), "ILLUSTRATION", True),
                 ((w("switch_off", "From") - 0.4, S["walk"] + 0.6), "SIMULATED: AN AVERAGE EYE AT 94 PER DEGREE", True),
                 ((w("colour", "your") - 0.6, w("colour", "Video") - 0.3), "ILLUSTRATION", True)]
        for (a, b), s, ok in notes:
            o = fade(t, a, b, 0.4) if ok else 0
            if o > 0.01:
                n = txt(s, 17, DIM, 0.9 * o, V(FW / 2 - 0.36, FH / 2 - 0.3))
                g.add(n.shift(LEFT * n.width / 2))
        o = fade(t, w("not_quite", "In") + 0.2, w("not_quite", "Nearly") - 0.3, 0.4)
        if o > 0.01:
            g.add(pill("ASHRAF, CHAPIRO & MANTIUK · NATURE COMMUNICATIONS (2025)", V(0, -2.62), o, INK, 19))
        o = max(fade(t, w("case", "tape") - 0.1, S["magnifier"] + 0.6, 0.4), fade(t, S["try_it"] - 0.3, w("try_it", "Divide"), 0.4))
        if o > 0.01:
            g.add(self.tape_icon(V(-FW / 2 + 0.75, FH / 2 - 0.7), o, bump(t, w("case", "tape"), 0.6)))
        return self.scr(g)

    def tape_icon(self, c, o, pop=0.0):
        s = 1 + 0.25 * pop
        g = VGroup(box(c, 0.62 * s, 0.62 * s, "#1A2440", 0.95 * o, INK, o, 2.0, r=0.12),
                   Circle(radius=0.16 * s, stroke_color=INK, stroke_opacity=o, stroke_width=2.0, fill_opacity=0).move_to(c),
                   box(c + V(0.5 * s, -0.24 * s), 0.46 * s, 0.1 * s, "#E8C547", o, r=0.02))
        g.add(seg(c + V(0.72 * s, -0.3 * s), c + V(0.72 * s, -0.18 * s), BG, o, 2))
        return g

    # ---------------------------------------------------------------- the room plan (case, try_it)
    def plan(self, o, tv_glow=1.0):
        g = VGroup()
        if o <= 0.01:
            return g
        x0, x1, z1 = -2.9, 2.9, 5.6
        g.add(poly([P(x0, 0), P(x1, 0), P(x1, z1), P(x0, z1)], "#2A1E17", 0.9 * o))                   # wooden floor
        for k in range(1, 30):                                                                           # planks
            x = x0 + k * 0.19
            g.add(seg(P(x, 0), P(x, z1), "#1C140F", 0.6 * o, 1.0))
        g.add(poly([P(x0, 0), P(x1, 0), P(x1, z1), P(x0, z1)], BG, 0, INK, 0.5 * o, 2.5))               # walls
        g.add(poly([P(-1.3, 1.05), P(1.3, 1.05), P(1.3, 2.85), P(-1.3, 2.85)], "#C9C2B6", 0.55 * o, "#6F86C8", 0.8 * o, 3))
        g.add(poly([P(-0.95, 0.02), P(0.95, 0.02), P(0.95, 0.44), P(-0.95, 0.44)], "#5A3A24", o, r=0.04))  # TV unit
        a, b = P(-TVW / 2, S_Z, CY), P(TVW / 2, S_Z, CY)
        tv = seg(a, b, ICE, o, 7)
        g.add(glow(tv, ICE, 0.25, 0.5 * o * tv_glow), tv)
        g.add(halo((a + b) / 2 + V(0, -0.45), 1.2, ICE, 0.18 * o * tv_glow))
        # sofa: base, back, arms, three seats
        zf, zb, hw = SOFA_ZF, SOFA_ZB, SOFA_W / 2
        g.add(poly([P(-hw, zf, 0.4), P(hw, zf, 0.4), P(hw, zb, 0.4), P(-hw, zb, 0.4)], "#2C3458", o, "#4A5688", o, 2, r=0.12))
        g.add(poly([P(-hw, zb - 0.26, 0.8), P(hw, zb - 0.26, 0.8), P(hw, zb, 0.8), P(-hw, zb, 0.8)], "#232A48", o, r=0.08))
        for s in (-1, 1):
            g.add(poly([P(s * hw, zf, 0.6), P(s * (hw - 0.2), zf, 0.6), P(s * (hw - 0.2), zb, 0.6), P(s * hw, zb, 0.6)], "#232A48", o, r=0.06))
        for k in (-1, 1):
            x = k * (hw - 0.2) / 3
            g.add(seg(P(x, zf + 0.05, 0.45), P(x, zb - 0.28, 0.45), "#1A2038", o, 2))
        g.add(disc(P(1.62, 3.72, 1.44), 0.36, "#F3E3C8", 0.9 * o), halo(P(1.62, 3.72, 1.44), 1.0, "#FFB46E", 0.4 * o))   # lamp
        return g

    def case(self, t):
        w = cue
        tF, tSofa, tNine, tEight, tAct, tWhere, tTape, tOwn = (w("case", "fifty-five"), w("case", "sofa"), w("case", "nine"),
            w("case", "eight"), w("case", "actually"), w("case", "where"), w("case", "tape"), w("case", "own"))
        g = VGroup(self.plan(1.0))
        tvc, eye = P(0, S_Z, CY), P(0, EYE3[2], EYE3[1])
        o = sm((t - tF - 0.1) / 0.5)
        if o > 0.01:
            g.add(txt("55-INCH TV", 22, ICE, o, tvc + V(1.9, 0.12)))
        # the tape: TV -> eye
        k = sm((t - tSofa + 0.1) / 1.0)
        if k > 0.01:
            end = tvc + (eye - tvc) * k
            g.add(seg(tvc, end, "#E8C547", 0.95, 5))
            n = int(9 * k)
            for i in range(1, n + 1):
                p = tvc + (eye - tvc) * i / 9
                g.add(seg(p + V(-0.09, 0), p + V(0.09, 0), BG, 0.8, 2))
            mid = (tvc + eye) / 2 + V(0.62, 0)
            yours = sm((t - tOwn) / 0.5)
            lab = "YOURS: ? FT" if yours > 0.5 else "9 FT"
            o2 = sm((t - tNine + 0.1) / 0.4) * (1 - 0.6 * bump(t, tOwn - 0.25, 0.5))
            if o2 > 0.01:
                g.add(pill(lab, mid + V(0.4 if yours > 0.5 else 0, 0), o2, "#E8C547", 26))
        # the eye on the sofa
        o = sm((t - tSofa) / 0.5)
        if o > 0.01:
            g.add(halo(eye, 0.4, AMBER, 0.5 * o), disc(eye, 0.09, AMBER, o))
        # 8,294,400 pixels
        k = sm((t - tEight) / 1.0)
        o = sm((t - tEight + 0.2) / 0.4)
        if o > 0.01:
            n = int(round(8294400 * k))
            c = tvc + V(-3.2, 0.25)
            g.add(txt(f"{n:,}", 44, ICE, o, c, SERIF), txt("PIXELS · 3840 × 2160", 18, DIM, o, c + V(0, -0.5)))
        # the question at the sofa
        o = sm((t - tAct + 0.1) / 0.35)
        if o > 0.01:
            s = 1 + 0.35 * bump(t, tAct - 0.05, 0.5)
            q = txt("?", 80, AMBER, o, eye + V(0.75, 0.35), SERIF).scale(s)
            g.add(halo(q.get_center(), 0.6, AMBER, 0.35 * o), q)
        # "where would you have to sit": a line searching the floor, unresolved
        o = fade(t, tWhere - 0.1, tTape + 0.3, 0.4)
        if o > 0.01:
            k = sm((t - tWhere) / 1.6)
            z = lerp(3.0, 1.55, k) + 0.22 * math.sin((t - tWhere) * 2.6) * k
            a, b = P(-1.6, z), P(1.6, z)
            g.add(dashed(a, b, AMBER, 0.95 * o, 4))
            g.add(txt("?", 40, AMBER, o, b + V(0.35, 0), SERIF))
        return g

    # ---------------------------------------------------------------- thumb (side view)
    def thumb(self, t):
        w = cue
        tHold, tTwo, tDoes, tAng, tReal, tHow, tSplit = (w("thumb", "Hold"), w("thumb", "two", 2), w("thumb", "doesn't"),
            w("thumb", "angle"), w("thumb", "real"), w("thumb", "How"), w("thumb", "split"))
        g = VGroup()
        E = V(-5.3, 0.4)
        TX, TH = 0.9, 1.2                         # thumb x, its height (angles enlarged: corner note)
        half = math.atan(TH / 2 / (TX - E[0]))
        # head + eye
        g.add(Arc(radius=0.95, start_angle=-2.2, angle=4.0, arc_center=E + V(-0.55, 0.1), stroke_color=DIM, stroke_width=3, stroke_opacity=0.7))
        g.add(Circle(radius=0.3, stroke_color=INK, stroke_width=3, fill_color="#E8ECF4", fill_opacity=0.12).move_to(E))
        g.add(disc(E + V(0.2, 0), 0.11, "#1B2440", 1), disc(E + V(0.26, 0), 0.055, AMBER, 0.9))
        # arm + fist + thumb slide in
        k = sm((t - tHold + 0.2) / 1.0)
        tx = lerp(-2.6, TX, k)
        thumb_o = 1 - 0.65 * fade(t, tDoes - 0.1, tReal + 0.2, 0.5)
        if k > 0.01:
            sh = E + V(0.2, -1.9)
            g.add(Line(sh, V(tx - 0.25, -0.55), stroke_color="#3A4563", stroke_width=34, stroke_opacity=thumb_o))
            g.add(disc(V(tx - 0.05, -0.5), 0.34, "#3A4563", thumb_o))
            g.add(box(V(tx, 0.4), 0.3, TH, "#4A567A", thumb_o, INK, 0.5 * thumb_o, 1.5, r=0.14))
            g.add(box(V(tx + 0.12, 0.75), 0.07, 0.4, "#8A96B8", 0.7 * thumb_o, r=0.03))     # the nail
            o = sm((t - tHold) / 0.5) * (1 - sm((t - tTwo + 0.5) / 0.4))
            if o > 0.01:
                g.add(txt("YOUR THUMB, AT ARM'S LENGTH", 20, INK, o, V(tx, 1.4)))
        # the wedge
        reach = TX + lerp(0, 5.6, sm((t - tDoes + 0.2) / 1.2)) * (1 - sm((t - tReal) / 0.8))
        o = sm((t - tTwo + 0.3) / 0.5)
        if o > 0.01:
            dy = lambda x: (x - E[0]) * math.tan(half)
            top, bot = V(reach, 0.4 + dy(reach)), V(reach, 0.4 - dy(reach))
            g.add(poly([E, top, bot], AMBER, 0.12 * o))
            g.add(seg(E, top, AMBER, 0.9 * o, 2.5), seg(E, bot, AMBER, 0.9 * o, 2.5))
            g.add(Arc(radius=1.5, start_angle=-half, angle=2 * half, arc_center=E, stroke_color=AMBER, stroke_width=3, stroke_opacity=o))
            deg = 2.0 * sm((t - tTwo) / 0.8)
            g.add(txt(f"≈ {deg:.1f}°", 30, AMBER, o * (1 - fade(t, tHow - 0.3, END, 0.4)), E + V(2.15, 0), SERIF))
            # coin near, plate far: the same angle
            oc = fade(t, tDoes + 0.1, tReal + 0.1, 0.4)
            if oc > 0.01:
                for x, lab, wd in ((-2.6, "COIN", 0.12), (5.9, "PLATE", 0.2)):
                    hgt = 2 * dy(x)
                    g.add(box(V(x, 0.4), wd, hgt, "#C9CFDC", 0.9 * oc, INK, oc, 1.5, r=wd / 2))
                    g.add(txt(lab, 20, INK, oc, V(x, 0.4 + hgt / 2 + 0.3)))
                os_ = sm((t - tAng + 0.1) / 0.4) * oc
                if os_ > 0.01:
                    g.add(txt("SAME ANGLE", 26, AMBER, os_, V(2.0, 2.15)))
        # two dots: can the eye split them?
        o = sm((t - tHow + 0.2) / 0.5)
        if o > 0.01:
            k = sm((t - tSplit + 0.2) / 1.0)
            sep = lerp(0.9, 0.0, k)
            X = 4.6
            for s in (-1, 1):
                p = V(X, 0.4 + s * sep / 2)
                g.add(seg(E, p, ICE, 0.45 * o, 1.6))
                g.add(halo(p, 0.3, ICE, 0.45 * o), disc(p, 0.08, ICE, o))
            if k > 0.95:
                g.add(halo(V(X, 0.4), 0.55, ICE, 0.5 * o))
            oq = sm((t - tSplit - 0.6) / 0.4)
            if oq > 0.01:
                g.add(txt("ONE DOT?", 24, ICE, oq, V(X, 1.4)))
        return g

    # ---------------------------------------------------------------- old rule + not quite: the thumb ruler
    RX0, RX1 = -5.6, 5.6

    def ruler_row(self, y, n, color, o, k, label, h=0.42, width=1.6):
        g = VGroup()
        if o <= 0.01:
            return g
        g.add(box(V(0, y), self.RX1 - self.RX0 + 0.2, h + 0.18, "#08101E", 0.7 * o, AXIS, 0.6 * o, 1.0, r=0.06))
        g.add(ticks(self.RX0, self.RX1, y, n, h, color, 0.95 * o, width, k))
        if label:
            g.add(txt(label, 20, color, o, V(self.RX0, y + h / 2 + 0.26), edge=LEFT))
        return g

    def chart(self, c, s, o, row_hi=0.0):
        g = VGroup(box(c, 2.6 * s, 3.9 * s, "#E8ECF4", 0.95 * o, r=0.08 * s))
        y = c[1] + 1.55 * s
        for i, row in enumerate(CHART):
            size = 70 * (0.78 ** i) * s
            m = txt(row, max(size, 6), "#0B1220", o, V(c[0], y), LABEL)
            g.add(m)
            if i == 7 and row_hi > 0.01:
                g.add(box(m.get_center(), m.width + 0.24 * s, m.height + 0.14 * s, AMBER, 0, AMBER, row_hi * o, 3, r=0.05))
            y -= (0.62 * (0.82 ** i) + 0.06) * s
        return g

    def big_e(self, c, u, o, hi):
        """An E five strokes tall (stroke = gap = u); the bracket marks one gap = 1/60 degree at 20/20."""
        g = VGroup()
        g.add(box(c + V(-2 * u, 0), u, 5 * u, "#E8ECF4", o, r=0))
        for k in (2, 0, -2):
            g.add(box(c + V(0, k * u), 5 * u, u, "#E8ECF4", o, r=0))
        if hi > 0.01:
            x = c[0] + 2.9 * u
            a, b = V(x, c[1] + 1.5 * u), V(x, c[1] + 0.5 * u)
            g.add(seg(a, b, AMBER, hi * o, 3), seg(a, a + V(-0.12, 0), AMBER, hi * o, 3), seg(b, b + V(-0.12, 0), AMBER, hi * o, 3))
            g.add(txt("1/60°", 28, AMBER, hi * o, V(x + 0.62, c[1] + u), SERIF))
        return g

    def rule(self, t):
        w, S = cue, self.S
        tHow, tChart, tNormal, tSixt, tThats, tFrom, tCoarse, tCase, tQ = (w("old_rule", "how"), w("old_rule", "chart"),
            w("old_rule", "Normal"), w("old_rule", "sixtieth"), w("old_rule", "That's"), w("old_rule", "From"),
            w("old_rule", "coarser"), w("old_rule", "Case"), w("old_rule", "TV", 2))
        tNot, tIn, tNine4, tNearly, tPast, tSo = (w("not_quite", "Not"), w("not_quite", "In"), w("not_quite", "ninety-four"),
            w("not_quite", "Nearly"), w("not_quite", "past"), w("not_quite", "So"))
        g = VGroup()
        # 1. a patch of the net: how fine?
        o = fade(t, S["old_rule"] - 0.5, tChart + 0.2, 0.4)
        if o > 0.01:
            c = V(2.6, 0.5)
            for i in range(-3, 4):
                g.add(seg(c + V(i * 0.5, -1.5), c + V(i * 0.5, 1.5), AMBER, 0.85 * o, 2.5))
            for j in range(-3, 4):
                g.add(seg(c + V(-1.5, j * 0.5), c + V(1.5, j * 0.5), AMBER, 0.85 * o, 2.5))
            g.add(txt("HOW FINE?", 26, AMBER, sm((t - tHow) / 0.4) * o, c + V(0, 1.95)))
        # 2. the eye chart, then it parks top-left
        o = sm((t - tChart + 0.3) / 0.5) * (1 - sm((t - tIn + 0.4) / 0.5))
        if o > 0.01:
            park = sm((t - tThats + 0.3) / 1.0)
            c = lerp(V(-3.4, 0.5), V(6.15, 2.85), park)
            s = lerp(1.0, 0.36, park)
            g.add(self.chart(c, s, o, sm((t - tNormal) / 0.5) * (1 - park)))
            oe = sm((t - tNormal + 0.1) / 0.5) * (1 - park)
            if oe > 0.01:
                g.add(self.big_e(V(1.6, 0.6), 0.36, oe, sm((t - tSixt + 0.2) / 0.4)))
                g.add(txt("20/20 VISION", 26, INK, oe, V(1.4, 2.0)))
        # 3. the thumb ruler (holes / Full HD / 4K)
        o = sm((t - tThats + 0.1) / 0.5) * (1 - fade(t, tIn + 0.2, tNearly - 0.1, 0.5))
        if o > 0.01:
            g.add(VGroup(seg(V(self.RX0, 1.95), V(self.RX1, 1.95), INK, 0.8 * o, 2),
                         seg(V(self.RX0, 1.82), V(self.RX0, 2.08), INK, 0.8 * o, 2), seg(V(self.RX1, 1.82), V(self.RX1, 2.08), INK, 0.8 * o, 2)))
            g.add(txt("YOUR THUMB: 2° WIDE", 22, INK, o, V(0, 2.25)))
            tight = sm((t - tNearly) / 1.4)
            n = 120 + (188 - 120) * tight
            cnt = int(round(120 * sm((t - tThats - 0.2) / 1.4))) if tight <= 0 else int(round(n))
            lab = f"EYE CHART (20/20): {cnt} HOLES" if tight < 0.5 else f"MEASURED (2025): {cnt} HOLES"
            g.add(self.ruler_row(1.0, n, AMBER, o, sm((t - tThats - 0.2) / 1.4), lab))
            ofh = sm((t - tFrom + 0.1) / 0.5)
            fhd_lab = "FULL HD FROM 9 FT: 151 PIXELS"
            g.add(self.ruler_row(-0.2, 151, ICE, o * ofh, sm((t - tFrom) / 1.2), fhd_lab))
            # verdict marks
            oc = sm((t - tCoarse) / 0.4) * (1 - sm((t - tNot) / 0.4))
            if oc > 0.01:
                g.add(txt("HOLES COARSER THAN PIXELS", 20, ROSE, oc, V(self.RX1, -0.85), edge=RIGHT))
            op = sm((t - tPast + 0.1) / 0.4) * (1 - sm((t - tSo + 0.2) / 0.4))
            if op > 0.01:
                g.add(txt("NOW EVERY FULL HD PIXEL GETS A HOLE", 20, AMBER, op, V(self.RX1, -0.85), edge=RIGHT))
            o4 = sm((t - tSo) / 0.5)
            if o4 > 0.01:
                g.add(self.ruler_row(-1.4, 302, ICE, o * o4, sm((t - tSo) / 1.0), "4K FROM 9 FT: 302 PIXELS", width=1.3))
                g.add(txt("?", 54, ICE, o4, V(self.RX1 + 0.55, -1.4), SERIF))
        # 4. CASE CLOSED, then it cracks and falls
        o = sm((t - tCase + 0.05) / 0.25)
        if o > 0.01 and t < tNot + 1.4:
            g.add(self.stamp(t, tCase, tQ, tNot, o))
        # 5. the 2025 rail test (ILLUSTRATION)
        o = fade(t, tIn - 0.1, tNearly - 0.2, 0.5)
        if o > 0.01:
            g.add(self.rail(t, o))
        o = fade(t, tNine4 - 0.2, tNearly + 0.3, 0.4)
        if o > 0.01:
            k = sm((t - tNine4) / 0.9)
            c = V(4.2, 2.6)
            g.add(txt(f"{int(round(94 * k))} PER DEGREE", 40, AMBER, o, c, SERIF))
            for i, (v, col, lab) in enumerate(((60, DIM, "EYE CHART 60"), (94, AMBER, "MEASURED 94"))):
                y = 1.85 - 0.42 * i
                L = 3.2 * v / 94 * (k if i else 1)
                g.add(box(V(c[0] - 1.6 + L / 2, y), max(L, 0.01), 0.22, col, 0.9 * o, r=0.03))
                g.add(txt(lab, 16, col, o, V(c[0] - 1.6 - 0.12, y), edge=RIGHT))
        return g

    def stamp(self, t, tCase, tQ, tNot, o):
        k = sm((t - tCase) / 0.28)
        s = 1.7 - 0.7 * k
        wob = 0.08 * math.sin((t - tQ) * 14) * bump(t, tQ - 0.1, 0.9)
        fall = c01((t - tNot) / 1.2)
        g = VGroup()
        for side in ((-1, 1) if fall > 0 else (0,)):
            piece = VGroup(box(ORIGIN, 5.0, 1.2, "#0B1220", 0.55, ROSE, 1, 7, r=0.12),
                           txt("CASE CLOSED", 56, ROSE, 1, ORIGIN))
            if side:
                # crack: each half clipped by drawing it shifted and rotated as it drops
                piece = VGroup(box(V(side * 1.25, 0), 2.5, 1.2, "#0B1220", 0.55, ROSE, 1, 7, r=0.12),
                               txt("CASE" if side < 0 else "CLOSED", 56, ROSE, 1, V(side * 1.25, 0)))
                piece.rotate(side * -0.5 * fall ** 1.5).shift(V(side * 0.8 * fall, -5.0 * fall ** 2))
            piece.set_opacity(o * (1 - fall))
            g.add(piece)
        g.scale(s, about_point=ORIGIN).rotate(-0.21 + wob, about_point=ORIGIN).shift(V(0, 0.95))
        if t >= tQ - 0.1 and fall <= 0:
            q = txt("?", 90, ROSE, sm((t - tQ + 0.1) / 0.3) * o, V(3.4, 1.7), SERIF)
            g.add(q)
        return g

    def rail(self, t, o):
        g = VGroup(box(V(0.2, 0.25), 11.6, 3.9, "#101A30", 0.75 * o, AXIS, 0.7 * o, 1.5, r=0.18))   # the lab card
        E = V(-4.6, 0.3)
        g.add(Arc(radius=0.8, start_angle=-2.2, angle=4.0, arc_center=E + V(-0.45, 0.1), stroke_color=DIM, stroke_width=3, stroke_opacity=0.7 * o))
        g.add(Circle(radius=0.24, stroke_color=INK, stroke_width=2.5, stroke_opacity=o, fill_color=INK, fill_opacity=0.1 * o).move_to(E))
        g.add(disc(E + V(0.17, 0), 0.07, AMBER, o))
        g.add(seg(V(-3.2, -0.95), V(5.2, -0.95), AXIS, o, 6), seg(V(-3.2, -1.08), V(5.2, -1.08), AXIS, o, 3))
        x = 1.2 + 2.6 * math.sin((t - cue("not_quite", "tested")) * 0.9)
        g.add(box(V(x, -0.75), 0.7, 0.28, "#2A3A5C", o, r=0.05))
        g.add(box(V(x, 0.3), 0.14, 1.8, "#0d0e11", o, INK, 0.6 * o, 1.5, r=0.03), halo(V(x - 0.1, 0.3), 1.1, ICE, 0.35 * o))
        for j in range(-6, 7):                                   # stripes on the screen (edge-on hint)
            g.add(seg(V(x - 0.09, 0.3 + j * 0.12), V(x - 0.09, 0.3 + j * 0.12 + 0.06), INK, 0.8 * o, 3))
        g.add(seg(E, V(x, 1.2), AMBER, 0.35 * o, 1.5), seg(E, V(x, -0.6), AMBER, 0.35 * o, 1.5))
        g.add(txt("A SCREEN ON A RAIL: CLOSER, FARTHER, UNTIL THE LINES MELT", 18, DIM, o, V(1.0, -1.45)))
        return g

    # ---------------------------------------------------------------- recap: one picture
    def tv_rect(self):
        return V(0, -0.25), 5.4, 5.4 * 9 / 16

    def recap(self, t):
        w, S = cue, self.S
        tSit, tHold, tNet, tHundred, t4k, tHides, tThree = (w("recap", "Sit"), w("recap", "hold"), w("recap", "net"),
            w("recap", "hundred"), w("recap", "4K"), w("recap", "hides"), w("recap", "three"))
        g = VGroup()
        out = 1 - sm((t - S["switch_off"] + 0.1) / 0.7)
        c, W, H = self.tv_rect()
        o = sm((t - S["recap"] - 0.1) / 0.6) * out
        if o > 0.01:
            g.add(box(c, W + 0.1, H + 0.1, BG, 0, "#0d0e11", o, 9, r=0.03))   # bezel only: the photo (an image, z 4) sits under this layer
            g.add(txt("THE 4K SCREEN, FROM THE SOFA", 18, DIM, o, c + V(-W / 2, -H / 2 - 0.3), edge=LEFT))
        # the thumb: 2 degrees of a 25.4-degree-wide screen
        tw = W * 2 / 25.4
        k = sm((t - tHold + 0.2) / 0.9) * out
        tip = c + V(1.1, lerp(-3.4, 0.45, k))
        if k > 0.01:
            g.add(box(tip + V(0, -1.6), tw, 3.3, "#3A4563", out, INK, 0.6 * out, 1.5, r=tw / 2))
            g.add(box(tip + V(0, -0.35), tw * 0.55, 0.5, "#6E7A9C", 0.8 * out, r=0.06))
        # magnified: the thumb's width -> the rulers
        o = sm((t - tNet + 0.3) / 0.6) * out
        if o > 0.01:
            a, b = tip + V(-tw / 2, 0.02), tip + V(tw / 2, 0.02)
            g.add(seg(a, V(self.RX0, 1.95), INK, 0.6 * o, 1.6), seg(b, V(self.RX1, 1.95), INK, 0.6 * o, 1.6))
            g.add(self.ruler_row(2.95, 188, AMBER, o, sm((t - tNet) / 1.3), "", h=0.4))
            g.add(txt("NEARLY 200 HOLES", 26, AMBER, sm((t - tHundred + 0.2) / 0.4) * o, V(0, 3.55)))
            o4 = sm((t - t4k + 0.1) / 0.5) * out
            if o4 > 0.01:
                g.add(self.ruler_row(2.3, 302, ICE, o4, sm((t - t4k) / 1.2), "", h=0.4, width=1.3))
                g.add(txt("ABOUT 300 PIXELS", 26, ICE, sm((t - tThree + 0.2) / 0.4) * o4, V(0, 1.72)))
        return g

    def tv_photo_at(self, t):
        S = self.S
        if not (S["recap"] - 0.1 <= t < S["switch_off"] + 0.9):
            return None
        o = sm((t - S["recap"] - 0.1) / 0.6) * (1 - sm((t - S["switch_off"] + 0.1) / 0.7))
        c, W, H = self.tv_rect()
        return c, H, o

    # ---------------------------------------------------------------- switch off: the proof
    CELL = 0.55
    PC = V(0, 0.45)

    def px_pos(self, i, j):
        """Top-left of pixel (i, j) of PATCH in scene coords (x right, y down in pixels)."""
        n_w, n_h = PATCH.shape[1], PATCH.shape[0]
        return self.PC + V((i - n_w / 2) * self.CELL, (n_h / 2 - j) * self.CELL)

    def switch(self, t):
        w, S = cue, self.S
        tNet, tEach, tTall, tEvery, tBlend, tWatch, tFour, tFrom, tNothing, tThats = (w("switch_off", "net"),
            w("switch_off", "Each"), w("switch_off", "tall"), w("switch_off", "every"), w("switch_off", "blends"),
            w("switch_off", "Watch"), w("switch_off", "four"), w("switch_off", "From"), w("switch_off", "nothing"),
            w("switch_off", "That's"))
        g = VGroup()
        C = self.CELL
        n_h, n_w = PATCH.shape[:2]
        o = sm((t - S["switch_off"] - 0.1) / 0.6) * (1 - sm((t - tWatch + 0.2) / 0.5))
        if o > 0.01:
            merge = sm((t - tBlend + 0.2) / 1.1)
            for j in range(n_h):
                for i in range(n_w):
                    p = self.px_pos(i, j) + V(C / 2, -C / 2)
                    g.add(Square(C * 0.9, stroke_width=0, fill_color=hexc(PATCH[j, i]), fill_opacity=o * (1 - merge)).move_to(p))
            if merge > 0.01:
                x0, y0 = self.px_pos(0, 0)[:2]
                x1, y1 = self.px_pos(n_w, n_h)[:2]
                for a, b, col in HOLES:
                    pa, pb = self.px_pos(a, b), self.px_pos(a + HOLE, b + HOLE)
                    xa, xb = max(pa[0], x0), min(pb[0], x1)
                    ya, yb = min(pa[1], y0), max(pb[1], y1)
                    if xb - xa > 1e-3 and ya - yb > 1e-3:
                        g.add(Rectangle(width=xb - xa, height=ya - yb, stroke_width=0, fill_color=hexc(col),
                                        fill_opacity=o * merge).move_to(V((xa + xb) / 2, (ya + yb) / 2)))
            g.add(box(self.PC, n_w * C + 0.1, n_h * C + 0.1, BG, 0, INK, 0.5 * o, 1.5, r=0.02))
            g.add(txt("REAL 4K PIXELS", 20, ICE, o * (1 - merge), self.PC + V(0, n_h * C / 2 + 0.35)))
            g.add(txt("EACH HOLE BLENDS ≈ 2.6 PIXELS INTO ONE", 20, AMBER, o * merge, self.PC + V(0, n_h * C / 2 + 0.35)))
            # one hole, then all of them
            oh = sm((t - tEach + 0.1) / 0.5)
            grid = sm((t - tEvery + 0.1) / 0.6)
            if oh > 0.01:
                hc = self.px_pos(6 - HOLE / 2, 3.5 - HOLE / 2)
                hs = HOLE * C
                sq = Square(hs, stroke_color=AMBER, stroke_width=5, stroke_opacity=o * oh * (1 - grid), fill_opacity=0).move_to(hc + V(hs / 2, -hs / 2))
                g.add(glow(sq, AMBER, 0.12, 0.4 * o * oh * (1 - grid)), sq)
                ol = o * oh * (1 - grid)
                if ol > 0.01:
                    yb = hc[1] - hs - 0.25
                    g.add(seg(V(hc[0], yb), V(hc[0] + hs, yb), AMBER, ol, 2.5), pill("1.6 PIXELS", V(hc[0] + hs / 2, yb - 0.36), ol, AMBER, 20))
                    ot = ol * sm((t - tTall + 0.1) / 0.4)
                    if ot > 0.01:
                        xr = hc[0] + hs + 0.25
                        g.add(seg(V(xr, hc[1]), V(xr, hc[1] - hs), AMBER, ot, 2.5), pill("1.6", V(xr + 0.45, hc[1] - hs / 2), ot, AMBER, 20))
            if grid > 0.01:
                x0, y0 = self.px_pos(0, 0)[:2]
                x1, y1 = self.px_pos(n_w, n_h)[:2]
                for a in np.arange(_HX0, n_w + HOLE, HOLE):
                    x = self.px_pos(a, 0)[0]
                    if x0 - 1e-3 <= x <= x1 + 1e-3:
                        g.add(seg(V(x, y0), V(x, y1), AMBER, 0.95 * o * grid, 3))
                for b in np.arange(_HY0, n_h + HOLE, HOLE):
                    y = self.px_pos(0, b)[1]
                    if y1 - 1e-3 <= y <= y0 + 1e-3:
                        g.add(seg(V(x0, y), V(x1, y), AMBER, 0.95 * o * grid, 3))
        # the rebuild: 6 of every 10 pixels drop out (ROSE)
        o = fade(t, tWatch - 0.1, tFrom - 0.1, 0.4)
        if o > 0.01:
            k = sm((t - tFour + 0.1) / 1.0)
            c0 = V(5.15, 2.6)
            keep = {0, 3, 6, 8}
            for idx in range(10):
                i, j = idx % 5, idx // 5
                col = hexc(_PX[13 + j, 20 + i])
                p = c0 + V((i - 2) * 0.42, -j * 0.42)
                if idx in keep:
                    g.add(Square(0.36, stroke_width=0, fill_color=col, fill_opacity=o).move_to(p))
                else:
                    drop = c01((t - tFour - 0.5) / 0.9)
                    q = p + V(0, -1.6 * drop ** 2)
                    g.add(Square(0.36, stroke_width=0, fill_color=col, fill_opacity=o * (1 - k)).move_to(q))
                    g.add(Square(0.36, stroke_color=ROSE, stroke_width=3, stroke_opacity=o * k * (1 - drop), fill_color=ROSE,
                                 fill_opacity=0.35 * o * k * (1 - drop)).move_to(q))
            g.add(txt("KEEP 4 IN 10", 18, ROSE, o * k, c0 + V(0, 0.45)))
            res = "3840 × 2160" if k < 0.5 else f"{STATS['eye_px'][0]} × {STATS['eye_px'][1]}"
            g.add(txt(res, 30, ICE if k < 0.5 else ROSE, o, V(-3.75, 3.0), SERIF), txt("THE REAL FRAME (A CROP)", 18, DIM, o, V(-3.75, 2.55)))
        # the couch views: both at the eye's limit
        o = sm((t - tFrom + 0.15) / 0.5)
        if o > 0.01:
            m = sm((t - tNothing + 0.75) / 0.75)
            for s, lab, col in ((-1, "FULL 4K", ICE), (1, "REBUILT FROM 4 IN 10", ROSE)):
                g.add(txt(lab, 22, col, o * (1 - m), V(s * lerp(3.3, 0, m), 2.65)))
            g.add(txt("AS YOUR EYE GETS THEM FROM THE SOFA (MAGNIFIED)", 18, DIM, o * (1 - m), V(0, -1.65)))
            os_ = sm((t - tNothing) / 0.3)
            if os_ > 0.01:
                s = 1 + 0.25 * bump(t, tNothing, 0.5)
                lab = txt("SAME", 84, AMBER, os_, V(0, 3.05), SERIF).scale(s)
                g.add(halo(lab.get_center(), 1.3, AMBER, 0.3 * os_), lab)
            om = sm((t - tThats + 0.1) / 0.5)
            if om > 0.01:
                d = STATS["eye_4k_vs_eye_rebuilt"]["mean_abs_0_255"]
                g.add(pill(f"MEASURED: THEY DIFFER BY {d:.1f} / 255 ON AVERAGE", V(0, -1.7), om, INK, 20))
        return g

    def sw_at(self, key):
        def fn(t):
            w, S = cue, self.S
            tWatch, tFour, tFrom, tNothing = w("switch_off", "Watch"), w("switch_off", "four"), w("switch_off", "From"), w("switch_off", "nothing")
            if not (tWatch - 0.3 <= t < S["walk"] + 0.7):
                return None
            big = fade(t, tWatch - 0.1, tFrom - 0.2, 0.4)
            swap = sm((t - tFour - 0.6) / 0.8)
            couch = sm((t - tFrom + 0.15) / 0.5)
            m = sm((t - tNothing + 0.75) / 0.75)
            if key == "raw4k":
                return V(0, 0.35), 4.0, big * (1 - swap)
            if key == "rawrebuilt":
                return V(0, 0.35), 4.0, big * swap
            if key == "eye4k":
                return V(lerp(-3.3, 0, m), 0.5), 3.4, couch
            if key == "eyerebuilt":
                return V(lerp(3.3, 0, m), 0.5), 3.4, couch
            return None
        return fn

    # ---------------------------------------------------------------- colour
    def colour(self, t):
        w, S = cue, self.S
        tYel, tFifty, tBarely, tVideo, tBright, tBlock, tSo, tFull, tAnd = (w("colour", "yellow"), w("colour", "fifty-three"),
            w("colour", "Barely"), w("colour", "Video"), w("colour", "brightness"), w("colour", "block"), w("colour", "So"),
            w("colour", "Full"), w("colour", "And", 2))
        g = VGroup()
        # gratings (images): frames, labels, where each fades
        o = 1 - sm((t - tVideo + 0.2) / 0.5)
        gw = 10.4
        if o > 0.01:
            for y, lab, rate, col, t_in, fc in ((1.75, "BLACK / WHITE", "94 PER DEGREE", INK, -1, FC_BW),
                                                (-0.35, "YELLOW / VIOLET", "53 PER DEGREE", LIME, tYel, FC_YV)):
                oi = o * (1 if t_in < 0 else sm((t - t_in + 0.2) / 0.5))
                if oi <= 0.01:
                    continue
                g.add(box(V(0, y), gw + 0.12, gw * 180 / 1400 + 0.12, BG, 0, col, oi, 2.5, r=0.03))
                g.add(txt(lab, 22, col, oi, V(-gw / 2, y + 1.0), edge=LEFT))
                if t_in < 0:
                    g.add(txt(rate, 22, col, oi, V(gw / 2, y + 1.0), edge=RIGHT))
                else:
                    k = sm((t - tFifty) / 0.8)
                    if k > 0.01:
                        g.add(txt(f"{int(round(53 * k))} PER DEGREE", 22, col, oi * sm((t - tFifty + 0.2) / 0.3), V(gw / 2, y + 1.0), edge=RIGHT))
                x = -gw / 2 + gw * fc
                ob = oi * sm((t - (tBarely if t_in > 0 else tYel) + 0.2) / 0.4)
                if ob > 0.01:
                    g.add(seg(V(x, y - 0.78), V(x, y - 0.58), col, ob, 3), txt("BLURS OUT", 16, col, ob, V(x, y - 0.95)))
            ob = o * sm((t - tBarely + 0.2) / 0.4)
            if ob > 0.01:
                g.add(txt("COARSER → FINER", 18, DIM, o, V(0, -1.65)))
        # real pixels: brightness for every pixel, colour per 2x2 block, recombined (4:2:0)
        o = sm((t - tVideo + 0.1) / 0.6)
        if o > 0.01:
            cell = 0.42
            split = sm((t - tBright + 0.3) / 0.9) * (1 - sm((t - tFull - 0.7) / 0.9))
            rec = sm((t - tFull - 0.6) / 0.9)
            def patch(arr, c, op, blocks=False):
                pg = VGroup()
                for j in range(8):
                    for i in range(8):
                        p = c + V((i - 3.5) * cell, (3.5 - j) * cell)
                        pg.add(Square(cell * 0.92, stroke_width=0, fill_color=hexc(arr[j, i]), fill_opacity=op).move_to(p))
                if blocks:
                    for bj in range(4):
                        for bi in range(4):
                            p = c + V((2 * bi - 3) * cell, (3 - 2 * bj) * cell)
                            pg.add(Square(2 * cell, stroke_color=LIME, stroke_width=2.5, stroke_opacity=op, fill_opacity=0).move_to(p))
                return pg
            c = V(0, 0.45)
            dx = 3.4 * split
            base = C_REC if rec > 0.5 else C_RGB
            if split < 0.02:
                g.add(patch(base, c, o))
                g.add(txt("REAL 4K PIXELS" if rec < 0.5 else "WHAT 4K VIDEO STORES, PUT BACK TOGETHER", 20, ICE if rec < 0.5 else INK, o, c + V(0, 2.05)))
            else:
                g.add(patch(C_LUMA, c + V(-dx, 0), o))
                g.add(patch(C_CHROMA, c + V(dx, 0), o, blocks=sm((t - tBlock + 0.3) / 0.5) > 0.5))
                g.add(txt("BRIGHTNESS: EVERY PIXEL", 20, INK, o * split, c + V(-dx, 2.05)))
                ob = o * split * sm((t - tBlock + 0.3) / 0.5)
                g.add(txt("COLOUR: ONE PER BLOCK OF 4", 20, LIME, ob, c + V(dx, 2.05)))
                of = o * split * sm((t - tFull + 0.2) / 0.4)
                if of > 0.01:
                    g.add(pill("COLOUR = 1920 × 1080: FULL HD", c + V(dx, -2.05), of, LIME, 20))
            oa = sm((t - tAnd + 0.1) / 0.5)
            if oa > 0.01:
                g.add(pill("4:2:0 · USED BY ALMOST ALL STREAMED 4K", c + V(0, -2.05), oa, INK, 20))
        return g

    def grating_at(self, which):
        def fn(t):
            w = cue
            a, b = self.spans["colour"]
            if not (a <= t < b):
                return None
            o = 1 - sm((t - w("colour", "Video") + 0.2) / 0.5)
            if which == "yv":
                o *= sm((t - w("colour", "yellow") + 0.2) / 0.5)
                return V(0, -0.35), 10.4 * 180 / 1400, o
            return V(0, 1.75), 10.4 * 180 / 1400, o
        return fn

    # ---------------------------------------------------------------- try it: your own couch
    def try_it(self, t):
        w, S = cue, self.S
        tMeas, tWidth, tDiv, tThat, tAbove, tSofa, tTwo = (w("try_it", "Measure"), w("try_it", "width"), w("try_it", "Divide"),
            w("try_it", "That"), w("try_it", "Above"), w("try_it", "sofa"), w("try_it", "two"))
        g = VGroup()
        park = sm((t - tDiv + 0.3) / 1.1)
        pg = VGroup(self.plan(1.0))
        tvc, eye = P(0, S_Z, CY), P(0, EYE3[2], EYE3[1])
        k = sm((t - tMeas + 0.1) / 1.1)
        if k > 0.01:
            end = eye + (tvc - eye) * k
            pg.add(seg(eye, end, "#E8C547", 0.95, 5), disc(eye, 0.09, AMBER, 1))
            pg.add(pill("DISTANCE", (eye + tvc) / 2 + V(1.05, 0), sm((t - tMeas - 0.3) / 0.4), "#E8C547", 22))
        k = sm((t - tWidth + 0.3) / 0.8)
        if k > 0.01:
            a, b = P(-TVW / 2, S_Z - 0.18, CY), P(TVW / 2, S_Z - 0.18, CY)
            pg.add(seg(a, a + (b - a) * k, "#E8C547", 0.95, 5))
            pg.add(pill("WIDTH", (a + b) / 2 + V(0, 0.42), sm((t - tWidth) / 0.4), "#E8C547", 22))
        pg.scale(lerp(1, 0.6, park), about_point=ORIGIN).shift(V(-3.6, 0.15) * park)
        g.add(pg)
        # the dial
        o = sm((t - tDiv + 0.1) / 0.6)
        if o > 0.01:
            c, R = V(3.0, -0.35), 2.35
            ang = lambda v: PI * (1 - v / 4)
            pt = lambda v, r: c + r * V(math.cos(ang(v)), math.sin(ang(v)))
            g.add(Arc(radius=R, start_angle=0, angle=PI, arc_center=c, stroke_color=AXIS, stroke_width=10, stroke_opacity=o))
            ob = sm((t - tAbove + 0.2) / 0.6) * o
            if ob > 0.01:
                band = Arc(radius=R, start_angle=0, angle=ang(1.5), arc_center=c, stroke_color=AMBER, stroke_width=12, stroke_opacity=ob)
                g.add(glow(band, AMBER, 0.18, 0.5 * ob), band)
                g.add(txt("4K PAST YOUR EYE", 20, AMBER, ob, pt(3.35, R + 0.95)))
            for i in range(9):
                v = i / 2
                g.add(seg(pt(v, R - 0.18), pt(v, R + 0.18), INK, o * (0.9 if i % 2 == 0 else 0.5), 2.5 if i % 2 == 0 else 1.5))
                if i % 2 == 0 or i == 3:
                    g.add(txt(f"{v:g}", 22 if i % 2 == 0 else 18, AMBER if i == 3 and ob > 0.5 else INK, o, pt(v, R - 0.5), SERIF))
            g.add(txt("DISTANCE ÷ WIDTH", 26, "#E8C547", o, c + V(0, R + 1.05)))
            on = sm((t - tSofa + 0.4) / 0.4)
            if on > 0.01:
                v = lerp(0.0, 2.25, sm((t - tSofa) / (tTwo - tSofa + 0.3)))
                tip = pt(v, R - 0.35)
                g.add(seg(c, tip, INK, on, 5), disc(c, 0.12, INK, on))
                ov = sm((t - tTwo + 0.2) / 0.4)
                if ov > 0.01:
                    g.add(pill("OUR CASE: 9 FT ÷ 4 FT ≈ 2.25", c + V(0, -0.65), ov, AMBER, 22))
        return g

    # ---------------------------------------------------------------- images
    def images(self):
        self.image(PUB / "tv4k_frame.jpg", self.tv_photo_at, 4)
        for key in ("raw4k", "rawrebuilt", "eye4k", "eyerebuilt"):
            self.image(ASSETS / f"sw_{key}.png", self.sw_at(key), 4 if key.startswith("raw") else (4 if key == "eye4k" else 5),
                       nearest=key.startswith("raw"))
        self.image(GRATE_BW, self.grating_at("bw"), 4)
        self.image(GRATE_YV, self.grating_at("yv"), 4)
