"""16:9 (1920x1080) motion-graphic templates for long-form shots.

Each template: make_x(params, palette, duration) -> frame_fn(t) -> uint8 RGB array.
Calm, editorial look (navy ground, one amber accent) so graphics read as designed inserts between real footage,
not as a slideshow. Everything animates in with ease-out and keeps moving (slow drift) so no frame is static.
"""
from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from reel_generator import procedural as P

W, H = 1920, 1080
TEMPLATE_DOC16 = """16:9 GRAPHIC TEMPLATES (params must use words/numbers taken from the narration):
 - bigword  {"lines": ["SHORT", "PUNCHY LINE"], "accent": <index of the line to colour amber>}   (1-3 lines, each <= 3 words)
 - stat     {"value": <number>, "prefix": "", "suffix": "", "label": "what the number counts"}   ONLY if a real number is spoken
 - versus   {"left": {"title": "", "sub": ""}, "right": {"title": "", "sub": ""}}
 - steps    {"title": "", "steps": ["3-5 words each", ...]}   (2-4 steps)
 - quote    {"text": "the exact quote", "who": "Name, year"}
 - timeline {"events": [{"when": "1953", "what": "short"}, ...]}   (2-4 events, chronological, dates from the narration)
 - diagram  {"center": "label", "nodes": ["label", ...]}   (3-6 nodes: what connects to what)
 - doc      {"title": "named document/report/ruling", "lines": ["2-4 short lines"], "highlight": <line index>, "stamp": ""}
 - chart    {"title": "", "points": [60, 70, 85, 100, 125], "unit": " bpm", "threshold": 100, "threshold_label": "100 BPM", "start_label": "calm", "end_label": "argument"}   animated line rising/falling; use for any trend or "past a limit" idea (numbers must be plausible for the narration)
 - bars     {"title": "", "items": [{"label": "", "value": 94}, ...], "suffix": "%"}   (2-5 items) animated comparison of spoken numbers
 - gauge    {"label": "", "value": 100, "min": 60, "max": 180, "danger": 100, "unit": "bpm"}   dial for a level/limit/threshold crossing
 - checklist {"title": "", "items": ["short item", ...]}   (2-5 items) signs, rules, tips, what to do
 - chapter  {"number": 1, "title": "chapter title"}   (only used by the editor for chapter openers)
"""


def _c(palette, key):
    return P._hex(palette[key])


class Base:
    def __init__(self, palette, seed=3):
        self.bg = _c(palette, "background")
        self.acc = _c(palette, "primary")
        self.blue = _c(palette, "secondary")
        self.text = _c(palette, "text")
        self.dim = _c(palette, "dim")
        self.panel = P.mix(self.bg, (255, 255, 255), 0.07)
        self.border = P.mix(self.bg, (255, 255, 255), 0.18)
        top = np.array(P.mix(self.bg, (255, 255, 255), 0.035), np.float32)
        bot = np.array(P.mix(self.bg, (0, 0, 0), 0.4), np.float32)
        g = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
        self.ground = (top * (1 - g) + bot * g) * np.ones((1, W, 1), np.float32)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        self.vig = (1 - 0.35 * np.clip(d - 0.35, 0, 1) ** 1.5)[..., None]
        self.rng = np.random.default_rng(seed)
        self.blobs = [(self.rng.uniform(0.15, 0.85), self.rng.uniform(0.2, 0.8), self.rng.uniform(0.3, 1) * 380,
                       self.rng.uniform(0, 6.28), self.rng.choice([0, 1])) for _ in range(3)]

    def canvas(self, t):
        img = Image.fromarray((self.ground * self.vig).astype(np.uint8), "RGB")
        for (bx, by, br, ph, which) in self.blobs:
            col = self.acc if which else self.blue
            cx = bx * W + 70 * math.sin(t * 0.25 + ph)
            cy = by * H + 50 * math.cos(t * 0.21 + ph)
            P.paste_glow(img, col, cx, cy, br, 0.16)
        return img

    def txt(self, d, xy, s, size, fill, anchor="mm", kind="bold", alpha=1.0):
        f = P.font(size, kind)
        col = fill if alpha >= 0.99 else P.mix(self.bg, fill, alpha)
        d.text((xy[0] + 3, xy[1] + 4), s, font=f, fill=P.mix(self.bg, (0, 0, 0), 0.7), anchor=anchor)
        d.text(xy, s, font=f, fill=col, anchor=anchor)

    def wrap(self, d, s, size, maxw, kind="bold"):
        f = P.font(size, kind)
        words, lines, cur = s.split(), [], ""
        for w in words:
            trial = (cur + " " + w).strip()
            if d.textlength(trial, font=f) <= maxw or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        return lines + ([cur] if cur else [])

    def card(self, img, box, alpha=1.0, accent=False, r=26):
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        x0, y0, x1, y1 = box
        ld.rounded_rectangle((x0 + 6, y0 + 14, x1 + 6, y1 + 14), r, fill=(0, 0, 0, int(110 * alpha)))
        ld.rounded_rectangle(box, r, fill=self.panel + (int(255 * alpha),),
                             outline=(self.acc if accent else self.border) + (int(255 * alpha),), width=3)
        img.paste(layer, (0, 0), layer)


def _p(t, t0, dur=0.38):
    return P.ease_out(P.clamp((t - t0) / dur))


def _out(img):
    return np.asarray(img, dtype=np.uint8)


def make_bigword(params, palette, duration):
    b = Base(palette)
    lines = [str(x).upper() for x in (params.get("lines") or ["..."])][:3]
    acc = params.get("accent", len(lines) - 1)

    def frame(t):
        img = b.canvas(t)
        d = ImageDraw.Draw(img)
        size = 190 if max(len(x) for x in lines) <= 12 else 150 if max(len(x) for x in lines) <= 18 else 112
        gap = size * 1.12
        y0 = H / 2 - gap * (len(lines) - 1) / 2
        for i, s in enumerate(lines):
            p = _p(t, 0.05 + 0.14 * i)
            col = b.acc if i == acc else b.text
            slide = (1 - p) * 70
            b.txt(d, (W / 2, y0 + i * gap + slide), s, int(size * (0.9 + 0.1 * p)), col, alpha=p)
        sweep = _p(t, 0.3 + 0.14 * len(lines), 0.45)
        d.rounded_rectangle((W / 2 - 220 * sweep, y0 + gap * (len(lines) - 0.35), W / 2 + 220 * sweep,
                             y0 + gap * (len(lines) - 0.35) + 9), 4, fill=b.acc)
        return _out(img)
    return frame


def _fmt(v, prefix, suffix):
    if isinstance(v, float) and v != int(v):
        s = f"{v:,.1f}"
    else:
        s = f"{int(round(v)):,}"
    return f"{prefix}{s}{suffix}"


def make_stat(params, palette, duration):
    b = Base(palette)
    raw = params.get("value", 0)
    try:
        val = float(raw)
        numeric = True
    except (TypeError, ValueError):
        val, numeric = 0.0, False
    pre, suf, label = params.get("prefix", ""), params.get("suffix", ""), str(params.get("label", ""))

    def frame(t):
        img = b.canvas(t)
        d = ImageDraw.Draw(img)
        k = P.ease_out(P.clamp(t / min(1.1, max(duration * 0.4, 0.6))))
        s = _fmt(val * k, pre, suf) if numeric else f"{pre}{raw}{suf}"
        size = 270 if len(s) <= 7 else 200 if len(s) <= 11 else 150
        b.txt(d, (W / 2, H / 2 - 70), s, size, b.acc, alpha=P.clamp(t / 0.25))
        pl = _p(t, 0.35)
        for i, line in enumerate(b.wrap(d, label, 62, 1500)[:2]):
            b.txt(d, (W / 2, H / 2 + 150 + i * 76 + (1 - pl) * 30), line, 62, b.text, alpha=pl)
        d.rounded_rectangle((W / 2 - 160 * pl, H / 2 + 92, W / 2 + 160 * pl, H / 2 + 98), 3, fill=b.blue)
        return _out(img)
    return frame


def make_versus(params, palette, duration):
    b = Base(palette)
    L, R = params.get("left") or {}, params.get("right") or {}

    def side(img, d, box, data, p, accent):
        b.card(img, box, p, accent)
        cx = (box[0] + box[2]) / 2
        for i, line in enumerate(b.wrap(d, str(data.get("title", "")), 74, 640)[:3]):
            b.txt(d, (cx, box[1] + 190 + i * 88), line, 74, b.acc if accent else b.text, alpha=p)
        for i, line in enumerate(b.wrap(d, str(data.get("sub", "")), 44, 640, "body")[:4]):
            b.txt(d, (cx, box[1] + 480 + i * 56), line, 44, b.text, kind="body", alpha=p)

    def frame(t):
        img = b.canvas(t)
        d = ImageDraw.Draw(img)
        pl, pr = _p(t, 0.03), _p(t, 0.22)
        side(img, d, (160 - (1 - pl) * 200, 190, 880 - (1 - pl) * 200, 890), L, pl, False)
        side(img, d, (1040 + (1 - pr) * 200, 190, 1760 + (1 - pr) * 200, 890), R, pr, True)
        pv = _p(t, 0.45, 0.3)
        d.ellipse((W / 2 - 62 * pv, H / 2 - 62 * pv, W / 2 + 62 * pv, H / 2 + 62 * pv), fill=b.bg, outline=b.acc, width=4)
        if pv > 0.6:
            b.txt(d, (W / 2, H / 2), "VS", 46, b.acc)
        return _out(img)
    return frame


def make_steps(params, palette, duration):
    b = Base(palette)
    steps = [str(s) for s in (params.get("steps") or ["..."])][:4]
    title = str(params.get("title") or "")
    n = len(steps)

    def frame(t):
        img = b.canvas(t)
        d = ImageDraw.Draw(img)
        if title:
            b.txt(d, (W / 2, 150), title.upper(), 54, b.dim, alpha=_p(t, 0.05))
        cw = min(400, (W - 240 - 40 * (n - 1)) // n)
        x0 = (W - (cw * n + 40 * (n - 1))) / 2
        for i, s in enumerate(steps):
            p = _p(t, 0.1 + 0.3 * i)
            x = x0 + i * (cw + 40)
            y = 330 + (1 - p) * 60
            b.card(img, (x, y, x + cw, y + 440), p, accent=(i == n - 1))
            b.txt(d, (x + cw / 2, y + 90), f"{i + 1}", 100, b.acc, alpha=p)
            for k, line in enumerate(b.wrap(d, s, 46, cw - 50)[:4]):
                b.txt(d, (x + cw / 2, y + 220 + k * 62), line, 46, b.text, alpha=p)
            if i < n - 1 and p > 0.5:
                ax = x + cw + 20
                d.polygon([(ax - 8, 550 - 16), (ax + 14, 550), (ax - 8, 550 + 16)], fill=b.acc)
        return _out(img)
    return frame


def make_quote(params, palette, duration):
    b = Base(palette)
    text, who = str(params.get("text", "")), str(params.get("who", ""))

    def frame(t):
        img = b.canvas(t)
        d = ImageDraw.Draw(img)
        p = _p(t, 0.05, 0.6)
        b.txt(d, (W / 2, 240 + (1 - p) * 30), "“", 360, b.acc, alpha=p * 0.9)
        size = 74 if len(text) < 90 else 60 if len(text) < 160 else 48
        lines = b.wrap(d, text, size, 1360)
        shown = len(text)
        used = 0
        y = 430
        for line in lines[:6]:
            part = line[:max(0, shown - used)]
            used += len(line) + 1
            if part:
                b.txt(d, (W / 2, y), part, size, b.text, kind="body")
            y += size * 1.3
        pw = _p(t, 0.6, 0.4) if who else 0
        if who:
            b.txt(d, (W / 2, y + 60), "— " + who, 46, b.acc, alpha=pw)
        return _out(img)
    return frame


def make_timeline(params, palette, duration):
    b = Base(palette)
    ev = [e for e in (params.get("events") or []) if isinstance(e, dict)][:4] or [{"when": "", "what": ""}]
    n = len(ev)

    def frame(t):
        img = b.canvas(t)
        d = ImageDraw.Draw(img)
        x0, x1, y = 200, W - 200, 520
        prog = P.clamp(t / (0.3 + 0.4 * n))
        d.rounded_rectangle((x0, y - 3, x0 + (x1 - x0) * prog, y + 3), 3, fill=b.acc)
        d.rounded_rectangle((x0 + (x1 - x0) * prog, y - 2, x1, y + 2), 2, fill=b.border)
        for i, e in enumerate(ev):
            cx = x0 + (x1 - x0) * (i / max(n - 1, 1)) if n > 1 else W / 2
            p = _p(t, 0.1 + 0.38 * i, 0.4)
            r = 20 * p
            d.ellipse((cx - r, y - r, cx + r, y + r), fill=b.acc if i == n - 1 else b.bg, outline=b.acc, width=5)
            b.txt(d, (cx, y - 110 - (1 - p) * 20), str(e.get("when", "")), 82, b.acc, alpha=p)
            for k, line in enumerate(b.wrap(d, str(e.get("what", "")), 44, 340)[:4]):
                b.txt(d, (cx, y + 100 + k * 56), line, 44, b.text, kind="body", alpha=p)
        return _out(img)
    return frame


def make_diagram(params, palette, duration):
    b = Base(palette)
    center = str(params.get("center", ""))
    nodes = [str(x) for x in (params.get("nodes") or [])][:6]
    n = max(len(nodes), 1)

    def frame(t):
        img = b.canvas(t)
        d = ImageDraw.Draw(img)
        cx, cy = W / 2, H / 2
        pc = _p(t, 0.05, 0.5)
        pts = []
        for i in range(n):
            a = -math.pi / 2 + 2 * math.pi * i / n + 0.12 * math.sin(t * 0.5)
            pts.append((cx + 560 * math.cos(a), cy + 300 * math.sin(a)))
        for i, (x, y) in enumerate(pts):
            p = _p(t, 0.2 + 0.22 * i, 0.4)
            d.line((cx, cy, cx + (x - cx) * p, cy + (y - cy) * p), fill=b.blue, width=5)
        r = 150 * pc
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=b.panel, outline=b.acc, width=5)
        for k, line in enumerate(b.wrap(d, center, 50, 250)[:3]):
            b.txt(d, (cx, cy + (k - 0.5 * (min(3, len(b.wrap(d, center, 50, 250))) - 1)) * 58), line, 50, b.text, alpha=pc)
        for i, ((x, y), s) in enumerate(zip(pts, nodes)):
            p = _p(t, 0.3 + 0.25 * i, 0.4)
            if p <= 0.02:
                continue
            w = 190 * p
            d.rounded_rectangle((x - w, y - 62 * p, x + w, y + 62 * p), 32, fill=b.panel, outline=b.blue, width=3)
            if p > 0.8:
                lines = b.wrap(d, s, 46, 350)[:2]
                for k, line in enumerate(lines):
                    b.txt(d, (x, y + (k - (len(lines) - 1) / 2) * 54), line, 46, b.text)
        return _out(img)
    return frame


def make_doc(params, palette, duration):
    b = Base(palette)
    title = str(params.get("title", ""))
    lines = [str(x) for x in (params.get("lines") or [])][:4]
    hl = params.get("highlight", 0)
    stamp = str(params.get("stamp") or "")

    def frame(t):
        img = b.canvas(t)
        p = _p(t, 0.05, 0.6)
        paper = Image.new("RGBA", (860, 800), (0, 0, 0, 0))
        pd = ImageDraw.Draw(paper)
        pd.rounded_rectangle((0, 0, 859, 799), 22, fill=(226, 216, 196, 255))
        pd.text((60, 62), title[:46], font=P.font(46, "bold"), fill=(40, 40, 52, 255))
        pd.rectangle((60, 130, 800, 134), fill=(60, 60, 72, 255))
        for i, s in enumerate(lines):
            y = 200 + i * 130
            if i == hl:
                w = P.clamp((t - 0.5) / 0.5) * 740
                pd.rectangle((52, y - 16, 52 + w, y + 78), fill=(255, 196, 96, 255))
            for k, ln in enumerate(b.wrap(pd, s, 40, 720, "body")[:2]):
                pd.text((60, y + k * 48), ln, font=P.font(40, "body"), fill=(30, 30, 40, 255))
        rot = (1 - p) * 7 + 2.5
        paper = paper.rotate(rot, expand=True, resample=Image.BICUBIC)
        sh = Image.new("RGBA", paper.size, (0, 0, 0, 0))
        sh.putalpha(paper.getchannel("A").point(lambda v: int(v * 0.5)))
        sh = sh.filter(ImageFilter.GaussianBlur(18))
        pos = (int(W / 2 - paper.width / 2), int(H / 2 - paper.height / 2 + (1 - p) * 90))
        img.paste(sh, (pos[0] + 10, pos[1] + 24), sh)
        if p < 1:
            paper.putalpha(paper.getchannel("A").point(lambda v: int(v * p)))
        img.paste(paper, pos, paper)
        if stamp and t > 1.1:
            ps = _p(t, 1.1, 0.22)
            st = Image.new("RGBA", (700, 200), (0, 0, 0, 0))
            sd = ImageDraw.Draw(st)
            sd.rounded_rectangle((6, 6, 693, 193), 18, outline=(196, 48, 48, 255), width=12)
            sd.text((350, 100), stamp.upper()[:14], font=P.font(104, "bold"), fill=(196, 48, 48, 255), anchor="mm")
            st = st.rotate(-12, expand=True, resample=Image.BICUBIC)
            s = max(2, int(st.width * (1.6 - 0.6 * ps)))
            st = st.resize((s, int(s * st.height / st.width)), Image.BILINEAR)
            st.putalpha(st.getchannel("A").point(lambda v: int(v * ps)))
            img.paste(st, (int(W / 2 + 140 - st.width / 2), int(H / 2 + 250 - st.height / 2)), st)
        return _out(img)
    return frame


def make_chapter(params, palette, duration):
    b = Base(palette)
    num, title = params.get("number", ""), str(params.get("title", ""))

    def frame(t):
        img = b.canvas(t)
        d = ImageDraw.Draw(img)
        p = _p(t, 0.05, 0.6)
        b.txt(d, (W / 2, 380 + (1 - p) * 40), f"{int(num):02d}" if str(num).isdigit() else str(num), 230, b.acc, alpha=p)
        for i, line in enumerate(b.wrap(d, title, 84, 1500)[:2]):
            b.txt(d, (W / 2, 590 + i * 100 + (1 - _p(t, 0.3)) * 30), line.upper(), 84, b.text, alpha=_p(t, 0.3))
        w = 300 * _p(t, 0.6, 0.7)
        d.rounded_rectangle((W / 2 - w, 760, W / 2 + w, 768), 4, fill=b.blue)
        return _out(img)
    return frame


def _nums(seq, default):
    out = []
    for x in seq or []:
        try:
            out.append(float(x))
        except (TypeError, ValueError):
            pass
    return out if len(out) >= 2 else default


def make_chart(params, palette, duration):
    """Animated line chart with an optional dashed threshold line (e.g. heart rate crossing 100)."""
    b = Base(palette)
    pts = _nums(params.get("points"), [60, 70, 85, 100, 120])
    title, unit = str(params.get("title") or ""), str(params.get("unit") or "")
    lo_lab, hi_lab = str(params.get("start_label") or ""), str(params.get("end_label") or "")
    try:
        thr = float(params["threshold"])
    except (KeyError, TypeError, ValueError):
        thr = None
    tlabel = str(params.get("threshold_label") or "")
    vmin = min(pts + ([thr] if thr is not None else [])) * 0.9
    vmax = max(pts + ([thr] if thr is not None else [])) * 1.08
    x0, x1, y0, y1 = 260, W - 260, 840, 300

    def xy(i, v):
        return x0 + (x1 - x0) * i / (len(pts) - 1), y0 + (y1 - y0) * (v - vmin) / (vmax - vmin)

    def frame(t):
        img = b.canvas(t)
        d = ImageDraw.Draw(img)
        if title:
            b.txt(d, (W / 2, 150), title.upper(), 56, b.dim, alpha=_p(t, 0.05))
        pa = _p(t, 0.05, 0.4)
        d.line((x0, y0 + 20, x1, y0 + 20), fill=b.border, width=3)
        d.line((x0 - 20, y0 + 20, x0 - 20, y1 - 30), fill=b.border, width=3)
        if lo_lab:
            b.txt(d, (x0, y0 + 70), lo_lab, 40, b.dim, kind="body", alpha=pa)
        if hi_lab:
            b.txt(d, (x1, y0 + 70), hi_lab, 40, b.dim, kind="body", alpha=pa)
        if thr is not None:
            ty = xy(0, thr)[1]
            for xx in range(x0, x1, 44):
                d.line((xx, ty, xx + 24, ty), fill=b.acc, width=4)
            b.txt(d, (x1, ty - 46), (tlabel or f"{thr:g}{unit}"), 46, b.acc, anchor="rm", alpha=pa)
        prog = P.clamp((t - 0.25) / max(1.2, min(2.6, duration * 0.6))) * (len(pts) - 1)
        pl = [xy(i, v) for i, v in enumerate(pts)]
        cur = []
        for i in range(len(pts) - 1):
            if prog >= i + 1:
                cur.append(pl[i])
            elif prog > i:
                f = prog - i
                cur += [pl[i], (pl[i][0] + (pl[i + 1][0] - pl[i][0]) * f, pl[i][1] + (pl[i + 1][1] - pl[i][1]) * f)]
                break
        if prog >= len(pts) - 1:
            cur.append(pl[-1])
        if len(cur) >= 2:
            d.line(cur, fill=b.acc, width=9, joint="curve")
        if cur:
            ex, ey = cur[-1]
            P.paste_glow(img, b.acc, ex, ey, 90, 0.5)
            d = ImageDraw.Draw(img)
            d.ellipse((ex - 17, ey - 17, ex + 17, ey + 17), fill=b.text)
            val = vmin + (vmax - vmin) * (ey - y0) / (y1 - y0)
            b.txt(d, (ex, ey - 62), f"{val:.0f}{unit}", 54, b.text)
        return _out(img)
    return frame


def make_bars(params, palette, duration):
    """Animated horizontal bars: label + value, longest bar in amber."""
    b = Base(palette)
    items = []
    for it in (params.get("items") or []):
        try:
            items.append((str(it.get("label", "")), float(it.get("value"))))
        except (AttributeError, TypeError, ValueError):
            pass
    items = items[:5] or [("", 1.0)]
    suffix, title = str(params.get("suffix") or ""), str(params.get("title") or "")
    vmax = max(v for _, v in items) or 1.0
    top = max(v for _, v in items)

    def frame(t):
        img = b.canvas(t)
        d = ImageDraw.Draw(img)
        if title:
            b.txt(d, (W / 2, 140), title.upper(), 54, b.dim, alpha=_p(t, 0.05))
        rowh = min(160, 640 // len(items))
        y = 540 - rowh * len(items) / 2 + 20
        for i, (lab, v) in enumerate(items):
            p = _p(t, 0.12 + 0.22 * i, 0.7)
            b.txt(d, (260, y + rowh * 0.1), lab, 46, b.text, anchor="lm", alpha=_p(t, 0.1 + 0.22 * i))
            bw = 1050 * (v / vmax) * p
            bar_y = y + rowh * 0.38
            d.rounded_rectangle((260, bar_y, 260 + 1050, bar_y + 46), 23, fill=b.panel)
            if bw > 8:
                d.rounded_rectangle((260, bar_y, 260 + bw, bar_y + 46), 23, fill=b.acc if v == top else b.blue)
            shown = v * p
            b.txt(d, (1360, bar_y + 23), f"{shown:,.0f}{suffix}" if v == int(v) else f"{shown:,.1f}{suffix}", 56,
                  b.acc if v == top else b.text, anchor="lm", alpha=P.clamp(p * 2))
            y += rowh
        return _out(img)
    return frame


def make_gauge(params, palette, duration):
    """Dial whose needle sweeps to a value; the arc turns from calm blue to alarm amber/red past `danger`."""
    b = Base(palette)
    try:
        vmin, vmax, val = float(params.get("min", 0)), float(params.get("max", 200)), float(params.get("value", 100))
    except (TypeError, ValueError):
        vmin, vmax, val = 0.0, 200.0, 100.0
    try:
        danger = float(params["danger"])
    except (KeyError, TypeError, ValueError):
        danger = vmin + (vmax - vmin) * 0.6
    label, unit = str(params.get("label") or ""), str(params.get("unit") or "")
    cx, cy, R = W / 2, 600, 400
    a0, a1 = math.radians(200), math.radians(-20)
    frac = lambda v: (v - vmin) / (vmax - vmin)
    ang = lambda f: a0 + (a1 - a0) * f

    def frame(t):
        img = b.canvas(t)
        d = ImageDraw.Draw(img)
        steps = 90
        for i in range(steps):
            f0, f1 = i / steps, (i + 1) / steps
            v = vmin + (vmax - vmin) * f0
            col = b.blue if v < danger else P.mix(b.acc, (230, 60, 50), P.clamp((v - danger) / ((vmax - danger) or 1)))
            pa, pb = ang(f0), ang(f1)
            d.polygon([(cx + R * math.cos(pa), cy - R * math.sin(pa)), (cx + R * math.cos(pb), cy - R * math.sin(pb)),
                       (cx + (R - 60) * math.cos(pb), cy - (R - 60) * math.sin(pb)),
                       (cx + (R - 60) * math.cos(pa), cy - (R - 60) * math.sin(pa))], fill=col)
        k = P.ease_out(P.clamp((t - 0.2) / 1.5))
        # overshoot-then-settle wobble keeps the needle alive
        f = frac(val) * k + 0.012 * math.sin(t * 9) * (1 - k * 0.6) * k
        a = ang(P.clamp(f, 0, 1))
        d.line((cx, cy, cx + (R - 90) * math.cos(a), cy - (R - 90) * math.sin(a)), fill=b.text, width=14)
        d.ellipse((cx - 30, cy - 30, cx + 30, cy + 30), fill=b.text)
        shown = vmin + (val - vmin) * k
        b.txt(d, (cx, cy + 130), f"{shown:.0f}", 170, b.acc if shown >= danger else b.text)
        if unit:
            b.txt(d, (cx, cy + 250), unit, 52, b.dim, kind="body")
        if label:
            b.txt(d, (cx, 140), label.upper(), 56, b.dim, alpha=_p(t, 0.1))
        return _out(img)
    return frame


def make_checklist(params, palette, duration):
    """Bullet list where each item pops in with a tick: for rules, tips, signs."""
    b = Base(palette)
    items = [str(x) for x in (params.get("items") or ["..."])][:5]
    title = str(params.get("title") or "")

    def frame(t):
        img = b.canvas(t)
        d = ImageDraw.Draw(img)
        y = 250
        if title:
            b.txt(d, (260, 170), title.upper(), 60, b.acc, anchor="lm", alpha=_p(t, 0.05))
            d.rounded_rectangle((260, 220, 260 + 340 * _p(t, 0.15, 0.5), 227), 4, fill=b.blue)
            y = 330
        gap = min(150, (H - y - 120) // len(items))
        for i, s in enumerate(items):
            p = _p(t, 0.25 + 0.45 * i, 0.4)
            yy = y + i * gap + (1 - p) * 30
            r = 36 * p
            d.ellipse((290 - r, yy - r, 290 + r, yy + r), fill=b.acc)
            if p > 0.6:
                d.line((272, yy + 2, 285, yy + 16, 314, yy - 14), fill=b.bg, width=9, joint="curve")
            lines = b.wrap(d, s, 60, 1250)[:2]
            for k, ln in enumerate(lines):
                b.txt(d, (380 + 12 * (1 - p), yy + (k - (len(lines) - 1) / 2) * 66), ln, 60, b.text, anchor="lm", alpha=p)
        return _out(img)
    return frame


TEMPLATES16 = {"bigword": make_bigword, "stat": make_stat, "versus": make_versus, "steps": make_steps,
               "quote": make_quote, "timeline": make_timeline, "diagram": make_diagram, "doc": make_doc,
               "chapter": make_chapter, "chart": make_chart, "bars": make_bars, "gauge": make_gauge,
               "checklist": make_checklist}


def make(template: str, params: dict, palette: dict, duration: float):
    return TEMPLATES16.get(template, make_bigword)(params or {}, palette, duration)
