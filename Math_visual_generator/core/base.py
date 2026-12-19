"""Shared scene engine for the math/physics series (extracted from v3).

A video's scene.py does `from base import *` and subclasses BaseScene.
Manim runs with cwd = the video folder, so build/narration.json is read
from there: animations fire on the spoken word via cue(section, word).

- Frame-exact clock: every play is quantised to whole frames and counted
  in self.frame, so picture and audio cannot drift apart.
- World camera: three trackers (centre x/y, log zoom). World objects map their
  math-space points through P()/Pv() each frame (worldify / always_redraw).
- Frame camera (shot / punch / pin): moves the whole rendered frame like a
  real camera, keyframed in time, so it works for screen-space scenes too.
- Fire-and-forget effects (timed, flash, shockwave, callout) are driven by
  the clock and consume no timeline.
- till() prints OVERRUN when a cue is reached late; render.py surfaces it.
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path

import numpy as np
from manim import *

VIDEO = Path.cwd()
NARR = json.loads((VIDEO / "build" / "narration.json").read_text(encoding="utf-8"))
END = NARR["end"]
BEAT = 60 / NARR.get("bpm", 128)
BAR = 4 * BEAT
PH = {p["id"]: p["start"] for p in NARR["phrases"]}
ANCHOR = NARR.get("anchor", 0.0)  # a downbeat: the beat grid is ANCHOR + k·BEAT

# Per-video look: script.json "style" overrides any of these, so each episode
# can have its own palette, fonts and backdrop (the defaults are "ember & ice").
STYLE = json.loads((VIDEO / "script.json").read_text(encoding="utf-8")).get("style", {})
_PAL = {"BG": "#0B0E14", "INK": "#ECE8E1", "DIM": "#6F7889", "GRID": "#1A2230", "AXIS": "#3A4558",
        "AMBER": "#FFB13B", "ICE": "#5FD4FF", "ROSE": "#FF5C8A", "LIME": "#9BE564"}
_PAL.update(STYLE.get("palette", {}))
BG, INK, DIM, GRID, AXIS = _PAL["BG"], _PAL["INK"], _PAL["DIM"], _PAL["GRID"], _PAL["AXIS"]
AMBER, ICE, ROSE, LIME = _PAL["AMBER"], _PAL["ICE"], _PAL["ROSE"], _PAL["LIME"]
MATH_FONT = STYLE.get("math_font", "Cambria")
MONO = STYLE.get("mono_font", "Consolas")
CALLOUT_POS = np.array([0, -2.45, 0])  # the bottom band belongs to the captions


import functools


@functools.lru_cache(maxsize=None)
def cue(pid: str, word: str, k: int = 1) -> float:
    """Absolute start time of the k-th spoken occurrence of word in a section."""
    words = next(p for p in NARR["phrases"] if p["id"] == pid)["words"]
    norm = lambda s: "".join(ch for ch in s.lower() if ch.isalnum() or ch == "'")
    hits = [w["start"] for w in words if norm(word) in [norm(t) for t in w["text"].split()]]
    if len(hits) < k:
        raise KeyError(f"cue {pid}:{word}#{k} not in narration")
    return hits[k - 1]


def ease(x: float) -> float:
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def gate(t, a, b, c, d) -> float:
    """0 → 1 over a..b, hold, 1 → 0 over c..d."""
    if t <= a or t >= d:
        return 0.0
    return ease((t - a) / (b - a)) if t < b else (ease((d - t) / (d - c)) if t > c else 1.0)


def bump(t, t0, dur=0.5) -> float:
    """0 → 1 → 0 over dur from t0 (a nudge, a blink)."""
    a = (t - t0) / dur
    return math.sin(PI * a) if 0 < a < 1 else 0.0


def _layout_warp():
    """Fixed times in a scene are written against build/layout_ref.json (a frozen narration: `narrate.py --freeze`).
    R(t) maps them word by word onto the current narration, so re-narrating (a script tweak, new pacing) keeps every
    camera move and swap on its words. Without a layout_ref, R is the identity."""
    ref_path = VIDEO / "build" / "layout_ref.json"
    if not ref_path.exists():
        return None
    ref = json.loads(ref_path.read_text(encoding="utf-8"))
    xs, ys = [0.0], [0.0]
    for p, q in zip(ref["phrases"], NARR["phrases"]):
        for u, v in zip(p["words"], q["words"]):
            if u["start"] > xs[-1] and v["start"] > ys[-1]:
                xs.append(u["start"])
                ys.append(v["start"])
    xs.append(ref["end"])
    ys.append(END)
    return np.array(xs), np.array(ys)


_WARP = _layout_warp()


def R(t: float) -> float:
    return t if _WARP is None else float(np.interp(t, *_WARP))


def is_light() -> bool:
    c = ManimColor(BG).to_rgb()
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2] > 0.5


class Actor:
    """A clock-driven token (a guest, a planet, a card): keyframed moves and colour changes, read with at(t).
    Pure function of time, so it is chunk-safe. Draw it inside a redraw()."""

    def __init__(self, pos, color=INK):
        self.p0 = np.array([pos[0], pos[1], 0.0])
        self.moves, self.colors = [], [(-1e9, color)]

    def mv(self, t0: float, t1: float, to, lift: float = 0.0):
        """Glide to `to` between t0 and t1; lift > 0 hops (an arc of that height)."""
        self.moves.append((t0, t1, np.array([to[0], to[1], 0.0]), lift))
        self.moves.sort(key=lambda m: m[0])
        return self

    def tint(self, t: float, color):
        self.colors.append((t, color))
        self.colors.sort(key=lambda c: c[0])
        return self

    def color(self, t: float):
        return [c for tc, c in self.colors if tc <= t][-1]

    def at(self, t: float) -> np.ndarray:
        p = self.p0
        for t0, t1, to, lift in self.moves:
            if t < t0:
                break
            if t >= t1:
                p = to
                continue
            a = ease((t - t0) / (t1 - t0))
            return p + (to - p) * a + np.array([0, lift * math.sin(PI * a), 0])
        return p


def next_beat(t: float, every: int = 1) -> float:
    """First beat (or every-th beat) of the music grid at or after t."""
    step = BEAT * every
    return ANCHOR + math.ceil((t - ANCHOR) / step - 1e-9) * step


def speech_end(pid: str) -> float:
    return next(p for p in NARR["phrases"] if p["id"] == pid)["words"][-1]["end"]


def mt(markup: str, size: float = 60, color=INK) -> MarkupText:
    return MarkupText(markup, font=MATH_FONT, font_size=size, color=color)


_TEXT_CACHE: dict = {}


def mono(s: str, size: float = 40, color=INK) -> Text:
    key = (s, size, color)
    if key not in _TEXT_CACHE:
        _TEXT_CACHE[key] = Text(s, font=MONO, font_size=size, color=color)
    return _TEXT_CACHE[key].copy()


_GLYPHS: dict = {}


def glyphs(s: str, size: float = 40, color=INK, font: str = MONO, weight: str | None = None) -> VMobject:
    """Text for per-frame redraws (always_redraw): the outlines are cached as
    one point array, so each call is a cheap VMobject, not a Text deepcopy
    (~90 ms each). One mobject, so no per-letter indexing."""
    key = (s, size, font) if weight is None else (s, size, font, weight)
    if key not in _GLYPHS:
        kw = {} if weight is None else {"weight": weight}
        pts = [m.points for m in Text(s, font=font, font_size=size, **kw).family_members_with_points()]
        _GLYPHS[key] = np.concatenate(pts) if pts else np.zeros((0, 3))
    m = VMobject(fill_color=color, fill_opacity=1, stroke_width=0)
    m.set_points(_GLYPHS[key].copy())
    m.label = s
    return m


def redraw(fn) -> VGroup:
    """always_redraw without become(): swap in the fresh mobject. become()
    point-aligns old and new every frame, which dominates frame time once a
    redraw holds text outlines or many paths."""
    box = VGroup()

    def upd(m):
        # A play() snapshots its "moving" family when it starts and keeps
        # drawing those mobjects: empty the swapped-out ones, or they ghost.
        # (So fn() must return fresh mobjects, never ones it reuses.)
        for old in m.submobjects:
            for sm in old.get_family():
                sm.points = np.zeros((0, 3))
        m.remove(*m.submobjects)
        m.add(fn())

    box.add_updater(upd)
    upd(box)
    return box


def with_glow(mob: VMobject, color, width: float, opacity: float = 1.0) -> VGroup:
    # One soft halo; the bloom post-pass does the rest.
    halo = mob.copy().set_fill(opacity=0).set_stroke(color, width * 3.2, opacity=0.10 * opacity)
    mob.set_stroke(color, width, opacity=opacity)
    return VGroup(halo, mob)


# ---------- depth & light: soft edges without a blur (Cairo has none) ----------
def soft_halo(mob: Mobject, color, reach: float, opacity: float, layers: int = 6) -> VGroup:
    """Stacked translucent copies of mob's outline, each a little wider: together a gaussian-like soft edge.
    reach is in scene units; opacity is the total at the centre."""
    pts = [m.points for m in mob.family_members_with_points()]
    if not pts:
        return VGroup()
    filled = any(m.get_fill_opacity() > 0 for m in mob.family_members_with_points())
    pts = np.concatenate(pts)
    a = 1 - (1 - opacity) ** (1 / layers)  # per-layer alpha so the stacked centre reaches `opacity`
    g = VGroup()
    for i in range(layers, 0, -1):
        layer = VMobject()
        layer.set_points(pts.copy())
        layer.set_fill(color, a if filled else 0)
        layer.set_stroke(color, width=200 * reach * (i / layers) ** 1.6, opacity=a)  # Cairo: 1 unit = 0.01, both sides
        layer.joint_type = LineJointType.ROUND  # mitred joins spike out of sharp glyph corners
        g.add(layer)
    return g


def shadow(mob: Mobject, offset=(0.05, -0.09), reach: float = 0.12, opacity: float = 0.5, color="#000000") -> VGroup:
    """A soft drop shadow: put it behind mob (VGroup(shadow(m), m)) so the object sits on the surface."""
    return soft_halo(mob, color, reach, opacity).shift([offset[0], offset[1], 0])


def glow(mob: Mobject, color=None, reach: float = 0.22, strength: float = 0.35) -> VGroup:
    """Light the object emits: a coloured halo for behind it (VGroup(glow(m), m))."""
    if color is None:
        fam = mob.family_members_with_points()
        color = fam[0].get_fill_color() if fam and fam[0].get_fill_opacity() > 0 else fam[0].get_stroke_color()
    return soft_halo(mob, color, reach, strength)


def lit(mob: Mobject, color=None, reach: float = 0.22, strength: float = 0.35) -> VGroup:
    return VGroup(glow(mob, color, reach, strength), mob)


def grounded(mob: Mobject, offset=(0.05, -0.09), reach: float = 0.12, opacity: float = 0.5) -> VGroup:
    return VGroup(shadow(mob, offset, reach, opacity), mob)


def segments(a: np.ndarray, b: np.ndarray, **style) -> VMobject:
    """Many straight segments as one multi-path VMobject (numpy-built)."""
    quads = np.stack([a, a + (b - a) / 3, a + 2 * (b - a) / 3, b], axis=1).reshape(-1, 3)
    m = VMobject(**style)
    if len(quads):
        m.set_points(quads)
    return m


def background_png() -> str:
    from PIL import Image

    h, w = config.pixel_height, config.pixel_width
    tex = STYLE.get("bg_texture", "plain")
    import hashlib

    keys = ("bg_texture", "bg_inner", "bg_outer", "bg_center", "bg_spread", "bg_grid", "bg_nebula_a", "bg_nebula_b", "bg_plaster", "bg_band")
    sig = hashlib.sha1(json.dumps({k: STYLE.get(k) for k in keys}, sort_keys=True).encode()).hexdigest()[:8]
    path = VIDEO / "build" / f"bg_{w}x{h}_{tex}_{sig}.png"  # palette changes must not reuse a stale image
    if not path.exists():
        rng = np.random.default_rng(7)
        yy, xx = np.mgrid[0:h, 0:w]
        cx, cy = STYLE.get("bg_center", [0.55, 0.45])
        r = np.sqrt(((xx - w * cx) / w) ** 2 + ((yy - h * cy) / h) ** 2 * 0.8)
        inner, outer = np.array(STYLE.get("bg_inner", [22, 27, 38])), np.array(STYLE.get("bg_outer", [6, 7, 11]))
        t = np.clip(r / STYLE.get("bg_spread", 0.75), 0, 1)[..., None] ** 1.3
        img = inner * (1 - t) + outer * t + rng.normal(0, 2.0, (h, w, 1))
        if tex == "felt":  # short random fibres: a soft directional noise, not a flat gradient
            from scipy.ndimage import gaussian_filter
            fib = gaussian_filter(rng.normal(0, 1, (h, w)), sigma=(0.6, 2.2)) + gaussian_filter(rng.normal(0, 1, (h, w)), sigma=(2.2, 0.6))
            img = img * (1 + 0.09 * fib / fib.std())[..., None]
        elif tex == "mottled":  # large soft clouds of light and shade
            from scipy.ndimage import gaussian_filter
            cl = gaussian_filter(rng.normal(0, 1, (-(-h // 8), -(-w // 8))), sigma=6)
            cl = np.kron(cl / cl.std(), np.ones((8, 8)))[:h, :w]
            img = img * (1 + 0.10 * gaussian_filter(cl, 4))[..., None]
        elif tex == "paper":  # fine isotropic grain with faint fibres
            from scipy.ndimage import gaussian_filter
            g = gaussian_filter(rng.normal(0, 1, (h, w)), 0.8) + 0.5 * gaussian_filter(rng.normal(0, 1, (h, w)), (0.5, 4))
            img = img * (1 + 0.016 * g / g.std())[..., None]
        elif tex == "grid":  # a faint drafting grid, every ~1 scene unit
            step = w / 14.2
            line = (np.minimum((xx % step), step - xx % step) < 1.0) | (np.minimum((yy % step), step - yy % step) < 1.0)
            img = img + line[..., None] * np.array(STYLE.get("bg_grid", [10, 14, 20]))
        elif tex == "lines":  # fine horizontal lines, like a monitor
            img = img * (1 - 0.05 * ((yy // max(1, h // 360)) % 2))[..., None]
        elif tex == "stars":  # deep space: faint two-tone nebula clouds + a resolution-independent star field
            from scipy.ndimage import gaussian_filter
            k = h / 1080
            for tint, seed, sig in ((STYLE.get("bg_nebula_a", [34, 52, 110]), 3, 9), (STYLE.get("bg_nebula_b", [80, 36, 92]), 5, 6)):
                r2 = np.random.default_rng(seed)
                cl = gaussian_filter(r2.normal(0, 1, (-(-h // 16), -(-w // 16))), sigma=sig)
                cl = np.kron(np.clip(cl / cl.std() - 0.4, 0, None), np.ones((16, 16)))[:h, :w]
                cl = gaussian_filter(cl, 6 * k)
                img = img + (0.28 * cl / max(cl.max(), 1e-6))[..., None] * np.array(tint)
            sr = np.random.default_rng(21)
            n = int(1700 * w * h / (1920 * 1080))
            sx, sy = sr.uniform(0, w, n), sr.uniform(0, h, n)
            mag = sr.pareto(2.2, n) * 0.18 + 0.08  # most faint, a few bright
            col = np.array([[255, 236, 214], [214, 228, 255], [255, 255, 255]])[sr.integers(0, 3, n)]
            star = np.zeros((h, w, 3))
            for x, y, m, c in zip(sx, sy, np.minimum(mag, 1.6), col):
                rad = max(0.6, (0.7 + 1.4 * m) * k)
                x0, x1, y0, y1 = int(max(0, x - 3 * rad)), int(min(w, x + 3 * rad + 1)), int(max(0, y - 3 * rad)), int(min(h, y + 3 * rad + 1))
                gy, gx = np.mgrid[y0:y1, x0:x1]
                star[y0:y1, x0:x1] += np.exp(-((gx - x) ** 2 + (gy - y) ** 2) / (2 * (rad * 0.55) ** 2))[..., None] * c * min(m, 1.0) * 0.8
            img = img + star
        if STYLE.get("bg_plaster"):  # a lit plaster wall: soft blotches + fine trowel grain (magenta: 2D on the room's wall)
            from scipy.ndimage import gaussian_filter
            k, amt = h / 1080, float(STYLE["bg_plaster"])
            big = gaussian_filter(rng.normal(0, 1, (h, w)), 38 * k); big /= big.std()
            mid = gaussian_filter(rng.normal(0, 1, (h, w)), (3 * k, 9 * k)); mid /= mid.std()
            fine = gaussian_filter(rng.normal(0, 1, (h, w)), 0.9 * k); fine /= fine.std()
            img = img * (1 + amt * (0.07 * big + 0.03 * mid + 0.022 * fine))[..., None]
        if STYLE.get("bg_band"):  # the rainbow band's glow spilling down the wall from above the frame
            from scipy.ndimage import gaussian_filter
            b = STYLE["bg_band"]  # {"y": 0..1 of height, "x0", "x1": 0..1, "o": strength}
            band = np.zeros((h, w, 3))
            stops = np.array([[255, 40, 20], [255, 150, 0], [240, 240, 30], [40, 230, 80], [30, 120, 255], [120, 40, 255]], float)
            x0, x1 = int(b["x0"] * w), int(b["x1"] * w)
            f = np.clip((xx[0] - x0) / max(1, x1 - x0), 0, 1)
            col = np.stack([np.interp(f * 5, np.arange(6), stops[:, j]) for j in range(3)], -1)
            inside = ((xx[0] >= x0) & (xx[0] <= x1)).astype(float)
            yb = int(b["y"] * h)
            band[max(0, yb - int(0.02 * h)):yb + int(0.02 * h)] = (col * inside[:, None])[None]
            band = gaussian_filter(band, (0.09 * h, 0.05 * w, 0))
            img = img + band / max(band.max(), 1e-6) * 255 * float(b.get("o", 0.12))
        Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(path)
    return str(path)


_TEXT_TYPES = (Text, MarkupText, SingleStringMathTex)


def _texts(mobs):
    """Text-like mobjects (Text, Tex, glyphs), without descending into their letters."""
    for m in mobs:
        if getattr(m, "qa_ok", False):  # marked by scene.world(): part of a world that runs past the frame
            continue
        if isinstance(m, _TEXT_TYPES) or hasattr(m, "label"):
            yield m
        else:
            yield from _texts(m.submobjects)


def _label(m) -> str:
    s = getattr(m, "label", None) or getattr(m, "text", None) or getattr(m, "tex_string", None) or type(m).__name__
    return " ".join(str(s).split())[:40]


class BaseScene(MovingCameraScene):
    # ================= infrastructure =================
    def setup(self):
        self.fps = config.frame_rate
        self.frame = 0
        self.events: list[dict] = []
        self.dead: list[Mobject] = []  # finished fire-and-forget effects, removed at the next play

    def init_stage(self, cam=complex(0, 0), u=1.0):
        self.camera.background_image = background_png()
        self.camera.init_background()
        self.camera.reset()
        self.clock = ValueTracker(0)
        self.clock.add_updater(lambda m, dt: m.increment_value(dt))
        self.add(self.clock)
        self.cam_x, self.cam_y, self.cam_lu = ValueTracker(cam.real), ValueTracker(cam.imag), ValueTracker(math.log(u))
        self.add(self.cam_x, self.cam_y, self.cam_lu)
        self.shake_t0, self.shake_amp = -10.0, 0.0
        self.shots: list[tuple] = []     # (t0, dur, centre, log width, rate, track)
        self.punches: list[tuple] = []   # (t0, amount, life, shake)
        self.drift = float(STYLE.get("camera_drift", 0.0))
        self.frame_cam = self.camera.frame
        self.frame_cam.add_updater(lambda f: self._frame_at(self.t()))
        self.add(self.frame_cam)
        if STYLE.get("dust", True):
            self.dust_layer = self.dust()
            self.add(self.dust_layer)

    def finish_stage(self):
        self.till(END)
        (VIDEO / "build" / "events.json").write_text(json.dumps({"duration": self.now(), "events": self.events}, indent=1),
                                                     encoding="utf-8")

    def play(self, *anims, run_time=None, **kw):
        if run_time is None:
            run_time = max(getattr(a, "run_time", 1.0) for a in anims)
        k = max(1, round(run_time * self.fps))
        if self.dead:
            self.remove(*self.dead)
            self.dead.clear()
        # (k - 0.5)/fps makes Manim render exactly k frames (it uses arange).
        self.clock.set_value(self.frame / self.fps)
        super().play(*anims, run_time=(k - 0.5) / self.fps, **kw)
        self.frame += k
        log = os.environ.get("EULER_PLAY_LOG")
        if log:
            with open(log, "a") as fh:
                fh.write(f"{k / self.fps:.5f}\n")

    def now(self) -> float:
        return self.frame / self.fps

    # ---------- text-clip log (read by qa.py) ----------
    def update_mobjects(self, dt: float):
        super().update_mobjects(dt)
        log = os.environ.get("EULER_TEXT_LOG")
        if not log or self.renderer.skip_animations or not hasattr(self, "frame_cam"):
            return
        t = self.t()
        if t < getattr(self, "_text_next", 0.0):
            return
        self._text_next = t + 0.25
        f = self.frame_cam
        cx, cy = f.get_center()[:2]
        hw, hh = f.width / 2, f.height / 2
        eps, band = 0.004 * f.width, cy - hh + 0.11 * f.height
        lines = []
        for m in _texts(self.mobjects):
            if not m.has_points() and not m.family_members_with_points():
                continue
            if max((sm.get_fill_opacity() for sm in m.family_members_with_points()), default=0) < 0.3:
                continue
            l, r, top, bot = m.get_left()[0], m.get_right()[0], m.get_top()[1], m.get_bottom()[1]
            if r < cx - hw or l > cx + hw or bot > cy + hh or top < cy - hh:
                continue  # fully off screen
            name = _label(m)
            if l < cx - hw - eps or r > cx + hw + eps or top > cy + hh + eps or bot < cy - hh - eps:
                lines.append(f"CLIP {t:.2f} {name}")
            elif bot < band:
                lines.append(f"BAND {t:.2f} {name}")
        if lines:
            with open(log, "a", encoding="utf-8") as fh:
                fh.write("\n".join(lines) + "\n")

    def till(self, t: float, *anims, **kw):
        k = round(t * self.fps) - self.frame
        if k <= 0:
            if anims:
                raise RuntimeError(f"timeline overrun: wanted {t:.3f}, at {self.now():.3f}")
            if k < -1:
                print(f"OVERRUN till {t:.3f} reached at {self.now():.3f}", flush=True)
            return
        if anims:
            self.play(*anims, run_time=k / self.fps, **kw)
        else:
            self.wait(k / self.fps)

    def at(self, t: float, *anims, dur: float, **kw):
        """Wait until t, then play anims for dur seconds."""
        self.till(t)
        self.play(*anims, run_time=dur, **kw)

    def sfx(self, kind: str, at: float | None = None, **params):
        self.events.append({"t": round(self.now() if at is None else at, 4), "kind": kind, **params})

    def t(self) -> float:
        return self.clock.get_value()

    def beat_pulse(self, amp=0.35) -> float:
        return 1 + amp * math.exp(-((self.t() - ANCHOR) % BEAT) / 0.09)

    # ---------- camera ----------
    def u(self) -> float:
        return math.exp(self.cam_lu.get_value())

    def c(self) -> complex:
        c = complex(self.cam_x.get_value(), self.cam_y.get_value())
        age = self.t() - self.shake_t0
        if 0 <= age < 0.6:
            amp = self.shake_amp * math.exp(-age * 7) / self.u()
            c += complex(math.sin(age * 71), math.cos(age * 53)) * amp
        return c

    def P(self, z) -> np.ndarray:
        d = (complex(z) - self.c()) * self.u()
        return np.array([d.real, d.imag, 0.0])

    def Pv(self, zs) -> np.ndarray:
        zs = np.asarray(zs, dtype=complex)
        d = (zs - self.c()) * self.u()
        return np.stack([d.real, d.imag, np.zeros(len(zs))], axis=1)

    def cam(self, c: complex, u: float):
        return [self.cam_x.animate.set_value(c.real), self.cam_y.animate.set_value(c.imag),
                self.cam_lu.animate.set_value(math.log(u))]

    def cam_set(self, c: complex, u: float):
        self.cam_x.set_value(c.real)
        self.cam_y.set_value(c.imag)
        self.cam_lu.set_value(math.log(u))

    # ---------- frame camera: a real camera over the whole picture ----------
    def shot(self, t: float, focus=ORIGIN, zoom: float = 1.0, dur: float = 1.2, rate=None, track: bool = False):
        """From time t, glide the frame over dur seconds to frame `focus` at `zoom` (1 = full frame, 2 = 2x closer).
        focus: a point or a Mobject (its centre now; with track=True it follows the mobject every frame)."""
        if isinstance(focus, Mobject):
            c = focus if track else focus.get_center().copy()
        else:
            c = np.zeros(3)
            c[:len(focus)] = focus  # (x, y) or (x, y, z)
        self.shots.append((t, max(dur, 1e-3), c, math.log(config.frame_width / zoom), rate or rate_functions.ease_in_out_cubic, track))
        self.shots.sort(key=lambda s: s[0])

    def wide(self, t: float, dur: float = 1.2, rate=None):
        self.shot(t, ORIGIN, 1.0, dur, rate)

    def punch(self, t: float, amount: float = 0.06, life: float = 0.55, shake: float = 0.0):
        """A quick push-in (and optional shake) that settles back: the camera reacting to a hit."""
        self.punches.append((t, amount, life, shake))

    def _shot_state(self, t: float):
        c, lw = np.zeros(3), math.log(config.frame_width)
        for t0, dur, target, tlw, rate, track in self.shots:
            if t < t0:
                break
            a = float(rate(min(1.0, (t - t0) / dur)))
            tc = target.get_center() if track else target
            c, lw = c + (tc - c) * a, lw + (tlw - lw) * a
        return c, lw

    def _frame_at(self, t: float):
        c, lw = self._shot_state(t)
        w = math.exp(lw)
        if self.drift:  # slow handheld breathing: the frame is never perfectly dead
            k = self.drift * w / config.frame_width
            c = c + np.array([0.05 * math.sin(0.37 * t) + 0.02 * math.sin(1.1 * t + 1), 0.035 * math.sin(0.29 * t + 2), 0]) * k
            w *= 1 + 0.012 * self.drift * math.sin(0.21 * t)
        for t0, amount, life, shake in self.punches:
            age = t - t0
            if 0 <= age < life * 3:
                env = min(1.0, age / 0.07) * math.exp(-max(0.0, age - 0.07) / (life / 3))
                w *= 1 - amount * env
                if shake:
                    c = c + np.array([math.sin(age * 71), math.cos(age * 53), 0]) * shake * env * w / config.frame_width
        f = self.frame_cam
        f.set(width=w)
        f.move_to(c)

    def pin(self, mob: Mobject) -> Mobject:
        """Keep mob fixed on screen (a HUD element: counters, labels) while the frame camera moves."""
        home, base_w = mob.get_center().copy(), config.frame_width
        last = [1.0]

        def upd(m):
            s = self.frame_cam.width / base_w
            m.scale(s / last[0])
            last[0] = s
            m.move_to(self.frame_cam.get_center() + home * s)

        mob.add_updater(upd)
        return mob

    def shake(self, amp=0.12):
        self.shake_t0, self.shake_amp = self.now(), amp

    def worldify(self, base: VMobject) -> VMobject:
        """Copy of a math-space mobject that follows the camera every frame."""
        m = base.copy()
        pairs = list(zip(m.family_members_with_points(), base.family_members_with_points()))

        def upd(mm):
            u, c = self.u(), self.c()
            off = np.array([c.real, c.imag, 0.0])
            for a, b in pairs:
                a.points = (b.points - off) * u

        m.add_updater(upd)
        upd(m)
        return m

    def anchored(self, mob: Mobject, z, direction=ORIGIN, buff=0.14) -> Mobject:
        if np.allclose(direction, 0):
            mob.add_updater(lambda m: m.move_to(self.P(z)))
        else:
            mob.add_updater(lambda m: m.next_to(self.P(z), direction, buff=buff))
        return mob

    # ---------- fire-and-forget effects (consume no timeline) ----------
    def timed(self, mob: Mobject, t_in: float, t_out: float | None = None, fade=0.35, rise=0.15) -> Mobject:
        """Opacity (and a small rise) driven by the clock between t_in and t_out."""
        base = mob.copy()
        last = [None]

        def upd(m):
            t = self.t()
            a = np.clip((t - t_in) / fade, 0, 1)
            if t_out is not None:
                a = min(a, np.clip((t_out - t) / fade, 0, 1))
            a = float(rate_functions.smooth(a))
            if a != last[0]:  # rebuilding is the costly part: only when it changes
                m.become(base.copy().shift(DOWN * rise * (1 - a)).set_opacity(a))
                last[0] = a
            if t_out is not None and t > t_out + fade:
                m.clear_updaters()
                self.dead.append(m)

        mob.add_updater(upd)
        upd(mob)
        self.add(mob)
        return mob

    def flash(self, mob: Mobject, color, life=0.6, grow=2.0):
        hollow = isinstance(mob, VMobject) and mob.get_fill_opacity() == 0
        base = mob.copy().clear_updaters().set_color(color)
        if hollow:
            base.set_fill(opacity=0)
        ghost = base.copy()
        t0 = self.now()

        def upd(m):
            a = np.clip((self.t() - t0) / life, 0, 1)
            g = base.copy().scale(1 + (grow - 1) * rate_functions.ease_out_cubic(a))
            g.set_stroke(opacity=1 - a)
            if not hollow:
                g.set_fill(opacity=1 - a)
            m.become(g)
            if a >= 1:
                m.clear_updaters()
                self.dead.append(m)

        ghost.add_updater(upd)
        self.add(ghost)

    def ring_burst(self, point: np.ndarray, color=ROSE, rings=2, reach=3.2):
        """Screen-space shockwave rings from a fixed point."""
        t0 = self.now()
        for k in range(rings):
            ring = Circle(radius=0.1, color=color, stroke_width=4).move_to(point)

            def upd(m, k=k):
                a = np.clip((self.t() - t0 - 0.12 * k) / 0.9, 0, 1)
                r = 0.1 + rate_functions.ease_out_cubic(a) * (reach + 1.2 * k)
                m.become(Circle(radius=r, color=color, stroke_width=4 * (1 - a) + 0.5).move_to(point).set_stroke(opacity=1 - a))
                if a >= 1:
                    m.clear_updaters()
                    self.dead.append(m)

            ring.add_updater(upd)
            self.add(ring)

    def transition(self, t: float, kind: str | None = None, dur: float = 0.8, at=ORIGIN, color=None, accent=None,
                   sfx: str | None = None, **sfx_params) -> float:
        """A section change drawn over everything, on screen (it follows the frame camera).
        kind: wipe (left to right), wipe_up, shutter (top and bottom close), iris (closes on `at`, a screen point),
        dip (fade through the background). Default: script.json style "transition" (else "dip").
        The screen is fully covered from t + 0.42·dur to t + 0.58·dur: do camera cuts and content swaps inside that
        window. Returns its middle, t + dur/2."""
        kind = kind or STYLE.get("transition", "dip")
        color = color or STYLE.get("transition_color", BG)
        accent = accent or AMBER
        FW, FH = config.frame_width, config.frame_height
        at = np.array([at[0], at[1], 0.0])

        def cover(a: float) -> float:
            """0 → 1 (covered) → 0: close over 42 %, hold, open over the last 42 %."""
            if a < 0.42:
                return rate_functions.ease_in_cubic(a / 0.42)
            if a <= 0.58:
                return 1.0
            return 1 - rate_functions.ease_out_cubic((a - 0.58) / 0.42)

        def fx():
            a = (self.t() - t) / dur
            g = VGroup()
            if not 0 <= a <= 1:
                return g
            c = cover(a)
            closing = a < 0.5
            if kind == "dip":
                g.add(Rectangle(width=FW + 1, height=FH + 1, stroke_width=0, fill_color=color, fill_opacity=c))
            elif kind in ("wipe", "wipe_up"):
                # built for a left-to-right sweep across length L, then turned for wipe_up
                L, M = (FW, FH) if kind == "wipe" else (FH, FW)
                w, slant = L * 1.15 + 2.0, 1.6 * L / FW
                x = (-L / 2 - w / 2 - slant) + (L + w + 2 * slant) * (c / 2 if closing else 1 - c / 2)
                pts = [[x - w / 2 - slant, -M / 2 - 1, 0], [x + w / 2 - slant, -M / 2 - 1, 0],
                       [x + w / 2 + slant, M / 2 + 1, 0], [x - w / 2 + slant, M / 2 + 1, 0]]
                panel = Polygon(*pts, stroke_width=0, fill_color=color, fill_opacity=1)
                edge = VGroup(Line(pts[0], pts[3]), Line(pts[1], pts[2])).set_stroke(accent, 3)
                part = VGroup(glow(edge, accent, 0.18, 0.5), panel, edge)
                if kind == "wipe_up":
                    part.rotate(PI / 2, about_point=ORIGIN)
                g.add(part)
            elif kind == "shutter":
                h = (FH / 2 + 0.3) * c
                for sgn in (1, -1):
                    y = sgn * (FH / 2 + 0.6 - h / 2 - 0.3)
                    blade = Rectangle(width=FW + 1, height=h + 0.6, stroke_width=0, fill_color=color, fill_opacity=1)
                    blade.move_to([0, y, 0])
                    lip = Line([-FW / 2 - 1, y - sgn * (h / 2 + 0.3), 0], [FW / 2 + 1, y - sgn * (h / 2 + 0.3), 0])
                    lip.set_stroke(accent, 3, opacity=min(1, 4 * c * (1 - c) + 0.2))
                    g.add(blade, glow(lip, accent, 0.15, 0.4), lip)
            elif kind == "iris":
                R = math.hypot(FW, FH) / 2 + np.linalg.norm(at[:2]) + 0.2
                r = max(0.0, R * (1 - c))
                if r > 0.02:
                    rim = Circle(radius=r).move_to(at).set_stroke(accent, 3, opacity=min(1, 3 * c)).set_fill(opacity=0)
                    g.add(glow(rim, accent, 0.15, 0.45), rim)
                iris_r = r
            # map screen space onto the frame camera
            f = self.frame_cam
            k = f.width / FW
            g.scale(k, about_point=ORIGIN).shift(f.get_center())
            if kind == "iris":  # a circle with a 30-unit stroke covers everything outside r (strokes don't scale)
                big = 30.0 * k
                hole = Circle(radius=iris_r * k + big / 2).move_to(f.get_center() + at * k)
                g.add_to_back(hole.set_stroke(color, width=big * 100).set_fill(opacity=0))
            g.set_z_index(80)
            return g

        self.add(redraw(fx))
        if sfx:
            self.sfx(sfx, at=t + 0.3 * dur, **sfx_params)
        return t + dur / 2

    # ---------- shared scene helpers ----------
    def run_to(self, t: float, step: float = 3.0):
        """till() in short steps, so the parallel renderer can split long waits."""
        while self.now() + step < t:
            self.till(self.now() + step)
        self.till(t)

    def win(self, mob: Mobject, t_in: float, t_out: float | None = None, fade: float = 0.35) -> Mobject:
        """Fade a mobject in/out by the clock, scaling each part's own opacity (safe for lit()/grounded() groups)."""
        fam = [m for m in mob.get_family() if isinstance(m, VMobject)]
        base = [(m.get_fill_opacity(), m.get_stroke_opacity()) for m in fam]
        last = [None]

        def upd(m):
            t = self.t()
            a = ease((t - t_in) / fade)
            if t_out is not None:
                a = min(a, ease((t_out - t) / fade))
            a = round(a, 3)
            if a != last[0]:
                last[0] = a
                for sm, (f, s) in zip(fam, base):
                    sm.set_fill(opacity=f * a, family=False)
                    sm.set_stroke(opacity=s * a, family=False)
            if t_out is not None and t > t_out + fade:
                m.clear_updaters()
                self.dead.append(m)

        mob.add_updater(upd)
        upd(mob)
        self.add(mob)
        return mob

    def card(self, mob: Mobject, pad=(0.8, 0.42), fill=None) -> VGroup:
        """A soft panel behind mob (a rule card like "n → n+1", an inset): lighter than a light background, a
        subtle lift on a dark one."""
        if fill is None:
            fill = interpolate_color(ManimColor(BG), ManimColor(WHITE), 0.55) if is_light() else \
                interpolate_color(ManimColor(BG), ManimColor(INK), 0.1)
        c = RoundedRectangle(corner_radius=0.2, width=mob.width + pad[0], height=mob.height + pad[1],
                             fill_color=fill, fill_opacity=0.94, stroke_width=0).move_to(mob)
        return VGroup(shadow(c, (0.03, -0.06), 0.1, 0.25 if is_light() else 0.45), c, mob)

    def hud(self, mob: Mobject, t_in: float, t_out: float | None, fade: float = 0.25) -> Mobject:
        """A rule card pinned on screen: the step just shown, summed up in symbols (it appears AFTER the action)."""
        return self.win(self.pin(self.card(mob)), t_in, t_out, fade)

    def counter(self, t0: float, t1: float, v0: float, v1: float, pos, size: float = 64, color=None, fmt="{:,.0f}",
                fade: float = 0.3, t_out: float | None = None, end_color=None, glow: bool = True, log: bool = False,
                font: str = MONO) -> VGroup:
        """Template (core/SHOT_LIBRARY.md): a number counting v0 -> v1 over t0..t1, eased (log=True: through orders of
        magnitude), fading in over `fade` before t0 and out after t_out; on landing it turns end_color and glows.
        fmt is a format string or a function of the value. Returns the redraw group (already added; pin() it for HUD)."""
        color = AMBER if color is None else color
        end_color = color if end_color is None else end_color

        def fn():
            t = self.t()
            a = ease((t - t0 + fade) / fade) if t_out is None else gate(t, t0 - fade, t0, t_out, t_out + fade)
            if a <= 0:
                return VGroup()
            k = ease((t - t0) / max(1e-6, t1 - t0))
            v = 10 ** (math.log10(v0) + (math.log10(v1) - math.log10(v0)) * k) if log else v0 + (v1 - v0) * k
            s = fmt(v) if callable(fmt) else fmt.format(v)
            g = glyphs(s, size, end_color if k >= 1 else color, font).move_to(pos)
            if k >= 1 and glow and a > 0.999:
                return lit(g, end_color, 0.25, 0.35)
            return g.set_opacity(a)

        box = redraw(fn)
        self.add(box)
        return box

    def world(self, mob: Mobject) -> Mobject:
        """Mark world text the camera may crop on purpose (door numbers down a corridor, a ruler's ticks), so the
        text-clip check in qa.py ignores it. Never use it on signs, labels, rule cards or numbers the viewer reads."""
        mob.qa_ok = True
        return mob

    def screen(self, g: Mobject) -> Mobject:
        """Map a screen-space group onto the frame camera (for redraw() content that must stay on screen)."""
        f = self.frame_cam
        return g.scale(f.width / config.frame_width, about_point=ORIGIN).shift(f.get_center())

    def hit(self, t: float, at=ORIGIN, color=AMBER, power: float = 1.0, sparks: bool = True, ring: bool = True,
            flash: bool = True, punch: bool = True, sfx: str | None = None, seed: int = 0, **sfx_params):
        """A big moment, all fire-and-forget at time t: a light flash, a shockwave ring, sparks and a camera punch
        (plus an optional sound). power scales everything. Keep these rare: 3-5 per video, on the hit words."""
        P0 = np.zeros(3)
        if isinstance(at, Mobject):
            P0 = at.get_center().copy()
        else:
            P0[:len(at)] = at
        rng = np.random.default_rng(seed + int(t * 1000))
        n = int(28 * power)
        ang = rng.uniform(0, TAU, n)
        reach = rng.uniform(0.9, 2.1, n) * power
        dirs = np.stack([np.cos(ang), np.sin(ang), np.zeros(n)], 1)

        def fx():
            age = self.t() - t
            g = VGroup()
            if age < 0 or age > 1.0:
                return g
            if flash and age < 0.5:
                a = age / 0.5
                for k in range(4, 0, -1):  # concentric discs = a cheap radial gradient
                    r = (0.5 + 2.4 * rate_functions.ease_out_cubic(a)) * power * k / 4
                    g.add(Circle(radius=r, stroke_width=0, fill_color=color, fill_opacity=0.10 * (1 - a) ** 2).move_to(P0))
            if ring and age < 0.75:
                a = age / 0.75
                r = 0.25 + 2.8 * power * rate_functions.ease_out_cubic(a)
                g.add(Circle(radius=r, stroke_color=color, stroke_width=7 * (1 - a) + 0.5, stroke_opacity=(1 - a) ** 1.2,
                             fill_opacity=0).move_to(P0))
            if sparks and age < 0.85:
                a = age / 0.85
                head = P0 + dirs * (reach * rate_functions.ease_out_cubic(a))[:, None] + np.array([0, -0.5 * a * a, 0])
                tail = head - dirs * (0.28 * (1 - a) + 0.03)
                op = (1 - a) ** 1.5
                g.add(segments(tail, head, stroke_color=color, stroke_width=7, stroke_opacity=0.25 * op))
                g.add(segments(tail, head, stroke_color=WHITE, stroke_width=2.2, stroke_opacity=op))
            return g.set_z_index(50)  # above the scene's layers, below transitions (80)

        self.add(redraw(fx))
        if punch:
            self.punch(t, 0.05 * power, shake=0.035 * power)
        if sfx:
            self.sfx(sfx, at=t, **sfx_params)

    def callout(self, text: str, t_in: float, t_out: float, color=INK, size=34, pos=CALLOUT_POS):
        lab = mt(text, size, color).move_to(pos)
        pill = RoundedRectangle(corner_radius=0.25, width=lab.width + 0.8, height=lab.height + 0.45,
                                fill_color=BG, fill_opacity=0.7, stroke_width=0).move_to(lab)
        return self.timed(VGroup(pill, lab), t_in, t_out)

    def pulsing_dot(self, color, radius=0.085) -> VGroup:
        core = Dot(radius=radius, color=color)
        halo = Dot(radius=radius * 2.6, color=color).set_opacity(0.2)
        g = VGroup(halo, core)
        base = halo.width
        g.add_updater(lambda m: m[0].set(width=base * self.beat_pulse()))
        return g

    def dust(self) -> VGroup:
        rng = np.random.default_rng(11)
        motes = VGroup()
        for _ in range(60):
            d = Dot(point=[rng.uniform(-7.4, 7.4), rng.uniform(-4.2, 4.2), 0], radius=rng.uniform(0.008, 0.024),
                    color=[INK, ICE, AMBER][rng.integers(3)]).set_opacity(rng.uniform(0.05, 0.22))
            vel = np.array([rng.uniform(-0.05, 0.05), rng.uniform(0.02, 0.09), 0])

            def drift(m, dt, vel=vel):
                m.shift(vel * dt)
                x, y = m.get_center()[:2]
                if y > 4.3:
                    m.shift(DOWN * 8.6)
                if abs(x) > 7.5:
                    m.shift(RIGHT * (-15 if x > 0 else 15))

            d.add_updater(drift)
            motes.add(d)
        return motes

    def grid_base(self) -> VMobject:
        xs, ys = np.arange(-7, 8), np.arange(-5, 7)
        a = [np.array([x, -5, 0.0]) for x in xs if x != 0] + [np.array([-7, y, 0.0]) for y in ys if y != 0]
        b = [np.array([x, 6, 0.0]) for x in xs if x != 0] + [np.array([7, y, 0.0]) for y in ys if y != 0]
        return segments(np.array(a), np.array(b), stroke_color=GRID, stroke_width=1.3)
