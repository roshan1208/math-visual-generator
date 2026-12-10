"""Procedural scene renderer: every scene is a pure function of time t.

Ported from the hand-built reference film (tmp/render.py) to 9:16. The look
comes from *specific visual metaphors* (a phone, a library feeding a glowing
sphere, three output panels, a numeric lattice, two heads) rather than generic
abstract templates, drawn directly with Pillow + NumPy at full 1080x1920 and
streamed straight into ffmpeg.

A template is `make_<name>(params, palette, duration) -> frame(t) -> PIL.Image`.
Scene timing is expressed as fractions of the scene duration, so the same
scene stretches to whatever the narration measures. All motion is eased; the
recurring motif is text whose newest character glows accent and settles.
Markup in text params: `*word*` is drawn in the accent colour.
"""
from __future__ import annotations

import math
import random
import re
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FPS = 30
FONT_FILE = Path("assets/fonts/Montserrat-Bold.ttf")
BODY_FILES = [Path("C:/Windows/Fonts/seguisb.ttf"), Path("C:/Windows/Fonts/calibrib.ttf"), FONT_FILE]
MONO_FILES = [Path("C:/Windows/Fonts/consola.ttf"), Path("C:/Windows/Fonts/cour.ttf")]
HERO_CY = 780                       # hero centre: below the kicker, above captions (72% = 1382)
TOP_LABEL_Y = 330


# ---------- colour / easing helpers ----------

def _hex(color: str) -> tuple[int, int, int]:
    color = color.lstrip("#")
    return tuple(int(color[i:i + 2], 16) for i in (0, 2, 4))


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def lerp(a, b, t):
    return a + (b - a) * t


def mix(c1, c2, t):
    t = clamp(t)
    return tuple(int(round(lerp(a, b, t))) for a, b in zip(c1, c2))


def ease(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def rgba(c, a=1.0):
    return (c[0], c[1], c[2], int(clamp(a) * 255))


class Look:
    """Colours derived once from the config palette."""

    def __init__(self, palette: dict):
        self.bg = _hex(palette["background"])
        self.accent = _hex(palette["primary"])
        self.blue = _hex(palette["secondary"])
        self.text = _hex(palette["text"])
        self.dim = _hex(palette["dim"])
        self.panel = mix(self.bg, (255, 255, 255), 0.07)
        self.border = mix(self.bg, (255, 255, 255), 0.17)


_fonts: dict = {}


def font(size: int, kind: str = "body"):
    key = (size, kind)
    if key not in _fonts:
        files = {"mono": MONO_FILES + [FONT_FILE], "body": BODY_FILES, "bold": [FONT_FILE]}[kind]
        for path in files:
            if path.exists():
                _fonts[key] = ImageFont.truetype(str(path), size)
                break
        else:
            _fonts[key] = ImageFont.load_default(size)
    return _fonts[key]


# ---------- shared drawing kit ----------

def make_bg(look: Look) -> Image.Image:
    top = np.array(mix(look.bg, (255, 255, 255), 0.03), dtype=np.float32)
    bot = np.array(mix(look.bg, (0, 0, 0), 0.35), dtype=np.float32)
    g = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    arr = np.broadcast_to(top * (1 - g) + bot * g, (H, W, 3))
    return Image.fromarray(arr.astype(np.uint8), "RGB")


def glow_sprite(radius: int, color) -> Image.Image:
    s = radius * 2
    y, x = np.mgrid[0:s, 0:s].astype(np.float32)
    r = np.sqrt((x - radius) ** 2 + (y - radius) ** 2) / radius
    a = np.clip(1 - r, 0, 1) ** 2.2
    out = np.zeros((s, s, 4), dtype=np.uint8)
    out[..., :3] = color
    out[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


_sprites: dict = {}


def paste_glow(img, color, cx, cy, radius, alpha):
    if alpha <= 0.01 or radius <= 2:
        return
    key = tuple(color)
    if key not in _sprites:
        _sprites[key] = glow_sprite(300, color)
    s = max(2, int(radius * 2))
    sp = _sprites[key].resize((s, s), Image.BILINEAR)
    if alpha < 1:
        sp.putalpha(sp.getchannel("A").point(lambda v: int(v * alpha)))
    pos = (int(cx - s / 2), int(cy - s / 2))
    if img.mode == "RGB":
        img.paste(sp, pos, sp)
    else:
        img.alpha_composite(sp, pos)


def sphere(img, look, cx, cy, r, glow=1.0):
    paste_glow(img, look.accent, cx, cy, r * 2.6, 0.75 * glow)
    d = ImageDraw.Draw(img, "RGBA")
    rim = mix(look.accent, (255, 255, 255), 0.55)
    for i in range(14, 0, -1):
        f = i / 14
        rr = r * (0.55 + 0.45 * f)
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr],
                  fill=rgba(mix(rim, look.accent, f), 0.18 + 0.82 * (1 - f) ** 1.5))


def kicker(img, look, text):
    d = ImageDraw.Draw(img, "RGBA")
    f = font(38, "bold")
    w = d.textlength(text.upper(), font=f)
    x0, y0 = (W - w) / 2 - 36, 150
    d.rounded_rectangle([x0, y0, x0 + w + 72, y0 + 80], radius=40, outline=look.accent, width=3,
                        fill=rgba(look.bg, 0.9))
    d.text((W / 2, y0 + 40), text.upper(), font=f, fill=look.accent, anchor="mm")


def shadow_text(d, pos, s, f, fill, anchor="la"):
    x, y = pos
    d.text((x + 3, y + 3), s, font=f, fill=(0, 0, 0, int(fill[3] * 0.63) if len(fill) > 3 else 160), anchor=anchor)
    d.text((x, y), s, font=f, fill=fill, anchor=anchor)


def parse_markup(s: str, base, accent):
    """'a *b* c' -> [('a ', base), ('b', accent), (' c', base)]"""
    return [(chunk, accent if i % 2 else base) for i, chunk in enumerate(s.split("*")) if chunk]


def rich_line(d, cx, y, s, f, look, alpha=1.0):
    parts = parse_markup(s, look.text, look.accent)
    total = sum(d.textlength(p, font=f) for p, _ in parts)
    x = cx - total / 2
    for p, c in parts:
        shadow_text(d, (x, y), p, f, rgba(c, alpha))
        x += d.textlength(p, font=f)


def fade_layer(img, layer, alpha):
    if alpha < 1:
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha)))
    img.paste(layer, (0, 0), layer)


def draw_typed(d, s, n, x, y, f, t_since, look, char_dt):
    """The motif: newest characters glow accent, then settle to the text colour."""
    total = d.textlength(s, font=f)
    cx = x - total / 2
    for i, ch in enumerate(s[:n]):
        age = t_since - i * char_dt
        d.text((cx, y), ch, font=f, fill=mix(look.accent, look.text, age / 0.45))
        cx += d.textlength(ch, font=f)
    return cx, total


def wrap_text(d, text, f, max_w):
    lines, cur = [], ""
    for word in text.split(" "):
        trial = f"{cur} {word}".strip()
        if cur and d.textlength(trial, font=f) > max_w:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + ([cur] if cur else [])


def dots(img, look, seed, t, n=60):
    rng = random.Random(seed)
    d = ImageDraw.Draw(img, "RGBA")
    for _ in range(n):
        x, y, sp, sz, al = rng.random(), rng.random(), rng.uniform(0.01, 0.04), rng.uniform(1.2, 3.2), rng.uniform(0.1, 0.35)
        yy = (y - t * sp) % 1.0
        d.ellipse([x * W - sz, yy * H - sz, x * W + sz, yy * H + sz], fill=rgba(look.accent, al))


# ---------- templates ----------

def make_typing_motif(params, palette, duration):
    """Big typed statement with glowing newest letter and a blinking cursor."""
    look = Look(palette)
    bg = make_bg(look)
    text = str(params.get("text") or params.get("label") or "Hello")
    seed = params.get("_seed", 5)
    f = font(104, "bold")
    meas = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    lines = wrap_text(meas, text, f, 900)
    n_chars = sum(len(l) for l in lines)
    dt = min(0.085, max(0.03, (duration * 0.7) / max(n_chars, 1)))   # finishes typing well before the cut
    block = len(lines) * int(f.size * 1.2)
    y_top = HERO_CY - block // 2

    def frame(t):
        img = bg.copy()
        dots(img, look, seed, t)
        if params.get("kicker"):
            kicker(img, look, str(params["kicker"]))
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        start = 0.4
        shown = int(clamp((t - start) / dt, 0, n_chars))
        count, y, end = 0, y_top, (W / 2, y_top)
        for line in lines:
            take = max(0, min(len(line), shown - count))
            cx, tw = draw_typed(d, line, take, W / 2, y, f, t - start - count * dt, look, dt)
            if take > 0 or count == 0:
                end = (cx if take > 0 else W / 2 - tw / 2, y)
            count += len(line)
            y += int(f.size * 1.2)
        if shown < n_chars or int(t * 2) % 2 == 0:
            d.rectangle([end[0] + 8, end[1] + 10, end[0] + 18, end[1] + f.size * 1.05], fill=look.accent)
        img.paste(layer, (0, 0), layer)
        return img
    return frame


_KEYS = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]


def make_phone_autocomplete(params, palette, duration):
    """A phone suggesting the next word; the headline lines fade in above it."""
    look = Look(palette)
    bg = make_bg(look)
    received = str(params.get("received", "Where are you?"))
    typed = str(params.get("typed", "I'll be there in"))
    sugg = list(params.get("suggestions", ["five", "ten", "a"]))[:3]
    headline = list(params.get("headline", ["Your phone guesses", "your *next word*."]))
    seed = params.get("_seed", 5)
    sc = 0.98
    cx, cy = W / 2, 930
    body_f, sug_f, key_f = font(int(27 * sc)), font(int(27 * sc), "bold"), font(int(20 * sc))
    phone_panel = mix(look.bg, (255, 255, 255), 0.1)
    screen = mix(look.bg, (0, 0, 0), 0.25)
    bubble_in = mix(look.bg, (255, 255, 255), 0.18)
    bubble_out = mix(look.blue, look.bg, 0.25)
    key_c = mix(look.bg, (255, 255, 255), 0.2)

    def frame(t):
        u = t / duration
        img = bg.copy()
        paste_glow(img, look.accent, cx, cy, 700, 0.16)
        dots(img, look, seed, t, 40)
        if params.get("kicker"):
            kicker(img, look, str(params["kicker"]))
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        pw, ph = 440 * sc, 900 * sc
        x0, y0 = cx - pw / 2, cy - ph / 2
        d.rounded_rectangle([x0, y0, x0 + pw, y0 + ph], radius=56 * sc, fill=rgba(phone_panel), outline=rgba(look.border), width=4)
        sx0, sy0, sx1, sy1 = x0 + 16 * sc, y0 + 16 * sc, x0 + pw - 16 * sc, y0 + ph - 16 * sc
        d.rounded_rectangle([sx0, sy0, sx1, sy1], radius=42 * sc, fill=rgba(screen))
        d.rounded_rectangle([cx - 60 * sc, sy0 + 10 * sc, cx + 60 * sc, sy0 + 30 * sc], radius=10 * sc, fill=rgba(phone_panel))
        bx0, by0 = sx0 + 24 * sc, sy0 + 90 * sc
        d.rounded_rectangle([bx0, by0, bx0 + d.textlength(received, font=body_f) + 40 * sc, by0 + 56 * sc], radius=22 * sc, fill=rgba(bubble_in))
        d.text((bx0 + 20 * sc, by0 + 13 * sc), received, font=body_f, fill=look.text)
        n = int(clamp((u - 0.08) / 0.22 * len(typed), 0, len(typed)))
        if n > 0:
            s = typed[:n]
            tw = d.textlength(s, font=body_f)
            bx1 = sx1 - 24 * sc
            d.rounded_rectangle([bx1 - tw - 40 * sc, by0 + 76 * sc, bx1, by0 + 132 * sc], radius=22 * sc, fill=rgba(bubble_out))
            d.text((bx1 - tw - 20 * sc, by0 + 89 * sc), s, font=body_f, fill=look.text)
        kb_y0 = sy1 - 330 * sc
        d.rectangle([sx0, kb_y0, sx1, sy1], fill=rgba(mix(look.bg, (255, 255, 255), 0.12)))
        sb_y = kb_y0 + 10 * sc
        if u > 0.3:
            segw = (sx1 - sx0) / 3
            for i, w in enumerate(sugg):
                ap = ease((u - 0.3 - i * 0.03) / 0.08)
                col = look.text
                if i == 0 and u > 0.38:
                    pulse = 0.5 + 0.5 * math.sin((u - 0.38) * 40)
                    col = mix(look.text, look.accent, 0.55 + 0.45 * pulse)
                    d.rounded_rectangle([sx0 + segw * i + 8 * sc, sb_y, sx0 + segw * (i + 1) - 8 * sc, sb_y + 48 * sc], radius=12 * sc,
                                        fill=rgba(mix(look.bg, look.accent, 0.18 + 0.12 * pulse)))
                d.text((sx0 + segw * i + segw / 2, sb_y + 24 * sc), w, font=sug_f, fill=rgba(col, ap), anchor="mm")
        ky = sb_y + 70 * sc
        kw = (sx1 - sx0 - 20 * sc) / 10
        for row in _KEYS:
            rx = sx0 + 10 * sc + (10 - len(row)) * kw / 2
            for ch in row:
                d.rounded_rectangle([rx + 3 * sc, ky, rx + kw - 3 * sc, ky + 54 * sc], radius=8 * sc, fill=rgba(key_c))
                d.text((rx + kw / 2, ky + 27 * sc), ch, font=key_f, fill=look.text, anchor="mm")
                rx += kw
            ky += 66 * sc
        d.rounded_rectangle([sx0 + 90 * sc, ky, sx1 - 90 * sc, ky + 54 * sc], radius=8 * sc, fill=rgba(key_c))
        img.paste(layer, (0, 0), layer)

        hl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        hd = ImageDraw.Draw(hl)
        f = font(56, "bold")
        for k, line in enumerate(headline):
            a = ease((u - 0.1 - k * 0.1) / 0.12)
            if a > 0:
                rich_line(hd, W / 2, 262 + k * 76, line, f, look, a)
        img.paste(hl, (0, 0), hl)
        return img
    return frame


def make_library_sphere(params, palette, duration):
    """Shelves of books rise; glyphs stream into a glowing sphere. Labels appear in turn."""
    look = Look(palette)
    bg = make_bg(look)
    labels = list(params.get("labels") or [params.get("label", "")])
    rng = random.Random(params.get("_seed", 7))
    cols = [mix(look.bg, c, 0.45) for c in [(150, 110, 200), (90, 140, 210), (210, 130, 100), (100, 190, 160), (200, 190, 110), (130, 110, 220), (90, 120, 190), (220, 110, 140)]]
    shelf_h, rows = 70, 20
    shelves = []
    for _ in range(rows):
        books, x = [], 0
        while x < W:
            bw = rng.randint(22, 48)
            books.append((x, bw, rng.choice(cols), rng.randint(46, 64)))
            x += bw + 2
        shelves.append(books)
    glyphs = "{};=<>+-01()abcdefghijklmnopqrstuvwxyzλΣπ∞≈→"
    parts = [dict(sp=rng.uniform(0.30, 0.95), x=rng.uniform(0, W), y=rng.uniform(900, H), ch=rng.choice(glyphs),
                  dur=rng.uniform(0.10, 0.17), size=rng.choice([24, 28, 34])) for _ in range(230)]
    scx, scy = W / 2, 640
    haze = Image.fromarray(np.broadcast_to((np.clip(np.linspace(0.8, 0.0, H), 0, 1)[:, None] * 255).astype(np.uint8), (H, W)).copy(), "L")
    hz = Image.new("RGBA", (W, H), look.bg + (255,))
    hz.putalpha(haze)

    def frame(t):
        u = t / duration
        img = bg.copy()
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        for i, books in enumerate(shelves):
            reveal = ease((u - 0.03 - i * 0.02) / 0.1)
            if reveal <= 0:
                continue
            depth = i / (rows - 1)
            yb = H - i * shelf_h
            for (x, bw, col, bh) in books:
                ld.rectangle([x, yb - bh * reveal, x + bw, yb], fill=mix(col, look.bg, 0.15 + 0.55 * depth) + (255,))
            ld.rectangle([0, yb, W, yb + 6], fill=mix((60, 52, 46), look.bg, 0.3 + 0.5 * depth) + (255,))
        layer.alpha_composite(hz)
        fade_layer(img, layer, min(1.0, ease(u / 0.35) * 1.4))
        sr = lerp(0, 170, ease_out((u - 0.12) / 0.5))
        if sr > 1:
            sphere(img, look, scx, scy, sr)
        d = ImageDraw.Draw(img, "RGBA")
        for p in parts:
            a = (u - p["sp"] * 0.8) / p["dur"]
            if 0 <= a <= 1 and sr > 5:
                e = ease(a)
                d.text((lerp(p["x"], scx, e), lerp(p["y"], scy, e)), p["ch"], font=font(p["size"], "mono"),
                       fill=rgba(mix(look.text, look.accent, e), math.sin(a * math.pi) * 0.9), anchor="mm")
        if params.get("kicker"):
            kicker(img, look, str(params["kicker"]))
        n = max(1, len(labels))
        for k, s in enumerate(labels):
            s0, s1 = 0.3 + 0.68 * k / n, 0.3 + 0.68 * (k + 1) / n
            a = ease((u - s0) / 0.05)
            if k < n - 1:
                a *= 1 - ease((u - s1 + 0.03) / 0.04)
            if a > 0:
                rich_line(d, W / 2, TOP_LABEL_Y - 30, s, font(56, "bold"), look, a)
        return img
    return frame


def make_three_panels(params, palette, duration):
    """Three output panels (code / text / math) fed by a glowing sphere at the bottom."""
    look = Look(palette)
    bg = make_bg(look)
    panels = list(params.get("panels") or [
        {"title": "code", "kind": "code", "lines": ["def next_word(context):", "    scores = model(context)", "    return argmax(scores)"]},
        {"title": "poem", "kind": "text", "lines": ["The kettle hums low,", "steam writes a word", "on the glass."]},
        {"title": "math", "kind": "math", "lines": ["2x + 6 = 14", "2x = 8", "x = 4"]}])[:3]
    closing = str(params.get("closing", ""))
    pw, ph, gap, x0 = 900, 310, 26, 90
    y0 = 245
    scx, scy = W / 2, H + 120
    starts = [0.08, 0.30, 0.52][:len(panels)]

    def frame(t):
        u = t / duration
        img = bg.copy()
        sphere(img, look, scx, scy, 330)
        d = ImageDraw.Draw(img, "RGBA")
        if params.get("kicker"):
            kicker(img, look, str(params["kicker"]))
        for i, pnl in enumerate(panels):
            a = ease((u - starts[i] + 0.04) / 0.08)
            if a <= 0:
                continue
            py = y0 + i * (ph + gap)
            for k in range(16):  # stream of light rising from the sphere
                fr = k / 15
                px = lerp(scx, W / 2, fr) + math.sin(u * 60 + k + i) * 8 * (1 - fr)
                pyy = lerp(scy - 330, py + ph, fr)
                r = 5 - 3 * fr
                d.ellipse([px - r, pyy - r, px + r, pyy + r], fill=rgba(look.accent, a * (0.8 - 0.55 * fr)))
            d.rounded_rectangle([x0, py, x0 + pw, py + ph], radius=26, fill=rgba(look.panel, 0.94 * a), outline=rgba(look.border, a), width=2)
            d.text((x0 + 30, py + 20), str(pnl.get("title", "")), font=font(26), fill=rgba(look.dim, a))
            ty = py + 80
            kind = pnl.get("kind", "text")
            lines = pnl.get("lines", [])
            fm = font(34, "mono") if kind == "code" else font(40 if kind == "math" else 36)
            total_chars = 0
            for li, line in enumerate(lines):
                if kind == "math":
                    la = ease((u - starts[i] - li * 0.07) / 0.05)
                    if la > 0:
                        col = mix(look.accent, look.text, (u - starts[i] - li * 0.07) / 0.06) if li < len(lines) - 1 else look.accent
                        d.text((x0 + pw / 2, ty + 20), line, font=fm, fill=rgba(col, a * la), anchor="mm")
                    ty += 78
                    continue
                n = int(clamp((u - starts[i] - total_chars * 0.0035) / 0.0035, 0, len(line)))
                cx = x0 + 34
                for j, ch in enumerate(line[:n]):
                    age = (u - starts[i] - (total_chars + j) * 0.0035) * duration
                    d.text((cx, ty), ch, font=fm, fill=rgba(mix(look.accent, look.text, age / 0.4), a))
                    cx += d.textlength(ch, font=fm)
                total_chars += len(line)
                ty += 62
        ca = ease((u - 0.86) / 0.06)
        if closing and ca > 0:
            cf = font(44, "bold")
            plain_lines = wrap_text(d, closing.replace("*", ""), cf, 940)
            # re-wrap the marked-up text on the same word counts so *accent* survives
            words, k = closing.split(" "), 0
            for j, pl in enumerate(plain_lines):
                n = len(pl.split(" "))
                rich_line(d, W / 2, 1215 + j * 62, " ".join(words[k:k + n]), cf, look, ca)
                k += n
        return img
    return frame


def make_lattice_3d(params, palette, duration):
    """Inside the machine: a rotating lattice of numbers with accent pulses sweeping through."""
    look = Look(palette)
    bg = make_bg(look)
    rng = np.random.default_rng(params.get("_seed", 11))
    n = 420
    pts = rng.uniform(-1, 1, (n, 3))
    nums = rng.integers(0, 100, n)
    d2 = ((pts[:, None, :] - pts[None, :, :]) ** 2).sum(-1)
    np.fill_diagonal(d2, 9)
    nearest = np.argsort(d2, axis=1)[:, :2]
    wave_dir = np.array([0.6, 0.5, 0.62])
    label = str(params.get("label", ""))
    base = mix((70, 95, 160), look.blue, 0.4)

    def frame(t):
        u = t / duration
        ang = t * 0.14
        x = pts[:, 0] * math.cos(ang) - pts[:, 2] * math.sin(ang)
        z = pts[:, 0] * math.sin(ang) + pts[:, 2] * math.cos(ang)
        y = pts[:, 1] * math.cos(0.3) - z * math.sin(0.3)
        z2 = pts[:, 1] * math.sin(0.3) + z * math.cos(0.3)
        sc = 1.2 / (z2 + 2.6)
        sx, sy = W / 2 + x * 820 * sc, HERO_CY + y * 820 * sc
        phase = (pts @ wave_dir) * 2.2 - t * 1.6
        pulse = np.maximum(np.sin(phase), 0) ** 6
        pulse = np.maximum(pulse, 0.8 * np.maximum(np.sin(phase * 0.5 + 2.0), 0) ** 10)
        enter = ease(t / 1.2)
        img = bg.copy()
        d = ImageDraw.Draw(img, "RGBA")
        for i in range(n):
            for j in nearest[i]:
                if i < j:
                    d.line([sx[i], sy[i], sx[j], sy[j]], fill=rgba(look.blue, 0.24 * enter * (0.5 + 0.5 * sc[i] / 1.2)), width=1)
        for i in np.argsort(-z2):
            p = float(pulse[i])
            size = int(clamp(sc[i], 0.5, 1.4) * 26)
            a = enter * clamp(0.35 + 0.65 * sc[i] / 1.2) * (0.6 + 0.4 * p)
            d.text((sx[i], sy[i]), "%02d" % nums[i], font=font(max(12, size), "mono"), fill=rgba(mix(base, look.accent, p), a), anchor="mm")
            if p > 0.3:
                r = 3 + 6 * p * sc[i]
                d.ellipse([sx[i] - r, sy[i] - r, sx[i] + r, sy[i] + r], fill=rgba(look.accent, a * 0.35 * p))
        if t < 1.2:   # accent shell collapsing: the "zoom inside" cue
            shell = 1 - ease(t / 1.2)
            rr = lerp(0, 1500, shell)
            layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(layer).ellipse([W / 2 - rr, HERO_CY - rr, W / 2 + rr, HERO_CY + rr], outline=rgba(look.accent, 0.9 * shell), width=int(50 * shell + 2))
            img.paste(layer, (0, 0), layer)
            paste_glow(img, look.accent, W / 2, HERO_CY, 1200 * (0.4 + shell), 0.5 * shell)
        if params.get("kicker"):
            kicker(img, look, str(params["kicker"]))
        a = ease((u - 0.35) / 0.08)
        d = ImageDraw.Draw(img, "RGBA")
        if label and a > 0:
            rich_line(d, W / 2, TOP_LABEL_Y - 30, label, font(56, "bold"), look, a)
        return img
    return frame


def _head(flip):
    pts = [(220, 120), (330, 70), (450, 80), (540, 150), (585, 260), (590, 360), (560, 400), (585, 440), (575, 470), (560, 505),
           (585, 560), (560, 600), (520, 630), (430, 650), (430, 720), (470, 820), (520, 900), (120, 900), (160, 760), (150, 600),
           (110, 480), (105, 330), (140, 200)]
    if flip:
        pts = [(700 - x, y) for x, y in pts]
    for _ in range(3):  # Chaikin smoothing
        out = []
        for i in range(len(pts)):
            p, q = pts[i], pts[(i + 1) % len(pts)]
            out += [(0.75 * p[0] + 0.25 * q[0], 0.75 * p[1] + 0.25 * q[1]), (0.25 * p[0] + 0.75 * q[0], 0.25 * p[1] + 0.75 * q[1])]
        pts = out
    return pts


def make_silhouettes(params, palette, duration):
    """Two profile heads: one full of drifting images, one of scrolling text; a '?' of letters assembles between."""
    look = Look(palette)
    bg = make_bg(look)
    rng = random.Random(params.get("_seed", 9))
    scale = 0.74
    head_l, head_r = _head(False), _head(True)
    photo_cols = [(214, 160, 120), (150, 170, 200), (190, 150, 150), (160, 190, 160), (220, 200, 160)]
    photos = [dict(x=rng.uniform(0, 700), y=rng.uniform(0, 1300), w=rng.uniform(90, 170), rot=rng.uniform(-20, 20),
                   col=rng.choice(photo_cols), spd=rng.uniform(18, 40)) for _ in range(26)]
    words = "the a of word next is was and that maybe light kettle answer question river code sky pattern learn every human read write think guess number".split()
    rows = [dict(y=i * 46, off=rng.uniform(0, 3000), spd=rng.uniform(40, 110), text=" ".join(rng.choice(words) for _ in range(40))) for i in range(22)]
    glyph = str(params.get("glyph", "?"))
    m = Image.new("L", (600, 760), 0)
    ImageDraw.Draw(m).text((300, 380), glyph, font=font(640, "bold"), fill=255, anchor="mm")
    arr = np.array(m)
    qpts = [(x - 300, y - 380) for y in range(0, 760, 24) for x in range(0, 600, 24) if arr[y, x] > 128]
    qcx, qcy, qs = W / 2, 1130, 0.68
    letters = [dict(tx=qcx + px * qs, ty=qcy + py * qs, sx=rng.uniform(100, 980), sy=rng.uniform(900, 1300),
                    ch=rng.choice("abcdefghijklmnopqrstuvwxyz"), delay=rng.uniform(0, 0.12)) for px, py in qpts]

    def head(img, pts, ox, oy, fill_fn, a):
        mask = Image.new("L", (700, 900), 0)
        ImageDraw.Draw(mask).polygon(pts, fill=255)
        content = Image.new("RGBA", (700, 900), mix(look.bg, (255, 255, 255), 0.05) + (255,))
        fill_fn(content)
        content.putalpha(mask)
        content = content.resize((int(700 * scale), int(900 * scale)), Image.BILINEAR)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        layer.alpha_composite(content, (int(ox), int(oy)))
        pp = [(x * scale + ox, y * scale + oy) for x, y in pts]
        ImageDraw.Draw(layer).line(pp + [pp[0]], fill=rgba(look.text, 0.85), width=3)
        fade_layer(img, layer, a)

    def frame(t):
        u = t / duration
        img = bg.copy()
        a = ease(u / 0.12)

        def fill_left(c):
            for p in photos:
                y = (p["y"] - t * p["spd"]) % 1300 - 200
                w = p["w"]
                h = w * 0.72
                tile = Image.new("RGBA", (int(w) + 20, int(h) + 20), (0, 0, 0, 0))
                td = ImageDraw.Draw(tile)
                td.rectangle([10, 10, 10 + w, 10 + h], fill=p["col"] + (170,))
                td.rectangle([16, 16, 4 + w, 4 + h * 0.8], fill=mix(p["col"], (255, 255, 255), 0.25) + (160,))
                tile = tile.rotate(p["rot"], expand=True, resample=Image.BILINEAR)
                c.alpha_composite(tile, (int(p["x"] - tile.width / 2), int(y)))

        def fill_right(c):
            d = ImageDraw.Draw(c)
            fm = font(24, "mono")
            for r in rows:
                d.text((-((r["off"] + t * r["spd"]) % 2600) + 700, r["y"] - 40), r["text"], font=fm,
                       fill=rgba(mix(look.blue, look.text, 0.35), 0.75))

        head(img, head_l, 20, 240, fill_left, a)
        head(img, head_r, 540, 240, fill_right, a)
        if params.get("kicker"):
            kicker(img, look, str(params["kicker"]))
        d = ImageDraw.Draw(img, "RGBA")
        formed = 0.0
        fq = font(24, "mono")
        for L in letters:
            p = ease((u - 0.3 - L["delay"]) / 0.3)
            if p <= 0:
                continue
            d.text((lerp(L["sx"], L["tx"], p), lerp(L["sy"], L["ty"], p)), L["ch"], font=fq,
                   fill=rgba(mix(look.text, look.accent, p ** 3), 0.35 + 0.65 * p), anchor="mm")
            formed += p
        fr = formed / max(len(letters), 1)
        if fr > 0.6:
            paste_glow(img, look.accent, qcx, qcy, 420, (fr - 0.6) / 0.4 * 0.4)
        return img
    return frame


def make_statement(params, palette, duration):
    """Big kinetic statement: each line fades in on its beat; *word* is accent-coloured."""
    look = Look(palette)
    bg = make_bg(look)
    lines = list(params.get("lines") or [params.get("text", "")])
    seed = params.get("_seed", 5)
    f = font(78, "bold")
    meas = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    flat = []   # (source line index, wrapped chunk with markup intact)
    for k, line in enumerate(lines):
        cur = []
        for w in line.split(" "):
            if cur and meas.textlength(" ".join(cur + [w]).replace("*", ""), font=f) > 900:
                flat.append((k, " ".join(cur)))
                cur = [w]
            else:
                cur.append(w)
        flat.append((k, " ".join(cur)))
    block = len(flat) * 104

    def frame(t):
        u = t / duration
        img = bg.copy()
        paste_glow(img, look.accent, W / 2, HERO_CY, 600, 0.14)
        dots(img, look, seed, t, 40)
        if params.get("kicker"):
            kicker(img, look, str(params["kicker"]))
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        y = HERO_CY - block // 2
        for k, s in flat:
            a = ease((u - 0.06 - k * 0.5 / max(len(lines), 1)) / 0.08)
            if a > 0:
                rich_line(d, W / 2, y + (1 - a) * 24, s, f, look, a)
            y += 104
        img.paste(layer, (0, 0), layer)
        return img
    return frame


TEMPLATES = {
    "typing_motif": make_typing_motif,
    "phone_autocomplete": make_phone_autocomplete,
    "library_sphere": make_library_sphere,
    "three_panels": make_three_panels,
    "lattice_3d": make_lattice_3d,
    "silhouettes": make_silhouettes,
    "statement": make_statement,
    "letter_assemble": make_silhouettes,   # old name kept so existing scripts keep rendering
}


def resolve_palette(config: dict) -> dict:
    return {**{"background": "#0B1020", "primary": "#FFB347", "secondary": "#4C7DFF",
               "text": "#F3E9D2", "dim": "#6B7390"}, **config["visual_style"].get("palette", {})}


def write_video(frame_fn, duration: float, out_path: Path) -> Path:
    """Stream frames from frame_fn(t) straight into ffmpeg."""
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        import imageio_ffmpeg
        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        ffmpeg = "ffmpeg"
    proc = subprocess.Popen(
        [ffmpeg, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "fast",
         "-crf", "17", "-pix_fmt", "yuv420p", str(out_path)],
        stdin=subprocess.PIPE)
    try:
        for i in range(max(1, round(duration * FPS))):
            proc.stdin.write(frame_fn(i / FPS).tobytes())
    finally:
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError("ffmpeg failed while rendering procedural scene")
    return out_path


def render(template: str, params: dict, duration: float, config: dict, out_path: Path,
           ambient_seed: int = 5) -> Path:
    duration = max(2.0, float(duration))
    frame_fn = TEMPLATES[template]({**(params or {}), "_seed": ambient_seed}, resolve_palette(config), duration)
    return write_video(frame_fn, duration, out_path)
