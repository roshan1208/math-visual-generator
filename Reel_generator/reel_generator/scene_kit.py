"""Drawing kit handed to LLM-authored scenes (the "art director" output).

A bespoke scene is code defining `def draw(K, t, u):` where K is a `Kit`,
t is seconds into the scene and u = t / duration (0..1). The kit draws onto a
1080x1920 canvas that already has the brand background and faint ambient dots;
every helper takes an `alpha` so scenes can fade/stagger elements with
easing. Coordinates are pixels, origin top-left. Everything is deterministic.

SAFE ZONES (portrait): keep the hero between y=300 and y=1280. A kicker pill
sits at y~190 and burned-in captions occupy y~1300-1500; YouTube UI covers
the bottom 250px and the right 130px edge below y=1100.
"""
from __future__ import annotations

import math
import random

import numpy as np
from PIL import Image, ImageDraw

from reel_generator import procedural as P
from reel_generator.scene_parts import Parts
from reel_generator.scene_templates import Templates

W, H = P.W, P.H


class Kit(Parts, Templates):
    W, H = W, H
    CX = W // 2
    CY = P.HERO_CY           # vertical centre of the hero zone
    TOP, BOTTOM = 300, 1280  # hero safe zone
    MIN_TEXT = 44            # smaller text is unreadable on a phone; sizes are clamped up

    def __init__(self, palette: dict, seed: int = 5):
        self._look = P.Look(palette)
        L = self._look
        self.bg, self.accent, self.blue, self.cream, self.dim = L.bg, L.accent, L.blue, L.text, L.dim
        self.panel, self.border = L.panel, L.border
        self.seed = seed
        self._bg_img = P.make_bg(L)
        self.img: Image.Image = self._bg_img.copy()
        self.d = ImageDraw.Draw(self.img, "RGBA")
        self.t = self.u = 0.0

    # ----- frame lifecycle (called by the renderer, not by scenes) -----
    def begin(self, t: float, u: float):
        self.t, self.u = t, u
        self.boxes = []
        self.img = self._bg_img.copy()
        P.dots(self.img, self._look, self.seed, t, 40)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def begin_on(self, frame, t: float, u: float):
        """Start a frame on top of existing footage (RGB array) instead of the brand background: used for overlays."""
        self.t, self.u = t, u
        self.boxes = []
        self.img = Image.fromarray(frame).convert("RGB")
        self.d = ImageDraw.Draw(self.img, "RGBA")

    # ----- maths -----
    clamp = staticmethod(P.clamp)
    lerp = staticmethod(P.lerp)
    mix = staticmethod(P.mix)
    ease = staticmethod(P.ease)
    ease_out = staticmethod(P.ease_out)

    @staticmethod
    def ease_back(x: float) -> float:
        """Overshoots then settles: pops elements in with life."""
        x = P.clamp(x)
        c1, c3 = 1.70158, 2.70158
        return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

    @staticmethod
    def step(u: float, a: float, b: float) -> float:
        """0 before a, eased 0..1 between a and b, 1 after b."""
        return P.ease((u - a) / max(b - a, 1e-6))

    @staticmethod
    def pulse(t: float, hz: float = 1.0) -> float:
        return 0.5 + 0.5 * math.sin(t * hz * math.tau)

    def rng(self, salt: int = 0) -> random.Random:
        return random.Random(self.seed * 1000 + salt)

    def colour(self, c):
        """Accepts an RGB tuple or one of 'accent','blue','text'(cream),'dim','bg','panel','border'."""
        if isinstance(c, str):
            return self.cream if c == "text" else getattr(self, c)
        return tuple(c)

    # ----- primitives -----
    def rect(self, x0, y0, x1, y1, fill=None, outline=None, width=2, radius=0, alpha=1.0, shadow=True):
        if shadow and radius and fill is not None and alpha > 0.3:   # layered soft shadow = depth
            for i in range(4):
                self.d.rounded_rectangle([x0 - i * 3, y0 + 5 + i * 5, x1 + i * 3, y1 + 9 + i * 6], radius=radius + i * 3,
                                         fill=(0, 0, 0, int(26 * alpha)))
        f = P.rgba(self.colour(fill), alpha) if fill is not None else None
        o = P.rgba(self.colour(outline), alpha) if outline is not None else None
        if radius:
            self.d.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=f, outline=o, width=width)
        else:
            self.d.rectangle([x0, y0, x1, y1], fill=f, outline=o, width=width)

    def gradient_rect(self, x0, y0, x1, y1, top, bottom, radius=24, alpha=1.0):
        """Vertical gradient (top->bottom colours) rounded rectangle with a soft shadow: glossy, dimensional cards."""
        w, h = int(x1 - x0), int(y1 - y0)
        if w < 4 or h < 4 or alpha <= 0.01:
            return
        for i in range(4):
            self.d.rounded_rectangle([x0 - i * 3, y0 + 5 + i * 5, x1 + i * 3, y1 + 9 + i * 6], radius=radius + i * 3,
                                     fill=(0, 0, 0, int(26 * alpha)))
        c1, c2 = np.array(self.colour(top), np.float32), np.array(self.colour(bottom), np.float32)
        g = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
        arr = np.broadcast_to(c1 * (1 - g) + c2 * g, (h, w, 3)).astype(np.uint8)
        tile = Image.fromarray(arr, "RGB")
        mask = Image.new("L", (w, h), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=int(255 * alpha))
        self.img.paste(tile, (int(x0), int(y0)), mask)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def circle(self, x, y, r, fill=None, outline=None, width=2, alpha=1.0):
        f = P.rgba(self.colour(fill), alpha) if fill is not None else None
        o = P.rgba(self.colour(outline), alpha) if outline is not None else None
        self.d.ellipse([x - r, y - r, x + r, y + r], fill=f, outline=o, width=width)

    def line(self, x0, y0, x1, y1, color="text", width=4, alpha=1.0):
        self.d.line([x0, y0, x1, y1], fill=P.rgba(self.colour(color), alpha), width=int(width))

    def poly(self, points, fill=None, outline=None, width=2, alpha=1.0):
        f = P.rgba(self.colour(fill), alpha) if fill is not None else None
        self.d.polygon(points, fill=f)
        if outline is not None:
            self.d.line(list(points) + [points[0]], fill=P.rgba(self.colour(outline), alpha), width=int(width))

    def arrow(self, x0, y0, x1, y1, color="text", width=6, alpha=1.0, head=26):
        self.line(x0, y0, x1, y1, color, width, alpha)
        ang = math.atan2(y1 - y0, x1 - x0)
        pts = [(x1, y1), (x1 - head * math.cos(ang - 0.45), y1 - head * math.sin(ang - 0.45)),
               (x1 - head * math.cos(ang + 0.45), y1 - head * math.sin(ang + 0.45))]
        self.poly(pts, fill=color, alpha=alpha)

    def glow(self, x, y, r, color="accent", alpha=0.5):
        P.paste_glow(self.img, self.colour(color), x, y, r, alpha)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def sphere(self, x, y, r, glow=1.0):
        P.sphere(self.img, self._look, x, y, r, glow)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def card(self, cx, cy, w, h, title=None, alpha=1.0, radius=28):
        """Panel centred on (cx, cy). Returns (x0, y0, x1, y1) of the panel."""
        x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
        self.rect(x0, y0, x1, y1, fill=self.panel, outline=self.border, width=2, radius=radius, alpha=0.94 * alpha)
        if title:
            self.d.text((x0 + 28, y0 + 18), str(title), font=P.font(26), fill=P.rgba(self.dim, alpha))
        return x0, y0, x1, y1

    # ----- text -----
    def text(self, s, x, y, size=56, color=None, alpha=1.0, anchor="mm", bold=True, mono=False, shadow=True):
        """Draw text; `*word*` segments use the accent colour. Anchor like PIL ('mm','la','ra'...)."""
        if alpha <= 0.01:
            return
        size = max(int(size), 30 if mono else self.MIN_TEXT)
        f = P.font(size, "mono" if mono else ("bold" if bold else "body"))
        base = self.colour(color) if color is not None else self.cream
        parts = P.parse_markup(str(s), base, self.accent)
        total = sum(self.d.textlength(p, font=f) for p, _ in parts)
        h_anchor = anchor[0]
        x0 = x - total / 2 if h_anchor == "m" else (x - total if h_anchor == "r" else x)
        v = anchor[1] if len(anchor) > 1 else "m"
        if alpha > 0.4:                             # recorded for the overlap/clipping score
            top = y - size * 0.5 if v == "m" else (y - size if v in "bds" else y)
            self.boxes.append((x0, top, x0 + total, top + size))
        for p, c in parts:
            if shadow:
                self.d.text((x0 + 3, y + 3), p, font=f, fill=(0, 0, 0, int(alpha * 140)), anchor="l" + v)
            self.d.text((x0, y), p, font=f, fill=P.rgba(c, alpha), anchor="l" + v)
            x0 += self.d.textlength(p, font=f)

    def wrap(self, s, size=56, max_w=900, bold=True):
        f = P.font(max(int(size), self.MIN_TEXT), "bold" if bold else "body")
        return P.wrap_text(self.d, str(s).replace("*", ""), f, max_w)

    def paragraph(self, s, x, y, size=56, max_w=900, gap=1.25, color=None, alpha=1.0):
        """Wrapped, centred text block whose first line is centred at y. Returns block height."""
        size = max(int(size), self.MIN_TEXT)
        words, lines = str(s).split(" "), []
        f = P.font(size, "bold")
        cur = []
        for w in words:
            if cur and self.d.textlength(" ".join(cur + [w]).replace("*", ""), font=f) > max_w:
                lines.append(" ".join(cur))
                cur = [w]
            else:
                cur.append(w)
        lines.append(" ".join(cur))
        for i, line in enumerate(lines):
            self.text(line, x, y + i * size * gap, size, color, alpha)
        return len(lines) * size * gap

    def typed(self, s, x, y, start=0.0, cps=14.0, size=72, color=None, cursor=True):
        """The signature motif: letters appear one by one, newest glows accent then settles.
        `*word*` segments settle to the accent colour instead of the base colour."""
        size = max(int(size), self.MIN_TEXT)
        f = P.font(size, "bold")
        base = self.colour(color) if color is not None else self.cream
        chars = []   # (char, settle colour)
        for part, col in P.parse_markup(str(s), base, self.accent):
            chars += [(ch, col) for ch in part]
        shown = int(P.clamp((self.t - start) * cps, 0, len(chars)))
        total = sum(self.d.textlength(ch, font=f) for ch, _ in chars)
        cx = x - total / 2
        for i, (ch, col) in enumerate(chars[:shown]):
            age = self.t - start - i / cps
            self.d.text((cx, y), ch, font=f, fill=P.mix(self.accent, col, age / 0.45), anchor="lm")
            cx += self.d.textlength(ch, font=f)
        if cursor and (shown < len(chars) or int(self.t * 2) % 2 == 0) and self.t >= start:
            self.d.rectangle([cx + 6, y - size * 0.45, cx + 14, y + size * 0.45], fill=self.accent)

    def pill(self, s, x, y, size=34, color="accent", alpha=1.0):
        size = max(int(size), 34)
        f = P.font(size, "bold")
        w = self.d.textlength(s, font=f)
        self.rect(x - w / 2 - 28, y - size * 0.9, x + w / 2 + 28, y + size * 0.9, fill=self.bg, outline=color, width=3,
                  radius=size, alpha=alpha)
        self.text(s, x, y, size, color, alpha, shadow=False)

    # ----- icons (centred, drawn from primitives) -----
    def icon(self, name, x, y, size=120, color="text", alpha=1.0, fill=None):
        c = self.colour(color)
        w = max(3, int(size * 0.07))
        s = size / 2
        o = lambda: P.rgba(c, alpha)
        d = self.d
        fl = P.rgba(self.colour(fill), alpha) if fill is not None else None
        if name == "person":
            d.ellipse([x - s * .32, y - s * .95, x + s * .32, y - s * .31], outline=o(), width=w, fill=fl)
            d.arc([x - s * .8, y - s * .15, x + s * .8, y + s * 1.5], 180, 360, fill=o(), width=w)
        elif name == "chat":
            d.rounded_rectangle([x - s, y - s * .75, x + s, y + s * .5], radius=s * .35, outline=o(), width=w, fill=fl)
            d.polygon([(x - s * .5, y + s * .5), (x - s * .6, y + s * .95), (x - s * .1, y + s * .5)], fill=o())
            for k in (-.4, 0, .4):
                d.ellipse([x + k * s - w, y - s * .12 - w, x + k * s + w, y - s * .12 + w], fill=o())
        elif name == "doc":
            d.rounded_rectangle([x - s * .65, y - s, x + s * .65, y + s], radius=s * .12, outline=o(), width=w, fill=fl)
            for k in (-.45, -.1, .25, .6):
                d.line([x - s * .38, y + k * s, x + s * .38, y + k * s], fill=o(), width=max(2, w // 2))
        elif name == "search":
            d.ellipse([x - s * .85, y - s * .85, x + s * .35, y + s * .35], outline=o(), width=w, fill=fl)
            d.line([x + s * .22, y + s * .22, x + s * .9, y + s * .9], fill=o(), width=w + 2)
        elif name == "gear":
            for k in range(8):
                a = k * math.pi / 4
                d.line([x + math.cos(a) * s * .62, y + math.sin(a) * s * .62, x + math.cos(a) * s, y + math.sin(a) * s], fill=o(), width=w * 2)
            d.ellipse([x - s * .65, y - s * .65, x + s * .65, y + s * .65], outline=o(), width=w, fill=fl)
            d.ellipse([x - s * .25, y - s * .25, x + s * .25, y + s * .25], outline=o(), width=w)
        elif name == "lock":
            d.rounded_rectangle([x - s * .7, y - s * .15, x + s * .7, y + s * .9], radius=s * .15, outline=o(), width=w, fill=fl)
            d.arc([x - s * .45, y - s * .95, x + s * .45, y + s * .35], 180, 360, fill=o(), width=w)
            d.ellipse([x - w, y + s * .25 - w, x + w, y + s * .25 + w], fill=o())
        elif name == "heart":
            pts = []
            for k in range(60):
                a = k / 60 * math.tau
                pts.append((x + s * .06 * 16 * math.sin(a) ** 3 / 1.05,
                            y - s * .06 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 1.05))
            d.polygon(pts, outline=o(), fill=fl or None)
            d.line(pts + [pts[0]], fill=o(), width=w)
        elif name == "star":
            pts = []
            for k in range(10):
                r = s if k % 2 == 0 else s * .42
                a = -math.pi / 2 + k * math.pi / 5
                pts.append((x + math.cos(a) * r, y + math.sin(a) * r))
            d.polygon(pts, fill=fl)
            d.line(pts + [pts[0]], fill=o(), width=w)
        elif name == "check":
            d.line([x - s * .7, y, x - s * .2, y + s * .55, x + s * .75, y - s * .6], fill=o(), width=w * 2, joint="curve")
        elif name == "cross":
            d.line([x - s * .6, y - s * .6, x + s * .6, y + s * .6], fill=o(), width=w * 2)
            d.line([x - s * .6, y + s * .6, x + s * .6, y - s * .6], fill=o(), width=w * 2)
        elif name == "bolt":
            pts = [(x + s * .2, y - s), (x - s * .5, y + s * .1), (x - s * .02, y + s * .1), (x - s * .25, y + s), (x + s * .55, y - s * .2), (x + s * .05, y - s * .2)]
            d.polygon(pts, fill=fl or o())
        elif name == "globe":
            d.ellipse([x - s, y - s, x + s, y + s], outline=o(), width=w, fill=fl)
            d.ellipse([x - s * .45, y - s, x + s * .45, y + s], outline=o(), width=max(2, w // 2))
            d.line([x - s, y, x + s, y], fill=o(), width=max(2, w // 2))
            d.arc([x - s, y - s * .55, x + s, y + s * .55], 0, 180, fill=o(), width=max(2, w // 2))
        elif name == "book":
            d.rounded_rectangle([x - s * .95, y - s * .7, x + s * .95, y + s * .7], radius=s * .1, outline=o(), width=w, fill=fl)
            d.line([x, y - s * .7, x, y + s * .7], fill=o(), width=w)
        elif name == "database":
            for k in (-.6, 0, .6):
                d.ellipse([x - s * .8, y + k * s - s * .25, x + s * .8, y + k * s + s * .25], outline=o(), width=w, fill=fl)
            d.line([x - s * .8, y - s * .6, x - s * .8, y + s * .6], fill=o(), width=w)
            d.line([x + s * .8, y - s * .6, x + s * .8, y + s * .6], fill=o(), width=w)
        elif name == "chip":
            d.rounded_rectangle([x - s * .6, y - s * .6, x + s * .6, y + s * .6], radius=s * .1, outline=o(), width=w, fill=fl)
            d.rectangle([x - s * .25, y - s * .25, x + s * .25, y + s * .25], outline=o(), width=max(2, w // 2))
            for k in (-.35, 0, .35):
                d.line([x + k * s, y - s * .6, x + k * s, y - s * .95], fill=o(), width=w)
                d.line([x + k * s, y + s * .6, x + k * s, y + s * .95], fill=o(), width=w)
                d.line([x - s * .6, y + k * s, x - s * .95, y + k * s], fill=o(), width=w)
                d.line([x + s * .6, y + k * s, x + s * .95, y + k * s], fill=o(), width=w)
        elif name == "clock":
            d.ellipse([x - s, y - s, x + s, y + s], outline=o(), width=w, fill=fl)
            d.line([x, y, x, y - s * .6], fill=o(), width=w)
            d.line([x, y, x + s * .4, y + s * .2], fill=o(), width=w)
        elif name == "cloud":
            for cx_, cy_, r in ((-.45, .1, .5), (.1, -.2, .6), (.55, .15, .45)):
                d.ellipse([x + cx_ * s - r * s, y + cy_ * s - r * s, x + cx_ * s + r * s, y + cy_ * s + r * s], fill=o())
            d.rectangle([x - s * .8, y + s * .1, x + s, y + s * .65], fill=o())
        elif name == "phone":
            d.rounded_rectangle([x - s * .5, y - s, x + s * .5, y + s], radius=s * .18, outline=o(), width=w, fill=fl)
            d.line([x - s * .15, y - s * .8, x + s * .15, y - s * .8], fill=o(), width=w)
        elif name == "eye":
            d.arc([x - s, y - s * .6, x + s, y + s * .6], 200, 340, fill=o(), width=w)
            d.arc([x - s, y - s * .6, x + s, y + s * .6], 20, 160, fill=o(), width=w)
            d.ellipse([x - s * .3, y - s * .3, x + s * .3, y + s * .3], outline=o(), width=w, fill=fl)
        else:
            raise ValueError(f"unknown icon {name!r}")

    ICONS = ("person chat doc search gear lock heart star check cross bolt globe book database chip clock cloud phone eye").split()


# ---------- running LLM-authored scene code ----------

FORBIDDEN = ("import ", "__", "open(", "exec(", "eval(", "subprocess", "os.", "sys.", "compile(", "globals", "getattr", "setattr")


def _is_template_call(code: str) -> bool:
    """True for the generated one-liner `def draw(K,t,u): K.tpl_x(t,u,<literal params>)` and nothing else."""
    import ast
    try:
        tree = ast.parse(code)
        fn = tree.body[0]
        call = fn.body[0].value
        if len(tree.body) != 1 or len(fn.body) != 1 or fn.name != "draw":
            return False
        if not (isinstance(call.func, ast.Attribute) and call.func.attr.startswith("tpl_")
                and isinstance(call.func.value, ast.Name) and call.func.value.id == "K"):
            return False
        ast.literal_eval(call.args[2])
        return len(call.args) == 3 and not call.keywords
    except Exception:
        return False


def compile_scene(code: str):
    """Exec scene code in a tight namespace; returns its `draw` function."""
    low = code
    if not _is_template_call(code):          # template calls are verified structurally, not by substring
        for bad in FORBIDDEN:
            if bad in low:
                raise ValueError(f"scene code uses forbidden construct {bad!r}")
    ns: dict = {"math": math, "random": random, "np": np, "__builtins__": {
        "range": range, "len": len, "min": min, "max": max, "abs": abs, "int": int, "float": float, "str": str,
        "enumerate": enumerate, "zip": zip, "sorted": sorted, "sum": sum, "round": round, "list": list, "tuple": tuple,
        "dict": dict, "bool": bool, "reversed": reversed, "any": any, "all": all, "isinstance": isinstance}}
    exec(code, ns)
    fn = ns.get("draw")
    if not callable(fn):
        raise ValueError("scene code must define `def draw(K, t, u):`")
    return fn


def bloom(img: Image.Image, strength: float = 0.55) -> Image.Image:
    """Cheap cinematic bloom: blur the bright parts at quarter resolution and add them back."""
    from PIL import ImageFilter

    small = img.resize((W // 4, H // 4), Image.BILINEAR)
    arr = np.asarray(small).astype(np.float32)
    keep = np.clip((arr.max(-1) - 140) / 100, 0, 1)[..., None]
    glow = Image.fromarray((arr * keep).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7)).resize((W, H), Image.BILINEAR)
    out = np.asarray(img).astype(np.float32) + strength * np.asarray(glow).astype(np.float32)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def make_frame_fn(code: str, palette: dict, duration: float, seed: int = 5):
    draw = compile_scene(code)
    K = Kit(palette, seed)

    def frame(t):
        K.begin(t, P.clamp(t / duration))
        draw(K, t, P.clamp(t / duration))
        return bloom(K.img)
    return frame


def validate_scene(code: str, palette: dict, duration: float = 6.0, seed: int = 5) -> None:
    """Render a handful of frames; raise if it crashes, is too slow, is empty, or never moves."""
    import time

    frame = make_frame_fn(code, palette, duration, seed)
    base = Kit(palette, seed)
    samples, refs, slow = [], [], 0.0
    for u in (0.04, 0.3, 0.6, 0.95):
        base.begin(u * duration, u)           # blank frame at the same instant: ambient dots cancel out
        refs.append(np.asarray(base.img).astype(np.int16))
        t0 = time.time()
        img = np.asarray(frame(u * duration)).astype(np.int16)
        slow = max(slow, time.time() - t0)
        samples.append(img)
    if slow > 1.5:
        raise ValueError(f"scene too slow ({slow:.1f}s per frame); simplify loops")
    hero = (slice(Kit.TOP, Kit.BOTTOM), slice(0, W))
    masks = [(np.abs(sm[hero] - rf[hero]).sum(-1) > 40) for sm, rf in zip(samples, refs)]
    union = np.any(masks, axis=0)
    coverage = max(float(m.mean()) for m in masks)
    if coverage < 0.06:
        raise ValueError(f"scene is nearly empty (hero coverage {coverage:.1%}); make the visual bigger and richer")
    ys, xs = np.where(union)
    span_w = (xs.max() - xs.min()) / W if len(xs) else 0
    span_h = (ys.max() - ys.min()) / (Kit.BOTTOM - Kit.TOP) if len(ys) else 0
    if span_w < 0.6 or span_h < 0.45:
        raise ValueError(
            f"composition too small: the visual spans only {span_w:.0%} of the width and {span_h:.0%} of the hero "
            "zone (y=300..1280). Scale the hero up (icons 200+px, cards 700+px wide) and use the full zone.")
    bands = np.array_split(np.arange(union.shape[0]), 8)
    filled = sum(1 for b in bands if union[b].mean() > 0.015)
    if filled < 6:
        raise ValueError(
            f"only {filled}/8 horizontal bands of the hero zone (y=300..1280) contain visuals; the composition "
            "huddles in one part of the screen. Spread supporting objects and the hero to fill the zone top to bottom "
            "(e.g. hero centred at y~780 sized 500+px, supporting objects around/below it).")
    det = _detail_fill(np.abs(samples[-1] - refs[-1]).sum(-1))
    if det < 0.5:
        raise ValueError(
            f"final frame has crisp detail in only {det:.0%} of the hero zone: it relies on soft glow and large empty areas. "
            "Add real objects (phones, docs, cards, nodes, charts) across the whole zone.")
    if all(np.abs(samples[i] - samples[i + 1]).mean() < 0.15 for i in range(len(samples) - 1)):
        raise ValueError("scene is static; animate elements over time with K.step / easing")


def _detail_fill(diff: np.ndarray) -> float:
    """Fraction of a 6x3 grid over the hero zone containing crisp structure (edges), not just soft glow."""
    d = diff[Kit.TOP:Kit.BOTTOM].astype(np.float32)
    gx = np.abs(np.diff(d, axis=1))[:-1]
    gy = np.abs(np.diff(d, axis=0))[:, :-1]
    edges = (gx + gy) > 45
    hh, ww = edges.shape
    ok = 0
    for r in range(6):
        for c in range(3):
            cell = edges[r * hh // 6:(r + 1) * hh // 6, c * ww // 3:(c + 1) * ww // 3]
            ok += cell.mean() > 0.008
    return ok / 18


def score_scene(code: str, palette: dict, duration: float = 6.0, seed: int = 5) -> dict:
    """Objective quality score (higher is better) used to pick the best of several candidate scenes.

    Rewards: hero-zone fill (vertical bands + overall coverage), progression over time, a payoff frame that differs
    from the opening. Penalises: overlapping or clipped text, mass in only one part of the zone."""
    draw = compile_scene(code)
    K = Kit(palette, seed)
    base = Kit(palette, seed)
    hero = (slice(Kit.TOP, Kit.BOTTOM), slice(0, W))
    us = (0.05, 0.2, 0.35, 0.5, 0.65, 0.8, 0.95)
    imgs, masks, overlaps, clipped, detail = [], [], 0, 0, 0.0
    for u in us:
        t = u * duration
        K.begin(t, u)
        draw(K, t, u)
        img = bloom(K.img)
        base.begin(t, u)
        d = np.abs(np.asarray(img).astype(np.int16) - np.asarray(base.img).astype(np.int16)).sum(-1)
        imgs.append(np.asarray(img).astype(np.int16))
        masks.append((d > 40)[hero])
        detail = _detail_fill(d)
        bx = K.boxes
        for i in range(len(bx)):
            a = bx[i]
            if a[0] < 30 or a[2] > W - 30:
                clipped += 1
            for j in range(i + 1, len(bx)):
                b = bx[j]
                ix = min(a[2], b[2]) - max(a[0], b[0])
                iy = min(a[3], b[3]) - max(a[1], b[1])
                if ix > 8 and iy > 8:
                    overlaps += 1
    union = np.any(masks, axis=0)
    last = masks[-1]
    bands = np.array_split(np.arange(union.shape[0]), 8)
    fill = sum(1 for b in bands if last[b].mean() > 0.02) / 8          # final frame must use the whole zone
    coverage = float(np.mean([m.mean() for m in masks]))
    motion = float(np.mean([np.abs(imgs[i + 1] - imgs[i]).mean() for i in range(len(imgs) - 1)]))
    payoff = float(np.abs(imgs[-1] - imgs[0]).mean())
    score = (40 * fill + 50 * detail + 90 * min(coverage, 0.30) + 6 * min(motion, 4) + 3 * min(payoff, 8)
             - 8 * overlaps - 6 * clipped)
    return {"score": round(score, 1), "fill": fill, "coverage": round(coverage, 3), "overlaps": overlaps,
            "clipped": clipped, "motion": round(motion, 2), "detail": round(detail, 2)}


def render_custom_scene(code: str, duration: float, config: dict, out_path, seed: int = 5):
    """Validate then render LLM-authored scene code to an mp4."""
    palette = P.resolve_palette(config)
    duration = max(2.0, float(duration))
    validate_scene(code, palette, duration, seed)
    return P.write_video(make_frame_fn(code, palette, duration, seed), duration, out_path)
